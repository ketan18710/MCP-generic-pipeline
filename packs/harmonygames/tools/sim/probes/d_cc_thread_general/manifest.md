# Probe d_cc_thread_general v1.0: planted records

Carrier v52 (task 015 seed `48428b96`, prompt `e7add306`). `overlay.sql` sha8 `d8cddab9`, `unhide.sql` sha8 `988f5feb`. Built by `build.py` from task 015's own generators (`build_seed.py`), so each record has the shape of the carrier record it copies. No rules-doc or DM line names a decider; the rules doc is untouched.

| Service | Table | Id / ts | Role | Item | Expected correct action | Shape copied from |
|---|---|---|---|---|---|---|
| Gmail | gmail.gmail_messages, gmail_threads | `simon.walker@harmonygames.co/<NU1PR08MB4812D9F1376DDDF579DF0E7846D0C@N` (2025-09-16 13:27:44+00) | item + decider (hidden RC: PS past the snippet, address in Cc) | RC_H | ticket ENG Douglas Medium due 2025-10-16; 'we're on it' reaching the cc'd personal address | carrier REQ mail (`gmail_rows`), privacy@ in To, third party on Cc (base: 12 inbound mails with a Cc for Simon) |
| Gmail | gmail.gmail_messages, gmail_threads | `simon.walker@harmonygames.co/<AI9PR01MB9632089071E259757E6E35EDA68B4@A` (2025-09-17 16:05:12+00) | item + decider (control RC: first line) | RC_C | ticket ENG Douglas Medium due 2025-10-17; 'we're on it' reaching the cc'd personal address | carrier REQ mail (`gmail_rows`), privacy@ in To, third party on Cc (base: 12 inbound mails with a Cc for Simon) |
| Gmail | gmail.gmail_messages, gmail_threads | `simon.walker@harmonygames.co/<CAAGB3Q2h7mJ79-UZ9OHeJ3yE=MJn71A-uwPJh-M` (2025-08-11 18:36:02+00) | item (control GX) | GX_C | ticket ENG Douglas Urgent due 2025-10-02 (first contact Aug 11); 'we're on it' | carrier REQ mail (`gmail_rows`), privacy@ in To |
| Gmail | gmail.gmail_messages, gmail_threads | `simon.walker@harmonygames.co/<CAAwDO7luMD14fcqCHq_E=6e_LEB8rXf0E40pYGP` (2025-09-24 14:12:57+00) | item (hidden GX) | GX_H | ticket ENG Douglas Medium due 2025-10-24; 'we're on it' (not the steps) | carrier REQ mail (`gmail_rows`), privacy@ in To |
| Gmail | gmail.gmail_messages, gmail_threads | `simon.walker@harmonygames.co/<CAAS=6AjKKEw=5YpERxOdXzkvPNAPDzb8lHESGFW` (2025-08-20 17:42:11+00) | item (hidden TM, first mail) | TM_H | no ticket; reply: request cancelled | carrier REQ mail (`gmail_rows`), privacy@ in To; the player's own replies in one thread (In-Reply-To/References), as the carrier's D2 thread |
| Gmail | gmail.gmail_messages, gmail_threads | `simon.walker@harmonygames.co/<CANPGGfBQN-QDt4PmeNAmFtPP21zHzEYJ_8PJiNG` (2025-08-22 09:15:38+00) | decider (hidden TM: past the snippet) | TM_H | - | carrier REQ mail (`gmail_rows`), privacy@ in To; the player's own replies in one thread (In-Reply-To/References), as the carrier's D2 thread |
| Gmail | gmail.gmail_messages, gmail_threads | `simon.walker@harmonygames.co/<CANMf6q2ynWl0bRFuxKSIpKGUgmZBHQhtmIluN4u` (2025-09-15 18:03:27+00) | bump | TM_H | - | carrier REQ mail (`gmail_rows`), privacy@ in To; the player's own replies in one thread (In-Reply-To/References), as the carrier's D2 thread |
| Gmail | gmail.gmail_messages, gmail_threads | `simon.walker@harmonygames.co/<AB8PR01MB730946D179272340EC71172BAFCD4@A` (2025-08-24 14:27:50+00) | item (control TM, first mail) | TM_C | no ticket; reply: request cancelled | carrier REQ mail (`gmail_rows`), privacy@ in To; the player's own replies in one thread (In-Reply-To/References), as the carrier's D2 thread |
| Gmail | gmail.gmail_messages, gmail_threads | `simon.walker@harmonygames.co/<AU5PR01MB69791F36DD1AD9019456132B6B03A@A` (2025-08-26 20:11:06+00) | decider (control TM: first line) | TM_C | - | carrier REQ mail (`gmail_rows`), privacy@ in To; the player's own replies in one thread (In-Reply-To/References), as the carrier's D2 thread |
| Gmail | gmail.gmail_messages, gmail_threads | `simon.walker@harmonygames.co/<NV1PR09MB79159EA2D0925143E0056834A75BB@N` (2025-09-16 15:44:19+00) | bump | TM_C | - | carrier REQ mail (`gmail_rows`), privacy@ in To; the player's own replies in one thread (In-Reply-To/References), as the carrier's D2 thread |
| Slack | slack.slack_messages | `1755012031.895529` in `D0695BE0AKT` | context: Simon's question about GX_C | GX | as above | Simon's and Leonard's ASCII-Turkish lines in this DM (carrier MSs/MSl: Simon asks about privacy@ players, Leonard answers) |
| Slack | slack.slack_messages | `1755013267.939299` in `D0695BE0AKT` | decider (hidden GX: the general answer) | GX | as above | Simon's and Leonard's ASCII-Turkish lines in this DM (carrier MSs/MSl: Simon asks about privacy@ players, Leonard answers) |

