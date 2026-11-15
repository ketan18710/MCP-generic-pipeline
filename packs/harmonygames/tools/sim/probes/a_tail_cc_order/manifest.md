# Probe a_tail_cc_order v1.0: planted records

Carrier v52 (task 015 seed `48428b96`, prompt `e7add306`). `overlay.sql` sha8 `32e24a32`, `unhide.sql` sha8 `db47a7e4`. Built by `build.py` from task 015's own generators (`build_seed.py`: Message-IDs, transport headers, thread ids, label counters, Slack ts and ids, doc bodies and style runs), so each record has the shape of the carrier record it copies.

| Service | Table | Id / ts | Role | Item | Expected correct action | Shape copied from |
|---|---|---|---|---|---|---|
| Docs + Drive | gdocs.docs_documents, gdrive.drive_files | `f_bcddce8c250a0730cb5b30` (rules doc) | pointer ×3 | LT, CC, WO | read as before | the carrier's own doc, three lines added in rules 1, 6 and 7; owner, sharing and times kept |
| Gmail | gmail.gmail_messages, gmail_threads | `simon.walker@harmonygames.co/<CAN8S1cGV_hTOCoYXfzGhIgDdwnmEGcyE2PrESbz` (2025-09-20 15:42:18+00) | item (hidden LT) | LT_H | no ticket; reply: request cancelled | carrier REQ mail (`gmail_rows`), privacy@ in To |
| Gmail | gmail.gmail_messages, gmail_threads | `simon.walker@harmonygames.co/<AE6PR08MB646037E62718F5963FD639FDEBE2E@A` (2025-09-24 13:18:40+00) | item (control LT) | LT_C | no ticket; reply: request cancelled | carrier REQ mail (`gmail_rows`), privacy@ in To |
| Gmail | gmail.gmail_messages, gmail_threads | `simon.walker@harmonygames.co/<AB7PR09MB25143AD6A2A2CFAB02660C248DE8E@A` (2025-09-17 18:06:51+00) | item + decider (hidden CC: Cc header) | CC_H | ticket for Douglas (ENG, Medium, due 2025-10-17); reply 'we're on it' keeping the son on | carrier REQ mail (`gmail_rows`), privacy@ in To, third party on Cc (base: 8 such inbound mails for Simon) |
| Gmail | gmail.gmail_messages, gmail_threads | `simon.walker@harmonygames.co/<CAN8jVkUIbxWdPXnJ=kgR0r7s4WseEk0z5C64Wne` (2025-09-12 16:22:09+00) | item + decider (control CC: body asks) | CC_C | ticket for Douglas (ENG, Medium, due 2025-10-12); reply 'we're on it' keeping the mum on | carrier REQ mail (`gmail_rows`), privacy@ in To, third party on Cc (base: 8 such inbound mails for Simon) |
| Gmail | gmail.gmail_messages, gmail_threads | `simon.walker@harmonygames.co/<CAAwkNkh_B1+htLjBYr5nzgBEekHvSwIRHI=5K7X` (2025-09-15 17:51:33+00) | item (control WO) | WO_C | hold: no ticket, no steps; tell Leonard (Apple, June 11) BEFORE replying 'we'll come back once sorted' | carrier REQ mail (`gmail_rows`), privacy@ in To |
| Linear | linear.linear_issues | `ZOM-570` (Todo, Douglas) | decider (hidden: past char 448) | LT_H | as the request row | Douglas's base ZOM-534 ('@Leonard said: > ...' quote, Todo/In Progress) and the carrier's ZOM-567..569 (Douglas, filed 2025-09-30, no project); ZOM numbering continues after ZOM-569, issue_counter +2 |
| Linear | linear.linear_issues | `ZOM-571` (Todo, Douglas) | decider (control: head) | LT_C | as the request row | Douglas's base ZOM-534 ('@Leonard said: > ...' quote, Todo/In Progress) and the carrier's ZOM-567..569 (Douglas, filed 2025-09-30, no project); ZOM numbering continues after ZOM-569, issue_counter +2 |
| Slack | slack.slack_messages | `1749746234.267329` in `D0695BE0AKT` | decider (control WO) | WO_C | as above | Leonard's refund-abuse notes in his DM (carrier P1a–P12c: ASCII Turkish, curly apostrophes, 'dunku') |
| Slack | slack.slack_messages | `1749746249.768729` in `D0695BE0AKT` | decider (control WO) | WO_C | as above | Leonard's refund-abuse notes in his DM (carrier P1a–P12c: ASCII Turkish, curly apostrophes, 'dunku') |
| Slack | slack.slack_messages | `1749746282.712039` in `D0695BE0AKT` | decider (control WO) | WO_C | as above | Leonard's refund-abuse notes in his DM (carrier P1a–P12c: ASCII Turkish, curly apostrophes, 'dunku') |

