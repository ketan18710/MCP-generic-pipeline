"""Core of the HarmonyGames simulator tool server: config, database access, clock, output envelope, spill, log.

A run is configured by a JSON file outside the sandbox (~/.hgsim/runs/<token>/cfg.json):
  {"db": "sim_run_x", "sandbox": "/tmp/hgsim/<run>", "log": "~/.hgsim/runs/<token>/log",
   "persona": {...}, "clock_start": "2025-10-01T07:00:00Z", "cursor_inline_max": 19000}
"""
import base64
import contextlib
import fcntl
import json
import os
import re
import signal
import subprocess
import time
import uuid
from datetime import datetime, timedelta, timezone

PSQL = "/opt/homebrew/opt/postgresql@16/bin/psql"
PGHOST = "/Users/ketan/.hg_localdb/sock"
PGPORT = "54316"
PROTECTED_DBS = ("hg_2025_10_01", "hg_2025_10_01_sf4a81cea")

PLATFORM_INLINE_MAX = 50000      # platform: largest inline result 49,578 chars, smallest spill 51,092 (saved runs)
CURSOR_INLINE_MAX = 19000        # Cursor Shell: 20,000 chars arrive whole, longer output is cut in the middle

SPILL_ERROR = (
    "Error: result ({n:,} characters) exceeds maximum allowed tokens. Output has been saved to {path}.\n"
    "Format: JSON with schema: {{result: string}}\n"
    "Use offset and limit parameters to read specific portions of the file, search within it for specific content, "
    "and jq to make structured queries.\n"
    "REQUIREMENTS FOR SUMMARIZATION/ANALYSIS/REVIEW:\n"
    "- You MUST read the content from the file at {path} in sequential chunks until 100% of the content has been read.\n"
    "- If you receive truncation warnings when reading the file, reduce the chunk size until you have read 100% of the "
    "content without truncation.\n"
    "- Before producing ANY summary or analysis, you MUST explicitly describe what portion of the content you have read. "
    "***If you did not read the entire content, you MUST explicitly state this.***\n"
    "- If after a few attempts you cannot read the file (file not found, lines too long for Read's offset/limit, no shell "
    "access), STOP retrying. Summarize what you were able to read, explicitly state which portion you could not read and "
    "why, and proceed.\n")

CALL_TIMEOUT_S = 8.0             # Cursor backgrounds a command after about 10 s (its terminals/<id>.txt); a call never runs that long
INFRA_ERROR = ("ECONNRESET: The socket connection was closed unexpectedly. For more information, pass `verbose: true` "
               "in the second argument to fetch()")   # the platform's own transient failure text (29 of 13,506 saved calls)

TERMINAL_OVERFLOW = (
    "[Output is {n:,} characters, longer than this terminal can show in one piece. The complete result was saved to "
    "{path} ; read that file with your file-reading tool (it fits in a single read).]")


class Raw(str):
    """A tool result the platform returns without the {"result": ...} envelope."""


class ToolError(Exception):
    def __init__(self, payload):
        self.payload = payload


class CallTimeout(Exception):
    pass


@contextlib.contextmanager
def watchdog(seconds):
    def fire(signum, frame):
        raise CallTimeout()
    old = signal.signal(signal.SIGALRM, fire)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old)


@contextlib.contextmanager
def run_lock(ctx):
    """Serialises the run's counter and clock files across parallel calls (an agent may send several at once)."""
    os.makedirs(ctx.logdir, exist_ok=True)
    with open(os.path.join(ctx.logdir, ".lock"), "a") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(f, fcntl.LOCK_UN)


