# Difficulty council brief (HarmonyGames, 2026-11-07)

## Goal

Make a **Hard** HarmonyGames task in one shot, or in a few rounds that each add a fixed, larger step of difficulty,
instead of the 27-hour patch loop task 015 needed. Two deliverables come out of this council:

1. **A bank of trap mechanisms** ("levers") that make **Claude Opus 5.5** (the platform's pre-check and baseline
   model, `claude-opus-5-5`) fail graded rubric rows in most runs, fairly. We want 50–100 candidates now, to be
   screened later in a simulator. The target is 10–15 mechanisms with measured miss rates that a new task can combine.
2. **A difficulty process**: how a new task picks, sizes and places traps so the first platform measurement lands
   inside the Hard band, and what each later round adds if it doesn't.

Nothing is being run now. This is design only.

## The setting

- **Platform.** Scale AI HarmonyGames agentic tasks. A simulated game studio (HarmonyGames) with Slack, Gmail, Google
  Drive/Docs, Calendar, Linear, Contacts, GitHub, Trello and Confluence data. Universe date 2025-10-01. A task is one
  realistic request from a persona employee, written in their voice. The agent works through MCP tools (search, read,
  write: tickets, mails, Slack posts, docs). We author: the injected seed data (SQL on top of the base universe), the
  prompt, Oracle Events and a rubric of atomic outcome rows with weights 1/3/5.
- **Hard band.** Six Opus 5.5 baseline runs: mean ≤ 70% (cap), aim 65%, design for about 60%; at most 3 of 6 runs
  perfect; failing sets must be spread (Row 29: no single failing signature absorbs more than 50% of runs); the run
  must sit in the Long-Horizon call band for that category. Trap needs per tier: Easy 7, Medium 9, Hard 11 counted
  traps, plus splitters.
- **Fairness (a failure only counts if VALID).** The deciding record is visible to the persona; the prompt or a
  document the persona points to states the rule that applies; there is one fair outcome; no hidden expectations; no
  hint words. QC rejects ambiguity, unnatural data, impossible data and "gotcha" rows. Any ambiguity that is not a
  counted trap must be removed from the seed (fix 11 in `docs/PIPELINE_CLEANUP_TODO.md`).

## What we learned (task 015, the most recent Hard task)

| Seed | Measure | Score | Our projection before it |
|---|---|---|---|
| v0.2 | pre-check 1 | 93.1% | ~94% |
| v2.0 | pre-check 2 | 82.8% | 61.9% |
| v4.2 | pre-check 3 | 82.7% | 59.2% |
| v2.1 / v4.2 | 6 baselines | 88.6% / 72.5% | — |
| v5.2 (final, 92 items, 770 points) | pre-check 4 / 6 baselines | 64.3% / 65.2% | 58.0% |

- Our projection (PM-3) was 7–27 points too optimistic every time.
- **How Opus 5.5 works here.** It reads widely and deeply: it opened colleague mail 24/24, read group DMs, #analytics,
  Linear, windowed long DMs back months, and searched per player ID. Rule-directed: it applies the rules doc well.
- **What made it fail (all VALID):** Drive docs that searches never returned; a line in an archived channel; calendar
  cancellation notification mails (opened in 2 of 6 runs; the final seed's 26 all-fail rows were all calendar
  cancellations); a mail listed by id in results but never opened; a colleague's later reply in an old thread.
- **What did not work:** re-patching the previous seed (each round moved the score about one point); new scenarios whose
  deciders sat where a careful run reads anyway (v4.0 added a whole stream and the measured score stayed flat).
  Task 014 worked because its deciders sat behind a barrier (2024, page 8 or deeper).
- **The cost problem.** Almost every proven mechanism is *reach* (hide the fact deeper). Reach needs volume, so Hard
  seeds grew to 300–375 KB and thousands of lines, and every round broke realism checks. We want mechanisms where
  Opus finds the record but still gets the outcome wrong, or misses it for a reason that costs few seed lines.

## A sister project's results (read them; flip them)

