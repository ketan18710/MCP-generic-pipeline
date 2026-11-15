# Plan: a Hard HarmonyGames task against Opus 5.5 (revised 2026-11-07, option C of `FINAL.md`)

Goal: a six-run Opus 5.5 mean under 70%, aimed at about 50% (the cap minus 20), with Row 29 spread and no more than
3 of 6 perfect runs. The levers L1–L8, their prices and their kill conditions are in `FINAL.md` §4. That table
replaces `SHORTLIST.md` §2–§3.

**User ruling 2026-11-07: no floor.** Any valid failure counts, so overshooting the target is fine as long as every
all-fail row is justifiable and the failures stay spread (Row 29). Every measured batch has landed 10–15 points easier
than projected, hence the target 20 under the cap (Easy about 70%, Medium about 65%, Hard about 50%; caps 90 / 85 / 70,
strictly under, unchanged). Reach it with many partial-rate traps (missed by about 0.3–0.7 of runs) across
independent habit clusters, never with a few walls every run hits: walls give identical failing sets and all-fail rows.

The bank's honest ceiling is a conservative mean of about 72% (about 58% at typical-batch rates). **It cannot reach
the Hard target of 50% without new levers** (`docs/BANK.md` §5: 48.5 points of trap loss needed, about 25–33
available). So plan for one switch round, pre-build it, and keep looking for new levers.

## 1. Free replay (day 1, no runs, about 3 hours, in parallel with design)

- **Price by replayed search strategy.** Replay every planned decider against the 62 saved Opus 5.5 trajectories of
  tasks 013–015: every query, Drive listing, folder listing and read window. A record that any saved run would have
  returned is priced at 0 and redesigned before seeding. Replay only kills; it never raises a price.
- **Habit counts on the same runs** for L7 (spelling variants searched), L8 (`reply_all` use; 0 of 1,941 so far) and
  L6 (cohort sizes of per-item writes).

## 2. Design at the bank's ceiling

- **Weights, as shares of the final-shape rubric.** Size on the final shape; never on a hand key.
  - L1 (old rule, no shared word) and L2 (stop answer, then reversal) may carry up to **15%** each. They are the only
    levers with no measured batch below 0.50.
  - L3 (the whole notification family) at most **10%**; L4 (unnamed Drive doc) at most **8%** and at most two docs; L5
    (old-root thread reply) at most **8%**.
  - Chained rows at most **8%**; one scope row and one count row.
  - Rows a trap can fail: at most **62%** of the weight, the highest share measured.
- **Prices:** the plan prices in `FINAL.md` §4; anything unmeasured is priced at 0. Planned loss is Σ (weight × price ×
  0.9) plus 2 points of background.
- **Two projections, both published.**
  - The conservative one (worse-batch prices) must be **72% or lower**.
  - The typical-batch one plus 6 points (the smallest late task-015 optimism) must be **50% or lower** (the target);
    today's bank gives about 57.6% + 6, so a Hard design meets this only with new levers.
  - Drop the careful-union test: no bank can meet it (a union run scores about 90%).
- **Counter-prior truth on every decider.** The truth contradicts world knowledge, the rules doc's default branch, the
  nearest stop answer and act-by-default. A fresh reader who has not seen the decider must not guess it.
- **Keep levers from trading against each other.**
  - Never put L2's stop answer on Drive or its reversal in a notification.
  - Never put two L1 deciders in one container and count them as two units.
  - L7 lives inside L1's cluster and adds no new cluster.

## 3. Build the switches before the first run (`build_seed.py`)

- **Defuse switches** for every counted trap. A defuse means adding the ID, or moving the decider into colleague plain
  mail, which runs opened 44/44. Used only when a trap's all-fail row cannot be justified, never because the score is
  low.
- **Escalation step**, pre-built and off: about **+8 points**, priced from components.
  - Chains: give about six existing items a second, independent reach constraint from another cluster, with a
    counter-prior truth. That is about +3.5 points.
  - Concentration: move about four items behind L1 or L2, up to their 15% caps. That is about +5 points.
  - No new stream, and no rewording.

## 4. Micro-simulator, off the critical path (optional, at most 10 runs)

- Only for L8 (S09, the one possible new cluster) and L6 at 80 items or more. First check that the backend's
  `reply_all` writes the cc.
- Batch-aware screening:
  - Run 4 initial runs on a light carrier. Kill at 0–1 of 4.
  - Give survivors 6 more runs on T015's v6k as a second carrier.
  - Grade on the final rubric shape, against a matched control without the candidate.
- Promote only if misses occur in both batches with the mechanism visible. Price at the 20th percentile × 0.8.
- A result enters the plan only if it lands before the seed freezes; otherwise the lever stays at 0.

## 5. Measure on the platform

- **Pre-check.** It is the platform's required gate: 85% or more stops the task (OC-36). Otherwise it is read as a
  habit vector, never as a score to tune to; one run predicts the batch only within ±25 points.
- **Six baselines** are the measurement. Then:

| Six-run mean | Action |
|---|---|
| Under 70%, Row 29 passes, every all-fail row justifiable | Proceed to ground truth; there is no floor |
| 70–76% | Switch on the escalation step: `verify-seed`, then one fresh batch |
| Over 76% | Redesign the scenario around the levers that bit; no third round of the same kind |

- Every all-fail row needs a valid justification; two invalid all-fails fail the task. An invalid all-fail is fixed so
  a correct answer passes, never by deleting a valid row (OC-15).

- At most **two platform batches** before a redesign decision. Expect 10–16 hours to a passing batch, 7–13 platform
  runs, and up to 10 simulator runs.

## 6. Keep the projection honest

- Log loss retention (observed ÷ planned loss) per lever and per batch in the bank. Record every identical-seed
  repeat; the worse batch is the price.
- Update `FINAL.md` §4's prices only from platform batches of the new task, never from simulator runs alone.
