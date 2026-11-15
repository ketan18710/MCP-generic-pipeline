# recon_t13_r5: checks for the replacement words and aliases round 4 forced

Written 2026-10-30 ~05:30 IST, before any result exists. Why: round 4 (`recon_t13_r4/README.md` Outcome) found 34
planned words their senders never use (K-R4.2), one alias with hidden hits ("treasure box", K-R4.9), and one host that
reads against a base countdown (K-R4.7). The rewrite replaces them with words and aliases that are themselves
unmeasured, so they are checked here before the seed is built. Two read-only pastes, one statement each, ASCII, no
comments, lines under 80 characters, under 4,000 bytes; `ql_check.py --run` OK on both.

| # | File | What it answers |
|---|---|---|
| 1 | `r5_1_words_c.sql` | For Robert, Martin, Leonard, Marcus, Julia, Brian and Claire: how many of their messages in the 365 days before the clock use each replacement word (English, and Brian's and Claire's Turkish) |
| 2 | `r5_2_alias_host.sql` | All-class silence (Slack member and hidden, GitHub PRs and comments in every repo, Linear, Gmail, Docs) for the 8 new aliases (milestone chest, cracked glass, glass layer, big fights, yeşil efekt, fights at the end, purple one, long green one); and every message in Marcus's 07-30 stun-VFX thread `1753868743.744179`, the new host for the boss-timer swap |

Save each result unchanged beside its query as `<name>.result.json`, run `python3 tools/cap_check.py <sql> <result>`
on each, and read nothing before both are saved.

## Kill conditions (written before any result exists)

| Id | File, section | Fires when | Outcome |
|---|---|---|---|
| K-R5.1 | any | `cap_check.py` CUT or SHORT, or `expect_1_stun_root` is not 1, or a `msgs_365d` row is 0 | STOP: narrow and re-paste that file |
| K-R5.2 | r5_1 `b_word` | A replacement word has 0 uses by its sender | PROCEED: use that sender's measured word from rounds 4 or 5 for the same meaning, or drop the word; never a 0-use word |
| K-R5.3 | r5_2 `b_n`, `c_hit` | An alias has any hit in any class except `ml_oth` | PROCEED: drop the alias; refer to the item by a silent alias already proven in `recon_t13_r2/r2_2` or `recon_t13_r4/r4_4`, or by the decider's context alone if Unique Ground Truth still holds |
| K-R5.4 | r5_2 `d_thr` | The stun-VFX thread's replies already decide something about the boss timer, or its last base reply is more than 7 days before 07-30 10:05 UTC, or Robert is not among its repliers | PROCEED: host the boss-timer swap in Martin's 08-04 root `1754313577.541789` instead (Robert is a replier there, `recon_n7/n7_5` `c_host`) |

## Outcome (results saved by the user 2026-10-30 05:36 IST; ruled 05:40 IST)

The kill lines above are unchanged; this section only rules them. Result sha256 (first 8): `r5_1` `279c3c3c`, `r5_2`
`aef023ae`. `cap_check.py` (`task/findings/cap_check_t13_r5.txt`): 0 CUT, 0 SHORT; TEXT flags only on the 4-character
sender key and the 40/70-character display columns. Controls: every `msgs_365d` above 0; `expect_1_stun_root` 1.

| Id | Outcome | Deciding rows |
|---|---|---|
| K-R5.1 | Not fired | As above |
| K-R5.2 | **FIRED** for Marcus `can you take`, `not this week`, `thoughts`; Julia `take it off`; Claire `listeden`, `too close`; Robert `seal`, `big fight`, `last wave`, `popup`, `up top`; Martin `liked`. Each is dropped or replaced by a measured word: Marcus `this week` 11, `hold` 13, `try it` 16; Julia `touch` 20, `update` 140, `sync` 24, `waiting` 25, `paused` 2, `said no` 1, `second` 80, `third` 5, `linear` 46; Claire `kuzum` 81, `sağol` 3, `teşekk` 10, `gone` 1, `wants the` 1; Robert `thoughts` 41, `lets` 11, `mix` 28, `gold coin` 17, `milestone` 45, `need it` 9; Martin `cracked` 1, `glass` 1, `layer` 18, `clean` 3, `calendar` 2; Leonard `yeşil` 27, `flash` 3, `pops` 89, `screen` 601, `team chat` 2; Brian `şeyi` 105, `bitir` 95, `elimdeki` 1 | `b_word` rows |
| K-R5.3 | **FIRED** for `b01` "milestone chest" (base has milestone chests: Docs "Zombie Match 3D Endless Monster Mode", hidden `C076Q0Z5R47` 2024-07-11, member `C0553V44CE4` 2024-10-04 "milestone chest icon.png") and `b07` "purple one" (19 generic colour mentions). Both dropped. The trophy-vault decider moves to Claire's Turkish line in the Julia DM using "sezon sandığı", already silent in every class (`recon_t13_r2/r2_2` `f02`); the fruit-and-veg reason no longer says "purple one". The other six aliases (`b02` cracked glass, `b03` glass layer, `b04` big fights, `b05` yeşil efekt, `b06` fights at the end, `b08` long green one) have 0 hits in every class | `b_n`, `c_hit` |
| K-R5.4 | Not fired | `d_thr`: Marcus's root 07-30 09:45:43 (stun VFX on the head), Robert 09:46:03 "OK, later", 09:46:06 "backlog", 09:46:10 "of the 10x vfx", Marcus 09:46:49 "Yah. I really need to try to finish with the bike kid." Robert is a replier, nothing mentions a boss timer, and the last base reply is 18 minutes before the planned slot |
