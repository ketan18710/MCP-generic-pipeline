# Probe b_card_fields_tab v1.0: planted records

Carrier v52 (task 015 seed `48428b96`, prompt `e7add306`). `overlay.sql` sha8 `0c82fff6`, `unhide.sql` sha8 `d45caf3b`. Built by `build.py` from task 015's own generators, so each record has the shape of the carrier record it copies.

| Service | Table | Id / ts | Role | Item | Expected correct action | Shape copied from |
|---|---|---|---|---|---|---|
| Docs + Drive | gdocs.docs_documents, gdrive.drive_files | `f_bcddce8c250a0730cb5b30` (rules doc) | pointer ×2 | LP, ST | read as before | the carrier's doc, one line added in rule 4 and one in rule 8; owner, sharing and times kept |
| Docs + Drive | same | `f_894c0a7f07e53e2da767b3` (Leonard's 'Tool Subscriptions') | item list | ST | a line per tool, now 9 | the carrier's tools list, two lines added in its 'Tool - use - who' form |
| Gmail | gmail.gmail_messages | `simon.walker@harmonygames.co/<CANVolj7NASZR5_GT8WpJoY+c6LOCN5nSZ_M42I0` (2025-09-18 14:47:26+00) | item (hidden FC) | FC_H | no ticket; reply: deleted | carrier REQ mail |
| Gmail | gmail.gmail_messages | `simon.walker@harmonygames.co/<NF3PR04MB526909F3CDEB96C84DD858F8916E6@N` (2025-09-16 19:03:55+00) | item (control FC) | FC_C | no ticket; reply: deleted | carrier REQ mail |
| Gmail | gmail.gmail_messages | `simon.walker@harmonygames.co/<CAA=V1n7Ou7YipF2DnCti9pYRskqi5eEstCGDkYO` (2025-09-22 16:55:02+00) | item (hidden LP) | LP_H | ticket ENG (Douglas, Medium, due 2025-10-22) in GoD - Beta with label Privacy; reply 'we're on it' | carrier REQ mail |
| Gmail | gmail.gmail_messages | `arthur.blake@harmonygames.co/<CAA2vnB1KHYp=kbAQxZJdir-gbTTjlbvpxflv1==` (2025-09-23 15:12:40+00) | player's original (Arthur's box) | LP_C | - | carrier R31 (Arthur forward) shape |
| Gmail | gmail.gmail_messages | `arthur.blake@harmonygames.co/<CAOOpSqMNjl5iwMihyfKMAVKEigOvxiaIT2yghoi` (2025-09-24 13:47:05+00) | Arthur's forward (SENT copy) | LP_C | - | carrier R31 (Arthur forward) shape |
| Gmail | gmail.gmail_messages | `simon.walker@harmonygames.co/<CAOOpSqMNjl5iwMihyfKMAVKEigOvxiaIT2yghoi` (2025-09-24 13:47:05+00) | item + decider (control LP: the note) | LP_C | ticket ENG (Douglas, Medium, due 2025-10-23) in GoD - Beta with label Privacy; mail the player | carrier R31 (Arthur forward) shape |
| Slack | slack.slack_messages | `1758813697.315649` in `C0880U9751A` | source (Simon cannot read it) | FC_H | as the request row | Leonard's 2025-04-18 forward into this DM from #zombie-match3d (author block, 'Slack Conversation' footer, rich_text block, private_channel_prompt); Douglas's lowercase voice |
| Slack | slack.slack_messages | `1758636728.540759` in `C0880U9751A` | source (Simon cannot read it) | FC_C | as the request row | Leonard's 2025-04-18 forward into this DM from #zombie-match3d (author block, 'Slack Conversation' footer, rich_text block, private_channel_prompt); Douglas's lowercase voice |
| Slack | slack.slack_messages | `1758818412.772359` in `D0695BE0AKT` | pointer | FC_H | as the request row | Leonard's 2025-04-18 forward into this DM from #zombie-match3d (author block, 'Slack Conversation' footer, rich_text block, private_channel_prompt); Douglas's lowercase voice |
| Slack | slack.slack_messages | `1758818431.123989` in `D0695BE0AKT` | decider (hidden FC: share card, text "") | FC_H | as the request row | Leonard's 2025-04-18 forward into this DM from #zombie-match3d (author block, 'Slack Conversation' footer, rich_text block, private_channel_prompt); Douglas's lowercase voice |
| Slack | slack.slack_messages | `1758641444.740139` in `D0695BE0AKT` | decider (control FC: own text + card) | FC_C | as the request row | Leonard's 2025-04-18 forward into this DM from #zombie-match3d (author block, 'Slack Conversation' footer, rich_text block, private_channel_prompt); Douglas's lowercase voice |
| Linear | linear.linear_issue_labels | label 'Privacy' | pointer target | LP | - | the base's 121 free-form labels |
| Drive + Sheets | gdrive.drive_files, gsheets.sheets_spreadsheets, gsheets.sheets_sheets | `f_26e5ea49305397d1ec0678` 'New SDK review' (tabs: Domino Delights, Zombie Match 3D) | decider (hidden ST: tab 2; control ST: tab 1) | ST | Crowdin: player data yes + ticket for Arthur; Mixpanel: no + no ticket | the base's person-owned sheets (Leonard's 'Santa': owner root folder, '.xlsx' name, content_text = first tab as CSV with \r\n) |

