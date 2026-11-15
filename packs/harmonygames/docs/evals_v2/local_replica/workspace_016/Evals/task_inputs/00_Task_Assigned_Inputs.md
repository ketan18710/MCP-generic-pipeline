# 1 · Assignment (V3) — task 016

Recorded 2026-11-07 23:18 IST from the user's assignment message. Nothing here is chosen by us. The scenario must fit
all eight axes (V3 section 0, `docs/instructions/v3/01_overall_task_flow_2026-10-19.txt` lines 36–63). Mark each
constraint **rule** (with its source) or **self-imposed**.

Step 0: `task/` was empty at start (no files), so there was nothing to archive or diff. The previous tasks are already
archived: task 015 at `Archive/6aea4c1e8540562ad744a6a6_simon_engineering_privacy-request-backlog/` and task 014 at
`Archive/6ae4e296e0de9067bdeea173_simon_engineering_q4-data-tool-plan/`.

| Axis | Assigned value | What it fixes | Fails when (V3) | Check before design |
|---|---|---|---|---|
| Business function | Design | The part of the company the work belongs to | Non-fail if ambiguous | The deliverable belongs to Design (art, creative assets, design requirements) |
| Persona | Claire Morgan. Email and the Slack, Linear and Gmail ids come from QL I3 in recon round 1; an email is never built from the name | Who asks, and what the agent may read | **Fail if implausible**; never switch personas | Still active at 2025-10-01 07:00 UTC (QL I3 and the people chronology); every graded record is in Claire's view |
| Role | Art Lead | The persona's job title | **Fail if mismatched** | The ask and its writes fit an art lead |
| Competency | Marketing and GTM | The type of work | Non-fail if ambiguous in the QC form; **`/prompt` FAILs** a task that clearly belongs to another competency (`1_Prompt_Eval.md:556–560`) | The work is campaigns and go-to-market (store, UA, launch, creative marketing assets), even though Art Lead is not the obvious match; the Example Task's artist doing GTM work passes |
| Task skill | Retrieval | What the agent must be good at | Non-fail if weak in the QC form; **`/prompt` FAILs** when the skill is not a real part of the work (`1_Prompt_Eval.md:562–566`) | Finding and collecting the right records across services is the core of the work; a second skill may be stacked |
| Task type (tier) | Long-Horizon | How large the task must be | **Fail if under tier** | Shallow-path call estimate inside 100–500+; human time about 12–24 h |
| Universe date | October 1, 2025 07:00 on the task screen = 2025-10-01 00:00 Pacific = 2025-10-01 07:00 UTC (the platform environment file, read by task 009's sandbox, says "2025-10-01 00:00 PT (07:00 UTC)" for Oct 1 tasks; `Archive/task009_douglas_eng-ops_linear-cleanup/sandbox/2026-10-22/q2/env.md`) | The date the universe is frozen at | **Fail if built on the other date** | Every seeded record before 2025-10-01 07:00 UTC; the prompt's "today" is Wednesday, October 1, 2025; `UNIVERSE_DATE` 2025-10-01, `"universe_date": "2025-10-01"`, `prompt_check.py --universe-date 2025-10-01` |
| Difficulty mode | Medium | How hard the task must be | **Fail if over its ceiling** | Cap and design target below |

| Mode | Cap (six-run mean, strictly under) | Design target until `/rubric` passes | Planned trap loss needed (`AGENTS.md` §8; `docs/BANK.md` §5) |
|---|---|---|---|
| Easy | 90% | about 70% | at least 28.5 points (11 counted + 2 spare) |
| **Medium (assigned)** | **85%** | **about 65%** | **at least 33.5 points (12 counted + 2 spare)** |
| Hard | 70% | about 50% | at least 48.5 points: not reachable on the current bank without new levers; ask the user first |

No floor (user ruling 2026-11-07): landing under the target is fine while every all-fail row is justifiable and the
failures stay spread (QC row 29).

## Platform ids

- attempt id: `6aed9d01a1cb8067d8ac7de5`
- taskId: not given
- Eval Portal login: the user's email or Outlier ID followed by `+outlier`, plus this attempt id

Given by the user, 2026-11-07 23:17 IST. The archive is named by the attempt id (OC-107).

## Modes

Prompt B · Oracle Events B · criteria B · time estimate B. Records in `0_PERMISSION.md` (`docs/AUTHORING.md` §1,
`docs/permissions/`).

## Constraints

| # | Constraint | Kind | Source |
|---|---|---|---|
| 1 | The scenario fits all eight assigned axes | rule | v3:36–63 |
| 2 | Keep Claire Morgan; never switch personas | rule | v3:62 |
| 3 | Marketing and GTM sets the kind of work (campaigns, store and UA assets, launch and go-to-market); it need not be the obvious match for Art Lead | rule | v3:62–63; `1_Prompt_Eval.md:556–560` |
| 4 | Retrieval is genuinely exercised and central: the answer depends on finding and collecting records across services; a second skill may be stacked | rule | v3:63–64; `1_Prompt_Eval.md:562–566` |
| 5 | Long-Horizon: 100–500+ tool calls, counted on a 100% rollout alone if one exists, else the six-run average; blocked or repeated calls used to pad fail the task | rule | v3:66–82 |
| 6 | Human time about 12–24 hours | rule | v3:72 |
| 7 | The universe is frozen at 2025-10-01 00:00 PT (07:00 UTC); nothing after it has happened; the prompt's "today" is Wednesday, October 1, 2025; seeds sit before the clock (load-bearing records before 2025-09-30 00:00 UTC, completed events end by 2025-09-30 09:00 UTC) | rule | platform environment file (task 009 sandbox `q2/env.md`); `AGENTS.md` §6 Time |
| 8 | Medium bars: six-run fair-row mean strictly under 85%; at most 3 of 6 perfect runs; at least 2 failure patterns, none over half of the failing runs; at most 2 errored runs; tool calls inside the tier | rule | QC V17 rows 27–29; `AGENTS.md` §8 |
| 9 | Design target about 65% until `/rubric` passes; planned trap loss at least 33.5 points from 12 counted + 2 spare traps across independent habit clusters, each at a partial rate | rule | `AGENTS.md` §8; `docs/BANK.md` §5 |
| 10 | Seed the context: the prompt has no tool or server names, IDs, root cause, announced failure, ruling or ranking clause, trap hint or markdown; rulings sit in seeded records the prompt points at | rule | v3:203–234; `AGENTS.md` §6–7 |
| 11 | Every name, ID, figure and date in the prompt, Oracle Events and rubric comes from a saved query result or a ledger row | rule | `AGENTS.md` §7, §9, §11 |
| 12 | Prompt voice: casual, first person, lowercase, about 35–55 words in 2–3 sentences, contractions with apostrophes | rule | `docs/permissions/2026-10-30_prompt_author_statement.md`; user ruling 2026-11-07; QC V17 row 5 |
| 13 | Rotation: the trigger, requester, grouping and deliverable differ from the earlier Claire tasks, and at least half of the substance (cohorts, items, records, graded outcomes) is fresh. Excluded as reused: task 010 (Robert's DM status on marketing asks for art), task 011 (Leonard's beta store update status, reply in the zombie marketing channel), task 012 (Leonard's October roadmap lock status in zombie ops), task 013 (Julia's October sprint 1–2 art breakdown in #zombie-ops), task 005 (Martin, store-art handover) | rule | `AGENTS.md` §7 |
| 14 | A Confluence or Snowflake value never carries a graded fact alone, and no seeded claim contradicts them | rule | `AGENTS.md` §6 |
| 15 | A graded fact resting on repo file content reads the same in the export and in a saved live trajectory | rule | `AGENTS.md` §6 |
| 16 | Portal spend stays inside $350; each eval, follow-up and confirm is logged in `BUDGET.md` before it starts | rule | `AGENTS.md` §4 |
| 17 | One Opus 5.5 pre-check per design; harden at or over 85% on the draft rubric, or when it missed none of the planned traps | rule | `AGENTS.md` §8 |
| 18 | Graded Slack evidence sits in channels Claire is a member of, unless the design logs otherwise | self-imposed (house) | ND-02 |
| 19 | Report every call count both ways, with and without sub-agent calls | self-imposed (house) | ND-01 |
