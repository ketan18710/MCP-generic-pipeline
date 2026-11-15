# Simulator design brief (2026-11-07)

## Goal

Grow the HarmonyGames trap bank from about 5 independent Opus 5.5 habit clusters to 15–20 plantable levers over
10–12 independent habits, general across tasks and personas. The simulator screens candidate levers (mined from saved
runs, plus the council's leftovers) and discovers new ones from unplanned misses. Cheap and cost-effective matters:
the user wants a checked bank by morning and pays per run.

## Hard constraints

- **The agent under test runs as a Cursor subagent.** Available Opus slug: `claude-opus-5-5-max` (max effort; the
  platform's Opus 5.5 effort level is unknown). Others: `claude-sonnet-5-5-high`, `claude-opus-5-thinking-high`,
  `gpt-5.6-sol-medium`, `gemini-3.1-pro`, `gemini-4-argon-high`, `grok-4.7-high-fast`, `muse-wonder-1.0-high`.
  A subagent gets a text prompt, has shell and file tools, and returns one final message. Several can run in parallel
  (waves of about 5).
- **Isolation is the big problem.** A Cursor subagent can read the whole filesystem, including seeds, designs and
  answer keys. The simulator must make cheating impossible or detectable (for example: a sandbox folder in `/tmp`, a
  tool CLI as the only data source, logged calls, and an audit of the subagent's own tool use for any read outside the
  sandbox).
- **Data.** A local PostgreSQL 16 holds the universe (read-only base `hg_2025_10_01`; seeds can be applied to copies
  via `tools/localdb.py`). Schemas `slack`, `gmail`, `gdrive`, `gdocs`, `gcal`, `linear`, `contacts`, `github`,
  `trello`, `confluence`.
- **Fidelity.** The levers depend on exact platform tool behaviour: snippet-only mail search and fetch, concise Slack
  reads that drop reactions and files, Drive search vs listing, calendar results, default page sizes and sort orders,
  description truncation, large results spilled to a file and read back in slices. The platform's real tool calls and
  results are in saved trajectories (task 015: `Archive/6aea4c1e8540562ad744a6a6_simon_engineering_privacy-request-backlog/evidence/runs/`;
  task 014: `Archive/6ae4e296e0de9067bdeea173_simon_engineering_q4-data-tool-plan/evidence/runs/`); the tool catalog is in
  `reference/tool_catalog/` and `docs/evals_v2/local_replica/workspace/Evals/references/tools/catalog.json`.
- **Calibration target.** Task 015's final seed (v5.2 `48428b96`, prompt `e7add306`): six platform baselines scored a
  65.2% mean (54.5–79.7); every all-fail row was a calendar-cancellation item; Drive docs were missed unless the run
  listed Drive. Seed v6k `f4a81cea` is also loaded locally as `hg_2025_10_01_sf4a81cea`.
- **A sister project already built one** for a different universe: `/Users/ketan/Desktop/Personal/Geranium Mambo/task_cb/sim/`
  (`build_sim.py`, `sonorra.py` the tool CLI, `regress.py`, grade scripts) and `task_cb/levers/probes/` (probe
  folders with `inject.json`, `prompt.txt`, `grade.py`). Its lesson: its calibration check was too weak, and the platform
  disagreed with the simulator.

## Candidates to screen

From the council (`docs/difficulty_council_2026-11-07/FINAL.md`, `SHORTLIST.md` §6): L6 completeness at scale (80+
items), L8 keep the cc'd person on the reply, D1–D8 (Linear description past the clip, second ask in an old thread,
write order, both branches sent, answered but never filed, correct prose with a stale field, bounce for a retired
address, threshold over scattered chasers). Plus whatever `docs/lever_mining/MINING_REPORT.md` finds (attention map,
tool defaults never overridden, write fields never set), likely 10–30 more.

## What we need from you (one file, about 2 pages)

1. **Architecture**: how the subagent gets tools (a shell CLI? a fake MCP server?), where data comes from, how writes
   are recorded, how a probe is a small overlay on a carrier.
2. **Isolation**: how cheating is prevented or detected, concretely.
3. **Fidelity list**: which platform behaviours must be exact for the candidate levers, and how to copy them from the
   saved trajectories.
4. **Calibration**: protocol and pass criteria (what must match the platform, with numbers), and what to do if the
   max-effort subagent is more careful than the platform's Opus (for example a prompt or budget constraint, or a
   different model as a proxy, judged by the calibration).
5. **Cost**: carrier size (full task 015 vs a reduced carrier), traps per probe, runs per probe, early stopping or
   sequential testing, how to log unplanned misses as new leads, and the total runs and hours for about 30 candidates.
6. **Statistics**: a promotion rule that means something with few runs, and how to avoid inflating rates by keeping
   only early winners.
7. **ETA and top 5 risks.**

Be concrete and cheap. Disagree with the brief where it is wrong.
