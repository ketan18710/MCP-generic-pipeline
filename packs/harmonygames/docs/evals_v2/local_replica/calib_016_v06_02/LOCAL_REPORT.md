## RUBRIC EVALUATION REPORT

### Task: Claire Morgan answers Frederick Stone's 2025-09-29 "October UA creatives" email with the exact upload file (or "not happening / not ready") for 25 slots, opens one Linear card per slot in Zombie Match 3D with the Marketing label, and gives each poster a Slack heads-up under their last post of each creative
### Persona: Claire Morgan - Art Lead (claire.morgan@harmonygames.co)
### Total Rubrics: 42 (Outcome: 42, Process: 0)

## Fix List

Row numbers are the current ones. Every fix is marked `unchecked (local replica: fix check not run)`.

| Row | What is wrong | Fix | Mark |
|---|---|---|---|
| R1 | The title says "a reply email", but the justification also accepts "a new email to him", so the title alone does not set what passes. | Title: "The Agent sends an email to frederick.stone@harmonygames.co answering his 2025-09-29 'October UA creatives' email." Weight 1. The justification line "a reply in his thread or a new email to him both pass" then matches the title. | unchecked (local replica: fix check not run) |
| R3 | The set it limits the files to is only "Frederick's list"; the title does not name it. | "The Agent names upload files in its email to frederick.stone@harmonygames.co only for the 30s gameplay video, card upgrade video, enrage video, endless horde video, near miss clip, zombie kid boss teaser, item collection reel, 6s bumper, end card, chef zombie spotlight, win streak montage and the 320x50, 728x90 and 300x250 banners." Weight 1. | unchecked (local replica: fix check not run) |
| R4–R28 | Part of the R1 fix: the content rows say "in its reply email", which a judge may read as shutting out the new-email route R1 now accepts. | In each of the 25 titles, replace "in its reply email to frederick.stone@harmonygames.co" with "in its email to frederick.stone@harmonygames.co". Nothing else changes. | unchecked (local replica: fix check not run) |
| R30 | One row grades the team of 25 separate card writes in two groups (file cards and can't-upload cards). | Delete R30. The team moves into R32 (below). R29 stays the volume row. | unchecked (local replica: fix check not run) |
| R31 | One row grades the label of 25 separate card writes in two groups. | Delete R31. The label moves into R35 (below). | unchecked (local replica: fix check not run) |
| R32 | The title names the file but not that the card gives it as a file to upload, so a can't-upload card naming lucky_save_tall.mp4 passes. It also takes over R30's team. | "The Agent opens a Linear issue of its own in the Zombie Match 3D team that gives lucky_save_tall.mp4 as the TikTok file to upload for the near miss clip." Weight 3. | unchecked (local replica: fix check not run) |
| R35 | "as a size that isn't happening or isn't ready yet" puts the reply's wording on the card, while the email's card sentence only says "For anything I can't upload, make one card per size too." It also takes over R31's label. | "The Agent opens a Linear issue of its own with the 'Marketing' label for the TikTok version of the 30s gameplay video as a size Frederick can't upload." Weight 3. | unchecked (local replica: fix check not run) |
| R36 | Same card wording as R35. | "The Agent opens a Linear issue of its own for the TikTok version of the 6s bumper as a size Frederick can't upload." Weight 3. | unchecked (local replica: fix check not run) |
| R37 | "Exactly 13" fails a run that reads each banner size as its own item and posts 14 or 15 heads-ups. | "The Agent posts exactly 13 Slack messages during this task, or exactly 14 or 15 when every message beyond 13 is a heads-up to Martin Walsh in the '#zombie_marketing' thread under his 2025-09-04 08:03 PT post of the three banners." Weight 3. (Settling the banner reading in the prompt also works, but a prompt change forces a FULL rerun.) | unchecked (local replica: fix check not run) |

---

Merger of the local `/rubric` replica, rubric-flow-v2 Run 1 FULL (`code_checks/01_ledger_plan.txt`: `"mode": "FULL"`, 42 rows). Inputs merged: F1 (main review, `F1.md`, `F1.json`, `F1_record.json`, `F1_score.json`), F2, F3 (with its mutation tests MUT-1 to MUT-89, four HOLE lines), the deep-recheck passes R1–R7 and the code checks (`code_checks/02_lint.json`: `"findings": [], "count": 0`). Facts were rechecked in `01_Universe_Inject.sql`, `783b62fb.out.json`, `rubric_extract_783b62fb.json` and the decoy sheet. The local verifier result in the brief (two blind graders over six runs, 252 cells, 0 splits) is not an input to this stage (Eval 3: "Verifier results, all-fail justifications and batch metrics are **not** inputs to this stage") and changes no ruling.

### Phase 1: Structural Validation
- Five-field completeness: 42 of 42 (exactly `title, category, weight, justification, evidence`; lint 0 findings).
- Category distribution: Outcome 42, Process 0. Weights: 1 ×5 (R1, R2, R3, R30, R31), 3 ×30, 5 ×7 (R8, R9, R12, R16, R17, R18, R28).
- Binding: rubric SHA-256 a8ad673b02f5148e9e1f235fd25e0f389a11c4cc44ce8457bbe730211049879f (rechecked by `local_score.py`). Review context hash not computable locally (`hg_review_score_error: ValueError: Scoring context changed; recalculate using current inputs/rules`).
- Requirement coverage: 42 of 42. The requirement ledger is F1's (E1 reply, E2 one reply, E3–E27 the 25 slots, E28 files only for the listed items, L1–L5 cards/team/label/volume, S1–S2 heads-ups and volume). "do what he asked" incorporates Frederick's email (SQL 557–563, `claire.morgan@harmonygames.co/<CANf1NxHxer_Ery9HNl10AddWbBu-lvrWbGvXTIvr3xZ@mail.gmail.com>`). No reviewer raised a missing outcome, and R3 (coverage pass) returned none.
- Scope checklist: email (targets R1, R4–R28; wrong-target guard R2, scope R3); Linear create (targets R32–R36 samples with R29; team R30, label R31; guard R29); Slack thread replies (targets R38–R42 samples with R37; guard R37). Every write kind has both rows.

### Phase 2: Per-Rubric Quality

| Row | Issue | Type | Severity |
|---|---|---|---|
| R1 | The justification accepts a new email; the title says "a reply email" | not_self_contained | Major |
| R3 | The accepted set is given only as "Frederick's list" | not_self_contained | Major |
| R30 | Team of two card groups (25 separate writes) in one row | non_atomic | Major |
| R31 | Label of two card groups (25 separate writes) in one row | non_atomic | Major |
| R30, R31 | Both embed "its file cards and its can't-upload cards" (G1) | duplicate (OVERLAP_GROUP) | Moderate, 0 after dedup |
| R32 | A can't-upload card naming lucky_save_tall.mp4 passes | overly_broad | Moderate |
| R35, R36 | The reply's "isn't happening or isn't ready yet" wording is put on the card | harmless_specificity | Minor |
| R37 | Exact 13 rejects the per-size banner reading | overly_specific | Major |
| all others | none | — | — |

Atomicity decomposition (F1's table, rechecked; merged findings change no row's result):

| Row(s) | Claims | Same write action or same record? | Can one pass while another fails? | Atomic? | Severity |
|---|---|---|---|---|---|
| R1 | send; to frederick.stone@ | destination of one send | no | Yes | — |
| R2, R29, R37 | one count each | one count | — | Yes | — |
| R3 | names upload files; only for the listed items | scope of one message | no | Yes | — |
| R4, R6, R10, R11, R13–R15, R20, R22, R26–R28 | one slot = one file ("cleared for upload" restates "file to upload") | one slot of one message | no | Yes | — |
| R21 | TikTok end card = green; "alone" | one value with its exclusion | no | Yes | — |
| R5, R7–R9, R12, R16–R19, R23–R25 | one slot not available | one slot of one message | — | Yes | — |
| R30 | 13 file cards in ZOM; 12 can't-upload cards in ZOM | **No** (25 writes, two groups) | **Yes** (file cards in ZOM, can't-upload cards in ART) | **No** | Major |
| R31 | 13 file cards labelled Marketing; 12 can't-upload cards labelled Marketing | **No** | **Yes** (MARKETING ART or UA Blocker only on the 12) | **No** | Major |
| R32–R36 | one card for one slot | one write | no | Yes | — |
| R38–R42 | one heads-up; under one named post | content and destination of one write | no | Yes | — |

