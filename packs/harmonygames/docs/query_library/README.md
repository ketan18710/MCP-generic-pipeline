# Query library

Reusable Explorer SQL, copied from the task 004 record, with task-specific literals turned into
`{{PLACEHOLDERS}}`. The query patterns that still matter are condensed in `docs/BANK.md` §4. The full method,
`docs/FAILURE_ENGINEERING.md`, cited below as `FE §n`, was removed on branch `v5-clean` and is kept on `v4-fast-sim`.

**Every file here is a copy**, except Q5b, Q5c and I1b (below). The originals stay where they are and
remain the record. Nothing in this folder has been run on the Explorer as written: the placeholder versions were
checked by reading, by a
token-level diff against their source (only literals and labels differ), and by the paste checks
below. Treat the first paste of any template as a test of the template, and read its control
section before anything else.

Four departures from "only literals and labels", each disclosed where it applies: Q7 wraps two
80-character lines; S2a/S2b split one source file in two; and Q7 carries a `MEMBER_ONLY` switch for the Slack read predicate and S3's `d_cohort`
prints both predicate counts. With `MEMBER_ONLY` set to `false`, Q7 is logically the shipped `s30`.

**Three files are new SQL, not copies**, added 2026-09-29: Q5b and Q5c (one count split in two)
count terms across the content tables listed in their note, and I1b lists the `snowflake` schema. None has a source round or a result. All three
were checked by the paste checks and by a Postgres 17 parse with placeholders filled (`pglast`
8.3). Every table and `alias.column` in Q5b and Q5c resolves against
`knowledge/schema_cache.json`, and so do I1b's Snowflake control table and column
(`wh_analytics__marketing__ad_spend_daily`, `GAME_ID`). I1b's source, `information_schema.columns`,
is not in the cache: it is a standard PostgreSQL catalog view, verified by I1's precedent (I1 reads
the same view and has a saved result; the probe that built the cache read its `data_type` and
`is_nullable`, `tools/hgq/probes.sql` L22–34) and by the parser, not by the cache. All three were
also executed once on a local PostgreSQL 16.2 whose tables were built from the cache's column
lists with a few sample rows; that shows they run and print zeros, not what the Explorer holds.
None has been pasted into the Explorer. **Not yet run — the first paste is a test.**

**Read-only, except one file.** `S2a_seed_clear_prior_injection.WRITE.sql` deletes and updates
rows. It belongs to the seed step and nowhere else.

## Where the templates come from

The user's steer for this library: the queries that did the work were the late ones — rounds 21–25,
the seed checks and the v8 queries s27–s30. Rounds 01–20 are the record of what did not work
(`FE §5`), and appear here only as three labelled **infrastructure** queries that every later round
still depended on.

| Prefix | Meaning |
|---|---|
| `I` | Infrastructure. Early rounds. Schema drift and persona identity; not investigation |
| `Q` | Investigation. Rounds 21–25 and v8 |
| `S` | Seed lifecycle. `queries/seed/` and v8 s27–s29 |

## Index

"v8" means the shipped design: the 119-row channel register graded on the last human message
against the last entry (`task/0_SHIPPED.md`). "Result on disk" is whether the source round saved
its output beside the query, which is the provenance rule in `task/queries/PROVENANCE.md` L18–24.

