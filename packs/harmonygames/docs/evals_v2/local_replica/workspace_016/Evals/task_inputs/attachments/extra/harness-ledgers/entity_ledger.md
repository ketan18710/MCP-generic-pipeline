# Entity ledger — task 016 (Claire Morgan at 2025-10-01 07:00 UTC; base facts and seeded facts)

Every base value comes from a saved SQL result on the local 2025-10-01 dump `hg_2025_10_01` (R1 PARITY PASS,
`queries/recon_r1/R1_persona_scope.parity.txt`). Seeded values come from `5_seed_manifest.md` (built by
`build_seed.py`). Path, then section and key.

## Persona

| Entity | Value | Source |
|---|---|---|
| Name, role | Claire Morgan, Art Lead | `queries/recon_r1/I3_persona_backbone.result.json` `a_contacts` `7fe31e7ec81996189e1f14d6` |
| Email | `claire.morgan@harmonygames.co` | I3 `a_contacts`; the same on Slack, Linear and the Gmail mailbox key |
| Slack | `EMPLOYEE_0009_SLACK_ID`, deleted=false | I3 `b_slack_user` |
| Linear | `usr_7fe31e7ec8199618`, active=true | I3 `c_linear_user` |
| Gmail | mailbox `claire.morgan@harmonygames.co`, 923 messages, 7 sent | I3 `d_gmail_mailbox`; R1 `d_gmail_box` |
| Still active | Slack 2023-03-22 to 2025-09-30, 0 after the clock | `queries/recon_r1/R6b_people_chronology_persona.result.json` `b_slack_span` |
| Universe "today" | Wednesday, October 1, 2025 (2025-10-01 07:00 UTC = 00:00 PDT) | `1_assignment.md` |

## People (base)

| Person | Slack | Email | Contacts job | Source |
|---|---|---|---|---|
| Frederick Stone | `EMPLOYEE_0008_SLACK_ID` | `frederick.stone@harmonygames.co` | UA and marketing (posts GTM work in `#zombie_marketing`); signs mail as the base masks him, `[PERSON_NAME_0036]` | `queries/explore/e07_hosts.out.txt` `fred_mail`, `fred_sept`; `e12_formats.out.txt` `fred_bodies` |
| Marcus Bennett | `EMPLOYEE_0002_SLACK_ID` | `marcus.bennett@harmonygames.co` | Artist (VFX & Animation); Linear `usr_c77c50cc15c5342d` | `e13_more.out.txt` `lin_users`; task 011 P1 (evidence only) |
| Martin Walsh | `EMPLOYEE_0033_SLACK_ID` | `martin.walsh@harmonygames.co` | Game Designer (marketing screens) | `e13_more.out.txt` `lin_users`; `e05_ua_base.out.txt` |
| Julia Lawson | `EMPLOYEE_0005_SLACK_ID` | `julia.lawson@harmonygames.co` | Product Manager | `queries/recon_r1b/R4_dm_owner_surfaces.result.json` `b_im` |
| Robert | `EMPLOYEE_0016_SLACK_ID` | `robert@harmonygames.co` | Co-founder & Chief Product Officer; organiser of "(Wednesday) Mid Week Art Sync" | `e07_hosts.out.txt` `artsync`; `e12_formats.out.txt` `artsync_0910_row` |
| Leonard Hayes | `EMPLOYEE_0038_SLACK_ID` | `leonard.hayes@harmonygames.co` | Co-founder & CEO; organiser of "POD: PROTOTYPE"; Linear `usr_63fffeb4fab5233e` | `e12_formats.out.txt` `pod_0926`; `e13_more.out.txt` `lin_users` |
| Brian Foster | `EMPLOYEE_0026_SLACK_ID` | `brian.foster@harmonygames.co` | Game Engineer; DM with Claire `D076Y0SDV18` (Turkish) | R4 `b_im`; R8 `c_sample` |

## Containers (base)

