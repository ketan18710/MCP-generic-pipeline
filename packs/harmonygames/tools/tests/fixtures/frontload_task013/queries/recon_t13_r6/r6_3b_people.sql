WITH z AS (
  SELECT s.ts, s.created_at AS ca, substr(s.user_id, 10, 4) AS u,
    coalesce(s.thread_ts_legacy, s.ts) AS root,
    (s.thread_ts_legacy IS NOT NULL AND s.thread_ts_legacy <> s.ts) AS rep
  FROM slack.slack_messages s
  WHERE s.channel_id = 'C08R8CHB0QL'
    AND s.created_at >= timestamptz '2025-06-01'
    AND s.created_at < timestamptz '2025-10-01 07:00+00'
),
q(lab, u, lo, hi) AS (
  VALUES ('i_vin', '0012', '2025-07-04', '2025-09-30'),
    ('i_leo', '0038', '2025-07-11', '2025-08-10'),
    ('i_bri', '0026', '2025-07-08', '2025-09-30')
),
pv(u, d) AS (
  VALUES ('0009', '2025-07-23'), ('0016', '2025-07-17'),
    ('0016', '2025-07-21'), ('0002', '2025-07-30'), ('0033', '2025-07-29'),
    ('0016', '2025-08-08'), ('0012', '2025-08-26'), ('0026', '2025-09-04'),
    ('0038', '2025-07-24')
),
vc AS (
  SELECT c.id FROM slack.slack_channels c
  WHERE c.members_json LIKE '%"EMPLOYEE_0009_SLACK_ID"%'
)
SELECT 'a_control' AS sec, 'zart_msgs_since_0601' AS k, count(*)::text AS v
FROM z
UNION ALL
(SELECT q.lab, r.ts || ' ' || coalesce(substr(r.user_id, 10, 4), 'bot'),
  'rc=' || r.reply_count || ' lr=' || coalesce(r.latest_reply, '-')
  || ' n=' || count(z.ts) || ' last=' || to_char(max(z.ca), 'MM-DD HH24:MI')
  || ' jul=' || (SELECT count(*) FROM z j WHERE j.root = r.ts AND j.u = '0005')
  || ' | ' || left(regexp_replace(coalesce(r.text, ''), '\s+', ' ', 'g'), 70)
FROM q JOIN z ON z.u = q.u AND z.rep AND z.ca >= q.lo::timestamptz
  AND z.ca < q.hi::timestamptz
JOIN slack.slack_messages r ON r.channel_id = 'C08R8CHB0QL'
  AND r.ts = z.root
GROUP BY q.lab, r.ts, r.user_id, r.reply_count, r.latest_reply, r.text
ORDER BY 1, 2 LIMIT 150)
UNION ALL
(SELECT 'i_jul', r.ts, 'rc=' || r.reply_count || ' lr='
  || coalesce(r.latest_reply, '-') || ' rob=' || (SELECT count(*) FROM z j
  WHERE j.root = r.ts AND j.u = '0016') || ' | '
  || left(regexp_replace(coalesce(r.text, ''), '\s+', ' ', 'g'), 90)
FROM slack.slack_messages r
WHERE r.channel_id = 'C08R8CHB0QL' AND r.user_id = 'EMPLOYEE_0005_SLACK_ID'
  AND r.reply_count > 0 AND r.created_at >= timestamptz '2025-07-04'
  AND r.created_at < timestamptz '2025-07-23'
ORDER BY 2 LIMIT 60)
UNION ALL
SELECT 'j_vol', pv.u || ' after ' || pv.d,
  'zart=' || (SELECT count(*) FROM z WHERE z.u = pv.u
    AND z.ca > pv.d::timestamptz) || ' member_all='
  || (SELECT count(*) FROM slack.slack_messages s
    WHERE s.user_id = 'EMPLOYEE_' || pv.u || '_SLACK_ID'
      AND s.channel_id IN (SELECT id FROM vc)
      AND s.created_at > pv.d::timestamptz
      AND s.created_at < timestamptz '2025-10-01 07:00+00')
FROM pv
UNION ALL
SELECT 'g_link', coalesce(substr(s.user_id, 10, 4), 'bot'), count(*)::text
FROM slack.slack_messages s
WHERE s.text ~* 'linear\.app' AND s.bot_id IS NULL
  AND s.created_at < timestamptz '2025-10-01 07:00+00'
GROUP BY 2
UNION ALL
(SELECT 'g_lsamp', coalesce(substr(s.user_id, 10, 4), 'bot') || ' '
  || s.ts, left(regexp_replace(coalesce(s.text, ''), '\s+', ' ', 'g'), 160)
FROM slack.slack_messages s
WHERE s.text ~* 'linear\.app' AND s.bot_id IS NULL
  AND s.created_at < timestamptz '2025-10-01 07:00+00'
ORDER BY s.created_at DESC LIMIT 6)
ORDER BY 1, 2;
