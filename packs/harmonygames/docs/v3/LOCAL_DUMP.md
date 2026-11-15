# Local universe dump: run the pipeline's SQL without the Explorer (user ruling 2026-10-31)

When a dump of the universe exists for the task's universe date, every read-only query (recon rounds, silence sweeps,
closing pastes, rubric-stage facts) runs on a local PostgreSQL 16 instead of being pasted into the Explorer. The rules
of the work stay the same (`ql_check.py`, kill conditions written first, every result saved as a file before it is
read); the operator round trips, the three-round limit (OC-94) and the Explorer's row and size caps go away.

## What a dump is

One dump per universe date, not per persona: it is the whole company at that date, every persona's Slack, Gmail,
Drive, Calendar, Linear, GitHub records and so on. The persona is a filter in the query, exactly as in the Explorer.

| Universe date | Dump | Covers |
|---|---|---|
| 2025-10-01 | `Data/Oct 1, 2025 (synth-cut)/agentenv_20261031_135630.sql.gz` (7.5 GB; shared outside git) | tasks on the Oct 1, 2025 clock (009 to 013) |
| 2026-02-14 | none yet | use the Explorer as before |

Checked on 2025-10-01 against the Explorer (task 013's saved results): every Explorer table and column is there (the two
full-text columns are rebuilt on load); Claire's 78 member channels and 153,666 member messages, her 923 mails (7 sent),
553 own and 5,960 invited events, 69 owned and 115 shared Drive files, 35 Docs and 1 Slides; 3,687 Linear issues; 2,475
PRs and 687 PR comments; all-time and newer token counts (`r7_2`) all equal. Persona mailboxes and Slack users exist for
every persona used so far (Claire Morgan, Martin Walsh, Arthur Blake, Douglas).

Re-running every saved Explorer query of task 013's folder (166, including the rounds reused from task 012) on the
loaded base, 2026-10-31: 130 identical, 2 identical apart from row order, 1 the Explorer could not run (its 300 s
timeout; it runs locally), 33 differ. Task 013's own rounds and pools are identical apart from two queries one row
apart (ties at a `LIMIT`); R1 persona scope is identical. The 33 are task 012 rounds saved Oct 24–27, mostly Gmail body
sweeps, silence sweeps and long Slack listings; other task 012 rounds from the same days are identical. Sampling their
differing rows (2026-11-01) found three causes, none of them data missing from the dump:
- **The Explorer then showed the live injection.** The Explorer-only rows include task 011's seeded messages (for
  example `C06DJBJL798 1753718971.917339`, which is in task 011's seed and not in the base), and the counts that are
  higher by a few (Claire's DMs, word counts, reply latencies) follow from them. An Explorer result is the base only when
  no seed is live for the account; the local database is always the base.
- **Line endings in Gmail and GitHub text.** The Explorer returns `\r\n` where the dump holds `\n`, so a regex window
  or a quoted snippet over mail bodies or PR comments can differ. Some mail text is also masked differently (one
  subject reads `[SOURCE_ORG_0001]` in the dump and `Harmony Games` in the Explorer). Which form the agent's tools show
  is unverified (no saved trajectory read those records): before a criterion quotes Gmail or GitHub text word for word,
  read it from the sandbox or a run.
- **Ties** at an `ORDER BY` or a `LIMIT` (a different message from the same day).

A new task's parity check is its own R1 paste (below), not these old results.

Not in any dump: **repo file trees and file contents** (the GitHub tables hold PRs, commits, reviews and comments, not
files) and **Slack attachment contents** (file records only). Those still come from the sandbox. The Snowflake warehouse
and stored file bodies are in the dump but are not loaded by default (the Explorer does not show them;
`--with-files` loads the file bodies).

A dump exported from a task's environment also carries that task's injection; its `public._changelog` lists every
injected change. `load` strips it, so the database is the clean base the Explorer shows (`--keep-seed` keeps it).

## One-time setup (about 35 minutes, most of it unattended)

To have a coding agent do it on a teammate's laptop, give it `docs/v3/LOCAL_DUMP_SETUP_FOR_AGENT.md`.

1. `brew install postgresql@16` (about 18 minutes).
2. Put the dump file anywhere outside the repo.
3. `python3 tools/localdb.py load "<dump.sql.gz>" --date 2025-10-01` (about 15 minutes). It creates its server and
   data under `~/.hg_localdb` (never in the repo), loads the tables, checks every table's row count against the dump,
   strips the injection, and prints `LOADED hg_2025_10_01 ...`.
4. `python3 tools/localdb.py status` shows what is loaded. `python3 tools/localdb.py --self-test` checks the tool.
5. `npm install` in `tools/seed_replay/` if not done yet: `ql_check.py --run` needs it, and `handoff_table.py` stops
   on its UNVERIFIED line.

## Per task

1. **Parity, once per persona.** Fill `docs/query_library/R1_persona_scope.sql` for the persona and paste it in the
   free Explorer (the one paste). Save the result, then
   `python3 tools/localdb.py compare <filled R1.sql> <R1.result.json> --date <date>` must print `PARITY PASS`; it
   saves the verdict beside the result as `<R1>.parity.txt`, which stage gate 1.3 reads. A FAIL is a stop: the dump
   is not the universe the task runs on.
2. **Every later query.** Write it and its README with kill conditions as before, then run
   `python3 tools/handoff_table.py <q.sql> ...`. With the dump loaded for the task's date (read from
   `task/1_assignment.md`, or `HG_UNIVERSE_DATE=YYYY-MM-DD`), it runs `ql_check.py`, runs each query locally, fills each
   `<name>.result.json`, runs `cap_check.py` on it, and prints the table with row counts. No paste. `--local off`
   forces the Explorer hand-off.
3. **Caps.** A template's own `LIMIT`s still apply, and `cap_check` still flags CUT and SHORT. Locally, raise the
   limit and run again rather than splitting into rounds.
4. **Not from the dump:** repo files and Slack attachment contents go to the sandbox turn as before. Paid portal
   commands are unchanged.

## Notes

- Results match the Explorer's format: a JSON list of row objects in the query's row order, values as text, NULL as
  null. The database matches the Explorer's settings, measured on task 013's saved results: sessions in UTC (a date
  literal such as `'2025-07-09 10:31'::timestamptz` reads as UTC), text sorted byte by byte (`LC_COLLATE C`: digits
  before symbols, capitals before small letters; `min()` on text and `string_agg(... ORDER BY ...)` follow it) and
  case rules for every letter (`LC_CTYPE en_US.UTF-8`: `lower()` folds Turkish and other non-ASCII letters).
- Rows tied on an `ORDER BY` key, or tied at a `LIMIT`, can come back in another order or as another member of the
  tie, in the Explorer as well as here; `compare` reports a pure reordering as "order differs".
- The Explorer stops a query at 300 s; the local run has no time limit.
- `python3 tools/localdb.py stop` stops the server; any command starts it again.
