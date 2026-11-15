# Cleanup inventory for the `v5-clean` branch (fix 8)

Written 2026-11-07 for `docs/PIPELINE_CLEANUP_TODO.md` fix 8. Read-only survey: nothing was deleted or edited except
this file. Every self-test ran in a throwaway copy of the repo (`/tmp/hgsim_copy`, without `Archive/`, `task/` and
`docs/rubrics/generator/`), never in the repo itself.

How it was built:

1. The live core was traced from `tools/stage_gate.py`, `docs/v3/STAGE_GATES.json`, the two stop hooks and the
   skills, then through every tool's imports, subprocess calls and runtime file reads (`open()`, `Path`, globs,
   `REPO / ...` constants), and through the docs the runbook and the gate texts send an agent to.
2. Every candidate path (top level, and the second level under `docs/`, `tools/`, `reference/`, `pipeline_v2/`,
   `.claude/`, `.cursor/`, deeper where a folder mixes live and dead parts) was grepped by full path and by basename
   across the live files.
3. Every tool's `--self-test` was run, then every DELETE and MERGE path was removed in the copy and the self-tests
   were run again (§4). The live checks on task 015's real files (`trap_plan_check`, `rubric_lint`,
   `prompt_check`) gave the same output before and after the simulated deletion.

Sizes count regular files on disk (symlinks and `.DS_Store` excluded); MB means MiB.

**Other work happened in the repo while this ran.** Another session modified `docs/PIPELINE_CLEANUP_TODO.md`,
`docs/v3/STAGE_GATES.json` and `tools/handoff_table.py`, and added `tools/versions.py` (fix 1, freeze on hand-off)
and `docs/difficulty_council_2026-11-07/ideas_gemini.md`. This inventory includes `versions.py` as KEEP. Re-run the
§3 grep before deleting if more lands.

## Totals

