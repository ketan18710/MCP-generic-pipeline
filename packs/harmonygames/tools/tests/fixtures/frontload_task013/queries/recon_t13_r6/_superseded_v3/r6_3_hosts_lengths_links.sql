WITH hs(h) AS (
  VALUES ('1753801046.425799'), ('1754313577.541789'),
    ('1754409885.078209'), ('1753564688.518629')
),
hr(h) AS (
  VALUES ('1753868743.744179'), ('1752790834.824279'),
    ('1755015595.177189'), ('1753960472.302149'), ('1753801046.425799'),
    ('1754313577.541789'), ('1754409885.078209'), ('1753564688.518629')
),
ch AS (
  SELECT c.id, (c.is_im OR c.is_mpim) AS dm FROM slack.slack_channels c
),
y AS (
  SELECT substr(s.user_id, 10, 4) AS u, s.channel_id AS cid,
    CASE WHEN s.thread_ts_legacy IS NOT NULL
      AND s.thread_ts_legacy <> s.ts THEN 'rep' ELSE 'root' END AS kd,
    char_length(coalesce(s.text, '')) AS n, ch.dm
  FROM slack.slack_messages s JOIN ch ON ch.id = s.channel_id
  WHERE s.user_id ~ '^EMPLOYEE_00(05|16|33|02|09|12|26)_SLACK_ID$'
    AND s.created_at >= timestamptz '2024-10-01 07:00+00'
    AND s.created_at < timestamptz '2025-10-01 07:00+00'
),
z AS (
  SELECT u || ' ' || CASE WHEN cid = 'C08R8CHB0QL' THEN 'zart'
    WHEN cid = 'C80A50119914' THEN 'gdm' WHEN dm THEN 'dm'
    ELSE 'ch' END || ' ' || kd AS grp, n FROM y
)
(SELECT 'a_control' AS sec, 'expect_8_hosts' AS k, count(*)::text AS v
FROM slack.slack_messages s JOIN hr ON hr.h = s.ts
WHERE s.channel_id = 'C08R8CHB0QL')
UNION ALL
SELECT 'e_root', s.ts || ' ' || s.id, 'rc=' || s.reply_count || ' ru='
  || coalesce(s.reply_users_count, 0) || ' lr=' || coalesce(s.latest_reply,
  '-') || ' top=' || (s.thread_ts_legacy IS NULL OR s.thread_ts_legacy = s.ts)
FROM slack.slack_messages s JOIN hr ON hr.h = s.ts
WHERE s.channel_id = 'C08R8CHB0QL'
UNION ALL
(SELECT 'd_thr', coalesce(s.thread_ts_legacy, s.ts) || ' ' || s.ts,
  to_char(s.created_at, 'MM-DD HH24:MI:SS') || ' '
  || coalesce(substr(s.user_id, 10, 4), 'bot') || ' rc=' || s.reply_count
  || ' ru=' || coalesce(s.reply_users_count, 0) || ' | '
  || left(regexp_replace(coalesce(s.text, ''), '\s+', ' ', 'g'), 110)
FROM slack.slack_messages s
WHERE s.channel_id = 'C08R8CHB0QL'
  AND (s.ts IN (SELECT h FROM hs) OR s.thread_ts_legacy IN (SELECT h FROM hs))
  AND (s.thread_ts_legacy IS DISTINCT FROM '1753564688.518629'
    OR s.created_at > timestamptz '2025-07-28 07:40+00')
ORDER BY 2 LIMIT 80)
UNION ALL
SELECT 'f_len', grp, count(*) || ' p50=' || percentile_disc(0.5)
  WITHIN GROUP (ORDER BY n) || ' p75=' || percentile_disc(0.75)
  WITHIN GROUP (ORDER BY n) || ' p90=' || percentile_disc(0.9)
  WITHIN GROUP (ORDER BY n)
FROM z GROUP BY grp
UNION ALL
SELECT 'g_link', coalesce(substr(s.user_id, 10, 4), 'bot'),
  count(*)::text
FROM slack.slack_messages s
WHERE s.text ~* 'linear\.app' AND s.bot_id IS NULL
  AND s.created_at < timestamptz '2025-10-01 07:00+00'
GROUP BY 2
UNION ALL
(SELECT 'g_lsamp', coalesce(substr(s.user_id, 10, 4), 'bot') || ' '
  || s.channel_id || ' ' || s.ts,
  left(regexp_replace(coalesce(s.text, ''), '\s+', ' ', 'g'), 200)
FROM slack.slack_messages s
WHERE s.text ~* 'linear\.app' AND s.bot_id IS NULL
  AND s.created_at < timestamptz '2025-10-01 07:00+00'
ORDER BY s.created_at DESC LIMIT 6)
UNION ALL
SELECT 'h_mem', c.id || ' n=' || coalesce(c.num_members, 0),
  left(coalesce(c.members_json, ''), 400)
FROM slack.slack_channels c WHERE c.id = 'C80A50119914'
ORDER BY 1, 2;
