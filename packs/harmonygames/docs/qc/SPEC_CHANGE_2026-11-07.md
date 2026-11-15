# QC spec change, 2026-11-07: the page moved from V2 to V17

Fetched 2026-11-07 on user approval from the unchanged `SOURCE_URL` in `tools/qc_spec_build.py`
(`.../QC_Spec_Doc_V2.html`, 432,677 bytes). Evidence, saved verbatim before analysis, is in
`docs/qc/received_2026-11-07/`:

| File | What it holds |
|---|---|
| `check_before_fetch.txt` | `qc_spec_build.py --check` before the fetch: `DRIFT`, exit 1 |
| `SHA256_before.txt` | sha256 of the archived `QC_Spec_Doc.html` before the fetch |
| `fetch_output.txt` | `qc_spec_build.py --fetch`: HTML written, then `ERROR version blocks ['v1', 'v16', 'v17', 'v2'], expected ['v1', 'v2']`, `nothing written`, exit 1 |
| `git_diff_docs_qc.patch` | `git diff -- docs/qc/` after the fetch (only `QC_Spec_Doc.html` changed: +1220 / -12 lines) |
| `row_diff_v2_v16_v17.txt` | Row-by-row unified diff of V2 → V16, V16 → V17 and V2 → V17, parsed read-only with the tool's own `parse()` |
| `changelog_text.txt` | The page's own Changelog tab, as text (`[+added+]`, `[-removed-]`) |
| `selftests.txt` | The three self-tests and a post-fetch `--check` |
| `lint_probe_single_figure.json` / `.out.txt` | A two-row probe of `rubric_lint.py` on V17's "either value" title form |

## 0. State of `docs/qc/` after the fetch

- **Only `QC_Spec_Doc.html` changed.** The tool writes the HTML before it validates the page structure. The
  structure check then failed on the two new version blocks, so `qc_spec.json`, `QC_SPEC.md`, `OPTIONS.md` and
  `QC_REVIEW_FORMS.txt` were **not** regenerated and still hold V2. I did not bypass the guard. Until
  `qc_spec_build.py` is updated (§3.1), the derived files are stale against the source HTML. `--check` now exits 1
  with the structure ERROR rather than DRIFT.
- **`DELTAS.md` is not generated.** The tool only cites its path (`qc_spec_build.py:57`, `:459`). It is a hand-written
  V2 comparison and still describes V2 (§3.9).
- **Nothing was written outside `docs/qc/`.** The tool would also have copied the review forms to
  `docs/templates/review/11_qc_review.txt`, but that directory does not exist on `v5-clean`, so it was skipped. No
  commit was made.

## 1. Page-level changes

| Item | Old (HEAD, V2) | New (live) |
|---|---|---|
| Version selector | `V2 · latest`, `V1` | `V17 · latest`, `V16`, `V2`, `V1`, `Changelog` |
| Page title | (V2 title) | `HarmonyGames QC Specification — V17` |
| Last updated | `Last updated on Oct 2, 2026` | V17 `Last updated on Oct 23, 2026 (V17 Ops Hub export)`; V16 `V16 Ops Hub export, Oct 22, 2026` |
| V2 and V1 blocks | — | **Row for row identical** to HEAD; only the page title and V2's label (`V2 · latest` → `V2`) moved |
| Row count, numbering, families | 30 rows: Prompt 14 · Trajectory 5 · Universe 2 · Oracle Events 2 · Rubrics 7 | **Unchanged** in V16 and V17. No row added, removed or renumbered |
| Score columns, legend | `1 – 2`, `3 – 4`, `5`; `Fail · 2`, `Non-Fail · 3`, `Pass · 4–5` | Unchanged |
| Row 29 (Failure Signature Concentration) | — | **Unchanged** in V16 and V17 (wording, options, worked examples) |
| Rows 22, 23, 24, 25, 26 and 30 | — | Unchanged |

