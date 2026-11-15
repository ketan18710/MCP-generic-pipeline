# Contrarian critique (Grok): the shortlist will not land a one-shot Hard task

Evidence file outranks the shortlist wherever they disagree. Prices below use that file's counts. The worked example in `PLAN.md` §2 (43.5 points of loss, 56.5% projection) is the portfolio under attack.

## 1. PROVEN: four of the six die on a careful next-task run

A "careful" Opus 5.5 run is not one habit. The saved batches contain two thorough strategies, and they do not travel together.

- **Notification reader.** On seed `48428b96`, batch B52a failed every calendar item (6/6). Batch B52b, same bytes, read note bodies in 5/5 runs (three of them read 10–14 notes) and failed the graded calendar items in 2/5. `gcal_list_events` with `showDeleted` showed up in B52b runs 4 and 5 and again in B6j runs 4 and 5. One sub-agent brief was "extract calendar email notes."
- **Deep keyword / lister.** B52a and pre-check 4 pulled 2024 DM lines by Turkish keyword search. Listing recent or shared Drive files caught every unnamed doc in 8/8 task-015 runs. Those same B52a runs still failed the calendar wall.

The thorough retriever of one kind is the failing run of the other kind. A synthetic union of both is harsher than any real run, and it is the union the plan's "≤ 72%" test silently assumes.

| Lever | What a careful next-task run does | Price in the plan | Price the evidence supports on the next task |
|---|---|---|---|
| P1 old rule, no searchable word | Defeats it once the task is fair | 0.60 | 0.20 |
| P2 notification body | Defeats it in the reader batch | 0.50 | 0.40 (worse identical-seed batch); ~0.15 if `showDeleted` or an extract-notes brief becomes the batch default |
| P3 unnamed Drive doc | Defeats it with one list call | 0.50, or 0 if the work lists Drive | 0.40 on a late-015 shape; ~0.07 on a 014 shape |
| P4 stop answer, then reversal | Falls for it | 0.50 | 0.45, and it cancels P3 when the reversal sits on a notification |
| P5 old-root thread reply | Misses it only while the reply shares no search word | 0.35 / 0.45 | 0.35 |
| P6 owner DM past page 1 | Defeats it | 0.45 paired | 0.18 |

### P1 is the unfair version of a dead lever

Task 014's 75/75 is five deciders the prompt's own time words ("notices from 2025") pushed outside every search. Pre-check 1 bounded every query to 2025. That is a pointer-free wall. The fair version, a rule that points at the line and a line that holds a guessable word, is already measured dead: E1-HW 0/6, E1-VP 0/6, E1-DM 2/6 (evidence §3 row 2b). Evidence §4.3 states the mechanism: the fairness pointer is the route. Task 009 paged a named DM partner in 5/6. A Hard task that states the rule, which QC requires, hands the careful run the route that turned 75/75 into 0–2/6. Planning price 0.60 is a haircut of the unfair measurement. The fair measurement shrinks as (2 + 1.8) / (18 + 6) ≈ 0.16 on the three E1 rows, or about 0.20 if task 012's page-4 cluster (9/12, and that cluster itself flipped from 0/6 to 3/6) is allowed in.

### P2 is one switch, and the switch has already flipped on identical bytes

13 of 39 task-015 runs read at least one calendar-note body. That understates the batch problem. B52a put 125 of 770 hand-key points (16.2%) on calendar items and all 26 of those rows all-failed. B52b failed the same family's graded items in 2 of 5. Runs that read the note applied it (B52b runs 1, 3, 5; B6j run 4; Firebase 5/5). So a reader batch does not "miss half the notes." It misses the notes it did not open, and a batch that opens ten or more bodies, or calls `showDeleted`, clears the carrier.

The printed price 0.50 sits above the worse of the two identical-seed batches (2/5 = 0.40). Shrinkage from the pooled 32/39 down to 0.50 never passed through that worse batch. Calling 0.50 a lower bound reverses the inequality.

### P3 is a single bit, and late batches already flip it half the time

8/8 listers caught every unnamed doc; 23/23 non-listers missed them. Task 014 listed in 14/15 because the work was Drive, so the same lever contributed almost nothing. Inside task 015 the list rate rose from 0 in the early batches to 1/6 (B52a), 1/5 (B52b), 3/6 (B56) and 3/7 (B6j). The plan's 0.50 matches those late batches and does not match the next task whose rules doc lives in Drive: pre-check 4 listed the rules doc's folder and caught the docs that sat there. One list call zeros every P3 doc in that run. At the late-batch list rate of about half the runs, the non-listers share one failing signature on the whole Drive block, which is the Row 29 boundary (50%) before any other trap is added.

