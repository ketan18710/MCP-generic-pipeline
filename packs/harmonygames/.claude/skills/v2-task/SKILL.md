---
name: v2-task
description: Works a HarmonyGames (Original Conference) evaluation task stage by stage from AGENTS.md §3 (assignment, explore, design, seed and prompt, validate, ground truth, prove it, submit), running the repo tools and the stage gate, and stopping at each stage's gate with a pass/fail line, the evidence file and the next action. Use when starting a new HarmonyGames task, continuing the one in task/, resuming at a named stage (for example "resume at Validate" or "do the trap plan"), or when the user brings an assignment, sandbox files, query results, eval reports, trajectories or a verifier page.
---

# v2-task: work a task stage by stage

One file serves both tools: Claude Code loads it from `.claude/skills/v2-task/`, and Cursor reads the same directory.
Edit only this copy. The folder keeps its old name; the rules are `AGENTS.md`, and this skill adds none.

## 1. Find the task and its stage

1. The working folder is `task/` unless the user names another.
2. A new assignment (a taskId or attempt id that differs from the one in `task/1_assignment.md`) always starts at
   step 0 (`AGENTS.md` §3, stage 0).
3. Read `task/0_STATUS.md` and `task/VERSIONS.md` first (`AGENTS.md` §2), never a summary of an old chat. If
   `task/0_STATUS.md` does not exist, step 0 has not run.
4. Run `python3 tools/stage_gate.py task --next`: its line is where the task stands and who acts next.
5. If the user named a stage, go there, but first confirm the earlier stages pass (`stage_gate.py task --stage <N-1>
   --no-save`). If one does not, say which and ask before going on. Only the user can waive a check, in
   `task/WAIVERS.md`.
6. One chat per stage: if this chat already worked an earlier stage, write the hand-over into `0_STATUS.md` and
   suggest a new chat for the next one.

## 2. Work the stage

Take the stage from `AGENTS.md` §3 (work, budget, gate ids). Copy its steps into a to-do list and work them in order,
opening a detail doc only where the step names it (`docs/v3/RECON_V3.md`, the checklists, the council briefs,
`docs/AUTHORING.md`, `docs/query_library/`).

- **Before editing any artifact**, run `python3 tools/versions.py status`. A FROZEN or LOCKED artifact is not edited:
  local findings go to `versions.py advise`; only a saved platform FAIL or HARDEN reopens it (`AGENTS.md` §5).
- **Agent work:** query templates filled and checked, findings, the entity and evidence ledgers, the design and TRAP
  PLAN from the bank, `build_seed.py` and the manifest, the seed readiness pass, the prompt, Oracle Events and rubric
  under the Mode B records, every tool run, arithmetic.
- **Design:** the bank first, then `TASK SHAPE:`, the TRAP PLAN, the replay gate, `trap_plan_check.py` PASS. No seed
  until the replay gate passes. A difficulty addition is a new mechanism or placement, never a re-priced word
  (`AGENTS.md` §8).
- **User work** (the agent cannot do it): Explorer pastes when no dump is loaded, sandbox turns, portal evals and
  follow-ups, the pre-check and baselines, builder entry, submit. Every hand-off is a `tools/handoff_table.py` table;
  portal evals use `--freeze <cmd>`, after `local_gate_check.py task --cmd <cmd>` PASS. Then wait, and work on what
  does not depend on the result.
- **Every eval:** save the report verbatim, send the same-chat follow-up, record the result with `versions.py result`,
  one fix batch in our words, confirm in the same chat (`AGENTS.md` §4).
- **Reviewer briefs** you write for subagents say that each finding is labelled FAIL-EVAL, FAIL-QC-ROW-n or ADVISORY,
  and that advisories do not block (`AGENTS.md` §5).
- Save every returned result to its path before reading it; run `cap_check.py` on every SQL result.

## 3. Update the status

After each step that changes state, and at each stage start and end, append to `task/0_STATUS.md`: an ISO time with
zone, the stage, what changed, the files written, and any decision with its evidence. Keep the Status table in
`task/README.md` current from saved evidence only.

## 4. Stop at each stage's gate

Run `python3 tools/stage_gate.py task --stage <N>`. At each stage's gate, print this block, append it to
`task/0_STATUS.md`, and stop for the user when the next action is theirs:

```
GATE <stage>: PASS | FAIL | UNVERIFIED
evidence: <file path(s)>
next: <one concrete action, and who does it>
```

On FAIL or UNVERIFIED, do not go on: the next action is the fix, the measurement, or the stop that `AGENTS.md` names
(a third round of the same eval, or 1.5× a stage's budget).

```
GATE Design: FAIL
evidence: task/3_design.md TRAP PLAN; task/findings/trap_replay.txt (trap T2 caught 6 of 6 runs)
next: agent re-places T2 from the bank where the saved runs do not look, then replays again
```