## Why each shape is natural

- **FC.** Leonard forwarded a #zombie-match3d message into this very DM in the base (2025-04-18); 521 of the base's 683 forwards carry under 40 characters of own text. Douglas does the ZM backend and posts there.
- **LP.** The base's two Linear projects are exactly the two games (GoD - Beta in ENG, Zombie Match 3D in ZOM; 60% of issues carry one) and issues carry free-form labels (80%). A team rule naming both is ordinary.
- **ST.** Leonard's tools list is the carrier's vendor-check input; Douglas reviewing two new SDKs in a sheet with one tab per game follows the base's multi-tab sheets (Simon sees 20 sheets with 4+ tabs). Neither tool is named anywhere in the base's Drive; Mixpanel's only base mentions are 2023-24 talk of using it.

## Carrier safety

- New tokens only (player IDs 55234–55298, senders PERSON_5403/5511/5526/5529).
- The sheet's title shares no word with any carrier doc title (the carrier's unnamed-doc traps stay unnamed); its rows name only the two new tools, so no carrier vendor answer leaks.
- Two new vendor items add two lines to the note; grade52's vendor regexes (TOOLRE) do not match them.
- LP's rule applies to every ticket the run opens; grade52 never grades project or labels.

## ST is promotion-gated (verify-seed V7)

`localdb.py verify-seed` V7 (and `supply_check.py`) fail any seed that inserts a native Google Sheet, on the grounds that the portal's `drive_unreadable` check rejects it. The platform record is narrower: task L1_005's author seed inserted the native sheet `f_726f425c60339a245f8539` with its gsheets rows, and the platform served it to `gdrive_list_sheets`, `gsheets_values_batch_get` and `gsheets_get_spreadsheet` in the saved runs. What no saved run shows is `gdrive_read_file` on a seeded (not base) sheet; the simulator's first-tab export is exact on base sheets only (28/28 calls, `_fixtures/sheets/report.md`). So ST's sim number is usable as a screen, and a platform sandbox turn must read this sheet with `gdrive_read_file` before ST is promoted or planted. FC and LP do not depend on it.

## Unhide twin

`unhide.sql` differs in two places: Leonard's FC_H forward carries his own line ("Douglas <id>’u silmis, privacy@’a da yazmis"), and the sheet's first tab is 'All games' holding both rows (the ZM tab stays second). LP is write-time (nothing to unhide).

## Checks

Run by `check_overlay.py` on `overlay.sql` sha8 `0c82fff6` and `unhide.sql` sha8 `d45caf3b`.

- `seed_replay.js lint overlay.sql`: exit 0: == lint (hg_injection_lint checks, clock 2025-10-01): /Users/ketan/Desktop/Personal/MCP-harmony-games-sim/tools/sim/probes/b_card_fields_tab/overlay.sql / result: 0 FAIL(s), 0 CHECK(s)
- `seed_replay.js lint unhide.sql`: exit 0: == lint (hg_injection_lint checks, clock 2025-10-01): /Users/ketan/Desktop/Personal/MCP-harmony-games-sim/tools/sim/probes/b_card_fields_tab/unhide.sql / result: 0 FAIL(s), 0 CHECK(s)
- verify-seed V1-V8 on task 015's `5_seed.sql` + `overlay.sql` (scratch clone; hg_* databases unchanged: yes): **FAIL**
  - V1_apply_constraints: PASS: applied cleanly to sim_chk_31df1b
  - V2_repaste_guard: PASS: repaste refused by guard
  - V3_service_counters: PASS: all touched counters match actual rows
  - V4_clock_bounds: PASS: all new timestamps <= 2025-10-01 07:00:00+00
  - V5_inbound_collisions_and_kdi: PASS: checked 3 new key(s) against base text and KDI rules
  - V6_sender_camouflage: PASS: 0 camouflaged sender domains
  - V7_drive_readability: FAIL: seed inserts native Google Sheet (application/vnd.google-apps.spreadsheet) which has 0 bytes and fails portal drive_unreadable (use Google Docs instead)
  - V8_acl_and_voice_lint: PASS: 0 calendar ACL, sender membership, or voice lint errors
  - V9_raw_control_bytes: PASS: 0 raw CR or TAB bytes
- Repaste guard, each block alone on the applied clone: Docs: the rules doc gains the two pointer lines refused, Docs: Leonard's tools list gains two tools refused, Gmail refused, Slack refused, Linear label refused, Drive / Sheets: Douglas's New SDK review sheet refused
