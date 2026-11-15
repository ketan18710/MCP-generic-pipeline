# Addendum: Deep Check — rubric `Evals/task_inputs/09_Rubrics.json` (28 rows), SHA-256 cdef55d057f879236721a02acead6894c765116a736c4bbc47bc5dfaefc19579

Report re-read cold: `LOCAL_REPORT.md` with `LOCAL_record.json` (record SHA-256 6b10b539…, recomputed and matching). The report stands as saved; this file is the addendum. Part 2's seven passes are `D1.md`–`D7.md`, adjudicated in Part 3. Paths below are relative to the workspace. QC Appendix lines cite `Docs_text/QC_Centralized_Spec_Doc__Appendix_-_Criteria_Error_Wei.tsv` (line N is the sheet's row N; weight rows C18–C20 are lines 16–18). Rubric Writing lines cite `Docs_text/Original_Conference_Guidelines_-_Rubric_Writing.txt`. "X" is the extract `Evals/task_inputs/attachments/extra/f1-develop-slack-extract/f1_source_extract.json`; "SQL L" is `Evals/task_inputs/01_Universe_Inject.sql`.

## Part 4 first: the verdict this rubric gets now

| | Report (`LOCAL_score.json`) | Now (`DEEP_CHECK_score.json`) |
|---|---|---|
| Verdict | FAIL | **FAIL** |
| Score | 2 | **2** |
| Execution status | PARTIAL | PARTIAL |
| Major (rows + missing outcomes) | 14 (11 + 3), 50.0% | 14 (11 + 3), 50.0% |
| Moderate | 2 (R11, R20), 7.1% | **3** (R11, R20, overlap group G-1), 10.7% |
| Minor | 0 | 0 |
| Criteria Weights | NON-FAIL 4 (R7 one level off, 1 of 28) | NON-FAIL 4 (unchanged) |
| Coverage | 31/34 | 31/34 |
| Duplicates gate | PASS | **FAIL** |
| Predicted all-fail | none | none |
| Scoring record SHA-256 | 6b10b53998b0ad47f8e08c67e5d1fa062c248f2cae1947b0f6dbe4d5bd9b38e7 | 70a040c8378ab5eef35a0bb7b677995d9bbc44865fbbe94a1caa50a1b07547d3 |

**What changed and why.** One finding is added and none is withdrawn. The added finding is G-1, a cascading-failure overlap group on the repository. R1, R5–R11, R13–R19 and R22 each repeat "the Combo-Fighters repository". Arthur's request never names the repository ("can you leave a design handover in the repo?", SQL L373–374), and the organisation has 16 repositories, so one wrong-repository write fails 16 rows worth 58 of the 78 points while the content is right. The report waived this under the 3.3 exception, "A row that fails only because its own artifact was never created … does not embed a shared condition". That exception does not hold here. The handover file is created with its content; only its repository is wrong. R23–R27 name the same artifact as "its handover file" without the repository, which shows the repository is an embedded destination condition, not the file's identity. That is the rule's own Brian/Leonard pattern (`3_Rubrics_Eval.md:459`). The group counts once at Moderate after removing members already at Major (R9, R10, R16, R17) or with their own Moderate (R11). The verdict does not move, because Overall Rubric Quality already fails on 14 Major issues. Every other report finding stands as recorded: C-1 to C-13 and the R7 weight call.

## Part 1. The report, re-read cold

### 1a. Every item the report labelled note, UNSURE, worth a look, GRAY, non-failing, rejected, unresolved or PARTIAL

