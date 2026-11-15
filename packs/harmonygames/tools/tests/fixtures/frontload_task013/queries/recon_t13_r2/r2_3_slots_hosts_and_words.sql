WITH p(ch, dy) AS (
  VALUES ('C0880U9751A', '2025-09-29'), ('C0880U9751A', '2025-09-30'),
    ('C08R6BF4ENN', '2025-09-29'), ('C08R6BF4ENN', '2025-09-30'),
    ('D079SND6FJ8', '2025-08-19'), ('D05PV7UMRUL', '2025-07-11'),
    ('D05PV7UMRUL', '2025-07-14'), ('D05PV7UMRUL', '2025-08-11'),
    ('C08R8CHB0QL', '2025-07-28'), ('C08R8CHB0QL', '2025-07-31'),
    ('C08R8CHB0QL', '2025-08-14'), ('C08R8CHB0QL', '2025-08-21')
),
m AS (
  SELECT x.channel_id AS ch, x.ts, x.created_at AS ca,
    coalesce(x.thread_ts_legacy, '-') AS tl,
    coalesce(substr(x.user_id, 10, 4), 'bot') AS u
  FROM slack.slack_messages x
  WHERE x.channel_id IN ('C0880U9751A', 'C08R6BF4ENN', 'D079SND6FJ8',
      'D05PV7UMRUL', 'C08R8CHB0QL', 'D05HMBQUC8Z', 'C80A50119914')
    AND x.created_at >= timestamptz '2025-07-01'
    AND x.created_at < timestamptz '2025-10-01 07:00+00'
),
vc AS (
  SELECT c.id FROM slack.slack_channels c
  WHERE c.members_json LIKE '%"EMPLOYEE_0009_SLACK_ID"%'
),
w(g, r) AS (
  VALUES ('w_lava', '\mlava\M'), ('w_lamp', '\mlamps?\M'),
    ('w_bird', '\mbird\M'), ('w_house', '\mhouses?\M'),
    ('w_metro', '\mmetronomes?\M'), ('w_gum', '\mgumballs?\M'),
    ('w_sprint', '\msprints?\M'), ('w_vault', '\mvaults?\M'),
    ('w_revive', '\mrevives?\M'), ('w_hazard', '\mhazards?\M')
)
SELECT 'a_control' AS sec, 'expect_1_zm_chan' AS k, count(*)::text AS v
FROM slack.slack_channels c WHERE c.id = 'C0880U9751A'
UNION ALL
SELECT 'b_day', p.ch || ' ' || p.dy, count(m.ts) || ' | '
  || coalesce(string_agg(to_char(m.ca, 'HH24:MI:SS') || ' ' || m.u
  || CASE WHEN m.tl NOT IN ('-', m.ts) THEN 'r' ELSE '' END, ', '
  ORDER BY m.ts), '')
FROM p LEFT JOIN m ON m.ch = p.ch AND m.ca >= p.dy::timestamptz
  AND m.ca < p.dy::timestamptz + interval '1 day'
GROUP BY 2
UNION ALL
SELECT 'c_host', s.channel_id || ' ' || s.ts,
  'rc=' || s.reply_count || ' ru=' || s.reply_users_count
  || ' lr=' || coalesce(s.latest_reply, '-') || ' | '
  || left(regexp_replace(coalesce(s.text, ''), '\s+', ' ', 'g'), 100)
FROM slack.slack_messages s
WHERE (s.channel_id = 'C08R8CHB0QL' AND s.ts IN ('1753564688.518629',
    '1753960472.302149', '1754313577.541789', '1754939396.754019',
    '1755015595.177189', '1755178879.792799', '1755265222.373399'))
  OR (s.channel_id = 'C0880U9751A' AND s.ts IN ('1757704290.799329',
    '1758300550.745699'))
UNION ALL
SELECT 'd_depth', m.ch || ' after_0710', count(*)::text || ' newer msgs'
FROM m WHERE m.ch IN ('D05HMBQUC8Z', 'D05PV7UMRUL', 'C80A50119914')
  AND m.ca > timestamptz '2025-07-10 13:00+00'
GROUP BY 2
UNION ALL
SELECT 'd_depth', 'D079SND6FJ8 after_0819_1214', count(*)::text || ' newer'
FROM m WHERE m.ch = 'D079SND6FJ8'
  AND m.ca > timestamptz '2025-08-19 12:14:21+00'
UNION ALL
SELECT 'e_word', w.g, count(s.ts) || ' member-visible since 08-01'
FROM w LEFT JOIN slack.slack_messages s ON s.channel_id IN (SELECT id FROM vc)
  AND s.created_at >= timestamptz '2025-08-01'
  AND s.created_at < timestamptz '2025-10-01 07:00+00'
  AND lower(coalesce(s.text, '')) ~ w.r
GROUP BY 2
ORDER BY 1, 2;
