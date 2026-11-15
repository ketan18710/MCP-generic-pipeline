WITH c(g, r) AS (
  VALUES ('c01', 'level complete|banner|\mstars?\M'),
    ('c02', 'sparkl|trail'), ('c03', 'crate|crystal|freeze'),
    ('c04', 'sticker|emote'), ('c05', 'streak|stamp|per day'),
    ('c06', 'poster|share screen'), ('c07', 'revive|continue screen'),
    ('c08', 'radar|tower|horde'), ('c09', 'crack|burst|spawn effect'),
    ('c10', 'puddle|hazard|acid'), ('c11', 'overlay|shield|flash')
),
li AS (
  SELECT i.identifier AS id, coalesce(i.state_id, '-') AS st,
    left(i.created_at::text, 10) AS d,
    i.title || ' // ' || left(coalesce(i.description, ''), 160) AS tx
  FROM linear.linear_issues i
  WHERE i.created_at::timestamptz < timestamptz '2025-10-01 07:00+00'
),
gh AS (
  SELECT q.number::text AS id,
    coalesce('m' || substr(q.merged_at::text, 6, 5), 'open') AS st,
    left(q.created_at::text, 10) AS d,
    coalesce(q.title, '') || ' // ' || left(coalesce(q.body, ''), 160) AS tx
  FROM github.github_pull_requests q
  WHERE q.created_at::timestamptz < timestamptz '2025-10-01 07:00+00'
)
SELECT 'a_n' AS sec, c.g || ' ' || c.r AS k, 'li='
  || (SELECT count(*) FROM li WHERE li.tx ~* c.r) || ' gh='
  || (SELECT count(*) FROM gh WHERE gh.tx ~* c.r) AS v
FROM c
UNION ALL
(SELECT 'b_li', c.g || ' ' || li.id, li.d || ' ' || li.st || ' | '
  || left(regexp_replace(li.tx, '\s+', ' ', 'g'), 200)
FROM c JOIN li ON li.tx ~* c.r
ORDER BY 2 LIMIT 150)
UNION ALL
(SELECT 'c_gh', c.g || ' #' || gh.id, gh.d || ' ' || gh.st || ' | '
  || left(regexp_replace(gh.tx, '\s+', ' ', 'g'), 200)
FROM c JOIN gh ON gh.tx ~* c.r
ORDER BY 2 LIMIT 150)
ORDER BY 1, 2;
