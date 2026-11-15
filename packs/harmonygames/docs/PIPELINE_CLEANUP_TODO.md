# Pipeline cleanup: to do after task 015

Written 2026-11-06 after the task 015 seed churn (v6j → v6k → v6l → v6m in one evening while platform runs were open).
Task 015 was paused unsubmitted on 2026-11-07 and archived (`Archive/6aea4c1e8540562ad744a6a6_simon_engineering_privacy-request-backlog/`,
commit `1cbc81f4`). The cleanup runs on branch `v3-clean`, made from `v4-fast-sim` at `237b7bc0`.

## Progress (2026-11-07)

- **Fixes 1, 2 (reopen side), 3, 4, 9: built.** `tools/versions.py` keeps the ledger (`task/versions.json`, generated
  `task/VERSIONS.md`): `freeze` copies the bytes to `task/paste/sent/`, `result` locks on PASS or NON-FAIL, `reopen`
  accepts only a saved platform result under `task/evidence/` that says FAIL or HARDEN, `advise` logs local findings to
  the decision list. `handoff_table.py --freeze <cmd>` freezes every file it hands off and blocks a hand-off on changed
  bytes; stage gate check 0.0 (`versions.py check`) fails when a frozen or locked file (the paste copy or the matching
  working file) has changed, so the stop hooks hold it. Self-tests pass.