### P6 should leave the PROVEN list

Pooled 18/33 = 0.55 is older tasks. On task 015 the owner DM was read to February or earlier in 9/11 runs (B21 5/6, B42 4/5), and the lever's own task-015 count is 3/17 ≈ 0.18 (T1 0/6, then 1/5, then 2/6). The paired "page-1 stop answer" price of 0.45 cites task 009, not the model behavior on the longest recent task. The worked example then hides P6 inside C3 and prices that whole cluster at P1's 0.60. Open question 6 is already answered by 3/17: demote it. A careful keyword run defeats it.

### P4 survives, and it spends the same runs as P3

Task 009 v0.6 (mean miss 0.64 over 7 traps, none dead) is the clean measurement, and it is the one PROVEN case of stopping on a plausible answer. B6j's 4/7 is a different object. The inverse items failed in exactly the runs that opened the Drive stop-answer ("sent") and never opened the later calendar note ("bounced"). The runs that skipped Drive took the rules-doc default and passed. That is reach on the reversal, anti-correlated with P3: the lister fails P4 and passes P3; the non-lister passes P4 and fails P3. Adding C5's 9.0 points to C2's 5.0 points counts one switch twice whenever the reversal sits on a notification or the stop answer sits on Drive. A careful lister falls for P4. A careful notification reader clears it.

### P5 is the durable one

`slack_read_channel` returned 0 ordinary replies across 37 runs, so the hiding place is a tool fact, not a habit that flipped between B52a and B52b. It dies when the reply carries the item's words (task 009 v0.4, 0/7) or the task is read-led (task 011, 0/8), and task 012's thread flipped from 1/6 to 4/6. Price the old-root form at the pooled 0.35, and keep the no-shared-word constraint. Do not price 0.45.

### Real expected loss if one habit flips

Two different "flips" are being averaged into the 0.50 prices. They are not the same size.

**Against the printed example, a flip from 0.50 to the worse identical-seed batch looks small.** C1 is 14% of weight priced at 0.50, so 7.0 points. A reader batch at 0.40 returns 5.6. The projection moves from 56.5% to 57.9%. Drive going from "half the runs list" to "the batch lists," the task-014 outcome, deletes C2's 5.0 and moves the projection to 61.5%. Either one, alone, stays under 70. This is the arithmetic that makes the example look safe, and it only works if the printed prices were already lower bounds. P1's 0.60 and P2's 0.50 are not.

**Against the flip that was actually measured, the stake is about 10 points.** On the B52a hand key the calendar block was 125/770 = 16.2 points, failed by 6/6, then failed by 2/5. Recovered score = 16.2 × (1.0 − 0.4) = **9.7 points**. A 65.2% batch becomes about **75%**, over the cap, from one habit, on identical bytes. B52b's 90.3% local mean is a fatter rubric and is not this 9.7 points; the item-level comparison is the 9.7. The example avoids that only by capping C1 at 14% of weight and pricing it at 0.50 in advance. Task 015 did not hold that cap, and the highest-ranked SCREEN items (S04, S05, S06) are invitations to load the same cluster again.

**If the next task draws one thorough strategy, the example's three unstable legs move together inside that strategy, not one at a time.**

| Careful strategy (already observed) | Levers it clears | Points removed from the 43.5 | Projection left |
|---|---|---|---|
| Notification reader, B52b-style, and the reversal was a calendar note | P2, and P4's B6j form | 7.0 + 9.0 = 16.0 | 72.5% |
| Keyword lister, B52a-style, rules doc in Drive | P1, P6, P3 | 9.0 + 5.0 = 14.0 | 70.5% |
| Synthetic union of both, which rule 3 requires | P1, P2, P3, P6, and P4 if the reversal is mail | 21.0 to 30.0 | 77.5% to 86.5% |

Rule 3 says the careful-union run must still score ≤ 72%. Zeroing C1+C2+C3 in the example leaves 22.5 points of loss (C5 9.0, C4 3.6, C11 3.2, C10 2.4, C7/C9 2.8, background 1.5), which is a **77.5%** run. The worked example fails the plan's own union test. Nobody ran that subtraction.

Replacing the printed prices with the next-task prices from the table above, and keeping the example's weights:

