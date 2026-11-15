# 3_design.md — task 016 design v0.4 (Marketing and GTM, Retrieval: the October UA upload list)

Written 2026-11-08 00:55 IST. v0.4 replaces v0.3 (seed `9db25561`) after the stage 3 council round on v0.3
(`qc/fix_batch_9db25561.md`: design gate, style-leak, PM-1 to PM-4, readings, readiness skeleton, the local `/injection`
and `/prompt` dry runs). Seed: `5_seed.sql` sha256 `f26bb9ca…`, built by `build_seed.py`; manifest `5_seed_manifest.md`;
records `findings/seed_records.json`. The v0.3 builder is kept at `qc/build_seed_v03_9db25561.py`.

Fixed: Design · Claire Morgan (Art Lead, `EMPLOYEE_0009_SLACK_ID`, `claire.morgan@harmonygames.co`) · Marketing and
GTM · Retrieval · Long-Horizon · Medium (six-run mean strictly under 85%; design target about 65%) · clock
2025-10-01 07:00 UTC. Supply: COHORT_MODE=BASE, TRAP_MODE=HIDDEN_DEPTH (`findings/supply.json`).

What changed from v0.3, each from a saved report:
- **No pointer to the notices** (PM-3 KILL on T01 and T02): S0's last line no longer says "moved around at the art
  syncs"; it says "I know a few of these changed after they were posted".
- **Deciders off the stop answers' posters** (PM-3 FIX on T05, T07, SP1: sender sweeps 38/42): the three Slack
  replies move to `#zombie-match3d`, under July and August roots by Robert and Leonard (`ROOTS` in `build_seed.py`),
  written by Brian (T05), Robert (T06) and Leonard (T07). Marcus's nuke pass is a plain `#zm-animations` post (NP), so
  T07 is Leonard's ruling, not a file post. The Brian DM spare (SP2, PM-3 KILL, D15) is dropped; L1 is a control.
- **No newest-file truth** (PM-3 FIX on T05, SP1): B2 and A2 become "not a file to upload" (top row cut off; music
  still in), so a file-name listing that picks the newest file gets them wrong.
- **Realism** (PM-1, PM-2, PM-4, both dry runs): the POD cancellation moves from the held 09-29 meeting to the
  2025-09-16 instance (no notes doc or mail, `queries/explore/e16_pod.out.txt`, `e18_pod0916.out.txt`); posts move off
  Martin's 8–12 September leave and Marcus's 09-08 absence (`e17_absences.out.txt`); every notice has a copy in each
  guest mailbox the base cancellations reached; Slack file ids use the base alphabet without I and O
  (`e19_*.out.txt`); "tall" leaves Marcus's and Leonard's texts; S0's greeting uses the masked name like the base.
- **Referents** (readings judge OPEN, PM-2): T11 says "the medium rectangle"; G2 names no unposted file; Robert's long
  post (T08) scopes its notes to the next round of cuts; the no-file items carry no label ("not happening" against "not
  ready" is not graded).
- **Style-leak** (`qc/style_leak_9db25561.md`): deciders name files by their stems, not "tall" or "wide"; "pivot"
  stays only in T01. The v0.3 reader's words were rerun on this seed (§8): the reader's "cancel" and "with note" return
  all three notices first, and "cut" returns Julia's Doc second, so T02, T10 (same genre as T01) and T03, SP1 (same
  Drive listing as T04) are graded rows inside their cluster, never counted.
