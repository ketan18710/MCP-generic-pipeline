WITH p(ud, sd) AS (
  VALUES ('{{UNIVERSE_DATE}}', '{{SINCE}}')
),
f(k, t, val, shp) AS (
  VALUES {{FACT_ROWS}}
),
src(svc, ref, at, x) AS (
  SELECT 'trello_card', c.id, to_char(c."dateLastActivity", 'YYYY-MM-DD'),
    c.name || ' | ' || coalesce(c."desc", '') FROM trello.trello_cards c
  UNION ALL
  SELECT 'trello_comment', a.id, to_char(a.date, 'YYYY-MM-DD'), a.data_json
  FROM trello.trello_actions a WHERE a.type = 'commentCard'
  UNION ALL
  SELECT 'confluence_page', g.id, left(g.created_at, 10),
    g.title || ' | ' || g.body FROM confluence.confluence_pages g
  UNION ALL
  SELECT 'confluence_version', v.page_id || ' v' || v.number,
    left(v.created_at, 10), v.title || ' | ' || v.body
  FROM confluence.confluence_page_versions v
  UNION ALL
  SELECT 'confluence_comment', c.page_id || ' ' || c.id,
    left(c.created_at, 10), c.body FROM confluence.confluence_comments c
  UNION ALL
  SELECT 'contacts', c.contact_id, to_char(c.updated_at, 'YYYY-MM-DD'),
    c.first_name || ' ' || c.last_name || ' | ' || coalesce(c.description, '')
  FROM contacts.contacts c
),
g AS (
  SELECT f.k, s.svc, s.ref, s.at, f.shp,
    CASE WHEN s.at >= p.ud THEN 'late' WHEN s.at < p.sd THEN 'early'
      ELSE 'in' END AS win,
    substring(s.x from '(?i)(.{0,60}(?:' || f.t || ').{0,80})') AS sn, f.val
  FROM src s JOIN f ON s.x ~* f.t, p
),
r AS (
  SELECT g.*, coalesce(g.sn ~* g.val, false) AS agr,
    row_number() OVER (PARTITION BY g.k, g.svc,
      coalesce(g.sn ~* g.val, false) ORDER BY g.at DESC) AS rn
  FROM g
)
SELECT 'a_control' AS sec, 'CTRL ' || r.svc AS k,
  count(*) || ' hits expect_nonzero_somewhere_or_query_is_wrong' AS v
FROM r WHERE r.k = 'CTRL' GROUP BY r.svc
UNION ALL
SELECT 'b_count', r.k || ' ' || r.svc || ' ' || r.win,
  'hits=' || count(*) || ' agree=' || count(*) FILTER (WHERE r.agr)
  || ' other=' || count(*) FILTER (WHERE NOT r.agr)
  || ' first=' || coalesce(min(r.at), '-') || ' last='
  || coalesce(max(r.at), '-')
FROM r GROUP BY r.k, r.svc, r.win
UNION ALL
SELECT 'c_value', r.k || ' ' || r.svc || ' ' || lower(z.v[1]),
  count(*) || ' matches'
FROM r CROSS JOIN LATERAL regexp_matches(r.sn, r.shp, 'gi') z(v)
GROUP BY r.k, r.svc, lower(z.v[1])
UNION ALL
SELECT CASE WHEN r.agr THEN 'd_agree' ELSE 'e_other' END,
  r.k || ' ' || r.svc || ' ' || r.ref,
  coalesce(r.at, '-') || ' ' || r.win || ' | ' || coalesce(r.sn, '-')
FROM r WHERE r.k <> 'CTRL' AND r.rn <= {{PER_FACT}}
ORDER BY 1, 2;
