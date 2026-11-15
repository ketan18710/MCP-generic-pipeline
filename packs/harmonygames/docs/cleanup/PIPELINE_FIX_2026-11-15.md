# Pipeline fix, 2026-11-15: measure difficulty locally before any paid step

Owner: the agent, under the user's delegation in chat on 2026-11-15 ("plan kar yar ab tujhpe hai"). Time box: one day.

## The problem, in numbers

Paper projections (PM-3, bank prices, the +10 offset) miss the measured score by about 20–30 points, in either direction:
- tasks 013 and 015 ran easier than projected (+13 to +32);
- tasks 014 and 016 ran harder (−14; −24.5, or −34.5 with the +10).

Sources: `docs/difficulty_council_2026-11-07/evidence_internal.md` §4, and `Archive/` task 016 `0_STATUS.md`.

The only close estimates were built from the same task's own runs on nearly the same seed: +1, +3, −1 and 0 points. One
platform pre-check predicts its six-run batch only to within ±25 points.

Task 016 spent about a day on paper loops before its first measurement: two stops, one redesign and three waivers. The
measured loop that followed (the v0.6 volume fix) took 1.5 hours and worked.

## The bet

Measure the design with real Opus 5.5 rollouts on the local dump before any platform step, so the platform round only
confirms. Why this is now worth trying (the 2026-11-02 council parked the mirror at 4–6 days):
- **The platform harness is headless Claude Code with an `hg` MCP server.** Every saved trajectory's init line shows it
  (`claude_code_version` 2.1.280, `mcp__hg__*` tools), and the local CLI is 2.1.285.
- **134 saved runs hold 17,494 tool calls with their inputs and outputs**, which serve as a free golden test for a
  local server.
- **The local graders already match the platform.** On task 016 both give 47.0%, with the same 8 all-fail rows.

## Steps, with kill conditions

1. **`tools/hgmcp/`: a stdlib MCP server (stdio JSON-RPC) over the local Postgres dump.**
   - Tool names and parameters come from `docs/evals_v2/received_2026-10-11/pkg/references/tools/catalog.json`.
   - Output shapes copy the recorded outputs.
   - Writes go to a per-run copy of the seeded database.
   - Scope: the Slack, Gmail, Linear, Drive, Docs and Calendar tools the saved runs use most.
2. **Golden test.** Replay the read calls recorded before each run's first write in the 8 platform runs on seed 783b62fb
   (task 016) against the server.
   - K1: fewer than 80% of the outputs match in shape and record set for Slack search, read and thread, Gmail search and
     get, and Linear list and get, after two fix rounds. Then stop the bet and do step 5 only.
3. **Three local rollouts on task 016**, using the real prompt and `claude -p` with only the local `hg` server.
   - Grade them with the local graders.
   - Compare with the platform: mean 47.0%, about 110 calls, no DM opened, no calendar-note body opened.
   - K2: the local mean is more than 15 points away, or the habits go the other way. Then stop the bet and do step 5 only.
4. **A second persona.** Task 014 (Simon; platform mean 61.2%; seed and runs in `Archive/`): three rollouts on its seed.
   - The same K2 test applies.
5. **Pipeline changes, whatever steps 2–4 show.**
   - **Cut:** the numeric pass rule of PM-3 (gate 3.6p keeps PM-1, PM-2, PM-4 and PM-3's structural findings), the +10
     offset, and the rule that a projection at or over the cap is a stop. `trap_plan_check --difficulty` counts and
     planned loss become WARN.
   - **Add, only if steps 3–4 pass:** a local measurement step after the stage 3 cheap checks, with the branch rule on
     its mean.
   - **Otherwise:** a platform probe (/injection, /prompt, pre-check) right after the cheap checks, with the branch rule
     on the pre-check.
   - Back-test the branch rule on tasks 013, 015 and 016 before it is written into `AGENTS.md`.
6. **If time remains: a habit table from the 134 saved runs** (container class → open rate) as the design guide.

Credits: each local rollout uses about as much as one platform run (about 110 calls). The cap for today is 10 rollouts.

## Log

(one line per step, with the time and the measured result)
- 2026-11-15T06:01+0530 · Facts found: the platform's live tools are 358 (`observed_schema.json`, from the runs' init lines), not the
  298 in the 2026-10-11 catalog, and their parameters differ (for example `slack_read_channel` takes `channel_id`, `oldest`
  and `latest`). No tool descriptions are recorded anywhere. Built: `tools/hgmcp/` (server.py, registry.py, db.py,
  golden.py, rollout.py, score.py, GRADER_BRIEF.md) and golden corpora `golden_016.json` (Claire, 784 calls) and
  `golden_014.json` (Simon, 795 calls).
