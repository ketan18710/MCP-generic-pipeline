# Rubric checks: FULL, then DELTA (OC-93, user 2026-10-28)

The user approved this method at 02:02 IST on 2026-10-28. It binds every V3 task and review from that date. It
is how the local `/rubric` checks of OC-91 (`docs/v3/LOCAL_GATE_2026-10-27.md`) run: one complete FULL run, exactly
the platform's Run 1, then DELTA runs on the fixed rows only, as `rubric_flow_v2.md` defines them. Paths below
are relative to the repo root; `rubric_flow_v2.md` is
`docs/evals_v2/received_2026-10-11/pkg/references/rules/rubric_flow_v2.md`.

## Why (task 011, 2026-10-27 to 28)

- **Every round was a full swarm.** Rounds 1, 2, 4 and 5 each used 19 fresh subagents (F1–F3, R1–R7, P1–P7 and
  graders; `task/0_STATUS.md:727`, `:728`, `:746`, `:749`). Round 6 changed one row (R32) and still used 16
  (`:751–752`). The stage ran from 17:23 (`:682`) to past 01:56 (`:752`).
- **New waves raised new opinions on rows that had passed.** Each round found "new" defects on rows that earlier
  rounds had cleared (`:727`, `:728`, `:746`), and rounds 2 and 3 demanded opposite fixes on R34 (`:729`).
- **The platform does not work that way.** Run 1 is FULL (`rubric_flow_v2.md:34–64`). Run 2 is DELTA: locked rows
  carry their checks forward (`:147–157`), only target rows are reviewed (`:158–160`), and "F2 and F3 do not run"
  (`:171`). A row is locked by the SHA-256 of its five graded fields (`hg_rubric_ledger.py:72–75`).
- **Both 5/5 passes came from a DELTA run.** Task 009 run 7 locked 37 rows and reviewed only R32
  (`Archive/task009_douglas_eng-ops_linear-cleanup/evidence/evals/rubric/run7.md:70`, `:84`, `:109–110`). L1_006
  run 4 locked 96 rows and reviewed 6 (`Archive/review_L1_006_combo-fighter-vfx-handoff/evidence/ours/evals/rubric/run4.md:7`,
  `:83`, `:123–124`). Both filed remarks on locked rows as "Notes for QM (not scored)" (`run7.md:78–80`;
  `run4.md:88–92`).
- **Seven follow-up passes added nothing.** On the calibration rubric, the deep check's seven passes and
  adjudicator "cost 8 subagents and about 40 minutes for no recall gain and a small precision loss"
  (`docs/evals_v2/local_replica/calib_cdef55d0_v2/CALIBRATION.md:101`). Its next step was to "drop it to one
  sequential subagent" (`:134–135`). This rests on one rubric (`:119`).

## The method

### 0. Draft and lint

1. Draft once, by one agent, under the Mode B criteria record (OC-69, OC-82; `docs/v3/RUBRIC_CHECKLIST.md` §0).
2. `python3 tools/rubric_lint.py task/9_rubrics.json --prompt task/6_prompt.txt --oe task/8_oracle_events.txt --seed
   task/5_seed.sql --facts task/findings/entity_ledger.md --facts task/8_evidence_ledger.md`: 0 ERROR (`AGENTS.md`
   §9, lint).
3. The package's own lint, `hg_rubric_lint.py`. Every `vague_exemplar`, `tool_name`, `schema` and
   `prohibition_title` hit is a finding (`rubric_flow_v2.md:28–30`). Run it in the replica workspace
   (`docs/evals_v2/local_replica/RUN.md` steps 1 and 4) as `python3 Evals/tools/hg_rubric_lint.py`. It also runs in
   place, as `python3 docs/evals_v2/received_2026-10-11/pkg/tools/hg_rubric_lint.py task/9_rubrics.json`, but there
   its tool-name check finds no catalog and silently checks nothing (`hg_rubric_lint.py:18`, `:42–43`).

### 1. Local Run 1: FULL, exactly the platform's Run 1

Run it on every row, once per task context, with the replica's briefs and blindness rules (`RUN.md` steps 1, 2, 4
and 5 and the merger of step 6).

1. **One wave, all fresh subagents, in parallel:**
   - F1, F2 and F3 (`rubric_flow_v2.md:36–60`) and R1–R7 (`:61–64`);
   - the verifier graders on the saved baseline trajectories (LOCAL_GATE rule 5).
2. **One fresh merger** combines every finding into one list and writes `task/qc/dryrun_rubric_<tag>.md` with its
   Fix List (`rubric_flow_v2.md:65–90`). It never votes: one source with a quoted basis is enough, and a finding
   is rejected only when (a) its record or quote does not say what it claims, (b) it contradicts a quoted rule, or
   (c) it is a duplicate (`:65`, `:69–73`).
