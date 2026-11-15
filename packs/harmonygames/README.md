# Pack: harmonygames

The complete HarmonyGames pipeline, copied from the `MCP-harmony games` repo (branch v3-clean, commit d8c43dce) on
2026-11-15.
- `AGENTS.md` holds the house rules. `docs/` holds the platform texts, the QC spec, the bank and the decisions.
- `tools/` holds the pack-level tools. The native stage gate is `tools/stage_gate.py`, with its gates in
  `docs/v3/STAGE_GATES.json`.
- The simulator's services, schema and corpora are in `sim/`. Its harness is in `../../core/sim/`, used with
  `EP_PACK=<this folder>`. Where `AGENTS.md` and the docs say `tools/hgmcp/<tool>.py`, use `core/sim/<tool>.py`
  (`AGENTS.md` §13).

Run the pack's own checks from this folder:
```
python3 -m unittest tools.tests.test_gate_mustfail tools.tests.test_verifier tests.test_hgq
python3 tools/stage_gate.py --self-test
python3 tools/rubric_lint.py --self-test
```
The seed replay tool needs its node modules (`cd tools/seed_replay && npm install`); they are git-ignored. The
universe dump is not in git: load it with `tools/localdb.py load` from the platform export.
