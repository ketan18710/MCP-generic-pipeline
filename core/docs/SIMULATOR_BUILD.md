# Building a local simulator for a new universe

The harness in `core/sim/` is universe-independent: an MCP stdio server, a rollout runner, a grader, scorers and gates.
A pack supplies the universe-specific parts:
- the tool implementations (`<pack>/sim/svc_*.py`);
- the tool names and parameter schemas;
- a database (or other store) holding the universe;
- the configuration in `<pack>/project.json`.

There are three worked examples, each with its strict golden rate:
- `packs/harmonygames/sim/`: 358 tool names, 232 implemented, 81.3% STRICT exact on task 016. It was built in one day.
- `packs/starpm/sim/`: 268 names, 244 implemented, 99.1%.
- `packs/moveops/sim/`: 141 names, 96 implemented, 99.0%. A fresh agent built it from these docs in about 30 minutes.

## 0. What you need, and what to do without it

| Input | Needed for | If it is missing |
|---|---|---|
| The tool list the agent sees (names; parameters if available) | the server's `tools/list` | Take the names from the init line of any saved trajectory (`tools`), and the parameters from the calls those runs made (`make_corpus.py` collects them) |
| The universe data (an SQL dump, JSON per service, an API export) | the tools' answers | Build a synthetic universe from the project docs. Then no golden test is possible: say so, and lean on the platform's pre-check |
| Saved agent trajectories with tool results | golden tests, harness calibration, open-rate audits | Without them, fidelity is unknown. Collect the first platform runs before trusting any local number |
| The platform's verifier outputs on those runs | grader calibration | Grade by hand on 2 runs and compare |

## 1. Load the universe

Put the base universe into a local database (PostgreSQL 16 on every pack so far). There are two worked loaders:
- `packs/harmonygames/tools/localdb.py` loads a SQL dump.
- `packs/moveops/tools/load_universe.py` loads an MCP_Eval_V3-family export (combined JSON dump, schema file,
  changelog, inject). It is the most generic donor, adapted from StarPM's with every data surprise handled.

A loader must deliver four things:
1. The platform's own schema, table and column names, because tools query them.
2. Parity with the export: per-table counts and content (`to_jsonb(row)` against the dump row) equal, with any
   difference listed.
3. Seeded task copies named `<base>_s<sha8>`, built from the task's own seed rule. Check the rule per task: an inject,
   a changelog replay, or a changelog that opens with clean-up DELETEs of an earlier task's rows.
4. One permanent base and nothing else left behind.

Expect export quirks and relax only what the data forces, listing each relaxation:
- per-table files that already hold one task's seed;
- tables listed with no columns;
- decimals in integer columns;
- NOT NULL that the platform did not enforce.
Record `base_db`, `pg` and the universe `date` and `clock` in `project.json`. A seeded task database is the base plus
the task's seed applied. `measure_task.py` builds one per measurement and drops it afterwards. Keep one permanent base
database, and drop every copy when you are done.

## 2. Collect the golden corpus

Run `core/sim/make_corpus.py --db <seeded db> --persona <email> --out <pack>/sim/golden_<task>.json <trajectories>`.
For many tasks read from a git branch, a pack-level builder is simpler: `packs/starpm/tools/make_golden.py` or
`packs/moveops/tools/make_golden.py`. Point it at the layout that `core/checks/inventory.py` printed, and leave out the
platform's own helper servers (StarPM's `peeragentsmcp`).
It writes every recorded tool call with its output, flagged `before_write`. Only calls made before the run's first
write are replayed, because later reads can see the run's own writes.

## 3. Implement the tools by golden test

- Write `svc_<service>.py` in the pack, one module per service. Register tools with `@tool("<name>")` from
  `registry.py`, and query through `db.py`.
- Start with the most-called tools, counted from the trajectories.
- Learn each tool's semantics from many recorded outputs, not from one:
  - query syntax and stemming;
  - scope (whose records are visible);
  - ordering, default page sizes and cursors;
  - snippet lengths and the exact key set per format;
  - time zones in date filters;
  - error shapes.
- Writes really change the run's database copy, so later reads see them, and their outputs copy the recorded write
  outputs.
- Iterate with `core/sim/golden.py <corpus> --tool <name> --show 3` until the STRICT line (EXACT plus ERRMATCH over
  every replayable call, unimplemented ones included) is at least 80% on the core tools. Read IDS and SET cases by
  eye. Put the pack's record-id keys in `sim.id_keys` (from its primary keys). Before 2026-11-15, golden.py counted
  any two id-less payloads as IDS and left unimplemented calls out of the total: a raw donor copy looked like 71% when
  3% was exact.
- Content the dump does not hold (for example repository files) comes from a cache of recorded outputs, never
  invented. Report coverage on a hold-out: build the cache without that task's runs.

Parallelise by service: one agent per service family, each given this file, the framework files and the corpora.

## 4. Wire the pack and smoke-test it

Fill `project.json` (`sim.*`, `rollout.*`, `universe.*`). Then run:

`EP_PACK=<pack> python3 core/sim/rollout.py --seed-db <db> --persona <email> --prompt <file> --out /tmp/smoke --model <cheap model>`

Check three things in `trajectory.json`'s first event: the server is `connected`, every tool name is listed, and the
mode is the one you set.

## 5. Calibrate before trusting

1. **Grader:** run `core/sim/grade.py --from-trajectory` on the platform's saved runs. Compare with
   `platform_cells.py` output from the verifier page, and require at least 95% cell agreement.
2. **Pre-registered back-test:** pick tasks with saved platform batches; the more personas, the better. Split them into
   a tune set and a test set, and write the pass criteria before running anything (`METHOD.md` §4).
3. **Harness settings** are known to matter, so try them on the tune set only:
   - permission mode (the platform's own mode is best: check `permissionMode` in its trajectories' init line);
   - effort;
   - CLI version (match `claude_code_version`);
   - a clean environment (no coordinator `CLAUDE_CODE_*` variables);
   - the agent's own "today": grep the platform's trajectories for "today" and set `rollout.model_date` to match.
     The local CLI otherwise shows the machine's date, and StarPM task fd7b scored 19.9 locally against 90.7 until
     this was set;
   - which built-in tools are allowed.
4. **Freeze the settings and run the test set blind.** Report every task's number, and the invalid-run rate (runs
   that wrote nothing).
5. Record the result in `<pack>/SIMULATOR_STATUS.md`: a calibrated decider, or a one-sided screen.

## 6. Safety

- Rollouts run on the author's machine. Use `--restricted` (no Bash, file tools confined to an empty working
  directory, no user settings), `--strict-mcp-config` and a clean environment.
- Never let a rollout see the repo, the answer keys or other runs. `rollout.py` runs the agent in a temporary folder
  outside every git repository, because inside one the CLI adds that repository's status, commit subjects and git
  user name to the agent's context. The CLI still shows the account's email and the machine's user name; the
  platform's agent sees neither. Record this as an open fidelity gap.
- If a needed mode (for example `bypassPermissions`) is refused by the coordinator's own safety layer, do not work
  around it. Ask the user.
