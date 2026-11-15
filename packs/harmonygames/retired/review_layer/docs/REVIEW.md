# L1 reviews

> **Entry point: `docs/RUNBOOK.md` §3 (OC-52, 2026-10-09).** This file is the detail behind it, opened by section; where it asks for more, the runbook wins.

Someone else authored the task. We get everything they submitted (the prompt, seed SQL, Oracle
Events, rubrics, every form, the pre-check and six baseline trajectories, every eval report and the
verifier page) and we decide whether it meets QC V2. The evals have already checked some of it;
we check all of it again, fix what is wrong, score it, and write the feedback.

The agent runs the review as a pipeline, the same way it runs authoring: it makes the calls, writes
the SQL and the edits, and stops at every gate. The user runs what needs the platform (Explorer
pastes, redeploys, evals, rollouts, the verifier, form entry) and saves what comes back into the
slot the agent names. The skill is `.claude/skills/v2-review/SKILL.md`.

**`review/` holds the one current review**, the way `task/` holds the current task: no subfolder per
review. Finished reviews move to `Archive/review_<id>_<slug>/`. The reusable kit lives in `docs/`:
this runbook, the template `docs/templates/review/`, the lessons `docs/qc/QC_LESSONS.md` and the
council protocol `docs/REVIEW_COUNCIL.md`.

`Archive/review_L1_001/` is a historical review scored under the earlier QC spec; it is not
re-scored, and its arithmetic reruns with `review_verify Archive/review_L1_001 --qc v1`.
`Archive/review_L1_900_rehearsal-task005/` is the rehearsal on our own task 005.

## The standard

`docs/qc/QC_SPEC.md` is the platform's QC specification, V2 ("Last updated on Sep 28, 2026"),
converted in full and archived at `docs/qc/QC_Spec_Doc.html`: 30 sub-dimensions across Prompt,
Trajectory, Universe, Oracle Events and Rubrics, each option with the exact score it awards.

Read `docs/qc/DELTAS.md` once before the first review: where QC V2, the V2 guidelines and the Task
Quality Guide disagree. Two matter most here:

- **Up to two errored baseline runs are acceptable** at QC, where our authoring rule wants six.
- **"Today" is February 14, 2026** on the QC page (updated Oct 2, 2026) and in both guideline sources; the old February 28 is gone (OC-01).

**Read `docs/qc/QC_LESSONS.md` before scoring.** It records how auditors on this platform actually
ruled on 16 real submissions and a 22-task audit: rubric bands decide most outcomes; criteria are
judged on their own text, never by what the runs did; QC drops an invalid criterion and recomputes
the bands; every explicit ask and every enumerated instance needs a criterion; Oracle Events are
checked field by field; and the severity table that row 20's percentages count.

Score what the QC page says and name a guideline conflict in the justification rather than scoring
against it. **Our stricter house rules are for our own authoring and do not travel into the scoring
of someone else's submission**: no `--house-style` on `rubric_lint`, no 80% pre-check stop, no
booked-unit rules. **A review's fix work is our authoring, though, and follows the house difficulty
rules** (`docs/V2_MIGRATION.md` OC-46: several independent traps, planned before the first
baseline). Scoring the author's submission still follows QC V2 only.

## Starting a review

    python3 tools/new_review.py archive          # only if review/ still holds the previous review
    python3 tools/new_review.py start <slug> --task-id <the reviewed task's 24-character platform id>

`start` fills an empty `review/` from `docs/templates/review/` with that id (OC-107: ids never collide between
people; `--id L1_nnn` keeps the old numbering for a review that has one), the slug and the date; it refuses while
`review/` holds a review. `review/` is ignored by git; `archive` moves it to `Archive/review_<id>_<slug>/`, the
committed record. Then the
user pastes each artifact into its slot:

| Slot | What goes in it |
|---|---|
| `2_author_prompt.txt` | The prompt, verbatim, nothing else in the file |
| `3_author_seed.sql` | The seed SQL, verbatim: the file that gets re-injected, so no header of ours |
| `4_author_oracle_events.txt` | The Oracle Events, verbatim |
| `5_author_rubrics.json` | The rubric array as exported (`title`, `category`, `weight`, `justification`, `evidence`) |
| `6_author_forms.txt` | Every other form field, Forms A–J: replace each `[[PASTE]]` |
| `evidence/verifier_baseline_raw.txt` | The verifier results page, select-all |
| `evidence/runs/precheck/trajectory.json` | The pre-check trajectory |
| `evidence/runs/baseline/run1.json` … `run6.json` | The six baseline rollouts |
| `evidence/evals/<command>/run1.md` | Each eval report; `run2.md` onward for later ones |
| `not_provided.txt` (create it) | Any slot the author never produced, one `<path>  <reason>` per line |

    python3 tools/new_review.py status