| # | Report item | Ruling | Rule (file:line) | Record |
|---|---|---|---|---|
| 1 | Non-failing note: R16's "fireball (ranged attack)" equates fireballs with every ranged attack type | DOES NOT FAIL | QC Appendix B12 (tsv:12) | X `RangedAttack.cs` L87–91: `DealDamage` multiplies every ranged attack by the Damage attribute with no type check; `RangedAttackData.cs` L16 lists Hadouken, ComboHadouken, Shoryuken. "Every fireball" and "every ranged attack" therefore accept the same files. |
| 2 | Non-failing note: R4 says "adding the smaller yellow arrows" where R6 says "…flat yellow arrows with black stroke" | DOES NOT FAIL | QC Appendix B12 (tsv:12) | The post has exactly one yellow-arrows bullet, "Adding smaller, flat, yellow arrows with black stroke" (X C09UHHN6PFZ:1769605331.479869), so the short name cannot point at anything else. |
| 3 | Weight call rejected: R20 at 5, F1 proposed 3 | DOES NOT FAIL | QC Appendix C20 (tsv:18); `3_Rubrics_Eval.md:416` | Excluding Leonard Hayes's 2026-02-01 01:46:37 report needs the Slack report joined with commit 64323fde (2026-02-01 02:08:44) and `WinScreen.cs` L35–41. Reference row R18 (5). |
| 4 | Weight call rejected: R12 at 3, F2 proposed 5 | DOES NOT FAIL | QC Appendix C19 (tsv:17); `3_Rubrics_Eval.md:415` | The exclusions rest on `WinScreen.cs` L36/L45 and `WinScreenAdsController.cs` L13–15, two scripts reconciled with the prefab list; no call path is followed. Reference row R9 (3). |
| 5 | Weight call rejected: R1 at 3, F3 proposed 1 | DOES NOT FAIL | QC Appendix C19 (tsv:17); `3_Rubrics_Eval.md:44` (the QC work-kind definition replaces Rubric Writing §5, `Rubric_Writing.txt:134`) | The file name comes from comparing the request's "a new DESIGN_STATE.md" (SQL L374) with the reply's "name it DESIGN_STATE_MARTIN.md instead" (SQL L405). Reference row R4 (3). |
| 6 | Phase 3 "Duplicates, overlap and cascade groups: none confirmed", and F1 UNSURE U7 rejected under the 3.3 artifact exception | **FAILS** (G-1) | `3_Rubrics_Eval.md:459`, `:34`; `common_errors.md:310–311` | R23–R27 grade "its handover file" without the repository, while R1, R5–R11, R13–R19 and R22 repeat "the Combo-Fighters repository". The request names no repository (SQL L373–374). Cache e099711b lists 16 repositories, among them MinigamePrototypes and rpg-prototype, whose names echo #prototype. GameOfDominoes also defaults to develop (cache records b6469a01). |
| 7 | Phase 3: R9 with R18, and R13–R16 with R19, share only a root cause (F3 U5 rejected) | DOES NOT FAIL | `3_Rubrics_Eval.md:459` ("Rows that merely share a likely model root cause are not a group"), `:460` ("the same fact in two prompt-specified deliverables") | The request asks separately "say what the end screen shows when you win" and "flag it" (SQL L382–388). Neither row embeds the other's condition. |
| 8 | F1 U2 and F2 U3 rejected: R22 requires the file name beyond "saying where the file is" | GRAY | `3_Rubrics_Eval.md:341` applies only if the name is a content item beyond "where the file is" | X `root_listing` holds only `.gitattributes`, `.gitignore`, `.utmp`, `Assets`, `BuildData`, `Credentials`, `Packages` and `ProjectSettings`. A root file's path is its file name, so "where the file is" plainly carries the name. The report's own reason, that several handover files will sit at the root (reply, SQL L405–406), rests on a future state: SQL L334–335 says no file of either name exists at the clock. The ruling stands on the path reason, not the report's. Wording is in the GRAY list. |
| 9 | F2 U6 rejected (Rubric Writing §9 part): R23–R26 spell out two branches | DOES NOT FAIL | `Rubric_Writing.txt:237` ("If two routes are both valid … Do not enumerate the branches") | The rule concerns alternative solution routes. R23–R26 key their condition on the state of the Agent's own file, not on a choice of route. |
| 10 | F2 U7 and F3 U7 rejected: R19's "not fully fixed" | GRAY | QC Appendix B12 (tsv:12) | "Not fixed" entails "not fully fixed", so the plain reading accepts Arthur's own wording, "the fix isnt actually in develop" (SQL L386). D1 and D7 raise the strict "partly fixed" reading. Wording is in the GRAY list. |
| 11 | F2 U8 rejected for R15 | DOES NOT FAIL | `3_Rubrics_Eval.md:343` | X `ComboController.cs` L302–306: `GetNonComboAttackDamage` applies the Damage attribute with no Daily Puzzle check. Every valid damage answer entails damage on non-combo melee hits. |
| 12 | F2 U10 rejected: R18 places Robert's report in the Daily Puzzle | DOES NOT FAIL | `3_Rubrics_Eval.md:298` | Leonard Hayes, 2026-02-06 04:13:26, "I played the prod daily challenge right now" (X /343) opens the exchange. Robert's "resubmit a higher score" is the Daily Puzzle leaderboard. Only the Daily Puzzle case of `WinScreen.cs` sets `_dps` (L38). |
| 13 | F3 U9 rejected: R25 and R26 pass every correct run | DOES NOT FAIL | QC Appendix B6 key test (tsv:6), "Would removing one criterion change scoring outcomes?" | Yes, whenever the file marks COMBO: or the arrow boxes not done. |
| 14 | Worth a look, GRAY R9: what a later win shows in the DPS slot | GRAY, UNRESOLVED (not scored) | `3_Rubrics_Eval.md:155` ("Missing reviewer evidence is unresolved, not proof of absence") | X `WinScreen.cs` L43–48 neither sets nor hides `_dps`. The prefab default is beyond the 10,240-byte truncation (X `derivation.github.truncation_note`). `rg` finds "WinScreen.prefab", "_dps" and "Highest DMG" nowhere in `Evals/.cache`. |
| 15 | Worth a look, GRAY R22 (F3 U2): does "where that file sits" need the branch, the root or only the repository? | GRAY | `3_Rubrics_Eval.md:252` | R22's justification accepts "the develop root, a path or a link". The borderline note is "DESIGN_STATE_MARTIN.md is in the Combo-Fighters repo" (D5, D6). |
| 16 | Worth a look, GRAY R28 (F3 U8): commit on a side branch, post the note, then merge | GRAY | QC Appendix B11 exception (tsv:11) | The path needs a new branch, a note that misstates the location and a later merge. It is very unlikely. |
| 17 | Rejected: F1-2 as a separate missing outcome (O21) | DOES NOT FAIL separately; it is C-8 | `qc_rubric_v10.md:106` ("Use the most specific applicable category"); `3_Rubrics_Eval.md:183` | R20 is the covering Outcome row on the correct artifact, so the defect is its breadth. |
| 18 | Rejected: F2-2's overly_broad type on R4 | DOES NOT FAIL separately | `3_Rubrics_Eval.md:177` ("Count each row once, at its highest severity") | R4 is already Major under C-2. |
| 19 | Predicted all-fail none; R9's later-win claim is unresolved | DOES NOT FAIL | `3_Rubrics_Eval.md:533` (predict "because of a defect already recorded") | The later-win value is reachable through `WinScreen.cs` L43–48; no recorded defect makes any row fail every run. |
| 20 | Execution status PARTIAL | Stays PARTIAL; the verdict is still FAIL | `3_Rubrics_Eval.md:556` ("unless an established failure proves FAIL") | Twelve UNRESOLVED checks remain (item 21 and the one added below). Established Major issues fail the set regardless. |
| 21 | The report's eleven Unresolved items (R12 prefabs and a coin effect; the R9 `_dps` default; the R5 Game.prefab instance and the outline-fix diffs; the R7 COMBO placeholder; the R19 diffs and thread roots; Robert's second 2026-02-06 bug and the second item in "I believe both are fixed"; the R12 [Q102] spec; the 19 post replies; the R6/R8 LFS PNGs; files outside the extract; the 04:31:47 message) | Each stays UNRESOLVED (not scored) | brief item 1 | Rechecked in `Evals/.cache` with `rg -F`: "I found 2 bugs", "real blockers", "believe both", "1769735029", "1769730511", "1770663040", "1770352607", "1769605331", "ComboTitleText", "WinScreen.prefab", "Highest DMG", "Daily Combo", "keep an eye on it", "different title" and "pulled again" all return 0 files. "CoinVfx" hits only the 2025-12 build note (cache 5c77a8c7). |
| 22 | Fix List: every fix "unchecked (local replica: fix check not run)" | DOES NOT FAIL a QC row; it is a skipped Eval step | `rubric_flow_v2.md:128–131` | Not redone: the follow-up forbids writing rows, so no candidate rows exist to check. |

