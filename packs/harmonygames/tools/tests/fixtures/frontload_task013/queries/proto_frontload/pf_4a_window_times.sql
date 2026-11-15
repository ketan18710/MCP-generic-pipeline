WITH vc AS (
  SELECT c.id FROM slack.slack_channels c
  WHERE c.members_json LIKE '%"EMPLOYEE_0009_SLACK_ID"%'
),
m AS (
  SELECT row_number() OVER (ORDER BY s.created_at, s.ts, s.channel_id) AS i,
    floor(extract(epoch FROM s.created_at))::bigint AS ep,
    substr(s.user_id, 10, 4) AS u
  FROM slack.slack_messages s
  WHERE s.channel_id IN (SELECT id FROM vc)
    AND s.created_at >= timestamptz '2025-06-01 00:00+00'
    AND s.created_at < timestamptz '2025-10-01 07:00+00'
),
e AS (
  SELECT i, u, ep - lag(ep, 1, 1748736000::bigint) OVER (ORDER BY i) AS g
  FROM m
)
SELECT 'a_control' AS sec, 'window_msgs' AS k, count(*)::text AS v FROM m
UNION ALL
SELECT 'a_count', 'b_time|a_control',
  ((SELECT count(*) FROM m) + 999) / 1000 || '|1'
UNION ALL
SELECT 'b_time', lpad(((i - 1) / 1000)::text, 3, '0'), count(*) || ' | '
  || string_agg(g || coalesce('/' || u, ''), ',' ORDER BY i)
FROM e GROUP BY (i - 1) / 1000
ORDER BY 1, 2;
