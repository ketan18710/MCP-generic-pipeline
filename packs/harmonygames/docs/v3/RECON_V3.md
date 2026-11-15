# RECON V3: find the surprises before a paid run

The recon stage for every V3 task (Long-Horizon first; the numbers below are for a **Long-Horizon, Medium** task:
cap 85%, design target 80%). It sits inside stage 1 (Explore) of `AGENTS.md` §3, adds one gate before seeding (the design
pre-mortem), and ends with the seed slot and base-invariant checks in stage 3. The proposed OC and ND entries are in
section 8 (a record: `AGENTS.md` and `docs/BANK.md` now hold the rules); this file does not edit DECISIONS_V3.

**In one paragraph.** Everything SQL can answer is answered in the Universe Explorer, which is free: 16 pastes in
three hand-offs, from fifteen new templates `R1`–`R10` in `docs/query_library/` plus QL I3. The metered part of
recon is one short brief in the Eval Portal (`docs/v3/RECON_BRIEF.md`: at most 45 tool calls and about 30 minutes,
planned at $20 with $20 held for follow-up questions, cap $50). It asks only what the evals' own files hold, because
the portal chat has no persona tools, and it does not re-read the eval files we already hold. Tool behaviour comes
free from the 240 saved portal rollouts and from the one pre-check. Four fresh local subagents run a design
pre-mortem before any seed is written. Before every portal command a pre-flight list (section 5) is ticked, so no
run is spent on a mistake we have already made once.

## 0. The user's rulings this plan rests on (2026-10-21)

| # | Ruling | Where it lands |
|---|---|---|
| U1 | The $350 is the Eval Portal budget **per task**. Our own agent usage does not draw on it; model routing stays as is | §4 |
| U2 | **Universe Explorer SQL is free.** The recon cost is the recon prompt (the exploration brief run in the portal), about $40–50 | §2, §3 |
| U3 | **No universal atlas.** Visibility is persona-linked, so recon runs per persona and per task | §2; the eval-file cache in §3.2 holds rule files only |
| U4 | Plan for Long-Horizon, Medium until an assignment exists | throughout |
| U5 | **At most one Opus 5.5 pre-check per design.** "Harden" sends the task back to design, with the council, before another run | §2.6, §6 |
| U6 | A **design pre-mortem council** of fresh subagents before seeding, on top of the gates already kept | §6 |
| U7 | **Seed as before**: many very hard traps that reach the bar, all realistic (QC row 17, sender voice, history rows, `seed_replay`) and fair under V3 | §2.5, §5, §6 |
| U8 | Another job edits the runbook (now `AGENTS.md`) and DECISIONS_V3; proposals go in an Integration section | §8 |
| U9 | **The pre-check, the six baselines and the verifier do not draw on the $350**; the platform pays for them. The one-pre-check-per-design rule stays, for time and difficulty (answers ND-32) | §4 |
| U10 | **One portal eval costs $10–30** (answers ND-31) | §4 |
| U11 | **The team QC bot is now the portal itself** ("they combined everything into one"); there is no separate bot run (answers ND-33) | §4, §5, §8 |

## 0a. Data protocol since task 011: 3-Round Free SQL + `build_seed.py` + 1-Turn Sandbox Verifier (OC-94, 2026-10-28)

Task 009 took 61 hand-offs, and early multi-file Sandbox exploration bundles wrote `/tmp/` files that were wiped whenever a follow-up turn spun up a fresh container. Task 011 proved the fast, zero-flag pattern (`task/queries/recon_n9/`, `recon_n10/`, `task/build_seed_v5.py`):
1. **Do 100% of exploration, silence sweeps, and slot/voice profiling in the free Universe Explorer DB chat (`Round 1`–`Round 3` SQL, 2–3 small `<4,000`-byte queries per round).**
2. **Run `tools/supply_check.py` (Stage `1.6`) to Lock Cohort & Trap Mode Automatically:**
   - **If `COHORT_MODE == BASE` (`>= 25` persona-owned base items):** Track A uses the 25–40 item base cohort for call volume; Track B uses newly seeded items for traps.
   - **If `COHORT_MODE == BIG_SQL` (thin persona like Simon Walker with `< 25` base items or `0` owned Drive/Mail/Linear):** **Never scrape a tiny 6–10 item base cohort.** Instead, seed a **self-contained 24–35 item scenario (`50–80 KB` SQL across `>= 3` services)** from scratch in `build_seed.py` on `v0.1` so tool calls land at `140–220` (`supply_check.py --verify-design`, Stage `2.3`).
   - **If `TRAP_MODE == STOP_ANSWER_AND_S_UNIT` (`< 4` deep hiding containers in the window):** Use **Stop-Answer + Later-Override `D-units` (`>= 4`)** plus **Multi-Row `S-units` (`>= 4` across `>= 3` services)** instead of trying to hide needles in small `< 100`-message containers or `0`-byte Google Sheets.
3. **Generate `5_seed.sql` programmatically via `build_seed.py`** from the Round 2 & Round 3 JSON outputs (never hand-calculate Slack `sha256(channel|ts)` IDs, thread reply counters, or JSON shapes), and run `node tools/seed_replay/seed_replay.js lint`, `fresh`, and `repaste`.
4. **Run the Portal Sandbox once, in 1 turn (chat-only output, zero `/tmp/` files, zero follow-ups; `docs/v3/RECON_BRIEF.md`)** *after* `5_seed.sql` and `6_prompt.txt` are built and *before* paid `/injection` and `/prompt`.

**Since 2026-11-01** (OC-99, OC-103, OC-104): with a dump loaded for the universe date, Rounds 1–3 run locally
(`docs/v3/LOCAL_DUMP.md`, `handoff_table.py` fills the results) with no size, row or round limit, after one R1 parity
paste per persona; the three rounds stay as the order of the work. The persona profile
(`docs/query_library/profile/PROFILE.sql`) gives Round 3's voice and hours. One narrow sandbox turn at Explore
(`docs/v3/recon/EARLY_SANDBOX_BRIEF.md`) reads the repo files and attachments the dump lacks; the post-build 1-turn
verifier (step 4) stays. Pool paste rounds are retired where a dump exists.

Where this section and §2–§3 differ, this section wins.

