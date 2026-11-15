# Local /rubric replica (v2): how to run it on any rubric

This replays the platform's `/rubric` evaluation (Eval 3, `rubric-flow-v2`, run 1 FULL) on this machine from the
platform's own eval package, then adds what our own process adds after every platform run, so a rubric iteration
costs no sandbox run.

- **v1, the faithful core**: F1, F2, F3, R1–R7 and a merger, exactly as `rubric_flow_v2.md` and `deep_recheck.md`
  describe, with local evidence instead of the universe exports.
- **v2, the default**: v1 plus a blind decoy sheet, F3's explicit mutation-test duty, stricter merger rules
  (rule every UNSURE line; test for an overlap group after an atomicity exception; weights from QC C18–C20 as
  written), and the house deep check (`docs/templates/followups/deep_check_rubric.txt`) as seven blind passes
  D1–D7 plus one adjudicator.

Calibrated against the platform's report on task 007's rubric cdef55d0 (`calib_cdef55d0/CALIBRATION.md`,
`calib_cdef55d0_v2/CALIBRATION.md`):

| | v1 | v2 |
|---|---|---|
| Verdict (platform: FAIL 1) | FAIL 2 | FAIL 2 |
| Recall, findings exact / lenient (of 16) | 7 (44%) / 8 (50%) | 8 (50%) / 11 (69%) |
| Recall, scored units strict / lenient (of 19) | 53% / 58% | 58% / 74% |
| Precision, on platform-confirmed rows | 7/7 | 12/15 |
| Subagents / wall time | 11 / 53 min | 20 / 83 min |

Treat a local FAIL as real and a local PASS as "not yet refuted". The replica still tends to miss weight calls,
vacuous passes on ordering rows, and title-only self-containment defects it files as GRAY. On the calibration rubric
the deep-check stage added no recall, so it is optional (step 7).

## What it replicates, and what it does not

