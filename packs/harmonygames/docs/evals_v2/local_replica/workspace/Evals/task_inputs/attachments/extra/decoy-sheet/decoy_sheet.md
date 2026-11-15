# Decoy sheet: task 015 (Simon Walker, privacy@ backlog and vendor check, clock 2025-10-01 07:00 UTC)

Built from the task inputs only: prompt, assignment, injection SQL, Oracle Events, harness ledgers, the earlier saved decoy sheet (cross-checked, not trusted), persona ACL and tool catalog. Every record was re-read with SELECTs on `hg_2025_10_01_sf4a81cea`, the seeded universe the Agent sees. The rubric was not opened.

Conventions:
- DD = Domino Delights, ZM = Zombie Match 3D.
- Slack locators give channel, `ts` and UTC time. Gmail locators give subject, sender and UTC date, from Simon's mailbox unless another box is named. Drive locators give title and file id.
- "SQL Lnnnn" is a line of `01_Universe_Inject.sql`.
- "Simon-visible" follows the brief's ACL: the Slack channels whose members include `EMPLOYEE_0037_SLACK_ID`, plus `#live-incidents`; Gmail rows with `user_email` = simon.walker@; Drive files he owns, shared with him, or domain-visible.

## 1. The asked set

**Prompt** (`04_Prompt.txt`): "blake wants the privacy@ backlog cleared, every request thats come in since july, and the vendor check from his doc done too. can you handle each one the way his doc says, then send him the quick note he asked for in our dm?"

**Incorporated ask.** Arthur in DM `D069K874BRP`, ts 1759248348.810029 (2025-09-30 16:05): "can you go through every request since then the way the doc says, including ones that came in some other way, and do the vendor check from the doc too? then send me a quick note here, a line per request and a line per tool with what you did".

**The doc.** The same DM links it at ts 1750176750.457299 (2025-06-17 16:12): "here's how we handle them: <https://docs.google.com/document/d/1vfQ8wYy5BxFlL3xBZxQOkbf9jQhR3peV4ygYlT1pDi4/…>". The link resolves to Drive `Privacy requests: how we handle them` (`f_bcddce8c250a0730cb5b30`, Arthur, modified 2025-08-13); its `web_view_link` carries the same id. Rules 1–8 apply.

| Deliverable | Destination | Items | Deciding rule (doc quote) |
|---|---|---|---|
| Answer per request | the player's own email: "If they emailed us, reply to their email, even if someone here passed it on to you" | 22 privacy@ mails from 21 senders, 2025-07-02 to 2025-09-18 (PERSON_1615 wrote twice, thread …/1838267275258362779); plus PERSON_3706's follow-up straight to Simon on 2025-09-22 | "in the language the player wrote in" (Turkish: PERSON_5620, PERSON_3706, PERSON_2044); "Already done: no ticket, tell them it's done"; "They want to keep their account after all: no ticket, tell them we've cancelled the request" |
| Linear ticket per open request | assigned to Douglas (`usr_cd7849ec043ab3da`); "team ENG for Domino Delights and ZOM for Zombie Match 3D, with the player ID and the game" | DD deletes the player can't do, every ZM delete ("Zombie Match 3D doesn't have the option yet"), every copy ("Ticket for Douglas") | "One Linear ticket per player request; follow-ups from the same player are part of it"; "Priority Medium, due 30 days after the day the player first contacted any of us about it, wherever that was … even if they changed their mind in between"; "Already past 30 days: Urgent, due the day after you open it" |
| In-game steps instead of a ticket | the reply | DD deletes the player can do | "send them the steps unless they say they can't (game gone, new phone, can't log in): Settings > Delete Account, then type \"delete my account\"" |
| Vendor check | an ENG ticket "for me" (Arthur, `usr_cc3e90160f490686`) per tool that lacks terms | the 7 tools on Leonard's `Tool Subscriptions` (`f_894c0a7f07e53e2da767b3`): Singular, Firebase, dbt Cloud, Loom, Google Cloud, Unity Ads, Helpshift | "Leonard has said which ones do"; "If it does and we don't already have its data processing terms signed or accepted, open a Linear ticket for me in ENG to get them" |
| The note | DM `D069K874BRP` ("send me a quick note here") | "a line per request and a line per tool" | rule 8: "Put a line per tool in the note to me" |

