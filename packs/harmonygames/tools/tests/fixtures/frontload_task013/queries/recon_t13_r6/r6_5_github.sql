WITH o AS (
  SELECT r.id FROM github.github_repositories r WHERE r.name = 'match3d'
),
pr AS (
  SELECT q.id, q.number AS no, q.title, q.author_login AS au,
    q.merged_by_login AS mb, q.created_at AS ca, q.merged_at AS ma,
    q.base_ref AS br, q.body
  FROM github.github_pull_requests q WHERE q.repo_id IN (SELECT id FROM o)
),
cm AS (
  SELECT e.id, e.pr_id, e.author_login AS au, e.body, e.created_at AS ca,
    'c' AS kd
  FROM github.github_pr_comments e WHERE e.pr_id IN (SELECT id FROM pr)
  UNION ALL
  SELECT v.id, v.pr_id, v.author_login, v.body, v.submitted_at, 'r'
  FROM github.github_reviews v WHERE v.pr_id IN (SELECT id FROM pr)
  UNION ALL
  SELECT e.id, e.pr_id, e.author_login, e.body, e.created_at, 'rc'
  FROM github.github_review_comments e WHERE e.pr_id IN (SELECT id FROM pr)
)
SELECT 'a_control' AS sec, 'expect_2_prs' AS k, count(*)::text AS v
FROM pr WHERE no IN (412, 462)
UNION ALL
SELECT 'c_pr', no::text || ' ' || id, au || ' mb=' || coalesce(mb, '-')
  || ' c=' || to_char(ca, 'YYYY-MM-DD HH24:MI') || ' m='
  || coalesce(to_char(ma, 'YYYY-MM-DD HH24:MI'), '-') || ' ' || br || ' | '
  || left(regexp_replace(coalesce(body, ''), '\s+', ' ', 'g'), 600)
FROM pr WHERE no IN (412, 462)
UNION ALL
(SELECT 'd_cm', p.no::text || ' ' || cm.kd || ' ' || cm.id,
  coalesce(cm.au, '-') || ' ' || coalesce(to_char(cm.ca,
  'YYYY-MM-DD HH24:MI:SS'), '-') || ' | '
  || left(regexp_replace(coalesce(cm.body, ''), '\s+', ' ', 'g'), 300)
FROM cm JOIN pr p ON p.id = cm.pr_id
WHERE p.no IN (412, 462)
ORDER BY 2 LIMIT 40)
ORDER BY 1, 2;