V17's changelog says *"5 of 30 components changed; the other 25 are identical to V16"*. V16 changed three components
(rows 15, 27 and 28), plus two cosmetic edits it does not itemise (§2, rows 11 and 21).

## 2. Row by row, V2 (our archive) → V17 (live)

Quotes are verbatim from the parsed page (`row_diff_v2_v16_v17.txt`). Straight-for-curly quote swaps in rows 1 and 15
are cosmetic and are not listed again below.

### Row 1. Prompt · Unique Ground Truth (UGT). V17: a new note (reworded, scoring widened)

- **Old:** the note ends at *"If both sources are equally credible and nothing resolves the conflict, then it should
  fail for [Multiple Valid Answers]."*
- **New, added after it:** *"**Note:** Narrow exception - Single Differing Figure. It is NOT [Multiple Valid Answers]
  when ALL of the following hold: (1) the only difference between the two readings is one figure the agent reports (an
  amount, count, rate or date); (2) both values are on records the assigned persona can see; (3) nothing in the
  environment ranks the two sources (neither is more authoritative or more recent); and (4) the decision and all write
  actions are the same under either value. In this case the agent is not penalized for using either source, and the
  rubric must accept either value (see Rubrics - Overall Rubric Quality). Everything else stays the same, e.g., if the
  newer source settles it, the newer source wins. Any other multiple-answer case still fails for [Multiple Valid
  Answers]."*
- Options are unchanged: `[Fail - Multiple Valid Answers]` (2) and Pass (5).

### Row 5. Prompt · Contrived / Unnatural Prompts. V17: examples, Fail and Pass options changed

- **Notes, old:** the list ends *"asking the agent to do something no real employee would do ("Intentionally send an
  incorrect email to test error handling")."* and the notes close with *"Prompts such as riddles that are intentionally
  constraints/details laden should not be considered contrived."*
