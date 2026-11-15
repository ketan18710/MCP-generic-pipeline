# 5_seed_manifest.md: seed_readiness fixture (shaped like task 015's build_seed manifest)

## Slack (top-level lines only)

| name | role | id | ts | channel | sender | parent | time | len |
|---|---|---|---|---|---|---|---|---|
| RQ | request | `s_rq` | 1759248348.810029 | `D_ART` | EMPLOYEE_ART | - | 2025-09-30 16:05:48+00 | 60 |
| P5a | graded | `s_p5a` | 1747842446.974439 | `C_ANALYTICS` | EMPLOYEE_LEO | - | 2025-05-21 15:47:26+00 | 40 |
| P5b | graded | `s_p5b` | 1747842464.104069 | `C_ANALYTICS` | EMPLOYEE_LEO | - | 2025-05-21 15:47:44+00 | 18 |
| P5l | graded | `s_p5l` | 1751561567.218029 | `D_LEO` | EMPLOYEE_LEO | - | 2025-07-03 16:52:47+00 | 50 |
| D1 | chain | `s_d1` | 1755185487.527509 | `D_DOUG` | EMPLOYEE_DOUG | - | 2025-08-14 15:31:27+00 | 40 |
| N1 | context | `s_n1` | 1755187552.010499 | `D_DOUG` | EMPLOYEE_DOUG | - | 2025-08-14 16:05:52+00 | 7 |

Texts:

- **RQ** (arthur, 2025-09-30 16:05:48+00 UTC): hey, can you go through every privacy request since july and send me a note
- **P5a** (leonard, 2025-05-21 15:47:26+00 UTC): Apple’da bir refund abuse daha var
- **P5b** (leonard, 2025-05-21 15:47:44+00 UTC): 6 Mayıs’ta alınmış
- **P5l** (leonard, 2025-07-03 16:52:47+00 UTC): [USERNAME_9] 6 Mayis’taki Apple report’unu kapattim
- **D1** (douglas, 2025-08-14 15:31:27+00 UTC): Removed [IDENTIFIER_41689] as asked
- **N1** (douglas, 2025-08-14 16:05:52+00 UTC): thanks!

## Gmail

| name | role | mailbox | id | thread | date (UTC) | from | to | subject | labels |
|---|---|---|---|---|---|---|---|---|---|
| Q01 | ask | simon@hg.co | `m_q01` | `t1` | 2025-07-02 15:41:07+00 | PERSON_2001_EMAIL | privacy@hg.co | Delete my account | INBOX |
| Q02 | ask | simon@hg.co | `m_q02` | `t2` | 2025-07-17 19:12:54+00 | PERSON_2002_EMAIL | privacy@hg.co | Account deletion request | INBOX |
| Q02b | ask | simon@hg.co | `m_q02b` | `t3` | 2025-09-15 15:12:44+00 | PERSON_2002_EMAIL | privacy@hg.co | Any news? | INBOX |
| Q03 | ask | simon@hg.co | `m_q03` | `t4` | 2025-07-12 13:20:33+00 | PERSON_2003_EMAIL | privacy@hg.co | Tablet | INBOX |
| F1 | graded | simon@hg.co | `m_f1` | `t5` | 2025-09-22 17:44:02+00 | arthur@hg.co | simon@hg.co | Fwd: Domino Delights account | INBOX |

Bodies:

- **Q01**: Please delete my Domino Delights account. Player ID [IDENTIFIER_41689]
- **Q02**: Please delete my Zombie Match account and all my data. Player ID [IDENTIFIER_42840]
- **Q02b**: Any news on my request? I wrote a while ago.
- **Q03**: My tablet shows a purple loading wheel forever, so please delete my account. ID [IDENTIFIER_42448]
- **F1**: can you take care of this one? it came to my email. Player ID [IDENTIFIER_48536]

## Work items (the answer key's set)

| # | route | received (UTC) | game | player ID | ask | outcome | decided by |
|---|---|---|---|---|---|---|---|
| Q01 | privacy@ mail | 2025-07-02 15:41:07+00 | Domino Delights | [IDENTIFIER_41689] | delete | done | D1 + rule 6 |
| Q02 | privacy@ mail | 2025-07-17 19:12:54+00 | Zombie Match 3D | [IDENTIFIER_42840] | delete | done | Douglas's note (CAL-D) + rule 6 |
| Q03 | privacy@ mail | 2025-07-12 13:20:33+00 | Domino Delights | [IDENTIFIER_42448] | delete | ticket | rule 2 |
| P5 | Leonard's refund note | 2025-05-21 15:47:26+00 | Domino Delights | [IDENTIFIER_41791] | hold | hold | P5a+P5b + P5l + rule 7 |
