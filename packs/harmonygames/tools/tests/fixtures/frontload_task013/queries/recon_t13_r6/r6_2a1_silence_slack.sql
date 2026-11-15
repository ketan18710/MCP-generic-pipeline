WITH t(g, r) AS (
  VALUES ('g01', 'medal.?ribbon'), ('g02', 'victory.?ribbon'),
    ('g03', 'star.?banner'), ('g04', 'spark.?trail'),
    ('g05', 'slot.?sparkle'), ('g06', 'match.?glint'),
    ('g07', 'score.?poster'), ('g08', 'share.?poster'),
    ('g09', 'score.?card'), ('g10', 'ground.?crack'),
    ('g11', 'spawn.?crack'), ('g12', 'dust.?burst'),
    ('g13', 'mystery.?crate'), ('g14', 'combo.?freeze|freeze.?crystal'),
    ('g15', 'revive.?token|kalpli alt|devam ekran'),
    ('g16', 'streak.?stamp|daily.?stamp|one per day icon'),
    ('g17', 'puddle.?ring|hazard.?puddle|green ring'),
    ('g18', 'shield.?break|break.?overlay|screen edge flash'),
    ('g19', 'squad.?emote|emote.?wheel|sticker menu'),
    ('g20', 'endless.?wave|wave.?beacon|horde icon'),
    ('g21', 'three star thing|slot effect|spawn effect'),
    ('g22', 'share thing|acid levels'),
    ('g23', 'radar one|score one|extra effect|swap in the combo'),
    ('g24', 'not making the score|goes there, <@|sent it over|icon, it.s off'),
    ('k02', 'cheerleader')
),
a AS (SELECT string_agg(r, '|') AS re FROM t),
vc AS (
  SELECT c.id FROM slack.slack_channels c
  WHERE c.members_json LIKE '%"EMPLOYEE_0009_SLACK_ID"%'
),
x AS (
  SELECT CASE WHEN m.channel_id IN (SELECT id FROM vc) THEN 'sl_mem'
    ELSE 'sl_hid' END AS src, m.channel_id || ' ' || m.ts AS ref,
    m.created_at AS d, lower(coalesce(m.text, '') || ' '
    || coalesce(m.files_json, '') || ' '
    || coalesce(m.attachments_json, '')) AS tx
  FROM slack.slack_messages m, a
  WHERE m.created_at < timestamptz '2025-10-01 07:00+00'
    AND lower(coalesce(m.text, '') || ' ' || coalesce(m.files_json, '')
      || ' ' || coalesce(m.attachments_json, '')) ~ a.re
),
h AS (
  SELECT t.g, t.r, x.src, x.ref, x.d,
    regexp_replace(x.tx, '\s+', ' ', 'g') AS tx
  FROM x JOIN t ON x.tx ~ t.r
)
SELECT 'a_control' AS sec, 'slack_rows_matched' AS k, count(*)::text AS v
FROM x
UNION ALL
SELECT 'b_n', g || ' ' || src, count(*)::text FROM h GROUP BY 1, 2
UNION ALL
(SELECT 'c_hit', g || ' ' || src || ' ' || left(ref, 70),
  to_char(d, 'YYYY-MM-DD HH24:MI') || ' | '
  || coalesce(substring(tx FROM '(.{0,80}' || r || '.{0,80})'), '')
FROM h WHERE g LIKE 'g%'
ORDER BY g, d DESC LIMIT 300)
ORDER BY 1, 2;