- **Notes, new:** two contrived examples added: *"riddles and trap hints: a line that hints at the trap without naming
  it (e.g., "the thing that actually bites us is not on anybody's list"). Naming the symptom is fine (e.g., "CPI jumped
  last week and I don't know which test did it")"* and *"spelling, grammar or punctuation errors, made-up emoji, or
  broken punctuation. Clean, correctly spelled writing is expected; a prompt does not need typos to read as human."*
  The riddle carve-out sentence is **removed**.
- **Fail option (2) `[Fail - Contrived / Unnatural Prompt]`:** a bullet is added: *"Prompt contains a riddle or trap
  hint, or has spelling/grammar/punctuation errors, made-up emoji or broken punctuation"*.
- **Pass option (5), old:** *"The prompt is neither contrived or unnatural"*. **New:** *"The prompt is neither contrived
  nor unnatural, and is written in clean, correctly spelled language"*.
- The Non-Fail option (3) is unchanged.

### Row 11. Prompt · Business Function. V16: cosmetic

- A stray `//` line in the notes became a blank line. There is no wording change.

### Row 15. Prompt · Alignment with Today's Date. V16 and V17: reworded, a second scenario date

- **Old:** *"The universe now has a fixed date for "today": February 14, 2026 00:00 / The prompt should make sense in
  the context of this date (for universe date misalignments, see the Universe - Internal Data Consistency
  dimension)"*.
- **V16:** the cross-reference became *"Universe - Cross-service Coherence"*, and "00:00" was dropped.
- **V17:** *"The universe has two fixed scenario dates for "today". The task's taxonomy shows which one applies to the
  task being audited: - October 1, 2025 07:00 - the universe data is cut at September 30, 2025 11:59 PM; nothing after
  that exists in the universe - February 14, 2026 00:00 - the universe data runs through February 2026 and includes
  the October 2025 to February 2026 period / The prompt should make sense in the context of the scenario date assigned
  to the task (for universe date misalignments, see the Universe - Cross-service Coherence dimension)."*
- **Non-Fail option (3) `[Non-Fail - Prompt Misaligned with Today]`, old:** *"The prompt's request does not make sense
  or can't be fulfilled, given "today's" date"*. **New:** *"... given the scenario's "today" date"*, and its example
  gains *"A prompt under the October 1, 2025 scenario that refers to events from December 2025 is also misaligned."*
- **Pass option (5), old:** *"Prompt does not contradict "today's" date"*. **New:** *"Prompt does not contradict the
  scenario's "today" date"*.

### Row 20. Rubrics · Overall Rubric Quality. V17: a new note (scoring tightened under the Row 1 exception)

- **New note, added after the denominator note:** *"**Note:** If the prompt passes UGT under the single-differing-figure
  exception (see Prompt - Unique Ground Truth), both values are valid. A criterion that grades that figure must accept
  either value (e.g., "The Agent reports the completion rate as 32.8% or 28.5%"). A criterion that accepts only one of
  the two values counts as Overly Specific. This applies only to criteria grading that figure and only under this
  exception."*
- The options and thresholds are unchanged.

### Row 21. Rubrics · Criteria Weights. V16: option styling only (not in the page changelog)

- The score-4 option `[Non-Fail - Minor Criteria Weight Disagreement]` was styled `opt pass` (green) in V2. In V16 and
  V17 it is styled `opt warn` (amber), so the parser now reads its verdict as `Non-Fail` instead of `Pass`. The label,
  the score (4) and the text (*"Less than 15% of the criteria weights are off by two levels ... OR"*) are unchanged.
  The legend still says `Pass · 4–5`. The page is now internally inconsistent here, but scoring does not change.

### Row 27. Trajectory · Agent Failure Rate (pass@1). V16: split by model (V17 copies V16)

- **Notes, old:** *"At most 3 of 6 completed runs may pass all valid rubrics (pass@1 <= 50%). 4+ passing = too easy."*
- **Notes, new:** *"At most 3 of 6 completed runs may pass all valid rubrics. 4+ passing = too easy. / Opus 4.8: - Fail
  (too easy) if pass@1 > 67% / Opus 5.5: - Fail (too easy) if pass@1 > 50%"*.
- **Fail option, old:** *"4+ of 6 runs pass all rubrics (pass@1 > 50%)."* **New:** *"4+ of 6 runs pass all rubrics; Opus
  4.8 pass@1 > 67% OR Opus 5.5 pass@1 > 50%."*
- **Pass option, old:** *"<=3 of 6 runs pass all rubrics (pass@1 <= 50%)."* **New:** *"<=3 of 6 runs pass all rubrics
  (Opus 4.8 pass@1 > 67% OR Opus 5.5 pass@1 > 50%)."* The new Pass text quotes the Fail thresholds, so it contradicts
  itself. V17's changelog says this row was not changed in V17, and it did not correct this text.
- **Effect:** for Opus 5.5 the bar is unchanged (at most 3 of 6 perfect). For Opus 4.8 it is looser: 4 of 6 is 66.7%,
  so it passes; 5 of 6 fails. The notes' "At most 3 of 6" contradicts the 4.8 line.

### Row 28. Trajectory · Average Weighted Rubric Pass Rate. V16 then V17: per model, then per difficulty

- **Notes, old:** *"Mean across completed rollouts of passed-rubric weight over total rubric weight must be <90% (the
  Easy floor)."*
- **Notes, V17:** *"Mean across completed rollouts of passed-rubric weight over total rubric weight. The bar depends on
  the baseline model and, for Opus 5.5, on the task's difficulty shown in the taxonomy. / Opus 4.8: - Fail if average
  weighted rubric pass rate is >= 75% / Opus 5.5: - Easy: Fail if average weighted rubric pass rate is >= 90% -
  Medium: Fail if average weighted rubric pass rate is >= 85% - Hard: Fail if average weighted rubric pass rate is >=
  70%"*.
- **Fail option `[Fail - Avg Pass Rate Too High]`, old:** *"Average weighted rubric pass rate is >=90%."* **New:**
  *"Average weighted rubric pass rate for Opus 4.8 is >= 75% | OR the average weighted rubric pass rate for Opus 5.5 is
  at or above the bar for the task's difficulty: Easy >= 90% | Medium >= 85% | Hard >= 70%"*.
