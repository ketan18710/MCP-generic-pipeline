WITH t(ch, w) AS (VALUES
{{TERM_ROWS}}
)
SELECT 'a_control' AS sec, '{{CTRL_LABEL}}' AS k,
       'commits=' || count(*)::text ||
       ' expect_nonzero_or_query_is_wrong' AS v
FROM github.github_commits c
JOIN github.github_repositories r ON r.id = c.repo_id
WHERE r.name = '{{CTRL_REPO}}'
  AND c.message ILIKE '%{{CTRL_TERM}}%'
UNION ALL
SELECT 'b_hits' AS sec,
       t.ch || ' | ' || t.w AS k,
       'cm=' || (SELECT count(*) FROM github.github_commits c
                  WHERE c.message ILIKE '%' || t.w || '%')::text ||
       ' pr=' || (SELECT count(*) FROM github.github_pull_requests p
                   WHERE p.title ILIKE '%' || t.w || '%'
                      OR p.body ILIKE '%' || t.w || '%')::text ||
       ' br=' || (SELECT count(*) FROM github.github_branches b
                   WHERE b.name ILIKE '%' || t.w || '%')::text ||
       ' repos=' || coalesce((
           SELECT string_agg(DISTINCT r2.name, ',')
           FROM github.github_commits c2
           JOIN github.github_repositories r2 ON r2.id = c2.repo_id
           WHERE c2.message ILIKE '%' || t.w || '%'), '-') AS v
FROM t
UNION ALL
SELECT 'c_sample' AS sec, k, v FROM (
  SELECT t.ch || ' | ' || left(c.sha, 7) AS k,
         to_char(c.authored_date, 'YYYY-MM-DD') || ' ' || r.name ||
         ' | ' || left(replace(c.message, chr(10), ' '), 66) AS v,
         row_number() OVER (PARTITION BY t.ch
                            ORDER BY c.authored_date DESC) AS rn
  FROM t
  JOIN github.github_commits c ON c.message ILIKE '%' || t.w || '%'
  JOIN github.github_repositories r ON r.id = c.repo_id
  WHERE t.w IN ({{SAMPLE_TERMS}})
) s
WHERE rn <= 6
ORDER BY 1, 2;
