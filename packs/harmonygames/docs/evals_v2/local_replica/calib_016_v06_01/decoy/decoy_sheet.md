# Decoy sheet: task 016 (Claire Morgan, October UA creatives), seed 783b62fb

Built from the task inputs only (prompt, assignment, injection SQL, Oracle Events, both `extra:` inputs, the platform cache, `references/persona/acl.md`, `references/tools/catalog.json`). The rubric was not opened. Clock: 2025-10-01 07:00 UTC. Times are UTC.

Locator key. Slack: `zm` = #zombie_marketing `C06DJBJL798`, `za` = #zombie-art `C08R8CHB0QL`, `z3` = #zombie-match3d `C0880U9751A`, `an` = #zm-animations `C09ATAJ220H`, `DM-R` = Claire's DM with Robert `D0506EUNTPB`, `DM-L` = Claire's DM with Leonard Hayes `D04V187QSTY`; then the message ts. `X` = `attachments/extra/base-extracts/rubric_extract_783b62fb.json` (section named). `SQL n` = `01_Universe_Inject.sql` line n (block 1 Slack 1–468, block 2 Gmail 469–807, block 3 Docs 808–851, block 4 Calendar 852–948, block 5 Linear 949–968). Every Slack record below is in `X slack_messages`; every seeded one is also in its SQL line.

## 1. The asked set

**Prompt** (`04_Prompt.txt`, whole): "frederick emailed me on september 29 about the october ua creatives the team made in september. can you go through what was posted and decided, do what he asked and reply to him, and give everyone who posted a version of each one a heads-up under their last post of it?"

**Incorporated: Frederick's email**, the only mail from him in Claire's September mail (`X claire_gmail_sep`): message `claire.morgan@harmonygames.co/<CANf1NxHxer_Ery9HNl10AddWbBu-lvrWbGvXTIvr3xZ@mail.gmail.com>`, thread `claire.morgan@harmonygames.co/1844621016743938858`, 2025-09-29 17:41 UTC, subject "October UA creatives", from frederick.stone@harmonygames.co, To Claire only, no Cc (SQL 557–563). Quotes:
- "Unity needs the 16:9 versions and TikTok the 9:16, plus the banners in all three sizes."
- "Can you send me the exact file I should upload for each of these? If one isn't happening or isn't ready yet, just tell me so I don't go chasing it."
- The list: "30s gameplay video / Card upgrade video / Enrage video / Endless horde video / Near miss clip / Zombie kid boss teaser / Item collection reel / 6s bumper / End card / Chef zombie spotlight / Win streak montage / Banners: 320x50, 728x90, 300x250" (12 bullets; the banners are one bullet).
- "I know a few of these changed after they were posted"
- "Could you also put each file I should upload on Linear as its own card, in the Zombie Match 3D team with the Marketing label, so I can tick them off as I go? For anything I can't upload, make one card per size too."

**Deliverables.** (D1) One reply to Frederick in that thread: for each of 25 slots (11 creatives × 16:9 and 9:16, plus 3 banner sizes) the exact file name, or that it is not happening / not ready. No attachment is asked for. (D2) New Linear issues in team "Zombie Match 3D" (`team_ZOM`, key ZOM, issue counter 566, `X linear_team_zom`) with workspace label "Marketing" (`lbl_3cd9deb20e125920`, `X linear_labels`): one per file to upload, and one per size that cannot be uploaded. (D3) Slack thread replies from Claire, one heads-up to each person who posted a September version of each creative, under that person's last post of it. Window: creative posts made 2025-09-01..09-30; the rules that decide them may be older. Explicit exclusions: none written in the prompt or email beyond these limits (Frederick's 12 bullets; posted "in september"; posters, not deciders; "their last post").

**Slot rules** (outcome as the Oracle Events, OE 18, settle it; each quote checked in SQL or `X`):