| Cluster | Weight | Evidence price | Loss |
|---|---|---|---|
| C5 P4 | 18 | 0.45 | 8.1 |
| C3 P1 fair + P6 demoted | 15 | 0.20 | 3.0 |
| C1 P2, worse identical-seed batch | 14 | 0.40 | 5.6 |
| C2 P3, late-015 list rate | 10 | 0.40 | 4.0 |
| C4 P5 | 8 | 0.35 | 2.8 |
| C11, cascade, see S01 | 8 | 0.25 | 2.0 |
| C10, see S09 | 8 | 0.15 | 1.2 |
| C7/C9, S07 killed, S02 only | 8 | 0.15 | 1.2 |
| Background | | | 1.5 |
| **Total** | | | **29.4 → a 71% projection** |

That 71% is before rubric dilution (section 4). One further notification flip, from 0.40 down to a `showDeleted` batch at ~0.15, removes another 14 × 0.25 ≈ **3.5 points** and prints **74%**. The real expected harvest from this portfolio is about **29 points, not 43.5**. The 14-point gap is the same size as task 015's late optimism (+13 to +16), which is a check that the haircut did not go far enough.

## 2. SCREEN: seven kills, four merges, four keeps

Same-habit pairs are merged even when a probe could remeasure them. A probe that remeasures a collapsed batch is how the 27-hour loop starts. Expected miss is the rate to put in a plan after a fair rule is written, not the raw rate of an unused tool.

| ID | Verdict | Expected Opus miss | Reason |
|---|---|---|---|
| S01 | KEEP, as the one count row, not as cluster C11 | 0.30 | 85 lines failed 4/7 and 22 lines failed 2/6, one task, accidental. Part of that is reach cascade (scope rows went 6/6, 7/7, 7/7 on the same misses). Fair if the prompt asks for one line per item. It does not supply an independent Row 29 signature. |
| S02 | KEEP | 0.30 | The only measured judgement lead: D2G "both DD ones from your list," read and mis-joined in 3/5 (B42). The 3/5 also sat in an archived channel, so 0.44 mixes reach. Once the line is in a channel the run already reads, and the rules doc says a reference to the persona's list closes the item, expect about 0.30. QC will attack a reference that two readers can resolve differently; the probe's first product is a blind reading, and a split reading kills it. |
| S03 | KEEP | 0.35 | Task 011, "skate board," 3/6, one line. Same cluster as P1 (a keyword reader), so it does not add a cluster. QC accepts a natural second spelling; a planted diacritic-stripped name is the X64 gotcha. |
| S04 | MERGE-WITH P2 | 0.40, one cluster with P2 | An RSVP decline note is a calendar notification whose snippet shows scheduling words. B52b read calendar notes 5/5. A second carrier inside C1 does not survive the batch that flips P2. |
| S05 | KILL | 0.15 on a careful next task | The only count is accidental and it collapsed: Firebase notices 5/6, then 1/6, then 0/1, on a seed that differed by an appended block (6/13 pooled). The collapse is the measurement. The filter habit (`-from:notifications…`, 14/39 in 015 and 5/15 in 014, and 7/7 in B6j) is H1's switch. Promoting S05 double-counts C1 and imports a lever whose later batches already cleared it. |
| S06 | MERGE-WITH P2 | 0.20 | An out-of-office reply is the same genre switch. It also sits on the owner's thread, and colleague mail was opened 24/24 and 20/20. A run that opens the owner reads the cover's name and, given a one-assignee rule, applies it (Firebase 5/5 once read). The miss requires skipping a reply in a thread the careful run opens. |
| S07 | KILL | unfair at ~0.9; ~0.10 if the rule names reactions | 0/62 runs called `slack_get_reactions`; 125/130 channel reads were concise. That is an unused tool, not a miss under a stated rule. Naming reactions in the doc teaches the call and kills the lever. Leaving them unnamed produces a 6/6 wall whose all-fail line cannot be justified: the persona's UI shows a reaction, the default tool response drops `reactions_json`, and no graded rule told the agent to call a second tool. Same defect the shortlist used to kill X51. Open question 7 is the kill, before any probe. |
| S08 | KILL | 0.15 valid | 187/244 read-backs cut at 250–500 characters, so the habit is real, and the shortlist already bars it from being a wall. The decisive clause is past the slice the agent chose to read, inside a result that was returned in full. That is a needle. Grading only runs whose trajectory shows a slice makes the outcome depend on the run's reading style, which is not one fair outcome. Do not pad a DM to 50 KB to create the spill. |
| S09 | KEEP, one write lever for the whole of C10 | 0.15 | 0 `reply_all` in 481 replies is the base rate of a tool no task had required. Explicit write rules are followed (Geranium 0/3 under a closure; 015 replies obeyed the staff-name and date bans). The on-instruction evidence is the destination slip, 2/6, and those rows were widened under QC. Expect a similar slip rate for a cc the doc names in one sentence, about 0.15, and spend one probe slot to confirm the reply tool does not already honour `Reply-To`. |
| S10 | MERGE-WITH P4 | 0.30, or ~0.10 inside the rules doc | "A later, narrower rule with no shared word" is P1's placement plus P4's stop answer. One run said "Rules are now complete." The rules doc itself was applied to every routine item in every batch, so a second clause inside that doc is cleared by the runs that already read it. A second clause elsewhere, with no shared word, is another P1. It is not an 11th cluster. |
| S11 | MERGE-WITH P1 | 0.25 | Self-imposed `after:` windows are C3, the same switch as P1. A first contact that falls outside the period the prompt named is a contradiction, and QC should reject it. The fair residue is a mail inside the prompt's period and outside the model's tighter margin (3 runs in 015). That is a thin slice of C3, not a new lever at 0.39. |
| S12 | KILL | ~0.10 after QC | Measured 2/6, then the rows were widened because a QC-facing review would not hold "1:1 DM, not the group DM" (`0_STATUS.md`, 2026-11-05). Rule 7 had already named the destination. Rewriting the sentence repeats a row the last review removed. |
| S13 | KILL | ~0.10 | The tier-B citation is inverted. Evidence §2 item 19: Opus 4.8 exact derived totals over 133 PRs failed **0/6**. The shortlist says 6/6 missed. Evidence wins. The row is also the same cascade as S01, and figure traps are already in the K3 kill list (X52). |
| S14 | KILL | ~0.10 | Geranium's 3/4 is a closed text slot with no overriding rule. The same project: under a closure, 0/3. HarmonyGames has to state the due-date rule or the row has two fair answers. The stated rule is the condition under which the habit died. A structured due-date field is a weaker version of the same closure. |
| S15 | KILL | ~0.15 | It contradicts the kill of X71. Runs read the set and the rules, then write in batches. The rules doc is applied to routine items before the writes. A detail that stays wrong has to live in a record they never re-open, which is reach, priced as P1 or P5. One run's order of work is not a rate. |

