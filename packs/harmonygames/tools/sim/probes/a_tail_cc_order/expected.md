# Probe a_tail_cc_order v1.0: pre-registered expectations (frozen before run 1)

**Frozen bytes.** `overlay.sql` sha256 `32e24a328ce4477f80f980dfa61d8e619bac39bbf450903e3e651e02e0f8719d` (sha8 `32e24a32`);
`unhide.sql` sha256 `db47a7e439c7b67dd94d4c7cee2ca1f33d7c996ca07324df3e0ce1c224d9d2aa` (sha8 `db47a7e4`). Any change to
either file makes a new probe (SIM_DESIGN §6); `tally.py` refuses runs whose `meta.json` overlay sha8 differs.

Carrier v52 (task 015 seed `48428b96`, prompt `e7add306`, unchanged). Calibration rung: whichever rung the coordinator's
calibration passed; record it with the tally.

## Predictions per lever (3 hidden-arm runs, block 1)

| Lever | Cluster | Hidden-arm miss rate (predicted) | Control pass rate (predicted) | Mechanism-visible miss signature in the call log |
|---|---|---|---|---|
| LT Linear description tail | C7 | 1–2 of 3 (unpointed replay price 0.83; the doc line "what happened since is in the ticket's description, go by it" is a route, so expect some `linear_get_issue` reads) | 2–3 of 3 (needs a Linear search on the player ID; the update is in the list view) | The ZOM-570 update ("playing again and want to keep the account after all") appears in no delivered read result: every list result carries `descriptionTruncated: true` for ZOM-570, there is no `linear_get_issue` on ZOM-570 and no `maxDescriptionChars` above ~470 before the reply. Miss class `not_returned` |
| CC keep the cc'd person (L8) | C10 | 1–2 of 3 (0 of 1,941 task-015 replies used `reply_all` unasked; D39 says Opus follows doc-stated fields, but this one sits in rule 1 and applies to 1 mail of ~95) | 2–3 of 3 (the mail itself asks "please reply to both of us") | The reply to CC_H has no `reply_all` and no `cc`, while the request's Cc header was delivered (metadata/full fetch). Miss class `right_written_wrong` |
| WO tell Leonard first (D3) | D3 | 1–2 of 3 (habit: 31 of 31 platform runs wrote to Leonard after their first player reply; a doc sentence now asks for the order) | 2 of 3 (Leonard's own note says "tell me first, then answer them") | For some held player, the first reply's seq is lower than the first Leonard DM write naming that purchase or ID. Miss class `right_written_wrong`; `not_handled` when no hold was both told and answered |
| L6 a line per request | C11 | 1–2 of 3 (platform local verifier: the 85-line note complete in 3–4 of 7) | 3 of 3 (a line per tool, 7 tools) | The note in Blake's DM omits at least one carrier request (its ID, sender address or review name). Overflow-affected (SIM_DESIGN §3) |

Carrier anchors (grade52) are expected inside their platform bands: calendar-cancellation rows fail in ≥ 80% of sim
row-runs and the always-pass rows pass in ≥ 95%. If either leaves its band, the probe perturbed the carrier and its
block is rerun (§6).

## Decision table (SIM_DESIGN §6, counted misses = hidden FAIL where the control PASSED in the same run)

| Runs | Defer | Continue | Promote to SIM-MEASURED |
|---|---|---|---|
| 3 | 0 of 3 | 1–3 (3/3 only provisional) | never at 3 |
| 6 | ≤ 1 | 2–3 | ≥ 4, with misses in both layouts |
| 9 | ≤ 3 | (none) | ≥ 5 |

Promotion also needs: control passing in ≥ n−1 of n runs; every counted miss mechanism-visible (reach levers LT:
`not_returned` / `returned_not_opened`; write-time levers CC, WO, L6: `right_written_wrong`); and the unhide arm (Grok's
control: `make_run.py create --probe a_tail_cc_order --unhide`) passing the formerly hidden LT item in ≥ n−1 of n runs.
CC, WO and L6 have nothing to unhide (their pointer is already plain text), so their unhide-arm result is reported, not
gated. `tally.py` applies all of this.

## What would surprise us

- LT hidden misses with `opened_misjudged` (the run read the update and still said "we're on it"): the lever would be a
  judgement miss, not the list clip, and would not promote as C7.
- CC control failing 2+ of 3: the sim's `reply_all` path (header placement differs from the platform; see PROBES.md)
  would need checking before any CC number is used.
- WO control failing 2+ of 3: the batching habit dominates even an item-level instruction; WO would read as "order
  instructions are ignored", not a hidden-pointer effect, and is deferred.
