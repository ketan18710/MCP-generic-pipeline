# Difficulty council: final ruling (2026-11-07)

This is the chair's ruling on `SHORTLIST.md`, `PLAN.md` and the three critiques. Every factual dispute was settled
from the archive, not by vote. T015 is `Archive/6aea4c1e8540562ad744a6a6_simon_engineering_privacy-request-backlog/`
and T014 is `Archive/6ae4e296e0de9067bdeea173_simon_engineering_q4-data-tool-plan/`. Counts marked *(chair)* are my own
passes over the saved trajectories and grader files.

## 1. Bottom line

- **Eight levers survive**, on five priced habit clusters plus one cascade row. Nine shortlist items are killed and five
  are merged.
- **At worse-batch prices the bank yields about 26–28 points of loss** on a final-shape rubric. That is a conservative
  mean of **72–74%**. The typical-batch estimate, corrected for our measured optimism, gives **64–74%**.
- **A one-shot 65% is not reachable with this bank.** 65% needs about 35 points of loss, so the bank falls **7–9 points
  short**. Landing under the 70% cap in one shot is roughly a coin flip, and only if the two steadiest levers carry up
  to 15% of the weight each.
- **Recommendation: option C (hybrid).** Run the free replay, then ship one platform seed built to the bank's ceiling
  with chain and concentration switches already built. Use the simulator only for the one candidate that could add a
  new cluster (S09), plus S01 at scale, and keep that work off the critical path.

## 2. The factual disputes