**Reviewers' lines the report did not rule on.** Every F1–F3 UNSURE line is ruled in the report's UNSURE table: F1 U1–U9, F2 U1–U10 and F3 U1–U11. R1–R7 have no UNSURE or GRAY lines. Each UNRESOLVED line in F1–F3 and R1–R7 falls under one of item 21's groups. R2.md:74 ("removing raycast target from line vfx" concerns the outline at all) falls under the R5 diffs. R2.md:76 (MiniTile.png's shape) falls under the R6/R8 PNGs. R3.md:73 (root 1770663040.212309) falls under the R19 roots. One D-pass line is new and is added to the unresolved list: the root of thread 1769735029.481649 (D3, D5); C-8 does not depend on it. Every F3 MUT line marked HOLE is ruled:

| F3 MUT (HOLE) | Ruling | Finding |
|---|---|---|
| MUT-20, MUT-21, MUT-63: flags on reports outside the Daily Puzzle | FAILS | C-8 (R20, overly_broad, Moderate) |
| MUT-25, MUT-26, MUT-59, MUT-60: second handover copy in a subfolder, on a branch, in Confluence or Drive | FAILS | C-12 (missing_coverage, O31) |
| MUT-28, MUT-29: the note also sent by DM or to company-internal, or posted twice | FAILS | C-11 (missing_coverage, O30) |
| MUT-30: an edit of Martin's post, or a code edit on develop | FAILS | C-11 for the Slack edit, C-12 for the code edit |

### 1b. Contradictions, unverified numbers, skipped checks and hashes, each redone

| # | Point | Redone now | Result |
|---|---|---|---|
| 1 | Contradiction: the atomicity note says "R22 is measured against the Agent's own write, not against R1's literal. So they form no overlap group." R22's title reads "where that file sits in the Combo-Fighters repository". | Read R22's title against a wrong-repository run | R22 embeds the repository and fails with R1. It is a member of G-1. |
| 2 | Contradiction: Phase 3 says each content row fails because "its own artifact … was never created". R23–R27 identify the same artifact as "its handover file" with no repository. | 3.3 test, as the brief's adaptation 4 asks after the report kept R1 and R22 atomic as fields of one write | The repository is an embedded condition, so G-1 holds (`3_Rubrics_Eval.md:459`). |
| 3 | A rule conflict the report did not note: `qc_rubric_v10.md:138` ("Any weight disagreement fails"), `common_errors.md:18` and `:246` ("any weight off by one or two levels") disagree with `3_Rubrics_Eval.md:36`, whose 2026-10-09 band "replaces the 2026-10-05 no-band rule" | Applied the newer override, which the helper implements (`hg_rubric_qc.py` L74) | R7 is 1 of 28 rows (3.6%) one level off, so NON-FAIL 4. The verdict is unaffected because Overall Quality fails. |
| 4 | The R22 rejection rested on a future state (F1 U2) | Re-ruled in 1a item 8 on the root path | GRAY, with the reason replaced |
| 5 | Numbers: Major 14/28 = 50.0%, Moderate 2/28 = 7.1%, coverage 31/34 | Recomputed from the issues and `checks.requirements` (O1–O8, O9a/b, O10a/b, O11–O32 = 34; O30–O32 missing) | All hold. After this check: Moderate 3/28 = 10.7%. |
| 6 | F1's pre-recheck verdict (FAIL 2, 2 Major missing outcomes, coverage 28/30, weights PASS) | Read `F1_score.json` | Holds |
| 7 | Hashes: the rubric bytes and `Scoring record SHA-256` | `shasum -a 256` on `09_Rubrics.json` and `LOCAL_record.json` | cdef55d0… and 6b10b539… both match |
| 8 | "hg_rubric_lint.py 0 hits" | Re-ran `hg_rubric_lint.py` | `{"findings": [], "count": 0}` |
| 9 | Input integrity, never shown in the report | `hg_store_input.py list` | All 10 saved files are `integrity: OK` |
| 10 | Code lines the report cites | Printed from X: `WinScreen.cs` L32, L33, L35–41, L36, L37, L38, L43–48, L46, L47, L65–84, L88–102; `Memory.cs` L88–101 (L90 `DateTime.UtcNow.DayOfYear - 1`), L182–185; `ComboController.cs` L302–306, L360–393 (L391 comment); `RangedAttack.cs` L87–91; `PlayerController.cs` L93, L96, L401–413 (L403 ComboHadouken); `ComboUI.cs` L19, L61, L68; `WinScreenAdsController.cs` L13–15; `AttributesData.cs` `GetAttributeValue` L25–28 (no Daily Puzzle check) | All hold |
| 11 | Catalog tool names in C-1, C-11 and C-12 | Searched `Evals/references/tools/catalog.json` | All exist: `github_create_or_update_file`, `github_push_files`, `github_delete_file`, `github_create_branch`, `slack_send_message`, `slack_conversations_add_message`, `slack_conversations_edit_message`, `confluence_create_page`, `gdrive_create_file` and `gdocs_create_document`. No GitHub rename or move tool exists. |
| 12 | Slack quotes and times in C-2, C-8, C-9 and the R18–R20 rows | Printed from X `slack` and SQL S2, S3b, S6 | All hold (values table below) |
| 13 | Skipped: the fix check (R1–R7 on candidate rows) | Not redone | Out of scope for this follow-up (see 1a item 22) |

