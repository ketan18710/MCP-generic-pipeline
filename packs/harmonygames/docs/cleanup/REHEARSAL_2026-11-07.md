# Pipeline rehearsal, 2026-11-07

The new pipeline was run end to end on a copy of task 015
(`Archive/6aea4c1e8540562ad744a6a6_simon_engineering_privacy-request-backlog/`, copied with `cp -Rp` to
`/tmp/rehearsal_task` so modification times survive) and on an empty fresh-task folder (`/tmp/rehearsal_fresh`) built
from the templates as `AGENTS.md` §3 stage 0 says. Its aim was to find tool friction before the next real task. The
archive and `task/` were not touched. Task 015 was paused before `/rubric` (its `0_STATUS.md`, 2026-11-07T04:15), so
every stage-5 and stage-6 check that needs a `/rubric` pass, a builder page or a verifier page fails there by design.

Two rulings landed first, in the same session:

- **Prompt voice** (user, 2026-11-07 18:40): casual lowercase stays, contractions take apostrophes. `prompt_check.py`
  now ERRORs on 37 apostrophe-less forms that are never ordinary words and prints the fix (`thats -> that's`);
  `PROMPT_CHECKLIST.md` H12 and P14, `AGENTS.md` §7, and an amendment line on the OC-98 permission record.
- **Seed readiness** (coordinator, user-delegated): the blind skeleton decides `--check`; neighbour rows are leads and
  print as a counted WARN (`seed_readiness.py`, gate 3.8r, `AGENTS.md` §6; the scan caught 6 of 19 causes,
  `docs/cleanup/seed_readiness_backtest.md`).

## Each check on the task 015 copy

