WITH hs(h) AS (
  VALUES ('1752156727.739019'), ('1753289372.811069'), ('1753290127.793149')
)
SELECT 'a_control' AS sec, 'expect_3_roots' AS k, count(*)::text AS v
FROM slack.slack_messages s JOIN hs ON hs.h = s.ts
WHERE s.channel_id = 'C08R8CHB0QL'
UNION ALL
(SELECT 'k_thr', coalesce(s.thread_ts_legacy, s.ts) || ' ' || s.ts,
  to_char(s.created_at, 'MM-DD HH24:MI:SS') || ' '
  || coalesce(substr(s.user_id, 10, 4), 'bot') || ' rc=' || s.reply_count
  || ' | ' || left(regexp_replace(coalesce(s.text, ''), '\s+', ' ', 'g'), 140)
FROM slack.slack_messages s
WHERE s.channel_id = 'C08R8CHB0QL'
  AND (s.ts IN (SELECT h FROM hs) OR s.thread_ts_legacy IN (SELECT h FROM hs))
ORDER BY 2 LIMIT 80)
UNION ALL
(SELECT 'm_bri', s.channel_id || ' ' || s.ts,
  to_char(s.created_at, 'YYYY-MM-DD HH24:MI') || ' p='
  || coalesce(s.thread_ts_legacy, '-') || ' | '
  || left(regexp_replace(coalesce(s.text, ''), '\s+', ' ', 'g'), 200)
FROM slack.slack_messages s
WHERE s.user_id = 'EMPLOYEE_0026_SLACK_ID'
  AND s.channel_id IN ('C08R8CHB0QL', 'C09ATAJ220H')
  AND s.created_at >= timestamptz '2025-06-01'
  AND s.created_at < timestamptz '2025-10-01 07:00+00'
ORDER BY 2 LIMIT 60)
ORDER BY 1, 2;