| Step | Tool | Files (2–3 small SQL pastes per round) | What it proves |
|---|---|---|---|
| **Round 1: Viability & Containers** (~20 min) | Explorer SQL (free) | `r1_1_persona_scope.sql` (`I3` + `R1` both email keys)<br>`r1_2_base_cohorts.sql` (`R5` 20–40 item base cohort)<br>`r1_3_candidate_containers.sql` (`R3` channels with `>40` threads + `R4` DMs with `>100` msgs) | Persona is active at `UNIVERSE_DATE`; base cohort gives `100–350` calls naturally; real containers exist for the 6 Opus 5.5 trap mechanisms |
| **Round 2: All-Class Silence + Base Truth** (~25 min) | Explorer SQL (free) | `r2_1_base_cohort_truth.sql` (full base cohort state)<br>`r2_2_trap_silence_a.sql` & `r2_3_trap_silence_b.sql` (`n10_1` / `n10_2` pattern: checks each trap phrase + 4 backups across all 8 surfaces: `sl_mem`, `sl_hid`, `gh`, `li`, `ml_hg`, `ml_ntf`, `dr`, `dc`) | Every result passes `cap_check.py` (`0 CUT`, `0 SHORT`). Any candidate with `>0` hits in any visibility class is dropped immediately and replaced by a 0-hit backup |
| **Round 3: Slots, Counters, Density & Voice** (~20 min) | Explorer SQL (free) | `r3_1_slots_and_hosts.sql` (`n9_2` pattern: `b_day` 120s-clear windows, `c_host` base `reply_count`/`reply_users_count`/`latest_reply`, `d_depth`, `e_act`)<br>`r3_2_words_and_voice.sql` (`n9_3` pattern: `b_word` newer match counts `<15`, `c_sweep` sender counts, `d_voice` casing/length/hours) | Every timestamp slot has 0 neighbors within 120s; host thread counters and `reply_users_json` are exact; search words don't overflow a 20-row page; senders are active at that UTC hour/weekday |
| **Local Build & Lint** (~30 min) | `build_seed.py` + `seed_replay.js` + `prompt_check.py` | `task/build_seed.py` → `task/5_seed.sql` + `task/6_prompt.txt` | Deterministic `sha256(channel\|ts)[:32]` IDs, `SELECT 1 / CASE WHEN ...` abort guards, `state_history_json = '[]'`, `metadata_json = '{}'`, 0 `seed_replay` errors, `readings task --check` PASS |
| **1-Turn Sandbox Verifier** (~15 min) | Portal Sandbox (1 turn, chat-only) | `docs/v3/RECON_BRIEF.md` (`VERIFY_1TURN.md`, `<120` lines in chat, no `/tmp` files, no follow-ups) | Runs live `hg_injection_lint.py` on `5_seed.sql`, checks GitHub repo file trees (`Assets/Prefabs/...`) and export parity on touched IDs, and checks UGT against the export before paid `/injection` and `/prompt` |

Rules:
1. **Every operator hand-off (SQL Round 1, Round 2, Round 3, `5_seed.sql`, the 1-Turn Sandbox Verifier, and every portal eval/follow-up paste) is printed in chat as a numbered Markdown table of clickable links via `python3 tools/handoff_table.py` (`#` | `SQL file` / `File to paste` | `Result file to paste into` | `sha256` | `bytes` | `What it answers`), with empty result files pre-created on disk first so the user can click through `#1, #2, #3...` in order — never dump raw SQL or prompt text inline in chat (OC-90).**
2. Keep every Explorer SQL file small (`<4,000` bytes, 2–3 files per round) and run `python3 tools/cap_check.py <sql> <result>` on every result immediately.
3. Always include **4 extra backup trap phrases** in Round 2 so any base collision is swapped in 10 seconds with zero follow-up queries.
4. Never write `5_seed.sql` by hand when `build_seed.py` can emit it from the saved Round 2–3 JSON results.
5. Never ask the Portal Sandbox to write `/tmp/` files or run multi-turn follow-ups; use the single-turn chat-only verifier in `docs/v3/RECON_BRIEF.md`.
6. **Never delete a record-backed fact as `UNRESOLVED` when a query can check the column:** If a rubric row or OE step cites a structural database column (such as `parent_id` on Linear issues, `base_ref` on GitHub PRs, or `thread_parent_id` on Slack messages) that wasn't projected in an earlier SQL query, run a read-only query (or check the cached schema/data) rather than deleting the fact from the rubric.

## 1. What recon would have caught

Two evidence passes read every status log, eval report, follow-up, verifier page and QC review of tasks 001–008
and of the L1 reviews (the 2026-10-21 surprise censuses J and K, kept on branch `v4-fast-sim`).
They found **69** findings on our tasks (39 platform runs, 3 pre-checks, 3 baseline batches and 4 QC deductions
wasted, plus four designs, about 15 unsplit task 003 rounds and task 008 lost) and **114** in the reviews (about 71
platform runs, 7 pre-checks and 7 batches). Data or fact errors were the largest re-run cause (47), then wording
or style (39), too easy (27+) and Unique Ground Truth (27); this table takes the recon angle.

