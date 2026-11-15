# seed_replay

Replays a seed SQL file block by block on a local, in-memory Postgres (PGlite) and reports what each
block changed. No eval executes the SQL (retro raw D16), so this is the only place a seed runs before
the live paste. It found L1_003's environment pollution and its unsafe block 16
(`docs/retro/2026-10-06_owen_review_retro.md` sections 3 and 5; raw E6, E17, E19, E20).

## Install

Tested with Node 26.8 (PGlite declares no engine requirement). Inside this folder:

    cd tools/seed_replay && npm install

That installs `@electric-sql/pglite` 0.5.8, the version the L1_003 scripts used, into
`tools/seed_replay/node_modules/` (ignored by git). To reuse an existing install instead, point
`NODE_PATH` at its `node_modules` folder.

## The base snapshot

The harness does not hold base data. `--base` names one or more files, loaded in order before any seed:

- a `.sql` file, executed as written;
- a `.js` file in the originals' format: its template literals `const schema = \`...\`;` and
  `const base = \`...\`;` are executed, in file order.

The L1_003 base is a hand-built mock, not an export of the platform universe:
`tools/seed_replay/examples/l1_003_base.js` (copied from the review's `dryrun_injection.js`). Its `schema` holds the task's tables,
with the columns, keys, foreign keys and the generated Gmail `body_text_fts` taken from the saved
Explorer reads (`information_schema.columns`, `pg_attribute`, the constraint reads such as
`Archive/review_L1_003_owen-llc-attribution/queries/r3_3_constraints_finance.result.json`). Its `base` holds the few base rows the seed
refers to: users, channels, calendars, the Linear team and its counter, Snowflake fixtures. The final
replays added two more base facts, kept in `examples/l1_003_base_extra.sql`. The L1_003 base is
therefore:

    --base tools/seed_replay/examples/l1_003_base.js --base tools/seed_replay/examples/l1_003_base_extra.sql

For a new task, write the base the same way: one `CREATE` per table the seed touches, from the
Explorer's column and constraint reads (generated columns included); then every base row the seed
refers to by key; then one base decoy row for each `UPDATE` or `DELETE` filter, so that a filter that
also matches base data shows up here (E8, E20). Keep it small. The full universe (over 100,000 Gmail
messages) is neither needed nor wanted here.

## Usage

Run from the repo root.

    node tools/seed_replay/seed_replay.js fresh   --base B ... SEED.sql [SEED2.sql ...]
    node tools/seed_replay/seed_replay.js repaste --base B ... SEED.sql [...]
    node tools/seed_replay/seed_replay.js delta   --base B ... --seed LIVE.sql [...] DELTA.sql [...] [--expect FRESH.sql ...]
    node tools/seed_replay/seed_replay.js compare --base B ... --left A.sql [...] --right C.sql [...]
    node tools/seed_replay/seed_replay.js lint    [--clock YYYY-MM-DD] SEED.sql [SEED2.sql ...]
    node tools/seed_replay/seed_replay.js --self-test

Options: `--ignore SCHEMA.TABLE` leaves a table out of every comparison (repeatable); `--keys N` shows
up to N primary keys per changed table (default 0 for `fresh`, 3 otherwise); `--clock YYYY-MM-DD` sets
the task universe clock for `future_date` checks (default `2026-02-14`).

A seed file is cut into paste units: each `BEGIN; ... COMMIT;` block is one, numbered in file order,
and each run of statements outside a block is one "loose" unit (L1_003's author seed, pasted as a
single implicit transaction). The splitter respects quotes, `E''` strings, dollar quotes and comments.

| Mode | What it does | Exit 1 when |
|---|---|---|
| `fresh` | base, then every unit in order; per unit: OK, refused by its guard, or aborted, and the rows it changed per table; then the tables changed from base, plus the static `hg_injection_lint` checks | a unit is refused or aborts, or a static `hg_injection_lint` check FAILs |
| `repaste` | builds the fresh state, then pastes each unit again alone on that final state, inside a transaction it rolls back, so every unit sees the same state | a unit changes rows: its guard does not protect it (E6) |
| `delta` | base and the live seed, then the delta files, then the delta again; with `--expect`, compares live + delta with base + the fresh file | the delta aborts, the second paste changes rows, or the state differs from `--expect` (E19) |
| `compare` | builds both states and reports, per table, row counts and the rows added, removed or changed | the states differ |
| `lint` | runs the static `hg_injection_lint.py` / `injection.json` checks without needing a `--base` file (`future_date` / `now()`, `generated_column` `text_fts`/`body_text_fts`, `padding_comment`, `grader_language`, Linear `text_time_format`, `missing_required` `state_history_json`, `json_shape` array `[]` vs object `{}`) | any static check FAILs |

Exit 2 means a usage, base or PGlite problem.

`beacon_dump.mjs` (beside this file) writes the counters a listing shows, as JSON, for `tools/beacon_check.py`: Slack
`reply_count`, `reply_users_count` and `latest_reply` per message, and comment counts per GitHub issue or PR and per
Linear issue. `beacon_check.py` runs it twice (base alone, then base plus seed) and diffs the decider hosts.

    node tools/seed_replay/beacon_dump.mjs --base B.sql [--seed S.sql ...] --out snap.json

"Rows changed" compares a snapshot taken before a unit with one taken after: rows keyed by primary key
and hashed with `md5(to_jsonb(row))`, with `tsvector` columns left out because they are derived. A
table with no primary key is compared as a multiset of row hashes, so its changes count as added and
removed. A unit that fails with "division by zero" is reported as refused by its guard (the house
abort guard, retro raw D24); any other error is reported as an abort, and the unit is rolled back.

## L1_003, as validated on 2026-10-06

    B=(--base tools/seed_replay/examples/l1_003_base.js --base tools/seed_replay/examples/l1_003_base_extra.sql)
    node tools/seed_replay/seed_replay.js fresh   "${B[@]}" Archive/review_L1_003_owen-llc-attribution/evidence/ours/fix/injection.sql
    node tools/seed_replay/seed_replay.js repaste "${B[@]}" Archive/review_L1_003_owen-llc-attribution/evidence/ours/fix/injection.sql

`fresh`: 24 units (1 loose, 23 blocks), all applied. `repaste`: blocks 7, 9, 10, 15, 17, 18, 21 and
22 are refused by their guards. Two units change rows: block 16 (gmail −1, the "LLC tooling budget"
email; slack +1, the $30k note: E6) and the loose author seed (+136 rows: E17's pollution). The
`delta` run of `injection_run16.sql` plus the three run-18 pastes, with `--expect injection.sql`,
gives 0 rows different, and the second paste changes nothing, as in
`Archive/review_L1_003_owen-llc-attribution/final_qc/evidence/ours/local_replay/traps18_test_out.txt`.

## Limits

- The mock is not the universe. A base row it lacks makes a block abort here and pass live (L1_003's
  missing DM channel), and a filter that matches base content passes here and over-reaches live (E8).
- PGlite 0.5.8 is Postgres 18.3. The Explorer's server version is not recorded, so a feature or cast
  that differs between versions is not tested.
- `repaste` rolls each unit back, but sequences (`nextval`) still advance. A statement that cannot run
  inside a transaction (`VACUUM`, `CREATE INDEX CONCURRENTLY`) aborts in `repaste`.
- The check queries the originals ran on the final state (`r14_1`, `r17_1`, `r19_1`) are not part of
  this tool: run them in `fresh`'s state by hand, or against the live Explorer.