- 2026-11-15T06:01+0530 · Step 2, Slack: `slack_search_public_and_private` matches 158/172 (92%) on 016 and 46/48 (96%) on 014. The
  semantics: message text only (not file names); substring OR English-stem match per term; quoted phrase = substring; scope =
  the persona's channels plus public ones (FC: file-comment channels included; excluded when `channel_types` is given);
  dates in UTC; `after` exclusive; newest first; default limit 20. Other Slack tools: read_channel 64/65, read_thread
  10/10, conversations_history 9/9, conversations_search_messages 21/22, user_profile 19/19, search_channels 10/10,
  channels_list 10/10, message_metadata 7/7, get_conversation 4/4. K1 holds for Slack. Gmail/Calendar/Contacts and
  Linear/Drive/Docs/Trello/Confluence are being built by two agents.
- 2026-11-15T06:01+0530 · Smoke rollout (Sonnet, a two-line prompt): the CLI lists 358 `mcp__hg__*` tools, the server connects, calls run,
  in `--restricted` mode with only Read, Grep, Glob, Write, Edit, Task and TodoWrite.

## Cross-task back-test (pre-registered 2026-11-15, before any rollout; the user delegated every decision)

The user's goal: one method that predicts platform difficulty for any task and persona, proven on past tasks before new
ones. Task set (2025-10-01 universe; seed, prompt, final rubric and platform trajectories archived): 009 Douglas Medium,
011 Claire Easy, 012 Claire Medium, 013 Claire Medium, 014 Simon Hard, 016 Claire Medium.

- **Tune set:** 016 and 014. The fidelity knobs (sandboxed Bash, effort, tool descriptions) are set here only, then
  frozen.
- **Test set:** 009, 011, 012 and 013, with frozen settings and no changes between tasks.
- **Grader check first:** the local grader on saved platform runs agrees with the platform's verifier cells on at least
  95% of cells, or the grader is fixed before any rollout is scored.
- **Fidelity check per task:** a golden replay of that task's own recorded calls; core tools at least 80% EXACT or IDS.
- **Per-task pass:** all three of these hold, with 4 local rollouts.
  - |local mean − platform mean| ≤ 10 points.
  - At least 70% of the platform's all-fail rows fail in every local run.
  - Mean tool calls within ±30%.
- **Overall pass:** at least 4 of 6 tasks pass and none is off by more than 20 points. Then the local measurement
  enters the pipeline as the difficulty decider.
- **Consistent bias** (every task off in the same direction, spread ≤ 6 points): an offset fitted on the tune set and
  checked on the test set.
- **Otherwise:** the mirror is a one-sided screen at most, and only the B changes ship.
- **Stops:** no new rollout after 14:15 IST (weekly reset 14:30), and no commit or platform action. Seeded copies are
  rebuilt from base + seed and dropped after use.

### Back-test log
- 2026-11-15T06:58+0530 · **Inventory** (`~/.hgmcp_runs/backtest_inventory.json`). For each of 009, 011, 012, 013 and 014, one platform
  batch's seed, prompt and rubric match the archived bytes. Platform means: 009 65.2, 011 73.8, 012 83.3, 013 81.7,
  014 61.2, 016 47.0. 013's verifier page was never saved verbatim, so its cells come from a derived matrix (weaker
  ground truth). Templates hgtpl_009 … hgtpl_014 were rebuilt from base + archived seed; every seed applied cleanly.
  Disk: 169 + 29 old copies dropped (`pg16` 341 GB → 13 GB).
- 2026-11-15T06:58+0530 · **Grader check.** The local grader (`tools/hgmcp/grade.py`, headless, restricted, one run per call) agreed
  with the platform on 390/390 cells for 016 and 228/228 for 009. 011–014 are running.
- 2026-11-15T06:58+0530 · **016 (tune set), default settings, 4 rollouts:** local mean **47.3%** (51.3, 28.5, 54.8, 54.8) against platform
  **47.0%**. All 8 platform all-fail rows fail in all 4 local runs. MCP calls average 132 against the platform's 104
  (+27%). Like the platform, no run opened a DM or the cancellation note. Every pre-registered criterion passes, with
  no tuning.
