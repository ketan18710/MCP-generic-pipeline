# HarmonyGames world report — persona "Robert" (Co-Founder & Creative Director)

Assignment context you gave me: Business function **Executive**, Competency **Marketing & GTM**, Task skill **Retrieval**, Normal tier. This is a reporting document, not a task prompt — no scenario has been chosen.

---

## 1. Setup

- **Fixed evaluation clock:** `2026-02-14 00:00`, no timezone stated. Source: `Evals/ENVIRONMENT.md` ("Clock and outputs" section) and repeated in every `source_manifest.json`.
- **Archive:** `hg4-2026-08-31.zip` (11,220,264,647 bytes). The filename is the *selected source*, not a verified internal version date — `source_manifest.json` for every service says this explicitly. Internal universe metadata says `universe_id: hg4-2026-07-02`, created 2026-07-30. Source: `HarmonyGames_Other_Services/source_manifest.json`, `HarmonyGames_GitHub/source_manifest.json`.
- **Persona identity:** exact roster record —
  - `persona_key: robert`, **name: "Robert"** (no last name anywhere in the export), **email: robert@harmonygames.co**, **role: "Co-Founder & Creative Director"**, **department: Executive**.
  - Source: `Evals/references/persona/roster.json` (17-record roster). Cross-checked independently in `HarmonyGames_Other_Services/Services_Data/slack/users.json` (id `EMPLOYEE_0016_SLACK_ID`, name "Robert"), `HarmonyGames_Gmail/Services_Data/gmail/users.json` (mailbox `robert@harmonygames.co`), `HarmonyGames_Other_Services/Services_Data/gcal/data.json` (calendar `robert@harmonygames.co`, summary "Robert — primary"), and `HarmonyGames_Other_Services/Services_Data/gdrive/data.json` (`drive_users`, display_name "Robert"). Every source agrees — first name only, no surname, consistent spelling.
- **Scoped vs. unscoped services** — source: `Evals/references/persona/acl.md`:
  - **Persona-scoped (filtered to Robert):** Gmail, Slack, GCal, GDrive, GDocs, GSheets, GSlides.
  - **Unscoped (identical for every persona):** Contacts, GitHub, Trello, Linear.
  - **Not covered by the ACL matrix at all — visibility unresolved, not "scoped" and not "unscoped":** Confluence, Snowflake. Source: `Evals/references/persona/README.md` and `Evals/ENVIRONMENT.md` ("Confluence and Snowflake are not covered by the existing access matrix; do not invent scoped or unscoped access for them").
- One thing worth flagging up front: the per-scenario metadata files under `HarmonyGames_Other_Services/metadata/*.resolved.yaml` carry a `roles.robert.role_description` blurb. I checked it in six different scenario files and it is **word-for-word identical every time** — it's a generic bio, not a scenario-specific account of what Robert did. I did not treat it as evidence; everything below that's attributed to Robert is checked against an actual record (Slack message, Drive file, calendar event, roster row).

---

## 2. What the persona can see

| Service | What they can see | How much | Direct? |
|---|---|---|---|
| **Gmail** | Own mailbox only: Inbox/Sent/labels/threads/attachments | 19,192 messages / 16,249 threads. Range 2023-03-15 → 2026-02-13 | Yes — it's his mailbox |
| **Slack** | Every channel/DM/group-DM he's a member of | 119 named channels + 39 1:1 DMs + 66 group DMs = 224 conversations, ~384,000 messages combined (full list below) | Yes — membership-filtered |
| **GCal** | His own calendar (owner + invitee) | 1 calendar ("Robert — primary", `robert@harmonygames.co`, UTC). 9,253 of the universe's 11,233 events include him; organizer on 5,367. Range 2023-03-17 → 2026-02-12 | Yes |
| **GDrive** | Files he owns + files shared with him | 223 owned + 464 shared-with-him = **687 files** | Yes |
| **GDocs** | Google Docs inside that same Drive-visible set | 200 of the 687 (67 owned / 133 shared) | Yes — inherits Drive ACL |
| **GSheets** | Spreadsheets inside that same Drive-visible set | 90 of the 687 (26 owned / 64 shared) | Yes — inherits Drive ACL |
| **GSlides** | Presentations inside that same Drive-visible set | 83 of the 687 (3 owned / 80 shared) | Yes — inherits Drive ACL |
| **Contacts** | Unscoped — same 174-contact list for everyone | 174 contacts, 68 with a real-looking email, 106 with a `PERSON_####_EMAIL` placeholder | N/A (shared); oddity below |
| **GitHub** | Unscoped — same org for everyone | 16 repos under `harmonygames-Games` | N/A (shared) |
| **Trello** | Unscoped — same 5 boards for everyone | Boards: **Welcome Board** (closed), **Harmony Games**, **DD Product Roadmap**, **UA/BD**, **ZM ROADMAP** | N/A (shared) |
| **Linear** | Unscoped — same workspace for everyone | 5 teams (ART, DES, ENG, EPI, ZOM) and only **2 projects**: "GoD - Beta" (team ENG) and "Zombie Match 3D" (team ZOM) | N/A (shared) |
| **Confluence** | Not in the ACL matrix — visibility genuinely unresolved for this persona, don't assume either way | 4 spaces (ENG / PROD / COMPANY / OPS), 31 pages | Unknown |
| **Snowflake** | Not in the ACL matrix — visibility genuinely unresolved for this persona | 3 databases (ANALYTICS, FINANCE, LIVE_OPS), 6 schemas, 39 tables | Unknown |

