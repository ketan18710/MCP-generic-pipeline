WITH z AS (
  SELECT s.ts, s.created_at AT TIME ZONE 'UTC' AS cu,
    coalesce(substr(s.user_id, 10, 4), 'bot') AS u,
    coalesce(s.thread_ts_legacy, '-') AS tl,
    coalesce(s.reply_count, 0) AS rc, coalesce(s.reply_users_count, 0) AS ru,
    coalesce(s.latest_reply, '-') AS lr,
    regexp_replace(coalesce(s.text, ''), '\s+', ' ', 'g') AS tx,
    (SELECT string_agg(f.x[1], '; ') FROM regexp_matches(coalesce(
      s.files_json, ''), '"name": ?"([^"]{1,80})"', 'g') AS f(x)) AS fl
  FROM slack.slack_messages s
  WHERE s.channel_id = '{{CHANNEL_ID}}'
    AND s.created_at >= timestamptz '{{RANGE_START}}'
    AND s.created_at < timestamptz '{{RANGE_END}}'
)
SELECT 'a_control' AS sec, 'rows_in_range' AS k, count(*)::text AS v
FROM z
UNION ALL
SELECT 'a_count', 'd_msg|a_control', (SELECT count(*) FROM z) || '|1'
UNION ALL
SELECT 'a_chan', '{{CHANNEL_ID}}', (SELECT count(*) FROM z)::text
UNION ALL
SELECT 'd_msg', z.ts, to_char(z.cu, 'YYYY-MM-DD HH24:MI:SS') || ' ' || z.u
  || ' p=' || z.tl || ' rc=' || z.rc || ' ru=' || z.ru || ' lr=' || z.lr
  || ' | ' || left(z.tx, 2000) || CASE WHEN length(z.tx) > 2000
  THEN ' [+' || (length(z.tx) - 2000) || ']' ELSE '' END
  || coalesce(' [files: ' || z.fl || ']', '')
FROM z
ORDER BY 1, 2;
