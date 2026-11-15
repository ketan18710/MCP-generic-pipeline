# Pack: starpm

The StarPM (Star Property Management) project from `~/Desktop/Personal/MCP_Eval_V3`, branch `v4-StarPM`. It was read
with `git show` only, never modified. This is the second pack: it shows that the core runs on another universe,
another rubric format and another difficulty rule (pass@1 with every row passing, at most 40% per model).

- `RECON.md` and `recon/` hold the project model, universe, tool catalog and calibration data.
- `tools/load_universe.py` builds the base and seeded databases from the platform export (`--task <id>` replays the
  changelog, then the inject).
- `sim/` holds the golden corpora, the write-tool list, the tool names and descriptions, and the service
  implementations (`svc_*.py`).
- `SIMULATOR_STATUS.md` records what is calibrated and what is not.

The universe data and calibration files live in `universe/data/`, which is git-ignored. They are rebuilt by the loader.