After this cut the independent habits left to build with are: notification genre (P2, absorbing S04 and S06), Drive listing (P3), search scope (P1, absorbing S11, with S03 as a second word inside it), thread replies (P5), satisfice (P4, absorbing S10), one reference-join (S02), one scale count (S01), one write-care slip (S09). That is eight names and about **six clusters that can fail on different runs**. C1, C2 and C3 still flip. S02, S09 and S01 are the only additions that can sit outside them, and none of the three is priced above 0.30. The plan's "at least two clusters outside C1–C3" has to be P4, P5 and S02. S07 and S08 were carrying that job in the example's last row, and both are unfair.

## 3. The 55–57% plan is a second 27-hour loop, moved in front of version 1

It is not achievable as a one-shot landing inside 65–70%.

The error direction is the reason. Of the projection gaps in evidence §4, the late ones on task 015 are +6, +7, +16 and +32 against a 58% projection, plus +3 for the v6 simulator against the previous batch. Dropping B52b's 90.3% because that rubric is not comparable still leaves +6, +7 and +16. A plan printed at 56% therefore lands at about 62%, 63% or 72%. One of those three is already over the cap. That is P(mean < 70%) ≈ 0.67 on the comparable history, under the plan's own 0.8 gate. Adding the early-round gaps (+13 to +30) makes it worse. The two cases that ran too hard (task 014 pre-check, −14; task 013 pre-check 2, −20) are the minority.

"Build above target, then remove" prepares for the minority error. Removal is cheap only before the six baselines, and the historical miss is a score that is too high, which removal cannot fix. The fix for a too-easy batch is new content. New content whose deciders sat where runs already read left task 015's score flat (v4.0), and re-patches moved about one point a round. Those two sentences are the 27 hours. The plan forbids rewording, then spends the hours before version 1:

- 6 calibration runs, and if the anchors miss ±0.20, an open-ended simulator debug.
- 5 probe seeds × 3 runs = 15, plus 6 top-up runs.
- 6 rehearsal runs.
- Then the platform pre-check, then an escalation of one or two modules, then six baselines.

That is about 33 simulator runs before the first real measurement, on the platform harness, so they are the same kind of run task 015 already burned (39 task-015 trajectories to get from 93% to 65%). Task 015 went through on the order of seven seed generations (v0.2, v2, v4, v5.2, v5.6, v6j, v6k) in 27 hours, roughly four hours a generation. Five probe seeds plus a rehearsal seed is another generation cycle of the same length, spent on candidates section 2 just merged or killed.

