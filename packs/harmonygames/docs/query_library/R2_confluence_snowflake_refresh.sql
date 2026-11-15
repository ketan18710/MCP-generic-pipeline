WITH p(em, rs) AS (
  VALUES ('{{PERSONA_EMAIL}}', '{{REFRESH_SINCE}}')
)
SELECT 'a_control' AS sec, 'confluence_pages' AS k,
  count(*) || ' pages expect_nonzero_or_query_is_wrong' AS v
FROM confluence.confluence_pages
UNION ALL
SELECT 'b_space', s.key || ' ' || s.name, count(g.id) || ' pages; current='
  || count(g.id) FILTER (WHERE g.status = 'current') || ' max_updated='
  || coalesce(max(left(g.updated_at, 10)), '-') || ' since_refresh='
  || count(g.id) FILTER (WHERE left(g.updated_at, 10) >= p.rs)
FROM confluence.confluence_spaces s
LEFT JOIN confluence.confluence_pages g ON g.space_id = s.id, p
GROUP BY s.key, s.name
UNION ALL
SELECT 'c_versions', 'all', count(*) || ' versions; max_created='
  || coalesce(max(left(v.created_at, 10)), '-') || ' since_refresh='
  || count(*) FILTER (WHERE left(v.created_at, 10) >= p.rs)
FROM confluence.confluence_page_versions v, p
UNION ALL
SELECT 'd_persona', 'confluence_user', coalesce((SELECT string_agg(c.id
  || ' ' || c.display_name || ' active=' || c.is_active, '; ')
  FROM confluence.confluence_users c, p WHERE lower(c.email) = p.em), 'NONE')
UNION ALL
SELECT 'd_persona', 'pages_authored_or_commented', (SELECT count(DISTINCT
  g.id) FROM confluence.confluence_pages g
  JOIN confluence.confluence_users c ON c.id = g.author_id
  OR c.account_id = g.author_id, p WHERE lower(c.email) = p.em) || ' / '
  || (SELECT count(*) FROM confluence.confluence_comments m
  JOIN confluence.confluence_users c ON c.id = m.author_id
  OR c.account_id = m.author_id, p WHERE lower(c.email) = p.em)
UNION ALL
(SELECT 'e_page', g.id || ' ' || left(g.title, 60), 'v=' || g.version
  || ' updated=' || left(g.updated_at, 10) || ' chars=' || length(g.body)
FROM confluence.confluence_pages g
ORDER BY g.updated_at DESC LIMIT {{LIMIT}})
UNION ALL
SELECT 'f_snowflake_table', c.relname, c.reltuples::bigint || ' est_rows'
FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
WHERE n.nspname = 'snowflake' AND c.relkind IN ('r', 'v', 'm', 'p')
ORDER BY 1, 2;
