-- L1_003 (task 6abc06a64719e24dcc07371d): base rows and columns the mock in
-- tools/seed_replay/examples/l1_003_base.js lacks, as Archive/review_L1_003_owen-llc-attribution/final_qc/evidence/ours/local_replay/traps18_test.js
-- added them. Load after that file:
--   --base tools/seed_replay/examples/l1_003_base.js --base tools/seed_replay/examples/l1_003_base_extra.sql
ALTER TABLE slack.slack_messages ADD COLUMN text_fts tsvector
  GENERATED ALWAYS AS (to_tsvector('english', coalesce(text, ''))) STORED;
INSERT INTO slack.slack_channels VALUES ('D05S1S2AB5M', 'D05S1S2AB5M', false, true, false,
  '["EMPLOYEE_0021_SLACK_ID","EMPLOYEE_0025_SLACK_ID"]', 2, NULL);
