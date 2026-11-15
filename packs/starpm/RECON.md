# StarPM pack: recon of MCP_Eval_V3

Recon date 2026-11-15. Read-only recon of `~/Desktop/Personal/MCP_Eval_V3`. Nothing in that repo was
changed: no checkout, no edits, no commits. Other branches were read with `git show <ref>:<path>` and `git ls-tree`.
The helper outputs are in [recon/](recon/), and the scripts that made them are in [recon/scripts/](recon/scripts/)
(they read through `git show v4-StarPM:...`).

**Source of truth for StarPM: branch `v4-StarPM` @ `8fdbb4e` (2026-08-02).** The checked-out branch `express-wizard`
points at the same commit, but its working tree is **mid-migration to a sixth universe (ExpressWizard)**, and none of
that is committed:
- `StarPM_Base_Universe/` is staged for deletion (`D` in `git status`).
- `ExpressWizard_Base_Universe/`, `Audit_Tools/`, `Previous_Tasks/expresswizard/` and `.cursor/skills/audit-trajectories/` are untracked.
- `Universe_Tools/ACTIVE_UNIVERSE` reads `ExpressWizard_Base_Universe`.

So read StarPM only through `git show v4-StarPM:...`, never from the working tree. One branch holds a little more StarPM
data than `v4-StarPM`. `harmony-games-v4` @ `1397f20` (2026-08-11) archives **one more StarPM task**,
`6a6525cd79712508d8dafd97`, with 12 trajectories and 2 verifier pages, and it removes the StarPM universe folder.

Risk to flag to the user: the ExpressWizard work (25.7 MB data and 10 tasks with trajectories) exists only as untracked
files. A `git stash -u`, a `git clean` or a checkout could lose it.

---

## 1. Project model

**What a task is.** It is a flat folder with fixed file numbers. The contract is in `git show v4-StarPM:AGENTS.md`
("Task file numbering") and the template is in `Tasks_Template/`.

| # | File | Role |
|---|---|---|
| 1 | `1_Business_Function.txt` | one of 5 functions (Property Operations; Portfolio Coordination & Owner Relations; Quality Control & Field Services; Maintenance & Repairs; Leasing & Applicant Intake) |
| 2 | `2_Persona.txt` | one of 13 authoring personas ("Brooke Phillips - Apartment Property Supervisor") |
| 3 | `3_UniverseDataForThisTask.json` | snapshot placeholder (674 bytes in archives, never filled) |
| 4 | `4_Changelog.json` | **platform** `public._changelog` export after the inject: rows `{source:"public._changelog", row_data:"<json string>"}` with `operation` INSERT/UPDATE/DELETE, `schema_name`, `table_name`, `row_id`, `changed_fields`, `timestamp`. The user maintains this file; the pipeline never writes it |
| 5 | `5_Prompt.txt` | the prompt (plain text, no tool names or IDs, no em dashes) |
| 6 | `6_Oracle_Events.txt` | `OE n: ...` prose lines; tool names are allowed here only |
| 7 | `7_Rubrics.json` | list of `{title, category: "outcome"/"process", justification, evidence}`. **Schema drift:** some tasks use `criterion` instead of `title` and `"Outcome 2.1"` as the category (for example `hvac_readiness_signoff_6a62cca2`). There are no weights |
| 8 | `8_Verifier_Fails_Opus_4.8.txt`, `8_Verifier_Fails_Gemini_3.5_Flash.txt` | **the platform verifier page, pasted verbatim**: `Run #N`, `x/y criteria passed`, then TAB rows `<criterion>\t(Pass/Fail)\t<justification>` |
| 9 | `9_Universe_inject.sql` | the seed: plain PostgreSQL `INSERT` and `UPDATE` statements on schema-qualified tables, with `--` comments carrying the design. It is append-only after the first run (`.cursor/rules/inject-file-immutability.md`) |
| 10 | `10_Rubrics_Platform.json` | the rubric as it reads on the platform after upload |
| 11 | `11_AF_Rubric_Justifications_<Model>.json` | justifications for always-failing rows (`Docs/12_Always_Failing_Rubrics.md`) |
| 13–16 | Review-flow outputs | `13_Feedback.txt`, `14_Updated_Oracle_Events.txt`, `15_Updated_Rubrics.json`, `16_Updated_Prompt.txt` |
| 17 | `17_Trajectory_Ratings.json` | per-model Run#1 Pass/Fail with a score and a note |
| – | `Agent_Responses/{Opus,Gemini}/Run<N>_Trajectory.json` | platform trajectory downloads; an empty file means the run errored |

Rubric precedence when reading a task: 10 > 15 > 7 (`mcp-eval-runner` SKILL).

