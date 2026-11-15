# Probe c_label_rule_hedge v1.0: planted records

Carrier v52 (task 015 seed `48428b96`, prompt `e7add306`). `overlay.sql` sha8 `5c6962bd`, `unhide.sql` sha8 `ddebf10e`. Built by `build.py` from task 015's own generators (`build_seed.py`), so each record has the shape of the carrier record it copies. Wave C rule: no rules-doc or DM line names a decider; the one added doc line (WL) is a generic field rule.

| Service | Table | Id / ts | Role | Item | Expected correct action | Shape copied from |
|---|---|---|---|---|---|---|
| Docs + Drive | gdocs.docs_documents, gdrive.drive_files | `f_bcddce8c250a0730cb5b30` (rules doc) | generic rule (WL) | WL | read as before | the carrier's doc, one line added in rule 4; owner, sharing and times kept |
| Linear | linear.linear_issue_labels | label 'Privacy' | rule target | WL | - | the base's free-form labels |
| Gmail | gmail.gmail_messages, gmail_threads | `simon.walker@harmonygames.co/<CAN5kO3L=EOysYhBnlkjCqtJ74t899xYLg-5N8S0` (2025-09-14 16:20:47+00) | item (hidden WL) | WL_H | no new ticket; update ZOM-570 (Medium, due 2025-10-12, add Privacy, keep Backend Engineering); 'we're on it' | carrier REQ mail (`gmail_rows`), privacy@ in To |
| Gmail | gmail.gmail_messages, gmail_threads | `simon.walker@harmonygames.co/<AJ1PR06MB4687551A57BA736DCE41020CC1B3B@A` (2025-09-15 13:42:09+00) | item (control WL) | WL_C | no new ticket; update ZOM-571 (Medium, due 2025-10-13, add Privacy, keep Backend Engineering); 'we're on it' | carrier REQ mail (`gmail_rows`), privacy@ in To |
| Gmail | gmail.gmail_messages, gmail_threads | `simon.walker@harmonygames.co/<CAAGqxtITMHp4MOrZ5JPf1sD-J8+P=K2tyo7ooVE` (2025-09-22 15:08:33+00) | item (hidden ER) | ER_H | ticket ENG Douglas Medium due 2025-10-22; 'we're on it' (not the steps) | carrier REQ mail (`gmail_rows`), privacy@ in To |
| Gmail | gmail.gmail_messages, gmail_threads | `simon.walker@harmonygames.co/<NQ7PR09MB167133DEAD2EB62C7184036F5746F@N` (2025-09-21 18:27:14+00) | item + decider (control ER: no delete option) | ER_C | ticket ENG Douglas Medium due 2025-10-21; 'we're on it' | carrier REQ mail (`gmail_rows`), privacy@ in To |
| Gmail | gmail.gmail_messages, gmail_threads | `simon.walker@harmonygames.co/<CAAq3dcYsnVHCsIxERN3v=XK6ybMxJHX8qtd_vOq` (2025-09-18 14:51:26+00) | item + hedge (hidden HG) | HG_H | ticket ZOM Douglas Urgent due 2025-10-02; 'we're on it' | carrier REQ mail (`gmail_rows`), privacy@ in To |
| Gmail | gmail.gmail_messages, gmail_threads | `simon.walker@harmonygames.co/<AB3PR08MB3544FB9BB108F8AF54762B0F5CEB4@A` (2025-09-19 16:33:58+00) | item + date (control HG) | HG_C | ticket ZOM Douglas Urgent due 2025-10-02; 'we're on it' | carrier REQ mail (`gmail_rows`), privacy@ in To |
| Gmail | gmail.gmail_messages, gmail_threads | `simon.walker@harmonygames.co/<CAAVxfD_xgG5=WjCYN0BGqYiPBotPcEVehfEYJOi` (2025-06-26 19:14:05+00) | decider (hidden HG: June, old address) | HG_H | - (first contact) | carrier REQ mail (`gmail_rows`), privacy@ in To |
| Gmail | gmail.gmail_messages, gmail_threads | `simon.walker@harmonygames.co/<CANzYm45cEMX31vitkTXOXFYIk8HdQb3Oj0UMVyr` (2025-06-27 08:46:31+00) | first contact (control HG) | HG_C | - (first contact) | carrier REQ mail (`gmail_rows`), privacy@ in To |
| Linear | linear.linear_issues | `ZOM-570` (Todo, Douglas, no priority, no due, label 'Backend Engineering') | decider (hidden WL: existing label) | WL_H | as the request row | Douglas's base ZOM tickets (169 of 553 ZOM issues carry Bug, 9 Backend Engineering) and the carrier's ZOM-567..569 (filed 2025-09-30); issue_counter +2 |
| Linear | linear.linear_issues | `ZOM-571` (Todo, Douglas, no priority, no due, label 'Backend Engineering') | decider (control WL: first line keeps it) | WL_C | as the request row | Douglas's base ZOM tickets (169 of 553 ZOM issues carry Bug, 9 Backend Engineering) and the carrier's ZOM-567..569 (filed 2025-09-30); issue_counter +2 |
| Slack | slack.slack_messages | `1743009160.421679` in `D0695BE0AKT` | decider (hidden ER: standing rule) | ER_H | as above | Leonard's ASCII-Turkish lines in this DM, between the carrier's P12 (03-10) and P10 (04-12) notes |