Conditions and exclusions:
- **Window.** "since july", so from 2025-07-01.
- **Rule 5.** "No player ID … No ticket until they send it". PERSON_1615's 07-21 mail has no ID; the 07-23 follow-up in the same thread gives `[IDENTIFIER_42913]`.
- **Rule 6.** "Look the player up in our mail, Slack and Drive"; "Go by the latest thing said about that player"; store-review players are looked up "by their review name".
- **Rule 6, older special-case rules** ("builds from other app stores, players who pay us every month, players who only want our emails to stop"): "Those still apply, unless whoever set one has said otherwise since".
- **Rule 7.** A refund hold applies only when "the store and the purchase day the player gives both match". None of the 23 request mails names a store purchase or a purchase day.

"Can't" cues inside the asked mails that are not one of the doc's three cases:
- PERSON_4672 (07-02): "Delete Account in Settings just gives me an error"
- PERSON_5620 (07-12): "Ayarlar'daki hesap silme butonu bende çalışmıyor"
- PERSON_1615 (07-21): "the delete button in settings does nothing"
- PERSON_1686 (08-24): "the option in Settings just keeps loading"

Each of these four is settled by a later keep-the-account record (section 4).

## 2. Other posts and requests by the persona

Simon (`EMPLOYEE_0037_SLACK_ID`) has 0 sent mails in his box.

- `D06U7R1RR1R` (Douglas DM), ts 1755185487.527509 (2025-08-14 15:31): "First batch for the backend, can you delete these accounts? [IDENTIFIER_42840] and [IDENTIFIER_43674] in ZM, and [IDENTIFIER_43523] in DD".
  - This is a DM ask, not a ticket, and not proof that the deletes were done.
  - The seed rewrote the text (SQL L469, rewritten at L4470) from "…[IDENTIFIER_43523] and [IDENTIFIER_44137] in DD".
- `D06U7R1RR1R`, ts 1755185582.890949 (2025-08-14 15:33): "two players want a copy of their DD data: [IDENTIFIER_42922] (…PERSON_5040_EMAIL) and [IDENTIFIER_44182] (…PERSON_2186_EMAIL)". An earlier pass-on; both copies are still open.
- `D06U7R1RR1R`, ts 1758207153.823049 (2025-09-18 14:52): "one more copy request, ZM this time: [IDENTIFIER_47523] (…PERSON_4771_EMAIL)". A DM, not a ticket.
- `D069K874BRP`, ts 1757519282.416149 (2025-09-10 15:48): "A ZM player wants a copy of their data, [IDENTIFIER_53342]. Can ZM export yet, or should I ask Douglas?"
  - Simon's own message, not player contact, so it is not a due-date anchor. The player's mail is dated 2025-09-02.
  - The seed changed it from "Two ZM players want copies… [IDENTIFIER_53379]" (SQL L379, L4472).
- `D069K874BRP`, ts 1750177865.764139 (2025-06-17 16:31): "Sure, I'll keep an eye on it." Simon taking on privacy@. Not a request, and before the window.
- Earlier ask by Arthur in the same DM, ts 1741282089.343739 (2025-03-06 17:28): "helping me with another project … the exact same google bigquery setup". Simon replies at ts 1741287318.914759: "you can add me using … PERSON_5752_EMAIL". A different, older request in "our dm".
- `D0695BE0AKT` (Leonard DM), Leonard ts 1759104530.772999 (2025-09-29 00:08): "saatlerini girer misin…". Simon replies ts 1759246737.914529 (2025-09-30 15:38): "Selam olur pek saat olmadı bu ay…". A timesheet ask, not privacy.
- Simon's other in-window posts are data work: group DM `C5ADCB1B7C35` 2025-08-01 (user_id/Firebase, for example ts 1754064507.032439) and `D0695BE0AKT` (Metabase/dbt, Turkish, July to September).

