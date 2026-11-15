WITH k(g, r, dd) AS (
  VALUES ('t01', 'sharing', '2025-07-15 15:05'),
    ('t02', 'ground', '2025-07-30 13:00'), ('t03', 'tiles', '2025-07-31 14:00'),
    ('t04', '<@employee_0002_slack_id>', '2025-07-25 12:00'),
    ('t05', '<@employee_0002_slack_id>', '2025-07-30 13:00'),
    ('t06', '<@employee_0033_slack_id>', '2025-07-17 10:45'),
    ('t07', '<@employee_0033_slack_id>', '2025-08-07 15:20'),
    ('t08', '<@employee_0009_slack_id>', '2025-07-19 15:20'),
    ('t09', '<@employee_0005_slack_id>', '2025-07-15 15:05'),
    ('t10', 'acid', '2025-01-01 00:00'),
    ('t11', 'acid level', '2025-01-01 00:00'),
    ('t12', 'per day', '2025-07-17 10:45'),
    ('t13', 'either', '2025-07-31 16:00'),
    ('t14', 'sparkly', '2025-07-25 12:00'),
    ('t15', 'flying', '2025-07-25 12:00'),
    ('t16', 'swap', '2025-07-25 12:00'), ('t17', 'skip', '2025-08-07 15:20')
),
vc AS (
  SELECT c.id FROM slack.slack_channels c
  WHERE c.members_json LIKE '%"EMPLOYEE_0009_SLACK_ID"%'
),
x AS (
  SELECT m.created_at AS d, lower(coalesce(m.text, '')) AS tx,
    m.channel_id AS ch, substr(m.user_id, 10, 4) AS u
  FROM slack.slack_messages m
  WHERE m.channel_id IN (SELECT id FROM vc)
    AND m.created_at < timestamptz '2025-10-01 07:00+00'
),
v(u, dd) AS (
  VALUES ('0012', '2025-07-17 10:45'), ('0009', '2025-07-21 16:41'),
    ('0038', '2025-07-30 13:00'), ('0002', '2025-07-31 14:00'),
    ('0016', '2025-07-19 15:20')
)
SELECT 'a_control' AS sec, 'member_msgs' AS k, count(*)::text AS v FROM x
UNION ALL
SELECT 'c_tok', k.g || ' ' || k.r || ' @' || k.dd, 'all='
  || (SELECT count(*) FROM x WHERE x.tx ~ k.r) || ' newer='
  || (SELECT count(*) FROM x WHERE x.tx ~ k.r AND x.d > k.dd::timestamptz)
FROM k
UNION ALL
SELECT 'j_vol', v.u || ' after ' || v.dd, 'zart='
  || (SELECT count(*) FROM x WHERE x.u = v.u AND x.ch = 'C08R8CHB0QL'
    AND x.d > v.dd::timestamptz) || ' member_all='
  || (SELECT count(*) FROM x WHERE x.u = v.u AND x.d > v.dd::timestamptz)
FROM v
ORDER BY 1, 2;
