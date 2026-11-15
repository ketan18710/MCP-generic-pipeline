#!/usr/bin/env python3
"""ql_check: the QL README paste rules, run mechanically on filled query templates.

Fills each template's {{PLACEHOLDERS}} from an examples file (a JSON object: file name -> {placeholder:
value}), then checks the filled text against docs/query_library/README.md "Paste rules": bytes (ERROR over
4,000, WARN over 3,900), ASCII only, longest line (ERROR over 80), no `--` and no `/* */`, no `{{` left,
one statement (no semicolon outside quotes except a final one). With --run it also executes every filled
template on a local PGlite (tools/seed_replay/node_modules) over a mock schema built from
knowledge/schema_cache.json plus a few sample rows, so a template that does not parse or names a column the
cache lacks fails here, not on the Explorer. A local run proves the SQL runs on the cached schema; it says
nothing about what the Explorer holds.

  python3 tools/ql_check.py docs/query_library/R*.sql --examples docs/query_library/R_examples.json [--run]
  python3 tools/ql_check.py --self-test
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "knowledge" / "schema_cache.json"
PGLITE = ROOT / "tools" / "seed_replay" / "node_modules"
MAX_BYTES, WARN_BYTES, MAX_LINE = 4000, 3900, 80
TOKEN = re.compile(r"\{\{([A-Z0-9_]+)\}\}")


def fill(sql: str, values: dict) -> tuple[str, list[str]]:
    missing = sorted({t for t in TOKEN.findall(sql) if t not in values})
    return TOKEN.sub(lambda m: str(values.get(m.group(1), m.group(0))), sql), missing


def semicolons_outside_quotes(sql: str) -> list[int]:
    out, i, n = [], 0, len(sql)
    while i < n:
        c = sql[i]
        if c == "'":
            j = i + 1
            while j < n:
                if sql[j] == "'":
                    if sql[j + 1:j + 2] == "'":
                        j += 2
                        continue
                    break
                j += 1
            i = j
        elif c == '"':
            i = sql.find('"', i + 1)
            if i < 0:
                break
        elif c == ";":
            out.append(i)
        i += 1
    return out


def check_text(name: str, sql: str) -> list[str]:
    msgs = []
    size = len(sql.encode("utf-8"))
    if size > MAX_BYTES:
        msgs.append(f"ERROR {name}: {size} bytes, over {MAX_BYTES}")
    elif size > WARN_BYTES:
        msgs.append(f"WARN {name}: {size} bytes, over {WARN_BYTES}")
    bad = [i + 1 for i, line in enumerate(sql.splitlines()) if any(ord(ch) > 126 or (ord(ch) < 32 and ch != "\t")
                                                                   for ch in line)]
    if bad:
        msgs.append(f"ERROR {name}: non-ASCII on lines {bad[:5]}")
    longest = max((len(line) for line in sql.splitlines()), default=0)
    if longest > MAX_LINE:
        msgs.append(f"ERROR {name}: longest line {longest}, over {MAX_LINE}")
    if "--" in sql:
        msgs.append(f"ERROR {name}: contains '--'")
    if "/*" in sql:
        msgs.append(f"ERROR {name}: contains '/*'")
    if "{{" in sql:
        msgs.append(f"ERROR {name}: unfilled placeholder")
    semis = semicolons_outside_quotes(sql)
    stripped = sql.rstrip()
    if len(semis) > 1 or (semis and semis[0] != len(stripped) - 1):
        msgs.append(f"ERROR {name}: more than one statement")
    return msgs


def summary(name: str, sql: str) -> str:
    return (f"{name}: {len(sql.encode('utf-8'))} bytes, longest line "
            f"{max((len(x) for x in sql.splitlines()), default=0)}")


# --------------------------------------------------------------------------- local run on PGlite

def pg_type(t: str) -> str:
    t = t.rstrip("!")
    return {"character varying": "varchar", "timestamp with time zone": "timestamptz",
            "double precision": "float8", "USER-DEFINED": "text", "ARRAY": "text"}.get(t, t)


def mock_schema(cache: dict) -> str:
    out = []
    for schema in sorted({k.split(".")[0] for k in cache["columns"]}):
        out.append(f'CREATE SCHEMA IF NOT EXISTS "{schema}";')
    for table, cols in sorted(cache["columns"].items()):
        if not isinstance(cols, list):
            continue
        schema, name = table.split(".", 1)
        defs = []
        for col in cols:
            cname, _, ctype = col.partition(":")
            defs.append(f'"{cname}" {pg_type(ctype)}')
        out.append(f'CREATE TABLE "{schema}"."{name}" ({", ".join(defs)});')
    return "\n".join(out)


SAMPLE = """
SET TimeZone = 'UTC';
INSERT INTO slack.slack_users (id, name, real_name, display_name, email, is_bot, is_admin, deleted, timezone)
VALUES ('U1', 'ann', 'Ann Lee', 'ann', 'ann.lee@x.co', false, false, false, 'America/Los_Angeles'),
       ('U2', 'bob', 'Bob Ray', 'bob', 'bob.ray@x.co', false, false, false, 'America/Los_Angeles');
