# proto_frontload: can rounds 2–3 pull the pools that rounds 4–8 kept asking for? (written before any result exists)

Why: task 013 ran 29 Explorer files after round 2 (rounds 4, 5, 6, 6b, 7, 8). Every later round was triggered by a
design rewrite that introduced new words, hosts, slots or names, and the same five kinds of measurement were redone
each time (`task/qc/frontload_proto/coverage_audit.txt`). This round tests whether measuring the **pool** once (every
word each sender has used, every sender's voice profile, every `#zombie-art` message in the trap window) answers those
later questions without new SQL. It is a process prototype: it changes no task 013 artifact and does not wait on, or
block, the gate round in progress.

The two risks being measured: a 365-day word table per sender may time out or be cut by the Explorer, and a whole-channel
dump may be too large for one paste.

Order: paste these before `5_seed.sql` is run in the Explorer. Rounds 4–8 were measured on the unseeded base, so seeded
rows in these results would show up as differences (K-PF.3 catches the word files; the dump would differ on seeded days).

Six read-only pastes, one statement each, ASCII, no comments, lines under 80 characters, under 4,000 bytes; `ql_check.py
--run` OK on all six; also run on the local mock base plus `5_seed.sql` (`task/qc/frontload_proto/local_run.mjs`), where
Turkish words stay whole (`altını`, `boşver`, `ekranındaki`) and times come out in UTC.

| # | File | What it answers |
|---|---|---|
| 1 | `pf_1a_vocab_leonard.sql` | Every word Leonard used in the 365 days before the clock, with the number of his messages that contain it |
| 2 | `pf_1b_vocab_robert_vincent.sql` | The same word table for Robert and Vincent |
| 3 | `pf_1c_vocab_rest.sql` | The same word table for Marcus, Julia, Claire, Brian and Martin |
| 4 | `pf_2_profile.sql` | Per sender and place (`#zombie-art` root/reply, other channels, DMs and group DMs with and without Claire): length p50/p75/p90, casing, apostrophes, mentions, ASCII share; UTC hours; weekdays; first and last message per day since 06-01; and how many member-visible messages exist per month (sizes the next step) |
| 5 | `pf_3a_zart_jun01_jul15.sql` | Every `#zombie-art` message 06-01 to 07-15: time, sender, thread parent, reply counters, full text, file names |
| 6 | `pf_3b_zart_jul16_clock.sql` | The same for 07-16 to the clock |

Save each result unchanged beside its query as `<name>.result.json` and run `python3 tools/cap_check.py <sql> <result>`
on each. Then run `python3 task/qc/frontload_proto/validate.py`: it rebuilds, from these six results alone, the answers
rounds 4–8 saved (`b_word`, `f_len`, `f_jlen`, `d_vin`, `e_vin_hours`, `c_lang`, `d_act`, `b_cnt`, `b_day`, `j_vol`
`zart=`, `c_thr`, `d_thr`, `k_thr`, `e_root`, `i_jul`) and prints MATCH and DIFF counts. Read nothing before all six are
saved.

## Kill conditions (written before any result exists)

| Id | File, section | Fires when | Outcome |
|---|---|---|---|
| K-PF.1 | any | The Explorer errors on a file (timeout after 300 s, "errors in parsing json response", a size error) | STOP for that file: split it (one sender per word file; half the date range per dump file) and re-paste. Record which file and the error: this is the risk being measured |
| K-PF.2 | pf_1 `b_voc`, `a_tokens`; pf_3 `d_msg`, `a_count` | `cap_check.py` says SHORT, or `validate.py` reports a TRUNCATED word cell or fewer parsed tokens than `a_tokens` | STOP: the Explorer cut a long cell or result; split finer before reading anything from that file |
| K-PF.3 | pf_1 `a_control` | A sender's `msgs_365d` differs from round 4's (0016 37,377; 0038 46,933; 0002 13,077; 0005 15,126; 0009 3,413; 0012 29,027; 0026 21,876; 0033 4,721) | PROCEED: the database moved since round 4; record why, and read every comparison below as approximate |
| K-PF.4 | pf_1 against rounds 4–8 `b_word` | A single-word item disagrees on zero against non-zero | PROCEED if each disagreement comes from tokenization (an apostrophe, hyphen or underscore inside the word, or a `.` wildcard matching punctuation); otherwise STOP and fix the split pattern. No disagreement left: the word table replaces every per-word round under the word-level rule (K-R6.2, ND-43) |
| K-PF.5 | pf_2, pf_3 against rounds 4–8 | Any day count, day list, after-date volume, thread, root or host row differs from the saved answer | STOP on an unexplained difference and find which query was wrong. None: one container dump plus one profile replaces the host, slot, volume and voice rounds |
| K-PF.6 | pf_2 `a_size` | Member-visible messages from 2025-06-01 to the clock number more than 7,500 | PROCEED either way. At 7,500 or fewer, a member-window dump (three pastes of at most 2,500 rows) is the next prototype step: it would answer token depth, the largest group still uncovered (9 of the 25 kill conditions that fired). Above, token depth stays a query, pre-built as one large handle table in round 3 |

## Outcome (all six saved by the user 2026-10-30 19:03 IST; ruled 19:03–19:10 IST)

The kill lines above are unchanged; this section only rules them. Result sha256 (first 8): `pf_1a` `2c9f75eb` (272 KB),
`pf_1b` `7fc7aa92` (403 KB), `pf_1c` `6f4835b0` (701 KB), `pf_2` `c01b0f6c` (31 KB), `pf_3a` `bfd6d840` (234 KB), `pf_3b`
`6540837b` (274 KB). `cap_check.py` (`task/qc/frontload_proto/cap_check.txt`): 0 CUT, 0 SHORT; the TEXT flags are on
`substr(user_id, 10, 4)` and `left(tok, 1)`, which are ids, not text caps. Validator output:
`task/qc/frontload_proto/validate_report.txt`.

| Id | Outcome | Deciding rows |
|---|---|---|
| K-PF.1 | **Not fired.** All six returned whole, the largest at 701 KB | all |
| K-PF.2 | **Not fired.** Every word cell holds as many tokens as its count; parsed tokens equal `a_tokens` for all 8 senders; `d_msg` 1,031 + 1,219 = 2,250, the same as `r6_3b` `zart_msgs_since_0601` | `b_voc`, `a_tokens`, `a_count` |
| K-PF.3 | **Not fired.** All 8 `msgs_365d` equal round 4's | `a_control` |
| K-PF.4 | **PASS.** 276 single-word items from rounds 4–8: zero against non-zero agrees on all 276; 219 exact; 57 differ in count (median ratio 1.04). The two large drifts are the old regex's `.` wildcard: Vincent `m.h.r` saved 100, table 1 (he wrote "mühür" once; the 100 were spans like "them here", so the old count was wrong), and Marcus `i.ll` saved 120, table 9 (the table splits "i'll" at the apostrophe; a production version keeps apostrophes inside tokens). `linear\.app` was a cross-token pattern misfiled as one word; the classifier now files it as multi-word | `b_word` against `b_voc` |
| K-PF.5 | **PASS.** 603 of 603 dump checks match (`b_cnt` 92, `b_day` 30, `j_vol` `zart=` 22, `c_thr`/`d_thr`/`k_thr` 420, `e_root` 27, `i_jul` 12); profile checks match on every row (`f_len`/`f_jlen` 17 of 17, `d_vin`, `e_vin_hours`, `d_act` 268 of 268, `c_lang` 2 of 2) | `d_msg`, `c_prof`, `d_hours`, `f_act` |
| K-PF.6 | **Fired.** Member-visible messages: 21,123 from 06-01 (13,949 from 07-01), about 9 dump pastes. Token depth stays a query, built as one member-window token table (newer-than-date counts per token) in round 3 | `a_size` |

## Part 2: the search-depth table (written 2026-10-30 19:12 IST, before any result exists)

Why: K-PF.6 fired, and search depth is the largest group still uncovered (9 of the 25 kill conditions that fired in
rounds 6–8: K-R6.5, K-R6.15, K-R6.16, K-R7.3–K-R7.5, K-R8.4, K-R8.5, K-R8.8). Instead of a message dump, these four
pastes return, for every message Claire can see from 06-01 to the clock, its time and sender, and for every
whitespace-delimited chunk of text, the messages it appears in. Any pattern without a space then matches exactly offline,
at any decider date. Chunks that appear in more than 300 messages carry daily counts instead of message lists, so a
pattern touching one gets a range. A phrase gets an upper bound: the messages that hold all its words.

Out of scope: the all-time count (`all=`), which needs the 153,666-message history. `depth_validate.py` reports how often
the saved all-time count exceeds the window count, and whether any 5-hit bridge call (K-R6.16) would depend on it.

| # | File | What it answers |
|---|---|---|
| 7 | `pf_4a_window_times.sql` | The time (to the second) and sender of every message Claire can see from 06-01 to the clock, in time order |
| 8 | `pf_4b_window_chunks_a_g.sql` | Every word-chunk starting a–g in those messages, with the messages it appears in (daily counts above 300) |
| 9 | `pf_4c_window_chunks_h_r.sql` | The same for chunks starting h–r |
| 10 | `pf_4d_window_chunks_rest.sql` | The same for every other chunk: s–z, digits, mentions, punctuation and Turkish letters first |

Paste all four in one sitting: message numbers are shared across them, so the base must not change between pastes. Save
each result unchanged beside its query, run `cap_check.py` on each, then `python3 task/qc/frontload_proto/depth_validate.py`.

| Id | File, section | Fires when | Outcome |
|---|---|---|---|
| K-PF.7 | any pf_4 | The Explorer errors on a file (timeout, parse or size error) | STOP for that file: split it (a narrower letter range; the time map by month) and re-paste |
| K-PF.8 | pf_4 `a_control`, `a_count`, `a_tokens` | `cap_check.py` says SHORT, `depth_validate.py` reports a TRUNCATED cell or fewer chunks than `a_tokens`, or the four files' `window_msgs` differ | STOP: re-paste the affected files (all four if `window_msgs` differ) before reading |
| K-PF.9 | pf_4 against r6_2c, r7_2, r8_2 `c_tok` | An exact item's newer count differs from the saved one, or a saved count falls outside an item's range | STOP unless the cause is the old regex's `.` matching a space (as in K-PF.4) or a message within the decider's second; otherwise the table is wrong |
| K-PF.10 | the same, and `j_vol` | The table puts a saved item on the other side of 50 newer hits, or a sender's `member_all` differs | STOP on any disagreement. None: the table replaces the token-depth and volume rounds. If over a quarter of range items straddle 50, the production version lowers the daily-count threshold from 300 |

### Part 2 outcome (all four saved by the user 2026-10-30 19:17 IST; ruled 19:17–19:19 IST)

The kill lines above are unchanged; this section only rules them. Result sha256 (first 8): `pf_4a` `2bcc3015` (158 KB),
`pf_4b` `46f8e9dc` (221 KB), `pf_4c` `1d4de98d` (216 KB), `pf_4d` `0a01c575` (330 KB). `cap_check.py`
(`task/qc/frontload_proto/cap_check_part2.txt`): 0 CUT, 0 SHORT; TEXT flags on the 2- and 4-character keys only.
Validator output: `task/qc/frontload_proto/depth_validate_report.txt`.

| Id | Outcome | Deciding rows |
|---|---|---|
| K-PF.7 | **Not fired.** All four returned whole | all |
| K-PF.8 | **Not fired.** 21,123 messages in the time map and in all three chunk files; 6,131 + 5,689 + 8,596 chunks parsed, each equal to its `a_tokens`; no truncated cell. 20,335 chunks carry message lists, 81 carry daily counts | `a_control`, `a_tokens`, `b_time`, `c_tok` |
| K-PF.9 | **Ruled, no stop.** 52 exact items: 49 equal the saved newer count. The 3 below it (`sharing` 4 for 9, `ring` 106 for 109, `horde` 14 for 15) are words inside links longer than the 80-character chunk cap, which the table drops: Drive links ending `?usp=sharing`, Linear links such as `…/issue/ZOM-463/endless-horde-rewards-screen-vfx-implementation` (seen in `recon_h3`, `recon_n7`, `recon_h9` results). A production version splits long chunks at link punctuation instead of dropping them. 16 range items (phrases, or patterns touching a daily-count chunk): the saved count lies inside every range. 2 items (`acid`, `acid level` from 2025-01-01) start before the window | `c_tok` |
| K-PF.10 | **Not fired.** 67 of 68 in-window items fall on the same side of 50 as the saved count, 0 on the other side; 1 (`at all`, both words in daily-count chunks) is open either way, under a quarter. `j_vol` `member_all` 22 of 22 match | `c_tok`, `b_time` |

All-time counts: 51 items have hits before 06-01. For 11 of them (`sketch`, `sticker`, `wrapped` twice, `crack`, `alt.n`,
`tower`, `cancelled`, `tiles`, `acid`, `sparkly`) the window count is 5 or fewer while the all-time count is over 5, so a
5-hit bridge test (K-R6.16) on window counts would flag them where the all-time test does not. Every bridge K-R6.16
actually ruled was on a token with 0–2 hits ever, so no task 013 call changes. Whether the bridge test should count
window hits (search returns newest first) or all-time hits is a rule question for the user.