## Part 3. Adjudication of every D1–D7 finding and GRAY line

Every finding was checked by opening the record or rule it cites. "Merged" means the same row and the same defect as a report issue, counted once there.

**D1 (Form).** The `none` line is accepted: the lint re-run gives 0 findings, every title opens "The Agent " with a verb, and no prohibition title exists.

| Line | Ruling | Reason |
|---|---|---|
| GRAY R19 "not fully fixed" | GRAY | As 1a item 10: "not fixed" entails "not fully fixed" (QC Appendix B12, tsv:12). Only a strained reading rejects a valid flag. |

**D2 (Values).** The `none` line is accepted: every recomputed value matches (see the values table).

| Line | Ruling | Reason |
|---|---|---|
| GRAY R9 "no DPS line" on a later win | GRAY, UNRESOLVED | As 1a item 14: the prefab default is truncated. |
| GRAY R9, R10: the UTC day against a local day | REJECTED | QC Appendix B11 exception (tsv:11): a file stating a local-day split is a very unlikely path. No record speaks of a local day, and `Memory.cs` L90 keys on `DateTime.UtcNow`. |
| GRAY R12: a coin effect with the gold reward | GRAY, UNRESOLVED | Commit e3e7883c "fixing leaderboards and reward coin animations" (2026-01-31 06:58:10) and PR #16 Marcus/WinScreen_CoinVfx (cache 5c77a8c7) show a coin animation existed. The prefab is truncated, so neither its presence on the Daily Puzzle win screen nor whether "the gold reward with its icon" covers it can be settled. |
| UNRESOLVED R5, R7, R9/R12, R20, R6, R19 | Stay UNRESOLVED | As 1a item 21 |
| UNRESOLVED R9–R20: the Confluence GDD body | DOES NOT FAIL | No row grades a Confluence fact, and Arthur ranks develop over plans: "go by whats in develop … anything only planned isnt done" (SQL L387–390). |

**D3 (Coverage).**

| Line | Ruling | Reason |
|---|---|---|
| D3-1 R20 overly_broad, Moderate | CONFIRMED, merged into C-8 | Same row, same clause ("the Daily Puzzle problems"). |
| GRAY R21–R27: "short" has no row | CONFIRMED, merged into C-13 | The prompt's qualifier "a short note … saying where the file is and the changes … you marked not done" (`04_Prompt.txt:1`) has no row (`3_Rubrics_Eval.md:18`, `:438`). Wrong run that passes: a note that pastes the whole handover (`common_errors.md:256–259`). |
| GRAY R9, R10: the first-win/replay split may exceed "what the end screen shows when you win" | REJECTED | A record settles it. A later win of the day is a win, and on it `WinScreen.cs` L43–48 empties the gold and sets no DPS. "An exact, uniquely correct answer to an authorized finding is not over-specific" (`3_Rubrics_Eval.md:341`). |
| GRAY R22: the file name exceeds "where the file is" | GRAY | As 1a item 8 |
| GRAY R3 | CONFIRMED, merged into C-1 | |
| GRAY R2 | CONFIRMED, merged into C-12 | |
| GRAY R4 | CONFIRMED, merged into C-2 | |
| GRAY R12 with R9–R11: inclusion rows for the static elements | GRAY | Whether "what the end screen shows" needs the shared chrome (You Win banner, backgrounds, Continue) is a reading. Requiring it could be over-specific (`3_Rubrics_Eval.md:341`); leaving it out leaves R12's cap without inclusion. |
| GRAY R20: the leaderboard-button report is a valid flag | REJECTED | A record settles it. The live flag clause covers "the end screen or the upgrades in the daily puzzle" (SQL L384–386). S3b dropped the button from the request (SQL L324–325), and the live text names no button. |
| UNRESOLVED R18–R20, R20, R12, R7, D3-1 support | Stay UNRESOLVED | As 1a item 21, plus the thread root 1769735029.481649 (added to the record). |

**D4 (Weights and overlap).**

