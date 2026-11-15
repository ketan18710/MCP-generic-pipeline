WITH t(g, r) AS (
  VALUES ('c01', 'second chance|continue screen'),
    ('c02', 'gold coin|heart coin'), ('c03', 'revive'),
    ('c04', '\mmedals?\M'), ('c05', 'ribbon'),
    ('c06', 'level clear|level complete'), ('c07', '\msparks?\M|sparkle'),
    ('c08', '\mtrails?\M'), ('c09', 'daily login|login reward|login cal'),
    ('c10', '\mstamps?\M'), ('c11', '\macid'), ('c12', 'puddle'),
    ('c13', 'green edge|glowing edge'), ('c14', 'screen edge'),
    ('c15', 'sticker'), ('c16', '\memotes?\M'), ('c17', 'horde'),
    ('c18', 'beacon'), ('c19', 'mystery'), ('c20', '\mcrates?\M'),
    ('c21', 'crystal')
),
k(g, r) AS (
  VALUES ('t01', 'three star'), ('t02', 'level end'), ('t03', '\mslots?\M'),
    ('t04', '\meffect'), ('t05', 'screen edge'), ('t06', '\mflash'),
    ('t07', '\mskip'), ('t08', 'purple'), ('t09', '\mmix\M'),
    ('t10', 'slot.{0,25}effect|effect.{0,25}slot')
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
  coalesce(to_char(d, 'YYYY-MM-DD HH24:MI'), '-') || ' | '
  || coalesce(substring(regexp_replace(tx, '\s+', ' ', 'g')
    FROM '(.{0,70}' || r || '.{0,70})'), '')
FROM h WHERE n <= 6
UNION ALL
SELECT 'c_tok', k.g || ' ' || k.r,
  (SELECT count(*) FROM x WHERE x.src = 'sl_mem' AND x.tx ~ k.r)::text
FROM k
UNION ALL
SELECT 'e_tsamp', z.g || ' ' || z.ref, z.dt || ' | ' || z.tx
FROM (SELECT k.g, x.ref, coalesce(to_char(x.d, 'YYYY-MM-DD'), '-') AS dt,
    substring(regexp_replace(x.tx, '\s+', ' ', 'g')
      FROM '(.{0,70}' || k.r || '.{0,70})') AS tx,
    row_number() OVER (PARTITION BY k.g ORDER BY x.d DESC NULLS LAST) AS n
  FROM x JOIN k ON x.tx ~ k.r
  WHERE x.src = 'sl_mem' AND k.g IN ('t01', 't02', 't10')) z
WHERE z.n <= 15
UNION ALL
SELECT 'd_read', coalesce(substr(s.user_id, 10, 4), 'bot') || ' '
  || s.channel_id || ' '
  || s.ts, to_char(s.created_at, 'YYYY-MM-DD HH24:MI') || ' | '
  || left(regexp_replace(coalesce(s.text, ''), '\s+', ' ', 'g'), 300)
FROM slack.slack_messages s
WHERE s.created_at < timestamptz '2025-10-01 07:00+00'
  AND ((s.user_id = 'EMPLOYEE_0038_SLACK_ID' AND s.text ~* 'acid')
    OR (s.user_id = 'EMPLOYEE_0026_SLACK_ID' AND s.text ~* 'devret')
    OR (s.user_id = 'EMPLOYEE_0016_SLACK_ID' AND s.text ~* 'revive')
    OR (s.user_id = 'EMPLOYEE_0002_SLACK_ID'
      AND s.text ~* '(EMPLOYEE_0026|brian)'
      AND s.created_at >= timestamptz '2025-06-01'
      AND s.created_at < timestamptz '2025-09-01')
    OR (s.channel_id = 'C05433XK267' AND s.text ~* 'helmet'
      AND s.created_at >= timestamptz '2025-09-01'))
ORDER BY 1, 2;