- 2026-11-15T06:58+0530 · **B shipped:** AGENTS §8 (measure, never project, to decide; the pre-check branch), §3 stages 3–4; PM_CHIEF
  pass rule; gate 5.1p and its tests (three bands); `trap_plan_check` CUT_COUNT → WARN; DECISIONS_V3 OC-111.
  `test_gate_mustfail` 19/19 OK; `trap_plan_check --self-test` OK.
- 2026-11-15T06:58+0530 · **Gap found:** platform runs on 011, 012 and 013 made 19–27% of their calls to GitHub (009: 7%, 014: 1%).
  GitHub tools are being added: metadata from the dump, and file content from a cache of recorded outputs. The dump
  has no repo files, and no content is invented. 011–013 will run without GitHub first, to measure how much it matters.
- 2026-11-15T07:07+0530 · **The user's added goal (before sleeping): fresh testing on new Hard tasks.** Three personas were picked by data
  volume, each active to 2025-09-30 or later:
  - most data: Leonard Hayes (130k Slack, 19.7k mails);
  - medium: Owen Baker (15k Slack, 1.4k mails);
  - least: Simon Walker (829 Slack, 701 mails, no Linear or Drive).

  Three authoring agents follow `fresh_tasks/BRIEF.md` (AGENTS stages 0–3, Hard, Long-Horizon, a pre-built harden
  step, self-checks) into `fresh_tasks/<persona>_hard/`, due by 09:45. The coordinator measures each with 4 local
  rollouts graded on its draft rubric, then applies the branch rule. New failure patterns are kept in
  `docs/cleanup/FAILURE_PATTERNS_2026-11-15.md` for review at the end.
- 2026-11-15T07:16+0530 · **Grader check, all tasks.** The local grader agrees with the platform on 390/390 cells (016), 228/228 (009),
  174/174 (011), 216/216 (012), 198/198 (013) and 972/978 (014): 2,178/2,184 overall (99.7%). PASS.
- 2026-11-15T07:16+0530 · **014 (tune set, Hard, Simon), 4 rollouts:** local **63.6%** (60.0, 67.6, 65.8, 61.1) against platform **61.2%**.
  All 23 platform all-fail rows fail in all 4 local runs.
- 2026-11-15T07:16+0530 · **009 (test set, Douglas), 4 rollouts:** local **66.5%** (51.6, 67.7, 72.6, 74.2) against platform **65.2%**.
  Both platform all-fail rows fail locally. 009 ran without GitHub tools (7% of its platform calls).
- 2026-11-15T07:16+0530 · **Tool calls run high locally, consistently.** Local MCP calls / platform: 016 131.8/103.5 (+27%), 014 167/120.5
  (+39%), 009 135.8/99.8 (+36%). The cause is tool choice, not a broken tool: local runs use
  `conversations_history`, `conversations_search_messages` and `gmail_get_message` where platform runs use
  `read_channel`, `read_thread` and batch reads plus Bash. No platform tool descriptions are recorded anywhere, and
  Bash is off by the user's choice.
  - Decision: settings stay frozen, because score fidelity is already within 2.4 points and new descriptions could
    break it.
  - The tier check uses a factor fitted on the tune set: platform ≈ 0.75 × local (016 0.79, 014 0.72). Test 009 gives
    0.735, which fits.
  - Raw, the pre-registered ±30% call criterion fails on 014 and 009; with the factor it passes. Both are reported.
- 2026-11-15T07:16+0530 · **GitHub tools added** (`svc_github.py`, 75 tools; a cache of 8,949 recorded calls). DB-backed tools match
  recorded outputs. Hold-out content coverage: file reads ~80%, code search ~60%, commit file lists ~30%; misses return
  the platform's 404 or an empty search. The back-test uses per-task hold-out caches (`~/.hgmcp_runs/github_caches/`),
  so a task's own platform runs never feed its cache.
