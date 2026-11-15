WITH hr(h) AS (
  VALUES ('1752482626.089329'), ('1752790834.824279'), ('1752867099.168329'),
    ('1753045309.024099'), ('1753289372.811069'), ('1753290127.793149'),
    ('1753564688.518629'), ('1753801046.425799'), ('1753868743.744179'),
    ('1753960472.302149'), ('1754579213.783579'), ('1756826172.817549'),
    ('1753980994.609239'), ('1753356961.937389')
),
vc AS (
  SELECT c.id FROM slack.slack_channels c
  WHERE c.members_json LIKE '%"EMPLOYEE_0009_SLACK_ID"%'
)
SELECT 'a_control' AS sec, 'expect_14_roots' AS k, count(*)::text AS v
FROM slack.slack_messages s JOIN hr ON hr.h = s.ts
WHERE s.channel_id = 'C08R8CHB0QL'
UNION ALL
SELECT 'e_root', s.ts, substr(s.user_id, 10, 4) || ' rc=' || s.reply_count
  || ' lr=' || coalesce(s.latest_reply, '-') || ' | '
  || left(regexp_replace(coalesce(s.text, ''), '\s+', ' ', 'g'), 900)
  || ' | files=' || left(coalesce(s.files_json, '-'), 300)
FROM slack.slack_messages s JOIN hr ON hr.h = s.ts
WHERE s.channel_id = 'C08R8CHB0QL'
UNION ALL
(SELECT 'f_trail', s.ts || ' p=' || coalesce(s.thread_ts_legacy, '-'),
  to_char(s.created_at, 'MM-DD HH24:MI') || ' ' || substr(s.user_id, 10, 4)
  || ' | ' || left(regexp_replace(coalesce(s.text, ''), '\s+', ' ', 'g'), 300)
FROM slack.slack_messages s
WHERE s.channel_id = 'C0880U9751A'
  AND s.created_at >= timestamptz '2025-07-18'
  AND s.created_at < timestamptz '2025-07-23'
  AND (s.text ~* '(trail|sparkl|fly|slot)'
    OR s.thread_ts_legacy IN (SELECT t.thread_ts_legacy
      FROM slack.slack_messages t WHERE t.channel_id = 'C0880U9751A'
      AND t.text ~* 'trail' AND t.created_at >= timestamptz '2025-07-18'
      AND t.created_at < timestamptz '2025-07-23'))
ORDER BY 2 LIMIT 60)
UNION ALL
(SELECT 'g_star', s.channel_id || ' ' || s.ts,
  to_char(s.created_at, 'YYYY-MM-DD') || ' ' || substr(s.user_id, 10, 4)
  || ' | ' || left(regexp_replace(coalesce(s.text, ''), '\s+', ' ', 'g'), 220)
FROM slack.slack_messages s
WHERE s.channel_id IN (SELECT id FROM vc)
  AND s.created_at >= timestamptz '2025-05-01'
  AND s.created_at < timestamptz '2025-10-01 07:00+00'
  AND s.text ~* '(\mstars?\M|banner)'
  AND (s.user_id IN ('EMPLOYEE_0016_SLACK_ID', 'EMPLOYEE_0009_SLACK_ID')
    OR s.text LIKE '%EMPLOYEE_0009_SLACK_ID%')
ORDER BY 2 LIMIT 50)
UNION ALL
(SELECT 'h_tr', s.channel_id || ' ' || s.ts,
  to_char(s.created_at, 'YYYY-MM-DD HH24:MI') || ' ' || substr(s.user_id, 10,
  4) || ' | ' || left(regexp_replace(coalesce(s.text, ''), '\s+', ' ', 'g'),
  220)
FROM slack.slack_messages s
WHERE s.channel_id IN (SELECT id FROM vc)
  AND s.created_at > timestamptz '2025-07-09 10:28+00'
  AND s.created_at < timestamptz '2025-10-01 07:00+00'
  AND s.text ~* '(alt.n|ekran|continue screen)'
ORDER BY 2 LIMIT 30)
ORDER BY 1, 2;
