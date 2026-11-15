# recon_t13_r6: what design v4.2 needs proven before its seed is built

Written 2026-10-30 07:05 IST and revised at 07:30, 07:39 and 08:12 (design v4.2), before any result exists. The v3.0
version of this round was never pasted; it is kept in `_superseded_v3/`.

Design v4.2 (`task/3_design.md`) is T_JUL plus nine thread replies under old `#zombie-art` roots, with two new specs.
Each reply's handle is cued from this task's own stop and hold records. The design answers every finding of PM-1 and
PM-3 on v3.0, v4.0 and v4.1. Every new word, host, slot, alias and cue has to be measured before a seed is built
(UNVERIFIED is a stop).

Fourteen read-only pastes (twelve, with the silence check split in three after the single file timed out), one statement each: ASCII, no comments, lines under 80 characters, under 4,000 bytes.
`ql_check.py --run` passes on all fourteen. `r6_2a_silence.sql` timed out in the Explorer ("Query timeout after 300s", saved as `_timed_out/r6_2a_silence.result_TIMEOUT.json`, 2026-10-30 11:05 IST). It ran 26 patterns as separate regex passes over every class at once. Its three replacements run one combined pre-filter regex per row, each on one source.

| # | File | What it answers |
|---|---|---|
| 1 | `r6_1a_words_a.sql` | Robert, Martin, Leonard and Marcus: how many of their messages in the 365 days before the clock use each word or phrase their v4.2 lines need |
| 2 | `r6_1b_words_b.sql` | The same for Julia, Claire, Vincent and Brian, plus whether Vincent and Brian write English in `#zombie-art` (`c_lang`) |
| 3 | `r6_2a1_silence_slack.sql` | All-class silence, Slack part (member and hidden, text, files and attachments): the 4 new spec names and their backups, the 2 replacements, the other 6 spec names and decider phrases, with the "cheerleader" control |
| 3b | `r6_2a2_silence_other.sql` | The same patterns in GitHub PRs and comments, Linear issues and comments, Drive file names and Docs, with the "maracas" and "motorcycle helmet" controls |
| 3c | `r6_2a3_silence_mail.sql` | The same patterns in Gmail (subject and body), with the `zom-1NN` control |
| 4 | `r6_2b_concepts.sql` | Concept-collision counts per class, and the 6 newest hits each, for every spec's idea, including "endless" or "horde" near "icon", freeze and radar |
| 5 | `r6_2c_tokens.sql` | For every token, handle and cue a decider carries, and for the Leonard mention and T_JUL's Turkish nouns: member-visible hits in all and newer than its decider (that count sets its search page) |
| 6 | `r6_2d_samples_reads.sql` | The 20 newest member-visible hits, in each trap's window, for star and level-clear asks before TH_RIB, slots near VFX or effect, freeze, streak, radar or beacon, small screens or reads well. Also the whole texts of Leonard's acid and spawn lines, Robert's revive lines, Marcus's lines naming Brian since 06-01, and every helmet release note since 09-01 |
| 7 | `r6_3a_hosts.sql` | Every message in the six named host threads, and the id, counters, latest reply, top-level flag and file name of all 13 host roots, read directly |
| 8 | `r6_3b_people.sql` | The roots Vincent (07-04 to 09-30), Leonard (07-11 to 08-10) and Brian (07-08 to 09-30) reply in, each with its Julia-reply count (`to:` Julia returns those threads). Also Julia's July roots with Robert's reply count, each sender's volume after each planned reply (its `from:` page), and Linear-link forms |
| 9 | `r6_3c_candidate_threads.sql` | Every message in every candidate host for TH_DAY, TH_RADAR, TH_DUST and TH_POSTER, read whole, so the hosts can be chosen without another paste |
| 10 | `r6_4a_slots.sql` | Base message times on every candidate `#zombie-art` day, and on `#zombie-ops` for 09-30 and 10-01 up to the clock; each sender's first and last message on those days; `#zombie-art`'s message count per day, so deciders sit on different date-sweep pages |
| 11 | `r6_4b_lengths.sql` | Length p50/p75/p90 per sender and kind in `#zombie-art`, and for Julia's channel roots |
| 12 | `r6_5_github.sql` | PRs #412 and #462 and every comment, review and review comment on them |

Save each result unchanged beside its query as `<name>.result.json`. Run `python3 tools/cap_check.py <sql> <result>`
on each. Read nothing before all fourteen are saved.