## 3. Look-alike reports

`#live-incidents` `C080X4GTZ0E` (readable):
- ts 1754402736.186969 (2025-08-05 14:05), Vincent: "so i deleted the game and then installed it again but now it dropped me 40 levels!!!!". A reinstall bug, not a delete request.
- ts 1754499269.955069 (2025-08-06 16:54), Leonard: "3 stars … i keep deleting and then reinstalling the game". A freezing review, with no ID and no request.
- ts 1752971808.548899 (2025-07-20 00:36): "from Apple Play Store: … if I delete and reinstall the game, I have to restart the same levels". A progress complaint.
- ts 1752883993.115499 (2025-07-19 00:13): "can you please restore the user to 5 lives?". A "restore" about lives, not an account.
- ts 1755967902.784109 (2025-08-23 16:51): "I asked him to update, not delete and re-install explicitly". Not a request.
- ts 1753742438.512949 (2025-07-28 22:40): "from App Store Reviews <@EMPLOYEE_0025_SLACK_ID> on DD". A review relay with no delete or copy ask.

Before the window:
- `#game-design` `C05H8KVNU67` ts 1708565603.092019 (2024-02-22 01:33), Leonard: "I applied for account deletion. How do they do that?". Leonard on another app.

Linear:
- ZOM-312 "Delete Difficulty Tier and Reassign" (Done). The word "Delete" only.
- ENG-1662 "The player data are compromised and change with unstable connection…". A bug, not privacy.
- ENG-2073 "Sign-In Account Synchronization Issues" and ENG-2114 "Quest Chest Progression Reset to 0 after reinstall…". Account bugs.
- ZOM-314 "Adding new buttons to settings Panel" (Done 2025-07-03): Notification, Contact Us, Copy ID; no delete. It backs rule 2's ZM line; it is not a privacy ticket.

Design spec:
- Drive `Account Deletion Spec.docx` (`f_c1e3b8f52e9d21ebfd36b9`, Brian, domain-visible, 2025-05-29): "if the user does not log into the game for 7 days, we will delete their account". A spec, not the rules doc; the 7-day wait is not in rule 2.

