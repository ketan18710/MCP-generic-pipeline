# Entity ledger: review {{REVIEW_ID}}

PLAYBOOK 13.2, applied to someone else's task. Every name, ID, email, figure and date in the
prompt, the Oracle Events and the criteria is here, with the saved row that proves it or the row
that contradicts it. `tools/prompt_check.py --facts` reads this file.

A row whose "Matches?" is no is a finding: note it in `8_checks.md` under the QC row it hits (6
for the prompt, 19 for an Oracle Event, 20 for a criterion).

A literal that appears in a criterion but whose only source is an Oracle Event, with no universe
row behind it, is a defect even if it looks right (QC_LESSONS FM-02): write "OE only" in the proof
column.

| Entity as written (artifact, line) | Exact string in the universe | Proof (query / Explorer row) | Readable by the persona? | Matches? | Checked on |
|---|---|---|---|---|---|
| | | | | | |
