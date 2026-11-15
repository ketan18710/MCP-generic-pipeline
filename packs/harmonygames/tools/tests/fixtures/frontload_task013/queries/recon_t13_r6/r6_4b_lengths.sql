WITH j AS (
  SELECT char_length(coalesce(s.text, '')) AS n
  FROM slack.slack_messages s JOIN slack.slack_channels c
    ON c.id = s.channel_id
  WHERE s.user_id = 'EMPLOYEE_0005_SLACK_ID' AND NOT c.is_im
    AND NOT c.is_mpim
    AND (s.thread_ts_legacy IS NULL OR s.thread_ts_legacy = s.ts)
    AND s.created_at >= timestamptz '2024-10-01 07:00+00'
    AND s.created_at < timestamptz '2025-10-01 07:00+00'
)
SELECT 'f_jlen', 'julia channel roots', count(*) || ' p50='
  || percentile_disc(0.5) WITHIN GROUP (ORDER BY n) || ' p75='
  || percentile_disc(0.75) WITHIN GROUP (ORDER BY n) || ' p90='
  || percentile_disc(0.9) WITHIN GROUP (ORDER BY n)
FROM j
UNION ALL
SELECT 'f_len', l.u || ' ' || l.kd, count(*) || ' p50=' || percentile_disc(0.5)
  WITHIN GROUP (ORDER BY l.n) || ' p75=' || percentile_disc(0.75) WITHIN
  GROUP (ORDER BY l.n) || ' p90=' || percentile_disc(0.9) WITHIN GROUP
  (ORDER BY l.n)
FROM (SELECT substr(s.user_id, 10, 4) AS u, char_length(coalesce(s.text,
    '')) AS n, CASE WHEN s.thread_ts_legacy IS NOT NULL
    AND s.thread_ts_legacy <> s.ts THEN 'rep' ELSE 'root' END AS kd
  FROM slack.slack_messages s WHERE s.channel_id = 'C08R8CHB0QL'
    AND s.user_id ~ '^EMPLOYEE_00(05|09|16|02|33|38|12|26)_SLACK_ID$'
    AND s.created_at >= timestamptz '2024-10-01 07:00+00'
    AND s.created_at < timestamptz '2025-10-01 07:00+00') l
GROUP BY l.u, l.kd
ORDER BY 1, 2;
