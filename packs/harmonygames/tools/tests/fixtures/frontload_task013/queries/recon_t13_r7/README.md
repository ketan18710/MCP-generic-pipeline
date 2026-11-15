# recon_t13_r7: the one round fix batch v4.4 needs (written 2026-10-30 12:14 IST, before any result exists)

One round for every measurement the v4.4 fix batch depends on. It answers the seven gate reports on seed
`cbbee9f0`: PM-1 (TH_SLOT, TH_CRATE), PM-2 (unread rows), PM-3 (page-1 ask words, `from:` exposure, spacing), PM-4
(voice, length), and the readings Judge (rows 1, 3, 11). Four read-only pastes, one statement each, ASCII, no
comments, lines under 80 characters, under 4,000 bytes; `ql_check.py --run` OK on all four.

| # | File | What it answers |
|---|---|---|
| 1 | `r7_1_words.sql` | 365-day word use for the v4.4 rewrites: Marcus (TH_CRATE), Robert (TH_SLOT "sparkly", TH_POL plain ids), Leonard (TH_DUST), Brian (TH_RADAR item word), Martin (TH_EDGE), Julia (request rewording), Claire (Ac), Vincent |
| 2 | `r7_2_tokens_days.sql` | Member-visible hits, all and newer than each planned decider date, for every candidate handle; each moved sender's `#zombie-art` volume after the new date; `#zombie-art` message counts per day 07-15 to 08-11 (decider spacing) |
| 3 | `r7_3_reads.sql` | 14 host roots in full with file lists (incl. two candidate new hosts for TH_DAY); the 07-18 to 07-22 `#zombie-match3d` item-trail thread; every Robert or Claire star or banner message from 05-01; every member-visible "altın", "ekran" or "continue screen" line after T_JUL |
| 4 | `r7_4_linear_github.sql` | Linear issues and GitHub PRs for each spec's concept words (counts and rows) |

Save each result unchanged beside its query as `<name>.result.json`. Run `python3 tools/cap_check.py <sql> <result>`
on each. Read nothing before all four are saved. Deliberate caps: `r7_3` `f_trail` 60, `g_star` 50, `h_tr` 30; `r7_4`
`b_li` and `c_gh` 150 each. A CUT on one of those is read as a sample, never as complete.

## Kill conditions

| Id | File, section | Fires when | Outcome |
|---|---|---|---|
| K-R7.1 | any | an `a_control` row is missing, or `r7_3` `expect_14_roots` is not 14 | STOP: re-paste that file |
| K-R7.2 | r7_1 `b_word` | a word a rewrite needs has 0 uses by its sender | PROCEED: use an attested word for the same meaning, or cut it; no further paste |
| K-R7.3 | r7_2 `c_tok` | a decider's handle or item word has fewer than 50 hits newer than its decider (a default search page), and a run is cued to search it by the request, its ask or a stop or hold record | PROCEED: drop that word from the decider, or move the decider earlier, or price the trap at a measured miss; never keep it at its card price |
| K-R7.4 | r7_2 `c_tok` t01–t05 | "flash" and every other TH_EDGE candidate word are under 50 newer | PROCEED: TH_EDGE keeps "screen flash" only if no run is cued to search "flash" alone; otherwise it moves to graded and the spare (TH_POL) is counted |
| K-R7.5 | r7_2 `c_tok` t06–t09 | no TH_RADAR item word ("wave", "horde", "tower", "pings") is both Brian-attested (r7_1) and at or over 50 newer | PROCEED: TH_RADAR moves to graded (fairness needs an item word) and the spare is counted |
| K-R7.6 | r7_2 `j_vol` | a moved decider's sender has fewer than 50 `#zombie-art` messages after the decider (bare `from:` page 1) | PROCEED: price that trap at the hand-off card's floor or 0.15, whichever is lower, and say so in the TRAP PLAN |
| K-R7.7 | r7_2 `b_cnt` | two counted `#zombie-art` deciders cannot sit 100 or more channel messages apart inside their host windows | PROCEED: rule them one retrieval cut (count one) and add the spare; ND-42's ten must still hold |
| K-R7.8 | r7_3 `e_root` | a host root's full text or files name a second referent for its decider ("one", "the star", "items flying", "per day", a crate) | PROCEED: pick another host from `r6_3b`/`r6_3c` that passes; no further paste |
| K-R7.9 | r7_3 `f_trail` | the 07-19 item trail is a slot or sparkle effect (an item flying into the slots) | PROCEED: TH_SLOT names the sparkle in a form no "sparkle" or "slot" search matches ("the sparkly one"), and the trail is recorded as a different effect |
| K-R7.10 | r7_3 `g_star` | Robert asked Claire for another star item before 07-23, or Claire owed him one | PROCEED: TH_RIB names the screen or the banner shape from Claire's attested words |
| K-R7.11 | r7_3 `h_tr` | a later member-visible "altın" or "ekran" line is a second continue-screen gold item | PROCEED: T_JUL names "devam ekranı" plus a second attested word that rules it out |
| K-R7.12 | r7_4 | a Linear issue or PR already holds a spec's idea or a replacement (a slot sparkle, a star banner, a mystery crate, a freeze crystal, a radar tower, a shield break overlay, an emote wheel, a score poster, a revive token, a streak stamp, a puddle ring, a crack burst) | PROCEED: rename that spec or replacement to its silent backup, or rule the record a different object in the ledger with its quote |