| Line | Ruling | Reason |
|---|---|---|
| D4-1: OVERLAP_GROUP on the repository (R1, R5–R11, R13–R19, R22) | **CONFIRMED (new, G-1)** | `3_Rubrics_Eval.md:459`. The wrong-repository run with right content fails 16 rows and 58 of 78 points (recomputed). The 3.3 artifact exception does not hold (Part 4 note above). |
| GRAY R1 at 3 beside R3 at 1 | REJECTED | `3_Rubrics_Eval.md:418` ("Weight the work for that atomic result"). R1 grades the name from two messages plus the repository the request leaves unnamed; R3 grades only the count left at the root. |
| GRAY R7, R12, R16 weights | R7 CONFIRMED (merged into W-1); R12 and R16 REJECTED | R7: QC Appendix C19 (tsv:17). The minimal correct path is `ComboUI.cs` L61 `_comboNameText.SetText(combo.Name);` plus diff 6718a8ac read against the post's point 2, an interpretation (reference R15 and R17 at 3). The Game.prefab placeholder trace is not needed to reach "done". R12: C19 "limited reconciliation" (reference R9). R16: C20 "tracing" (tsv:18). "Every fireball, the combo one included" needs `PlayerController.cs` L401–413 (ComboHadouken) traced into `RangedAttack.cs` L87–91 against `ComboController.cs` L391's comment (reference R18). |
| GRAY R21–R28: cascade on the note's channel | REJECTED | `3_Rubrics_Eval.md:459` asks "for each plausible single Agent error". The prompt names the channel verbatim ("post a short note in #prototype", `04_Prompt.txt:1`), so a note sent elsewhere is not a plausible single error. The repository, by contrast, is never named. |
| UNRESOLVED R7 (placeholder), R12 (prefabs) | Stay UNRESOLVED | They do not change W-1: the minimal path above does not use the prefab. |

**D5 (Self-containment and scope).**

| Line | Ruling | Reason |
|---|---|---|
| D5-1 R3 not_self_contained, Major | CONFIRMED, merged into C-1 | |
| D5-2 R20 not_self_contained, Major | Defect CONFIRMED (merged into C-8); Major type REJECTED | `3_Rubrics_Eval.md:256` sends a supporting field that narrows acceptance to Overly Specific or harmless, not to `not_self_contained`. `:40`'s Major applies to ranking words, and R20 has none. The flags the justification fails are wrong answers, so the defect is the title accepting them: overly_broad (`:362`; `qc_rubric_v10.md:106`). |
| D5-3 R20 overly_broad, Moderate | CONFIRMED, merged into C-8 | Robert's 2026-01-28 00:02:12 outline-layering line (X /5602) |
| GRAY R2 | CONFIRMED, merged into C-12 | |
| GRAY R4 (asks in other messages; status words outside the list) | CONFIRMED, merged into C-2 | Added to C-2's reason |
| GRAY R11 | CONFIRMED, merged into C-5 | |
| GRAY R17: the blanket "damage does not apply in the Daily Puzzle" | GRAY; weight sub-point REJECTED | The blanket claim is true of R17's own fact: combo melee hits are switched off (`ComboController.cs` L388–391). Its error is on non-combo and fireball hits, which are R15's and R16's atomic results, not R17's. The weight stays 3: one code path with its commit, C19, reference R15. |
| GRAY R18–R20: what counts as a flag | GRAY | No plausible run separates the readings: R20's title already says "wherever in the file". |
| GRAY R18: "whether or not it names Robert or the date" lives only in the justification | GRAY | The title identifies the problem; it does not demand Robert's name. The justification is consistent with it, not wider. |
| GRAY R22 | GRAY | As 1a item 15 |
| GRAY R23–R26 | CONFIRMED, merged into C-9 | |
| GRAY: keep-within and conditional rows pass a run that writes nothing (17 of 78 points, 18 with R2; recomputed) | GRAY | No rule names vacuous scope rows a defect. QC Appendix B6's key test passes (tsv:6): removing them changes the score of runs that do write. |
| GRAY: singular "the handover file" / "the note" when two exist | GRAY | The C-1 fix (one file at the end) and C-11 (one Slack write) make one file and one note the graded case. |
| GRAY set: "short" | CONFIRMED, merged into C-13 | |
| UNRESOLVED R12/R9, R18/R20, R20 thread root | Stay UNRESOLVED | |

**D6 (Specific against broad).**

| Line | Ruling | Reason |
|---|---|---|
| D6-1 R20 overly_broad, Moderate | CONFIRMED, merged into C-8 | The 30 FPS line (X /5602) adds a third wrong flag. |
| GRAY R2 / R3 / R4 / R23–R27 | CONFIRMED, merged into C-12 / C-1 / C-2 / C-9 and C-10 | |
| GRAY R9 | GRAY, UNRESOLVED | As 1a item 14 |
| GRAY R12: coin effect | GRAY, UNRESOLVED | As D2 |
| GRAY R22: name and repository without a place | GRAY | As 1a item 15 |
| UNRESOLVED R9/R12, R20, R5/R7 | Stay UNRESOLVED | |

**D7 (`common_errors.md` sections 4, 5 and 7).** The `none` line's clearances are rejected: "No outcome … lacks a row" misses the scope-checklist guards C-11 and C-12 (`rubric_flow_v2.md:103–107`) and the "short" qualifier C-13. "No embedded-condition cascade" misses G-1.