3. **One fresh blind follow-up agent** runs `docs/templates/followups/deep_check_rubric.txt` on the merged report
   and writes `task/qc/dryrun_rubric_<tag>_followup.md`.
   - It does Part 2's seven passes itself, one after another, by the text's own rule: "if not, re-read the rubric
     from the top for each pass and ignore the other passes' results" (`deep_check_rubric.txt:7`). It spawns no
     subagents.
   - It runs even when the report fails, so its findings join the same Fix List (`AGENTS.md` §4: one fix batch).
4. **Optional: a three-family council**, to measure variance. Claude, GPT and Gemini each run steps 1–2 blind, from
   the same briefs.
5. **A finding is confirmed** when either of these holds, and it survives the rejection grounds in step 2:
   - two or more independent sources raise it;
   - the merged report confirms it with a quote of the eval text.
   - **No B11 Dismissal of Multi-Reviewer Structural Findings:** A local merger or follow-up may not use `QC Appendix B11` ("unlikely invalid path") to dismiss a structural finding (such as missing artifact destination on content rows, `non_atomic` status+actor bundling, or pass/fail clause overlap) raised by 2+ independent reviewers.
   - **Precedent Scope (rule (b)):** A prior platform ruling under `RUBRIC_DEEP_RECHECK.md` rule (b) applies **only** to rows whose relevant clause is unchanged from the platform-reviewed text. It **never** applies to an author-rewritten row that the platform marked `"needs your own rewrite"` or to a newly edited clause.
   - **Adversarial Intersection Witness Test on Exclusion/Carve-Out Rows:** Whenever a target row contains a parenthetical with both fail and pass cases (or an exclusion with an exception), the review must test at least one **intersection witness** that triggers both a fail phrase and a pass phrase simultaneously (e.g., `"All 6 of your still-open ... are dropped"`) to verify that precedence is explicit in the title.
   - **Never Delete a Record-Backed Fact as `UNRESOLVED` When a Query Can Check the Column:** If a rubric row cites a structural database column (such as `parent_id` on Linear issues, `base_ref` on GitHub PRs, or `thread_parent_id` on Slack messages) that wasn't projected in an earlier SQL query, run a read-only query (or check the cached schema/data) rather than deleting the fact from the rubric.

### 2. Fix only the Fix List rows

1. **The Fix List.** It holds every confirmed finding at Moderate or worse, from the report and the follow-up, plus
   every row a verifier grader split on. Minor items are recorded with a reason and not edited (LOCAL_GATE rule 8).
   A new row is added only for a `missing_coverage` finding (OC-65). Fixes are written in our own words (ND-25).
2. **Lock every other row.**
   - At FULL: `rubric_lint.py … --freeze-save task/qc/dryrun_rubric_<tag>_freeze.json`.
   - After the fixes: `--frozen <that file> --flagged <Fix List rows>`, which must print 0 FROZEN.
   - The gate checks the locks with the platform's own hash, `hg_rubric_ledger.row_hash` (`hg_rubric_ledger.py:72–75`).
     That hash collapses whitespace and lowercases the category (`:63–69`); `rubric_lint`'s freeze is stricter.
3. **A context change unlocks everything.** If the prompt, Oracle Events, seed or task details changed, run 1 FULL
   again. The platform does the same: "Any change to the prompt, OE, injection SQL or task details forces FULL"
   (`hg_rubric_ledger.py:14–15`, `:169–171`; `rubric_flow_v2.md:19`).

### 3. Local Run 2 and later: DELTA, as `rubric_flow_v2.md` defines it

**Target rows** are of three kinds:
- every row edited or added since the FULL input;
- every row the FULL report or its follow-up flagged, even if unchanged. The ledger rechecks these as
  `RECHECK_FLAGGED` (`hg_rubric_ledger.py:196–201`; `rubric_flow_v2.md:158–160`).
- every removed row, which counts in the whole-set checks (`:164–168`).

Every other row is locked.

1. **F2 and F3 do not run** (`rubric_flow_v2.md:171`).
2. **F1 and the R passes:**
   - F1 reviews the target rows in full (`:158–160`). It runs the whole-set checks over every row, but scores a
     finding only when it involves a target or removed row (`:164–168`). Locked rows keep their FULL check entries
     (`:149–151`).
   - R1–R7 run on the target rows. R4 compares them against all rows (`:169–170`), and R3 checks coverage across
     the whole set (`:129–131`), as the platform ran it (`run7.md:84`; `run4.md:7`).