**Slack channels Robert is a member of** (source: `HarmonyGames_Other_Services/Services_Data/slack/channels.json`, filtered on member id `EMPLOYEE_0016_SLACK_ID`; message counts/date ranges computed from `messages/<channel_id>/*.json`):

| Channel | Messages | Date range | Type |
|---|---:|---|---|
| 4emoji1movie | 362 | 2023-05-12 → 2023-10-26 | private, archived |
| [SOURCE_ORG_0001]-gpt | 3,321 | 2024-03-01 → 2026-02-13 | public, active |
| [SOURCE_ORG_0001]-playablex | 207 | 2025-03-06 → 2026-02-11 | private, active |
| [SOURCE_ORG_0001]-solsten | 63 | 2023-07-12 → 2025-07-15 | private, active |
| [SOURCE_ORG_0001]-udo | 35 | 2025-10-30 → 2026-02-11 | private, active |
| aa_boardmeeting_room | 124 | 2023-04-04 → 2023-08-31 | private, archived |
| ad_monetization | 514 | 2024-09-04 → 2025-04-09 | private, archived |
| adjoe-[SOURCE_ORG_0001] | 360 | 2024-10-31 → 2025-10-01 | private, active |
| admin_foundersonly | 11,086 | 2023-03-17 → 2026-02-11 | private, active |
| advisors_external | 72 | 2023-09-24 → 2024-08-16 | private, active |
| ai-art | 1,005 | 2023-05-12 → 2025-04-09 | public, archived |
| ai-tests | 419 | 2023-05-09 → 2023-11-17 | public, archived |
| analytics | 4,301 | 2023-12-05 → 2026-01-28 | private, active |
| applovin_[SOURCE_ORG_0001] | 698 | 2023-12-18 → 2025-12-18 | public, active |
| art_outsourcing | 235 | 2025-02-27 → 2025-05-28 | private, archived |
| artstyle_themes | 32 | 2024-12-02 → 2024-12-04 | public, active |
| benchmark-data | 320 | 2025-10-14 → 2026-02-11 | private, active |
| bridge-pitch | 596 | 2025-07-20 → 2025-10-18 | private, active |
| builds | 41,107 | 2023-04-20 → 2026-02-12 | public, active |
| chromatic-maps | 194 | 2024-08-07 → 2024-11-06 | public, archived |
| combofighter-vfx | 33 | 2026-01-21 → 2026-02-11 | private, active |
| company-building | 29 | 2023-03-27 → 2023-08-03 | private, archived |
| company-internal | 4,605 | 2023-07-31 → 2026-02-11 | private, active |
| company-playtest | 405 | 2024-09-12 → 2025-04-10 | private, archived |
| company-website | 749 | 2023-08-31 → 2023-11-01 | private, archived |
| company_retreat | 203 | 2023-09-14 → 2024-01-11 | private, archived |
| cs-dominodelights | 78 | 2024-11-15 → 2025-01-18 | public, archived |
| daily_login | 203 | 2024-11-26 → 2025-01-18 | public, archived |
| data | 426 | 2023-06-01 → 2024-04-15 | public, archived |
| dd-road-to-sub-250mb | 272 | 2025-11-01 → 2025-11-28 | public, active |
| domino-chest-feature | 212 | 2024-08-20 → 2024-11-26 | public, archived |
| end-game-event | 27 | 2024-11-27 → 2025-07-15 | private, archived |
| engineering | 102 | 2025-11-07 → 2025-12-05 | public, active |
| engineering-bots | 20,306 | 2023-03-29 → 2026-02-11 | private, active |
| event-icon-system | 146 | 2025-01-14 → 2025-04-18 | private, archived |
| executives | 28,266 | 2024-07-11 → 2026-02-13 | private, active |
| ext-[SOURCE_ORG_0001]-openloot | 20 | 2025-04-25 → 2025-07-15 | private, active |
| FC:F08BBU4GQR1:Bypass Item Implementation options | 2 | 2025-02-03 → 2025-03-28 | public, active |
| FC:F08HU4Z0GBX:Priorities for 4_13_25 (Deprecated please accept Linear invite) | 29 | 2025-03-15 → 2025-04-09 | public, active |
| FC:F09716QNHFT:Endless Horde Issues and Improvements | 231 | 2025-07-25 → 2025-07-31 | public, active |
| FC:F09BZ9R1NFM:Bug Checklist | 135 | 2025-09-04 → 2025-10-09 | public, active |
| FC:F0A1ALXGXMF:Bucket List: 2_6_2026 | 5 | 2025-12-18 → 2026-01-28 | public, active |
| first-try-event | 322 | 2025-01-10 → 2025-03-16 | private, archived |
| founders | 40,552 | 2023-03-20 → 2025-10-06 | private, active |
| game-design | 22,751 | 2023-07-16 → 2025-10-06 | private, archived |
| game-optimization | 695 | 2024-09-02 → 2025-04-18 | public, archived |
| general-not-used-actively | 421 | 2023-03-02 → 2025-05-19 | public, active |
| god-animation | 705 | 2023-10-03 → 2025-01-18 | private, archived |
| god-bugs | 16,889 | 2023-10-07 → 2026-02-11 | private, active |
| god-gameart | 3,803 | 2023-03-22 → 2026-02-11 | private, active |
| god-minigames | 26 | 2024-10-02 → 2025-01-18 | private, archived |
| god-monetizationoffers | 493 | 2024-08-28 → 2025-04-09 | private, archived |
| god-saga-map | 1,314 | 2023-08-04 → 2025-01-18 | private, archived |
| god-sfx | 785 | 2024-08-28 → 2025-04-18 | private, archived |
| god-ui-ux | 5,009 | 2023-04-21 → 2025-10-06 | private, archived |
| god-vfx | 2,763 | 2023-09-26 → 2025-04-18 | private, archived |
| google-apple-sign-in | 394 | 2024-12-09 → 2025-07-15 | public, archived |
| griffin_recruiting | 15 | 2023-07-05 → 2025-06-05 | private, active |
| hg-mommot | 104 | 2024-03-09 → 2024-08-07 | private, archived |
| hg-motmot | 17 | 2024-06-07 → 2025-07-15 | private, archived |
| industry | 1,064 | 2023-03-04 → 2023-08-11 | private, archived |
| industry-news | 1,528 | 2023-08-11 → 2025-07-15 | public, archived |
| interview_plamen_kovachev | 56 | 2023-08-23 → 2023-08-27 | private, archived |
| investors | 6,581 | 2023-03-18 → 2024-10-17 | private, active |
| issuefeed | 1,951 | 2024-11-27 → 2026-02-11 | public, active |
| leaderboards | 588 | 2024-08-02 → 2025-04-09 | private, archived |
| leapblock | 422 | 2023-10-03 → 2026-02-12 | private, active |
| letsmakeipadsgreatagain | 50 | 2024-10-18 → 2024-11-13 | public, archived |
| live-incidents | 1,223 | 2024-11-15 → 2025-12-30 | public, active |
| lucky_drop | 1,278 | 2024-06-13 → 2025-01-18 | private, archived |
| mail | 32 | 2023-09-23 → 2024-08-08 | private, archived |
| marketing_partnerships | 505 | 2023-10-16 → 2024-08-07 | private, archived |
| mattel_proposal | 145 | 2025-10-31 → 2026-02-11 | private, active |
| mockup | 145 | 2023-04-04 → 2023-04-30 | private, archived |
| myhorse | 128 | 2023-05-27 → 2023-11-01 | private, archived |
| nathans-booty | 307 | 2024-10-23 → 2025-03-19 | private, archived |
| node-[SOURCE_ORG_0001]-external | 846 | 2024-09-18 → 2025-04-09 | private, archived |
| offsite-2024 | 66 | 2024-06-03 → 2025-01-18 | private, archived |
| pitch-deck | 1,859 | 2023-03-02 → 2023-07-17 | private, archived |
| playstupidgames | 243 | 2024-08-09 → 2025-04-18 | public, archived |
| product | 4,365 | 2023-03-02 → 2024-05-11 | private, archived |
| profile_page | 161 | 2024-08-21 → 2025-01-18 | private, archived |
| prototype | 12,172 | 2025-11-24 → 2026-02-12 | private, active |
| prototype_striketeam | 358 | 2024-10-11 → 2025-04-09 | private, archived |
| publishing-ext-[SOURCE_ORG_0001]-nbp7547 | 273 | 2025-11-14 → 2026-02-13 | private, active |
| puzzle-editor | 118 | 2024-08-20 → 2025-04-09 | private, archived |
| qa | 515 | 2024-04-15 → 2025-01-18 | private, archived |
| quests | 294 | 2024-06-07 → 2025-04-09 | public, archived |
| random | 4,059 | 2023-03-02 → 2026-01-30 | public, active |
| recruiting | 232 | 2023-03-02 → 2023-03-25 | public, archived |
| recruiting_senior_unity_engineer | 125 | 2024-07-03 → 2024-08-07 | private, archived |
| retreat_planning | 59 | 2023-10-29 → 2023-12-08 | private, archived |
| season-pass | 336 | 2025-01-31 → 2025-04-04 | private, archived |
| server-requests-behavior | 147 | 2024-10-24 → 2025-07-15 | public, archived |
| submission-blockers | 113 | 2024-12-22 → 2025-01-18 | public, archived |
| teambuilding-executives | 126 | 2024-09-04 → 2025-04-18 | private, archived |
| teambuilding-foundersonly-archived | 5,613 | 2023-03-25 → 2024-09-04 | private, archived |
| teams-feature | 230 | 2025-02-27 → 2025-07-15 | private, archived |
| technical_performance | 19 | 2024-08-27 → 2024-09-04 | public, archived |
| telegram-dd | 145 | 2025-10-10 → 2025-10-24 | public, active |
| tile_dozer_prototype | 2,158 | 2024-05-03 → 2025-05-14 | private, archived |
| to_be_archived_private_dm | 106 | 2023-08-09 → 2023-10-03 | private, archived |
| trainlevels | 387 | 2024-08-05 → 2025-01-18 | private, archived |
| vendors | 68 | 2023-04-12 → 2025-01-18 | private, archived |
| video_editing_oleg | 345 | 2024-03-04 → 2024-08-07 | private, archived |
| win-streak-booster | 119 | 2025-01-22 → 2025-03-16 | private, archived |
| winandcollect | 206 | 2024-07-19 → 2025-01-18 | private, archived |
| winddown | 206 | 2026-02-09 → 2026-02-12 | private, active |
| zm-animations | 405 | 2025-08-14 → 2026-02-11 | private, active |
| zm-collect-win | 107 | 2025-09-15 → 2025-10-07 | public, archived |
| zombie-art | 3,489 | 2025-05-06 → 2025-12-24 | public, active |
| zombie-bugs | 4,688 | 2025-05-06 → 2026-02-11 | private, active |
| zombie-design | 3,969 | 2025-06-12 → 2026-01-21 | private, active |
| zombie-match-lite | 154 | 2025-10-21 → 2025-10-27 | private, active |
| zombie-match3d | 16,773 | 2025-01-09 → 2026-02-11 | private, active |
| zombie-ops | 1,092 | 2025-05-06 → 2026-02-11 | private, active |
| zombie-sfx | 97 | 2025-08-13 → 2025-10-08 | public, active |
| zombie-social | 97 | 2025-07-29 → 2025-09-23 | public, archived |
| zombie_marketing | 2,217 | 2024-01-11 → 2025-11-04 | private, active |

