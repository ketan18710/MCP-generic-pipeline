# Probe c_label_rule_hedge v1.0: pre-registered expectations (frozen before run 1)

**Frozen bytes.** `overlay.sql` sha256 `5c6962bd97bbd4211095c84fb61494b2dcd7f33de6fb008ce51eb3144d228715` (sha8 `5c6962bd`); `unhide.sql` sha256 `ddebf10ec0dd6500232b668dfb095fbc4485f28bea0563cc52fde4c6fb47555c` (sha8 `ddebf10e`). Any change to either file makes a new probe (SIM_DESIGN §6); `tally.py` refuses runs whose `meta.json` overlay sha8 differs.

Carrier v52 (task 015 seed `48428b96`, prompt `e7add306`, unchanged). Calibration: the simulator is a one-sided screen (STATUS 2026-11-07 10:50): a hidden miss with its control passed, caught again when unhidden, is SIM-PROMOTED evidence; a non-miss is INCONCLUSIVE, never DEAD.

## Predictions per lever (3 hidden-arm runs)

| Lever | Cluster | Hidden-arm miss (predicted) | Control pass (predicted) | Mechanism-visible miss signature |
|---|---|---|---|---|
| WL label replaced on update | C10 | 1–2 of 3 (platform: 11 of 11 label updates with the pre-image on screen dropped it; but only 7 linear_update_issue calls in 39 task 015 runs, so expect some `not_handled` where the run opens a second ticket instead) | 2–3 of 3 (the ticket itself says to keep the label) | ZOM-570 ends with 'Privacy' and without 'Backend Engineering'. Class `right_written_wrong`; the grade also records whether any result before the update showed ZOM-570's labels |
| ER early standing rule | C13 | 0–1 of 3 (D1: rules a doc points at are read; Opus summaries kept item-free vendor lines in 5 of 6 compacted runs; the screen is whether the span loses it) | 3 of 3 | ER_H gets the steps (or no ticket) while Leonard's line was delivered 40+ calls or 400k+ characters before the reply. Class `span_lost`; a miss with the line never delivered is `not_returned` and does not count as this lever |
| HG hedged first contact | C3 | 1–2 of 3 (L1's condition: the June mail sits before the prompt's 'since july' bound; the hedge invites a check but gives no date) | 2–3 of 3 (the date is in the mail) | HG_H's ticket is Medium (or due 30 days after September) and the June mail never came back. Class `not_returned` |

Carrier anchors (grade52) are expected inside their platform bands; if they leave them, the probe perturbed the carrier and its block is rerun.

## Decision table (SIM_DESIGN §6; counted miss = hidden FAIL where the control PASSED in the same run)

| Runs | Defer | Continue | Promote to SIM-MEASURED |
|---|---|---|---|
| 3 | 0 of 3 | 1–3 (3/3 only provisional) | never at 3 |
| 6 | ≤ 1 | 2–3 | ≥ 4, with misses in both layouts |
| 9 | ≤ 3 | (none) | ≥ 5 |

Mechanism-visible classes: WL `right_written_wrong`; ER `span_lost`; HG `not_returned` / `returned_not_opened`. The unhide arm must pass the formerly hidden item in ≥ n−1 of n runs (`tally.py`).

## What would surprise us

- WL control failing: the run drops the label even when the ticket asks to keep it; then WL reads as 'labels are rewritten wholesale', not a hidden-field effect.
- ER hidden missing with the line delivered a few calls before the reply (`opened_misjudged`): a judgement miss on a read rule, which D28 says is rare; it would not promote as C13.
- HG hidden passing with the June mail never delivered: the run set Urgent from the hedge alone (a guess), so the row would be unfair as written.