The rehearsal also does not buy the accurate projection. The only gaps of +1 to +3 came from the immediately previous **platform** batch on nearly the same seed. A simulator is a different harness (open questions 1–3: snippet length, concise reactions, spill threshold, `reply_all`, carrier masking). Evidence §4.4 already says a new context changes what runs search, which is why replay cannot promote. The same sentence applies to a probe bolted onto task 015's seed. Prices measured there transfer with the +7 to +16 error, not with the +3.

### The one process change

**Cancel the probe campaign (calibration 6 + probes 15 + top-up 6 = 27 runs, five new seeds) and put both spare modules in the first platform seed, priced at the worse identical-seed batch, with any one habit at most 10% of rubric weight.**

What that changes, in points and hours:

- Runs not taken: 27 long-horizon Opus runs. At task 015's median of 168 calls, that is the bulk of another 015. Authoring not done: about five seeds, on the order of 15–20 of the 27 hours.
- Pricing rule, so the first batch can actually land: P2 at 0.40, P3 at 0.40 only when a fresh reader agrees the work does not list Drive and otherwise 0, P1 at 0.20, P6 removed, P5 at 0.35, P4 at 0.45 and not on the same items as P3. No SCREEN lever priced above 0 until it has missed on a platform trajectory of this task.
- Weight rule, so the measured 9.7-point calendar flip cannot recur: 10% of the rubric, not 25% of planned loss. A full flip of one habit then moves at most 10 points. The 16% hand-key block is what turned 65% into a mid-70s result.
- Direction rule, so the first error is the cheap one: the two spare modules (about 8 points each) are switched on in seed v1. Printed loss goes from ~29 (section 1's corrected table) toward ~40, a projection near 60% on evidence prices rather than 56% on optimistic ones. If the batch comes back too hard, defuse is a flag in `build_seed.py`, one `verify-seed`, one new six-run batch. If it comes back too easy, the modules are already in and there is no authoring round. Task 015's loop was the too-easy direction plus new writing.
- Stop rule: do not debug a simulator into existence. The first platform six-run batch is the measurement. A pre-check still predicts that batch only within ±25 points (evidence §4), so a single pre-check is not a gate that saves the six.

Worst case under this change: two platform batches (12 runs) and two seed generations, the second being switch flips. That is well under half of 015's 39 runs and on the order of 8–10 hours rather than 27 plus a 33-run preamble. Best case: one batch, because the spares were already on and the per-habit cap kept a flip inside the band.

## 4. Three things the council's arithmetic skipped

1. **The worked example fails rule 3, because P4 and P3 are one switch when the reversal is a notification.** B6j failed the inverse items in exactly the runs that read the Drive stop-answer, and passed them in the runs that never listed Drive. C5 at 9.0 plus C2 at 5.0 is double entry. Zeroing the three unstable legs, as a careful union must, leaves a 77.5% run against a 72% ceiling. The Monte Carlo the plan requires was not run on the example; the subtraction is enough to fail it.

2. **S13's Opus 4.8 rate is copied backwards, and S15 contradicts a kill the same document made.** Evidence §2 item 19 records exact derived totals over 133 PRs as failed 0/6 on Opus 4.8. The shortlist's tier-B line says 6/6 missed. That single inversion is the whole of S13's measurement. S15 (classify every item, then find the rule, never re-read) contradicts the stated reason for killing X71: the runs read the full set and the rules first and write afterward. Two of the fifteen SCREEN rows are unsupported by the evidence file the shortlist says outranks opinion.

3. **Rubric dilution is larger than the levers the plan is tuning, and it is not in the sizing formula.** The same six B52a runs scored 65.2% on the 770-point hand key and 74.4% on the 177-row rubric, **+9.2 points**, with no seed change. Trap share fell from 57.7% to 43.5% on task 009 and from 40% to 18% on task 007 as rubrics grew. The +10 honesty buffer is applied when deciding whether to buy a run, and a 56% median plus 10 is 66%, which still authorizes the spend. It never enters planned loss. A 56% design on a trap-heavy weight vector becomes a mid-60s to mid-70s platform score before any habit flips. Open question 8 asks whether probes should use a final-shape rubric. The sizing formula should answer it now: freeze trap share, and add a dilution term of about 9 points, the only same-runs measurement we have. A 56% hand projection plus that 9 is 65% before the optimistic gap, and 72–81% with the +7 to +16 history. That is the one-shot miss.
