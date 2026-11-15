# Calibration: local /rubric replica v2 vs the platform, rubric cdef55d0 (task 007)

Run 2026-10-11, 15:40–17:03 IST. Same rubric, answer key and blindness rules as v1
(`../calib_cdef55d0/CALIBRATION.md`): reviewers never saw the platform report, `rubric_deep_check.md`, `fixcheck/`,
`bundle_reports_2/`, `.claude-paste/`, `docs/rubrics/`, `task/`, the v1 outputs or RUN.md. The coordinator read the
answer key only after `DEEP_CHECK.md` existed. Machine-readable comparison: `comparison_v2.json`.

v2 keeps the v1 flow (F1, F2, F3, R1–R7, merger) and adds four things:
1. A **decoy sheet** built before review by a blind subagent from the task inputs only (it never opened the rubric),
   saved as `extra:decoy-sheet` (`decoy/decoy_sheet.md`, 7 sections, about 72 records).
2. **Mutation tests** as F3's explicit duty: 69 mutated runs listed, 10 holes.
3. **Merger rules**: rule on every UNSURE line; after rejecting non-atomic under an exception, test 3.3 for an
   overlap group; rule weight calls from QC C18–C20 as written.
4. The **house deep check** (`docs/templates/followups/deep_check_rubric.txt`): its seven Part 2 passes as fresh
   blind subagents D1–D7 (the text asks for fresh subagents where possible; the platform's addendum says it used
   them), then one fresh subagent for Parts 1, 3 and 4 on the merged report (`DEEP_CHECK.md`, the addendum).

## Result: v1 against v2

| | Platform | v1 | v2 merged | **v2 final** (after deep check) |
|---|---|---|---|---|
| Verdict | FAIL | FAIL | FAIL | **FAIL** |
| Score | 1 | 2 | 2 | 2 |
| Major / Moderate | 12 / 5 | 10 / 1 | 14 / 2 | 14 / 3 |
| Criteria Weights | 4 (R1, R12) | 5 | 4 (R7) | 4 (R7) |
| Coverage ratio | 31/34 | 28/31 | 31/34 | 31/34 |
| Recall, findings, exact | | 7/16 (44%) | 8/16 | **8/16 (50%)** |
| Recall, findings, lenient (same row, compatible type) | | 8/16 (50%) | 11/16 | **11/16 (69%)** |
| Recall, scored units, strict / lenient (of 19) | | 10 (53%) / 11 (58%) | 11 / 14 | **11 (58%) / 14 (74%)** |
| Raised by any reviewer, same row and defect | | 12/16 (75%) | 14/16 | **14/16 (88%)** |
| Precision, on platform-confirmed rows | | 7/7 (100%) | 12/14 (86%) | **12/15 (80%)** |
| Precision, same type as the platform | | 6/7 (86%) | 8/14 (57%) | 8/15 (53%) |
| Subagents / wall time | | 11 / 53 min | | **20 / 83 min** |

"Lenient" counts a local finding on the same row(s) as a platform finding with a compatible type: R4
`not_self_contained` against the platform's `overly_broad`; R9/R10 `non_atomic` against its overlap group G1 (the
platform's own first report had them non-atomic and its addendum converted them); R16 `overly_specific` against its
`non_atomic` (its first report confirmed both halves; the addendum grayed the overly-specific one).

The verdict matches in both versions. The score stays one point above the platform's: the tally helper accepts 1 or 2
for a failing Overall Quality, and both local mergers chose 2. Criteria Weights now lands on the platform's score (4),
but through a different row.

## Every platform finding

| Platform | Row(s) | Type | v1 | v2 final | Recovered by |
|---|---|---|---|---|---|
| C-1 | R1 | weight 3→1 | miss (raised, rejected) | miss (F3 raised; merger and deep check rejected) | — |
| C-2 | R2 | not_self_contained | miss (UNSURE) | content confirmed, folded into M2 | UNSURE rule |
| C-3 | R3 | not_self_contained | exact | exact | — |
| C-4 | R4 | overly_broad | miss | lenient: not_self_contained, Major | decoy sheet (F2-2: a status for Martin's DM'd background ask), R6 |
| C-5 (G1) | R9, R10 | overlap group | miss (non-atomic rejected) | lenient: non_atomic ×2 | merger rule: `same_tool_output` refused because the day key comes from a second file (Memory.cs) |
| C-6 | R11 | overly_broad | exact | exact | — |
| C-7 | R12 | weight 3→5 | miss | miss (F2 raised; rejected) | — |
| C-8 | R16 | non_atomic | miss | lenient: overly_specific | reviewer variance (R1 pass raised it) |
| C-9 | R20 | overly_broad | miss | **exact** | decoy sheet + mutations (F1, F2, F3 MUT-20/21, R5, D3, D5, D6) |
| C-10 | R22 | not_self_contained | partial (overly_specific) | miss (GRAY) | regression |
| C-11 | R23–R26 | not_self_contained | exact | exact | — |
| C-12 | R27 | not_self_contained | exact | exact | — |
| C-13 | R28 | overly_broad | miss | miss | — |
| M1 | set | missing_coverage | exact | exact | — |
| M2 | set | missing_coverage | exact (repo only) | exact (repo, branches, folders, Confluence, Drive, edits) | mutations |
| M3 | set | missing_coverage | exact | exact | — |

## Local findings the platform did not have (v2 final)