`/Users/ketan/Desktop/Personal/Geranium Mambo/task_cb/levers/` ran this exact exercise for a different target
(Gemini 4 Argon had to fail; Opus 5.5 had to pass). Its `BRIEF.md` and `LEVER_SHORTLIST.md` §1–2 hold the families,
the "verifier gap" law (anything a script can check is dead; closures over meaning work) and "binding beats salience".
**For us, every place Opus 5.5 failed or was risky there is a lead**: it padded a teammate's own deadline into a closed
slot (3 of 4), restates questions, adds section labels and framing sentences, ends runs with a summary, credits sources
as often as Argon, writes more apology/reassurance. Note the difference in grading: Geranium grades instruction
following on text; HarmonyGames grades workflow outcomes (the right ticket, reply, field, recipient, decision), so a
text-style lever only counts here if it changes a gradable outcome.

## Files to read (read-only)

- Platform eval package: `/Users/ketan/Desktop/Personal/MCP-harmony-games-sim/docs/evals_v2/local_replica/workspace/Evals/`
  - `references/rules/opus_failure_patterns.md`, `hardness_calibration.md`, `long_horizon.md`, `all_failing.md`,
    `task_categories.md`; `1A_Hardness_Eval.md`; `1_Prompt_Eval.md` (what a prompt may and may not say)
  - QC text: `../Docs_text/Original_Conference_Guidelines_-_*.txt`, `../Docs_text/Unique_Ground_Truth.txt`
- Our mechanisms: `docs/v3/bank_cards.json`, `docs/v3/RUNBOOK_V3.md` §4, `docs/v3/DIFFICULTY_PLAN.md`,
  `docs/FAILURE_ENGINEERING.md` §5, §8, §9 (long; skim)
- Task 015 evidence: `task/qc/precheck_2_verdict.md`, `precheck_3_verdict.md`, `precheck_4_verdict.md`,
  `baselines_48428b96_verdict.md`, `task/3_design.md`, `task/6_prompt.txt`
- Pipeline problems: `docs/PIPELINE_CLEANUP_TODO.md` (fixes 10 and 11)

Paths without a leading `/` are relative to `/Users/ketan/Desktop/Personal/MCP-harmony-games-sim/`.

The universe can be queried read-only to check whether an idea is feasible (SELECT only; never write):
`/opt/homebrew/opt/postgresql@16/bin/psql -X -h /Users/ketan/.hg_localdb/sock -p 54316 -U postgres -d hg_2025_10_01 -c "<SELECT ...>"`
(schemas `slack`, `gmail`, `gdrive`, `gdocs`, `gcal`, `linear`, `contacts`, `github`, `trello`, `confluence`).

## What we need from you

### Part A: trap mechanisms (25–35 ideas)

Avoid variants of what is already in the bank unless the channel or payload is genuinely new. Favour mechanisms that are
cheap in seed lines, that generalise across personas, and that several can be combined in one task without one
defusing another. For each idea:

1. **Name.**
2. **The Opus 5.5 behaviour it exploits, and the evidence** (our runs, the sister project, papers, known Claude habits).
3. **Why the failure is VALID** (the visible record, the stated rule, the one fair outcome) and how QC could attack it.
4. **How to embed it**: the prompt rule or pointer, the seed records (with approximate line cost), the deliverable.
5. **The rubric row** that catches it (one atomic outcome).
6. **Expected Opus miss rate** (low / med / high, with a reason), and whether it is reach (not found) or
   judgement/write (found but wrong).
7. **A quick simulator test**: the smallest probe that would measure it.

### Part B: the difficulty process (one page)

How should a new Hard task reach a 60–65% baseline mean in one shot? Cover: choosing traps from a measured bank; sizing
(how many traps at what miss rates for a 35-point loss, spread across families for Row 29); building above target
and removing traps if it lands too hard; what each escalation round adds if it lands too easy; how to make our
projection honest given it was 7–27 points optimistic; how to screen 50–100 candidates in a simulator cheaply and
still have the results transfer to a full task (context load matters). Disagree with anything in this brief that you
think is wrong.

## Rules for you

- Work alone; do not read other council members' files in this folder.
- Write only your own output file (named in your instructions). Do not edit anything else, do not run SQL that writes.
- Plain English; tables only for short facts.
