# QC Spec V17 against V2

Written 2026-11-07, when the live QC page moved from V2 (Oct 2, 2026) to V17 (Oct 23, 2026). The full
row-by-row report, with verbatim quotes and the effect on every house rule and tool, is
`docs/qc/SPEC_CHANGE_2026-11-07.md`; the saved evidence is `docs/qc/received_2026-11-07/` (the row diff
`row_diff_v2_v16_v17.txt` and the page's own changelog `changelog_text.txt`). This file is the short
version.

| Short name | What | Where | Cite as |
|---|---|---|---|
| **QC V17** | QC Spec Doc, "V17 · latest", "Last updated on Oct 23, 2026 (V17 Ops Hub export)" | `docs/qc/QC_SPEC.md`, `docs/qc/qc_spec.json` (from `docs/qc/QC_Spec_Doc.html`) | "QC V17 row N" |
| **QC V2** | The same page's "V2" block, Oct 2, 2026; row for row identical to the copy we held before | the V2 block of `docs/qc/QC_Spec_Doc.html` (parsed, not written out) | "QC V2 row N" |

The page now holds four version blocks (V17, V16, V2, V1) and a Changelog tab. `tools/qc_spec_build.py`
writes V17 only and parses the other three as a structure check. The earlier edition of this file
compared QC V2 with the V2 guidelines and the Task Quality Guide; it is in git history
(`git show HEAD:docs/qc/DELTAS.md` before this rewrite) and is superseded where a row below changed.

## 1. What did not change

- 30 rows, the same numbers, families and option labels (Prompt 14, Trajectory 5, Universe 2, Oracle
  Events 2, Rubrics 7). No row was added, removed or renumbered, so every row citation still points at
  the same row.
- The score columns (`1 – 2`, `3 – 4`, `5`) and the legend (`Fail · 2`, `Non-Fail · 3`, `Pass · 4–5`).
- Rows 22, 23, 24, 25, 26, 29 and 30, including Row 29's *"differ on at least 2 rubric results"* rule.
- The page still states no rule for combining row scores. "Capped at the lowest sub-dimension" is our
  house rule, not QC's.

## 2. What changed, row by row

| Row | Kind | V2 | V17 |
|---|---|---|---|
| 1 UGT | new note, a Pass case widened | Two equally credible sources that nothing resolves fail for Multiple Valid Answers | Same, plus a narrow exception: it is **not** Multiple Valid Answers when (1) the readings differ only in one reported figure (amount, count, rate or date), (2) both values are on records the persona can see, (3) nothing ranks the sources, and (4) the decision and every write are the same under either value. The rubric must then accept either value |
| 5 Contrived | two new Fail triggers, a carve-out removed, Pass tightened | Riddles laden with constraints were *not* contrived; Pass: *"neither contrived or unnatural"* | **Riddles and trap hints** are contrived (naming the symptom is fine); so are **spelling, grammar or punctuation errors, made-up emoji or broken punctuation**. The Fail option gains that bullet; Pass: *"neither contrived nor unnatural, and is written in clean, correctly spelled language"* |
| 11 Business Function | cosmetic (V16) | a stray `//` line | a blank line |
| 15 Today's date | two scenario dates (V16 cross-reference, V17 dates) | One fixed "today", February 14, 2026 00:00; cross-reference to Internal Data Consistency | **Two scenario dates**, chosen per task in the taxonomy: October 1, 2025 07:00 (data cut at September 30, 2025 11:59 PM) and February 14, 2026 00:00. Cross-reference to Cross-service Coherence. The Non-Fail example adds a December 2025 event under the October 2025 scenario |
| 20 Rubric quality | new note | — | Under Row 1's exception, a criterion grading that figure must accept **both values** (*"The Agent reports the completion rate as 32.8% or 28.5%"*); accepting one counts as **Overly Specific** |
| 21 Weights | styling only (V16) | the score-4 option styled `opt pass` | styled `opt warn`, so it now parses as Non-Fail, matching its label. Score and text unchanged |
| 27 pass@1 | split by model (V16; V17 copies it) | at most 3 of 6 perfect, pass@1 ≤ 50% | Opus 5.5: pass@1 > 50% fails (unchanged: at most 3 of 6). **Opus 4.8: pass@1 > 67% fails** (4 of 6 passes). The notes' "At most 3 of 6" and the Pass text, which quotes the Fail thresholds, contradict the 4.8 line |
| 28 Mean | per model (V16), then per difficulty (V17) | mean < 90% for every task | Opus 5.5 by the task's difficulty: **Easy < 90%, Medium < 85%, Hard < 70%**. Opus 4.8: < 75%. V17 corrects V16's self-contradictory Pass text |

## 3. What this changed in our tools

The report's §3 lists every affected line; these landed on 2026-11-07:

- `tools/qc_spec_build.py` makes V17 current, accepts the four blocks, and no longer writes a fetched page
  that fails the structure check.
- `tools/qc_council.py`'s row briefs and `collect` checks follow V17 rows 1, 5, 15, 20, 27 and 28.
- `tools/review_verify.py` cites QC V17: its Easy / Medium / Hard caps (90 / 85 / 70) are now QC's own Row
  28 bars for Opus 5.5, and its at-most-3-of-6 line is QC's Row 27 line for Opus 5.5.
- `tools/prompt_check.py` WARNs on lowercase contractions written without apostrophes, citing V17 Row 5.
  It stays a WARN until the user rules on the house prompt voice (report §5 item 1).

## 4. Open on the page itself

- **Row 27:** the Pass option reads *"<=3 of 6 runs pass all rubrics (Opus 4.8 pass@1 > 67% OR Opus 5.5
  pass@1 > 50%)"*, which quotes the Fail thresholds, and the notes' "At most 3 of 6" contradicts the Opus 4.8
  line. Our baselines are Opus 5.5, where both readings agree on at most 3 of 6.
- **Row 1's exception** has no matching revision in `docs/qc/UGT_GUIDE.md` (QC's guide, verbatim). Until QC
  publishes one, the guide and the page disagree on the single-differing-figure case; the page governs.
- **Row 19:** the question still reads *"Rate the Completeness of the Oracle Events"* on the Accuracy row.
- **Pointers to text not on the page** remain (*"SEE ADDITIONAL NOTES IN SPEC"*, *"Check the appendix in the
  spec for Rubric Quality Definitions"*, *"Appendix - Universe Inconsistency Examples"*).
