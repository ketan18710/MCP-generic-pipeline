# Pack: moveops

The MoveOps Inc. project from `~/Desktop/Personal/MCP_Eval_V3`, branch `moveops-main` (commit ca7cae4). It was read with
`git show` only, never modified. This is the third pack, built on 2026-11-15 by following `BOOTSTRAP.md` as a test of
how close the pipeline is to plug-and-play (see `BOOTSTRAP_FEEDBACK.md`).

- `tools/load_universe.py`: git export -> PostgreSQL 16 base `moveops_2026_04_26`; `--task <id>` assembles the task's
  seed (inject, or changelog replay) into `moveops_2026_04_26_s<sha8>`. Adapted from StarPM's loader.
- `tools/build_catalog.py`: tool names, parameters, descriptions and the write list from the platform catalog and the
  saved runs' init lines. `tools/make_golden.py`: golden corpora (adapted from StarPM's).
- `sim/`: `svc_*.py` (8 services, 96 of 141 tools), golden corpora (3 build tasks + 4 hold-out tasks),
  `observed_schema.json`, `tool_catalog_flat.json`, `write_tools.json`, `TOOL_AGENT_BRIEF.md` (the brief the four
  service agents were given).
- `SIMULATOR_STATUS.md`: what is measured and what is not.

Not done yet (BOOTSTRAP steps 2-4, 6-8): `AGENTS.md`, `gates.json` (still the template's), the platform's docs and eval
texts under `docs/` and `platform/`, bank probes. Universe data, trajectories, seeds and calibration files live in
`universe/data/` (git-ignored) and are rebuilt by the tools.

## What changed in core after this test (2026-11-15)

`BOOTSTRAP_FEEDBACK.md` is the test's evidence and is not edited. Its findings were acted on like this:

| Finding | Status |
|---|---|
| Top fix 1: `golden.py` too lenient | done: STRICT line, SHAPE class, wider id keys plus `sim.id_keys` (lesson SIM-17). Re-measured: 410/414 strict on the build tasks |
| Top fix 2: a universe loader in core | not done. `SIMULATOR_BUILD.md` §1 now states the loader contract and names this pack's loader as the donor |
| Top fix 3: BOOTSTRAP step 0 and a template brief | done: `core/checks/inventory.py` (layout, empty files, donor overlap) and `core/docs/TOOL_AGENT_BRIEF.md` |
| Template gates name HarmonyGames files | done: `{seed}` `{prompt}` `{rubric}` gate variables; `pack_check.py` warns on the old names |
| `pack_check.py` PASS is shallow | done: it now prints tool coverage and the registered names the platform does not list |
| The `{"result": ...}` wrapper was one byte longer | done: compact outer wrapper, as in the recorded outputs of three universes (SIM-19) |
| Run databases were named `hgrun_` for every pack | done: `eprun_<pack>_<hex>` and `eptpl_<pack>_<seed8>` |
| HarmonyGames defaults in the registry | done: no default plain tools, and no default clock |
| Docs changed during the test | the template now carries a version (`2026-11-15b`) and lists the keys added since |
| Calibration path ambiguous | done: `universe/data/calibration/` in the BOOTSTRAP table |