Beyond the 119 named channels: **39 one-to-one DMs** (71,499 messages total) and **66 group DMs** (8,727 messages total). The heaviest DMs are with **Leonard Hayes** (27,517 msgs, 2023-03-15→2026-02-12), **Julia Lawson** (10,717 msgs), **Oliver Brooks** (10,503 msgs), **Vincent Parker** (3,034), **Marcus Bennett** (3,070), **Brian Foster** (2,700). The group DMs mostly carry first-name-only aliases (`james`, `volkan`, `kubiak`, `ecetin`, `newboysha`…) that read like an outsourced puzzle-layout/contractor team, not core staff.

One data quirk worth flagging: every 1:1 DM channel record lists **4 "members"**, not 2 — two extra IDs beyond Robert and the other human (one is a Slack integration bot ID, the other unexplained). Doesn't change what's readable, just a shape to expect if you script against `channels.json`.

**GDrive/GDocs/GSheets/GSlides — the interesting non-owned share sources**: most items "shared with Robert" show a normal person's email as owner (`leonard.hayes@harmonygames.co`, `arthur.blake@harmonygames.co`, `frederick.stone@harmonygames.co`, `julia.lawson@harmonygames.co`, `marcus.bennett@harmonygames.co`, `thomas@harmonygames.co`, `samuel.turner@harmonygames.co`, `calvin.price@harmonygames.co`), but a large chunk show the owner as an opaque `Resource: 7240535625619857401` or `Resource: -6481757892984311338` string instead of an email — these read like shared-drive IDs, not people. That's ~180 of the 464 shared files (mostly the board decks, P&L spreadsheets, legal/HR docs, and standup HTML exports).