3. **One fresh follow-up agent** runs `deep_check_rubric.txt` on the target rows.
4. **The verifier graders** run on the target rows; the report says `Grader splits: 0`.
5. **A finding on a locked row is not actionable.** It goes under `### Notes for QM (not scored)` (`:154–157`).
   Two exceptions, each quoted, make that one row a target in the next DELTA:
   - a factual error. Locked rows "fail **only** on a provable factual error: a wrong ticket, number, date, name or
     other value contradicted by a quoted record" (`:152–153`). The platform scores that in any run;
   - a coverage gap "the prompt states … outright" (`:166–168`).
6. **The FULL report stays the base for every later DELTA**, so rows fixed in an earlier DELTA stay targets.
   OC-91 rule 8 still stops the loop: a flip, opposite fixes, or two reports on the same bytes that disagree.

### 4. Gate, then the platform

1. `python3 tools/local_gate_check.py task --cmd rubric` must print PASS before the paid `/rubric` (OC-91). For a
   DELTA report it also checks two things:
   - the base FULL report passed, or failed only on target rows;
   - every locked row equals its base row by `row_hash`.
2. **The platform's Run 1 is FULL,** because its workspace has no ledger yet (`rubric_flow_v2.md:19`;
   `hg_rubric_ledger.py:164–165`). So local Run 1 must be complete: the gate fails a DELTA whose base FULL report
   has no follow-up.
3. **Platform flags are fixed in the same chat** (OC-67), and the platform's own DELTA re-checks only those rows.
   A new workspace has no ledger and forces FULL (`hg_rubric_ledger.py:164–165`).
4. **Before the confirm:** a local DELTA on the flagged rows, with the local FULL report as its base, then the gate
   again. The freeze of `AGENTS.md` §9 ("Freeze at the first `/rubric`") applies.
5. **Our fixes are always reviewed in full on the platform.** They are in our own words (ND-25), so the platform
   marks them EDITED, never LOCKED_CHECKED_FIX (`run4.md:83`).

### Report lines the gate reads

| Line | In | Example |
|---|---|---|
| `Reviewed sha256:` the reviewed file | every report | `Reviewed sha256: 251b68e8a21a…` |
| `Mode:` | FULL and DELTA reports | `Mode: FULL` / `Mode: DELTA` |
| `Input file:` the exact bytes reviewed | FULL report | ``Input file: `qc/dryrun_rubric_v6_01_inputs/9_rubrics.json` `` |
| `Flagged rows:` the Fix List rows and verifier splits; required unless the verdict is PASS | FULL report and its follow-up | `Flagged rows: R2, R14–R18` |
| `Base FULL report:` | DELTA report | ``Base FULL report: `qc/dryrun_rubric_v6_01.md` `` |
| `Locked rows:` current row numbers | DELTA report | `Locked rows: R1, R3–R13, R19–R32` |
| `Blind:`, `FINAL VERDICT:`, `Grader splits:` | as in LOCAL_GATE "Report lines the tool reads" | |

If the FULL report has no `Input file:` line, the gate takes the JSON under `task/qc/` whose sha the report states.
Locked rows are matched by hash, so a row that only moved stays locked.

## What this replaces and amends

- **The per-round full swarm** (F1–F3, R1–R7 and P1–P7 on every row after every fix) is retired.
- **OC-86 (c), the separate R1–R7 round before the first `/rubric`,** is folded into Run 1. OC-86 (e), R1–R7 on
  the changed rows before a later send, is now the DELTA. `docs/v3/RUBRIC_DEEP_RECHECK.md` keeps the pass briefs
  and blind rules.
- **OC-91 rule 2(b) for `/rubric`:** the follow-up is one fresh agent, not seven passes and a combiner. OC-91's
  other rules stand.
- **`docs/evals_v2/local_replica/RUN.md`:**
  - DELTA replaces "every local run is FULL" (`RUN.md:43`);
  - one follow-up agent replaces steps 6–7 (the seven D passes and the adjudicator);
  - the rest of `RUN.md` is how Run 1 runs.

**Measured time:**

| Step | Measured | Source |
|---|---|---|
| FULL wave: F1–F3 and R1–R7 in parallel | 24–26 min | `CALIBRATION.md:109`; `task/0_STATUS.md:726–727` |
| FULL merge into the report | about 20 min | `CALIBRATION.md:110`; `task/0_STATUS.md:749–751` |
| FULL follow-up, one agent | about 20 min, from the calibration's one adjudicator; one agent doing all seven passes is not yet measured | `CALIBRATION.md:111` |
| DELTA wave: R1–R7 on one or two target rows | 10 min, twice | `task/0_STATUS.md:701–702`, `:715–716` |

So the FULL wave takes about 25 minutes, and about an hour end to end, once per task context. Each DELTA wave takes
10–15 minutes, plus a short merge and follow-up on the target rows. A local PASS still means "not yet refuted"
(`RUN.md:25`).
