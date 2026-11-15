# Eval reference files we already hold (the recon brief's `{{KNOWN_HASHES}}`)

The repo already holds a copy of the portal's `Evals/` folder as received on 2026-10-11:
`docs/evals_v2/received_2026-10-11/pkg/` (621 files; its own `MANIFEST.md` lists every file with bytes and sha256;
release snapshot `manifest_sha256 7fe4811a20427b65fb906ee4133d57ec598dc6a6b11e4f53301eaaae79c80358`). The recon
brief compares the portal's current files with the lines below and quotes only a file that differs. A changed file is
saved beside this one as `<name>.<sha8>.md` from the split bundle, and its line here is updated with the date.

These are the evals' rule files, not universe data: what a persona can see is still checked on every task (U3).

Paste this block as `{{KNOWN_HASHES}}` (path relative to `Evals/`, then sha256):

```
MANIFEST.md manifest_sha256 7fe4811a20427b65fb906ee4133d57ec598dc6a6b11e4f53301eaaae79c80358
0_Injection_Quality_Eval.md 256f1a5a41d3ad4294b28c2d1b466c69060ae1a641919221c951a2606f4114ef
1_Prompt_Eval.md f9e31b0768abfde6bf338c1305876c46b40a486c9afdad1fcad828f1c1b162ba
1A_Hardness_Eval.md f1d7781e54febd0f8a89dcee5db009baaddfb210a2e8387053f6039dc1cf141c
2_Oracle_Events_Eval.md 37773b8a6c56bfca6a45e767bff49f483486c304d0c917d1d78eea0dce8f1dd3
3_Rubrics_Eval.md 9acd0fa987c84bf5d7aa96b99113acf6f3faf44688e9593466c86da355f4eae4
ENVIRONMENT.md 1f66fc75f8b9780cfa12247de3d1566785c8fced00aa274299bd38d77dcbd65b
SEARCH.md be14d907b8832d4881b31630331401678593578f22d9d9f15816621480380d0c
UNIVERSE_MAP.md 8e68ce46ebf178298324dee2e5f992a43d531437bb0664ce804ed7e6293772f5
references/persona/acl.md 19f0609f4974c001cf3e9d652d581486ca647e666b5be4037711292a02953dfb
references/persona/roster.json 3f2174513f639e378d3c252b2b3f05e327cde80b03202c8524cb1d35b3c84575
references/tools/catalog.json 7057742297e845757cd8eead30ff253074a998fbeb5e6e7573230284b17e7e0f
references/schema/injection.json 885982066ac60c4ecdf41d29d3fcb92c50314d2ad81b0a0e35a1725932646f35
references/rules/common_errors.md e86eab4ba70131b74953232807dff658fc357ffbf6ebb4c95b371ba1b09cf652
references/rules/coherent_record.md 26e9f4fb36d2659c8863e8fd3297a2361f2b76128858301ba09c8de659cf52bb
references/rules/long_horizon.md 944e8b8ca9eba0a5893d63a04602d075e86acbab1b86b9e5435112a6158022ed
Docs/QC_Rating_Form_V12.csv 5be5a1b419ffed37b8766883c31024c19e1c0a0d93cde60c1d031a7762f6e929
```

| Date | Files changed since 2026-10-11 | Saved as |
|---|---|---|
| 2026-10-22 (task 009 brief) | 10 CHANGED: `0_Injection_Quality_Eval.md` c9265a38…, `1_Prompt_Eval.md` a53a4412…, `1A_Hardness_Eval.md` a3d48e04…, `2_Oracle_Events_Eval.md` 28d979ad…, `3_Rubrics_Eval.md` 4a3bcb2f…, `ENVIRONMENT.md` 4ffb2b5f…, `SEARCH.md` cab83c61…, `UNIVERSE_MAP.md` d2e1e761…, `references/persona/acl.md` e9bca2b3…, `references/rules/common_errors.md` cdf2ed6e…; 6 SAME; `MANIFEST.md` gone. Full hashes: `Archive/task009_douglas_eng-ops_linear-cleanup/sandbox/2026-10-22/_bundles/BUNDLE_REPORTS.md` lines 12–27. Task 010's brief compares against these | not saved whole (the portal refused to paste them); targeted quotes in task 009's `q1_reply.md`, `q2/` |
| 2026-10-23 (task 010 brief, run 2026-10-24 IST) | 3 CHANGED since 10-22: `0_Injection_Quality_Eval.md` b1ea752a…, `3_Rubrics_Eval.md` 7828d293…, `references/schema/injection.json` 31dcb2b4…; 13 SAME. New or modified: `tools/hg_injection_lint.py`, `tools/hg_preflight.py`, `tools/hg_rubric_lint.py`, `references/package_validation.json`, `references/prompt_rubric_release.json`, `references/schema/manifest.json`. Full hashes: `task/sandbox/2026-10-24/files.md` (archived with task 010) | the `slack_messages` block of `injection.json` (`task/sandbox/2026-10-24/refs.md`); topic quotes of all three changed files and the new lint tools in `2026-10-24_quotes/` (README there binds each to its hash) |