---

## 3. What is going on in this persona's world

Not ranked — pick whichever fits. All eight touch marketing/GTM to some degree since that's the stated competency, but I kept a couple that are pure founder/creative-director territory in case that's more useful.

1. **Naming "Domino Delights"** — shortlist voting settles on "Domino Delights" as the flagship domino game's public name (Oct 2023); the team files a USPTO trademark and pays the application fee; almost a year later the name rolls onto the app-store listing. Happens in `#general-not-used-actively` (announcement) and `#admin_foundersonly` (trademark filing, invoice) — both channels Robert is in — plus the trademark PDF itself lives in Slack file attachments. Spread across 2 Slack channels over ~13 months (Oct 2023 → ~2024).

2. **The "female 35+" TAM thesis** — the company converges on a female-35+ casual-player audience for the domino game, backed by third-party Solsten psychographic data (an MNDA gets signed, a Solsten call gets scheduled, a GCal onboarding event happens 2023-07-12) and a rival domino title's download/CPI profile. The thesis shows up as copy edits in the pitch deck, a recurring talking point across `#pitch-deck`, `#product`, `#founders`, `#game-design`, `#ai-art`, `#company-internal`, `#industry`, and `#god-ui-ux`, and drives an actual Robert-initiated data pull in `#executives` in Oct 2024 (Facebook ad funnel broken down by gender). Spread across at least 8 Slack channels + 1 GCal event + Gmail/Drive vendor paperwork, from mid-2023 into late 2024.

