WITH vc AS (
  SELECT c.id FROM slack.slack_channels c
  WHERE c.members_json LIKE '%"{{PERSONA_SLACK_ID}}"%'
),
m AS (
  SELECT row_number() OVER (ORDER BY s.created_at, s.ts, s.channel_id) AS i,
    floor(extract(epoch FROM s.created_at))::bigint AS ep,
    substr(s.user_id, 10, 4) AS u, s.channel_id AS ch, s.ts,
    s.thread_ts_legacy AS tl
  FROM slack.slack_messages s
  WHERE s.channel_id IN (SELECT id FROM vc)
    AND s.created_at >= timestamptz '{{WINDOW_START}}'
    AND s.created_at < timestamptz '{{UNIVERSE_TS}}'
),
cx AS (
  SELECT ch, row_number() OVER (ORDER BY ch) AS ci
  FROM (SELECT DISTINCT ch FROM m) d
),
e AS (
  SELECT m.i, m.u, cx.ci,
    m.ep - lag(m.ep, 1, {{WINDOW_EPOCH}}::bigint) OVER (ORDER BY m.i) AS g,
    CASE WHEN m.tl IS NULL OR m.tl = m.ts THEN ''
      ELSE coalesce((m.i - p.i)::text, 'x' || m.tl) END AS pr
  FROM m JOIN cx ON cx.ch = m.ch
  LEFT JOIN m p ON p.ch = m.ch AND p.ts = m.tl
)
SELECT 'a_control' AS sec, 'window_msgs' AS k, count(*)::text AS v FROM m
UNION ALL
SELECT 'a_count', 'b_time|b_chan', ((SELECT count(*) FROM m) + 999) / 1000
  || '|' || (SELECT count(*) FROM cx)
UNION ALL
SELECT 'b_chan', lpad(ci::text, 4, '0'), ch FROM cx
UNION ALL
SELECT 'b_time', lpad(((i - 1) / 1000)::text, 3, '0'), count(*) || ' | '
  || string_agg(g || '/' || coalesce(u, '') || '/' || ci || '/' || pr, ','
  ORDER BY i)
FROM e GROUP BY (i - 1) / 1000
ORDER BY 1, 2;
