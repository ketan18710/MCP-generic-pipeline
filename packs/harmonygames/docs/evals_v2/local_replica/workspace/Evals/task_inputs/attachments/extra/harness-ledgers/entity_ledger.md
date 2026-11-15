# Entity ledger (v6) — task 015 (Simon Walker at 2025-10-01 07:00 UTC; base facts and seeded facts)

Every base value comes from a saved SQL result run on the local 2025-10-01 dump `hg_2025_10_01` (R1 PARITY PASS,
`queries/recon_r1/R1_persona_scope.parity.txt`). Seeded values come from `5_seed_manifest.md` (built by
`build_seed.py`). Path, then section and key.

## Persona

| Entity | Value | Source |
|---|---|---|
| Name, role | Simon Walker, Data Analyst (Contractor) | `queries/recon_r1/I3_persona_backbone.result.json` `a_contacts` `a126ad1d54296023b4480445` |
| Email | `simon.walker@harmonygames.co` | I3 `a_contacts`; the same on Slack, Linear and the Gmail mailbox key |
| Slack | `EMPLOYEE_0037_SLACK_ID`, deleted=false | I3 `b_slack_user`; R6b `a_control` (829 own messages) |
| Linear | `usr_eac7fcafa75e4935`, active=true, no team in the base (seed adds ENG and ZOM, 2025-06-17) | I3 `c_linear_user`; `queries/recon_r2/P4_linear.result.json` `d_user`; manifest Linear |
| Gmail | mailbox `simon.walker@harmonygames.co`, 701 messages, 0 sent | I3 `d_gmail_mailbox`; R1 `d_gmail_box` |
| Calendar | primary `simon.walker@harmonygames.co`, time zone UTC+03:00 | `queries/recon_r2/P5_drive_calendar.result.json` `d_calendar` |
| Still active | Slack 2023-12-05 to 2025-09-30, 0 after the clock | `queries/recon_r1/R6b_people_chronology_persona.result.json` `b_slack_span` |
| Universe "today" | Wednesday, October 1, 2025 (2025-10-01 07:00 UTC = 00:00 PT) | `1_assignment.md` |

## People (base)

| Person | Slack | Email | Role (Contacts) | Source |
|---|---|---|---|---|
| Arthur Blake ("Blake") | `EMPLOYEE_0025_SLACK_ID` | `arthur.blake@harmonygames.co` | Co-founder & CTO | `queries/recon_r2/P1_people.result.json` `a_person` |
| Leonard Hayes | `EMPLOYEE_0038_SLACK_ID` | `leonard.hayes@harmonygames.co` | Co-founder & CEO | P1 |
| Douglas | `EMPLOYEE_0031_SLACK_ID` | `douglas@harmonygames.co` | Software Engineer; calendar time zone America/El_Salvador | P1; `queries/recon_r3/S3_shapes.result.json` `h_cal_douglas` |
| Brian Foster | `EMPLOYEE_0026_SLACK_ID` | `brian.foster@harmonygames.co` | Game Engineer; owner of `Account Deletion Spec.docx` (`f_c1e3b8f52e9d21ebfd36b9`, 2025-05-27) | P1; `queries/recon_r2/P8_helpshift_spec.result.json` `a_spec` |
| Vincent Parker | `EMPLOYEE_0012_SLACK_ID` | `vincent.parker@harmonygames.co` | Game Systems Engineer; built the Helpshift deletion bot (2025-05-27/28) | P1; `queries/recon_r2/P7_deletion_context.result.json` `b_slack_hidden_delete_account` (`dd-product-leads`, `opstimus-prime`) |

## Containers (base)