**The platform.** It is Scale's agent-env tasking platform (project "MCP Advanced V4"; Rubrics V3 since 2026-05-25).
- Environment ID `star-pm-generic-nofs`; Universe ID `star-pm-generic-expanded-nofs` (`Docs/10_How_To_Load_and_Edit_Universe.md`).
- The author edits the universe with the sandbox chatbot or SQL; the platform records `public._changelog`.
- "Run Agent" runs 6 runs. "Run Rubric Verifiers" runs the platform LLM judge, which is the only automated grader.
- Human QC then scores the task under the QC spec. Scores run 1 to 5: 1–2 Fail, 3–4 Pass, 5 Perfect (`Docs/13_QC_Companion.md`).
- There are **no portal slash-command evals** like HG's `/prompt`. Every eval text in this repo is a local LLM-run guide shipped with the universe package.
- The platform's own judge prompt is not in the repo; only its outputs are (the 8_ pages).

Where the texts live, all read via `git show v4-StarPM:<path>`:
- Platform and project docs: `Docs/1_Project_Instructions_Overall.md` (goal, difficulty target, rubric basics),
  `Docs/2_Rubrics_V3_Guidelines.md`, `Docs/3_Rubrics_V3_One_Pager.md`, `Docs/4_Prompt_Hard_Tips.md`,
  `Docs/6_Prompt_Relative_Time_Updates.md`, `Docs/7_QC_Spec_Doc1.json` and `Docs/8_QC_Spec_Doc2.md` (QC spec V3,
  updated 2026-07-16; it defines the severity taxonomy and the Unique Ground Truth dimension), `Docs/9_Common_Error.md`,
  `Docs/10_How_To_Load_and_Edit_Universe.md`, `Docs/12_Always_Failing_Rubrics.md`, `Docs/13_QC_Companion.md`.
  `Docs/5_*` and `Docs/11_Taxonomy.md` are legacy (TS/QC era) and must not be used.
- Eval guides (shipped, read-only): `Evals/0_Injection_Quality_Eval.md`, `1_Prompt_Eval.md`, `2_OE_Eval.md`,
  `3_Rubrics_Eval.md`, `4_Verifier_Fails_Eval.md`, `5_Submission_Gate_Eval.md`; the workflow is in
  `Guide/How_To_Use_This_Eval.md`.
- House supplements: `Evals_Supplement/5_Data_Inserts_Eval.md` (Phase 1.5), `6_Trajectory_Coherence_Eval.md`,
  `7_Trajectory_Grading_Eval.md`. `8_Trajectory_Data_Audit_Eval.md` exists only untracked in the working tree.

**Difficulty objective and bars** (`Docs/1_Project_Instructions_Overall.md` "Difficulty Target" and `Docs/10`):
- Six agent runs. A run **passes only if every rubric row passes** (binary, unweighted).
- The bar is per model: **pass@1 ≤ 40%** (at most 2 of 6 runs pass). **0% is allowed** if every row is valid.
- **The mean tool-call count over all runs must be 40 or more** (platform doc). The house generator gate says "avg
  tool-calls 15+" (`Prompt_Generator/Run.md`). These two conflict; the pack should use the platform's 40+.
- At least 4 of 6 agent runs and at least 4 of 6 verifier runs must succeed.
- House rule, seen in `17_Trajectory_Ratings.json` notes: Run#1 must fail for both models ("dual-model failure on Run#1").
- House gates: the UGT (Unique Ground Truth) council and the figure-spread veto (section 4).

This differs from HarmonyGames: HG scores a weighted mean with caps (90/85/70). The StarPM metric is **pass@1 over
all-rows-pass**, per model.

**Models graded.** Two runner interfaces:
- **Opus 4.8**: trajectories report `claude-opus-4-8` in Claude Code 2.1.177 with `bypassPermissions`, cwd `/app`.
- **"Gemini 3.5 Flash"**: the files carry this label, but 72 of 74 trajectories report `gemini-3.6-flash` and 2 report
  `gemini-3.5-flash`. This runs on a Gemini-CLI-style harness.

The platform text says "latest Opus" decides pass@1; the house pipeline gates both models.

**Fixed date.**
- **2026-07-01 (Wednesday), America/Chicago.** The active workflow window is 2026-05-01 → 2026-07-01.
- Old StarPM dates (April 26, April 28 and June 12, 2026) are drift tokens.
- The measured platform clock is **2026-07-01T14:00:00Z**: a `slack_send_message` returned `message_ts 1782914400.000000` (09:00 CDT), and base rows carry `created_time 2026-07-01T14:00:00Z`. This rests on one sample, so confirm it by golden replay.

## 2. Universe

**Location and format** (`git show v4-StarPM:StarPM_Base_Universe/...`, about 10 MB in 72 files):
- `Data/<service>/<table>.json`: one JSON array of row objects per table, with nested JSON already parsed.
- `Data/StarPM_Base_Universe_Complete_Data.json` (5.2 MB): the combined dump `[{source:"schema.table", row_data:{...}}]`. It is the output of `Get_Universe_Data.sql`, a `UNION ALL ... to_jsonb(t)` over all 60 tables run in the platform SQL viewer.
- `8_Universe_Schema.json`: 60 tables and 520 columns with `type`, `nullable`, `default` and `position`. Types: character varying 371, text 49, boolean 31, **jsonb 29**, integer 27, double precision 10, timestamptz 2, bigint 1. No foreign keys or indexes are recorded. Copy: [recon/8_Universe_Schema.json](recon/8_Universe_Schema.json).
- `universe.json`: the manifest. It holds PKs per table (all `id`, except `contacts.contacts=contact_id`, `hubspot.hubspot_properties=[object_type,name]` and `public._changelog=null`), person sources and fields, ID patterns, lifecycle states, deny tokens, deny tool prefixes, off-limits tools and the gate module.
- Human docs: `0_StarPM_One-Pager.md`, `1_StarPM_SUMMARY.md`, `2_StarPM_PERSONA BRIEFS.md`, `3_StarPM_TASK CATEGORIES.md`, `4_StarPM_SCENARIO STORYLINES.md`, `5_StarPM_ARTIFACTS.md`, `6_StarPM_GLOSSARY.md`, and the data landmines in `AUTHORING_BRIEF.md`.