| ID | File | Purpose | Inputs | What the output proves | Source | Round / design | Fed shipped v8? | Result on disk |
|---|---|---|---|---|---|---|---|---|
| I1 | `I1_schema_verify.sql` | Column list per table, 12 schemas | none (verbatim) | Which columns exist today. Diff against `knowledge/schema_cache.json`, which was 17 drifts stale at round 1 (`task/2_findings.md` §4) | `task/queries/round01/s0_schema_verify.sql` | 01 / all | Yes, as infrastructure | yes |
| I1b | `I1b_snowflake_schema_verify.sql` | Column list per table for the `snowflake` schema, each column as `name:type` with `!` for NOT NULL (the cache's format) | none | Which Snowflake tables and columns exist today, and whether column names are still upper case (Q5b quotes them). Diff against `knowledge/schema_cache.json`, which names 54 Snowflake tables but holds columns for 8 | none; new SQL modelled on I1 | 2026-09-29 / V2 | No | **not yet run — the first paste is a test** |
| I2 | `I2_schema_verify_pgcatalog.sql` | Same, via `pg_class` | none (verbatim) | Same. Use only if I1 errors (`task/queries/README.md` L83–89) | `task/queries/round01/s0_alt_pgcatalog.sql` | 01 / all | Fallback, not needed | n/a |
| I3 | `I3_persona_backbone.sql` | Persona identity across Contacts, Slack, Linear, Gmail, Drive; every channel's raw `members_json` | `FIRST_NAME`, `LAST_NAME`, `EMAIL_LOCALPART` | The persona's real email and IDs from the authoritative row, whether they are active, and the raw membership matrix. Never construct an email from a name (`task/queries/README.md` L164–180) | `task/queries/round01/s1_persona_backbone.sql` | 01 / all | Yes: `EMPLOYEE_0025_SLACK_ID` and `arthur.blake@harmonygames.co` came from it | yes |
| Q1 | `Q1_absence_search_with_control.sql` | Hit counts per term variant across commit messages, PR titles and bodies, and branch names, all repos, opening with a positive control | `TERM_ROWS`, `CTRL_LABEL`, `CTRL_REPO`, `CTRL_TERM`, `SAMPLE_TERMS` | That an absence is real. If `a_control` is zero the query is wrong and no zero below it may be trusted (`task/0_STATUS.md` L238–240) | `task/queries/round21/s21_github_recheck.sql` | 21 / v7 | Method only (v7 dispositions) | yes |
| Q2 | `Q2_hit_text_disambiguation.sql` | The actual text behind every hit on a generic term | `TERM_A`, `TERM_B` | Whether a hit is the thing or noise. Round 22 showed `strike` was an air-strike power-up and `emoji` a UI string (`task/0_STATUS.md` L179–186) | `task/queries/round22/s22_disambiguate.sql` | 22 / v7 | Method only | yes |
| Q3 | `Q3_branch_content_resolution.sql` | Branch head commit, whether it resolves, and PRs merged into the branch | `REPO`, `BRANCH_PAT_A`, `BRANCH_PAT_B` | Whether a branch carries work. Use this, not commit-message counts, for "is there code" (`task/0_STATUS.md` L190–199) | `task/queries/round23/s23_branch_content.sql` | 23 / v7 | No | **no** |
| Q4 | `Q4_drive_reach_by_term.sql` | Per term: Drive files, how many the persona owns or is shared on, how many are domain-visible, how many have a body | `TERM_ROWS` (with `NEG` rows), `PERSONA_EMAIL`, `CTRL_FILE_ID`, `CTRL_FILE_LABEL` | God-mode population and share-list reach. Not runtime reach (`FE §4.4`) | `task/queries/round24/s24a_drive_reach.sql` | 24 / v7 repair | No; v7 was abandoned | **no** |
| Q5 | `Q5_cross_surface_uniqueness.sql` | Body snippet around each term, and per-term hit counts in Drive bodies, Slack, commits, Linear and Trello | `TERM_ROWS`, `PERSONA_EMAIL`, `CTRL_FILE_ID` | Whether the deciding fact lives only on the graded surface. The check every design v1–v6 skipped (`task/queries/round24/README.md` L60–64; retro L-09) | `task/queries/round24/s24b_drive_content.sql` | 24 / v7 repair | Method only | **no** |
| Q5b | `Q5b_cross_surface_uniqueness_cs.sql` | Part 1 of 2. Per-term row counts in the text columns of Drive, Docs, Sheets, Slides, Calendar, Gmail, Slack and four Snowflake marketing tables (13 surfaces; the "Q5b, Q5c" note lists each table and column); a control on a proven Drive file and a text-rows/rows control per surface. No Drive snippets | `TERM_ROWS`, `CTRL_FILE_ID` | With Q5c, Q5's question: whether the deciding fact also lives on a cheaper surface. A zero is evidence only for the tables that note lists; the same note names what neither file searches. Terms only, not figures | none; new SQL extending Q5 | 2026-09-29 / V2 | No | **not yet run — the first paste is a test** |
| Q5c | `Q5c_cross_surface_uniqueness_cs2.sql` | Part 2 of 2. The same counts and control for GitHub, Linear, Trello and Confluence (18 surfaces; see the "Q5b, Q5c" note) | `TERM_ROWS` (the same rows as Q5b) | See Q5b. Neither file alone is a uniqueness count | none; new SQL, split from Q5b for the byte limit | 2026-09-29 / V2 | No | **not yet run — the first paste is a test** |
| Q6 | `Q6_cohort_scale_census.sql` | Sizing census: control channel, persona ID, channel totals, repos, boards, folders, and channel-size buckets | `PERSONA_SLACK_ID`, `CTRL_CHANNEL_NAME` | Order of magnitude for a cohort, and whether the persona binding is right. **Its member counts use the member-only predicate** (the policy reading of V2-03 §3); the v8 sandbox showed the runtime also served a public non-member channel (see the Q6 note) | `task/queries/round25/s25_cohort_scale.sql` | 25 / v8 sizing | Partly; v8's 146 used the runtime predicate and came from the sandbox | **no** |
| Q7 | `Q7_ground_truth_last_human.sql` | The whole register: per channel, archived state, last human message, last entry of any kind, actor, gap; totals and stats; three pinned controls | `PERSONA_SLACK_ID`, `MEMBER_ONLY`, `CTRL_GAP_CHANNEL_PAT`, `CTRL_LASTHUMAN_CHANNEL`, `EXPECT_CONTROL` | Every graded value from one derivation. Controls pin known-true values so a regression shows in the output; `a_control` also prints which Slack predicate was used | `task/v8/queries/s30_ground_truth.sql` | v8 | **Yes — the shipped ground truth** (`task/v8/queries/s30_ground_truth.tsv`); `MEMBER_ONLY = false` reproduces its predicate | yes (`.tsv`) |
| S1 | `S1_seed_preflight_shapes.sql` | Real shapes to copy before seeding: small private channels, recent human messages field by field, ID lengths, and a name-collision check | `RECENT_SINCE`, `NEW_CHANNEL_NAME` | That seeded rows will match existing formats (V2-02 §6 "Structurally valid") and the new name is free | `task/v8/queries/s27_seed_preflight.sql` | v8 | Yes | not saved |
| S2a | `S2a_seed_clear_prior_injection.WRITE.sql` | **WRITE.** Guarded delete of an earlier injection's Linear issue and counter reset | `PRIOR_ISSUE_ID`, `PRIOR_TITLES_QUOTED`, `TEAM_ID`, `COUNTER_SET`, `COUNTER_GUARD` | Nothing; it changes state. Both guards make it a no-op if the universe is not in the expected state | `task/v8/queries/s28_clear_v7_seed.sql` (write part) | v8 | Yes | n/a |
| S2b | `S2b_seed_clear_verify.sql` | Confirms S2a | `PRIOR_ISSUE_ID`, `TEAM_ID`, `COUNTER_SET` | The prior row is gone and the counter is back | `task/v8/queries/s28_clear_v7_seed.sql` (verify part) | v8 | Yes | not saved |
| S3 | `S3_seed_verify_landed.sql` | After the seed: prior injection absent, seeded channel shape and membership, message count and window, channel counts under both Slack predicates, no duplicate name | `PRIOR_ISSUE_ID`, `SEEDED_CHANNEL_ID`, `SEEDED_CHANNEL_NAME`, `PERSONA_SLACK_ID`, `OTHER_SLACK_ID`, three `EXPECT_*` | That the injection landed whole and nothing competes with it | `task/v8/queries/s29_verify_seed.sql` | v8 | Yes | not saved |
| S4a | `S4a_seed_preflight_next_id.sql` | Before the seed: target row state, counter, next IDs free, cohort names present, destination membership | `ISSUE_ID`, `TEAM_ID`, `EXPECT_COUNTER`, `NEXT_IDS_QUOTED`, `COHORT_NAMES_QUOTED`, `EXPECT_PRESENT`, `DEST_NAMES_QUOTED`, `PERSONA_SLACK_ID` | The identifier you are about to use is free and follows the series | `task/queries/seed/preflight.sql` | v7 seed | Pattern only | not saved |
| S4b | `S4b_seed_preflight_id_window.sql` | The IDs around the counter, and nothing above it | `ID_WINDOW_QUOTED`, `TEAM_ID`, `COUNTER` | No hidden higher-numbered row will collide | `task/queries/seed/preflight_2b_ids.sql` | v7 seed | Pattern only | not saved |
| R1–R10 | `R*_*.sql` | V3 recon, fifteen files in three hand-offs: see "R series" below | persona ids, `UNIVERSE_DATE`, fact and people rows | Scope, trap surfaces, volume, second sources, people, voice, planned slots | none; new SQL, 2026-10-21 | V3 recon | No | **not yet run — the first paste is a test** |
| S5 | `S5_seed_verify_leak_and_plainwords.sql` | After a Linear seed: body hash, stale title gone, counter untouched, no new IDs, the plain words an agent will type are present, and no answer word leaked | `ISSUE_ID`, `EXPECT_MD5`, `STALE_TITLE_WORD`, `TEAM_ID`, `EXPECT_COUNTER`, `NEXT_IDS_QUOTED`, `PLAIN_WORDS_VALUES`, `LEAK_WORDS_VALUES` | The seed is findable and not pre-solving (V2-02 §6 "Natural, not pre-solving") | `task/queries/seed/verify.sql` | v7 seed | Pattern only (v4 collapsed on a cohort-name leak: `task/0_STATUS.md` L750) | not saved |

## Paste rules (infrastructure, from `task/queries/README.md` L52–73 and `docs/PLATFORM_FACTS.md` "The Explorer Query tab mangles SQL comments and leading whitespace")

The Explorer Query tab pre-processes SQL and breaks it in several ways. Every file here passes these
checks as written, except that S2a is four statements by design (rule 5 below); re-check after
filling placeholders, because a long value can push a line over.

```
wc -c f.sql                                         # under ~4,000
LC_ALL=C grep -c '[^ -~]' f.sql                     # expect 0 (ASCII only)
awk '{print length($0)}' f.sql | sort -rn | head -1 # under ~80
grep -c -- '--' f.sql                               # expect 0 (no comments)
grep -c '{{' f.sql                                  # expect 0 before pasting
```

1. No `--` comments. Any comment can break any query; the documentation lives here, not in the SQL.
   The v8 sources carried header comments; they are stripped in these copies.
2. Under ~4,000 characters per paste.
3. Under ~80 characters per line. A 129-character line came back with a space inserted inside `FROM`.
   Q7's two 80-character lines are wrapped here; the source ran with them unwrapped.
4. ASCII only.
5. One statement per paste. A multi-statement read shows only the first result, which is why the
   s28 verify is split out as S2b. **Exempt: S2a**, the one write, which has to be
   `BEGIN; DELETE; UPDATE; COMMIT;` so both changes land or neither does. Its output is nothing;
   read the result with S2b.
6. `errors in parsing json response` with no `pq:` prefix means the tab failed before Postgres saw
   the SQL. Check rules 1–4 rather than the SQL.

Results for the SQL added 2026-09-29, from a script that runs the checks above plus a `/* */`
count, a semicolon count that skips quoted text, and a Postgres 17 parse with placeholders filled.
Q5b, Q5c and I1b were re-checked in their current form; for Q5b and Q5c the script
also confirms that the key list `g` matches the keys in `x`. None of these has been run on the
Explorer (Index: **not yet run — the first paste is a test**).

| SQL | Bytes | Longest line | Non-ASCII lines | `--` / `/* */` | Statements | Distinct `{{` tokens |
|---|---|---|---|---|---|---|
| Q5b | 2,948 | 77 | 0 | 0 / 0 | 1, parses | 2 |
| Q5c | 3,190 | 76 | 0 | 0 / 0 | 1, parses | 1 |
| I1b | 984 | 70 | 0 | 0 / 0 | 1, parses | 0 |
| Q7 skeleton (the block under "Q7 as a generic ground-truth skeleton") | 1,595 | 75 | 0 | 0 / 0 | 1, parses | 12 |

Q5b and Q5c take the same `TERM_ROWS`. Q5c is the larger and leaves about 820 bytes for them
(Q5b about 1,050); round 24's seven rows took about 290.

## House shape

- One `SELECT … UNION ALL …` per paste, every branch cast to `sec, k, v`, `sec` prefixed `a_`, `b_`,
  `c_` so sections stay grouped. Plain rows degrade better than one nested `jsonb_build_object`: a
  bad branch gives a readable error (`task/queries/README.md` L102–117).
- **`a_control` first**, on a value already known true, labelled `expect_…_or_query_is_wrong`.
- **Expected values travel in the output** (`expect_0`, `expect_119_…`), so a result file is
  self-checking when read later.
- **`NEG` rows are negative controls**: members where absence is the correct answer. They are read
  as controls, never as candidates (`task/queries/round24/README.md` L47–50).
- **Kill conditions are written before the result exists**, in the round's README, each ending in
  STOP or PROCEED (`task/queries/round24/README.md` L52–68; `AGENTS.md` §3, stage 1).
- **Save the result the moment it lands**, as `<name>.result.json` beside the query, before any
  analysis. Ask for an attachment, not a paste (`task/queries/PROVENANCE.md` L18–24).

## Placeholders

`{{NAME}}` tokens are ASCII and survive the paste checks, but must all be replaced first. One row
per token; every token in the SQL files is here (checked 2026-09-29 with
`grep -o '{{[A-Z_0-9]*}}' *.sql | sort -u`). `EXPECT_*` values are written into an output label, so
they take no quotes and no spaces.

**Universe date (V3, 2026-10-21).** A V3 task is frozen at 2025-10-01 or 2026-02-14, 00:00 UTC, set by the
assignment. `UNIVERSE_DATE` makes I3 print each channel's messages on or after it (`late=`), Q7 read only
messages before it, and S3 count seeded rows on or after it (`late=`, expect 0). Choose `RECENT_SINCE` and
any date in `TERM_ROWS` or `EXPECT_*` relative to it. `hgq` plans take the same date as `"universe_date"`
(`tools/hgq/README.md`). The three edited files pass the shell checks above with placeholders filled
(I3 2,361 bytes, longest line 71; Q7 3,287, 75; S3 2,102, 79), and have not yet been run on the Explorer.

| Placeholder | Used in | Fill with | Example from task 004 |
|---|---|---|---|
| `PERSONA_SLACK_ID` | Q6, Q7, S3, S4a | The persona's Slack user id, read from I3 `b_slack_user` | `EMPLOYEE_0025_SLACK_ID` |
| `PERSONA_EMAIL` | Q4, Q5 | The persona's email from I3 `a_contacts` | `arthur.blake@harmonygames.co` |
| `FIRST_NAME` | I3 | Lower-case first-name fragment, loose on purpose | `arthur` |
| `LAST_NAME` | I3 | Lower-case surname fragment, loose on purpose | `blake` |
| `EMAIL_LOCALPART` | I3 | The part before `@` in the Contacts email | `arthur.blake` |
| `MEMBER_ONLY` | Q7 | `true` or `false`, unquoted: the Slack read predicate (Q6 note; `docs/AUTHORING.md` §2). `true` is the policy-safe default for graded evidence | `false` (the shipped 146-channel set) |
| `TERM_ROWS` | Q1, Q4, Q5, Q5b, Q5c | One `('member_key', 'term'),` line per variant, last line without the comma. Prefix a member key with `NEG ` for a negative control (Q4) | `('tile_dozer_prototype', 'tile dozer'),` |
| `SAMPLE_TERMS` | Q1 | Quoted, comma-separated subset of the terms to sample | `'tile dozer', 'my horse'` |
| `TERM_A` | Q2 | First generic term whose hits need reading | `strike` |
| `TERM_B` | Q2 | Second generic term | `emoji` |
| `CTRL_LABEL` | Q1 | Label for the positive control row | `tile dozer in GameOfDominoes` |
| `CTRL_REPO` | Q1 | Repository the control term is known to appear in | `GameOfDominoes` |
| `CTRL_TERM` | Q1 | Term already proven to appear in that repository's commit messages | `tile dozer` |
| `REPO` | Q3 | Repository whose branches are being resolved | `match3d` |
| `BRANCH_PAT_A` | Q3 | First branch-name fragment, no `%` | `lite` |
| `BRANCH_PAT_B` | Q3 | Second branch-name fragment, no `%` | `zombie` |
| `CTRL_FILE_ID` | Q4, Q5, Q5b | A Drive file id already proven to exist and to carry a body | `f_6c543150103a05ea1cac6a` |
| `CTRL_FILE_LABEL` | Q4 | That file's name, as the control row's label | `Features to build.xlsx` |
| `CTRL_CHANNEL_NAME` | Q6 | A channel already proven to exist | `prototype` |
| `CTRL_GAP_CHANNEL_PAT` | Q7 | An `ILIKE` pattern **including the `%`**, matching the channel whose gap is pinned | `%monkey%` |
| `CTRL_LASTHUMAN_CHANNEL` | Q7 | Exact name of the channel whose last human date is pinned | `tile_dozer_prototype` |
| `EXPECT_CONTROL` | Q7 | Rows, pinned gap and pinned date the control must show | `119_567_2024-12-17` |
| `RECENT_SINCE` | S1 | Date floor for the message-shape sample, `YYYY-MM-DD`, about six weeks before `UNIVERSE_DATE` | `2026-01-01` |
| `UNIVERSE_DATE` | I3, Q7, S3 | The assignment's universe date, `YYYY-MM-DD`: `2025-10-01` or `2026-02-14` | `2026-02-14` |
| `NEW_CHANNEL_NAME` | S1 | Name of the channel you plan to seed, to check it is free | `product-record` |
| `PRIOR_ISSUE_ID` | S2a, S2b, S3 | The earlier injection's Linear issue id | `ENG-2438` |
| `PRIOR_TITLES_QUOTED` | S2a | Every title that issue has carried, quoted, comma-separated; the delete's second guard | `'Prototype graveyard - how to write it up', 'Combo Fighter handover - planned, built, and by whom'` |
| `TEAM_ID` | S2a, S2b, S4a, S4b, S5 | The Linear team id that owns the counter | `team_ENG` |
| `COUNTER_SET` | S2a, S2b | Integer, unquoted: the value S2a **writes**, i.e. the counter before the prior injection existed. S2b expects it | `2437` |
| `COUNTER_GUARD` | S2a | Integer, unquoted: the value S2a **requires** before it writes, i.e. the counter as the prior injection left it. If the counter is anything else, the UPDATE is a no-op | `2438` |
| `SEEDED_CHANNEL_ID` | S3 | The id of the channel your seed created | `C08RQ4M7PT2` |
| `SEEDED_CHANNEL_NAME` | S3 | Its name | `product-record` |
| `OTHER_SLACK_ID` | S3 | Slack id of the second seeded member, to confirm membership | `EMPLOYEE_0038_SLACK_ID` |
| `EXPECT_CHANNEL` | S3 | Rows, name, private, archived, member count, persona member, other member | `1_product-record_true_false_2_true_true` |
| `EXPECT_MESSAGES` | S3 | Rows, distinct ids, human rows, first and last timestamps | `14_14_14_0209_1012_0209_1107` |
| `EXPECT_REACHABLE` | S3 | The two `d_cohort` counts, member-only then public-or-member | task 004 recorded only the second: `147_now_that_product-record_is_added` |
| `ISSUE_ID` | S4a, S5 | The Linear issue your seed creates or updates | `ENG-2438` |
| `EXPECT_COUNTER` | S4a, S5 | The team counter the seed must leave untouched | `2438` |
| `NEXT_IDS_QUOTED` | S4a, S5 | The next ids in the series, quoted; they must not exist | `'ENG-2439', 'ENG-2440'` |
| `COHORT_NAMES_QUOTED` | S4a | Every cohort channel name, quoted | `'tile_dozer_prototype', '4emoji1movie', …` |
| `EXPECT_PRESENT` | S4a | How many of those names must exist | `8` |
| `DEST_NAMES_QUOTED` | S4a | Candidate destination channels, quoted, to check the persona's membership | `'prototype', 'winddown'` |
| `ID_WINDOW_QUOTED` | S4b | The ids either side of the counter, quoted | `'ENG-2436', 'ENG-2437', 'ENG-2438', …` |
| `COUNTER` | S4b | Integer, unquoted: the current counter; nothing may sit above it | `2438` |
| `EXPECT_MD5` | S5 | md5 of the final description you pasted | `83bc717d834b4e9bddf9f2054c0225df` |
| `STALE_TITLE_WORD` | S5 | A word from the superseded title that must be gone | `combo` |
| `PLAIN_WORDS_VALUES` | S5 | `('word'), ('word')` rows: the plain words an agent will type | `('prototype'), ('channel'), ('archiv'), …` |
| `LEAK_WORDS_VALUES` | S5 | `('word'), ('word')` rows: answer words that must not appear | `('tile_dozer'), ('4emoji'), ('myhorse'), …` |

## R series: V3 recon (added 2026-10-21)

New SQL for the recon stage in `docs/v3/RECON_V3.md` §2, parameterised by persona and `UNIVERSE_DATE`. Prefix `R` =
recon. **Not yet run on the Explorer — the first paste is a test.** Each file was filled with the example values in
`R_examples.json` and passed `tools/ql_check.py` (the paste rules above, mechanically: bytes, ASCII, longest line, no
comments, one statement), and each ran on a local PGlite over a mock schema built from `knowledge/schema_cache.json`
with sample rows (`--run --run-examples R_examples_mock.json`), where every section returned the rows it should,
including the `NEG` control's `other` and the planted contradictions. The cache dates from 2026-09-14, so a column the
live schema has renamed will still fail on the first paste: run I1 when in doubt. Every file opens with `a_control`
on a value already known true.

```
python3 tools/ql_check.py docs/query_library/R*.sql --examples docs/query_library/R_examples.json \
  --run --run-examples docs/query_library/R_examples_mock.json
```

| ID | File | Hand-off | Purpose | Bytes / longest line (example fill) |
|---|---|---|---|---|
| R1 | `R1_persona_scope.sql` | 1 | The persona's read scope per scoped service, both email keys: Slack channels by class and membership with messages before and after the universe date; candidate mailbox keys and mail naming the persona held only in other mailboxes; own and shared calendars and invitations; Drive owned, shared and other visibility, with bodies; Docs, Slides; the Confluence user row | 3,895 / 79 |
| R2 | `R2_confluence_snowflake_refresh.sql` | 1, only if Confluence or Snowflake may be graded | OC-68d: Confluence per space, versions, pages since the refresh date, the persona's user row and pages; Snowflake tables with catalog estimates | 2,010 / 77 |
| R3 | `R3_thread_depth_surfaces.sql` | 1 | Old roots in member (or named) channels with a closing reply and replies after it, `newer_roots` above each, the late replies, and the state of every Linear ticket and PR the thread names | 3,863 / 73 |
| R4 | `R4_dm_owner_surfaces.sql` | 1 | The persona's DMs and group DMs with size and recency, and what each DM partner owns in Linear, GitHub, Drive and Calendar | 2,848 / 77 |
| R5 | `R5_volume_cohort_surfaces.sql` | 1 | Long-Horizon cohorts with per-record evidence: shared folders, Linear projects and comments, GitHub repos and PR comments, Trello boards and descriptions, member channels by traffic | 3,100 / 79 |
| R6a | `R6a_people_identity_aliases.sql` | 2 | Per person: names across services, Contacts and first-name collisions, ids, mail names; the alias census of item names (`ALIAS_RE`) across Slack, Linear, Trello, PRs, branches and Confluence; masked name tokens | 3,261 / 80 |
| R6b | `R6b_people_chronology.sql` | 2 | Per person: activity across both universe dates, UTC hour and weekday profiles, mail hours, first tag or full-name mention by others in Slack and Gmail, departure words by and about the person | 2,639 / 80 |
| R7a | `R7a_second_source_slack.sql` | 2 | Second-source sweep, Slack text, attachments and files: member / public non-member / hidden, early / in / late, agreement inside the snippet, distinct value forms, agreeing and other hits, later replies in the thread | 2,968 / 80 |
| R7b | `R7b_second_source_gmail.sql` | 2 | The same over Gmail: one row per message across mailbox copies, quoted text stripped, attachment names, later messages in the persona's thread | 3,073 / 74 |
| R7c | `R7c_second_source_docs_family.sql` | 2 | The same over Calendar, Drive, Docs, Sheets cells and Slides text: shared / domain / hidden | 3,659 / 75 |
| R7d | `R7d_second_source_linear_github.sql` | 2 | The same over Linear issues, comments, projects and GitHub PRs, comments, reviews, review comments, commits, issues | 3,212 / 77 |
| R7e | `R7e_second_source_trello_confluence.sql` | 2 | The same over Trello cards and comments, Confluence pages, versions, comments, and Contacts | 2,681 / 78 |
| R8 | `R8_voice_samples.sql` | 2 | Per sender, the persona first: style rates, latest messages, planned-word counts, recent mail, Linear and PR comments | 2,789 / 73 |
| R9 | `R9_seed_ids_collisions.sql` | 3 | Planned slots: the Slack id rule (`sha256(channel|ts)`, first 32 hex), `ts` tail digits, slot and id free, neighbours, parent, channel; Linear counters and the latest issue time; GitHub numbers and the latest PR time; planned ids in other services; id shapes | 3,860 / 77 |
| R10 | `R10_base_invariants.sql` | 3 | How far the base keeps each invariant past row-17 findings named: Slack thread markers and counters, generated full-text columns, Gmail ids, copies, `mbox_from`, thread snippets, `ical_uid` form and copies, Linear numbering order, Docs `revision_id`, Drive size/path/text, Trello id time, PR `updated_at` against reviews | 3,650 / 77 |

| Placeholder | Used in | Fill with |
|---|---|---|
| `PERSONA_SLACK_ID` | R1, R3–R5, R7a | May be left empty (`''`): the template resolves it from `PERSONA_EMAIL`, so hand-off 1 runs before I3's result is read; R1's `a_control` prints the id it used |
| `PERSONA_MAILBOX` | R1, R7b, R7c | The Gmail `user_email` key that holds the persona's mail (R1 `d_gmail_box`); it may differ from the Contacts email. R1 accepts it empty (then the Contacts email); R7b and R7c need it filled |
| `REFRESH_SINCE` | R2 | `YYYY-MM-DD` the Confluence and Snowflake refresh was announced |
| `OLD_DAYS` | R3 | Integer: a root older than this many days before the universe date counts as old (21 is a start) |
| `CHANNEL_RE`, `CHANNEL_IDS_QUOTED` | R3 | All member channels: `.` and `''`. Only named channels: `^$` and their ids quoted |
| `CLOSE_RE`, `DEPART_RE`, `ALIAS_RE` | R3, R6b, R6a | Regexes without quotes; split past 70 characters as `'…' \|\| '…'` |
| `SINCE_DAYS` | R4 | Integer window for "recent" DM traffic |
| `LIMIT`, `PER_FACT`, `PER_SENDER`, `OTHER_PER_SENDER` | R2–R8 | Integers capping list sections; `PER_FACT` applies per fact, service, visibility class and agreement |
| `PEOPLE_ROWS` | R6a, R6b | `('key', 'SLACK_ID', 'email', 'first', 'last'),` per person, lower-case names, the persona first, last row without the comma |
| `FACT_ROWS` | R7a–R7e | `('key', 'term regex', 'value regex', 'value shape regex'),` per fact or seeded claim. First `('CTRL', '<term known present>', '.', '<term>')`, then `('NEG', '<term>', 'zzqq', '<term>')`, whose `other` must be 1 or more. Escape `.`, `$`, `(` in values and anchor numbers with `\m…\M`; about 12–15 rows per paste |
| `SINCE` | R7a–R7e | `YYYY-MM-DD`: hits before it are tagged `early`, never dropped |
| `SENDER_ROWS` | R8 | `('key', 'SLACK_ID', 'email'),` per planned seed sender, the persona first |
| `WORD_ROWS` | R8 | `('word'), ('word')`: the words the planned seeds use |
| `PLANNED_SLACK_ROWS` | R9 | `('CHANNEL_ID', 'planned ts', 'parent ts or empty'),` |
| `PLANNED_IDS` | R9 | `('table key', 'id'),` with table key one of `linear`, `drive`, `gcal`, `gmail`, `trello`, `gh_comment`, `confluence` |
| `LINEAR_TEAM_KEYS_QUOTED`, `GITHUB_REPOS_QUOTED` | R9 | Quoted, comma-separated team keys and repository names |
| `CHANNEL_IDS_ROWS` | R10 | `('CHANNEL_ID'), ('CHANNEL_ID')`: the channels the seed writes |

**R notes.** Slack membership is read as `members_json LIKE '%"<id>"%'`, the form the L1_006 rounds ran live; R1, R3
and R7a report membership as stored and keep public non-member channels as their own class, since the runtime has
served them (FE §4.4); the design uses the member-only predicate for graded evidence by default (OC-14). JSON email
fields are matched on the quoted address with both keys. R7's hidden-class rows matter for QC row 17 even though the
persona cannot see them. R7 does not sweep `slack_files.preview` and `content_inline` (R7a reads `files_json`). R9's id
rule was measured on the export by the L1_006 preflight (31,944 of 31,944 sampled ids,
`Archive/review_L1_006_combo-fighter-vfx-handoff/evidence/ours/preflight/sandbox/2026-10-19/checks/PF-15.md`); its
`a_control` re-measures it live. R10's rules come from the 2026-10-21 review-surprises census K (RC-05 and RC-07; on branch `v4-fast-sim`).
Saved Explorer results print timestamps with `+00`, so the session runs in UTC; `ql_check --run` sets the same.

## Notes per template

**I1, I2.** Verbatim. The schema list omits `snowflake`. Under V2 Snowflake is a valid source
(V2-02 §2) and the Explorer holds a `snowflake` schema of 54 tables (`docs/PLATFORM_FACTS.md` P4).
Its column list is large, so it has its own paste rather than a place in the `IN` list: **I1b**.

**I1b.** New SQL; not yet run — the first paste is a test. It reads the same
`information_schema.columns` view as I1, adding `data_type` and `is_nullable` so that each column
prints as `name:type`, with `!` for NOT NULL. That is the format the cache was built in (probe
`schema_columns`, `tools/hgq/probes.sql` L22–34), so a `c_table` row can be compared directly with
the cache's `columns["snowflake.<table>"]` joined by commas. `a_control` looks for `GAME_ID` on
`wh_analytics__marketing__ad_spend_daily`, which task 001 read
(`Archive/task001_robert_mktg-gtm_retrieval/qp/round4.p1.sql` S1); `n=0` means the query is wrong
or the regeneration renamed the column or changed its case. `b_totals` prints `upper=`, the number
of column names not in lower case: Q5b double-quotes Snowflake names in upper case, so if the case
changes, those names must change with it. The cache holds columns for only the 8
`wh_analytics__marketing__*` tables. The other 46 (the five `snowflake_*` metadata tables, and the
game_events, monetization, raw_telemetry, finance, information_schema and live_ops tables) are
known by name only until I1b runs.

**I3.** `f_share_full_local` against `g_share_surname_local` reproduces round 1's email test: the
surname form is a substring of the full one, so equal counts mean the bare form exists nowhere
(`task/queries/README.md` L182–187). `h_channel` returns every channel with raw `members_json` and
is the largest section; if the result truncates, split it.

**Q1.** `cm` counts commits whose *message* contains the term. It says nothing about what a branch
contains: `remove-zombies` at `cm=0` was never evidence of an empty branch (`task/0_STATUS.md`
L190–192). Try spaced, underscored and joined forms of every term; the absence claim that failed
matched repository *names* and never tried `tile dozer` (`task/0_STATUS.md` L300–319).

**Q3.** No saved result. The superseded v7 golden cites it as a confirmation query
(`task/superseded_v7/8_golden.txt` L347).

**Q4, Q5.** No saved result, and no record that round 24 ran: the v7 design it served was
abandoned for v8 on 2026-09-24 (`task/REDESIGN_v8.md` L1–6). The kill conditions and the uniqueness idea carried forward;
the numbers did not exist. Two V2 edits before reuse. Q4 and Q5 stay copies, so neither edit is
made in them:

- Confluence and Snowflake in `c_cross`: made in two separate files, **Q5b** and **Q5c** (note
  below). They count terms, not figures; a number a task grades still needs its own Snowflake
  query. Both are sources again under V2 (V2-02 §2) and are being regenerated, so re-count after
  the refresh (V2-00 "Universe work in flight").
- `domainvis` counts domain-visible files. The runtime returned them to the persona's search, but
  the eval read share-list semantics and called them unreachable
  (`task/findings/reachability_ledger.md` §3b–3c). V2's matrix says Drive shows "only files and
  folders shared with the persona" (V2-03 §3). Do not grade anything that only a domain grant reaches.

**Q5b, Q5c.** New SQL; not yet run — the first paste is a test.
They are one uniqueness count split in two for the byte limit. Paste both with the same
`TERM_ROWS`. A term is unique to the graded surface only if every other key in both `c_cross` rows
is 0, and only across the tables listed below. Each file puts every searched text into one list
`x` of (key, text) rows, one `UNION ALL` branch per table. A key list `g` makes a surface with no
hits, or no rows, print `=0` instead of vanishing; the paste-check script confirms that `g` and `x`
hold the same keys. Where one table contributes several columns they are joined with
`concat_ws('|', …)`, so a row counts once. Parameters sit in the first CTEs: Q5b has `a`
(`CTRL_FILE_ID`) and `t` (`TERM_ROWS`); Q5c has `t` only. Q5's `b_snip` Drive snippets are not
carried (with them the file was 4,281 bytes and left no room for terms); run Q5 when you need them.
Every table and column below resolves against `knowledge/schema_cache.json` (cached 2026-09-14;
the 2026-09-22 drift only added columns, `docs/PLATFORM_FACTS.md` "The schema cache goes stale"),
and every column is `text` or `character varying`.

What they search, table by table. "Rows on record" is what earlier tasks saw. A key that had rows
must not print `0/0` in `a_control`.

| Key | File | Table | Columns | Rows on record |
|---|---|---|---|---|
| `drive` | Q5b | `gdrive.drive_files` | `name`, `description`, `content_text` | yes (`CTRL_FILE_ID`) |
| `docs` | Q5b | `gdocs.docs_documents` | `title`, `body_text` | yes (task 001 round 18 D5) |
| `sheets` | Q5b | `gsheets.sheets_sheets` | `title`, `grid_json` | yes (`docs/PLATFORM_FACTS.md`, round9 H3) |
| `slides` | Q5b | `gslides.slides_page_elements` | `text` | yes: 78 decks whose text is nowhere else; their Drive bodies are empty (`docs/PLATFORM_FACTS.md`) |
| `gcal` | Q5b | `gcal.gcal_events` | `summary`, `description`, `location` | yes (`task/2_findings.md` L608) |
| `gcal_cal` | Q5b | `gcal.gcal_calendars` | `summary`, `description` | no count |
| `gmail` | Q5b | `gmail.gmail_messages` | `subject`, `body_text` | yes, about 104k (task 001 catalog estimate, below) |
| `slack` | Q5b | `slack.slack_messages` | `text` | yes, about 687k (same estimate) |
| `slack_chan` | Q5b | `slack.slack_channels` | `name`, `topic`, `purpose` | yes, about 985 (same estimate) |
| `slack_file` | Q5b | `slack.slack_files` | `name`, `title`, `preview`, `content_inline` | yes, about 53k (same estimate) |
| `slack_draft` | Q5b | `slack.slack_drafts`, `slack.slack_scheduled_messages` | `text` in each | no count |
| `sf_review` | Q5b | `snowflake.wh_analytics__marketing__store_reviews`; `snowflake.wh_analytics__marketing__app_store_reviews` | `"TITLE"`, `"BODY"`; `"REVIEW_TEXT"` | no count |
| `sf_key` | Q5b | `snowflake.wh_analytics__marketing__ad_spend`; `snowflake.wh_analytics__marketing__ua_spend_unified_v2` | `"GAME_ID"`, `"NETWORK"`, `"CAMPAIGN_KEY"`; `"TITLE_ID"`, `"NETWORK_NAME"`, `"CAMPAIGN_KEY"` | yes, 2,418 each (task 001 `…/qp/round4.p1/T1.json`) |
| `gh_commit` | Q5c | `github.github_commits` | `message` | yes |
| `gh_pr` | Q5c | `github.github_pull_requests` | `title`, `body` | yes (37 on Combo-Fighters, `task/findings/reachability_ledger.md` L596) |
| `gh_issue` | Q5c | `github.github_issues` | `title`, `body` | **0 at task 004**, all 16 repositories (`task/2_findings.md` L275) |
| `gh_comment` | Q5c | `github.github_pr_comments`, `github.github_reviews`, `github.github_review_comments` | `body` in each | no count |
| `gh_release` | Q5c | `github.github_releases`; `github.github_tags` | `name`, `body`; `message` | **0 at task 004** (`task/2_findings.md` L275, L573) |
| `gh_repo` | Q5c | `github.github_repositories`; `github.github_branches` | `name`, `description`; `name` | yes (16 repositories) |
| `linear` | Q5c | `linear.linear_issues` | `title`, `description` | yes |
| `linear_comment` | Q5c | `linear.linear_comments` | `body` | no count |
| `linear_project` | Q5c | `linear.linear_projects` | `name`, `summary`, `description` | yes (2 named, `task/findings/reachability_ledger.md` L597) |
| `linear_team` | Q5c | `linear.linear_teams` | `name`, `description` | yes (5, `docs/PLATFORM_FACTS.md` "ID and value formats") |
| `trello` | Q5c | `trello.trello_cards` | `name`, `desc` | yes |
| `trello_action` | Q5c | `trello.trello_actions` | `data_json` | yes (`docs/PLATFORM_FACTS.md`, round5 T5) |
| `trello_board` | Q5c | `trello.trello_boards`; `trello.trello_lists` | `name`, `desc`; `name` | yes |
| `trello_check` | Q5c | `trello.trello_checklists`, `trello.trello_check_items` | `name` in each | no count |
| `confluence` | Q5c | `confluence.confluence_pages` | `title`, `body` | yes |
| `cf_comment` | Q5c | `confluence.confluence_comments` | `body` | no count |
| `cf_version` | Q5c | `confluence.confluence_page_versions` | `title`, `body`, `message` | no count |
| `cf_space` | Q5c | `confluence.confluence_spaces` | `name`, `description` | yes (4, `docs/PLATFORM_FACTS.md` "ID and value formats") |

That is twelve services: the eight the uniqueness check was first written for (Drive, Slack,
GitHub, Linear, Trello, Gmail, Confluence, Snowflake), plus Docs and Sheets (whose text Drive holds
in another form), Slides (whose text Drive lacks) and Calendar. **A zero proves nothing about what
is not in the table above.** Not searched, and the follow-up before claiming uniqueness there:

- **Snowflake, 50 of 54 tables.** The cache holds columns for only the 8
  `wh_analytics__marketing__*` tables. The other 46 (the five `snowflake_*` metadata tables and the
  game_events, monetization, raw_telemetry, finance, information_schema and live_ops tables) cannot
  be named without guessing columns: run I1b, refresh the cache, then extend Q5b. Four of the 8
  cached tables are also left out: `ad_spend_daily`, `install_events`, `install_attribution` and
  `singular_installs_raw`, whose text columns are game, channel, device, OS, platform and campaign
  codes by day or by install. So are `TOPIC_BUCKET`, the JSON columns (`REVIEW_META`,
  `SOURCE_META`, `INSTALL_META`, `EVENT_VALUE`), and country, platform and version codes. Snowflake
  has no document bodies: only the two review tables hold prose, and `sf_key` searches the
  name-like columns of the two spend tables, where a game or campaign name would show. The names
  are double-quoted because the cache records them in upper case and task 001 queried them quoted
  (`Archive/task001_robert_mktg-gtm_retrieval/qp/round4.p1.sql`).
- **Other columns of searched tables.** Gmail `body_html` and `snippet` (the HTML part and a
  preview). `body_html` would roughly double the text scanned in a table of about 1,245 MB, so for
  a Gmail zero that decides a row, re-count on `body_html`. Pull-request `head_ref` and `base_ref`
  (branch names, in `gh_repo` while the branch still exists), review-comment `diff_hunk` (code), and
  `docs_documents.style_runs_json` (formatting).
- **Titles held elsewhere.** `gsheets.sheets_spreadsheets.title` and
  `gslides.slides_presentations.title`. Their files also appear in `drive_files` by name
  (spreadsheets as `<title>.xlsx`, `docs/PLATFORM_FACTS.md`; 78 decks in each), so `drive` counts
  them. `gdrive.drive_sheets` is empty (`docs/PLATFORM_FACTS.md`, round10 P1).
  `gslides.slides_pages` holds layout only.
- **Attachments.** `gmail.gmail_attachments` (`data_b64` is base64, which `ILIKE` cannot search),
  `linear.linear_attachments`, `trello.trello_attachments` and `confluence.confluence_attachments`
  (names and paths only in the cache). Open the attachment. Repository file contents are not in the
  database at all (`task/0_STATUS.md` L1066–1070).
- **Labels.** `github.github_labels`, `trello.trello_labels`, `confluence.confluence_labels`,
  `gmail.gmail_labels`, and the `labels_json` columns on issues and pull requests. Search them
  directly if a label could carry the fact.
- **People and directories.** `contacts.contacts` and every user or member table (`slack_users`,
  `github_users`, `linear_users`, `trello_members`, `confluence_users`, `drive_users`,
  `gmail_users`), plus `trello.trello_organizations`. Use I3 for identity.
- **No written text.** IDs, counters, states and logs: `github_pull_request_commits`,
  `github_commit_map`, `github_timeline_events`, `linear_team_memberships`,
  `linear_workflow_states`, `gmail_threads`, `gmail_label_user_counters`, `slack_emojis`, every
  `_workspace_contract`, and `public._changelog`.
- **Tables added since the cache**, such as `github.github_reactions` and `slack.slack_meta`
  (`docs/PLATFORM_FACTS.md` "The schema cache goes stale"). Refresh the cache before extending.

Reading the output:

- **The controls.** Q5b's first `a_control` row is Q5's proven-file body check. The other row in
  each file prints `key=text/rows` for every surface: rows with any non-empty searched text, over
  all rows. Text 0 with rows above 0 means the columns are wrong, or empty everywhere: open a row
  before trusting any zero for that key. `0/0` means the table is empty, so its zero is real. But a
  key with rows on record should not print `0/0`; if it does, the universe changed or the paste hit
  the wrong database. At task 004 `gh_issue` and `gh_release` would have printed `0/0`. Where a
  key includes a title or name that is always filled (Drive, Docs, Sheets, cards, pages,
  repositories), text is close to rows whatever the body holds, so there the control shows little
  more than that rows exist. It is sharpest on body-only keys such as `slides`, `slack`,
  `gh_commit`, `gh_comment`, `cf_comment` and `trello_action`. None of this shows that a term would
  match: for that, add a `TERM_ROWS` row for a term already seen on the surface in question, as Q1
  does with `CTRL_TERM`.
- **The counts** are rows, not occurrences. `sf_key` counts spend rows, one per day, network and
  country, so a game id matches many rows: read it as present or absent. `trello_action` repeats
  card, list and board names inside `data_json` on every create and update (`docs/PLATFORM_FACTS.md`,
  Trello `data_json`). A hit there that also hits `trello` or `trello_board` is the same name, not a
  second source. Task 001 found no `commentCard` actions on the UA/BD board
  (`Archive/task001_robert_mktg-gtm_retrieval/15_redesign_v3_plan.md` L97). A `cf_version` hit
  without a `confluence` hit is a fact the current page no longer shows. In `ILIKE`, `_` matches
  any one character, so `combo_fighter` also counts `combo fighter`, as in Q5. Confluence stores
  `body` with a `body_format`; if that is markup, a term split by a tag will not match, so open the
  page before trusting a Confluence zero. Every count is god-mode population. Confluence and
  Snowflake are unclassified for ACL (V2-03 §3; `docs/PLATFORM_FACTS.md` P64), so a hit there says
  the fact exists, not that the persona can read it.
- **Cost.** Each term scans every listed column once. The largest tables are Slack messages and
  Gmail messages (about 687k rows / 708 MB and 104k rows / 1,245 MB in task 001's catalog estimate,
  `Archive/task001_robert_mktg-gtm_retrieval/qp/round3.p1/digest.md` V3). If a paste times out,
  split `TERM_ROWS` across pastes rather than dropping surfaces.

**Q6.** No saved result. Its `persona_member` and `f_chansize` filters treat `members_json` as
reach, which is the member-only predicate below.

**Slack has two read predicates, and a task picks one in writing** (`docs/AUTHORING.md` §2):

| Predicate | SQL | Basis | Task 004 count |
|---|---|---|---|
| **Member-only (policy-safe; the default for graded evidence)** | persona in `members_json`, public or private | V2-03 §3: "only channels the persona is a member of"; QC V2 row 2's notes tell the reviewer to check Slack membership | 112 |
| **Runtime-observed** | public, or private with the persona in `members_json` | A public non-member channel (`chromatic-maps`) returned full content in a real run (`task/v8/sandbox/reachability.md` L57–88) | 146 (70 public + 76 member-private) |

Q7's `MEMBER_ONLY` switch selects one; S3's `d_cohort` prints both. Task 004 shipped the
runtime-observed set. Using it on a new task means relying on reads V2-03 §3 says the persona
cannot make, which V2-03 §9 fails if `/prompt` or QC reads the policy literally: log the choice
(OC-14, ND-02 in `docs/V2_MIGRATION.md`) with the trajectory evidence, as `FE §4.4` explains. One
catch: `slack_channels_list` returns no membership field (task 004's runs), so the agent cannot
enumerate the member-only set from a listing. A whole-workspace channel cohort like task 004's
exists only under the runtime predicate.

**Q7.** Supersedes round 26, whose SQL and results are not on disk. Round 26 omitted the
`slack_users.is_bot` join, so bot accounts posting with a NULL message-level `bot_id` counted as
people: max gap 205 against a true 567 (`task/v8/queries/s30_ground_truth.sql` header;
`task/SANDBOX_QUESTIONS.md` L216–226). Do not truncate names: round 26 cut them at 30 characters
and 13 of 119 rows could not be matched back. `MEMBER_ONLY` has no default on purpose: the
`{{` paste check refuses the file until you choose, and `a_control` prints `rule=member_only` or
`rule=public_or_member` so the saved result says which set it covers. Two further open choices:

- `h.subtype IS NULL` excludes every subtype. Round 20 recorded that rule as too strict because
  `thread_broadcast` is human content on five channels, and proposed
  `subtype IS DISTINCT FROM 'bot_message'` instead (`task/0_STATUS.md` L630–634). The shipped rule
  kept "no subtype" (`task/v8/10_forms.txt` L184). Nobody recorded whether any of the 119 rows
  moves under the other rule. Run both and compare before a rubric depends on it.
- `c.name NOT LIKE 'FC:%'` drops canvas and file entries that the channel list returns as channels
  (28 of 147 in task 004). Remove it only if those entries belong in the cohort.

**S1.** `b_msg` samples by `subtype IS NULL AND bot_id IS NULL` only, so it can return bot-account
posts. That is harmless for copying shapes; do not reuse its filter as a "person" test.

**S2a, S2b.** The stored source `task/v8/queries/s28_clear_v7_seed.sql` carries line-number residue
on L12 (`10|DELETE FROM`) and L22 (`20|COMMIT;`), so as stored it is not valid SQL; these copies
are clean. The source sets 2437 guarded by 2438: `COUNTER_SET` is the value written; `COUNTER_GUARD` is the value required first. It deletes the issue but not any changelog rows the earlier seed wrote; the record does
not say whether that mattered. Under V2 the injection SQL is re-injected into a fresh environment
(V2-02 §7), so a clearing script like this is workspace hygiene, not part of what you submit, and
ground truth must be what base data plus the submitted SQL produces.

**S3.** `c_messages` counts seeded messages as human without the `is_bot` join. That is fine for
rows you wrote as real users, and wrong anywhere else. `d_cohort` prints `member=` and
`public_or_member=` (the two predicates in the Q6 note); the source printed only the second.

**S4a.** Run it **before** the seed or not at all. Run after, it only describes what you did
(`task/0_STATUS.md` L45–47). `a_issue` returns a row when the target already exists (a guarded
update); for a fresh insert it should return nothing.

**S5.** Written against a Linear description. For a Slack-thread seed the same two checks
(`d_plainwords`, `e_no_answer_leak`) need `slack.slack_messages.text` instead; that is an edit, not
a copy.

## Q7 as a generic ground-truth skeleton

Q7 is the query whose output became the shipped ground truth. Its
structure carries over to a task whose deliverable is not a last-human channel register; its grain
does not. The block below is **illustrative and not yet run**: it was checked only by the paste
checks and by a Postgres 17 parse with its placeholders filled (results under Paste rules).

Keep:

- **The four sections, in order.** `a_control` first, pinning values already known true, with the
  expected value in the label (`expect_…`). Then `b_totals`, the headline numbers a rubric grades;
  `c_stats`, the supporting figures; and `d_row`, one row per cohort member.
- **One derivation.** Every section reads the same final CTE (`calc`), so totals and rows cannot
  disagree.
- **Untruncated rows.** `k` is the full name. Round 26 cut names at 30 characters and 13 of 119 rows
  could not be matched back (Q7 note). If names can repeat, put the id in `k` too.
- **Parameters in one CTE at the top** (`a`). If the cohort has a predicate choice, make it a
  parameter and print it in `a_control`, as Q7 prints `rule=`. For a Slack cohort the choice is
  `MEMBER_ONLY`, with no default in the SQL (Q7 note), printed as `rule=member_only` or
  `rule=public_or_member`, and the design logs the choice (`docs/AUTHORING.md` §2).
- **One paste**, output `sec, k, v`, `ORDER BY 1, 2`.

Replace the grain:

- **The cohort CTE** (Q7's `coh`, the channels) becomes one row per item the deliverable lists.
- **The per-row derivation** (Q7's `m`, `agg` and `calc`: messages, the `is_human` test, last dates
  and gap) becomes whatever each item's graded values are computed from. If they come from the
  item's own row, drop `ev` and compute them in `calc`.
- **The control and headline expressions** change to the new values; their places do not.

```sql
WITH a(p) AS (
  VALUES ('{{PARAM}}')
),
coh AS (
  SELECT x.{{COHORT_ID}} AS id, x.{{COHORT_NAME}} AS name
  FROM {{COHORT_TABLE}} x
  WHERE {{COHORT_WHERE}}
),
ev AS (
  SELECT e.{{EVENT_FK}} AS id, e.{{EVENT_TS}}::timestamptz AS ts,
         ({{EVENT_COUNTS}}) AS counts
  FROM {{EVENT_TABLE}} e
  WHERE e.{{EVENT_FK}} IN (SELECT id FROM coh)
),
calc AS (
  SELECT c.id, c.name,
         count(ev.id) FILTER (WHERE ev.counts) AS n,
         max(ev.ts) FILTER (WHERE ev.counts) AS last_counted,
         max(ev.ts) AS last_any
  FROM coh c
  LEFT JOIN ev ON ev.id = c.id
  GROUP BY c.id, c.name
)
SELECT 'a_control' AS sec,
       'cohort + known row' AS k,
       'rows=' || count(*)::text ||
       ' n_ctrl=' || coalesce(max(n) FILTER (
           WHERE name = '{{CTRL_ROW_NAME}}')::text, '-') ||
       ' expect_{{EXPECT_CONTROL}}' AS v
FROM calc
UNION ALL
SELECT 'b_totals' AS sec,
       'the headline numbers' AS k,
       'covered=' || count(*)::text ||
       ' flagged=' || count(*) FILTER (WHERE {{FLAG_WHERE}})::text AS v
FROM calc
UNION ALL
SELECT 'c_stats' AS sec,
       'supporting figures' AS k,
       'none=' || count(*) FILTER (WHERE n = 0)::text ||
       ' max_n=' || coalesce(max(n)::text, '-') ||
       ' median_n=' || coalesce(
           percentile_cont(0.5) WITHIN GROUP (ORDER BY n)::text, '-') AS v
FROM calc
UNION ALL
SELECT 'd_row' AS sec,
       name AS k,
       'n=' || n::text ||
       ' last=' || coalesce(to_char(last_counted, 'YYYY-MM-DD'), 'NONE') ||
       ' lastentry=' || coalesce(to_char(last_any, 'YYYY-MM-DD'), '-') AS v
FROM calc
ORDER BY 1, 2;
```

These tokens belong to this block only, so they are not in the Placeholders table.

| Token | Fill with |
|---|---|
| `PARAM` | A value `COHORT_WHERE` reads as `(SELECT p FROM a)`. Drop `a` if there is none |
| `COHORT_TABLE`, `COHORT_ID`, `COHORT_NAME` | The table of items, its key, and the full name printed as `k` |
| `COHORT_WHERE` | A condition on `x` that picks the items |
| `EVENT_TABLE`, `EVENT_FK`, `EVENT_TS` | The table of per-item events, its column matching `COHORT_ID`, and its timestamp. The `::timestamptz` cast is there because Linear and Confluence store timestamps as `character varying` (`knowledge/schema_cache.json`) |
| `EVENT_COUNTS` | A condition on `e`: which events count (Q7's `is_human`) |
| `CTRL_ROW_NAME` | A row whose `n` is already known |
| `EXPECT_CONTROL` | The row count and that `n`, as in Q7 (`119_…`) |
| `FLAG_WHERE` | A condition on `calc` columns: the rows the headline is about (Q7's `misleading`) |

The parse check filled it with Confluence spaces as the cohort and their pages as events.

## Not copied, and why

| What | Why |
|---|---|
| Rounds 02–20 investigation SQL | The record of what did not work (`FE §5`). Their facts that survived are listed there |
| `round01/s2_surfaces.sql` | Document and deck inventory for one persona; superseded by the finding that bodies are one call per record (`task/findings/tool_catalog_analysis.md` §1) |
| `round12/r12a`–`r12f` ACL grids | Written, never run: no result on disk (`task/findings/reachability_ledger.md` §8.1). God-mode SQL cannot settle persona reach anyway (same file, §3d) |
| Round 26 | Directory empty. Superseded by Q7 |
| `tools/hgq` output | Its `compose()` writes `--` header and per-block comments and packs results with `jsonb_agg` (`tools/hgq/core.py` L221–258). Both conflict with paste rule 1 and the plain-row shape adopted in task 004. Task 002 recorded four SQL error round-trips from not reusing it (retro L-32), so it is not useless; strip the comments before pasting |
| Tool-propensity counting | Python, not SQL: `task/evidence/audit_optionA_propensity.py` (`FE §4.1`) |
