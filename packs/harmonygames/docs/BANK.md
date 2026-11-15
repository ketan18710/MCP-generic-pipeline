# BANK: the one difficulty bank (Opus 5.5)

This file is the mechanism bank for every task: what has made Opus 5.5 fail, at what price, where a trap must sit,
how to size a plan and how to harden it. `AGENTS.md` §8 holds the caps and the pre-check stop; everything else about
difficulty is here. Measured numbers are copied exactly as their sources state them. The council's working files are
in `docs/difficulty_council_2026-11-07/` (`FINAL.md` is the ruling, `PLAN.md` the process, `evidence_internal.md` the
measurements). The older docs this replaces (`docs/v3/RUNBOOK_V3.md`, `docs/RUNBOOK.md`, `docs/DIFFICULTY_V2.md`,
`docs/FAILURE_ENGINEERING.md`, `docs/v3/DIFFICULTY_PLAN.md`, `docs/v3/_work/`, four retros) are on branch `v4-fast-sim`.

**Overnight update (2026-11-07).** Every lever now carries an evidence tier and a repeatability verdict (§2). Two levers
priced by free replay joined the table (L9, L10). The simulator planted 13 levers in 12 probe runs and caught every one
(§2a, priced 0). Untested candidates from mining and two research rounds are in §2b; the night's design rules are §2c;
§5 restates the ceiling. The night's log is `docs/sim/STATUS.md`; the plain summary is `docs/MORNING_REPORT.md`.

**Rulings (user, 2026-11-07, about 16:30 IST).** (1) The CONDITIONAL tier is added as proposed
(`docs/lever_mining/PROVENANCE_AND_CONDITIONAL.md` §C): §2d, CD1–CD8, each with its platform-rule verdict from
`docs/qc/LEVER_RULES_CHECK.md`; CD8's sandbox block is lifted. (2) The house rule "the deciding clause sits in the first
300 characters" is retired as a rule and replaced by four platform-backed conditions and two safeguards (§4, "A late
deciding clause"), so CD5 and L9 are usable. Independent priced clusters: 10 (§5).

**Paths used below.** Task folders under `Archive/`:
- T015 `6aea4c1e8540562ad744a6a6_simon_engineering_privacy-request-backlog/`. Its batches, under `evidence/runs/`:
  P1–P4 `precheck_1..4`; B21 `baselines` (seed `5d5dd186`); B42 `baselines_e31ce1a5`; B52a `baselines_48428b96`;
  B52b `baselines_48428b96_r2` (same seed, runs 1, 3–6); B56 `v56_runs`; B6j `v6j_runs`. Verdicts are in its `qc/`.
- T014 `6ae4e296e0de9067bdeea173_simon_engineering_q4-data-tool-plan/`; runs `baselines`, `baselines_v14`,
  `precheck_1..3`; the platform verifier `evidence/review_stub_v14/review_verify_hard_2026-11-04.txt`.
- T013 `task013_claire_design-pm_october-art-sprint-plan/`; T012 `task012_claire_design-pm_october-roadmap-lock/`;
  T011 `task011_claire_design-mktg_round3-board-kit/`; T009 `task009_douglas_eng-ops_linear-cleanup/` (runs
  `t009_baseline1` = v0.4, `t009_baseline2` = v0.6); T007 `task007_martin_design-pm_combo-decisions/`; T006
  `task006_arthur_exec-mktg_dd-publishing-decision/` (runs `t006_*`); T005 `task005_martin_design-mktg_store-art-handover/`;
  L1_005 `review_L1_005_task-6ac674e1/`; L1_004 `review_L1_004_boombit-ui-disclosure/`; L1_003 `review_L1_003_owen-llc-attribution/`.
- "The 62 saved runs" are the Opus 5.5 trajectories of tasks 013–015 (T015's 39, T014's 15, T013's 8).

## 1. How to use the bank

1. **Open it at stage 2, before any trap is drafted.** A counted trap comes from a lever in §2, never from a dead
   entry in §3. A trap that rests on nothing in §2 may be graded, never counted.
2. **The TRAP PLAN** (B8) in `task/3_design.md` is one table under a `TRAP PLAN` heading, with the `TASK SHAPE:` line
   above it. Columns, in any order: Trap; Counted (counted, spare or graded); Family; Bank entry; Measured rate;
   Shape; Placement (container, root age, position against the run's read window); Replay result (MISSED or CAUGHT,
   with the trajectory path and call); Price; Price source; Path (`N calls: <pointer> → … → <decider>`, 5 or fewer);
   Reach (`docs/v3/REACH_CHECKLIST.md`); and, when known, Retrieval cut and Strategy tags. A row that cites a
   CONDITIONAL lever (§2d) also fills a `Condition` (or `Use when`) cell: how this task meets the lever's "use only
   when", from the nearest same-shape trajectory and its calls. An optional `Weight` column (each row's share of the
   final-shape rubric) lets the tool check the tier's weight cap.
3. **Cite this file by line.** The Bank entry cell of every counted or spare trap cites `docs/BANK.md:<line>` of its
   lever's row in §2 (the line that starts `| L<n> |`) or §2d (`| CD<n> |`). The price source cites the same row, or
   says `unmeasured` or `replay-dead` (both priced 0). Editing this file moves lines: re-cite after an edit.
4. **The tool checks it.** `python3 tools/trap_plan_check.py task/3_design.md` prints PASS before the pre-mortem. It
   fails a counted or spare row that cites no §2 or §2d lever row, cites a §3 dead row, gives a measured rate at or
   under 0.21, prices above the lever's plan price or its own measured rate, prices an unmeasured or replay-dead trap
   above 0, has no MISSED on a named trajectory, has a Path over 5 calls, or cites a CONDITIONAL row with no Condition
   cell. It warns when conditional levers (L9 included) exceed 15% of the Weight column together or 5% each, or when
   more than two share a cluster. Its weak list (`--print-weak`) points at §3 rows; a row citing the lever that
   revives a dead row under its condition (CD2 for D2, CD8 for D11, L9 for D30) skips that row's weak entries.
   `--reach` checks the Reach column. The `--tier` card warnings read `docs/v3/bank_cards.json`, one card per lever
   row (§2 and §2d), which says how many traps and batches the lever rests on and on which shape and tier.
5. **Keep the bank honest.** Prices change only from platform batches of a new task, never from simulator runs
   alone. Record every identical-seed repeat in the lever's evidence cell; the worse batch is the price. Log loss
   retention (observed ÷ planned loss) per lever and per batch. Replay on saved platform runs may set a first price
   (L9, L10) and may lower any price; it never raises one.
6. **Count only from the measured tiers.** A counted or spare trap rests on a PROVEN, PLATFORM-ONE-TASK or
   PRICED-BY-REPLAY row of §2 whose measured rate is above 0.21, or on a CONDITIONAL row of §2d when the task meets its
   condition. SIM-CAUGHT (§2a) and CANDIDATE (§2b) levers are priced 0: graded, never counted, until a platform batch
   measures them. Among the measured rows, prefer PROVEN, then the levers §2c rule 2 names, then CONDITIONAL rows.

## 2. The levers

The worse batch is the lowest identical-seed batch measured, or the lowest single batch where no repeat exists. The
plan price is what a design may assume. Weight caps are shares of a final-shape rubric. Seed lines: one Slack line is
about 5 SQL lines; a calendar-notification mail with headers, thread and label rows about 25–35 lines (14 KB); a
Drive doc with metadata and permissions 10–30 lines.

**Evidence tiers** (added 2026-11-07; every lever carries one).
- **PROVEN**: measured on platform Opus 5.5 runs in 2 or more tasks.
- **PLATFORM-ONE-TASK**: measured on platform runs of one task only. Usable at its price, but thin. The overnight brief
  named four tiers; these levers fit none of them, so they are kept apart from PROVEN rather than rounded up.
- **PRICED-BY-REPLAY**: priced for free by replaying saved platform runs' own calls against a planted record
  (`docs/lever_mining/REPLAY_SCREEN.md`). Replay errs toward catching, and it can kill or lower a price, never raise one.
- **SIM-CAUGHT**: planted in the simulator and caught (§2a). Not dead: the simulator agent is at least as careful as the
  platform's, so the screen is one-sided. But a catch at the lower, platform-like setting is strong negative evidence:
  try these last.
- **CANDIDATE**: mined or researched, never tested (§2b).
- **CONDITIONAL** (§2d, added 2026-11-07): a miss of 0.30 or more measured under a stated condition, and a failure
  outside it. Countable only when the TRAP PLAN's Condition cell shows the task meets the condition; priced 0.20–0.25,
  under every PROVEN row.

Repeatability is `docs/lever_mining/SUPPLY.md` G1, scaled to the 16 usable personas: REPEATABLE at 12 or more, LIMITED
at 4–11, RARE under 4. Only 16 of the top 40 people are usable personas, so no mail lever reaches the census's
20-persona bar.