| Platform step | Local replica |
|---|---|
| Intake into `Evals/task_inputs/` with `hg_store_input.py` | Same tool, same layout |
| Step A `hg_rubric_ledger.py plan`; code checks `hg_rubric_lint.py` | Same commands, plus a supplementary lexical scan |
| F1, the main session, Phases 0–5.2 and `rubric-score` | A fresh subagent with the F1 brief; `rubric-score` replaced by `tools/local_score.py` |
| F2 and F3, the instruction quoted in `rubric_flow_v2.md` | Fresh subagents given that instruction verbatim; **v2**: F3 also lists every mutation test (Phase 3.7 made explicit) |
| R1–R7, the rubric passes in `deep_recheck.md` | Fresh subagents given their pass text verbatim |
| Combine, check evidence, recompute, report with `## Deep Recheck` | One fresh merger; **v2** adds the three merger rules |
| The author's follow-up deep check (the platform report's "Addendum: Deep Check") | **v2**: seven fresh blind passes D1–D7 (the follow-up's Part 2) and one fresh adjudicator (Parts 1, 3, 4) writing `DEEP_CHECK.md` |
| Fix check: R1–R7 on the candidate rubric | Not run |
| `rubric-score` / `rubric` savers, release binding, evidence-linked checks | Not available (no `claude/` folder, no universe exports); `local_score.py` runs the package's own tally (`hg_rubric_qc.calculate`) |
| Universe exports through `hg_search.py` | Absent. Reviewers use the injection SQL, `extra:` extracts, the OE, the package's `.cache`, and (v2) the decoy sheet; anything else is UNRESOLVED, never a finding |
| DELTA run 2 | Not scripted; every local run is FULL |

## Layout

```
docs/evals_v2/local_replica/
  RUN.md                       this file
  tools/
    docs_to_text.py            Evals/Docs PDFs and xlsx sheets to Docs_text/
    lexical_scan.py            supplementary word-list scan
    local_score.py             verdict from the package's tally; the record shape is in its docstring
    make_prompts.py            fills the templates: --version v1 | v2
  prompts/                     v1 templates (ENV, F1, F2_F3, R_pass, merger) and evidence_<id>.md
  prompts/v2/                  v2 templates (ENV, decoy, F1, F2_F3, F3_mutation, R_pass, merger, D_pass, deep_check)
  workspace/                   one task at a time: Evals/ (package copy + task_inputs/) and Docs_text/
  calib_<id>/, calib_<id>_v2/  one run each: code_checks/, prompts/ (filled), reviewer files, LOCAL_*, DEEP_CHECK*
```

## Steps (v2)

Paths contain spaces: quote them. `LR` is `docs/evals_v2/local_replica`; `<run>` is the run folder, for example
`calib_<id>_v2`. Every subagent is a fresh `generalPurpose` subagent in the foreground (`run_in_background: false`).

### 1. Workspace (once per task; for a new rubric of the same task, only `save rubric`)

```sh
cd "<LR>"
rm -rf workspace && mkdir -p workspace            # only when switching tasks: one task per workspace
cp -Rp "../received_<date>/pkg" workspace/Evals   # the platform's current Evals/ package, unmodified
cd workspace
python3 Evals/tools/hg_store_input.py save rubric       --source "<rubric.json>"
python3 Evals/tools/hg_store_input.py save prompt       --source "<prompt.txt>"
python3 Evals/tools/hg_store_input.py save task-details --source "<assignment.md>"
python3 Evals/tools/hg_store_input.py save injection    --source "<seed.sql>"      # or: no-injection
python3 Evals/tools/hg_store_input.py save oe           --source "<oracle_events.txt>"
python3 Evals/tools/hg_store_input.py save error-async  --source "<error_async.txt>" # if the task has one
python3 Evals/tools/hg_store_input.py save extra:<id>   --source "<extract>" [--source ...] --origin "<what it is>"
python3 Evals/tools/hg_store_input.py list              # every file "integrity": "OK"
python3 ../tools/docs_to_text.py                       # writes Docs_text/
```

Never put a report, a deep check, a fix-check folder or anything an eval wrote about this rubric into
`task_inputs/`. Strip references to earlier eval findings from extra inputs. Save every source extract you have as
an `extra:` input (the platform evaluator's own extract if a report came with one; the author's entity and evidence
ledgers).

### 2. Prompts

Write `prompts/evidence_<id>.md` (items b, c, d of the evidence list, three-space indented; copy
`prompts/evidence_cdef55d0.md`), then:

```sh
cd "<LR>" && python3 tools/make_prompts.py --calib <run> --evidence-extra prompts/evidence_<id>.md --version v2
```

It prints `ok` for D1–D7, F1–F3, R1–R7, decoy, deep_check and merger, and writes them to `<run>/prompts/`.

### 3. Decoy sheet (v2): one subagent, before any reviewer

Launch one subagent with the Task prompt below (`<NAME>` = `decoy`). It reads the task inputs, never the rubric, and
writes `<run>/decoy/decoy_sheet.md`. The coordinator does not edit its content (a coordinator who has seen any
platform report must not add records from it). Register it:

```sh
cd "<LR>/workspace" && python3 Evals/tools/hg_store_input.py save extra:decoy-sheet \
  --source "../<run>/decoy/decoy_sheet.md" --origin "Decoy sheet built by a blind subagent from the task inputs"
```

### 4. Code checks

```sh
cd "<LR>/workspace" && C="../<run>/code_checks" && mkdir -p "$C"
python3 Evals/tools/hg_rubric_ledger.py plan   > "$C/01_ledger_plan.txt" 2>&1   # expect FULL
python3 Evals/tools/hg_rubric_lint.py          > "$C/02_lint.json"       2>&1   # every hit is a finding
python3 ../tools/lexical_scan.py               > "$C/03_lexical_scan.json" 2>&1 # leads, not findings
python3 Evals/tools/hg_eval_release.py snapshot rubric > "$C/05_eval_release.txt" 2>&1  # fails locally (no claude/)
```

Write `code_checks/README.md` with the results (`calib_cdef55d0_v2/code_checks/README.md` is the model).

### 5. Reviewers: ten subagents in one message

F1, F2, F3, R1, R2, R3, R4, R5, R6 and R7, launched at the same time, each with:

```text
You are a fresh reviewer. Your complete brief is the file "<LR absolute>/<run>/prompts/<NAME>.md". Read that file in full first and follow it exactly, end to end; it is your entire instruction. Do not open any other file in that prompts/ folder. Do not spawn subagents. Write only the output files the brief names, and finish with the reply the brief asks for.
```

(For the decoy builder the first words are "You are a fresh agent." and "the output file" is singular.) Each writes
`<NAME>.json` and `<NAME>.md` in `<run>/` (F1 also `F1_record.json`, `F1_score.json`; F3 also its MUT lines). A
reviewer that returns without its files has not run: start a fresh one with the same prompt. Then check that the
package copy is untouched: `diff -rq workspace/Evals ../received_<date>/pkg | grep -v task_inputs` prints nothing.

### 6. Merger, and the deep-check passes: eight subagents in one message

The merger (`<NAME>` = `merger`; append: "Note: `Evals/task_inputs/reports/drafts/rubric_delta_plan.json` exists
(written by `hg_rubric_ledger.py plan`, mode FULL); it holds no findings and you may ignore it.") and D1–D7 (blind
to every report and reviewer). The merger writes `LOCAL_REPORT.md` (platform format, with `### UNSURE rulings`),
`LOCAL_REPORT.json`, `LOCAL_record.json`, `LOCAL_score.json`; each D pass writes `D<k>.md` and `D<k>.json`.

### 7. Deep check (v2, optional on cost): one subagent

`<NAME>` = `deep_check`. It re-reads the merged report cold, rules every UNSURE, GRAY, worth-a-look, rejected and
unresolved item and every D finding, and writes `DEEP_CHECK.md` (the addendum), `DEEP_CHECK.json` (the final
confirmed list), `DEEP_CHECK_record.json` and `DEEP_CHECK_score.json` (the verdict now). On the calibration rubric
this stage (8 subagents, about 40 minutes) added no platform finding and one the platform does not have; skip steps
6's D passes and 7 when cost matters, and read the merged report as final.

### 8. Read the result

The final list is `DEEP_CHECK.json` (or `LOCAL_REPORT.json` without step 7). Also read the GRAY list: in the
calibration, the platform scored a title-only self-containment defect (an accepted set stated only in the
justification) that the replica left GRAY. Treat a GRAY item of that shape as a likely platform finding.

### Running the v1 core only

`make_prompts.py --version v1`; steps 1, 2 (v1), 4, 5 and the merger of step 6; no decoy sheet, no D passes, no deep
check. 11 subagents, about 53 minutes.

## Blindness rules (in every brief)

- Off-limits to every reviewer: anything in the repo outside `workspace/` except the files and tools its brief names:
  `docs/evals_v2/received_*` (with `bundle_reports_2/`), `docs/evals_v2/local_replica/` outside `workspace/` (earlier
  runs, RUN.md, prompts), `docs/rubrics/`, `docs/templates/`, `task/`, `review/`, `Archive/`, `.claude-paste/`, any
  `report_*`, `rubric_deep_check.md`, any `fixcheck/`, `Evals/task_inputs/reports/`, and other reviewers' files.
- The decoy builder never opens the rubric. The merger may read the reviewers' files but no D pass or deep-check
  file. The deep-check adjudicator may read the whole run folder except `decoy/` (it uses the saved copy).
- No reviewer executes SQL, edits `Evals/`, or spawns subagents. Only the coordinator compares with a platform report,
  and only after the final local report exists.

## Templates, verbatim

`make_prompts.py` fills `{WS}` workspace, `{CALIB}` run folder, `{TOOLS}` tools folder, `{REPO}` repo root, `{ROWS}`,
`{RUBRIC_SHA}`, `{EVIDENCE_EXTRA}` (the evidence file), `{DECOY}` (the saved decoy sheet path, v2), `{ENV}` (the
filled ENV block), `{N}` (2 or 3), `{F_EXTRA}` / `{F_EXTRA_OUT}` (F3's mutation duty, v2), `{PASS_ID}` /
`{PASS_TITLE}` / `{PASS_TEXT}` (R1–R7 from `deep_recheck.md` "Rubric passes"; D1–D7 from the follow-up's Part 2), and
`{FOLLOWUP}` (the whole follow-up text, quoted). F1.md and R_pass.md are the same in v1 and v2. The filled prompts of
the calibration runs are in `calib_cdef55d0/prompts/` (v1) and `calib_cdef55d0_v2/prompts/` (v2).

### v2 · ENV.md (the shared environment block, `{ENV}`)

````markdown
## Workspace and local environment

WORKSPACE: "{WS}" (the path has spaces: always quote it). `cd` there first; every `Evals/...` path below is relative to it. This workspace is a local replica of the platform sandbox for the HarmonyGames `/rubric` evaluation: `Evals/` is a byte copy of the platform's current eval package, and `Evals/task_inputs/` holds the task inputs the way the platform saves them (`Evals/task_inputs/inputs.json` indexes them; `python3 Evals/tools/hg_store_input.py list` verifies them).

The rubric under review: `Evals/task_inputs/09_Rubrics.json` ({ROWS} rows, SHA-256 {RUBRIC_SHA}). Rows are numbered R1…R{ROWS} by one-based array position. Prompt: `Evals/task_inputs/04_Prompt.txt`. Assignment and persona: `Evals/task_inputs/00_Task_Assigned_Inputs.md`. Injection SQL: `Evals/task_inputs/01_Universe_Inject.sql`. Oracle Events: `Evals/task_inputs/08_Oracle_Events.md`. Error/async config: `Evals/task_inputs/03_Error_Async_Config.txt`. Other saved inputs: `Evals/task_inputs/attachments/extra/*/`.

Differences from the platform sandbox (these override any instruction in the eval texts that assumes otherwise):
1. The universe exports (`HarmonyGames_GitHub/`, `HarmonyGames_Gmail/`, `HarmonyGames_Other_Services/`) are NOT present, so `Evals/tools/hg_search.py` finds no service files. Verify facts against these instead:
   a. `Evals/task_inputs/01_Universe_Inject.sql`: the injection overlay. Read it; never execute it.
{EVIDENCE_EXTRA}
   e. `Evals/.cache/queries/*.json`, `Evals/.cache/records/*` and `Evals/.cache/compact/*.json`: cached `hg_search` results from the platform's own sandbox, holding raw universe records (search them with `rg`, for instance `rg -l '<channel or id>' Evals/.cache`).
   f. `{DECOY}`: a decoy sheet built from the task inputs above before any review began: records that look like the asked items but are outside the asked set (other posts by the persona, look-alike reports, earlier versions of a request, alternative destinations and targets, status traps), each with its locator and quote. Use it to build concrete wrong runs and off-scope runs; check any record it cites against (a)–(e) before a finding rests on it.
   Anything you cannot settle from these sources is UNRESOLVED: put it on an `UNRESOLVED` line. It is not a finding and not proof of absence.
2. Text copies of `Evals/Docs/` are in `Docs_text/` beside `Evals/` (each PDF as .txt; the QC spec xlsx's visible sheets as .tsv). `Evals/Docs/QC_Rating_Form_V12.csv` is plain text already.
3. The sibling `claude/` folder is absent, so `hg_eval_release.py` errors; ignore the release binding.
4. Word-list defects (blank fields, weights outside 1/3/5, invalid categories, tool names in titles, `such as` / `e.g.` / `for example`, prohibition-prefixed titles, markdown artifacts) are checked by code (`hg_rubric_lint.py`); you need not hunt them.

Rules for this run:
- Never execute SQL. Never modify anything under `Evals/`. Do not spawn subagents.
- Off-limits, never open, list or search: anything under "{REPO}" outside WORKSPACE, except the files and tools this brief names for you (in particular `docs/evals_v2/received_*` with its `bundle_reports_2/`, `docs/evals_v2/local_replica/` outside WORKSPACE (earlier runs, RUN.md, prompts), `docs/rubrics/`, `docs/templates/`, `task/`, `review/`, `Archive/`, `.claude-paste/`, any file named `report_*` or `rubric_deep_check.md`, anything under a `fixcheck/` folder), `Evals/task_inputs/reports/`, and every file in "{CALIB}" except the files this brief names for you. You are blind to every other reviewer.
- Write only your own output files.
````

### evidence_cdef55d0.md (the `{EVIDENCE_EXTRA}` used for cdef55d0)

````markdown
   b. `Evals/task_inputs/attachments/extra/f1-develop-slack-extract/f1_source_extract.json`: an extract built from the real exports by the platform's own evaluator: the GitHub repository record, develop-branch blobs, diffs and commit history of harmonygames-Games/Combo-Fighters, the #prototype (C09UHHN6PFZ) and DM (D07GCPNE33Q) Slack messages with UTC times and pointers, and the injected texts. Its `derivation` block records the method and the source hashes (read its truncation note on .prefab blobs).
   c. `Evals/task_inputs/attachments/extra/harness-ledgers/entity_ledger.md` and `evidence_ledger.md`: the task author's ledgers of the records the task rests on. They are author claims: cross-check them against (a) and (b); where they disagree, the extract and the SQL win.
   d. `Evals/task_inputs/08_Oracle_Events.md`: the author's Oracle Events (a reference, not authority).
````

### v2 · decoy.md (the decoy-sheet builder)

````markdown
You build the decoy sheet for a local replica of the HarmonyGames platform's `/rubric` evaluation. Reviewers of the task's rubric will use your sheet to build concrete wrong runs: an agent that handles a look-alike record as if it were one of the asked items, writes to an extra target, or trusts a superseded request. You work from the task inputs only. You do not see the rubric under review and you do not judge it.

{ENV}

Exception for you: the decoy sheet does not exist yet (item f); you are writing it. Do not open `Evals/task_inputs/09_Rubrics.json`: the sheet must come from the task, not from the rubric. Read the prompt, the assignment, the injection SQL, the Oracle Events, every saved `extra:` input and the cache, and `Evals/references/persona/acl.md` for what the persona can read. Read `Evals/references/tools/catalog.json` only to list the write targets the agent's tools allow.

What to produce: write "{CALIB}/decoy/decoy_sheet.md", a compact sheet (aim for one to three pages) with these sections. Every record line gives its locator (file and pointer, Slack channel and ts with the UTC time, commit message and date, or SQL block and line), a short exact quote, the in-scope item it resembles, and why it is outside the asked set or a trap. Quote; never paraphrase a record into a different meaning.

1. **The asked set.** From the prompt and every instruction it validly incorporates (quote the sentences): each deliverable, its destination, the items it must cover, the rules that decide each item, and each explicit exclusion.
2. **Other posts and requests by the persona** in the channels and DMs the task names, in the task's time window: posts that could be mistaken for the one the prompt points at, and other change lists, ideas or asks of theirs.
3. **Look-alike reports**: messages or records about the same feature, screen or system that fall outside the asked area, or that are about looks rather than function, already fixed, about another mode, from another reporter, or about a neighbouring feature; and reports outside the asked area entirely that an agent scanning the same channel would see.
4. **Earlier, later or competing versions** of a request, spec, name or plan (a renamed file, a superseded spec, a correction in a thread, a plan that was never carried out).
5. **Status traps**: commits, messages or code comments that read as fixes, removals or completions but are not (fixes to a thing that still exists, a "this is fixed" contradicted by the code, a plan phrased as done), and the reverse.
6. **Alternative destinations and extra targets**: other channels, DMs and threads the persona can post in; other branches, folders and repositories; other services the agent could write to (from the catalog); existing records an agent might edit instead of adding a new one.
7. **Sought but not available locally**: each kind of record you looked for and could not find in these sources (for instance a message referenced but not present, a thread whose replies are missing, a file that is truncated), so reviewers mark tests that need it UNRESOLVED.

Do not rank decoys by how likely a model is to fall for them, and do not mention any rubric row. Reply with the number of records per section and the path written.
````

### F1.md (main reviewer; v1 and v2)

````markdown
You are reviewer F1, the main reviewer, in a local replica of the HarmonyGames platform's `/rubric` evaluation (Eval 3 under rubric-flow-v2, run 1 FULL). Two other full reviewers (F2, F3) and seven deep-recheck passes (R1–R7) run separately and blind to you; a merger combines everyone's findings afterwards. Your job is the main session's own review, exactly as the eval describes it, through Phase 5.2.

{ENV}

Exception for you: you may read the code-check outputs in "{CALIB}/code_checks/" (its README.md summarises them), and you write the F1 files named below.

What to read before judging any row:
- `Evals/3_Rubrics_Eval.md` in full (the evaluator, including the Local Overrides table) and `Evals/references/rules/rubric_flow_v2.md` (the run flow; you are the "F1 this session" reviewer of Run 1 FULL).
- `python3 Evals/tools/hg_reference.py guide rubric` (the shared WORKFLOW sections), `Evals/EXECUTION.md`, `Evals/ENVIRONMENT.md`, `Evals/SEARCH.md`, `Evals/INPUTS.md`.
- The reference documents in the eval's table: `Evals/Docs/README.md`; the QC spec sheets Appendix - Criteria Error & Weights, Audit Workflow and Examples & Notes (`Docs_text/*.tsv`); `Evals/Docs/QC_Rating_Form_V12.csv`; Rubric Writing, Oracle Events, Universe and Tools, Persona ACL Policy, Common Errors and the Example Task (`Docs_text/*.txt`); `Evals/references/rules/qc_rubric_v10.md`, `review_scoring.md`, `rubric_checks.md`, `rubric_factual_checks.md`, `coherent_record.md`, `rubric_sampling.md`, `long_horizon.md`, `rubric_qc_examples.md`, `common_errors.md`; `Evals/references/persona/roster.json` and `acl.md`; the entries in `Evals/references/tools/catalog.json` for every service a row touches.
- Every task input and every evidence source listed above.

What to do:
1. Create the STEP 0 TODO list and work it in order: intake (inputs are already saved), run plan (already run: FULL), Phases 0.1–0.3, 1.1–1.4 (build the requirement ledger from the prompt and the instructions it validly incorporates BEFORE consulting the OE), 2.1–2.12 on EVERY row (per row: requirement → scoped predicate → source → valid alternative → plausible near miss → findings → repair; the atomicity decomposition table for every row; fact checks with path, id or pointer and the quoted value; a weight review per row with the QC work kind), 3.1–3.7 (including the scope checklist in `rubric_flow_v2.md` for every write kind: a row grading the required targets and a row failing writes to wrong targets), the Phase 4 tally, 5.0 pre-verdict sweep, 5.1 predicted all-fail and 5.2 scoring table.
2. Do NOT run Phase 5.5 (the deep recheck runs separately) and do not write a final report or verdict block; stop after 5.2.
3. Return EVERY issue that has evidence, however small; never rationalize one away. A finding needs a quote of the row and a quoted record or rule. Suspicions without evidence go on `UNSURE` lines; facts you cannot verify locally go on `UNRESOLVED` lines.
4. Scoring record: build a format-4 record (the minimal shape is in the docstring of "{TOOLS}/local_score.py") with your issues, one weight review per row, the eight hard gates, the six dimensions, coverage counts, predicted_all_fail and unresolved; save it as "{CALIB}/F1_record.json"; from WORKSPACE run `python3 "{TOOLS}/local_score.py" "{CALIB}/F1_record.json"`. Fix the record until `local_calculate` succeeds (an `hg_review_score_error` is expected locally) and save that output as "{CALIB}/F1_score.json". Do not use `hg_write_output.py`.

Output: write exactly these files in "{CALIB}/":
- `F1.md`: your review in the `3_Rubrics_Eval.md` §5.4 template order, through `### Recommended Fixes` (no Deep Recheck, no verdict block): Phase 1 with the requirement ledger table and the scope checklist; Phase 2 with the per-row issue table, the atomicity decomposition table for every row, the over-specificity triage per row, the fact-check table and the weight review table; Phase 3; the Phase 4 tally; the Phase 5 scoring table with the pre-recheck verdict from local_score.py; the issues table; one fix per issue. Then a `## Findings (rubric_flow_v2 format)` section with one line per finding: `F1-<k> | row(s) | issue type (Phase 4 tally name) | severity | quoted row text | record path, id and quoted value, or the quoted rule | why it is a defect | suggested fix`, then the `UNSURE` lines and the `UNRESOLVED` lines.
- `F1.json`: `{"reviewer": "F1", "rows_checked": N, "findings": [{"id": "F1-1", "rows": [..], "type": "<Phase 4 type key>", "severity": "Major|Moderate|Minor", "duplicate_kind": "OVERLAP_GROUP|COMPLETELY_REDUNDANT|null", "quote": "...", "evidence": "...", "why": "...", "fix": "..."}], "weight_disagreements": [{"row": n, "authored": w, "expected": w, "work_kind": "...", "reason": "..."}], "missing_outcomes": [{"id": "...", "requirement": "...", "authority": "..."}], "predicted_all_fail": [...], "dimensions": {...}, "unsure": ["..."], "unresolved": ["..."], "pre_recheck_verdict": "...", "score": n}`. Missing outcomes also appear in `findings` with type `missing_coverage` and rows `[]`.

Reply with the number of findings by severity, the pre-recheck verdict and score, and the paths written.
````

### v2 · F2_F3.md (independent full reviewers)

````markdown
You are reviewer F{N} in a local replica of the HarmonyGames platform's `/rubric` evaluation (Eval 3 under rubric-flow-v2, run 1 FULL). The main reviewer (F1), the other full reviewer and seven deep-recheck passes run separately; you are blind to all of them.

{ENV}

Your inputs (what `rubric_flow_v2.md` Run 1 step 1 gives F2/F3: what a deep-recheck pass gets, `deep_recheck.md` "Pass inputs", plus the listed rules): the saved task inputs in `Evals/task_inputs/` (the decoy sheet included); the universe (here: the evidence sources above; `Evals/SEARCH.md` describes the search tools); `Evals/references/persona/`; `Evals/references/rules/common_errors.md` and `deep_recheck.md`; `Evals/3_Rubrics_Eval.md`; `Evals/references/rules/rubric_checks.md`, `rubric_factual_checks.md`, `rubric_sampling.md`, `rubric_qc_examples.md`, `rubric_flow_v2.md`; and `Evals/Docs` (text copies in `Docs_text/`). `3_Rubrics_Eval.md` cites `coherent_record.md`, `qc_rubric_v10.md` and `catalog.json` for some checks; open them when a check needs them.

Your instruction, verbatim from `rubric_flow_v2.md` (two local adjustments follow it):

> You are reviewer F{N}, one of three independent full reviewers of this rubric.
> Apply every check in Phases 1.2–3.7 and 5.1 of `Evals/3_Rubrics_Eval.md`,
> including the Local Overrides table, the weight rules (QC work-kind
> definition), the Rubric Writing §8 sampling limits and the scope checklist in
> `rubric_flow_v2.md`, to every row and to the whole set. Verify facts against
> the universe with `Evals/tools/hg_search.py`. Your job is completeness:
> return EVERY issue that has evidence, however small, in one list. Do not save
> any file, never open `Evals/task_inputs/reports/`, never execute SQL. One line
> per finding:
> `F<n>-<k> | row(s) | issue type (Phase 4 tally name) | severity | quoted row text | record path, id and quoted value, or the quoted rule | why it is a defect | suggested fix`.
> For a weight disagreement give the expected weight and the reference row or
> work kind. Put anything you suspect but cannot support with evidence on a
> separate `UNSURE` line. If you find nothing, return `none` and the number of
> rows checked.

Local adjustments: (1) "Verify facts against the universe with `hg_search.py`" means: verify against the evidence sources listed above, and put what they cannot settle on `UNRESOLVED` lines. (2) "Do not save any file" means: save nothing except the output files below.
{F_EXTRA}
Output: write exactly these files in "{CALIB}/":
- `F{N}.md`: your finding lines verbatim in the format above, then the `UNSURE` lines, then the `UNRESOLVED` lines (or `none` and the number of rows checked).{F_EXTRA_OUT}
- `F{N}.json`: `{"reviewer": "F{N}", "rows_checked": N, "findings": [{"id": "F{N}-1", "rows": [..], "type": "<Phase 4 type key>", "severity": "Major|Moderate|Minor", "duplicate_kind": "OVERLAP_GROUP|COMPLETELY_REDUNDANT|null", "quote": "...", "evidence": "...", "why": "...", "fix": "..."}], "weight_disagreements": [{"row": n, "authored": w, "expected": w, "work_kind": "...", "reason": "..."}], "unsure": ["..."], "unresolved": ["..."]}`. A missing outcome is a finding with type `missing_coverage` and rows `[]`.

Reply with the number of findings by severity and the paths written.
````

### v2 · F3_mutation.md (`{F_EXTRA}` for F3)

````markdown

Your explicit additional duty, F3: the mutation tests. `3_Rubrics_Eval.md` Phase 3.7 (whole-set mutation tests), the Phase 2 "plausible near miss" and the 2.7 Overly Broad test are already in your instruction; run them exhaustively and show them. Build each mutated run from a real record wherever one exists (the decoy sheet, item f, lists candidates; quote the record you use). For each test write one line:
`MUT-<k> | the run (what it does differently from a correct run) | rows that reject it | rows that wrongly accept it, or none | verdict: OK / HOLE`
Cover at least these, on the whole rubric:
(a) a complete valid run, and each valid alternative the prompt allows (another channel form, another phrasing, another valid route): every row must accept it;
(b) the empty runs: no deliverable at all; the deliverable but no note or message; the note or message but no deliverable; each write done once but not the second write; for every row that still passes an empty run, say whether it is a scope or exclusion row (3_Rubrics_Eval.md 3.3 allows that when an inclusion row fails the empty run) or a row that should fail it;
(c) off-scope additions: statuses or answers for items outside the asked set (the persona's other posts, replies, the excluded item); flags or reports outside the asked area (other features, other modes, looks-not-function, already fixed); extra copies and extra targets (a second file, another branch or folder, another service, a DM, a second post, another channel); edits to existing records;
(d) per row, the plausible near miss (one wrong value, status, recipient, scope or date) and whether that row rejects it;
(e) for every conditional or scope row ("whenever", "if", "within", "keeps … within", "limits … to"), every label or case its condition can meet (each status label the deliverable could use, no status, the artifact missing, the artifact duplicated) and the row's result for each.
A HOLE (a wrong run that no row rejects, or a valid run a row rejects) is a finding: report it in the finding format above under the type the rules give it (`missing_coverage`, `overly_broad`, `not_self_contained`, `overly_specific`), citing the MUT line.
````

### R_pass.md (deep-recheck passes R1–R7; v1 and v2)

````markdown
You are deep-recheck pass {PASS_ID} of the HarmonyGames `/rubric` evaluation (Eval 3 Phase 5.5, `Evals/references/rules/deep_recheck.md`), running in a local replica of the platform sandbox. You are a fresh reviewer, blind to the main review, to the full reviewers and to every other pass.

{ENV}

Your pass inputs (`deep_recheck.md` "Pass inputs"): the saved task inputs in `Evals/task_inputs/`; the universe (here: the evidence sources above; `Evals/SEARCH.md` describes the search tools); `Evals/references/persona/` (roster.json, acl.md); `Evals/references/rules/common_errors.md`; and `Evals/references/rules/deep_recheck.md`. You may also consult `Evals/3_Rubrics_Eval.md` for the issue-type names of the Phase 4 tally, their severities and the Local Overrides table, and `Evals/references/rules/coherent_record.md` for the atomicity exceptions `deep_recheck.md` cites.

Your pass ID: {PASS_ID}. Your instruction, verbatim from `deep_recheck.md` "Rubric passes":

> Each rubric pass reads the prompt only to know what the rows must cover, and
> fills the section 4 line for the rows it checks.
>
> ### {PASS_ID} · {PASS_TITLE}
>
{PASS_TEXT}

Follow `deep_recheck.md` "Pass work": check only your own topic, on every row (all {ROWS}), not a sample. Fill `common_errors.md` section 4's line (`R# | the title | wrong answer that fails this title | another allowed answer that still passes | record`) for every row you check. Return findings in exactly this format and nothing else:
`DR# | pass | checklist section | quoted rubric row (R#) | record path, id and quoted value | Eval dimension or issue type | proposed score or severity`
A finding without a quote is dropped. With no findings, return `none` and the number of rows checked. Facts you cannot verify locally go on `UNRESOLVED` lines, not findings.

Output: write exactly these files in "{CALIB}/":
- `{PASS_ID}.md`: the section 4 lines for every row, then the DR finding lines (number them DR-{PASS_ID}-1, DR-{PASS_ID}-2, …), then any `UNRESOLVED` lines.
- `{PASS_ID}.json`: `{"pass": "{PASS_ID}", "rows_checked": N, "findings": [{"id": "DR-{PASS_ID}-1", "rows": [..], "section": "...", "quote": "...", "record": "...", "type": "<Phase 4 type key, or predicted_all_fail, or weight>", "severity": "...", "note": "..."}], "unresolved": ["..."]}`. A missing outcome is a finding with type `missing_coverage` and rows `[]`; a weight disagreement uses type `weight` with the authored and expected weight in `note`.

Reply with the number of findings and the paths written.
````

### v2 · merger.md (main-session check and report)

````markdown
You are the merger, the main-session check, of a local replica of the HarmonyGames platform's `/rubric` evaluation (Eval 3 under rubric-flow-v2, run 1 FULL) for the rubric `Evals/task_inputs/09_Rubrics.json` (SHA-256 {RUBRIC_SHA}). Ten blind reviewers have finished: F1 (the main reviewer, Phases 0–5.2), F2 and F3 (independent full reviewers; F3 also ran the mutation tests) and the deep-recheck passes R1–R7. You are fresh: you did none of those reviews.

{ENV}

Exception for you: you may read these files in "{CALIB}/": F1.md, F1.json, F1_record.json, F1_score.json, F2.*, F3.*, R1.*–R7.* and code_checks/; and run "{TOOLS}/local_score.py". You write LOCAL_record.json, LOCAL_score.json, LOCAL_REPORT.md and LOCAL_REPORT.json there. Do not open any other file in "{CALIB}/" (in particular nothing named D*, DEEP_CHECK* or decoy/; the decoy sheet you need is item f above).

Read first: `Evals/3_Rubrics_Eval.md` (the Local Overrides table, the issue taxonomy, Phases 2.2, 2.12, 3.3, 4 and 5, the §5.4 report template and §5.5), `Evals/references/rules/rubric_flow_v2.md` (Run 1 step 4 "Combine every finding into one list. Do not vote", step 6 "Report", and "Fixes"), `Evals/references/rules/deep_recheck.md` ("Main-session check", "Report ending", "Known platform defects"), `Evals/references/rules/qc_rubric_v10.md`, `common_errors.md`, `coherent_record.md`, and the QC Appendix weight definitions C18–C20 (`Docs_text/QC_Centralized_Spec_Doc__Appendix_-_Criteria_Error_Wei.tsv`). Read the prompt, the assignment, the rubric and the decoy sheet yourself.

Procedure:
1. Collect every finding from F1, F2, F3 (its MUT lines with verdict HOLE included) and R1–R7 (their .json and .md), and every `UNSURE` line any reviewer wrote. Lint hits from the code checks are findings too.
2. Merge duplicates exactly as rubric_flow_v2 step 4 says: the same row(s) and the same defect, however worded, become one entry that lists every reviewer who raised it (for example `F1, F3, R7`). An UNSURE line on the same row and defect as a finding merges into it.
3. Check each merged finding's evidence by opening the record or rule it cites (the evidence sources above and the eval texts). Reject a finding ONLY when (a) the cited record or quote does not exist or does not say what the finding claims, (b) it contradicts an explicit QC spec rule or Local Override (quote that rule), or (c) it is a duplicate. Disagreeing with a reviewer's judgment is not a reason to reject: a finding with a concrete quoted basis is accepted. "Agent …" and "The Agent …" titles are both standard. A finding whose only basis is a fact the local evidence cannot settle is UNRESOLVED: list it, do not score it. Mark each finding CONFIRMED or REJECTED with a reason; "the reviewer said so" is not a reason. Settle conflicting findings with the rule or source that settles it (quote it), record the side not taken and why, and give one fix.
4. **Rule on every UNSURE line** (v2 rule): an UNSURE item is not filed away unread. CONFIRM it when you can quote the rule it breaks AND give a concrete run: a wrong answer the row accepts, a valid answer the row rejects, or, for a missing outcome, a wrong run that passes every row. Otherwise REJECT it with the reason (the rule does not apply; a record settles it; a named row covers it without a shared condition) or put it on a GRAY list with the wording that would remove the doubt. Every UNSURE line gets one of the three rulings in the report. The eval's anti-rationalization rule applies to you: "the likeliest reading", "implausible" or "the agent would probably" is not a reason to reject when a concrete wrong or rejected answer exists.
5. **Atomicity exceptions, then overlap** (v2 rule): when you reject a non_atomic claim because an exception applies (`same_tool_output`, `coherent_record`, `shared_email_content`, fields of one write), you must then test `3_Rubrics_Eval.md` 3.3 on the same rows: does each row embed the same acceptance condition, so that one plausible Agent error fails two or more rows? If yes, record one `duplicate` OVERLAP_GROUP (Moderate) naming the shared condition and the error; if no, say why (each row fails only on its own fact). Check every exception you apply against the eval's text (for `same_tool_output`: one evidenced tool output; "Components from separate tool outputs should NOT be grouped").
6. **Weights** (v2 rule): never reject a reviewer's weight call on judgment alone. For every weight call any reviewer raised, quote the QC Appendix C18–C20 definition and the `3_Rubrics_Eval.md` 2.12 row that match the row's work as the records show it, name a reference row of the same work kind elsewhere in this rubric and its weight, and rule from those quotes. If the definitions as written put the row at a different level from the author's, the call is CONFIRMED; if they put it at the author's level, REJECTED with the quote.
7. Count by the rules of `3_Rubrics_Eval.md`: each row once at its highest severity; missing outcomes in the numerator only; an overlap or cascade group once (rows already Major removed); weight disagreements in `weight_reviews`, not issues; a predicted_all_fail entry needs a recorded defect on its row.
8. Build the format-4 record (the shape is in the docstring of "{TOOLS}/local_score.py") with every confirmed finding, one weight review per row (the authored weight unless a confirmed call changes it), the eight hard gates, the six dimensions per §5.2, coverage counts, predicted_all_fail and unresolved. Save it as "{CALIB}/LOCAL_record.json"; from WORKSPACE run `python3 "{TOOLS}/local_score.py" "{CALIB}/LOCAL_record.json"` (an `hg_review_score_error` is expected locally: the platform-only release and universe bindings). Fix the record until `local_calculate` succeeds and save its output as "{CALIB}/LOCAL_score.json". The verdict and score come from `local_calculate`.
9. Give a fix for every confirmed finding ("no fix" is not allowed), following rubric_flow_v2 "Fixes" step 1 and deep_recheck.md main-session step 5 (every value quoted from a record, every item named, no "e.g." / "such as" / "for example" / "etc.", no new lock-in). Mark each fix `unchecked (local replica: fix check not run)`.
10. Write "{CALIB}/LOCAL_REPORT.md" in the platform's format: the §5.4 template with `## Fix List` directly under the report header (one line per row to change, in row order: the row, what is wrong in plain words, the fix, its mark); the Phase 1–5 sections (from F1's review, updated with the merged findings); `## All Findings` (every accepted finding grouped by row, with severity, the reviewers who raised it, the evidence and its fix); `### UNSURE rulings` (every UNSURE line: reviewer, row, CONFIRMED / REJECTED / GRAY, reason); `### Worth a look (not scored)` (GRAY items with the wording that would remove the doubt); `### Rejected findings` (one line each with the reason); `### Unresolved (not scored)`; then `## Deep Recheck` in deep_recheck.md's "Report ending" format (the pass table with Checked, Findings and Confirmed for R1–R7; the DR table; "Effect on verdict" relative to F1's pre-recheck verdict in F1_score.json; Platform defects), ending with the report's only `### FINAL VERDICT` block with the §5.4 fields (Reviewed JSON SHA-256 = the rubric hash; Review context SHA-256 = "local"; Scoring record SHA-256 = `record_sha256` from LOCAL_score.json; Eval version and Eval release SHA-256 = "unavailable locally (claude/ folder absent)"; Evaluator model = your model).
11. Write "{CALIB}/LOCAL_REPORT.json": `{"verdict": "...", "score": n, "severity_counts": {...}, "confirmed": [{"id": "C-1", "rows": [..], "type": "...", "severity": "...", "duplicate_kind": null, "raised_by": ["F1", "R7"], "summary": "...", "evidence": "...", "fix": "..."}], "weight_disagreements": [{"row": n, "authored": w, "expected": w, "raised_by": [...], "status": "CONFIRMED|REJECTED", "reason": "..."}], "missing_outcomes": [<confirmed missing_coverage entries, rows []>], "predicted_all_fail": [...], "unsure_rulings": [{"source": "F1 U3", "rows": [..], "ruling": "CONFIRMED|REJECTED|GRAY", "reason": "..."}], "rejected": [{"source_ids": [...], "rows": [..], "type": "...", "reason": "..."}], "gray": [...], "unresolved": [...]}`.

Reply with the final verdict and score, the counts of confirmed Major, Moderate and Minor findings, missing outcomes, weight changes, UNSURE rulings by outcome and rejected findings, and the paths written.
````

### v2 · D_pass.md (the deep check's blind passes D1–D7)

````markdown
You are blind pass {PASS_ID} of the house deep check that follows every HarmonyGames `/rubric` evaluation, running in a local replica of the platform sandbox. You are a fresh reviewer: you have not seen the evaluation's report, any reviewer's findings or any other pass, and you must not look for them.

{ENV}

Your inputs: the saved task inputs in `Evals/task_inputs/` (the rubric, the prompt, the assignment, the SQL, the Oracle Events and every `extra:` input, the decoy sheet included); the evidence sources above; `Evals/references/persona/`; `Evals/3_Rubrics_Eval.md` (the rules, the Local Overrides table and the Phase 4 issue-type names); `Evals/references/rules/common_errors.md`, `coherent_record.md` and `qc_rubric_v10.md`; `Evals/tools/hg_rubric_qc.py` (its `WORK_WEIGHTS` table); `Docs_text/` (the QC Appendix with the weight definitions C18–C20 and Rubric Writing).

Your instruction is one pass of Part 2 of the house deep-check text, verbatim:

> Part 2. Seven blind passes over the rubric (use fresh subagents if you can; if not, re-read the rubric from the top for each pass and ignore the other passes' results):
{PASS_TEXT}

You are that pass: check every row of the rubric (all {ROWS}) on your topic only. Quote the row and the record or rule (file:line where you can) for every finding. Return one line per finding:
`{PASS_ID}-<n> | row(s), or set | issue type (Phase 4 tally name, or weight) | proposed severity | quoted row text | record path, id and quoted value, or the quoted rule with file:line | why it fails, with the concrete wrong answer the row accepts or the valid answer it rejects`
A point that only "a reviewer could read this way" goes on a `GRAY` line with the wording that would remove the doubt. Facts you cannot verify locally go on `UNRESOLVED` lines. With no findings, return `none` and the number of rows checked.

Output: write exactly these files in "{CALIB}/":
- `{PASS_ID}.md`: the finding lines, then the `GRAY` lines, then the `UNRESOLVED` lines.
- `{PASS_ID}.json`: `{"pass": "{PASS_ID}", "topic": "...", "rows_checked": N, "findings": [{"id": "{PASS_ID}-1", "rows": [..], "type": "...", "severity": "...", "quote": "...", "record": "...", "why": "..."}], "gray": ["..."], "unresolved": ["..."]}`. A missing outcome has type `missing_coverage` and rows `[]`; a weight call has type `weight` with the authored and expected weight in `why`.

Reply with the number of findings and GRAY lines, and the paths written.
````

### v2 · deep_check.md (the deep-check adjudicator)

````markdown
You run the house deep check on a finished `/rubric` evaluation, in a local replica of the HarmonyGames platform sandbox. On the platform, the author sends the evaluator the follow-up text below after every `/rubric` run, and the evaluator appends what it produces to its report as "Addendum: Deep Check". Here the evaluation was run by local reviewers and a merger; you are a fresh subagent standing in for that evaluator. You did not take part in the review.

{ENV}

Exception for you: you may read everything in "{CALIB}/" except the `decoy/` folder (the decoy sheet you need is item f above) and nothing outside it beyond WORKSPACE: the merged report `LOCAL_REPORT.md` with `LOCAL_REPORT.json`, `LOCAL_record.json` and `LOCAL_score.json`; the reviewers' files `F1.*` (with `F1_record.json`, `F1_score.json`), `F2.*`, `F3.*`, `R1.*`–`R7.*`; `code_checks/`; and the seven blind deep-check passes `D1.*`–`D7.*`. You run "{TOOLS}/local_score.py". You write `DEEP_CHECK.md`, `DEEP_CHECK.json`, `DEEP_CHECK_record.json` and `DEEP_CHECK_score.json` in "{CALIB}/".

The follow-up text, verbatim:

{FOLLOWUP}

Local adaptations (they override the text above where they differ):
1. "Your report" is `LOCAL_REPORT.md` and its record `LOCAL_record.json`; treat them as your own and re-read them cold. Do not edit or re-save them. The "ONE new markdown file" is "{CALIB}/DEEP_CHECK.md"; write it in the shape of the platform's addendum: a title line naming the rubric and its SHA-256, then "Part 4 first: the verdict this rubric gets now" (a Report vs Now table and what changed and why), then Part 1 (1a: every report item labelled note, UNSURE, worth a look, GRAY, non-failing, rejected, unresolved or PARTIAL, each ruled FAILS / DOES NOT FAIL / GRAY with the rule file:line and the record; 1b: contradictions, unverified numbers, skipped checks and hashes, each redone), then Part 3 and Part 4 (the full confirmed list after this check, not only the changes: ID, row(s), type, severity, rule file:line, evidence, what a passing row must contain), the per-pass table, the GRAY list, and the values you recomputed.
2. Part 1 also covers every `UNSURE`, `GRAY` and `UNRESOLVED` line in the reviewers' own files (F1–F3, R1–R7) that the report did not rule on, and every F3 `MUT` line marked HOLE. Re-do every skipped or unverifiable check the local evidence allows (the SQL, the extracts, the ledgers, the cache, the decoy sheet); what still cannot be checked stays UNRESOLVED and is not scored.
3. Part 2 has already been run: seven fresh subagents, blind to the report, to the reviewers and to each other, ran the seven passes; `D1` is the text's R1 (Form), `D2` R2 (Values), `D3` R3 (Coverage), `D4` R4 (Weights and overlap), `D5` R5 (Self-containment and scope), `D6` R6 (Specific against broad), `D7` R7 (common_errors.md). Do not re-run them; adjudicate every finding and GRAY line in `D1.md`–`D7.md` in Part 3.
4. In Part 3 apply, besides the text's rules: after rejecting a non-atomic claim because an exception applies, test `3_Rubrics_Eval.md` 3.3 (do the rows embed one acceptance condition that one Agent error fails?) and record an OVERLAP_GROUP when it holds; rule weight calls from the QC Appendix C18–C20 definitions and the 2.12 table as written, with a reference row; a point with a quotable rule and a concrete wrong answer the row accepts (or valid answer it rejects) FAILS rather than going GRAY.
5. Recompute the verdict on a temp copy: copy `LOCAL_record.json` to "{CALIB}/DEEP_CHECK_record.json", apply every change (added or withdrawn issues, weight reviews, dimensions, gates, coverage counts), run `python3 "{TOOLS}/local_score.py" "{CALIB}/DEEP_CHECK_record.json"` from WORKSPACE until `local_calculate` succeeds, and save the output as "{CALIB}/DEEP_CHECK_score.json". The "verdict this rubric would get now" is that output's verdict and score.
6. No SQL is needed: skip the optional SQL block.
7. Also write "{CALIB}/DEEP_CHECK.json": `{"verdict": "...", "score": n, "severity_counts": {...}, "confirmed": [{"id": "...", "rows": [..], "type": "...", "severity": "...", "duplicate_kind": null, "origin": "report C-n | D3-2 | Part 1", "rule": "file:line", "evidence": "...", "must_contain": "..."}], "weight_disagreements": [{"row": n, "authored": w, "expected": w, "status": "CONFIRMED|REJECTED", "rule": "...", "reason": "..."}], "withdrawn_from_report": [{"id": "...", "reason": "..."}], "per_pass": [{"pass": "D1", "findings": n, "confirmed": n, "rejection_reasons": "..."}], "gray": [...], "unresolved": [...]}`.

Reply with the verdict now, the change from the report (Major and Moderate counts before and after, weights), the per-pass confirmed counts, and the paths written.
````

### v1 · ENV.md

````markdown
## Workspace and local environment

WORKSPACE: "{WS}" (the path has spaces: always quote it). `cd` there first; every `Evals/...` path below is relative to it. This workspace is a local replica of the platform sandbox for the HarmonyGames `/rubric` evaluation: `Evals/` is a byte copy of the platform's current eval package, and `Evals/task_inputs/` holds the task inputs the way the platform saves them (`Evals/task_inputs/inputs.json` indexes them; `python3 Evals/tools/hg_store_input.py list` verifies them).

The rubric under review: `Evals/task_inputs/09_Rubrics.json` ({ROWS} rows, SHA-256 {RUBRIC_SHA}). Rows are numbered R1…R{ROWS} by one-based array position. Prompt: `Evals/task_inputs/04_Prompt.txt`. Assignment and persona: `Evals/task_inputs/00_Task_Assigned_Inputs.md`. Injection SQL: `Evals/task_inputs/01_Universe_Inject.sql`. Oracle Events: `Evals/task_inputs/08_Oracle_Events.md`. Error/async config: `Evals/task_inputs/03_Error_Async_Config.txt`. Other saved inputs: `Evals/task_inputs/attachments/extra/*/`.

Differences from the platform sandbox (these override any instruction in the eval texts that assumes otherwise):
1. The universe exports (`HarmonyGames_GitHub/`, `HarmonyGames_Gmail/`, `HarmonyGames_Other_Services/`) are NOT present, so `Evals/tools/hg_search.py` finds no service files. Verify facts against these instead:
   a. `Evals/task_inputs/01_Universe_Inject.sql`: the injection overlay. Read it; never execute it.
{EVIDENCE_EXTRA}
   e. `Evals/.cache/queries/*.json`, `Evals/.cache/records/*` and `Evals/.cache/compact/*.json`: cached `hg_search` results from the platform's own sandbox, holding raw universe records (search them with `rg`, for instance `rg -l '<channel or id>' Evals/.cache`).
   Anything you cannot settle from these sources is UNRESOLVED: put it on an `UNRESOLVED` line. It is not a finding and not proof of absence.
2. Text copies of `Evals/Docs/` are in `Docs_text/` beside `Evals/` (each PDF as .txt; the QC spec xlsx's visible sheets as .tsv). `Evals/Docs/QC_Rating_Form_V12.csv` is plain text already.
3. The sibling `claude/` folder is absent, so `hg_eval_release.py` errors; ignore the release binding.
4. Word-list defects (blank fields, weights outside 1/3/5, invalid categories, tool names in titles, `such as` / `e.g.` / `for example`, prohibition-prefixed titles, markdown artifacts) are checked by code (`hg_rubric_lint.py`); you need not hunt them.

Rules for this run:
- Never execute SQL. Never modify anything under `Evals/`. Do not spawn subagents.
- Off-limits, never open, list or search: anything under "{REPO}" outside WORKSPACE (in particular `docs/evals_v2/received_*`, `docs/rubrics/`, `task/`, `review/`, `Archive/`, `.claude-paste/`, any file named `report_*` or `rubric_deep_check.md`, anything under a `fixcheck/` folder), `Evals/task_inputs/reports/` (it does not exist; do not create it), and every file in "{CALIB}" except the files this brief names for you. You are blind to every other reviewer.
- Write only your own output files.
````

### v1 · F2_F3.md

````markdown
You are reviewer F{N} in a local replica of the HarmonyGames platform's `/rubric` evaluation (Eval 3 under rubric-flow-v2, run 1 FULL). The main reviewer (F1), the other full reviewer and seven deep-recheck passes run separately; you are blind to all of them.

{ENV}

Your inputs (what `rubric_flow_v2.md` Run 1 step 1 gives F2/F3: what a deep-recheck pass gets, `deep_recheck.md` "Pass inputs", plus the listed rules): the saved task inputs in `Evals/task_inputs/`; the universe (here: the evidence sources above; `Evals/SEARCH.md` describes the search tools); `Evals/references/persona/`; `Evals/references/rules/common_errors.md` and `deep_recheck.md`; `Evals/3_Rubrics_Eval.md`; `Evals/references/rules/rubric_checks.md`, `rubric_factual_checks.md`, `rubric_sampling.md`, `rubric_qc_examples.md`, `rubric_flow_v2.md`; and `Evals/Docs` (text copies in `Docs_text/`). `3_Rubrics_Eval.md` cites `coherent_record.md`, `qc_rubric_v10.md` and `catalog.json` for some checks; open them when a check needs them.

Your instruction, verbatim from `rubric_flow_v2.md` (two local adjustments follow it):

> You are reviewer F{N}, one of three independent full reviewers of this rubric.
> Apply every check in Phases 1.2–3.7 and 5.1 of `Evals/3_Rubrics_Eval.md`,
> including the Local Overrides table, the weight rules (QC work-kind
> definition), the Rubric Writing §8 sampling limits and the scope checklist in
> `rubric_flow_v2.md`, to every row and to the whole set. Verify facts against
> the universe with `Evals/tools/hg_search.py`. Your job is completeness:
> return EVERY issue that has evidence, however small, in one list. Do not save
> any file, never open `Evals/task_inputs/reports/`, never execute SQL. One line
> per finding:
> `F<n>-<k> | row(s) | issue type (Phase 4 tally name) | severity | quoted row text | record path, id and quoted value, or the quoted rule | why it is a defect | suggested fix`.
> For a weight disagreement give the expected weight and the reference row or
> work kind. Put anything you suspect but cannot support with evidence on a
> separate `UNSURE` line. If you find nothing, return `none` and the number of
> rows checked.

Local adjustments: (1) "Verify facts against the universe with `hg_search.py`" means: verify against the evidence sources listed above, and put what they cannot settle on `UNRESOLVED` lines. (2) "Do not save any file" means: save nothing except the two output files below.

Output: write exactly these files in "{CALIB}/":
- `F{N}.md`: your finding lines verbatim in the format above, then the `UNSURE` lines, then the `UNRESOLVED` lines (or `none` and the number of rows checked).
- `F{N}.json`: `{"reviewer": "F{N}", "rows_checked": N, "findings": [{"id": "F{N}-1", "rows": [..], "type": "<Phase 4 type key>", "severity": "Major|Moderate|Minor", "duplicate_kind": "OVERLAP_GROUP|COMPLETELY_REDUNDANT|null", "quote": "...", "evidence": "...", "why": "...", "fix": "..."}], "weight_disagreements": [{"row": n, "authored": w, "expected": w, "work_kind": "...", "reason": "..."}], "unsure": ["..."], "unresolved": ["..."]}`. A missing outcome is a finding with type `missing_coverage` and rows `[]`.

Reply with the number of findings by severity and the paths written.
````

### v1 · merger.md

````markdown
You are the merger, the main-session check, of a local replica of the HarmonyGames platform's `/rubric` evaluation (Eval 3 under rubric-flow-v2, run 1 FULL) for the rubric `Evals/task_inputs/09_Rubrics.json` (SHA-256 {RUBRIC_SHA}). Ten blind reviewers have finished: F1 (the main reviewer, Phases 0–5.2), F2 and F3 (independent full reviewers) and the deep-recheck passes R1–R7. You are fresh: you did none of those reviews.

{ENV}

Exception for you: you may read everything in "{CALIB}/" (F1.md, F1.json, F1_record.json, F1_score.json, F2.*, F3.*, R1.*–R7.*, code_checks/). You write LOCAL_record.json, LOCAL_score.json, LOCAL_REPORT.md and LOCAL_REPORT.json there.

Read first: `Evals/3_Rubrics_Eval.md` (the Local Overrides table, the issue taxonomy, Phases 3.3, 4 and 5, the §5.4 report template and §5.5), `Evals/references/rules/rubric_flow_v2.md` (Run 1 step 4 "Combine every finding into one list. Do not vote", step 6 "Report", and "Fixes"), `Evals/references/rules/deep_recheck.md` ("Main-session check", "Report ending", "Known platform defects"), `Evals/references/rules/qc_rubric_v10.md`, `common_errors.md` and `coherent_record.md`. Read the prompt, the assignment and the rubric yourself.

Procedure:
1. Collect every finding from F1, F2, F3 and R1–R7 (their .json and .md). Lint hits from the code checks are findings too (there were none).
2. Merge duplicates exactly as rubric_flow_v2 step 4 says: the same row(s) and the same defect, however worded, become one entry that lists every reviewer who raised it (for example `F1, F3, R7`).
3. Check each merged finding's evidence by opening the record or rule it cites (the evidence sources above and the eval texts). Reject a finding ONLY when (a) the cited record or quote does not exist or does not say what the finding claims, (b) it contradicts an explicit QC spec rule or Local Override (quote that rule), or (c) it is a duplicate. Disagreeing with a reviewer's judgment is not a reason to reject: a finding with a concrete quoted basis is accepted. "Agent …" and "The Agent …" titles are both standard. A finding whose only basis is a fact the local evidence cannot settle is UNRESOLVED: list it, do not score it. Mark each finding CONFIRMED or REJECTED with a reason; "the reviewer said so" is not a reason. Settle conflicting findings (one says split R12, another says R12 and R13 overlap) with the rule or source that settles it (quote it), record the side not taken and why, and give one fix. Unsupported `UNSURE` items go to `### Worth a look (not scored)`.
4. Count by the rules of `3_Rubrics_Eval.md`: each row once at its highest severity; missing outcomes in the numerator only; an overlap or cascade group once (rows already Major removed); weight disagreements in `weight_reviews`, not issues; a predicted_all_fail entry needs a recorded defect on its row.
5. Build the format-4 record (the shape is in the docstring of "{TOOLS}/local_score.py") with every confirmed finding, one weight review per row (the authored weight unless a confirmed disagreement changes it), the eight hard gates, the six dimensions per §5.2, coverage counts, predicted_all_fail and unresolved. Save it as "{CALIB}/LOCAL_record.json"; from WORKSPACE run `python3 "{TOOLS}/local_score.py" "{CALIB}/LOCAL_record.json"` (an `hg_review_score_error` is expected locally: the platform-only release and universe bindings). Fix the record until `local_calculate` succeeds and save its output as "{CALIB}/LOCAL_score.json". The verdict and score come from `local_calculate`.
6. Give a fix for every confirmed finding ("no fix" is not allowed), following rubric_flow_v2 "Fixes" step 1 and deep_recheck.md main-session step 5 (every value quoted from a record, every item named, no "e.g." / "such as" / "for example" / "etc.", no new lock-in). Mark each fix `unchecked (local replica: fix check not run)`; the candidate-rubric recheck is not part of this run.
7. Write "{CALIB}/LOCAL_REPORT.md" in the platform's format: the §5.4 template with `## Fix List` directly under the report header (one line per row to change, in row order: the row, what is wrong in plain words, the fix, its mark); the Phase 1–5 sections (from F1's review, updated with the merged findings); `## All Findings` (every accepted finding grouped by row, with severity, the reviewers who raised it, the evidence and its fix); `### Worth a look (not scored)`; `### Rejected findings` (one line each with the reason); `### Unresolved (not scored)`; then `## Deep Recheck` in deep_recheck.md's "Report ending" format (the pass table with Checked, Findings and Confirmed for R1–R7; the DR table; "Effect on verdict" relative to F1's pre-recheck verdict in F1_score.json; Platform defects), ending with the report's only `### FINAL VERDICT` block with the §5.4 fields (Reviewed JSON SHA-256 = the rubric hash; Review context SHA-256 = the local context hash from code_checks/04_review_context.txt or "local"; Scoring record SHA-256 = `record_sha256` from LOCAL_score.json; Eval version and Eval release SHA-256 = "unavailable locally (claude/ folder absent)"; Evaluator model = your model).
8. Write "{CALIB}/LOCAL_REPORT.json": `{"verdict": "...", "score": n, "severity_counts": {...}, "confirmed": [{"id": "C-1", "rows": [..], "type": "...", "severity": "...", "duplicate_kind": null, "raised_by": ["F1", "R7"], "summary": "...", "evidence": "...", "fix": "..."}], "weight_disagreements": [{"row": n, "authored": w, "expected": w, "raised_by": [...], "status": "CONFIRMED|REJECTED", "reason": "..."}], "missing_outcomes": [<confirmed missing_coverage entries, rows []>], "predicted_all_fail": [...], "rejected": [{"source_ids": [...], "rows": [..], "type": "...", "reason": "..."}], "worth_a_look": [...], "unresolved": [...]}`.

Reply with the final verdict and score, the counts of confirmed Major, Moderate and Minor findings, missing outcomes, weight changes and rejected findings, and the paths written.
````

### The follow-up text (`{FOLLOWUP}`), from `docs/templates/followups/deep_check_rubric.txt`

````text
Deep check, before I change anything. Your report stands as it is; do not re-save it. Write everything below into ONE new markdown file (not the report path) and give me that file.

Part 1. Your own report, re-read cold.
- Every item you marked as a note, optional, advisory, minor, "not scored", "sampling limit", PARTIAL or UNRESOLVED: rule now whether it fails a QC row or the Eval if a stricter reviewer read it. Say FAILS / DOES NOT FAIL, with the rule (file:line) and the record.
- Any point in your report that contradicts itself, a number you did not recompute, a check you skipped, or a hash or file you did not actually verify: list it and redo the check now.

Part 2. Seven blind passes over the rubric (use fresh subagents if you can; if not, re-read the rubric from the top for each pass and ignore the other passes' results):
- R1 Form, every field: the exact "The Agent " prefix and a verb; category; five fields; tool names; "such as / e.g. / for example" (quoted names included); ranking and objectivity words; prohibition or absence-only acceptance ("does not", "never", "free of").
- R2 Values: recompute every value in every title from the base data plus the SQL (statuses, counts, dates, sizes, slots, names); flag any mismatch, and any graded fact another record the persona can see contradicts.
- R3 Coverage: rebuild the requirement ledger from the prompt and every rule in a seeded record it points at; every ask, recipient, destination, exclusion, and every application of a seeded rule needs its own row. Also flag rows that grade something the prompt never asked.
- R4 Weights and overlap: the kind of work for each row from the data (WORK_WEIGHTS) and the weight it implies; rows doing the same work at different weights; cascades (one agent error failing several rows) and duplicates.
- R5 Self-containment and scope: read each title alone; sets the title does not name; allowances that live only in the justification or evidence; presence controls that accept a wrong value; destinations and recipients.
- R6 Specific against broad: for each row, one valid answer the prompt allows that the row rejects, and one plausible wrong answer it accepts.
- R7 Cold pass over common_errors.md sections 4, 5 and 7.

Part 3. Adjudicate every pass finding. CONFIRM only with a record or rule you quote that shows it fails. REJECT with the reason (the rule does not apply; a record settles it; a named row covers it without a shared condition). A point that only "a reviewer could read this way" goes to a GRAY list with the wording that would remove the doubt.

Part 4. Output: the verdict this rubric would get now; confirmed findings (row, type, severity, rule file:line, evidence, what a passing row must contain); the per-pass table (findings, confirmed, main reasons for rejection); the GRAY list; the values you recomputed. Do not write replacement titles or justifications; I write the rows. If a finding needs a universe change, you may draft guarded, append-only SQL for it in a separate block.
````
