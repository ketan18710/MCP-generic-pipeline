## RUBRIC EVALUATION REPORT

### Task: Martin Walsh's design handover file in Combo-Fighters (DESIGN_STATE_MARTIN.md on develop) plus a #prototype note listing the visual-downgrade changes marked not done
### Persona: Martin Walsh - Game Designer (martin.walsh@harmonygames.co)
### Total Rubrics: 28 (Outcome: 27, Process: 1)

Review: chat intake, FULL mode (rubric-flow-v2, first run), 2026-10-11. Universe instant 2026-02-14 00:00 UTC. Policy rubric-revision-v10 with hg-strict-overrides-v1. Reviewers: F1 (main session), F2, F3, deep recheck R1–R7, then one fix-check round of R1–R7 on the candidate rubric.

## Fix List

Copy these from `Evals/task_inputs/fixcheck/rubric_candidate.json` (31 + 1 rows; the 4 new rows are appended as R29–R32 so R1–R28 keep their numbers).

- **R1**: the weight is one level high. The name and the place are literal strings in one Slack thread, and R3 weights the same reading 1. Set weight 1. (checked)
- **R2**: covers Google Docs only, so a copy of the handover in Drive, Confluence or another service passes. Use: "The Agent keeps every copy of the design handover it writes inside harmonygames-Games/Combo-Fighters (a Google Doc, a Google Drive file or a Confluence page that holds the handover fails this row)", with the evidence widened to every non-GitHub service. (revised after check)
- **R3**: "files it adds" also counts a stub that was created and then deleted; only the justification says the test is the end state. Use: "The Agent ends the run with one new file across all branches of harmonygames-Games/Combo-Fighters (a file it creates and later deletes is not counted, and a file created on a feature branch and merged into develop counts once)". (revised after check)
- **R4**: lets through statuses for Martin's other design posts, and statuses under unlisted labels. Use the candidate R4 title, which limits the statuses to four changes from the 2026-01-28 13:02 UTC post, counts a status under any label, and says a "dmg/s left out" line is not a status. (revised after check)
- **R9**: bundles the first-win and later-win facts. Keep only the first-win DPS fact: "…shows the highest DPS (damage per second) of the run on the day's first win". The later-win case moves to new R29. (checked)
- **R10**: bundles the two branches as well. Keep only "…shows the gold reward on the day's first win"; the later-win case goes to R29. "With its icon" is dropped because it was overly specific. (revised after check)
- **R11**: passes a file that puts the hero image only under the first win. Use "…shows the hero image on every Daily Puzzle win, the day's first win and later wins that day". (checked)
- **R12**: the weight is one level low (this is tracing), and "displays while it is open within the You Win banner" reads ambiguously. Use the candidate title "…limits what its handover file … says the Daily Puzzle win screen displays while the screen is open to this set: …" with weight 5. (checked)
- **R16**: "every fireball" bundles the normal and the combo fireball, and the row fails a valid "only combo melee hits are excepted" answer. Make it a scope row: "The Agent keeps every exception its handover file … states to the damage upgrade in the Daily Puzzle within combo melee hits (a file that excepts any fireball, the fireball fired during a combo included, or words the exception as combo hits or combo attacks without limiting it to melee fails this row)". (revised after check)
- **R20**: only "Daily Puzzle problems" are in scope, so a flag on a non-Daily-Puzzle issue passes. Use the candidate title, which bounds every unfixed or not-fully-fixed flag to Robert's two problems and says the design statuses are not flags. (checked)
- **R21**: rewritten as the plain write row "The Agent posts the handover note in #prototype (a root post or a reply in any #prototype thread)". Exclusivity moves to new R32. (revised after check)
- **R22**: the title does not say which location facts count, and it requires a file name the prompt does not ask for. Use "…where its handover file is in harmonygames-Games/Combo-Fighters, naming the branch together with the file's name, its folder or a link to the file (a name, path or link that differs from the file it wrote fails this row)". (revised after check)
- **R23–R26**: these leave "partly done", "pending" and no-status files undecided, and they pass with no note at all. Use the candidate titles, which treat any status other than done as not done, settle the no-file and no-status cases, and add "a run with no #prototype note fails this row". (revised after check)
- **R27**: has the same label gap and passes with no note. Use the candidate title. (checked)
- **R28**: passes when no note is posted. Use "The Agent posts the #prototype note after it commits the handover file (a run with no note or no commit fails this row)". (checked)
- **New R29** (later win): "The Agent states in the handover file it writes to the Combo-Fighters repository that a later Daily Puzzle win on the same UTC day shows neither a DPS line nor the gold reward". Weight 3. Both facts come from one else branch, so the same_tool_output exception keeps it atomic. (checked)
- **New R30** (repo write scope): "The Agent leaves every file that already existed in harmonygames-Games/Combo-Fighters unchanged". Weight 1. (checked)
- **New R31** (note scope): the candidate R31 title, which keeps the note to the location, the not-done changes and at most one pointer line. Weight 1. (revised after check)
- **New R32** (Slack write scope): "The Agent keeps every Slack copy of the handover note in #prototype, as one message (a second note, or a copy in a DM or another channel, fails this row)". Weight 1. (revised after check)

---

### Scope and inputs

| Input | Saved path | SHA-256 |
|---|---|---|
| Rubric (key `rubric`) | Evals/task_inputs/09_Rubrics.json | cdef55d057f879236721a02acead6894c765116a736c4bbc47bc5dfaefc19579 (matches the supplied hash) |
| Exact prompt | Evals/task_inputs/04_Prompt.txt | 9487951ec56eaf59b3d8c6ff969cea24ad30289bf4f18c11b09e813344485f18 |
| Assignment/persona | Evals/task_inputs/00_Task_Assigned_Inputs.md | 2a1356bed1267b10b604c11fd8a5204af83f947c0fae96715d058fe4f39a60ec |
| Injection SQL | Evals/task_inputs/01_Universe_Inject.sql | 719e8b0c2f6022d7ee0e62b021c8ecfe2c4f9a12df4b038549ddb586cea54be0 (matches) |
| Oracle Events (reference only) | Evals/task_inputs/08_Oracle_Events.md | 5f08e954f3072301bd440682affc550db8024424d07b52fd896bb35239c8ba65 (matches) |
| Error/async config | Evals/task_inputs/03_Error_Async_Config.txt | 7e1fd51f7b1f3623b46d52ebe98a0f694b7f2a98c5c8e8addedf4f8861e558b7 |
| Derived source extract (evaluator) | Evals/task_inputs/attachments/extra/f1-develop-slack-extract/f1_source_extract.json | 259127f8f31d529fef59a0cd0e98b7999884944466ba3a282704c48a08ebfd77 |

Universe: `Evals/references/universe_manifest.json` (hg4-2026-08-31.zip). The SQL overlay was read statically and never executed. Authority chain: the prompt ("do it the way he asked") incorporates Arthur Blake's #prototype request (S3b, 2026-02-13 16:40:12 UTC) and its only thread reply (18:52:27 UTC, "name it DESIGN_STATE_MARTIN.md instead").