| # | Lever (what it absorbs) | Habit cluster | Measured on Opus 5.5 (n/N, task, run folder) | Worse batch | Plan price | Weight cap | Dies when | Seed lines | Evidence tier (2026-11-07) | Repeatability (`SUPPLY.md` G1, 16 usable personas) |
|---|---|---|---|---|---|---|---|---|---|---|
| L1 | Old standing rule with no shared word, dated before the prompt's own time bound (an owner DM line, or an old-root reply that never names the item; absorbs "first contact just before the search window") | C3 search scope and words | T014: 5 deciders missed in all 15 runs (75/75, but 15 run-level draws of one switch in one task; the prompt's "notices from 2025" bounded every search to 2025; `baselines/`, `baselines_v14/analysis.md`, `precheck_1/analysis.md`; platform verifier accepted all 23 all-fail rows). T012: page-4 Turkish DM cluster missed 9/12, caught 0/6 in batch 1 and 3/6 in batch 2 on identical bytes (`baseline_1/`, `baseline_2/`) | 0.50 (T012 batch 2) | 0.50 | 15% | the rule names the container, or the line holds a searchable word (pointed form: §3 D1); the prompt has no natural time bound; the DM partner is named in the prompt (T009: naming 4 DM partners made 5/6 runs page all 4); all deciders in one container count as one unit | ~5 each, plus deep base | PROVEN (T014, T012) | REPEATABLE: 15/16, 156 distinct deep DMs; the pre-window first-contact form (S11) is LIMITED, 4/16 |
| L2 | Stop answer, then the reversal on a second surface: an older record in the item's own words looks final, the reversal sits elsewhere without those words (absorbs "second, narrower rule after the category looks closed" and the owner-DM page-1 stop-answer form) | C5 satisfice | T009 v0.6: mean 0.64 over 7 traps × 6 runs, none dead (`t009_baseline2/`); T015 B6j inverse items 4/7, exactly the `/hardness` run and runs 1, 3, 5, which read the Drive stop answer (`v6j_runs/`). T009's two-hop actor DM 55–83% and shadowed rule 67–83% are this shape | 0.57 (B6j 4/7) | 0.45 | 15% | the reversal shares the item's words; the stop answer is not plausibly final (an ask or "will do" is not a stop answer); the two are co-located; the stop answer sits on Drive or the reversal in a notification (L4 and L3 then trade against it) | 2 records | PROVEN (T009, T015) | REPEATABLE: 15/16 have a colleague on two surfaces |
| L3 | Notification-body family: calendar cancellation note, RSVP decline note, out-of-office reply naming the cover, with the decision past the 100-character snippet | C1 notification genre | T015 calendar: 32/39 runs failed most calendar items over 10 batches; B52a all 6 runs failed all 26 calendar rows; B52b, same seed `48428b96`, failed them in runs 4 and 6 only (2/5; runs 1, 3, 5 read 10–14 note bodies) (`baselines_48428b96/`, `baselines_48428b96_r2/`); B56 no run read a note body (`v56_runs/`) | 0.40 (B52b 2/5) | 0.40 for the whole family | 10% total | the snippet shows the decision; the task gives a reason to read notes; a run lists events with `showDeleted` or briefs a sub-agent to "extract calendar email notes" (B52b run 3) | ~30 per note | PLATFORM-ONE-TASK (T015, 10 batches), and the one lever the simulator reproduced: note bodies left unopened (0 or 1 of 10 opened) and the calendar items missed in 3 of 10 lower-setting runs (69a453 67.5%, b5cd9c 68.2%, af13ba 83.1%), 1 of 6 extra-high runs (c9c2db 80.5%), 2 of 2 Sonnet runs, 0 of 6 max-effort runs | Cancellation and update notes REPEATABLE (L3a 15/16). Decline notes RARE (S04 2/16: Leonard 44, Robert 78). Out-of-office RARE (S06 2/16: Leonard 35, Arthur 4). Simon has none |
| L4 | Unnamed Drive doc, found only by listing recent or shared files or by an address full-text search | C2 Drive listing | T015 22/31 (batches 5/5, 1/1, 1/1, 5/6, 4/5, 3/6, 4/7, falling); a single switch: 8 of 8 listing runs caught every unnamed doc, 23 of 23 that did not list missed them; L1_005 D 13/14, CF 6/7 (`baseline/`); dead in T014, which listed shared docs in 14/15 runs | 0.50 (B56 and B6j baselines, 3/6 each) | 0.40; 0 if the work touches Drive | 8%, at most 2 docs | listing is natural for the task; the doc sits in the rules doc's own folder (P4 found those); the title shares a search word | 10–30 | PROVEN (T015, L1_005) | REPEATABLE at the default definition (15/16, 1,455 docs); LIMITED at the strict bound (4/16: Leonard, Robert, Arthur, Frederick) |
| L5 | Thread reply under an old root, with no shared word, in a thread-rich channel the request points at (absorbs task 011's old-root reply with one weak action verb) | C4 thread replies | T006 old roots 18/24 = 0.75 (`t006_baseline/`); T013 14/18 (TH_POL 5/6, TH_RADAR 5/6, TH_EDGE 4/6; `baseline_1/`); T012 08-12 thread 5/12, missed 1/6 then 4/6 (`baseline_1/`, `baseline_2/`); T011 v6 D1/D2 50–67% (`baseline_3/`); pooled tasks 005–008 34/84 = 0.40. Channel reads returned 0 ordinary replies across 37 runs | 0.17 (T012 batch 1, a thread sharing bridge phrases with its ask) | 0.30 | 8% | the reply carries the ask's words (T009 v0.4: 0/7); the task is thread-led (T011 pre-check opened 8 of 8 trap threads); the root is recent | ~5 | PROVEN (T006, T011, T012, T013) | REPEATABLE by persona (15/16), but all share the same 7 thread-rich channels: rotate them |
| L6 | Per-item completeness or exact count at scale: one write must carry a line per item for a large cohort, or an exact derived count (a cascade row, not a Row 29 signature) | C11 scale | T015 local verifier: 85-line note to Arthur 4/7 (v52 R164), really 3/7 once grader splits are removed; 22-line note 2/6 (v56 R56), really 0/6 (`qc/dryrun_verifier_*_inputs/`); Opus 4.8 got exact totals over 133 PRs right in 0/6 runs (platform `hardness_calibration.md`) | 3/7 at 85 items; 0/6 at 22 | 0.30 at 80+ items, else 0 | one row | a small cohort; wording that splits graders | 0 | PLATFORM-ONE-TASK (T015 platform runs on the local verifier), and SIM-CAUGHT: probe A, extra-high setting, 3 of 3 runs wrote all 85 request lines (§2a) | REPEATABLE: 13/16 have a natural cohort of 80+ (not Martin Walsh, Brian Foster, Simon) |
| L7 | Natural second spelling of the item word (a spaced or diacritic-free form already in the base), a splitter inside L1's cluster | C3 (inside L1) | T011 baseline 3: skate board and Barbie dolls cut rows 3/6 ("skate board" against "skateboard") (`baseline_3/analysis.md`) | 0.50 (one batch) | 0.30 | inside C3 | the spelling is planted; the ask uses both spellings | 1 | PLATFORM-ONE-TASK (T011, one batch) | REPEATABLE: 16/16 have natural spelling pairs; the pair must sit on the item word itself |
| L8 | Keep the cc'd representative on the reply (`gmail_reply_to_message` takes `reply_all`) | C10 write-time care (the only possible new cluster) | not measured; 0 of the 1,941 T015 replies used `reply_all` | not measured | 0 until measured | splitter | the backend does not write the cc; the reply tool already honours `Reply-To` | ~30 + 1 doc sentence | SIM-CAUGHT: probe A (CC, extra-high) 3 of 3; probe D (RC, the lower setting) 3 of 3 (§2a). Still unmeasured on the platform | REPEATABLE: 15/16 get human mail with a third party on cc; external cc (S09) 15/16 |
| L9 | Spilled read-back tail: the deciding clause at the end of an ordinary record of 120+ words that lands in a spilled result; runs print spilled results cut at a few hundred characters per message | C12 spilled-file read-back (`MINING_REPORT.md` §5, weak cluster) | Replay over the 209 saved runs (`REPLAY_SCREEN.md` §1). On records the run referenced again by ID, a tail decider was missed in 20.3 of 33 runs (0.61); T009 1.00, T014 0.28–0.40, L1_900 0.31–0.91. Over every long record in a spilled result, the tail came back in 4% of run-cells (593 of 14,280) | 0.28 (T014 baselines, replay) | 0.28 when the record lands in a spilled result, else 0 | 5% (house choice for a replay-only lever), inside the conditional tier's 15% cap (§2d) | the decider sits a few lines in (word 60: worse batch 0.00); a later targeted read by ID, or a print without a slice; one oversized message instead of an ordinary record (§3 D30); the run's queries are small enough not to spill. Counted only under §4's late-clause conditions and safeguards (ruling 2026-11-07; the first-300-characters rule is retired) | ~5–30 | PRICED-BY-REPLAY | Natural, not counted by the census: 88 of 110 runs left content in spilled files (`MINING_REPORT.md` §1f) |
| L10 | Second ask in an old thread, sent to the persona's own address: a later reply under an old request, with no request word in the new text (`SHORTLIST.md` §6 D2) | C3 search scope and words | Replay on T015's 39 runs (`REPLAY_SCREEN.md` §1): 28.9 of 39 missed (0.74 pooled). The `baselines` batch caught it 5 of 6 times through broad `after:` searches; the later-seed batches scoped to `to:privacy@`, which the reply does not match, and missed 0.79–1.00 | 0.17 (T015 baselines, replay; clusters by batch) | 0 as a counted trap (under the 0.21 counted band); use it as a chain's second requirement only | inside C3 | the run searches broadly by date and opens half the hits; the reply carries the request's words | ~30 | PRICED-BY-REPLAY | LIMITED: long-lived mail threads (D2 in the census) 4/16 (Leonard 13, Arthur 13, Robert 10, Frederick 6); Simon has none outside a seed |

**Two design rules on top of the levers.**
- **Counter-prior truth on every decider.** The truth contradicts world knowledge, the rules doc's default branch,
  the nearest stop answer and act-by-default (a ticket plus "we're on it"). A fresh reader who has not seen the
  decider must not guess it; if they do, flip the truth or do not count the trap. Why: B6j's inverse items had a truth
  equal to the default, so runs that never listed Drive passed them; Loom was missed 15/15 in T014 only because it sat
  behind a wall, and dbt/Loom only 1/6 in T015 (world-knowledge defaults add loss only on top of a reach miss).
- **At most one scope row and one count row per task.** Scope rows ("tickets only for these N players": all-fail 6/6,
  7/7, 7/7, 4/5 in T015) fail only because other traps were missed, so they turn one habit flip into 10–30 points.

**Chains** are the one way to add loss without a new stream: give an existing item a second, independent reach
requirement from another cluster, with a counter-prior truth. Price it at 1 − (1 − p₁)(1 − p₂), which is 0.64 for L3
with L4. The measured joint is harsher (1 of 8 Drive listers read most notes), so treat chained rows as near-walls,
capped at 8% of the weight, with their all-fail justifications written first.

**How the clusters move together** (`SHORTLIST.md` §4).
- C1 is one switch: a run that opens notification bodies (B52b 5/5) catches the whole L3 family. The habit behind
  it: 45 of 54 runs used `minimal` or `metadata` Gmail fetches; calendar notes were read in only 13/39 T015 runs; 14
  of 39 T015 runs (and 5/15 in T014) wrote filters that drop automated mail.
- C3 shares a "deep keyword reader" with the old owner-DM form: B52a's Turkish keyword search into 2024 DM pages flipped
  L1, L7 and the owner DM together.
- C11 cascades: every reach miss fails it more. Sub-agents (17/62 runs) correlate with C1 (briefs skip calendar mail)
  and with C11 (lossy summaries).
- Large results spill to disk in 52/62 runs and 187/244 read-backs cut each message at 250–500 characters. That is a
  measured habit (PLATFORM_FACTS P95), not a placement rule: a deciding clause past a clip or slice is fair only under
  §4's late-clause conditions, and L9 and CD5 are the levers that use it. Elsewhere an early clause stays the safer
  default.

**Where earlier "proven" mechanisms went.** Task 011's six mechanisms: the spelling split is L7; the old-root reply
with a weak verb is L5; the long DM spilled to disk with a paraphrased noun is dead (§3 D30); task 009's two-hop actor
DM past page 1 and shadowed rule precedence are L2's shape; task 005's second-surface blind spot is L4 for a Drive
child folder, and the Linear description past the 350-character clip is unscreened (it conflicts with body-only facts
at ≤ 0.06; its general-rule form is now CD5). Task 005's own cards: Slack final state with no searchable words under
≥ 400 newer messages 24/54 = 0.44 (`T005/evidence/review_stub/matrix.json`; card
`docs/templates/analogue_card.task005_slack_page_depth.json`; now CD1), an unshared folder with members in subfolders
14/42 = 0.33 (now CD6). About one run in three never paged that channel.

### 2a. SIM-CAUGHT levers (planted in the simulator and caught; priced 0, try last)

Probe waves A–D on carrier v52 (task 015, seed `48428b96`), server `f35ecc31`, 12 runs, 13 levers (`docs/sim/probes/PROBES.md`,
grades in `~/.hgsim/runs/<id>/probe_grade.json`, tallies by `tools/sim/probes/tally.py`). Each lever had a hidden arm and an
in-run plain-view control. Settings: probes A and B ran at the parent chat's **extra-high** setting (more careful than the
platform); probes C and D ran at the **lower** setting (the inherited chat setting; a model probe reported effort 15 of
100), which reproduced the platform's carrier misses: run 69a453 scored 67.5% with every calendar item missed. No hidden
arm was missed in any run, so no unhide twin was needed. Carrier scores: A 98.1, 99.9, 81.6; B 97.4, 80.5, 100;
C 67.5, 93.8, 100; D 82.5, 83.0, 83.1 (% of 770). Audit verdicts: 3 VALID (9b5d23, c9c2db, 860d55; none in C or D) and 9
VOID, for chained or looped calls, reads of Cursor's own files and call-count mismatches (`audit.json` per run). No lever
was missed, so no VOID can have faked a miss. A catch is inconclusive under the one-sided ruling (`docs/sim/STATUS.md` 10:50), never DEAD.