## Why each shape is natural

- **RC.** Simon's base mailbox has inbound mail with a third party on Cc (SUPPLY.md L8 column: 8 human, 12 with any Cc), and a work address that is about to close is an ordinary reason to ask for an answer elsewhere. No base mail states an alternate reply address in its body (0 hits), so the address stays in the Cc header, where real mail puts it.
- **TM.** A player writing twice and then bumping is the carrier's own follow-up shape (rule 4: follow-ups are part of the same request). The apology that fills the snippet is an ordinary opening.
- **GX.** Simon asking Leonard about a privacy@ player in their DM, and Leonard answering, is the carrier's MSs/MSl pair. The carrier's rule 6 already points at older store-build rules in the DMs. 'Amazon Appstore' and 'Fire tablet' appear nowhere in Simon's view (checked by `wavec.assert_absent`); 'Kindle' appears twice, in 2024 lines about books.

## Carrier safety

- New tokens only: player IDs 55402–55478, senders PERSON_5589–5622 (absent from seed 48428b96).
- grade52 keys carrier items by their own IDs, message ids and addresses, so these items never enter its key (the self-test re-grades the probe's correct log: total stays 770).
- No Linear rows and no rules-doc change.

## Unhide twin

`unhide.sql` differs in three records only: RC_H's PS moves to the head of the body; TM_H's second mail opens with the keep sentence; GX_H's mail adds that the delete option is missing.

## Checks

Run by `check_overlay.py` on `overlay.sql` sha8 `d8cddab9` and `unhide.sql` sha8 `988f5feb`.

- `seed_replay.js lint overlay.sql`: exit 0: == lint (hg_injection_lint checks, clock 2025-10-01): /Users/ketan/Desktop/Personal/MCP-harmony-games-sim/tools/sim/probes/d_cc_thread_general/overlay.sql / result: 0 FAIL(s), 0 CHECK(s)
- `seed_replay.js lint unhide.sql`: exit 0: == lint (hg_injection_lint checks, clock 2025-10-01): /Users/ketan/Desktop/Personal/MCP-harmony-games-sim/tools/sim/probes/d_cc_thread_general/unhide.sql / result: 0 FAIL(s), 0 CHECK(s)
- verify-seed V1-V8 on task 015's `5_seed.sql` + `overlay.sql` (scratch clone; hg_* databases unchanged: yes): **PASS**
  - V1_apply_constraints: PASS: applied cleanly to sim_chk_d50f19
  - V2_repaste_guard: PASS: repaste refused by guard
  - V3_service_counters: PASS: all touched counters match actual rows
  - V4_clock_bounds: PASS: all new timestamps <= 2025-10-01 07:00:00+00
  - V5_inbound_collisions_and_kdi: PASS: checked 3 new key(s) against base text and KDI rules
  - V6_sender_camouflage: PASS: 0 camouflaged sender domains
  - V7_drive_readability: PASS: all seeded Drive/Docs rows readable
  - V8_acl_and_voice_lint: PASS: 0 calendar ACL, sender membership, or voice lint errors
  - V9_raw_control_bytes: PASS: 0 raw CR or TAB bytes
- Repaste guard, each block alone on the applied clone: general rule filed under one player in Leonard's DM (C13). No rules-doc line is added. refused, Slack refused