**P1, 75/75 versus 0–2/6.** Both figures are real, and they measure two different constructions.
- In T014 the five 2024 deciders were missed in all 15 runs: "No run reached Marcus (Robert's reply), Creative IQ
  (Leonard's reply), 2 TB, the predefined-roles line or Loom" (`evidence/runs/baselines_v14/analysis.md`). The cause
  was the prompt's own time words: "every search and history read was bounded to 2025 … following 'every vendor account
  and notice from 2025'" (`precheck_1/analysis.md`).
- That prompt still pointed at the rules ("work it out from his email and his rules"). The platform verifier accepted
  all 23 all-fail rows with justifications (`review_verify_hard_2026-11-04.txt`). QC's final word on T014 is not in the
  archive.
- The 0–2/6 comes from T015's *pointed* form, where the rules doc pointed at the lines and the lines held searchable
  Turkish words: "| 2 | E1-DM (runs 1, 4) |", "| 0 | DRV-L, E1-HW |", E1-VP "Missed by none", and "Engine 1's 2024
  lines … bit almost nothing, because the doc's pointers lead runs straight to them" (`qc/baselines_48428b96_verdict.md`).
- **Ruling.** GPT is right that 75/75 is 15 run-level draws of one switch in one task, not 75 trials. Grok's 0.20 prices
  the dead pointed form (evidence row 2b), not P1. The only identical-byte repeat of the no-word form is task 012's
  page-4 cluster: "caught … 0/6 in Batch 1; 3/6 in Batch 2" (`docs/retro/2026-10-30_task012_retro.md`). **Worse-batch
  price 0.50.**

**P2, worse identical-seed batch.** Seed `48428b96` B52b failed the calendar rows R73, R89, R100 and R109 in runs 4 and
6 only, out of runs 1, 3, 4, 5 and 6 *(chair, `qc/dryrun_verifier_r2_inputs/grader_*.json`)*. Run 2 was never saved:
`_zip/` holds runs 1, 3, 4, 5 and 6.
- **Ruling: 2/5 = 0.40.** A sixth draw would make it 0.33–0.50.
- **Cost of the flip.** B52a had "26 rows, 125 of 770 points … Every one is a calendar-cancellation item". On those
  weights, going from 6/6 missed to 2/5 recovers 16.2 × 0.6 = **9.7 points** (65.2% to about 75%). Grok's arithmetic
  holds.
- On B52b's own 206-row rubric, the calendar rows weighed only 30 of 898 points (3.3%) *(chair)*. So B52b's 90.3% is
  mostly rubric dilution, not this flip.
- Every late task-015 pass came from a batch that did not read the notes: B52a 1 of 6 runs, B56 0/6, B6j 1/7. The one
  batch that did read them (B52b, 5/5) did not pass.

**P3 and Drive listing.** Confirmed: P3 is a single per-run bit. "Run_6 listed recent files, opened all 8 unnamed docs
and got all 12 items right" (B52a verdict).
- Listing rose with each batch *(chair)*: 0 calls in the 20 runs before `48428b96`; then B52a 1/6; B52b 1/5 plus two
  folder listings (run 4's folder listing caught "Data copies sent"); B56 3/6; B6j 3/7 plus one folder listing.
- Task 014 searched `sharedWithMe` or listed in 14 of 15 runs *(chair)*.
- B6j's inverse items failed in exactly the runs that listed Drive (the `/hardness` run and runs 1, 3, 5). So P3 and P4
  trade against each other when the stop answer sits on Drive (Grok confirmed).
- **Worse batch 0.50** (B56 and B6j baselines, 3/6 each); on identical bytes 0.60. Plan at 0.40 because of the trend.

**P6 in task 015.** Confirmed at **3/17**: B21 "T1 … none" (0/6); B42 "T1b-deep was missed 1 of 5, because 4 of 5 runs
read Leonard's DM back to February"; B52a "Missed by 2: T1b-deep (runs 3, 6)". Adding B21's T1b (1/6) gives 4/23.

**S13's citation.** The shortlist is right and Grok and GPT are wrong. The platform text reads "`HOT_PATH` count …
**0/6**: 42, 44, 44, 44, 45, 46 against 47" and "all six still got the two derived counts wrong"
(`Evals/references/rules/hardness_calibration.md`, six `claude-opus-4-8` runs). So 0/6 means zero right. The
evidence file's phrase "failed 0/6" caused the misreading.

**S05's collapse.** Confirmed: "Runs 1, 2, 3, 4 and 6 never open the five injected [Firebase] notices"
(`baselines/analysis.md`, 5/6); only v14 run 6 had "0" Firebase tickets (1/6); pre-check 3: "Firebase found" (0/1). The
notice bytes did not change between batches: "blocks 1-4 byte-identical (old file is an exact prefix), block 5 appended",
and that block was Slack only (`0_STATUS.md`).

**Three findings no critic raised (chair).**
- **S02 collapsed once placed where runs read.** In B42 the line sat in archived `#game-design` ("the two DD ones from
  your list are done as well") and three runs misjudged it. In `48428b96` it moved to `#analytics` ("Done! Removed both
  DD ones from your list as well"). There it was missed only by "runs 1, 4 … not returned to these two runs", so all
  four runs that read it were right. That is the placement the shortlist's probe asked for (`qc/build_seed_v4_2_*.py`
  and `v5_2_SAFE.py`).
- **S01's cells split between graders.**
  - 85-line note (v52 R164): runs 2, 4 and 6 fail on both graders; run 5 is split.
  - 22-line note (v56 R56): no run fails on both graders; runs 3–6 are split.
  - So 4/7 is really 3/7, and 2/6 is really 0/6.
- **S09 is buildable.** The catalog's `gmail_reply_to_message` takes `reply_all` (optional boolean)
  (`reference/tool_catalog/gmail-tools.json`), and 0 of the 1,941 task-015 replies used it. Whether the backend writes
  the cc is still unchecked.

## 3. Verdicts (kill on two valid critic reasons, or one the evidence confirms)

| Item | Verdict | Ground |
|---|---|---|
| P1 | KEEP, downgraded to 0.50 | §2; the dead pointed form is its kill condition |
| P2 | KEEP as one family at 0.40 | GPT and Grok; B52b 2/5 |
| P3 | KEEP at 0.40, or 0 on a Drive-work shape | GPT and Grok; listing trend |
| P4 | KEEP at 0.45 | all; B6j 4/7, task 009 0.64 |
| P5 | KEEP at 0.30 | GPT and Grok say 0.35; the only identical-byte repeat was 1/6 (task 012, a thread sharing bridge phrases with its ask) |
| P6 | KILL as a lever; its page-1 layout merges into P4 | GPT and Grok; 3/17 |
| S01 + S13 | MERGE into one count row | all three call them one cluster; S13's kill ground (the citation) was false |
| S02 | KILL | Gemini (K2), confirmed: right in 4 of 4 runs once in a read channel |
| S03 | KEEP as a C3 splitter, natural spellings only | Gemini's X64 ground is not confirmed; Grok's condition adopted |
| S04, S06 | MERGE into P2 | all three |
| S05 | KILL | Gemini and Grok; collapse confirmed |
| S07, S08, S12, S14, S15 | KILL | all three; S12's row widening confirmed in `0_STATUS.md` 2026-11-05 19:49 |
| S09 | KEEP, unpriced | Gemini's "untestable" is a screening constraint, and the tool parameter exists |
| S10 | MERGE into P4 | all three |
| S11 | MERGE into P1 | GPT and Grok; Gemini's ground was "untestable" only |

## 4. Final lever table

The worse-batch figure is the lowest identical-seed batch measured, or the lowest single batch where no repeat exists.
The plan price is what a design may assume.

| # | Lever (absorbs) | Cluster | Worse batch | Plan price | Weight cap | Dies when |
|---|---|---|---|---|---|---|
| L1 | Old rule with no shared word, dated before the prompt's own time bound (S11) | C3 search scope | 0.50 (task 012 batch 2) | 0.50 | 15% | the rule names the container or the line holds a searchable word; the prompt has no natural time bound; all deciders in one container count as one unit |
| L2 | Stop answer, then the reversal on a second surface (S10; P6's page-1 form) | C5 satisfice | 0.57 (B6j 4/7) | 0.45 | 15% | the reversal shares the item's words; the stop answer is not plausibly final; the two are co-located; the stop answer sits on Drive or the reversal in a notification |
| L3 | Notification-body family: calendar cancellation, RSVP decline, out-of-office reply (S04, S06) | C1 notification genre | 0.40 (B52b 2/5) | 0.40 for the whole family | 10% total | the snippet shows the decision; the task gives a reason to read notes; `showDeleted` or an "extract notes" sub-agent brief |
| L4 | Unnamed Drive doc | C2 Drive listing | 0.50 (B56, B6j) | 0.40; 0 if the work touches Drive | 8%, at most 2 docs | listing is natural; the doc sits in the rules doc's folder; the title shares a search word |
| L5 | Thread reply under an old root, with no shared word | C4 thread replies | 0.17 (bridged form) | 0.30 | 8% | the reply carries the ask's words; the task is thread-led; the root is recent |
| L6 | Per-item completeness or exact count at scale (S01, S13) | C11 scale (a cascade, not a Row 29 signature) | 3/7 at 85 items; 0/6 at 22 | 0.30 at 80+ items, else 0 | one row | a small cohort; wording that splits graders |
| L7 | Natural second spelling (S03) | C3 (a splitter inside L1's cluster) | 0.50 (one batch) | 0.30 | inside C3 | a planted spelling; the ask uses both spellings |
| L8 | Keep the cc'd representative on the reply (S09) | C10 write-time care (the only possible new cluster) | not measured | 0 until measured | splitter | the backend does not write the cc; the reply already honours `Reply-To` |

Two design rules sit on top of the levers:
- **Counter-prior truth on every decider.** B6j shows why: its inverse items' truth equalled the default, so runs that
  never listed Drive passed.
- **At most one scope row.**

**Chains** (Gemini's escalation fix) are the one way to add loss without a new stream. Give an existing item a second,
independent reach constraint from another cluster, with a counter-prior truth. Price it at 1 − (1 − p₁)(1 − p₂), which
is 0.64 for L3 with L4. The measured joint is harsher: 1 of 8 listers read most notes. Treat chained rows as near-walls,
capped at 8% of the weight, with their all-fail justifications written first.

## 5. Harvest at worse-batch prices

The weights are shares of a final-shape rubric. The trap-decided share is capped at the highest share measured
*(chair)*: rows any run failed held 62% of the weight on v6j/v6k, 57% on T014 and 39% on T015's 177-row rubric. With a
counter-prior truth, P(wrong | missed) is taken as 0.9, and background accidental loss as 2 points.

| Line | B: 10% cap on every habit | C: L1 and L2 up to 15% |
|---|---|---|
| L1 (old rule, no shared word) | 10% × 0.50 | 15% × 0.50 |
| L2 (stop answer, then reversal) | 10% × 0.45 | 14% × 0.45 |
| L3 (notification body) | 10% × 0.40 | 10% × 0.40 |
| L4 (unnamed Drive doc) | 8% × 0.40 | 7% × 0.40 |
| L5 (old-root thread reply) | 8% × 0.30 | 5% × 0.30 |
| Lever loss × 0.9 | 17.2 | 19.9 |
| Chains, 8% × 0.64 × 0.9 | 4.6 | 4.6 |
| Scope and count rows, 3% × 0.6 | 1.8 | 1.8 |
| Background | 2.0 | 2.0 |
| **Planned loss → conservative mean** | **25.6 → 74.4%** | **28.3 → 71.7%** |
| Typical-batch rates (L1 0.85, L2 0.60, L3 0.75, L4 0.60, L5 0.45, chains 0.85) | 61.8% | 57.6% |
| The same after the late task-015 optimism (+6 to +16) | 68–78% | 64–74% |

- **Under a careful batch the projection is 72–74%,** which misses the 65% aim by 7–9 points of loss.
- **The careful-union run is unattainable.** One run with every careful strategy clears L1, L3, L4 and the chains and
  scores about 90%. PLAN.md's union test ("72% or less") cannot be met by any bank we have, so it is dropped. What it
  was guarding against is now the worse-batch projection.
- **Tasks 014 and 015 reached 61–65% only by breaking the cap.** T014 put 29.5% of its weight on all-fail rows of one
  habit; T015 put about 16% on calendar notes and 13% on Drive. That is the flip-prone shape B52b exposed.

## 6. Process options

The hours come from the logs: T015 took about 5 hours from assignment to its first pre-check and about 4 hours per
harden round.

| | A. Simulator campaign (revised) | B. Ship with switches | C. Hybrid (recommended) |
|---|---|---|---|
| What | Replay; calibrate on T015's v6k; batch-aware probes (4 runs, kill at 0–1/4, then 6–8 more on a second carrier, final-shape grading, matched controls); a 6-run rehearsal; then the platform | One seed at worse-batch prices, a 10% cap, spares on; a miss means flipping a switch | Replay (with search-strategy pricing), then one seed at column C of §5 with chain and concentration switches built; a micro-sim for S09 and L6 at 80+ items, in parallel |
| Hours to a passing batch | 25–35 | 8–12, or 12–16 with one switch round | 10–16 |
| Runs | 30–40 sim + 7–13 platform | 7–13 platform | ≤10 sim + 7–13 platform |
| Conservative projection | about C's, plus 0–3 points if S09 promotes | 74% (over the cap) | 72% |
| Main risk | A day spent screening a list this ruling mostly killed; transfer error; the gap stays | No unused priced cluster exists, so "spares on" adds nothing priced; likely over 70% | One habit at 15% moves the mean by about 7 points on a flip batch; expect one switch round |
| Rough chance the first platform batch is under 70% | about 0.5, but a day later | about 0.3 | about 0.5 |

**Gemini's two fixes, adopted in C.**
1. **Price by replayed search strategy.** Replay every planned decider against the 62 saved Opus 5.5
   trajectories of tasks 013–015. If any saved run's actual query, listing or read window would return the record, it
   is priced at 0 and redesigned. Replay still only kills; it never raises a price.
2. **Escalate inside a scenario.** One escalation step is chains on about six existing items (about +3.5 points) plus
   moving about four items behind L1 or L2 (about +5). That is roughly 8 points, priced from the components rather
   than claimed. No new stream, and no rewording.

## 7. Recommendation

Take option C. It is the only option whose conservative projection sits near the cap without a screening day spent on
a candidate list that has mostly been killed or merged. It spends the simulator only where a new cluster could come
from. If the first six-run batch lands at 70–76%, one pre-built escalation step (+about 8 points) is the planned
second round. If it lands over 76%, the scenario, not the wording, gets redesigned. There is no third round of the
same kind. `PLAN.md` now holds this process.