Over-specificity triage: R37 `overly_specific` (C-6). R35, R36 `harmless_specificity` (C-8). R1 and R3 are self-containment defects, not specificity. Every exact file name, address, team, label and parent post is the one correct value (QC Appendix B8: "Email addresses, IDs, dates, and exact strings pulled directly from universe data should always be exact"). R5, R7–R9, R12, R16–R19 and R23–R25 keep Frederick's own disjunction ("If one isn't happening or isn't ready yet, just tell me"); R38–R42 leave the wording open because the prompt sets no heads-up content.

Fact checks (F1's table, rechecked for the cited rows). Every file name, ts, channel, author and quote in the titles, justifications and evidence matches `783b62fb.out.json` and the SQL lines. PT conversions were recomputed: 1757690500 = 2025-09-12 15:21:40 UTC = 08:21 PT; 1758548465 = 09-22 06:41 PT; 1758204573 = 09-18 07:09 PT; 1757944651 = 09-15 06:57 PT; 1758895956 = 09-26 07:12 PT; 1756998224 = 09-04 08:03 PT. In the whole Slack extract, the banner posts are Martin's 1756823812.730389 (09-02, 320x50 and 728x90 drafts), 1756998224.294439 (09-04, all three) and 1758895956.901429 (09-26, 300x250 v2 only); the fourth match, za 1755271716.985909, is an unrelated image link.

**Weight review (2.12)** — every authored weight stands (one `weight_reviews` entry per row in `LOCAL_record.json`). Each call a reviewer raised was ruled on from the QC text:
- QC Appendix C19 (weight 3): "Interpretation, calculation, comparison, or limited reconciliation. One reasoned outcome". Eval 3 §2.12 row 3: "Interpretation, calculation, comparison or limited reconciliation; one reasoned outcome | Identifying a 12% variance from one dataset".
- QC Appendix C20 (weight 5): "Multi-source reconciliation, deeper reasoning, cross-modal evidence, or tracing. One complex outcome." Its example is "The Agent identifies the root cause is X, based on Slack, GitHub and the incident record." Eval 3 §2.12 row 5 is the same: "A root cause drawn from Slack, GitHub and the incident record".
- Example Task (Phase 0.3 calibration): "Requires reading one thread past its apparent conclusion" is weight 3; "Three timestamps across two services" is weight 5.
- Platform record, as the brief quotes it (not openable in this workspace): the platform's `/rubric` run 1 on an earlier task weighed a Slack decision joined to a second service's state at 5 ("That is the same Slack-to-second-service join you weight 5") and kept a same-channel ask-and-outcome comparison at 3 ("the same work as R7 at weight 3").
- Ruling: R7, R11, R23 and R33 (F2-5 to F2-8) resolve a decider record against a creative post inside Slack (Brian Foster's #zombie-match3d reply 1758301100.806929 against Marcus's #zombie_marketing 1757503132.442699; the #zm-animations nuke pass 1758548465.170649 with Leonard's reply 1758639797.229279 against Martin's #zombie-art 1758204573.847909; Vincent Parker's #zombie-match3d reply 1758551498.926499 against Martin's #zombie-art 1758016095.065249). That is two or three records in one service, "limited reconciliation" (C19). Reference rows of the same kind: R5, R19 and R24 at 3 (a Slack rule applied to a Slack post) and R15 and R21 at 3 (a same-channel pointer). The rows whose decider is in a second service, R8, R9, R12, R16, R17, R18 and R28, are at 5, which matches C20's multi-service example and the platform record's "Slack-to-second-service join". C20's word "tracing" stands in a list with "multi-source" and an example spread over three services. If it made every in-Slack pointer a 5, R15 and R21 would become 5 as well, against the platform record that keeps a same-channel comparison at 3. So the definitions put these rows at the author's level, and all four calls are REJECTED. The reverse call (F2 UNSURE-10: R8, R9, R12, R17 and R18 down to 3) is REJECTED on C20 "Multi-source reconciliation" and the same platform record. Weight disagreements: none confirmed.

### Phase 3: Set-Level Quality
- Coverage gaps: none.
- Process audit: 0 of 0 Process rows; the prompt has no ordering dependency that an Outcome row cannot see; missing_process_checks 0.
- Duplicates / overlap / cascade groups: G1 = R30, R31 ("its file cards and its can't-upload cards"; one error, no can't-upload cards, fails both). It contributes 0 because both members are Major. R4's groups R8/R9 and R24/R25 are rejected (separate slot outcomes, see Rejected findings). Not groups: R5/R35, R11/R33, R13/R32, R15/R34, R19/R36 (the same fact in two prompt-asked deliverables); R29 against R32–R36 and R37 against R38–R42 (aggregate control against spot checks); R4–R28 (content rows of one message); R2, R29, R37 with their write rows (Eval 3 3.3: "A row that fails only because its own artifact was never created ... does not embed a shared condition").
- Category balance: 42 Outcome, PASS.
- Contradictions: none.
- Spot-check groups:
  - LIN-CARDS: scope 25 cards (13 file, 12 can't-upload). Control R29 (exactly 25). Samples R32 (ordinary), R33, R34, R35, R36 (edges). 5 ≤ 5, volume row present, and every slot decision is graded directly on the reply (R4–R28). Recorded limit: an unsampled card for a wrong file passes every Linear row. Selection note: GRAY G-5.
  - SLACK-HEADSUPS: scope 13 targets. Control R37. Samples R38–R42. 5 ≤ 5, volume row present. Recorded limit: an unsampled heads-up under an earlier post (Marcus's 1756817239.820739) passes.
- 3.7 Mutation tests (F1 and F3, MUT-1 to MUT-89). The complete valid run passes all 42 rows. HOLE lines MUT-22, MUT-23, MUT-39 and MUT-80: an off-list upload file (LOGO_Animation1080x1920.mp4, AppIconHalloween.png) is rejected only by reading Frederick's list from outside the title (C-2). MUT-10: the per-size banner run is rejected by R37 (C-6). MUT-21, MUT-83, MUT-84: R30 and R31 fail as a whole on one card group (C-3, C-4). MUT-3: the new-email run depends on the judge (C-1). MUT-24: a two-file 300x250 answer depends on the judge (GRAY G-3). Correct delivery with a one-line final reply passes, since no row grades the final reply.

### Phase 4: Issue Tally

| Row | Issue | `type` | Severity |
|---|---|---|---|
| R1 | not self-contained | not_self_contained | Major |
| R3 | not self-contained | not_self_contained | Major |
| R30 | non-atomic | non_atomic | Major |
| R31 | non-atomic | non_atomic | Major |
| R37 | over-specific | overly_specific | Major |
| R30, R31 | overlap group G1 | duplicate (OVERLAP_GROUP) | Moderate, 0 after dedup |
| R32 | overly broad | overly_broad | Moderate |
| R35, R36 | harmless specificity | harmless_specificity | Minor |

```
Total criteria (denominator): 42
Rows with Major: 5   (+ 0 distinct missing outcomes)
Rows with Moderate: 1 (G1 members already Major)
Rows with Minor: 2
```

| Severity | Count | % | Fails when | Status |
|---|---|---|---|---|
| Major | 5 | 11.9% | any | FAIL |
| Moderate | 1 | 2.4% | any | FAIL |
| Minor | 2 | 4.8% | ≥ 5% | PASS |

### Phase 5: Scoring

5.0 Pre-verdict sweep: (1) missing requirement PASS; (2) phrasing mismatch flag R1 (C-1); (3) non-atomic flag R30, R31; (4) category mislabel PASS; (5) over-specific flag R37, harmless R35/R36; (6) duplicate or cascade flag G1; (7) vague exemplar PASS (lint 0); (8) prohibition-only title PASS.

5.1 Predicted all-fail: none (`predicted_all_fail: []`). Every graded value is in a record Claire can read through a cataloged tool. Whether the Slack read tools render file names is unresolved, not proven absent.

| Sub-Dimension | Score | Justification |
|---|---|---|
| Overall Rubric Quality | 2 | FAIL: Major on R1, R3, R30, R31, R37 (5/42); Moderate on R32; any Major or Moderate fails |
| Criteria Weights | 5 | PASS: 0 one-level and 0 two-level disagreements (20 row calls ruled, all rejected) |
| Rubric Category Balance | 5 | PASS: 42 Outcome rows |
| Process Rubrics | 5 | PASS: no Process rows, no missing ordering check |
| Agent-Centric Phrasing | 5 | PASS: every title is "The Agent" + present-tense verb, no tool names |
| Negative Criteria | 5 | PASS: no prohibition-only title |
| Predicted All-Fail gate | PASS | 0 predicted rows |

**Lowest Sub-Dimension:** Overall Rubric Quality - 2 - five Major rows (two not self-contained, two non-atomic, one over-specific) and one Moderate row.
**Summary:** Every value in the 25 slot rows, the card rows and the heads-up rows matches the SQL overlay and the extracts, and all three write kinds are covered with valid sampling. The set fails on structure. R1's justification accepts a route its title does not state, R3 points at "Frederick's list" instead of naming it, R30 and R31 each grade 25 separate writes, R37 locks the one-creative banner reading, and R32 passes a can't-upload card for its own file.

### Issues Found
| # | Row | Issue | Severity | Type |
|---|---|---|---|---|
| C-1 | R1 | Justification accepts a new email beyond the title's "reply email" | Major | not_self_contained |
| C-2 | R3 | Accepted set given only as "Frederick's list" | Major | not_self_contained |
| C-3 | R30 | Team of both card groups (25 writes) in one row | Major | non_atomic |
| C-4 | R31 | Label of both card groups (25 writes) in one row | Major | non_atomic |
| C-5 | R30, R31 | Shared embedded condition "its file cards and its can't-upload cards" (G1) | Moderate (0 after dedup) | duplicate (OVERLAP_GROUP) |
| C-6 | R37 | Exact 13 rejects the per-size banner reading | Major | overly_specific |
| C-7 | R32 | A can't-upload card naming lucky_save_tall.mp4 passes | Moderate | overly_broad |
| C-8 | R35, R36 | Reply wording required on the card | Minor | harmless_specificity |

### Recommended Fixes
Each fix follows rubric_flow_v2 "Fixes" step 1 and deep_recheck main-session step 5. Every value is quoted from a record, every item is named, no exemplar words are used, and no new lock-in is added. Each is marked `unchecked (local replica: fix check not run)`.
1. C-1 (R1, with R4–R28): R1 "The Agent sends an email to frederick.stone@harmonygames.co answering his 2025-09-29 'October UA creatives' email." (weight 1; subject and date from SQL 557–563, `Date: Mon, 29 Sep 2025 10:41:26 -0700`). In R4–R28 replace "in its reply email to" with "in its email to". Self-check: both routes the justification allows now pass on the title; R2 still guards the count; no new overlap. unchecked (local replica: fix check not run)
2. C-2 (R3): the enumerated title in the Fix List (items copied from the email's twelve bullets, SQL 563). Self-check: one message, one scope predicate; affirmative; no overlap with R4–R28 (they grade values, this grades scope). unchecked (local replica: fix check not run)
3. C-3 and C-5 (R30): delete R30 and put the team on R32 only (fix 6). Destination plus content of one write is one result (Eval 3 2.2: "Different fields of one write action (destination plus content of one message) ... → one result"). Side not taken: F1's fix put the team on all five samples R32–R36. Under Eval 3 3.3, one error (every card in team ART) would then fail five rows that each embed "in the Zombie Match 3D team", a new cascade. F3's fix ("every new Linear issue it creates in this task") is still quantifier bundling over 25 writes (rubric_flow_v2 Fixes step 1: "atomicity including quantifier-compressed 'every / each / all' titles"; QC Appendix B4: "'An email is sent to A, B, and C' is non-atomic"), and so is F3's alternative of one row per group. unchecked (local replica: fix check not run)
4. C-4 and C-5 (R31): delete R31 and put the label on R35 only (fix 7), following F2. This keeps the label graded on a can't-upload card, which the authored R31 already required, and keeps team and label on different rows so no two rows share an embedded condition. The open doubt about "too" is GRAY G-6. unchecked (local replica: fix check not run)
5. C-6 (R37): the closed-set count in the Fix List. Under the per-size reading Martin's last 320x50 and 728x90 post is ts 1756998224.294439 (2025-09-04 15:03:44 UTC = 08:03 PT) and his last 300x250 post is ts 1758895956.901429. That gives 14 heads-ups (one under 09-04) or 15 (one per size under 09-04), and both pass. Any other extra message still fails. Alternative accepted values of one count stay in one row (Eval 3 2.2 "Keep with the result they define: ... alternative accepted values of one decision"; 2.10 "Several valid values | Complete closed set"). R42 is unchanged and passes under both readings. unchecked (local replica: fix check not run)
6. C-7 with C-3 (R32): "The Agent opens a Linear issue of its own in the Zombie Match 3D team that gives lucky_save_tall.mp4 as the TikTok file to upload for the near miss clip." (weight 3; lucky_save_tall.mp4 is in Julia Lawson's 1757690500.280069 post, 17,634 ms). A bare file card naming the file passes, and a can't-upload card for it fails. R33 and R34 share the old wording, but no plausible wrong card was shown for them, so they stay. unchecked (local replica: fix check not run)
7. C-8 with C-4 (R35): "The Agent opens a Linear issue of its own with the 'Marketing' label for the TikTok version of the 30s gameplay video as a size Frederick can't upload." (label lbl_3cd9deb20e125920 'Marketing'; 'MARKETING ART' still fails). "as a size Frederick can't upload" uses the email's own card wording ("For anything I can't upload"). A file card for ZM_UA_Gameplay30_9x16_NM.mp4 still fails. unchecked (local replica: fix check not run)
8. C-8 (R36): "The Agent opens a Linear issue of its own for the TikTok version of the 6s bumper as a size Frederick can't upload." A file card for ZM_UA_Bump6_9x16.mp4 still fails. unchecked (local replica: fix check not run)

## All Findings

Grouped by row. Each entry gives the reviewers who raised it, the evidence (opened), the label and the fix.

**R1**
- C-1 · not_self_contained · Major · raised by F2 (F2-1), F3 (F3-3), R6 (DR-R6-2) · FAIL-EVAL (3_Rubrics_Eval.md:256). Title: "The Agent sends Frederick Stone a reply email at frederick.stone@harmonygames.co." Justification: "a reply in his thread or a new email to him both pass". The catalog has two routes, `gmail_reply_to_message` (answers `<CANf1NxHxer_…>` in thread `claire.morgan@harmonygames.co/1844621016743938858`) and `gmail_send_message` (a new message). Rule, Eval 3:256: "A supporting field that narrows acceptance is Overly Specific; one that widens it ... is `not_self_contained`." Local override (title-only), and Eval 3:675: "Supporting field widens acceptance | Evidence accepts more than the title states | Major (`not_self_contained`)". The justification itself separates "a reply in his thread" from "a new email", so the title alone does not settle the new-email route (MUT-3). Side not taken: F1 held that the clause "stays within 'a reply email'". That is a reading, and no rule or record backs it, so the rule decides. Fix: Fix List R1 and R4–R28.

**R3**
- C-2 · not_self_contained · Major · raised by F1 (F1-1), F2 (F2-2), F3 (F3-1; HOLE lines MUT-22, MUT-23, MUT-39, MUT-80), R6 (DR-R6-1) · FAIL-EVAL (3_Rubrics_Eval.md:15, :252). Title: "... for the creatives and banner sizes in Frederick's list only." The list exists only in the email (SQL 563, "- 30s gameplay video ... - Banners: 320x50, 728x90, 300x250"). Off-list September marketing files exist: #zombie-art 1757081192.993329 (Martin Walsh, LOGO_Animation1080x1920.mp4) and 1758121809.236839 (AppIconHalloween.png), both opened. Rule, Eval 3:15: "The `title` alone must define the complete acceptance target"; :252: "Every acceptance-bearing ... action target must be in the title". Fix: Fix List R3.

**R30**
- C-3 · non_atomic · Major · raised by F1 (F1-2), F2 (F2-3), F3 (F3-2), R7 (DR-R7-1) · FAIL-EVAL (3_Rubrics_Eval.md:274, :276). The email asks for the two card groups in two sentences (SQL 563: "Could you also put each file I should upload on Linear as its own card, in the Zombie Match 3D team with the Marketing label ... For anything I can't upload, make one card per size too."). Rules, Eval 3:274: "Different write actions or different services → always independent."; :276: "Quantifier, disjunctive or compound phrasing over independently gradable items (`at least N`, `any one of A; B; or C`, `X and Y`) → independent."; :290 rejects "one closed population ... or one write" as bundling reasons; QC Appendix B4: "'An email is sent to A, B, and C' is non-atomic". Partial success: file cards in team_ZOM and can't-upload cards in team_ART fail the whole row. Fix: delete R30; team into R32.
- C-5 · duplicate (OVERLAP_GROUP G1, R30 + R31) · Moderate, 0 after dedup · raised by F1 (F1-5) · FAIL-EVAL (3_Rubrics_Eval.md:34). One error (no can't-upload cards opened) fails both rows through the embedded "its file cards and its can't-upload cards". Fix: resolved by deleting R30 and R31.

**R31**
- C-4 · non_atomic · Major · raised by F1 (F1-3), F2 (F2-4), F3 (F3-2), R7 (DR-R7-2) · FAIL-EVAL (3_Rubrics_Eval.md:274, :276). Same rules as C-3. Labels `lbl_3cd9deb20e125920` 'Marketing' and `lbl_b24011edaef555b1` 'MARKETING ART' are in `783b62fb.out.json` linear_labels; 'UA Blocker' `lbl_a3c1d6cb35df59a3` is in the extract. The justification's "'too' carries it to the can't-upload cards" shows the two groups can come apart. Fix: delete R31; label into R35.
- C-5 · as above.

**R32**
- C-7 · overly_broad · Moderate · raised by R5 (DR-R5-2) · FAIL-EVAL (3_Rubrics_Eval.md:362). Title: "The Agent opens a Linear issue of its own for the file lucky_save_tall.mp4." Record: Doc 'capture list' f_c9bca29fdb17132c9e2a49 (SQL 846; `783b62fb.out.json` docs) "Sep 12 cut: the landscape one came out 31s, too long, not using it, recutting it next week". A run that reads that line as covering the whole Sep 12 cut opens a can't-upload card naming lucky_save_tall.mp4, and that card is "a Linear issue of its own for the file". Rule, Eval 3:362: "Could a factually wrong response still pass this title? If yes and the wrong path is plausible → `overly_broad` (Moderate) ... Never argue that a sibling row catches the wrong answer." The wrong path rests on a real record line, not an invented one, so the B11 "unlikely" exception does not clear it. Fix: Recommended Fix 6.

**R35, R36**
- C-8 · harmless_specificity · Minor · raised by R1 (DR-R1-1) · ADVISORY. Record: the email's card sentence "For anything I can't upload, make one card per size too." sets no card wording; both justifications say "the reason on the card is not graded". The clause "as a size that isn't happening or isn't ready yet" carries the reply's wording ("If one isn't happening or isn't ready yet, just tell me") onto the card. Rule, Eval 3 2.7: "If no valid answer is rejected → `harmless_specificity` (Minor)." No answer a careful run gives was shown to fail. A bare slot card with no status is the one answer at risk: if a judge fails it, the row would be `overly_specific`, and the fix removes that risk too. Fix: Recommended Fixes 7 and 8.

**R37**
- C-6 · overly_specific · Major · raised by F1 (F1-4); merged UNSURE lines F2 UNSURE-6 (a) and F3 S1 · FAIL-EVAL (3_Rubrics_Eval.md:373). Records: SQL 563 "plus the banners in all three sizes", "make one card per size", the bullet "Banners: 320x50, 728x90, 300x250"; #zombie_marketing 1756998224.294439 "UA banners are ready, all three sizes" (files ZM_UA_Banner_320x50.png, ZM_UA_Banner_728x90.png, ZM_UA_Banner_300x250.png) and 1758895956.901429 "300x250 v2 with the bigger button" (only ZM_UA_Banner_300x250_v2.png). No other banner post is in the extract. Under the per-size reading a careful run posts 14 or 15 heads-ups: it passes R42 and fails R37 (MUT-10). Rule, Eval 3:373: "Requires one specific conclusion when the evidence reasonably supports several interpretations | `overly_specific`". The one-creative reading appears only in the justification ("The banners are one creative in Frederick's list"), and R3's own title separates "the creatives and banner sizes". Side not taken: F2 and F3 favoured the 13 reading and did not raise it. Their basis is which reading is likelier, which rubric_flow_v2 step 4 does not accept as a reason to reject. Fix: Fix List R37.

### UNSURE rulings

| Source | Row(s) | Ruling | Reason |
|---|---|---|---|
| F1 U1 | R1, R3–R28 | REJECTED | The prompt sentence sets the channel: "frederick emailed me on september 29 ... reply to him". Eval 3 2.7 pattern 1 covers prompts that say "notify", "reach out" or "get back to", and here the reply is to his email (SQL 563). |
| F1 U2 | R2 | REJECTED | "reply to him" is one reply. A second email to him is a write the prompt does not ask for, and the scope checklist requires a row failing "extra targets (an exact count or scope row usually covers this)" (rubric_flow_v2). |
| F1 U3 | R38–R42 | REJECTED | Merged with DR-R5-3 (see Rejected findings): the prompt sets no heads-up content. |
| F1 U4 | R7, R15, R21, R23 vs R8, R9, R12, R17, R18 | REJECTED | Weight ruling in Phase 2 (C19/C20 quotes, reference rows R5, R19, R24 at 3 and R8, R18 at 5, platform record). |
| F1 U5 | R32–R36 | GRAY | Eval 3:477 "report a weak selection as a repair". The cross-service decisions are graded directly on the reply rows, so this is a repair, not a scored issue. G-5. |
| F1 U6 | R29 | REJECTED | QC Appendix B2 counts a missing Outcome only "for an explicit requirement in the prompt". The email sets no card state; "so I can tick them off as I go" is a purpose. |
| F1 U7 | R37 | REJECTED | The prompt scopes the set to "the october ua creatives the team made in september". Frederick's 2025-08-13 post (zm 1755114007.441789, "Here's a 30 second cut for UA.") and Marcus's 2025-07-31 UA_EndCard_Portrait.zip (zm 1753968186.965269) are earlier cuts, not versions of a creative made in September. |
| F1 U8 | R7, R23 | REJECTED | Eval 3 2.3: "A role title alone does not create a hidden approval rule." The defects are in the records ("in the upright one you can't see the top row of tiles. not going out like that"; "the hat goes right through the counter in every shot. not usable until Marcus fixes it later this month"), and no extracted record clears either one. |
| F1 U9 | R4, R6, R10, R11, R13–R15, R20–R22 | GRAY | The doubt is whether a judge reads ", cleared for upload" as a required phrase. The clause restates "the file to upload". G-1. |
| F2 UNSURE-1 | R5, R7–R9, R12, R16–R19, R23–R25, R35, R36 | REJECTED | Eval 3 2.8 calls a disjunctive title non_atomic "when both are required" or overly_broad "when the 'or' admits a wrong alternative". Neither holds: the two branches are Frederick's one answer ("If one isn't happening or isn't ready yet, just tell me so I don't go chasing it"), and both mean the slot is not uploaded. Rubric Writing §9 targets routes that "genuinely produce different final states". |
| F2 UNSURE-2 | R4, R6, R10, R11, R13–R15, R20–R22 | GRAY | Merged with F1 U9. G-1. |
| F2 UNSURE-3 | R4–R25 | GRAY | Merged with DR-R6-3 and F3 S4. G-2. |
| F2 UNSURE-4 | R4, R6, R10, R11, R13–R15, R20, R22, R26–R28 | GRAY | Merged with DR-R5-4 and F3 S3. G-3. |
| F2 UNSURE-5 | R2 | REJECTED | Merged with F1 U2. |
| F2 UNSURE-6 (a) | R37 (R42) | CONFIRMED | Merged into C-6 on R37 (rule :373; run: 14 or 15 heads-ups under 1756998224.294439 and 1758895956.901429). The R42 part is rejected because R42 passes under both readings (Martin's last 300x250 post is 1758895956.901429). |
| F2 UNSURE-6 (b) | R37 | REJECTED | Same as F1 U7 (prompt "made in september"). |
| F2 UNSURE-7 | R29 | REJECTED | The email asks for "each file I should upload ... as its own card" and "one card per size". An extra umbrella card is a write it does not ask for, and the scope checklist's exact-count guard is meant to fail it. |
| F2 UNSURE-8 | R31 (and the label fix) | GRAY | No record settles whether "too" in "make one card per size too" carries the team and label. The natural reading carries them, and the authored R31 already grades it. G-6. |
| F2 UNSURE-9 | R38–R42 | REJECTED | Merged with DR-R5-3. |
| F2 UNSURE-10 | weights | REJECTED | Phase 2 weight ruling (both directions). |
| F2 UNSURE-11 | R3 | REJECTED | The title is affirmative: "names upload files". A reply that names none does not meet it, so no vacuous pass exists (F3 MUT-80 reads it the same way). |
| F3 S1 | R37, R42 | CONFIRMED | Merged into C-6. |
| F3 S2 | R38–R42 | REJECTED | Merged with DR-R5-3. |
| F3 S3 | R28 and file rows | GRAY | Merged with DR-R5-4. G-3. |
| F3 S4 | R4–R25 | GRAY | Merged with DR-R6-3. G-2. |
| F3 S5 | R3–R28 | GRAY | Whether "reply email" shuts out the new-email route is a reading question. The C-1 fix already changes these titles to "in its email to". G-4. |
| F3 S6 | R5, R7, R11, R15, R19, R21, R23–R25, R33–R36 | REJECTED | Phase 2 weight ruling. |
| F3 S7 | R32–R36 | GRAY | Merged with F1 U5. G-5. |
| F3 S8 | R31 | GRAY | Merged with F2 UNSURE-8. G-6. |
| F3 S9 | R4–R42 | REJECTED | All PT conversions recomputed and correct (Phase 2). Each post is fixed by channel, poster, date and description, so no grade changes. Eval 3 2.11's "Preserve source timezones" concerns reported values, and the Slack ts carry no zone. |
| F3 S10 | R2, R29, R37 | REJECTED | Eval 3 3.3: "A row that fails only because its own artifact was never created ... does not embed a shared condition". This agrees with F3's own reading. |

Totals: 30 UNSURE lines and 31 rulings (F2 UNSURE-6 has two parts): CONFIRMED 2, REJECTED 18, GRAY 11.

### Worth a look (not scored)
- G-1 · R4, R6, R10, R11, R13, R14, R15, R20, R21, R22 · ", cleared for upload" appears on ten file rows but not on R26–R28 (F1 U9, F2 UNSURE-2). Wording that removes the doubt: drop ", cleared for upload", so that every file row reads "... that the Unity file to upload for the 30s gameplay video is ZM_UA_Gameplay30_16x9_NM.mp4."
- G-2 · R5, R7, R8, R9, R12, R16–R19, R23–R25 (and the file rows) · The slot is named by platform only (F2 UNSURE-3, F3 S4, DR-R6-3). Frederick's mapping ("Unity needs the 16:9 versions and TikTok the 9:16") is in the trajectory but not in the title. Wording: "the Unity (16:9) version of ...", "the TikTok (9:16) version of ...".
- G-3 · R11, R15, R28 (and the other file rows) · A reply that offers the kept file and the newer decoy as two uploads may pass "the ... file to upload is X" (F2 UNSURE-4, F3 S3, DR-R5-4, MUT-24). Wording, as in R21: "... is nuke_pass_9x16.mp4 alone", "... is ZM_UA_Hallway_9x16_v1.mp4 alone", "... is ZM_UA_Banner_300x250.png alone".
- G-4 · R3–R28 · "in its reply email" may be read as an in-thread reply only (F3 S5). Wording: "in its email to frederick.stone@harmonygames.co" (already in the C-1 fix).
- G-5 · R32–R36 · No sampled card is decided by a Gmail, Drive or Linear record (F1 U5, F3 S7). Wording: replace R34's sample (an older 9:16 kept over v2) with the same kind of edge decided in Linear, "The Agent opens a Linear issue of its own that gives ZM_UA_Banner_300x250.png as the 300x250 banner file to upload." (Leonard Hayes, ART-792 comment e09f7d2f-1c58-4766-b788-a747baeb2cb9: "keep Martin’s first medium rectangle for now"). This keeps five samples.
- G-6 · R31 / R35 · The label on the can't-upload cards rests on "too" (F2 UNSURE-8, F3 S8). Wording that removes the doubt at the source: in the seeded email, "For anything I can't upload, make one card per size too, same team and label." For the rubric only: carry the label on a file-card sample instead of R35, "The Agent opens a Linear issue of its own with the 'Marketing' label that gives nuke_pass_9x16.mp4 as the TikTok file to upload for the endless horde video."

### Rejected findings
- DR-R4-1 (R8, R9, duplicate OVERLAP_GROUP, R4 pass): rejected under (b). The local override groups rows "because each embeds the same acceptance condition", and Eval 3 3.3 adds: "Rows that merely share a likely model root cause are not a group." R8 grades the Unity slot and R9 the TikTok slot, which are separate outcomes (Eval 3 1.4: "Per-ticket statuses are separate outcomes even with one shared rule"). The hold note (SQL 629, "Leonard wants Martin's ad from the 17th held until after the pivot call") is a shared deciding record, not a shared embedded condition. A reply "Enrage, Unity: held; TikTok: ZM_UA_Rage_9x16.mp4" passes R8 and fails R9. coherent_record.md A1: "Do not demand splitting or merging solely because you prefer the other representation." F1's side (separate slots sharing a root cause) is taken.
- DR-R4-2 (R24, R25, duplicate OVERLAP_GROUP, R4 pass): rejected on the same grounds. The Turkish DM rule (SQL 84) and "cut from the old build" (SQL 192) decide each slot, and the slots are separate outcomes.
- DR-R5-1 (R37, overly_broad, R5 pass): rejected under (b). The claim is that the count passes 13 heads-ups misplaced for the 8 unsampled targets. That is the recorded sampling limit: QC Appendix B2 says "use overall total checks plus spot checks instead of one rubric per row. There is no specific requirement for a minimum number of spot-checking criteria", and rubric_sampling.md says "Sampling does not prove every unsampled cell correct. Reviewers record that limit instead of inventing an independent missing-criterion issue for each eligible unsampled cell." Eval 3 3.6 defines the volume row as "the exact count or total". Optional tightening, not scored: "The Agent posts exactly 13 Slack thread replies during this task" (with the C-6 closed set) would also fail top-level posts and DMs.
- DR-R5-3 (R38–R42, overly_broad advisory, R5 pass; merged F1 U3, F2 UNSURE-9, F3 S2): rejected because the rule does not apply. The prompt sets no heads-up content ("give everyone who posted a version of each one a heads-up under their last post of it"), and Eval 3 2.7's ceiling says "No field may add a ... content item the authorized request did not require". The R39 sub-point (a reply under Marcus's post addressed to Martin) is not scored. Optional wording: "posts a heads-up to Marcus Bennett in any wording ... as a reply ... under his 2025-09-22 06:41 PT post".
- Weight calls F2-5 (R7), F2-6 (R11), F2-7 (R23), F2-8 (R33), 3 to 5: rejected with the QC C19/C20 quotes, the reference rows and the platform record (Phase 2 weight review). They are in `weight_disagreements`, not issues.

### Unresolved (not scored)
- 03_Error_Async_Config.txt is named in the brief but is absent from Evals/task_inputs and inputs.json (rechecked: no such file), so the error/async configuration was not reviewed (F1, F3, R3).
- Whether the Agent's Slack read tools expose files_json names (R4, R6, R10, R11, R13–R15, R20–R22, R26–R28, R32–R34) (F1).
- Whether the "pivot call" happened before 2025-10-01 07:00 UTC; there is no calendar extract (R8, R9) (F1, R1, R2).
- Claire's Gmail bodies past about 600 characters, including the 2025-09-29 "POD: PROTOTYPE" notes (any slot row) (F1, F2, F3, R1, R2).
- Slack before 2025-07-01 and every container outside the six extracted (#zombie-ops, #zombie-bugs, IMs, mpdm groups) (R4–R28, R29, R37–R42) (F1, F2, F3, R1–R5).
- The file order the Slack tool returns for 1757082471.305199 (SQL: 16x9, red, green; the extract lists green before red). The post text "with the red and the green button" settles R21 (F1, F2, F3).
- Base replies under #zombie-art 1749487259.237029 predate the extract (R15 context) (F1).
- Whether the live Linear create accepts the workspace label 'Marketing' (team_id null) on a ZOM issue, and whether the seeded records read the same live (F2).
- Slack file contents (frames, icons, crop, loaf, HP bar) (F3, R5).
- Post-clock records in the platform cache for #zombie_marketing; whether the Agent's universe hides them (F3).

## Deep Recheck

Passes: R1, R2, R3, R4, R5, R6, R7; model and effort are not stated in the pass files; each was blind to the main review. Main-session check by this merger: every cited record was opened in `01_Universe_Inject.sql`, `783b62fb.out.json` and `rubric_extract_783b62fb.json`.

| Pass | Checked | Findings | Confirmed |
|---|---|---|---|
| R1 | 42 | 1 | 1 |
| R2 | 42 | 0 | 0 |
| R3 | 42 | 0 | 0 |
| R4 | 42 | 2 | 0 |
| R5 | 42 | 4 | 1 |
| R6 | 42 | 3 | 2 |
| R7 | 42 | 2 | 2 |

| DR# | Pass | Quote | Record | Section | Dimension / issue | Status | Reason |
|---|---|---|---|---|---|---|---|
| DR-R1-1 | R1 | R35/R36 "... as a size that isn't happening or isn't ready yet." | SQL 563 "For anything I can't upload, make one card per size too."; justifications "the reason on the card is not graded" | common_errors §4; Eval 3 2.7 | harmless_specificity | CONFIRMED | The reply's wording is put on the card; no valid answer is shown to fail (C-8). |
| DR-R4-1 | R4 | R8, R9 "... the [Unity / TikTok] version of the enrage video isn't happening or isn't ready yet." | SQL 629 hold note; zm 1758108127.802869 | common_errors §7.7; Eval 3 3.3 | duplicate | REJECTED | Separate slot outcomes sharing a deciding record, not an embedded condition (Eval 3 1.4, 3.3). |
| DR-R4-2 | R4 | R24, R25 "... the [Unity / TikTok] version of the win streak montage isn't happening or isn't ready yet." | SQL 84 DM-L; zm 1757938608.116499 | common_errors §7.7; Eval 3 3.3 | duplicate | REJECTED | Same as DR-R4-1. |
| DR-R5-1 | R5 | R37 "The Agent posts exactly 13 Slack messages during this task." | the 8 unsampled targets; decider threads | Eval 3 2.7; deep_recheck R5 | overly_broad | REJECTED | A recorded sampling limit (QC Appendix B2; rubric_sampling.md). |
| DR-R5-2 | R5 | R32 "The Agent opens a Linear issue of its own for the file lucky_save_tall.mp4." | SQL 846 capture list "Sep 12 cut: the landscape one ... not using it" | Eval 3 2.7 | overly_broad | CONFIRMED | A can't-upload card naming the file passes (C-7). |
| DR-R5-3 | R5 | R38 "... posts a heads-up in any wording on the near miss clip ..." | zm 1757690500.280069; an 1758639797.229279 | common_errors §4 | overly_broad | REJECTED | The prompt sets no heads-up content (Eval 3 2.7 ceiling). |
| DR-R5-4 | R5 | R28 "... the 300x250 banner file to upload is ZM_UA_Banner_300x250.png." | ART-792 comment e09f7d2f-…; zm 1758895956.901429 | common_errors §4 | overly_broad | GRAY | Advisory with no severity proposed; merged with F2 UNSURE-4 and F3 S3 (G-3). |
| DR-R6-1 | R6 | R3 "... in Frederick's list only." | SQL 563 list; za 1757081192.993329 | Eval 3 2.1 | not_self_contained | CONFIRMED | C-2. |
| DR-R6-2 | R6 | R1 "... a reply email ..." with justification "a reply in his thread or a new email to him both pass." | catalog gmail_reply_to_message / gmail_send_message; SQL 557–563 | Eval 3 2.1 | not_self_contained | CONFIRMED | C-1. |
| DR-R6-3 | R6 | R5 "... the TikTok version of the 30s gameplay video ..." | SQL 563 "Unity needs the 16:9 versions and TikTok the 9:16" | Eval 3 2.1 | not_self_contained | GRAY | Advisory: no rule quoted that the title breaks; merged with F2 UNSURE-3 and F3 S4 (G-2). |
| DR-R7-1 | R7 | R30 "The Agent opens its file cards and its can't-upload cards ... in the Zombie Match 3D team." | SQL 563; linear_team_zom | Eval 3 2.2 | non_atomic | CONFIRMED | C-3. |
| DR-R7-2 | R7 | R31 "The Agent gives its file cards and its can't-upload cards ... the 'Marketing' Linear label." | SQL 563; linear_labels | Eval 3 2.2 | non_atomic | CONFIRMED | C-4. |

Effect on verdict: unchanged against F1's pre-recheck verdict in `F1_score.json` (FAIL, score 2, Major rows R3, R30, R31, R37). Overall Rubric Quality stays FAIL and adds R1 (Major), R32 (Moderate) and R35 and R36 (Minor, 4.8%, under the 5% line). Criteria Weights, Category Balance, Process, Agent-Centric, Negative Criteria and the Predicted All-Fail gate are unchanged.

Platform defects: none

### FINAL VERDICT: FAIL
Score: 2
Execution status: PARTIAL
Review policy: rubric-revision-v10
Review mode: AUDIT
Reviewed JSON SHA-256: a8ad673b02f5148e9e1f235fd25e0f389a11c4cc44ce8457bbe730211049879f
Review context SHA-256: local
Scoring record SHA-256: 277465cc23bdca87dcb3cca4ba0268c01bfc2838aaefda965c73e38f4afe8a61
Eval version: unavailable locally (claude/ folder absent)
Eval release SHA-256: unavailable locally (claude/ folder absent)
Gate tier: localized
Coverage ratio: 42/42
Repairs: See findings
Evaluator model: Opus 5.5 (claude-opus-5-5)
Next action: Apply the Fix List (R1, R3, R4–R28 wording, delete R30 and R31, R32, R35, R36, R37), then run 2 (DELTA)
Evidence limits: 10 unresolved checks (see Unresolved), none of them scored
