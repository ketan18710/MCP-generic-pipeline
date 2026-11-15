# V2 guidelines — index

The HarmonyGames / Original Conference guideline set, **Spec V2, update of October 2, 2026** (first
released September 26, 2026). This is the source of rules from 2026-09-28 onward. Where a V2 document and anything older disagree, V2
governs. Where two V2 documents disagree, or V2 and the QC Spec V2 page disagree, the case is logged
under "Open conflicts" in `docs/V2_MIGRATION.md` rather than decided silently.

## Files

| File | What it is |
|---|---|
| `SOURCE_CB_Guidelines_2026-10-02.md` | **The current export**, exactly as received on 2026-10-04 ("[EXT] Enterprise Atlas Commercial - CB Guidelines (2)"): 982,992 bytes, 6,485 lines, sha256 `2b212a21f1f8b8c4…`. Lines 1–1966 are the V2 set (changelog dated October 2, 2026); from line 1967 the older V1 set follows, starting at its own "Guideline — Change Log". This export has no section banners and no `# Title` heading lines. This is the record. Do not edit it |
| `SOURCE_CB_Guidelines_2026-09-26.md` | The first V2 export, kept as history: 982,553 bytes, 6,531 lines, sha256 `f5719d30…e3f436`. Lines 1–1988 were "🟢 V2 Guidelines - NEW!"; lines 1989–6531 "🔴 [OUTDATED] V1 Guidelines" |
| `00_changelog.md` … `11_qc_companion.md` | Byte-exact slices of the current export's V2 part, one per document, re-cut on 2026-10-04. Concatenating the twelve slices in order reproduces source lines 1–1966 byte for byte (checked in Python, 2026-10-04). Each slice now opens with the document's bold title line, since the export dropped the `# Title` headings; the earlier slices (with headings) are in git history |

## Citation convention

Cite a V2 rule as **`V2-NN §x`**, where `NN` is the slice number and `§x` is the section number the
document itself prints: `V2-07 §5` is Rubric Writing, section 5 (Weights). Where a document has no
number on the heading, quote the heading: `V2-00 "What was removed outright"`,
`V2-11 "How scoring works"`. Prompt Writing numbers its sections `01`–`08` with subsections `4.1`
etc.; cite them as printed (`V2-05 §4.2`).

## The twelve documents, and what each supersedes

The V1 PDFs in `docs/instructions/` (the D-numbers used by `docs/DECISIONS.md` and the pre-V2
playbook) are **superseded**. They stay where they are because many historical references point at
them, but no rule may now be taken from a V1 page without a V2 check. D-number → PDF mapping is from
`Archive/bootstrap_2026-09-14/analysis/D01.md`–`D10.md`.

| Slice | V2 document | Source lines | Supersedes (V1 doc, D-number, PDF under `docs/instructions/`) |
|---|---|---|---|
| `00_changelog.md` | Changelog — V2 | 1–57 | The V1 "Changelog" section of the export (source L1991–2012). No PDF |
| `01_overall_task_flow.md` | Overall Task Flow — V2 ("the 20 steps that need your input") | 58–323 | **D10** Original Conference manual print, the 22 input steps (`…6aa7452454c35b35c50b1ded…pdf`; text in `reference/manual/original_conference_manual.txt`). Also the golden-solution material formerly here |
| `02_universe_and_tools.md` | Universe & Tools Overview — V2 | 324–465 | **D09** Universe & MCP Tool Overview (`…6aa74491b53a837262b8d80c…pdf`) |
| `03_persona_acl_policy.md` | Persona ACL Policy — V2 | 466–604 | **D05** Persona ACL Policy (`…6aa744600f3ba9a328784d5e…pdf`) |
| `04_eval_sandbox.md` | Eval Sandbox — V2 | 605–763 | **D02** Eval Sandbox (`…6aa7443708118fea8ede2244…pdf`) |
| `05_prompt_writing.md` | Prompt Writing Guidelines — V2 | 764–955 | **D06** Diverse & Hard Prompt Writing Guide (`…6aa74470a4b229b03853573e…pdf`) |
| `06_oracle_events.md` | Oracle Events — V2 (new) | 956–1112 | No V1 document. Replaces the golden-solution material in D10 (Manual Step 9) and D08, and the Golden Solution failure modes in D01 |
| `07_rubric_writing.md` | Rubric Writing — V2 | 1113–1322 | **D08** Rubric Writing V4 (`…6aa744852f789273825e1fe4…pdf`) |
| `08_example_task.md` | Example Task — V2 (Marcus Bennett / Combo Fighters) | 1323–1453 | **D03** Example Task (`…6aa744449f6c0c61c3285e53…pdf`) |
| `09_common_errors_pre_qc.md` | Common Errors & Pre-QC — V2 | 1454–1689 | **D01** Common Errors & How to Fix Them (`…6aa7441eaebe65c2ef77a907…pdf`) |
| `10_long_horizon.md` | Long Horizon Guidelines — V2 | 1690–1838 | **D04** Long-Horizon Task Guidelines (`…6aa7445449f130bfe4572b9f…pdf`). The numbers in `reference/prior/14_Long_Horizon_Task_Guidelines.md` were already stale; V2 is now the live source for tiers and bands |
| `11_qc_companion.md` | QC Companion — V2 | 1839–1966 | **D07** QC Companion (`…6aa7447aafd4b49021e8ebee…pdf`) |

