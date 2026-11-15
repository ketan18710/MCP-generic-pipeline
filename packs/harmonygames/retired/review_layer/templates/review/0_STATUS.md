# 0_STATUS: review {{REVIEW_ID}} ({{SLUG}})

NOW line at the top: where we are, what we are waiting on, what happens next. The stage table
below it, then one log in time order that is never rewritten, then open items. The stages and
gates are `docs/RUNBOOK.md` §3 (detail: `docs/REVIEW.md` "The review, stage by stage"). Each log entry
that closes a stage notes its hours, eval runs per command and rounds (RUNBOOK §6).

NOW: R0 intake · waiting on: user (paste the author's files) · next: `python3 tools/new_review.py status {{REVIEW_DIR}}`

## Stages

| Stage | What | Who | State | Gate evidence |
|---|---|---|---|---|
| R0 | Intake: every slot pasted, or listed in `not_provided.txt`; the portal `/prompt` on the author's original (the QC check, OC-81); where the author's difficulty comes from and whether the fix removes it | user pastes and runs `/prompt`; agent runs `status` | not started | `new_review.py status` prints INTAKE COMPLETE; `evidence/ours/evals/` |
| R1 | Tool pass: `prompt_check`, `rubric_lint`, `count_calls`, `review_verify` | agent | not started | `evidence/ours/tools/*.txt` |
| R2 | Eval audit: every report read, its claims re-checked, its gaps listed | agent | not started | `8_checks.md` part A |
| R3 | Universe check: redeploy and reinject if needed, then read-only Explorer queries | agent writes SQL; user pastes | not started | `queries/`, `entity_ledger.md`, `8_checks.md` part B |
| R4 | Trajectory read: verifier judgments against the runs, all-fail triage, row 14 | agent | not started | `7_verifier.md` A, `8_checks.md` part C |
| R5 | Score the 30 QC rows on the task **as submitted** | agent | not started | `11_qc_review.txt` |
| R6 | Fix as one design: defect table, universe fix (row 17 bar), three or four traps from the bank replayed on the author's runs, one seed batch, the portal evals with their same-chat follow-ups, one fix batch, pre-check, one baseline batch | agent decides and drafts under the review's recorded mode; user runs on the platform | not started | `12_edits.txt`, `13_fix_seed.sql`, `evidence/ours/fix/trap_plan.md`, `7_verifier.md` B |
| R7 | Rating and feedback | agent drafts; user submits | not started | `10_review.md` |

Gate line, appended to the log at every stage end:

```
GATE R<n> <name>: PASS | FAIL | UNVERIFIED
evidence: <file path(s)>
next: <one concrete action, and who does it>
```

## Log

<!-- `<YYYY-MM-DDTHH:MMZ> · <type> · <text>`, one line per entry, time-ordered.
     type ∈ intake, tool, eval, query, redeploy, seed, run, verifier, defect, edit, decision, gate.
     defect: what is wrong, which artifact, which QC row, and whether we changed it.
     seed: whose SQL went in (author's, ours), and whether it applied cleanly. -->

- {{DATE}} · intake · folder created from docs/templates/review

## Open items

-