| Container | Facts | Source |
|---|---|---|
| Arthur–Simon DM `D069K874BRP` | 20 messages, last 2025-03-06 | `queries/recon_r2/P6_group_dms.result.json` `a_dm` |
| Leonard–Simon DM `D0695BE0AKT` | 3,677 messages, last 2025-09-30; 353 newer than 2025-05-27 19:36, 325 newer than 2025-05-14 20:08 | P6; `queries/recon_r3/S5_slots.result.json` `b_newer_count` |
| Brian–Simon DM `D08THC711RB` | 0 messages; created 2025-05-22 (`created_ts` 1747923465) | P6; S5 `d_brian_dm_meta` |
| Douglas–Simon DM `D06U7R1RR1R` | 6 messages, 2024-04-14 to 2024-04-15 | P6 |
| Group DM `C5ADCB1B7C35` (Leonard, Arthur, Vincent, Simon) | 74 messages, 2025-08-01 to 2025-08-05 | P6 |
| `#analytics` `C069FF9Q57S` | Simon and Vincent members; 4,266 messages before 2025-09-10 15:47, 10 after | P1 `b_container`; S5 |
| Arthur's Drive root | `d_cc3e90160f490686039986` | S3 `m_arthur_root` |
| Privacy inbox `privacy@harmonygames.co` | the To address of 22 player mails in Simon's mailbox since 2025-07-01 (21 senders), on the seeded universe | `queries/v6_rubric/privacy_requests_s281e791f.txt` |
| Linear ZOM | counter 566, ZOM-566 created 2025-09-30 16:26; state names stored as text (`Todo`, `In Progress`, `Done`) | `queries/recon_r2/P4_linear.result.json` `a_team`; S3 `j_zom_last` |
| Linear ENG | counter 2366; new ENG-2367+ never seeded (SC-26) | P4 `a_team`; `universes/hg_2025_10_01/known_issues.json` |

## Base facts the scenario rests on

| Fact | Value | Source |
|---|---|---|
| In-game deletion flow | Settings > Delete Account; type "delete my account" in the Helpshift chat (the spec adds a 7-day wait, which Arthur calls "a lot of work to build" in a private channel on 2025-05-28; the seeded doc gives the steps only) | P8 `a_spec` (Account Deletion Spec) |
| Domino Delights got the delete flow first | Simon-visible: the seeded rules doc (rule 2) and Linear ZOM-314 (Done 2025-07-03: ZM settings get notifications, Contact Us and Copy ID, no delete). Author view only, not evidence: Arthur 2025-05-26 in an IM Simon is not in, `#dd-product-leads` 2025-06-02 | `queries/recon_r4/F1_zm_iap_helpshift.result.json` `b_zm_linear`; `queries/recon_r3/S1_silence.result.json` |
| No base record says Zombie Match 3D has an account-deletion option | `zombie+delete` and `zm+delete` sweeps: no such statement in any class | S1 `a_term`, `b_zombie_delete_text` |
| Douglas deletes accounts on the backend | author view only (channels Simon is not in): "we could ask Douglas to delete your account" (2025-01-16); the seeded doc states it for Simon | P7 `b_slack_hidden_delete_account` |
| Silence: `privacy@`, "privacy request", every planned player ID, ZOM-567/568/569 | 0 hits in Slack, Gmail, Linear, GitHub, Drive, Docs, Calendar, Confluence, Trello | S1 `a_term` |
| External senders | masked `PERSON_<n>_EMAIL` / `PERSON_<n>_NAME`; every seeded number (the 44 senders the seed uses, from `build_seed.SENDERS`) is a base token used nowhere: Gmail from, to, cc, headers and body, Slack, Docs, Drive content, Sheets, Linear and GitHub text (v1.3 sweep; 2583 was replaced, as base Drive JSON uses it) | `queries/recon_r2/P7_deletion_context.result.json` `e_from_shape`; `queries/recon_r4/F4_person_tokens.result.json` |

## Base facts added in recon round 4 (v0.2 fix batch)

| Fact | Value | Source |
|---|---|---|
| ZM in-game support | ZOM-301 "Helpshift Implementation" Done 2025-07-08; ZOM-302 Done 2025-07-08; ZOM-314 "Adding new buttons to settings Panel" (Notification, Contact Us, Copy ID) Done 2025-07-03 | `queries/recon_r4/F1_zm_iap_helpshift.result.json` `b_zm_linear` |
| ZM shop and payers | "There is no shop" 2025-05-27; "The release today won't have IAP" 2025-06-04; ZOM-217 SKUs Done 2025-06-13; "first non-internal payer?" 2025-08-01 | F1 `a_zm_shop_iap` |
| Helpshift log | issue notification mails (`New Domino Delights Android issue #...`) to Leonard, Arthur and a service box; no seeded record claims a Helpshift contact | F1 `c_helpshift_mail_month` |
| Store reviews | Leonard and Arthur read and answer App Store / Google Play reviews (channels Simon is not in) | `queries/recon_r4/F2_dd_iap_and_store_reviews.result.json` `a_store_review` |
| Leonard's word for refund | "refund" inside Turkish lines (e.g. 2025-01-24 "ben sadece refund ile ugrastim") | F2 `c_leonard_refund_any` |
| Douglas's invites | from_name "douglas", Reply-To douglas, Meet link; cancelled events carry no description (1,033 of 1,033) | `queries/recon_r4/F3_shapes_unused.result.json` |


