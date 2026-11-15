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

Labels (a house rule; they change no check): besides its severity, give every finding one label: FAIL-EVAL (the eval text fails it: quote the line, with file:line), FAIL-QC-ROW-n (QC row n fails it) or ADVISORY (neither). Add it as the last field of each finding line and as `"label"` in the JSON. Advisories never block.

Output: write exactly these files in "{CALIB}/":
- `{PASS_ID}.md`: the section 4 lines for every row, then the DR finding lines (number them DR-{PASS_ID}-1, DR-{PASS_ID}-2, …), then any `UNRESOLVED` lines.
- `{PASS_ID}.json`: `{"pass": "{PASS_ID}", "rows_checked": N, "findings": [{"id": "DR-{PASS_ID}-1", "rows": [..], "section": "...", "quote": "...", "record": "...", "type": "<Phase 4 type key, or predicted_all_fail, or weight>", "severity": "...", "note": "..."}], "unresolved": ["..."]}`. A missing outcome is a finding with type `missing_coverage` and rows `[]`; a weight disagreement uses type `weight` with the authored and expected weight in `note`.

Reply with the number of findings and the paths written.
