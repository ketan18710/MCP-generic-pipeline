WITH hs(h) AS (
  VALUES ('1753045309.024099'), ('1752867099.168329'),
    ('1752663451.482149'), ('1753801046.425799'), ('1754409885.078209'),
    ('1754579213.783579')
),
hr(h) AS (
  SELECT h FROM hs
  UNION ALL
  VALUES ('1753868743.744179'), ('1755015595.177189'),
    ('1752790834.824279'), ('1753960472.302149'), ('1753564688.518629'),
    ('1755178879.792799'), ('1754939396.754019')
)
SELECT 'a_control' AS sec, 'expect_13_hosts' AS k, count(*)::text AS v
FROM slack.slack_messages s JOIN hr ON hr.h = s.ts
WHERE s.channel_id = 'C08R8CHB0QL'
UNION ALL
SELECT 'e_root', s.ts || ' ' || s.id, 'rc=' || s.reply_count || ' ru='
  || coalesce(s.reply_users_count, 0) || ' lr=' || coalesce(s.latest_reply,
  '-') || ' top=' || (s.thread_ts_legacy IS NULL OR s.thread_ts_legacy = s.ts)
  || ' files=' || coalesce(substring(s.files_json FROM
  '"(?:name|title)": ?"([^"]{1,80})"'), '-')
FROM slack.slack_messages s JOIN hr ON hr.h = s.ts
WHERE s.channel_id = 'C08R8CHB0QL'
UNION ALL
(SELECT 'd_thr', coalesce(s.thread_ts_legacy, s.ts) || ' ' || s.ts,
  to_char(s.created_at, 'MM-DD HH24:MI:SS') || ' '
  || coalesce(substr(s.user_id, 10, 4), 'bot') || ' rc=' || s.reply_count
  || ' | ' || left(regexp_replace(coalesce(s.text, ''), '\s+', ' ', 'g'), 120)
  || coalesce(' [file ' || substring(s.files_json FROM
  '"(?:name|title)": ?"([^"]{1,60})"') || ']', '')
FROM slack.slack_messages s
WHERE s.channel_id = 'C08R8CHB0QL'
  AND (s.ts IN (SELECT h FROM hs) OR s.thread_ts_legacy IN (SELECT h FROM hs))
ORDER BY 2 LIMIT 120)
ORDER BY 1, 2;
