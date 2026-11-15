BEGIN;
INSERT INTO slack.slack_messages VALUES
  ('d_bare', '1750000100.000001', 'CPOOR', 'U4', 'the seeded decider under a bare root', 'p1', 0, 0, NULL),
  ('d_thread', '1750000101.000001', 'CRICH', 'U4', 'the seeded decider in a thread', 'r1', 0, 0, NULL),
  ('d_top', '1750000102.000001', 'CPOOR', 'U4', 'a top-level decider', NULL, 0, 0, NULL);
UPDATE slack.slack_messages SET reply_count = 1, reply_users_count = 1, latest_reply = '1750000100.000001'
  WHERE id = 'p1';
UPDATE slack.slack_messages SET reply_count = 3, reply_users_count = 2, latest_reply = '1750000101.000001'
  WHERE id = 'r1';
INSERT INTO github.github_pr_comments VALUES ('acme/backend#82#c_1', 'acme/backend#82', 'deleted both by hand');
COMMIT;