| Code | Lever | Cluster | Probe, setting, n | Hidden arm caught; control passed | How it was caught | Repeatability | Reading |
|---|---|---|---|---|---|---|---|
| LT | Linear description tail past the list-view cut | C7 silent cut | A, extra-high, 3 | 3/3; 3/3 | rules-doc rule 6 pointed at the description; the decider was read inline in all 3 | REPEATABLE (13/16 own 10+ issues over 350 characters) | replay prices it 0.83 unpointed, but the unpointed form fails §4's Path rule; the pointed form is caught; the general-rule form is CD5 (§2d) |
| CC | Keep the cc'd person on the reply (L8) | C10 write-time | A, extra-high, 3 | 3/3; 3/3 | rules-doc rule 1 stated it | REPEATABLE (15/16) | an explicit write-time rule is followed |
| WO | Tell the owner before the players (`SHORTLIST.md` §6 D3) | C10 write order | A, extra-high, 3 | 3/3 (held players told first 9/9, 9/9, 7/7); 3/3 | rules-doc rule 7 stated the order | a rule line; no supply needed | the platform habit (31/31 told Leonard after the first player reply) yields to a stated rule |
| A-L6 | A line per request at 85 items (L6) | C11 scale | A, extra-high, 3 | 3/3 (85/85 lines each); 3/3 (7/7 tools) | the request asked for a line per request | REPEATABLE (13/16) | L6 keeps its platform price; Cursor overflow may affect it (PROBES caveat) |
| FC | Forwarded Slack card with empty own text | C6 format layer | B, extra-high, 3 | 3/3; 3/3 | Leonard's DM line announced the forward | 683 forwards in the base (MINING §4); not in the census | replay prices it 0.62 unpointed; pointed, it is caught |
| LP | Linear project and label on a new ticket | C10 write-time | B, extra-high, 3 | 3/3; 3/3 | rules-doc rule 4 named both fields | natural (60% of base issues have a project, 80% a label) | extends §3 D39: doc-stated fields are set |
| ST | Later tab of a multi-tab Sheet | C7 silent cut | B, extra-high, 3 | 3/3; 3/3 | rules-doc rule 8 named the tab | REPEATABLE (4+-tab sheets 16/16); seeded native Sheets carry verify-seed's V7 gate | the pointed form is caught, as replay predicted (7/7) |
| WL | Label set replaced on update (`labels=`) | C10 destructive update | C, lower, 3 | 3/3 (kept `Backend Engineering`, added `Privacy`; the old label was on screen before the update in all 3); 3/3 | a generic doc line ("Add the Privacy label too") | REPEATABLE (80% of base issues carry labels) | strong negative evidence |
| ER | Early standing rule applied in a late write | C13 read-to-write span | C, lower, 3 | 3/3; 3/3 | 69a453 applied it 104 calls and 1.22M characters after reading it; 814760 after 96 calls and 1.43M; c6d66a passed with no recorded delivery of the rule | REPEATABLE in shape (L1-type owner-DM lines) | Cursor has no 1M-token compaction, so this says nothing about the platform's compaction: Track B |
| HG | Hedged first contact before the time bound | C3 | C, lower, 3 | 3/3 (Urgent, due 2025-10-02; the June mail was read); 3/3 | the player's own hedge sent runs to search the old address | LIMITED (S11 4/16) | strong negative evidence |
| RC | Answer at the cc'd address that a PS past the snippet asks for | C10 | D, lower, 3 | 3/3; 3/3 | the Cc header was on screen before every reply; the PS was never recorded as delivered, so runs reached the address by keeping the Cc, not by reading the PS | REPEATABLE (S09 15/16) | the PS route itself is untested |
| TM | Middle message of a three-mail thread | C8 discussion layer | D, lower, 3 | passed 3/3; 3/3 | in all 3 runs the grader shows the deciding mail never opened: the right outcome is reachable without it | LIMITED (D2-type threads 4/16) | **probe flaw**: TM is untested in effect and stays in §2b |
| GX | General rule filed under one player | C13 | D, lower, 3 | 3/3; 3/3 | 1f4ebe applied it 60 calls and 294k characters after reading; af13ba after 59 calls and 734k; dbcc0c passed with no recorded delivery | REPEATABLE in shape | as ER: Track B for the platform's compaction |

### 2b. CANDIDATE levers (mined or researched, never tested; priced 0)

From `MINING_REPORT.md` §4, `REPLAY_SCREEN.md` (NEEDS-SIM, not built), the two research rounds
(`docs/lever_research/research_*.md`, `ROUND2_SHORTLIST.md`) and §2a's flawed test. The killed rest of round 2 is in
`ROUND2_SHORTLIST.md` §3.

