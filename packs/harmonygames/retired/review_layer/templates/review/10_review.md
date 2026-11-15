# 10_review: the score and the feedback

Filled last (R7), from this folder's evidence, never from memory. `11_qc_review.txt` sets the
number; this file explains it.

## Score

The rule (house, `docs/V2_MIGRATION.md` OC-32):

1. Score all 30 QC rows on the task **as submitted**, before our fixes, exactly as the QC page
   awards them (`11_qc_review.txt`; a failing row stays a 2 there).
2. The task score follows **what it takes to fix the task** (`12_edits.txt`):

| Score | Meaning |
|---|---|
| 5 | Perfect. Every row 5 and nothing had to change. |
| 4 | Every row 4 or 5, with minor changes made. |
| 3 | The lowest row is a 3, **or** a row fails but every fix is a rubric, Oracle Event or form edit (re-grade only, no new baseline). |
| 2 | A fix needs the prompt or the seed changed: a new baseline, a redo of the task. |
| 1 | Spam or near-spam only. No QC option awards 1. |

| Field | Value |
|---|---|
| Lowest QC row score (`11_qc_review.txt`) | |
| Fix needs the prompt or seed? (`12_edits.txt`) | |
| At row(s) | |
| EDIT blocks in `12_edits.txt` | |
| FINDING blocks (defects left alone) | |
| **Score** | |

One line on why this score and not the one above or below:

## What we changed

One row per EDIT block in `12_edits.txt`. An empty table is what a 5 looks like.

| Edit | Artifact | What was wrong | QC row | Reruns it needed | Done? |
|---|---|---|---|---|---|
| | | | | | |

## Defects found but not changed

The FINDING blocks in `12_edits.txt`. They count toward the score.

| Finding | Artifact | What is wrong | QC row | Why not changed |
|---|---|---|---|---|
| | | | | |

## Feedback

QC's layout (house, `docs/V2_MIGRATION.md` OC-47, which amends OC-32), written the way you would
say it to the author across a desk; the model is the QC feedback we received on task 005
(`docs/audit/2026-10-04_ugt_council/inputs/task005_feedback.md`). Length follows the content, at
least 50 words. It may say what we changed and where the task stands; it never names an internal
file, folder or tool, and the tables above stay in this file.

**When there are issues.** In this order:
1. The rating and the deciding issues: the score, the QC rows that fail, and which of them set it.
2. One numbered section per QC dimension with an issue, most serious first, opening with the
   dimension's name and Fail or Non-fail ("1. Unique Ground Truth (Fail)."), then in plain
   sentences:
   - the artifact and the exact thing, by name (criterion number and its words, the prompt phrase,
     the record by its ID, channel or ticket, the Oracle Event number);
   - what the record actually shows, so the author can check it in one look;
   - "Fix:" and what to do instead. A row 29 fix asks for several independent traps, each missed
     by a different search, not one more trap (OC-46).
   Stop when the remaining issues would not change what the author does next.
3. What held up: what reproduced or passed under checking.
4. If we fixed the task: what was kept, what we changed and where the task stands now.
5. For the next task: one line.

**When there are none.** Say so plainly and say good job, with one or two specific things that
held up under checking (the derivation reproduced, every criterion grounded, the bands hold with
nothing dropped). Still at least 50 words, so it reads as a real review rather than a stamp.

**Style.**
- Concrete over general: "criterion 9 wants 14 tickets, but ENG-2210 was closed on Feb 3, so the
  open count is 13" rather than "some counts are off".
- Flat, declarative sentences, one point each. No formatting beyond the numbered sections: no
  headings, tables, bold or code; no long dashes or arrows; no "Overall,", no restating the task, no
  hedging on things we verified.
- Only what we checked. If something was out of reach, leave it out rather than guess.

**Human verifier, before pasting:**

    python3 tools/feedback_check.py {{REVIEW_DIR}}

It fails under 50 words, on internal file, folder or tool names, on formatting, and on any ID,
email, channel, amount or date that appears nowhere in this folder; it warns on generated-text tells
and very long sentences. Then a fresh reader who has not seen the review (a new chat or subagent,
given only the feedback, the prompt and the rubric) reads the version that will be submitted, once:
is every point checkable and actionable, and does it sound like a colleague wrote it? Fix, re-run,
paste.

Also check: every claim traces to a row in `8_checks.md` or a block in `12_edits.txt`, and the
score in the first sentence matches the table above.

---8<--- FEEDBACK ---8<---

---8<--- END FEEDBACK ---8<---

## Submitted

| Field | Value |
|---|---|
| Date | |
| Score submitted | |
| QC rows submitted (`11_qc_review.txt`) | |
