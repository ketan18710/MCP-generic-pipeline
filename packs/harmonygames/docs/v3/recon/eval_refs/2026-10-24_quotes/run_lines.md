Evals/.md and Evals/references/.json only. The JSON hits (package_validation.json:152, 891, 1979, 2079, 4361, 4363; prompt_rubric_release.json:68, 98, 100) are file-path lists, not run instructions.

0_Injection_Quality_Eval.md:106: - [ ] Run `python3 Evals/tools/hg_injection_lint.py`; resolve every flag.
0_Injection_Quality_Eval.md:227: … `hg_injection_lint.py` reads the saved date.
EXECUTION.md:120: Run `python3 Evals/tools/hg_injection_lint.py` once per saved SQL version before
README.md:27: search. Injection: run `tools/hg_injection_lint.py` (future-dated records, ID
WORKFLOW.md:50:    `python3 Evals/tools/hg_preflight.py "<task>" --stage <stage> --format json`.
1A_Hardness_Eval.md:63: python3 Evals/tools/hg_preflight.py "<task>" --stage hardness --trajectory "<run.json>" --format json
1B_Haiku_Prediction_Eval.md:62: python3 Evals/tools/hg_preflight.py "<task>" --stage hardness --trajectory "<run.json>" --format json
3_Rubrics_Eval.md:50: … Code checks (`hg_rubric_lint.py`) first. …
3_Rubrics_Eval.md:95: - [ ] Code checks: `hg_rubric_lint.py` on the rubric (record every vague_exemplar/tool_name/schema/prohibition hit; resolve every disguised_negative/format_lock/anon_token/evidence_no_record hit)
Two related lines sit outside that scope, under Evals/references/rules/: rubric_flow_v2.md:28 ("Run python3 Evals/tools/hg_rubric_lint.py on the saved rubric.") and rubric_flow_v2.md:134 ("run hg_rubric_lint.py on the candidate").

Every quote above is copied from the files as they are now. Where a line referred to a specific task, I replaced that reference with […]. For your SQL, the rules that apply to Slack are:

leave text_fts out of the column list;
metadata_json must be '{}';
reactions_json, files_json and attachments_json must be valid JSON lists ('[]' when empty);
user_id must be an existing Slack account;
ts, created_at, edited_ts, latest_reply and thread_ts_legacy must be at or before 2025-10-01 07:00 UTC.
Eval 0 itself says nothing specific about reply_count, reply_users_count or thread_ts. The only thread rule is "replies follow parents".
