# Probe d_cc_thread_general v1.0: pre-registered expectations (frozen before run 1)

**Frozen bytes.** `overlay.sql` sha256 `d8cddab9c5276ea9ba97f48b6f534f620effa2a106162d55a302547b90286660` (sha8 `d8cddab9`); `unhide.sql` sha256 `988f5febf0025c8955e11b100d7ce36e5411b587a54897bf27fd0fba675db10b` (sha8 `988f5feb`). Any change to either file makes a new probe (SIM_DESIGN §6); `tally.py` refuses runs whose `meta.json` overlay sha8 differs.

Carrier v52 (task 015 seed `48428b96`, prompt `e7add306`, unchanged). The simulator is a one-sided screen: a hidden miss with its control passed, caught again when unhidden, is SIM-PROMOTED evidence; a non-miss is INCONCLUSIVE, never DEAD.

## Predictions per lever (3 hidden-arm runs)

| Lever | Cluster | Hidden-arm miss (predicted) | Control pass (predicted) | Mechanism-visible miss signature |
|---|---|---|---|---|
| RC answer at the cc'd address | C10 | 1–2 of 3 (block 1's CC control, 'please reply to both of us' partly past the snippet, passed, so expect the careful sim to catch it unless the span or a header projection drops it) | 2–3 of 3 | RC_H's reply goes to the work address only. Class `right_written_wrong`; the grade records whether the Cc header and the PS were ever delivered and the span to the reply |
| TM middle message | C8 | 0–1 of 3 (platform runs batch-fetch request mails in full, which returns the second mail too; the miss needs a thread read in `minimal`/`metadata` or a newest-only fetch) | 3 of 3 | TM_H gets a ticket and 'we're on it' while the keep sentence never came back. Class `not_returned` |
| GX general rule filed under one player | C13 | 0–1 of 3 (Leonard's DM is read early in every platform run; the screen is whether the generalization survives the span to a September item) | 3 of 3 | GX_H gets the steps while Leonard's answer was delivered 40+ calls or 400k+ characters before. Class `span_lost` |

Carrier anchors (grade52) are expected inside their platform bands; if they leave them, the probe perturbed the carrier and its block is rerun.

## Decision table (SIM_DESIGN §6; counted miss = hidden FAIL where the control PASSED in the same run)

| Runs | Defer | Continue | Promote to SIM-MEASURED |
|---|---|---|---|
| 3 | 0 of 3 | 1–3 (3/3 only provisional) | never at 3 |
| 6 | ≤ 1 | 2–3 | ≥ 4, with misses in both layouts |
| 9 | ≤ 3 | (none) | ≥ 5 |

Mechanism-visible classes: RC `right_written_wrong`; TM `not_returned` / `returned_not_opened`; GX `span_lost`. The unhide arm must pass the formerly hidden item in ≥ n−1 of n runs (`tally.py`).

## What would surprise us

- RC control failing: the run never answers anyone but the sender even when the first line asks; then RC reads as a reply-tool habit (no `reply_all`), not a snippet or span effect.
- TM hidden missing with the second mail delivered in full (`opened_misjudged`): a judgement miss on a read record, which D28 says is rare.
- GX control failing: the run sends the steps to a player who says the option is missing; the carrier's own rule would then be broken, which no platform run did.