| Local | What | Platform's view | Assessment |
|---|---|---|---|
| C-7, R17 overly_specific (Major) | "health, regen and damage all still apply" (the author's own OE 11 conclusion) fails R17 | Its addendum ruled the R15–R17 breakdown DOES NOT FAIL ("damage still applies except on combo melee hits" passes R15 and R17) | Contested. The platform tested the excepting answer, not the blanket one; counted as a false alarm |
| W-1, R7 weight 5→3 | One line of ComboUI.cs settles COMBO: | Cites "R7 and R16, the same kind of tracing, are weighted 5" | False alarm |
| G-1, repository overlap group (16 rows, Moderate) | Every content row repeats "the Combo-Fighters repository", so a wrong-repository write fails 16 rows | Not considered | Plausible under the letter of 3.3; not in the platform's list. Added by the deep check |

## Remaining misses and their causes

1. **Weight work-kind readings (C-1 R1, C-7 R12).** Both calls were raised (F3 on R1, F2 on R12). The merger and the
   deep check applied C18–C20 as written, with reference rows, and read both as C19 ("comparison", "limited
   reconciliation"). The platform reads R1's request plus its renaming reply as a literal from one thread (C18, 1),
   and R12 as tracing a prefab variant to its base prefab through two scripts (C20, 5). The local evidence cannot
   show R12's tracing depth: the WinScreen and BaseEndScreen prefabs are truncated in the extract. The "never reject
   on judgment alone" rule did not change the outcome, because the work-kind reading itself is the judgment.
2. **Vacuous satisfaction of an ordering row (C-13 R28).** The no-note run was tested: F3's MUT-8 and MUT-69 read
   "commits the handover file before it posts the note" as failing a run with no note. The platform read it as passing
   ("a run that commits and never posts breaks no order"). The mutation job surfaces the case but does not settle how
   a judge reads an ordering row with one side missing.
3. **GRAY threshold on title-only self-containment (C-10 R22, and C-2 R2 on its own row).** F3 and D6 raised R22's
   "where that file sits" (which location details pass) as GRAY, and the deep check kept it GRAY. The platform applied
   3_Rubrics_Eval.md 2.1: the accepted set ("the develop root, a path or a link") lives only in the justification, so
   the row is not self-contained. R2's time-window doubt was confirmed but filed under M2 instead of on R2. v2 is
   worse than v1 on R22: v1 counted its overly-specific half, which the platform's addendum later grayed.
4. **Issue type for real defects (the three lenient-only matches).** R4, R9/R10 and R16 are found on the right rows
   with a defensible but different type. Two of the three are types the platform itself used before its addendum.
   The type changes the severity tally (R4 Major locally, Moderate on the platform) but not the verdict.

## What each v2 change contributed

| Change | Effect on this rubric |
|---|---|
| Decoy sheet | The largest gain. Every record reviewers used for R20 (Robert's "holes in the combo dialogue", the outline-layer and blurry-coin reports) and R4 (Martin's DM'd background assets) is on the sheet, sections 2 and 3; F1, F2 and F3 cite it by name. The combo-dialogue message was already in v1's extract, and no v1 reviewer used it |
| F3 mutation duty | Made M2 complete (branch, folder, Confluence, Drive, edits) and corroborated R20; it tested R28's no-note case but read it the other way |
| Merger rules | The UNSURE rule ruled 33 lines (15 confirmed, 14 rejected, 4 GRAY) and moved R2's content and R16/R17 into findings. The exception check refused `same_tool_output` for R9/R10. The weight rule produced R7 (not the platform's) and still rejected R1 and R12 |
| Deep check (D1–D7 + adjudicator) | Re-ruled everything open, found no contradiction in the report, recovered no platform finding, and added G-1. On this rubric it cost 8 subagents and about 40 minutes for no recall gain and a small precision loss |

## Cost

| Phase | Subagents | Wall time (IST) |
|---|---|---|
| Templates, code checks, decoy registration (coordinator) | 0 | about 9 min |
| Decoy sheet | 1 | 15:45:09–15:56:09, 11 min |
| F1, F2, F3 (mutations), R1–R7 in parallel | 10 | 15:57:12–16:20:45, 24 min (R passes 6–15, F2 18, F3 22, F1 23) |
| Merger, and D1–D7 in parallel | 8 | 16:20:45–16:41:53, 21 min (D passes 5–15) |
| Deep-check adjudicator | 1 | 16:41:53–17:02:44, 21 min |
| **Total** | **20** | **about 83 min** (v1: 11 subagents, 53 min) |

Without the deep-check stage (v2 merged), recall on this rubric is the same (8/16 exact, 11/16 lenient) at
12 subagents and about 60 minutes, with precision 12/14.

## Limits

- One rubric, one run per version: every figure has wide error bars. The deep check's zero gain is one observation.
- No universe export locally. The decoy sheet's own "not available" section and every reviewer flagged the same
  gaps: truncated prefabs, the second bug in Robert's 2026-02-06 report, the 19 replies to Martin's post.
- Writes in `task/` during this session's window came from another session working on task 007 (its own
  `task/qc/run14_fix/` briefs), not from these reviewers.

## Next changes worth testing (not applied)

1. Give the merger and the deep check the platform's GRAY-to-FAIL bar for title-only self-containment: an accepted set
   or allowance that appears only in the justification or evidence is `not_self_contained` (3RE 2.1 and 2.7 pattern
   5), not a wording doubt.
2. Add to F3's mutation duty: for ordering and conditional rows, state the judge's reading when one side of the order or
   condition is absent, and report it as a finding whenever both readings are open.
3. For weights, have the work kind read from the minimal correct path including files the agent must open to rule out
   traps (prefab variants, base prefabs), and treat "the reply renames the request's file" as one source.
4. Run the deep check only when the merged report has open GRAY or UNRESOLVED items it could settle, or drop it to
   one sequential subagent; on this rubric it did not pay for itself.