INSERT INTO slack.slack_channels (id, name, is_channel, is_private, is_im, is_mpim, is_archived, is_general,
  num_members, created_ts, members_json)
VALUES ('C1', 'proj', true, false, false, false, false, false, 2, 0, '["U1", "U2"]'),
       ('D1', NULL, false, true, true, false, false, false, 2, 0, '["U1","U2"]');
INSERT INTO slack.slack_messages (id, ts, channel_id, type, user_id, text, thread_parent_id, reply_count,
  reply_users_count, is_activity_message, reactions_json, files_json, attachments_json, created_at,
  metadata_json)
VALUES ('m1', '1767225600.000009', 'C1', 'message', 'U1', 'kickoff for the build', NULL, 3, 2, false, '[]',
        '[]', '[]', '2026-01-01T00:00:00Z', '{}'),
       ('m2', '1767312000.000009', 'C1', 'message', 'U2', 'fixed, done', 'm1', 0, 0, false, '[]', '[]', '[]',
        '2026-01-02T00:00:00Z', '{}'),
       ('m3', '1769904000.000009', 'C1', 'message', 'U1', 'actually 3.62 mb now', 'm1', 0, 0, false, '[]',
        '[]', '[]', '2026-02-01T00:00:00Z', '{}'),
       ('m4', '1769990400.000009', 'D1', 'message', 'U2', 'ok ill check the build', NULL, 0, 0, false, '[]',
        '[]', '[]', '2026-02-02T00:00:00Z', '{}');
INSERT INTO gmail.gmail_messages (id, thread_id, user_email, date, subject, from_email, from_name, to_json,
  body_text)
VALUES ('g1', 't1', 'ann@x.co', '2026-01-05T10:00:00Z', 'build size', 'bob.ray@x.co', 'Bob',
        '["ann.lee@x.co"]', 'the build is 3.96 mb');
INSERT INTO linear.linear_users (id, email, name, is_active, created_at, updated_at)
VALUES ('L1', 'ann.lee@x.co', 'Ann Lee', true, '2025-01-01', '2025-01-01'),
       ('L2', 'bob.ray@x.co', 'Bob Ray', true, '2025-01-01', '2025-01-01');
INSERT INTO linear.linear_teams (id, name, key, is_archived, created_at, updated_at, issue_counter)
VALUES ('T1', 'Eng', 'ENG', false, '2025-01-01', '2025-01-01', 2);
INSERT INTO linear.linear_issues (id, team_id, assignee_id, identifier, number, title, description, priority,
  labels_json, links_json, relations_json, state_history_json, is_archived, created_at, updated_at)
VALUES ('i1', 'T1', 'L2', 'ENG-2', 2, 'Build size', 'size is 3.62 mb', 0, '[]', '[]', '[]', '[]', false,
        '2026-01-01T00:00:00Z', '2026-01-03T00:00:00Z');