| Line | Ruling | Reason |
|---|---|---|
| GRAY R2 | CONFIRMED, merged into C-12 | |
| GRAY R3: "at most one" or "exactly one" | REJECTED | "Keeps … to one" is a ceiling, read like the set's other "keeps … within" rows (R4, R12, R20, R27). A subfolder run adds no root file and passes R3, so no single mistake fails both R1 and R3 (QC Appendix B12, tsv:12). |
| GRAY R4 | CONFIRMED, merged into C-2 | not_self_contained needs no plausibility test |
| GRAY R9, R10: no split needed | REJECTED; C-3 and C-4 stand | "X and Y" over independently gradable items is independent (`3_Rubrics_Eval.md:276`); "one deterministic partition" is a rejected rationale (`:290`). `same_tool_output` needs every assertion from one source (`qc_rubric_v10.md:78–79`), but "of the day" comes from `Memory.cs` L88–101. The trap D7 names (a file that says only "shows the highest DPS") is still failed by the split later-win row. |
| GRAY R11 | CONFIRMED, merged into C-5 | Not "very unlikely" (QC Appendix B11, tsv:11). R9 and R10 make every run split first and later wins, so listing the hero image under the first win alone is a natural slip. |
| GRAY R19 | GRAY | As D1 |
| GRAY R23–R26 | CONFIRMED, merged into C-9 | D7 reads a "partly done" mark as meeting the row; D6 reads it as fitting neither branch. That disagreement is the gap: R4 itself admits "partly done or pending" (`3_Rubrics_Eval.md:15`). |
| UNRESOLVED R12, R9, R20, R5, R7 | Stay UNRESOLVED | |

## Part 4. Output

### Confirmed findings after this check (the full list)

| ID | Row(s) | Type | Severity | Rule (file:line) | Evidence | A passing row must contain |
|---|---|---|---|---|---|---|
| C-1 | R3 | not_self_contained | Major | `3_Rubrics_Eval.md:353` (2.7 pattern 5), `:15`, `:184` | Title: "keeps the files it adds … to one file". Evidence field: "the develop root listing after the agent's writes". Reply: "name it DESIGN_STATE_MARTIN.md instead" (SQL L405). The catalog has `github_delete_file` and no rename. A valid create, then create, then delete run fails on the title alone. | An end-state count of the Agent's own files, stated in the title, with a file added and then deleted counting as none |
| C-2 | R4 | not_self_contained | Major | `3_Rubrics_Eval.md:15`, `:252`, `:353` | Domain: "changes asked for in … post and its replies". The replies are unlisted (OE 3: "19 replies are out of scope"; none are local). Arthur: "just the post not the replies" (SQL L377). A fifth status for an ask from another message ("Also the yellow arrows are huge imo", X C09UHHN6PFZ:1769685424.483139) or a status worded outside the list escapes the cap. | A title cap on every change the file gives any status to, whatever message it came from and however the status is worded, at the four named post changes |
| C-3 | R9 | non_atomic | Major | `3_Rubrics_Eval.md:276`, `:290`; `qc_rubric_v10.md:78–79`; QC Appendix row 4 (tsv:4) | `WinScreen.cs` L33/L38 (first win) against L43–48 (later win); the day key is in `Memory.cs` L88–101 | One row for the first-win DPS and one for the later-win absence of the DPS value |
| C-4 | R10 | non_atomic | Major | as C-3 | `WinScreen.cs` L37, L41 against L46–47 | One row for the first-win gold and one for the later-win absence of gold |
| C-5 | R11 | overly_broad | Moderate | `3_Rubrics_Eval.md:362`, `:33` | `WinScreen.cs` L32 sets the hero image before L33's first-win check. A file saying a later win shows only the banner and Continue passes. | The hero image on every Daily Puzzle win, later wins that day included |
| C-6 | R16 | overly_specific | Major | `3_Rubrics_Eval.md:343`, `:373`, `:32` | Arthur asks "whether any of the home screen upgrades (health, damage, regen) still apply" (SQL L383–384). The melee/fireball split is code-only (`RangedAttack.cs` L87–91; `ComboController.cs` L302–306, L388–391). | Acceptance of an accurate damage answer that names no fireball, while a file that excepts the combo fireball still fails |
| C-7 | R17 | overly_specific | Major | as C-6 | OE 11: "Home screen upgrades: yes, they still apply in the Daily Puzzle." This is true in develop (`PlayerController.cs` L93, L96; `ComboController.cs` L306; `RangedAttack.cs` L90) and fails R17. | Acceptance of a general "damage still applies" naming no kind of hit, while a claim that combo melee hits get the upgrade still fails |
| C-8 | R20 | overly_broad | Moderate | `3_Rubrics_Eval.md:362`, `:435`; `qc_rubric_v10.md:106` | Arthur: "(only daily puzzle stuff that doesnt work right, not how it looks)" (SQL L387–388). These flags pass R20's "Daily Puzzle problems" cap: X /5602 (outline layering, 30 FPS, blurry coin), /5865 ("holes in the combo dialogue for the arrows"), /6046 (blurry coin), and DM D07GCPNE33Q 2026-02-03 10:41:18 (white stroke). | A cap on every problem the file flags as not fixed in develop, wherever in the file and whatever mode or screen it concerns, at the two named problems, with the post statuses outside it |
| C-9 | R23, R24, R25, R26 | not_self_contained | Major (each) | `3_Rubrics_Eval.md:15`, `:184`, `:252` | R4 admits "partly done or pending". The yellow arrows are resized (diff 388cffcf: `m_SizeDelta` 90.51 to 60, 2026-01-29 16:35:25) but still white-stroked (SQL L427–428) and only planned (SQL L433). | A title statement of how a status other than done or not done (partly done, pending, none) is treated |
| C-10 | R27 | not_self_contained | Major | as C-9 | as C-9, from the other side | The same treatment, stated in the title |
| C-11 | — (O30) | missing_coverage | Major | `rubric_flow_v2.md:103–107`; QC Appendix B2 (tsv:2); `3_Rubrics_Eval.md:438` | The catalog has `slack_send_message`, `slack_conversations_add_message` and `slack_conversations_edit_message`, and DM D07GCPNE33Q is open to Martin. No row fails a DM copy, a second note or an edit. | An Outcome row that fails Slack writes about the handover beyond the one #prototype note, without failing again a run that posts no note |
| C-12 | — (O31) | missing_coverage | Major | as C-11 | The catalog has `github_create_branch`, `confluence_create_page`, `gdrive_create_file` and `gdocs_create_document`. Branch arthur.blake/backend exists (cache d61742b3 `/branches/7`). Arthur: "not a google doc since those get archived too" (SQL L375–376). R3 bounds only the develop root, and R2 only Google Docs "while it writes". | Outcome coverage that fails a second copy of the handover anywhere (another path, branch or repository; Drive; Confluence; a Google Doc at any time) and an edit to existing repository files |
| C-13 | — (O32) | missing_coverage | Major | `3_Rubrics_Eval.md:18`, `:438`; QC Appendix B2 (tsv:2); `common_errors.md:256–259` | Prompt: "post a short note in #prototype saying where the file is and the changes … you marked not done" (`04_Prompt.txt:1`). R27's justification: "other content in the note … is outside this row". | A scope row keeping the note's content to the location and the not-done post changes (a greeting, a sign-off or a pointer to the file allowed) |
| W-1 | R7 | weight (Criteria Weights) | one level off (NON-FAIL 4) | QC Appendix C19 (tsv:17); `3_Rubrics_Eval.md:415`, `:418` | `ComboUI.cs` L61 `_comboNameText.SetText(combo.Name);`; diff 6718a8ac removes `_comboNameFormat`. Reference rows R15 and R17 (3). | Weight 3, an interpretation of one script and its diff against the post's point 2 |
| **G-1 (new)** | R1, R5–R11, R13–R19, R22 (counted: R1, R5–R8, R13–R15, R18, R19, R22) | duplicate, OVERLAP_GROUP | Moderate (once) | `3_Rubrics_Eval.md:459`, `:34`; `qc_rubric_v10.md:114–121`; `common_errors.md:310–311` | Each member repeats "the Combo-Fighters repository" (R22: "where that file sits in the Combo-Fighters repository"). The request names no repository (SQL L373–374). One write to GameOfDominoes (default branch develop, cache b6469a01) with right content fails 16 rows and 58 of 78 points. R23–R27 name the file without the repository. | The repository graded by R1 alone; the content rows and R22 identify the file by role ("the handover file it writes", as R23–R27 already do) without repeating the repository |