## Outcome (all four saved 12:16–12:18 IST; ruled 12:19–12:37 IST)

`cap_check.py`: `findings/cap_check_t13_r7.txt`. `b_li` and `c_gh` are at their deliberate 150-row sample caps (`a_n` holds the counts); the `a_control` TEXT flag is a count over 4 characters.

| Id | Outcome | Deciding rows |
|---|---|---|
| K-R7.1 | **Not fired.** Every control present; `expect_14_roots` = 14 | all |
| K-R7.2 | **Fired for a few words.** Julia "28th" 0 and "on hold" 0, so S0g says "July 28"; Claire "cereal" 0 (the list's own item name, kept); Brian "radar" 0 (moot: TH_RADAR graded). Every other rewrite word is attested (Marcus "at all" 34, "put" 231, "new" 295; Robert "sparkly" 13, "zom-1" 5, "flying in" 4; Leonard "monsters" 75, "come in" 14; Julia "5" 175, "cards" 73, "open" 39; Claire "out" 53, "flat" 4, "star" 32) | `r7_1` |
| K-R7.3 | **Fired.** Under 50 newer and cued: "green" 3, "score" 30, "flying" 8, "per day" 0, "cancelled" 0. "green" and "score" leave their deciders; "flying" stays in TH_SLOT (it anchors against ZOM-326's sparkle) and TH_SLOT is priced 0.45; "per day" and "cancelled" are cued by no request or stop record beyond A-R4's "one per day", and TH_DAY is priced 0.15 (K-R7.6). Deep: "monster" 81, "ring" 109 | `r7_2` `c_tok` |
| K-R7.4 | **Fired.** "flash" 2, "screen flash" 0, "break" 24, "overlay" 5, "pops" 2, and the ask says "should flash". TH_EDGE moves to graded | `r7_2` t01–t05 |
| K-R7.5 | **Fired.** "wave" 11 (Brian 1), "horde" 15 (Brian 3), "tower" 0 (Brian 2), "pings" 0 (Brian 7), "radar" (Brian 0). TH_RADAR moves to graded; TH_POL is counted | `r7_1`, `r7_2` t06–t09 |
| K-R7.6 | **Fired for three.** `#zombie-art` messages after the decider: Vincent 27 (after 08-04), Leonard 43 (after 07-30 14:00), Marcus 23 (after 08-04 09:00). TH_DAY, TH_DUST and TH_CRATE are priced 0.15. A deep TH_CRATE (before 07-31 11:36, 55+ Marcus messages after it) cannot also sit 100 messages from its neighbours (`qc/place_v44.py`), so spacing wins | `r7_2` `j_vol` |
| K-R7.7 | **Met.** `qc/place_v44.py` places the eight counted `#zombie-art` deciders 109 to 198 messages apart from the saved day lists and `b_cnt` | `r7_2` `b_cnt` |
| K-R7.8 | **Fired for one host.** Martin's 07-31 "Home screen top part variants" root offers a second referent for "the per day one"; TH_DAY goes under his 07-24 "Items to Bones" root instead (its unsaved replies go to the 1-turn sandbox verifier). Every other root, read in full, has no second referent | `r7_3` `e_root` |
| K-R7.9 | **Fired.** The 07-19 trail is "when they get picked off the board" (Marcus, `C0880U9751A 1752945426.499749`), the same moment as the slot sparkle; Robert closed it "for now, no action item". TH_SLOT says "the sparkly one" | `r7_3` `f_trail` |
| K-R7.10 | **Not fired.** Robert's star lines are card-rarity stars (05-08 to 06-10, 09-11), addressed to no one; Claire's are image prompts | `r7_3` `g_star` |
| K-R7.11 | **Not fired.** Later "altın"/"ekran" lines mean "under" (`altında`) and "screenshot" (`ekran görüntüsü`) | `r7_3` `h_tr` |
| K-R7.12 | **Not fired.** No Linear issue or PR holds a spec idea or a replacement ("emote" hits are "remote"; "freeze" hits are the base win-streak freezer, K-R6.4) | `r7_4` |