INSERT INTO gdrive.drive_files (id, name, mime_type, owner_email, shared_with_emails_json, visibility,
  modified_time, content_text, parents_json)
VALUES ('fold1', 'Handoff', 'application/vnd.google-apps.folder', 'bob.ray@x.co', '["ann.lee@x.co"]',
        'private', '2026-01-01T00:00:00Z', NULL, '[]'),
       ('f1', 'notes', 'application/vnd.google-apps.document', 'bob.ray@x.co', '["ann.lee@x.co"]',
        'private', '2026-01-02T00:00:00Z', 'build 3.62 mb', '["fold1"]');
INSERT INTO gcal.gcal_calendars (calendar_id, summary, owner_email) VALUES ('cal1', 'Ann', 'ann.lee@x.co');
INSERT INTO gcal.gcal_events (event_id, calendar_id, summary, description, start_ts, organizer_email,
  attendees_json, ical_uid)
VALUES ('e1', 'cal1', 'build check', 'phone check of the 3.62 mb build', '2026-02-10T21:15:00Z',
        'bob.ray@x.co', '[{"email": "ann.lee@x.co"}]', 'abc@hg4');
INSERT INTO github.github_users (login, name, email) VALUES ('bobr', 'Bob Ray', 'bob.ray@x.co');
INSERT INTO github.github_repositories (id, name, full_name, owner_login) VALUES ('r1', 'Game', 'hg/Game', 'hg');
INSERT INTO github.github_pull_requests (id, repo_id, number, title, author_login, body, created_at, updated_at)
VALUES ('pr1', 'r1', 7, 'Build size', 'bobr', 'now 3.96 mb', '2026-01-10T00:00:00Z', '2026-01-11T00:00:00Z');
INSERT INTO github.github_pr_comments (id, pr_id, author_login, body, created_at)
VALUES ('pc1', 'pr1', 'bobr', 'size check', '2026-01-11T00:00:00Z');
INSERT INTO trello.trello_boards (id, name) VALUES ('b1', 'Roadmap');
INSERT INTO trello.trello_cards (id, name, "idBoard", "idList", "desc", closed, "dateLastActivity")
VALUES ('c1', 'Build', 'b1', 'l1', 'ship the 3.62 mb build', false, '2026-01-20T00:00:00Z');
INSERT INTO trello.trello_actions (id, type, date, "idMemberCreator", "idBoard", "idCard", data_json)
VALUES ('a1', 'commentCard', '2026-01-21T00:00:00Z', 'tm1', 'b1', 'c1', '{"text": "build ok"}');
INSERT INTO trello.trello_members (id, username, "fullName") VALUES ('tm1', 'ann', 'Ann Lee');
INSERT INTO confluence.confluence_spaces (id, key, name, type, status, created_at, updated_at)
VALUES ('s1', 'GD', 'Game design', 'global', 'current', '2025-01-01', '2026-10-05');
INSERT INTO confluence.confluence_users (id, account_id, email, display_name, is_active, created_at, updated_at)
VALUES ('cu1', 'acc1', 'ann.lee@x.co', 'Ann Lee', true, '2025-01-01', '2025-01-01');
INSERT INTO confluence.confluence_pages (id, space_id, title, body, body_format, status, version, author_id,
  created_at, updated_at)
VALUES ('pg1', 's1', 'GDD', 'the build is 3.96 mb', 'storage', 'current', 2, 'acc1', '2025-12-15',
        '2026-02-05T00:00:00Z');
