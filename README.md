# eval-pipeline

A project-independent pipeline for authoring agentic evaluation tasks: tasks where a strong model must fail some rubric
rows for fair reasons. It started as the HarmonyGames pipeline (2026-09 to 2026-11).

- `core/` is project-free:
  - `engine/`: the gate runner and the freeze/lock ledger;
  - `sim/`: the local simulator harness (an MCP server over a local universe, headless rollouts, a calibrated grader,
    measure and spread gates, golden replay, the open-rate audit);
  - `bank/`: the versioned, model-tagged failure-mechanism bank;
  - `checks/`: the design check and the pack check;
  - `docs/`: METHOD, SIMULATOR_BUILD and AUTHORING (Mode B: the agent writes the final prompt, Oracle Events,
    criteria, time estimate and seed in every pack; the author owns them).
- `lessons/` holds the process failures already paid for, each with the guard that prevents it.
- `packs/` holds one folder per project:
  - `harmonygames/` is complete and in use;
  - `starpm/` is the second project, used to prove plug-and-play;
  - `moveops/` is the third, built by a fresh agent from `BOOTSTRAP.md` alone (tools and grader; no rules or gates yet);
  - `_template/` is where a new project starts; its `README.md` lists every `project.json` key.
- `BOOTSTRAP.md` is the playbook for an agent plugging in a new project. Step 0 is `core/checks/inventory.py`.

Quick checks:
```
EP_SELFTEST_OK=1 ./selftest.sh                  # every core self-test, the bank, each pack's config and tool list (touches ~/.hg_localdb)
python3 core/checks/pack_check.py packs/<name>  # a pack's project.json is complete
EP_PACK=$PWD/packs/starpm python3 core/sim/golden.py packs/starpm/sim/golden_12b4.json
```
Universe dumps and local databases are never committed.

## Where it is proven (2026-11-15)

The same `core/` runs three universes; only the pack differs. MoveOps was built by a fresh agent from `BOOTSTRAP.md`
alone, in about 30 minutes, with no core edits (`packs/moveops/BOOTSTRAP_FEEDBACK.md`).

| | HarmonyGames | StarPM | MoveOps |
|---|---|---|---|
| Tool names (implemented) | 358 (232) | 268 (244) | 141 (96) |
| Golden replay, STRICT exact | 81.3% on task 016 (362/445; 70 more have the right records with other content) | 99.1% Opus (1,192/1,203); 99.2% Gemini (1,522/1,535) | 99.0% (410/414); 95.5% on 4 hold-out tasks |
| Grader against the platform verifier | 99.7% of cells (2,178/2,184, 6 tasks) | 100% (306/306, 2 tasks) | 100% (198/198, 3 tasks) |
| Rollout back-test, pre-registered | within ±10 on 5 of 6 tasks (worst +23.7) | within ±10 on 2 of 3 tasks; fd7b −64.8 (no Bash locally) | not run |
| Status | one-sided screen | one-sided screen | tools and grader only |

"One-sided screen" means a local "too easy" is believable, and a local "hard enough" is confirmed on the platform. A
fourth universe (Mortgage/Keystone) has been inventoried with `core/checks/inventory.py` but not built.

Known harness gaps:
- no Bash locally (the platform's agent uses it to parse large results);
- the default permission mode, where the platform uses bypassPermissions;
- the CLI shows the account's email and the machine's user name to the local agent.

Each is listed in the packs' `SIMULATOR_STATUS.md` and is the user's decision.