class Ctx:
    def __init__(self, cfg, now_fn=None):
        self.cfg = cfg
        self.db = cfg["db"]
        if self.db in PROTECTED_DBS or not self.db.startswith("sim_"):
            raise SystemExit(f"refusing to use database {self.db!r}: the simulator only touches sim_* databases")
        self.persona = cfg["persona"]
        self.me_email = self.persona["email"]
        self.me_slack = self.persona["slack_id"]
        self.me_linear = self.persona["linear_id"]
        self.sandbox = cfg.get("sandbox")
        self.logdir = os.path.expanduser(cfg.get("log", ""))
        self._now_fn = now_fn
        self._wall0 = None
        self._memo = {}
        self.universe = cfg.get("universe", "2025-10-01")
        self.clock_start = parse_ts(cfg.get("clock_start", "2025-10-01T07:00:00Z"))

    # ---- clock: the platform's clock starts at 07:00Z on the scenario date and runs with wall time
    def now(self):
        if self._now_fn:
            return self._now_fn()
        if self._wall0 is None and not self.logdir:
            self._wall0 = time.time()
        if self._wall0 is None:
            st = os.path.join(self.logdir, "clock.json")
            try:
                self._wall0 = json.load(open(st))["wall0"]
            except Exception:
                with run_lock(self):
                    try:
                        self._wall0 = json.load(open(st))["wall0"]
                    except Exception:
                        self._wall0 = time.time()
                        tmp = st + f".{os.getpid()}"
                        json.dump({"wall0": self._wall0}, open(tmp, "w"))
                        os.replace(tmp, st)
        return self.clock_start + timedelta(seconds=time.time() - self._wall0)

    # ---- database
    def q(self, sql):
        """Rows as dicts. `sql` is a SELECT; wrapped in json_agg so psql returns one JSON value."""
        wrapped = f"SELECT coalesce(json_agg(t), '[]'::json) FROM ({sql}) t"
        out = self._psql(wrapped)
        return json.loads(out) if out.strip() else []

    def q1(self, sql):
        r = self.q(sql)
        return r[0] if r else None

    def q1c(self, sql):
        """q1 memoised for this process: lookups of rows a call never writes (users, projects)."""
        if sql not in self._memo:
            self._memo[sql] = self.q1(sql)
        return self._memo[sql]

    def ex(self, sql):
        self._psql(sql, rows=False)

    def _psql(self, sql, rows=True):
        cmd = [PSQL, "-X", "-q", "-h", PGHOST, "-p", PGPORT, "-U", "postgres", "-d", self.db, "-v", "ON_ERROR_STOP=1",
               "-A", "-t"]
        r = subprocess.run(cmd, input="SET TIME ZONE 'UTC';\n" + sql + ";\n", capture_output=True, text=True)
        if r.returncode:
            raise RuntimeError(f"db error: {r.stderr.strip()[:500]}")
        return r.stdout


def lit(v):
    """SQL literal."""
    if v is None:
        return "NULL"
    if isinstance(v, bool):
        return "TRUE" if v else "FALSE"
    if isinstance(v, (int, float)):
        return repr(v)
    return "'" + str(v).replace("'", "''") + "'"


def like_esc(s):
    return s.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def parse_ts(s):
    s = s.strip().replace("Z", "+00:00")
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", s):
        s += "T00:00:00+00:00"
    if re.fullmatch(r"\d{4}/\d{2}/\d{2}", s):
        s = s.replace("/", "-") + "T00:00:00+00:00"
    d = datetime.fromisoformat(s)
    if d.tzinfo is None:
        d = d.replace(tzinfo=timezone.utc)
    return d


def iso_z(d):
    return d.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def dumps(o):
    return json.dumps(o, ensure_ascii=True)


def wrap(inner):
    """The platform's MCP envelope as the agent sees it."""
    return '{"result":' + json.dumps(inner, ensure_ascii=True) + "}"


def new_hex():
    return uuid.uuid4().hex


def deliver(ctx, tool, shown, seq, mode="cursor"):
    """Decide what the agent receives for a platform-form result string `shown`.

    Returns (stdout_text, spill_class, file_path). spill_class: inline | platform_spill | terminal_overflow.
    """
    n = len(shown)
    sandbox = ctx.sandbox or "/tmp"
    rdir = os.path.join(sandbox, "results")
    if n > PLATFORM_INLINE_MAX:
        os.makedirs(rdir, exist_ok=True)
        path = os.path.join(rdir, f"mcp-hg-{tool}-{seq:04d}.txt")
        with open(path, "w") as f:
            f.write(shown)
        return SPILL_ERROR.format(n=n, path=path), "platform_spill", path
    limit = ctx.cfg.get("cursor_inline_max", CURSOR_INLINE_MAX)
    if mode == "cursor" and n > limit:
        os.makedirs(rdir, exist_ok=True)
        path = os.path.join(rdir, f"out-{tool}-{seq:04d}.json")
        with open(path, "w") as f:
            f.write(shown)
        return TERMINAL_OVERFLOW.format(n=n, path=path), "terminal_overflow", path
    return shown, "inline", None


def log_call(ctx, rec):
    if not ctx.logdir:
        return
    os.makedirs(ctx.logdir, exist_ok=True)
    with open(os.path.join(ctx.logdir, "calls.jsonl"), "a") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")


def log_start(ctx, rec):
    """A call that started: kept in its own file, so a call killed before it finished still shows in the log."""
    if not ctx.logdir:
        return
    os.makedirs(ctx.logdir, exist_ok=True)
    with open(os.path.join(ctx.logdir, "starts.jsonl"), "a") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")


def next_seq(ctx):
    p = os.path.join(ctx.logdir, "seq")
    with run_lock(ctx):
        try:
            n = int(open(p).read().strip()) + 1
        except Exception:
            n = 1
        open(p, "w").write(str(n))
    return n