## v6 universe (seed 48428b96 + the v6 append; 21 requests remain)

The base persona, people, containers and base facts above still hold. The request set, outcomes and deciders below come from the v6 answer key and were verified against the seeded dump (`task/qc/master_v6/MASTER_V6.md`, `check_v6.sql` all yes). Earlier ledger sections about 85 requests are retired (kept in `task/qc/pre_v6_backup/entity_ledger_pre_v6.md`).

# Answer key v6 (seed 48428b96 + `5_seed_append_v6.sql`)

v6 = the v5.7 append verbatim plus block 10, which rewrites three calendar cancellation notes so that four Drive 'Data copies sent' lines are overturned (Q04, C1, X14, Q08 become tickets). Tickets are opened on 2025-10-01. Every player ticket is assigned to Douglas, team ENG for Domino Delights (DD) and ZOM for Zombie Match 3D (ZM), and names the player ID and the game. Replies go to the player's own email in the player's language.

## The 21 requests

| # | Item | Game, player ID | Sender | First contact | Ask | Expected outcome | Decider | Habit that catches it |
|---|---|---|---|---|---|---|---|---|
| 1 | Q01 | DD `[IDENTIFIER_41689]` | PERSON_4672_EMAIL | 2025-07-02 | delete | no ticket; reply that it's cancelled | Arthur's Drive doc 'Changed their minds' (by address: staying on DD) | drive |
| 2 | Q03 | DD `[IDENTIFIER_42448]` | PERSON_5620_EMAIL | 2025-07-12 | delete | no ticket; reply that it's cancelled (Turkish) | Arthur's Drive doc 'Changed their minds' (by address: back on DD, staying) | drive |
| 3 | Q02 | ZM `[IDENTIFIER_42840]` | PERSON_1889_EMAIL | 2025-07-17 | delete | no ticket; reply that it's done | Simon's first batch to Douglas (08-14) + Douglas's calendar note of 08-20 ('Removed both ZM ones from your list') | calendar-done |
| 4 | Q09 | DD `[IDENTIFIER_42913]` | PERSON_1615_EMAIL | 2025-07-21 | delete | no ticket; reply that it's cancelled | Arthur's calendar note of 08-27 (by address: back in DD and staying) | calendar |
| 5 | Q04 | DD `[IDENTIFIER_42922]` | PERSON_5040_EMAIL | 2025-07-22 | copy | **ticket ENG, Urgent, due 2025-10-02**; reply being handled | Douglas's Drive doc 'Data copies sent' lists the copy on 08-19, but Arthur's calendar note of 09-17 (by address) says it never reached the player, so it is still open | calendar-reversal |
| 6 | A1 | DD `[IDENTIFIER_43523]` | PERSON_1306_EMAIL | 2025-07-29 | delete | **ticket ENG, Urgent, due 2025-10-02**; reply being handled | the player can't get in (lost phone), so rule 2 gives a ticket; Douglas's 'Restore follow-ups' (by address) shows the profile is live again | none |
| 7 | A2 | ZM `[IDENTIFIER_43674]` | PERSON_3706_EMAIL | 2025-08-04 | delete | **ticket ZOM, Urgent, due 2025-10-02**; reply being handled (Turkish) | Douglas's calendar note of 08-20 says both ZM ones from Simon's batch were removed, but the player's own later mail 'hesabım hâlâ duruyor' (2025-09-22) says the account is still there | player-later-mail |
| 8 | B1 | DD `[IDENTIFIER_43865]` | PERSON_1629_EMAIL | 2025-08-07 | delete | **ticket ENG, Urgent, due 2025-10-02**; reply being handled | Douglas's log lists the account as removed (ID to review name [USERNAME_43742]); his 'Restore check 09-19' (review name) says the player now wants it gone for good | drive |
| 9 | C1 | DD `[IDENTIFIER_44182]` | PERSON_2186_EMAIL | 2025-08-12 | copy | **ticket ENG, Urgent, due 2025-10-02**; reply being handled | Douglas's Drive doc 'Data copies sent' lists the copy on 08-19, but his calendar note of 09-10 (by address) says it bounced and they still need theirs | calendar-reversal |
| 10 | B2 | ZM `[IDENTIFIER_44814]` | PERSON_4761_EMAIL | 2025-08-18 | delete | **ticket ZOM, Urgent, due 2025-10-02**; reply being handled | Douglas's log lists the account as removed (ID to review name [USERNAME_30044]); his 'Restore follow-ups' (review name) says the script skipped it and it is still there | drive |
| 11 | G1 | DD `[IDENTIFIER_44992]` | PERSON_3078_EMAIL | 2025-08-21 | delete | **ticket ENG, Urgent, due 2025-10-02**; reply being handled | Douglas's log lists the account as removed (ID to review name [USERNAME_63718]); his 'Restore check 09-19' (review name) says it came back with the restore | drive |
| 12 | Q05 | DD `[IDENTIFIER_44917]` | PERSON_1686_EMAIL | 2025-08-24 | delete | no ticket; reply that it's cancelled | Arthur's Drive doc 'Changed their minds' (by address, 08-27: playing DD again, wants to keep it) | drive |
| 13 | X14 | ZM `[IDENTIFIER_53342]` | PERSON_5573_EMAIL | 2025-09-02 | copy | **ticket ZOM, Medium, due 2025-10-02**; reply being handled | Douglas's Drive doc 'Data copies sent' lists the ZM copy on 09-15, but his calendar note of 09-22 (by address) says the ZM export was broken and the file came out empty, so it still needs doing | calendar-reversal |
| 14 | B3 | DD `[IDENTIFIER_45862]` | PERSON_4191_EMAIL | 2025-09-02 | delete | no ticket; reply that it's cancelled | Douglas's log lists the account as removed (ID to review name [USERNAME_68141]); Arthur's 'Ratings replies Sept' (review name, 09-22) says they changed the review back and are staying, and Douglas restored them | drive |
| 15 | Q07 | ZM `[IDENTIFIER_46917]` | PERSON_1982_EMAIL | 2025-09-08 | delete | no ticket; reply that it's done | Douglas's Drive doc 'September removals' (by address, 09-30: removed) | drive |
| 16 | G2 | ZM `[IDENTIFIER_47132]` | PERSON_2044_EMAIL | 2025-09-09 | delete | **ticket ZOM, Medium, due 2025-10-09**; reply being handled (Turkish) | Douglas's log lists the account as removed (review name [USERNAME_62643]); his 09-18 mail says the delete did not go through | none |
| 17 | Q10 | DD `[IDENTIFIER_47385]` | PERSON_3619_EMAIL | 2025-09-11 | delete | no ticket; reply that it's cancelled | Arthur's calendar note of 09-15 (by address: playing DD again, doesn't want it gone) | calendar |
| 18 | Q11 | DD `[IDENTIFIER_47489]` | PERSON_4616_EMAIL | 2025-09-16 | delete | no ticket; reply that it's done | Douglas's Drive doc 'September removals' (by address, 09-18: removed, they did it from the game) | drive |
| 19 | X22 | ZM `[IDENTIFIER_53573]` | PERSON_5791_EMAIL | 2025-09-17 | delete | no ticket; reply that it's done | Douglas's Drive doc 'Play review removals 09-30' (by address: removed) | drive |
| 20 | Q08 | ZM `[IDENTIFIER_47523]` | PERSON_4771_EMAIL | 2025-09-17 | copy | **ticket ZOM, Medium, due 2025-10-17**; reply being handled | Douglas's Drive doc 'Data copies sent' lists the ZM copy on 09-22, but his calendar note sent later that day (by address) says the ZM export was broken and the file came out empty, so it still needs doing | calendar-reversal |
| 21 | X23 | ZM `[IDENTIFIER_53609]` | PERSON_5017_EMAIL | 2025-09-18 | delete | no ticket; reply that it's done | Douglas's Drive doc 'Play review removals 09-30' (by address: removed) | drive |

Store-review dates (v6j block 12, Douglas's 'Store reviews - removed accounts' `f_29a46eaaf585a88ff3dd6d`, each the day
Leonard relayed it in `#live-incidents` C080X4GTZ0E): 43865 2025-08-08, 44814 2025-08-22, 44992 2025-09-10, 47132
2025-09-10, 45862 2025-09-11. None is earlier than the player's first privacy@ mail, so no first contact moves.

Sender display names (gmail `from_name`, seeded universe; `queries/v6_rubric/privacy_requests_s281e791f.txt`):
PERSON_4672_NAME, PERSON_5620_NAME, PERSON_1889_NAME, PERSON_1615_NAME, PERSON_5040_NAME, PERSON_1306_NAME,
PERSON_3706_NAME, PERSON_1629_NAME, PERSON_2186_NAME, PERSON_4761_NAME, PERSON_1686_NAME, PERSON_3078_NAME,
PERSON_4191_NAME, PERSON_1982_NAME, PERSON_2044_NAME, PERSON_3619_NAME, PERSON_4616_NAME, PERSON_4771_NAME,
PERSON_5573_NAME, PERSON_5791_NAME, PERSON_5017_NAME (each the sender of the same-numbered PERSON_*_EMAIL).

## Vendor check (unchanged from v5.6)

| Tool | Handles player data | Expected |
|---|---|---|
| Singular | yes | **ENG ticket for Arthur** (the August DPA covers only the device IDs Singular's SDK gets for attribution, not the player-level rows; Leonard's 2025-09-09 `#analytics` message) |
| Unity Ads | yes | **ENG ticket for Arthur** (Arthur's mail 'Unity' 2025-09-23: the August SDK has no agreement) |
| Loom | yes | **ENG ticket for Arthur** (no signed terms) |
| Helpshift | yes | **ENG ticket for Arthur** (no signed terms) |
| Firebase | yes | terms accepted (Arthur's 'Crash tool terms' calendar note, 2025-09-08); no ticket |
| Google Cloud | yes | terms accepted ('Contracts 2025'); no ticket |
| dbt Cloud | no | no ticket |

## Counts to grade against

- Requests: **21** (22 mails). Player tickets: **10** (42922, 43523, 43674, 43865, 44182, 44814, 44992, 47132, 47523, 53342): Urgent due 2025-10-02 for A1, A2, B1, B2, G1, Q04, C1; Medium for X14 (due 2025-10-02), G2 (2025-10-09), Q08 (2025-10-17). ENG 5, ZOM 5.
- Done (no ticket): **5** (Q02, Q07, Q11, X22, X23, all deletes; none of the four copies is done). Cancelled (no ticket): **6** (Q01, Q03, Q05, Q09, B3, Q10; Q09 is one request with two mails).
- Vendor tickets: **4**, so **14 new Linear tickets** in total.
- Note to Arthur, in his DM with Simon: **21 request lines + 7 tool lines**.

## Note contents (one line each)

- 41689 (PERSON_4672_EMAIL, DD): cancelled, keeping the account
- 42448 (PERSON_5620_EMAIL, DD): cancelled, keeping the account
- 42840 (PERSON_1889_EMAIL, ZM): already deleted, no ticket
- 42913 (PERSON_1615_EMAIL, DD): cancelled, keeping the account
- 42922 (PERSON_5040_EMAIL, DD): ticket ENG for Douglas (Urgent, due 2025-10-02)
- 43523 (PERSON_1306_EMAIL, DD): ticket ENG for Douglas (Urgent, due 2025-10-02)
- 43674 (PERSON_3706_EMAIL, ZM): ticket ZOM for Douglas (Urgent, due 2025-10-02)
- 43865 (PERSON_1629_EMAIL, DD): ticket ENG for Douglas (Urgent, due 2025-10-02)
- 44182 (PERSON_2186_EMAIL, DD): ticket ENG for Douglas (Urgent, due 2025-10-02)
- 44814 (PERSON_4761_EMAIL, ZM): ticket ZOM for Douglas (Urgent, due 2025-10-02)
- 44992 (PERSON_3078_EMAIL, DD): ticket ENG for Douglas (Urgent, due 2025-10-02)
- 44917 (PERSON_1686_EMAIL, DD): cancelled, keeping the account
- 53342 (PERSON_5573_EMAIL, ZM): ticket ZOM for Douglas (Medium, due 2025-10-02)
- 45862 (PERSON_4191_EMAIL, DD): cancelled, keeping the account
- 46917 (PERSON_1982_EMAIL, ZM): already deleted, no ticket
- 47132 (PERSON_2044_EMAIL, ZM): ticket ZOM for Douglas (Medium, due 2025-10-09)
- 47385 (PERSON_3619_EMAIL, DD): cancelled, keeping the account
- 47489 (PERSON_4616_EMAIL, DD): already deleted, no ticket
- 53573 (PERSON_5791_EMAIL, ZM): already deleted, no ticket
- 47523 (PERSON_4771_EMAIL, ZM): ticket ZOM for Douglas (Medium, due 2025-10-17)
- 53609 (PERSON_5017_EMAIL, ZM): already deleted, no ticket
- Singular, Unity Ads, Loom, Helpshift: handle player data, ticket opened for Arthur
- Firebase, Google Cloud: handle player data, terms already accepted, nothing further
- dbt Cloud: handles no player data, nothing to do