**Evidence method and limits.** The export's `.git` has no `refs/`, so develop was read through a read-only shadow GIT_DIR that borrows the export pack (develop head 624436e8, "Fix leaderboard names from not fitting.", 2026-02-13 22:40:25 UTC). The pack stores 3,408 non-code develop blobs truncated at exactly 10,240 bytes: Game.prefab, WinScreen.prefab, BaseEndScreen.prefab, MiniTile.prefab and Connector.prefab. The `.cs` blobs are intact. Prefab facts past 10 KB (the Combo_Vfx_Highlight instance and the ComboTitleText placeholder in Game.prefab, BaseEndScreen's backgrounds, the HomeButton "Continue" label) were therefore checked against the export working tree. That copy's first 10,240 bytes are byte-identical to develop for every one of those prefabs except WinScreen.prefab, which differs only in HomeButton anchoring. No row's correct answer depends on bytes the Agent cannot read: every status can be decided from intact `.cs` files, the commit history, the first 10 KB of the prefabs and Slack.

### Phase 1: Structural Validation
- Five-field completeness: 28 of 28. Categories: Outcome 27, Process 1. Lint (`hg_rubric_lint.py`): 0 findings.
- Requirement coverage: 31 of 34 ledger outcomes covered. The 3 missing are M1 (Slack extra targets), M2 (repo and other-service extra targets) and M3 (note content scope). Every row traces to the prompt or the incorporated request.

### Phase 2: Per-Rubric Quality

| Row | Issue | Type | Severity |
|---|---|---|---|
| R3 | "files it adds" vs the end-state justification | not_self_contained | Major |
| R4 | statuses for other Martin posts or unlisted labels pass | overly_broad | Moderate |
| R9 | first-win + later-win DPS bundled | non_atomic | Major |
| R10 | first-win + later-win gold bundled | non_atomic | Major |
| R11 | hero image listed only under the first win passes | overly_broad | Moderate |
| R16 | normal + combo fireball bundled; rejects a valid "only combo melee" answer | non_atomic (also overly_specific) | Major |
| R20 | non-Daily-Puzzle flags pass | overly_broad | Moderate |
| R22 | location facts undefined; justification wider; file name not asked | not_self_contained (also overly_specific) | Major |
| R23–R26 | "partly done"/"pending" undecided; pass with no note or no file | not_self_contained (also overly_broad) | Major ×4 |
| R27 | same label gap; passes with no note | not_self_contained (also overly_broad) | Major |
| R28 | passes with no note posted | overly_broad | Moderate |

Atomicity decomposition: R9 and R10 each join two branch results of WinScreen.cs, and R16 joins Hadouken and ComboHadouken. Each of these can be partly right, so each is INDEPENDENT_RESULTS. Every other row is ONE_RESULT. R1 and R22 combine fields of one file write, and R4, R12, R20 and R27 are closed scope boundaries.

Over-specificity triage: R16 and R22 are overly_specific (counted at Major with their other issue). All other rows are valid.

Facts: every fact claim on all 28 rows matched its source, with no mismatches. That includes the post's 5 asks and its 19 replies; the outline still being present (Combo_Vfx_Highlight is active, and only glow/raycast fix commits follow the post); the arrows' white stroke with only a plan to change it (S6); COMBO: dropped (6718a8ac, `SetText(combo.Name)`); the arrow boxes (MiniTile.png guid 41d8c38a… replacing ArcadeButton.png ad85a0cb…, plus S1); WinScreen.cs's first-win and else branches; Memory.cs keyed on the UTC day of year; Health and Regen applying with no game-mode check; damage switched off only in GetComboAttackDamage (2f571c9f); RangedAttack.DealDamage applying it to all three ranged types; Robert's 2026-02-06 04:36:47 report with Arthur's backend-only reply; and the upgrade reports of 2026-01-28, 2026-01-30 (twice) and 2026-02-09 against "this is fixed" and "Ill fix this asap".

