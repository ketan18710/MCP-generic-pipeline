# Method: how difficulty and failure spread are decided

This holds for every project, whatever the platform. The evidence is in `packs/harmonygames/docs/cleanup/` (2026-11-15)
and in `core/bank/`.

## 1. Measure, never project, to decide

- **Paper projections never decide.** Trap prices × counts, council estimates and bank paper prices missed the
  measured score by 20–30 points in both directions on HarmonyGames (tasks 013 and 015 ran easier, 014 and 016 harder).
  A projection may rank candidate designs. It never stops a stage, hardens or redesigns, and no fixed offset corrects
  it.
- **The deciders are measurements:**
  1. Local rollouts (`core/sim/measure_task.py`, gate 3.9m), once the simulator is calibrated for the project (§4).
  2. The platform's own pre-check, where one exists. One pre-check predicts its six-run batch only to within about 25
     points.
- **The pre-check branch** (a single platform run, hand-graded on the draft rubric):
  - at or over the cap, or no planned trap missed: harden, which is binding;
  - within 25 points of the cap: switch on the pre-built harden step;
  - otherwise: proceed.

## 2. What makes a strong agent fail (measured on Opus 5.5)

- **It fails at retrieval, not at reasoning.** Once a deciding record is in its context, it reasons the right answer.
  Reasoning traps die: a half-true "done", a file size against a limit, a status hidden behind an id.
- **Misses come from blind spots in tool output** that the run does not expand:
  - snippets;
  - thread replies under roots;
  - listed but unopened mail;
  - documents no keyword reaches;
  - search pages past the first;
  - records outside the structured scope the run chose;
  - another language.
- **Measure the open rate of each blind spot on saved runs** (`core/sim/expansion_audit.py`), split by features the
  author controls: sender kind, relevance to the prompt, reply count, list position.
  - Strata opened 30–70% of the time give **partial** traps.
  - Strata near 0% are **walls**.
- **Run-to-run variance is mostly one latent factor: thoroughness.** A less careful run misses several traps at once.
  Two traps on the same access path fail together.

## 3. Rules for a design that lands in one shot

1. Price every trap from a measurement on the graded model: a bank entry with evidence for this model, or a local
   probe. Never from paper.
2. Put at most one partial trap on each access path (`core/checks/design_check.py`).
3. Walls carry at most a third of the planned loss.
4. Aim the planned mean below the cap with margin. The simulator's back-test error sets the margin (HarmonyGames:
   ±10 on 5 of 6 tasks, worst case 24).
5. Pre-build one harden step, switched off, before the first measurement.
6. Gate 3.9m measures 8 local runs and must PASS before any paid or platform step:
   - band: at most the cap minus the margin;
   - spread: QC row 29 (at least 2 failure patterns, none over half); walls at most a third of the mean loss;
   - tier: enough tool calls for the platform's horizon.

   A FAIL goes back to design; it is never waived to save time.
7. A local run that writes nothing (it stops to ask) is invalid and re-run once. Report the invalid rate: a high rate
   is a harness gap, not difficulty.

## 4. Trusting a simulator

A simulator is a measurement instrument. It is trusted only after a pre-registered back-test on several past tasks
(`SIMULATOR_BUILD.md` §5). These rules hold:
- **Grader calibration comes first:** grade the platform's own saved runs locally, and require at least 95% cell
  agreement with the platform's verifier.
- **Tune the harness settings on a tune set only, then freeze them.** Then test blind on the other tasks.
- **Pass criteria are written before the runs.** For example: within ±10 per task, ≥70% of the platform's all-fail
  rows reproduced, and calls within ±30%.
- **Report every task's number.** If the test fails, the simulator is a one-sided screen: "too easy" is believable,
  "fine" still needs the platform.

## 5. Evidence hygiene

- Save every platform output verbatim before analysing it.
- Never paste platform-written text into an artifact.
- Every number comes from a saved file.
- A rule that changes a document's line numbers breaks line citations. Append to the end, or cite by id.