shows every slot as EMPTY, FILLED, INVALID or NOT PROVIDED, with a one-line check: the seed's
SHA-256 against the declared one, the rubric count and points, the run blocks on the verifier page,
the events and model in each trajectory, and each eval's FINAL VERDICT line. It exits 1 until the
intake is complete.

The files we write:

| File | What |
|---|---|
| `0_STATUS.md` | The stage table, one log line per event, gate lines, open items |
| `1_intake.md` | Axes, persona, the author's claims against ours, the first read |
| `7_verifier.md` | The band arithmetic: A the author's baseline recomputed, B our rerun after a fix |
| `8_checks.md` | The eval audit, the universe checks, the trajectory read, and all 30 rows with evidence |
| `9_forms.txt` | What we type back into the task's forms (all-fail justifications, corrected fields) |
| `10_review.md` | The score and the feedback |
| `11_qc_review.txt` | The 30 QC V2 rows: option, score and justification each (generated from the spec) |
| `12_edits.txt` | Every change we made, with the replacement text and the reruns it needed |
| `13_fix_seed.sql` | Our additive SQL, only when the universe needs fixing |
| `entity_ledger.md` | Every fact in the prompt, Oracle Events and criteria against a saved row |
| `queries/` | Our read-only Explorer queries and their saved results |
| `evidence/ours/` | Our tool outputs, rerun evals, rerun trajectories and verifier page |

**Slots 2–6 and everything under `evidence/` except `ours/` are the task as submitted and are never
edited.** Corrections go in `12_edits.txt`.

## The review, stage by stage

> **2026-10-09:** R0 adds: run the team bot's `/prompt` on the author's original now (competency, persona and premise are hard gates), and record where the author's difficulty comes from and whether the fix removes it (OC-54). R3's row-shape sweep reads as QC row 17's visual bar (OC-56). R6 is one design (RUNBOOK §3; OC-53, OC-54, OC-55): a defect table, the universe fix, three or four traps from the bank placed by `trap_replay.py` on the author's six runs and the pre-check, one seed batch, both judges side by side, one fix batch; rulings a fix needs go in a seeded record (OC-59). The readings test and fixed rows 1/17 are not gates; `collect review`'s fixed-task problems are advisory until the tool follows OC-55. Gate: both judges positive on the fixed task, bands holding on our computation.

Each stage ends with a gate line in `0_STATUS.md` (`GATE R<n> <name>: PASS | FAIL | UNVERIFIED`,
the evidence, the next action). Do not go on past FAIL or UNVERIFIED.

**R0 Intake.** Paste every slot; run `status` and save its output to
`evidence/ours/tools/new_review_status.txt`; fill `1_intake.md`. Every form slot comes from the
platform screen (a copy or a screenshot under `evidence/intake/screenshots/`), never from a file the
author kept: QC judges what the platform holds. *Gate:* INTAKE COMPLETE.

**R1 Tool pass.** From the repo root, saving each output under `evidence/ours/tools/`:

    python3 tools/review_verify.py --self-test
    python3 tools/review_verify.py <folder>
    python3 tools/count_calls.py <folder>/evidence/runs/baseline --tier <normal|long>
    python3 tools/count_calls.py <folder>/evidence/runs/precheck --tier <normal|long>
    python3 tools/rubric_lint.py <folder>/5_author_rubrics.json --oe <folder>/4_author_oracle_events.txt --prompt <folder>/2_author_prompt.txt
    python3 tools/prompt_check.py <folder>/2_author_prompt.txt --sentences

`prompt_check --facts <folder>/entity_ledger.md` runs again at R3 once the ledger is filled. Fill
`1_intake.md` "Ours". *Gate:* every output saved; differences from the author's claims listed.