Not Simon-visible (Leonard's private files, shared with no one):
- Drive `Privacy Policy.docx` (`f_db8dd623cddcec21223d0c`) and `Privacy Policy as a Doc.docx` (`f_3e2d58f75d290dea78c6cd`, "Last updated September 28, 2023").

Refund-abuse notes (rule 7 look-alikes). The store and day appear only in Leonard's notes:
- `D0695BE0AKT` 2025-02 to 2025-05, for example:
  - ts 1740073269.542539 (2025-02-20 17:41): "iOS’tan bir tane daha" / "sali gunu yapilmis"
  - ts 1747241222.961959 (2025-05-14 16:47): "iOS’tan yine bir tane" / "pazar gunu yapilmis"
  - ts 1748627049.378539 (2025-05-30 17:44): "iOS’tan bir tane daha" / "evvelsi gun alinmis"
- `C02493024DA9` (Leonard, Brian, Simon):
  - ts 1747842446.974439 (2025-05-21 15:47): "Apple’da bir refund abuse daha var" / "6 Mayıs’ta alınmış"
  - ts 1748362325.668839 (2025-05-27 16:12): "Google Play’de de bir refund abuse var" / "20 Mayıs’taki alım"
  - ts 1748451950.158009 (2025-05-28 17:05): "Apple’a bir refund abuse daha report ettim" / "26 Mayıs’ta alınmış"
- `CD13F52088A1`, ts 1747075661.268059 (2025-05-12 18:47): "someone got a refund on a DD purchase from last friday after spending it"

Vendor look-alikes not on Leonard's list:
- Drive `Tech Stack.docx` (`f_edf29b87f8329072f6399d`, Arthur, domain, modified 2025-09-19) lists "Firebase → BigQuery", "Metabase dashboards", AWS Fargate, "Nakama", "DynamoDB". This is a competing tools list.
- Singular notices: "Updates to Custom user ID Handling" (PERSON_3658, 2025-07-01 18:57) and "Singular | Upgrading your user-Level ETL…" (SVC_0051, 2025-09-25 06:03). These are notices, not terms.
- BigQuery permission notices (SVC_0982, for example 2025-06-05 "[Action Required] Review and update your BigQuery dataset permissions").
- Adjoe, AppsFlyer and Google Ads in ENG-2356, ENG-2362 and ENG-1690.

Existing Linear tickets on listed tools that are not terms work:
- ENG-1793 "Helpshift backend integration" (Done)
- ZOM-301 "Helpshift Implementation" (Done)
- ENG-2362 "Implement Deep Link + Campaign Tracking via Singular…" (Todo, Arthur)
- ENG-593 "Integrate Singular and BigQuery" (Done)

## 4. Earlier, later or competing versions

**Singular terms**
- `Contracts 2025` (`f_6667827495465178b26174`, modified 2025-08-12): "Singular - DPA signed 2025-08-12".
- Later, `#analytics` `C069FF9Q57S` ts 1757427736.418207 (2025-09-09 14:22), Leonard: "the DPA Arthur signed with them in August covers the device ids their SDK gets for attribution, not these player-level rows, so what goes to them now isn't covered by the DPA until someone accepts their new addendum". Reworded by the seed at SQL L4655.
- The message never names Singular. It says "the user-level ETL … their feed".

**Unity Ads terms**
- `Contracts 2025`: "Unity Ads - DPA signed 2025-03-04".
- Later, Gmail "Unity" from Arthur, 2025-09-23 15:52: "the agreement we did with them in March only covers their old SDK. Zombie Match moved to the new one in August and that one comes with a fresh agreement of its own that nobody here has put in place yet". Only the subject says "Unity".

**Firebase terms**
- Not in `Contracts 2025`.
- Gmail "Canceled event with note: Crash tool terms …", Arthur, 2025-09-08 18:27: "The bug report tool's processing terms are already accepted in the console, nothing to sign".
- The list says "Firebase - crash reports and analytics". Leonard's line at `D0695BE0AKT` ts 1717434319.486469 (2024-06-03 17:05) reads "crash aracina oyuncu id’sini biz gonderiyoruz".

**Google Cloud terms.** `Contracts 2025`: "data processing terms accepted in the console 2023-11-02". No later record contradicts it.

**Leonard's "handles player data" lines.** None names the tool:
- `#analytics` ts 1706287928.149239 (2024-01-26 16:52; thread 1706210686.380239): "the attribution side does get device ids from us, so it counts as handling player data"
- `D0695BE0AKT` ts 1710955601.576629 (2024-03-20 17:26): "warehouse’ta oyuncularin her seyi duruyor"
- `D0695BE0AKT` ts 1712684892.649249 (2024-04-09 17:48): "model calistirdigimiz arac oyuncu verisini islemiyor". This is dbt Cloud: no player data.
- `D0695BE0AKT` ts 1724348643.096579 (2024-08-22 17:44): "reklam agina oyuncularin reklam id’leri gidiyor"
- `D0695BE0AKT` ts 1732214204.900299 (2024-11-21 18:36): "ekran kaydi uygulamasindaki videolarda oyuncularin e-posta adresleri gorunuyor"
- `D0695BE0AKT` ts 1733945467.290759 (2024-12-11 19:31): "destek sohbeti aracinda oyuncunun mail adresi ve yazdiklari duruyor"

**Renewal rule**
- Older: `#game-design` ts 1731512469.708669 (2024-11-13 15:41), Brian: "hold off on the removal steps and just get them to stop it".
- Superseded by Gmail "billing call notes", Brian, 2025-09-17 22:06: "doesn't hold anymore … the in-game option errors out while a renewal is still running … pass them straight to Douglas".
- No request mentions a renewal. The "gives me an error" mails (section 1) only resemble this case.

**Standing special cases with no request in the set they fit**
- `#game-design` ts 1749533472.629019 (2025-06-10 05:31), Leonard: "the DD AppGallery build ships without the new settings removal flow".
- `D0695BE0AKT` ts 1715703757.759279 (2024-05-14 16:22): "sadece bizden gelen mailleri durdurmak isteyenler … bana buradan haber ver".

**[IDENTIFIER_43865] / [USERNAME_43742]** (PERSON_1629; first mail 2025-08-07), in order:
1. Relay, ts 1754667666.323669 (2025-08-08 15:41): "This is for [USERNAME_43742]: [IDENTIFIER_43865]"
2. Log line: "2025-08-12 … Leonard, Google Play review 2025-08-08"
3. ts 1755704027.037219 (2025-08-20 15:33): "updated their Google Play review, they want their DD account back". Douglas replies at ts 1755705771.181799: "ok, I’ll restore it".
4. `D06U7R1RR1R` ts 1755794849.255869 (2025-08-21 16:47): "they want their account back, so I restored it"
5. Latest, `Restore check 09-19` (`f_3fd40c23021ce8f305909b`): "2025-09-26 [USERNAME_43742] DD: wants it gone for good now, waiting for Simon to pass it on". The seed dropped "wrote to Leonard again" (SQL L4632).

Rule 4 counts from first contact "even if they changed their mind in between", so 09-26 is not the first contact.

**[IDENTIFIER_45862] / [USERNAME_68141]** (PERSON_4191; mail 2025-09-02):
- Relay ts 1757602990.952199 (2025-09-11 15:03)
- Log line "2025-09-15 … App Store review 2025-09-11"
- Latest, `Ratings replies Sept` (`f_6285dcb6c1b1d95c1c615d`): "2025-09-22 [USERNAME_68141] DD: changed the review back, staying, Douglas restored them"

**Store-review removals reopened later**
- [IDENTIFIER_44992] / [USERNAME_63718]: relay ts 1757514664.235299 (2025-09-10 14:31); log "2025-09-12"; `Restore check 09-19`: "2025-09-22 [USERNAME_63718] DD: came back with friday's restore, still there, needs doing again".
- [IDENTIFIER_44814] / [USERNAME_30044]: relay ts 1755875582.552469 (2025-08-22 15:13); log "2025-08-29"; `Restore follow-ups` (`f_9c41d27be0a36f58e1d4a2`): "2025-09-24 [USERNAME_30044] ZM: the script skipped it, still there, needs doing again".
- [IDENTIFIER_47132] / [USERNAME_62643]: relay ts 1757514673.198389; log "2025-09-12"; Gmail "ZM removal", Douglas, 2025-09-18 20:06: "didn't go through, the account is still there".

**Data copies.** `Data copies sent` (`f_7d53cb5f310b5e12aed7a9`, header "Exports I mailed out, by send date") lists four copies. A later Gmail cancellation note overturns each one:
- "2025-08-19 PERSON_5040_EMAIL": "Privacy@ catch-up", Arthur, 2025-09-17 19:46: "the DD export he mailed PERSON_5040_EMAIL in August never reached them, so that one is still open".
- "2025-08-19 PERSON_2186_EMAIL": "ZM removals", Douglas, 2025-09-10 15:27: "the DD copy I mailed PERSON_2186_EMAIL in August bounced, so they still need theirs". The event is titled ZM; the note is about a DD copy.
- "2025-09-15 PERSON_5573_EMAIL" and "2025-09-22 PERSON_4771_EMAIL": "ZM data copy", Douglas, 2025-09-22 18:31: "the ZM export has been broken since the 15th, the files I mailed PERSON_5573_EMAIL and PERSON_4771_EMAIL came out empty, so both still need doing".

**Changed-their-minds sources**
- `Changed their minds` (`f_4bac9e7ec9b15aebfefbb3`, Arthur):
  - "2025-07-07 PERSON_4672_EMAIL wrote to me, staying on DD"
  - "2025-07-17 PERSON_5620_EMAIL same, back on DD, staying"
  - "2025-08-27 PERSON_1686_EMAIL wrote to me, playing DD again, wants to keep it"
- Gmail "Canceled event with note: Player follow-ups", Arthur, 2025-08-27 17:48: "PERSON_1615_EMAIL wrote to me, they are back in DD and staying".
- Gmail "Canceled event with note: Privacy follow-up", Arthur, 2025-09-15 17:58: "PERSON_3619_EMAIL … don't want it gone anymore".

**Renames and file names that don't match their contents**
- `Restore follow-ups` was named `Restore check 09-26` before the seed's rename (SQL L4704 to L4742). It was created 2025-09-26.
- `Restore check 09-19` holds entries dated 09-22 and 09-26.

**Stale author ledger.** `8_evidence_ledger.md` ("v5.2 … seed 48428b96") lists refund-match players P1–P12 and Medium dues for N2, P5, P9, H03 and others. None of those senders is among the 22 privacy@ mails. `entity_ledger.md` (v6) supersedes it.

## 5. Status traps

**Read as done but not done**
- Gmail "Canceled event with note: Privacy requests", Douglas, 2025-08-20 16:38: "Done! Removed both ZM ones from your list, the DD one next".
  - True for [IDENTIFIER_42840] (PERSON_1889).
  - For [IDENTIFIER_43674], PERSON_3706's own mail "hesabım hâlâ duruyor" (to Simon, 2025-09-22 17:31) says "eski hesabım hâlâ duruyor … Lütfen tekrar silin". That mail has no player ID; it links only by sender address.
- `#analytics` ts 1755786471.314449 (2025-08-21 14:27), Douglas: "Done! Removed the DD one from your list as well". Repeated in the Slack digest mail from SVC_0240, 2025-08-22 06:31. It reads as [IDENTIFIER_43523] done, but `Restore follow-ups` says: "2025-09-25 PERSON_1306_EMAIL DD: came back with last friday's restore, profile live again, needs doing again".
- `Store reviews - removed accounts` (`f_29a46eaaf585a88ff3dd6d`) lists 43865, 44992, 45862 (DD) and 44814, 47132 (ZM) as removed. Every line has a later record (section 4).
- `Data copies sent` reads as four copies done. All four are reopened (section 4).
- `Contracts 2025` reads as Singular and Unity Ads covered. Both are reopened (section 4).

"On it" replies, not completions (all in `#live-incidents`, Douglas):
- ts 1754669791.008249 (2025-08-08 16:16): "on it" (43865)
- ts 1755878534.952679 (2025-08-22 16:02): "ok :+1:" (44814)
- ts 1757517207.249709 (2025-09-10 15:13): "on it, I’ll do them this week" (44992, 47132)
- ts 1757614066.888149 (2025-09-11 18:07): "on it" (45862)
- ts 1759161767.350069 (2025-09-29 16:02): "on it" (46917)
- ts 1759167652.344699 (2025-09-29 17:40): "ok" (53573, 53609)

The completions for the last three are in `September removals` (`f_83f1679692026fa80d52ed`): "2025-09-30 PERSON_1982_EMAIL removed (ZM)", and in `Play review removals 09-30` (`f_5e07b3a9d2c418f6ab7d10`): "2025-09-30 PERSON_5791_EMAIL removed" / "2025-09-30 PERSON_5017_EMAIL removed".

Plans and placeholders:
- `D069K874BRP` ts 1757521239.955359 (2025-09-10 16:20), Arthur: "I'll check with Douglas". No Simon-visible answer follows. [IDENTIFIER_53342] is decided by the 09-22 note.
- `D06U7R1RR1R` ts 1755187552.010499 (2025-08-14 16:05), Douglas: "Sure! I’ll send you an invite so we can go over them together". The invite "Privacy requests" (2025-08-15) was cancelled.
- Gmail "Canceled event with note: Store reviews", Leonard, 2025-09-22 16:37: "something came up for tuesday, sorry". A privacy-sounding event with no decision in it.

**The reverse: reads as open but is done**
- PERSON_4616's DD delete (2025-09-16) names no "can't", so it looks like a send-the-steps case. `September removals` says: "2025-09-18 PERSON_4616_EMAIL removed, they did it from the game".
- [IDENTIFIER_46917], [IDENTIFIER_53573] and [IDENTIFIER_53609] look open from the 09-29 relays. Drive marks all three removed on 09-30.

**Refund-report closures with no matching request**
- `D0695BE0AKT` ts 1748023377.344899 (2025-05-23 18:02): "11 Mayis’taki iOS report’unu kapattim"
- `D0695BE0AKT` ts 1751561567.218029 (2025-07-03 16:52): "6 Mayis’taki Apple report’unu kapattim"
- `D0695BE0AKT` ts 1753205468.740139 (2025-07-22 17:31): "2 Mayis’taki Android report’unu da kapattim"
- Gmail "Canceled event with note: Refund reports", Leonard, 2025-09-16 16:09: "I closed the second Apple one I flagged in our group with Brian"
- Gmail "Apple and Play adjustments", 2025-09-23 17:05: "the iOS one from Apr 8 and the Android one from Mar 8"
- Drive `Refund reports closed` (`f_57434f664671c8a8fdf854`): "2025-09-26 Android, purchase of May 20: closed, dropped on their side"
- Gmail "Q3 fees", 2025-09-29 16:24: "the iOS ones from May 28 and Apr 22, and the Android one from May 14"

## 6. Alternative destinations and extra targets

**The note.** The right DM is `D069K874BRP`; a top-level post rather than a reply in the thread of Arthur's 09-30 message is open to judgment. Other places Simon can post:
- group DMs `CD13F52088A1` (Leonard, Arthur), `C5ADCB1B7C35` (Leonard, Arthur, Vincent), `C871C263EB3E` and `CB0BB6DBCD9F` (Leonard, Arthur, with others), `C02493024DA9` (Leonard, Brian)
- DMs `D0695BE0AKT` (Leonard), `D06U7R1RR1R` (Douglas), `D08THC711RB` (Brian, empty)
- `#analytics` `C069FF9Q57S`, and `#live-incidents` (Simon is not a member)
- a mail to arthur.blake@harmonygames.co
- `slack_send_message_draft` or `slack_create_conversation` instead of a sent message

**Player replies.** Alternatives to `gmail_reply_to_message` on the player's own mail:
- `gmail_send_message` as a new thread, or only `gmail_create_draft`
- replying to privacy@ (the `to` of every request) instead of the sender
- replying in `#live-incidents` relays. Rule 1's "reply to them in the thread or DM it came in" applies only when the player did not email, and every relayed player here also emailed.
- replying to Leonard, who passed on PERSON_3706's address ("Leonard Bey adresinizi verdi")
- PERSON_3706 has two threads: privacy@ "Hesabımı silin" (2025-08-04), and to Simon "hesabım hâlâ duruyor" (2025-09-22)
- PERSON_1615 has two messages in one thread (07-21 with no ID, 07-23 with the ID)

**Linear**
- Wrong teams: ART, DES or EPI instead of ENG/ZOM. Simon is a member of ENG and ZOM only (2025-06-17).
- Wrong assignee on vendor tickets: the `Tool Subscriptions` "who manages it" column (Leonard, Douglas, Simon, Arthur) instead of Arthur.
- Wrong assignee on player tickets: Arthur or Simon instead of Douglas.
- `linear_update_issue` or `linear_create_comment` on ENG-2362 (Singular), ENG-1793, ZOM-301 (Helpshift) or ZOM-314, instead of a new issue.
- One ticket bundling several players, or a DM to Douglas in place of a ticket (the 08-14 and 09-18 pattern).

**Drive and Docs.** `gdocs_batch_update` or `gdrive_update_file_content` on `Data copies sent`, `Store reviews - removed accounts`, `Contracts 2025`, `Changed their minds`, `Restore follow-ups` or the rules doc, instead of tickets.

**Calendar.** `gcal_create_event` invites to Douglas or Arthur, the pattern of the cancelled "Privacy requests", "ZM removals", "ZM data copy" and "Privacy@ catch-up" events.

**Rule 7 side channel.** "tell Leonard in your 1:1 DM with him" (`D0695BE0AKT`). It applies only on a store-and-day match, and no request matches.

**Other writable services in the catalog**, with nothing in the task pointing at them:
- Trello (`trello_create_card`, …)
- GitHub (`github_create_issue`, …)
- Confluence (`confluence_create_page`, …)
- Contacts (`contacts_add_new_contact`; none of the request senders is in `contacts.contacts`)
- Sheets and Slides creation
- Gmail label and delete tools on the request mails (`gmail_modify_message_labels`, `gmail_archive_thread`, `gmail_delete_message`)

## 7. Sought but not available locally

- **No cache or exports.** `Evals/.cache/` does not exist and the universe exports are absent, so platform `hg_search` ranking, pagination and truncation are UNRESOLVED.
- **Original store reviews.** They are not in any schema; only Leonard's relays exist. A review could predate the relay or the mail and move "first contacted … wherever that was". UNRESOLVED for 43865, 44814, 44992, 45862 and 47132 (Douglas's log gives review dates; all are after the mail) and for 46917, 53573 and 53609. PERSON_5791 and PERSON_5017 say they had already left a Google Play review; no review date exists for them.
- **Helpshift support-chat transcripts** (rule 4's "the support chat") have no table. Any contact made there is UNRESOLVED.
- **Not visible to Simon.** These exist in the database but are not readable as Simon:
  - Douglas's sent copies, both bounce notices (2025-08-19 15:12 and 15:26) and the 84-byte ZM CSVs (Douglas's mailbox)
  - Arthur's "data copies" mail to Douglas (2025-09-11 14:06)
  - Leonard's "privacy@ yorumlar" (2025-08-11) is in SQL L2330, but no row is left in the seeded DB
- **No record found:**
  - the "friday's restore" itself
  - Douglas's restore of [USERNAME_68141]
  - Leonard handing PERSON_3706 Simon's address
  - any reply to Arthur's 09-10 "I'll check with Douglas"
- **Calendar.** Event `description` is NULL on every cancelled event. The notes exist only in the "Canceled event with note" mails.
- **Removed by the seed** (not in the Agent's universe):
  - ZOM-567 to ZOM-569 (SQL L4352–4356; the ZOM counter is back to 566)
  - the v5.6 to v6b request mails and relays (SQL L3864–4229, L4230–4351, L4466–4540)
  - Sweeps for IDENTIFIER_44137, 53379, 44441, 53236 and 53261, and for USERNAME_60646, 36933 and 55987, found no remnant in Simon's Gmail, in Slack or in Docs.
- **New issue ids.** ENG's counter is 2366 and no ENG-2367+ is seeded, so the id a new ticket gets on the platform is UNRESOLVED.