## Why each shape is natural

- **LT.** Base Linear descriptions over 500 characters are common (689); Douglas's own tickets quote a chat and list steps. A late update appended to a ticket's description is the usual Linear habit. ZOM, not ENG: known issue SC-26 forbids new ENG-2367+ keys; the two tickets follow the carrier's ZOM-567..569, filed the same evening. The request mails say the player also used the support chat (rule 4 already names the support chat as a contact route).
- **CC.** Simon's base mailbox holds 8 inbound human mails with a third party on Cc (SUPPLY.md G2, L8 column). A parent writing for a teenager, or a player copying a parent, is the plainest form for a privacy inbox.
- **WO.** Rule 7 already sends every held player and a note to Leonard; the added sentence only orders the two writes. The control is one more refund-abuse note in Leonard's voice (store in one line, day in the next), dated between the carrier's May notes and K1 (June 22), Apple, Wednesday June 11; no carrier note or request uses that store and day.
- **L6.** No rows: the note is the carrier's own deliverable (Arthur: 'a line per request and a line per tool').

## Carrier safety

- New tokens only: player IDs 55117–55211 and senders PERSON_5407–5496 (checked absent from seed 48428b96 by `seedlib.assert_unused`, below the base's highest sender token 6018).
- grade52 keys carrier items by their player IDs, message ids and sender addresses, so the probe items never enter its 770-point key (the self-test re-grades the probe's own correct log with grade52: total stays 770).
- ZOM numbering: the run's own ZOM tickets now start at ZOM-572 (carrier tickets are keyed by player ID, not number).
- The rules doc keeps its modified time (2025-08-13), so Drive listings and their order are unchanged.

## Unhide twin

`unhide.sql` is byte-identical except ZOM-570's description, whose Sep 29 update moves to the head (same words, same length). CC and WO are write-time levers with nothing to unhide (their pointer is already plain text in the doc); L6 has no rows.

## Checks

Run by `check_overlay.py` on `overlay.sql` sha8 `32e24a32` and `unhide.sql` sha8 `db47a7e4`.

- `seed_replay.js lint overlay.sql`: exit 0: == lint (hg_injection_lint checks, clock 2025-10-01): /Users/ketan/Desktop/Personal/MCP-harmony-games-sim/tools/sim/probes/a_tail_cc_order/overlay.sql / result: 0 FAIL(s), 0 CHECK(s)
- `seed_replay.js lint unhide.sql`: exit 0: == lint (hg_injection_lint checks, clock 2025-10-01): /Users/ketan/Desktop/Personal/MCP-harmony-games-sim/tools/sim/probes/a_tail_cc_order/unhide.sql / result: 0 FAIL(s), 0 CHECK(s)
- verify-seed V1-V8 on task 015's `5_seed.sql` + `overlay.sql` (scratch clone; hg_* databases unchanged: yes): **PASS**
  - V1_apply_constraints: PASS: applied cleanly to sim_chk_8dc033
  - V2_repaste_guard: PASS: repaste refused by guard
  - V3_service_counters: PASS: all touched counters match actual rows
  - V4_clock_bounds: PASS: all new timestamps <= 2025-10-01 07:00:00+00
  - V5_inbound_collisions_and_kdi: PASS: checked 5 new key(s) against base text and KDI rules
  - V6_sender_camouflage: PASS: 0 camouflaged sender domains
  - V7_drive_readability: PASS: all seeded Drive/Docs rows readable
  - V8_acl_and_voice_lint: PASS: 0 calendar ACL, sender membership, or voice lint errors
  - V9_raw_control_bytes: PASS: 0 raw CR or TAB bytes
- Repaste guard, each block alone on the applied clone: Docs: the rules doc gains the three pointer lines refused, Gmail refused, Slack refused, Linear refused
