WITH k(g, r, dd) AS (
  VALUES ('t01', 'three stars?|3 stars?', '2025-07-23 14:00'),
    ('t02', 'level clear', '2025-07-23 14:00'),
    ('t03', 'new hud', '2025-07-21 17:00'),
    ('t04', '\mslots?\M', '2025-07-21 17:00'),
    ('t05', 'flying', '2025-07-21 17:00'),
    ('t06', '\mswap', '2025-07-21 17:00'),
    ('t07', 'streak part', '2025-08-26 15:00'),
    ('t08', '\mstreak', '2025-08-26 15:00'),
    ('t09', '\msketch', '2025-07-17 16:00'),
    ('t10', 'not making', '2025-07-17 16:00'),
    ('t11', 'share screen', '2025-07-17 16:00'),
    ('t12', 'acid shader', '2025-07-30 10:30'),
    ('t13', 'not doing', '2025-07-30 10:30'),
    ('t14', 'green ring', '2025-07-30 10:30'),
    ('t15', 'small screens?', '2025-07-29 19:00'),
    ('t16', 'reads well', '2025-07-29 19:00'),
    ('t17', 'screen edge', '2025-07-29 19:00'),
    ('t18', '\mskip', '2025-08-08 16:00'),
    ('t19', 'sticker', '2025-08-08 16:00'),
    ('t20', 'wrapped', '2025-09-04 12:00'),
    ('t21', '<@employee_0038_slack_id>', '2025-08-08 16:00'),
    ('t22', '\mdrop', '2025-07-24 15:00'),
    ('t23', '\mspawns?\M', '2025-07-24 15:00'),
    ('t24', '\mcrack', '2025-07-24 15:00'),
    ('t25', 'alt.n', '2025-07-09 10:16'), ('t26', 'kalp', '2025-07-09 10:16'),
    ('t27', 'ekran', '2025-07-09 10:16')
),
vc AS (
  SELECT c.id FROM slack.slack_channels c
  WHERE c.members_json LIKE '%"EMPLOYEE_0009_SLACK_ID"%'
),
x AS (
  SELECT m.created_at AS d, lower(coalesce(m.text, '')) AS tx
  FROM slack.slack_messages m
  WHERE m.channel_id IN (SELECT id FROM vc)
    AND m.created_at < timestamptz '2025-10-01 07:00+00'
)
SELECT 'a_control' AS sec, 'member_msgs' AS k, count(*)::text AS v FROM x
UNION ALL
SELECT 'c_tok', k.g || ' ' || k.r, 'all='
  || (SELECT count(*) FROM x WHERE x.tx ~ k.r) || ' newer_than_decider='
  || (SELECT count(*) FROM x WHERE x.tx ~ k.r AND x.d > k.dd::timestamptz)
FROM k
ORDER BY 1, 2;