INSERT INTO contacts.contacts (contact_id, first_name, last_name, email, status, job, updated_at)
VALUES ('k1', 'Ann', 'Lee', 'ann.lee@x.co', 'active', 'Artist', '2025-06-01T00:00:00Z');
"""

RUNNER = r"""
const { PGlite } = require(process.argv[2]);
const fs = require('fs');
(async () => {
  const db = new PGlite();
  await db.exec(fs.readFileSync(process.argv[3], 'utf8'));
  const jobs = JSON.parse(fs.readFileSync(process.argv[4], 'utf8'));
  let bad = 0;
  for (const [name, sql] of jobs) {
    try {
      const r = await db.query(sql);
      console.log(`RUN ok ${name}: ${r.rows.length} rows`);
      if (process.argv[5] === 'show') for (const row of r.rows) console.log('   ', JSON.stringify(row));
    } catch (e) {
      bad++;
      console.log(`RUN ERROR ${name}: ${e.message}`);
    }
  }
  process.exit(bad ? 1 : 0);
})();
"""


def run_local(jobs: list[tuple[str, str]], show: bool = False) -> int:
    pkg = PGLITE / "@electric-sql" / "pglite"
    if not pkg.exists():
        print("UNVERIFIED: PGlite not installed (npm install in tools/seed_replay); --run skipped")
        return 2
    cache = json.loads(CACHE.read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory() as tmp:
        schema = Path(tmp) / "schema.sql"
        schema.write_text(mock_schema(cache) + "\n" + SAMPLE, encoding="utf-8")
        jobs_file = Path(tmp) / "jobs.json"
        jobs_file.write_text(json.dumps(jobs), encoding="utf-8")
        runner = Path(tmp) / "run.js"
        runner.write_text(RUNNER, encoding="utf-8")
        proc = subprocess.run(["node", str(runner), str(pkg), str(schema), str(jobs_file)]
                              + (["show"] if show else []),
                              capture_output=True, text=True)
        print(proc.stdout.rstrip())
        if proc.stderr.strip():
            print(proc.stderr.strip()[:2000])
        return proc.returncode


def self_test() -> int:
    ok = True
    good = "SELECT 'a' AS sec, 'b' AS k, 'c;d' AS v\nFROM x;\n"
    ok &= check_text("good", good) == []
    ok &= any("statement" in m for m in check_text("two", "SELECT 1; SELECT 2;"))
    ok &= any("'--'" in m for m in check_text("dash", "SELECT 1 -- x"))
    ok &= any("longest line" in m for m in check_text("long", "SELECT " + "x" * 90))
    ok &= any("non-ASCII" in m for m in check_text("uni", "SELECT '\u2014'"))
    filled, missing = fill("SELECT '{{A}}', {{B}}", {"A": "x"})
    ok &= filled == "SELECT 'x', {{B}}" and missing == ["B"]
    print("ql_check self-test:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="*")
    ap.add_argument("--examples", help="JSON: file name -> {placeholder: value}")
    ap.add_argument("--run", action="store_true", help="also execute on a local PGlite mock schema")
    ap.add_argument("--run-examples", help="JSON overrides used only for --run (values matching the "
                    "built-in sample rows, so branches return rows); falls back to --examples")
    ap.add_argument("--show", action="store_true", help="with --run, print every returned row")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    if a.self_test:
        return self_test()
    examples = json.loads(Path(a.examples).read_text(encoding="utf-8")) if a.examples else {}
    run_examples = json.loads(Path(a.run_examples).read_text(encoding="utf-8")) if a.run_examples else {}
    errors, jobs = 0, []
    for f in a.files:
        path = Path(f)
        raw = path.read_text(encoding="utf-8")
        for m in check_text(path.name + " (raw)", raw):
            if "unfilled placeholder" not in m and "bytes" not in m:
                print(m)
                errors += m.startswith("ERROR")
        filled, missing = fill(raw, examples.get(path.name, {}))
        if missing:
            print(f"ERROR {path.name}: no example value for {missing}")
            errors += 1
            continue
        msgs = check_text(path.name, filled)
        for m in msgs:
            print(m)
        errors += sum(m.startswith("ERROR") for m in msgs)
        print("OK " if not any(m.startswith("ERROR") for m in msgs) else "BAD", summary(path.name, filled))
        if run_examples:
            filled, _ = fill(raw, {**examples.get(path.name, {}), **run_examples.get(path.name, {}),
                                   **run_examples.get("*", {})})
        jobs.append((path.name, filled))
    rc = 1 if errors else 0
    if a.run and jobs:
        rc = max(rc, run_local(jobs, a.show))
    return rc


if __name__ == "__main__":
    sys.exit(main())
