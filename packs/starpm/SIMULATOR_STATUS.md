# StarPM simulator status (2026-11-15)

Verdict: **the tools and the grader are proven, and the rollouts are a one-sided screen.** The rollout back-test on
three tasks (end of this file) found:
- two tasks within ±10 of the platform;
- one task much harder locally, because the platform's agent parses large results with Bash and local runs have no
  Bash.

So "too easy" from local runs is believable, but "hard enough" still needs the platform's runs. This matches
HarmonyGames.

- **Universe.** The base `starpm_2026_07_01` matches the platform export: 3,892 rows in 33 non-empty tables out of 60,
  equal per table. Eleven seeded task databases were rebuilt by changelog replay plus inject (`tools/load_universe.py`).
- **Tools.** 244 of the 268 platform tool names are implemented in `sim/svc_*.py` (8 services); the rest return the
  platform's error shape. The golden replay covers every recorded call made before a run's first write:

  | Corpus | Calls replayed | Matching (EXACT or IDS) | STRICT exact (golden.py after the fix of 2026-11-15) |
  |---|---|---|---|
  | Opus 4.8, 11 tasks | 1,203 | 1,195 (99%) | 1,192 (99.1%) |
  | Gemini, 11 tasks | 1,535 | 1,526 (99%) | 1,522 (99.2%) |

  Per service, from the three build agents:

  | Service | Match |
  |---|---|
  | Linear | 523/523 EXACT (Opus and Gemini together) |
  | Slack | 683/683 EXACT (Opus and Gemini together) |
  | Airtable, QuickBooks, HubSpot | about 100% each |
  | Gmail | 97% |
  | Calendar | 96% |
  | Contacts | 96% |

  Calls to names the platform does not list (for example `peer_list`, `search_public`) are skipped, because the
  platform answered them with an error too.
- **Wire form** (`project.json` `sim.error_style`):
  - results: `{"result": "<json string>"}`;
  - plain text: `{"result": "<text>"}`;
  - errors: `Error executing tool <name>: <json>`.
- **Grader, calibrated across universes.** The core grader (`core/sim/grade.py`) was used unchanged on StarPM's own
  platform runs. Against the platform verifier pages it agrees on:

  | Task | Rubric rows | Opus 4.8 runs | Cells agreeing |
  |---|---|---|---|
  | 12b4 | 23 | 6 | 138/138 |
  | 2960 | 28 | 6 | 168/168 |

  That is 306/306 overall. The local and platform means are identical: 89.9% and 66.1%, with pass@1 0% and 16.7%.
- **Smoke rollout through core** (2026-11-15):
  - server `starpm` connected;
  - 268 MCP tools listed;
  - permission mode `default`;
  - a read-only question answered from the right records.
- **Rollout back-test:** three tasks, three personas, pre-registered. The results are in the table at the end of this
  file.
- **Gaps.**
  - 73 of 74 Opus runs read company PDFs that are not in any export, so a sandbox export is needed. Until then, local
    runs work without them, which can make a task look harder than it is.
  - Local Gemini rollouts are not possible, so only the Claude side of the dual-model gate can be simulated.
  - The platform harness is bypassPermissions on CLI 2.1.177, while local runs use the default mode. Turning bypass on
    is the user's decision (see `BOOTSTRAP.md`, hard rules).
  - 7–9 tasks have no inject or changelog and cannot be replayed.

## Rollout back-test, three tasks (2026-11-15)

Pre-registered before any local run; see each task's `task/backtest_<task>/PREREG.md`, git-ignored with the task
data. Local setting:
- `core/sim/measure_task.py`, 8 runs per task, `claude-opus-4-8`, effort medium, default permission mode;
- restricted, no Bash, no company PDFs;
- graded with the platform rubric and the core grader.

Run 1 used the machine date. Run 2 added `rollout.model_date` and changed nothing else. The platform's agent sees
"today (July 1, 2026)", and the local CLI otherwise shows the machine's date.

| Task (persona) | Platform, Opus 4.8, 6 runs | Local run 1, no date | Local run 2, with date | Criteria (run 2) |
|---|---|---|---|---|
| 12b4 (brooke.phillips) | pass@1 0/6, mean 89.9 | 0/8, 85.9 | 0/8, 87.0 | all PASS: same verdict, −2.9, R11/R20/R21 8/8 |
| makeready (john.smith) | pass@1 0/6, mean 76.8 | 0/8, 78.3 | 0/8, 77.7 | all PASS: same verdict, +0.9, R3/R4/R10/R13 8/8 |
| fd7b (carlos.mendez) | pass@1 2/6, mean 90.7 | 0/8, 19.9 | 0/8, 25.9 | mean FAIL (−64.8); verdict PASS but harder; patterns PASS (3) |

Calls per run: local 31–37, against about 40 on the platform. The platform's count includes the Bash calls below,
so gate 3.9m's tier check fails locally on all three tasks.

**Why fd7b misses: the harness, not the tools.**
- The prompt names no unit. The seed's unit is Las Palmas 8B, and the base universe has a near-identical Las Palmas
  8D with its own lease signing.
- All six platform runs met 8B in `slack_read_channel` C002 or C004. They then parsed the large saved tool results
  (121 Airtable records, Linear lists) with **Bash**: 6–21 non-MCP calls per run. With that, most of them moved from
  8D to 8B.
- Local runs read the same channels; `slack_read_channel` replays 20/20 EXACT on this seed. Without Bash, 5 of 8
  stopped at 8D.

Bash stays off in local rollouts by the user's decision (2026-11-15). So on tasks where the deciding records sit in
large lists, local runs are harder than the platform.

**Verdict: a one-sided screen.**
- 2 of 3 tasks land within ±10, and the platform's all-fail rows are reproduced on both.
- When the local runs say "too easy", believe it.
- When they say "hard enough", confirm on the platform. This is most important when the task's deciding records sit
  in large lists, which the platform's agent parses with Bash.

**Harness fixes found by this back-test** (lessons SIM-16, SIM-18, SIM-19):
- the model's date;
- the run's folder moved outside every git repository: inside one, the CLI showed the repository's git status and
  user name;
- the compact result wrapper.

The account's email and the machine's user name still reach the local agent through the CLI's own context. The
platform's agent sees neither. Changing that means another way of authenticating the CLI, which is the user's
decision.
