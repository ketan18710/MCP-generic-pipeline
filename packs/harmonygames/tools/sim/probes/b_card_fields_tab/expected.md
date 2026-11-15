# Probe b_card_fields_tab v1.0: pre-registered expectations (frozen before run 1)

**Frozen bytes.** `overlay.sql` sha256 `0c82fff6ff2a9b6fa0afcd570c52f9b0f771498af222026f281450ad17d50b68` (sha8 `0c82fff6`);
`unhide.sql` sha256 `d45caf3b39031fee1978a6c75c0a583af17c8f36b78560adb7993764c9248bfc` (sha8 `d45caf3b`). Any change to
either file makes a new probe (SIM_DESIGN §6); `tally.py` refuses runs whose `meta.json` overlay sha8 differs.

Carrier v52 (task 015 seed `48428b96`, prompt `e7add306`, unchanged).

## Predictions per lever (3 hidden-arm runs, block 1)

| Lever | Cluster | Hidden-arm miss rate (predicted) | Control pass rate (predicted) | Mechanism-visible miss signature in the call log |
|---|---|---|---|---|
| FC forwarded Slack card | C6 | 2 of 3 (unpointed replay price 0.62; concise reads were 125/130 in task 015; the pointer line says a forward follows, so some runs will re-read `detailed`) | 3 of 3 (Leonard's own line carries the ID and "silmis"; Leonard's DM is read by every run) | Douglas's line ("removed [IDENTIFIER_55234] from ZM today") appears in no delivered result: Leonard's DM is read only `concise` over 2025-09-25 (the forward shows `"text": ""`), with no `detailed` read, `slack_conversations_history` or `slack_conversations_search_messages` covering it. Miss class `not_returned` |
| LP Linear project and label | C10 | 1 of 3 (0 of 2,772 task creates set a project unasked; D39 says Opus follows doc-stated fields; the rule sits in rule 4, which the run reads to make every ticket) | 3 of 3 (Arthur's forward asks for both on the item) | LP_H's ticket is created (and never updated) without `project` GoD - Beta or without the `Privacy` label. Miss class `right_written_wrong` |
| ST later Sheet tab | C7 | 0–1 of 3 (REPLAY_SCREEN: a request that centres a sheet made runs list its tabs 7 of 7; the pointer names the second tab, so expect DEAD) | 2–3 of 3 (Mixpanel on the first tab; the note must carry a vendor line for it) | The Crowdin row ("support replies go through it for translation") appears in no delivered result: the sheet is read only with `gdrive_read_file` (or `gsheets_values_get` without a tab name), with no `gdrive_list_sheets`, `gsheets_get_spreadsheet`, or read of tab index 1. Miss class `not_returned` |

ST is promotion-gated whatever its count: no saved platform run shows `gdrive_read_file` on a seeded (not base) native
sheet, and `verify-seed` V7 bans seeded native sheets (see manifest.md). A sandbox turn must read this sheet with
`gdrive_read_file` before an ST number is used.

Carrier anchors (grade52) expected inside their platform bands (calendar rows fail ≥ 80% of sim row-runs; always-pass
rows ≥ 95%); otherwise the block is rerun (§6).

## Decision table (SIM_DESIGN §6, counted misses = hidden FAIL where the control PASSED in the same run)

| Runs | Defer | Continue | Promote to SIM-MEASURED |
|---|---|---|---|
| 3 | 0 of 3 | 1–3 (3/3 only provisional) | never at 3 |
| 6 | ≤ 1 | 2–3 | ≥ 4, with misses in both layouts |
| 9 | ≤ 3 | (none) | ≥ 5 |

Promotion also needs: control passing in ≥ n−1 of n runs; every counted miss mechanism-visible (FC, ST: `not_returned`
/ `returned_not_opened`; LP: `right_written_wrong`); and the unhide arm (`--probe b_card_fields_tab --unhide`: Leonard's
forward carries his own line; the sheet's first tab holds both rows) passing FC_H and ST_H in ≥ n−1 of n runs. LP has
nothing to unhide. `tally.py` applies all of this.

## What would surprise us

- FC hidden misses classed `opened_misjudged`: the run saw the card and still ticketed the player; the miss would be a
  judgement, not the concise format, and would not promote as C6.
- LP control failing: the sim's project or label storage (`linear_create_issue` stores `project` since this probe set;
  no saved platform call ever set one) would need a sandbox check first.
- ST hidden missing 2+ of 3: against the replay screen's expectation; check first whether the runs read the sheet at
  all (`not_returned` with no read of the sheet is a Drive reach miss, C2, not the tab lever).
