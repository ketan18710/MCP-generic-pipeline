# How QC auditors actually apply the spec: lessons for a review

**Evidence, not rules.** Our standard stays `docs/qc/QC_SPEC.md` (QC V2) with the Task Quality Guide
(`docs/instructions/v2/12_*`) for severities. This file records how auditors on the same platform
ruled on real submissions, so a review can catch what they will catch. Sources are in
`/Users/ketan/Desktop/Personal/MCP_Eval_V3/` (another project on this platform, StarPM and
Brookfield universes, QC spec V3 of July 2026):

- `QC_Tasks/`: 16 real QC outcomes with the auditor's words: 4 true fails (dispute rejected),
  4 fails reversed on dispute, 4 non-fails, 4 passes, plus a digest of 13 score-3 tasks
  (`QC_Non_Fails/QC_Score3_Knowledge_Extract.md`).
- `Task_Audits/AUDIT_ANALYSIS.md`: a two-round audit of 22 tasks by 15 authors, 117 confirmed flags,
  with a failure-mode taxonomy (FM-01 to FM-15) and positive patterns (PP-01 to PP-12).
- `Docs/8_QC_Spec_Doc2.md`: the V3 spec with its "Rubric Quality Definitions" appendix, the text our
  V2 page points to ("Check the appendix in the spec") but never published (`docs/qc/DELTAS.md` §5).

Where a lesson changes a check, the check is in `docs/templates/review/8_checks.md` or `7_verifier.md`.

## 1. The rubric decides most outcomes

Rubric-quality bands (row 20) were a failing reason in 6 of the 8 failed tasks (the other two: a
prompt ruled impossible, and Too Easy once a criterion was fixed). The 22-task audit found the same:
"The pipeline authors good scenarios and then loses them in the translation to a gradable rubric
set." Prompts mostly passed; Oracle Events almost never produce a fail.

**Count like an auditor.** Tally each criterion once at its worst issue, show the arithmetic against
the author's criteria count, and say which band it crosses: "3/17 > 10%". Auditors write exactly
that line, and disputes are fought over the count.

## 2. Severity: which defect counts as what

The Task Quality Guide is the HarmonyGames authority; the V3 appendix fills in definitions. Where they
differ, score by the TQG and fix to the stricter reading.

| Defect | TQG (V2, HarmonyGames) | V3 appendix (Jul 16) | How auditors applied it |
|---|---|---|---|
| Missing Outcome criterion for an explicit ask | "check no other criterion covers it" | **Major**, one per missing criterion | Major, every time |
| Incorrect: contradicts the universe or the prompt | "usually serious" | **Major** | Major |
| Unauthorized: grades something not asked | "usually real" | Major (under Incorrect) | Major |
| Not self-contained | "mostly Moderate" | Major | — |
| Non-atomic | "often not a real issue; check the prompt" | Major (bundling allowed for one record or one tool output; separate sends must be split) | flagged Major in a score-3 task |
| Overly specific: rejects a valid answer | "usually Moderate" | **Moderate** (was Minor before Jul 16) | counted as Minor in one fail (2 of 8 criteria, over 20%) |
| Duplicate or overlapping | Moderate | Moderate | Moderate |
| Overly broad: accepts a wrong answer | "usually Moderate" | **Minor** (was Moderate before Jul 16) | counted as Moderate in two fails, both reversed on dispute |
| Incorrectly labelled category (Process vs Outcome) | — | Moderate | flagged in score-3 tasks |
| Wording error or typo that would not change the grade | — | non-failing | non-failing |

The TQG adds the calibration test: "would it make a careful grader fail a correct answer, or pass a
wrong one? If neither, it is a minor issue at most."

## 3. Rulings worth knowing before scoring

Each is a real auditor or final-QC ruling.

1. **Criteria are judged independently of the runs.** A criterion required email where the prompt
   said "send Daniel a rundown"; the author showed all six runs emailed. Final QC: "Whether the
   models take an action or not does not affect how QC assesses this criteria, as it is assessed
   independent of the runs." Two such criteria out of 8 failed the task. Never defend a criterion
   with what the runs happened to do.
2. **An unspecified channel is a Minor clarity issue in the prompt, and a criterion that picks one
   channel is overly specific.** The TQG says the same (line 122). Check every delivery verb.
3. **QC recomputes the bands after fixing an invalid criterion.** "[Fail - Too Easy] 3 runs pass
   when criteria 12 above is fixed." Our bands are only safe if they hold with every invalid
   criterion dropped and every judge error reversed: `review_verify --drop N --flip RUN:N`.
4. **"Everything assigned to me" means every instance is gradable.** Five unlisted reconciliations
   were five missing criteria: "There isn't a rule about spot checks… they are all independently
   missing." V2's guidelines do allow a sample plus a count criterion for repeated items (TQG,
   "Missing coverage"), so the sample must come with the count, and the count must be exact.
5. **A requested conclusion needs a criterion on the conclusion,** not just on the facts behind it:
   "the explicit ask is for the conclusion, the current rubric accounts for the evidence."
6. **What goes into a deliverable is a separate outcome from the final response.** Criteria on the
   reply to the user do not cover the contents of the email the prompt asked for.
