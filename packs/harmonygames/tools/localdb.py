#!/usr/bin/env python3
"""localdb: a universe dump loaded into a local PostgreSQL 16, so the pipeline's SQL runs locally (docs/v3/LOCAL_DUMP.md).

    python3 tools/localdb.py load DUMP.sql.gz --date 2025-10-01 [--keep-seed] [--with-files] [--force]
    python3 tools/localdb.py status
    python3 tools/localdb.py run Q.sql [Q2.sql ...] --date 2025-10-01 [--out R.result.json] [--force]
    python3 tools/localdb.py compare Q.sql EXPLORER.result.json --date 2025-10-01
    python3 tools/localdb.py start | stop
    python3 tools/localdb.py --self-test

One dump per universe date: a dump is the whole company at that date, every persona included; the persona is a filter
in the query, as in the Explorer. `load` streams the dump into database `hg_<date>`, skipping the Snowflake warehouse
and the stored file bodies (`*._files`), which the Explorer does not show (`--with-files` keeps the file bodies). It
checks every table's row count against the dump, then removes the injection the dump carries (the rows
`public._changelog` lists: inserts deleted, updates reverted), so the database is the clean base the Explorer shows;
`--keep-seed` keeps the injected state. `run` writes the Explorer's result format: a JSON list of row objects, values as
text, NULL as null, in the query's own row order. `compare` runs a filled query and diffs it with a saved Explorer
result: the parity check for a new persona or date.

The server, its data and its settings live in `~/.hg_localdb` (or `$HG_LOCALDB_HOME`), never in the repo. PostgreSQL 16
binaries are found in `$HG_PG_BIN`, Homebrew's `postgresql@16`, or PATH. Stdlib only.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

HOME = os.path.expanduser(os.environ.get("HG_LOCALDB_HOME", "~/.hg_localdb"))
PORT = int(os.environ.get("HG_LOCALDB_PORT", "54316"))
FS, RS, NUL = "\x1f", "\x1e", "\x01NULL\x01"
SKIP_ALWAYS = "^snowflake[.]"
SKIP_FILES = "[.]_files$"


def pg_bin():
    cands = [os.environ.get("HG_PG_BIN"), "/opt/homebrew/opt/postgresql@16/bin", "/usr/local/opt/postgresql@16/bin"]
    for c in cands:
        if c and os.path.isfile(os.path.join(c, "pg_ctl")):
            return c
    w = shutil.which("pg_ctl")
    return os.path.dirname(w) if w else None


def need_bin():
    b = pg_bin()
    if not b:
        raise SystemExit("PostgreSQL 16 not found: brew install postgresql@16 (or set HG_PG_BIN)")
    v = subprocess.run([os.path.join(b, "postgres"), "--version"], capture_output=True, text=True).stdout
    if " 16." not in v:
        raise SystemExit(f"need PostgreSQL 16 (the dumps are from 16.x); found: {v.strip()}")
    return b


def paths():
    return {"data": os.path.join(HOME, "pg16"), "sock": os.path.join(HOME, "sock"), "log": os.path.join(HOME, "server.log"),
            "config": os.path.join(HOME, "config.json")}


def config():
    p = paths()["config"]
    return json.load(open(p)) if os.path.exists(p) else {"dbs": {}}


def save_config(c):
    os.makedirs(HOME, exist_ok=True)
    json.dump(c, open(paths()["config"], "w"), indent=1, sort_keys=True)


def running():
    b = pg_bin()
    if not b or not os.path.isdir(paths()["data"]):
        return False
    r = subprocess.run([os.path.join(b, "pg_ctl"), "-D", paths()["data"], "status"], capture_output=True, text=True)
    return r.returncode == 0


def start():
    b, p = need_bin(), paths()
    os.makedirs(p["sock"], exist_ok=True)
    if not os.path.isdir(p["data"]):
        subprocess.run([os.path.join(b, "initdb"), "-D", p["data"], "-U", "postgres", "--auth=trust", "-E", "UTF8",
                        "--locale=en_US.UTF-8"], check=True, capture_output=True)
    if running():
        return
    opts = (f"-p {PORT} -k {p['sock']} -c listen_addresses='' -c timezone=UTC -c log_timezone=UTC "
            f"-c fsync=off -c synchronous_commit=off "
            f"-c full_page_writes=off -c maintenance_work_mem=1GB -c max_wal_size=8GB -c work_mem=256MB")
    subprocess.run([os.path.join(b, "pg_ctl"), "-D", p["data"], "-l", p["log"], "-o", opts, "-w", "start"],
                   check=True, capture_output=True)


def stop():
    b = pg_bin()
    if b and running():
        subprocess.run([os.path.join(b, "pg_ctl"), "-D", paths()["data"], "-m", "fast", "stop"], capture_output=True)


def psql_cmd(db, extra=()):
    return [os.path.join(need_bin(), "psql"), "-X", "-q", "-h", paths()["sock"], "-p", str(PORT), "-U", "postgres",
            "-d", db, *extra]


def psql(db, sql, check=True):
    r = subprocess.run(psql_cmd(db, ["-v", "ON_ERROR_STOP=1", "-A", "-t"]), input=sql, capture_output=True, text=True)
    if check and r.returncode:
        raise RuntimeError(r.stderr.strip())
    return r.stdout


def db_name(date):
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", date):
        raise SystemExit(f"--date wants YYYY-MM-DD, got {date!r}")
    return "hg_" + date.replace("-", "_")


def exists(db):
    return psql("postgres", f"SELECT 1 FROM pg_database WHERE datname = '{db}'").strip() == "1"


AWK = r'''
BEGIN { OFS = "\t" }
/^COPY / { t = $2; inb = 1; skip = (t ~ SKIPRE); n = 0; if (!skip) print; next }
inb && /^\\\.$/ { inb = 0; if (!skip) { print; print t, n > COUNTS } else { print t, "skipped" > COUNTS }; next }
inb { if (!skip) { print; n++ }; next }
{ print }
'''

REVERT = r"""
SET session_replication_role = replica;
DO $$
DECLARE r record; k text; v jsonb; n_upd int := 0; n_del int := 0; n_res int := 0;
BEGIN
  FOR r IN SELECT * FROM public._changelog WHERE operation = 'UPDATE' ORDER BY id DESC LOOP
    FOR k, v IN SELECT key, value FROM jsonb_each(r.changed_fields::jsonb) LOOP
      EXECUTE format('UPDATE %I.%I SET %I = %L WHERE id = %L', r.schema_name, r.table_name, k, v->>'old', r.row_id);
    END LOOP;
    n_upd := n_upd + 1;
  END LOOP;
  FOR r IN SELECT * FROM public._changelog WHERE operation = 'INSERT' ORDER BY id DESC LOOP
    EXECUTE format('DELETE FROM %I.%I WHERE id = %L', r.schema_name, r.table_name, r.row_id);
    n_del := n_del + 1;
  END LOOP;
  FOR r IN SELECT * FROM public._changelog WHERE operation = 'DELETE' ORDER BY id DESC LOOP
    IF r.summary LIKE 'Deleted: {%' THEN
      EXECUTE format('INSERT INTO %I.%I SELECT * FROM jsonb_populate_record(NULL::%I.%I, %L::jsonb)',
                     r.schema_name, r.table_name, r.schema_name, r.table_name, substr(r.summary, 10));
      n_res := n_res + 1;
    ELSE
      RAISE EXCEPTION 'changelog row % deletes %.% without the old row; cannot restore the base', r.id, r.schema_name, r.table_name;
    END IF;
  END LOOP;
  ALTER TABLE public._changelog RENAME TO _changelog_stripped;
  CREATE TABLE public._changelog (LIKE public._changelog_stripped INCLUDING ALL);
  RAISE NOTICE 'reverted % updates, deleted % inserts, restored % deletes', n_upd, n_del, n_res;
