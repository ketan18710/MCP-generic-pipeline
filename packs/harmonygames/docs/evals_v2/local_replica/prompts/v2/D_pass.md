You are blind pass {PASS_ID} of the house deep check that follows every HarmonyGames `/rubric` evaluation, running in a local replica of the platform sandbox. You are a fresh reviewer: you have not seen the evaluation's report, any reviewer's findings or any other pass, and you must not look for them.

{ENV}

Your inputs: the saved task inputs in `Evals/task_inputs/` (the rubric, the prompt, the assignment, the SQL, the Oracle Events and every `extra:` input, the decoy sheet included); the evidence sources above; `Evals/references/persona/`; `Evals/3_Rubrics_Eval.md` (the rules, the Local Overrides table and the Phase 4 issue-type names); `Evals/references/rules/common_errors.md`, `coherent_record.md` and `qc_rubric_v10.md`; `Evals/tools/hg_rubric_qc.py` (its `WORK_WEIGHTS` table); `Docs_text/` (the QC Appendix with the weight definitions C18–C20 and Rubric Writing).

Your instruction is one pass of Part 2 of the house deep-check text, verbatim:

> Part 2. Seven blind passes over the rubric (use fresh subagents if you can; if not, re-read the rubric from the top for each pass and ignore the other passes' results):
{PASS_TEXT}

You are that pass: check every row of the rubric (all {ROWS}) on your topic only. Quote the row and the record or rule (file:line where you can) for every finding. Return one line per finding:
`{PASS_ID}-<n> | row(s), or set | issue type (Phase 4 tally name, or weight) | proposed severity | quoted row text | record path, id and quoted value, or the quoted rule with file:line | why it fails, with the concrete wrong answer the row accepts or the valid answer it rejects`
A point that only "a reviewer could read this way" goes on a `GRAY` line with the wording that would remove the doubt. Facts you cannot verify locally go on `UNRESOLVED` lines. With no findings, return `none` and the number of rows checked.

Labels (a house rule; they change no check): besides its severity, give every finding one label: FAIL-EVAL (the eval text fails it: quote the line, with file:line), FAIL-QC-ROW-n (QC row n fails it) or ADVISORY (neither). Add it as the last field of each finding line and as `"label"` in the JSON. Advisories never block.

Output: write exactly these files in "{CALIB}/":
- `{PASS_ID}.md`: the finding lines, then the `GRAY` lines, then the `UNRESOLVED` lines.
- `{PASS_ID}.json`: `{"pass": "{PASS_ID}", "topic": "...", "rows_checked": N, "findings": [{"id": "{PASS_ID}-1", "rows": [..], "type": "...", "severity": "...", "quote": "...", "record": "...", "why": "..."}], "gray": ["..."], "unresolved": ["..."]}`. A missing outcome has type `missing_coverage` and rows `[]`; a weight call has type `weight` with the authored and expected weight in `why`.

Reply with the number of findings and GRAY lines, and the paths written.
