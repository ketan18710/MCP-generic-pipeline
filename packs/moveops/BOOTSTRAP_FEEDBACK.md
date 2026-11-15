# BOOTSTRAP feedback: plugging in MoveOps (the "LLM clone" test, 2026-11-15)

One agent session followed the repo's own docs, with four parallel sub-agents for the tools. It had no help from the
people who built StarPM or HarmonyGames. Clock times are from `date` during the run. The session ran from 17:01 to 17:30
IST; the hard stop was 18:50.

**Result.**
- The core harness plugged in with zero core edits.
- Golden replay: 99.0% EXACT on 3 build tasks and 95.5% EXACT on 4 hold-out tasks.
- Grader: 198 of 198 cells agree with the platform.
- Smoke rollout: connected, with all 141 tools listed.
- The pack side was not plug-and-play. The loader needed about 20% of its lines changed, and the tools were about 70%
  rewritten, because MoveOps' tool surface differs from StarPM's.

## 1. Steps followed, with minutes

| Step (BOOTSTRAP.md) | Clock | Minutes | What happened |
|---|---|---|---|
| Read BOOTSTRAP, template README, SIMULATOR_BUILD, LESSONS first-hour list, StarPM pack | 17:01-17:03 | 3 | `METHOD.md` skipped (time box) |
| Inventory the MoveOps material (no BOOTSTRAP step for this) | 17:02-17:04 | 3 | Found the layout, schema format, dump quirks and tool names; see §2.1 |
| 1. Copy the template, fill `project.json`, `pack_check.py` | 17:03, 17:06-17:07 | 2 | PASS, and `--db` PASS once the base existed |
| 2. Classify the project (`AGENTS.md` §1) | - | 0 | Not done (outside this test's brief). `difficulty.caps` is a marked placeholder |
| 3. House rules (`AGENTS.md`) | - | 0 | Not done |
| 4. Gates | 17:23 | 1 | Only ran `gates.py` on an empty task: all 7 template checks FAIL, as they should. No MoveOps gates written |
| 5a. Load the universe | 17:04-17:05 | 2 | 4 loader fixes, then PASS (1,705 rows, parity 0) |
| 5b. Seeded task databases | 17:05, 17:21-17:22 | 2 | 2 more fixes; 7 tasks seeded |
| 5c. Golden corpora + tool catalog | 17:05-17:06, 17:22 | 3 | `make_golden.py` adapted; `build_catalog.py` written new |
| 5d. Implement tools by golden test | 17:07-17:18 | 11 wall (35 agent-minutes) | 4 parallel service agents, one shared brief (`sim/TOOL_AGENT_BRIEF.md`) |
| 5e. Wire and smoke | 17:19-17:20 | 2 | 1 failed try: macOS has no `timeout` |
| 5f. Calibrate the grader | 17:21-17:23 | 3 wall | 3 tasks x 6 graders, in parallel |
| 6. Bank priors | 17:23 | 0.5 | `bank_tool.py status --model claude-opus-4-8 --project moveops`: 430 untested, 0 evidence. No probes |
| 7, 8. First task, lessons | - | 0 | Not in scope |
| Reports | 17:24-17:30 | 6 | |

**Total to a measured simulator: about 22 minutes of wall clock and about 1 agent-hour.** The parallel per-service
agents with one written brief saved the most time.

## 2. Where a doc was missing, wrong or ambiguous

### 2.1 Material and layout
1. **No inventory step.** BOOTSTRAP's table says where material goes, but not to check its layout first. The caller's
   brief expected `Run*_Trajectory.json` "under Opus/Gemini folders" and `8_Verifier_Fails_*.txt`. MoveOps instead has
   `Agent_Responses/Run<n>_Trajectory.json` (Opus only) and `8_Verifier_Fails.txt`. StarPM's `make_golden.py` hard-codes
   the Opus/Gemini folders (`if f"/{model.capitalize()}/" not in f`). It would have silently built empty corpora if I
   had not checked.
2. **"Same platform family" says nothing about the tool surface.** BOOTSTRAP gives no way to choose a donor pack or
   estimate the cost of adapting. MoveOps shares StarPM's export formats (changelog rows, combined dump, inject SQL),
   but not its tools:
   - only 27 of 141 MoveOps tool names exist in StarPM's registry;
   - even the shared Slack names return Web-API JSON in MoveOps, against markdown in StarPM;
   - only `svc_contacts.py` carried over.

   A one-minute overlap check would have set the right plan: "rewrite the tools, reuse the loader".
3. **Calibration files have two homes.** The BOOTSTRAP table says "`packs/<p>/calibration/`", while StarPM, and the
   rule that data stays git-ignored, put them in `packs/<p>/universe/data/calibration/`. I followed StarPM.

### 2.2 Loading (SIMULATOR_BUILD §1)
4. **No loader contract.** §1 says only "PostgreSQL 16 is used for HarmonyGames; see its `tools/localdb.py`". The
   loader that actually fits (StarPM's `tools/load_universe.py`) is not named. Nothing states what a loader must
   deliver: the platform's own schema and table names, `to_jsonb` parity with the export, `<base>_s<sha8>` seeds,
   changelog triggers.
5. **Export quirks that differ per project, each found by trial:**
   - **Schema file:**
     - name and form: `7_Universe_Schema.json` is `{"schemas": [{name, tables: [{name, columns: [{name, type,
       nullable: bool}]}]}]}`, while StarPM's `8_Universe_Schema.json` is a flat list with defaults and positions;
     - 5 tables have no columns: calendar.events, email.jmap_emails, email.mailboxes, email.threads, public._changelog;
     - 4 "integer" columns hold decimals (quickbooks accounts and bills money columns);
     - "nullable: false" is not enforced by the platform: task f708's inject and changelog both store NULL in
       `crm_companies.zip`.
   - **Dumps:** the combined dump is NOT deep-parsed in MoveOps, so StarPM's text-donor step is unnecessary. In both
     projects the per-table files hold one task's seed (here f0da), so they are not a clean base.
   - **Seed detection:**
     - StarPM's same-seed test assumes the key is the first value of each VALUES tuple. MoveOps `email.emails` inserts
       list `folder` first, so the "id" was `'inbox'`, and three tasks failed with "overlap partly".
     - A changelog can open with DELETEs of an earlier task's rows (f0b6: 10 rows), because the platform environment is
       reused between tasks.
   - **Persona names:** a hyphenated surname (Al-Rashidi) defeats the name regex.
6. **`universe.clock` has no method.** The template says "ISO UTC time a run starts at; the tools' 'now'", but not how
   to find it. MoveOps' platform writes carry wall-clock times (Slack ts 1782981167 = 2026-07-02), not the universe date
   2026-04-26. The `model_date` guidance added to SIMULATOR_BUILD §5 at 17:19, during this run, helps for "today". The
   saved MoveOps runs state no date, so it stays an open fidelity cause.

### 2.3 Corpora and golden scoring (SIMULATOR_BUILD §2-3)
7. **The core corpus tool is not the one used.** §2 says "Run `core/sim/make_corpus.py`". Both StarPM and MoveOps
   needed a pack `make_golden.py` (git-show reading, persona discovery, many tasks, explicit write list). The core tool
   also keeps any `mcp__*__` server, so the platform's `peeragentsmcp` `peer_*` calls would enter the corpus.
8. **The IDS warning understates the problem.** §3 says "`golden.py` counts id-less payloads with the same keys as
   IDS, so check those by eye". In fact `classify` returns IDS whenever both id lists are empty, before any key check,
   so a payload of any shape passes. On top of that, `ID_KEYS` lacks `email_id`, `contact_id` and QuickBooks `Id`, so
   whole services are id-less. Effect: the unmodified StarPM copy reported 98/138 = 71%, but the truth was 13 EXACT out
   of 414 replayable calls (3%), because golden.py's TOTAL also leaves out the 276 UNIMPL calls. On the hold-out set,
   15 "IDS" email and vendor cases were in fact different records or values.
9. **The target metric is the wrong one.** "80% EXACT or IDS" should be "80% EXACT, with IDS read by eye", given item 8.

### 2.4 Template and checks
10. **The template gates use HarmonyGames file names.** `packs/_template/gates.json` hard-codes `{task}/5_seed.sql`,
    `6_prompt.txt` and `9_rubrics.json`, although `project.json` `artifacts.*` names the files (MoveOps:
    `9_Universe_inject.sql`, `5_Prompt.txt`, `10_Rubrics_Platform.json`).
11. **`pack_check.py` PASS is shallow.** It passed with the raw StarPM copies as services. Those implemented only the 27
    of 141 MoveOps names that StarPM happens to share, and most of those answered in the wrong shape. It checks neither tool names against registrations nor the gate files against artifacts.
12. **The docs changed during the test.** `core/docs/SIMULATOR_BUILD.md` and `packs/_template/README.md` were modified
    at 17:19 (the `rollout.model_date` row and §5 step), after my 17:03 `cp -R` of the template. A clone that copied
    earlier works from a stale template README; the fix is to date or version the template.
    - **Other files also changed after 17:01:** `core/sim/rollout.py`, `core/sim/measure_task.py`, `lessons/*` and
      StarPM and HarmonyGames pack files.
    - **Probable source:** the concurrent StarPM back-test, since `packs/starpm/task/backtest_makeready/` was written
      at the same time.
    - **Not this session's edits:** it changed only `packs/moveops/`, and each service agent reported editing only its
      own `svc_*.py`.
13. **Minor ordering conflict.** LESSONS first-hour item 5 says "Calibrate the grader before any rollout", while
    SIMULATOR_BUILD runs the smoke rollout (§4) before calibration (§5). I did the smoke first; it is harmless for a
    read-only smoke.

## 3. Code changes to copied StarPM files

Kept lines were counted with difflib, comparing the StarPM file with the MoveOps file. Blank and import lines count as
kept, so real reuse is lower.

| File | StarPM lines | MoveOps lines | Kept | Removed / added | Why |
|---|---|---|---|---|---|
| `tools/load_universe.py` | 553 | 553 | 448 (81%) | 105 / 105 | Constants (ref, paths, base, guard prefix); MoveOps schema reader; column-less tables; numeric for decimal integers; nullable non-keys; no text donors; per-table counts informational; same-seed by literal ids; zero-row cleanup DELETEs |
| `tools/make_golden.py` | 206 | 198 | 188 (95%) | 18 / 10 | Task list and hold-out list; @moveops.com; Opus-only flat layout; hyphenated surnames |
| `tools/build_catalog.py` | (none) | 90 | new | | StarPM built its catalog with one-off recon scripts. Here it is a tool: init-line union, catalog name mapping (`channels_list` -> `slack_channels_list`), write list by verb, call frequencies |
| `sim/svc_contacts.py` | 142 | 148 | 124 (84%) | 18 / 24 | `is_user` is the stored flag (StarPM forced it to "is the persona"); base64 cursor |
| `sim/svc_slack.py` | 647 | 427 | 108 (25%) | 539 / 319 | Web-API JSON instead of markdown; channels_list/conversations_* family; no reactions/drafts/canvases tables |
| `sim/svc_email.py` (from `svc_gmail.py`) | 541 | 231 | 71 (31%) | 470 / 160 | One flat `email.emails` mailbox, no Gmail threads/labels/drafts; new names and params |
| `sim/svc_airtable.py` | 561 | 184 | 58 (32%) | 503 / 126 | Fields and views are JSON text on tables; records keyed by field name; new names |
| `sim/svc_quickbooks.py` | 377 | 232 | 55 (24%) | 322 / 177 | One table per entity instead of `quickbooks_entities`; new envelope; physical row order |
| `sim/svc_crm.py` (from `svc_hubspot.py`) | 436 | 243 | 62 (26%) | 374 / 181 | Five `crm_*` tables instead of the generic `hubspot_objects`; stored row as is |
| `sim/svc_linear.py` | 609 | 387 | 74 (19%) | 535 / 313 | `linear_*` names; flat stored row instead of nested objects; no workflow-state table |
| `sim/svc_calendar.py` (from `svc_gcalendar.py`) | 415 | 56 | 20 (36%) | 395 / 36 | Empty universe: guessed empty shapes only |
| **Services total** | **3,728** | **1,908** | **572 (30%)** | | About 1,336 new lines written |

`project.json` was written from scratch, using the template's keys and StarPM's as a model.

## 4. Core limitations hit (core was not edited)

1. **`core/sim/golden.py` scoring** (§2.3, items 8-9):
   - the empty-id IDS pass;
   - `ID_KEYS` misses the pack's key names, which are available in `universe.json` `pk_fields`;
   - TOTAL leaves out UNIMPL calls.
2. **`core/sim/registry.render` writes `{"result": "<...>"}` with a space after the colon.** The platform writes
   `{"result":"<...>"}`. Every output is 1 character longer than the platform's. The CLI decides whether the agent gets
   the result inline or as a cut "saved to file" stub by size, so this can flip a borderline call.
3. **`core/sim/rollout.py` names its database `hgrun_<hex>` whatever the pack.** Pack loaders guard their own prefix
   (`moveops_*`), and BOOTSTRAP says "Keep one permanent database. Drop every copy you make", but a crashed MoveOps run
   leaves a database that can be told from another project's only through `run_meta.json`.
4. **No core loader.** About 80% of `load_universe.py` is generic: DDL from the schema, COPY load, parity check,
   changelog triggers, changelog replay, seed assembly, sha8 naming. It is still copied pack to pack, each copy with its
   own fixes.
5. **`core/sim/make_corpus.py` is too thin to use** (item 7). Each pack writes its own `make_golden.py`.
6. **Tool descriptions.** `server.py` falls back to `"<Svc>: <words>."` for the 26 Slack tools that the platform
   catalog lacks. That is not core's fault, since the init line carries no descriptions, but it is an unmeasured
   fidelity gap.
7. **Leftover HarmonyGames defaults** (`registry.PLAIN = {"get_time"}`, a default clock of `2025-10-01T07:00:00Z`) are
   harmless, but they show that the core is not fully neutral.

The rest of the core worked unchanged on a third universe: `server.py`, `registry.py`, `db.py`, `pack.py`,
`rollout.py`, `grade.py` and `platform_cells.py`, plus `pack_check.py`, `gates.py` and `bank_tool.py`.

## 5. Verdict

**Close to plug-and-play for the harness, not for the pack.**
- **Harness:** a clone with only the docs had a loaded, parity-checked universe, a 99%-EXACT tool layer and a 100%
  calibrated grader in about 22 minutes, with no core edits.
- **Pack:** the cost was almost all in the tool layer. Within one platform family the tool surface can change
  completely, so "copy the donor's `svc_*.py`" buys about 30% of the lines. The method still worked: corpora, then
  per-service agents, then golden.
- **Accuracy risks:** the two worst would have gone unnoticed without care. golden.py's lenient IDS made the first
  measurement look like 71% when it was 3%. Seed provenance also differed from task to task.

**Top 3 fixes that would cut the next project's adaptation time:**
1. **Make `golden.py` honest.**
   - Report EXACT and coverage over all replayable calls, UNIMPL included.
   - Give IDS only for non-empty, equal id lists.
   - Take id keys from the pack (`universe.json` `pk_fields`, or a `sim.id_keys` key).

   This turns "copy a donor pack and measure" into a true cost estimate in one command.
2. **Move the universe loader into core (`core/universe/load.py`)**, with a small pack adapter (paths, schema reader,
   database prefix). It should detect and handle by itself what both packs hit:
   - both schema-file forms, deep-parsed or plain dumps, and per-table files that carry a task seed;
   - data-driven nullable/numeric relaxations;
   - same-seed detection by literal ids;
   - zero-row cleanup DELETEs.

   Its rollout copies should use the pack's prefix. This would have removed the 105 changed loader lines and 6 of the
   7 data surprises.
3. **Add a BOOTSTRAP "step 0: inventory and choose a donor".** One script, which must not hide an empty corpus,
   prints:
   - the material's layout (trajectory paths, model folders, verifier page names, schema-file form);
   - the new init list's tool-name overlap with each existing pack's registered tools.

   Put `TOOL_AGENT_BRIEF.md` in `core/docs/` as the template brief for parallel per-service agents; it was the biggest
   single time saver here.
