# Design pre-mortem council: the chief's sheet (V3, once the seed's cheap checks pass, OC-99)

**When** (OC-99, `AGENTS.md` §3 stage 3). Once per design, after `task/5_seed.sql` is built from it and the cheap checks
pass on those bytes (stage gate 3.2 to 3.6: seed replay, beacon, reach, the design gate, `prompt_check`), and before the
sandbox verifier and any portal run. A design that fails a cheap check goes back to stage 2 without a council. Again
only for the briefs whose inputs changed (a trap replaced, a fact added, a pointer moved).

**Who.** The drafting agent fills the inputs and runs this sheet; four **fresh** subagents each get one brief and
only the files the brief names. The drafting agent never writes a verdict file. Local agents only: nothing here
draws on the portal budget.

**Why.** A Unique Ground Truth, conflict or realism failure found by `/prompt`, `/injection` or QC costs a portal
round (and often a re-seed, a re-run `/injection` and a re-run `/prompt`); found here it costs a design edit. The
four briefs are the four classes that caused most extra rounds: data and coherence (47 re-runs), UGT (27), difficulty
too easy (27+), and our own seed defects (the 2026-10-21 re-run census, summarised in `docs/v3/RECON_V3.md` §1).

## Inputs (paths under `task/`)

| Input | Brief |
|---|---|
| `3_design.md` (graded items, deciding records, pointers, trap plan, seed plan, call estimate) | all |
| `5_seed.sql` and `5_seed_manifest.md` (the built bytes; where the design's prose and the seed differ, the seed is what ships) | all |
| The reach result (`qc/reach_<sha8>.result.json`) and the persona profile (`queries/profile/`) | PM-3, PM-4 |
| `1_assignment.md` (persona, tier, mode, cap and target, competency and function) | all |
| `findings/entity_ledger.md` | all |
| `queries/recon_r1/*.result.json` and digests (I3, R1–R5) | PM-1, PM-3 |
| `queries/recon_r2/*.result.json` and digests (R6a, R6b, R7a–e, R8) | PM-1, PM-2, PM-4 |
| `queries/recon_r3/*.result.json` (R9, R10) if run; otherwise PM-4 marks items 3–4 OPEN until hand-off 3 | PM-4 |
| `sandbox/<date>/` split recon bundle (`data/parity.csv`, `conventions.md`, `repo.md`, `binary.md`, `confluence.md`) | PM-1, PM-2, PM-4 |
| `findings/trap_replay_*.txt` (`tools/trap_replay.py` on saved Opus 5.5 runs) and the step L notes | PM-3 |
| The real-run replay (`docs/BANK.md` §4, the replay gate B5: the newest real Opus 5.5 trajectory of the task, or the nearest same-shape one in `Archive/` with its container map) and `tools/trap_plan_check.py` output on `3_design.md` (OC-89) | PM-3 |
| `6_prompt_points.md` if it exists (points only; never prompt wording) | PM-1 |

## Run

1. Copy each brief (`PM1_fair_readings.md`, `PM2_second_sources.md`, `PM3_trap_bite.md`, `PM4_seed_realism.md`)
   to a fresh subagent with its inputs. Each writes `task/qc/premortem/PM<n>.md` in the brief's table format.
2. Read the four files. Every row is PASS, FIX (what a pass needs, never wording) or KILL (the item leaves the
   design). Write `task/qc/premortem/DISPOSITIONS.md`: one line per FIX or KILL with the design change made, or
   "contested" with the reason.
3. A contested FIX goes to one more fresh subagent with the brief, the row and the contest; its ruling stands.
4. Re-run only the briefs whose inputs the changes touched.

**Finding labels.** Label every finding (every FAIL, UNSURE, FIX or KILL) with one of: FAIL-EVAL (it fails the eval
text: quote the line, with file:line), FAIL-QC-ROW-n (it fails QC row n of `docs/qc/QC_SPEC.md`: give n) or ADVISORY
(anything else, including what only a stricter reviewer might raise). Each brief puts the label in its verdict cell. Advisories
never block: they go to the decision list, not into a fix.

## Pass rule

The pre-mortem passes when all of these hold:

- No open FIX or KILL in any PM file (each is fixed in the design, or ruled by the extra subagent). A FIX or KILL labelled
  ADVISORY does not block: it goes to the decision list (`tools/versions.py advise`).
- After KILLs, the trap plan spans at least three services and three families (counted over every fair planned trap, a
  rate-0 one included), no trap carries more than a third of the counted loss, and no replayed strategy catches more than
  two thirds of it (B5). Every counted trap has a shape-matched bank citation and `trap_plan_check.py` prints PASS
  (OC-89). PM-3 reports its projected loss and score, but neither is a pass rule: paper projections missed measured
  scores by 20–30 points in both directions (OC-111, `docs/cleanup/PIPELINE_FIX_2026-11-15.md`).
- Every graded fact has a PM-2 disposition: single source, or settled by a seeded record that answers that exact
  claim (OC-59), or a closed set of readings the rubric accepts (OC-68a). No fact rests on a record whose export and
  live values differ, and no graded fact rests on repository file content unless the export and live agree (OC-56).
- PM-4 shows no seed row outside the base shape, invariants, voice, hours or chronology it names, and rows 9–10 (the
  seeded request and the whole set) pass.

Record the result in the status block as `pre-mortem: PASS <date> (PM1 n/n, PM2 n/n, PM3 n/n, PM4 n/n)`.

## What it does not replace

The readings test before `/prompt` (OC-70), `rubric_lint` and the checklists, the rubrics-stage council gate and the
same-chat follow-ups all stay (there is no separate team QC bot any more: the portal review is the QC check, OC-81).
The pre-mortem is earlier and cheaper; it is not a substitute.
