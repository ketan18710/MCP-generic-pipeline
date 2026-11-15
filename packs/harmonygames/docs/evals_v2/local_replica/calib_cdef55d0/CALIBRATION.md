# Calibration: local /rubric replica vs the platform, rubric cdef55d0 (task 007)

Run 2026-10-11. Rubric `09_Rubrics.json`, 28 rows, SHA-256 `cdef55d057f879236721a02acead6894c765116a736c4bbc47bc5dfaefc19579`.
Answer key (read only by the coordinator, after the local report was written):
`docs/evals_v2/received_2026-10-11/report_3_rubric_cdef55d0_pasted.md` (the platform's FULL report plus its
"Addendum: Deep Check"; `task_inputs/rubric_deep_check.md` is the same text as the addendum). The platform's
confirmed list is the addendum's: 12 Major (R2, R3, R16, R22, R23–R27, M1–M3), 5 Moderate (R4, R11, R20, R28 and
overlap group G1 = R9/R10), weights R1 3→1 and R12 3→5. Machine-readable comparison: `comparison.json`.

## Result

| | Platform | Local replica |
|---|---|---|
| Verdict | FAIL | **FAIL** (match) |
| Score | 1 | 2 |
| Execution status | COMPLETE | PARTIAL (facts the local evidence cannot settle) |
| Tally | 12 Major, 5 Moderate | 10 Major, 1 Moderate |
| Criteria Weights | 4 (R1, R12 one level off) | 5 (no change) |
| Coverage ratio | 31/34 | 28/31 |

- **Recall: 7 of 16 platform findings confirmed exactly (44%); 8 of 16 (50%) counting R22, which the local run
  confirmed on the same row at the same severity but as `overly_specific` rather than `not_self_contained`.**
  Counted in scored units (17 numerator entries plus 2 weight rows), recall is 10/19 strict (53%), 11/19 lenient (58%).
- **Detection is higher than confirmation: 12 of 16 (75%) were raised by at least one local reviewer**, as a finding
  or an UNSURE line, on the same row and defect. Four were lost between detection and the final list (C-1, C-2,
  C-4, C-5), four were never raised (C-7, C-8, C-9, C-13).
- **Precision: 7 of 7 local confirmed findings sit on platform-confirmed rows (100%), 6 of 7 with the same issue
  type (86%). No false alarms.** The one type difference (R22 `overly_specific`) was confirmed in the platform's
  own first report (R1-DR3) and moved to GRAY G-2 only by its deep-check addendum.
- **The score differs by one inside the FAIL band.** The tally helper accepts 1 or 2 for a failing Overall Quality;
  the platform chose 1 with 17 numerator entries out of 28 rows, the local merger chose 2 with 11.

## Every platform finding