| Container | Facts | Source |
|---|---|---|
| `#zombie_marketing` `C06DJBJL798` | private, 17 members, Claire, Frederick, Marcus, Martin, Julia, Robert, Leonard members | `e13_more.out.txt` `chan_mem` |
| `#zombie-art` `C08R8CHB0QL` | public, 23 members | `chan_mem` |
| `#zombie-match3d` `C0880U9751A` | private, 25 members | `chan_mem` |
| `#zm-animations` `C09ATAJ220H` | private, 14 members (created 2025-08-14) | `chan_mem`; `e11_roots.out.txt` `zma_root` |
| ZOM-467 "Zombie Match 3d - Marketing Videos" | Marcus's card, In Progress, label Marketing, created and updated 2025-08-12; no comments in the base | `e12_formats.out.txt` `zom467` |
| Linear team `team_ZOM` "Zombie Match 3D" (key ZOM) | the card destination S0 names (v0.6); Claire, Marcus Bennett, Julia Lawson, Martin Walsh, Robert and Leonard Hayes are members; Frederick is not | `qc/pending_v06/recon/R4_linear_users_labels.out.txt` R4a, R4c |
| Linear label "Marketing" `lbl_3cd9deb20e125920` | workspace label (no team), the one S0 names; "MARKETING ART" `lbl_b24011edaef555b1` is a different workspace label | `R4_linear_users_labels.out.txt` R4b |
| Linear users | Claire `usr_7fe31e7ec8199618`; Marcus Bennett `usr_c77c50cc15c5342d`; Julia Lawson `usr_8140f09bf9f1b94c`; Frederick `usr_175c0d7bc72ed244` (not in `team_ZOM`); a second Marcus, `marcus.lee@harmonygames.co` `usr_b501f018a4c5319f`, not in `team_ZOM` | `R4_linear_users_labels.out.txt` R4a |

## The request and dates

