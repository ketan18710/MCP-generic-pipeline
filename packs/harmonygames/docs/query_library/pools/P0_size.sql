WITH vc AS (
  SELECT c.id FROM slack.slack_channels c
  WHERE c.members_json LIKE '%"{{PERSONA_SLACK_ID}}"%'
),
s AS (
  SELECT m.channel_id AS ch, substr(m.user_id, 10, 4) AS u,
    to_char(m.created_at AT TIME ZONE 'UTC', 'YYYY-MM') AS mo,
    char_length(coalesce(m.text, '')) AS n, m.channel_id IN (SELECT id FROM vc)
    AS mem
  FROM slack.slack_messages m
  WHERE m.created_at >= timestamptz '{{YEAR_BEFORE_TS}}'
    AND m.created_at < timestamptz '{{UNIVERSE_TS}}'
)
SELECT 'a_member' AS sec, ch || ' ' || mo AS k,
  count(*) || ' msgs ' || sum(n) || ' chars' AS v
FROM s WHERE mem GROUP BY ch, mo
UNION ALL
SELECT 'b_sender', u, count(*) || ' msgs ' || sum(n) || ' chars'
FROM s WHERE u IS NOT NULL GROUP BY u
UNION ALL
SELECT 'c_linear', coalesce(i.team_id, '-'), count(*) || ' issues '
  || sum(char_length(coalesce(i.description, ''))) || ' chars'
FROM linear.linear_issues i GROUP BY i.team_id
UNION ALL
SELECT 'd_lcomments', coalesce(i.team_id, '-'), count(*) || ' comments '
  || sum(char_length(lc.body)) || ' chars'
FROM linear.linear_comments lc JOIN linear.linear_issues i
  ON i.id = lc.issue_id GROUP BY i.team_id
UNION ALL
SELECT 'e_prs', p.repo_id || ' ' || to_char(p.created_at AT TIME ZONE 'UTC',
  'YYYY'), count(*) || ' prs ' || sum(char_length(coalesce(p.body, '')))
  || ' chars'
FROM github.github_pull_requests p GROUP BY p.repo_id,
  to_char(p.created_at AT TIME ZONE 'UTC', 'YYYY')
UNION ALL
SELECT 'f_commits', c.repo_id, count(*) || ' commits '
  || sum(char_length(coalesce(c.message, ''))) || ' chars'
FROM github.github_commits c GROUP BY c.repo_id
ORDER BY 1, 2;