**Size.** 3,892 rows in 33 non-empty tables; the other 27 tables are empty. See [recon/starpm_table_rowcounts.tsv](recon/starpm_table_rowcounts.tsv).
- Large tables: QuickBooks entities 625, Slack messages 580, Calendar events 565, Gmail messages 484 (bodies base64 in `payload`), HubSpot associations 388, Linear issues 230, HubSpot objects 187, Airtable records 170, Gmail threads 156.
- The base is **clean of task injections**: none of task b4's inject rows are in it.
- It was synced to the platform export on 2026-07-23 (`Base_Universe_Sync/reports/diff_report.md`; Airtable records 398 → 170). Every archived trajectory is dated 2026-07-21 → 07-26, so a few early tasks (`…955` on 07-21, `mesa_vista` on 07-22) may have run on the pre-sync base.

**Services.** One MCP server per run, named `mcp_<8 hex>`, random per run. Opus sees tools as `mcp__mcp_xxxxxxxx__<tool>`; Gemini sees them as `mcp_mcp<hex>_<tool>`. The server carries 8 services and **268 tools**:

| Service | Schema and tables | Tools |
|---|---|---|
| QuickBooks | `quickbooks.quickbooks_entities`: one polymorphic table; `entity_type` in account/bill/credit_memo/customer/estimate/invoice/item/payment/term/vendor; money in `properties` jsonb; whole dollars | 141 (8 hyphenated: `get-bill`, `update-bill`, `create-vendor`, ...) |
| Linear | 21 tables; one team OPS (`team_001`); issues `OPS-N`; states `state_OPS_0..4` | 42 |
| Airtable | 12 tables; one base `appPropertyOps`, tables `tblMaintenanceTickets` and `tblMakeReady` | 22 |
| Slack | 9 tables; 8 channels C001–C008 | 19 (prefixed `slack_`) |
| HubSpot | `hubspot.hubspot_objects`: polymorphic `object_type` in companies/contacts/deals/notes/tickets; `properties` jsonb | 14 |
| Gmail | messages, threads, drafts, labels | 13. Draft-only: `create_draft`, no send verb |
| GCalendar | `gcalendar_calendars` (20 rows) and `gcalendar_events` (attendees in `properties.attendees`) | 9 |
| Contacts | `contacts.contacts` | 8 (prefixed `contacts_`) |

There is **no filesystem MCP** (`nofs`; `filesystem_*` is off-limits). But the agent sandbox does hold local files at
`/workspace/company_files/{contracts,invoices,reports}/*.pdf`. 73 of 74 Opus runs list or read them: 159 PDF `Read`
calls, 21 `pdftotext` calls and 49 distinct paths.

**Tool catalog.** It is in `StarPM_Base_Universe/7_Server_Tools_Details.json` as
`{servers:[{name, tools:[{name, parameters:{p:{required:"required"/"optional", type}}, description}]}]}`. It matches
exactly the 268 MCP tool names offered in the run `init` (0 missing and 0 extra). Descriptions are recorded in this
catalog, but the run init shows names only, so whether they match the live server's descriptions is unverified. Recon
copies:
- [recon/7_Server_Tools_Details.json](recon/7_Server_Tools_Details.json): verbatim.
- [recon/tool_catalog_flat.json](recon/tool_catalog_flat.json): the flat list `[{name, server, parameters, description}]`, the shape `core/sim/server.py` reads.
- [recon/tool_catalog_summary.md](recon/tool_catalog_summary.md): signatures, with required parameters starred.
- [recon/observed_schema.json](recon/observed_schema.json): `{tools, observed_params}` in the HG `sim/observed_schema.json` shape, from 74 Opus inits and the parameters passed by all 148 runs.
- [recon/write_tools.json](recon/write_tools.json): 117 write tools picked by verb token.

Tool names are mostly not prefixed by service: `list_issues`, `search_threads`, `save_issue`, `update-bill`.

**Personas and identity.**
- There are 13 authoring personas (in `AUTHORING_BRIEF.md` and `2_StarPM_PERSONA BRIEFS.md`), each with one home business function, plus NPCs (owners, a court clerk, a code inspector). These 61 people appear in `contacts.contacts`, `slack.slack_users`, `linear.linear_users` and `airtable.airtable_users`; the manifest's `person_sources` folds them into one registry.
- Internal email is `first.last@starpm.com`.
- At run time the server is logged in as the task's persona in every service. Linear `get_user` returns `isMe:true` for Elias Navarro on an Elias task, and HubSpot `get_user_details` returns `owner_elias_navarro`.
- Gmail results appear scoped to the persona's mailbox: 9 of 9 threads in one run involve the persona, with `SENT` labels relative to them. This is not yet proven; check it by golden replay.