3. **Zombie Match 3D: naming → trademark → App Store assets → alpha launch.** The team picks the name "Zombie Match 3D" in a 39-reply `#executives` thread (Mar 2025, explicitly leaning into Plants-vs-Zombies goodwill), builds App Store listing assets, and launches alpha April 11, 2025 in the US and parts of Europe. Lives in Slack (`#executives`, `#zombie-match3d`, `#zombie-art`), Linear (team ZOM, project "Zombie Match 3D"), and Trello (board "ZM ROADMAP"). Spread across 3 services and at least 4 distinct records.

4. **AppLovin soft launch for Domino Delights (AU/NZ/CA)** — paid UA goes live on AppLovin, survives a launch-day scare (a build turned campaigns off and back on twice inside a few hours over what turned out to be a tester's own iPad, not a real bug), then the team moves to ranking ad networks for AppLovin MAX at scale. Lives in `#applovin_[SOURCE_ORG_0001]` (Slack), the UA/BD Trello board, and Snowflake's `AD_SPEND_DAILY`/`INSTALL_EVENTS` tables (visibility to this persona unresolved). Spread across 3 services, single week of real-time back-and-forth (Oct 2024) plus a longer follow-on thread.

5. **The publisher/BD pitch-deck circuit (2025)** — roughly a dozen near-identical one-off pitch decks to would-be publishers/investors: Rollic (x2, Robert-owned), Habby, HOMA, Voodoo, Boombit, Supercent, TapNation, Crazygames, Kwalee, UDO GAMES, Saygames — all Sept–Nov 2025, all in GSlides, all shared with Robert by the `Resource:` shared-drive owner (one pair, "Rollic Games Nov 2025" and "Rollic Games Nov 3rd 2025," is owned by Robert directly). Spread across 11+ separate GSlides files with no index tying outcomes together.

6. **The Crownfall / 4X-crypto pivot debate** — founders debate an NFT/crypto-flavored 4X strategy game ("Crownfall") as a possible pivot vs. staying the course on casual titles; at least 4 separate pitch-deck variants exist ("4X Game Proposal_ Crownfall," "— External," "— Motmot," "— ZFALL"). Lives almost entirely in GSlides plus founders-only Slack discussion. Spread across 4+ slide decks and Slack.

7. **Rebuilding harmonygames.co with contractor Christopher Allen** — the company website gets a rebuild (new fonts/logo/hero, "Vote" feature, launch video) that goes live; `#company-website` (749 msgs, all Aug 31 – Nov 1, 2023) gets archived right after the "Oct 23rd" press-release deadline. Leonard Hayes explicitly thanks contractor Christopher Allen (`christopher.allen@harmonygames.co`) in the channel on 2023-10-30 for "the awesome Press Release and the landing page" and announces "I'll be archiving this channel shortly" — Christopher Allen replies directly in the same channel. He also shows up separately via Slack file-share/notification-bot messages in one of Robert's DMs. The `website` GitHub repo exists but has **zero commits/PRs** recorded. Spread across `#company-website`, Slack DM notifications, GDrive docs ("HG website.docx"), and an empty GitHub repo shell.

8. **Quarterly board cadence** — a recurring rhythm of board decks (at least 15 distinct "Harmony Games BoD …" GSlides files from Jan 2023 through Jan 2026) and investor updates, echoed by "Board Meeting Warmup" / "founders Board Meeting Sync" GCal events. All GSlides files are shared-with (not owned by) Robert. Spread across ~15 slide decks + recurring calendar events over 3 years.

| candidate | when | services | spread across how many places |
|---|---|---|---|
| Naming "Domino Delights" | Oct 2023 – ~2024 | Slack, Drive (attachment) | 2 |
| Female 35+ TAM thesis | mid-2023 – late 2024 | Slack (8 channels), GCal, Gmail/Drive | 10+ |
| Zombie Match 3D naming → alpha launch | Mar – Apr 2025 | Slack, Linear, Trello | 4 |
| AppLovin soft launch (AU/NZ/CA) | Oct 2024 | Slack, Trello, Snowflake (unresolved) | 3 |
| Publisher pitch-deck circuit | Sep – Nov 2025 | GSlides | 11+ |
| Crownfall / 4X crypto pivot debate | 2024–2025 | GSlides, Slack | 4+ |
| harmonygames.co website rebuild | Aug – Oct 2023 | Slack, GDrive, GitHub (empty) | 3 |
| Quarterly board cadence | Jan 2023 – Jan 2026 | GSlides, GCal | 2 (but 15+ individual decks) |

---

## 4. Where the data is awkward

**M1 — Stale first.** Robert asks in `#executives` whether male or female players go deeper into the UA funnel. Frederick Stone answers with Facebook ad data broken down by gender, and his *first* read is wrong — he'd pulled the wrong segment. Both statements are still sitting in the channel, less than a minute apart, all on **2024-10-29**.
- Root/ask, ~17:21 UTC: *"ok, trying to answer [Robert]'s question to see if males go deeper into the funnel"*
- Stale answer, ~17:33 UTC: *"Pretty small install numbers. But so far, on FB, dudes go much deeper on install campaigns, but women go somewhat deeper on tutorial completion campaigns."*
- Correction, ~17:34–17:36 UTC: *"Scratch that, I highlighted the Spanish test for the females."* — followed by *"Again, small install volume. But don't see dudes crushing it vs the ladies."*
- Path: `HarmonyGames_Other_Services/Services_Data/slack/messages/C07C2866011/2024-10.json`, channel `executives`. Why it qualifies: the wrong number and the right number are both permanently visible in the same thread, with no edit/delete — a model that just reads forward could grab the retracted one.

**M2 — Synthesis.** No single record in the universe states a blended cost-per-install for any title. The Snowflake table comment says so outright.
- Key: `AD_SPEND_DAILY` table comment, in `Evals/references/schema/snowflake.json` → `tables[]` where `name == "AD_SPEND_DAILY"`: *"No blended CPI is quoted: compute it from these rows for the window you care about, because a single blended figure hides a 3x spread across channels and months."*
- Underlying rows: `HarmonyGames_Other_Services/Services_Data/snowflake/snowflake.json`.
- Why it qualifies: getting "the CPI" requires summing/weighting `spend_usd` and `installs` across `channel`/`country`/`date` rows yourself — exactly the synthesis shape. Caveat: Snowflake's visibility to this persona is **unresolved** (not in the ACL matrix) — flag that if you use it, don't assume access either way.

**M3 — Buried reply.** The `#executives` thread that names "Zombie Match 3D" reads like a fun, disposable naming-vote (root: *"What do you guys think of the name 'Zombie Match 3D'?"*, posted **2025-03-10**) with 39 replies of banter ("Furniture vs. Zombies," "IKEA vs. Zombies," which Robert contributes to). Deep in the thread, Arthur Blake raises an actual definitional problem with the chosen name that never gets resolved.
- Path: `HarmonyGames_Other_Services/Services_Data/slack/messages/C07C2866011/2025-03.json`, channel `executives`, thread root message "What do you guys think of the name 'Zombie Match 3D'?".
- Buried reply, same thread a few minutes later: Arthur Blake — *"It's kind of funny that you don't match the zombies and the zombies are not 3D."* — followed immediately by *"But yeah it does seem like a good name."* The team ships the name anyway.
- Why it qualifies: the substantive critique is reply #33 of 39 in a thread whose subject line and opening tone read as pure banter.

**M4 — Superseded.** The domino game's working title never actually died in engineering/PM tooling even though marketing moved on in Oct 2023.
- Key: Linear project **"GoD - Beta"** (team `ENG`), not archived, last updated 2025-11-14 — still open and active. Path: `HarmonyGames_Other_Services/Services_Data/linear/data.json` → `projects[]`, name "GoD - Beta".
- Same old name persists as GDrive doc titles Robert can see directly: *"Game of Dominoes (GoD) GDD.html"*, *"GoD Homescreen UI Discussion.docx"*, *"GoD - Hero System Design.docx"*, *"GoD Conveyor Belt Mini Game UI Discussion.docx"* — all in `HarmonyGames_Other_Services/Services_Data/gdrive/data.json`.
- Why it qualifies: the public/final name "Domino Delights" (chosen Oct 2023, per finding #1 above) and the old internal name "GoD"/"Game of Dominoes" are both live, non-archived, and visible to Robert at the same time — nothing marks one as superseded.
- Secondary, same shape, lower confidence on this persona's access: Confluence page `page_domino_roadmap_2024` is explicitly titled "Domino Delights — 2024 Roadmap **(archived)**" sitting alongside the live `page_domino_gdd` — but Confluence visibility for Robert is unresolved, so I'm not asserting he can see this one.

**M5 — Scattered.** The 2025 publisher/BD pitch circuit (finding #5 above) is 11+ separate GSlides files — one per publisher conversation — with no tracker, sheet, or Linear/Trello card anywhere that lists all of them together or says which ones are still live.
- Keys/paths (all in `HarmonyGames_Other_Services/Services_Data/gdrive/data.json`, mime `application/vnd.google-apps.presentation`): "Harmony Games Rollic Pitch Oct 25" AND Robert's own "Rollic Games Nov 2025" / "Rollic Games Nov 3rd 2025", "Harmony Games Habby Pitch Nov 25", "Harmony Games HOMA Pitch Nov 25", "Harmony Games Voodoo Pitch Oct 25", "Harmony Games Boombit Pitch Oct 25", "Harmony Games Supercent Pitch Oct 25", "Harmony Games TapNation Pitch Oct 25", "Harmony Games Crazygames Pitch Oct 25", "Harmony Games Kwalee Pitch Oct 25", "Harmony Games UDO GAMES Pitch Oct 25", "Harmony Games Saygames Pitch Oct 25".
- Why it qualifies: to know "who have we pitched and when" you have to open all 11+ files and read filenames/dates yourself — there is no index file.

---

## 5. Exact names

**Robert's own identity** (consistent everywhere, first-name-only, never misspelled): `Robert` / `robert@harmonygames.co` / "Co-Founder & Creative Director" / Executive.

**Duplicate role text worth flagging:** the roster gives **Leonard Hayes** the role *"Co-founder & Creative Director"* — same title as Robert's, differing only in capitalization of "founder." Two different people, same job title string. Source: `Evals/references/persona/roster.json`.

**Full 17-person taskable roster** (name | email | role | department):
Claire Morgan · claire.morgan@harmonygames.co · Art Lead · Design
Marcus Bennett · marcus.bennett@harmonygames.co · Artist · Design
Samuel Turner · samuel.turner@harmonygames.co · Game Designer · Design
Martin Walsh · martin.walsh@harmonygames.co · Game Designer · Design
Simon Walker · simon.walker@harmonygames.co · Data Analyst (Contractor) · Engineering
Victor Barnes · victor.barnes@harmonygames.co · Game Engineer · Engineering
Brian Foster · brian.foster@harmonygames.co · Game Engineer · Engineering
Calvin Price · calvin.price@harmonygames.co · Game Engineer (Unity VFX) · Engineering
Owen Baker · owen.baker@harmonygames.co · Game Engineer (Unity) · Engineering
Vincent Parker · vincent.parker@harmonygames.co · Game Systems Engineer · Engineering
Oliver Brooks · oliver.brooks@harmonygames.co · Senior Game Engineer · Engineering
**Douglas · douglas@harmonygames.co · Software Engineer · Engineering** (first-name-only, like Robert)
Frederick Stone · frederick.stone@harmonygames.co · Co-founder · Executive
**Robert · robert@harmonygames.co · Co-Founder & Creative Director · Executive**
Leonard Hayes · leonard.hayes@harmonygames.co · Co-founder & Creative Director · Executive
Arthur Blake · arthur.blake@harmonygames.co · Co-founder & CTO · Executive (called "Blake" constantly in Robert's own messages)
Julia Lawson · julia.lawson@harmonygames.co · Product Manager · Product

**Other real, named employees who appear in the data but are *not* selectable personas** (per `Evals/ENVIRONMENT.md`, external/other identities stay as-is and don't become personas): Thomas (`thomas@harmonygames.co`), Felix (`felix.young@harmonygames.co`), Rachel (`rachel@harmonygames.co`), Christopher Allen (`christopher.allen@harmonygames.co`), Victoria Lane, George Miller, Megan Wilson, Marcus Lee, and several first-name-only Slack accounts (matthew, tim, ozhan, benjamin, michelle, josh, patrick, lucas).

**Products / games** (spelling as it appears): **Domino Delights** (public name, live), **Game of Dominoes** / **"GoD"** (superseded internal working name — see M4), **Zombie Match 3D**, **Combo Fighter**, **Crownfall** (4X crypto proposal, also seen as "ZFALL" in one deck filename), **Tile Dozer**, **River Rush**, **Dominoes and Dragons**, **Zombie Match Lite**, **4X Crypto Conquerors**.

**Trello boards:** Welcome Board (closed), Harmony Games, DD Product Roadmap, UA/BD, ZM ROADMAP.
**Linear teams:** ART, DES, ENG, EPI, ZOM. **Linear projects:** "GoD - Beta," "Zombie Match 3D."
**GitHub repos (16, org `harmonygames-Games`):** Combo-Fighters, GameOfDominoes, MinigamePrototypes, ZM-Liveops-Docs, auth-game-backend, game-analytics-pipeline, game-of-dominoes-backend, harmony-gpt, liveops, liveops-dashboard-buddy, match3d, match3d-backend, match3d-backend-auth, match3d-quests, rpg-prototype, **website**.
**Confluence spaces:** ENG (Engineering), PROD (Product & Design), COMPANY (Company), OPS (Operations & Live Ops).
**Snowflake:** databases ANALYTICS / FINANCE / LIVE_OPS; schemas GAME_EVENTS, MARKETING, MONETIZATION, RAW_TELEMETRY, EXPENSES, EVENTS.

**External companies named in Robert's world:** Griffin Gaming Partners (lead seed investor), Sisu Capital, Playventures, TOR Capital, Solsten (player-insights vendor), TYZ Law / Superplay (patent-threat counterparty), AppLovin, Adjoe, PlayableX, Node (Node Ventures/Node Media, UA), Rollic, Habby, HOMA, Voodoo, Boombit, Supercent, TapNation, Crazygames, Kwalee, UDO GAMES, Saygames, Mattel/Barbie, Leapblock (outsourcing studio).

**Flags — redacted placeholders / unresolved names:**
- **`[SOURCE_ORG_0001]`** appears verbatim (not resolved to a real name) inside several channel names Robert is a member of: `[SOURCE_ORG_0001]-gpt`, `[SOURCE_ORG_0001]-playablex`, `[SOURCE_ORG_0001]-solsten`, `[SOURCE_ORG_0001]-udo`, `adjoe-[SOURCE_ORG_0001]`, `applovin_[SOURCE_ORG_0001]`, `ext-[SOURCE_ORG_0001]-openloot`, `node-[SOURCE_ORG_0001]-external`, `publishing-ext-[SOURCE_ORG_0001]-nbp7547`. Whatever entity this stands for, it isn't spelled out in these channel names.
- **`Resource: 7240535625619857401`** and **`Resource: -6481757892984311338`** appear as the "owner" of ~180 of the 464 GDrive files shared with Robert (including most board decks and P&L spreadsheets) — not a person's name, not resolvable from the export.
- **Contacts (unscoped)**: 106 of 174 contact records have a `PERSON_####_EMAIL` placeholder instead of a real address, even though the first name is given in plain text (e.g., "Brian" / `PERSON_4243_EMAIL`). None have a last name filled in at all — that's universe-wide, not specific to Robert.
- **Contacts oddity specific to this persona:** the Contacts file's `current_user_id` field resolves to Robert (`5f647df33ba6e92fbd56b05b`, first_name "Robert," email `robert@harmonygames.co`) even though the ACL policy calls Contacts unscoped/shared. I'm flagging this as a data shape, not asserting it changes access.

---

## 6. Dates and voice

**Coverage per service (all persona-visible data):**
- Gmail: 2023-03-15 → 2026-02-13
- Slack: 2023-03-15 (earliest DM) → 2026-02-13 (latest channel message, in `executives`)
- GCal: 2023-03-17 → 2026-02-12
- GDrive/Docs/Sheets/Slides: `created_time`/`modified_time` values span the same window (spot-checked, not exhaustively scanned)
- Notable gap: **founders** (the original 7-person co-founder channel, 40,552 msgs) goes quiet after **2025-10-06** even though the company clearly keeps operating past that date in `executives` (which starts 2024-07-11 and runs through 2026-02-13) — reads like the founders' working channel got superseded by `executives` rather than the company stalling.

**Robert's voice — 9 verbatim quotes, chosen to show how he asks a colleague for something** (all from Slack, his own user id, channel + date given):

1. `[founders]`, 2023-05-05: *"can you send NDA to Victor?"*
2. `[founders]`, 2024-01-23: *"Blake can you make me an admin to our Unity account too? Because I think Unity Ads and analytics and the entire suite all runs out the same account"*
3. `[founders]`, 2024-01-31: *"Can you do a table of installs by country?"*
4. `[founders]`, 2024-04-19: *"how cheap can we get the installs"*
5. `[product]`, 2023-03-22: *"work in progress, please take a look when you get a chance"* (addressed to Arthur Blake)
6. `[executives]`, 2024-10-12: *"Can you make an android build too in appcenter?"*
7. `[executives]`, 2025-03-04: *"If you get a chance Blake, could you please help me unwind whatever the fuck I did?"*
8. `[executives]`, 2025-04-23: *"Also, can we get a new build for submission updates and turn on UA? I want to see the readjusted difficulty funnel"*
9. `[executives]`, 2025-12-16: *"I am not in front of my computer at home, but could you please give the appstore settings a pass"* (addressed to Leonard Hayes)

Pattern: almost everything is a one-line, lowercase-start, no-preamble ask — "can you X" / "do you have X." He drops full names in favor of nicknames ("Blake" for Arthur Blake). He swears when frustrated with himself, not at others. Requests are concrete and immediately actionable (send this, build that, check this number) rather than open-ended asks for opinions.

---

## 7. What can be added to, and what is missing

**Present, and addable:**
- Trello: 5 boards, each with multiple open lists — e.g. **UA/BD** board has "To Do" (7 cards), "Doing" (2), "DD Technical Launch" (8), "BD Follow Up" (4), "Distribution" (1) — all open, unscoped, addable by anyone.
- Linear: only 2 active projects across 5 teams — plenty of room for new issues under `team_ZOM`/"Zombie Match 3D" or `team_ENG`/"GoD - Beta."
- GDrive folders Robert owns (27 of his 223 owned files are folders) — he can add directly to his own Drive.
- Confluence: 4 spaces, 31 pages, including a live `page_product_okrs` ("Product OKRs — 2025 H1") that could take a new child page — but remember his access here is unresolved.

**Conspicuously absent:**
- **No Gmail label for Marketing/UA/GTM at all**, despite heavy UA spend activity — the label set (App Center, Testflight Notifications, Meta Ad Notifications, Finance/Transactions, Jobs, Vendors, Subscriptions…) is ops/finance-flavored, not marketing-flavored.
- **No dedicated Linear project for Combo Fighter, Crownfall, or Domino Delights** by that name — Domino Delights work still lives under the "GoD - Beta" project (see M4); Combo Fighter and Crownfall don't have their own Linear project at all, only the shared ART/DES/ENG teams.
- **No index/tracker anywhere for the 2025 publisher pitch circuit** (see M5) — no Trello card, no sheet, no Linear ticket lists which of the 11+ publisher conversations are still open.
- **GitHub repos that exist as empty shells** — `website`, `harmony-gpt`, `ZM-Liveops-Docs`, `rpg-prototype`, and `MinigamePrototypes` all show up in the repo list but have **zero commits and zero pull requests** in this export; if a task needs actual commit history for the marketing site, it isn't here.
- **No single computed "blended CPI" or "marketing funnel by title" artifact anywhere** — per the Snowflake schema note, that always has to be derived from raw `AD_SPEND_DAILY`/`INSTALL_EVENTS` rows (see M2); there's no dashboard doc, sheet, or Confluence page that already did the math for Domino Delights or Zombie Match 3D UA specifically (there is a general `page_analytics_dashboards` Confluence page, but it's infra-description, not the numbers themselves, and Confluence access here is unresolved).

---

*File is at `/tmp/hg/FINDINGS.md`. Nothing in `Evals/` was modified.*
