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
    ('k01', 'maracas'), ('k03', 'motorcycle helmet')
),
a AS (SELECT string_agg(r, '|') AS re FROM t),
pr AS (
  SELECT q.id, q.number AS no, q.title, q.body, q.created_at
  FROM github.github_pull_requests q
  JOIN github.github_repositories o ON o.id = q.repo_id
  WHERE o.name = 'match3d'
),
y AS (
  SELECT 'gh' AS src, no::text AS ref, created_at AS d,
    lower(coalesce(title, '') || ' ' || coalesce(body, '')) AS tx FROM pr
  UNION ALL
  SELECT 'gh', pr.no::text || ' c', e.created_at, lower(coalesce(e.body, ''))
  FROM pr JOIN github.github_pr_comments e ON e.pr_id = pr.id
  UNION ALL
  SELECT 'li', i.identifier, NULL::timestamptz,
    lower(i.title || ' ' || coalesce(i.description, ''))
  FROM linear.linear_issues i
  UNION ALL
  SELECT 'li', 'cm ' || c.id, NULL::timestamptz, lower(coalesce(c.body, ''))
  FROM linear.linear_comments c
  UNION ALL
  SELECT 'dr', f.name, NULL::timestamptz, lower(coalesce(f.name, ''))
  FROM gdrive.drive_files f
  UNION ALL
  SELECT 'dc', d.title, NULL::timestamptz,
    lower(coalesce(d.title, '') || ' ' || coalesce(d.body_text, ''))
  FROM gdocs.docs_documents d
),
x AS (
  SELECT y.* FROM y, a
  WHERE y.tx ~ a.re
    AND (y.d IS NULL OR y.d < timestamptz '2025-10-01 07:00+00')
),
h AS (
  SELECT t.g, t.r, x.src, x.ref, x.d,
    regexp_replace(x.tx, '\s+', ' ', 'g') AS tx
  FROM x JOIN t ON x.tx ~ t.r
)
SELECT 'a_control' AS sec, 'expect_1_m3_pr412' AS k, count(*)::text AS v
FROM pr WHERE no = 412
UNION ALL
SELECT 'b_n', g || ' ' || src, count(*)::text FROM h GROUP BY 1, 2
UNION ALL
(SELECT 'c_hit', g || ' ' || src || ' ' || left(ref, 70),
  coalesce(to_char(d, 'YYYY-MM-DD HH24:MI'), '-') || ' | '
  || coalesce(substring(tx FROM '(.{0,80}' || r || '.{0,80})'), '')
FROM h WHERE g LIKE 'g%'
ORDER BY g, d DESC NULLS LAST LIMIT 300)
ORDER BY 1, 2;
