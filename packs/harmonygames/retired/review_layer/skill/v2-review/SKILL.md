---
name: v2-review
description: Runs an L1 review of another author's HarmonyGames (Original Conference) Spec V2 task as a pipeline (intake, tool pass, eval audit, universe check, trajectory read, QC V2 scoring, fixes with reruns, score and feedback), stopping at every gate. Use when the user wants to start or continue a review, brings a task to review (forms, trajectories, eval reports, verifier page), names a review stage such as "score it" or "write the feedback", or asks to set up a review folder.
---

# v2-review: review someone else's V2 task

One file serves Claude Code and Cursor (`.claude/skills/v2-review/`). Edit only this copy.

`docs/REVIEW.md` is the detail behind `docs/RUNBOOK.md` §3; open it by section. The standard is
`docs/qc/QC_SPEC.md` (QC V2), with `docs/qc/DELTAS.md` for conflicts. Read `docs/qc/QC_LESSONS.md`
before R4: how auditors actually rule, and the severity table for row 20. `AGENTS.md` still binds:
the never-use list (section 1), save-then-analyse and verify-against-the-Explorer (section 4).
Our house authoring rules do not travel into scoring the submission, but a review's fix work follows
the house difficulty rules (OC-46, OC-54; docs/REVIEW.md "The standard").

**Read `docs/RUNBOOK.md` sections 1 and 3 first (OC-52).** They govern where they are shorter than
this skill or REVIEW.md. In short:
- **R0:** run the portal `/prompt` on the author's original (competency, persona and premise are
  hard gates; the portal review is the QC check, no separate team bot, OC-81), and find where the
  author's difficulty comes from and whether the fix removes it.
- **R6 is one design:** one table of every defect; the universe fix to QC row 17's visual bar (OC-56);
  three or four replacement traps from the mechanism bank, placed by `tools/trap_replay.py` on the
  author's six trajectories before seeding (OC-54); each portal eval with its same-chat follow-up, and
  handed over only after `local_gate_check.py review --cmd <cmd> --file <fixed artifact>` PASS (OC-91);
  one fix batch.
- **Never paste eval-written text** (OC-57).

OC-32's full fix stands.

## 1. Find the review and its stage

1. The current review lives in `review/` (one review at a time, like `task/`). If it is empty:
   `python3 tools/new_review.py start <slug>`; if it holds a finished review, `new_review.py
   archive` first. Then tell the user which slots to paste (docs/REVIEW.md "Starting a review").
2. Read the folder's `0_STATUS.md`: the stage table and the last `GATE` line.
3. If the user names a stage, confirm the earlier gates show PASS; if one does not, say which and
   ask before skipping it.

## 2. Roles

- **Agent**: every judgement and decision; SQL from `docs/query_library/` (placeholders filled,
  paste rules run, `--` comments stripped); tool runs; `8_checks.md`, `entity_ledger.md`,
  `7_verifier.md`, `11_qc_review.txt`, `12_edits.txt`, `13_fix_seed.sql`, `9_forms.txt`, the score
  and the feedback draft in `10_review.md`.
- **User**: platform actions only. Explorer pastes, redeploys, eval commands, rollouts, the
  verifier, form entry, submission. For each, say where it goes and name the exact path its output
  must be saved to (create the empty file). SQL and sandbox prompts go out as a hand-off table,
  never inline in chat (OC-90). It has one row per file (`#`, file link, link to the empty
  `<name>.result.json`, sha256, bytes, what it answers) and one line linking the kill-conditions
  README; `tools/handoff_table.py` prints it after `ql_check.py --run` passes. Combine SQL into the
  fewest pastes. Then wait.

Save every returned result to its path before reading it. Never retype a result into an evidence
file.

## 3. Work the stage

Copy the stage from RUNBOOK §3 (detail: docs/REVIEW.md "The review, stage by stage") into a to-do
list and work it in order. Save each tool output under `evidence/ours/tools/`. Points that are easy to miss:

- **R0**: `status` must print INTAKE COMPLETE. A trajectory slot left empty reads as zero calls in
  `count_calls`.