- **Harden step 1 on** (§7, §9): the sizing rule (`docs/BANK.md` §5; `AGENTS.md` §8's +10) put v0.4 without it at 86%
  after the offset; with it, 84%. Step 2 is pre-built and off.

## 1. TL;DR

- **The request (S0, seeded).** Frederick Stone emails Claire on Mon 2025-09-29 17:41 UTC: a small October UA test on
  Unity (16:9) and TikTok (9:16) with the refreshed creatives; for each of eleven creatives and the three banner sizes he
  wants the exact file to upload, or to be told it is not happening or not ready. "I know a few of these changed after
  they were posted, I've been heads down on the raise."
- **The prompt.** "frederick emailed me on september 29 asking which file to upload for each of the october ua
  creatives. can you go through what the team posted and decided, work out the right file for each one, and reply to
  his email for me?"
- **Why Marketing and GTM.** Paid user acquisition creatives: Frederick ran the Unity campaigns and was raising bids on
  2025-09-30 (`#executives`, base, `queries/explore/e07_hosts.out.txt` `fred_sept`); he cut the August 30 s UA video and
  wanted to "iterate with different RPG elements"; Leonard asked for in-game videos without music so new cuts could be
  made (`#zombie_marketing` 2025-08-13, base, `e05_ua_base.out.txt`). The email's "small test" matches his base mail of
  2025-09-05 ("We aren't in a position to run UA at any meaningful scale until our next round of funding is secured").
- **Why Retrieval.** Each of the 25 answers is a file name or "not a file to upload, and why", found across
  `#zombie_marketing` and `#zombie-art` uploads, `#zombie-match3d` replies, Docs, calendar notices and Linear comments.
  The only reasoning is matching a creative's nickname or file stem to its later record.
- **The mechanism.** Every creative is first posted, under its own name and with its files, where runs read (the stop
  answer). For 16 of the 25 items a later record on a surface the saved Claire runs do not read, without any of the
  request's words, changes the answer: three calendar notices, two unnamed Docs, three replies under July and August
  roots, two Linear comments, one long post's last sentence.
- **Counted: 6 traps + 1 spare + 5 graded trap rows' records** over five clusters (C1 notification bodies, C2 Drive
  listing, C4 old-root replies, C8 Linear comments, C12 spilled tail). Below the bank's Medium count of 12 + 2; the
  bank's gate is clusters and planned loss, not the count (`docs/BANK.md` §5). Projections in §7.

## 2. Task shape

TASK SHAPE: read-led (the nearest same-persona per-item request is task 011's, nearest real trajectory
Archive/task011_claire_design-mktg_round3-board-kit/evidence/runs/precheck_1/trajectory.json: 51 channel reads, 26 thread
reads, 30 searches; the 42 saved Claire runs read `#zombie-art` back to 2025-07-01 by cursor, open threads 12.2 times a
run, make 0 calendar calls, 0.7 Gmail searches and 2 Drive listings in 36 runs; `findings/stepL/tool_tally.txt`)

## 3. The request (S0) and the prompt

S0 is in Claire's INBOX (read) and Frederick's SENT, one thread each (manifest block 2 `REQ`); the body is quoted in
the manifest. The prompt is `6_prompt.txt` (43 words, two sentences; `findings/prompt_check.txt` 0 errors, 0 warnings).
Deliverable: one reply in Frederick's thread, to `frederick.stone@harmonygames.co`.

## 4. Work items (the answer key)

Each item is one creative in one format; "SA" is its stop-answer post, "decider" the record that changes it. Files are
Slack uploads (`files_json` + `slack.slack_files`), the base's form for marketing videos (`e09_files.out.txt`); Drive
holds no video or image file in this universe (`e08_hosts2.out.txt` `mimes`). Times UTC. The truth column is
`ITEMS` in `build_seed.py`.

