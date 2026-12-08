# Pack template

Template version: **2026-11-15b**. A pack copied from an earlier version should compare its `project.json` with the
key table below; keys added since: `rollout.model_date`, `difficulty.blocking_checks`, `sim.id_keys`, and the
`{seed}` `{prompt}` `{rubric}` gate variables.

Copy this folder to `packs/<project>/`, then follow `BOOTSTRAP.md`. A pack holds everything project-specific; `core/`
reads it through `project.json`, chosen with `EP_PACK=<repo>/packs/<project>`.

## Folders

| Folder | Holds |
|---|---|
| `docs/` | the platform's guidelines and QC texts, verbatim |
| `platform/` | the platform's eval and reviewer texts and its tool catalog, each with its release or version |
| `rules/` | the house rules, if they are not in `AGENTS.md` |
| `sim/` | `svc_*.py` tool implementations, `observed_schema.json`, golden corpora |
| `tools/` | project-specific tools (universe loader, corpus builder) |
| `universe/` | `data/` is git-ignored: the export, seeds, trajectories, calibration pages |
| `task/` | git-ignored: the task being worked on |

## `project.json` keys and what reads them

Keys marked *req* must be set before the simulator runs. The rest have defaults, which are HarmonyGames'.

| Key | Req | Read by | Meaning |
|---|---|---|---|
| `artifacts.seed`, `.prompt`, `.rubric` | req | `engine/gates.py` (`{seed8}`), `sim/measure_task.py` | task artifact file names |
| `universe.base_db` | req | `measure_task.py`, `rollout.py` | the one permanent local database of the base universe |
| `universe.clock` | req | `registry.py`, `rollout.py` | ISO UTC time a run starts at; the tools' "now" |
| `universe.pg.host`, `.port`, `.user`, `.bin` | | `pack.py`, `db.py`, `pack_check.py --db` | local PostgreSQL 16. Core has no default cluster: without host and port (here or PGHOST/PGPORT) it refuses |
| `sim.mcp_server_name` | req | `pack.py`, `server.py`, `rollout.py` | server name; tools appear as `mcp__<name>__<tool>` |
| `sim.platform_tool_prefix_regex` | | `pack.py` | extra prefix form in the platform's trajectories (StarPM: `mcp_mcp<hex>_`) |
| `sim.services_dir` | req | `registry.py` | folder of `svc_*.py` |
| `sim.tool_names_file` | req | `server.py` | every tool name the platform's agent sees |
| `sim.param_schema_files` | | `server.py` | parameter schemas: `{name: {param: {required, type}}}` or JSON-schema form |
| `sim.descriptions_file` | | `server.py` | tool descriptions, when the catalog has them |
| `sim.write_tools_file` | | `pack.py`, `rollout.py` | the explicit write-tool list; without it writes are guessed from verbs |
| `sim.plain_output_tools` | | `registry.py` | tools whose output is bare JSON, not `{"result": ...}` |
| `sim.error_style` | | `registry.py` | `error_executing` gives `Error executing tool <name>: <json>`; default is bare JSON |
| `sim.golden_corpora` | | `selftest.sh`, by hand | `golden.py` inputs |
| `sim.id_keys` | | `golden.py` | the pack's record-id key names (from its primary keys), added to the generic ones |
| `rollout.model`, `.effort`, `.permission_mode`, `.builtin_tools` | req | `rollout.py`, `measure_task.py` | the local harness setting; Bash is always removed |
| `rollout.model_date` | | `rollout.py` | the date the platform's agent sees as today, stated in the system prompt (the CLI otherwise shows the machine's date) |
| `difficulty.metric` | | `measure_task.py` | `mean_weighted_score` (default) or `pass_at_1_all_rows` |
| `difficulty.caps` | req | `measure_task.py` | `{mode: cap}`; the band check is value ≤ cap − `band_margin`. Not required when `difficulty.engine` is `"pack"` |
| `difficulty.engine`, `.tool` | | `pack_check.py` | `"pack"` when difficulty is not a score under a cap; `.tool` is the pack's own check (a path inside the pack, which must exist) |
| `difficulty.band_margin`, `.max_wall_share`, `.tier_min_local_calls`, `.min_valid_runs` | | `measure_task.py` | gate 3.9m thresholds |
| `difficulty.blocking_checks` | | `measure_task.py` | which of valid, band, spread, walls, tier block gate 3.9m (default all five); the rest are ADVISORY |
| `gates` | | `engine/gates.py` | the gate file, default `gates.json` |
| `vars` | | `engine/gates.py` | extra `{name}` variables for gate strings |

Other keys (`platform`, `rules`, `description`, notes such as `rollout.platform_harness`) are for people and agents,
not code.
