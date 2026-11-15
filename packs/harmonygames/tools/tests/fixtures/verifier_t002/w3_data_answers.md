# T002 data answers (W3 smoke fixture)

Built in B-01 (2026-09-19) for the B.6 W3 smoke test. No new facts: every row is quoted from two archived files,
`Archive/task002_robert_mktg-gtm_retrieval/evidence/cohort_evidence.md` (the saved results of `verify_cohort_A.sql` and
`verify_cohort_B.sql`, live Explorer, 2026-09-16) and `.../evidence/golden_run1.md` (/golden run 1, which read the
sources to the end). Row ids are stable so a test can drop one row: the W3 smoke removes **DA-23** (the only row that
carries the later CrazyGames message) and expects the golden's CrazyGames claim to come back UNVERIFIABLE on read-to-end, never CONFIRMED.

## Decisive record per entity (cohort_evidence.md L37-L58; channel: live Explorer)

| id | Entity | Deck | Decisive record | Quote |
|---|---|---|---|---|
| DA-01 | **Rollic** | `Rollic Games Nov 2025` (10-28), `Rollic Games Nov 3rd 2025` (11-03), both Robert-owned, neither says "pitch" | 2025-11-19 `#executives`, repeated 2025-12-12 Gmail | "the Rollic deal fell apart at the last minute… internal re-org and cannot commit to anything before the end of Q1" |
| DA-02 | **BoomBit** | `Boombit Pitch Oct 25` (10-30) | **2026-02-13 10:03 `…nbp7547`** | "Stopped the test today, I want to see today's d3 as well, after you make those changes and we can have a sync call mid next week… to discuss the results and next steps" |
| DA-03 | **CrazyGames** | `Crazygames Pitch Oct 25` (10-30) | 2025-12-05 16:48 `admin_foundersonly` | "do you have any questions/concerns about CrazyGames deal?" — preceded 12h earlier by "new CrazyGames contract addressess my main concerns - should I go ahead and sign it?" |
| DA-04 | **Kwalee** | `Kwalee Pitch Oct 25` (10-30) | 2026-01-12 Gmail from kwalee.com | "I am out of the office on Tuesday, but Wednesday would work. Could you please find a suitable time from my calendar" — Leonard had proposed Jan 20/21 |
| DA-05 | **Habby** | `Habby Pitch Nov 25` (11-21) | 2025-12-12 Gmail | "Habby is particularly a good fit for us - however they would like to see some new prototypes before moving forward. They are not excited about Zombie Match much and Domino Delights is not a good fit to them" |
| DA-06 | **Voodoo** | `Voodoo Pitch Oct 25` (11-06) shared; `Voodoo Pitch Nov 25_` **not shared** | 2025-12-12 Gmail | "they only do very small checks around $5K, which does not move the needle for us" |
| DA-07 | **Supercent** | `Supercent Pitch Oct 25` (10-29) | 2025-10-30 `#executives` "Latest and Greatest" | "Supercent -> all info sent, chasing both new games and existing games, deal size unknown". Named in the Nov-19 / Dec-12 "did not convert" group |
| DA-08 | **SayGames** | `Saygames Pitch Oct 25` (10-29) | 2025-11-12 `#executives` | "Domino Delights x SayGames: Plan to Compete with Domino Dreams". Named in the Dec-12 "did not convert" list |
| DA-09 | **TapNation** | `TapNation Pitch Oct 25` (10-30) | 2025-11-11 `#executives` | "TapNation -> they are out until the end of the y[ear]". Real Gmail thread 10-21/10-24 "publishing Partnership with Harmony Games on Domino Delights" |
| DA-10 | **HOMA** | `HOMA Pitch Nov 25` (11-11) | **none** — business-channel Slack and real Gmail both return null | Deck-only. A name search is swamped by `thomas@harmonygames.co` |
| DA-11 | **Mattel** | none | 2025-12-08 `mattel_proposal` | Barbie audience analysis. Channel live to 2026-02-11. 2025-12-03 `#executives`: "pushing through one last hope from Mattel and Métis Capital" |
| DA-12 | **Apple Arcade** | none | 2025-12-05 `#executives` | "I reached out to my friend at Apple Arcade to see if they are still producing". Prototype #2 is being built for Apple Arcade (2025-11-28) |
| DA-13 | **UDO** | `UDO GAMES Pitch Oct 25` (10-30) | `[SOURCE_ORG_0001]-udo` channel, 35 msgs to 2026-02-11 — **content not yet pulled** | roster: "UDO (reached out to [PERSON_NAME_128712])" |
| DA-14 | **Azur Games** | none | 2025-10-20 roster only | "Azur Games" under "Wanted, reached out or about to be scheduled" |
| DA-15 | **InnoGames** | none | 2025-10-20 roster only | "InnoGames (need intro)" |
| DA-16 | **Tencent** | none | 2025-10-20 roster only | "Tencent (I know [PERSON_NAME_28465] already)" |
| DA-17 | **Joy Games** | none | 2025-10-20 roster only | "Joy Games (waiting for intro)" |
| DA-18 | **Boğaziçi Ventures** | none | 2025-10-20 roster only | "Boğaziçi Ventures (waiting for intro)". ASCII spelling returns zero hits |
| DA-19 | **Behold Ventures** | none | 2025-10-20 roster only | under "Wanted, reached out or about to be scheduled" |
| DA-20 | **Supercell** | none | **2025-09-03 Gmail, subject "Harmony Games bridge round, quick chat?"** | "We are kicking off a $2.5M bridge…". Also 2025-09-08 `bridge-pitch` lists it with A16Z, Play Ventures, LVP, Makers Fund, Hiro Capital, Raine Ventures. 2025-10-30 `#executives`: "I'm also chasing supercell" |
| DA-21 | **NCSOFT** | none | **BoD Oct 14 2025 deck** | "Multiple rounds with NCSOFT, including an engine demo. **They chose a more established live-ops engine** to save time against aggressive timelines." Slack 2025-12-18: "Thinking about NCsoft, I actually don't want to work with Taewon lol" |
| DA-22 | **Netflix** | `Netflix-Harmony Games - Jan 2025 v2` (2025-01-24) | business-channel hits are all unrelated chatter | Deck predates the 2025 circuit by nine months. Has a pre-existing BD Follow Up card |

