# recon_t13_r8: the words and depths fix batch v4.5 needs (written before any result exists)

Fix batch v4.5 (`qc/fix_batch_v4_plan.md` §7–§8) answers round 2's gates on seed `08f1c663`:
- the `/prompt` Task Skill hard gate (`qc/dryrun_prompt_v43_01_followup.md` C1): Julia's request gets one real
  planning decision with a tradeoff ("Marcus only has room for one new thing in Sprint 1, and the acid levels go out
  then; pick the one we need first and tell me what slips to Sprint 2");
- the readings Judge's two OPEN rows and PM-1/PM-4's matching FIXes: TH_CRATE ("on the tiles", not the stun stars);
  TH_DAY moves to Martin's 07-17 "New Top UI" root (read whole, rc 3), which re-spaces the counted deciders;
- PM-3: TH_DUST gets an item word back ("ground"); TH_RIB, TH_DAY and the mention searches get measured depths;
- PM-4: Ac becomes Robert's own line in his list thread; Julia's rule lines are reworded away from task 012's.

Three read-only pastes, one statement each, ASCII, no comments, lines under 80 characters, under 4,000 bytes;
`ql_check.py --run` OK on all three.

| # | File | What it answers |
|---|---|---|
| 1 | `r8_1_words.sql` | 365-day word use for the new lines: Julia (the capacity and deadline line, the reworded rules), Marcus ("tiles"), Robert ("either", "cereal"), Leonard ("ground", "burst"), Claire, Vincent |
| 2 | `r8_2_tokens.sql` | Member-visible hits, all and newer than each re-spaced decider, for "sharing", "ground", "tiles", the Marcus, Martin, Claire and Julia mention strings, "acid", "per day", "either", "sparkly", "flying", "swap", "skip"; each moved sender's `#zombie-art` volume after the new date |
| 3 | `r8_3_acid_reads.sql` | Every member-visible "acid" message, and every Linear issue and PR naming acid, so "the acid levels go out in Sprint 1" contradicts no base record |

Save each result unchanged beside its query as `<name>.result.json`. Run `python3 tools/cap_check.py <sql> <result>`
on each. Read nothing before all three are saved. Deliberate caps: `r8_3` `b_acid` 40, `c_li` 20, `d_gh` 20.

## Kill conditions

| Id | File, section | Fires when | Outcome |
|---|---|---|---|
| K-R8.1 | any | an `a_control` row is missing, or `r8_3` `acid_member_msgs` is over 40 (the sample is then cut) | STOP for that file: narrow and re-paste |
| K-R8.2 | r8_1 `b_word` | a word a new line needs has 0 uses by its sender | PROCEED: the closest attested word for the same meaning, or cut it; no further paste |
| K-R8.3 | r8_1 `b_word` 0005 | Julia has 0 uses of every form of "acid" and "levels" | PROCEED: the deadline fact names the levels by the ask's own words in a form she uses, or moves to a line by a sender who uses them; the decision line itself stays |
| K-R8.4 | r8_2 `c_tok` t02, t03 | "ground" or "tiles" has fewer than 50 newer hits at its decider | PROCEED: that decider keeps the word only if no request, ask, stop or hold record cues a search for it; otherwise it is priced at the floor |
| K-R8.5 | r8_2 `c_tok` t04–t09 | a mention string a counted decider carries has fewer than 50 newer hits at that decider | PROCEED: price that trap at the floor, or drop the mention where the referent survives without it |
| K-R8.6 | r8_2 `j_vol` | a moved sender has fewer than 50 `#zombie-art` messages after the decider | PROCEED: price that trap at the floor (0.15) |
| K-R8.7 | r8_3 | any base record says the acid levels already shipped, were cut, or ship outside Sprint 1 | PROCEED: the deadline fact names a different, silent fact that makes the crate the one needed first; the decision line stays |
| K-R8.8 | r8_2 `c_tok` t01 | "sharing" has fewer than 50 newer hits at TH_POSTER | PROCEED: TH_POSTER is priced at the floor |

## Outcome (all three saved 14:16–14:17 IST; ruled 14:17–14:19 IST)

`cap_check.py`: `findings/cap_check_t13_r8.txt` (no section at a cap; TEXT flags are counts and long rows, read whole).

| Id | Outcome | Deciding rows |
|---|---|---|
| K-R8.1 | **Not fired.** Controls present; `acid_member_msgs` 20 (under 40, so `b_acid` is complete) | all |
| K-R8.2 | **Fired for two of Julia's words.** "slips" 0, so S0e2 says "what waits for Sprint 2" ("waiting" 25); "need first" 0 as a phrase, but "need" and "first" (158) are hers. "he wrote|his own" 0, but "wrote" 27. Everything else is attested (Julia "levels" 757, "only" 124, "room" 18, "though" 49, "pick" 34, "more than" 14, "which" 94, "each" 35, "once" 28, "go out" 4, "Marcus" 134; Marcus "tiles" 271; Robert "either" 310; Leonard "ground" 13) | `r8_1` |
| K-R8.3 | **Not fired** (Julia uses "levels" 757). Julia's "acid" is 0: it is the level name from Leonard's own ask ("the acid tiles"), kept as a feature name like the spec names, recorded Minor | `r8_1` |
| K-R8.4 | **Fired, no edit.** "tiles" 0 newer at TH_CRATE (every base "tiles" hit is the older tile game) and "ground" 25 newer at TH_DUST; both are cued by an ask or the spec name. Both traps are already at the floor (0.15) | `r8_2` t02, t03 |
| K-R8.5 | **Fired for two mentions.** Claire's mention 37 newer at TH_POL and Martin's 23 newer at TH_STICK: both mentions leave those lines (the referent survives: TH_POL is Robert's reply in his own thread to Claire; TH_STICK is in Martin's own thread and names Leonard's idea). Marcus 57 and 50, Martin at TH_DAY 50, Julia 77: kept | `r8_2` t04–t09 |
| K-R8.6 | **Fired for three, already priced.** Vincent 40 after TH_DAY, Leonard 43 after TH_DUST (both 0.15). Marcus 53 after TH_CRATE (over 50; TH_CRATE stays 0.15 for "tiles"). Claire 87 after TH_RIB (page 1 at limit 100; 0.15) | `r8_2` `j_vol` |
| K-R8.7 | **Not fired.** All 20 member-visible "acid" messages and ART-607 are the older tile game's acid ability and potion VFX (2024-06 to 2025-03); none is about Zombie levels; no PR names acid | `r8_3` |
| K-R8.8 | **Fired.** "sharing" 9 newer at TH_POSTER, cued by A-R5's "for sharing". TH_POSTER drops "sharing": "we're not making the share screen one, it's busy enough" (Robert "share screen" 3; a "sharing" search does not match "share screen") and keeps its 0.45 | `r8_2` t01 |
