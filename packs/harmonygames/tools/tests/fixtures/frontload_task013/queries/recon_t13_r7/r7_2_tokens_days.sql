WITH k(g, r, dd) AS (
  VALUES ('t01', 'flash', '2025-07-31 10:02'),
    ('t02', 'screen flash', '2025-07-31 10:02'),
    ('t03', 'break', '2025-07-31 10:02'),
    ('t04', 'overlay', '2025-07-31 10:02'), ('t05', 'pops', '2025-07-31 10:02'),
    ('t06', 'wave', '2025-07-29 18:00'), ('t07', 'horde', '2025-07-29 18:00'),
    ('t08', 'tower', '2025-07-29 18:00'), ('t09', 'pings', '2025-07-29 18:00'),
    ('t10', 'monster', '2025-07-31 12:00'),
    ('t11', 'come in', '2025-07-31 12:00'),
    ('t12', 'spark', '2025-07-21 14:04'), ('t13', 'sparkl', '2025-07-21 14:04'),
    ('t14', 'green', '2025-08-06 12:00'), ('t15', 'ring', '2025-08-06 12:00'),
    ('t16', 'at all', '2025-08-06 12:00'),
    ('t17', 'zom-148', '2025-07-18 16:49'),
    ('t18', 'zom-151', '2025-07-18 16:49'),
    ('t19', 'plum', '2025-07-18 16:49'),
    ('t20', 'cucumber', '2025-07-18 16:49'),
    ('t21', 'score', '2025-07-15 15:05'),
    ('t22', 'per day', '2025-08-08 12:00'),
    ('t23', 'cancelled', '2025-08-08 12:00'),
    ('t24', 'not making', '2025-07-15 15:05'),
    ('t25', 'wrapped', '2025-07-29 18:00'),
    ('t26', 'mystery crate', '2025-08-06 12:00')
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
  VALUES ('0012', '2025-08-04 08:00'), ('0026', '2025-07-24 11:00'),
    ('0026', '2025-07-29 10:00'), ('0038', '2025-07-30 14:00'),
    ('0002', '2025-08-04 09:00'), ('0033', '2025-07-31 10:02'),
    ('0009', '2025-07-23 09:02'), ('0016', '2025-07-21 14:04')
)
SELECT 'a_control' AS sec, 'member_msgs' AS k, count(*)::text AS v FROM x
UNION ALL
SELECT 'c_tok', k.g || ' ' || k.r, 'all='
  || (SELECT count(*) FROM x WHERE x.tx ~ k.r) || ' newer='
  || (SELECT count(*) FROM x WHERE x.tx ~ k.r AND x.d > k.dd::timestamptz)
FROM k
UNION ALL
SELECT 'j_vol', v.u || ' after ' || v.dd, 'zart='
  || (SELECT count(*) FROM x WHERE x.u = v.u AND x.ch = 'C08R8CHB0QL'
    AND x.d > v.dd::timestamptz) || ' member_all='
  || (SELECT count(*) FROM x WHERE x.u = v.u AND x.d > v.dd::timestamptz)
FROM v
UNION ALL
SELECT 'b_cnt', to_char(x.d, 'YYYY-MM-DD'), count(*)::text
FROM x WHERE x.ch = 'C08R8CHB0QL'
  AND x.d >= timestamptz '2025-07-15' AND x.d < timestamptz '2025-08-12'
GROUP BY 2
ORDER BY 1, 2;
