# Brief: implement StarPM simulator tools by golden test

Repo: ~/Desktop/Personal/eval-pipeline. Write ONLY packs/starpm/sim/svc_<service>.py (plus svc_<service>_*.py
helpers) for the services you are given. Do not edit core/, other packs, or other agents' service files. No `claude`
CLI, no commits. Never touch ~/Desktop/Personal/MCP_Eval_V3: it is read-only and holds uncommitted work.

Read first:
- core/docs/SIMULATOR_BUILD.md §3 (the method).
- core/sim/registry.py (`@tool("name")`, `ToolError`, `ctx()`), core/sim/db.py (`rows`, `execute`, `lit`) and
  core/sim/pack.py.
- packs/starpm/project.json, packs/starpm/RECON.md, packs/starpm/recon/starpm_output_shapes.md,
  packs/starpm/sim/README.md (top tools by recorded calls).
- packs/starpm/sim/observed_schema.json and tool_catalog_flat.json (parameters).
- The worked example: packs/harmonygames/sim/svc_*.py (same framework, another universe).

Data:
- PostgreSQL 16 (socket ~/.hg_localdb/sock, port 54316, user postgres). The base is starpm_2026_07_01: one schema per
  service, with the platform's table and column names.
- Seeded copies are starpm_2026_07_01_s<sha8>; each golden entry names its db and persona.
- Never write to any starpm_* database. To test writes, `createdb -T <seeded db> starpm_test_<you>` and drop it after.

Golden test:
`EP_PACK=$PWD/packs/starpm python3 core/sim/golden.py packs/starpm/sim/golden_<task>.json [more corpora] --tool <name> --show 3`

- The Opus corpora are golden_<task>.json; the Gemini ones are golden_<task>_gemini.json, and they replay as well.
- Outputs are {"result": "<json string>"}, which the registry renders automatically from your payload dict. Errors are
  raised with ToolError(payload).
- Learn semantics from many recorded outputs: query syntax, scope (the persona is the logged-in user), ordering,
  default limits and cursors, key sets per format, dates (the universe date is 2026-07-01, America/Chicago), and
  error shapes.
- Writes INSERT or UPDATE the run's database copy, so later reads see them, and return the recorded output shape.

Target: the highest-volume tools of your services reach at least 80% EXACT or IDS across all corpora. Report anything
that blocks this.

Time box: 70 minutes (check `date`).

Final reply: per tool, the golden results (counts by class) across the Opus and Gemini corpora; the inferred semantics
in brief; the writes implemented; gaps.