7. **Where-to-look is not a requirement; what-to-report is.** "Go through the GL, the exceptions…"
   did not require an exceptions criterion, because the report-back list did not ask for it.
8. **A "whether X" criterion is overly broad unless another criterion pins the right answer.** The
   fail was reversed only because each one had a paired correctness criterion.
9. **Oracle Events are checked against the database field by field.** "The CB states in OE1: state
   submitted, but the state is in_progress." The criterion built on that OE inherited the error.
   A literal whose only source is an Oracle Event is a defect (audit FM-02).
10. **Contrary evidence anywhere in the universe is a risk, even where the persona cannot read it.**
    An auditor failed criteria on two emails the persona could not access. Final QC called the
    access argument "fair" and upheld the fail on other grounds. Search the whole universe for a
    record that contradicts the graded answer, not only the persona's view. It raises risk; it
    never clears a fork the visible records leave open (`docs/qc/UGT_GUIDE.md`: a reading is
    reasonable when the prompt and the records the persona can see support it).
11. **Auditors misread the universe too.** One fail was reversed because the auditor could not find
    records that were there. Cite exact IDs in every justification so the next reader can check in
    one query.
12. **A prompt the data cannot fully answer can survive** if the ask is fulfilable at the
    professional level and the criteria grade that ("stage it for review"), not a figure the data
    does not hold.

## 4. Failure modes from the 22-task audit, as review checks

| Mode | What to check |
|---|---|
| FM-01 ungraded instance | Two instances of the same kind, one graded and one not. Build the coverage matrix. |
| FM-02 OE as source of truth | Every literal in a criterion traces to the prompt or a universe row, never only to an Oracle Event. |
| FM-03 existence without content | Every write criterion ("sends", "creates") has a content criterion for what the prompt asked it to contain. |
| FM-04 ungrounded qualifier | "(or similar)", "approximately", "at least one" against a prompt that says every or each; the same figure graded Pass and Fail in different runs. |
| FM-05 two authorities | Two records that both read as the authority for one graded fact and disagree, with nothing naming a winner: a UGT and coherence risk. QC's own guide (`docs/qc/UGT_GUIDE.md`) lists ten such splits from 23 failed tasks, three of them ours: deck-only publishers counted as "talked to" (task 006), a store log against a later memory (task 005), one report fitting two tickets (the L1_002 review scored it 5). |
| FM-16 synthetic against narrative | A Snowflake or Confluence figure that a Slack, Gmail or Docs record contradicts (no NZ row against "live in NZ"; zero spend against "cpi was 3x"). Row 17 fails on presence and row 1 fails if a graded answer rests on either source. Task 005; our rehearsal scored it a Minor 3. |
| FM-06 over-strict lock-in | One of several correct destinations, values or phrasings pinned. |
| FM-07 judge inconsistency | Same behaviour, different decision across runs; a justification that argues Pass under a Fail. |
| FM-08 all-fail misread | An all-fail certified as difficulty when the criterion is unsatisfiable or a valid alternative path fails it. Open the record the agent cited before calling it a legitimate fail. |
| FM-09 ungrounded literal | A required value no record stores or no tool returns. |
| FM-10 injection integrity | Seeded rows the persona cannot reach, orphaned references, base rows mutated into an inconsistent state. Updating a base row is allowed (P89) when the universe is consistent afterwards: check the changed row against every record that refers to it, as for a new seed. |
| FM-11 no SQL of record | The submitted seed does not reproduce the universe (we check the digest and reinject). |
| FM-13 tool-capability verb | A verb no tool can do (a "send" where only drafts exist). |
| FM-14 record coherence drift | Dates, duplicates and naming conventions that make injected rows look machine-made. |

## 5. What made a pass defensible

- **One authoritative source per graded fact, stated in the record's own text** (PP-01).
- **Difficulty from discovery depth, not interpretive latitude** (PP-02): the hard fact is hidden,
  not ambiguous.
- **Every existence criterion paired with content criteria in the same artifact** (PP-03).
- **One criterion per instance, and a symmetry sweep** before shipping (PP-04).
- **Decision rules supplied in the prompt or an authoritative record close every fork** (PP-05).
- **Report a designed conflict, do not adjudicate it,** with a general criterion ("reports the
  conflict") paired with a specific one ("names the right ticket") (PP-09). Only where the prompt
  asks for conflicts to be reported or ranks the sources; otherwise "names the right ticket" is the
  rubric picking a reading, which fails Unique Ground Truth (`docs/qc/UGT_GUIDE.md`, "Do not rely on
  a later rubric or oracle to pick the reading").
- **A visible rejection trail:** the candidates considered and cleared, with evidence, is what
  makes a 5 defensible rather than lazy (PP-10).

## 6. How auditors write it up

Every QC verdict in the set uses one shape:

```
Failing issues:
- [<exact option label>] <criterion or artifact>: <what is wrong, with the record that shows it>.
  <count against the band, e.g. 3/17 > 10%>
Non-failing issues:
- [<exact option label>] <one line each>
Discussion:
<one or two lines, or "No other issues with this task.">
```

`11_qc_review.txt` justifications follow it. The score the platform shows is computed from the
selected error categories (two auditors wrote "I disagree with the automatic audit score"), which is
another reason the label must be the exact one.
