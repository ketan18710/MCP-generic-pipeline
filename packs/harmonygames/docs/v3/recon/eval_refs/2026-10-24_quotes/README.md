# Eval quotes, 2026-10-24 (task 010, recon numbered question 1)

Verbatim quotes with file:line from the portal's `Evals/`, pasted in the recon chat. Saved unchanged as `_reply_raw.md`
(sha256 f8eef5aa…) and split into the five files below. The portal refuses whole eval files, but it gives topic quotes.
The question it answered is in `task/paste/recon_q1_evals.txt` (archived with task 010).

These quotes hold while the source files keep these hashes (the recon brief's item 0, 2026-10-23 portal time):

| Quote file | Source | sha256 |
|---|---|---|
| `injection_rules.md` | `0_Injection_Quality_Eval.md` (lines 103–244, by topic) | b1ea752a8c4e2ccf705ca7542b78bf444c2eca056127fd82f10785126a723d3a |
| `rubric_rules.md` | `3_Rubrics_Eval.md` (category, case, lint) | 7828d29379d35f03c14178f7d6eedbe7a6c70ffa0d619fbb728e12bee4f5d92c |
| `schema_notes.md` | `references/schema/injection.json` (all 66 notes) | 31dcb2b43feca8e5c7cb67f37973f819c9b9774f12f8b15cb7da89ecd74c5151 |
| `lint_checks.md` | `tools/hg_injection_lint.py` (injection-lint-v1), `tools/hg_preflight.py`, `tools/hg_rubric_lint.py` | not hashed by the brief; mtimes 2026-10-22 |
| `run_lines.md` | where the evals tell a review to run them | as above |

Use: a later task's recon brief lists these hashes in item 0. On SAME, reuse these files; on CHANGED, ask again by
topic for that file only. A local X5 dry run uses our 2026-10-11 package plus task 009's 2026-10-22 quotes plus these,
and the newest quote wins.

Gaps the portal stated:
- `0_Injection_Quality_Eval.md` has no passage on `reply_count`, `reply_users_count`, `latest_reply` or `thread_ts`,
  and none on inserting Slack replies as such. The only thread rule is "replies follow parents" (line 242).
- `3_Rubrics_Eval.md` never mentions preflight.
