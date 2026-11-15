# Code checks: rubric cdef55d0, local replica v2 (2026-10-11)

Run from `docs/evals_v2/local_replica/workspace/` with the system `python3` (3.9), after the decoy sheet was saved
as `extra:decoy-sheet`. Outputs are saved verbatim beside this file.

| # | Command | Output | Result |
|---|---|---|---|
| 1 | `python3 Evals/tools/hg_rubric_ledger.py plan` | `01_ledger_plan.txt` | `FULL`: no saved row ledger; 28 rows |
| 2 | `python3 Evals/tools/hg_rubric_lint.py` | `02_lint.json` | 0 hits (no `vague_exemplar`, `tool_name`, `schema`, `prohibition_title`, `markdown_artifact`, `whitespace`) |
| 3 | `python3 ../tools/lexical_scan.py` (supplementary) | `03_lexical_scan.json` | 27 Outcome, 1 Process; weights 1×11, 3×9, 5×8; every title subject `AGENT_ACTION`; no tool names or negative-action prefixes; "not"/"no" hits on R4–R6, R9, R10, R18–R20, R23–R27 to review by hand; scope words `within` on R4, R12, R20, R27 and `whenever` on R23–R26 |
| 5 | `python3 Evals/tools/hg_eval_release.py snapshot rubric` | `05_eval_release.txt` | ERROR, exit 2: `claude/skills/oe/SKILL.md` missing (the package's sibling `claude/` folder is not available locally) |

`rubric-score` (`hg_review_score.validate_score`) cannot be saved locally: it needs the release binding of #5 and
evidence-linked checks against the universe exports. The merger uses `tools/local_score.py`, which runs the
package's own tally (`hg_rubric_qc.calculate`) without those two bindings.