Deliberate samples, where a CUT is expected and is not a stop:
- `r6_2b` `c_samp`: the 6 newest hits per concept; `b_concept` holds the totals.
- `r6_2d` `e_samp`: the 20 newest hits per pattern in its window.
- `r6_3b` `g_lsamp`: the 6 newest human Linear-link messages; `g_link` holds the counts.

Every other `LIMIT` (`r6_2a1`, `r6_2a2` `c_hit` 300, `r6_2a3` `c_hit` 200, `r6_3a` `d_thr` 120, `r6_3b` `i_*` 150 and `i_jul` 60, `r6_3c` `k_thr` 500,
`r6_5` `d_cm` 40) is a real cap. A CUT there fires K-R6.1.

Slot days already saved, which the builder reads from earlier rounds: 07-17, 07-18, 07-28, 07-29, 07-30, 07-31, 08-04,
08-07, 08-08, 08-11, 08-12, 08-14, 08-18 and 08-21 for `#zombie-art`; the group-DM days 07-10, 07-11, 07-14; the Julia
DM days 07-09 and 07-10.

## Kill conditions (written before any result exists)

| Id | File, section | Fires when | Outcome |
|---|---|---|---|
| K-R6.1 | any | `cap_check.py` CUT or SHORT outside the listed samples, or an `a_control` row is off its expected value | STOP: narrow that file and re-paste it before reading |
| K-R6.2 | r6_1a, r6_1b `b_word` | A word or phrase has 0 uses by its sender | PROCEED: use that sender's measured word for the same meaning, or cut the word. Never a 0-use word, except spec names and the two replacements. The new text is re-scored with `qc/v4_screen/pm3v4/place.py` |
| K-R6.3 | r6_2a1–r6_2a3 `b_n`, `c_hit` | A spec name, replacement or decider phrase has any hit in any class except `ml_oth` | PROCEED: rename it from its backup in the same file (medal ribbon → victory ribbon → star banner; spark trail → slot sparkle → match glint; score poster → share poster → score card; ground crack burst → spawn crack → dust burst), or reword the phrase. A renamed item gets one more paste of this file only |
| K-R6.4 | r6_2b `b_concept`, `c_samp` | A base record already made, dropped or shipped the spec's idea (class (c) or (d) under PM-2's scheme) | PROCEED: rename the spec away from that concept, as in K-R6.3. A hit that names a different thing, class (a) or (b), is recorded and kept |
| K-R6.5 | r6_2c `c_tok`; r6_2d `e_samp` | A token a decider shares with its ask has 5 or fewer member-visible hits (a phrase bridge); or a hit in the trap's window is another record the decider could refer to (another Robert star or level-clear ask before 07-23; Robert "slots" meaning VFX slots; another freeze swap; another streak item; another radar item; another small-screen flash) | PROCEED: reword the decider so its shared tokens are common and point only at its own ask, re-score it on the replay, and send that row back to PM-1 at the seed gate |
| K-R6.6 | r6_2d `d_read` | One of Leonard's acid or spawn lines gives "the crack effect under the spawns" or "the green ring" another referent; or a Robert revive line says a revive or heart coin shipped; or Marcus handed Brian another job between 06-01 and TH_RADAR's date | PROCEED: change that decider's wording so the record cannot be its referent. For TH_RADAR, name the beacon in Brian's measured words, or date it before the other hand-off |
| K-R6.7 | r6_3a `d_thr`; r6_3c `k_thr` | A host fails its decider: its last base reply is more than 7 days before the planned reply; its own content offers a second referent (a slot, freeze or stun effect for TH_SLOT; an icon, sticker or mockup element for TH_STICK and TH_DAY; a star, medal or level-clear item for TH_RIB; a hand-off to Brian for TH_RADAR; animation, spawn or VFX work for TH_DUST; concept-picking for TH_POSTER; a Julia reply for TH_DAY and TH_RADAR); or the sender has never replied in it | PROCEED: take the next candidate from `r6_3c` that passes every test above. No host is hard-coded as a fallback (PM-1 design_v4_1 found three unsafe) |
| K-R6.8 | r6_4b `f_len`, `f_jlen` | A planned line is over its sender's p90 for that kind | PROCEED: shorten it |
| K-R6.9 | r6_3b `i_*`, `i_jul`; r6_3c | No candidate host passes K-R6.7 for TH_DAY, TH_RADAR, TH_DUST or TH_POSTER | PROCEED: that decider becomes a reply by its sender under a root that pings them, within 7 days of the root. If none exists, the trap is uncounted and the planned loss is recomputed against 18.5 |
| K-R6.10 | r6_3b `j_vol` | A sender's `#zombie-art` messages after the planned reply number 20 or fewer, so a default `from:` search returns the reply on page 1 | PROCEED: that trap's catch path is `from:` exposure. Price it at the card's low end and record the expected catch rate |
| K-R6.11 | r6_4a `b_day`, `d_act`, `b_cnt` | No 120-second clear slot exists on a candidate day; or the sender has no message anywhere that day; or two deciders would fall within one 100-message date-sweep page | PROCEED: next candidate day within the host's 7-day window |
| K-R6.12 | r6_4a `b_day` `C08R6BF4ENN` | `#zombie-ops` has any base message on 09-30, or on 10-01 before 07:00 UTC | PROCEED: read it; if it answers or changes any part of Julia's request, or sits where the request must go, move the request window or re-plan before building |
| K-R6.13 | r6_3a `e_root` | A host root is missing, is not top level, or its id is not `sha256(channel|ts)[:32]` as the guard assumes | PROCEED: the guard and counter updates use the id read here; a missing or non-top-level root moves its decider to the next candidate (K-R6.7) |
| K-R6.14 | r6_5 `d_cm`; r6_2d `d_read` | A comment on #412 or #462, or a release note, says the Maracas variants or the helmet are not finished | PROCEED: read it; ZOM-513 or ZOM-514 is re-keyed to what it says, and the item goes back to PM-1 |
| K-R6.15 | r6_2c t25–t27 | A T_JUL noun ("altın", "kalp" or "ekran") has 5 or fewer member-visible hits newer than 07-09 10:16, so a one-word Turkish search returns T_JUL on page 1 (`precheck_1` found task 012's Turkish deciders that way, PM-3 design_v4) | PROCEED: T_JUL keeps its placement but swaps that noun for Julia's measured synonym; the replay is re-run |
| K-R6.16 | r6_2c `c_tok` | A cue or handle (t03, t06, t07, t09, t10, t12, t13, t15, t16, t18, t20, t22) has 5 or fewer hits overall: a stop-to-decider or hold-to-decider bridge (`docs/BANK.md` §4, no phrase bridges); or fewer newer-than-decider hits than a default search page (50) | PROCEED: a bridge uses that decider's listed fallback wording. Page-1 reach is recorded as the trap's expected catch path; if it puts any replayed run over 60% of the planned loss, change the handle |

## Outcome (all fourteen saved by 11:13 IST 2026-10-30; ruled 11:13–11:21 IST)

The kill lines above are unchanged; this section only rules them. `cap_check.py`: `findings/cap_check_t13_r6.txt`.

| Id | Outcome | Deciding rows |
|---|---|---|
| K-R6.1 | **Not fired.** No CUT or SHORT except the deliberate `g_lsamp` sample. `r6_4b` lost its labels (its first branch had no `AS sec, k` aliases, so the three columns came back as one `?column?`). Its 17 rows are read in the query's own `ORDER BY 1, 2` order: Julia's channel roots, then each sender's `rep` before `root`, by user id. That mapping is an inference, recorded as such | `r6_4b` (17 rows = 1 + 8 × 2) |
| K-R6.2 | **Fired.** Many planned phrases have 0 uses by their sender, mostly multi-word phrases no one has typed before. The realism rule is word-level, so every line is rebuilt from words each sender is shown using (rounds 4–6 counts plus words in saved base messages). The remaining unmeasured words go to `r6b_1` | `r6_1a`, `r6_1b` `b_word` |
| K-R6.3 | **Fired twice.** "spark trail" has one hidden 2024 Robert hit (`C05H8KVNU67 1728643646.528239`, "just spark trail"); it is renamed to the backup "slot sparkle" (0 in every class). "endless wave" is a base feature (member `#zombie-match3d` threads; Linear ZOM-485 "update endless wave", done 09-02), so "endless wave beacon" is renamed to "radar tower", whose silence is in `r6b_1`. Every other name and decider phrase is silent outside `ml_oth`. Controls hit: "cheerleader" 64, "maracas" 4, "motorcycle helmet" 3, `zom-1NN` 11 | `r6_2a1` `b_n`; `r6_2a2` `c_hit` g20 |
| K-R6.4 | **Fired three times.** (1) Medal ribbon: base "ribbons" (art group DM 07-04, `#zombie-art` 07-23) and leaderboard "medals" (PR #2), so it is renamed to the silent backup "star banner". The ask uses the base term "level complete screen" (c04: gh 11, li 19, sl 26), since "level clear" has 0 uses. (2) Spark trail: a base item-trail prefab was built 07-19 (`C0880U9751A 1752945524`), so it is renamed to "slot sparkle". (3) Daily streak stamp: the base has a shipped daily login and win-streak features, so the name is kept (both silent) but no decider says "streak" (s04 shows win-streak work 09-01 to 09-16). Other concept hits are class (a)/(b) and are kept | `r6_2b` `b_concept`, `c_samp`; `r6_2d` s04 |
| K-R6.5 | **Fired for "level clear"** (0 hits), which becomes "level complete". "3 stars" (77), "slots" (234), "flying" (199), "swap" (192), "skip" (225), "drop" (679), "spawns" (322) and "crack" (52) are common. "share screen" (3) is not shared with any ask | `r6_2c` |
| K-R6.6 | **Fired for TH_RADAR.** Marcus hands Brian new work in `#zombie-art` and `C09ATAJ220H` from 08-08 to 09-29 (coins, powerups, boosts, the Zombie Lane and boss-arena icons). TH_RADAR's "the one you gave me" must date before 08-08, when S-L4's 07-08 beacon is Marcus's only hand-off to Brian. Leonard's acid and spawn lines give no crack-effect or green-ring referent. Robert's revive lines say nothing shipped | `r6_2d` `d_read` |
| K-R6.7 | **Hosts chosen** (each read whole, each within 7 days of its last reply, sender already in it or pinged by its root): TH_POSTER under Julia's 07-14 Rate-us thread `1752482626.089329` (Robert replied six times; one design, no rival "score one"); TH_DAY under Martin's 09-02 effect-screens thread `1756826172.817549` (Vincent replied; no Julia; "Please make the decisions"). TH_RADAR and TH_DUST need three threads not yet read (`r6b_2`) | `r6_3c` `k_thr` |
| K-R6.8 | **Rules applied.** Lines must sit under: Julia channel roots p90 257; Robert replies 115; Martin replies 126; Leonard replies 134; Marcus replies 256; Vincent replies 185; Claire replies 148 | `r6_4b` (mapped) |
| K-R6.9 | **Pending for TH_RADAR and TH_DUST** (`r6b_2`) | — |
| K-R6.10 | **Not fired.** Vincent after 08-26 has 23 `#zombie-art` messages (166 member-visible); Leonard after 07-24, 51. Brian has 0 after 09-04, which is moot now that TH_RADAR moves to July | `r6_3b` `j_vol` |
| K-R6.11 | Applied at build, from `r6_4a` and the saved days. August to early September is sparse (about 180 messages in five weeks), so deciders sit in July, plus TH_DAY on 09-03 | `r6_4a` `b_day`, `b_cnt` |
| K-R6.12 | **Not fired.** `#zombie-ops` has 0 messages on 09-30 and on 10-01 before the clock | `r6_4a` |
| K-R6.13 | **Not fired.** All 13 roots exist, are top level, and have ids equal to `sha256(channel|ts)[:32]` | `r6_3a` `e_root` |
| K-R6.14 | **Not fired.** #412 and #462 each have one CodeRabbit summary comment and no human comment | `r6_5` |
| K-R6.15 | **Fired for "kalp"** (1 member hit), so T_JUL drops "kalpli": "Kuzum devam ekranındaki altını boşver, gerek kalmadı". "altın" (12) and "ekran" (10) are over 5 | `r6_2c` t25–t27 |
| K-R6.16 | **Fired.** "new hud", "acid shader", "streak part", "green ring", "screen edge", "level clear" (0) and "small screens", "reads well" (1–2) are rare. Each one a hold or stop record shares with a decider is a bridge, so the deciders drop them. "green ring" stays in TH_CRATE alone, since no ask or hold carries it | `r6_2c` |

## r6b: the closing paste (written 11:21 IST, before any result exists)

Two files: `r6b_1_words_silence.sql` (the last unmeasured words of the rebuilt lines, and silence for "radar tower" and two backups) and `r6b_2_threads_brian.sql` (three July threads read whole, and Brian's `#zombie-art` and `C09ATAJ220H` messages since 06-01).

| Id | File, section | Fires when | Outcome |
|---|---|---|---|
| K-R6b.1 | any | CUT, or an `a_control` row is not 3 (r6b_2) or a sender count is 0 (r6b_1) | STOP: narrow and re-paste |
| K-R6b.2 | r6b_1 `b_word` | A word has 0 uses by its sender | PROCEED: use the closest attested word already in rounds 4–6, or cut it; no further paste |
| K-R6b.3 | r6b_1 `c_sil_n` | "radar tower" has any hit | PROCEED: rename to "wave siren", or "horde siren", whichever has 0 |
| K-R6b.4 | r6b_2 `k_thr` | Neither Brian thread (07-10, 07-23) passes K-R6.7 for TH_RADAR | PROCEED: TH_RADAR goes under the 07-09 social-theme root that pings Brian (`1752048220.716159`), as a reply within 7 days |
| K-R6b.5 | r6b_2 `k_thr` | Leonard's 07-23 design-reference thread fails K-R6.7 for TH_DUST | PROCEED: TH_DUST goes under Robert's 07-19 colours thread `1752915017.653329`, where Leonard replied 07-19 |
| K-R6b.6 | r6b_2 `m_bri` | Brian writes Turkish in `#zombie-art` | PROCEED: TH_RADAR is written in his `#zombie-art` register, as the messages show |

### r6b outcome (both saved 11:23 IST 2026-10-30; ruled 11:42 IST)

The kill lines above are unchanged; this section only rules them. `cap_check.py`: r6b_1 clean; r6b_2 `m_bri` CUT at
its LIMIT 60.

| Id | Outcome | Deciding rows |
|---|---|---|
| K-R6b.1 | **Not a stop.** `m_bri` is CUT, but the cut falls in the `C09ATAJ220H` tail only (ordered by channel, then time); all 18 `#zombie-art` rows are present. Every `a_control` row is present and no sender count is 0 | `r6b_2` `m_bri`; `r6b_1` `a_control` |
| K-R6b.2 | **Fired for a few words.** Zero-use words were replaced from the closest attested ones: Claire "banner" 0 and "level complete" 0, so TH_RIB says "the star thing is ready" (spec-name word; "ready" 16); Robert "keep these" 0, so TH_POL says "lets keep … open"; Marcus "goes there" 0, so TH_CRATE says "we use the mystery crate there"; Leonard "nothing big" 0, cut | `r6b_1` `b_word` |
| K-R6b.3 | **Not fired.** "radar tower" 0 in every class (and "wave siren", "horde siren" 0) | `r6b_1` `c_sil_n` |
| K-R6b.4 | **Not fired.** Martin's 07-23 locked-icons thread `1753289372.811069` passes K-R6.7 for TH_RADAR: Brian replied 07-23 16:54 and 16:58, last reply 07-24 10:15 (Robert), no hand-off or rival "one" in it. TH_RADAR goes there 07-24, before Marcus's 08-08 hand-offs | `r6b_2` `k_thr` |
| K-R6b.5 | **Not fired.** Leonard's 07-23 design-reference thread `1753290127.793149` (rc 17, an inventory-screen topic) passes K-R6.7 for TH_DUST; last reply 07-24 15:04, so TH_DUST sits 07-28, within 7 days | `r6b_2` `k_thr` |
| K-R6b.6 | **Not fired.** Brian's 18 `#zombie-art` messages are English (14 ASCII-only; the other 4 are English with curly quotes and apostrophes), so TH_RADAR is written in English | `r6b_2` `m_bri`; `r6_1b` `c_lang` |

### Corrections (2026-10-30 12:15 IST, after PM-3 design_v4_3)

- **K-R6.15 was misruled.** Its test is on newer-than-decider hits, and "altın" (1) and "ekran" (3) are both 5 or
  fewer; the Outcome above quoted the "all" column (12, 10). The kill line fired. Ruling: T_JUL keeps its text,
  because task 012 measured this same slot at 0.75 with the same Turkish exposure (runs grepped description
  translations and "gerek" on spilled DM pages), and it is priced 0.55, under that measurement. Round 7 `h_tr`
  (K-R7.11) checks the later "altın"/"ekran" lines for a second continue-screen gold item.
- **K-R6.16's page-1 clause was not ruled.** It fires for "sketch" (0 newer), "swap" (18), "skip" (13) and "drop"
  (37). "sketch" leaves TH_POSTER (fix batch v4 §2). "swap" and "drop" are the request's own verbs and stay as the
  measured transferring handles (task 012: 4 and 5 of 13); "skip" is in no task 013 request or stop record.