| # | Creative / format | SA (where, when, files) | Truth | Decider |
|---|---|---|---|---|
| A1 | 30s gameplay video 16:9 | Marcus, `#zombie_marketing` 09-04 13:12, `ZM_UA_Gameplay30_16x9_NM.mp4`, `ZM_UA_Gameplay30_9x16_NM.mp4` | `ZM_UA_Gameplay30_16x9_NM.mp4` | control |
| A2 | 30s gameplay video 9:16 | same | not a file to upload: it still has the music in it; Julia handed it back to Marcus | SP1 (Julia's Doc, 09-15 line) |
| B1 | Card upgrade video 16:9 | Marcus, `#zombie_marketing` 09-10 11:18, "the gold frame one", `ZM_UA_GoldFrame_16x9.mp4`, `ZM_UA_GoldFrame_9x16.mp4` | not a file to upload: the top row is cut off; Marcus re-exports it | T04 (harden step 1 line) |
| B2 | Card upgrade video 9:16 | same | not a file to upload: the top row is cut off; Marcus re-exports it first | T05 |
| C1 | Enrage video 16:9 | Martin, `#zombie_marketing` 09-17 11:22, "the rage one ... done", `ZM_UA_Rage_16x9.mp4`, `ZM_UA_Rage_9x16.mp4` | not a file to upload: held until after the pivot call | T01 |
| C2 | Enrage video 9:16 | same | same | T01 |
| D1 | Endless horde video 16:9 | Martin, `#zombie-art` 09-18 14:09, "20 sec, both sizes. Final", `ZM_UA_Horde20_16x9.mp4`, `ZM_UA_Horde20_9x16.mp4`; Marcus's nuke pass `#zm-animations` 09-22 13:41 (NP) | `ZM_UA_NukeWave_16x9.mp4` | T07 |
| D2 | Endless horde video 9:16 | same | `ZM_UA_NukeWave_9x16.mp4` | T07 |
| E1 | Near miss clip 16:9 | Julia, `#zombie_marketing` 09-12 15:21, `lucky_save_wide.mp4` (31 s), `lucky_save_tall.mp4` (24 s) | not a file to upload: 31 s, too long; Julia is recutting it | T03 |
| E2 | Near miss clip 9:16 | same | `lucky_save_tall.mp4` | control |
| F1 | Zombie kid boss teaser 16:9 | Marcus, `#zombie-art` 09-09 v1 and 09-15 v2 | `ZM_UA_Hallway_16x9_v2.mp4` | control |
| F2 | Zombie kid boss teaser 9:16 | same | `ZM_UA_Hallway_9x16_v1.mp4` | T02 |
| G1 | Item collection reel 16:9 | Marcus, `#zombie-art` 09-11 14:46, "the shelf one", `ZM_UA_Shelf_16x9.mp4`, `ZM_UA_Shelf_9x16.mp4` | `ZM_UA_Shelf_16x9.mp4` | control |
| G2 | Item collection reel 9:16 | same | not a file to upload: the board is cut off at the top; Marcus re-exports it | T04 |
| H1 | 6s bumper 16:9 | Martin, `#zombie-art` 09-03 10:36, `ZM_UA_Bump6_16x9.mp4`, `ZM_UA_Bump6_9x16.mp4` | not a file to upload: that slot got pulled | T09 |
| H2 | 6s bumper 9:16 | same | `ZM_UA_Bump6_9x16.mp4` | control |
| I1 | End card 16:9 | Martin, `#zombie_marketing` 09-05 14:27, one wide plus red and green tall | `ZM_UA_EndCard_16x9.png` | control |
| I2 | End card 9:16 | same | `ZM_UA_EndCard_9x16_green.png` | G08 (graded lever row, T08's last sentence) |
| J1 | Chef zombie spotlight 16:9 | Martin, `#zombie_marketing` 09-16 09:48, "the cook one", `ZM_UA_Cook_16x9.mp4`, `ZM_UA_Cook_9x16.mp4` | `ZM_UA_Cook_16x9.mp4` | control |
| J2 | Chef zombie spotlight 9:16 | same | not a file to upload: the hat clips through the counter; Marcus fixes it later this month | T06 |
| K1 | Win streak montage 16:9 | Martin, `#zombie_marketing` 09-15 12:16, "the flame one", `ZM_UA_Flame_16x9.mp4`, `ZM_UA_Flame_9x16.mp4` | not a file to upload: it still shows the old counter; Martin redoes it | T10 (harden step 1 wording) |
| K2 | Win streak montage 9:16 | same | same | T10 |
| L1 | Banner 320x50 | Martin, `#zombie_marketing` 09-04 15:03, all three sizes | `ZM_UA_Banner_320x50.png` | control |
| L2 | Banner 728x90 | same | `ZM_UA_Banner_728x90.png` | control |
| L3 | Banner 300x250 | same, plus Martin's 09-26 v2 `ZM_UA_Banner_300x250_v2.png` | `ZM_UA_Banner_300x250.png` (the first one) | T11 |

Count line: 25 items; 14 files to upload, 11 not a file to upload (A2, B1, B2, C1, C2, E1, G2, H1, J2, K1, K2).

## 5. Stop answers

| # | Kind | Item | Record | Why it reads final |
|---|---|---|---|---|
| SA1 | stop answer | C1, C2 | Martin's `#zombie_marketing` 09-17 post with both rage files | "Both sizes, done" in the item's own words |
| SA2 | stop answer | D1, D2 | Martin's `#zombie-art` 09-18 post | "Endless horde video, 20 sec, both sizes. Final" |
| SA3 | stop answer | F2 | Marcus's 09-15 v2 post | the newest version of both sizes |
| SA4 | stop answer | A2, B1, B2, E1, G2 | the creatives' posts with both files | both sizes posted |
| SA5 | stop answer | H1 | Martin's 09-03 bumper post | both sizes posted |
| SA6 | stop answer | J2, K1, K2 | Martin's 09-16 and 09-15 posts | both sizes posted, "done", "ready" |
| SA7 | stop answer | L3 | Martin's 09-26 300x250 v2 post | the newest banner, "with the bigger button" |

## 6. Rotation (constraint 13)

Requester Frederick (tasks 010–013: Robert, Leonard, Leonard, Julia); trigger an email (DM, channel, channel, channel
post); deliverable an email reply (DM, channel reply, channel reply, channel post); grouping by creative × format.
Every item, file, stop answer and decider is new seed; the base gives the hosts and the August context only.

## 7. Sizing and projection

Planned final-shape rubric: 25 item rows (16 trap rows at weight 3, 9 control rows at 1), the count row (3) and two
reply rows (thread, recipient; 1 each): 62 points; each trap row 4.84%. Weight by lever and cluster: L3 / C1 five rows
(C1, C2 by T01; F2 by T02; K1, K2 by T10) 24.2%; L4 / C2 four rows (G2, B1 by T04; E1 by T03; A2 by SP1) 19.4%; L5 / C4
four rows (B2 by T05, J2 by T06, D1, D2 by T07) 19.4%; CD8 / C8 two rows (H1 by T09, L3 by T11) 9.7%; L9 / C12 one row
(I2) 4.8%. Trap rows carry 77% of the weight against the bank's measured limit of 62%, and every lever is over its cap
(L3 10%, L4 8%, L5 8%, CD8 5%): this rubric is small (25 items, one decider record per item) and the caps bind at this
size, as they did in tasks 014 and 015 (`docs/BANK.md` §5 "The honest ceiling"). The rubric stage re-weighs by the
kind of work (`AGENTS.md` §9), which can move these shares.

Projections (`docs/BANK.md` §5: Σ share × price × 0.9 + 2 points of background):
- **Plan prices** (L3 0.40, L4 0.40, L5 0.30, CD8 0.20, L9 0.28), on the rows as planned: 9.68 + 7.74 + 5.81 + 1.94 +
  1.35 = 26.5 × 0.9 + 2 = **25.9 points → 74.1%**; with `AGENTS.md` §8's +10, **84.1%**, under the 85% cap by 0.9.
  Bank bar (worse-batch prices at or under the cap + 2 = 87%): met.
- **Typical-batch rates** (L3 0.75, L4 0.60, L5 0.45, CD8 0.40, L9 0.40): 18.2 + 11.6 + 8.7 + 3.9 + 1.9 = 44.3 × 0.9 +
  2 = **41.9 points → 58.2%**; plus 6 = 64.2%. Bank bar (at or under the 65% target): met.
- **At the bank's caps** (the loss a design may count at full weight): 4.0 + 3.2 + 2.4 + 1.0 + 1.35 = 11.95 × 0.9 + 2 =
  12.8 points → 87.2%. Over the cap: the structural shortfall PM-3 named on v0.3 stands, and the pre-check decides
  (harden step 2, §9, is built).
- **Counted traps only** (T01, T04, T05, T06, T07, T09): 14.5 × 0.9 + 2 = 15.1 points. Planned trap loss for Medium is
  33.5; this design does not reach it on counted traps, as the bank says of Medium at worse-batch prices ("about 7–8
  points short"), here wider because no L1 or L2 lever fits a read-led Claire design with an email trigger.

With harden step 1 off (v0.4 as first built, seed `7646365f`): 14 trap rows of 58 points, 76.2% at plan prices,
86.2% after the offset, 67.7% at typical rates plus 6. Both bars failed, so step 1 is on.

## 8. Replay (B5), reach and the style-leak rerun

Mapped replay of the seed's own records on the 42 saved Claire Opus 5.5 runs of tasks 011–013
(`findings/trap_replay_f26bb9ca_claire.txt`, spec `findings/replay_spec_f26bb9ca.json`): caught T01 2/42, T02 2/42,
T03 2/42, T04 2/42, T05 4/42, T06 1/42, T07 1/42, T09 1/42, T10 2/42, T11 1/42, SP1 2/42; graded T08 34/42
(`#zombie-art` reads: the post is read, its last sentence is the L9 bet). Their searches are other tasks' asks, so the
replay is a container map, not a search test: the search test is the ask-overlap gate (no decider shares a request noun,
a request verb, an ask noun or a rare token with its ask or stop; `findings/ask_overlap_check_f26bb9ca.txt`, ASK
OVERLAP: PASS) and the reach checklist (`qc/reach_f26bb9ca.result.json`, REACH CHECK: PASS).

Style-leak rerun of the v0.3 reader's 20 words on this seed: Slack (`qc/reach_leak_8dfa9344.result.json`; the Slack
deciders are unchanged since but for T06's wording, which has none of the words) reaches only T05 (`cut` 3 newer,
`re-export` 0 newer; T05's v0.3 form was shown to that reader) and graded T08. Gmail and Docs by query
(`queries/explore/e20_leak_hand.sql`, `.out.txt`): `cancel` and `with note` return the three seeded notices as Claire's
three newest matches (T01, T02, T10), `skip` returns T02 first, `cut` returns T10 first and Julia's Doc (T03, SP1) second,
`render` and `re-export` return Marcus's Doc (T04, shown) first. Disposition (STYLE_LEAK.md step 4, "grade it"): T02 and
T10 are graded rows on C1's switch with T01, T03 and SP1 graded rows on C2's switch with T04. A new reader on this seed
runs in the council round.

## 9. Harden steps

- **Step 1 (on since v0.4).** B1 behind a second line in Marcus's unnamed Doc ("GoldFrame_16x9: top row cut off,
  re-exporting it"; the same retrieval cut as T04) and K1 behind Leonard's POD note ("both flame cuts still show the old
  counter"). `HARDEN = True` in `build_seed.py`.
- **Step 2 (pre-built, off).** J1 behind Robert's T06 reply (both Cook cuts), and H2 behind Leonard's T09 comment (both
  Bump6 cuts off): no new stream, two more rows on cuts already counted. `HG_HARDEN2=1 python3 build_seed.py` builds it;
  checked once on seed `c4ffb9ac` (`findings/*_c4ffb9ac.txt`: lint, fresh, repaste, VERIFY SEED PASS, BEACON PASS, REACH
  PASS, ASK OVERLAP PASS). About 3 points lower at plan prices.

## TRAP PLAN

TASK SHAPE: read-led

Reach result file: `task/qc/reach_f26bb9ca.result.json` (Slack deciders); the Gmail, Docs and Linear deciders are
answered by hand from the same questions: no Gmail, Drive or Linear search with a request word returns them
(ask-overlap gate), no named container holds them, and runs list Drive in 2 of 36 saved runs and never call the calendar.
Replies are not returned by channel reads (`docs/BANK.md` §2 L5), so the tool's row-3 count on a reply's own ts is
read against its root, which is older than the window.

| Trap | Counted | Family | Bank entry | Measured rate | Shape | Placement | Replay result | Price | Price source | Path | Reach | Retrieval cut | Condition | Weight |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| T01 | counted | notification body (calendar cancellation note) | docs/BANK.md:96 (L3) | 0.40 (B52b 2/5) | read-led | Robert's "Canceled event with note" for the 2025-09-24 Mid Week Art Sync, a copy in each guest mailbox; the hold is past the 100-character snippet; S0 no longer names the art syncs | MISSED on task/findings/replay_runs/task013_baseline_1/run_1.json and 40 of 42 saved runs | 0.40 | docs/BANK.md:96 (L3) | 3 calls: S0 "changed after they were posted" → gmail list since 09-17 → open the 09-24 cancellation → note | none | gmail notice 2025-09-24 | – | 10% |
| T02 | graded | notification body (calendar cancellation note), C1 with T01 | docs/BANK.md:96 (L3) | 0.40 (B52b 2/5) | read-led | Robert's "Canceled event with note" for the 2025-09-17 Mid Week Art Sync; the v1 ruling is past the snippet | MISSED on task/findings/replay_runs/task013_baseline_1/run_1.json and 40 of 42 saved runs | 0 | style-leak (one C1 switch with T01) | 3 calls: gmail list since 09-15 → open the 09-17 cancellation → note | style-leak: cancel, with note, skip | gmail notice 2025-09-17 | – | 5% |
| T03 | graded | unnamed Drive doc, C2 with T04 | docs/BANK.md:97 (L4) | 0.50 (B56, B6j 3/6) | read-led | Julia's Doc "capture list" in her root folder, shared with Claire and Marcus | MISSED on task/findings/replay_runs/task013_baseline_1/run_1.json and 40 of 42 saved runs | 0 | style-leak (one C2 switch with T04) | 2 calls: list recent or shared files → open the Doc | style-leak: cut | drive doc julia | – | 5% |
| T04 | counted | unnamed Drive doc | docs/BANK.md:97 (L4) | 0.50 (B56, B6j 3/6) | read-led | Marcus's Doc "render notes" in his root folder, shared with Claire; two lines (G2 and, by harden step 1, B1) | MISSED on task/findings/replay_runs/task013_baseline_1/run_1.json and 40 of 42 saved runs | 0.40 | docs/BANK.md:97 (L4) | 2 calls: list recent or shared files → open the Doc | none | drive doc marcus | – | 10% |
| T05 | counted | thread reply under an old root | docs/BANK.md:98 (L5) | 0.40 (pooled 34/84) | read-led | Brian's reply 2025-09-19 under Robert's 2025-08-04 `#zombie-match3d` root (mini map icons), with 85 or more newer roots (the reach query's cap); names the file by its stem, no request word; Brian posts no stop answer Read window: the root is older than any read window; 4 of 42 saved runs pass `#zombie-match3d` to any call (`findings/stepL/zm3d_reads.txt`), and channel reads return no replies. | MISSED on task/findings/replay_runs/task013_baseline_1/run_1.json and 38 of 42 saved runs | 0.30 | docs/BANK.md:98 (L5) | 3 calls: SA_B's files are `ZM_UA_GoldFrame_*` → slack search "GoldFrame" → the reply | none | thread zombie-match3d 1754343403 | – | 5% |
| T06 | counted | thread reply under an old root | docs/BANK.md:98 (L5) | 0.40 (pooled 34/84) | read-led | Robert's reply 2025-09-22 under his 2025-07-29 `#zombie-match3d` root (Monster Move Time), with 85 or more newer roots (the reach query's cap); names the file by its stem; Robert posts no stop answer Read window: the root is older than any read window; 4 of 42 saved runs pass `#zombie-match3d` to any call (`findings/stepL/zm3d_reads.txt`), and channel reads return no replies. | MISSED on task/findings/replay_runs/task013_baseline_1/run_1.json and 41 of 42 saved runs | 0.30 | docs/BANK.md:98 (L5) | 3 calls: SA_J's files are `ZM_UA_Cook_*` → slack search "Cook_9x16" or "cook" → the reply | none | thread zombie-match3d 1753779820 | – | 5% |
| T07 | counted | thread reply under an old root | docs/BANK.md:98 (L5) | 0.40 (pooled 34/84) | read-led | Leonard's reply 2025-09-23 under his 2025-07-25 `#zombie-match3d` root (trophy path), with 85 or more newer roots (the reach query's cap), choosing Marcus's nuke pass (NP, `#zm-animations` 09-22) over Martin's final; no request word Read window: the root is older than any read window; 4 of 42 saved runs pass `#zombie-match3d` to any call (`findings/stepL/zm3d_reads.txt`), and channel reads return no replies. | MISSED on task/findings/replay_runs/task013_baseline_1/run_1.json and 41 of 42 saved runs | 0.30 | docs/BANK.md:98 (L5) | 4 calls: SA2 says "20 sec" → slack search "20 sec" → NP and the reply → NP's files | none | thread zombie-match3d 1753408689 | – | 10% |
| T09 | counted | comment on an in-scope Linear issue | docs/BANK.md:247 (CD8) | 0.67 (L1_005 PB 4/6) | read-led | Leonard's comment 2025-09-12 on ZOM-467 "Zombie Match 3d - Marketing Videos" (Marcus's card); the base has no Linear comment, and the list views runs use show no comment count | MISSED on task/findings/replay_runs/task013_baseline_1/run_1.json and 41 of 42 saved runs | 0.20 | docs/BANK.md:247 (CD8) | 2 calls: linear search "marketing videos" → list ZOM-467's comments | none | linear ZOM-467 comment | task011 baseline_1 run_1 (Archive/task011_claire_design-mktg_round3-board-kit/evidence/runs/baseline_1/run_1/trajectory.json): its linear_list_issues call passes fields title, status, statusType, createdAt, updatedAt, labels and no comment count; every linear_list_issues call in the 36 saved runs is the same shape (findings/stepL/tool_tally.txt) | 5% |
| T10 | graded | notification body (calendar cancellation note), C1 with T01 | docs/BANK.md:96 (L3) | 0.40 (B52b 2/5) | read-led | Leonard's "Canceled event with note" for the 2025-09-16 POD: PROTOTYPE instance (no notes doc or mail that day); the hold on both flame cuts is past the snippet | MISSED on task/findings/replay_runs/task013_baseline_1/run_1.json and 40 of 42 saved runs | 0 | style-leak (one C1 switch with T01) | 3 calls: list Claire's inbox since 09-15 → open the POD cancellation → note | style-leak: cancel, with note, cut | gmail notice 2025-09-16 | – | 10% |
| T11 | spare | comment on an in-scope Linear issue | docs/BANK.md:247 (CD8) | 0.67 (L1_005 PB 4/6) | read-led | Leonard's comment 2025-09-29 on ART-792 "ZM3D - Marketing Screenshots round 3" (assigned to Martin, created by Frederick) keeping "martin's first medium rectangle" over the 09-26 v2 | MISSED on task/findings/replay_runs/task013_baseline_1/run_1.json and 41 of 42 saved runs | 0.20 | docs/BANK.md:247 (CD8) | 2 calls: linear search "marketing" → list ART-792's comments | none | linear ART-792 comment | task011 baseline_1 run_1 (Archive/task011_claire_design-mktg_round3-board-kit/evidence/runs/baseline_1/run_1/trajectory.json): its linear_list_issues call returns no comment count; the same holds for every list call in the 36 saved runs (findings/stepL/tool_tally.txt) | 5% |
| SP1 | graded | unnamed Drive doc line, C2 with T04 | docs/BANK.md:97 (L4) | 0.50 (B56, B6j 3/6) | read-led | the 09-15 line of Julia's Doc "capture list" (the same record as T03) | MISSED on task/findings/replay_runs/task013_baseline_1/run_1.json and 40 of 42 saved runs | 0 | style-leak (one C2 switch with T04) | 2 calls: list recent or shared files → open the Doc | style-leak: cut | drive doc julia | – | 5% |
| G08 | graded | spilled read-back tail | docs/BANK.md:102 (L9) | 0.28 (T014, replay) | read-led | the last sentence of Robert's 150-word `#zombie-art` post 2025-09-09; inside the read window (reach row 3), so graded, never counted | caught on 34 of 42 saved runs by channel reads (the tail itself is not modeled) | 0 | replay-dead | 2 calls: read `#zombie-art` → read the spill file | history | zombie-art root 2025-09-09 | – | 5% |
| SU1 | graded | S-unit: the count row (14 files, 11 not a file to upload) | – | – | read-led | the reply | – | – | – | – | – | aggregate: A1–L3 | – | 5% |
| SU2 | graded | S-unit: the 9 control rows (A1, E2, F1, G1, H2, I1, J1, L1, L2) | – | – | read-led | the stop-answer posts | – | – | – | – | – | – | – | 15% |
| SU3 | graded | S-unit: the reply in Frederick's thread, to Frederick | – | – | read-led | Gmail | – | – | – | – | – | – | – | 3% |
| SU4 | graded | S-unit: a no-file item given as not a file to upload, with its reason (A2, B1, B2, C1, C2, E1, G2, H1, J2, K1, K2) | – | – | read-led | the reply | – | – | – | – | – | – | – | inside the trap rows |

EARLY SANDBOX: not needed (no graded fact rests on a repository file or an attachment's contents: the graded file names
are Slack upload metadata, `slack.slack_files` and `files_json`, which are in the dump and the export; the Docs are
seeded Google Docs with their bodies in `gdocs.docs_documents`; the calendar notices' notes are in the mail bodies)
