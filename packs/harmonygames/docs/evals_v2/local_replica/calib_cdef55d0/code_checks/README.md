# Code checks: rubric cdef55d0 (local replica, 2026-10-11)

Run from `docs/evals_v2/local_replica/workspace/` with the system `python3` (3.9). Outputs are saved
verbatim beside this file.

| # | Command | Output | Result |
|---|---|---|---|
| 1 | `python3 Evals/tools/hg_rubric_ledger.py plan` (rubric_flow_v2 Step A) | `01_ledger_plan.txt` | `FULL`: no saved row ledger in this workspace; 28 rows |
| 2 | `python3 Evals/tools/hg_rubric_lint.py` (rubric_flow_v2 "Code checks") | `02_lint.json` | 0 hits: no `vague_exemplar`, `tool_name`, `schema`, `prohibition_title`, `markdown_artifact` or `whitespace` |
| 3 | `python3 ../tools/lexical_scan.py` (supplementary: the package's `title_facts` regex plus the Phase 2.5 and 2.9 word lists) | `03_lexical_scan.json` | 27 Outcome, 1 Process; weights 1×11, 3×9, 5×8; every title subject `AGENT_ACTION`; no tool names; no negative-action prefix; pre-scan "not"/"no" hits on R4–R6, R9, R10, R18–R20, R23–R27 (reported negative facts or statuses, to review by hand); scope words `within` on R4, R12, R20, R27 and `whenever` on R23–R26; no subjective or ranking words |
| 4 | `hg_rubric_loop.review_context` | `04_review_context.txt` | rubric SHA-256 `cdef55d057f879236721a02acead6894c765116a736c4bbc47bc5dfaefc19579` (matches the platform's input record); local context SHA-256 `ba7becd6…` (differs from the platform's because the local workspace also holds `extra:harness-ledgers`) |
| 5 | `python3 Evals/tools/hg_eval_release.py snapshot rubric` | `05_eval_release.txt` | ERROR, exit 2: `Eval package changed or incomplete: claude/skills/oe/SKILL.md; reinstall/rebuild the approved release`. The release check needs the sibling `claude/` folder, which the received package does not include |
| 6 | `hg_review_score.validate_score` on a probe record with the correct hashes | `06_hg_review_score_probe.txt` | ERROR: `sources must be an array`. A real record also needs evidence-linked `checks` that `EvidenceReader` resolves against the universe exports (absent) and the release binding of #5, so `rubric-score` cannot be saved locally. The merger uses `../tools/local_score.py`, which runs the same tally (`hg_rubric_qc.calculate`) without those two bindings |

Not run: `hg_rubric_qc.py` and `hg_rubric_checks.py` have no command-line entry point; they are libraries
used by the lint (#2), the scan (#3) and the scorer.