- **R2**: an eval only saw what was pasted into it. Check it reviewed the final artifact (byte
  compare), re-check each claim that bears on a QC row, and treat PENDING as unresolved.
- **R3**: before querying seeded rows, confirm the author's seed is in the environment; if not,
  the user redeploys and reinjects `3_author_seed.sql` unchanged. Write each query's kill condition
  in `queries/README.md` before the result exists.
- **R3**: search the whole universe for a record that argues a different answer, not only the
  persona's view; auditors use god-mode evidence. Five sweeps (docs/REVIEW.md R3): synthetic
  against narrative (the SYNTH specialist; a missing or zero Snowflake row against a Slack claim is a
  contradiction), the opposite of every graded absence, every ticket a report could attach to,
  vendor and contract terms (attachments queried explicitly), and the QC row 17 visual check of the
  touched artifacts with senders' hours and voice (RUNBOOK rule 5).
- **Row 1** builds QC's Reading A/B table (`docs/qc/UGT_GUIDE.md`); a 5 needs a quoted killer for
  every differing row. "Later", "more specific" and "the rubric picks it" are never killers, and an
  eval's UGT 5 is never a clearance.
- **R4**: the verifier-fails audit is mandatory. `python3 tools/qc_council.py fails <folder>`, then
  the FAILS specialist classifies every Fail cell (LEGIT, JUDGE_ERROR, OVERFIT, UNGROUNDED, ENV,
  EXCLUDED) and checks passes for underfit (CORRECT_PASS, FALSE_PASS) against the trajectories.
  `collect` blocks until it is complete and derives the --flip/--drop lists; recompute the bands with
  them, since QC drops invalid criteria and fails a task that turns Too Easy. Diagnose all-fails
  before reading the author's justification.
- **QC council** (R2 to R5, R7): `python3 tools/qc_council.py build <folder>`, then follow
  `<folder>/council/CHIEF.md` and `docs/REVIEW_COUNCIL.md`. Spawn each subagent fresh with only its
  brief; never give a row agent another row's verdict. `qc_council.py collect` must print COUNCIL
  COMPLETE before 11_qc_review.txt is written.
- **R5**: score as submitted. Build the coverage matrix and run the per-criterion audit in
  `8_checks.md` D first. Judge every criterion on its own text, never by what the runs did. Copy
  option labels byte for byte; write justifications in the auditors' shape with the count against
  the band and exact IDs. Where the QC page and a guideline disagree, score the page and name the
  conflict.
- **R6** (RUNBOOK §3; one design): (a) one table of every defect, from the evals' follow-up lists
  and our sweeps, before any edit; (b) the universe fix to the row 17 visual bar (OC-56); (c) three
  or four replacement traps from the bank (RUNBOOK §4), placed by `trap_replay.py` on the author's
  six runs and the pre-check before any seed is pasted (OC-54); (d) one seed batch, then the portal
  evals (the QC check, OC-81), follow-ups, one fix batch written by us (OC-57);
  (e) pre-check, one baseline batch, verifier, bands. An UPDATE or DELETE to an author or base row
  carries a guard on its old value. A row 1 failure is fixed in the seed (a seeded ruling, OC-59),
  never by a criterion. Before every pre-check and batch, read the platform fields back and run the
  timestamped environment check; once the fix re-keys rows, never reinject the author's file as
  written (docs/REVIEW.md "Redeploy and reinject"). The readings test and fixed rows 1/17 are not
  gates (OC-55); `collect review`'s fixed-task problems are advisory until the tool follows it.
- **R7**: QC rows as the page awards them; task score per docs/REVIEW.md "The rating": a failing row
  other than row 1 scores 3 when every fix is a rubric, Oracle Event or form edit, 2 when the prompt or seed must change,
  capped at 4 if `12_edits.txt` has any EDIT, 1 only for spam. Draft
  the feedback to `10_review.md` in QC's layout (OC-47; docs/REVIEW.md "The feedback"): the rating
  and deciding issues first; one numbered section per QC dimension, Fail or Non-fail, with the exact
  record and the fix (a row 29 fix asks for several independent traps, OC-46); what held up; a line
  for the next task. It may say what we changed and where the task stands; length follows the
  content, at least 50 words; "good job" when clean. Run `python3 tools/feedback_check.py <folder>`
  until it passes, then have a fresh subagent that has not seen the review read the version that
  will be submitted, with only the prompt and rubric beside it, and act on what it flags.