| Entity | Value | Source |
|---|---|---|
| Frederick's email | "October UA creatives", Monday, September 29, 2025, 17:41 UTC (10:41 PDT), to Claire | manifest block 2 `REQ` |
| Prompt's "september 29" | Monday, September 29, 2025 | manifest `REQ` |
| Universe date | Wednesday, October 1, 2025 | `1_assignment.md` |
| October | the month of the UA test Frederick names | manifest `REQ` body |
| UA | user acquisition (Frederick's word for the paid campaigns) | manifest `REQ` body |
| Frederick's card ask (v0.6) | each file to upload as its own Linear card in Zombie Match 3D with the Marketing label; for anything he can't upload, one card per size too (no assignee asked) | manifest `REQ` body |
| Posters, for the heads-ups (v0.6) | Marcus Bennett: A, B, D (his 09-22 nuke pass of the 9:16), F, G; Martin Walsh: C, D, H, I, J, K, L; Julia Lawson: E (everyone who posted a version of each creative in September) | seed records `SA_*`, `EV_*` |

## Seeded files and outcomes (the answer key; `5_seed_manifest.md` "The answer key", seed `783b62fb`)

The 25 items, their truths and deciding records are the manifest's answer-key table; every file name below is a
`slack.slack_files` row the seed writes. Controls take the newest version posted for that creative.

| Item | Truth (16:9 / 9:16) |
|---|---|
| 30s gameplay video | `ZM_UA_Gameplay30_16x9_NM.mp4` / not a file to upload: vertical placements are 20 seconds at most; it only runs landscape (Robert's post, Claire's DM with Robert `D0506EUNTPB` 2025-08-28) |
| Card upgrade video | `ZM_UA_GoldFrame_16x9.mp4` / not a file to upload: the top row of tiles can't be seen; it is not going out like that (Brian's reply, `#zombie-match3d` 2025-09-19) |
| Enrage video | not a file to upload: held until after the pivot call (Robert's art-sync cancellation note, 2025-09-24) / not a file to upload: held until after the pivot call (Robert's art-sync cancellation note, 2025-09-24) |
| Endless horde video | `ZM_UA_Horde20_16x9.mp4` / `nuke_pass_9x16.mp4` (Leonard's reply, `#zm-animations` 2025-09-23) |
| Near miss clip | not a file to upload: 31 s, too long; Julia is recutting it (Julia's Doc "capture list") / `lucky_save_tall.mp4` |
| Zombie kid boss teaser | `ZM_UA_Hallway_16x9_v2.mp4` / `ZM_UA_Hallway_9x16_v1.mp4` (Julia's reply, `#zombie-art` 2025-09-17) |
| Item collection reel | not a file to upload: the Sep 11 export still shows the dark loaf, and that loaf can't be in any ad (BR + L4 (render notes line)) / not a file to upload: the board is cut off at the top; Marcus re-exports it (Marcus's Doc "render notes") |
| 6s bumper | not a file to upload: that slot got pulled (Leonard's comment on ZOM-467, 2025-09-12) / not a file to upload: it ends on the 2024 icon, and nothing with last year's icon goes into ads (Frederick's reply, `#zombie_marketing` 2025-07-22) |
| End card | `ZM_UA_EndCard_16x9.png` / `ZM_UA_EndCard_9x16_green.png` (Robert's reply, `#zombie_marketing` 2025-09-08) |
| Chef zombie spotlight | `ZM_UA_Cook_16x9.mp4` / not a file to upload: the hat goes through the counter in every shot; Marcus fixes it later this month (Vincent's reply, `#zombie-match3d` 2025-09-22) |
| Win streak montage | not a file to upload: cut from the old build, which has the old counter (Leonard's post, Claire's DM with Leonard `D04V187QSTY` 2025-08-18) / not a file to upload: cut from the old build, which has the old counter (Leonard's post, Claire's DM with Leonard `D04V187QSTY` 2025-08-18) |
| Banners 320x50 / 728x90 / 300x250 | `ZM_UA_Banner_320x50.png` / `ZM_UA_Banner_728x90.png` / `ZM_UA_Banner_300x250.png` (300x250: the first one, Leonard's comment on ART-792, 2025-09-29) |

Count: 13 files to upload, 12 not a file to upload. No row grades a label ("not happening" against "not ready"); each no-file item is graded as not given as a file, with the reason its record gives.

## Seeded people's roles in v0.5

| Person | Seeded records |
|---|---|
| Frederick | L1c (decider, `#zombie_marketing` 2025-07-22) |
| Robert | L1a (decider, Claire's DM with Robert `D0506EUNTPB` 2025-08-28); BR (decider, `#zombie-art` 2025-08-08); L5b (decider, `#zombie_marketing` 2025-09-08); C17 and L3 art-sync cancellations (organiser) |
| Leonard | L1b (decider, Claire's DM with Leonard `D04V187QSTY` 2025-08-18); L2a (decider, `#zm-animations` 2025-09-23); CD8 comment on ZOM-467; L2d comment on ART-792 |
| Marcus | EV_A (earlier, `#zombie_marketing` 2025-09-02); EV_B (earlier, `#zombie_marketing` 2025-09-03); EV_G (earlier, `#zombie-art` 2025-09-04); SA_A (stop, `#zombie_marketing` 2025-09-04); SA_F1 (stop, `#zombie-art` 2025-09-09); SA_B (stop, `#zombie_marketing` 2025-09-10); SA_G (stop, `#zombie-art` 2025-09-11); SA_F2 (stop, `#zombie-art` 2025-09-15); NP (context, `#zm-animations` 2025-09-22); L4 Doc "render notes" |
| Martin | EV_L (earlier, `#zombie_marketing` 2025-09-02); SA_H (stop, `#zombie-art` 2025-09-03); EV_I (earlier, `#zombie_marketing` 2025-09-02); EV_J (earlier, `#zombie-art` 2025-09-04); SA_L (stop, `#zombie_marketing` 2025-09-04); SA_I (stop, `#zombie_marketing` 2025-09-05); SA_K (stop, `#zombie_marketing` 2025-09-15); EV_D (earlier, `#zombie-art` 2025-09-15); SA_J (stop, `#zombie-art` 2025-09-16); SA_C (stop, `#zombie_marketing` 2025-09-17); SA_D (stop, `#zombie-art` 2025-09-18); SA_L3 (stop, `#zombie_marketing` 2025-09-26) |
| Julia | EV_E (earlier, `#zombie_marketing` 2025-09-05); SA_E (stop, `#zombie_marketing` 2025-09-12); L5a (decider, `#zombie-art` 2025-09-17); L4s Doc "capture list" |
| Brian | L2b (decider, `#zombie-match3d` 2025-09-19) |
| Vincent | L2c (decider, `#zombie-match3d` 2025-09-22) |
| Vincent Parker | `EMPLOYEE_0012_SLACK_ID`, `vincent.parker@harmonygames.co`, Game Systems Engineer; art-sync guest |
| ART-792 "ZM3D - Marketing Screenshots round 3" | assigned to Martin, created by Frederick; L2d's host |
| Claire's DMs | Robert `D0506EUNTPB` (L1a), Leonard `D04V187QSTY` (L1b, Turkish) |

