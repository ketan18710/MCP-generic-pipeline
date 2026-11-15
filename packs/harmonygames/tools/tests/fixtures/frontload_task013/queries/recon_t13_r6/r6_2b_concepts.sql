WITH t(g, r) AS (
  VALUES ('c01', 'second chance|continue screen|revive'),
    ('c02', 'gold coin|heart coin'), ('c03', '\mmedals?\M|ribbon'),
    ('c04', 'level clear|level complete'), ('c05', '\msparks?\M|sparkle'),
    ('c06', '\mtrails?\M'), ('c07', 'daily login|login reward|login cal'),
    ('c08', '\mstamps?\M'), ('c09', '\mposters?\M'),
    ('c10', 'share (card|screen|image)'), ('c11', '\macid'),
    ('c12', 'puddle'), ('c13', 'screen edge'), ('c14', 'sticker'),
    ('c15', '\memotes?\M'), ('c16', 'beacon'), ('c17', 'ground crack'),
    ('c18', 'spawn (effect|vfx|anim)'), ('c19', 'mystery'),
    ('c20', '\mcrates?\M'), ('c21', 'crystal'),
    ('c22', '(endless|horde).{0,25}icon|icon.{0,25}(endless|horde)'),
    ('c23', '\mfreez'), ('c24', '\mradar')
),
vc AS (
  SELECT c.id FROM slack.slack_channels c
  WHERE c.members_json LIKE '%"EMPLOYEE_0009_SLACK_ID"%'
),
x AS (
  SELECT CASE WHEN m.channel_id IN (SELECT id FROM vc) THEN 'sl_mem'
    ELSE 'sl_hid' END AS src, m.channel_id || ' ' || m.ts AS ref,
    m.created_at AS d, lower(coalesce(m.text, '')) AS tx
  FROM slack.slack_messages m
  WHERE m.created_at < timestamptz '2025-10-01 07:00+00'
  UNION ALL
  SELECT 'gh', q.number::text, q.created_at,
    lower(coalesce(q.title, '') || ' ' || coalesce(q.body, ''))
  FROM github.github_pull_requests q
  WHERE q.created_at < timestamptz '2025-10-01 07:00+00'
  UNION ALL
  SELECT 'li', i.identifier, NULL::timestamptz,
    lower(i.title || ' ' || coalesce(i.description, ''))
  FROM linear.linear_issues i
),
h AS (
  SELECT t.g, t.r, x.src, x.ref, x.d, x.tx,
    row_number() OVER (PARTITION BY t.g ORDER BY x.d DESC NULLS LAST) AS n
  FROM x JOIN t ON x.tx ~ t.r
  WHERE x.src IN ('sl_mem', 'gh', 'li')
)
SELECT 'a_control' AS sec, 'expect_1_list_root' AS k, count(*)::text AS v
FROM slack.slack_messages s WHERE s.channel_id = 'C08R8CHB0QL'
  AND s.ts = '1753564688.518629'
UNION ALL
SELECT 'b_concept', g || ' ' || src, count(*)::text FROM h GROUP BY 1, 2
UNION ALL
SELECT 'c_samp', g || ' ' || src || ' ' || left(ref, 40),
  coalesce(to_char(d, 'YYYY-MM-DD'), '-') || ' | '
  || coalesce(substring(regexp_replace(tx, '\s+', ' ', 'g')
    FROM '(.{0,60}' || r || '.{0,60})'), '')
FROM h WHERE n <= 6
ORDER BY 1, 2;