| Check | What happened | Fixed |
|---|---|---|
| `stage_gate.py --all --no-save` | Ran every stage. The detail for a failing command showed only the command's last line: `VERSIONS: FAIL` without the file to restore, the prompt checklist's manual text instead of the error, a bare `FileNotFoundError`. | It now shows the verdict line and the line that says why (the ERROR line itself, the reason line above the verdict, the exception name); paths outside the repo print absolute instead of `../../../../../tmp/...`. |
| 0.0 `versions.py` freeze / edit / restore / result / lock | Freeze copied the seed to `paste/sent/`; an edit failed check 0.0 with "restore it from paste/sent/injection_run1_f4a81cea.sql"; restore passed; `result --verdict PASS` locked it; an edit then failed with "only a platform FAIL or HARDEN reopens it"; a `qc/` follow-up could not reopen it. All as specified. | Freeze numbered the run 1 although `/injection` runs 1–9 were saved: with no `--run` the number now follows the ledger and the saved `evidence/evals/<cmd>/run<N>.md`. Paths print absolute outside the repo. |
| `handoff_table.py --freeze prompt` with the upload and its chat message | **Broken.** Each file was frozen as its own run, so the second died with "run 1 is still open" (exit 2), after the table was printed and the empty result files created. | A hand-off is now one run: the artifact (the file equal to the working file) plus the other pasted files as extras, each with its own sent copy and sha, all watched by check 0.0. The run number comes from the result file name (`run8.md`). Every freeze problem is checked before any result file is created. A second freeze on the same bytes while the run is open is refused ("its follow-up and confirm belong to that run; hand them off without --freeze"). `versions.py freeze --extra`. |
| 2.2 `trap_plan_check.py` on the archived `3_design.md` | 35 errors, as expected: every row cites the retired `docs/v3/RUNBOOK_V3.md`. The message ended in a half-path, `(docs/BANK.md, docs/templates/analogue_card.)`, and did not say how to cite. | The error says the cited file is retired, and one citation hint at the end lists every lever row with its current line (L1 `docs/BANK.md:94` … L10 `:103`, CD1 `:240` … CD8 `:247`). Re-citing the plan's calendar and Drive rows on a scratch copy cleared 30 of the 35; the rest are two rows on other retired lines and one real bank-weak rule (D2). |
| 3.5 `beacon_check.py` | FAIL, 11 UNVERIFIED: the manifest still lists records that the final seed deletes in block 17 (the stale manifest the back-test already found). The message called graded records "decider". | It now says "manifest record not found in base + seed (the seed never writes it or deletes it later: a stale manifest?)". |
| 3.5d, 3.5s design gate and style-leak | They passed on any `PASS` line, here one for seed `48428b96`, though both docs prescribe `PASS <date> <seed sha8>` "on the current seed". | Both now need the current seed's sha8 on the line; task 015 fails them honestly (its seed changed after). |
| 3.6 `prompt_check.py` on `its oct 1, 2025 … every request thats come in …` | The new ERROR fired with `write thats -> that's`; clear. "its" (for "it's") cannot be caught without false hits. The universe date stated as today drew a NOTE calling it "after the clock". | No NOTE on the universe date itself; manual item 8 lists the forms a person must check (`its`, `well`, `were`, `id` …). |
| 3.6p pre-mortem, 3.8 readings | FAIL, correct: PM-3 failed and was never re-run; the readings file is for another seed. | – |
| 3.7 sandbox verifier | FAIL, correct: both result files were pre-created and never filled. | – |
| 3.8r `seed_readiness.py` with a skeleton from the archived rubric's 84 Outcome titles | FAIL on 4 rows with a carve-out off the traps; the reason cut each title at 90 characters, hiding the word ("did not hold") that tripped it. After the neighbour scan (8 s on the dump): 27 undecided leads and the stale manifest print as WARN, never FAIL; dropping the 4 rows gives READINESS: PASS with both WARNs. | The reason shows the words around the carve-out. |
| 4.1 `local_gate_check.py --cmd injection` | FAIL "follow-up verdict missing" on a follow-up that ends "**Verdict now: unchanged, PASS.**": the gate reads only `FINAL VERDICT:` lines, and the follow-up templates only asked for "the verdict now". Three of task 015's last four injection follow-ups lacked the line. | The four deep-check and fix-check follow-up templates ask for `FINAL VERDICT: PASS / NON-FAIL / FAIL` as the last line; the gate's message names the line it needs. |
| 4.7, 6.4 `artifact_check.py` | **Passed without reading anything**: it looked in `evidence/evals/reports/`, which only tasks 004–007 used; every task since 009 saves `evidence/evals/<cmd>/run<N>.md` (`AGENTS.md` §11). | Default is `evidence/evals/<cmd>/` (the old folder still read when it holds reports); empty placeholders and non-command folders are skipped; the newest reports are tallied MATCH / STALE / NOT STATED. On 015 it now FAILs on 4 stale newest reports, which is true: the newest saved `/prompt` report is run 5 because runs 6–8 were never pasted in. |
| 5.4 `rubric_lint.py` (prompt, events, seed, both ledgers) | 0 errors, 243 warnings (SAME_ENTITY 37, SAME_FACT 22, dual-target exclusions): rubric content, not tool friction. | – |
| 5.4a, 5.5, 6.1 | FAIL, correct (015 stopped before `/rubric`; no verifier page). | – |
| 6.0 `builder_check.py`, 6.2 `baseline_gate.py --verifier` with no input file | Python tracebacks. | Each says which file to save and when. |
| `baseline_gate.py --diverge` on the six baselines | Clean report (habits, write-count and write-date splits, partial entities). | – |
| `baseline_gate.py --matrix` (015's hand-built `matrix.json`) | FAIL at mean 88.6% and Row 29 60%, matching the task's record. Its next action said "apply a 1-block spread_v6 SQL append", against `AGENTS.md` §8 and §10. | The next action is now the fair-row audit, then the three branches of §8; a seed append needs the user. |
| `count_calls.py` on the baselines folder | Counted the two top-level JSON files (matrix, gate) and 0 calls; with any subfolder glob it also counted the `_zip/` copies twice. | A runs folder now means its `run_*/trajectory*.json` (6 files, 133.2 net calls, inside Long-Horizon). |
| 6.3 time estimate | The gate and `baseline_gate.py` need `**Total: N hours.**` and a "Typed into the field" paragraph; no template or doc said so, and 015 wrote `**Estimate: 14 hours.**`. | `docs/templates/TIME_ESTIMATE.md` (named in `AGENTS.md` §3 stage 5); both readers accept `Total` or `Estimate`. |
| Docs the tools cite | A sweep of every path the tools, gates, templates, skills and `AGENTS.md` cite found 10 missing files, all in the retired review layer or historical notes. | `qc_council.py`'s council briefs point at `retired/review_layer/`, `trap_replay.py`'s retro at branch `v4-fast-sim`; `qc_spec_build.py`'s review-form paths are left (it writes there only when that folder exists). |

## The fresh-task path

Copying `TASK_README_V2.md`, `0_PERMISSION.md`, `1_ASSIGNMENT_V3.md` and `BUDGET_V3.md` into an empty folder and running
the gate showed:

| Finding | Fixed |
|---|---|
| The assignment template's placeholder cells (`name, email (QL I3)`, `Normal / Long-Horizon`, `Feb 14, 2026 / Oct 1, 2025`, `Easy / Medium / Hard`) read as filled values: gate 0.1 passed those four axes, the stage gate took the universe date as 2026-02-14 and the mode as Easy, and so skipped every dump check on a task that had no date yet. The cap table's header row (`Difficulty mode \| Cap …`) also satisfied the Difficulty row. | Value cells blank, the options moved to the description column, the cap table's header renamed `Mode`; the universe date is read only from the Universe date row's value cell (archived tasks read as before). |
| The README template wrote `design gate _ · style-leak _ · pre-mortem _`; gates 3.5d, 3.5s and 3.6p grep `design gate: PASS`, `style-leak: PASS`, `pre-mortem: PASS`. | The template writes `name: _` and shows the three line forms. |
| The readings gate told a fresh task to write `evidence/ours/fix/6_ugt_readings.md`: with no prompt or seed yet, `qc_council.py` guessed the retired review layout. | A folder with `1_assignment.md` is a task. |
| Before the date was set, `{date}` commands failed with argparse errors (`--universe-date: expected one argument`); seed_replay's "no such file" was hidden under its usage text. | The gate says the date is missing (gate 0.1); "no such file" is found in any case. |
| Gate 1.6 hard-codes `queries/recon_r1/R1_persona_scope.result.json` while 1.2 accepts `queries/*/R1*.result.json`; another folder name gave a traceback. | `supply_check.py` uses the one saved R1 result when that path is absent, else says what to save. |
| `handoff_table.py` read the universe date from the repo's `task/` even with `--task` set. | It reads the `--task` folder's assignment. |

With the eight axes and a `taskId:` line filled, stage 0 passes and the first action is 1.1 (QL I3, persona backbone),
then R1, the parity check (`localdb.py compare` writes the `.parity.txt` gate 1.3 reads) and `supply_check`.

## What the new task should know

- **Cite levers as `docs/BANK.md:<line> (L<n>)` or `(CD<n>)`** in both the Bank entry and Price source cells, using the
  line numbers `trap_plan_check.py` prints in its hint; a CD row also needs a `Condition` (or `Use when`) column.
  `docs/v3/RUNBOOK_V3.md` is gone; old designs' 258 (stop answers), 260 (per-member sweeps), 261 (never-counted band),
  274 (old-root thread replies) and 275 (long DMs) map to BANK.md rows by mechanism, never by line number.
- **The prompt uses apostrophes** (`i'm`, `don't`, `that's`); `prompt_check` fails without them, and "its" for "it's"
  is checked by hand (manual item 8).
- **Every portal hand-off goes through `handoff_table.py --freeze <cmd>`** with the artifact, its chat message and the
  result file named `run<N>.md`; save the report into that file, then `versions.py result --cmd <cmd> --run <N>
  --verdict … --report …`. Follow-ups and confirms go without `--freeze`. An empty pre-created report is not a
  report: paste every result in, or the artifact check reads an older run.
- **Every follow-up ends with a `FINAL VERDICT:` line**; local dry runs and follow-ups also need `Reviewed sha256:` and
  `Blind:` lines (`docs/v3/LOCAL_GATE_2026-10-27.md`).
- **Any seed change re-runs stage 3's seed-bound checks**: reach (3.5r), design gate and style-leak lines with the new
  sha8 (3.5d, 3.5s), readings (3.8), the readiness skeleton (3.8r), and the local gate dry runs. Keep the manifest in
  step with the seed: a stale manifest fails the beacon check (3.5) and shows as a readiness WARN.
- **The time estimate starts from `docs/templates/TIME_ESTIMATE.md`.**
- **`artifact_check` now really compares reports**: reports that state the artifact's sha matter; one that states no
  hash shows NOT STATED and cannot catch staleness.
- **Readiness**: the skeleton comes from one fresh blind subagent (`--skeleton-brief`); its carve-outs off the counted
  and spare traps are seed bugs to fix before the `/injection` hand-off. Decide the neighbour leads, but they never
  block.

## Left as it is

- Gate 1.3 and the persona parity check need the user's Explorer paste of R1 though the check is marked AGENT.
- Gates 4.2 and 4.5 (eval logged in `BUDGET.md`), 4.7, 5.2d and 6.4 pass when there is nothing yet to check; the stage
  order puts a failing check before each of them.
- `qc_spec_build.py` still names the retired review-form path; it is used only to rebuild `docs/qc/`.

## Tests

Every tool `--self-test` (31 tools) PASS; `tools/tests/test_ask_overlap.py`, `test_beacon_check.py`,
`test_trap_plan_cross.py`, `test_verifier.py` PASS; `python3 -m unittest tools.tests.test_verifier tests.test_hgq` 38
tests OK; `node tools/seed_replay/seed_replay.js --self-test` passed; `node tools/tests/test_pool_templates.mjs` passed;
`tools/sim/probes/verify_all.py` PASS.