END $$;
"""


def load(dump, date, keep_seed=False, with_files=False, force=False):
    start()
    db = db_name(date)
    if exists(db):
        if not force:
            raise SystemExit(f"{db} is loaded already (--force reloads it)")
        psql("postgres", f"DROP DATABASE {db}")
    psql("postgres", f"CREATE DATABASE {db} TEMPLATE template0 ENCODING 'UTF8' LC_COLLATE 'C' LC_CTYPE 'en_US.UTF-8'")
    skipre = SKIP_ALWAYS if with_files else f"{SKIP_ALWAYS}|{SKIP_FILES}"
    work = os.path.join(HOME, db)
    os.makedirs(work, exist_ok=True)
    counts, errlog = os.path.join(work, "dump_counts.tsv"), os.path.join(work, "load_errors.log")
    t0 = time.time()
    cmd = (f"gzip -dc {sh(dump)} | LC_ALL=C awk -v SKIPRE={sh(skipre)} -v COUNTS={sh(counts)} {sh(AWK)} | "
           f"{' '.join(sh(x) for x in psql_cmd(db, ['-v', 'ON_ERROR_STOP=0']))} > /dev/null 2> {sh(errlog)}")
    if not dump.endswith(".gz"):
        cmd = cmd.replace(f"gzip -dc {sh(dump)}", f"cat {sh(dump)}")
    subprocess.run(cmd, shell=True, check=True)
    for s in psql(db, "SELECT nspname FROM pg_namespace WHERE nspname ~ '^snowflake'").split():
        psql(db, f'DROP SCHEMA "{s}" CASCADE')
    if not with_files:
        for t in psql(db, "SELECT schemaname || '.' || tablename FROM pg_tables WHERE tablename = '_files'").split():
            psql(db, f"DROP TABLE {t} CASCADE")
    bad, kept = [], 0
    want = [l.rstrip("\n").split("\t") for l in open(counts)]
    for t, n in want:
        if n == "skipped":
            if psql(db, f"SELECT to_regclass('{t}') IS NOT NULL").strip() == "t":
                bad.append(f"{t}: skipped by the filter but still present (it would read as empty)")
            continue
        kept += 1
        got = psql(db, f"SELECT count(*) FROM {t}").strip()
        if got != n:
            bad.append(f"{t}: dump {n} rows, loaded {got}")
    errors = summarize(errlog)
    if bad:
        raise SystemExit("LOAD FAILED: row counts differ\n  " + "\n  ".join(bad) + "\nerrors:\n" + errors)
    stripped = None
    has_log = psql(db, "SELECT to_regclass('public._changelog') IS NOT NULL").strip() == "t"
    if has_log and not keep_seed:
        stripped = int(psql(db, "SELECT count(*) FROM public._changelog").strip())
        psql(db, REVERT)
    psql(db, "ANALYZE")
    c = config()
    c["dbs"][date] = {"db": db, "dump": os.path.abspath(dump), "loaded_at": time.strftime("%Y-%m-%d %H:%M"),
                      "tables": kept, "state": "injected (kept)" if keep_seed or not has_log else "base",
                      "changelog_rows_stripped": stripped, "seconds": round(time.time() - t0)}
    save_config(c)
    print(f"LOADED {db}: {kept} tables, every row count equal to the dump; state {c['dbs'][date]['state']}"
          + (f" ({stripped} changelog rows stripped)" if stripped is not None else "") + f"; {c['dbs'][date]['seconds']} s")
    print("load notices (expected for a pg_dump --clean dump: drops of objects not there yet, missing roles):")
    print(errors)


def sh(x):
    return "'" + str(x).replace("'", "'\\''") + "'"


def summarize(errlog):
    kinds = {}
    for line in open(errlog, encoding="utf-8", errors="replace"):
        m = re.search(r"ERROR:\s+(.*)", line)
        if m:
            k = re.sub(r'"[^"]*"', '"…"', m.group(1))
            kinds[k] = kinds.get(k, 0) + 1
    return "\n".join(f"  {n:6} x {k}" for k, n in sorted(kinds.items(), key=lambda x: -x[1])) or "  none"


def sha8(path):
    import hashlib
    return hashlib.sha256(open(path, "rb").read()).hexdigest()[:8]


def seeded_db(date, seed):
    """A copy of the base with the seed applied (cached by the seed's sha256); the base is never written."""
    base = c_db(date)
    sha = sha8(seed)
    db = f"{base}_s{sha}"
    if not exists(db):
        psql("postgres", f"CREATE DATABASE {db} TEMPLATE {base}")
        r = subprocess.run(psql_cmd(db, ["-v", "ON_ERROR_STOP=1", "-f", seed]), capture_output=True, text=True)
        if r.returncode:
            psql("postgres", f"DROP DATABASE {db}")
            raise RuntimeError(f"the seed does not apply to the base: {r.stderr.strip()[:400]}")
    return db


def drop_seeded(date):
    base = c_db(date)
    for d in psql("postgres", f"SELECT datname FROM pg_database WHERE datname LIKE '{base}_s%'").split():
        psql("postgres", f"DROP DATABASE {d}")
        print(f"dropped {d}")


def run_sql(sql_text, date, seed=None):
    """Rows of a query against the local database for `date` (with `seed` applied, on a copy), in the Explorer's
    result format."""
    db = seeded_db(date, seed) if seed else c_db(date)
    body = re.sub(r";\s*$", "", sql_text.strip())
    r = subprocess.run(psql_cmd(db, ["-v", "ON_ERROR_STOP=1", "-A", "-F", FS, "-R", RS, "-P", "footer=off",
                                     "-P", f"null={NUL}"]), input="SET TIME ZONE 'UTC';\n" + body + ";\n",
                       capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(r.stderr.strip())
    out = r.stdout
    if out.endswith("\n"):
        out = out[:-1]
    recs = out.split(RS) if out else []
    if not recs:
        return []
    cols = recs[0].split(FS)
    rows = []
    for rec in recs[1:]:
        vals = rec.split(FS)
        rows.append({c: (None if v == NUL else v) for c, v in zip(cols, vals)})
    return rows


def c_db(date):
    c = config()
    if date not in c["dbs"]:
        raise SystemExit(f"no local database for {date}: python3 tools/localdb.py load <dump> --date {date}")
    if not running():
        start()
    return c["dbs"][date]["db"]


def available(date):
    """True when a loaded database for this universe date exists and its server can start."""
    try:
        return bool(date) and date in config()["dbs"] and pg_bin() is not None
    except Exception:
        return False


def write_result(rows, path, force=False):
    if os.path.exists(path) and os.path.getsize(path) > 0 and not force:
        raise SystemExit(f"{path} holds a saved result; never overwrite it (--force for a scratch file)")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write("\n")


def filled(sql, fills):
    """A template with its {{PLACEHOLDERS}} replaced from a JSON map; an unfilled one is an error."""
    for k, v in (fills or {}).items():
        sql = sql.replace("{{" + k + "}}", str(v))
    left = sorted(set(re.findall(r"\{\{([A-Z_0-9]+)\}\}", sql)))
    if left:
        raise SystemExit("unfilled placeholders: " + ", ".join(left))
    return sql


def run(files, date, out=None, force=False, seed=None, fill=None):
    if out and len(files) > 1:
        raise SystemExit("--out takes one query file")
    fills = json.load(open(fill)) if fill else None
    for q in files:
        t0 = time.time()
        rows = run_sql(filled(open(q, encoding="utf-8").read(), fills), date, seed)
        res = out or os.path.splitext(q)[0] + ".result.json"
        write_result(rows, res, force)
        where = seeded_db(date, seed) if seed else c_db(date)
        print(f"{os.path.basename(q)} -> {res}: {len(rows)} rows, {time.time() - t0:.1f} s (local {where})")


def compare(q, saved, date):
    """Prints the verdict and saves it beside the Explorer result as <name>.parity.txt (stage gate 1.3 reads it)."""
    local = run_sql(open(q, encoding="utf-8").read(), date)
    exp = json.load(open(saved))
    key = lambda r: json.dumps(r, sort_keys=True)
    lines, code = [], 0
    if local == exp:
        lines.append(f"PARITY PASS: {len(local)} rows identical to {os.path.basename(saved)}")
    elif sorted(map(key, local)) == sorted(map(key, exp)):
        lines.append(f"PARITY PASS (order differs): the same {len(local)} rows in another order; check the query's "
                     "ORDER BY")
    else:
        a, b = {key(r) for r in local}, {key(r) for r in exp}
        lines.append(f"PARITY FAIL: local {len(local)} rows, Explorer {len(exp)} rows; {len(a - b)} only local, "
                     f"{len(b - a)} only in the Explorer")
        lines += ["  local only:   " + r[:200] for r in sorted(a - b)[:5]]
        lines += ["  Explorer only: " + r[:200] for r in sorted(b - a)[:5]]
        code = 1
    print("\n".join(lines))
    base = saved[:-len(".result.json")] if saved.endswith(".result.json") else os.path.splitext(saved)[0]
    with open(base + ".parity.txt", "w", encoding="utf-8") as f:
        f.write(f"query: {q} (sha256 {sha8(q)})\nexplorer: {saved} (sha256 {sha8(saved)})\ndate: {date}\n"
                + "\n".join(lines) + "\n")
    print(f"saved {base}.parity.txt")
    return code


def status():
    c = config()
    print(f"home {HOME}; PostgreSQL bin {pg_bin() or 'NOT FOUND'}; server {'running' if running() else 'stopped'} on port {PORT}")
    if not c["dbs"]:
        print("no universe dump loaded")
    for d, v in sorted(c["dbs"].items()):
        print(f"  {d}: {v['db']}, {v['tables']} tables, {v['state']}, loaded {v['loaded_at']} from {v['dump']}")


def load_universe_manifest(date):
    repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    u_id = "hg_" + date.replace("-", "_")
    u_path = os.path.join(repo, "universes", u_id, "universe.json")
    ki_path = os.path.join(repo, "universes", u_id, "known_issues.json")
    u = json.load(open(u_path, encoding="utf-8")) if os.path.isfile(u_path) else {}
    ki = json.load(open(ki_path, encoding="utf-8")) if os.path.isfile(ki_path) else {}
    return u, ki


MONTHS = {m: i for i, m in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(), 1)}


def _rows(db, sql):
    out = psql(db, sql).strip()
    return [r.split("\x1f") for r in out.splitlines()] if out else []


def coherence_checks(base, sdb):
    """[(id, PASS|FAIL, detail)] for V10-V14 (OC-109). Rows are 'new' when their id is not in the base."""
    sep = "chr(31)"

    def new_ids(table, col="id", since="2024-06-01"):
        q = f"SELECT {col} FROM {table} WHERE created_at >= '{since}'" if table.startswith("slack.slack_messages") else \
            f"SELECT {col} FROM {table}"
        return {r[0] for r in _rows(sdb, q)} - {r[0] for r in _rows(base, q)}

    def arr(ids):
        return "ARRAY[" + ",".join("'" + i.replace("'", "''") + "'" for i in sorted(ids)) + "]::text[]"

    res = []
    new_msgs = new_ids("slack.slack_messages")
    # V10 thread fields on every parent a seeded reply touches. The base counts a NULL-user bot reply as a replier
    # (reply_users_count = count(DISTINCT coalesce(user_id, '<null>')) on every parent, latest_reply exact on every one).
    bad = []
    if new_msgs:
        for pid, ruc, lr, n_users, max_ts in _rows(sdb, f"""
            SELECT p.id || {sep} || coalesce(p.reply_users_count::text, '') || {sep} || coalesce(p.latest_reply, '')
                   || {sep} || count(DISTINCT coalesce(c.user_id, '<null>')) || {sep} || max(c.ts)
            FROM slack.slack_messages p JOIN slack.slack_messages c ON c.thread_parent_id = p.id
            WHERE p.id IN (SELECT thread_parent_id FROM slack.slack_messages WHERE id = ANY({arr(new_msgs)}))
            GROUP BY p.id, p.reply_users_count, p.latest_reply"""):
            if ruc != n_users:
                bad.append(f"{pid} reply_users_count={ruc} vs {n_users} distinct repliers")
            if lr != max_ts:
                bad.append(f"{pid} latest_reply={lr} vs newest reply {max_ts}")
    res.append(("V10_thread_fields", "FAIL" if bad else "PASS",
                "; ".join(bad[:5]) if bad else "reply_users_count and latest_reply match on every touched parent"))

    # V11 + V12: seeded calendar cancellations. The base keeps a Gemini "Notes:" mail or a "Notes" Drive doc for a
    # meeting that was held; its cancellation copies reach every guest with a mailbox except the organizer.
    new_mail = new_ids("gmail.gmail_messages")
    held, copies = [], []
    if new_mail:
        # Each mailbox's copy ends with its owner's address, "(claire.morgan@...)": compare on the part before it.
        subjects = {re.sub(r" \([^()]*@[^()]*\)$", "", r[0]) for r in _rows(
            sdb, f"SELECT subject FROM gmail.gmail_messages WHERE id = ANY({arr(new_mail)}) AND subject ~ '^Canceled event'")}
        boxes = {r[0] for r in _rows(sdb, "SELECT email_address FROM gmail.gmail_users")}
        seen = set()
        for subj in sorted(subjects):
            m = re.match(r"Canceled event(?: with note)?: (.+?) @ \w{3} (\w{3}) (\d{1,2}), (\d{4})", subj)
            if not m or m.group(0) in seen:
                continue
            seen.add(m.group(0))
            title, mon, day, year = m.group(1), m.group(2), int(m.group(3)), m.group(4)
            iso = f"{year}-{MONTHS.get(mon, 0):02d}-{day:02d}"
            t_sql = title.replace("'", "''")
            notes = _rows(base, f"SELECT subject FROM gmail.gmail_messages WHERE subject LIKE 'Notes: %{t_sql}%{mon} {day}, {year}%' LIMIT 1")
            docs = _rows(base, f"SELECT name FROM gdrive.drive_files WHERE name LIKE '{t_sql.replace(':', '_')} - "
                               f"{iso.replace('-', '_')}%Notes%' LIMIT 1")
            if notes or docs:
                held.append(f"'{title}' on {iso} is cancelled by the seed, but the base holds its notes "
                            f"({(notes or docs)[0][0][:60]})")
            ev = _rows(sdb, f"SELECT organizer_email || {sep} || status || {sep} || coalesce(attendees_json::text, '[]') "
                            f"FROM gcal.gcal_events WHERE summary = '{t_sql}' AND start_ts::date = '{iso}' LIMIT 1")
            if not ev:
                continue
            org, status, att = ev[0]
            if status != "cancelled":
                held.append(f"'{title}' on {iso}: the notice says cancelled, the seeded calendar says {status}")
            guests = {a.get("email") for a in json.loads(att or "[]") if isinstance(a, dict)} - {org}
            # Every mailbox's copy carries its own time zone and owner, so match on "<title> @ <weekday> <date>".
            like = m.group(0).replace(chr(39), chr(39) * 2).replace("%", "\\%").replace("_", "\\_")
            have = {r[0] for r in _rows(sdb, f"SELECT user_email FROM gmail.gmail_messages WHERE subject LIKE '{like}%'")}
            # The base's own spread for this series: the mailboxes its newest cancellation reached (task 016: the base's
            # Sep 10 art-sync notice reached five of six guest mailboxes, not Brian's). Without one, every guest mailbox.
            last = _rows(base, f"""SELECT user_email FROM gmail.gmail_messages WHERE subject LIKE 'Canceled event%: {t_sql} @ %'
                AND date = (SELECT max(date) FROM gmail.gmail_messages WHERE subject LIKE 'Canceled event%: {t_sql} @ %')""")
            want = (guests & {r[0] for r in last}) if last else (guests & boxes)
            if want - have:
                copies.append(f"'{m.group(0)[:70]}' missing in {', '.join(sorted(want - have))}")
            if have - guests - {org}:
                copies.append(f"'{m.group(0)[:70]}' in a non-guest mailbox: {', '.join(sorted(have - guests - {org}))}")
    res.append(("V11_cancelled_vs_held", "FAIL" if held else "PASS",
                "; ".join(held[:4]) if held else "no seeded cancellation of a meeting the base shows as held"))
    res.append(("V12_notice_copies", "FAIL" if copies else "PASS",
                "; ".join(copies[:4]) if copies else "every seeded notice reaches each guest mailbox, as the base's do"))

    # V13 sender presence and hours: a seeded Slack message inside a sender's silent stretch (3+ weekdays with no
    # base message from someone who posts most weekdays: task 016's Martin, on leave 8-12 September), or at an hour
    # the sender never posts in the base (AGENTS.md section 6, Time).
    away, hours = [], []
    if new_msgs:
        for mid, uid, day, hour, dow in _rows(sdb, f"""
            SELECT id || {sep} || user_id || {sep} || to_char(to_timestamp(ts::numeric) AT TIME ZONE 'UTC', 'YYYY-MM-DD')
                   || {sep} || to_char(to_timestamp(ts::numeric) AT TIME ZONE 'UTC', 'HH24') || {sep}
                   || extract(isodow FROM to_timestamp(ts::numeric) AT TIME ZONE 'UTC')::int
            FROM slack.slack_messages WHERE id = ANY({arr(new_msgs)}) AND user_id LIKE 'EMPLOYEE_%'"""):
            daily = {r[0]: int(r[1]) for r in _rows(base, f"""
                SELECT d::date::text || {sep} || count(m.id) FROM generate_series('{day}'::date - 21, '{day}'::date + 7,
                       '1 day') d LEFT JOIN slack.slack_messages m ON m.user_id = '{uid}'
                       AND (to_timestamp(m.ts::numeric) AT TIME ZONE 'UTC')::date = d::date
                WHERE extract(isodow FROM d) < 6 GROUP BY d ORDER BY d""")}
            days = sorted(daily)
            active = sum(1 for d in days if daily[d] > 0)
            if day in daily and daily[day] == 0 and active >= len(days) * 0.6:
                i = days.index(day)
                lo = hi = i
                while lo > 0 and daily[days[lo - 1]] == 0:
                    lo -= 1
                while hi < len(days) - 1 and daily[days[hi + 1]] == 0:
                    hi += 1
                if hi - lo + 1 >= 3:
                    away.append(f"{mid} by {uid} on {day}, inside {days[lo]}..{days[hi]} with no base message from them")
            h = int(hour)
            near = _rows(base, f"""SELECT count(*) FROM slack.slack_messages WHERE user_id = '{uid}'
                AND abs(extract(hour FROM to_timestamp(ts::numeric) AT TIME ZONE 'UTC') - {h}) <= 1""")
            if near and int(near[0][0]) == 0:
                hours.append(f"{mid} by {uid} at {h:02d}h UTC: no base message from them within an hour of it")
            if int(dow) >= 6:
                wk = _rows(base, f"""SELECT count(*) FILTER (WHERE extract(isodow FROM to_timestamp(ts::numeric)) >= 6)
                    || {sep} || count(*) FROM slack.slack_messages WHERE user_id = '{uid}'""")
                if wk and int(wk[0][1]) and int(wk[0][0]) / int(wk[0][1]) < 0.02:
                    hours.append(f"{mid} by {uid} on a weekend; under 2% of their base messages are")
    res.append(("V13_sender_presence", "FAIL" if away else "PASS",
                "; ".join(away[:4]) if away else "no seeded message inside a sender's silent stretch"))
    res.append(("V13h_sender_hours", "FAIL" if hours else "PASS",
                "; ".join(hours[:4]) if hours else "every seeded message is inside its sender's measured hours"))

    # V14 Slack file ids: the base alphabet and length for the same prefix (task 016 PM-4: ids with I and O).
    new_files = new_ids("slack.slack_files")
    bad_ids = []
    if new_files:
        base_ids = [r[0] for r in _rows(base, "SELECT id FROM slack.slack_files WHERE id ~ '^F0'")]
        alpha = set("".join(i[3:] for i in base_ids))
        lens = {len(i) for i in base_ids}
        for fid in sorted(new_files):
            if fid.startswith("F0") and (len(fid) not in lens or set(fid[3:]) - alpha):
                bad_ids.append(f"{fid} (chars {''.join(sorted(set(fid[3:]) - alpha)) or '-'} outside the base's, "
                               f"length {len(fid)})")
    res.append(("V14_slack_file_ids", "FAIL" if bad_ids else "PASS",
                "; ".join(bad_ids[:5]) if bad_ids else "seeded file ids use the base's alphabet and length"))

    # V15 order: a seeded child never precedes its parent, and a seeded reply sits in its parent's channel (catalog
    # classes T2, platform FAIL in 7 tasks, and R4; docs/v3/DECISIONS_V3.md OC-109).
    order = []
    if new_msgs:
        for row in _rows(sdb, f"""
            SELECT c.id || {sep} || c.ts || {sep} || p.ts || {sep} || c.channel_id || {sep} || p.channel_id
            FROM slack.slack_messages c JOIN slack.slack_messages p ON p.id = c.thread_parent_id
            WHERE c.id = ANY({arr(new_msgs)}) AND (c.ts::numeric <= p.ts::numeric OR c.channel_id <> p.channel_id)"""):
            cid_, cts, pts, cch, pch = row
            order.append(f"Slack reply {cid_} " + (f"in {cch}, its parent in {pch}" if cch != pch else
                                                    f"at {cts}, not after its parent at {pts}"))
    if psql(sdb, "SELECT to_regclass('linear.linear_comments') IS NOT NULL").strip() == "t":
        new_lc = new_ids("linear.linear_comments")
        if new_lc:
            for row in _rows(sdb, f"""
                SELECT c.id || {sep} || c.created_at || {sep} || i.created_at FROM linear.linear_comments c
                JOIN linear.linear_issues i ON i.id = c.issue_id
                WHERE c.id = ANY({arr(new_lc)}) AND c.created_at::timestamptz < i.created_at::timestamptz"""):
                order.append(f"Linear comment {row[0]} at {row[1]}, before its issue at {row[2]}")
    if new_mail:
        for row in _rows(sdb, f"""
            SELECT r.id || {sep} || r.date || {sep} || o.date FROM gmail.gmail_messages r
            JOIN gmail.gmail_messages o ON o.user_email = r.user_email
             AND (o.headers_json::text LIKE '%' || r.in_reply_to || '%')
            WHERE r.id = ANY({arr(new_mail)}) AND coalesce(r.in_reply_to, '') <> ''
              AND o.id <> r.id AND r.date::timestamptz < o.date::timestamptz"""):
            order.append(f"Gmail reply {row[0]} at {row[1]}, before the message it answers at {row[2]}")
    res.append(("V15_order", "FAIL" if order else "PASS",
                "; ".join(order[:5]) if order else "every seeded reply or comment comes after its parent, in its channel"))
    return res


def verify_seed(seed, date, strict_camouflage=False, json_out=None):
    """Deterministic full-DB verification of a seed SQL file against the loaded base dump."""
    t0 = time.time()
    base = c_db(date)
    u, ki = load_universe_manifest(date)
    clock_utc = (u.get("core") or {}).get("clock_utc") or (f"{date} 07:00:00+00" if date == "2025-10-01" else f"{date} 00:00:00+00")
    checks = []
    errors = []
    warnings = []

    # V1: Apply to a fresh copy of the real base dump (FKs, types, NOT NULL, unique constraints)
    try:
        sdb = seeded_db(date, seed)
        checks.append({"id": "V1_apply_constraints", "status": "PASS", "detail": f"applied cleanly to {sdb}"})
    except Exception as exc:
        msg = str(exc)
        checks.append({"id": "V1_apply_constraints", "status": "FAIL", "detail": msg})
        errors.append(f"V1_apply_constraints: {msg}")
        res = {"seed": seed, "sha8": sha8(seed), "date": date, "verdict": "FAIL", "errors": errors, "warnings": warnings, "checks": checks}
        if json_out:
            json.dump(res, open(json_out, "w", encoding="utf-8"), indent=2)
        print(f"VERIFY SEED: FAIL ({len(errors)} errors)\n  " + "\n  ".join(errors))
        return 1

    # V2: Repaste guard (re-running the seed must abort on its guard)
    r2 = subprocess.run(psql_cmd(sdb, ["-v", "ON_ERROR_STOP=1", "-f", seed]), capture_output=True, text=True)
    if r2.returncode == 0:
        msg = "seed applied a second time without aborting; every BEGIN...COMMIT block needs a repaste guard"
        checks.append({"id": "V2_repaste_guard", "status": "FAIL", "detail": msg})
        errors.append(f"V2_repaste_guard: {msg}")
    else:
        checks.append({"id": "V2_repaste_guard", "status": "PASS", "detail": "repaste refused by guard"})

    # V3: Service counters (Slack reply_count & num_members, Gmail user totals, Linear issue_number ordering)
    c_errs = []
    if psql(sdb, "SELECT to_regclass('slack.slack_messages') IS NOT NULL").strip() == "t":
        bad_rc = psql(sdb, """
            SELECT p.id || ': reply_count=' || p.reply_count || ' vs actual=' || count(c.id)
            FROM slack.slack_messages p
            JOIN slack.slack_messages c ON c.thread_parent_id = p.id
            GROUP BY p.id, p.reply_count
            HAVING p.reply_count <> count(c.id)
            LIMIT 5
        """).strip()
        if bad_rc:
            c_errs.append("Slack reply_count mismatch: " + "; ".join(bad_rc.splitlines()))
    if psql(sdb, "SELECT to_regclass('slack.slack_channels') IS NOT NULL").strip() == "t":
        # Check only channels that differ between base and seeded_db
        base_ch = {r["id"]: r for r in run_sql("SELECT id, num_members::text AS nm, members_json FROM slack.slack_channels", date)}
        seed_ch = run_sql("SELECT id, num_members::text AS nm, members_json, jsonb_array_length(members_json::jsonb)::text AS actual FROM slack.slack_channels", date, seed=seed)
        for ch in seed_ch:
            if base_ch.get(ch["id"]) != {"id": ch["id"], "nm": ch["nm"], "members_json": ch["members_json"]}:
                if ch["nm"] != ch["actual"]:
                    c_errs.append(f"Slack channel {ch['id']} num_members={ch['nm']} vs jsonb length={ch['actual']}")
    if psql(sdb, "SELECT to_regclass('gmail.gmail_users') IS NOT NULL").strip() == "t":
        base_gu = {r["email_address"]: r for r in run_sql("SELECT email_address, messages_total::text AS mt, threads_total::text AS tt FROM gmail.gmail_users", date)}
        seed_gu = run_sql("""
            SELECT u.email_address, u.messages_total::text AS mt, u.threads_total::text AS tt,
                   (SELECT count(*)::text FROM gmail.gmail_messages m WHERE m.user_email = u.email_address) AS act_m,
                   (SELECT count(*)::text FROM gmail.gmail_threads t WHERE t.user_email = u.email_address) AS act_t
            FROM gmail.gmail_users u
        """, date, seed=seed)
        # Compare what the seed moves: the counter must move by as many messages and threads as the seed adds. The local
        # dump can hold a mailbox one row short of the platform export (task 016: Vincent Parker, 1,366 rows here against
        # 1,367 in the export and in messages_total), so an absolute "counter = rows" test pushes the seed off the
        # platform's count; the platform /injection review (task 016 run 1, C-1) checks the delta.
        base_rows = {r["email_address"]: r for r in run_sql("""
            SELECT u.email_address,
                   (SELECT count(*)::text FROM gmail.gmail_messages m WHERE m.user_email = u.email_address) AS act_m,
                   (SELECT count(*)::text FROM gmail.gmail_threads t WHERE t.user_email = u.email_address) AS act_t
            FROM gmail.gmail_users u""", date)}
        for u_row in seed_gu:
            em = u_row["email_address"]
            b, br = base_gu.get(em), base_rows.get(em)
            touched = b != {"email_address": em, "mt": u_row["mt"], "tt": u_row["tt"]} or \
                (br and (br["act_m"], br["act_t"]) != (u_row["act_m"], u_row["act_t"]))
            if not touched:
                continue
            if not b or not br:
                if u_row["mt"] != u_row["act_m"] or u_row["tt"] != u_row["act_t"]:
                    c_errs.append(f"Gmail user {em} counters ({u_row['mt']}/{u_row['tt']}) != actual ({u_row['act_m']}/{u_row['act_t']})")
                continue
            dm, dt = int(u_row["mt"]) - int(b["mt"]), int(u_row["tt"]) - int(b["tt"])
            rm, rt = int(u_row["act_m"]) - int(br["act_m"]), int(u_row["act_t"]) - int(br["act_t"])
            if (dm, dt) != (rm, rt):
                c_errs.append(f"Gmail user {em} counters moved +{dm}/+{dt} but the seed adds {rm} messages / {rt} threads "
                              f"(base {b['mt']}/{b['tt']}, rows {br['act_m']}/{br['act_t']})")
    if c_errs:
        checks.append({"id": "V3_service_counters", "status": "FAIL", "detail": "; ".join(c_errs)})
        errors.extend(f"V3_service_counters: {e}" for e in c_errs)
    else:
        checks.append({"id": "V3_service_counters", "status": "PASS", "detail": "all touched counters match actual rows"})

    # V4: Clock sanity on newly inserted rows
    t_errs = []
    for t_spec in (u.get("core") or {}).get("timestamp_columns") or []:
        tbl = f"{t_spec['schema']}.{t_spec['table']}"
        col = t_spec["col"]
        if psql(sdb, f"SELECT to_regclass('{tbl}') IS NOT NULL").strip() == "t":
            fut = psql(sdb, f"SELECT count(*) FROM {tbl} WHERE {col}::timestamptz > '{clock_utc}'::timestamptz").strip()
            base_fut = psql(base, f"SELECT count(*) FROM {tbl} WHERE {col}::timestamptz > '{clock_utc}'::timestamptz").strip()
            if int(fut or 0) > int(base_fut or 0):
                t_errs.append(f"{tbl}.{col} has {int(fut) - int(base_fut)} new row(s) after clock {clock_utc}")
    if t_errs:
        checks.append({"id": "V4_clock_bounds", "status": "FAIL", "detail": "; ".join(t_errs)})
        errors.extend(f"V4_clock_bounds: {e}" for e in t_errs)
    else:
        checks.append({"id": "V4_clock_bounds", "status": "PASS", "detail": f"all new timestamps <= {clock_utc}"})

    # V5: Inbound Base-Text Literal Scan & Known Data Issues (SC-26 etc.)
    sql_text = open(seed, encoding="utf-8", errors="replace").read()
    candidate_keys = sorted(set(re.findall(r"\b(?:ENG|ZOM|ART|DES|EPI)-\d+\b", sql_text)))
    new_keys = []
    if candidate_keys and psql(base, "SELECT to_regclass('linear.linear_issues') IS NOT NULL").strip() == "t":
        in_list = ", ".join(sh(k) for k in candidate_keys)
        existing_in_base = set(psql(base, f"SELECT id FROM linear.linear_issues WHERE id IN ({in_list})").split())
        in_seeded = set(psql(sdb, f"SELECT id FROM linear.linear_issues WHERE id IN ({in_list})").split())
        new_keys = sorted(in_seeded - existing_in_base)
    else:
        new_keys = candidate_keys

    kdi_errs = []
    for rule in ki.get("forbidden_linear_key_ranges") or []:
        prefix = rule["team_key"] + "-"
        for k in new_keys:
            if k.startswith(prefix) and int(k.split("-")[1]) >= int(rule["min_number"]):
                kdi_errs.append(f"{k} violates {rule['code']}: {rule['reason']}")

    if new_keys:
        pat = "(" + "|".join(re.escape(k) for k in new_keys) + ")"
        for scan in (u.get("core") or {}).get("text_scan_columns") or [
            {"schema": "slack", "table": "slack_messages", "id_col": "id", "text_col": "text"}
        ]:
            tbl = f"{scan['schema']}.{scan['table']}"
            if psql(base, f"SELECT to_regclass('{tbl}') IS NOT NULL").strip() == "t":
                hits = psql(base, f"""
                    SELECT {scan['id_col']} || ': ' || substring({scan['text_col']} from '{pat}')
                    FROM {tbl}
                    WHERE {scan['text_col']} ~ '{pat}'
                    LIMIT 10
                """).strip()
                if hits:
                    n_hits = len(hits.splitlines())
                    kdi_errs.append(f"new key collision in base {tbl} ({n_hits} hit(s)): " + "; ".join(hits.splitlines()[:3]))

    if kdi_errs:
        checks.append({"id": "V5_inbound_collisions_and_kdi", "status": "FAIL", "detail": "; ".join(kdi_errs)})
        errors.extend(f"V5_inbound_collisions_and_kdi: {e}" for e in kdi_errs)
    else:
        checks.append({"id": "V5_inbound_collisions_and_kdi", "status": "PASS", "detail": f"checked {len(new_keys)} new key(s) against base text and KDI rules"})

    # V6: Sender-domain camouflage scan on newly inserted Gmail messages
    cam_warns = []
    if psql(sdb, "SELECT to_regclass('gmail.gmail_messages') IS NOT NULL").strip() == "t":
        new_mails = psql(sdb, f"""
            SELECT m.id, m.user_email, m.from_email, m.subject
            FROM gmail.gmail_messages m
            WHERE m.user_email <> m.from_email
              AND NOT EXISTS (SELECT 1 FROM dblink('dbname={base}', 'SELECT id FROM gmail.gmail_messages') AS b(id text) WHERE b.id = m.id)
        """, check=False).strip()
        if not new_mails:
            # Fallback without dblink: diff IDs in python
            base_mids = set(psql(base, "SELECT id FROM gmail.gmail_messages").splitlines())
            seed_rows = run_sql("SELECT id, user_email, from_email, subject FROM gmail.gmail_messages WHERE user_email <> from_email", date, seed=seed)
            inserted_mails = [r for r in seed_rows if r["id"] not in base_mids]
        else:
            inserted_mails = []
        for m_row in inserted_mails:
            dom_m = re.search(r"@([A-Za-z0-9._-]+)>?$", m_row["id"]) or re.search(r"@([A-Za-z0-9._-]+)$", m_row["from_email"] or "")
            if not dom_m:
                continue
            dom = dom_m.group(1)
            u_em = m_row["user_email"]
            digest_cnt = int(psql(base, f"""
                SELECT count(*) FROM gmail.gmail_messages
                WHERE user_email = {sh(u_em)}
                  AND (id LIKE '%@' || {sh(dom)} || '>' OR from_email LIKE '%@' || {sh(dom)})
                  AND (subject ILIKE '%Trending stability issues%' OR subject ILIKE '%Crashlytics%' OR subject ILIKE '%Security alert%')
            """).strip() or 0)
            thresh = ((u.get("adapters") or {}).get("gmail") or {}).get("camouflage_digest_threshold", 20)
            if digest_cnt >= thresh:
                cam_warns.append(f"injected mail {m_row['subject']!r} to {u_em} uses domain @{dom} which has {digest_cnt} base digest/alert mails (camouflage risk)")

    if cam_warns:
        st = "FAIL" if strict_camouflage else "WARN"
        checks.append({"id": "V6_sender_camouflage", "status": st, "detail": "; ".join(cam_warns)})
        if strict_camouflage:
            errors.extend(f"V6_sender_camouflage: {w}" for w in cam_warns)
        else:
            warnings.extend(f"V6_sender_camouflage: {w}" for w in cam_warns)
    else:
        checks.append({"id": "V6_sender_camouflage", "status": "PASS", "detail": "0 camouflaged sender domains"})

    # V7: Drive unreadable check (native Google Sheets with 0 bytes, Docs missing gdocs.docs_documents row or # heading prefix)
    v7_errs = []
    if re.search(r"application/vnd\.google-apps\.spreadsheet", sql_text, re.I):
        v7_errs.append("seed inserts native Google Sheet (application/vnd.google-apps.spreadsheet) which has 0 bytes and fails portal drive_unreadable (use Google Docs instead)")
    if psql(sdb, "SELECT to_regclass('gdrive.drive_files') IS NOT NULL AND to_regclass('gdocs.docs_documents') IS NOT NULL").strip() == "t":
        base_fids = set(psql(base, "SELECT id FROM gdrive.drive_files").splitlines())
        seed_frows = run_sql("SELECT id, name, mime_type, content_text FROM gdrive.drive_files", date, seed=seed)
        seed_docs = {r["drive_file_id"]: r for r in run_sql("SELECT document_id, drive_file_id, title, body_text, style_runs_json FROM gdocs.docs_documents", date, seed=seed)}
        for f_row in seed_frows:
            if f_row["id"] in base_fids:
                continue
            if f_row["mime_type"] == "application/vnd.google-apps.document":
                d_row = seed_docs.get(f_row["id"])
                if not d_row:
                    v7_errs.append(f"Drive Doc {f_row['id']} ({f_row['name']!r}) has no matching row in gdocs.docs_documents (fails drive_unreadable)")
                else:
                    ct = (f_row.get("content_text") or "").strip()
                    bt = (d_row.get("body_text") or "").strip()
                    if "HEADING_1" in str(d_row.get("style_runs_json") or "") and not ct.startswith("# "):
                        v7_errs.append(f"Drive Doc {f_row['id']} uses HEADING_1 in gdocs.docs_documents but drive_files.content_text does not start with '# '")
                    if ct == bt and ct:
                        warnings.append(f"V7_drive_docs: {f_row['id']} has identical drive_files.content_text and gdocs.body_text (base docs differ)")
    if v7_errs:
        checks.append({"id": "V7_drive_readability", "status": "FAIL", "detail": "; ".join(v7_errs)})
        errors.extend(f"V7_drive_readability: {e}" for e in v7_errs)
    else:
        checks.append({"id": "V7_drive_readability", "status": "PASS", "detail": "all seeded Drive/Docs rows readable"})

    # V8: Persona ACL Reachability & Voice Consistency (checks decoded DB text + Slack channel membership + GCal ACL)
    v8_errs = []
    # Check decoded Slack/Gmail text in seeded DB so SQL doubled apostrophes ('') never evade regexes
    if psql(sdb, "SELECT to_regclass('slack.slack_messages') IS NOT NULL").strip() == "t":
        cal_acl_hits = psql(sdb, r"""
            SELECT id || ': ' || left(text, 120) FROM slack.slack_messages
            WHERE text ~* '(already on their calendar|haven.t declined|their calendar is set to)'
            LIMIT 5
        """).strip()
        if cal_acl_hits:
            v8_errs.append("seeded Slack text requires reading other people's private calendars/response status (violates pkg/references/persona/acl.md:40): " + "; ".join(cal_acl_hits.splitlines()))
        voice_hits = psql(sdb, r"""
            SELECT id FROM slack.slack_messages WHERE text ~* '\meline saglik\M' LIMIT 5
        """).strip()
        if voice_hits:
            v8_errs.append("seeded Slack text uses 'eline saglik' instead of base Leonard's 'ellerine saglik' (17/17 in base)")
        # Verify sender membership on all seeded Slack messages
        bad_sender_mem = psql(sdb, """
            SELECT m.id || ' in ' || m.channel_id || ' sender=' || m.user_id
            FROM slack.slack_messages m
            JOIN slack.slack_channels c ON c.id = m.channel_id
            WHERE NOT (c.members_json::jsonb ? m.user_id)
              AND m.id NOT IN (SELECT id FROM slack.slack_messages WHERE created_at < '2025-01-01'::timestamptz)
            LIMIT 5
        """).strip()
        base_bad_sender = psql(base, """
            SELECT m.id || ' in ' || m.channel_id || ' sender=' || m.user_id
            FROM slack.slack_messages m
            JOIN slack.slack_channels c ON c.id = m.channel_id
            WHERE NOT (c.members_json::jsonb ? m.user_id)
              AND m.id NOT IN (SELECT id FROM slack.slack_messages WHERE created_at < '2025-01-01'::timestamptz)
            LIMIT 5
        """).strip()
        new_bad_senders = set(bad_sender_mem.splitlines()) - set(base_bad_sender.splitlines())
        if new_bad_senders:
            v8_errs.append("seeded Slack message sender not in channel members_json: " + "; ".join(sorted(new_bad_senders)))
    if v8_errs:
        checks.append({"id": "V8_acl_and_voice_lint", "status": "FAIL", "detail": "; ".join(v8_errs)})
        errors.extend(f"V8_acl_and_voice_lint: {e}" for e in v8_errs)
    else:
        checks.append({"id": "V8_acl_and_voice_lint", "status": "PASS", "detail": "0 calendar ACL, sender membership, or voice lint errors"})

    # V10-V14: coherence classes the local /injection and /prompt dry runs caught on task 016 while V1-V9 passed
    # (OC-109): thread fields, a cancelled meeting the base shows as held, notice copies, sender presence and hours,
    # Slack file ids. Each compares the seeded rows (ids not in the base) with the base's own pattern.
    for cid, status, detail in coherence_checks(base, sdb):
        checks.append({"id": cid, "status": status, "detail": detail})
        if status == "FAIL":
            errors.append(f"{cid}: {detail}")

    # Upload paths rewrite raw CR (and some rewrite tabs), so the platform loads different bytes than this check
    # applied; a literal that needs a CR or tab must spell it as U&'\000D' / chr(13) or U&'\0009' / chr(9).
    raw = open(seed, "rb").read()
    v9_errs = []
    for byte, label in ((b"\r", "CR"), (b"\t", "TAB")):
        n = raw.count(byte)
        if n:
            lines = sorted({raw.count(b"\n", 0, i) + 1 for i in range(len(raw)) if raw[i:i + 1] == byte})
            v9_errs.append(f"{n} raw {label} byte(s) at line(s) {', '.join(map(str, lines[:10]))}")
    if v9_errs:
        checks.append({"id": "V9_raw_control_bytes", "status": "FAIL", "detail": "; ".join(v9_errs)})
        errors.extend(f"V9_raw_control_bytes: {e}" for e in v9_errs)
    else:
        checks.append({"id": "V9_raw_control_bytes", "status": "PASS", "detail": "0 raw CR or TAB bytes"})

    elapsed = round(time.time() - t0, 2)
    verdict_str = "FAIL" if errors else "PASS"
    res = {
        "seed": seed,
        "sha8": sha8(seed),
        "date": date,
        "elapsed_s": elapsed,
        "verdict": verdict_str,
        "errors": errors,
        "warnings": warnings,
        "checks": checks,
    }
    if json_out:
        json.dump(res, open(json_out, "w", encoding="utf-8"), indent=2)
    print(f"VERIFY SEED: {verdict_str} ({elapsed}s, {len(errors)} errors, {len(warnings)} warnings)")
    for c_item in checks:
        print(f"  {c_item['status']:4} {c_item['id']}: {c_item['detail']}")
    return 1 if errors else 0


def self_test():
    if not pg_bin():
        print("self-test: SKIP (PostgreSQL 16 not installed)")
        return 0
    global HOME
    keep = HOME
    HOME = tempfile.mkdtemp(prefix="hg_localdb_test_")
    try:
        globals()["PORT"] = PORT + 1
        dump = os.path.join(HOME, "tiny.sql")
        open(dump, "w").write(
            "ALTER TABLE ONLY slack.slack_messages DROP CONSTRAINT nope;\nCREATE SCHEMA slack;\nCREATE SCHEMA snowflake;\n"
            "CREATE SCHEMA gdrive;\nCREATE TABLE slack.slack_messages (id text PRIMARY KEY, ts text, text text, "
            "reply_count integer);\nCREATE TABLE snowflake.big (x integer);\nCREATE TABLE gdrive._files (path text);\n"
            "CREATE TABLE gdrive.drive_files (id text);\n"
            "COPY gdrive.drive_files (id) FROM stdin;\nf1\nf2\n\\.\n"
            "CREATE TABLE public._changelog (id integer, \"timestamp\" text, schema_name text, table_name text, "
            "operation text, row_id text, summary text, changed_fields text);\n"
            "COPY slack.slack_messages (id, ts, text, reply_count) FROM stdin;\n"
            "a\t1.0\troot\t1\nb\t2.0\tseeded reply\t0\nc\t3.0\t\\N\t0\n\\.\n"
            "COPY snowflake.big (x) FROM stdin;\n1\n2\n\\.\nCOPY gdrive._files (path) FROM stdin;\np\n\\.\n"
            "COPY public._changelog (id, \"timestamp\", schema_name, table_name, operation, row_id, summary, "
            "changed_fields) FROM stdin;\n1\tt\tslack\tslack_messages\tINSERT\tb\tInserted\t\\N\n"
            "2\tt\tslack\tslack_messages\tUPDATE\ta\treply_count: '0' -> '1'\t{\"reply_count\": {\"new\": 1, \"old\": 0}}\n\\.\n")
        load(dump, "1999-01-01")
        rows = run_sql("SELECT 'a_control' AS sec, id AS k, text AS v, reply_count::text AS rc FROM slack.slack_messages "
                       "ORDER BY id", "1999-01-01")
        assert rows == [{"sec": "a_control", "k": "a", "v": "root", "rc": "0"},
                        {"sec": "a_control", "k": "c", "v": None, "rc": "0"}], rows
        db = config()["dbs"]["1999-01-01"]["db"]
        assert psql(db, "SELECT to_regclass('snowflake.big') IS NULL AND to_regclass('gdrive._files') IS NULL").strip() == "t"
        assert psql(db, "SELECT count(*) FROM gdrive.drive_files").strip() == "2", "a *_files metadata table was skipped"
        assert config()["dbs"]["1999-01-01"]["changelog_rows_stripped"] == 2
        q = os.path.join(HOME, "q.sql")
        open(q, "w").write("SELECT id AS k FROM slack.slack_messages ORDER BY id;\n")
        saved = os.path.join(HOME, "q.saved.json")
        json.dump([{"k": "a"}, {"k": "c"}], open(saved, "w"))
        assert compare(q, saved, "1999-01-01") == 0
        par = os.path.join(HOME, "q.saved.parity.txt")
        assert "PARITY PASS" in open(par).read(), "compare saves its verdict for stage gate 1.3"
        json.dump([{"k": "a"}, {"k": "b"}], open(saved, "w"))
        assert compare(q, saved, "1999-01-01") == 1
        assert "PARITY FAIL" in open(par).read() and "PARITY PASS" not in open(par).read()
        run([q], "1999-01-01")
        assert json.load(open(os.path.join(HOME, "q.result.json"))) == [{"k": "a"}, {"k": "c"}]
        try:
            run([q], "1999-01-01")
            raise AssertionError("overwrote a saved result")
        except SystemExit as e:
            assert "never overwrite" in str(e)
        print("self-test: PASS")
        return 0
    finally:
        stop()
        shutil.rmtree(HOME, ignore_errors=True)
        HOME = keep


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd")
    p = sub.add_parser("load")
    p.add_argument("dump")
    p.add_argument("--date", required=True)
    p.add_argument("--keep-seed", action="store_true")
    p.add_argument("--with-files", action="store_true")
    p.add_argument("--force", action="store_true")
    p = sub.add_parser("run")
    p.add_argument("files", nargs="+")
    p.add_argument("--date", required=True)
    p.add_argument("--out")
    p.add_argument("--force", action="store_true")
    p.add_argument("--seed", help="run on a copy of the base with this seed applied (design-stage reach checks)")
    p.add_argument("--fill", help="JSON map filling the template's {{PLACEHOLDERS}}")
    p = sub.add_parser("drop-seeded")
    p.add_argument("--date", required=True)
    p = sub.add_parser("compare")
    p.add_argument("query")
    p.add_argument("saved")
    p.add_argument("--date", required=True)
    p = sub.add_parser("verify-seed")
    p.add_argument("seed")
    p.add_argument("--date", required=True)
    p.add_argument("--strict-camouflage", action="store_true")
    p.add_argument("--json-out")
    sub.add_parser("status")
    sub.add_parser("start")
    sub.add_parser("stop")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    if a.self_test:
        return self_test()
    if a.cmd == "load":
        load(a.dump, a.date, a.keep_seed, a.with_files, a.force)
    elif a.cmd == "run":
        run(a.files, a.date, a.out, a.force, a.seed, a.fill)
    elif a.cmd == "drop-seeded":
        drop_seeded(a.date)
    elif a.cmd == "compare":
        return compare(a.query, a.saved, a.date)
    elif a.cmd == "verify-seed":
        return verify_seed(a.seed, a.date, a.strict_camouflage, a.json_out)
    elif a.cmd == "status":
        status()
    elif a.cmd == "start":
        start()
        print(f"server running on port {PORT}")
    elif a.cmd == "stop":
        stop()
    else:
        ap.print_help()
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