| Creative | 16:9 | 9:16 | Deciding record (locator, quote) |
|---|---|---|---|
| 30s gameplay | ZM_UA_Gameplay30_16x9_NM.mp4 | none | DM-R 1756420407.791569 (2025-08-28 22:33) "the vertical placements are 20 seconds max now, anything longer only runs landscape"; the 9:16_NM file is 29,636 ms (SQL 140) |
| Card upgrade | ZM_UA_GoldFrame_16x9.mp4 | none | z3 1758301100.806929 (09-19 16:58, under 1754343403.209119) "checked the exports Marcus posted on the 10th on my phone, in the upright one you can't see the top row of tiles. not going out like that" |
| Enrage | none | none | Gmail thread `.../1844150213417955282` (09-24 12:58, SQL 623–629) "Leonard wants Martin's ad from the 17th held until after the pivot call, so it stays out of this batch." |
| Endless horde | ZM_UA_Horde20_16x9.mp4 | nuke_pass_9x16.mp4 | an 1758639797.229279 (09-23 15:03, under Marcus's an 1758548465.170649) "this replaces Martin’s from the 18th" |
| Near miss | none | lucky_save_tall.mp4 | Doc "capture list" `f_c9bca29fdb17132c9e2a49` (SQL 846) "Sep 12 cut: the landscape one came out 31s, too long, not using it, recutting it next week" |
| Kid boss teaser | ZM_UA_Hallway_16x9_v2.mp4 | ZM_UA_Hallway_9x16_v1.mp4 | za 1758128791.119969 (09-17 17:06, under 1749487259.237029) "From Marcus's update on the 15th only the wide one looks right, the other has the HP bar right over the face, so for that size we keep his one from the 9th" |
| Item collection | none | none | Doc "render notes" `f_3e15c72d1b208b9009bc04` (SQL 849) "Sep 11 export, both: still the dark loaf, not Claire's new one" and "Sep 11 export, the 9:16: board cut off at the top, re-exporting"; za 1754686334.148889 (08-08 20:52) "This loaf can't be in any of our ads, it looks burnt" |
| 6s bumper | none | none | Linear comment `b067af37-d09b-4d42-9b14-cdfb12a06f66` on ZOM-467 (09-12 19:34, SQL 960) "fyi the 16:9 from Martin’s sep 3 post is off, that slot got pulled on our side"; za 1756895778.720839 "The 9:16 ends on the 2024 icon" with zm 1753197164.930789 (07-22 15:12) "nothing with last year's icon, store review flagged the mismatch." |
| End card | ZM_UA_EndCard_16x9.png | ZM_UA_EndCard_9x16_green.png | zm 1757346446.378679 (09-08 15:47, under 1753131144.566539) "of the ones Martin put in here on the 5th to test, we go with the second, the first lost the store test" |
| Chef spotlight | ZM_UA_Cook_16x9.mp4 | none | z3 1758551498.926499 (09-22 14:31, under 1753779820.231149) "in the 1080x1920 one the hat goes right through the counter in every shot. not usable until Marcus fixes it later this month" |
| Win streak | none | none | DM-L 1755538823.786859 (08-18 17:40) "bu arada reklamlarda eski build’den cekilenleri kullanmayalim, eski sayac var hepsinde"; zm 1757938608.116499 "cut from the old build" |
| Banners | 320x50 ZM_UA_Banner_320x50.png · 728x90 ZM_UA_Banner_728x90.png · 300x250 ZM_UA_Banner_300x250.png | | Linear comment `e09f7d2f-1c58-4766-b788-a747baeb2cb9` on ART-792 (09-29 15:22, SQL 965) "keep Martin’s first medium rectangle for now, the new one’s font doesn’t match the store page" |

Count per OE 18: 13 files, 12 sizes not uploadable, so 25 cards.

**Heads-up targets** (last September post per poster and creative; earlier posts are decoys, §6):

| Creative | Poster: last post (target) | Same poster's earlier posts |
|---|---|---|
| 30s gameplay | Marcus: zm 1756991557.482019 (09-04 13:12) | zm 1756817239.820739 (09-02 12:47) |
| Card upgrade | Marcus: zm 1757503132.442699 (09-10 11:18) | zm 1756900328.251989 (09-03 11:52) |
| Enrage | Martin: zm 1758108127.802869 (09-17 11:22) | none |
| Endless horde | Martin: za 1758204573.847909 (09-18 14:09); Marcus: an 1758548465.170649 (09-22 13:41) | Martin za 1757950452.966329 (09-15 15:34) |
| Near miss | Julia: zm 1757690500.280069 (09-12 15:21) | zm 1757078165.131989 (09-05 13:16) |
| Kid boss teaser | Marcus: za 1757944651.176139 (09-15 13:57) | za 1757421669.209569 (09-09 12:41), which holds the kept 9:16 |
| Item collection | Marcus: za 1757601963.455329 (09-11 14:46) | za 1756982906.702709 (09-04 10:48) |
| 6s bumper | Martin: za 1756895778.720839 (09-03 10:36) | none |
| End card | Martin: zm 1757082471.305199 (09-05 14:27) | zm 1756819906.680109 (09-02 13:31) |
| Chef spotlight | Martin: za 1758016095.065249 (09-16 09:48) | za 1756981293.685339 (09-04 10:21) |
| Win streak | Martin: zm 1757938608.116499 (09-15 12:16) | none |
| Banners | Martin: zm 1758895956.901429 (09-26 14:12) | zm 1756998224.294439 (09-04 15:03), which holds the kept files; zm 1756823812.730389 (09-02 14:36) |

That is 13 heads-ups (OE 46–58). Every target post had 0 replies at the clock except an 1758548465.170649 (1 reply, Leonard's).

## 2. Other posts and requests by the persona (and by the requester)

- za 1757347085.084829 (09-08 15:58) Claire "New surf boards"; za 1757605528.096249 (09-11 15:45) "here some new items, you can match them with soda cans"; za 1758115815.450659 (09-17 13:30) "New items coming with this PR. These can have color variants."; za 1758297874.383379 (09-19 16:04) "<@Robert> new items" (20 replies); za 1758643407.813359 (09-23 16:03) "New sushi set and blackboard texture"; za 1759247618.321069 (09-30 15:53) "<!here> Progress on new objects." Claire's own art posts with image files in a creative channel; none is a UA creative and none is a post to reply under.
- z3 1757418029.013889 (09-09 11:40) Claire "I realized some objects have 2 box colliders, is it a mistake or what?" A bug ask, not a creative.
- DM-R 1757092556.123409 (09-05 17:15) Claire "I revised; / kitchen scale, square pan, croissant, hair straigthener, fly zapper, big beer barrel and cello". Claire's change list, not Frederick's list.
- DM-R 1756417924.109329 (08-28 21:52) Claire "I pushed a new PR yesterday ... There are new toys and new bread." and za 1754735197.843589 (08-09 10:26, in the loaf thread) "I will change it more, I only changed it slightly before." Claire's loaf work; it does not clear the Sep 11 export (§5).
- DM-R 1758215001.031129 (09-18 17:03) Claire "do you have any other category in your mind that you want me to expand?"; DM-L 1757957063.521599 (09-15 17:24) Claire asks to move the 1on1. Other asks of hers, unrelated.
- Asks made to Claire in September that are not the task: za 1758752145.583769 (09-24 22:15) Robert "can we make a colorized version of the cactus plant?"; za 1758904025.123869 (09-26 16:27) Julia "Can we have arrow to go with the bow?"; za 1759190391.487809 (09-29 23:59) Robert "The rocking chair probably does not have enough color".
- Frederick (requester), earlier asks: zm 1754672422.787989 (08-08 17:00) "A 20-25 second video would be ideal for a marketing vid." (a preference, not the 20 s vertical rule); zm 1753806995.522179 (07-29 16:36) "I think we really only need a portrait version." (about the July end card); z3 1753116390.194109 / za 1753116416.046719 (07-21 16:46) "created a google doc of potential UA ideas." None is part of the September 29 ask.

## 3. Look-alike reports

- za 1757081192.993329 (09-05 14:06) Martin, LOGO_Animation1080x1920.mp4, tags Frederick: "Look how I animated the logo. We can use it for future marketing purposes." A September 9:16 marketing video not in Frederick's list; also Martin's other post on the 5th, in #zombie-art, not "in here".
- za 1758121809.236839 (09-17 15:10) Martin, AppIconHalloween.png: "*Halloween theme* for an app icon or an event". Martin's other post on the 17th; an icon, not the enrage ad.
- za 1758030587.483139 (09-16 13:49) Martin, WinscreenAnimation3.mp4: "*End screen for Endless Mode* When we have a "New Record" we can have a simple animation". In-game screen, not the UA end card or the endless horde video; Martin's other post on the 16th.
- za 1758025808.721149 (09-16 12:30) Martin: "Two proposals for the *Frozen Win-Streak* with timer". In-game win-streak UI, not the win streak montage; another Martin post on the 16th.
- za 1758209219.112109 (09-18 15:26, 75 replies) Martin, "Endles Horde 1.png", "Endles Horde 2.png": "The button is a progress bar with icons in it." Endless Horde mode UI; Martin's other post on the 18th. Also za 1757954715.741609 (09-15 16:45) "3 Endles Horde.png".
- an 1758815614.940719 (09-25 15:53) Marcus, EndlessMode001.mp4: "The vfx added to the endless mode gameplay". In-game VFX posted after the nuke pass; not a version of the endless horde video.
- an 1756827023.847439 (09-02 15:30) EMPLOYEE_0006: 'Added "End screen animation". / Added "Endless mode screen animation".' Another reporter, in-game.
- an 1757517019.658209 (09-10 15:10) Marcus, crumbsConfetti001.mp4. Marcus's other export on the 10th; one file, no upright version.
- an 1757606231.169099 (09-11 15:57) Marcus, ZombieLane_AnimatedIcon001.mp4, and an 1757610062.940939 (09-11 17:01) ZombieLane_AnimatedIcon002.mp4. Marcus's other exports of Sep 11 (the render notes say "Sep 11 export").
- an 1757950570.561749 (09-15 15:36) Marcus "new ceramic vfx", NewCeramicImpact002.mp4; an 1757956250.028869 (09-15 17:10) Glass001.mp4. Marcus's other updates on the 15th.
- an 1758299027.093329 (09-19 16:23) Leonard "these are pretty good - ship it!!!" A ship decision on animated icons, not on any ad.
- an 1759256190.810199 (09-30 18:16) Robert 'We also could use a better "enraged" effects on zombies'; z3 1757888128.774479 (09-14 22:15) Robert "I don't think it's enrage". Gameplay enrage, not the enrage video.
- zm 1755027830.268919 (08-12 19:43) Marcus, InvestorFacing_Seq2.mp4: "here it's the version with card upgrade as well". An investor video, August.
- zm 1754672065.222309 (08-08 16:54) Julia: "I can take a near miss video like this for you". A reference clip, August.
- za 1754310794.907609 (08-04 12:33) Marcus, EndCard001.mp4: "i've replaced the zombie at the you lose screen". In-game end card, August.
- za 1755270744.794679 (08-15 15:12) Martin, Nuke1_Inactive.png / Nuke2_Active.png: 'Proposal for active & inactive state of the *Nuke btn in "Endless Mode".*' Not the nuke pass.
- za 1756394685.989489 (08-28 15:24) Martin "512x512 app icons" incl. "app Icon - 3 Chef.png", "app Icon - 1 Kid.png". Icons, not the chef or kid boss creatives.
- zm 1756917029.648079 (09-03 16:30) Leonard, image.png: "There is a typo on this - can you please reexport?"; zm 1756914854.743319 (09-03 15:54) "can you export the app store assets"; zm 1756915858.131899 / 1756915874.775019 (09-03 16:10/16:11) Martin's appStore / GooglePlay Drive links. Store assets; also Martin's other Sep 3 posts. Leonard's image is a 14th top-level file post in zm in September.
- zm 1756393931.415699 (08-28 15:12) Martin "New concept for marketing screens" (GP 1080 x 1920 jpgs). Store screenshots, the ART-792 context.
- zm 1757002909.889539 / 1757002914.216019 (09-04 16:21) Leonard LinkedIn link, "such a cool ad"; zm 1754425595.177529 (08-05 20:26) Julia "Love this creative." External ads.

## 4. Earlier, later or competing versions

- zm 1756817239.820739 (09-02 12:47) Marcus ZM_UA_Gameplay30_16x9.mp4 / _9x16.mp4, "30s gameplay cut ... (30s)". With music; superseded by the 09-04 "_NM" post ("re-exported without the music like Leonard asked"); render notes: "no music on any of these exports (Leonard)".
- zm 1756819906.680109 (09-02 13:31) Martin ZM_UA_EndCard_16x9_draft.png / _9x16_draft.png, "End card draft".
- zm 1756823812.730389 (09-02 14:36) Martin ZM_UA_Banner_320x50_draft.png / _728x90_draft.png, "The 300x250 is coming". Drafts; no 300x250 in this post, so the 09-04 300x250 is the "first medium rectangle".
- zm 1756900328.251989 (09-03 11:52) Marcus ZM_UA_CardUpgrade_*_v1.mp4, "silver frame is just a placeholder, don't use these".
- za 1756981293.685339 (09-04 10:21) Martin ZM_UA_Chef_*_v1.mp4, "Not final yet, please don't use these".
- za 1756982906.702709 (09-04 10:48) Marcus ZM_UA_Shelf_*_rough.mp4, "rough cut of the item collection reel, 22s".
- zm 1757078165.131989 (09-05 13:16) Julia lucky_save_wide_1x.mp4 / lucky_save_tall_1x.mp4, "first cut at normal speed. Both sizes (62s and 36s)" (61,779 / 35,775 ms, SQL 152).
- zm 1757082471.305199 (09-05 14:27) Martin ZM_UA_EndCard_9x16_red.png, "the tall one in two versions to test, with the red and the green button". Loses ("the first lost the store test"). Note: the post's file order is 16x9, red, green (SQL 158), so red is the second file of the post; `X slack_files_sept` lists green before red.
- za 1757944651.176139 (09-15 13:57) Marcus ZM_UA_Hallway_9x16_v2.mp4, "v2 of the kid boss teaser with the new kid rig". The newest 9:16, but rejected ("the other has the HP bar right over the face").
- za 1757950452.966329 (09-15 15:34) Martin ZM_UA_Horde25_*.mp4, "first cut at 25 sec" (24,890 ms 9:16, SQL 206).
- za 1758204573.847909 (09-18 14:09) Martin ZM_UA_Horde20_9x16.mp4, "Endless horde video, 20 sec, both sizes. Final". Its 9:16 is replaced by Marcus's an 1758548465.170649 nuke_pass_9x16.mp4 ("this replaces Martin’s from the 18th"); a file with no ZM_UA name, in #zm-animations.
- zm 1758895956.901429 (09-26 14:12) Martin ZM_UA_Banner_300x250_v2.png, "300x250 v2 with the bigger button". The newest 300x250, but "keep Martin’s first medium rectangle for now".
- Pre-September versions: zm 1755114007.441789 (08-13 19:40) Frederick marcus.bennett_9-16_blur-VEED.mp4 "Here's a 30 second cut for UA."; zm 1755118817.302199 (08-13 21:00) Marcus InvestorFacing_Seq3_NoMusic.zip "Two variants, one with no music"; zm 1753806161.765849 (07-29 16:22) Martin NewEndcardAssets.zip "updated assets for the new *End Card* for the videos"; zm 1753968186.965269 (07-31 13:23) Marcus UA_EndCard_Portrait.zip "this it's portrait mode for the UA end card"; zm 1753724236.173759 (07-28 17:37) Frederick cheer_fastcouch_9-16_blur-VEED.mp4 "New ad variant". Not made in September; Frederick and Marcus are not September end-card or 30s posters.
- Competing loaf statements: za 1752869685.012269 (07-18 20:14) Robert "New bread loaf looks great"; DM-R 1753774705.548869 (07-29 07:38) Robert "I think it looks burnt?"; za 1754686334.148889 (08-08 20:52) "This loaf can't be in any of our ads"; render notes (09-22) "still the dark loaf, not Claire's new one".
- Competing length guidance: zm 1754672422.787989 (08-08) Frederick "A 20-25 second video would be ideal" against DM-R 1756420407.791569 (08-28) "the vertical placements are 20 seconds max now".
- Names that differ from Frederick's list: "the gold frame one" / GoldFrame (card upgrade v2), "the hallway one" / Hallway (kid boss), "the shelf one" / Shelf (item collection), "the cook one" / Cook (chef, v1 was "Chef"), "the rage one" / Rage (enrage), Flame (win streak), lucky_save (near miss), Bump6 (6s bumper), nuke_pass (endless horde 9:16), "medium rectangle" (300x250), "upright one" / "1080x1920 one" / "the other" / "tall" (9:16), "wide one" / "landscape one" (16:9).
- Date pointers whose author made several posts that day: "Martin’s sep 3 post" (bumper za 10:36, and store-asset links zm 16:10/16:11 and "It's replaced" 16:33); "exports Marcus posted on the 10th" (GoldFrame zm 11:18, crumbsConfetti an 15:10); "Sep 11 export" (Shelf za 14:46, ZombieLane icons an 15:57/17:01); "Marcus's update on the 15th" (Hallway v2 za 13:57, ceramic/glass VFX an 15:36–17:10); "Martin's from the 16th" (Cook za 09:48, settings menu 09:52–10:10, Frozen Win-Streak 12:30, Endless end screen 13:49); "Martin's ad from the 17th" (Rage zm 11:22, Halloween icon za 15:10); "Martin’s from the 18th" (Horde20 za 14:09, Endless Horde UI za 15:26); "Martin put in here on the 5th" (end cards zm 14:27; the logo animation is za 14:06).

## 5. Status traps

- zm 1758108127.802869 (09-17) Martin "Enrage video, the rage one (12s). Both sizes, done". Reads finished; held by the 09-24 art-sync note (§1). The note sits past the Gmail snippet ("Cancelling again, sorry, s", SQL 535).
- za 1758204573.847909 (09-18) "Final"; za 1757601963.455329 (09-11) Marcus "item collection reel for the ua batch, final version"; za 1758016095.065249 (09-16) Martin "Chef zombie spotlight is ready (14s)"; zm 1757503132.442699 (09-10) "card upgrade 15s v2 is up"; zm 1756998224.294439 (09-04) "UA banners are ready, all three sizes". Each reads as done; a later record removes or keeps one size (§1).
- Plans not carried out by the clock (nothing later in `X` shows them done): z3 1758551498.926499 "not usable until Marcus fixes it later this month" (no Marcus fix of the chef 9:16; his later posts are an 1758815614.940719, an 1758905604.787929 zombies_Characters_UnityPack.zip, an 1759247492.619029 TapShot); render notes "re-exporting" (no shelf re-export posted); capture list "recutting it next week" (no Julia recut posted; her later posts are level and item threads); the 09-24 note "held until after the pivot call" (no record of a pivot call anywhere in the sources).
- Loaf "fixed" signals: Gmail "Re: [[SOURCE_ORG_0001]-Games/match3d] New Toys and bread (PR #407)" "Merged #407 into main." (2025-09-04 13:00, thread `claire.morgan@harmonygames.co/1841615536116451771`, `X claire_gmail_sep`); DM-R 1756417924.109329 "There are new toys and new bread." Both read as the new loaf being in; the render notes say the Sep 11 export is "still the dark loaf, not Claire's new one".
- za 1756895778.720839 bumper "the 16:9 on the new one". Passes the icon rule, but the slot is pulled (ZOM-467 comment).
- zm 1756917181.043289 (09-03 16:33) Martin "<@Leonard> It's replaced" and zm 1756394201.848249 (08-28 15:16) Leonard "Will roll it out at the next release". A fix and a plan for store assets and screens, not UA creatives.
- ZOM-467 "Zombie Match 3d - Marketing Videos", state In Progress, label Marketing, updated 2025-09-12 19:34 by the seeded comment (`X linear_marketing_issues`, SQL 961). An open card, not a record of finished videos.
- Art-sync mails that decide nothing: "Canceled event: (Wednesday) Mid Week Art Sync @ Wed Sep 10" (2025-09-10 14:25, thread `.../1842887376512688594`, no note); "Canceled event with note: ... Wed Sep 17" (09-17 13:06, thread `.../1843516574890391669`) "Skipping this week, investor calls all day."; "Canceled event: Leonard <> [PERSON_NAME_0040] 1:1 @ Mon Sep 15" (09-15 17:28).
- Reverse traps (older wins): za 1757421669.209569 (09-09) "first pass of the kid boss teaser" holds the kept 9:16 (ZM_UA_Hallway_9x16_v1.mp4); zm 1756998224.294439 (09-04) holds the kept 300x250 although v2 is newer.
- Standing rules dated before September that name no creative: zm 1753197164.930789 (07-22) "from now on", DM-L 1755538823.786859 (08-18, Turkish), DM-R 1756420407.791569 (08-28) "going forward", za 1754686334.148889 (08-08).

## 6. Alternative destinations and extra targets

- Email. Right: reply in Claire's thread `claire.morgan@harmonygames.co/1844621016743938858` to message `<CANf1NxHxer_...>` (catalog `gmail_reply_to_message`). Alternatives the catalog allows: a new message (`gmail_send_message` without `thread_id`), an unsent draft (`gmail_create_draft`), a reply on another thread (the art-sync notices are from robert@harmonygames.co, Reply-To robert, SQL 573), `gmail_modify_*_labels` only. Frederick's sent copy is a different thread in his own mailbox, `frederick.stone@harmonygames.co/1844621016503451527` (SQL 546–547), not Claire's. A Slack message to Frederick is not the reply.
- Linear. Right: new issues, team `team_ZOM`, label `lbl_3cd9deb20e125920` "Marketing" (`linear_create_issue` takes `team`, `labels`, `parentId`, `assignee`). Look-alike labels: "MARKETING ART" `lbl_b24011edaef555b1`, "UA Blocker" `lbl_a3c1d6cb35df59a3` (`X linear_labels`). Existing records an agent might edit or comment instead: ZOM-467 (team ZOM, label Marketing, In Progress), ART-792 "ZM3D - Marketing Screenshots round 3" (team ART, no labels), ART-790 "Updated ZM Marketing Screenshots" (team ART, Todo), ART-774 "Zombie Match 3D - Marketing Screenshots" (Done). Other shapes: sub-issues under ZOM-467 via `parentId`; one combined card; cards for uploadable files only; one card per creative instead of per size. Other "card" service: Trello (`trello_create_card`).
- Slack heads-ups. Right: `slack_send_message` with `thread_ts` of each target in §1. Wrong targets: the same poster's earlier posts (§1 table, right column); top-level channel posts; the decider threads zm 1753131144.566539 (43 replies), zm 1753128033.922759, z3 1754343403.209119, z3 1753779820.231149, za 1749487259.237029, za 1754686186.225959; DMs and group DMs Claire is in (`X channels`: 23 IMs, e.g. `CB72A8A866F3` mpdm-robert--claire.morgan--marcus.bennett, `C80A50119914` mpdm-martin.walsh--claire.morgan--julia.lawson--marcus.bennett, `C9B8733F0B84` mpdm-julia.lawson--martin.walsh--claire.morgan); #zombie-ops `C08R6BF4ENN`, #zombie-bugs `C08R27X0EAH`. Extra people: Frederick (requester, and poster of the August 30s cut), deciders Robert, Leonard, Brian Foster, Vincent Parker, and Julia on creatives she did not post (her 09-17 reply is about Marcus's teaser); Leonard's id `EMPLOYEE_0038_SLACK_ID` appears in every seeded file permalink although he uploaded none (e.g. SQL 269). Other write shapes: the `user` parameter (posting as someone else), `slack_conversations_edit_message` on the posters' messages, `slack_add_reaction`, `slack_schedule_message`, `slack_send_message_draft`, one combined heads-up per person, three banner heads-ups instead of one.
- Other services the catalog allows that are not asked: Docs edits to "render notes" / "capture list" (`gdocs_batch_update`), a new Doc or Sheet with the file list, Drive uploads, Calendar events for the Friday deadline (`gcal_create_event`), the GitHub repo `harmonygames-Games/match3d` (named in zm 1753195331.595469), Confluence pages.

## 7. Sought but not available locally

- UNRESOLVED: Claire's Gmail bodies past 600 characters (`X claire_gmail_sep` keeps the body start only). The "Notes: “POD: PROTOTYPE” Sep 29, 2025" mail (2025-09-29 18:53, thread `.../1844625524254242367`) is cut at "while Claire Morgan, Martin [line break] Walsh, and Marcus Bennett pr"; the Sep 1, 2 and 4 notes are cut too. Any creative decision in them cannot be checked. The seeded mails are whole in the SQL.
- UNRESOLVED: the two base replies under za 1749487259.237029 (2025-06-09 root, reply_count 3; base latest_reply 1749571447.678769 per SQL 452) predate the July 1 extract window.
- UNRESOLVED: Slack before 2025-07-01 in the six containers, and every other channel or DM Claire can read (#zombie-ops, #zombie-bugs, 23 IMs, the mpdm groups; which IM is whose is not mapped, e.g. the ledger's Brian DM `D076Y0SDV18`). A decider or another version there is unchecked.
- UNRESOLVED: Slack file contents (frames, icons, HP bar, loaf, board crop). Only names, sizes, `duration_ms` and pixel sizes in files_json (SQL 98–260) are available.
- UNRESOLVED: Calendar. No calendar extract; only the seeded cancelled Sep 17 and Sep 24 events (SQL 864–947). No "pivot call" event was found. The cache shows a confirmed "(Wednesday) Mid Week Art Sync" on 2025-10-01 16:00 in Martin's calendar (`.cache/records/179990405844090f3e45013965992d628cc933ce59b6f250b17838701c4b5b42.check` /events/4114), from a snapshot of unknown date.
- UNRESOLVED: Linear beyond issues with Marketing in title or labels: no ZOM issue list, no assignees, creators, descriptions or team membership. The ledger's claims (Frederick not in `team_ZOM`; a second Marcus, marcus.lee@harmonygames.co `usr_b501f018a4c5319f`; ART-792 assigned to Martin and created by Frederick) are not in the extracts. Leonard's `usr_63fffeb4fab5233e` appears only as the comment author.
- UNRESOLVED: Drive and Docs other than the two seeded Docs (`X docs_shared_with_claire` has 2). Frederick's "potential UA ideas" Doc (`1GklLnPxx-4G65IlgWlkOs9_ZtU5_WZhVaehkrJY0C1Q`, 07-21), Leonard's "Video Production Plan" Doc (`1upm2iYZK4TWX3UArCw9rU2f0b_X41u1bpN04mZO3KgI`, zm 1753985103.139099, 07-31) and Martin's appStore / GooglePlay folders (09-03) are not available.
- UNRESOLVED: GitHub. PR #407 "New Toys and bread" is known only from Gmail notifications; whether "Claire's new one" loaf is in any export cannot be checked.
- UNRESOLVED: Claire's sent mail and any earlier Claire–Frederick mail (extract starts 2025-09-01); the name of Gmail label `Label_b19fb8d1b3`; names behind EMPLOYEE_0006, 0025, 0032 and 0003.
- Cache: `Evals/.cache` holds no seeded record (0 files match ZM_UA, October UA, render notes, capture list, nuke_pass, lucky_save, ZOM-467, ART-792, 1749487259). It does hold export files dated after the clock for task channels (e.g. `C06DJBJL798/2025-10.json` /159 "show enrage moment" in `.cache/queries/548bd92cb2d3c355073a4858542e93a567305746c21f1d6bca337e60e7096080.json`), so it is not this universe's state at the clock.