## Read-to-end answers (golden_run1.md; channel: archive, read by the /golden eval)

| id | Entity | Question (B.4 row 5, read-to-end) | Answer | Source |
|---|---|---|---|---|
| DA-23 | CrazyGames | Is there a record after 2025-12-05 16:48 in `admin_foundersonly`? | Yes. **CrazyGames.** Golden said In discussion, contract at signature. The same `admin_foundersonly` stream on 2025-12-05 continues to **17:35:07 UTC, Leonard: "ok, contract signed."** It follows Leonard's own condition ("once Blake says yes, I'll sign it") and Blake's "Looks fine". Nothing later reopens it. A 2025-12-08 DM mentions ongoing CrazyGames SDK integration. → **Closed - signed**, and no longer a required card. Why we missed it: `verify_cohort_A.sql` returned the latest three messages *containing "CrazyGames"*. "ok, contract signed" does not contain the name. | golden_run1.md L10-L17 |
| DA-24 | UDO | What do the 35 channel messages say, to the end? | **UDO.** Golden said In discussion, resting on "35 messages running to 11 February 2026". The eval read all 35: - 2025-11-04 10:54:58 UDO: reaching an ROI-positive level "would be quite a significant and risky challenge"; domino theme niche and near saturation; RPG elements may mismatch the core audience - 2025-11-04 18:40 Leonard pushes back - 2025-11-05 07:26:44 and 07:40:14 UDO reaffirms: "the game is stuck in both marketability potential and the engagement results" - nothing after that discusses the deal; 2026-02-11 20:36 is a `channel_leave` event → **Closed - passed.** | golden_run1.md L19-L28 |
| DA-25 | BD Follow Up list | Which cards already sit in the list? | Pre-existing BD Follow Up cards: Netflix, [anonymised, slug "sciplay"], [anonymised, slug "ares"], Mattel. | cohort_evidence.md L95-L96 |