**How a seed is applied and checked.**
- On the platform, the author pastes `9_Universe_inject.sql` in the sandbox SQL viewer or uses the chatbot. The platform then exports `public._changelog` (4_).
- Locally, `verify_inject.py` (deterministic Phase 1.5) overlays the inject on the base in memory and proves FK resolution, amount reconciliation, dates on or before the universe date and reachability by a server. When it cannot prove a check it reports UNPROVEN. It calls the manifest's `domain_gates` from `Universe_Tools/starpm_gates.py`: `qb_entity_arithmetic`, `hubspot_deal_coherence`, `linear_issue_coherence`, `gcalendar_event_coherence`.
- `validate_sql_executes.py` parses the inject with pglast when it is installed. `Evals/0_Injection_Quality_Eval.md` and `Evals_Supplement/5_Data_Inserts_Eval.md` are the LLM gates.
- No local PostgreSQL was ever used. Every check runs on the JSON files.

## 3. Recorded runs and calibration data

Inventory files: [recon/starpm_task_inventory.tsv](recon/starpm_task_inventory.tsv),
[recon/starpm_tool_call_freq.tsv](recon/starpm_tool_call_freq.tsv) and
[recon/starpm_verifier_cells.tsv](recon/starpm_verifier_cells.tsv).

- **Trajectories: 148 on `v4-StarPM`** (`Previous_Tasks/starpm/<task>/Agent_Responses/{Opus,Gemini}/Run<N>_Trajectory.json`), covering 19 tasks. 11 tasks have 6 runs per model; 8 Review-flow tasks have Run1 per model. `harmony-games-v4` adds 12 more for task `…dafd97`, so the total is **160**. All runs completed successfully.
  - **Opus format:** Claude Code stream-json. A list of `system/init` (tools, `mcp_servers`, model), `assistant` and `user` messages with `tool_use` and `tool_result`, and a final `result` with `num_turns`, `duration_ms` and `total_cost_usd`. Opus runs had a median of 53 turns, about 385 s and about $3 each. The prompt is not in the file (it was passed with `-p`); use `5_Prompt.txt`.
  - **Gemini format:** `init/message/tool_use{tool_name,parameters,tool_id}/tool_result{tool_id,status,output}/result{stats}`.
  - **Output shape:** every MCP tool result is `{"result":"<json string>"}`, the same envelope as HG's `render()`. Inside it, Slack search returns a **markdown string** (`{"results":"# Search Results for: ..."}`), and the rest is JSON. Client-truncated results appear as `Error: result (148,585 characters) exceeds maximum allowed tokens`. Shapes and one sample per tool: [recon/starpm_output_shapes.md](recon/starpm_output_shapes.md).
  - **PDF reads are not recorded**: a `Read` result only says `PDF file read: <path> (5.4KB)`. Only the 21 `pdftotext` outputs keep any company-file text.
  - **Call volume:** Opus mean 50.5 calls in total (36.0 MCP); Gemini mean 47.1 (40.6 MCP).
- **Platform verifier pages: 38 pages on `v4-StarPM`; 20 have content.** They cover 10 tasks × 2 models × 6 runs = **120 graded runs and 4,044 cells** (2,899 Pass, 1,145 Fail), each with the judge's justification. `harmony-games-v4` adds 2 pages for `…dafd97`, which brings the total to 132 runs.
  - `core/sim/platform_cells.py` parses **9 of 10 tasks with 0 unmatched titles** ([recon/platform_cells_match.tsv](recon/platform_cells_match.tsv)).
  - It crashes on `hvac_readiness_signoff_6a62cca2` because that rubric uses `criterion` instead of `title`, so the pack needs a rubric normaliser.
  - Pass@1 per model ranges from 0/6 to 3/6, and the mean row-pass rate from 32% to 98% (computed from the pages).
- **Seeds for rebuilding each run's universe:**
  - Inject SQL exists for 4 tasks: `…12b4`, `alamo_hvac_toofeasy`, `hvac_readiness_signoff` and `makeready_closeout`.
  - Platform changelogs (4_) exist for 8 tasks on `v4-StarPM` (`…955`, `…961`, `…969`, `…fa4`, `…fce`, `…12b4`, `…d7b`, `hvac_readiness_signoff`) and for `…dafd97` on `harmony-games-v4`. Their rows can be rebuilt from `changed_fields`.
  - 9 tasks have neither: `…960`, `…963`, `…fbc`, `…fcc`, `…2a7`, `…2ca`, `…2d1`, `…d7d` and `mesa_vista`. Their runs cannot be golden-replayed on the exact state.
  - Of the 11 tasks with platform verifier pages, 7 have a seed (`…fa4`, `…fce`, `…12b4`, `…d7b`, `hvac_readiness_signoff`, `makeready_closeout`, `…dafd97`). The other 4 do not (`…960`, `…fbc`, `…2ca`, `…d7d`).