| Platform | Row(s) | Platform type | Local result | Match |
|---|---|---|---|---|
| C-1 | R1 | weight 3→1 | F3 raised it; the merger rejected it, arguing the name joins two Slack records (QC C19, comparison) | miss |
| C-2 | R2 | not_self_contained, Major | F1, F2 and F3 all raised it as UNSURE ("while it writes" is a time window, the justification a purpose test); filed under Worth a look | miss |
| C-3 | R3 | not_self_contained, Major | local C-4, raised by F3 and R6 | exact |
| C-4 | R4 | overly_broad, Moderate | F1 and F2 UNSURE on the closed status vocabulary only; statuses for Martin's other posts never considered | miss |
| C-5 (G1) | R9, R10 | overlap group, Moderate | R7 raised non_atomic; the merger rejected it under `same_tool_output` (the platform's addendum used the same rule) but did not then apply the cascade rule; F1 and R4 ruled "shared root cause, no group" | miss |
| C-6 | R11 | overly_broad, Moderate | local C-7, raised by R5 | exact |
| C-7 | R12 | weight 3→5 | not raised; R4 judged every weight correct | miss |
| C-8 | R16 | non_atomic, Major | not raised: R7 ruled "every fireball" one fact (one `DealDamage` path); F2's `overly_specific` call was rejected, as the platform's addendum also did (GRAY G-1) | miss |
| C-9 | R20 | overly_broad, Moderate | not raised | miss |
| C-10 | R22 | not_self_contained, Major | local C-5 `overly_specific`, Major (R1; F1 UNSURE U4) | partial |
| C-11 | R23–R26 | not_self_contained, Major ×4 | local C-6, raised by R6 | exact |
| C-12 | R27 | not_self_contained, Major | local C-6, raised by R6 | exact |
| C-13 | R28 | overly_broad, Moderate | not raised for R28 (F1 U8 and F2 noted the empty-run pass on R23–R27 only) | miss |
| M1 | set | missing_coverage, Major | local C-1, raised by F1 and F2 | exact |
| M2 | set | missing_coverage, Major | local C-2, raised by F2 and F3 (repository writes; other-service copies not named) | exact |
| M3 | set | missing_coverage, Major | local C-3, raised by R3 | exact |

Who found the matches: F1 alone found 1 of 16 (M1), which mirrors the platform, whose own F1 record had no issues.
Every other match came from F2, F3 or a deep-recheck pass (R1, R3, R5, R6), so the full union is what produces recall.

## Local findings the platform did not have

None among the confirmed findings. The merger's rejections line up with the platform as follows:

| Local rejection | Platform's view |
|---|---|
| R7's R9/R10 non_atomic (rule: `same_tool_output`) | Same rule in the addendum, which then confirmed the overlap group G1; the local run stopped one step short |
| F2-3, R16 overly_specific | Confirmed in the first report, moved to GRAY G-1 by the addendum: consistent |
| R5's R21 overly_broad | Rejected on the same grounds (R5-DR1): consistent |
| R5's R25/R26 overly_broad (pass with no note) | Folded into C-11 as an "also overly_broad" clause on rows already Major: no tally effect |
| F3-3, R1 weight 3→1 | Confirmed (C-1): the local rejection cost a finding |

## Misses and their likely causes

1. **Defects parked as UNSURE, and UNSURE is never scored (C-2, C-4, part of C-5).** F1's UNSURE list names R2's
   scope, R4's status vocabulary, R9/R10's split and the overlap group, R22's file name, the repository-write gap and
   the no-note pass on R23–R26: most of the platform's list. It talked itself out of them ("implausible after Arthur's
   …", "treated as part of the location"), which the eval's anti-rationalization rule forbids. `rubric_flow_v2.md`
   sends UNSURE lines to "Worth a look", so nothing promoted them. The platform's own first report did the same with
   R2; only its addendum promoted it.
2. **Merger adjudication of atomicity exceptions and weights (C-1, C-5, and C-8 upstream).** The merger rejected F3's
   R1 weight on a judgment call (C18 "single source" against C19 "comparison"), which `rubric_flow_v2.md` step 4 does
   not allow ("disagreeing with another reviewer's judgment is not a reason to reject"). It correctly rejected R9/R10
   as non-atomic under `same_tool_output`, but did not ask the next question the addendum asked: do both rows embed
   the same first-win/later-win condition, so one error fails both (Local Override "Cascading failure")? R7 also
   treated R16's two fireballs as one result because they share `DealDamage`, where the platform counted two tool
   outputs (PlayerController.cs sets the combo fireball; RangedAttack.cs applies the damage).
3. **Breadth tests with empty or off-scope runs, made harder by missing decoy records (C-4, C-9, C-13, C-7).** No
   reviewer tried a run that never posts the note against the Process row (R28), a flag on a non-Daily-Puzzle bug
   against R20, or statuses for Martin's other posts against R4. The decoys the platform cited are not in any local
   source: Martin's posts 1769620436.477669, 1769691332.852169 and 1770043482.172669 and Robert's skill-discount bug
   1770352662.548969 are absent from the extract, the SQL and the cache (checked with `rg`). R12's weight depends on
   tracing the WinScreen prefab variant to BaseEndScreen, whose develop blobs are truncated locally, so the tracing
   depth was invisible.

## The old local judge setup

The harness never judged cdef55d0 itself (`versions.json`: `judged_by: []`). Its "dry run 6" (eight passes) judged
the immediate predecessor ff87cd02, which differs only in the R3, R12 and R20 titles and the R2/R3/R28
justifications. On the 13 platform findings whose rows kept their titles (all but C-3, C-7, C-9):

| Setup | Matched | Recall | Counter to the platform |
|---|---|---|---|
| Old: dry run 6 on ff87cd02 | R22 not self-contained (not taken by the author) | 1/13 (8%) | R21 overly broad (the platform rejected that exact claim); weights on R3 and R17 (the platform moved R1 and R12) |
| New: this replica on cdef55d0 | R11, R22 (partial), R23–R26, R27, M1, M2, M3 | 7/13 (54%; 6/13 strict) | none |

The comparison is across adjacent versions, so it is indicative only; the old dry run 5 had also predicted PASS 5
on 61230ced, two versions earlier.

## Cost

| Phase | Subagents | Wall time (IST) |
|---|---|---|
| Workspace, code checks, prompt generation (coordinator) | 0 | 14:38–14:46, about 8 min |
| F1, F2, F3 and R1–R7 in parallel | 10 | 14:45:57–15:10:33, 24.6 min (R passes 7–12 min; F2/F3 17–19 min; F1 24 min) |
| Merger | 1 | 15:10:33–15:30:49, 20.3 min |
| **Total** | **11** | **about 53 min** |

Not run, though the platform runs them: the fix check (R1–R7 once more on the candidate rubric's changed rows) and
the appended deep check. Token counts were not available to the coordinator.

## Limits of this calibration

- One rubric, one run: the recall figures have wide error bars, and each reviewer is a single sample.
- The local run has no universe export. It verifies against the SQL, the platform evaluator's own extract, the
  author's ledgers and the package's search cache; the platform read the full exports.
- The answer key itself moved between the platform report and its addendum (R2 added, R9/R10 changed type, R16 and
  R22 halves moved to GRAY). Against the pre-addendum report, recall is also 8 of 16.

## What would raise recall (not applied; each changes the replica away from the platform's flow)

1. Have the merger rule on every UNSURE line under the same accept-if-quoted test as findings, instead of filing them.
2. Add to the merger brief: when a non_atomic finding is rejected under `same_tool_output`, test the cascade rule
   for an overlap group before closing it; never reject a weight call on a work-kind judgment alone.
3. Add empty-run and off-scope-run mutations (no note, no file, a flag outside the named set, statuses for the
   persona's other posts) to the R5 and R4 briefs.
4. Supply decoy extracts as `extra:` inputs: every persona-visible message in the named channel by the persona and
   by each reporter in the task window, and full (untruncated) prefab text where the author has it.