- **Fix 5:** `versions.py facts <file>` measures sha256, bytes, lines, CR and tab counts and the LF-normalised sha.
- **Archive size:** `archive_task.py --max-mb` (default 20) leaves raw dumps out of git and lists them with sha256 in
  `ARCHIVE_EXCLUDED.tsv` (task 015's `task/` was 1.2 GB, 1.0 GB of it seven query dumps).
- Still open: reviewer brief labels (fix 2), fix 6 confirmation, fix 7 rule, fix 8 (inventory running:
  `docs/cleanup/INVENTORY.md`), fix 10 (from the difficulty council, `docs/difficulty_council_2026-11-07/`), fix 11.

## Later: the difficulty simulator (not blocking the cleanup)

A local stand-in for the platform's tools over the local universe DB, in the platform's exact output shapes (snippet
mail search, concise Slack reads, Drive listing, calendar, oversized results spilled to a file), calibrated on task
015's final seed (it must land near the 65% baseline mean and miss the same calendar and Drive items) before any probe
runs. Probes are small overlays on that carrier task, 5–7 traps each, graded by script. Before the simulator, the
council's survivors are screened free with `trap_replay` on the saved trajectories. Plan and candidate list:
`docs/difficulty_council_2026-11-07/`.

## What went wrong

1. Reviewer briefs say "report every issue, however small" and nothing says which ones justify an edit, so every local
   dry run produced new advisories, every edit changed the hash, every new hash needed a new dry run.
2. Artifacts are overwritten in place (`task/5_seed.sql`, `task/paste/UPLOAD_*`). Nothing records "the user is running
   sha X now", so a hand-off was changed while the user ran it.
3. An input text claimed "0 CR" without measuring; local tools read raw CRs that the platform strips, so local checks
   and the platform loaded different bytes.
4. AGENTS.md stacks V2, V3, V4 and many OC/ND rulings that partly contradict each other.
5. One very long chat, summarised several times, lost facts (it even looked in the wrong repo's `task/`).

## Fixes to build

1. **Freeze on hand-off.** `tools/handoff_table.py` copies each handed-off file to
   `task/paste/sent/<cmd>_run<N>_<sha8>.<ext>` and appends a FROZEN line to `task/VERSIONS.md`. A stage-gate check and
   the stop hook fail if a frozen artifact's current sha differs from its sent copy while that run's result file is
   empty. Unfreezing needs the result saved, or a user line in WAIVERS.md. The rules agreed with the user in task 015:
   - Once a hand-off table is given, the agent never edits that artifact until the user pastes the result.
   - After a PASS the artifact is LOCKED. Only a platform FAIL reopens it, and only for what the FAIL names (and per
     fix 9, never for something the passing reports didn't flag).
   - No local dry run, review or advisory work on an artifact while the user has its eval open ("warna it changes
     till i have result").
   - Before any freeze, one version the agent is sure of, then lock. No "one more improvement" after the freeze.
   - Every eval still gets its same-chat follow-up on the same frozen bytes.
2. **Severity rule.** Only a platform FAIL, or a QC row the platform itself flagged, may change a frozen artifact.
   Local reviewer advisories go to the decision list in `task/VERSIONS.md`. Reviewer briefs must label each item
   FAIL-EVAL / FAIL-QC-ROW-n / ADVISORY and say that advisories do not block.
3. **No local review while a platform run is open** on the same artifact (enforced by the freeze check).
4. **Version ledger** `task/VERSIONS.md` kept by tool: sha, file, runs, verdict, status.
5. **Measure, never assume**, in input texts: generate hash, bytes, lines, CR/tab counts from the file
   (`localdb.py verify-seed` V9 now fails raw CR/tab; done 2026-11-06).
6. **Local checks on the platform's bytes**: run verify on the LF-normalised copy the platform loads.
7. **One chat per stage**, each starting from `task/VERSIONS.md` and `task/0_STATUS.md`.
8. **Clean AGENTS.md (user 2026-11-07).** Rewrite `AGENTS.md` from scratch as one current rule set for our work, with
   every learning from tasks 009–015 built in. Today it stacks V2, V3, the V4 pipeline and many OC/ND rulings, and
   they partly contradict each other.
   - No `docs/history/` copies. Git keeps the history: the current branch stays as it is, and the cleanup happens on
     one new clean branch made from it. On that branch the backlog is deleted, not archived.
   - The new file keeps only what a session acts on:
     - the stage list with its gates (`tools/stage_gate.py`);
     - the freeze and lock rules (fix 1) and the severity rule (fixes 2 and 9);
     - the hand-off table rule;
     - the difficulty rules: capacity check, harden ladder, add new traps instead of re-patching (fix 10);
     - the rubric laws;
     - the tool list;
     - where task state lives (`task/VERSIONS.md`, `task/0_STATUS.md`).
   - Each rule appears once, in plain words, with no OC/ND numbers needed to follow it. Rulings that are still live
     are folded into the text; the rest go to history.
   - The OC/ND decision logs (`docs/v3/DECISIONS_V3.md`, `docs/V2_MIGRATION.md`) stay as the record of why, but the
     new file doesn't send the agent through them for what to do.
   - `CLAUDE.md` keeps importing `AGENTS.md`.
   - On the clean branch, delete every skill, doc, tool, check and store that only existed for a retired rule or an
     old V2/V3 pipeline: `docs/history/`, the frozen pre-V2 playbook, V1 eval texts, `pipeline_v2/`, and superseded
     V2/V3 docs. The old branch is where to look them up. The clean branch becomes the one working branch.
   - `Archive/` (past task records) stays, since that's task evidence, not rules.
9. **Platform-passed bytes stay (user ruling 2026-11-06 23:56).** If one or two passing platform reports for a
   command did not flag an issue, a later redo does not chase it. Local findings on those bytes are logged as
   advisories and the platform-passed bytes are kept. What happened: after `/injection` run8 PASSED on v6k
   `f4a81cea`, local reviewers raised header and ID realism (signing domains, Message-ID prefixes, header layouts,
   Drive IDs) that no platform report (runs 1, 2, 3, 5, 8) ever mentioned. That produced eight more seed versions
   (v6l → v6o, ending at `926e5723`) in about two hours, each fixing what the previous review found. All of them were
   shelved and the seed went back to `f4a81cea`. Build: the severity rule (fix 2) also checks the saved platform
   reports for the command; if none flags the issue's family, the finding is ADVISORY and can't reopen the artifact.
10. **Difficulty loop: add new traps, don't re-patch (user, this chat, 2026-11-06).** Rounds of fixing the last seed
    that "wasn't hard enough" kept moving the score about one point each (v1.1 → v1.3). Only rounds that added new
    scenarios with new traps moved it. And new scenarios only count when their deciders sit behind barriers that runs
    don't cross: v4.0 added the 19 September requests and the projection dropped from 67% to 54%, but the real
    pre-check stayed flat (82.8% → 82.7%) because those deciders were where a careful run reads. Task 014 worked
    because its deciders were behind a barrier (2024, page 8 or deeper). Build, for every difficulty mode:
    - **Capacity check at stage 1.** Count real hiding slots for the persona and date, per proven mechanism:
      containers deeper than the measured read windows, pre-window pages, unnamed Drive docs, notification-mail
      streams. Compare them with the tier's need (Easy 7, Medium 9, Hard 11, plus splitters) and output a line budget:
      BASE (300–500 lines, enough slots exist), BUILD (1,000–2,000, create some barriers), NUCLEAR (3,000–5,000, build
      the barriers from scratch, then hide traps behind them). `supply_check.py` only counts what the persona owns,
      so it can't answer this today.
    - **Harden escalation ladder.** Every HARDEN round adds a fixed increment sized from the gap: for example 82.7%
      measured against a 60% target means about 23% of the key has to move behind barriers, which is N new traps at
      the measured miss rates. Each increment is new scenario substance with new traps on mechanisms that have caught
      real runs. A round that only patches the previous seed is blocked.
    - **Precedent lookup.** Archived tasks' measured means and the mechanisms behind them, by mechanism and tier, not
      persona.
    - **Measure early and calibrate PM-3.** Run a pre-check right after the first seed that passes the cheap checks.
      PM-3 has been 10–25 points optimistic every time, so it needs an offset learned from real runs.
11. **Settle data edge cases at the injection stage, not in the rubric (user 2026-11-07).** We have repeatedly left
    edge cases in the seed: unclear senders, a request that could count twice, a record with two readings, stray
    mentions like the "22nd forward". They then surface at `/rubric` as rows that need exclusion clauses, per-ID
    lists, "a missing request passes" rules and ever-longer titles. That's how the rubric grew toward hundreds of
    rows and 1,100-character titles in task 015. Rule: any ambiguity that isn't a counted trap is removed or
    disambiguated in the seed before `/injection` is handed off, so the rubric only grades the traps and the clear
    work. Build:
    - Before the injection hand-off, a "rubric-readiness" pass over the seed manifest. For every graded record it
      asks: one clear reading? one owner or sender? counted once? anything nearby that could be read as another
      request or another answer?
    - Every "no" is either fixed in the seed or logged as a counted trap with its bank card. Nothing is left for
      the rubric to patch.
    - The trap plan names the only intended ambiguities. Anything outside that list is a seed bug.
    - At the rubric stage, a row that needs an exclusion or edge-case clause for a non-trap record is a signal to
      fix the seed (before the freeze), not to grow the rubric.