**Never again: what our reviews missed, by stage** (each is a REVIEW.md or council rule; the Owen
review rows come from `docs/retro/2026-10-06_owen_review_retro.md`):

| Stage | Check | From |
|---|---|---|
| R0 | Forms from the platform screen, not the author's files | tasks 005, 006 feedback |
| R2 | An eval's UGT 5 or Coherence 5 is a second opinion; "discoverable conflict" is a lead | task 005 |
| R3 | SYNTH: synthetic tables against Slack, Gmail and Docs, by concept; each table profiled on its own | task 005 rehearsal |
| R3 | Opposite-claim sweep; every ticket a report could attach to; base thread counters recounted | L1_002, task 006 |
| R3 | Every query result saved before it is read; an empty result blocks `collect` | Owen review |
| R3 | Claims inventory: every price, term, date, status and app the seed states, against base, before row 17 is scored; Gmail attachments queried too, mailbox copies deduplicated by Message-ID before any row limit | Owen review |
| R3 | Seeded human actions inside the sender's local working hours; seeded records to the row 17 visual bar (dates, names, references, visible counts, statuses, IDs in the service's visible scheme); sender voice and outside-sender masking as base; hidden plumbing only when a judge names it (OC-56) | Owen review, L1_004 |
| R4 | A run that flags a conflict gets a WATCH line; an OPEN one blocks `collect` | task 005 rehearsal |
| R4 | Every all-fail clause about searches checked against the tool results; a record no run opened proven live at rollout time | Owen review |
| R5 | Row 1: Reading A/B table, a killer per differing row; row 17 counted one by one | L1_002, task 005 rehearsal |
| R5 | Row 20: a title that does not state the answer is overly broad | task 006 |
| R5 | Row 20 tallied on the Oct 4 guide's table (OC-43); a label change updates `8_checks.md` D and the verdict file too | Owen review |
| R0 | The portal `/prompt` on the author's original (OC-81); where the author's difficulty comes from and whether the fix removes it | L1_004 (competency at hour 51; 66% became 100%) |
| R6 | Fix difficulty: three or four traps from the bank, replayed on the author's runs before seeding, never one at a time (OC-46, OC-54) | Owen review, L1_004 |
| R6 | Before each pre-check and batch: the platform prompt and SQL fields read back and hashed against the eval inputs; a timestamped clean-environment check; never the author's file over fix blocks | Owen review |
| R6 | `/hardness` Scope: the graded session ID is the pre-check's before Form F cites it | Owen review |
| R6 | Weights and cascades re-audited after every universe change; verdict rows stay one per item and name the limit by its role (OC-45) | Owen review |
| R6 | No `"` in criterion fields; mailto links stripped from verifier titles, in a copy, before `review_verify` | Owen review |
| R6 | The time estimate from saved volumes at PLAYBOOK 6.3 rates, checked against the author's own, at most 1,800 characters | Owen review |
| R6 | Never paste a criterion, Oracle Event or prompt an eval chat wrote (OC-57); the portal review is the one QC check (OC-81) | L1_004 (v8 to v14) |
| R7 | A row 29 fix asks for several independent traps, not one more (OC-46) | Owen review |
| R7 | The cold reader reads the version actually submitted; `10_review.md`'s edit, score and Submitted tables are filled | Owen review |

## 4. Stop at every gate

At the end of each stage, append to `0_STATUS.md`, update its NOW line and stage table, and stop
for the user:

```
GATE R<n> <name>: PASS | FAIL | UNVERIFIED
evidence: <file path(s)>
next: <one concrete action, and who does it>
```

On FAIL or UNVERIFIED, the next action is the fix or the measurement, not the next stage.

Example:

```
GATE R3 universe check: FAIL
evidence: review/queries/q04_uniqueness.result.json (two Kwalee threads answer Q2)
next: agent records the UGT defect in 8_checks.md row 1 and drafts the fix SQL at R6; user does nothing yet
```
