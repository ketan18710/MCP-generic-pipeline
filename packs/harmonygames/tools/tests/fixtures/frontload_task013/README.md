# Task 013 front-load fixtures

Verbatim copies, made on 2026-10-31, of task 013's Explorer results and the front-load prototype, taken read-only from
the task workspace while the task was still running there:
- `queries/proto_frontload/`: the ten prototype pastes (`pf_1a`–`pf_4d`), their saved results, the README with K-PF.1 to
  K-PF.10 and both Outcome sections, and the hand-off tables.
- `queries/recon_t13_r2`, `r4`, `r5`, `r6` (with `r6b`), `r7`, `r8`: the rounds whose saved answers the validators
  reproduce.
- `prototype_scripts/`: `validate.py`, `depth_validate.py`, `coverage_audit.py`, `local_run.mjs` and their reports, as
  they ran against the original paths.

The prototype results were taken on 2026-10-30 between 19:03 and 19:17 IST on the unseeded base: every sender's
365-day message count equals round 4's (K-PF.3 not fired), and the `#zombie-art` dump reproduces rounds 4–8 exactly.
`SHA256SUMS` lists every file; check it with `shasum -a 256 -c SHA256SUMS` from this folder. The tools built from these
scripts (`tools/pool_check.py` and others in the pipeline update) use this folder as their self-test input.
