# Standing delegation for a self-running pipeline

Approved by Ketan, 2026-11-01 (03:55 IST, in chat: "i approve"). `AGENTS.md` §2 "Start of every task" points here.

## What the user gives

The task brief at the start: the assignment (all eight axes of `docs/templates/1_ASSIGNMENT_V3.md`), the persona, the
universe date, the difficulty mode, any constraint, and the dump file for that date if there is one.

## What the agent decides alone (and logs, with its evidence, in `task/0_STATUS.md`)

- Step 0: archive check and moving the last task out, when the `diff` against its `Archive/` copy is clean (an
  unexpected difference is still a stop for the user).
- Every recon query, every design choice, every trap: adding one, dropping one that the checks or the projection say
  will not hold, re-placing one, and sizing the plan to the mode's target (`docs/BANK.md` §5).
- Every artifact the Mode B records already let it write: the prompt (`2026-10-30_prompt_author_statement.md`), Oracle
  Events (`2026-10-02_oracle_events_author_statement.md`), rubric criteria (`2026-09-28_rubrics_author_statement.md`),
  the time estimate (`2026-10-06_time_estimate_author_statement.md`).
- Questions the rules leave open: the agent picks the reading the eval text supports, writes why in
  `docs/v3/DECISIONS_V3.md` as a house choice, and goes on. It does not wait for the user on a design question.

## What still needs the user

- Platform actions: the sandbox turns, every paid portal eval and its follow-up, the pre-check, the baselines, the
  verifier page, the submit. The agent prepares each as a hand-off (`tools/handoff_table.py`) and says what it waits for.
- Spend: any eval that the $350 budget rule (`AGENTS.md` §4) does not cover.
- An unexpected Step 0 difference, a persona that fails the still-active check, a dump parity FAIL.

## What the agent never does

- Waive, skip, reorder or rule away a failing stage-gate check (`tools/stage_gate.py`); only the user writes
  `task/WAIVERS.md`.
- Tune the task to the baselines, delete a valid criterion to pass a band, or paste eval-written text (AGENTS.md §4).
