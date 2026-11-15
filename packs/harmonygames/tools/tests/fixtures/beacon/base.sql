CREATE SCHEMA slack;
CREATE TABLE slack.slack_messages (id varchar PRIMARY KEY, ts varchar NOT NULL, channel_id varchar NOT NULL,
  user_id varchar, text text NOT NULL, thread_parent_id varchar, reply_count integer NOT NULL,
  reply_users_count integer NOT NULL, latest_reply varchar);
INSERT INTO slack.slack_messages VALUES
  ('p1', '1750000001.000001', 'CPOOR', 'U1', 'bare root in a quiet channel', NULL, 0, 0, NULL),
  ('p2', '1750000002.000001', 'CPOOR', 'U1', 'another bare root', NULL, 0, 0, NULL),
  ('r1', '1750000003.000001', 'CRICH', 'U2', 'root with a thread', NULL, 2, 1, '1750000005.000001'),
  ('r1a', '1750000004.000001', 'CRICH', 'U3', 'first reply', 'r1', 0, 0, NULL),
  ('r1b', '1750000005.000001', 'CRICH', 'U3', 'second reply', 'r1', 0, 0, NULL);
CREATE SCHEMA github;
CREATE TABLE github.github_issues (id varchar PRIMARY KEY, repo_id varchar NOT NULL, number integer NOT NULL);
CREATE TABLE github.github_pull_requests (id varchar PRIMARY KEY, repo_id varchar NOT NULL, number integer NOT NULL);
CREATE TABLE github.github_pr_comments (id varchar PRIMARY KEY, pr_id varchar NOT NULL, body text);
CREATE TABLE github.github_review_comments (id varchar PRIMARY KEY, pr_id varchar NOT NULL, body text);
INSERT INTO github.github_issues VALUES ('acme/backend#82', 'acme/backend', 82), ('acme/backend#38', 'acme/backend', 38),
  ('acme/backend#40', 'acme/backend', 40), ('acme/backend#41', 'acme/backend', 41);