**R2 Eval audit.** Read every report whole. In `8_checks.md` part A: did each eval read the final
artifact; which claims bear on a QC row, and do they hold; what it marked PENDING; what it never
checks. A PASS with an unresolved required check is a NON-FAIL. Rows no eval covers are listed
there. A `/prompt` UGT 5 or Coherence 5 is never a clearance: it scored 5 on three tasks QC failed on
Unique Ground Truth, and an eval praising a "discoverable" or "genuine" source conflict has found a
row 1 and row 17 lead (`docs/qc/UGT_GUIDE.md`). *Gate:* every report audited; every gap has a planned check.

**R3 Universe check.** First find out whether the author's seed is in the environment (a seeded row
by ID, `_changelog`). If not, the user redeploys and injects `3_author_seed.sql` exactly as written
(see "Redeploy and reinject" below). Then read-only queries in `queries/`, kill conditions written
first: the persona row against Form B; every seeded block landed; ground truth derived by one query
with a control; uniqueness; persona visibility of every graded record; seeded rows against base data
(dates, names, counts, states). Five sweeps the author's evals never run:
- **Synthetic against narrative.** For every Snowflake or Confluence fact the task touches, search
  Slack (every conversation), Gmail and Docs by concept (game, country, network, month, amount) with
  a state word. A narrative claim that something ran, launched or was spent, against a table that is
  missing it or shows zero, is a contradiction, not silence. Then profile the table itself (installs
  against spend, gaps in the period): an inconsistency inside it fails row 17 on presence. The
  SYNTH specialist owns this (`docs/REVIEW_COUNCIL.md`).
- **Opposite claims.** Every graded absence ("never shipped", "no spend") and every graded status
  field, against a search for its opposite and the states of its children.
- **Reports that fit two items.** Every message the answer attaches to a ticket, PR or card,
  against every ticket, PR and card whose title or files match its words (`docs/qc/UGT_GUIDE.md`
  pattern 1).
- **Vendor and contract terms.** List every vendor, plan, price, term, renewal, date, status and app
  the seed states (a claims inventory) and check each against base mail, attachments and finance
  tables before row 17 is scored. Base contract terms can sit only in PDF invoices in
  `gmail_attachments`: query attachment text explicitly, not only subject and body, and deduplicate
  mailbox copies by Message-ID before any row limit, since copies of one email can fill the limit
  before older records are reached. L1_003 missed a base contract term and base billing this way
  (retro 2026-10-06 F2, E2).
- **Row shape and senders.** Every seeded column against three or more base rows of the same table
  (IDs and derived IDs, numbering, thread snippets, headers, JSON shapes, columns base always fills);
  every seeded human timestamp inside the sender's working hours in the sender's own time zone, never
  in dead hours; every seeded message in its sender's voice from base samples; every outside sender
  masked as base masks them (`PERSON_n_EMAIL` tokens) (retro F3, E2, E16).

Every fact goes in `entity_ledger.md`. *Gate:* `8_checks.md` part B filled, every result saved.

**R4 Trajectory read and verifier-fails audit.** Read the pre-check and all six runs. Then audit
every verifier decision (`docs/REVIEW_COUNCIL.md` "The verifier-fails audit"):
`python3 tools/qc_council.py fails <folder>` writes one cell per run and criterion (a shard per run),
and one FAILS specialist per run classifies every Fail as a genuine failure, a judge error, an overfit or ungrounded
criterion, or an environment error, and checks passes for underfit (a loose criterion or judge
accepting a wrong answer). Triage every all-fail row with V2-07 §11's questions before reading the
author's justification (AF). Every clause of an all-fail justification, the author's or ours, about
what runs searched, opened or got back is checked against the tool calls and results, and an
all-fail resting on a record no run opened needs proof the record was live at rollout time (a
timestamped read-back, a run that opened it, or a count the runs return; retro F20, F21). Take
row 14's call count and run the collapsed-run check. Then recompute the bands as QC will, with the
--flip and --drop lists `collect` derives from the audit.
`7_verifier.md` A and `8_checks.md` part C. *Gate:* no unclassified Fail cell, underfit coverage met,
bands recomputed both ways, every all-fail diagnosed.

**R5 Score as submitted.** Runs as the QC council (`docs/REVIEW_COUNCIL.md`): `python3
tools/qc_council.py build <folder>`, then specialists, 30 isolated row agents, 5 section masters, the
chief's cross-section checks and a red team, until `qc_council.py collect <folder>` prints COUNCIL
COMPLETE. The council's final verdicts fill `8_checks.md` part D, row by row (the coverage matrix and the
per-criterion audit first, since rubric bands decide most outcomes), then `11_qc_review.txt`:
option label copied byte for byte, score, and a justification in the auditors' shape (failing
issues, non-failing issues, discussion; the count against the band; exact IDs). Fill part E with
what was considered and cleared. *Gate:* 30 rows scored; lowest noted.

