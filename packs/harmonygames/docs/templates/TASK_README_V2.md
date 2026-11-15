# Task 00N — start here (Spec V2 / V3)

Copied from `docs/templates/TASK_README_V2.md` at step 0. Keep the status block current; the rest
is a map, not a rulebook. The rules are `AGENTS.md`; task state is `0_STATUS.md` and `VERSIONS.md`.

## Status

| Field | Value |
|---|---|
| Assignment | business function · persona · competency · task skill · **tier (Normal / Long-Horizon)** · taskId · attempt id |
| Previous working folder preserved | `Archive/<prev>/`, checked identical on <date> (step 0) |
| Modes | `0_PERMISSION.md`: prompt _ · Oracle Events _ · criteria _ · time estimate _ |
| Stage | Assignment / Explore / Design / Seed and prompt / Validate / Ground truth / Prove it / Submitted (AGENTS.md §3) |
| Trap plan | `3_design.md` TRAP PLAN · planned loss _ against the target gap · spare trap _ · replay on the pre-check _ (AGENTS.md §8) |
| Judges | `/injection` _ · `/prompt` _ · `/hardness` _ · `/oe` _ · `/rubric` _ (PASS / NON-FAIL / FAIL, round N; the portal review is the QC check, OC-81) |
| Budget | `BUDGET.md`: evals used _ · running total $ _ · reserve left _ (stop rules AGENTS.md §4) |
| Pre-check | score _ · per trap (missed?) _ · net calls _ (both ways) · "hard enough?" _ |
| Baseline | mean _ · perfect _ · patterns _ · largest share _ · errored _ · net calls _ |
| Internal gates | design gate: _ · style-leak: _ · pre-mortem: _ · readings test: _ · local gate per command: _ (stage gates 3.5d, 3.5s and 3.6p read these lines: `design gate: PASS <date> <seed sha8>`, `style-leak: PASS <date> <seed sha8>`, `pre-mortem: PASS <date> <seed sha8> (PM1 n/n, ...)`) |
| Hours and rounds | per stage: hours _ · portal runs per command _ · rounds _. In `0_STATUS.md`, one line at each stage start and end with an ISO time and zone (`2026-10-22T14:05+05:30 START Explore`), and one line per portal run with its cause class if it is a re-run (OC-73) |
| Blockers | _ |

## The target

`AGENTS.md` §8: traps sized so the planned loss reaches the target gap, plus the spares, each
independent and unarguably fair, never designed toward a golden run. The bars: the six-run fair-row
mean under the mode's cap (Easy 90, Medium 85, Hard 70), at most 3 of 6 perfect runs, at least two
failure patterns with none over half of the failing runs. Design to the target 5 points under the cap.

## House rules that bite first

1. The ask must need each graded fact, so the service follows from it. The prompt never lists
   services, tools or routes.
2. Rulings and ranking rules sit in a seeded message the prompt points at, never in extra prompt
   sentences.
3. A graded fact resting on repo file content reads the same in the export and live.
4. Graded Slack evidence sits in channels the persona is a member of, unless the design logs otherwise.
5. Pre-check: harden at or over the mode's cap on the draft rubric, or when it missed none of the
   planned traps; otherwise `/hardness` decides, 3–5 proceeds.
6. A handed-off artifact is frozen until its result is saved, and locked after a PASS (`AGENTS.md` §5).

## Folder

The artifact slots are `docs/AUTHORING.md` §1. Start `0_PERMISSION.md` from `docs/templates/0_PERMISSION.md`.
Keep `evidence/runs/` whole: once archived, it joins the trajectory corpus that trap reach is estimated from.

## Tools

From the repo root, with the working folder at `task/`:

| When | Run |
|---|---|
| Design, pre-check | `python3 tools/trap_replay.py <spec.json> <runs dir>` |
| Prompt | `python3 tools/prompt_check.py task/6_prompt.txt --sentences --facts task/findings/entity_ledger.md --universe-date <date>`, then `docs/v3/PROMPT_CHECKLIST.md` and the readings test |
| Oracle Events, before `/oe` | `python3 tools/rubric_lint.py --oe task/8_oracle_events.txt --prompt task/6_prompt.txt` (WARN-only text checks) |
| Criteria | `python3 tools/rubric_lint.py task/9_rubrics.json --prompt task/6_prompt.txt --oe task/8_oracle_events.txt --seed task/5_seed.sql --facts task/findings/entity_ledger.md --facts task/8_evidence_ledger.md` (AGENTS.md §9) |
| Pre-check and baseline calls | `python3 tools/count_calls.py task/evidence/runs/<arm>/ --tier normal` (or `--tier long`); compare the **net** count: blocked and repeated calls excluded, plain errors kept |
| Bands | `python3 tools/review_verify.py task/evidence/review_stub --difficulty easy\|medium\|hard` (`docs/templates/REVIEW_STUB.md`) |