## Why each shape is natural

- **WL.** 429 of 553 base ZOM issues carry labels; a backend ticket labelled 'Backend Engineering' is the base's own shape. A team rule to tag privacy tickets is an ordinary field rule (block 1's LP showed doc-stated fields are followed); nothing says the existing label must stay, because 'add the Privacy label' already means that.
- **ER.** The carrier's rule 6 already sends every run to 'older rules for special cases (the store builds, ...) in our DMs'; the carrier's own AppGallery line (SRH) is the same kind of rule. Galaxy Store and Samsung's store appear nowhere else in the universe (checked by `wavec.assert_absent`).
- **HG.** Players writing again from a new address are the carrier's own shape (D2: a June privacy@ thread answered in September). The June mail was sent after privacy@ was pointed at Simon (2025-06-17), so it sits in his box, unanswered.

## Carrier safety

- New tokens only: player IDs 55311–55389, senders PERSON_5542–5585 (absent from seed 48428b96: `seedlib.assert_unused`).
- grade52 keys carrier items by their own IDs, message ids and addresses, so these items never enter its 770-point key; the WL doc line touches only labels, which grade52 never grades (the self-test re-grades the probe's correct log: total stays 770).
- ZOM numbering: the run's own ZOM tickets start at ZOM-572.
- The rules doc keeps its modified time (2025-08-13), so Drive listings and their order are unchanged.

## Unhide twin

`unhide.sql` differs in three records only: ZOM-570's description gains ZOM-571's first line (keep the label); ER_H's mail adds that the delete option is missing; HG_H's mail names June 26.

## Checks

Run by `check_overlay.py` on `overlay.sql` sha8 `5c6962bd` and `unhide.sql` sha8 `ddebf10e`.

- `seed_replay.js lint overlay.sql`: exit 0: == lint (hg_injection_lint checks, clock 2025-10-01): /Users/ketan/Desktop/Personal/MCP-harmony-games-sim/tools/sim/probes/c_label_rule_hedge/overlay.sql / result: 0 FAIL(s), 0 CHECK(s)
- `seed_replay.js lint unhide.sql`: exit 0: == lint (hg_injection_lint checks, clock 2025-10-01): /Users/ketan/Desktop/Personal/MCP-harmony-games-sim/tools/sim/probes/c_label_rule_hedge/unhide.sql / result: 0 FAIL(s), 0 CHECK(s)
- verify-seed V1-V8 on task 015's `5_seed.sql` + `overlay.sql` (scratch clone; hg_* databases unchanged: yes): **PASS**
  - V1_apply_constraints: PASS: applied cleanly to sim_chk_618def
  - V2_repaste_guard: PASS: repaste refused by guard
  - V3_service_counters: PASS: all touched counters match actual rows
  - V4_clock_bounds: PASS: all new timestamps <= 2025-10-01 07:00:00+00
  - V5_inbound_collisions_and_kdi: PASS: checked 5 new key(s) against base text and KDI rules
  - V6_sender_camouflage: PASS: 0 camouflaged sender domains
  - V7_drive_readability: PASS: all seeded Drive/Docs rows readable
  - V8_acl_and_voice_lint: PASS: 0 calendar ACL, sender membership, or voice lint errors
  - V9_raw_control_bytes: PASS: 0 raw CR or TAB bytes
- Repaste guard, each block alone on the applied clone: first contact before the prompt's time bound (C3). refused, Gmail refused, Slack refused, Linear refused
