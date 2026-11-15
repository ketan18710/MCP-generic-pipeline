WITH p(ud, sd) AS (
  VALUES ('{{UNIVERSE_DATE}}', '{{SINCE}}')
),
f(k, t, val, shp) AS (
  VALUES {{FACT_ROWS}}
),
src(svc, ref, at, x) AS (
  SELECT 'linear_issue', i.identifier, left(i.created_at, 10),
    i.title || ' | ' || coalesce(i.description, '')
  FROM linear.linear_issues i
  UNION ALL
  SELECT 'linear_comment', c.issue_id || ' ' || c.id, left(c.created_at, 10),
    c.body FROM linear.linear_comments c
  UNION ALL
  SELECT 'linear_project', j.id, left(j.created_at, 10),
    j.name || ' | ' || coalesce(j.summary, '') || ' | '
    || coalesce(j.description, '') FROM linear.linear_projects j
  UNION ALL
  SELECT 'gh_pr', r.repo_id || '#' || r.number,
    to_char(r.created_at, 'YYYY-MM-DD'),
    coalesce(r.title, '') || ' | ' || coalesce(r.body, '')
  FROM github.github_pull_requests r
  UNION ALL
  SELECT 'gh_pr_comment', c.pr_id || ' ' || c.id,
    to_char(c.created_at, 'YYYY-MM-DD'), c.body
  FROM github.github_pr_comments c
  UNION ALL
  SELECT 'gh_review', v.pr_id || ' ' || v.id,
    to_char(v.submitted_at, 'YYYY-MM-DD'), v.body
  FROM github.github_reviews v
  UNION ALL
  SELECT 'gh_review_comment', v.pr_id || ' ' || v.id,
    to_char(v.created_at, 'YYYY-MM-DD'), v.path || ' | ' || v.body
  FROM github.github_review_comments v
  UNION ALL
  SELECT 'gh_commit', c.repo_id || ' ' || left(c.sha, 10),
    to_char(c.committed_date, 'YYYY-MM-DD'), c.message
  FROM github.github_commits c
  UNION ALL
  SELECT 'gh_issue', i.repo_id || '#' || i.number,
    to_char(i.created_at, 'YYYY-MM-DD'),
    coalesce(i.title, '') || ' | ' || coalesce(i.body, '')
  FROM github.github_issues i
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