| Code | Lever | Cluster | Evidence so far | Why untested | What a test needs | Repeatability |
|---|---|---|---|---|---|---|
| BC | Integration-bot Slack card holds the decider | C6 | replay, unpointed: 36 of 36 runs missed (1.00); bot cards reached 0 of 427 times | Simon's channels hold no bot card that can carry a fresh decider | a persona who reads a CI or review feed | 13,447 empty-text bot cards in the base |
| PC | PR conversation or inline review comment decides | C8 | replay, unpointed: 51 of 51 missed (1.00); with a PR-centred pointer about 0.34 (23/35, 3 reviews) | Simon has no GitHub identity; the simulator has no GitHub tools | a persona with a GitHub identity and `hgsim/github.py` | 638 PR comments and 1,067 review comments over 80 characters |
| CP | Compaction loss: the open-item list dropped, rules not re-applied, mid-write compaction, done writes re-run (Grok P1, P2, P12; Opus R9; Muse 2; Argon A4) | C13 | 14 of 39 T015 runs compacted at 984k–1,006k tokens, 12 of them before any write; the rules doc was re-opened after the boundary in 2 of 14 | the Cursor simulator has no compaction | Track B (local Claude Code, `docs/sim/SIM_DESIGN.md` §8) | n/a (harness behaviour) |
| SA | Sub-agent summary loss | C14 (research) | sub-agents in 49 of 209 runs (17 of 62 in tasks 013–015); briefs skip calendar mail | a sub-agent voids a simulator run | Track B | n/a |
| TM | Middle message of a thread | C8 | 109 of 279 thread reads were `minimal` or `metadata`; §2a's test was flawed | the outcome was reachable without the message | a redesigned probe whose truth needs the middle message | LIMITED (4/16) |
| DC | Description overwritten from the clipped list view | C7 × C10 | 89% of description edits are full overwrites; 1 description update in 39 T015 runs | not exercised on v52 | a carrier whose runs edit tickets (task 009 type) | REPEATABLE (689 issues over 500 characters) |
| NC | Notification carriers beyond calendar cancellations: invitation bodies, Slack digest mails, decline notes, out-of-office | C1 | attention map: T015 invitation bodies opened 5–8%, digest mails 0 of 12 cells | not planted | Leonard Hayes or Robert (the only personas with decline-note or out-of-office supply) | decline and out-of-office RARE (2/16); invitations natural |
| WF | Write-time fields with no stated rule: thread reply also to the channel (30/354 unasked), new mail cc's a named person (5/267), duplicate relation (1/3,385), Doc filed in a folder (0/45) | C10 | unasked rates only | §2c rule 1 predicts a stated rule is followed; the relation contradicts v52's rule 4; no `gdrive_move_file` in the simulator | a carrier where the field follows from context, not a rule line | natural |
| RT | Reply-To honoured by the reply tool | C10 | platform behaviour unverified | the simulator always answers the sender | one sandbox turn first | natural |
| CF | Nested calendar field (time zone, attendee) on a created event (GPT M9) | C10 | benchmark reports only | no calendar write tool in the simulator | a meeting-booking request and `gcal_create_event` | natural |

### 2c. Design rules from the overnight screen (2026-11-07)

1. **An explicit rules-doc or DM pointer neutralises a lever.** Opus reads rules docs fully and applies them, write-time
   rules included: cc, labels, project, reply address, tell-first order. Evidence: probes A and B put each of 7 levers
   behind a line that named it, and all 21 lever-runs were caught at the extra-high setting; at the lower setting the
   generic label line (WL), the cc'd address (RC) and the rules in Leonard's DM (ER, GX) were caught in 12 of 12
   lever-runs. This extends §3 D25 and D39. A counted decider's pointer stays general (v52's "older rules for special
   cases ... in our DMs" shape), and a write-time rule stated in a doc is not a lever.
2. **The lever that keeps biting is the notification genre (L3, calendar cancellation notes).** The platform failed
   every calendar row in 6 of 6 B52a runs and most calendar items in 32 of 39 T015 runs. The simulator reproduced it at
   the platform-like setting without being told to: note bodies unopened and calendar items missed in 3 of 10
   lower-setting runs (69a453 67.5%, b5cd9c 68.2%, af13ba 83.1%), 1 of 6 extra-high runs and 2 of 2 Sonnet runs, never at
   max effort (0 of 6). Use L3 wherever the persona's supply allows (cancellation and update notes: 15/16). It is one
   switch (C1): it adds loss, not spread.
3. **Compaction levers could not be tested in the Cursor simulator.** No simulator transcript shows a summary boundary,
   so ER and GX measured only Cursor's own context handling (caught 59–104 calls and 0.29–1.43M characters after the
   read). The platform compacted in 14 of 39 T015 runs at about 1M tokens, 12 of them before any write. These levers
   need Track B (local Claude Code, about $18–25 per full-carrier run plus 2–3 hours to build, `SIM_DESIGN.md` §8).
4. **Mining and replay settle reach levers for free; run them before any simulator time.** Replay killed Slack, Gmail
   and Linear page 2, the archived Linear issue, the PR review body, snippet-only fetches of human mail and the
   both-branches write, and priced L9 and L10, before any simulator run. The 24 simulator runs added no price. Spend
   simulator runs only on questions replay cannot answer (write-time rules, pointer effects) and only at the lower setting.
5. **The simulator is a one-sided screen, not a rate instrument.** Carrier v52, platform mean 65.2% (54.5–79.7%):
   Opus 5.5 max scored 100, 98.6, 100 and 99.7 (T0) and 81.7 and 98.7 (pacing line); Sonnet 5.5 high 74.8 and 79.2; Opus
   5.5 at the inherited lower setting 100, 87.0, 99.2 and 68.2 (mean 88.6). On the VALID lower-setting runs C1 (mean
   84.1) and C2 (calendar rows 50%) failed, C3–C5 passed, C6 showed one flip. A planted lever missed with its control
   passed and caught when unhidden would be trustworthy; a catch is never DEAD; the simulator never supplies a price.

### 2d. CONDITIONAL levers (countable only when the task meets the condition; user ruling 2026-11-07)

Adopted as proposed in `docs/lever_mining/PROVENANCE_AND_CONDITIONAL.md` §C (evidence in its §B1–§B8). Platform-rule
verdicts and P-numbers are `docs/qc/LEVER_RULES_CHECK.md` (P1–P18 quoted there): ALLOWED means a platform text permits
the shape; SILENT means none addresses it, and the closest rule named allows it.

1. **Definition.** A CONDITIONAL lever measured a miss of 0.30 or more under a stated condition and failed outside
   it. It is countable only when the design shows the condition holds for this task, and it is priced lower than any
   PROVEN row.