- **Other labels:** `17_Trajectory_Ratings.json` (per-model Run#1 verdicts and notes) is in all 19 tasks. House council grades are under `council_logs/human_grade_audit/` (221 files). Those are agent-made, not platform labels, so do not calibrate on them.
- **Other universes' runs on `v4-StarPM`:**
  - brookfield: 60 tasks, 83 trajectories, 54 verifier pages, 30 injects.
  - moveops: 7 tasks, 42 trajectories, 6 pages.
  - keystone: 3 tasks, 5 trajectories, 1 page.
  - `QC_Tasks/`: prior-universe QC verdicts and dispute outcomes. They are useful for QC calibration but not as StarPM data.

## 4. The repo's own pipeline

**Stages** (`PIPELINE_GUIDE.md`, `Prompt_Generator/Run.md`, `.cursor/skills/mcp-eval-generator/SKILL.md`):

Generate:
- Turn A: scenario, prompt and inject.
- Turn B: Evaluate gate.
- **Empirical dual-model difficulty gate**: 6 runs per model, at least 4 valid; each model 0–40% pass@1 "for the right reason". A run that is too easy is hardened with **append-only** inject blocks; the prompt is never touched.
- Turn C: OE and rubrics, plus the deterministic UGT gate and the spread gate.
- Turn D: final multi-model council.
- Turn E: the platform verifier grades the runs, and the verifier-fail pages patch the OE and rubrics.
- Turn F: trajectory grading.

Then evaluate (`mcp-eval-runner`): Phases 0, 1, 1.5, 2, 3 (with UGT), 4 and 5 (submission gate), then 6 (grading). The
readiness gates are in `phase_complete.py --phase 1..5/ugt/spread/archive`. Archive with
`save_task.py <name> && ./clear_task_folder.sh --apply`. The Attempt and Review flows differ only in where fixes land.

**Gates and tools:**
- `validate_task.py`: structural V3 checks (no tool names in prompt or criteria, Outcome ≥ Process, em-dash ban, deny-token drift scan, entity existence through the fact ledger).
- `verify_inject.py`: Phase 1.5, deterministic.
- `verifier_score.py`: pass@1 from the 8_ pages; strict parse.
- `audit_council/run_ugt_gate.py`: a 5-family council (in-chat subagents, or OpenRouter as fallback) that lists the distinct end states the rubric admits. Aggregation is deterministic; PASS needs at least 3 clean verdicts.
- `audit_council/run_spread_gate.py`: a figure-spread veto with closed-set reason tags per run.
- `rubric_naturalness.py` and `compare_rubrics.py`.
- `Universe_Tools/run_universe.py`, `build_graph.py` and `build_fact_ledger.py`: the relationship graph and the anti-hallucination fact ledger.
- `Base_Universe_Sync/sync_base_universe.py`: dry-run diff against a fresh platform export.
- `Audit_Tools/*`: trajectory-data audit; untracked, in the working tree only.
- The review council in `.cursor/agents/`, the generator councils in `Prompt_Generator/Agents/`, and the lessons in `Prompt_Generator/Learnings.md` and `Tools_To_Avoid.md`.

**Rubric rules** (`Docs/2_Rubrics_V3_Guidelines.md` and `3_Rubrics_V3_One_Pager.md`):
- Outcome rows are mandatory: 1.1 write results, 1.2 write content, 2.1 final-response facts.
- Process rows are optional and rare. Each is an exact 3-condition test, and Outcome rows must outnumber Process rows.
- Every row has three fields. Rows never name tools, are agent-centric, and are atomic, self-contained and objective. Subjective words are banned. Always-failing rows must be fixed or justified (`Docs/12`).

**Manifest system and drift guards.**
- `Universe_Tools/ACTIVE_UNIVERSE` and `<Universe>_Base_Universe/universe.json` drive every universe-specific constant. `_universe_common.py` fails closed when a required field is missing.
- Drift guards: `deny_tokens` (names of other universes, old dates, retired rubric categories), `deny_tool_prefixes`, `off_limits_tools`, `tool_service_prefixes` and `id_patterns`. They are scanned by `validate_task.py` and the skills.
- The migration process is in `Guide/UNIVERSE_MIGRATION_GUIDE.md` (162 KB, with an audit). Its split: "universe-shipped" artifacts (`Docs/`, `Evals/`, the universe docs) are replaced wholesale; "pipeline-owned" artifacts are adapted.

**Reusable as-is or project-specific:**

| Reusable for the core (generic once parametrised) | Project-specific, belongs in packs/starpm |
|---|---|
| Manifest-driven loader, person registry, graph and fact ledger (`Universe_Tools/_universe_common.py`, `build_*`) | `universe.json` values, `starpm_gates.py` domain gates |
| `verifier_score.py` (pass@1 from verifier pages); `core/sim/platform_cells.py` already parses the same page format | Rubric file precedence 10 > 15 > 7 and the `criterion`/`title` normalisation |
| UGT council aggregation `decide()` and the spread gate contract (`run_ugt_gate.py`, `run_spread_gate.py`) | UGT prompt text (cites the QC spec 06/09 rule), seat roster |
| `verify_inject.py` overlay framework (pluggable gate registry) | Data landmines (polymorphic QB/HubSpot jsonb, `Line` as a JSON string, bare numeric QB ids) |
| Base-sync dry-run diff; save/clear/restore with no-clobber archive | Task file numbering, dual-model file names, `Docs/`, `Evals/`, the QC spec |
| Deny-token drift scan (the core needs a generic "foreign-pack tokens" list) | Deny lists naming the other 5 universes |

## 5. Universes on the branches

| Branch (head) | Universe, key, date | Services | Data in branch | Third test universe? |
|---|---|---|---|---|
| `v4-StarPM` (8fdbb4e, 08-02), same as `express-wizard` HEAD | Star Property Management, `starpm`, **2026-07-01** | airtable, contacts, gcalendar, gmail, hubspot, linear, quickbooks, slack | yes, 10 MB, manifest | (this pack) |
| `harmony-games-v4` (1397f20, 08-11) | Harmony Games, `harmonygames`, **2026-02-28** | confluence, contacts, gcal, gdocs, gdrive, github, gmail, gsheets, gslides, linear, slack, snowflake, trello | **no**: docs, schema, `Tool_Access/*.json` and SQL only ("waiting for new data"); StarPM folder removed | no; also a different date from the live HG pack (2025-10-01 / 2026-02-14) |
| `moveops-main` (ca7cae4, 07-09) | MoveOps Inc., `moveops`, **2026-04-26** | airtable, calendar, contacts, crm, email, linear, quickbooks, slack | yes, 4.9 MB, manifest | **best candidate**: small, manifested, 7 MoveOps tasks with 42 trajectories and 6 verifier pages archived on `v4-StarPM`, different tool prefixes (`crm_`, `email_`, `calendar_`) |
| `mortgage-keystone-main` (a02c9f8, 07-10) | Keystone Mortgage Partners, `keystone`, **2026-04-28** | contacts, crm, email, filesystem, mortgage_los, quickbooks, slack, stripe | yes, 37.6 MB, manifest | possible; it has a filesystem service; 3 tasks with 5 trajectories and 1 page (thin) |
| `main` (657b408, 06-30), `brookfield-v3` (d144a3f, 07-18), `pipeline/ugt-strictness-calibration` (592a817, 06-26), `origin/Oh-My-MCP-eval` (f102cd9, 06-27) | Brookfield (CPA firm), **2026-06-12**, no manifest (pre-manifest era) | Airtable, Blackline, Calendar, Contacts, Email, Linear, Messaging, Oracle_GL, Records_Vault, Reminder, SAP_Subledger, Slack | yes, about 37 MB | strong on runs (60 tasks, 83 trajectories, 54 pages) but would need a manifest first |
| working tree only (uncommitted) | Express Wizard Fulfillment, `expresswizard`, **2026-07-31** | calendar, contacts, email, erp, hubspot, jira, oms, slack, tms, wms | yes, 25.7 MB, manifest, **no tool catalog file** | promising (10 tasks × 6 Opus runs, 9 pages) but unsafe until committed; the tool schemas would come from run inits |

## 6. Pack spec for packs/starpm/

The core reads `project.json`, not YAML (`core/sim/pack.py`). The fields below follow
`packs/harmonygames/project.json`. A YAML file with the same fields would need a loader change.

```json
{
  "name": "starpm",
  "description": "Scale agent-env MCP Advanced V4 (Rubrics V3): Star Property Management, Southwest Texas residential PM, 8 services.",
  "platform": {
    "name": "Scale agent-env", "environment_id": "star-pm-generic-nofs", "universe_id": "star-pm-generic-expanded-nofs",
    "evals": ["agent_runs_x6_per_model", "rubric_verifier", "human_qc_v3"],
    "graded_models": {"opus": "claude-opus-4-8", "gemini": "gemini-3.6-flash"},
    "model_labels": {"opus": "Opus_4.8", "gemini": "Gemini_3.5_Flash"}
  },
  "artifacts": {
    "business_function": "1_Business_Function.txt", "persona": "2_Persona.txt", "changelog": "4_Changelog.json",
    "prompt": "5_Prompt.txt", "oracle_events": "6_Oracle_Events.txt", "rubric": "7_Rubrics.json",
    "rubric_precedence": ["10_Rubrics_Platform.json", "15_Updated_Rubrics.json", "7_Rubrics.json"],
    "rubric_title_keys": ["title", "criterion"],
    "verifier_pages": {"opus": "8_Verifier_Fails_Opus_4.8.txt", "gemini": "8_Verifier_Fails_Gemini_3.5_Flash.txt"},
    "seed": "9_Universe_inject.sql", "seed_policy": "append_only_after_first_run",
    "af_justifications": "11_AF_Rubric_Justifications_{label}.json", "ratings": "17_Trajectory_Ratings.json",
    "trajectories": "Agent_Responses/{Opus|Gemini}/Run{n}_Trajectory.json"
  },
  "universe": {
    "name": "starpm_2026_07_01", "date": "2026-07-01", "timezone": "America/Chicago", "clock": "2026-07-01T14:00:00Z",
    "window": ["2026-05-01", "2026-07-01"], "base_db": "starpm_2026_07_01",
    "source": {"repo": "~/Desktop/Personal/MCP_Eval_V3", "ref": "v4-StarPM", "path": "StarPM_Base_Universe"},
    "schema_file": "universe/8_Universe_Schema.json", "manifest_file": "universe/universe.json",
    "loader": "packs/starpm/universe/load.py",
    "pg": {"host": "~/.ep_localdb/sock", "port": 54317, "user": "postgres", "bin": "/opt/homebrew/opt/postgresql@16/bin"}
  },
  "personas": {"source": "universe/AUTHORING_BRIEF.md + universe/2_StarPM_PERSONA BRIEFS.md", "registry": "contacts.contacts, slack.slack_users, linear.linear_users", "email_format": "first.last@starpm.com", "count_authoring": 13},
  "services": ["airtable", "contacts", "gcalendar", "gmail", "hubspot", "linear", "quickbooks", "slack"],
  "sim": {
    "mcp_server_name": "starpm",
    "platform_tool_prefix_regex": "^(mcp__mcp_[0-9a-f]{8}__|mcp_mcp[0-9a-f]{8}_)",
    "services_dir": "sim", "tool_names_file": "sim/observed_schema.json",
    "param_schema_files": ["platform/tool_catalog_flat.json"], "descriptions_file": "platform/tool_catalog_flat.json",
    "write_tools_file": "platform/write_tools.json", "plain_output_tools": [],
    "markdown_inner_tools": ["slack_search_public", "slack_search_public_and_private", "slack_search_channels", "slack_search_users", "slack_read_channel", "slack_read_thread"],
    "workspace_files_dir": "/workspace/company_files",
    "golden_corpora": []
  },
  "rollout": {"model": "claude-opus-4-8", "permission_mode": "bypassPermissions",
              "builtin_tools": ["Bash", "Read", "Write", "Edit", "Task", "TaskCreate", "TaskUpdate", "TaskList", "TaskGet"]},
  "difficulty": {"metric": "pass_at_1_all_rows", "per_model": true, "runs": 6, "max_pass_at_1": 0.4, "zero_pass_ok": true,
                 "min_valid_runs": 4, "min_valid_verifiers": 4, "min_mean_tool_calls": 40, "run1_must_fail": true},
  "rules": {"project": "rules/1_Project_Instructions_Overall.md", "rubrics": ["rules/2_Rubrics_V3_Guidelines.md", "rules/3_Rubrics_V3_One_Pager.md"],
            "qc": ["rules/7_QC_Spec_Doc1.json", "rules/8_QC_Spec_Doc2.md", "rules/13_QC_Companion.md", "rules/12_Always_Failing_Rubrics.md"],
            "evals": "rules/evals/ (Evals/0..5 + Evals_Supplement/5..7)", "authoring": "universe/AUTHORING_BRIEF.md",
            "drift": {"deny_tokens": "universe/universe.json#deny_tokens", "deny_tool_prefixes": "universe/universe.json#deny_tool_prefixes", "off_limits": ["filesystem_"]},
            "banned_chars": ["—", "–", "…"]}
}
```

**Rules docs to copy in** (from `v4-StarPM`, verbatim and read-only):
- From `Docs/`: 1, 2, 3, 4, 6, 7, 8, 9, 10, 12 and 13 (**not** 5 or 11).
- `Evals/0..5`, `Evals_Supplement/5..7`, `Guide/How_To_Use_This_Eval.md` and `Guide/Verifier_Fails_Template.txt`.
- `StarPM_Base_Universe/{0..6 docs, AUTHORING_BRIEF.md, universe.json, 7_Server_Tools_Details.json, 8_Universe_Schema.json}`.
- Lessons: `Prompt_Generator/Learnings.md`, `Tools_To_Avoid.md` and `Learnings_StormCloud_Discovery_UGT_Retro.md`.

**Universe loader** (`packs/starpm/universe/load.py`). This is small work: 3,892 rows.
1. `git show v4-StarPM:StarPM_Base_Universe/Data/StarPM_Base_Universe_Complete_Data.json` or the per-table files. Pin by commit sha.
2. Run `CREATE SCHEMA` for the 8 services and `public`.
3. Build `CREATE TABLE` from `8_Universe_Schema.json` with types, nullable and defaults. PKs come from `universe.json pk_fields`, including the composite key on `hubspot_properties`.
4. Insert the rows, with `json.dumps` for the 29 jsonb columns. Keep strings that only look like JSON as strings: QuickBooks `Line` can be a JSON string.
5. Add `public._changelog` and a row trigger that writes `{id,row_id,summary,operation,timestamp,table_name,schema_name,changed_fields}`, so a local inject produces a 4_ file in the platform's format.
6. A task DB is a copy of the base, then `psql -f 9_Universe_inject.sql`, or a replay of `4_Changelog.json` (INSERT and DELETE from `changed_fields`; UPDATE as a merge) when there is no SQL.
7. Parity check: the local `Get_Universe_Data.sql` output should equal the dump after the same normalisation `Base_Universe_Sync` uses: deep-parse nested JSON on both sides.

Serving straight from JSON in memory would also work at this size, but the inject SQL would then need a parser. PostgreSQL
runs it verbatim and matches the HG core's `db.py`.

**Simulator tools to implement first.** The order follows 5,661 recorded calls over 148 runs; only 88 of the 268
catalog tools were ever called (full list: [recon/sim_tool_priority.tsv](recon/sim_tool_priority.tsv)). The top 25
cover 87% of calls and the top 45 cover 97%.

| Ranks | Tools (calls) | Cumulative share |
|---|---|---|
| 1–10 | `list_issues` (524), `slack_search_public` (497), `search_threads` (482), `list_comments` (370), **`save_issue`** (281), `list_records_for_table` (249), `slack_read_channel` (245), `slack_search_channels` (238), **`save_comment`** (221), **`slack_send_message`** (207) | 59% |
| 11–25 | `list_events`, **`create_draft`**, `get_thread`, `list_tables_for_base`, `search_bills`, `list_bases`, `get_issue`, `search_crm_objects`, **`update_records_for_table`**, **`create_event`**, **`update-bill`**, `contacts_search_contacts`, `list_teams`, `search_invoices`, `search_vendors` | 87% |
| 26–45 | `update_event`, `slack_search_public_and_private`, `slack_search_users`, `search_records`, `search_bases`, `create_record_comment`, `list_issue_statuses`, `create_records_for_table`, `list_projects`, `update_invoice`, `search_customers`, `search_bill_payments`, `get_user_details`, `list_users`, `get_crm_objects`, `search_accounts`, `slack_read_thread`, `search_purchases`, `list_calendars`, `manage_crm_objects` | 97% |

Writes are in bold. Every other catalog tool should return the platform's "not available" error. A model-invented name
should get the platform's unknown-tool error.

**Changes the core needs for this pack.** These HG-isms in `core/sim` would break StarPM:
- `rollout.is_write` splits on the first `_`, so `save_issue` and `update-bill` are misread. Use `write_tools_file`.
- `make_corpus` and `expansion_audit` assume one fixed `mcp__<name>__` prefix, but the platform names change per run. Use `platform_tool_prefix_regex`.
- Default descriptions are built from `service_` prefixes. Use the catalog's descriptions.
- `HG_NOW` defaults to 2025-10-01. Read `universe.clock`.
- `score.py` reports a weighted mean and a perfect count. Add `pass_at_1_all_rows` per model.
- `platform_cells.py` needs the `criterion` key handled.
- `golden.py` compares by ID keys, so the markdown-text Slack results need text comparison.
- The rollout's built-in tool set has to include `Bash` and `Task*` and mount the company files.
- Gemini trajectories need a second reader; the local rollout can only reproduce the Claude Code (Opus) path.

**Calibration data available.**
- Grader: 132 platform-graded runs (11 tasks × 2 models × 6 runs), with justifications, joined to their trajectories.
  That is 4,044 cells on `v4-StarPM`, plus the 2 pages for `…dafd97` on `harmony-games-v4`. `platform_cells.py`
  already converts 9 of the 10 `v4-StarPM` tasks.
- Simulator golden tests: replay the read calls each run made before its first write, on base + seed. 7 graded tasks
  have a seed (84 runs); 3 more Run1-only tasks have a changelog (6 runs). Start with `…12b4`: it has inject SQL, a
  changelog, 12 runs and both verifier pages.
- Difficulty and spread: pass@1 per model and per task (0/6 to 3/6) and the failing row sets per run, from the same pages.

**Gaps:**
1. **The company files (`/workspace/company_files/**/*.pdf`) are missing.** 73 of 74 Opus runs read them. Only file names and 21 `pdftotext` outputs survive, so a local rollout cannot reproduce that evidence path; the `Read` tool results hold no PDF content. This needs a sandbox export from the platform.
2. **9 tasks have neither inject SQL nor a changelog**, including 4 of the 11 graded ones, so their runs cannot be golden-tested on the exact state. Early runs (07-21 and 07-22) may also predate the 2026-07-23 base sync.
3. **The platform judge prompt is not recorded**; only its decisions and justifications are. A local grader can be calibrated against outputs but cannot copy the judge.
4. **Tool descriptions are unverified** against the live server; the run init lists names only.
5. **Gmail persona scoping is unproven** (it looks scoped). The clock is measured once (14:00Z).
6. **Model mislabel:** files say Gemini 3.5 Flash but runs report `gemini-3.6-flash`. The Gemini harness differs, so no local Gemini rollout is possible without a second runner.
7. **The tool-call bar conflicts:** the platform requires a mean of 40 or more, the house generator says 15+. Use 40.
8. **The rubric schema is inconsistent** (`title` vs `criterion`; `outcome` vs `Outcome 2.1`).
9. The most complete StarPM archive is split: `harmony-games-v4` has one task more than `v4-StarPM`. Load from both or pick one sha.
10. The uncommitted ExpressWizard work in the source repo is at risk until the user commits it.