**R6 Fix.** Every defect becomes an EDIT (or a FINDING if it cannot be changed) in `12_edits.txt`,
then the reruns its table names: rubric and Oracle Event fixes are re-graded; a seed or prompt fix
means redeploy, inject the author's SQL and then `13_fix_seed.sql` (on a fresh redeploy only, once
our fix re-keys rows: "Redeploy and reinject"), verify, rerun the affected evals, six fresh rollouts and the verifier
(`7_verifier.md` B). Fix everything first, then rerun once. Every eval advisory gets a line: fix it,
settle it by a live read, or decline it with a reason. An advisory that touches a QC row
(timestamps, ordering, numbering, ID formats, snippets and headers are row 17) is a fix item in the
current batch, never declined to keep a PASS (retro C9).
**The fix is our authoring.** A fix that changes difficulty follows the house difficulty rules
(OC-46): several independent traps planned before the first baseline, never one at a time, and
after a row 29 fail the odds of an unchanged rerun are computed before running it. L1_003 added
traps one at a time, and row 29 failed on every design until four were live (retro B1). Our fix seed
gets the R3 sweeps, the claims inventory and PLAYBOOK 8.1 on the full final state before its first
eval (retro B5, B6, E2), and a fresh row 17 agent scores every seed version before its eval pair
(retro E25).
A base-data inconsistency on a record the task uses (a thread's reply counters, a stale status) is
first reproduced by a query at the finest grain, then fixed with a guarded UPDATE in
`13_fix_seed.sql`, not left as a FINDING: the fixed task ships with no known issue (OC-41). A
synthetic row a narrative record contradicts is settled on the narrative side or kept out of the
task (OC-39), never by an UPDATE to the synthetic table (retro B7, E4).
**A row 1 failure is fixed in the prompt or the seed, never by a criterion or Oracle Event that
grades one reading** (`docs/qc/UGT_GUIDE.md`: the rubric and the Oracle Events are written after the
prompt and cannot make it unique). L1_002 added criteria 53–54 to grade our reading of a report that
fit two tickets, and QC failed the task on exactly that split. **Our own fixes get the same test**:
after every prompt or seed change, the last one included, the readings test runs on the fixed prompt
(`python3 tools/qc_council.py readings review`, then its `CHIEF.md`; `collect` requires
`evidence/ours/fix/6_ugt_readings.md` current with no OPEN row), and fresh row 1 and row 17 agents score the fixed artifacts
(`qc_council.py build review` writes their briefs under `council/briefs/rows_fixed/`), and
`collect` requires both at 5. Then `python3 tools/qc_council.py collect review` runs after the last
change, saved as `evidence/ours/tools/collect_<n>.txt` and cited in the gate line. There is no
exception for "no fact moved", and a seed change voids the readings file even when the tool still
reads it as current: L1_003 shipped its last two trap emails with no readings round, and `collect`
had not run since R5 (retro C1, C2). A fix that plants a competing record (a recollection, a summary)
needs the ranking in the prompt, or it is a new pattern 7 split.
**Before every pre-check and rollout batch**, read the platform task's prompt and Injection SQL
fields back and match their sha256 (with and without a trailing newline) against the last eval
inputs: rollouts take the prompt from the platform, not from the eval, and L1_003 ran a pre-check, a
`/hardness` and six baselines on a stale prompt (retro C6, F6). Then run the environment check
(every fix key present once, every deleted or re-keyed ID absent, exact per-table counts), saved
with `now()` and `max(_changelog.timestamp)`; that time must be earlier than every trajectory's
first event, or the batch is not graded (retro E18, B11).
*Gate:* every EDIT has its reruns done and saved, the fixed rows 1 and 17 score 5, `collect` passes
after the last change, and the fixed task holds its bands. If the user stops a gate round, the gate
is UNVERIFIED and names each unrun gate; the drafting agent never rules in its place (OC-38; retro
C4, F5).

**R7 Rating and feedback.** `10_review.md`. *Gate:* the user submits the QC rows, the forms in
`9_forms.txt`, the score and the feedback, and `10_review.md`'s edit, score and Submitted tables are
filled from what was submitted (retro F30).

## Redeploy and reinject

**Redeploy before reinject, reinject before any run.** A redeploy restores the base universe and
clears `_changelog` (`docs/PLATFORM_FACTS.md` P10), so the author's rows go with it, and every run
snapshots the universe at launch.

Reinjecting is a paste of `3_author_seed.sql` as the author wrote it, until our fix re-keys or
deletes the author's rows. From then on the author's file is never reinjected as written: on a
freshly redeployed environment only, paste it and then `13_fix_seed.sql` in order (or the one
combined file the evals saw), then run the R6 environment check. The author's cleanup deletes by
the author's IDs, so pasted over re-keyed fix rows it adds a second copy: L1_003 gained 136 rows,
and six baselines were void (retro E17). Two failure shapes:

- A **duplicate-key error** means the redeploy did not clear the last paste. Stop; do not change
  IDs to make it apply.
- A `pq:` **syntax error on SQL that is obviously valid** is usually the Query tab: it mangles `--`
  comments and inserts spaces inside keywords on long lines. Strip comment lines, keep the tokens
  byte-identical, paste again, and record the workaround in `evidence/ours/seed_paste_note.md`.

An author seed that does not reproduce on a fresh environment is itself a finding (V2-01 §5: the
SQL is the only record a reviewer gets).

## The rating

Our house rule (`docs/V2_MIGRATION.md` OC-32). The 30 QC rows are scored on the task **as
submitted** and filled in `11_qc_review.txt` exactly as the QC page awards them (a failing row stays
a 2 there). The task score then depends on **what it takes to fix the task**:

| Score | When |
|---|---|
| 5 | Every row 5 and nothing had to change |
| 4 | Every row 4 or 5, with minor changes made |
| 3 | Lowest row 3; **or** a row other than row 1 fails but every fix is a rubric, Oracle Event or form edit (re-grade only, no new baseline) |
| 2 | A fix needs the **prompt or the seed** changed: a new baseline, a redo of the task |
| 1 | Spam or near-spam only |

The QC page itself states no combining rule; the V2 guidelines say one failing row fails the task
(`docs/instructions/v2/11_qc_companion.md`), so a 3 given over a failing row rests on this house rule
and says so in `10_review.md`.

Shapes QC V2 builds in:

- **No option awards a 1.** Every fail option awards 2.
- **The only 4 on the page** is row 21's minor weight disagreement.
- **11 rows award 2 or 5 only**: 1, 7, 8, 9, 16, 23, 26, 27, 28, 29, 30.
- **6 rows cannot fail** (worst 3): 11, 12, 13, 15, 18, 19.

Option labels are copied, not retyped: `11_qc_review.txt` carries each row's options inline and
`docs/qc/OPTIONS.md` has all 94. The dashes are not uniform in the source (most labels use a hyphen,
the Universe rows an en dash) and both files keep that on purpose.

Keeping the spec current: `python3 tools/qc_spec_build.py --fetch` regenerates `docs/qc/` and
`docs/templates/review/11_qc_review.txt`; `--check` compares without writing. Never copy the forms over a
review folder that already has scores in it.

## The feedback

QC's layout (house, `docs/V2_MIGRATION.md` OC-47, which amends OC-32's 50–200-word box; the model is
`docs/audit/2026-10-04_ugt_council/inputs/task005_feedback.md`). The rating and the deciding issues
come first. Then one numbered section per QC dimension with an issue, most serious first, marked Fail
or Non-fail, each naming the artifact and the exact record, what the record shows and the fix. A row
29 fix asks for several independent traps, each missed by a different search (OC-46; retro F1: "add
a trap a run can miss on its own" was too weak). Then what held up, and a line for the next task. It
may say what we changed and where the task stands. Length follows the content, at least 50 words; a
clean task gets a plain "good job" with what held up. Still no internal file, folder or tool names, no
formatting beyond numbered sections, and no ID or figure the review folder does not hold.
`python3 tools/feedback_check.py <folder>` is the human verifier (the 50-word floor, internal names,
formatting, generated-text tells, and no ID or figure the review never held), then a fresh reader
reads the version that will be submitted, once (retro F28–F30). `10_review.md` has the full shape.

## Evidence

Every input and verdict is a file under `evidence/`, verbatim, the moment it lands
(`docs/PLAYBOOK.md` 2.6). On task 003 three passing reports were left in chat and rewritten from
memory later; they could not be certified word for word.
