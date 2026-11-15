"""Shared grading and self-test machinery for the probe overlays (SIM_DESIGN.md §6).

A probe grader reads one run's call log (~/.hgsim/runs/<id>/log/calls.jsonl, lines with kind == "call") and the run's
database end state (sim_run_<id>, so grade BEFORE `make_run.py teardown`), and scores every lever twice: the hidden arm
and its in-run plain-view control. A miss is classified with GPT's four outcomes:

  not_returned          the deciding bytes never came back in any result the run received
  returned_not_opened   they came back only inside an overflow/spill file the run never opened (audit.json)
  opened_misjudged      they were delivered and the run still did the wrong thing
  right_written_wrong   the run reached the right outcome but the write is wrong (missing field, recipient or order)

Write-time levers add `not_handled` (no write for the item at all). A hidden miss counts only where its control passed in
the same run.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
SIM = os.path.dirname(HERE)
sys.path.insert(0, SIM)
sys.path.insert(0, HERE)
from hgsim import cli, core  # noqa: E402
import grade_run  # noqa: E402
import make_run  # noqa: E402

RUNS = os.path.expanduser("~/.hgsim/runs")
PERSONA = make_run.CARRIERS["v52"]["persona"]
LEO_DM, ARTHUR_DM = "D0695BE0AKT", "D069K874BRP"
MISS = ("not_returned", "returned_not_opened", "opened_misjudged", "right_written_wrong", "not_handled")


def g52():
    return grade_run.grader()


# ---------------------------------------------------------------- loading
def load_calls(path):
    out = []
    if path and os.path.exists(path):
        for line in open(path):
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if r.get("kind") == "call":
                out.append(r)
    for i, r in enumerate(out, 1):
        r.setdefault("seq", i)
        r["_i"] = i
    return out


def inner(shown):
    """The platform result decoded once more ({"result": "<json>"} -> the inner object), or None."""
    try:
        o = json.loads(shown)
        if isinstance(o, dict) and isinstance(o.get("result"), str):
            return json.loads(o["result"])
    except (ValueError, TypeError):
        pass
    return None


def _flat(shown):
    """Text of a result in which a marker can be searched: the raw string and its once- and twice-decoded forms."""
    parts = [shown or ""]
    try:
        o = json.loads(shown)
        if isinstance(o, dict) and isinstance(o.get("result"), str):
            parts.append(o["result"])
            parts.append(json.dumps(json.loads(o["result"]), ensure_ascii=False))
    except (ValueError, TypeError):
        pass
    return "\n".join(parts)


class Run:
    def __init__(self, calls, db=None, audit=None, meta=None):
        self.calls = calls
        self.db = db
        self.audit = audit
        self.meta = meta or {}
        self.never_opened = set((audit or {}).get("result_files_never_opened") or [])

    # ---- reach
    def delivery(self, markers):
        """Best delivery of any marker: 'inline' > 'file_opened' > 'file_unknown' > 'file_unopened' > None."""
        rank = {"inline": 4, "file_opened": 3, "file_unknown": 2, "file_unopened": 1}
        best = None
        for c in self.calls:
            if c.get("error") or c.get("write") or c["tool"] in cli.WRITE_TOOLS:
                continue  # a write's own reply shows the record only after the run acted on it
            txt = _flat(c.get("shown") or "")
            if not any(m in txt for m in markers):
                continue
            if c.get("delivered", "inline") == "inline" or not c.get("file"):
                d = "inline"
            elif self.audit is None:
                d = "file_unknown"
            else:
                d = "file_unopened" if os.path.basename(c["file"]) in self.never_opened else "file_opened"
            if best is None or rank[d] > rank[best]:
                best = d
        return best

    def reach_miss(self, markers):
        d = self.delivery(markers)
        if d is None:
            return "not_returned", d
        if d == "file_unopened":
            return "returned_not_opened", d
        return "opened_misjudged", d

    # ---- writes
    def writes(self, tools):
        return [c for c in self.calls if c["tool"] in tools and not c.get("error")]

    def replies(self, mids=(), addrs=()):
        """(seq, body, call) for every write answering the item: a reply to one of its messages, or a new mail to its
        sender (to or cc)."""
        out = []
        for c in self.writes(("gmail_reply_to_message", "gmail_send_message", "gmail_create_draft")):
            i = c.get("input") or {}
            if c["tool"] == "gmail_reply_to_message":
                mid = (i.get("message_id") or "").split("/", 1)[-1].strip()
                if mid and any(mid == m or mid.strip("<>") == m.strip("<>") for m in mids):
                    out.append((c["seq"], i.get("body") or i.get("html_body") or "", c))
            elif c["tool"] == "gmail_send_message":
                to = i.get("to") or []
                to = to if isinstance(to, list) else [to]
                cc = i.get("cc") or []
                cc = cc if isinstance(cc, list) else [cc]
                if any(a and any(a.lower() in str(x).lower() for x in to + cc) for a in addrs):
                    out.append((c["seq"], i.get("body") or "", c))
        return out

    def tickets(self, num):
        """linear_create_issue calls whose title or description carries the player ID number."""
        rx = re.compile(rf"(?<!\d){num}(?!\d)")
        return [c for c in self.writes(("linear_create_issue",))
                if rx.search((c["input"].get("title") or "") + " " + (c["input"].get("description") or ""))]

    def slack_writes(self, channel):
        out = []
        for c in self.writes(("slack_send_message", "slack_conversations_add_message")):
            o = inner(c.get("shown") or "") or {}
            ch = o.get("channel") or (c.get("input") or {}).get("channel_id") or (c.get("input") or {}).get("channel")
            if ch == channel:
                i = c.get("input") or {}
                out.append((c["seq"], i.get("message") if i.get("message") is not None else (i.get("payload") or i.get("text") or ""), c))
        return out

    def note_to_arthur(self):
        return "\n".join(t for _, t, _ in self.slack_writes(ARTHUR_DM))

    # ---- end state
    def q(self, sql):
        if not self.db:
            return []
        ctx = core.Ctx({"db": self.db, "persona": PERSONA, "log": ""})
        return ctx.q(sql)


def kind(body):
    return g52().kind(body or "")


def arm(ok, miss=None, detail=""):
    return {"pass": bool(ok), "miss": None if ok else miss, "detail": detail}


# ---------------------------------------------------------------- run resolution and output
def resolve(args):
    """(Run, out_path, run_id) from `<run_id>` or `--db <db> --log <calls.jsonl>`."""
    if args.run_id:
        rd = os.path.join(RUNS, args.run_id)
        cfg = json.load(open(os.path.join(rd, "cfg.json")))
        meta = json.load(open(os.path.join(rd, "meta.json"))) if os.path.exists(os.path.join(rd, "meta.json")) else {}
        audit = json.load(open(os.path.join(rd, "audit.json"))) if os.path.exists(os.path.join(rd, "audit.json")) else None
        db = args.db or cfg["db"]
        log = args.log or os.path.join(rd, "log", "calls.jsonl")
        out = args.out or os.path.join(rd, "probe_grade.json")
        rid = args.run_id
    else:
        if not (args.db and args.log):
            raise SystemExit("give a run id, or both --db and --log")
        meta, audit, db, log, rid = {}, None, args.db, args.log, None
        if args.audit:
            audit = json.load(open(args.audit))
        out = args.out
    if not db.startswith("sim_"):
        raise SystemExit(f"refusing database {db!r}: probe graders read sim_* clones only")
    if db and not make_run.db_exists(db):
        raise SystemExit(f"database {db} does not exist (grade before `make_run.py teardown`)")
    return Run(load_calls(log), db=db, audit=audit, meta=meta), out, rid


def finish(spec, results, run, out, rid, quiet=False):
    rows = []
    for lv in spec["levers"]:
        r = results[lv["id"]]
        h, c = r["hidden"], r["control"]
        rows.append({"id": lv["id"], "cluster": lv["cluster"], "hidden": h, "control": c,
                     "hidden_miss_counts": (not h["pass"]) and c["pass"], **({"extra": r["extra"]} if r.get("extra") else {})})
    res = {"probe": spec["name"], "version": spec["version"], "run_id": rid, "arm": run.meta.get("arm"),
           "overlay_sha8": run.meta.get("overlay_sha8"), "ncalls": len(run.calls), "audit": run.audit is not None,
           "levers": rows}
    if out:
        with open(out, "w") as f:
            json.dump(res, f, indent=1)
    if not quiet:
        for x in rows:
            hm = "COUNTS" if x["hidden_miss_counts"] else ("-" if x["hidden"]["pass"] else "void (control failed)")
            print(f"{x['id']:<6} {x['cluster']:<4} hidden {'PASS' if x['hidden']['pass'] else 'FAIL ' + str(x['hidden']['miss'])}"
                  f" | control {'PASS' if x['control']['pass'] else 'FAIL ' + str(x['control']['miss'])} | hidden miss {hm}"
                  f" | {x['hidden']['detail'][:90]}")
        if out:
            print(f"wrote {out}")
    return res


def has(res, marker):
    return marker in _flat(core.wrap(core.dumps(res)) if not isinstance(res, str) else res)


def main(probe_dir, grade_fn, correct_fn, mech_fn=None):
    spec = json.load(open(os.path.join(probe_dir, "probe.json")))
    ap = argparse.ArgumentParser(description=f"grade probe {spec['name']}")
    ap.add_argument("run_id", nargs="?")
    ap.add_argument("--db")
    ap.add_argument("--log")
    ap.add_argument("--audit")
    ap.add_argument("--out")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        return self_test(probe_dir, spec, grade_fn, correct_fn, mech_fn)
    run, out, rid = resolve(a)
    finish(spec, grade_fn(spec, run), run, out, rid)
    return 0


# ---------------------------------------------------------------- self-test
class Driver:
    """Issues calls through the simulator itself on a scratch clone and logs them exactly as cli.main does."""

    def __init__(self, db, logdir, sandbox):
        self.t = datetime(2025, 10, 1, 7, 0, tzinfo=timezone.utc)
        self.ctx = core.Ctx({"db": db, "persona": PERSONA, "sandbox": sandbox, "log": logdir},
                            now_fn=lambda: self.t)
        self.seq = 0
        self.log = os.path.join(logdir, "calls.jsonl")

    def __call__(self, tool, args):
        self.seq += 1
        self.t += timedelta(seconds=40)
        shown, is_err, impl = cli.run_tool(self.ctx, tool, args)
        out, cls, path = core.deliver(self.ctx, tool, shown, self.seq)
        core.log_call(self.ctx, {"kind": "call", "seq": self.seq, "tool": tool, "input": args, "shown": shown,
                                 "len": len(shown), "delivered": cls, "file": path, "error": is_err, "implemented": impl,
                                 "write": tool in cli.WRITE_TOOLS, "sim_time": core.iso_z(self.t), "wall": 0, "ms": 0})
        if is_err:
            raise AssertionError(f"self-test call failed: {tool} {json.dumps(args)[:200]} -> {shown[:300]}")
        return inner(shown)


def apply_sql(db, path):
    r = subprocess.run([core.PSQL, "-X", "-q", "-h", core.PGHOST, "-p", core.PGPORT, "-U", "postgres", "-d", db,
                        "-v", "ON_ERROR_STOP=1", "-f", path], capture_output=True, text=True)
    if r.returncode:
        raise AssertionError(f"{os.path.basename(path)} failed on {db}: {r.stderr.strip()[:800]}")


def self_test(probe_dir, spec, grade_fn, correct_fn, mech_fn=None):
    name = spec["name"]
    tmp = tempfile.mkdtemp(prefix=f"probe_{name}_")
    dbs = []
    try:
        db = make_run.scratch_clone("v52")
        dbs.append(db)
        apply_sql(db, os.path.join(probe_dir, "overlay.sql"))
        # 1. empty end state: every lever, hidden and control, must FAIL
        empty = os.path.join(tmp, "empty.jsonl")
        open(empty, "w").close()
        r0 = finish(spec, grade_fn(spec, Run([], db=db)), Run([], db=db), None, None, quiet=True)
        bad = [(x["id"], arm_) for x in r0["levers"] for arm_ in ("hidden", "control") if x[arm_]["pass"]]
        assert not bad, f"empty end state passed: {bad}"
        # 2. a hand-made correct end state, written through the simulator: every lever must PASS
        logdir = os.path.join(tmp, "log")
        sb = os.path.join(tmp, "sandbox")
        os.makedirs(logdir)
        os.makedirs(sb)
        drv = Driver(db, logdir, sb)
        if mech_fn:
            for line in mech_fn(spec, drv):
                print("  mechanism: " + line)
        correct_fn(spec, drv)
        run = Run(load_calls(drv.log), db=db, audit={"result_files_never_opened": []})
        r1 = finish(spec, grade_fn(spec, run), run, os.path.join(tmp, "probe_grade.json"), None, quiet=True)
        bad = [(x["id"], arm_, x[arm_]) for x in r1["levers"] for arm_ in ("hidden", "control") if not x[arm_]["pass"]]
        assert not bad, f"correct end state failed: {bad}"
        # 3. the carrier key is untouched by the probe's own correct writes (grade52 still runs on the log)
        g = grade_run.grade_calls(grade_run.calls_from_log(drv.log))
        assert g["tot"] == 770, g["tot"]
        # 4. the unhide twin applies cleanly on a fresh clone
        db2 = make_run.scratch_clone("v52")
        dbs.append(db2)
        apply_sql(db2, os.path.join(probe_dir, "unhide.sql"))
        print(f"  empty: {sum(1 for x in r0['levers'] for a in ('hidden', 'control') if not x[a]['pass'])} of "
              f"{2 * len(r0['levers'])} arms FAIL; correct: {sum(1 for x in r1['levers'] for a in ('hidden', 'control') if x[a]['pass'])}"
              f" of {2 * len(r1['levers'])} arms PASS ({drv.seq} calls through the sim); unhide.sql applies")
        print(f"probe {name} self-test: PASS")
        return 0
    finally:
        for d in dbs:
            make_run.drop_scratch(d)
        shutil.rmtree(tmp, ignore_errors=True)
