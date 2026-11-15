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
