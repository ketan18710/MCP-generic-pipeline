WITH ps(ch, ts, pts) AS (
  VALUES {{PLANNED_SLACK_ROWS}}
),
pi(tb, id) AS (
  VALUES {{PLANNED_IDS}}
),
smp AS (
  SELECT m.id, m.ts, m.channel_id FROM slack.slack_messages m
  WHERE m.channel_id IN (SELECT ch FROM ps) LIMIT 3000
)
SELECT 'a_control' AS sec, 'slack_id_rule_in_planned_channels' AS k,
  count(*) FILTER (WHERE id = left(encode(sha256(convert_to(channel_id
    || '|' || ts, 'UTF8')), 'hex'), 32)) || ' of ' || count(*)
  || ' expect_all_or_rule_changed' AS v
FROM smp
UNION ALL
SELECT 'b_ts_last_digit', right(ts, 1), count(*) || ' base msgs'
FROM smp GROUP BY 2
UNION ALL
SELECT 'c_planned_slack', ps.ch || ' ' || ps.ts,
  'taken=' || (SELECT count(*) FROM slack.slack_messages m
    WHERE m.channel_id = ps.ch AND m.ts = ps.ts)
  || ' id=' || left(encode(sha256(convert_to(ps.ch || '|' || ps.ts,
    'UTF8')), 'hex'), 32)
  || ' id_taken=' || (SELECT count(*) FROM slack.slack_messages m
    WHERE m.id = left(encode(sha256(convert_to(ps.ch || '|' || ps.ts,
      'UTF8')), 'hex'), 32))
  || ' within_120s=' || (SELECT count(*) FROM slack.slack_messages m
    WHERE m.channel_id = ps.ch
      AND abs(m.ts::numeric - ps.ts::numeric) < 120)
  || ' parent=' || CASE WHEN ps.pts = '' THEN 'none' ELSE (SELECT
    coalesce(max(m.id), 'MISSING') FROM slack.slack_messages m
    WHERE m.channel_id = ps.ch AND m.ts = ps.pts) END
  || ' channel=' || coalesce((SELECT c.name || ' n=' || c.num_members
    FROM slack.slack_channels c WHERE c.id = ps.ch), 'MISSING')
FROM ps
UNION ALL
SELECT 'd_linear_team', t.key, 'counter=' || coalesce(t.issue_counter, -1)
  || ' max_number=' || coalesce((SELECT max(i.number)
    FROM linear.linear_issues i WHERE i.team_id = t.id), -1)
  || ' latest_created=' || coalesce((SELECT max(left(i.created_at, 16))
    FROM linear.linear_issues i WHERE i.team_id = t.id), '-')
FROM linear.linear_teams t WHERE t.key IN ({{LINEAR_TEAM_KEYS_QUOTED}})
UNION ALL
SELECT 'e_github_repo', r.name, 'max_pr=' || coalesce((SELECT max(x.number)
    FROM github.github_pull_requests x WHERE x.repo_id = r.id), 0)
  || ' max_issue=' || coalesce((SELECT max(x.number)
    FROM github.github_issues x WHERE x.repo_id = r.id), 0)
  || ' latest_pr_created=' || coalesce((SELECT to_char(max(x.created_at),
    'YYYY-MM-DD HH24:MI') FROM github.github_pull_requests x
    WHERE x.repo_id = r.id), '-')
FROM github.github_repositories r WHERE r.name IN ({{GITHUB_REPOS_QUOTED}})
UNION ALL
SELECT 'f_planned_id', pi.tb || ' ' || pi.id, 'taken=' || CASE pi.tb
  WHEN 'linear' THEN (SELECT count(*) FROM linear.linear_issues x
    WHERE x.id = pi.id OR x.identifier = pi.id)
  WHEN 'drive' THEN (SELECT count(*) FROM gdrive.drive_files x
    WHERE x.id = pi.id)
  WHEN 'gcal' THEN (SELECT count(*) FROM gcal.gcal_events x
    WHERE x.event_id = pi.id OR x.ical_uid = pi.id)
  WHEN 'gmail' THEN (SELECT count(*) FROM gmail.gmail_messages x
    WHERE x.id = pi.id OR x.thread_id = pi.id)
  WHEN 'trello' THEN (SELECT count(*) FROM trello.trello_cards x
    WHERE x.id = pi.id OR x."shortLink" = pi.id)
  WHEN 'gh_comment' THEN (SELECT count(*) FROM github.github_pr_comments x
    WHERE x.id = pi.id)
  WHEN 'confluence' THEN (SELECT count(*)
    FROM confluence.confluence_pages x WHERE x.id = pi.id)
  ELSE -1 END
FROM pi
UNION ALL
SELECT 'g_shape', 'drive_file', (SELECT string_agg(x.id, ' ')
  FROM (SELECT id FROM gdrive.drive_files LIMIT 3) x)
UNION ALL
SELECT 'g_shape', 'gcal_event', (SELECT string_agg(x.event_id || ' '
  || coalesce(x.ical_uid, '-'), '; ')
  FROM (SELECT event_id, ical_uid FROM gcal.gcal_events LIMIT 3) x)
UNION ALL
SELECT 'g_shape', 'gmail_msg', (SELECT string_agg(x.id || ' ' || x.thread_id,
  '; ') FROM (SELECT id, thread_id FROM gmail.gmail_messages LIMIT 3) x)
ORDER BY 1, 2;