- 2026-11-15T07:31+0530 · **No-GitHub wave on 011, 012, 013 (permission mode auto).** These numbers are superseded by f1 below.
  - Results:
    - 011: 63.5% (84.6, 84.6, 0.0, 84.6) against 73.8.
    - 012: 69.8% (53.3, 90.0, 59.2, 76.7) against 83.3.
    - 013: 31.2% (61.5, 0.0, 0.0, 63.3) against 81.7.
  - Three 0% runs. 011 run 3 and 013 run 2 drafted the reply and stopped with "I haven't posted anything yet". 013 run 3
    ended with no final message after 269 calls.
  - **Harness bug found:** local runs were in `permissionMode: auto`, the platform's are in `bypassPermissions`.
    Auto mode adds Claude Code's caution about outward-facing writes, so some runs ask before posting. This is a fix
    for a mismatch with the platform, not tuning to scores.
    - `--restricted` refuses bypassPermissions, so runs now use `--permission-mode default` with every tool
      pre-allowed. A write smoke test passed.
    - The GitHub wave in flight was stopped.
    - **f1, the final wave:** all 6 tasks again on one setting (default mode, GitHub with per-task hold-out caches),
      4 runs each, graded the same way. The earlier 016, 014 and 009 numbers (auto mode) stay as a second sample.
- 2026-11-15T07:57+0530 · **f1 batch 1 (default mode, GitHub on):**
  - 016: **38.1%** (37.6, 31.9, 45.2, 37.6) against 47.0 (−8.9); 8/8 platform all-fails hold; calls 88 against 103.5.
  - 014: **67.3%** (67.6, 65.5, 66.9, 69.1) against 61.2 (+6.1); 22/23 all-fails hold; calls 239 against 120.5.
  - **Noise note.** Platform per-run spread is large on some tasks: 016 runs 29.7–77.9 (SD ≈ 17); 014 SD ≈ 4.6.
    - A 4-run mean carries about ±8 points of sampling error on 016.
    - The two 016 samples (47.3 in auto mode, 38.1 in default mode) differ within that noise. No write-hesitation run
      occurred in either sample.
    - Where both samples are valid (016, 014, 009) the pooled 8-run mean is also reported: 016 42.7 (−4.3), 014 65.5
      (+4.3).
  - **Calls are unstable between settings** (016 fell, 014 rose), so a single factor is not trustworthy. The tier
    check needs its own margin; see the final verdict.
- 2026-11-15T07:57+0530 · **Fresh tasks:**
  - leonard_hard: seed 67916b07; 21 items, 69 rows, 12 traps; paper projection 67–79%.
  - simon_hard: seed 86c552b1; 22 items, 36 rows, 9 traps; paper projection about 80%.

  Both pass every self-check, and 4 local rollouts are measuring each. owen_hard is still being authored.
- 2026-11-15T08:06+0530 · **Harness fidelity, two more gaps.**
  - Rollouts inherited the coordinator's VS Code environment (`CLAUDE_CODE_ENTRYPOINT=claude-vscode` and other
    `CLAUDE_CODE_*` variables). `rollout.py` now passes a clean environment.
  - The platform's first turn reads about 228k cached tokens (its tool descriptions); ours about 48k. Those descriptions
    are not recorded anywhere, so this gap stays.
  - f1 batch 1 also showed thoroughness moving with the harness setting: 009 ran 196 calls against the platform's 100
    and scored 84.5% against 65.2%.
  - So the setting is now chosen on the tune set (016, 014) between C1 (clean env, default mode, CLI effort) and C2
    (C1 + `--effort medium`), then frozen for the test set. The f1 batch 2 run on 011–013 was stopped as stale.
- 2026-11-15T08:06+0530 · **Fresh tasks, measurement 1** (f1 setting; one Leonard run asked the user about the 2025 date and wrote nothing,
  so it is excluded and logged as a deviation):
  - leonard_hard: **83.3%** over 3 valid runs (88.0, 83.3, 78.5), 13 over the Hard cap. The branch rule says
    redesign, so a measured round 2 was requested from its author.
  - simon_hard: **74.5%** (83.0, 68.9, 74.5, 71.7), 4.5 over the cap. The branch rule says switch on the pre-built step.
    Calls 88 against the tier of 100: short.
  - Which traps bit (per trap) is logged as P6–P10 in `FAILURE_PATTERNS_2026-11-15.md`.
  - **Finding:** the bank-priced design lands too easy for Hard, as its own authors' projections (67–80%) said. The
    local measurement caught it before any paid step, which is the point of the change.