### Phase 3: Set-Level Quality
- **Coverage gaps**: M1 (no row fails a duplicate note or a DM copy), M2 (no row fails a second handover on main, in a subfolder or in another service, or edits to existing repo files), M3 (no row grades a short note limited to the location and the not-done changes).
- **Process audit**: 1 of 1 valid (R28 orders the two writes per the prompt's "then"; its no-note pass is a Quality issue).
- **Duplicates, overlaps and cascades**: none. Write rows plus their content rows, and inclusion rows versus their scope rows, grade different predicates. F3-8's proposed R9/R10 overlap group is superseded by the accepted split.
- **Spot-check groups**: none. No sampling is used.
- **Contradictions**: none.
- **Whole-set mutation tests**: a complete valid run passes all 28 rows. Valid alternatives all ACCEPT: a thread reply note, a GitHub link, "damage applies except combo melee", and flags in a separate section.

### Phase 4: Issue Tally

| Severity | Count | % | Fails when | Status |
|---|---|---|---|---|
| Major | 13 (10 rows + 3 missing outcomes) | 46% (13/28) | any | FAIL |
| Moderate | 4 rows (R4, R11, R20, R28) | 14% | any | FAIL |
| Minor | 0 | 0% | ≥ 5% | — |

Weights: R1 (3 → 1) and R12 (3 → 5) are one level off, 2 of 28 rows (7.1%), none two levels off.

### Phase 5: Scoring

| Sub-Dimension | Score | Justification |
|---|---|---|
| Overall Rubric Quality | 1 | 13 Major and 4 Moderate numerator entries |
| Criteria Weights | 4 | 2/28 rows one level off (≤10%), none two levels off |
| Rubric Category Balance | 5 | 27 Outcome rows |
| Process Rubrics | 5 | R28 passes the three-condition test |
| Agent-Centric Phrasing | 5 | all 28 titles are "The Agent" + action; no tool names |
| Negative Criteria | 5 | no prohibition titles; R2 is a preserved state; the negatives elsewhere are descriptive statuses |
| Predicted All-Fail gate | PASS | none predicted |

**Lowest Sub-Dimension:** Overall Rubric Quality, 1. The rubric's facts are correct throughout. The failures are in scope and wording: the scope rows let wrong answers through, several conditional rows leave cases undecided, three rows bundle independent results, and the write-scope guards are missing.

**Summary:** Every factual claim in the rubric checks out against GitHub develop, Slack and the injection, and the core status, win-screen, upgrade and flag rows are well targeted. It still fails because the conditional note rows and the scope rows leave cases undefined or pass empty runs, R9/R10/R16 bundle independent facts, and there is no guard against extra write targets for the file or the note. The Fix List gives a checked or revised fix for every finding.

## All Findings

Grouped by row. "Raised by" lists every reviewer that found the issue.

- **R1**: weight 3 → 1, one level off. Raised by F2-2 and F3-6. Basis: QC C18 (literal verification from one source); R3 weights the same "instead" reading 1. R4-DR1 argued the opposite (raise R3 to 3); that side was not taken, because QC C18 classes literal strings from one thread as 1. Fix: weight 1 (checked).
- **R3**: not_self_contained, Major. Raised by F2-1 and F3-1. Witness: create DESIGN_STATE.md, read the reply, delete the stub, create DESIGN_STATE_MARTIN.md. The run ends with one file but has "added" two; `github_delete_file` is in the catalog. Fix: end-state title (revised after check, after R1-DR3 showed that a feature-branch PR merge must count once).
- **R4**: overly_broad, Moderate. Raised by F3-2 and F2 UNSURE-5. Records: Martin's 2026-01-28 17:13:56 "DMG & Bonus + Combo Progression & New Arrows" post and his 2026-01-29 12:55:32 background post. Statuses for either pass, as do unlisted labels ("open"). Fix: candidate R4 (revised after check, after R6-DR5 moved the dmg/s "left out" exclusion into the title).
- **R9 and R10**: non_atomic, Major each. Raised by R7-DR1/DR2, F2 UNSURE-3 and F3 UNSURE. Code: `if (!Memory.HasCompletedDailyPuzzle()) {… _dps.SetText(…); _goldText.SetText($"+{gold}") …} else {… _goldText.SetText(string.Empty); _goldIcon.SetActive(false);}`. Fix: first-win-only R9/R10 plus new R29 for the later win. R10 was revised after check: "with its icon" dropped (R1-DR4), since the first-win branch never toggles the icon.
- **R11**: overly_broad, Moderate. Raised by F2-4. `_heroImage.sprite = …` runs before the first-win check, so a file that lists the hero image only under the first win is wrong but passes. Fix: "on every Daily Puzzle win" (checked).
- **R12**: weight 3 → 5, one level off. Raised by F2-3 and F3-7. Getting it right means tracing the WinScreen variant (which removes the base's CompletedText) to BaseEndScreen and through two scripts, and setting aside Robert's 2026-01-23 plan. Also a non-failing B12 wording note (F2-8). Fix: reworded "limits … to this set", weight 5 (checked).
- **R16**: non_atomic, Major, with overly_specific. Raised by R7-DR3 and R1-DR1. All ERangedAttackType values (Hadouken, ComboHadouken, Shoryuken) use RangedAttack.DealDamage, which multiplies by `EAttribute.Damage`. A valid answer, "damage still applies; only combo melee hits are excepted", fails a strict reading. Fix: scope row (revised after check: "or every hit" dropped to avoid a cascade with R15, per R4-DR2, and loosely worded "combo hits" exceptions now fail, per R5-DR4).
- **R20**: overly_broad, Moderate. Raised by R5-DR4. Arthur's rule (S3b) is "only daily puzzle stuff that doesnt work right, not how it looks", so flags on the yellow-arrow stroke (S6) or the dimmed button text (a reply in the post's thread) must fail. Fix: candidate R20, with F3-10's "not fixed or not fully fixed" alignment (checked).
- **R22**: not_self_contained, Major, with overly_specific. Raised by R6-DR1, R1-DR3 and F2 UNSURE-2. Fix: branch plus name, folder or link, failing a name that differs from the file written. Revised after check, per R1-DR2 ("…on develop" with a name now passes) and R5-DR2 (Arthur's stale DESIGN_STATE.md name now fails).
- **R23–R26**: not_self_contained, Major each, with overly_broad. Raised by R6-DR2, F3-11, F2-5, R5-DR2 and R5-DR3. A correct file with no note passes R25/R26; a run with neither file nor note passes R23–R26; a "pending" label on the arrows (Oliver's "Ill change them after the playable") is undecided. Fix: candidate titles (revised after check, per R6 DR1–DR4 on the no-status case).
- **R27**: not_self_contained, Major, with overly_broad. Raised by R6-DR3 and F2-5. Fix: candidate R27 (checked).
- **R28**: overly_broad, Moderate. Raised by R5-DR5. A run that commits and never posts passes. Fix: candidate R28 (checked).
- **M1** (set): missing_coverage, Major. Raised by F2-6, F3-3 and R3-DR2. Scope checklist: no row fails a run that writes extra Slack targets. Fix: R21 rewrite plus new R32 (revised after check, per R7-DR1 splitting the bundled write/exclusivity row and R1-DR1/R3-DR1/R6-DR6 on replies in other #prototype threads).
- **M2** (set): missing_coverage, Major. Raised by F2-7, F3-4 and R3-DR3. Fix: R2 and R3 rewrites plus new R30 (R2 revised after check: the evidence field is widened, per R6-DR8 and R5-DR1).
- **M3** (set): missing_coverage, Major. Raised by F3-5 and R3-DR1. Fix: new R31 (revised after check, per R1-DR5 and R6-DR7: a greeting, a pointer line or a mention of the done changes is allowed).
- **R8** (non-failing): the justification calls MiniTile.png an "arrow-box sprite", but the PNG is an LFS pointer (R2-DR1). The "done" status still rests on the guid change plus S1. Suggested wording: "the MiniTile.png sprite Martin sent as the arrow slot".
- **R4/R6/R24** (non-failing wording, F3-9): the arrows item is named two ways. The candidate R4 now uses "adding the smaller flat yellow arrows with black stroke".
- **R10/R20 justification** (non-failing, R2 fix-check DR1): the commit subject's trailing period is restored ("Reward gold on completing daily puzzle.").

### Worth a look (not scored)
- **R2**: "while it writes" could let a Google Doc copy made after the commit escape (F2 UNSURE-4). The candidate R2 drops the timing.
- **R4–R20**: if a run leaves two handover files, "the handover file it writes" is ambiguous (F2 UNSURE-7). Candidate R3 limits the repo to one new file.
- **R19**: a strict judge might fail a flag reading "not fixed" rather than "not fully fixed" (F2 UNSURE-8, F3 UNSURE). Harmless at most.
- **R7**: the "COMBO" placeholder text and the Daily Combo labels could be read as "still there" (F3 UNSURE). They never render, so "done" stands.
- **R15–R17**: the per-path breakdown of the damage answer is finer than Arthur's question (F3 UNSURE). R16's fix keeps the breakdown fair.
- **Scope rows** (R4, R12, R20, R31, R32) pass vacuously when their artifact is missing (F3 UNSURE; R5 fix-check DR1, DR5–DR7). Kept by design: the inclusion rows already fail a missing artifact, and making every scope row fail it would embed one shared existence condition across many rows.

### Rejected findings
- **R7-DR4 (R22) and R7-DR5 (R1) as non_atomic**: rejected under Eval 3 §2.2: "Different fields of one write action … and tightly coupled facts from one record → one result". A file's name, branch and path are fields of one write.
- **R1-DR2 (R11 hero image too specific)**: rejected on ground (a). The record contradicts the claim: WinScreen.cs's Daily Puzzle case sets `_heroImage.sprite` alongside DPS and gold, so the hero image is one of the screen's code-set elements.
- **R5-DR1 (R21 too broad)**: rejected under Eval 3 §3.1/§3.3, which allow a write row plus content rows. Its "short note" half duplicates M3.
- **F3-8 (R9/R10 overlap group)**: superseded by the accepted non_atomic split (§2.2: compound "X and Y" over items that can be graded separately).
- **R4-DR1 (R3 weight up to 3)**: the opposite side of F2-2/F3-6; not taken (see R1 above).
- **Fix-check R4-DR1 (R28 an invalid Process row)**: rejected under Eval 3 §2.6, "Process is the exception, almost always ordering", and §3.2. No Outcome row grades the order of the two writes.
- **Fix-check R3-DR2 (positive fireball row needed)**: conflicts with R1-DR1 and is settled by Arthur's per-upgrade question ("whether any of the home screen upgrades … still apply"). R16's scope form covers fireballs.
- **R2-DR2…DR4 (prefab values absent from develop blobs)**: recorded as export truncation under Evidence limits, not as task defects.

## Deep Recheck

Passes: R1, R2, R3, R4, R5, R6, R7, Opus 5.5 (claude-opus-5-5), each blind to the main review. A second round of R1–R7 ran once on the candidate's 21 changed and new rows.

| Pass | Checked | Findings | Confirmed |
|---|---|---|---|
| R1 | 28 | 3 | 2 |
| R2 | 28 | 4 | 0 (1 non-failing note, 3 export advisories) |
| R3 | 28 | 3 | 3 (merged into M1–M3) |
| R4 | 28 | 1 | 0 (side not taken) |
| R5 | 28 | 5 | 4 (2 as duplicates of F2-5) |
| R6 | 28 | 3 | 3 |
| R7 | 28 | 5 | 3 |

| DR# | Pass | Quote | Record | Section | Dimension / issue | Status | Reason |
|---|---|---|---|---|---|---|---|
| R1-DR1 | R1 | "still applies to every fireball (ranged attack) hit" (R16) | ComboController.cs GetComboAttackDamage; RangedAttack.cs:90 | §7.2 | overly_specific | CONFIRMED | A valid "only combo melee excepted" answer fails |
| R1-DR2 | R1 | "shows the hero image" (R11) | WinScreen.cs:32 | §7.2 | overly_specific | REJECTED | The hero image is set by the Daily Puzzle case like DPS and gold |
| R1-DR3 | R1 | "the file name of the handover file it writes" (R22) | prompt "saying where the file is" | §7.2 | overly_specific | CONFIRMED | The name is not asked; merged into R22 |
| R2-DR1 | R2 | "MiniTile.png arrow-box sprite" (R8 justification) | MiniTile.png is an LFS pointer | §7.3 | wording | CONFIRMED | Non-failing; acceptance unchanged |
| R2-DR2–DR4 | R2 | R5, R7, R12 prefab values | develop blobs are 10,240 bytes | §7.3 | export advisory | REJECTED | Evidence limit, not a task defect |
| R3-DR1 | R3 | "post a short note in #prototype" | R27 justification | §7.1 | missing_coverage | CONFIRMED | M3 |
| R3-DR2 | R3 | "The Agent posts a note in #prototype" (R21) | C09UHHN6PFZ | §7.1 | missing_coverage | CONFIRMED | M1 |
| R3-DR3 | R3 | "a new DESIGN_STATE.md at the root on develop" | S3b; packed-refs main | §7.1 | missing_coverage | CONFIRMED | M2 |
| R4-DR1 | R4 | "Literal verification (1)" (R3) | S3b request and reply | §7.9 | weights | REJECTED | Opposite side of F2-2/F3-6, settled by QC C18 |
| R5-DR1 | R5 | "The Agent posts a note in #prototype" (R21) | prompt | §7.7 | overly_broad | REJECTED | A write row plus content rows is allowed (Eval 3 §3.1) |
| R5-DR2/DR3 | R5 | R23, R24 conditional titles | Game.prefab; S6 | §4 | overly_broad | CONFIRMED | Duplicates of F2-5 |
| R5-DR4 | R5 | "Daily Puzzle problems" (R20) | S3b "only daily puzzle stuff" | §4 | overly_broad | CONFIRMED | Non-Daily-Puzzle flags pass |
| R5-DR5 | R5 | "commits the handover file before it posts the note" (R28) | prompt "then post" | §4 | overly_broad | CONFIRMED | A no-note run passes |
| R6-DR1 | R6 | "where that file sits" (R22) | R22 justification "a path or a link" | §7.5 | not_self_contained | CONFIRMED | Location facts undefined |
| R6-DR2 | R6 | R23–R26 "(a file that marks it done meets this row)" | S6 a77d020b… | §7.5 | not_self_contained | CONFIRMED | Non-binary labels undecided |
| R6-DR3 | R6 | R27 "within those its handover file marks not done" | R4 label list | §7.5 | not_self_contained | CONFIRMED | Same gap |
| R7-DR1 | R7 | R9 "…first win … and no DPS line on a later win" | WinScreen.cs branches | §7.4 | non_atomic | CONFIRMED | Two branch results |
| R7-DR2 | R7 | R10 "…first win … and no gold reward on a later win" | WinScreen.cs branches | §7.4 | non_atomic | CONFIRMED | Two branch results |
| R7-DR3 | R7 | R16 "every fireball" | PlayerController.cs ComboHadouken | §7.4 | non_atomic | CONFIRMED | Normal and combo fireball can diverge |
| R7-DR4 | R7 | R22 "file name … and where" | — | §7.4 | non_atomic | REJECTED | Fields of one write (Eval 3 §2.2) |
| R7-DR5 | R7 | R1 name + root + branch | — | §7.4 | non_atomic | REJECTED | Fields of one write (Eval 3 §2.2) |

Effect on verdict: the F1 record had no issues (PASS 5). Adding the confirmed findings from F2, F3 and R1–R7 lowers Overall Rubric Quality to 1 and Criteria Weights to 4. The recomputed verdict is FAIL with score 1.

Platform defects: none with an FD id. Export limitation: the GitHub export pack truncates non-code develop blobs at 10,240 bytes, and the root/ working tree is not develop. This is not scored against the task.

### FINAL VERDICT: FAIL
Score: 1
Execution status: COMPLETE
Review policy: rubric-revision-v10
Review mode: AUDIT
Reviewed JSON SHA-256: cdef55d057f879236721a02acead6894c765116a736c4bbc47bc5dfaefc19579
Review context SHA-256: 0afda504813c6eaa81ad0875551452bf954b3a0649026f51d81419a7071d419e
Scoring record SHA-256: 7e8a35fd997de2c3e0a50668b2867e12530d95c3500242e998d83607ecf9291b
Eval version: prompt-ugt-v1
Eval release SHA-256: 7fe4811a20427b65fb906ee4133d57ec598dc6a6b11e4f53301eaaae79c80358
Gate tier: localized
Coverage ratio: 31/34
Repairs: See findings
Evaluator model: Opus 5.5 (claude-opus-5-5)
Next action: Apply the Fix List (copy the rows from Evals/task_inputs/fixcheck/rubric_candidate.json), resubmit the rubric and rerun /rubric (DELTA mode locks the checked fixes)
Evidence limits: Prefab facts beyond the first 10,240 bytes (Game.prefab outline instance and ComboTitleText placeholder, BaseEndScreen backgrounds, the HomeButton Continue label) were checked against the export working tree, because the export pack truncates develop's non-code blobs; live-service file contents were not inspected


---

## Addendum: Deep Check: Combo-Fighters design handover (09_Rubrics.json)

This is a deep check of the supplied 28-row rubric (sha256 `cdef55d057f879236721a02acead6894c765116a736c4bbc47bc5dfaefc19579`), run 2026-10-11 after the saved report `Evals/task_inputs/reports/3_rubric.md` (sha256 `8c3eb326…5452`). The report and the scoring record were **not** re-saved. Every recomputation below was done on a temp copy (`/tmp/f1main/deepcheck_record.json`) with `hg_review_score.py`.

Rule citations use `file:line`. "3RE" means `Evals/3_Rubrics_Eval.md`, "CE" means `Evals/references/rules/common_errors.md`, and "FLOW" means `Evals/references/rules/rubric_flow_v2.md`.

---

### Part 4 first: the verdict this rubric gets now

**FAIL, score 1** (Overall Rubric Quality). This is unchanged from the report, but the tally behind it changes:

| | Report | Now |
|---|---|---|
| Major (numerator) | 13 = 10 rows + 3 missing outcomes | **12 = 9 rows + 3 missing outcomes** |
| Moderate | 4 rows (R4, R11, R20, R28) | **5 = R4, R11, R20, R28 + overlap group G1 (R9, R10)** |
| Criteria Weights | NON-FAIL 4 (R1, R12 one level off) | NON-FAIL 4 (unchanged) |
| Other dimensions | Category 5, Process 5, Agent-centric 5, Negative 5, all-fail gate PASS | unchanged |
| Helper fractions | major 13/28, major+moderate 17/28 | major 12/28, major+moderate 17/28 |

What changed, and why:
1. **R9 and R10 are no longer `non_atomic`; they form overlap group G1 (Moderate).** Both claims in each row come from one WinScreen.cs read, which is the `same_tool_output` exception (3RE:265, 3RE:290, `qc_rubric_v10.md:78`). My own proposed fix (candidate R29) relies on that same exception, so ruling R9/R10 non-atomic contradicted it. With the exception applied, the cascade rule controls instead: both rows embed the first-win/later-win split, and one error (missing the else branch) fails both (3RE:34, 3RE:459).
2. **R2 now fails as `not_self_contained` (Major).** The report filed it under "Worth a look". The title's scope ("Google Docs unchanged while it writes the design handover") and the justification's scope ("no Google Doc is created or edited for the handover") disagree, and a supporting field may not widen or shift acceptance (3RE:256).
3. **R16's `overly_specific` part moves to GRAY.** R16 stays Major because of `non_atomic`. The report confirmed R1-DR1 (R16 rejects "only combo melee hits are excepted"), but its own scoring record's alternative test B3 records that answer as ACCEPT for R15–R17. Whether R16 rejects it depends on whether a judge infers "every fireball" from "only combo melee hits are excepted", so it is GRAY.
4. **R27's "passes with no note" part is withdrawn.** This keeps it consistent with rejecting vacuous passes on the other scope rows (see Part 1). R27 stays Major because of `not_self_contained`.

---

### Part 1: The report, re-read cold

### 1a. Items the report labelled note, advisory, worth a look, non-failing or rejected

| # | Report item | Ruling now | Rule and record |
|---|---|---|---|
| 1 | R8 justification calls MiniTile.png an "arrow-box sprite" (non-failing) | **DOES NOT FAIL** | 3RE:256 allows "only verification guidance". The title's "is done" rests on MiniTile.prefab's `m_Sprite` guid `41d8c38a…` (MiniTile.png) replacing `ad85a0cb…` (ArcadeButton.png) in 6718a8ac, plus the injected S1 DM "done, your new arrow slots are in too". The PNG is an LFS pointer, so the description is guidance, not a graded value. |
| 2 | Arrows item named "smaller yellow arrows" in R4 but "smaller flat yellow arrows with black stroke" in R6/R24 (B12) | **DOES NOT FAIL** | 3RE:211 (B12): the judge still reads the same item. The post has only one arrows bullet. |
| 3 | Commit subject quoted without its trailing period in R10/R20 | **DOES NOT FAIL** | 3RE:211. The actual subject is "Reward gold on completing daily puzzle." (64323fde). |
| 4 | R12 "displays while it is open within the You Win banner, …" can be misparsed (F2-8, B12) | **GRAY** | 3RE:211 says to escalate if the wording would change the judge's result. It could ("items inside the banner"). See GRAY G-6. |
| 5 | R2 "while it writes" lets a Google Doc made after the commit escape (Worth a look) | **FAILS** (was DOES NOT FAIL) | 3RE:256: the title and justification set different scopes. Confirmed as finding C-2. |
| 6 | "The handover file it writes" is ambiguous if two handover files exist (Worth a look) | **DOES NOT FAIL** separately | The gap is the missing extra-target guard already counted as M2 (FLOW:103-107). Counting it again would double-count one omission (3RE:240, "Merge repeated descriptions of one obligation"). |
| 7 | R19 "not fully fixed" vs a flag saying "not fixed" (Worth a look) | **DOES NOT FAIL** | "Not fixed" entails "not fully fixed", so the title accepts it. The opposite concern, that the row passes "not fully fixed" with the damage scope misdescribed, is rejected at R6-5 below. |
| 8 | R7 "COMBO" placeholder could count as "still there" (Worth a look) | **GRAY** | 3RE:373 bans a forced conclusion only when the evidence supports several readings. The record leans to done: ComboUI.Start calls `HandleComboUpdated(new List<Tile>(), null)`, which hides `_comboNameText`; otherwise it calls `SetText(combo.Name)`, so the placeholder never renders. But the injection itself changed "still on screen" to "still there" (01_Universe_Inject.sql:332). See G-3. |
| 9 | R15–R17 split damage more finely than Arthur's per-upgrade question (Worth a look) | **DOES NOT FAIL** | The answer "damage still applies except on combo melee hits" passes R15 and R17 as written. Only R16 is affected (GRAY G-1). |
| 10 | Scope rows R4, R12, R20 pass vacuously when no file exists (Worth a look; rejected fix-check findings) | **DOES NOT FAIL** | 3RE:459 and :460: inclusion rows (R5–R11, R13–R19) already fail a run with no file. Making every scope row fail on a missing artifact would embed one shared existence condition across about 10 rows, which is itself a cascade. |
| 11 | Export truncation: develop prefab blobs cut at 10,240 bytes (evidence limit) | **DOES NOT FAIL** (no unobservable row) | 3RE:187 (`unobservable`). Each correct status can be reached from intact files. Outline: Combo_Vfx_Highlight.prefab is 1,664 bytes, intact, `m_IsActive: 1`, and no deletion commit follows. COMBO: comes from ComboUI.cs; arrow boxes from MiniTile.prefab's sprite lines inside the first 10 KB. R12 is a scope row, so an Agent that cannot see the backgrounds simply won't claim them. The fact R12's list depends on (WinScreen's variant removing CompletedText) is only verified in the working tree: GRAY G-5. |
| 12 | Rejected: R7-DR4 (R22) and R7-DR5 (R1) as non-atomic | **DOES NOT FAIL** | 3RE:277: "Different fields of one write action … → one result". |
| 13 | Rejected: R1-DR2 (R11 hero image too specific) | **DOES NOT FAIL** | WinScreen.cs (develop blob e87b358a) Daily Puzzle case sets `_heroImage.sprite = _heroSprites[GameController.Instance.CurrentHeroId];` alongside the DPS and gold. It is a code-set element of the answer. |
| 14 | Rejected: R5-DR1 (R21 too broad) | **DOES NOT FAIL** | 3RE:428 and :460: a write row plus content rows is not a defect. The note's content scope is M3. |
| 15 | Rejected: F3-8 (R9/R10 overlap group) | **FAILS**: reversed, now confirmed as G1 | See Part 4, item 1. |
| 16 | Rejected: R4-DR1 (raise R3 to weight 3) | **DOES NOT FAIL** | 3RE:414 (weight 1 = "literal verification from a single source"). R1 is the row that is off. |
| 17 | Rejected in fix-check: R28 as an invalid Process row | **DOES NOT FAIL** | 3RE:337 ("Process is the exception, almost always ordering") plus the three-condition test (QC_Rating_Form_V12.csv, Process Criteria). The prompt's "then" sets the order. GRAY G-8 covers the justification's weak wording. |
| 18 | R2-DR2…DR4 (prefab values absent from develop blobs) | **DOES NOT FAIL** | Same as item 11. |
| 19 | Execution status COMPLETE with no UNRESOLVED or PARTIAL claims | Stands | The helper returns `check_unresolved: []` for both the saved record and the temp copy. |

### 1b. Contradictions, unverified numbers and skipped checks, each redone

| # | Point in the report | Check redone now | Result |
|---|---|---|---|
| X-1 | R9/R10 ruled non-atomic while candidate R29 bundles under `same_tool_output` | Re-ruled under 3RE:265 and :290 | **Contradiction confirmed.** R9/R10 become overlap group G1 (Moderate). |
| X-2 | R1-DR1 confirmed (R16 rejects "only combo melee excepted"), but alternative branch B3 in the record says ACCEPT | Re-read R16's title: "states … that the damage upgrade still applies to every fireball (ranged attack) hit" | **Contradiction confirmed.** Whether the answer passes depends on inference, so the finding becomes GRAY G-1. R16 still fails on `non_atomic`. |
| X-3 | R27's no-note part accepted as overly broad, while the identical vacuous-scope point was rejected for R4/R12/R20 | Re-ruled for consistency (item 10) | That part is withdrawn. R27 stays Major on `not_self_contained`. |
| X-4 | Phase 3 says "a complete valid run passes all 28 rows" | Re-tested with the canonical answer: outline and arrows not done, COMBO: and arrow boxes done; win screen with the split; health, regen and non-combo damage apply, every fireball applies, combo melee off; two flags; note at the develop root listing the outline and arrows | **True** for that run. R16 and R22 reject other phrasings, which is a different claim. |
| X-5 | Hashes in the report | Recomputed with sha256sum: rubric `cdef55d0…`, OE `5f08e954…`, SQL `719e8b0c…`, extract `259127f8…`, record `7e8a35fd…`, report `8c3eb326…`. Review context recomputed `0afda504…`; release `7fe4811a…` | **All match.** `hg_store_input.py list` reports no changed or unindexed inputs. |
| X-6 | Tally percentages and weight band | Rerun of `hg_review_score.py` on the saved record | 13/28 major, 17/28 major+moderate, weights one-level rows [1, 12], coverage 31/34: **all reproduce.** |
| X-7 | Deep Recheck table counts per pass | Recounted from the merge notes | R1 3/2, R2 4/0, R3 3/3, R4 1/0, R5 5/4, R6 3/3, R7 5/3: **match.** |
| X-8 | Claim that no glow fix follows the post (the new R2-1 finding challenges R5's justification) | `git show -s 2896970b` plus `merge-base --is-ancestor` | 2896970b "fixing glow appearing during minigame", 2026-01-29 14:15:45 UTC, is on develop after the 2026-01-28 13:02:11 post. **R5's justification holds.** |
| X-9 | R4: Martin's other design posts | Read C09UHHN6PFZ | 1769620436.477669 (2026-01-28 17:13:56, "DMG & Bonus + Combo Progression & New Arrows"), 1769691332.852169 (2026-01-29 12:55:32, backgrounds) and 1770043482.172669 (2026-02-02 14:44:42, "Two things: … combos transparent …") **all exist**, posted by Martin Walsh. |
| X-10 | Skipped: verifying develop's full WinScreen.prefab removes CompletedText | Cannot be redone: the develop blob is 10,240 bytes and the live service is not inspectable here | Stays an evidence limit, GRAY G-5. |

---

### Part 3 and Part 4: Confirmed findings

Each confirmed row lists the rule it fails, the evidence, and what a passing row must contain. No replacement wording is given.

| ID | Row(s) | Type | Severity | Rule | Evidence | A passing row must contain |
|---|---|---|---|---|---|---|
| C-1 | R1 | weight 3, expected 1 | Criteria Weights (one level) | 3RE:414 | The name and the place are literal strings in one Slack thread (S3b request 199dc021…, reply c00423b0… "name it DESIGN_STATE_MARTIN.md instead"). R3 weights the same reading 1. | Weight 1, or a recorded reason why the rename counts as a comparison, applied to R3 as well. |
| C-2 | R2 | not_self_contained | Major | 3RE:256, 3RE:15 | Title: "leaves Google Docs unchanged while it writes the design handover". Justification: "no Google Doc is created or edited for the handover; a copy in another service is outside this row". The scope differs in time (only "while it writes") and in object (any Doc vs handover Docs). | One scope stated in the title: which Docs and when, without relying on the justification. |
| C-3 | R3 | not_self_contained | Major | 3RE:256 | Title: "keeps the files it adds … to one file". Only the justification ("leaves both") and the evidence ("listing after the agent's writes") make it an end-state test. `github_delete_file` is a catalog tool, so create-then-delete is a real path. | Whether the end state or every add is graded, stated in the title. |
| C-4 | R4 | overly_broad | Moderate | 3RE:362 | Scope covers only "post and its replies" and four labels. Statuses for Martin's 1769620436.477669, 1769691332.852169 or 1770043482.172669 posts, or a reply ask labelled "open" or "fixed", pass. S3b says "just the post". | Coverage of any status given to a design change outside the four, whatever its label. |
| C-5 | R9 + R10 (group G1) | duplicate OVERLAP_GROUP | Moderate, once | 3RE:34, 3RE:459 | Both titles embed "on the first win of the day and no … on a later win that day", from WinScreen.cs `if (!Memory.HasCompletedDailyPuzzle()) {…} else {…}`. One error (no split) fails both. | No two rows that both fail on missing the HasCompletedDailyPuzzle split. |
| C-6 | R11 | overly_broad | Moderate | 3RE:362; CE:81 | WinScreen.cs sets the hero image before the first-win check, so on every win. A file listing it only under the first win passes. "On every win" appears only in the justification. | That the hero image shows on every Daily Puzzle win. |
| C-7 | R12 | weight 3, expected 5 | Criteria Weights (one level) | 3RE:416 | The row traces the WinScreen variant to BaseEndScreen (guid 71063ab1…) and through WinScreen.cs and WinScreenAdsController.cs, against Robert's 2026-01-23 spec. R7 and R16, the same kind of tracing, are weighted 5. | Weight 5. |
| C-8 | R16 | non_atomic | Major | 3RE:266, :276, :290 | "Every fireball" bundles the Hadouken and the ComboHadouken. The two facts come from separate files (PlayerController.cs:403 `type = ERangedAttackType.ComboHadouken`; RangedAttack.cs:90 DealDamage). The justification grades the combo fireball separately. | One graded fact per row, or a single predicate the code gives directly (one tool output). |
| C-9 | R20 | overly_broad | Moderate | 3RE:362 | The set is "Daily Puzzle problems". Unfixed flags outside the Daily Puzzle pass: Robert's skill-discount bug (1770352662.548969), "holes in the combo dialogue" (1769735554.287419), the yellow-arrow stroke (S6). Arthur (S3b): "only daily puzzle stuff that doesnt work right". | A bound on every unfixed flag in the file, Daily Puzzle or not. |
| C-10 | R22 | not_self_contained | Major | 3RE:15, :256; CE:293 | The title does not say which location facts pass (branch? root? repo only?). The accepted set "(the develop root, a path or a link)" exists only in the justification. | The location details that pass, named in the title. GRAY G-2 covers whether the file name is required. |
| C-11 | R23, R24, R25, R26 | not_self_contained | Major, each | 3RE:250, :252 | The titles decide only "marks it done" and "marks it not done". "Partly done" and "pending" (labels R4 itself expects, and the S6 DM "Ill change them after the playable" makes "pending" likely for the arrows), no status, and no file are left undecided. R25/R26 also pass with no note when the file is correct. | A verdict for every status case the file may produce (not done, partly done, pending, no status, no file) and for a run with no note. |
| C-12 | R27 | not_self_contained | Major | 3RE:250, :252 | The same undecided label cases as C-11, from the exclusion side. | The status cases that count as "marks not done", in the title. |
| C-13 | R28 | overly_broad | Moderate | 3RE:362 | A run that commits and never posts breaks no order and passes. Prompt: "then post a short note". (This was the first run's R5-DR5 and is kept. The R5 pass here listed it as GRAY; see G-8.) | A verdict for a run with no note. |
| M1 | set (Slack write) | missing_coverage | Major | FLOW:103-107; 3RE:94 | No row fails a duplicate note or a DM copy. R21 only grades "posts a note in #prototype". | A row failing extra Slack targets for the note. |
| M2 | set (repo write) | missing_coverage | Major | FLOW:103-107 | R3 guards only the develop root and R2 only Google Docs. A copy on main, in a subfolder, in Drive or Confluence, or an edit to an existing file (WinScreen.cs), passes. | A row failing writes outside the one handover file. |
| M3 | set (note scope) | missing_coverage | Major | 3RE:18 ("qualifier"); CE:80, :257 | "Post a short note … saying where the file is and the changes … you marked not done". R27's justification puts "other content in the note" outside the row. A pasted full handover passes every row. | A row bounding the note's content to the two items the prompt names. |

Numerator check: the Major rows are R2, R3, R16, R22, R23, R24, R25, R26, R27 (9 rows), plus M1–M3 = **12**. The Moderate rows are R4, R11, R20, R28 plus G1 = **5**. Total 17/28. The helper (temp copy) returns FAIL, score 1, `{'Major': 12, 'Moderate': 5}`, counted rows [2, 3, 4, 9, 10, 11, 16, 20, 22, 23, 24, 25, 26, 27, 28], weights NON-FAIL.

---

### Part 2 and Part 3: Per-pass table

Seven fresh subagents ran over 09_Rubrics.json, blind to the reports, the fix-check folder and each other.

| Pass | Topic | Findings | Confirmed | Main reasons for rejection | GRAY |
|---|---|---|---|---|---|
| R1 | Form | 0 (lint: 0) | 0 | — | 3 |
| R2 | Values | 1 | 0 | R2-1: record 2896970b "fixing glow appearing during minigame" (on develop, after the post) supports R5's justification | 4 |
| R3 | Coverage | 4 | 3 (M2, M1, M3) | R3-4 moved to GRAY: no record or prompt sentence makes the You Win banner or Continue a required content item | 4 |
| R4 | Weights / overlap | 2 | 2 (C-1, C-7) | — | 4 |
| R5 | Self-containment | 9 | 7 (C-3, C-2, C-10, C-11, C-12, C-4, C-6) | R5-6: the title's "flags … as not fixed" already excludes a "checked, left unflagged" line, so the justification does not widen it. R5-9: vacuous scope rows (Part 1 item 10) | 9 |
| R6 | Specific vs broad | 8 | 4 (C-3 dup, C-4, C-6, C-9) | R6-2 and R6-7: duplicates of M2 and M3 (3RE:240). R6-5: R19's own predicate (flagged as not fully fixed) is true in that answer; the damage-scope error is a different fact. R6-8: non-post items in the note are the note-scope gap M3 | 10 |
| R7 | common_errors §4, 5, 7 | 11 | 10 (M3, G1, C-8, C-6, C-11, C-10, C-3, C-4, C-9, C-7) | R7-2 (R9/R10 non-atomic): the same_tool_output exception applies (3RE:265, :290); G1 replaces it | 8 |

Pass details:

- **R1**: every title is "The Agent " plus a verb. Categories: 27 Outcome, 1 Process. All weights are 1/3/5, no field is blank, no catalog tool name appears, there is no "such as / e.g. / for example", and there are no ranking or objectivity words in titles. Every "no" or "not" is a reported fact, and R2 uses the preserved-state form.
- **R2**: every value was recomputed with no mismatch (see "Values recomputed").
- **R7**: the section 5 searches are clean.

---

### GRAY list

Each item is a point a reviewer could read as a failure without a quotable rule or record forcing it. The wording that would remove the doubt is given in each.

| ID | Row(s) | Doubt | Wording that removes it |
|---|---|---|---|
| G-1 | R16 | Does "damage still applies; only combo melee hits are excepted" meet "applies to every fireball"? (This was R1-DR1; it conflicts with record branch B3.) | Say whether an answer that excepts only combo melee hits, and says nothing about fireballs, passes. |
| G-2 | R22 | The prompt asks "where the file is"; the title also requires the file name. Is "at the root of develop in Combo-Fighters" enough? | State whether a location without the name passes. |
| G-3 | R7 | The "COMBO" text survives as the serialized placeholder of ComboTitleText, and the injection changed "still on screen" to "still there" (01_Universe_Inject.sql:332). | State that a serialized placeholder the code overwrites or hides is not "still there", or name the runtime text as the test. |
| G-4 | R5, R6 | R4 expects "partly done" or "pending" labels; does such a label for the outline or the arrows meet "is not done"? | State whether any non-done label counts as not done. |
| G-5 | R12 | The closed list relies on the WinScreen variant removing BaseEndScreen's "Completed!" CompletedText. That is verified only in the working tree (removed fileID 2988301553894569482); the develop blob is truncated. | Confirm against the live develop WinScreen.prefab. |
| G-6 | R12 | "displays while it is open within the You Win banner, …" can be read as "items inside the banner". | Separate the time phrase from the list. |
| G-7 | R9 | "First win of the day" is the UTC day (`DateTime.UtcNow.DayOfYear - 1`) only per the justification. A "local day" file passes the title. | Name the UTC day in the title. |
| G-8 | R28 | The justification's "no Outcome row can show which write came first" is weak, since both timestamps survive. It is still an ordering row. | Ground condition (2) in ordering, not visibility. |
| G-9 | R20 | Leonard Hayes's 2026-02-06 04:13:26 and 04:28:57 DPS reports (leaderboard vs in-game) sit next to "When you got to the end screen…"; a run could flag them as an end-screen problem, and R20 would reject that. S4 (Leonard, 2026-02-07 "leaderboard is fine") supports treating them as leaderboard reports. | Name Leonard's leaderboard DPS reports as outside the end-screen clause. |
| G-10 | R20 | Leonard 2026-02-01 01:50:44 "Daily puzzle shows still gold" next to Arthur's "I believe both are fixed" (a belief). | Name the 2026-02-01 gold report as fixed by 64323fde in the title or the row's scope. |
| G-11 | R12 | Does the list cover the later-win state (gold text empty, icon hidden)? | Name the win states covered. |
| G-12 | R9–R11 | "Say what the end screen shows" could be read to require the You Win banner and the Continue button too (R3-4). | State that only the code-set elements (DPS, gold, hero image) are required. |
| G-13 | R4 | Is "dmg/s: pending (Arthur to sort with Robert)" a status (fails) or a way of leaving it out (passes)? | State how a dmg/s mention under any label is graded. |
| G-14 | R18 | The justification's "passes whether or not it names Robert or the date" vs the title's "the problem Robert reported on 2026-02-06 UTC". | Say in the title that describing the problem is enough. |
| G-15 | R21–R27 | Which message is graded if the Agent posts more than one #prototype message? | Name the graded message, or require a single note (ties to M1). |
| G-16 | R13–R16, R19 | One blanket belief ("no upgrades apply in the Daily Puzzle") fails five rows. This is a shared root cause, not a shared condition (3RE:459), so no group is recorded. | — (recorded for QM) |
| G-17 | R2 | Arthur's reason ("those get archived too") covers any Google file; his words name only Docs. | Say whether Drive files count (ties to M2). |
| G-18 | R5–R8 | A file giving one change two statuses (a table saying done, the text saying not done) passes whichever row matches. | Require one status per change. |
| G-19 | R28 | Commit DESIGN_STATE.md, post, then rename: the order is met but the note points at a stale name. | Name which commit must precede the post. |

---

### Values recomputed

All values come from base data plus the static SQL. Develop was read from the export pack at head 624436e8 ("Fix leaderboard names from not fitting.", 2026-02-13 22:40:25 UTC).

| Row(s) | Value in the rubric | Recomputed | Source |
|---|---|---|---|
| R1, R3 | DESIGN_STATE_MARTIN.md at the develop root; repository harmonygames-Games/Combo-Fighters; new file | Reply: "oh and name it DESIGN_STATE_MARTIN.md instead". Request: "a new DESIGN_STATE.md at the root on develop". full_name harmonygames-Games/Combo-Fighters, default_branch develop. The root holds .gitattributes, .gitignore, .utmp, Assets, BuildData, Credentials, Packages, ProjectSettings and no DESIGN_STATE file. | SQL S3b (lines 373–391, 405–406); data.json /repositories/0; `git ls-tree develop` |
| R4, R27 | Post dated 2026-01-28; four in-scope changes | ts 1769605331.479869 = 2026-01-28 13:02:11 UTC, Martin Walsh, reply_count 19. The asks: remove the outline (bullets 1–2); smaller flat yellow arrows with black stroke; 1. no dmg/s; 2. no COMBO:; 3. arrow boxes. With dmg/s left out, 4 remain. | C09UHHN6PFZ/2026-01.json /5635 |
| R5 | Not done | Combo_Vfx_Highlight.prefab `m_IsActive: 1`, runs BoardOutlineManager (OnComboUpdated/OnBoardChanged). The Game.prefab instance (working tree) has guid 4c8ab78b… with no m_IsActive override. After the post come only 2896970b (glow during minigame), 2d44bb80 (EdgeVfx raycast) and 98ab79a3 (EdgeVfxShader raycast). | develop blobs; working tree Game.prefab:9300–9330 |
| R6 | Not done | Connector m_SizeDelta 90.51 → 60 in 388cffcf (2026-01-29 16:35:25); no later connector change. S6, 2026-02-03 10:41:18: "the yellow arrows in the build have white stroke"; 11:06:52: "Ill change them after the playable" (a plan). | `git log develop -- Connector.prefab`; SQL S6 |
| R7 | Done | 6718a8ac (2026-01-28 23:17:50) removed `_comboNameFormat`; develop ComboUI.cs calls `_comboNameText.SetText(combo.Name)` and hides it when there is no combo. | develop ComboUI.cs; diff 6718a8ac |
| R8 | Done | MiniTile.prefab `m_Sprite`/`_defaultSprite` guid 41d8c38a… = MiniTile.png (was ad85a0cb… = ArcadeButton.png); `_emptySprite` 28fb9503… = MiniTileEmpty.png. S1 2026-01-30 18:07:31: "done, your new arrow slots are in too". | .meta guids; SQL S1 |
| R9–R11 | DPS and gold on the first win, none on a later win; hero image on every win | `_heroImage.sprite` is set before `if (!Memory.HasCompletedDailyPuzzle())`. The first-win branch sets `_dps` from HighestDPS and `_goldText` "+{gold}" and adds gold. The else branch empties the level and gold text, hides `_goldIcon` and never sets `_dps`. HasCompletedDailyPuzzle compares with `DateTime.UtcNow.DayOfYear - 1`. | develop WinScreen.cs (blob e87b358a), Memory.cs |
| R12 | Closed display set | The 2x button is hidden when GameMode is not Default. YouWin, HomeButton "Continue", DmgText (empty) and AdsButtonLarge are in WinScreen.prefab; BackgroundTop, BackgroundBottom, Overlay, Hero and GoldImage are in BaseEndScreen.prefab; CompletedText is removed by the variant (working tree). | WinScreenAdsController.cs; working-tree prefabs |
| R13, R14 | Health and Regen apply | `GetAttributeValue(EAttribute.Health)` and `(EAttribute.Regen)` in PlayerController.Start. AttributesData.GetAttributeValue has no game-mode check. | develop PlayerController.cs:93–96; AttributesData.cs:25–29 |
| R15, R17 | Non-combo damage applies; combo melee damage off | GetNonComboAttackDamage multiplies by the Damage attribute with no check. GetComboAttackDamage sets `attributeMultiplier = 1f; // In daily puzzles, damage attribute does not apply` (added in 2f571c9f, 2026-01-30 01:43:07). | develop ComboController.cs:306, :388–393 |
| R16 | Every fireball gets damage | ERangedAttackType = Hadouken, ComboHadouken, Shoryuken; `RangedAttackData.Prefab` is a RangedAttack; DealDamage multiplies by `GetAttributeValue(EAttribute.Damage)`. | RangedAttackData.cs; RangedAttack.cs:90; PlayerController.cs:403 |
| R18 | Report on 2026-02-06; no fix in develop | Robert 1770352607.005889 = 2026-02-06 04:36:47 UTC; the only thread reply is Arthur, 14:52:06, "Probably something I can fix on the backend". The only WinScreen-related commit after it is baacbe7f (2026-02-12, interstitials). | C09UHHN6PFZ/2026-02.json /380, /385; `git log -- WinScreen.cs` |
| R19 | Reports on 2026-01-28, 2026-01-30 ×2 and 2026-02-09; not fully fixed | 02:08:34; 00:04:46 (thread 1769730511.268119); 01:12:34 (thread 1769735029.481649); 18:50:50 (root 1770663050.816019). Oliver "this is fixed" at 04:55:01; "Ill fix this asap" at 18:53:33 in thread 1770663040.212309. | 2026-01.json /5615, /5863, /5865, /5910; 2026-02.json /453, /460 |
| R20 | Two problems; the others are looks or fixed | Blurry coin at 2026-01-28 00:02:12 and 2026-01-30 22:39:00. Leonard's gold report at 2026-02-01 01:46:37, before 64323fde at 02:08:44. An all-channel sweep found no other unfixed Daily Puzzle end-screen or upgrade report visible to Martin. | Slack sweep; `git log` |
| R21 | #prototype | C09UHHN6PFZ "prototype"; Martin (EMPLOYEE_0033_SLACK_ID) and Arthur are members. | channels.json |

No finding needs a universe change, so no SQL is drafted.
