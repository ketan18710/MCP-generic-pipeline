# 1 · Assignment (V3)

Copy to `task/1_assignment.md` at stage 0. Fill every cell from the task page; nothing here is chosen by
us. The scenario must fit all eight axes (V3 section 0, `docs/instructions/v3/01_overall_task_flow_2026-10-19.txt`
lines 36–63). Mark each constraint **rule** (with its V3 line) or **self-imposed**.

| Axis | Assigned value | What it fixes | Fails when (V3) | Check before design |
|---|---|---|---|---|
| Business function | | The part of the company the work belongs to | Non-fail if ambiguous | The deliverable belongs to this function |
| Persona | | Who asks, and what the agent may read (full name and email, from QL I3) | **Fail if implausible**; never switch personas | Still active at the universe date (QL I3); every graded record is in this persona's view |
| Role | | The persona's job title | **Fail if mismatched** | The ask and its writes fit this title |
| Competency | | The type of work | Non-fail if ambiguous | The work is this competency, even if it is not the obvious match for the title |
| Task skill | | What the agent must be good at | Non-fail if weak | The skill is genuinely exercised (a second skill is encouraged) |
| Task type (tier) | | How large the task must be (Normal or Long-Horizon) | **Fail if under tier** | Shallow-path call estimate inside the tier: Normal 50–100, Long-Horizon 100–500+; human time under ~8 h (Normal) or ~12–24 h (Long-Horizon) |
| Universe date | | The date the universe is frozen at (2025-10-01 or 2026-02-14, 00:00 UTC) | **Fail if built on the other date** | Every seeded record before it; the prompt's "today" is Saturday, February 14, 2026 or Wednesday, October 1, 2025; set `UNIVERSE_DATE` (QL), `"universe_date"` (`hgq`) and `prompt_check.py --universe-date` to it (OC-72) |
| Difficulty mode | | How hard the task must be (Easy, Medium or Hard) | **Fail if over its ceiling** | Cap and design target below |

| Mode | Cap (six-run mean, strictly under) | Design target until `/rubric` passes | Planned trap loss needed (`AGENTS.md` §8; `docs/BANK.md` §5) |
|---|---|---|---|
| Easy | 90% | about 70% | at least 28.5 points (11 counted + 2 spare) |
| Medium | 85% | about 65% | at least 33.5 points (12 counted + 2 spare) |
| Hard | 70% | about 50% | at least 48.5 points: not reachable on the current bank without new levers; ask the user first |

No floor (user ruling 2026-11-07): landing under the target is fine while every all-fail row is justifiable and the
failures stay spread (QC row 29).

Other ids (required, OC-107: the archive is named by the taskId, or by the attempt id when no taskId is given;
write each as `taskId: <24 hex>` and `attempt id: <24 hex>`): taskId · attempt id · Eval Portal login (email or
Outlier ID followed by `+outlier`, and the attempt id).

Modes per artifact (`docs/AUTHORING.md` §1; `docs/permissions/`): prompt · Oracle Events · criteria · time estimate.

Constraints:

| Constraint | rule / self-imposed | Source |
|---|---|---|
| | | |