| Class | Rows | Files | MB | Tracked in git |
|---|---:|---:|---:|---:|
| KEEP | 111 | 892 | 48.5 | 891 (`tools/versions.py` is new and untracked) |
| MERGE (fold content, then delete) | 17 | 76 | 1.8 | 76 |
| DELETE | 64 | 7,888 | 517.4 | 7,887 (root `qc/` is untracked) |
| EVIDENCE | 2 | 23,164 | 2,434.7 | 23,241 (`Archive/` + task 015's replica runs) |
| UNSURE | 19 | 108 | 19.0 | 107 |
| Local, ignored (`task/`, task 015) | 1 | 3,176 | 1,227.7 | 0 |

DELETE plus MERGE removes 7,964 files and 519.2 MB from the branch. The three largest items are
`docs/rubrics/generator/` (4,657 files, 343.0 MB), `pipeline_v2/` apart from the verifier tools (494 files,
21.4 MB) and the three old replica workspaces (668 files, 58.6 MB).

## §1 The live core

What the current pipeline runs or reads at run time, as a dependency list. `A → B` means A runs, imports or reads B.

**Entry and hooks**
- `CLAUDE.md` → `AGENTS.md` (rewritten under fix 8).
- `.claude/settings.json` and `.cursor/hooks.json` → `tools/stage_gate.py --hook` → `task/qc/stage_gate.json`.
- `.claude/skills/v2-task/SKILL.md` (Cursor finds it through `.cursor/skills/README.md`) → `stage_gate.py`, RUNBOOK_V3.

**The gate**: `tools/stage_gate.py` → `docs/v3/STAGE_GATES.json`; imports `handoff_table`, `localdb`, `notify` and
`trap_plan_check`; runs `cap_check`. The checks, by stage:
- Stage 0: `docs/templates/1_ASSIGNMENT_V3.md`, `BUDGET_V3.md` and `0_PERMISSION.md` (gate 0.3 greps for `docs/permissions/`).
- Stage 1: QL I3 and R1 results (`docs/query_library/`); `localdb.py compare`; `cap_check.py`; `supply_check.py` (→ `localdb`, `trap_plan_check`).
- Stage 2: `trap_plan_check.py` (→ `docs/v3/bank_cards.json`, the BANK_FILES list, `strategy_freq`); `supply_check.py --verify-design`.
- Stage 3:
  - `seed_replay.js` lint, fresh and repaste (→ `@electric-sql/pglite`; `node_modules` is a symlink to the main checkout);
  - `localdb.py verify-seed` (→ `universes/hg_<date>/universe.json` and `known_issues.json`);
  - `beacon_check.py` (→ `seed_replay/beacon_dump.mjs`, `localdb`, `pool_check`);
  - the reach check (→ `docs/v3/REACH_CHECKLIST.md`, `docs/query_library/reach/REACH.sql`);
  - `ask_overlap_check.py` (→ `localdb`, `pool_check`);
  - the briefs `docs/v3/council/DESIGN_GATE.md`, `STYLE_LEAK.md`, `PM_CHIEF.md` and `PM1`–`PM4`, and `docs/v3/recon/EARLY_SANDBOX_BRIEF.md`;
  - `prompt_check.py` (→ `reference/tool_catalog/*.json`, `reference/prior/Persona_ACL_Roster.json`);
  - `qc_council.py readings --check` (→ `docs/qc/qc_spec.json`; its briefs name `docs/qc/UGT_GUIDE.md` and `docs/AUTHORING_V2.md` §3.5).
- Stage 3 and 4: `local_gate_check.py` (→ `artifact_check` → `qc_council`; `docs/evals_v2/received_2026-10-11/pkg/tools/hg_rubric_ledger.py`); `artifact_check.py`; `tools/versions.py` (new).
- Stage 5:
  - `baseline_gate.py --diverge` (→ `strategy_freq` → `tools/strategy_freq_tasks.json`, `Archive/`);
  - `rubric_lint.py` (→ `docs/evals_v2/local_replica/workspace/Evals/tools/hg_rubric_checks.py` and `hg_rubric_qc.py`, `reference/tool_catalog/`, `received_2026-10-11/pkg/references/tools/catalog.json`);
  - `local_gate_check.py --cmd rubric` (→ `rubric_lock_check` logic, the same `hg_rubric_ledger.py`).
- Stage 6:
  - `builder_check.py`;
  - `baseline_gate.py --verifier` (→ `review_verify` → **`pipeline_v2/tools/verifier_parse.py`** and **`gate_matrix.py`** → `targets.py` → `pipeline_v2/docs/CALIBRATION.md`);
  - `artifact_check.py`.

**Tools the runbook uses outside the gate**: `handoff_table.py` (→ `ql_check.py` → `knowledge/schema_cache.json`
and PGlite; `cap_check`; `localdb`; `versions`), `hgq.py` → `tools/hgq/` (→ `knowledge/schema_cache.json`),
`count_calls.py`, `trap_replay.py` (→ `count_calls`), `trap_cells.py`, `split_bundle.py`, `archive_task.py`,
`rubric_lock_check.py`, `qc_spec_build.py` (→ `docs/qc/*`, including `docs/qc/v1/` today).

**Local eval replica** (the local gate's dry run (a) for `/rubric`): `docs/evals_v2/local_replica/RUN.md`, its
`tools/` (`make_prompts.py` → `prompts/`, `prompts/v2/`, `docs/templates/followups/deep_check_rubric.txt`,
`workspace/Evals/...`), `prompts/`, `workspace/` (a copy of `received_2026-10-11/pkg`), and the calibration runs
`calib_cdef55d0` and `calib_cdef55d0_v2`. Every `task0NN_*` folder there is an old run output; the `task015_*`
ones still belong to the open task. The dry runs for `/injection`, `/prompt` and `/oe` read the eval texts in
`received_2026-10-11/pkg/` directly (RECON_V3 §5 X5).

**Docs the current process reads for content**
- RUNBOOK_V3 and the V3 checklists, all in `docs/v3/`: RECON_V3, RECON_BRIEF, PROMPT_CHECKLIST, RUBRIC_CHECKLIST, RUBRIC_DEEP_RECHECK, RUBRIC_METHOD, LOCAL_GATE, REACH_CHECKLIST, LOCAL_DUMP, NOTIFY, the council briefs, `recon/`.
- The difficulty bank: the RUNBOOK_V3 §4 table, DIFFICULTY_PLAN §5, the retros of tasks 005, 006 and 009, and the analogue card. The bank also includes the V2 sections RUNBOOK §4, DIFFICULTY_V2 §3.1 and §12.3, and FAILURE_ENGINEERING §4 and §8, which are MERGE candidates.
- The platform's guidelines in `docs/instructions/v3/` and `v2/`, and the eval package `received_2026-10-11/pkg/`.
- The QC docs: `docs/qc/` (QC_SPEC, QC_LESSONS, UGT_GUIDE, qc_spec.json, QC_Spec_Doc.html) and `PLATFORM_FACTS.md`.
- The templates and follow-ups in `docs/templates/` (followups, 0_PERMISSION, 1_ASSIGNMENT_V3, BUDGET_V3, RUBRIC_PLAN_V3, TASK_README_V2, REVIEW_STUB), `docs/permissions/` and `docs/query_library/`.
- The V2 sections RUNBOOK_V3 §8 still sends an agent to, all MERGE candidates:
  - PLAYBOOK 6.0 and 8.1–8.4;
  - AUTHORING_V2 §1, §3.1, §3.5 and §5.5;
  - the RUBRICS.md title laws;
  - RUNBOOK rules 4–5 and §3–§5.
- The decision logs `docs/v3/DECISIONS_V3.md` and `docs/V2_MIGRATION.md`, which stay as the record.

## §2 Classification

KEEP: live; the reason names who uses it. MERGE: fold the named content into the new `AGENTS.md` or a kept doc, then
delete. DELETE: retired; the reason confirms there is no live reader, or §3 lists what must change first. EVIDENCE:
kept as task records. UNSURE: see §5.

| Path | Class | Reason / users | Files | MB |
|---|---|---|---:|---:|
| `AGENTS.md` | KEEP | Rewritten from scratch on this branch (fix 8). Read by every Cursor/Claude session; `local_gate_check.py` cites it. | 1 | 0.04 |
| `CLAUDE.md` | KEEP | Imports AGENTS.md; fix 8 says it stays as is. | 1 | 0.00 |
| `.gitignore` | KEEP | Keeps `task/`, `review/`, dumps out of git; `archive_task.py` relies on it. | 1 | 0.00 |
| `.claude/settings.json` | KEEP | Claude Code stop hook: `stage_gate.py task --hook claude`. | 1 | 0.00 |
| `.cursor/hooks.json` | KEEP | Cursor stop hook: `stage_gate.py task --hook cursor`. | 1 | 0.00 |
| `.cursor/skills/README.md` | KEEP | Pointer that tells Cursor the skills live in `.claude/skills/`. Update if a skill is renamed. | 1 | 0.00 |
| `.claude/skills/v2-task` | KEEP | The stage-by-stage task skill (stage gate, RUNBOOK_V3). Name and text are V2/V3-era: rewrite to match the new AGENTS.md. | 1 | 0.01 |
| `.claude/skills/v2-review` | UNSURE | L1 review skill (another author's task). Live only if L1 reviews are still part of the work; see §5. | 1 | 0.01 |
| `.claude/skills/rubric-builder` | DELETE | Its own description says Spec V2 only, never on a V3 task (OC-82). No tool or gate calls it. | 1 | 0.01 |
| `hgq.py` | KEEP | Entry point for `tools/hgq` (batched Explorer checks); RUNBOOK_V3 §7. | 1 | 0.00 |
| `tests` | KEEP | `tests/test_hgq.py`, unit tests for `tools/hgq` (11 tests, OK). | 2 | 0.01 |
| `knowledge/schema_cache.json` | KEEP | Read at run time by `ql_check.py` (PGlite run) and `tools/hgq/core.py`. | 1 | 0.03 |
| `knowledge/Bundle_Data.zip` | DELETE | Byte-identical to root `Bundle_Data.zip`; nothing reads it. | 1 | 0.16 |
| `universes/hg_2025_10_01` | KEEP | `localdb.py verify-seed` reads `universe.json` + `known_issues.json` (gate 3.4v). | 2 | 0.00 |
| `universes/hg_2026_02_14` | KEEP | Same, for the Feb 14, 2026 universe. | 2 | 0.00 |
| `universes/ACTIVE_UNIVERSE` | UNSURE | Declared in AGENTS.md's V4 block, but no tool reads it. Wire it or delete it. | 1 | 0.00 |
| `Archive` | EVIDENCE | Past task and review records. Stays (fix 8). 22,630 tracked entries: 22,553 files plus 77 symlinks (not counted in the sizes). | 22553 | 2423.11 |
| `task` | KEEP (local) | Local working folder, ignored by git; holds task 015 (paused, not yet submitted). Out of scope for deletion. | 3176 | 1227.69 |
| `qc` | DELETE | Untracked stray: `qc/stage_gate.json` written 2026-11-05 by a `stage_gate.py` run pointed at the repo root instead of `task/`. | 1 | 0.00 |
| `SANDBOX_PROMPTS.md` | DELETE | V2 sandbox brief; V3 uses `docs/v3/RECON_BRIEF.md`. Live mentions to drop first: `split_bundle.py` docstring, `v2-task` skill. | 1 | 0.06 |
| `random.html` | DELETE | Stray page; no reference anywhere. | 1 | 0.04 |
| `.playwright-mcp` | DELETE | Stray browser-MCP logs from 2026-10-10; no reference. | 2 | 0.03 |
| `BUNDLE_REPORTS (2).md` | DELETE | Byte-identical to `docs/evals_v2/received_2026-10-11/bundle_reports_2/BUNDLE_REPORTS_2.md`; no reference. | 1 | 0.86 |
| `ALL_Data.zip` | DELETE | 2026-09-30 sandbox bundle of an old task. `split_bundle.py` only uses the name in its usage text. | 1 | 0.04 |
| `Bundle_Data.zip` | DELETE | Old sandbox bundle; duplicate of `knowledge/Bundle_Data.zip`; no reference. | 1 | 0.16 |
| `Evals_package.zip` | DELETE | Byte-identical to `docs/evals_v2/received_2026-10-11/_zips/Evals_package.zip`; no reference. | 1 | 14.43 |
| `Evals_task_inputs.zip` | DELETE | Byte-identical to `docs/evals_v2/received_2026-10-11/_zips/Evals_task_inputs.zip`; no reference. | 1 | 0.07 |
| `datafiles.zip` | DELETE | 2026-09-24 cohort notes of an early task; no reference. | 1 | 0.02 |
| `reports.zip` | DELETE | 2026-09-24 eval reports of an early task; no reference. | 1 | 0.04 |
| `instructions.zip` | DELETE | The V1 guideline PDFs (same files as `docs/instructions/*.pdf`). AGENTS.md lists it as never-guidance. | 1 | 16.34 |
| `tools.zip` | DELETE | Every file byte-identical to `reference/tool_catalog/*.json`; no reference. | 1 | 0.01 |
| `refernce_tasks` | UNSURE | Three platform reference tasks with their QC feedback. No live reference; could be useful exemplars or Archive-style evidence. | 18 | 1.15 |
| `reference/tool_catalog` | KEEP | Read at run time by `prompt_check.py` and `rubric_lint.py` (tool-name checks, OE_TOOL). | 14 | 0.13 |
| `reference/prior/Persona_ACL_Roster.json` | KEEP | Read at run time by `prompt_check.py` (ROSTER). | 1 | 0.00 |
| `reference/prior (all other files)` | DELETE | V1-era universe briefs, schema, tool-access lists, `v3_audit_lib_reference.py`. AGENTS.md: never guidance. No tool reads them. | 22 | 0.42 |
| `reference/manual` | DELETE | Original Conference manual (pre-V2). AGENTS.md: never guidance. No live reference. | 2 | 0.14 |
| `reference/submitted_task_002` | DELETE | Task 002's submitted text (V1 flow). No live reference. | 3 | 1.68 |
| `pipeline_v2/tools/verifier_parse.py` | MERGE | LIVE: `review_verify.py` runs it (PARSE) and `baseline_gate.py` (gate 6.2) calls `review_verify.analyse`. Move into `tools/`, then fix the path. | 1 | 0.02 |
| `pipeline_v2/tools/gate_matrix.py` | MERGE | LIVE: `review_verify.py` runs it (MATRIX) for the per-row detail. Move into `tools/` with verifier_parse. | 1 | 0.01 |
| `pipeline_v2/tools/targets.py` | MERGE | Imported by gate_matrix.py. Move with it. | 1 | 0.01 |
| `pipeline_v2/docs/CALIBRATION.md` | MERGE | gate_matrix reads its `#targets panel.*` block in baseline mode (soft: prints an error line if missing). Fold the four numbers into gate_matrix or a kept file, or drop `in_band`. | 1 | 0.04 |
| `pipeline_v2/tests (test_verifier.py, test_calibration.py + their fixtures)` | MERGE | The only tests of verifier_parse/gate_matrix/targets (59 tests, OK). Move with the three tools. | 40 | 0.57 |
| `pipeline_v2 (everything else)` | DELETE | The retired V2 build pipeline (plan, cutover, build records, workflows, other tools and tests). AGENTS.md: never guidance. | 494 | 21.36 |
| `tools/stage_gate.py` | KEEP | The gate; both stop hooks call it; reads `docs/v3/STAGE_GATES.json`. | 1 | 0.02 |
| `tools/versions.py` | KEEP | NEW, untracked, written 2026-11-07 by another session (fix 1, freeze on hand-off). STAGE_GATES.json and handoff_table.py already call it. | 1 | 0.01 |
| `tools/handoff_table.py` | KEEP | Every operator hand-off (OC-90); imported by stage_gate (universe_date); runs ql_check and localdb. | 1 | 0.01 |
| `tools/localdb.py` | KEEP | Local dump: gates 1.3, 3.4v, 3.5r; imported by stage_gate, handoff_table, beacon_check, ask_overlap_check, supply_check. | 1 | 0.04 |
| `tools/notify.py` | KEEP | Imported by stage_gate (phone ping). | 1 | 0.02 |
| `tools/cap_check.py` | KEEP | Gate 1.5 (run by stage_gate and handoff_table). | 1 | 0.00 |
| `tools/supply_check.py` | KEEP | Gates 1.6 and 2.3. | 1 | 0.02 |
| `tools/trap_plan_check.py` | KEEP | Gates 2.2, 3.5c, 3.5r (imported); reads `docs/v3/bank_cards.json` and validates doc:line citations against its BANK_FILES. | 1 | 0.04 |
| `tools/seed_replay` | KEEP | seed_replay.js (gates 3.2-3.4), beacon_dump.mjs (used by beacon_check), README, package.json. `node_modules` is a symlink to the main checkout. | 6 | 0.04 |
| `tools/seed_replay/examples` | KEEP | Mock base for `seed_replay --base` (README's worked example). Keep unless a task base always comes from `task/seed_replay/`. | 2 | 0.02 |
| `tools/beacon_check.py` | KEEP | Gate 3.5. | 1 | 0.01 |
| `tools/ask_overlap_check.py` | KEEP | Gate 3.5w; imports pool_check and localdb. | 1 | 0.02 |
| `tools/pool_check.py` | KEEP | Imported by ask_overlap_check and beacon_check (no-dump path); reads `tools/tests/fixtures/frontload_task013`. | 1 | 0.03 |
| `tools/prompt_check.py` | KEEP | Gate 3.6. | 1 | 0.03 |
| `tools/qc_council.py` | KEEP | Gate 3.8 (`readings task --check`); imported by artifact_check; also the review council. | 1 | 0.11 |
| `tools/local_gate_check.py` | KEEP | Gates 4.1, 4.4, 5.3a, 5.4a; imports artifact_check; loads `pkg/tools/hg_rubric_ledger.py`. | 1 | 0.03 |
| `tools/artifact_check.py` | KEEP | Gates 4.7, 6.4. | 1 | 0.01 |
| `tools/baseline_gate.py` | KEEP | Gates 5.2d, 6.2; imports review_verify and strategy_freq; reads strategy_freq_tasks.json. | 1 | 0.03 |
| `tools/review_verify.py` | KEEP | Imported by baseline_gate; runs pipeline_v2's verifier_parse/gate_matrix (path must change after the move). | 1 | 0.03 |
| `tools/strategy_freq.py` | KEEP | Imported by baseline_gate (--diverge); scans `Archive/` and `task/`. | 1 | 0.02 |
| `tools/strategy_freq_tasks.json` | KEEP | Config read by strategy_freq and baseline_gate. | 1 | 0.00 |
| `tools/rubric_lint.py` | KEEP | Gate 5.4; loads the platform's hg_rubric_checks/hg_rubric_qc from the replica workspace; reads tool catalogs. | 1 | 0.12 |
| `tools/builder_check.py` | KEEP | Gate 6.0. | 1 | 0.02 |
| `tools/rubric_lock_check.py` | KEEP | The DELTA row-hash lock (OC-93); loads `pkg/tools/hg_rubric_ledger.py`. | 1 | 0.01 |
| `tools/ql_check.py` | KEEP | Run by handoff_table on every .sql hand-off; reads knowledge/schema_cache.json. | 1 | 0.01 |
| `tools/hgq` | KEEP | Batched Explorer checks (`hgq.py`); probes.sql. | 4 | 0.04 |
| `tools/count_calls.py` | KEEP | Tool-call counts (RUNBOOK_V3 §6); imported by trap_replay, called by qc_council/new_review. | 1 | 0.04 |
| `tools/trap_replay.py` | KEEP | The B5 replay gate (RUNBOOK_V3 §4). | 1 | 0.07 |
| `tools/trap_cells.py` | KEEP | `findings/trap_cells.csv` (RUNBOOK_V3 stage 6, OC-105). | 1 | 0.01 |
| `tools/split_bundle.py` | KEEP | Splits sandbox bundles (OC-28). | 1 | 0.01 |
| `tools/archive_task.py` | KEEP | Step 0 archive (OC-107). | 1 | 0.01 |
| `tools/qc_spec_build.py` | KEEP | QC spec refresh/`--check` (RUNBOOK_V3 §7, §9). Builds V1 outputs too: needs an edit once `docs/qc/v1` goes. | 1 | 0.04 |
| `tools/__init__.py` | KEEP | Makes `from tools import ...` work (artifact_check, local_gate_check, qc_council, trap_replay). | 1 | 0.00 |
| `tools/tests (the four test scripts)` | KEEP | test_ask_overlap, test_beacon_check, test_trap_plan_cross, test_pool_templates (all PASS). | 4 | 0.02 |
| `tools/tests/fixtures` | KEEP | Read by pool_check, ask_overlap tests, beacon test, trap_plan_cross test; `reach/` and `profile/` are the example fills REACH_CHECKLIST and the profile template cite. | 130 | 3.43 |
| `tools/fixtures/review_smoke` | KEEP | Self-test fixture of review_verify, qc_council and new_review. | 4 | 0.01 |
| `tools/new_review.py` | UNSURE | L1 review folder tool. Live only if L1 reviews continue (§5). | 1 | 0.02 |
| `tools/feedback_check.py` | UNSURE | L1 review feedback check; imported by nothing in the task path (qc_council only cites it). Live only if reviews continue. | 1 | 0.01 |
| `tools/v2model.py` | DELETE | Hardness worksheet scorer; RUNBOOK_V3 §7: not used under V3. Nothing imports it. | 1 | 0.06 |
| `tools/trap_replay_examples` | DELETE | One example spec from review L1_003; no tool or live doc reads it (only PLAYBOOK and an old retro). | 1 | 0.00 |
| `docs/PIPELINE_CLEANUP_TODO.md` | KEEP | The open fix list (fixes 1-11). Delete only when every fix is built. | 1 | 0.01 |
| `docs/PLATFORM_FACTS.md` | KEEP | Platform observations; RECON_BRIEF and RUBRIC_CHECKLIST cite it for content. | 1 | 0.14 |
| `docs/V2_MIGRATION.md` | KEEP | OC/ND decision log (fix 8: stays as the record of why). `feedback_check.py` cites it. | 1 | 0.13 |
| `docs/RUNBOOK.md` | MERGE | V2 runbook. Live content: §4 mechanism bank (a trap_plan_check BANK_FILE, B1 'open the bank'), §5 rubric checklist (rubric_lint prints 'docs/RUNBOOK.md section 5 is the checklist' in its MANUAL), rules 4-5 realism, §3 L1 review runbook (if reviews stay). Fold into the bank doc / RUBRIC_CHECKLIST / AGENTS.md, then delete. | 1 | 0.02 |
| `docs/DIFFICULTY_V2.md` | MERGE | Live content: §3.1 measured catalogue M1-M14 and §12.3 (B1 bank). A trap_plan_check BANK_FILE. Fold into the bank doc, then delete. | 1 | 0.16 |
| `docs/FAILURE_ENGINEERING.md` | MERGE | Live content: §4 query patterns and §8 method failure modes (B1 bank). A trap_plan_check BANK_FILE. Fold into the bank doc, then delete. | 1 | 0.09 |
| `docs/PLAYBOOK.md` | MERGE | Live content per RUNBOOK_V3 §8: 6.0 step 0 (archive and move), 8.1-8.4 seed manifest, history rows, sender voice, cutoffs, 2.6 evidence handling. Fold those into AGENTS.md or a seed doc, then delete. | 1 | 0.26 |
| `docs/AUTHORING_V2.md` | MERGE | Live content: §1 Mode A/Mode B gate and who drafts what; persona view/ACL (RUNBOOK_V3 §8); §3.5 'The readings file' and §3.1 ranking rules, which qc_council's readings briefs (gate 3.8) tell each subagent to open; §5.5 house style (`rubric_lint --house-style`). Fold §3.1/§3.5 into a kept doc the briefs can name, the rest into AGENTS.md, then delete. Every docs/permissions record cites it on line 3. | 1 | 0.02 |
| `docs/RUBRICS.md` | MERGE | Live content: rubric title laws and templates (RUNBOOK_V3 §8, RUBRIC_CHECKLIST). Fold into RUBRIC_CHECKLIST or AGENTS.md's rubric laws, then delete. | 1 | 0.02 |
| `docs/REVIEW.md` | UNSURE | L1 review process. Keep only if reviews continue; qc_spec_build and new_review cite it. | 1 | 0.02 |
| `docs/REVIEW_COUNCIL.md` | UNSURE | The review council's method (qc_council build/fails/collect review). Keep only if reviews continue. | 1 | 0.01 |
| `docs/DECISIONS.md` | DELETE | Historical decision log (V1). AGENTS.md: never guidance. No tool reads it. | 1 | 0.08 |
| `docs/PLAYBOOK_pre-V2_frozen_2026-09-28.md` | DELETE | Frozen pre-V2 playbook; named in fix 8. | 1 | 0.09 |
| `docs/RUBRIC_GENERATOR_PLAN.md` | DELETE | Superseded plan (its own header says so, 2026-10-10). No live reference. | 1 | 0.02 |
| `docs/history` | DELETE | Named in fix 8. No live reference. | 9 | 0.23 |
| `docs/audit` | DELETE | Councils and audits of 2026-09-28 to 2026-10-23. qc_council's docstring cites `2026-10-04_ugt_council/CHIEF.md` as the origin of a gate (comment only). | 55 | 1.87 |
| `docs/evals` | DELETE | V1 eval texts (fix 8). rubric_lint's self-test asserts its docstring does NOT mention `docs/evals/rubric.txt`; no reader. | 8 | 0.30 |
| `docs/difficulty_council_2026-11-07` | UNSURE | Today's design-only council for fix 10 (difficulty loop), marked in progress. Keep until fix 10 is built, then fold the chosen levers into the bank and delete. | 8 | 0.30 |
| `docs/permissions` | KEEP | Mode B records; gate 0.3 greps `0_PERMISSION.md` for this path. All 10 files are small records (incl. two review-specific ones). | 10 | 0.07 |
| `docs/query_library` | KEEP | QL/R/S/P templates and README; ql_check reads R_examples.json; pool_check and test_pool_templates read `pools/`; profile/ and reach/ are FAST_PATH and REACH_CHECKLIST templates. | 49 | 0.16 |
| `docs/instructions/v3` | KEEP | The current platform guideline (V3 flow, OE, rubric, hardness, tool-calls, known data issues). | 9 | 0.24 |
| `docs/instructions/v2` | KEEP | Platform's V2 guideline slices; still apply where V3 is silent (RUNBOOK_V3 header); prompt_check and DESIGN_GATE cite them. | 17 | 2.12 |
| `docs/instructions/README.md` | KEEP | Needs an edit: says `v2/` is current and explains the V1 PDFs. | 1 | 0.00 |
| `docs/instructions/*.pdf` | DELETE | The ten V1 guideline PDFs (one is 15 MB). AGENTS.md: never guidance. | 10 | 16.39 |
| `docs/qc/QC_SPEC.md` | KEEP | QC's 30 rows; qc_council, review_verify, v2-review cite it. | 1 | 0.04 |
| `docs/qc/qc_spec.json` | KEEP | Read at run time by qc_council (SPEC); written by qc_spec_build. | 1 | 0.05 |
| `docs/qc/QC_Spec_Doc.html` | KEEP | qc_spec_build's archived page (`--check` compares). | 1 | 0.21 |
| `docs/qc/QC_LESSONS.md` | KEEP | qc_council's auditor briefs name it; PM4 reads it. | 1 | 0.01 |
| `docs/qc/UGT_GUIDE.md` | KEEP | qc_council readings briefs; PM1, PROMPT_CHECKLIST. | 1 | 0.01 |
| `docs/qc/DELTAS.md` | KEEP | Written by qc_spec_build; v2-review cites it. | 1 | 0.03 |
| `docs/qc/OPTIONS.md` | KEEP | Written by qc_spec_build. | 1 | 0.01 |
| `docs/qc/QC_REVIEW_FORMS.txt` | KEEP | Written by qc_spec_build (review form text). | 1 | 0.01 |
| `docs/qc/V1_TO_V2.md` | DELETE | V1-to-V2 row map. Live mentions to drop first: qc_spec_build's generated text, review_verify docstring. | 1 | 0.02 |
| `docs/qc/v1` | DELETE | V1 QC spec copies (fix 8). qc_spec_build builds a V1 block from `v1/QC_Spec_Doc.html`: edit it first (see §3). | 6 | 0.23 |
| `docs/qc/received_2026-10-02` | DELETE | Source copies of the QC spec V2 and CB guidelines as received; the current page is `QC_Spec_Doc.html`, the guidelines are in `docs/instructions/v2/SOURCE_*`. | 5 | 2.02 |
| `docs/qc/received_2026-10-04` | UNSURE | QC's 'Prompt/Rubric Common Errors' (Oct 4). No live reader; unclear whether still current platform guidance. | 3 | 0.04 |
| `docs/qc/received_2026-10-07` | UNSURE | QC's 'Common Errors Simple' (Oct 7). rubric_lint cites it in a comment only. Same question. | 3 | 0.03 |
| `docs/qc/eval_issues_for_team_2026-10-02.md` | DELETE | A one-off note to the team. No reference. | 1 | 0.00 |
| `docs/retro/2026-10-01_task005_retro.md` | KEEP | Bank file: RUNBOOK_V3 B1 names tasks 005/006/009 retros 'above all'; archived trap plans cite it by line. | 1 | 0.01 |
| `docs/retro/2026-10-02_task006_retro.md` | KEEP | Bank file: cited by line in RUNBOOK_V3 §4, bank_cards.json and trap_plan_check's self-test. | 1 | 0.00 |
| `docs/retro/2026-10-23_task009_retro.md` | KEEP | Bank file and the source of OC-83's trap sizing (RUNBOOK_V3 §4). | 1 | 0.01 |
| `docs/retro/2026-10-30_task012_retro.md` | UNSURE | Task 012's measured placements (B1 says `docs/retro/*`). Keep as bank, or fold its learnings into AGENTS.md (fix 8). | 1 | 0.03 |
| `docs/retro/2026-09-18_task002_retro.md` | UNSURE | Pre-V2 task retro; in B1's `docs/retro/*` glob. Trim the bank to 005/006/009/012, or keep? | 1 | 0.06 |
| `docs/retro/2026-09-22_task003_retro.md` | UNSURE | Same question as task 002. | 1 | 0.02 |
| `docs/retro/2026-09-24_task004_retro.md` | UNSURE | Same question as task 002. | 1 | 0.02 |
| `docs/retro/2026-10-06_owen_review_retro.md` | DELETE | Review retro; cited only in comments (qc_council, trap_replay) and the v2-review skill. | 1 | 0.01 |
| `docs/retro/2026-10-09_process_retro.md` | MERGE | The 'why' behind the runbook's ten rules; fold any still-live learning into AGENTS.md, then delete. | 1 | 0.01 |
| `docs/retro/2026-09-18_raw` | DELETE | Raw retro inputs (history). | 28 | 0.54 |
| `docs/retro/2026-10-06_raw` | DELETE | Raw retro inputs (history). | 6 | 0.24 |
| `docs/retro/2026-10-31_pipeline_update` | DELETE | Pipeline-update council outputs; REACH_CHECKLIST cites `reach_council/` as its origin only. | 38 | 0.34 |
| `docs/retro/council_2026-10-30_*.md (3 files)` | DELETE | Councils of a past decision (task 012 retro). | 3 | 0.09 |
| `docs/rubrics/generator` | DELETE | Rubric-generator experiments (DESIGN_v10, council, poc, poc2): the single largest item. No live reference. | 4657 | 343.03 |
| `docs/rubrics/writer` | DELETE | Rubric Writer and builder harness behind the V2-only `rubric-builder` skill. rubric_lint cites `writer/rounds/round4` in a comment only. | 1185 | 18.52 |
| `docs/rubrics/teambot` | DELETE | The team bot, retired by OC-81; RECON_V3 itself says retire it. | 22 | 0.69 |
| `docs/rubrics/QC_AND_TEAMBOT.md` | DELETE | Same: team bot retired (OC-81). | 1 | 0.04 |
| `docs/rubrics/HISTORY.md` | DELETE | Rubric history log (652 KB). No live reference. | 1 | 0.64 |
| `docs/rubrics/PLATFORM_RULEBOOK.md` | DELETE | Extraction from the Oct 7 eval package; superseded by `received_2026-10-11/pkg` (LOCAL_GATE rule 7: the eval text wins). | 1 | 0.09 |
| `docs/rubrics/backtest_2026-10-09` | DELETE | Backtest of a past rubric method. | 5 | 0.09 |
| `docs/rubrics/council_2026-10-14` | DELETE | Council of a past decision. | 6 | 0.10 |
| `docs/rubrics/data` | UNSURE | Measured corpus of rubric-judge findings (corpus_findings.*, backtest set, task 007 runs). No live reader, but RECON_V3 calls it evidence alongside Archive. | 27 | 2.62 |
| `docs/templates/0_PERMISSION.md` | KEEP | Step 0 copy to `task/0_PERMISSION.md` (gate 0.3). | 1 | 0.00 |
| `docs/templates/1_ASSIGNMENT_V3.md` | KEEP | Stage 0 copy to `task/1_assignment.md` (gate 0.1). | 1 | 0.00 |
| `docs/templates/BUDGET_V3.md` | KEEP | Stage 0 copy to `task/BUDGET.md` (gate 0.2). | 1 | 0.00 |
| `docs/templates/RUBRIC_PLAN_V3.md` | KEEP | Coverage plan for the rubric draft (RUNBOOK_V3 §5). | 1 | 0.00 |
| `docs/templates/TASK_README_V2.md` | KEEP | Step 0 copy to `task/README.md` (gates 3.5d/3.5s/3.6p grep it). V3-aware despite the name. | 1 | 0.00 |
| `docs/templates/REVIEW_STUB.md` | KEEP | How to build `evidence/review_stub` for review_verify on your own task (gates 6.1, 6.2). | 1 | 0.00 |
| `docs/templates/followups` | KEEP | Same-chat follow-ups (rule 1); make_prompts reads `deep_check_rubric.txt`; LOCAL_GATE 2b. | 6 | 0.01 |
| `docs/templates/analogue_card.task005_slack_page_depth.json` | KEEP | Listed in trap_plan_check's BANK_FILES (a citable card). | 1 | 0.00 |
| `docs/templates/review` | UNSURE | L1 review folder template (new_review start; qc_council and feedback_check). Live only if reviews continue. | 34 | 0.06 |
| `docs/templates/rubric_dryrun.md` | DELETE | Its header: V2 only; V3 uses RUBRIC_CHECKLIST. | 1 | 0.00 |
| `docs/templates/hardness_worksheet.example.json` | DELETE | v2model worksheet example; not used under V3. | 1 | 0.00 |
| `docs/templates/hardness_worksheet.example.normal.json` | DELETE | Same. | 1 | 0.00 |
| `docs/evals_v2/received_2026-10-11/pkg` | KEEP | The platform's current eval package: LOCAL_GATE (a) dry runs read its eval texts; local_gate_check and rubric_lock_check load `pkg/tools/hg_rubric_ledger.py`; rubric_lint reads `pkg/references/tools/catalog.json`; RUN.md copies it to the workspace. | 180 | 18.64 |
| `docs/evals_v2/received_2026-10-11/report_3_rubric_cdef55d0_pasted.md` | KEEP | The platform report the replica's calibration compares against (`calib_cdef55d0/CALIBRATION.md`). | 1 | 0.05 |
| `docs/evals_v2/received_2026-10-11/_zips` | UNSURE | The package as received (zips + SHA256SUMS); `pkg/` is its extraction. Keep for provenance or delete? | 3 | 14.50 |
| `docs/evals_v2/received_2026-10-11/bundle_reports_2` | DELETE | Platform reports bundle from 2026-10-11 (also at root); RUN.md lists it only as off-limits to reviewers. | 14 | 2.58 |
| `docs/evals_v2/received_2026-10-11/task_inputs` | DELETE | Task 007's inputs as the platform saved them (calibration source); not read by any tool. | 12 | 0.25 |
| `docs/evals_v2/received_2026-10-11/workspace_reports` | DELETE | Platform workspace reports of 2026-10-11; not read by any tool. | 13 | 1.72 |
| `docs/evals_v2/received_2026-10-07` | DELETE | Older eval package. rubric_lint only falls back to `received_*/Evals/tools` when the replica workspace is missing. | 79 | 5.20 |
| `docs/evals_v2/received_2026-10-09` | DELETE | Older eval package fragment; same fallback only. | 14 | 0.73 |
| `docs/evals_v2/REQUEST_eval_package_2026-10-11.md` | DELETE | The request note for the package (history). | 1 | 0.00 |
| `docs/evals_v2/local_replica/RUN.md` | KEEP | How to run the local /rubric replica (LOCAL_GATE (a) for /rubric, RUBRIC_METHOD). | 1 | 0.06 |
| `docs/evals_v2/local_replica/tools` | KEEP | make_prompts, local_score, lexical_scan, docs_to_text (RUN.md steps). | 4 | 0.01 |
| `docs/evals_v2/local_replica/prompts` | KEEP | Reviewer templates v1/v2 and the per-task `evidence_*.md` (RUN.md: copy `evidence_cdef55d0.md` as the model; the old tasks' evidence files are small leftovers). | 22 | 0.07 |
| `docs/evals_v2/local_replica/workspace` | KEEP | The current eval-package copy with task 015's inputs; rubric_lint's DEFAULT_PLATFORM (`workspace/Evals/tools`). | 202 | 20.02 |
| `docs/evals_v2/local_replica/calib_cdef55d0` | KEEP | v1 calibration run; RUN.md's model for code_checks and prompts. | 49 | 0.47 |
| `docs/evals_v2/local_replica/calib_cdef55d0_v2` | KEEP | v2 calibration run; RUBRIC_METHOD cites its CALIBRATION.md. | 77 | 0.84 |
| `docs/evals_v2/local_replica/calib_4912ad13_v2` | DELETE | An unfinished calibration (inputs, prompts, a start time only). | 17 | 0.12 |
| `docs/evals_v2/local_replica/workspace_012` | DELETE | Old workspace copy for task 012 (archived). | 254 | 20.39 |
| `docs/evals_v2/local_replica/workspace_013` | DELETE | Old workspace copy for task 013 (archived). | 210 | 19.16 |
| `docs/evals_v2/local_replica/workspace_4912ad13` | DELETE | Old workspace copy for the unfinished calibration. | 204 | 19.08 |
| `docs/evals_v2/local_replica/task012_* (8 run folders + task012_inputs_list.json)` | DELETE | Old replica outputs of archived task 012. Archived task 012 files cite these paths (they will dangle; the old branch keeps them). | 333 | 4.51 |
| `docs/evals_v2/local_replica/task013_16ea7d9d_full` | DELETE | Old replica output of archived task 013; archived task 013 files cite it. | 41 | 0.50 |
| `docs/evals_v2/local_replica/task015_* (14 run folders)` | EVIDENCE | Replica runs of task 015, still in progress; `task/qc/*` cites them. Move them into task 015's archive when it is archived, then remove here. | 611 | 11.58 |
| `docs/v3/RUNBOOK_V3.md` | KEEP | The stage list and §4 bank table; bank_cards.json anchors 0-4 and 9-14 sit on its lines; task 015's trap plan cites it by line 64 times. | 1 | 0.04 |
| `docs/v3/STAGE_GATES.json` | KEEP | Read by stage_gate.py. | 1 | 0.02 |
| `docs/v3/bank_cards.json` | KEEP | Read by trap_plan_check.py. | 1 | 0.00 |
| `docs/v3/DECISIONS_V3.md` | KEEP | OC/ND log (fix 8: stays). | 1 | 0.09 |
| `docs/v3/DIFFICULTY_PLAN.md` | KEEP | Bank file: bank_cards anchors 5-8 sit on its §5 table; a BANK_FILE. | 1 | 0.06 |
| `docs/v3/RECON_V3.md` | KEEP | Recon method, budget, per-command pre-flight lists (§5, X5). | 1 | 0.07 |
| `docs/v3/RECON_BRIEF.md` | KEEP | The one recon brief and the 1-turn sandbox verifier (gate 3.7). | 1 | 0.00 |
| `docs/v3/REACH_CHECKLIST.md` | KEEP | Gate 3.5r. | 1 | 0.01 |
| `docs/v3/PROMPT_CHECKLIST.md` | KEEP | Stage 3 prompt checklist; prompt_check cites P13. | 1 | 0.01 |
| `docs/v3/RUBRIC_CHECKLIST.md` | KEEP | Rubric checklist; rubric_lint cites its sections. | 1 | 0.02 |
| `docs/v3/RUBRIC_DEEP_RECHECK.md` | KEEP | The blind R1-R7 recheck (OC-86). | 1 | 0.00 |
| `docs/v3/RUBRIC_METHOD_2026-10-28.md` | KEEP | FULL/DELTA report lines that local_gate_check reads (OC-93). | 1 | 0.01 |
| `docs/v3/LOCAL_GATE_2026-10-27.md` | KEEP | The report lines local_gate_check reads (sha, verdict, Blind, Grader splits). Its rule text can move to AGENTS.md. | 1 | 0.01 |
| `docs/v3/LOCAL_DUMP.md` | KEEP | How to load and use the dump (localdb, handoff_table docstrings). | 1 | 0.01 |
| `docs/v3/LOCAL_DUMP_SETUP_FOR_AGENT.md` | KEEP | Dump setup steps; LOCAL_DUMP.md points to it. | 1 | 0.01 |
| `docs/v3/NOTIFY.md` | KEEP | notify.py setup. | 1 | 0.00 |
| `docs/v3/FAST_PATH.md` | MERGE | Ordering rule (cheap checks, then one parallel round); gate 3.6p's text cites it. Fold the rule into AGENTS.md's stage list, then delete. | 1 | 0.00 |
| `docs/v3/BANK_FIRST_2026-10-26.md` | MERGE | The why of OC-89; the rule is already in RUNBOOK_V3 §4 B1-B8. Fold any missing line into AGENTS.md, then delete. | 1 | 0.00 |
| `docs/v3/PIPELINE_UPDATE_PLAN_2026-10-30.md` | MERGE | Plan whose rules (retrieval cut, phrase bridges) are already in RUNBOOK_V3 §4 B2. Fold any missing line, then delete. | 1 | 0.01 |
| `docs/v3/BOTTLENECKS.md` | MERGE | Where generation got stuck; RECON_V3 and PM_CHIEF cite it. Fold the live checks into AGENTS.md, then delete. | 1 | 0.02 |
| `docs/v3/council/DESIGN_GATE.md` | KEEP | Gate 3.5d brief. | 1 | 0.01 |
| `docs/v3/council/STYLE_LEAK.md` | KEEP | Gate 3.5s brief. | 1 | 0.00 |
| `docs/v3/council/PM_CHIEF.md` | KEEP | Design pre-mortem chief (gate 3.6p). | 1 | 0.00 |
| `docs/v3/council/PM1_fair_readings.md` | KEEP | Pre-mortem pass 1. | 1 | 0.00 |
| `docs/v3/council/PM2_second_sources.md` | KEEP | Pre-mortem pass 2. | 1 | 0.00 |
| `docs/v3/council/PM3_trap_bite.md` | KEEP | Pre-mortem pass 3; trap_plan_check cites it. | 1 | 0.01 |
| `docs/v3/council/PM4_seed_realism.md` | KEEP | Pre-mortem pass 4. | 1 | 0.00 |
| `docs/v3/council/design_gate_backtest` | DELETE | Back-test rounds of the design gate (history). | 11 | 0.13 |
| `docs/v3/recon/EARLY_SANDBOX_BRIEF.md` | KEEP | Gate 3.6e. | 1 | 0.00 |
| `docs/v3/recon/INVENTORY_QUESTION.md` | KEEP | The design-time citation and blind-spot inventory (RECON_V3 §0a, RUBRIC_CHECKLIST). | 1 | 0.00 |
| `docs/v3/recon/eval_refs` | KEEP | Hashes and verbatim quotes of the eval's injection lint and schema that seed_replay mirrors; RECON_BRIEF and DESIGN_GATE cite HASHES.md. | 8 | 0.06 |
| `docs/v3/recon/early_sandbox_backtest_013.md` | DELETE | Back-test of the early sandbox turn (history). | 1 | 0.00 |
| `docs/v3/_work (all but the two files below)` | DELETE | 2026-10-21 measurement scratch behind V3. Cited as sources by RECON_V3, PROMPT_CHECKLIST, RUBRIC_CHECKLIST, PM_CHIEF and code comments (prompt_check, rubric_lint); no tool reads it. | 28 | 0.39 |
| `docs/v3/_work/C_mechanisms.md` | UNSURE | Mechanism evidence from 166 Opus 5.5 sessions; RECON_V3 'Step L: the local corpus' sends the agent to its §3.0. Bank content (fold into the bank doc) or history? | 1 | 0.05 |
| `docs/v3/_work/recon/L_portal_costs.md` | UNSURE | Portal cost records behind the $350 budget; RECON_V3 Step L and §4 cite it. Fold the numbers into RECON_V3, or keep? | 1 | 0.03 |
| `docs/v3/pipeline_redesign_2026-11-02` | MERGE | V4 council; FINAL_CONSENSUS_PLAN.md is AGENTS.md's V4 source. Fold what is still live into AGENTS.md, then delete. | 21 | 0.58 |
| `docs/v3/simplify_2026-11-02` | DELETE | Simplification proposal, reviews and a task 014 snapshot (history). No live reference. | 62 | 1.00 |

## §3 Dangling references to fix

These are the KEEP files that cite a DELETE or MERGE path, found by grepping every kept text file. They are grouped by
how much they matter. Line numbers are from the state at the time of writing.

### 3a. Breaks at run time: fix before or with the deletion

1. **`tools/review_verify.py` L53–54** (`PARSE`, `MATRIX` → `pipeline_v2/tools/verifier_parse.py`, `gate_matrix.py`).
   After `pipeline_v2/` goes, `baseline_gate.py --verifier` (gate 6.2), `review_verify.py` and the self-tests of
   `review_verify`, `qc_council` and `new_review` fail: this was confirmed in the copy. Moving the three files
   (verifier_parse, gate_matrix, targets) into `tools/` and pointing the two constants at `REPO / "tools" / ...`
   was tested in the copy, and all four self-tests pass again. Also fix the printed text at L699 ("pipeline_v2's
   limits").
2. **`pipeline_v2/tools/targets.py` L22** `DEFAULT_FILE` = `<tools parent>/docs/CALIBRATION.md`. After the move it
   resolves to `docs/CALIBRATION.md`, which does not exist. gate_matrix then prints "CALIBRATION #targets panel.*
   unreadable" in its detail block; it does not stop. Either carry the `#targets` block over, or drop `in_band`
   from gate_matrix's baseline output.
3. **`tools/trap_plan_check.py` L43–44** `BANK_FILES` names `docs/RUNBOOK.md`, `docs/DIFFICULTY_V2.md` and
   `docs/FAILURE_ENGINEERING.md`. Once they are deleted, a TRAP PLAN that cites them fails with "not found" (BANK
   and PRICE errors). This was measured in the copy on task 012's archived design: 1 error became 3. Task 015's plan
   cites only RUNBOOK_V3 and still passes. Point BANK_FILES at the merged bank doc. If any `docs/retro/*` file is
   deleted (the §5 question), the `docs/retro/` prefix stays valid.
4. **`tools/qc_spec_build.py`**: L49 `V1_ARCHIVE`, L56–57 `OUT_DIRS`/`DELTAS` v1 entries, L394–396, L828–836 (the
   V1 block) and the generated text at L472 and L694 ("Row changes: docs/qc/V1_TO_V2.md"); its docstring L12 and
   L21–22. Without `docs/qc/v1/` it only warns, but it still writes V1 outputs and citations. Drop the V1 branch.
   Its self-test passed after the deletion.
5. **`tools/rubric_lint.py` L965** (the fallback glob `docs/evals_v2/received_*/Evals/tools`). With
   `received_2026-10-07` and `-09` gone, the fallback finds nothing, because the kept package's tools are at
   `received_2026-10-11/pkg/tools`. The default (`local_replica/workspace/Evals/tools`) still works, so this only
   matters if the workspace is reset. Add `received_*/pkg/tools` to the fallback.

### 3b. Text that sends an agent or user to a deleted doc

These don't crash, but an agent following them hits a missing file.

- **`tools/qc_council.py`**: the readings briefs for gate 3.8 tell each subagent to open `docs/AUTHORING_V2.md`
  §3.5, at L486, L521, L526 ("the rules you apply"), L614 (§3.1 ranking rules), L633 and L1667. Repoint them at
  wherever §3.1 and §3.5 are merged. Docstring and comment citations: L18 `docs/audit/...`, L23 the owen review
  retro, L29 `docs/RUNBOOK.md`, L90 `docs/PLAYBOOK.md`, L454.
- **`tools/rubric_lint.py`**:
  - L380 `MANUAL` is printed to the user and says "docs/RUNBOOK.md section 5 is the checklist"; point it at RUBRIC_CHECKLIST;
  - L1792 `--house-style` help and L742 name AUTHORING_V2 §5.5;
  - L35 and L1307 are docstrings and comments citing RUNBOOK.md §5;
  - L44 and L169 cite `docs/evals_v2/received_2026-10-07/Evals/3_Rubrics_Eval.md`;
  - L170 cites `docs/rubrics/writer/rounds/round4`;
  - L487 cites `docs/v3/_work/E_rubric_mistakes.md`.
- **`docs/v3/STAGE_GATES.json`**: check 3.6p's `what` text cites `docs/v3/FAST_PATH.md`. It is display only, but it
  is shown to the agent as the next action.
- **`.claude/skills/v2-task/SKILL.md`**: L3, L12 and L38 cite `docs/RUNBOOK.md`; L31 `docs/v3/FAST_PATH.md`; L57
  `SANDBOX_PROMPTS.md`; L65 `docs/DIFFICULTY_V2.md`; L66 `docs/FAILURE_ENGINEERING.md`. Rewrite the skill alongside
  AGENTS.md.
- **`AGENTS.md`**: it cites nearly every DELETE and MERGE path. It is rewritten from scratch, so no line edits are
  needed.
- **`tools/split_bundle.py`**: L3 and L5 use `ALL_Data.zip` as the example; L15 cites `SANDBOX_PROMPTS.md`
  "DELIVERY — BUNDLES" as the format's source. Restate the format in the docstring.

### 3c. Kept docs that cite deleted docs (edit, or accept as history)

- **`docs/v3/RUNBOOK_V3.md`**:
  - §2 stage 0 (L52, "PLAYBOOK 6.0");
  - L55 `FAST_PATH.md`;
  - §4 B1 (L147 BANK_FIRST, L150 `RUNBOOK.md` §4, L151 `DIFFICULTY_V2.md`, L154 `FAILURE_ENGINEERING.md`);
  - L160 PIPELINE_UPDATE_PLAN;
  - L168 "PLAYBOOK 8.1";
  - the whole §8 table (L360–369: PLAYBOOK 6.0 and 8.1–8.4, AUTHORING_V2 §1, RUNBOOK rules 4–5 and §3–§4, RUBRICS.md, REVIEW.md).

  These are exactly the MERGE targets. Edit RUNBOOK_V3 only after task 015 is submitted: its `3_design.md` cites
  RUNBOOK_V3 by line 64 times, and bank_cards.json anchors on RUNBOOK_V3 text, so keep the §4 table text unchanged.
- **`docs/v3/RECON_V3.md`**:
  - L72, L177–178 and L352 cite `docs/v3/_work/...`;
  - L75 cites BOTTLENECKS;
  - L321 and L572 cite SANDBOX_PROMPTS;
  - L602–618 is a to-do list of teambot clean-ups that names `rubric-builder`, `rubric_dryrun.md`, `QC_AND_TEAMBOT.md`, `teambot/`, `writer/`, RUNBOOK.md and PLAYBOOK.md. It can be dropped once those are deleted.
- **`docs/v3/RUBRIC_CHECKLIST.md`**: L37 RUBRICS.md, L81 PIPELINE_UPDATE_PLAN, L7 and L158 `_work`.
- **`docs/v3/PROMPT_CHECKLIST.md`**: L69 AUTHORING_V2; L4, L7 and L35 `_work`.
- **`docs/v3/DIFFICULTY_PLAN.md`**: L685 SANDBOX_PROMPTS, L175 `docs/audit`, L670 teambot, L29–34 and L154 `_work`.
- **`docs/v3/council/PM_CHIEF.md`** (L3 FAST_PATH, L15 BOTTLENECKS and `_work/recon/`), **`STYLE_LEAK.md`** (L7
  FAST_PATH), **`docs/v3/LOCAL_DUMP_SETUP_FOR_AGENT.md`** (L114 FAST_PATH), **`docs/v3/REACH_CHECKLIST.md`** (L6
  `docs/retro/2026-10-31_pipeline_update/reach_council/`).
- **`docs/query_library/README.md`**: L4 FAILURE_ENGINEERING, L261 `_work`. **`docs/query_library/pools/README.md`**:
  L4 the pipeline_update retro.
- **`docs/templates/0_PERMISSION.md`** (L4) and every **`docs/permissions/*.md`** record (L3) cite AUTHORING_V2 §1.
  Repoint the template. The records are dated rulings: leave them, or add one line naming the new home.
- **`docs/templates/TASK_README_V2.md`** L5 cites `docs/RUNBOOK.md` ("a V2 task follows docs/RUNBOOK.md").
- **`docs/instructions/README.md`**: says `v2/` is the current source and explains the V1 PDFs. Rewrite it in two lines.
- **`docs/qc/DELTAS.md`**: L12–15, L275, L293 and L334 cite PLAYBOOK, the pre-V2 playbook, V1_TO_V2, received_2026-10-02
  and `docs/qc/v1`. It is generated by qc_spec_build, so fix the generator (3a item 4) and regenerate.
- **`docs/PLATFORM_FACTS.md`**: many citations to `docs/history/`, `docs/DECISIONS.md`, DIFFICULTY_V2, PLAYBOOK,
  `docs/evals/`, V1_TO_V2, received_2026-10-02, `docs/retro/2026-10-06_raw/`, `pipeline_v2/cutover`, `tools.zip`.
  These are provenance notes. Accept them as history, or strip them.
- **`docs/retro/2026-10-01_task005_retro.md`** L110 (v2model) and **`tools/fixtures/review_smoke/README.md`** L43
  (V1_TO_V2): one-line mentions.
- **`docs/v3/DECISIONS_V3.md`** and **`docs/V2_MIGRATION.md`**: many citations. They are the record of why, so leave
  them; the old branch resolves them.

### 3d. Comment-only citations (cosmetic)

`tools/prompt_check.py` L94 (`_work/F_prompt_lessons.md`), `tools/trap_replay.py` L15 and
`tools/seed_replay/README.md` L6 (the owen review retro), `tools/review_verify.py` L37 (V1_TO_V2.md) and L32
(`docs/qc/v1`).

### 3e. Archive and task citations that will dangle (accepted)

Archived tasks 011–013 cite `docs/DIFFICULTY_V2.md` and the retros by line, and tasks 012–013 cite the
`local_replica/task012_*` and `task013_*` run folders. `Archive/` is not edited (AGENTS.md rule), and the old
branch keeps the targets. Task 015's `task/qc/*` files cite the `task015_*` runs, which are why those runs are
EVIDENCE rather than DELETE.

## §4 Self-test results

The "Now" column is the repo as it is. The "After" column is the copy with every DELETE and MERGE path removed (no
fixes applied). "Fixed" means the copy after the 3a item 1 move. All runs were offline, in `/tmp`; the localdb test
used its own temp cluster on the local PostgreSQL 16.

| Test | Now | After | Note |
|---|---|---|---|
| `archive_task.py --self-test` | PASS | PASS | |
| `artifact_check.py --self-test` | PASS | PASS | |
| `ask_overlap_check.py --self-test` | PASS | PASS | |
| `baseline_gate.py --self-test` | PASS | PASS | The self-test feeds parsed cells; the real gate 6.2 path breaks until 3a item 1 is done. |
| `beacon_check.py --self-test` | PASS | PASS | |
| `builder_check.py --self-test` | PASS | PASS | |
| `cap_check.py --self-test` | PASS | PASS | |
| `count_calls.py --self-test` | PASS | PASS | |
| `feedback_check.py --self-test` | PASS | PASS | UNSURE tool |
| `handoff_table.py --self-test` | PASS | PASS | |
| `local_gate_check.py --self-test` | PASS | PASS | |
| `localdb.py --self-test` | PASS | PASS | Temp `HG_LOCALDB_HOME`, port +1 |
| `new_review.py --self-test` | PASS | **FAIL** → PASS (fixed) | Calls review_verify, which needs verifier_parse |
| `notify.py --self-test` | PASS | PASS | Offline (25 checks) |
| `pool_check.py --self-test` | PASS | PASS | |
| `prompt_check.py --self-test` | PASS | PASS | 50 cases |
| `qc_council.py --self-test` | PASS | **FAIL** → PASS (fixed) | The fails matrix runs verifier_parse |
| `qc_spec_build.py --self-test` | PASS | PASS | Fake refused fetch. `--check` itself needs the network and was not run. |
| `ql_check.py --self-test` | PASS | PASS | |
| `review_verify.py --self-test` | PASS | **FAIL** → PASS (fixed) | `pipeline_v2/tools/verifier_parse.py` missing |
| `rubric_lint.py --self-test` | PASS | PASS | 161 cases; loads the workspace's platform checks |
| `rubric_lock_check.py --self-test` | PASS | PASS | Byte parity with `pkg/tools/hg_rubric_ledger.py` |
| `split_bundle.py --self-test` | PASS | PASS | Its "ERROR data/x.csv" line is an expected test case |
| `stage_gate.py --self-test` | PASS | PASS | |
| `strategy_freq.py --self-test` | PASS | PASS | |
| `supply_check.py --self-test` | PASS | PASS | |
| `trap_cells.py --self-test` | PASS | PASS | |
| `trap_plan_check.py --self-test` | PASS | PASS | Real plans: task 015 still PASS (17 warnings); archived task 012 goes from 1 to 3 errors (3a item 3) |
| `trap_replay.py --self-test` | PASS | PASS | |
| `versions.py --self-test` | PASS | PASS | New file from another session |
| `v2model.py --self-test` | PASS | (deleted) | DELETE |
| `node seed_replay.js --self-test` | PASS | PASS | |
| `tools/tests/test_ask_overlap.py` | PASS | PASS | |
| `tools/tests/test_beacon_check.py` | PASS | PASS | |
| `tools/tests/test_trap_plan_cross.py` | PASS | PASS | |
| `node tools/tests/test_pool_templates.mjs` | PASS | PASS | |
| `python3 -m unittest tests.test_hgq` | OK (11) | OK (11) | |
| `pipeline_v2/tests` test_verifier + test_calibration | OK (59) | (moved) | Run in place before the move |
| `local_replica/tools/*.py` | no self-test | — | |

Live checks on task 015's real files, before and after the simulated deletion: `rubric_lint.py` printed the same
set of lines (its WARN order varies between runs), `prompt_check.py` gave identical output, and
`trap_plan_check.py` gave the same PASS.

## §5 Open questions (UNSURE: 19 rows)

1. **Are L1 reviews of other authors' tasks still part of the work?** This affects six rows: the `v2-review` skill,
   `tools/new_review.py`, `tools/feedback_check.py`, `docs/REVIEW.md`, `docs/REVIEW_COUNCIL.md` and
   `docs/templates/review/`. The last review is from about 2026-10-19 (L1_006); RUNBOOK_V3 §8 still lists the
   review path. If reviews are retired, delete all six. `qc_council.py` stays either way, for the readings gate:
   only its review subcommands go unused, and its self-test uses `tools/fixtures/review_smoke`, not the template.
2. **How wide is the difficulty bank?** RUNBOOK_V3 B1 opens `docs/retro/*` and names 005, 006 and 009 "above all".
   Should the retros of tasks 002–004 (pre-V2) and 012 stay as bank files, or have their learnings folded into
   AGENTS.md (5 rows with `docs/v3/_work/C_mechanisms.md`, which RECON_V3 "Step L" sends the agent to)?
3. **`docs/v3/_work/recon/L_portal_costs.md`**: the cost records behind the $350 budget. Should the numbers be folded
   into RECON_V3 §4, or should the file stay?
4. **QC's "common errors" documents** (`docs/qc/received_2026-10-04`, `received_2026-10-07`): are they still current
   platform guidance? If yes, keep them. If they were folded into QC_LESSONS, delete them.
5. **`docs/rubrics/data/`**: the measured corpus of rubric-judge findings. RECON_V3 calls it evidence next to
   `Archive/`. Keep it, move it under `Archive/`, or delete it?
6. **`refernce_tasks/`**: three platform reference tasks with their QC feedback. Are they exemplars to keep (perhaps
   under `Archive/`), or delete them?
7. **`universes/ACTIVE_UNIVERSE`**: no tool reads it. Should a tool read it (for example localdb or handoff_table
   for the default date), or should it be deleted?
8. **`docs/evals_v2/received_2026-10-11/_zips/`**: the eval package as received, 14.5 MB; `pkg/` is its extraction.
   Keep it for provenance, or delete it?
9. **`docs/difficulty_council_2026-11-07/`**: in progress today (a new file landed during this survey). Keep it until
   fix 10 is built, then fold the chosen levers into the bank?

Decisions the table assumes, which the user may want to confirm (not counted as UNSURE):

- The V2 bank sections (RUNBOOK §4, DIFFICULTY_V2 §3.1 and §12.3, FAILURE_ENGINEERING §4 and §8) are merged into one
  kept bank doc, and `trap_plan_check.py` BANK_FILES is updated to match. The alternative is to keep the three V2
  files whole as bank files.
- RUNBOOK_V3 and the V3 checklists keep their file names and line positions until task 015 is submitted, because of
  the doc:line citations and bank_cards anchors.
- The old replica outputs for tasks 012 and 013 are deleted even though their archives cite them; the old branch
  keeps them.
- The `task015_*` replica runs move into task 015's archive at archive time.
