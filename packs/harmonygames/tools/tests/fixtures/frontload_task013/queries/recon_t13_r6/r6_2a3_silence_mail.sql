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
    ('k04', 'zom-1[0-9][0-9]')
),
a AS (SELECT string_agg(r, '|') AS re FROM t),
x AS (
  SELECT CASE WHEN g.from_email LIKE '%harmonygames%' THEN 'ml_hg'
    WHEN g.from_email ~ '(github|linear)' THEN 'ml_ntf' ELSE 'ml_oth' END
    AS src, split_part(g.user_email, '@', 1) || ' '
    || left(coalesce(g.subject, ''), 50) AS ref, g.date AS d,
    lower(coalesce(g.subject, '') || ' ' || coalesce(g.body_text, '')) AS tx
  FROM gmail.gmail_messages g, a
  WHERE g.date < timestamptz '2025-10-01 07:00+00'
    AND lower(coalesce(g.subject, '') || ' ' || coalesce(g.body_text, ''))
      ~ a.re
),
h AS (
  SELECT t.g, t.r, x.src, x.ref, x.d,
    regexp_replace(x.tx, '\s+', ' ', 'g') AS tx
  FROM x JOIN t ON x.tx ~ t.r
)
SELECT 'a_control' AS sec, 'mail_rows_matched' AS k, count(*)::text AS v
FROM x
UNION ALL
SELECT 'b_n', g || ' ' || src, count(*)::text FROM h GROUP BY 1, 2
UNION ALL
(SELECT 'c_hit', g || ' ' || src || ' ' || left(ref, 70),
  to_char(d, 'YYYY-MM-DD HH24:MI') || ' | '
  || coalesce(substring(tx FROM '(.{0,80}' || r || '.{0,80})'), '')
FROM h WHERE g LIKE 'g%' AND src <> 'ml_oth'
ORDER BY g, d DESC LIMIT 200)
ORDER BY 1, 2;