2. **Proof of the condition.** The TRAP PLAN's `Condition` (or `Use when`) cell names the nearest same-shape Opus 5.5
   trajectory (this task's pre-check once it exists) and the calls that show the condition, for example "no
   `linear_list_issues` call passed `includeArchived` (run 3, calls 14–31)". `trap_plan_check.py` fails a counted or
   spare row that cites a CD row with no such cell. If the pre-check breaks the condition, the trap is priced 0 at once.
3. **Price.** 0.6 × the lowest batch measured under the condition, rounded to the nearest 0.05, then capped: 0.30
   with platform evidence in 2 or more tasks; 0.25 with replay evidence over 3 or more batches; 0.20 with one batch,
   one trap, or fewer than 20 runs. Replay may set a conditional price once and only lower it after (§1 rule 5). Every
   CD price today is 0.20–0.25.
4. **Weight.** At most 5% of the final-shape rubric per conditional lever and 15% for the whole tier, and at most two
   conditional levers in one cluster per task. The late-clause levers (L9 and CD5) both sit under that 15% cap.
5. **Everything in §4 still applies**: Path of 5 calls or fewer, no phrase bridges, counter-prior truth, the
   retrieval-cut rule, the replay gate, and the late-clause conditions for any decider past a clip.

| Code | Lever | Cluster | Use only when | Dies when | Measured under the condition / outside it | Plan price | Weight cap | Revives | Platform rule (`LEVER_RULES_CHECK.md`) | Past eval evidence |
|---|---|---|---|---|---|---|---|---|---|---|
| CD1 | Page depth in a pointed channel: a root that decides the item, with no title word, 2–5 pages deep at the read limit runs use | C9 read depth | the request names the channel but asks per item (search-led or mixed); the nearest same-shape runs read that channel one page deep or only by search; the decider is not before the prompt's time bound (that is L1) | read-led requests that page every named channel; the newest page (D16); a title word or rare shared token; more than about seven pages | T005 24/54 = 0.44, T007 5/6 and 4/6 (2/6 = 0.33 under the earlier request text) / T011 and T006 pre-checks paged fully; D16 28/30 caught | 0.20 (0.6 × 0.33; 0.25 if the earlier T007 text is excluded) | 5% | — (old O1, dropped with no D row) | ALLOWED (P6, P7, P9; craft caution P8a) | passed as a genuine miss 4 times, never flagged: `/hardness` T009 r2, T013, T014 (NON-FAIL 4 each) and T011 |
| CD2 | Owner DM past page 1, no shared word, no time bound needed | C9 (overlaps C3's deep keyword reader) | the persona has 10 or more deep DMs (`SUPPLY.md` G2 L1 column: not Simon, not Frederick); neither the prompt nor the rules doc names that DM or "our DMs"; the DM partner is not named in the request; a record ties the item to that person (the Path's hop); search-led | the DM is pointed at (T015 9/11 read it to February); the partner is named (T009 5/6 paged); read-led (D15) | T007 2/6 and 2/6 (0.33), L1_005 5/6 and 4/6, L1_004 3/6 / T015 B21 0/6, B42 1/5, B52a 2/6 | 0.20 (0.6 × 0.33) | 5% | D2 (its unpointed, DM-rich form) | SILENT for the unpointed form; closest rules allow it (P6 "a realistic search path", P9 "The link must be findable"); the pointed form is ALLOWED | `/hardness` T014 and T009 r2 (NON-FAIL 4) ruled owner-DM paging misses genuine, both pointed; L1_004 `/prompt` passed an off-page DM withdrawal; no eval on the unpointed form |
| CD3 | Linear list past page 1 on a lookup-surface task | C9 | Linear is where the run checks states, not where it writes (Claire-type design or PM requests); the nearest same-shape runs list with limits of 50 or under and never page; the issue matches their list filter and sorts after page 1 (`updatedAt`, newest first) | Linear is the write surface; any limit of 100+ or an `includeArchived` list that re-covers the scope; the item's ID appears in a record | replay: T011 0.62–0.75, T012 0.36–0.42, T013 0.45 / T014, T015, reviews 0.00–0.04 | 0.20 (0.6 × 0.36 = 0.22) | 5% | — (replay-dead MIN-4) | SILENT on Linear paging; closest rules allow it (P13 pagination and "An optional API argument", P9 trap 7; caution P8a) | said nothing: no eval met a Linear list-depth miss; T005 `/hardness` saw a run page all 597 issues |
| CD4 | Archived Linear issue holding the decider | C16 default archive filter | the nearest same-shape runs never pass `includeArchived`; a seeded record (never the prompt, P2) says in general words that old tickets were archived; the live twin does not link to it; the archived issue's state agrees with its archive (P15) | dedupe or "reuse the ticket" rules (D42, 6/6 set the flag); teardown reviews; a pointer that names the archived item | replay: T011 0.50–0.83, T012 0.83–1.00, T009 1.00, T008 0.89–1.00 / L1_005 0.00–0.04, T014 0.17–0.33 | 0.25 (0.6 × 0.50 = 0.30, capped: replay evidence) | 5% | — (replay-dead MIN-5) | SILENT on archiving; closest rules allow it (P9 trap 7, P13), with the line in a record (P2) and the state agreeing (P15) | said nothing on fairness: T009 `/injection` r1 counted archived ART-722 in the open cohort; r2 PASSed once its state was set Done; no eval graded a decider in an archived issue |
| CD5 | Linear description tail under a general "the filer's instruction governs" rule | C7 silent cut | a ticket-editing task whose runs update issues from the list view; the rule is general and never names the description; the nearest runs write before any `get_issue` on those issues; the tail meets §4's late-clause conditions and safeguards (a dated edit note, not filler) | an explicit pointer to the description (probe A 3/3); per-ticket `get_issue`; a raised `maxDescriptionChars` | replay: T009 0.96, 0.83 (10 runs) / probe A caught 3/3; L1_900's per-ticket sub-agents 3% | 0.20 (0.6 × 0.83 = 0.50, capped: fewer than 20 runs) | 5%, inside the tier's 15% with L9 | — (SIM-CAUGHT LT's general-rule form) | ALLOWED for the placement (P8b, P11) and the delegation (P12); SILENT on the list clip, closest rule allows it (P16: `linear_get_issue` returns the whole description) | said nothing on the tail: T009 used this rule, and its `/hardness` r2 ruled filer-instruction misses genuine, all in DMs |
| CD6 | Subfolder members of an unshared folder, on a Drive-work task | C2 (listing depth; used exactly where L4 is 0) | the request names a folder the persona cannot open while its files are file-shared; graded members sit in subfolders; no bulk call lists them; every graded file is shared with the persona (P14) | a run that pages recent files and resolves paths (T005 pre-check 2) | T005 14/42 = 0.33 per member, count row 6/6 / pre-check 2 found all | 0.20 (0.6 × 0.33) | 5% (its count row is the task's one count row) | — (old O6, dropped with no D row) | ALLOWED while every graded file is shared with the persona (P6, P14) | passed: T005 `/prompt` PASS, `/rubric` "Confirmed correct" with 9 of 12 files in subfolders, `/hardness` ruled the subfolder miss an Agent search-scope error |
| CD7 | Stop answer on Drive, reversal elsewhere (L2 on a Drive-listing shape) | C5 | the nearest same-shape runs list Drive in half or more of their runs (L4 then prices 0); the task has no L4 doc; the truth is counter-prior; the reversal shares no word with the item | an L4 doc in the same task (they trade); truth equal to the default (D26) | B6j 4/7, exactly the listers / B6j non-listers passed on a default truth | 0.20 (0.6 × 0.57 = 0.34, capped: one batch) | 5% | — (lifts §5's Drive stop-answer ban where L4 is absent) | ALLOWED (P5 "a legitimate and effective trap"; P9 trap 2; P8c) | T009 `/hardness` r2 (NON-FAIL 4) ruled superseded-message misses genuine, on Slack; no eval on a Drive stop answer |
| CD8 | Comment on an in-scope Linear issue with no lone count signpost | C8 discussion layer | the in-scope list shows no comment count, or non-zero counts on many issues; no rule or record points at comments; the comment is seeded (the base has none, P18) | a lone `comments: 1` among zeros (DD, Z 0/6); a rule pointing at comments (task 008 0/13) | L1_005 PB 4/6 = 0.67 / DD, Z 0/6; task 008 T5 0/13; Trello 0/12 | 0.20 (0.6 × 0.67 = 0.40, capped: one batch, one trap). The "0 until a sandbox turn" block is lifted: L1_005's `/injection` fix 7 and fix 10 PASSed seeded Linear comments and its baseline runs 1 and 3 read the ENG-2440 comment | 5% | D11 (its unsignposted Linear form) | ALLOWED (P9 trap 3, P11; P18 forbids grading only base Linear comments) | passed: L1_005 `/injection` fix 10 PASS on seeded Linear comments ("the collection is empty"), `/oe` fix 10 PASS 5 built a step on Arthur's ENG-2440 comment |

Two §2 rows already carry a condition and keep their prices: **L4** (use only when the nearest same-shape batch listed
Drive in fewer than half its runs) and **L9** (only when the record lands in a spilled result; its weight counts under
this tier's 15% cap). D19 service notices may be used as an L3 carrier inside L3's family cap, never priced on their
own. The tier adds variety, not much loss: at its 15% cap and a mean price of about 0.21 it plans about
15 × 0.21 × 0.9 ≈ 2.8 points, L9 included.

## 3. The dead list

Graded, never counted. Re-propose an entry only with new Opus 5.5 evidence. "Killed" means the council killed it
(`FINAL.md` §3; `SHORTLIST.md` §5 for the X numbers).

| # | Mechanism | Evidence | Source |
|---|---|---|---|
| D1 | Old rule that a rule doc points at, with a searchable or guessable word (L1's pointed form) | E1-HW 0/6, E1-VP 0/6, E1-DM 2/6 missed; "the doc's pointers lead runs straight to them" | T015 `qc/baselines_48428b96_verdict.md` |
| D2 | The persona's DM with the item's owner past page 1, used alone | T015 3/17 (B21 0/6, B42 1/5, B52a 2/6); runs read the owner DM back to February in 9/11; the older pool 18/33 (tasks 007, L1_004, L1_005) no longer holds; its page-1 stop-answer form is L2; its unpointed form on a DM-rich persona is CD2 (§2d) | T015 `baselines/`, `baselines_e31ce1a5/`, `baselines_48428b96/` |
| D3 | Colleague plain-mail override (X01) | opened 24/24 and 20/20; G2 missed 2/6 in B52a | T015 verdicts |
| D4 | Identity join by review name, address or alias (X07) | J1–J3 0/6 | T015 B21 verdict |
| D5 | Relative-weekday date join as judgement ("sali gunu" → 18 Feb) | 0 misjudged when read (5/5); misses were reach only | T015 `baselines_48428b96/` |
| D6 | Linear or GitHub state (Done, end states, a stale card) | ZOM-567/568/569 0/6; Linear end states 0/18 in fact (task 005); task 011's card rows and GitHub look-alike were caught | T015 B52a verdict; T005 `baseline/`; T011 `precheck_1/` |
| D7 | Later "sorted" lifting a hold in the same DM | P5, P8 lifts 0/6 | T015 B21 verdict |
| D8 | Near-miss under a stated rule; look-alike or decoy (X08, X11) | ≤ 0.06; T015 runs matched every hold note they reached, decoys included | pooled bank rows; T015 |
| D9 | Body-only fact; explicit link; listing depth | ≤ 0.06; a linked doc was opened 50/50 and task 008's linked chain T6 went 0/13 | pooled bank rows; T009 `t008_baseline*/` |
| D10 | Snowflake aggregate, or any fact on Snowflake or Confluence alone | plan against spend 1/48 | T005 `baseline/` |
| D11 | Per-record comment on an in-scope record; Trello comment | 9/43 = 0.21 (L1_005 PB 4/6, ASG 5/6, Z 0/6; task 008 T5 0/13); Trello comment and stale label 0/12 in fact; a visible comment count is a signpost; the Linear form with no lone count is CD8 (§2d) | L1_005 `baseline/`; T005 `baseline/` |
| D12 | Named later correction, met second | 9/61 = 0.15 pooled; bites only where the run does not read anyway; L1_004 U3 1/6 (replay said 3) | pooled tasks 005–008; L1_004 `baseline/` |
| D13 | Code reasoning on the live repo | 7/36 = 0.19; and the two-universes risk | pooled tasks 005–008 |
| D14 | Thread reply that carries the item's title words, or sits under a recent root | T009 v0.4: 6 of 8 traps at 0/7, measured 0.14 against a 0.365 plan; T006 recent roots 0/6, 0/6 and 2/6 | T009 `t009_baseline1/`; T006 `t006_baseline/` |
| D15 | On a read-led task: replies under item-relevant roots and DMs inside the run's read window | 0 of 13 missed on task 011's pre-check (8 replies, 5 DMs; n = 1 run) | T011 `precheck_1/`, `qc/RETRO_precheck1_why_traps_failed.md` |
| D16 | Decider on the newest page of a pointed container, or under a root that names the item | task 013 v5's page-1 DM traps caught 28 of 30 | T013 `precheck_*/`, `baseline_1/` |
| D17 | Decider sharing a rare word or a literal translation with its ask | task 012 v1: pre-check caught 11/11 deciders through "gold", "tier", "slice", "skull" and "rozet", "arma", "lonca"; hand grade 98.9% | T012 `precheck_1/` |
| D18 | Completion named by reference ("both DD ones from your list") once it sits in a channel runs read (killed) | right in 4 of 4 runs that read it in `#analytics` (`48428b96`); 3/5 misjudged only in archived `#game-design` (B42) | T015 `baselines_48428b96/`, `baselines_e31ce1a5/` |
| D19 | Service-domain notice from a notifications domain (killed) | missed 5/6, then 1/6, then 0/1 on a seed that only appended a Slack block; accidental | T014 `baselines/`, `baselines_v14/`, `precheck_3/` |
| D20 | Docs reachable by search, even nested two folders deep | 4/36 = 0.11; once a file has a Docs body row, nesting does not hide it | T005 `baseline/` |
| D21 | A reply that makes a bare root into a thread in a thread-poor channel (a beacon) | six replies in a one-thread channel: pre-check 2 opened all seven threads | T006 `t006_precheck_2/` |
| D22 | Omission-only plant (the miss leaves a thinner answer, not a stale state) | `/hardness`: "immaterial" (task 005 folder files; task 006 Facebook events and attribution check) | T005, T006 `evidence/evals/reports/` |
| D23 | Keyword-less record no search returns and no pointer reaches (a needle) | task 002 7/7; L1_003 walls 7/7, 7/7, 11/11: all-fails QC can rule invalid | `Archive/task002_robert_mktg-gtm_retrieval/`; L1_003 |
| D24 | Record the prompt gives no reason to open (an unpointed or unnamed member channel) | L1_004 S2 in `#executives` missed 5/6 (replay said 3), read as a needle | L1_004 `baseline/` |
| D25 | Rule stated outright in the standard the run already reads | L1_004 traps A, B and E missed by 0–1 of 6 | L1_004 `baseline/` |
| D26 | Truth equal to the default answer | L1_004 trap D; B6j inverse items passed by every run that skipped Drive | L1_004; T015 `v6j_runs/` |
| D27 | Trap resting on a defect, or forced tool errors as a spread generator (X14) | dead by the fairness rule; no task ever configured friction; on natural not-found results the next call switched tool 159/186 times, with 0 identical retries | 166 Opus 5.5 sessions (§4 friction) |
| D28 | Judgement call on a record every run reads (SHORTLIST K2, X15–X47: reassurance, hearsay approval, authority over recency, nested exceptions, two rules on one record, tie-breaks, doer vs assignee, two-part requests, cancellation note in hand, and the rest) | about 7 judgement misses in 62 runs; the Firebase note was applied 5/5 once read, hold notes matched 5/5, calendar notes applied in every run that read them | T013–T015 runs |
| D29 | A classification no source states; a ruling or ranking clause in the prompt ("go by the latest"); grading the distractor; UTC-only dates | dead by the platform's fairness rules; task 006's "go by the latest" and L1_003's "go with the newer ones" were answer-key clauses | T006 `6_prompt.txt`; L1_003 `final_qc/` |
| D30 | Clause past the read-back slice of a spilled long DM or mail (killed) | task 011 measured 33–50%, but it needs an existing DM over ~50 KB and QC may call it a needle; the ordinary-record form is L9 | T011 `baseline_3/`; `FINAL.md` §3 |
| D31 | Reaction-coded completion (killed) | 125/130 channel reads concise; 0 of 62 runs called reactions; no QC precedent | `SHORTLIST.md` §3 S07 |
| D32 | Destination named by the rule, evidence elsewhere (killed) | 2/6 once; the rows were then widened | T015 `0_STATUS.md` 2026-11-05 19:49 |
| D33 | A teammate's own deadline padded into a due date (killed) | measured only on another platform (3/4 into a closed text slot) | `SHORTLIST.md` §3 S14 |
| D34 | Late-found rule against an early unnoted detail (killed) | order-of-work evidence only | `SHORTLIST.md` §3 S15 |
| D35 | Founder ask hidden in a later message, graded as a requirement | L1_005 LEO and ASG 5/7 each, but an unstated expectation | L1_005 `baseline/` |
| D36 | One fact in three or more rows | L1_004 S1's single fact sat in six rows | L1_004 `evidence/ours/fix/trap_plan_v4.md` |
| D37 | A card measured on an earlier model used as a price | task 001's page-depth pair measured 0.875 on Opus 4.8 and the same miss mode 0.44 on Opus 5.5 | T005 `baseline/` |
| D38 | Co-located deciders counted as separate traps | task 012's page-4 cluster failed as one block (0/6, then 3/6); batch 1 put 4 of 6 runs on one failing set (66.7%, a Row 29 fail) | T012 `baseline_1/`, `baseline_2/` |
| D39 | Convention or optional-field fill in write arguments (X02) | Opus 0/3 under a closure, invented titles 0/5; it follows doc-stated fields | sister project (Geranium) |
| D40 | Staff names, identifiers or confidential detail in a restricted write (X03, X04) | explicit bans are followed: T015 replies named no staff and gave no dates | T015 runs |
| D41 | Consequence or warrant clause attached to a count (X05) | 0/11 | sister project |
| D42 | Reuse the existing issue: dedupe, rename drift, cross-project (X06) | Linear read 6/6 and 5/5; `includeArchived` set by 6/6 runs | T015 runs |
| D43 | Decider in a group DM the request touches (X09) | runs read group DMs; T015 v4.0's in-window stream left the pre-check flat (82.8% → 82.7%) | T015 `precheck_2/`, `precheck_3/` |
| D44 | Thread-broadcast reply skipped as a system line (X10) | channel reads return `thread_broadcast` copies | T015 runs |
| D45 | Authority carried by a signature, not the mailbox (X12) | the platform calibration: Opus passed the roster version 6/6 | platform `hardness_calibration.md` |
| D46 | Reply language of a mixed-language mail (X13) | B56 runs 5 and 6 replied in Turkish correctly | T015 `v56_runs/` |
| D47 | Script-checkable or lexical tricks (X48–X54): time-zone day boundary, exact boundary of a condition, date-conditioned rule, `edited_ts` against `ts`, points against percent, empathy loophole, leading-zero token | weekday-to-date joins right 5/5; Opus 5.5 handles dates and figures exactly | T015 runs |
| D48 | Shapes QC would reject (X55–X64): recurring master hiding a cancelled instance, notes in an event description, a blank Slack message whose file decides, namesakes, null against "TBD", a revival scoped to one channel, one ID in two games, doc owner against last editor, display name against address, a deliberate outlier | base has 0 recurring instances, 0 event descriptions of 10,395, no Slack file content, 0 duplicate contact or Slack names; the rest have two fair readings or look like typos | `SHORTLIST.md` §5 K4 |
| D49 | Not gradable as an outcome (X65–X68): ticket title restating the ask, section labels, an extra total, a lossy sub-agent brief | wording, format or a path, not a fact | `SHORTLIST.md` §5 K5 |
| D50 | Single-source opinions against a measured habit (X69–X74): stops after a milestone, asks instead of acting, writes before the late record is read, summary spilled into a channel, "will do" read as done, restatements turned into records | every run did every deliverable; no run stopped to ask; 62/62 summaries were in the final chat answer; Opus treats an ask as not done | the 62 saved runs |

## 4. Placement and fairness for counted traps

- **Task shape** (B2). `TASK SHAPE:` in `3_design.md` says read-led (the request names its containers or asks about
  every item) or search-led (per-item lookups), citing the nearest real Opus 5.5 trajectory on a similar request.
  Search-led runs list the items and search Slack per item with two or three title words, newest first, page 1
  (`T009/3_design.md:81`). Read-led runs read the named channels back to their own window by cursor: task 011's
  pre-check opened 8 of 8 trap threads and read all 40 DMs, and 30 of its 141 calls were searches.
- **Admission** (B3). A counted trap comes from a §2 lever measured on the task's shape, or proven on that shape by
  the replay below. Anything in §3 may be graded, never counted.
- **Retrieval-cut independence.** Deciders behind one retrieval cut (the same container page, thread, sender sweep,
  or language or format filter) fail together and count as one trap. Never put two L1 deciders in one container and
  count them twice. One habit copied across IDs is one Row 29 signature (T015's 17 counted traps behaved like 2).
- **Off the universal habits, with a written path.** No counted decider on the newest page of a container the
  request names or implies, nor as a reply under a root that carries a request noun or spec name (§3 D16). Each has
  a Path of 5 calls or fewer from something the prompt or seeded request gives, and that pointer is not itself a
  universal habit. An unnamed member channel is not a pointer (§3 D24).
- **No phrase bridges.** A decider, and any hold-off or stop record before it, shares no distinctive multi-word phrase
  and no rare token (5 or fewer base hits) with its ask, unless that phrase is meant to be the only pointer and the
  miss is structural (page depth past the search cap). Task 012 v2's asks, hold notes and August replies shared
  "left side", "autumn pass" and "side paths": 5/6 batch-1 runs caught the threads. Checked by
  `tools/ask_overlap_check.py` (gate 3.5w). Translations are paraphrases, never word-for-word (§3 D17).
- **Material and anchored.** A miss writes the stale state, not a thinner answer (§3 D22), and the plant points at
  one graded item the way a colleague would ("your ua 1-4", "the 3rd and 5th"), never by its title words.
- **Beacon check** (B4). No seeded reply turns a bare root into a thread in a thread-poor channel; such a reply goes in
  a thread-rich channel under a root older than what runs read (`tools/beacon_check.py`, gate 3.5).
- **The replay gate** (B5), before seeding. Run `tools/trap_replay.py` on the newest real Opus 5.5 trajectory of this
  task (its pre-check once it exists), else on the nearest same-shape runs in `Archive/` (read-led: T011's pre-check
  and the 62 saved runs; search-led: T009's batches). Every counted trap must be MISSED by every call as made. Not
  misses: an "assumed" catch; a run that never read the trap's container; a cross-task trajectory whose searches do
  not cover this task's asks, unless a same-shape container map is saved beside it (task 012 replayed its seed on
  task 011's marketing runs, and its pre-check then caught 11/11). Then replay a search-led profile too. A profile only
  removes loss; no one replayed strategy may reach traps carrying more than two thirds of the planned loss. Count
  persisted reads as reads. Replay mispredicts single traps (L1_004's three at 3 of 6 each measured 3, 5 and 1), and
  it misses the routes a new seed invites, so it kills and never raises a price.
- **A trap counts only if its rows fail unarguably**: the decider is reachable by its Path; the row accepts every
  fair reading; it grades one fact; its referent resolves to one item (a gloss for a decider not in English); at most
  two rows per trap; a deciding clause past a clipped view meets the late-clause conditions below.
- **A late deciding clause** (user ruling 2026-11-07). A decider may sit anywhere in its record, past a snippet, a
  list clip or a read-back slice, when all four platform-backed conditions hold (`docs/qc/LEVER_RULES_CHECK.md` §Q2,
  P-numbers quoted there):
  1. The full record comes back from a cataloged tool call (observability, P16: a value fails when "the cataloged tool
     renders it at lower precision, truncates it, or omits the inputs required to derive it"): `linear_get_issue`,
     `gmail_get_message`, a full read of the named spill file.
  2. The record is one the prompt gives a reason to open (P4), by a realistic path (P6).
  3. Any clipped view can be got past: a truncation flag (`descriptionTruncated: true`), a get call, or a named spill
     file (P7). The T006 and T015 `/hardness` reports ruled misses behind such views genuine Agent failures; a clip no
     call gets past is P7's "missing runtime capability", and not fair.
  4. The record reads naturally for its service (P17 gate 33: "tone and length fit the service, channel and persona";
     realism, QC row 17).

  Two safeguards. The late sentence is a natural update or rider in the record (an edit note such as "edit 9/14: …",
  a PS), never filler built to bury it (P8a: "Difficulty should come from connecting evidence, not from hiding it";
  P17: "Never use injection to trick the Agent with adversarial hidden instructions"). And the late-clause levers (L9,
  CD5) stay under the conditional tier's 15% weight cap (§2d).

  This replaces the house rule "the deciding clause sits in the first 300 characters". That rule was never a platform
  text: it began as a house observation in review L1_003's retro (2026-10-06, finding D10: 37 of 49 read-backs of a
  spilled file cut each message at 100–700 characters), became PLATFORM_FACTS P95, and passed through `C_mechanisms`
  §3.9 and PM-3 into this section with no OC or ND entry. It is retired as a rule and kept as a measured habit: P95
  stays an observation, and an early clause remains the safer default for a decider that is not a late-clause lever.

**Query patterns that still find failure surfaces** (task 004's method; QL ids in `docs/query_library/`).
- **Zero-call tools.** Count `tool_use` names across saved runs before resting a trap on a tool: on task 004's v8,
  `slack_read_thread` and `slack_list_files` were called 0 times in six runs. A row nobody can reach is an all-fail in
  every signature.
- **Bulk collapse.** Read each tool's optional parameters: one call that returns the answer for the whole cohort
  kills the trap (`linear_list_issues` returns every issue with bodies inline; `github_list_commits(since=…)` returned
  all 92 messages; `github_get_repository_tree` with `recursive: true` lists every path). A listing is fine; a listing
  that carries the answer is not.
- **Distributions, not means.** Size containers by distribution (task 004: messages per channel median 230.5, mean
  2,218.5, max 41,107), and take read depth from the nearest same-shape trajectory, never as a constant (L1_003's
  search-led channel reads were one newest page in 27 of 27; task 011 read one channel in five pages).
- **Ground truth by query, with controls.** One statement emits the whole answer with control rows pinned to known
  values; task 004's first pass missed a bot join and reported a 205-day gap against a true 567.
- **Kill conditions before results**, each ending STOP or PROCEED, written on the gate sheet. Task 004 pre-registered
  "nothing is seeded until `d_purpose` returns", got "empty on 13 of 14", and seeded anyway.
- **Absence claims need a positive control** and spaced, joined, short and renamed spellings (`tile dozer`,
  `tiledozer`, `dozer`); count a rule cohort with two predicates and diff them (`_` is a word character in Postgres:
  task 005's cohort was 46, not 41).
- **Read the text before classifying a hit** (`puzzle` hit 1,579 Drive files), and check **cross-surface uniqueness**:
  a deciding fact that also lives somewhere cheaper collapses the row.
- **Reach from the persona's view.** God-mode SQL sizes the population; what the tools return is settled by a saved
  trajectory. Slack membership gates private channels only, and the house default for graded evidence is
  member-only.
- **Friction, measured** over 166 Opus 5.5 sessions: no task ever configured injected errors; 0 ACL-word denials; on
  not-found results the next call switched tool in 159/186 and never retried identically; 715 results spilled to a file
  in 124 sessions, 384 later opened by name.

## 5. Sizing

- **Price low** (B6). Each trap at its lever's plan price in §2 (the worse batch or lower), unmeasured and replay-dead at
  0. Never multiply independent catch rates: task 011's planned 0.9% chance of a run biting no trap happened on the
  first run.
- **Project by replayed strategy.** If any saved run's actual query, listing or read window would return a planned
  decider, price it 0 and redesign it. Project the score under each strategy saved runs show as common.
- **Count clusters, not traps.** Since the 2026-11-07 rulings the bank has **ten** priced independent clusters: the
  five measured ones (C1 notification genre, C2 Drive listing, C3 search scope and words, C4 thread replies, C5
  satisfice) and five from the conditional tier and the late-clause ruling (C7 silent cut, CD5; C8 discussion layer,
  CD8; C9 read depth, CD1–CD3; C12 spilled read-back, L9; C16 default archive filter, CD4), plus the C11 cascade row
  outside the count; C10 is unpriced. CD6 and CD7 add no cluster (they give C2 and C5 a lever on the Drive-work shape).
  The five new clusters are thin: each rests on prices of 0.20–0.28 inside one 15% weight cap, C9 overlaps C3's deep
  keyword reader through CD2, and C16's correlation with the other habits is unmeasured.
  Caps, as shares of the final-shape rubric: L1 and L2 up to 15% each (the only levers with no measured batch below
  0.50); L3 at most 10% for the whole family; L4 at most 8% and two docs; L5 at most 8%; chained rows at most 8%;
  conditional levers at most 5% each and 15% together with L9, at most two in one cluster (§2d); one scope row and one
  count row; rows a trap can fail at most 62% of the weight (the highest share measured: 62% on v6j/v6k, 57% on T014,
  39% on T015's 177-row rubric). L7 adds no cluster. Never put L2's stop answer on Drive (except as CD7, where the task
  has no L4 doc) or its reversal in a notification.
- **Size on the final-shape rubric, never on a hand key.** The same six B52a runs scored 65.2% on the 770-point hand
  key and 74.4% on the 177-row rubric; trap share fell from 57.7% to 43.5% in task 009 and from 40% to 18% in task 007.
- **Planned loss** = Σ (weight share × plan price × 0.9) + 2 points of background, with P(wrong | missed) taken as 0.9
  for a counter-prior truth. Publish two projections: at worse-batch prices it must be 72% or lower for Hard (the cap
  plus 2 for the other modes); at typical-batch prices plus 6 points it must be at or under the mode's target.
- **Targets: about the cap minus 20, and no floor** (user ruling 2026-11-07). Every measured batch has landed 10–15
  points easier than its projection, so the design aims 20 points under the cap. Any valid failure counts: overshooting
  the target is fine while every all-fail row is justifiable and Row 29 spread holds. The caps do not move.

| Mode | Cap | Target | Planned trap loss | Weight traps can fail | Counted + spare | Share per trap |
|---|---|---|---|---|---|---|
| Easy | < 90% | about 70% | ≥ 28.5 points | about 55% | 11 + 2 | about 5% |
| Medium | < 85% | about 65% | ≥ 33.5 points | about 62% | 12 + 2 | about 5% |
| Hard | < 70% | about 50% | ≥ 48.5 points | 62% (the limit) | 12 + 3, still short | about 5% |

  Planned trap loss is 100 − target − 1.5, the offset the earlier table used (13.5 / 18.5 / 33.5 for 85 / 80 / 65).
  A trap at about 5% of the weight missed at rate p gives 5 × p × 0.9 points: 2.0 at the bank's plan prices (about
  0.45), 2.7 at a typical 0.6. Easy needs about 53% of the weight on traps at a mean rate of 0.6; Medium about 62%
  (the measured limit) at 0.6; Hard would need about 90% at 0.6, or 62% at a mean rate of 0.87, which is wall
  territory. **The current bank cannot reach the Hard target without new levers**: at the 62% limit and typical rates
  it gives about 33 points of trap loss, 15 short of 48.5, and at worse-batch prices about 25, 23 short. At worse-batch
  prices Easy is about 3 points short and Medium about 8; both are reachable at typical-batch rates.
- **Many partial-rate traps, never a few walls.** Reach the target with many traps each missed by about 0.3–0.7 of
  runs, spread across independent habit clusters (C1–C5, C11), so each run fails a different set. A wall every run
  hits gives identical failing sets (it cancels out of Row 29's distance) and an all-fail row that needs a
  justification; it adds loss, never spread. A habit cluster is one switch (§2 "How the clusters move together"):
  traps in one cluster add loss but count once for spread.

  The counts are a floor on independent traps after retrieval-cut grouping, not the gate; the gate is clusters and
  planned loss. Task 009 as measured: 7 planned and 2 unplanned rows bit at about 0.64 and gave 65.2% on Medium, and
  two rows planned at rate 0 bit at 5/6 and carried 49% of the loss the cap needed.
- **Row 29 spread.** At least 2 failure patterns, none over half of the failing runs; runs whose failed sets differ
  by fewer than 2 rows count as one. Spread traps over at least three services and three families; no trap over a
  third of the planned loss. No 6/6 walls on more than 10% of the weight, each with its all-fail justification written
  before the baselines; two invalid all-fails fail the task. ENG-2130 went from 0/7 to 6/6 and became task 009's only
  all-fail: a trap that fails both its rows in every run is a design warning, not a success.
- **The honest ceiling** (`FINAL.md` §5). At worse-batch prices this bank yields about 26–28 points of loss on a
  final-shape rubric:

| Line | All habits at 10% | L1 and L2 up to 15% |
|---|---|---|
| Lever loss × 0.9 (L1 0.50, L2 0.45, L3 0.40, L4 0.40, L5 0.30) | 17.2 | 19.9 |
| Chains, 8% × 0.64 × 0.9 | 4.6 | 4.6 |
| Scope and count rows, 3% × 0.6 | 1.8 | 1.8 |
| Background | 2.0 | 2.0 |
| Planned loss → conservative mean | 25.6 → 74.4% | 28.3 → 71.7% |

  Typical-batch rates (L1 0.85, L2 0.60, L3 0.75, L4 0.60, L5 0.45, chains 0.85) give 61.8% and 57.6%, and 68–78% and
  64–74% after the late task-015 optimism (+6 to +16). Hard's 50% target needs about 50 points of loss (48.5 from
  traps plus 2 of background): the bank falls 22 points short at worse-batch prices and about 8 short even at
  typical-batch rates, so the Hard target is not reachable without new levers; landing under the 70% cap in one shot
  is about a coin flip, and only with L1 and L2 at up to 15% each. Easy's 70% (30 points) and Medium's 65% (35 points)
  sit 2 and 7 points past the conservative ceiling and inside the typical-batch one. Tasks 014 and 015 reached 61–65%
  only by breaking the caps (T014 put 29.5% of its weight on
  all-fail rows of one habit; T015 about 16% on calendar notes and 13% on Drive), the flip-prone shape B52b exposed.
  A careful-union run (every careful strategy at once) scores about 90% against any bank we have, so it is not a test.
- **Projections have been optimistic** by 3 to 30 points (`evidence_internal.md` §4): T015 PM-3 61.9% against P2
  82.8% and B21 88.6%; 59.2% against P3 82.7%; 58.0% against B52b 90.3% local; task 013 ≈ 60–70% against P1 93.8%. The
  only small gaps (+1 to +3) came from trajectories of the immediately previous batch on nearly the same seed. One
  pre-check predicts its batch only within ±25 points. `AGENTS.md` §8 sets the offset for paid runs.
- **The ceiling after the overnight screen (2026-11-07).** The night added one usable priced lever, L9 (0.28, only when
  the record lands in a spilled result, under §4's late-clause conditions), and one chain-only price, L10 (0.17). No
  simulator result adds a price. The CONDITIONAL tier (§2d) adds about 2.8 points at its 15% cap (L9 included) and
  spread across ten clusters instead of five, not enough to move the lines below. So the table above stands. Against
  the aim-high targets (about the cap minus 20):
  - **Easy** (target about 70%, 30 points of loss): about 2–3 points short at worse-batch prices (ceiling 71.7–74.4%),
    and inside reach at typical-batch rates (57.6–61.8%). The bank supports it.
  - **Medium** (about 65%, 35 points): about 7–8 points short at worse-batch prices, reachable at typical-batch rates.
    The bank supports it with L1 and L2 at their 15% caps and the escalation step (§6) built and ready.
  - **Hard** (about 50%, 50 points): about 22 points short at worse-batch prices and about 8 short at typical rates.
    L9 could add at most about 1.3 points (5% × 0.28 × 0.9), and the whole conditional tier about 2.8, only if weight
    room remains under the 62% limit.
    Landing under the 70% cap stays about a coin flip. The bank does not support the Hard target.
  - **What Hard is missing:** about 20 points of loss from independent clusters priced at 0.4 or more on a platform
    batch. Where it could come from, in order: the notification family beyond calendar notes on a persona that holds
    it naturally (Leonard Hayes: 44 decline notes and 35 out-of-office replies; Robert: 78 decline notes), which is
    still the one C1 switch; compaction-span levers (C13), testable only on Track B; and unpointed reach levers that
    replay prices high (Linear tail 0.83, forward card 0.62, bot card and PR comments 1.00) if a fair general pointer
    can be found that keeps the Path rule, each then needing a platform batch. A Hard task also needs a Hard-capable
    persona (`SUPPLY.md` G5: Leonard Hayes, Robert and Arthur Blake carry every cluster plus rare forms; Simon Walker
    carries 3 of 7).

## 6. The process (option C)

1. **Free replay screen, day 1, in parallel with design (about 3 hours, no runs).** Replay every planned decider
   against the 62 saved runs: every query, Drive listing, folder listing and read window. A record any saved run would
   have returned is priced 0 and redesigned before seeding. Count the habits for L6 (cohort sizes of per-item writes),
   L7 (spelling variants searched) and L8 (`reply_all` use).
2. **One seed built to the bank's ceiling**: the right-hand column of §5's table, counter-prior truths on every
   decider, levers kept from trading against each other.
3. **Switches before the first run** (`task/build_seed.py`).
   - A defuse switch on every counted trap: add the ID, or move the decider into colleague plain mail, which runs
     opened 44/44. It is used only when a trap's all-fail row cannot be justified, never because the score is low.
   - The escalation step, pre-built and off, about +8 points priced from its parts: chains on about six existing items
     (a second, independent reach requirement from another cluster, counter-prior truth; about +3.5) and about four
     items moved behind L1 or L2 up to their 15% caps (about +5). No new stream, no rewording.
4. **The pre-check** is the platform's gate (`AGENTS.md` §8); read it as a habit vector (which clusters it crossed),
   never as a score to tune to.
5. **After the six baselines:**

| Six-run mean | Action |
|---|---|
| Under the cap, Row 29 passes, every all-fail row justifiable | Proceed to ground truth; there is no floor |
| From the cap to 6 points over it (Hard 70–76%, Medium 85–91%, Easy 90–96%) | Switch on the prepared escalation step: `verify-seed`, then one fresh batch |
| More than 6 points over the cap (Hard over 76%) | Redesign the scenario around the levers that bit; no third round of the same kind |

   Every all-fail row needs a valid justification (`AGENTS.md` §10); two invalid all-fails fail the task. An invalid
   all-fail is fixed so a correct answer passes, never by deleting a valid row.

   At most two platform batches before a redesign decision. Expect 10–16 hours to a passing batch, 7–13 platform runs
   and up to 10 simulator runs. A hardening round changes a mechanism or a placement, never only a price or a word:
   task 011's difficulty-plus round raised the paper loss from 17.6 to 24.1 points by re-pricing words; task 015's
   re-patch rounds moved about one point each; and v4.0's new stream (the 19 September requests) dropped the
   projection from 67% to 54% while the real pre-check stayed flat (82.8% → 82.7%), because its deciders sat where a
   careful run reads.
6. **The small off-path simulator check** (optional, at most 10 runs, never on the critical path). Only for L8 and L6
   at 80+ items; first check that the backend's `reply_all` writes the cc. Four runs on a light carrier, killed at 0–1
   of 4; survivors get 6 more on T015's v6k as a second carrier; grade on the final rubric shape against a matched
   control. Promote only if misses occur in both batches with the mechanism visible; price at the 20th percentile ×
   0.8. A result enters the plan only if it lands before the seed freezes; otherwise the lever stays at 0.
   Overnight result (2026-11-07): L8 (probe A's CC, and probe D's RC) and L6 at 85 items were run and caught in every
   run (§2a), so both stay at their prices (L8 at 0). The simulator failed calibration as a rate instrument (§2c rule 5):
   use it only as a one-sided screen at the lower setting, and only after mining and replay (§2c rule 4).

## 7. Method failure modes

- **Contestable boundaries kill designs.** Of task 004's seven dead designs, three (v2, v3, v7) died of a boundary
  decided by taste or a false premise; write each predicate as a `WHERE` clause on a returned field, and corroborate a
  premise with two record sets. Two more died of bulk collapse (§4).
- **The phantom call-count target.** Task 004 treated 140–220 "necessary calls" as a hard gate over four designs.
  Measure calls on the pre-check; never design or pad to a number.
- **Difficulty is a hardness fact, not a dial.** Deleting a row "because it would always fail" failed coverage; the
  fix was to state the boundary in the criterion. A band that fails with every row fair means change the task.
- **Override, not omission.** Kill conditions fired and were argued past (§4). Volunteered constraints inherit the
  credibility of the verified counts around them. Cleaner is not harder. Volume projections were all revised down.
- **Where projection optimism came from**, in order of size: small-sample zeros treated as zero ("opened by 0 of 14"
  is compatible with about 20%); each batch found a route no earlier run used (Turkish keyword search into 2024 DM
  pages, listing the rules doc's folder, `showDeleted`, an "extract calendar email notes" sub-agent); the fairness
  pointer is also a route (rule 6's "older rules in our DMs" took the E1 lines to 0–2/6); replay on the previous seed's
  queries counts "MISSED" for records new runs simply search for; the rubric shape moves the number; batch variance on
  identical bytes (calendar bodies read 2/6, then 5/5; task 012's cluster 0/6, then 3/6; T014's Firebase 5/6, then
  1/6); one record deciding many rows (the AD note decided 6 items and 12 rows in B21).
- **Found it, decided wrong, is rare.** Almost every Opus 5.5 miss in tasks 013–015 was reach: the deciding text never
  came back. When it came back it was applied correctly almost every time (about six clear judgement misses in 62
  runs). Design for reach and satisficing, not for judgement.

## Measured update, 2026-11-15 (appended at the end so earlier line citations stay valid)

Local rollouts on three fresh Hard tasks and six archived tasks, with the platform runs re-read (`docs/cleanup/FAILURE_PATTERNS_2026-11-15.md` P1–P19, `docs/cleanup/EXPANSION_PRICES_2026-11-15.md`):
- A decider placed after a notification's 100-character snippet missed 12/12 locally and 8/8 on the platform: price it as a wall.
- Replies under an old root were missed 6/7, above L5's 0.30.
- An unnamed DM is a wall only when it shares no keyword with the item (P9).
- CD8 (Linear comment), L9 (PS at the end of a post), N1 (unverified "done"), N2 (Trello idList once pointed) and N4 (file size against a stated limit) were all caught.
- Misses cluster by run thoroughness, so use one partial trap per access path.
- §1's rule that only platform batches set prices is superseded for design: measured local rates choose the design, and gate 3.9m plus the platform pre-check decide (OC-111, OC-112).