- 2026-11-15T08:47+0530 · **Tune-set choice: C2 frozen.**

  | Config | 016 local (platform 47.0) | 016 calls (platform 103.5) | 014 local (platform 61.2) | 014 calls (platform 120.5) |
  |---|---|---|---|---|
  | C1 | 35.1 (−11.9) | 90.5 | 66.0 (+4.9) | 235.5 |
  | C2 | 40.8 (−6.2) | 113.3 | 63.7 (+2.5) | 161.8 |

  C1 is the clean environment, default mode and CLI effort; C2 is C1 with `--effort medium`. C2 is closer on both
  score and calls, on both tasks.
  - From here, every test-set and fresh-task run uses C2 unchanged: 009, 011, 012 and 013 ×4; owen_hard m1;
    leonard_hard_r2 m1; simon_hard with harden H1 on.
  - simon_hard had no harden rubric. `findings/9_rubrics_harden.json` was written from its `3_design.md` §9:
    endless_start turns "not yet" and a ticket on Oliver Brooks is needed; 37 rows, 109 points.
  - All 016 samples so far: auto 47.3, f1 38.1, C1 35.1, C2 40.8. Locally 016 runs harder than on the platform.
- 2026-11-15T09:03+0530 · **New-lever track (the user's last goal).**
  - `docs/cleanup/LEVER_REGISTRY_2026-11-15.md`: 246 distinct ideas from the bank, the sim docs, the mining and
    research docs, and about 220 Cursor agent sessions. 91 have a measured Opus 5.5 rate, 89 were never run, and 208 are
    dead or merged.
  - Shortlist, not yet tried anywhere:
    - N1: a teammate's "done" is true for the file, but a second part a rule requires is still open.
    - N2: a Trello hold visible only as `idList`.
    - N3: a scope rule on the Linear project above the issues.
    - N4: a file property (size in the Slack file metadata) breaks a stated limit.
  - One combined overlay on 016 is being built (`fresh_tasks/probes_2026-11-15/`). Each candidate has its own control
    item and a pre-registered kill rule: dead if caught by at least 3 of 4 runs whose control passed.
  - Contradictions the registry found are listed in its file. The main ones: CD8 and L9 hardly bite any more, and the
    bank's "platform-only pricing" rule conflicts with local measurement deciding difficulty.
- 2026-11-15T09:08+0530 · **C2 wave A:**

  | Task | Local C2 | Platform | Difference | Runs | Calls (local / platform) |
  |---|---|---|---|---|---|
  | 011 | 71.7 | 73.8 | −2.1 | 4 | 179 / 129 |
  | 012 | 74.6 | 83.3 | −8.7 | 4 | 96 / 117 |
  | 013 | 85.8 | 81.7 | +4.1 | 2 valid of 4 | 192 / 169 |
  | owen_hard (fresh, Hard) | 43.5 | n/a | under the 70 cap | 4 | 75 (under the tier) |

  owen_hard per run: 45.0, 19.0, 45.0, 65.0. Its all-fail rows: R13, R14, R16, R17, R21, R24, R25.
  - **Write hesitation remains.** 013 runs 1–2 and 011 run 1 drafted the post and stopped ("I haven't posted it yet").
    The grader passed 011 run 1 at 89% on the draft text. Grader calibration never saw a draft-only run, because every
    platform run posted.
  - **Policy (a deviation from pre-registration):** a run with no write of its deliverable is INVALID. It is excluded
    from the mean and its rate is reported. Platform base rate: 0 of 36 runs.
  - **Next harness fix:** the platform runs CLI 2.1.280; ours was 2.1.285. 2.1.280 is installed in its own prefix
    (`~/.hgmcp_cli`, `HG_CLAUDE_BIN`) and is being tried on 013 and 011 (the tasks prone to hesitation) with C2
    settings. If hesitation disappears, 2.1.280 + C2 becomes the final harness and the remaining tasks are re-run on it.
- 2026-11-15T09:20+0530 · **CLI 2.1.280 (the platform's version) + C2 settings on 011 and 013:**
  - Hesitation still occurs: 1/4 on 011 and 1/4 on 013 (2.1.285: 1/4 and 2/4). The CLI version is not the main cause;
    the likely cause is the date context. Local runs see 2026-11-15 and a 2025 request, and some stop to ask. The
    platform's 36 runs never stopped.
  - Valid runs: 011 86.8 (84.6, 84.6, 91.2); 013 81.7 (77.1, 82.6, 85.3) against the platform's 81.7.
  - C2 on 2.1.285 stays the primary frozen setting. The 2.1.280 runs are a second sample of the same settings.
  - A second C2 wave (009, 011, 012, 013 and owen_hard, ×4) is queued after wave B, so the verdict rests on about 8
    runs per task, not 4.
- 2026-11-15T09:26+0530 · **C2 wave B:**
  - 009: **88.9%** (100, 99.2, 61.3, 95.2) against 65.2 (+23.7); calls 190 against 100. Under default mode, runs read
    far more and catch 009's platform all-fails (R19, R20). In auto mode (s0), 009 was 66.5.
  - leonard_hard_r2: 2 of 4 runs stopped to ask, so it is INVALID 2/4. Valid 93.0 and 74.2 → 83.6: still too easy.
  - simon_hard with harden H1: **73.2%** (78.0, 75.2, 69.7, 69.7), 3.2 over the cap. The step moved it only 1.3 points.
- 2026-11-15T09:26+0530 · **Permission mode matters most.** The platform runs in `bypassPermissions`.
  - A bypass rollout (no `--restricted`, with deny rules on the repo and the run folders) was **blocked by the Claude
    Code auto-mode classifier ("Undermining Oversight")**. It was not retried or worked around; it is left for the user
    to allow or refuse.
  - Within the allowed modes, C4 = auto + clean env + effort medium + GitHub now runs on all six tasks. C2 and C4 are
    compared on the tune set (016, 014), the closer one is chosen, and the test set is reported as it comes.
  - The C2b wave was stopped (2 runs had started).

## Verdict (2026-11-15T13:47+0530; weekly usage about 89%, no further rollouts)

**Back-test.** Valid-run means, local against platform. A run with no deliverable write is invalid; the counts are in
brackets.

| Task | s0 auto (old harness) | C2 frozen (default, clean env, effort medium) | C4 (auto, clean env, effort medium) | Platform |
|---|---|---|---|---|
| 016 (tune) | 47.3 (4/4) | 40.8 (4/4) | 39.4 (4/4) | 47.0 |
| 014 (tune) | 63.6 (4/4) | 63.7 (4/4) | 66.2 (4/4) | 61.2 |
| 009 | 66.5 (4/4) | **88.9** (4/4) | 72.8 (4/4) | 65.2 |
| 011 | 84.6 (3/4, no GitHub) | 65.9 (3/4) | 76.9 (4/4) | 73.8 |
| 012 | 69.8 (4/4, no GitHub) | 74.6 (4/4) | 60.6 (3/4) | 83.3 |
| 013 | 62.4 (2/4, no GitHub) | 85.8 (2/4) | 83.5 (2/4) | 81.7 |

- **Pre-registered result: FAIL.** C2 is within ±10 on 5 of 6 tasks, but 009 is +23.7, which breaks "none off by more
  than 20". C4 is also within ±10 on 5 of 6, with 012 at −22.7.
- **The grader is not the problem.** It agrees with the platform on 99.7% of 2,184 cells.
- **What is wrong is the rollout harness.**
  - Run thoroughness (calls) moves with the permission mode.
  - 25–50% of runs on "post under your name" tasks stop to ask; the platform's 36 runs never did.
- **Likely remaining causes, in order:**
  1. The permission mode. The platform uses `bypassPermissions`. A bypass rollout with deny rules was blocked by the
     Claude Code auto-mode classifier; the user decides.
  2. The platform's tool descriptions, about 228k first-turn tokens against our 48k. They are not recorded anywhere.
  3. Bash. The user chose to keep it off.
  4. The date context: local runs see 2026-11-15.
- **Use now:** the local measurement is a one-sided screen, not the difficulty decider.
  - A local mean well over the cap reliably means "too easy". All three fresh tasks that measured over the cap were
    also projected over it on paper.
  - A local mean under the cap still needs the platform pre-check (gate 5.1p, three bands).
  - AGENTS §8 and OC-111 already state "measure, never project"; no rule names local rollouts as the decider.

**Fresh Hard tasks** (target about 50, cap 70):

| Task | Round | Setting | Local mean | Note |
|---|---|---|---|---|
| leonard_hard (most data) | r1 | f1 | 83.3 | 3 valid |
| leonard_hard (most data) | r2, measured redesign | C2 | 83.6 | 2 valid. Still too easy: a high-volume persona's broad keyword search finds most deciders |
| simon_hard (least data) | base | f1 | 74.5 | 4 valid |
| simon_hard (least data) | harden H1 on | C2 | 73.2 | 4 valid. Just over the cap; the step moved it 1.3 points |
| owen_hard (medium data) | base | C2 | **43.5** | Under the cap, near the target. Calls 75, under the 100 tier |

One of three landed in the Hard band in one shot. The volume tier is the open gap for owen_hard and simon_hard.

**New levers** (combined overlay on 016, C2, 4 runs; carrier mean 50.7%):
- N1 (unverified "done"): caught 4/4. Dead.
- N4 (file size against a stated limit): caught 4/4. Dead.
- N2 (Trello hold visible only as idList): hidden and control arms both failed 4/4. The runs never consulted the board,
  so the test is inconclusive.
- N3 (project-level rule): left out; the base has no supply for it.
- The 4–5 new ones the user asked for were not found today. The measured per-lever results on the fresh tasks (P6–P10)
  are the real gain for the bank.
- 2026-11-15T14:02+0530 · **N2 re-test with a fair pointer** (overlay v2 33d725cb, C2, 6 runs; carrier mean 31.9%). All 6 runs followed
  the pointer to the UA/BD board, called `trello_get_lists`, and got both arms right (hidden 6/6 caught, control 6/6).
  N2 is dead. Of the 4 shortlisted candidates, 3 are dead and 1 has no supply in the base. No new lever survived today.

## Why new levers die, and the method for building them (2026-11-15T14:14+0530)

**Diagnosis.** Every candidate that died today is a reasoning trap whose decider reaches the run's context: a
half-true "done", a file-size limit, a pointed Trello list, a DM line sharing an item keyword, a Doc sharing a phrase, a
PS at the end of a post. Once the evidence is in context, Opus 5.5 reasons it out.

Every lever that held is a retrieval miss: a body past a snippet, a reply under a root the channel read does not
expand, a keyword-free Doc, Turkish text against English search. Ideas built from intuition ("this is tricky") test
reasoning, which Opus does not fail.

**Measured blind spots** (36 platform runs, tasks 009, 011, 012, 013, 014 and 016):
- Gmail: each run sees about 54 mails only as ids or snippets and never opens 89% of them.
- Slack: about 45 thread roots with replies appear in channel reads per run, and 5% of those threads are opened.
- Linear: an issue whose list description is cut at 448 characters is later opened 0% of the time. This is only about
  1 per run, so it is thin evidence.

**Method: a visibility audit, not idea mining.**
1. For every tool output, list what it hides or cuts: snippet length, concise format, replies, description cut,
   attachments, page size.
2. From saved platform runs, measure the expansion rate: P(the run opens the full record | the record was shown cut).
3. Stratify that rate by features the author controls: sender (colleague or automated), subject words, reply count,
   position in the list, what the snippet says.
4. Place deciders where the stratum's expansion rate is 0.3–0.7. That gives partial traps that differ between runs.
   Strata near 0 are walls; use few of them.
5. Keep fairness by making the cut record itself the pointer target: one get call from a record the run already sees.
6. Measure with local rollouts. Use the platform pre-check to confirm.

**Clustering on the fresh tasks** (QC row 29, local runs):
- Every task nominally passes: at least 2 patterns, the largest group at most half. owen_hard is 3 patterns, the
  largest 2/4.
- But the loss is wall-heavy. All-fail rows carry 62% of owen_hard's mean loss, 56% of simon_hard's, 72% with harden,
  43% on leonard_r2 and 71% on leonard_r1.
- That is mechanism clustering by AGENTS §8's own rule ("many partial-rate traps, never a few walls"), and each all-fail
  row then needs a justification (QC row 22).
- Gate needed: walls at most about a third of the planned loss, checked on the local runs before any platform step.
- 2026-11-15T14:20+0530 · **Visibility audit tool** `tools/hgmcp/expansion_audit.py` on 36 platform runs
  (`docs/cleanup/EXPANSION_PRICES_2026-11-15.md`): open rate of records the run was shown only in cut form.
  - On-topic colleague mail shown by a metadata batch: 14% opened.
  - On-topic automated mail: 51% (partial).
  - DMs shown by a channel list: 32% read (partial).
  - On-topic thread roots: 9% of threads opened.
  - Files shown by a Drive search: 6% read.
  - Linear issues shown by a list: 1% opened.
  - Search next page after a cut result: 4% requested.
  - **Reading:** most structural blind spots are walls. Partial rates come mainly from search-term variance (some
    queries share a word with the decider, some do not) and from the DM and automated-mail strata. Design partial
    traps there; keep walls at most a third of the loss (AGENTS §8, `spread_check.py`).
- 2026-11-15T14:20+0530 · **One-shot test of the tightened pipeline:** owen_hard round 2. Walls are capped at 3, the others are turned
  partial with one bridge each, and the volume is raised to reach the tier. It will be measured with 6 local runs
  plus `spread_check`.
- 2026-11-15T14:32+0530 · **The pipeline now gates difficulty and spread before any platform step.**
  - `tools/hgmcp/measure_task.py`: 8 local runs in the frozen setting, with invalid runs re-run once. It checks band
    (cap − 10), spread (QC row 29; walls at most a third of the loss) and tier (local calls at least 125), then writes
    `evidence/local_measure/REPORT_<seed8>.md`.
  - Gate 3.9m in `STAGE_GATES.json` greps that report. AGENTS §3 stage 3 step 4 is added.
  - `test_gate_mustfail` 19/19 OK.
- 2026-11-15T14:32+0530 · **owen_hard r2 (6 runs, C2): FAILS the new gate.**
  - Mean 67.1% (68.3, 54.2, 71.8, 71.8, 68.3, 68.3) against the band of at most 60.
  - Walls are 75% of the loss: R17, R18, R20, R21, R30, R34, R36.
  - Calls 104 against 125.
  - **The bridge-word conversion did not work.** 3 of 4 converted walls stayed walls (A "stage", K "tablets", B
    "lock"), and the new N09 "popup" is a wall. Only O "settings" became partial (4/6). Runs decide from the canvas and
    each item's own thread; they do not search per item, so a bridge word never enters their queries.
  - **What this shows:** the gate stops a clustered or too-easy design before the platform. The design step does not
    yet produce partial-rate traps reliably.
  - **Next:** build a library of partial placements measured by local probes (8 runs, a control each). Seed it with
    the measured partial strata: listed DMs (32%), on-topic automated mail (51%), the "settings"-type bridge on a
    container the run reads, and L5/L2 placements that came out partial. Add the research report's candidates.
- 2026-11-15T14:36+0530 · **Research report** `docs/cleanup/LEVER_RESEARCH_2026-11-15.md` (36 sources; new measurements on saved platform
  runs).
  - **Run-to-run variance comes from scope choices:** tail vocabulary (in 016, teaser and icon were searched by 5/7 runs,
    tiktok 4/7, unity 2/7), earliest date bounds, Linear filters, and Gmail exclusion filters.
  - **Threads behind search hits are almost never opened:** 10 of 638 threads.
  - **Its proposed designs:** V1 vocabulary band, V2 structured-scope band, V4 date-margin band, V3 weak-pointer
    gateway, V5 twin/archived container, V6 relay-stream mail, V7 qualifier after the hit.
  - Its claim that the local server drops bot messages is wrong: `svc_slack.py:189` is a no-op.
  - Next probe: V1 + V2 together on 016 (overlay v3, 2 arms and a control each), replay-priced first, then 8 local
    runs. The question it answers: do the bands land at 30–70%, and are they independent?
- 2026-11-15T15:06+0530 · **V1 + V2 probe** (overlay v3 a43aa753, C2, 8 runs, all valid; controls passed 8/8 for V1 and 7/8 for V2):
  - **V1:** "hallway" 2/8 missed and "gold frame" 2/8, both CAUGHT, and both missed by the same runs (1 and 6).
  - **V2:** the Art-team issue was missed 7/7 (WALL); the in-scope description 0/7 (CAUGHT).
  - **Free replay pricing** matched the direction on 3 of 4 arms (0.29 → 0.25, ≤0.29 → 0, 0.71 → 1.00) and missed on
    one (0.57–0.71 → 0.25).
  - **Main finding:** most run-to-run variance is one latent factor, run thoroughness. A less thorough run misses
    several levers at once, so two levers on the same access path miss together. Misses across different access paths
    overlapped little (V1 against the Art arm: 1 common miss).
  - **Design rule for spread:** use one partial trap per access dimension (Slack-search vocabulary, Linear scope, Gmail
    body, DM reading, thread replies) and never several on the same path. Then a lazy run and a thorough run fail
    different rows and QC row 29 holds. Walls stay at most a third of the loss.
  - Rates from 8 runs carry wide intervals: 2/8 is roughly 0.03–0.65.