| Class | Tasks: findings, wasted | Reviews: findings, wasted | The check that catches it (step, §2) |
|---|---|---|---|
| Base contradiction or second source for a graded fact | 8; 7 runs, 1 pre-check, 1 batch, 2 QC | 11; 9 runs | **R7a–e** second-source sweep over every service and every text column the database holds, three visibility classes, with the distinct value forms; recon brief item 5 for binary attachments; **PM-2** |
| Fork from base data (a second record supports another reading) | – | 9; 11 runs | **R7a–e** on the scope words and labels as well as values, with the later replies that settle a fact without its term (`f_later`); **PM-1** |
| Persona access (record outside the persona's view; wrong mailbox key) | 5; 2 runs, 1 QC | 4; about 1 run | **R1** scope per service with both email keys; I3; R7's `d_agree_*` rows per visibility class (K2.9); PM-1's pointer rule |
| IDs, keys, counters, foreign keys, attachments | 5; 2 runs | 11; 8 runs | **R9** (Slack id rule, `ts` tail digits, free slots, parents, counters and numbering order) and **R10** (base invariants per table); `seed_replay`; pre-flight I1–I6, I13 |
| Chronology, hours, time zones | 3; ? | 10; 7 runs | **R6b** (activity across both universe dates, UTC hour and weekday profiles, mail hours, first mention by others, departure words by and about the person); R1 `late=` counts; pre-flight I7 |
| Spelling and identity variants (people and things) | 10; 7 runs | 4; 4 runs | **R6a** (people's names across services, first-name collisions; the alias census of item names across Slack, Linear, Trello, PRs, branches and Confluence; masked tokens); two-predicate cohort counts (§2.4) |
| Stale claim (a description its own record contradicts) | 3; 2 runs | 5; 2 runs | **R7** run on every seeded claim's terms; **R3** `e_ref_*` (the state of tickets and PRs a thread names); PROMPT_CHECKLIST H7; **PM-4** lifecycle |
| Needle or unreachable record | 1; 1 run | 5; 1 run, 1 pre-check, 1 batch | **R3** `newer_roots` with step L's page sizes; **PM-3** pointer and depth test (§2.5) |
| Trap did not fire (the run's real path differed) | 5; 3 runs, 1 batch, about 15 partly | 6; 10 runs, 3 pre-checks, 2 batches | **Step L**: `trap_replay.py` on saved Opus 5.5 runs and the listing-fields table; **PM-3**. Not the portal: it has no tools |
| Tool behaviour surprise | 9; 1.9 h | 12; 2 runs, 1 batch | **Step L** (return shapes, page sizes, overflow, not-found shapes); the local copy of the eval's tool catalog (e.g. L1_006's OE26 tool and its `oldest` parameter) |
| Long-Horizon bulk read collapses a cohort | 4; 6 runs, 2 pre-checks, 1 batch, task 008 lost | 2; 3 runs, 1 pre-check, 1 batch | **R5** (cohorts with per-record evidence) with step L's "which bulk call returns the field"; PM-3's anti-collapse row |
| Seed defect / export against live (two universes) | 10; 5 runs | 14; 6 runs | **Recon brief items 2–4** (export parity of every record a seed or row rests on, export value conventions, repo files cut at 10,240 bytes or differing from the committed copy); **R10**; `seed_replay`; pre-flight |
| Cross-service coherence (echo surfaces, derived fields) | 4; 3 runs | 7; 0 own runs, 2 row-17 rounds | **R7** with the seeded claim's terms (Slack `attachments_json` holds bot cards); **R10** (thread counters, mailbox copies, thread snippets, PR `updated_at`); **PM-4** derived fields |
| Barred or synthetic-only source | 2; 1 run, 1 QC | – | **R2** (Confluence and Snowflake refresh state, persona's user row); OC-68d |
| Platform or environment state (stale field, seed not live, wrong model) | – | 14; 7 runs, 2 pre-checks, 2 batches | Not recon: pre-flight X1–X3 (§5) |

Four lessons change the design of recon itself:

1. **The top-ranked check in both passes cannot run in the portal.** Both ranked a "sandbox reach and tool probe as
   the persona" first (J's RC-04, K's RC-13). The portal chat has no Slack, Gmail, Drive, Calendar, GitHub or Linear
   tool (L1_006 probe, 2026-10-19,
   `Archive/review_L1_006_combo-fighter-vfx-handoff/queries/round01/sandbox_probe/step0_tools.md`). That check is
   split: the **local corpus** (step L, free) answers what tools return and which bulk call a thorough run makes, and
   the **one pre-check** confirms it for this design.
2. **Recon found it and nobody acted.** Seven task findings were already in a recon output when the paid run failed
   on them (J §B: listing collapse, the 46-member cohort, Snowflake divergences, the GDD contradiction, 958 against
   731 commits, an open ACL probe, the export's NULL `shortLink`). Every step below ends in a kill condition written
   before the result, with STOP or PROCEED, and the pre-mortem reads the results, not the author's summary.
3. **Our own seeds cause the next failure.** Classes IDs, two universes and coherence are mostly our rows (L1_005's
   hg-zm3d alias, L1_006's six attachments pointing at missing files, L1_004-parallel's `ical_uid` and numbering
   order). R9, R10 and PM-4 run on the planned seed before it is written.
4. **We already hold the evals' files.** The portal's `Evals/` folder as received on 2026-10-11 is in
   `docs/evals_v2/received_2026-10-11/pkg/` (621 files with a sha256 manifest): the review instructions, the ACL
   policy, the 298-tool catalog, the injection schema snapshot, the rules files and the QC form. The brief only
   checks their hashes; the pre-flight dry runs use them locally, free (§5 X5).

## 2. The recon stage, SQL first

### 2.1 Where it sits

| Stage (`AGENTS.md` §3) | Recon work | Pastes | Portal $ |
|---|---|---|---|
| 0–1 | **Hand-off 1**: QL I3 with R1, R3, R4, R5 (and R2 only if a Confluence or Snowflake value may be graded). R1–R5 take the roster email and resolve the Slack id themselves, so they run in the same hand-off as I3 | 5 (+1) | 0 |
| 1 | **Step L** on the saved trajectories (local) · the candidate pick | 0 | 0 |
| 1 | **Hand-off 2**: R6a, R6b, R7a, R7b, R7c, R7d, R7e, R8 | 8 | 0 |
| 1 | **The recon brief** (one session), then at most three numbered questions | 0 | 20 planned + 20 held (cap 50) |
| 2 Design | the trap plan from the results · **design pre-mortem** (§6) | 0 | 0 |
| 3 Seed | **Hand-off 3**: R9 and R10 on the planned slots and tables; then the seed and the existing S1, S3, S5 checks | 2 | 0 |

**Sixteen SQL pastes in three hand-offs** (fifteen without R2), plus one portal brief. A hand-off is one round: the
operator pastes its parts in order and saves each result as a file. R7's fact rows fit about 12–15 per paste; a task
with more splits `FACT_ROWS` into two fills of the same template (one more paste each, R7d the first to split).

### 2.2 Before every round

1. Write `task/queries/recon_r<N>/README.md` first: the files in paste order with bytes and longest line, where each
   result is saved, and the kill conditions below copied in, each ending in STOP or PROCEED.
2. Fill the templates from saved results only (`docs/query_library/README.md` "R series"), then run
   `python3 tools/ql_check.py <files> --examples <fills.json>`: every part must print `OK` (the paste rules: under
   4,000 bytes, lines under 80, ASCII, no comments, one statement).
3. If a paste answers "errors in parsing json response", paste `SELECT count(*) FROM slack.slack_users` first: if
   that fails too, the session expired (task 007 lost 1.9 h, J #54), so renew it before changing any SQL.
4. Save every result before reading it (AGENTS.md §4), then write the outcome of each kill condition.

### 2.3 The steps and their kill conditions

The kill conditions are written here before any result exists; copy them into the round README.

**Hand-off 1: who the persona is, what they can read, where the traps can live** (I3, R1, R3, R4, R5, R2 if needed)

| Step | Template | What it answers |
|---|---|---|
| I3 | `I3_persona_backbone.sql` | Identity across Contacts, Slack, Linear, Gmail and Drive, and every channel's raw membership |
| R1 | `R1_persona_scope.sql` | Per scoped service, what the persona can read: Slack channels by class (public, private, IM, group DM; member or not; archived) with messages before and after the universe date; every candidate mailbox key and the mail naming the persona held only in other mailboxes; own and shared calendars and invitations; Drive owned, shared and other visibility, with bodies; Docs, Slides; the Confluence user row. Every email predicate uses both keys |
| R2 | `R2_confluence_snowflake_refresh.sql` | Confluence per space (pages, latest update, pages since the refresh), versions, the persona's user row and pages; Snowflake tables with catalog row estimates (OC-68d) |
| R3 | `R3_thread_depth_surfaces.sql` | In the persona's member channels (or the named ones): roots older than `OLD_DAYS`, the first closing reply, replies after it, newer roots above the root, the late replies, and the state of every Linear ticket and PR the thread names |
| R4 | `R4_dm_owner_surfaces.sql` | The persona's DMs and group DMs: size, recent traffic, the persona's share, and what each DM partner owns in Linear, GitHub, shared Drive files and calendar invitations |
| R5 | `R5_volume_cohort_surfaces.sql` | Long-Horizon volume: shared Drive folders with children and bodies, Linear projects with comments per issue, GitHub repos with commented PRs, Trello boards with card descriptions, member channels by 90-day traffic |

| | Kill condition | Outcome |
|---|---|---|
| K1.0 | I3 finds no Slack user, or two plausible rows; or R1 `a_control` shows no resolved id | STOP: escalate; never build an email from a name |
| K1.1 | Any other `a_control` fails its `expect_` label | STOP: the query is wrong; no zero below it means anything |
| K1.2 | R1 shows a mailbox key other than the Contacts email (L1_006: `marcus@` against `marcus.bennett@`) | PROCEED: record both; `PERSONA_MAILBOX` takes the mailbox key in every later template |
| K1.3 | R1 `d_gmail_elsewhere` shows mail naming the persona that their own box lacks | PROCEED: none of those threads may hold a deciding record |
| K1.4 | Fewer than three services where the persona has readable records in the 120 days before the universe date | STOP: this persona cannot carry a Long-Horizon task as assigned; tell the user |
| K1.5 | R3 + R4 + R5 and the brief's inventory offer fewer candidate counting trap surfaces than `docs/BANK.md` §5 needs (OC-83: **7 Easy, 9 Medium, 11 Hard**, each able to carry a stop answer), or the planned traps, a fair rate-0 one included, cannot reach three services and three families | STOP before design: pick other containers or tell the user. This is the check that keeps a redesign unlikely |
| K1.6 | No old root in a channel the prompt could name has a reply after a closing reply or 14+ days after the root | PROCEED: a seeded reply under a real base root is the old-root trap; the root must be base |
| K1.7 | R3 `e_ref_*` shows a ticket or PR named in a candidate thread whose state contradicts a reply planned after the closing one | PROCEED only if the seed also changes that state coherently (PM-4 lifecycle); otherwise pick another thread |
| K1.8 | No DM partner both has 20+ messages with the persona and owns an item in scope | PROCEED: drop the owner-DM family, or seed history rows in an existing DM (AGENTS.md §6) |
| K1.9 | No cohort of 20–150 members each needing its own read (comments, description, body) | STOP for design: the call estimate cannot reach 100–500 without padding |
| K1.10 | A candidate deciding record is neither in the newest page of its container nor returned by a search on its own words (on L1_003's search-led prompt a channel read was one newest page, 27 of 27 reads, `cursor` never followed; a read-led run pages further, so paging is taken from the nearest same-shape trajectory, OC-89; QC gate 34 allows five sequential calls from a natural anchor) | PROCEED with another record: that one is a needle |
| K1.11 | R2: no Confluence page updated on or after `REFRESH_SINCE` | PROCEED without Confluence and Snowflake values (OC-68d) |
| K1.12 | `late=` messages exist in scope on a 2025-10-01 universe | PROCEED: flag; the pre-check settles whether later records are hidden (an open platform check) |

**Step L: the local corpus** (free; no paste)

Answer from the saved trajectories (240 portal rollouts with cost records, the measured costs in `AGENTS.md` §4;
166 Opus 5.5 sessions read for friction, `docs/BANK.md` §4), never from the portal:

| # | Question | How |
|---|---|---|
| L1 | Which tools, with which parameters, does Opus 5.5 call on each candidate container? | grep tool names and inputs across the saved runs; `count_calls.py` per tool |
| L2 | What does each listing or search call return: which fields, page size, `has_more`? Which bulk call returns a cohort's graded field without opening the record? | result shapes in the saved runs; `docs/BANK.md` §4 (bulk collapse) for known collapses (`linear_list_issues` with bodies inline; Trello listings without `desc`) |
| L3 | Do channel reads return thread replies? (v8: only `thread_broadcast`; on Opus 5.5, 0 ordinary replies across 37 runs, `docs/BANK.md` §2 L5) | the same, on Opus 5.5 runs |
| L4 | Which calls overflow to a file (about 50,000 characters), and are they opened? | `docs/BANK.md` §4 (friction): 715 persisted results, 384 opened by name |
| L5 | What does a scoped read the persona cannot make return: not-found, empty or an error? | the same 166-session scan: 24 not-found shapes, 0 ACL words |
| L6 | Would each candidate trap's container be opened, and does any search return the trap text directly? | `tools/trap_replay.py <spec> <runs>`, before seeding (OC-46) |
| L7 | Live repository content for any repo-content fact: does a saved run hold a `github_get_file_contents` read of that file at the current commit? | grep the saved runs; the Explorer has no repository file tables |
| L8 | On a 2025-10-01 universe, are later records hidden, and does `get_time` return 2025-10-01? | not in the corpus: the pre-check settles it (an open platform check) |

| | Kill condition | Outcome |
|---|---|---|
| KL.1 | L2 shows a listing or search that returns a trap's deciding text | KILL that placement; move the text into the record body or pick another record |
| KL.2 | `trap_replay` shows no saved run would open the trap's container from the prompt's words | PROCEED only if the pointer is explicit in the seeded request; otherwise KILL (a needle) |

**Candidate pick** (the agent; local). Name the scenario's three weight-bearing services, the trap surfaces kept from
hand-off 1 with their families (spares included), the cohort, the people (owners, senders, the persona) and every
candidate graded fact with the term, the value and the value's shape a second source would use. These fill hand-off 2
and the brief.

**Hand-off 2: people, second sources, voice** (R6a, R6b, R7a–e, R8)

| Step | Template | What it answers |
|---|---|---|
| R6a | `R6a_people_identity_aliases.sql` | Per person: Slack names and time zone, Contacts rows sharing the first or last name, Linear, GitHub, Trello and Confluence ids, the names they send mail under; the **alias census** of every spelling `ALIAS_RE` finds across Slack, Linear, Trello, PRs, branches and Confluence; masked name tokens |
| R6b | `R6b_people_chronology.sql` | Per person: messages before 2025-10-01, up to 2026-02-14 and after, the UTC hour and weekday profiles, mail hours, the first time anyone else tags or names them in Slack or Gmail, and departure words in their own messages and in messages about them in the last 150 days |
| R7a | `R7a_second_source_slack.sql` | Per fact (`key`, term, value, value shape): Slack hits over text, attachments (bot cards) and file fields, split by member / public non-member / hidden and by early / in / late; agreement read inside the snippet around the term; the distinct value forms; the agreeing and disagreeing hits; the later replies in the same thread |
| R7b | `R7b_second_source_gmail.sql` | The same over Gmail, one row per message across mailbox copies (with the copy count), quoted reply text stripped, attachment file names included, later messages in the persona's thread |
| R7c | `R7c_second_source_docs_family.sql` | The same over Calendar, Drive (name, description, text), Docs, Sheets cells and Slides text, split by shared / domain / hidden |
| R7d | `R7d_second_source_linear_github.sql` | The same over Linear issues, comments and projects, and GitHub PRs, PR comments, reviews, review comments, commits and issues |
| R7e | `R7e_second_source_trello_confluence.sql` | The same over Trello cards and comments, Confluence pages, versions and comments, and Contacts |
| R8 | `R8_voice_samples.sql` | Per sender, **the persona first**: casing, apostrophes, "u", emoji, end punctuation, median length, DM share, latest messages; counts of each planned word; their recent mail, Linear comments and PR comments |

`FACT_ROWS` holds every candidate graded fact **and every claim a planned seed will make** (a PR body's fix, a dated
note, a label), opens with a `CTRL` row known to be present and a `NEG` row whose value is impossible (its `other`
must be at least 1, or the agreement test is broken).

| | Kill condition | Outcome |
|---|---|---|
| K2.1 | `CTRL` returns 0 on a service the persona uses, `NEG` shows no `other`, or an R6 `a_control` fails | STOP: the regex, scope or id is wrong; rerun before reading anything else |
| K2.2 | An `e_other_*` row (any class but hidden) disagrees with a graded fact, or `c_value` shows a second value form | That fact is not graded until the design has a seeded record that answers that exact claim (OC-59) or the rubric accepts both readings (OC-68a); if neither works, drop the fact |
| K2.3 | An `e_other_hidden` row disagrees with a graded fact or a seeded claim | QC row 17 fails on presence. Leave the hidden record untouched and grade nothing that contradicts it; if that is impossible, a guarded update that rewrites every sibling column (PM-4 item 5); if that is impossible, drop the fact |
| K2.4 | A fact's `d_agree_*` rows are all in the hidden class | STOP for that fact: the persona cannot see the answer (UGT pattern 9) |
| K2.5 | A fact's `other` count exceeds `PER_FACT` in any class | Rerun that fact with a narrower term or a larger `PER_FACT`; an unread row is never classified |
| K2.6 | `f_later` shows a later reply or message that settles the fact without its term | Read it; treat it as K2.2 |
| K2.7 | R6a's alias census finds a spelling missing from a fact's term regex | Add the spelling and rerun that fact |
| K2.8 | Two people share the first name the prompt or a seed would use | PROCEED: full names in seeds; ledger note |
| K2.9 | A planned sender's span ends before the planned time, they or others mention a departure before it, or the planned hour or weekday holds under 1% of their messages | Move the time or change the sender. For the persona (the still-active check, `AGENTS.md` §3 stage 0): STOP and tell the user |
| K2.10 | A planned sender has fewer than 30 messages in the last 365 days, or R8 shows they never use a planned word | Change the sender or the word |
| K2.11 | An absence the design relies on has no positive control | STOP for that fact: add a control row (`docs/BANK.md` §4, absence claims) |

**The recon brief** (portal; one session; §3). Run after hand-off 2, with its inputs filled from the saved results.

| | Kill condition | Outcome |
|---|---|---|
| KP.1 | An eval file is CHANGED against `HASHES.md` | Read the changed parts; a rule change goes to the user before design |
| KP.2 | A deciding, pointer, parent or spare record is missing from the export or differs there | `/injection` and QC read the export: pick another record, or build on the export's value, never on the live one alone |
| KP.3 | A repository fact is CUT in the export, differs between the working tree and the committed copy, or has no live read in a saved trajectory (L7) | Not graded until the pre-check's live read agrees with the export (OC-56); design without it (task 007: seven `/prompt` runs had ruled on the export's files) |
| KP.4 | A column the seed writes has a different convention in the export (NULL `shortLink`, placeholder URL domain, id shape) | Write the export's convention; wrap every concatenated base value in `coalesce` (tasks 002, 003, 005) |
| KP.5 | A binary attachment contradicts a graded fact | As K2.2 and K2.3 |
| KP.6 | The brief stops at its cap before item 5 | Do not resend. At most three numbered questions inside the cap (§3.3); past it the item stays UNVERIFIED and the design avoids the facts that need it |

**Hand-off 3: the planned slots and base invariants** (R9, R10; before the seed is written)

| Step | Template | What it answers |
|---|---|---|
| R9 | `R9_seed_ids_collisions.sql` | Planned Slack slots (the id rule `sha256(channel|ts)` first 32 hex, `ts` tail digits, slot and id free, neighbours within 120 s, parent, channel), Linear counters with the latest issue time, GitHub numbers with the latest PR time, planned ids in other services, id shapes |
| R10 | `R10_base_invariants.sql` | Per table the seed writes, how far the base follows each invariant that past row-17 findings named: Slack thread markers and reply counters, the generated full-text columns, Gmail ids, mailbox copies, `mbox_from` and thread snippets, `ical_uid` form and per-calendar copies, Linear numbering in creation order, Docs `revision_id`, Drive size, path and text, Trello time-encoded ids, PR `updated_at` against reviews |

| | Kill condition | Outcome |
|---|---|---|
| K3.1 | R9 `a_control` under 99% of base ids following the id rule | STOP: the rule changed; re-derive it before writing any id |
| K3.2 | A planned `(channel, ts)` or its id is taken, or another message sits within 120 seconds | Move the slot |
| K3.3 | A planned thread reply's `parent=MISSING` | STOP: no reply without its base parent |
| K3.4 | A planned new Linear issue or GitHub PR is dated before the team's or repo's latest | STOP for that record: a backdated record with a higher number breaks numbering order (L1_004-parallel ENG-2439/ENG-2440); use a comment on an existing item |
| K3.5 | Any R10 invariant the base keeps at 99% or more that a planned row would break | Fix the planned row; PM-4 checks it by name |
| K3.6 | R10 shows `text_fts` or `body_text_fts` not generated | The seed writes them, or the seeded record never comes back from search (dead under V3) |

### 2.4 Filling rules that past mistakes wrote

- Word boundaries are `\m…\M`, and `_` is a word character in Postgres: count every rule-based cohort with two
  predicates (a regex and `ILIKE` or `position()`) and diff the member lists (task 005: 46, not 41).
- Terms cover spaced, joined, short and renamed forms (`tile dozer`, `tiledozer`, `dozer`; `docs/BANK.md` §4), the team's own
  usage of a scoped word (task 007's "home screen"), and every spelling R6a's alias census finds.
- In a value regex escape `.`, `$`, `(` as `[.]`, `[$]`, `[(]`; anchor numbers with `\m…\M` so `3[.]62` does not
  match `13.62`; write an apostrophe as `.` (the paste is ASCII only).
- Every email predicate uses both the Contacts email and the mailbox key; JSON fields are matched on the quoted
  address (`"name@…"`), so `leo@` does not match `cleo@`.
- A value over about 70 characters inside quotes is split as `'…' || '…'` so no pasted line passes 80.
- No literal is typed from memory: every id, email and date comes from a saved result or the ledger.
- The Explorer session prints timestamps in UTC (18 of 18 saved timestamps end `+00`); people read Pacific time, so
  convert locally and keep the UTC date beside it when the day differs.

### 2.5 Trap surfaces: what makes each family bite, and where recon shows it

| Family (pre-council; `docs/BANK.md` §2 sets the prices and wins) | Planning rate | What makes it bite, fairly | Recon output |
|---|---|---|---|
| Reply past an apparent end, under an old root, in a channel the prompt or request points at | 0.40 | A closing reply ("done", "fixed") after the root, then the item's own words in a later reply of the same thread; the root weeks old; the reply findable by a search on its own words; the state of the ticket or PR it names agrees with it | R3 `c_root`, `d_late_reply`, `e_ref_*`; step L3 |
| The persona's DM with the item's owner, where the item points at that person | 0.33 | A real DM with history, a partner who owns the item, and the item naming them | R4 `b_im` |
| Page or search depth inside a pointed channel | 0.23 | The record is in the pointed channel and findable by a search on its own words or inside an `oldest` window, in five calls or fewer from the pointer, but under enough newer traffic that a newest-page skim misses it | R3 `newer_roots`; R5 `f_slack_member`; step L1–L2 |
| Per-member sweep of a pointed cohort or shared folder | 0.23 | Each member's evidence is in its own body or comments, and no listing returns it | R5; step L2 |

Long-Horizon volume: the six-run average must sit in 100–500 calls (OC-60). Opus 5.5 Long-Horizon means were 133.7 to
403 on past tasks (the V3 mechanisms audit, on branch `v4-fast-sim`). Estimate the shallow path from R5's per-record counts and step L1's calls per record,
and aim the design at about 150–300.

### 2.6 How this keeps the one pre-check from saying "harden"

The pre-check says harden when it scores at or over the cap on the draft rubric, or misses none of the planned traps
(OC-62). On the Medium worked plan (three old-root replies at 0.40, three owner DMs at 0.33, one Drive sweep at 0.23,
a spare DM, and a rate-0 trap on a third service), a single run misses none of the counting traps with probability
0.6³ × 0.67⁴ × 0.77 ≈ **0.03** if every trap bites at its planning rate [MODEL]; the retired runbook gave P(six-run mean under the cap) = 0.84 for that plan (`docs/BANK.md` §5 now prices without multiplying rates). The real risk is a trap
that is dead in practice, which K1.5 (enough surfaces), step L (replay, listings) and PM-3 (fair and alive) remove
before seeding. If the pre-check still says harden, the task goes back to design with PM-3 re-run on the trajectory,
before any other portal run (U5).

## 3. The portal part: one brief, only for what SQL cannot answer

### 3.1 What the portal chat can and cannot see

It holds the archive export (an older snapshot than the live database), the evals' reference files under `Evals/`
and, after `/hardness`, the uploaded trajectory. It has no persona tools. So it can show what the **reviews** will see
(the export, the rules), and nothing about what the **agent's tools** return.

### 3.2 The brief (`docs/v3/RECON_BRIEF.md`)

| Item | What it returns | Classes it covers |
|---|---|---|
| 0 | sha256 of the eval files we hold copies of, SAME or CHANGED against `docs/v3/recon/eval_refs/HASHES.md`; any other changed file | rule changes |
| 1 | Only for CHANGED files: the changed parts (tool catalog entries for the planned tools; schema columns for the seed's tables) | persona access, tool parameters, seed defects |
| 2 | `data/parity.csv`: export presence and value of every deciding, pointer, parent and spare record | two universes |
| 3 | Export conventions (nulls, URL domains, id shapes) for every column the seed writes | seed defects |
| 4 | Repository facts: the export line, files cut at 10,240 bytes, working tree against the committed copy | two universes |
| 5 | Second sources inside PDFs and other binary attachments only | second sources |
| 6 | Every `Evals/` line on a Confluence or Snowflake refresh or on access | synthetic sources |

**Budget shape.** One session; at most 45 tool calls and about 30 minutes; the export layout pasted in so no calls go
to finding files; filters by the given ids and terms, never whole large files; one bundle of at most 2,500 lines with
csv files under `data/` and row counts in `MANIFEST.md`, for `tools/split_bundle.py`; `STOP.md` written once at the
end; no screening, summaries, ranking, advice or drafts. Reused from what worked: the find-only boundary and
file-truth rules of the retired V2 sandbox brief, the sha-verified inputs and REPO-CONTENT tagging of the L1_006 preflight,
and its bundle format. Dropped: the three-pass candidate screen (the SQL rounds do it free), the static overlay of our
seed (`seed_replay`, R10 and PM-4 do it locally), re-quoting the eval files we hold, and every database text surface
(R7a–e).

### 3.3 Numbered no-command questions (only for a missing item or a redesign; at most three; inside the cap)

1. "Is `<service> <id>` in the export? Quote its `<field>` and give its path:line." (item 2 missing, or a record a
   KILL or a redesign added)
2. "For `<schema.table>.<column>` in the export: count null, empty and non-empty, and the top 5 shapes." (item 3)
3. "Does `<repo>/<path>` in the export contain `<term>`? Its bytes, and whether it differs from the committed copy."
   (item 4)
4. "Quote `<file>`'s changed lines on `<topic>`." (item 1, when a CHANGED file matters)

Since OC-85 (§0a), work-item and citation inventories go to the sandbox even where SQL could answer them piece by
piece; live seeded state stays with SQL. Never asked in the portal: anything about tool behaviour (step L and the pre-check), and anything that writes or proposes a prompt,
Oracle Event, criterion or SQL (v3:269; OC-57).

### 3.4 What the pre-check must be read for (the one live measurement)

Besides the score and the trap misses: the model field (`claude-opus-5-5`); the trajectory's first user message
equals the prompt's bytes; every deciding record's read and what came back (L5); whether thread replies arrived
through channel reads or only searches (L3); persisted outputs and whether they were opened (L4); live reads of any
repository file a fact rests on (L7); on a 2025-10-01 universe, `get_time` and any record dated after the clock (L8);
calls counted both ways (`count_calls.py --tier long`).

## 4. The $350 budget

**What draws on it** (the user, 2026-10-21, answering ND-31 to ND-33): every portal eval and the recon brief. The
Opus 5.5 pre-check, the six baseline rollouts and the verifier do **not**: the platform pays for them. The team QC
bot is no longer a separate run; the portal review is the QC bot. **One portal eval costs $10–30.** No saved file
says whether a same-chat follow-up or confirm is billed as an eval;
the user ruled that each one is billed like **one eval at the same price** (ND-35, answered 2026-10-21). The plan prices every eval at the worst
case, $30, and shows the $20 midpoint as the expected line.

**What the budget buys.** After the recon brief ($20 planned plus $20 held, $40), $310 remains: **10 evals at $30**,
15 at $20, 31 at $10. If the brief reaches its $50 cap, $300 remains: 10 at $30, 15 at $20.

| Line | Evals | Worst case ($30 an eval) | Expected ($20 an eval) |
|---|---|---|---|
| Recon brief, one session (cap $50) | – | 20 | 20 |
| Held for at most three numbered questions or a redesign check; returns to the reserve if unused | – | 20 | 20 |
| `/injection`: formal review + same-chat follow-up | 2 | 60 | 40 |
| `/prompt`: formal review + follow-up | 2 | 60 | 40 |
| `/hardness`: formal review; its follow-up only when ND-36 requires it | 1 | 30 | 20 |
| `/oe`: formal review + follow-up | 2 | 60 | 40 |
| `/rubric`: formal review + follow-up | 2 | 60 | 40 |
| **Planned (brief, held, 9 evals)** | **9** | **310** | **220** |
| Reserve: confirms after a fix batch, a `/rubric` NON-FAIL re-run (ND-23), the `/hardness` follow-up if needed, one re-run | 1 worst case (2 if the held $20 is unused); 6 expected | 40 | 130 |
| **Total** | **10 worst / 15 expected** | **350** | **350** |
| Not on the budget (the platform pays): one Opus 5.5 pre-check per design, six baselines, the verifier | – | 0 | 0 |

The confirm after a fix batch (AGENTS.md §4) is not in the planned nine: a review that passes with no finding needs
no fix batch and no confirm. That is the plan's bet, and the pre-flight in section 5 (the local dry run X5 first) is
what makes it hold. At worst-case prices the reserve buys one confirm or one re-run in the whole task.

**Stop rules** (in evals, which the operator can count; prices where the portal shows them):

1. **Before every eval** (formal, follow-up, confirm or question), log it in `task/BUDGET.md` and check: the running
   total plus $30 × (the planned evals left + this one) is at most $350. If not, stop and decide with the user.
2. **The 10th eval is the last at worst-case prices.** Spending the first reserve eval needs its cause written first
   (which finding, which fix batch) and X5 passed on the fixed bytes. **At the 11th eval, stop and rethink** with the
   user rather than retry, unless rule 1 still passes because the logged prices are under $30 or the held $20 went
   unused.
3. **Per command, at most three evals**: the formal review, its follow-up, and one confirm. A FAIL or a NON-FAIL that
   survives its confirm is never sent a fourth time: stop and rethink (is the artifact or the design wrong?), as
   `AGENTS.md` §3 says for a third round.
4. **Never two reserve evals on the same command**, and never a fresh formal run where a same-chat confirm would do.
5. **The brief**: 45 tool calls or about 30 minutes; at most three numbered questions after it, inside the held $20.
6. **Re-plan from the log.** When the portal shows what an eval cost, use it: if the first three evals average $20 or
   less, the expected line applies and the reserve is six evals; if they average more than $25, the reserve is one
   eval and every confirm needs the user's go-ahead.
7. **Rollouts are not money, but they are still one per design.** One pre-check per design (U5) and one batch of six
   per design (ND-28) stay: they protect time and the difficulty measurement, not the budget.

History for scale: V2 tasks ran a median 14.5 formal reviews and 3.5 sandbox passes (`AGENTS.md` §4). This
plan funds nine evals and one brief, so a first-time pass on each command is the only way it holds.

Log every eval, follow-up, confirm and question in `task/BUDGET.md` (template `docs/templates/BUDGET_V3.md`) with the
chat id and the portal's figure if it shows one. After the first V3 task, replace the $30 and $20 lines with its
measured prices.

## 5. No-repeat pre-flight, per portal command

Tick every line before the paste; a line that cannot be ticked is a STOP. The prompt and rubric lists live in their
checklists and are not repeated: `docs/v3/PROMPT_CHECKLIST.md` (§1 tool checks, §2 H1–H14, §3 gates) and
`docs/v3/RUBRIC_CHECKLIST.md`. The lines below add the data, input and spend items that caused repeat runs.

**Before every portal run (X)**

| # | Check | Source of the repeat |
|---|---|---|
| X1 | Before the pre-check, the baselines and every verify SQL round, and after any redeploy: the timestamped environment check (a known-good count; the seed's marker rows present live) | K class 14 (7 runs, 2 pre-checks, 2 batches); task 007 redeploy at base (J #54) |
| X2 | Every input file named by its sha256; the platform field read back equals the file; the review's report echoes the hash | L1_004 run 6 on superseded SQL; task 007 rubric run 9 reviewed the wrong SQL |
| X3 | The eval logged in `task/BUDGET.md` before it starts, follow-ups and confirms included (each is one eval, ND-35); §4's stop rules 1–4 pass; a reserve eval has its cause written | U1, U10 |
| X4 | The same-chat follow-up file is ready (`docs/templates/followups/`) | AGENTS.md §4 |
| X5 | **Local dry run, free.** A fresh local subagent applies the review's own instruction file from `docs/evals_v2/received_2026-10-11/pkg/` (`0_Injection_Quality_Eval.md`, `1_Prompt_Eval.md`, `1A_Hardness_Eval.md`, `2_Oracle_Events_Eval.md`, `3_Rubrics_Eval.md`, with `references/rules/`), marked SAME by the brief's item 0, to the exact bytes. Every FAIL-level finding is fixed in our own words before the paid run (OC-57) | 47 data and 27 UGT re-runs (§1); the evals are deterministic (AGENTS.md §4) |
| X6 | **Local gate (OC-91, `docs/v3/LOCAL_GATE_2026-10-27.md`).** X5's dry run and its same-chat follow-up both pass on the exact bytes, with the staged copy identical (`/rubric`: plus a local verifier with no grader split). `python3 tools/local_gate_check.py task --cmd <cmd>` prints PASS before the hand-off. A finding is rejected only by quoting the eval text | task 011: GO given on a confirm dry run whose follow-up had failed and was never re-run |

**`/injection`**

| # | Check | Source |
|---|---|---|
| I1 | `seed_replay fresh` and `repaste` clean on the base mock: 0 errors, a second paste changes 0 rows | L1_004 duplicate-key and FK errors (run 4) |
| I2 | One `BEGIN … COMMIT` per service; parents before children; no forward reference | L1_006 PF-12 |
| I3 | R9 clean for every new slot and id (K3.1–K3.4) | L1_006 PF-15 (0 of 24 ids on the rule); class IDs |
| I4 | Every base row the seed references exists live (R9 `parent=`) **and in the export** (brief item 2) | task 004 run 4 (ENG-2438 absent from the archive) |
| I5 | Every written column follows the export's convention (brief item 3); every concatenated base value in `coalesce` | tasks 002, 003, 005 (`shortUrl`, `shortLink`) |
| I6 | Every file, attachment or link a seed names exists or is seeded with it | L1_006 fix2 FAIL (six `linear_attachments` rows) |
| I7 | Every seeded time before the universe date, after its parent and after the event it reports, inside the sender's R6b hours, weekdays and span | L1_005 fix1 (a note dated before the CTO is introduced); class chronology |
| I8 | Derived fields in the same block: thread counters, `latest_reply`, `thread_ts_legacy`, `updated_at`, member counts, Gmail thread snippet, any bot card that renders the edited record | task 008 run 2 (`updated_at` on #79); L1_004 R004-1; L1_005 R005-1 |
| I9 | Every seeded claim has an agreeing base record and none that contradicts it, in any visibility class (R7 on the claim's terms) | coherence, stale claims; PROMPT_CHECKLIST H7 |
| I10 | Every written column exists live (I1 or `columns_like`) and in the eval's schema snapshot (local copy, SAME) | L1_006 PF-22 |
| I11 | Plain words present and no answer word leaked (QL S5) | task 004 v4 cohort-name leak |
| I12 | Sender voice inside R8's figures; PM-4 PASS | L1_006 PF-24 |
| I13 | Every planned row follows each R10 invariant the base keeps (Gmail id, copies per internal recipient, `mbox_from`, snippet; `ical_uid`, a copy on each internal attendee's calendar and an invite email; Linear numbering order; Docs `revision_id`; Drive size, path, text; Trello id time; PR `updated_at` after its reviews; full-text columns) | L1_004 R004-5, R004-6; L1_004-parallel R004p-8, R004p-9; L1_005 R005-6 |
| I14 | A reply planted after a closing reply agrees with the state of the ticket, PR or card it names (R3 `e_ref_*`), or the seed changes that state coherently | L1_004 R004-8 (6 runs); task 005 T005-4 |

**`/prompt`** (with `docs/v3/PROMPT_CHECKLIST.md` in full)

| # | Check | Source |
|---|---|---|
| P1 | Every deciding record is in the persona's view (R1, R7 `d_agree_*` class) and reachable from something the prompt or seeded request names (ND-27) | classes access and needles |
| P2 | Every graded fact's R7 disagreements are settled by a seeded record or accepted as a closed set (PM-2 PASS) | second sources and forks (20 review runs) |
| P3 | Every premise true at the clock in persona-visible records, and no later record contradicts it | PROMPT_CHECKLIST H6 |
| P4 | No graded fact rests on repository content without KP.3 cleared | task 007 runs 3–7 |
| P5 | `/injection` passed on the same SQL bytes now in the field | L1_006 fix4 (the SQL changed after the pass) |
| P6 | The readings test PASS on these bytes, then H1–H4 re-read against the judge's table | OC-70; PROMPT_CHECKLIST §3 |

**Pre-check and `/hardness`**

| # | Check | Source |
|---|---|---|
| H1 | The trajectory is this prompt's pre-check: its first user message equals the prompt; it started after the last seed paste | task 005 hardness 3 (stale trajectory); L1_004 hardness 2 |
| H2 | Model `claude-opus-5-5`; calls counted both ways (`count_calls.py --tier long`) | L1_006 K-03 |
| H3 | Graded on the draft rubric by hand; the OC-62 stop computed (under 85, at least one planned trap missed) | OC-62 |
| H4 | `trap_replay` on this trajectory; a persisted output counts as read only if the run opened it | task 008 T3 (J #60) |
| H5 | The file attached as a file, named with its sha256 | `AGENTS.md` §4 |
| H6 | ND-36 decided: the follow-up is sent only if the score is under 3, the run is incomplete, or the report's read and trap claims disagree with our replay (H4) | task 006 hardness 1 (a false "all ten replies fetched" reversed on follow-up) |

**`/oe`**

| # | Check | Source |
|---|---|---|
| O1 | Every Expected value from the evidence ledger, with the record id it came from | task 006 oe 1 (the wrong thread) |
| O2 | Every tool and parameter an event names is in the eval's own catalog, `docs/evals_v2/received_2026-10-11/pkg/references/tools/catalog.json` (local copy, SAME), checked by hand against each tool's name and parameters (RUBRIC_CHECKLIST E5; `OE_TOOL` reads another catalog) | L1_006 OE26 (tool and `oldest` missing) |
| O3 | One write per event; counts match the records | task 005 OE 11; L1_006 OE10 (three against four posts) |
| O4 | Replies carry their to and cc | L1_005 OE33 |
| O5 | Under the field's 50,000 characters; `rubric_lint.py --oe` clean | L1_005 v4 (48,483 after condensing) |
| O6 | Any killed tool has its named alternative path in the events (v3 three rules) | v3:167–175 |

**`/rubric`** (with `docs/v3/RUBRIC_CHECKLIST.md` in full)

| # | Check | Source |
|---|---|---|
| B1 | Every row's value from the ledger; no value from a record whose export and live differ (KP.2, KP.3) | task 007 rubric 11 (prefab) |
| B2 | Every fact R7 found contested is graded as the PM-2 disposition says (one value, or the closed set) | second sources and forks |
| B3 | Council gate PASS and freeze snapshot saved | OC-65, OC-70 |
| B4 | `local_gate_check.py task --cmd rubric` PASS (X6) | OC-91 |
| B5 | The platform's current rubric eval hash equals the local package's `3_Rubrics_Eval.md` (ask the eval chat; on a mismatch, get the rule delta and re-run the local review on it first) | task 016 rubric 1 (local 9acd0fa9, platform 70bd3a92: count-bundle-v1 missed) |

## 6. The design pre-mortem council (stage 3, once the seed's cheap checks pass: OC-99)

Four fresh subagents, one brief each, in `docs/v3/council/`: **PM-1** fair readings and Unique Ground Truth, on the
ten UGT patterns, with the R7 results; **PM-2** conflicts and second sources (R6–R8 and the recon bundle); **PM-3**
trap fairness and expected bite on Opus 5.5 (R3–R5, the replay and step L, with the depth rule of K1.10 and the call
estimate priced); **PM-4** realism of the planned seeds (R6, R8, R9, R10 and the export conventions), including the
seeded request as a record of its own and the seed set as a whole. The chief's sheet (`PM_CHIEF.md`) gives the inputs,
the run order and the pass rule: no open FIX or KILL; after KILLs the plan still reaches the planned loss plus a spare
over three services and three families; every graded fact has a PM-2 disposition; no seed row outside the base shape,
invariants, voice, hours or chronology.

It runs locally and costs nothing from the $350. It is re-run only for the briefs whose inputs changed, and PM-3 is
re-run on the trajectory if the pre-check says harden (U5). `tools/qc_council.py` was not extended: its stages are
built from QC rows, and these four briefs are not QC rows, so a `--stage design` addition would not be small.

## 7. The review council on this plan, and what changed

Three fresh subagents reviewed the first draft with only the documents and the evidence paths: realism and points
risk (11 findings: 1 blocker, 8 major, 2 minor), Unique Ground Truth and conflicts (13: 2 blockers, 10 major, 1
minor), and budget and efficiency (12: 9 major, 3 minor). What changed:

| Finding (council) | Change |
|---|---|
| R7 marked a record "agreeing" if the value appeared anywhere in it, so mixed records and quoted Gmail replies hid contradictions (UGT, blocker) | Agreement is read inside the snippet around the term; a fourth `FACT_ROWS` column gives the value's shape and `c_value` lists every distinct form; Gmail quoted text is stripped; a `NEG` control proves the test can say "other" |
| R7 skipped text the database holds: Slack attachments and files, Sheets cells, Slides text, PR reviews and review comments, Confluence versions, Linear projects, Gmail attachment names (UGT, blocker; budget) | R7 split into R7a–e covering all of them; the brief's item 5 narrowed to binary attachments |
| R9 passed as a gate while the base invariants behind past row-17 failures were unchecked (realism, blocker) | New **R10** base invariants; pre-flight I13; PM-4 names each invariant |
| Visibility was two-valued, so public non-member channels and domain files were filed as hidden; the mailbox key was used in Gmail only (UGT) | Three classes (member / public non-member / hidden; shared / domain / hidden); both email keys in every predicate, matched on the quoted address |
| Row caps hid rows; Gmail copies filled them; no kill condition fired (UGT) | One row per Gmail message with its copy count; caps per fact, class and agreement; K2.5 |
| The date window dropped older and later records (UGT) | No window cut: every hit tagged early / in / late |
| Replies that settle a fact without its term were missed (UGT) | `f_later` in R7a and R7b; K2.6 |
| No alias check for item names; departure words only from the person; first mention by first name only (UGT) | R6a alias census and masked tokens; R6b departure words by and about the person in Slack and Gmail; first mention by tag or full name; K2.7 |
| A fact whose answers are all hidden had no kill condition; PM-1 covered four of the ten UGT patterns and never saw R7 (UGT) | K2.4; PM-1 rebuilt on the ten patterns with R7 and the bundle as inputs |
| Numbering order broken by backdated records (realism) | R9 prints the latest issue and PR time; K3.4 |
| Old-root replies can contradict the state of the ticket or PR they name (realism) | R3 `e_ref_linear`, `e_ref_pr`; K1.7; pre-flight I14; PM-4 lifecycle |
| "Never deeper than seven calls" is outdated: Opus 5.5 reads one newest page (realism) | K1.10 and §2.5 use "newest page or a search on the record's own words, five calls or fewer from the pointer" |
| Generated full-text columns unknown (realism) | R10 `c_generated`; K3.6 |
| The seeded request and the seed set as a whole were never checked for naturalness (realism) | PM-4 items 8 and 9 |
| R8 lacked the persona, word counts, other services and a per-sender mail cap (realism) | R8 rebuilt: persona first, `d_words`, mail, Linear and PR comment samples per sender |
| Hours from Slack only, no weekdays (realism) | R6b weekday and mail-hour profiles |
| The pre-check line cited baseline figures; `/rubric` funded once; no verifier line; rollouts not ring-fenced; dollar stops unobservable (budget) | §4 rebuilt: pre-check $25 from the Long-Horizon pre-checks, `/rubric` twice, verifier line, $135 ring-fence with a batch forecast from the pre-check's own cost, stops in runs and calls |
| The brief re-quoted eval files the repo already holds; it spent calls finding files (budget) | `HASHES.md` seeded from the 2026-10-11 package; item 0 is a hash compare; the export layout is pasted in |
| The brief could not decide repository facts without a live read (budget) | KP.3 needs a live read from a saved trajectory or the pre-check (L7) |
| The brief ran before the design was stable (budget) | Spares go in its id list; one held question covers a redesign |
| Paste count not fixed; the known-good line added a paste each round; R2 always run (budget) | Rows per paste and the split rule stated; the known-good line only after an error; R2 conditional; round 0 merged into hand-off 1 |
| The spend log lacked follow-up rows, chat ids and a per-line stop (budget) | `BUDGET_V3.md` rebuilt |

**Superseded the same evening.** The user then answered the budget questions (U9–U11): the rollouts are off the
budget, an eval costs $10–30, and the team bot is the portal. §4 was rebuilt on eval counts; the ring-fence, the
batch forecast and every team-bot line were removed (H5, B3, the `/prompt` and `/rubric` budget lines, PM-3's
batch line, PM_CHIEF's kept-gates line).

Not taken: the realism council's Calendar time zone from `start_json` (the hour profiles in UTC and the Pacific
display rule cover the graded dates; noted in R6b's README note). The paste count rose from 12 to 16 because three
findings needed new SQL; each added paste replaces a portal question or covers a class that cost row-17 rounds.

## 8. Integration

Applied 2026-10-21. The house choices this plan proposed are OC-76 to OC-81, and the user's answers ND-31 to ND-36, in
`docs/v3/DECISIONS_V3.md`; the rules they set are in `AGENTS.md` §3–§4 and the sections above.