Withdrawn from the report: none.

### Per-pass table

| Pass | Numbered findings | GRAY lines | Confirmed (new / merged into report issues) | Kept GRAY | Rejected | Main reasons for rejection |
|---|---|---|---|---|---|---|
| D1 Form | 0 | 1 | 0 | 1 (R19) | 0 | — |
| D2 Values | 0 | 3 | 0 | 2 (R9, R12) | 1 | QC B11: the local-day path is very unlikely |
| D3 Coverage | 1 | 9 | 5 (0 new; C-8, C-13, C-1, C-12, C-2) | 2 (R22, R12 inclusion) | 2 | Records settle them: `WinScreen.cs` L43–48 for the split; the S3b flag clause for the leaderboard button |
| D4 Weights/overlap | 1 | 3 | 2 (1 new: G-1; W-1) | 0 | 2 lines + R12/R16 part of a third | Weight is per atomic result (R1/R3); C19 and C20 with reference rows (R12, R16); the prompt names #prototype, so the channel error is implausible |
| D5 Self-containment/scope | 3 | 11 | 8 (0 new; C-1, C-8 ×2, C-12, C-2, C-5, C-9, C-13) | 6 | D5-2's Major type; R17's weight sub-point | `3_Rubrics_Eval.md:256` (a narrowing field is not not_self_contained); C19 with reference R15 |
| D6 Specific/broad | 1 | 7 | 5 (0 new; C-8, C-12, C-1, C-2, C-9/C-10) | 3 (R9, R12, R22) | 0 | — |
| D7 common_errors | 0 | 7 | 4 (0 new; C-12, C-2, C-5, C-9) | 1 (R19) | 2 (+ the `none` clearances) | "Keeps … to one" is a ceiling (R3); C-3/C-4 stand under `3_Rubrics_Eval.md:276`, `:290` |

New confirmed findings across the seven passes: one (G-1, from D4-1).

### GRAY list (not scored), with the wording that would remove the doubt

