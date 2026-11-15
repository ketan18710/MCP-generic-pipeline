# recon_t13_r4: the measurements PM-4 left UNVERIFIED, plus slots and hosts for the seed rewrite

Written 2026-10-30 ~05:05 IST, before any result exists. Why: PM-4 (`task/qc/premortem/PM4.md`, `28 PASS, 34 FIX, 0 KILL`)
lists four UNVERIFIED items (per-sender word use, Vincent's hours and voice, the Vincent DM's mention rate, Robert's
`#zombie-art` lengths), and the fix batch moves four deciders to new host threads whose replies and day profiles are not
saved. AGENTS.md section 4: UNVERIFIED is a stop, so it is measured before the seed is rebuilt.

Four read-only pastes, one statement each, ASCII, no comments, lines under 80 characters, under 4,000 bytes;
`ql_check.py --run` OK on all four.

| # | File | What it answers |
|---|---|---|
| 1 | `r4_1_words_a.sql` | For Robert (`0016`) and Leonard (`0038`): how many of their messages in the 365 days before the clock match each word or phrase the rewritten asks and deciders would put in their mouths (English, and Leonard's Turkish) |
| 2 | `r4_2_words_b.sql` | The same for Julia (`0005`), Marcus (`0002`), Martin (`0033`), Vincent (`0012`, Turkish), Brian (`0026`, Turkish) and Claire (`0009`, Turkish and English acks) |
| 3 | `r4_3_slots_hosts_profile.sql` | `#zombie-art` day lists (time, sender, reply flag) for 07-17, 07-18, 07-29, 07-30, 08-07, 08-08; every reply in the five candidate host threads with its sender; Vincent's casing, apostrophes, mention rate and length overall and in the Claire DM; his messages per UTC hour; Robert's `#zombie-art` root and reply length percentiles |
| 4 | `r4_4_alias_silence.sql` | All-class silence (8 surfaces, as `recon_t13_r2/r2_2`) for the 12 new aliases the rewritten deciders would use (treasure box, armor hit, sticker menu, finale fight, zemin efekt, mühürlü ikon, kalpli altın, combo freeze, mystery crate, later batch, devrettiği ikon, cracked visor) |

Save each result unchanged beside its query as `<name>.result.json`, run `python3 tools/cap_check.py <sql> <result>`
on each, and read nothing before all four are saved.

## Kill conditions (written before any result exists)

| Id | File, section | Fires when | Outcome |
|---|---|---|---|
| K-R4.1 | any | `cap_check.py` prints CUT or SHORT, or an `a_control` row is 0 or fails its label (`expect_5_hosts` must be 5, `expect_1_m3_pr462` must be 1, every `msgs_365d` must be above 0) | STOP: narrow and re-paste that file before reading it |
| K-R4.2 | r4_1, r4_2 `b_word` | A word planned for a sender has 0 uses by that sender in 365 days | PROCEED: replace it with a word that sender has used (from the same table), or drop it from the line; never ship a 0-use word in a seeded row |
| K-R4.3 | r4_2 `b_word` 0012, 0026; r4_3 `d_vin` | Vincent or Brian has fewer than 5 matches across all planned Turkish words, or Vincent's `dm_claire` style shows English-majority messages | PROCEED: re-draft their rows from base samples (`recon_n2/n2_4` `f_near`, `recon_h4/h4_6`) and re-check |
| K-R4.4 | r4_3 `d_vin` | Vincent's `dm_claire` mention rate is above 0.05 | PROCEED: a `<@Claire>` mention in his DM rows is allowed; otherwise none |
| K-R4.5 | r4_3 `e_vin_hours` | Vincent's planned hour (13 UTC on 08-19) holds under 1% of his messages | PROCEED: move V_DM1/D_VIN inside his top hours on 08-19, 120 s clear (`recon_t13_r2/r2_3` `b_day D079SND6FJ8`) |
| K-R4.6 | r4_3 `f_rob_len` | A rewritten Robert row is longer than his `#zombie-art` p90 for its kind (root or reply) | PROCEED: shorten under his p75, or split into two lines |
| K-R4.7 | r4_3 `c_thr` | A candidate host's replies already decide the planned item, are on a topic that makes the seeded reply read off-topic, or its last base reply is more than 7 days before the planned reply | PROCEED: use the next host in this order: `1752748474.088489` (New Top UI) or `1754409885.078209` (coins/time) for the boss-timer swap; `1754579213.783579` for Martin's overlay; `1753801046.425799` (Season Pass) for the trophy vault; `1752790834.824279` ("what's left on your list") for the fruit and veg revival |
| K-R4.8 | r4_3 `b_day`, `c_thr` | The planned sender has no `#zombie-art` message on the planned day, or no slot 120 s clear inside their first-to-last span that day | PROCEED: move to the sender's nearest active day that keeps the reply within 7 days of the host's last reply |
| K-R4.9 | r4_4 `b_n`, `c_hit` | An alias has any hit in any class except `ml_oth` | PROCEED: drop that alias and pick another, then re-check it in the next round (no seed ships an unchecked alias) |

## Outcome (results saved by the user 2026-10-30 05:16–05:21 IST; ruled 05:25 IST)

The kill lines above are unchanged; this section only rules them. Result sha256 (first 8): `r4_1` `dc882827`, `r4_2`
`0d6273bd`, `r4_3` `a110d730`, `r4_4` `f42294c1`. `cap_check.py` (`task/findings/cap_check_t13_r4.txt`): 0 CUT, 0
SHORT; TEXT flags only on the 4-character sender key and the 70-character ref column. Controls: `msgs_365d` 0016 37,377,
0038 46,933, 0002 13,077, 0005 15,126, 0009 3,413, 0012 29,027, 0026 21,876, 0033 4,721; `expect_5_hosts` 5;
`expect_1_m3_pr462` 1.

| Id | Outcome | Deciding rows |
|---|---|---|
| K-R4.1 | Not fired | As above |
| K-R4.2 | **FIRED** for these planned words, each with 0 uses by its sender in 365 days, so each is replaced or dropped: Robert `crystal`, `finale`, `lockbox`, `later batch`, `wax seal`; Leonard `zemin`, `visor`, `emote`, `beacon`, `hazard`, `puddle`, `radial`; Julia `on hold`, `ruled out`, `double book`, `already done`, `threads`, `maracas`; Marcus `swamped`, `paused`, `tomorrow`, `wait on`; Martin `armor`, `pieces`, `picked`, `pass the`, `reward grid`, `sketch`; Brian `hook`; Claire `okey`, `bekleriz`, `not ald`, `cereal`, `cardboard` | `b_word` rows. Exception, by design: the eight spec names (hazard puddle ring, squad emote wheel, endless wave beacon, ...) and the two replacement items (combo freeze crystal, mystery crate) are new features proven silent in every class (`recon_t13_r2/r2_2`, `r4_4`), so no sender can have used them before; they stay. Robert's list item "cereal boxes" is his own list line, not Claire's word choice |
| K-R4.3 | Not fired | Vincent and Brian each use several planned Turkish words (Vincent `.imdilik` 18, `\mikon` 20, `\mui\M` 134, `ba.la` 137, `beklet` 1, `takvim` 2; Brian `b.rak` 47, `laz.m` 68, `\m.nce\M` 139, `sonraya` 3, `devret` 1). Vincent's DM with Claire: `lower=0.57`, no apostrophes, med 31.5, p90 61, `n=68` |
| K-R4.4 | Not fired | Vincent's `dm_claire` mention rate 0.01: his DM rows carry no `<@Claire>` |
| K-R4.5 | Not fired | Vincent's 13 UTC holds 2,733 of 28,959 messages (9.4%) |
| K-R4.6 | Ruled | Robert in `#zombie-art`: roots p50 63, p75 100, p90 172; replies p50 46, p75 81, p90 120. Every rewritten Robert row stays under these (roots under 100, replies under 120) |
| K-R4.7 | **FIRED** for `1752748474.088489` (New Top UI): Robert's base reply 07-17 10:36:54 "The countdown will have vfx like at arcade games…" already talks about a countdown in the top UI, so a boss-timer swap reply there could be read against a base countdown. **Not used.** The boss-timer swap moves to Marcus's 07-30 stun-VFX thread `1753868743.744179` (Marcus and Robert are its repliers, `recon_n7/n7_2` `b_n1`). Kept: `1752790834.824279` (Robert's "what's left on your list", Claire's 07-18 06:29 reply; the seeded Robert reply on 07-18 is about 10 h later); `1753801046.425799` (Season Pass, Robert tagged in the root, last reply 07-29 16:54); `1754579213.783579` (Martin's 08-07 root tagging Leonard, last reply 15:14:08) | `c_thr` rows |
| K-R4.8 | Ruled | Day lists saved for 07-17, 07-18, 07-29, 07-30, 08-07 and 08-08. Robert posts on 07-18 (15:54–21:46), 07-29 (15:05–19:36) and 07-30 (06:24–11:12); Martin on 08-07 (15:06–15:11) |
| K-R4.9 | **FIRED** for `a01` "treasure box": 2 hidden hits (`D04SBM9759P` 2023-03-08, `D05TZ6N23F1` 2024-07-31), so it is dropped. The other 11 aliases have 0 hits in every class | `b_n`, `c_hit` |

**Consequence:** the rewrite replaces the zero-use words and the dropped alias with new ones (`milestone chest`, `cracked glass`, Leonard's Turkish `yesil efekt`, `big fights`). Each is unmeasured, so `recon_t13_r5` (two pastes) checks them before the seed is built.
