WITH vc AS (
  SELECT c.id FROM slack.slack_channels c
  WHERE c.members_json LIKE '%"EMPLOYEE_0009_SLACK_ID"%'
)
SELECT 'a_control' AS sec, 'acid_member_msgs' AS k, count(*)::text AS v
FROM slack.slack_messages s
WHERE s.channel_id IN (SELECT id FROM vc)
  AND s.created_at < timestamptz '2025-10-01 07:00+00'
  AND s.text ~* 'acid'
UNION ALL
(SELECT 'b_acid', s.channel_id || ' ' || s.ts,
  to_char(s.created_at, 'YYYY-MM-DD HH24:MI') || ' ' || substr(s.user_id, 10,
  4) || ' | ' || left(regexp_replace(coalesce(s.text, ''), '\s+', ' ', 'g'),
  260)
FROM slack.slack_messages s
WHERE s.channel_id IN (SELECT id FROM vc)
  AND s.created_at < timestamptz '2025-10-01 07:00+00'
  AND s.text ~* 'acid'
ORDER BY 2 LIMIT 40)
UNION ALL
(SELECT 'c_li', i.identifier, coalesce(i.state_id, '-') || ' | '
  || left(i.title || ' // ' || coalesce(i.description, ''), 200)
FROM linear.linear_issues i
WHERE (i.title || ' ' || coalesce(i.description, '')) ~* 'acid'
ORDER BY 2 LIMIT 20)
UNION ALL
(SELECT 'd_gh', q.number::text, left(coalesce(q.title, '') || ' // '
  || coalesce(q.body, ''), 200)
FROM github.github_pull_requests q
WHERE (coalesce(q.title, '') || ' ' || coalesce(q.body, '')) ~* 'acid'
ORDER BY 2 LIMIT 20)
ORDER BY 1, 2;