- **Pass option, old:** *"Average weighted rubric pass rate is <90%."* **New:** *"Average weighted rubric pass rate for
  Opus 4.8 is < 75%, and for Opus 5.5 is below the bar for the task's difficulty (Easy < 90%, Medium < 85%, Hard <
  70%)"*. This corrects V16's self-contradictory *"Opus 4.8 is <90% and pass rate for Opus 5.5 is <=67%"*.
- **Effect:** QC itself now fails a Medium task at a mean of 85% or more and a Hard task at 70% or more. Under V2 only
  90% failed.

## 3. Effect on our rules

The verdict in each subsection header is the summary: **no change**, **update** (wording or citation now stale), or
**conflict** (our rule or tool would do something V17 scores differently). Line numbers are from the working tree on
2026-11-07, which carries uncommitted edits to `AGENTS.md`, `docs/BANK.md` and `tools/review_verify.py`. Nothing below
was changed.

### 3.1 `tools/qc_spec_build.py`: conflict, blocking (not on the list, but every other tool reads its output)

| Line | Now | Needed, and why |
|---|---|---|
| 54 | `CURRENT = "v2"` | `"v17"`: the page opens on V17 and labels it `latest`; the derived files should hold V17 |
| 55 | `EXPECTED_ROWS = {"v2": 30, "v1": 35}` | Add `"v16": 30, "v17": 30`. This is the guard that stopped the rebuild (`structure_errors`, line 374) |
| 56–57 | `OUT_DIRS`, `DELTAS` have only v2 and v1 | An entry for v17 (output `docs/qc/`), and a decision on whether V2 and V16 are also archived (for example `docs/qc/v2/`), since reviews cite V2 |
| 1–31 (docstring), 52–53 (comment) | "V2 is the current spec (30 rows)", "one table per version ... then the same for "v1"" | Describe four blocks plus the Changelog tab |
| 813 | Writes the HTML before the structure check | Optional: validate before writing, so a refused rebuild does not leave the HTML ahead of the derived files (today's state) |

Until this changes, `qc_spec.json`, `QC_SPEC.md`, `OPTIONS.md` and `QC_REVIEW_FORMS.txt` are V2, and `--check` exits 1.

### 3.2 `tools/qc_council.py`: conflict (rows 1, 15 and 28), update (rows 5, 20 and 27)

`SPEC` (line 70) reads `docs/qc/qc_spec.json`, so the verbatim row text and option labels in each brief update once
§3.1 regenerates it. No option label changed in V17, so `collect`'s label and score validation (lines 1059–1065) is
unaffected. The hand-written `ROW_CHECKS` do not update with the spec:

| Line | Row | Now | Why it needs updating |
|---|---|---|---|
| 186–194 | 1 | *"For every row where A and B differ ... If you cannot [quote a killer], the score is 2."* | **Conflict.** Under V17 a reading that differs only in one reported figure, with both values visible, no ranking, and the same decision and writes, is a Pass, not a 2. The council would fail a prompt QC passes |
| 1081–1085 | 1 (`collect`) | Rejects a score of 5 *"but its {r} readings differ with no killer: that is a 2"* | **Conflict**, same cause. A valid V17 Pass on a Contents-only figure difference is refused. It needs an exception path, such as a verdict field asserting the four conditions |
| 198 | 5 | *"Reads as a workplace request ...; no opaque IDs, exact timestamps, arbitrary format rules or step lists."* | **Update.** Add V17's two Fail triggers: a riddle or trap hint, and spelling, grammar or punctuation errors, made-up emoji or broken punctuation. Also check the Pass line: "clean, correctly spelled language" |
| 208 | 15 | *"The request makes sense on 'today', February 14, 2026 00:00 UTC (the QC page updated Oct 2, 2026 ...)"* | **Conflict.** A task on the October 1, 2025 07:00 scenario is checked against the wrong date. The brief should take the task's universe date, and cite Cross-service Coherence |
| 213 | 20 | Overly-broad tally only | **Update.** Add V17's note: under the Row 1 exception, a criterion grading that figure must accept either value; accepting one counts as Overly Specific |
| 214 | 21 | *"any lesser disagreement is a 4"* | No change (only the option's styling moved) |
| 220 | 27 | *"At most 3 of 6 ... (pass@1 at most 50%, QC page as updated Oct 2, 2026)"* | **Update.** The Opus 5.5 bar is the same; fix the citation, and add the Opus 4.8 line (pass@1 > 67% fails) or state that baselines are Opus 5.5 |
| 221 | 28 | *"Mean weighted pass rate under 90% (QC page as updated Oct 2, 2026) ...; the collapsed-run check does not cross 90%."* | **Conflict.** V17 fails Medium at 85% or more and Hard at 70% or more. The council would pass a Medium task at 87% or a Hard task at 75%. It needs the task's difficulty (and model) |
| 222 | 29 | Row 29 check | No change: Row 29 is unchanged |

### 3.3 `tools/review_verify.py`: numbers agree with V17; labels and citations are stale

| Line | Now | Why |
|---|---|---|
| 60 | `CAPS = {"easy": 90.0, "medium": 85.0, "hard": 70.0}` | **No change.** These equal V17 row 28's Opus 5.5 bars exactly; they are now QC's own bars, not only V3's |
| 56–59 | *"perfect runs follow the house line of at most 3 of 6 until the QC page is re-fetched, with V3's own line (5 or more of 6 fails) printed beside it"* | **Update.** The page has been re-fetched: V17 row 27 sets at most 3 of 6 for Opus 5.5, so the house line is now the QC line |
| 64–68 | `BARS["v3"]` cites `"V3 14"` and `"OC-60"`, and labels the perfect-run check *"Perfect runs (house; V3 allows 4)"* | **Update.** Cite QC V17 rows 30, 28, 27, 29 and 29 (row numbers unchanged). The "house" and "V3 allows 4" wording no longer describes the source |
| 16–19, 31 (docstring) | *"Row numbers and bars follow QC spec V2 (docs/qc/QC_SPEC.md)"* | **Update** to V17 |
| 70–76 | `BARS["v2"]`: mean < 90%, pass@1 ≤ 50% | No change: it is correct for V2-era reviews. V17 no longer applies 90% to every Opus 5.5 task |
| (missing) | No baseline-model option | **Gap, low priority.** V17's Opus 4.8 bars (mean < 75%, pass@1 ≤ 67%) are only needed if a task's six runs are on Opus 4.8. Our rules say Opus 5.5 |

### 3.4 `tools/rubric_lint.py`: no change needed

- Line 119 makes `either` an ERROR. The probe (`lint_probe_single_figure.out.txt`) shows V17's own example form, *"The
  Agent reports the completion rate as 32.8% or 28.5%."*, passes with no rule hit. Only *"... as either 32.8% or
  28.5%."* errors. The tool can grade the exception's either-value row as long as the title avoids the word "either".
- No other rule encodes a changed row: weights (row 21) and the title laws are unchanged in V17.

### 3.5 `AGENTS.md`: mostly agrees; one voice risk, three updates

| Line | Now | Why |
|---|---|---|
| 207–209 | Bans *"trap hint or markdown"* | **No change.** V17 row 5 makes a trap hint a Fail, which matches. Optional: add "riddle" beside "trap hint" |
| 211–213 | Voice: *"the author's casual chat voice, first person, lowercase, ... no staged typos"* | **Risk (user decision).** V17's Pass now needs *"clean, correctly spelled language"* and fails *"spelling, grammar or punctuation errors ... or broken punctuation"*. All-lowercase writing is not named, but an auditor could count missing capitals as a mechanics error. "no staged typos" agrees with V17 |
| 220–224 | Caps Easy < 90%, Medium < 85%, Hard < 70% | **No change** to the numbers. Optional: cite QC V17 row 28 as the source (they are now QC's bars, not only house or V3) |
| 232 | *"at most 3 of 6 perfect runs"* | No change: equals V17 row 27 for Opus 5.5 |
| 201–203, 272 | Every ambiguity is fixed in the seed or is a counted trap; *"Accept every fair reading and route"* | No conflict. Our rule is stricter than V17's Row 1 exception (we settle conflicts with a seeded record), and line 272 already implies V17 row 20's either-value rule. Optional: one line that if QC treats two figures as unranked, the figure row must accept both values (or it is Overly Specific under row 20) |
| 357 | *"`qc_spec_build.py [--check]`: rebuilds `docs/qc/` from the QC page"* | **Update** once §3.1 lands: state that it builds V17 |
| 37 | Universe dates 2025-10-01 and 2026-02-14 | No change. Matches V17 row 15. `universes/hg_2025_10_01/universe.json:5` has `clock_utc 2025-10-01 07:00:00+00` = V17's "October 1, 2025 07:00" |

### 3.6 `docs/v3/PROMPT_CHECKLIST.md`: one conflict, one update

| Line | Now | Why |
|---|---|---|
| 55 (H12) | *"lowercase/unpolished human chat typing (`im`, `dont`, `cant`, natural conversational flow) ... no staged typos"* | **Conflict.** `im`, `dont` and `cant` are missing apostrophes. V17 row 5 now fails *"spelling, grammar or punctuation errors ... broken punctuation"*, and its Pass needs *"clean, correctly spelled language"*. The same wording is the user's own record, `docs/permissions/2026-10-30_prompt_author_statement.md:12` (OC-98), so it needs a user ruling before H12 is edited |
| 27 (P8) | Trap hints are a WARN in `prompt_check` | **Update.** V17 makes a trap hint a row 5 Fail, and drops the riddle carve-out. P8 could be an ERROR, with "riddle" added. That changes `tools/prompt_check.py`, which is not on this list |
| 21 (P2) | Universe-date NOTE | No change: `prompt_check.py --universe-date` already takes both dates |
| (new) | — | **Gap.** No check for misspellings, missing apostrophes, made-up emoji or broken punctuation. V17 now fails these. A new P-row (and a `prompt_check` rule) would cover them |

### 3.7 `docs/v3/RUBRIC_CHECKLIST.md`: one update

| Line | Now | Why |
|---|---|---|
| 54 (L8) | Lists `"either"` as vague, set language | **Update.** Add V17 row 20's exception: under Row 1's single-differing-figure exception, the figure row must name both values as *"X or Y"* (no "either", per §3.4). One accepted value counts as Overly Specific |
| 108 (H13) | Pacific time with the UTC date, either accepted | No change |
| 33 | The clock at the assignment's universe date, 2025-10-01 or 2026-02-14 | No change: matches V17 row 15 |
| H25 (120) | Last pass over overly specific findings | Optional: name the single-figure case as a new Overly Specific source |

### 3.8 `docs/BANK.md`: no change needed

- The caps tables (lines 243–245) and the escalation bands (lines 313–315) match V17 row 28's Opus 5.5 bars.
- Row 29 is unchanged, so the spread rules (lines 165, 263) stand.
- No lever relies on an unranked pair of figures. D29 (line 131) is already dead for ranking clauses. L7 (line 60,
  "natural second spelling") puts the variant spelling in seeded records, not the prompt. V17 row 5's spelling rule
  covers the prompt only, so L7 stands, as long as the variant never appears in the prompt itself.

### 3.9 Other files in `docs/qc/` the build does not regenerate

- `DELTAS.md` (hand-written) still compares QC V2 with the V2 guidelines, for example lines 30–50 on the single
  February 14 date and lines 279–296 on the 90% / 50% bars. It needs a V17 section or a superseded note.
- `UGT_GUIDE.md` ("QC's guide, verbatim") has no single-differing-figure exception. Check whether QC has issued a
  matching revision; until then the `qc_council.py` Row 1 brief that reads it inherits the conflict in §3.2.

## 4. Self-tests (`received_2026-11-07/selftests.txt`)

| Command | Result |
|---|---|
| `python3 tools/qc_spec_build.py --self-test` | `SELF-TEST PASS`, exit 0 |
| `python3 tools/qc_council.py --self-test` | `SELF-TEST PASS`, exit 0 |
| `python3 tools/review_verify.py --self-test` | `SELF-TEST PASS`, exit 0 |
| `python3 tools/qc_spec_build.py --check` (post-fetch) | `ERROR version blocks ['v1', 'v16', 'v17', 'v2'] ...`, exit 1 |

All three pass, but they pass against V2: `qc_spec.json` was not regenerated, so `qc_council.py`'s self-test built its
30 briefs from V2 text. No self-test encodes a row number that moved, because none moved. Once §3.1 regenerates
`qc_spec.json`, `qc_council.py --self-test` should be re-run. Its fixture scores row 21 at 4 with
`[Non-Fail - Minor Criteria Weight Disagreement]`, which is still a valid label and score in V17.

## 5. Needs the user's decision

1. **Prompt voice against V17 row 5.** The house voice (`im`, `dont`, `cant`, all lowercase) is set by the user's
   2026-10-30 statement (OC-98). V17 now fails spelling and punctuation errors and asks for "clean, correctly spelled
   language". Keep it (a recorded risk), or move to standard apostrophes and capitals.
   **Decided 2026-11-07 18:40 (user):** casual lowercase stays; contractions take apostrophes. `prompt_check.py`
   now ERRORs on the apostrophe-less forms (PROMPT_CHECKLIST H12, P14; the OC-98 record carries an amendment line).
2. **Which version `qc_spec_build.py` makes current** (V17), and whether V2 is kept as an archived copy for reviews
   scored under it.

## 6. Follow-up applied, 2026-11-07 (user instruction)

Sections 0 to 5 above are the analysis as written before any change. On the user's instruction the following landed
(uncommitted):

- **Item 2 above, decided:** V17 is current. `tools/qc_spec_build.py` expects four blocks (V17, V16, V2, V1 at
  30 / 30 / 30 / 35 rows), writes V17 only and parses the others as a structure check; a fetched page that fails the
  structure check is no longer written. `qc_spec.json`, `QC_SPEC.md`, `OPTIONS.md` and `QC_REVIEW_FORMS.txt` are
  regenerated from V17, and `--check` passes against the live page. No separate V2 copy is written; the V2 block
  stays in the archived HTML. `DELTAS.md` is rewritten as a short V17-against-V2 note.
- **§3.2:** `tools/qc_council.py`'s row checks follow V17 rows 1, 5, 15, 20, 27 and 28. `collect` accepts a row 1
  score of 5 with an unkilled Contents-only difference when the verdict carries a complete `single_figure` block
  (the four conditions), and requires rows 15, 27 and 28 to name the scenario date, the baseline model and (for
  Opus 5.5 on row 28) the Difficulty mode. The readings test's judge brief is unchanged: it stays stricter than
  V17's exception (an unranked figure is still OPEN there).
- **§3.3:** `tools/review_verify.py` labels and comments cite QC V17 rows 27–30; no number changed.
- **§3.4:** `tools/rubric_lint.py` unchanged in behaviour; the "either" message now points at the "X or Y" form.
- **§3.6, item 1 above (still open):** `tools/prompt_check.py` WARNs on `im`, `dont`, `cant`, `wont`, `didnt`,
  `isnt`, `ive` and `youre` written without an apostrophe, citing V17 row 5. It is a **WARN only** (the stage gate
  counts ERRORs) because the user has not yet ruled on the house prompt voice; `PROMPT_CHECKLIST.md` H12 and the
  OC-98 statement are not edited.