The V1 PDFs are dated Sep 12, 2026; the V2 change-log rows call the prior release "Aug 2026", and the
export's own V1 section (source L1989–6531) is a text rendering of that prior release. The PDFs and
the export's V1 section were **not** compared line by line; treat both as superseded.

## What the October 2 update changed

Diffed against the September 26 export on 2026-10-04: nine documents are word for word the same.
Three changed:

- `00_changelog.md`: a Date column, and two new rows dated Oct 2, 2026. **Today's date**: the QC
  Spec's "today" corrected from February 28 to **February 14, 2026 00:00**. **Gate rules**: weighted
  average pass rate **≤ 90%** (was ≤ 75%), pass@1 **≤ 3/6 = 50%** (was ≤ 4/6 = 67%). The other rows
  are re-dated Sept 29.
- `01_overall_task_flow.md` §14 and `10_long_horizon.md`'s band table: 90% and 50%, marked "changed
  Oct 2, 2026"; "Four or more of six pass everything" fails.
- **Still printing the old bars** (not updated in this export): `09_common_errors_pre_qc.md` ("Too
  Easy … over the 67% threshold — five or more of six", "Avg Pass Rate Too High … 75% or above", the
  pre-QC checklist's "under 75%") and `10_long_horizon.md`'s closing checklist ("under 75%"). The
  changelog row and the QC page (Oct 2) are the later statements and govern: 90% and 50% (OC-35).

Both rules were already in the house docs (OC-01 resolved, OC-35).

## Companion: the Task Quality Guide (September 27, 2026)

`12_task_quality_guide_2026-09-27.html` is the guide as downloaded from the project Slack ("Task
Quality Guide: Prompt, Oracle Events, Rubric (Spec V2)", for attempters and reviewers). The `.txt`
beside it is a plain-text rendering for reading and searching; the HTML is the record. It is not part
of the export above, so cite it as **`TQG §n`** (§1 Prompt, §2 Oracle Events, §3 Rubric, §4 Full
example).

It is one day newer than the twelve documents and revises them in places. Where they disagree, the
guide is the later statement:

| Point | V2 set (Sep 26) | Task Quality Guide (Sep 27) |
|---|---|---|
| Rubric category balance | Zero Outcome fails; over 50% Process fails (`V2-07 §3`) | "The 'zero Outcome' and 'more than 50% Process' rules are gone." Two or more unnecessary Process criteria still fail; "Outcome-Light" is no longer an error (`TQG §3`). **QC V2 row 23 (Sep 28) still fails zero Outcome**, so keep at least one; the Process cap is gone there too (`docs/qc/DELTAS.md`). The house keeps both rules (OC-03, OC-04 in `docs/V2_MIGRATION.md`) |
| Negative criteria | Scored under Agent-Centric Phrasing (`V2-11 §2`), while the failure register gives "Criteria Framing \| Fail" its own row (`V2-09 §8.3`) | A separate QC dimension, counted once (`TQG §3`) |
| Exact titles in criteria | Don't hard-code, with "The one exception is a set company standard you genuinely want the output to follow" (`V2-07 §6`) | Allowed only if the prompt asked for it or a real company standard sets it (`TQG §3`) |
| Prompt misaligned with today | Non-fail (`V2-09 §3`) | FAIL, prompt or universe (`TQG §1` table) |
| Tool calls above the tier | The band's target is "Above your tier" (`V2-01 §14`) / "Above your assigned tier" (`V2-10 §6`); the failure register calls "Borderline Horizon \| Non-fail \| Just inside the tier" (`V2-09 §9`) | Non-fail, Borderline Horizon, for a count above the tier (`TQG §1`) |
| Oracle Events format | Five fields, numbered (`V2-06 §3`) | `OE <n> <Action + Tool/Service in one sentence> (<parameters>)` then `Expected:`; human-readable locations, no raw channel IDs or function names; "No redundant events" (added Sep 27); nothing in an Expected line that no earlier step found (`TQG §2`) |
| Oracle Events severities | Incomplete / Inaccurate listed as non-fail in the failure register (`V2-09 §7`), but as "Incomplete solution path \| Fail" and "Inaccurate solution path \| Fail" among the defects `/oe` flags (`V2-06 §10`) | Incomplete, Inaccurate, Minor, Redundant and Format all NON-FAIL in the QC register; `/oe` itself is PASS or FAIL (`TQG §2`) |

The QC scoring page is not part of this set. It lives as its own page (QC Spec V2, Sep 28, 2026) and
is rebuilt under `docs/qc/` (`QC_SPEC.md`, `DELTAS.md`), which this folder does not own.

## Oddities in the source, kept as-is

The slices are verbatim, so these stay. Cite around them rather than "fixing" them.

- **Overall Task Flow counts steps two ways.** Its title says "The 20 steps that need your input";
  its stage table numbers builder steps 1–22 (Build 1–6, Validate 7–11, Ground truth 12–18, Prove it
  19–22); its own section headings run §0–§17 and do not match the step numbers ("Trigger the six
  baseline rollouts at step 12" sits under §9). `V2-01` section numbers are headings, not builder
  steps.
- **Rubric Writing's numbered lists continue across sections.** The three-condition test in §3 is
  numbered 4–6 and the twelve-point checklist in §12 is numbered 7–18 in the export. Read them as
  1–3 and 1–12.
- **Formatting residue.** Escaped markdown (`\-`, `\#`, `\[`), table rows whose bold category label
  runs into the next word (`**Outcome**the default`), and single-cell tables used as callout boxes.
