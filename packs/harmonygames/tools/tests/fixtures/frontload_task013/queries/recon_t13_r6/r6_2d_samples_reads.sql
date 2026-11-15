WITH k(g, r, lo, hi) AS (
  VALUES ('s01', 'three stars?|3 stars?|level clear|level end', '2025-06-01',
      '2025-07-23 14:00'),
    ('s02', 'slots?.{0,25}(vfx|effect)|(vfx|effect).{0,25}slots?',
      '2025-06-01', '2025-08-25'),
    ('s03', '\mfreez', '2025-06-01', '2025-08-25'),
    ('s04', 'streak', '2025-07-04', '2025-09-30'),
    ('s05', 'radar|beacon', '2025-01-01', '2025-09-30'),
    ('s06', 'small screens?|reads well', '2025-06-01', '2025-09-30')
),
vc AS (
  SELECT c.id FROM slack.slack_channels c
  WHERE c.members_json LIKE '%"EMPLOYEE_0009_SLACK_ID"%'
),
x AS (
  SELECT coalesce(substr(m.user_id, 10, 4), 'bot') || ' ' || m.channel_id
    || ' ' || m.ts AS ref, m.created_at AS d, lower(coalesce(m.text, '')) AS tx
  FROM slack.slack_messages m
  WHERE m.channel_id IN (SELECT id FROM vc)
    AND m.created_at < timestamptz '2025-10-01 07:00+00'
)
SELECT 'a_control' AS sec, 'member_msgs' AS k, count(*)::text AS v FROM x
UNION ALL
SELECT 'e_samp', z.g || ' ' || z.ref, z.dt || ' | ' || z.tx
FROM (SELECT k.g, x.ref, to_char(x.d, 'YYYY-MM-DD') AS dt,
    substring(regexp_replace(x.tx, '\s+', ' ', 'g')
      FROM '(.{0,60}' || k.r || '.{0,60})') AS tx,
    row_number() OVER (PARTITION BY k.g ORDER BY x.d DESC) AS n
  FROM x JOIN k ON x.tx ~ k.r
  WHERE x.d >= k.lo::timestamptz AND x.d < k.hi::timestamptz) z
WHERE z.n <= 20
UNION ALL
SELECT 'd_read', coalesce(substr(s.user_id, 10, 4), 'bot') || ' '
  || s.channel_id || ' ' || s.ts,
  to_char(s.created_at, 'YYYY-MM-DD HH24:MI') || ' | '
  || left(regexp_replace(coalesce(s.text, ''), '\s+', ' ', 'g'), 300)
FROM slack.slack_messages s
WHERE s.created_at < timestamptz '2025-10-01 07:00+00'
  AND ((s.user_id = 'EMPLOYEE_0038_SLACK_ID' AND s.text ~* '(acid|spawn)')
    OR (s.user_id = 'EMPLOYEE_0016_SLACK_ID' AND s.text ~* 'revive')
    OR (s.user_id = 'EMPLOYEE_0002_SLACK_ID'
      AND s.text ~* '(EMPLOYEE_0026|brian)'
      AND s.created_at >= timestamptz '2025-06-01')
    OR (s.channel_id = 'C05433XK267' AND s.text ~* 'helmet'
      AND s.created_at >= timestamptz '2025-09-01'))
ORDER BY 1, 2;