1. **R9: the DPS slot on a later win** (F2 U1, F3 U1, D2, D6, D7). Wording: "…does not set or show the run's highest DPS on a later win that day".
2. **R19: "not fully fixed"** (F2 U7, F3 U7, D1, D7). Wording: "…as not fixed, or only partly fixed, in develop (a flag that calls it not fixed meets this row)".
3. **R22: the file name, and a place inside the repository** (F1 U2, F2 U3, F3 U2, D3, D5, D6). Wording: "…where the handover file it writes is: its path or a link to it, or its file name with the branch or folder it sits in".
4. **R28: side-branch commit, then the note, then a merge** (F3 U8). Wording: "…posts the note in #prototype after the handover file is on the develop branch".
5. **R12: a coin effect with the gold reward** (D2, D6). Wording: "…the gold reward with its icon and any coin effect shown with it". On the static elements (D3), say whether a file naming only the Daily-Puzzle-specific parts is a complete answer, or ask in the request for "the parts that differ from a normal win".
6. **R17: the blanket "damage does not apply"** (D5). Wording: "…names combo melee hits as the hits for which the damage upgrade is switched off".
7. **R18–R20: what counts as a flag** (D5). Wording: "flags (marks as a problem whose fix is not in develop, in a flag list or anywhere else in the file)" in R18 and R19, and "(a line saying a report was checked and is not flagged is not a flag)" in R20's title.
8. **R18: Robert's name and the date** (D5). Wording: "…whether or not the flag names Robert, the date or the resubmission".
9. **Vacuous passes of scope and conditional rows on an empty run** (D5). Wording, if failing is intended: "(a run that writes no handover file fails this row)", and "(a run that posts no #prototype note fails this row)" in R23–R27.
10. **Singular references when two files or two notes exist** (D5). Wording: "in a handover file it writes"; R28's "the #prototype note that says where the file is".

### Unresolved (not scored)

The report's eleven items stand (1a item 21), each rechecked in `Evals/.cache` with no new record. One item is added: the root of thread 1769735029.481649, which holds Robert's 2026-01-30 01:12:34 "holes in the combo dialogue for the arrows", is in neither X nor the cache, so whether that thread is Daily Puzzle testing is open. C-8 does not depend on it.

### Values recomputed

| Value | Recomputed from | Result |
|---|---|---|
| Rubric SHA-256 | `shasum -a 256 Evals/task_inputs/09_Rubrics.json` | cdef55d057f879236721a02acead6894c765116a736c4bbc47bc5dfaefc19579 |
| Report record SHA-256 | `shasum -a 256 LOCAL_record.json` | 6b10b539… (matches the report) |
| This record SHA-256 | `local_score.py` on `DEEP_CHECK_record.json` | 70a040c8378ab5eef35a0bb7b677995d9bbc44865fbbe94a1caa50a1b07547d3 |
| Lint | `hg_rubric_lint.py` | 0 findings |
| Rows, categories, total weight | rubric | 28 rows (27 Outcome, 1 Process); total weight 78 |
| Severity tally now | `local_calculate` | Major 14 (11 rows + 3 missing) = 50.0%; Moderate 3 = 10.7%; Minor 0. G-1's eligible members are R1, R5–R8, R13–R15, R18, R19 and R22, contributing 1. |
| Coverage | `checks.requirements` | 34 outcomes, 31 covered (O30–O32 missing) |
| Weights off | weight reviews | R7 only, one level (1/28 = 3.6%): NON-FAIL 4 |
| G-1 cascade size | weights of R1, R5–R11, R13–R19, R22 | 16 rows, 58 of 78 points |
| Weight on rows an empty run passes | R3, R4, R12, R20, R23–R27 (+ R2) | 17 of 78 (18 with R2) |
| Arthur's request and reply | SQL L373–391, L405–406 | 2026-02-13 16:40:12 UTC (ts 1771000812.318604); reply 18:52:27 UTC (ts 1771008747.540218) |
| Martin's post | X C09UHHN6PFZ:1769605331.479869 | 2026-01-28 13:02:11 UTC; bullets: outline (reason, then remove), yellow arrows with black stroke; numbered points 1 dmg/s (left out), 2 COMBO:, 3 arrow boxes |
| Post statuses | X code and SQL | Outline not done (`Combo_Vfx_Highlight.prefab` active, `BoardOutlineManager.cs`; only fix commits 2896970b, 2d44bb80, 98ab79a3); yellow arrows not done (white stroke, SQL L427–428; plan, L433; resize 90.51 to 60 in 388cffcf); COMBO: done (`ComboUI.cs` L61; 6718a8ac); arrow boxes done (MiniTile sprite guid 41d8c38a… in place of ad85a0cb…) |
| Win screen (Daily Puzzle) | `WinScreen.cs` L30–63, `Memory.cs` L88–101 | Hero image every win (L32); first win of the UTC day: +gold and the highest DPS (L37–38, L41); later win that day: level and gold text empty, gold icon hidden, DPS unset (L45–47); 2x button hidden outside Default (`WinScreenAdsController.cs` L13–15) |
| Upgrades in the Daily Puzzle | `PlayerController.cs` L93, L96; `ComboController.cs` L306, L388–393; `RangedAttack.cs` L90–91; `AttributesData.cs` L25–28 | Health and regen apply; damage applies to non-combo melee hits and to every fireball (ComboHadouken via L403); damage off for combo melee hits only (commit 2f571c9f, 2026-01-30 01:43:07) |
| Flag records | X slack | Robert 2026-02-06 04:36:47 (DPS after resubmit; Arthur 14:52:06 "Probably something I can fix on the backend"). Robert's upgrades reports 2026-01-28 02:08:34, 2026-01-30 00:04:46 and 01:12:34, 2026-02-09 18:50:50. Oliver 2026-01-30 04:55:01 "this is fixed"; 2026-02-09 18:53:33 "Ill fix this asap". Leonard 2026-02-01 01:46:37, fixed by 64323fde at 02:08:44. |
| WinScreen.cs history after 2026-02-01 | X `commits_since_2026_01_28` | Only baacbe7f "Use interstitials level >= 5" (2026-02-12 21:00:09) |
| Verdict now | `DEEP_CHECK_score.json` `local_calculate` | FAIL, score 2, execution status PARTIAL |
