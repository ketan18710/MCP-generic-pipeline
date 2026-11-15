WITH o AS (
  SELECT r.id FROM github.github_repositories r WHERE r.name = 'match3d'
),
pr AS (
  SELECT q.id, q.number AS no, q.title, q.author_login AS au,
    q.merged_by_login AS mb, q.created_at AS ca, q.merged_at AS ma,
    q.base_ref AS br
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
SELECT 'a_control' AS sec, 'expect_1_pr462' AS k, count(*)::text AS v
FROM pr WHERE no = 462
UNION ALL
(SELECT 'b_marcus_pr', no::text || ' ' || id,
  to_char(ca, 'YYYY-MM-DD') || ' m=' || coalesce(to_char(ma,
  'YYYY-MM-DD HH24:MI'), '-') || ' ' || br || ' | ' || left(title, 90)
FROM pr WHERE au = 'EMPLOYEE_0002_GITHUB_USERNAME'
  AND ca >= timestamptz '2025-06-01'
ORDER BY no LIMIT 60)
UNION ALL
SELECT 'b_marcus_n', 'prs_since_0601',
  (SELECT count(*) FROM pr WHERE au = 'EMPLOYEE_0002_GITHUB_USERNAME'
    AND ca >= timestamptz '2025-06-01')::text
UNION ALL
SELECT 'c_pr', no::text || ' ' || id, au || ' mb=' || coalesce(mb, '-')
  || ' c=' || to_char(ca, 'YYYY-MM-DD HH24:MI') || ' m='
  || coalesce(to_char(ma, 'YYYY-MM-DD HH24:MI'), '-') || ' ' || br
FROM pr WHERE no IN (412, 462)
UNION ALL
(SELECT 'd_cm', p.no::text || ' ' || cm.kd || ' ' || cm.id,
  coalesce(cm.au, '-') || ' ' || coalesce(to_char(cm.ca,
  'YYYY-MM-DD HH24:MI:SS'), '-') || ' | '
  || left(regexp_replace(coalesce(cm.body, ''), '\s+', ' ', 'g'), 140)
FROM cm JOIN pr p ON p.id = cm.pr_id
WHERE p.no IN (412, 462) OR p.au = 'EMPLOYEE_0002_GITHUB_USERNAME'
ORDER BY 2 LIMIT 80)
UNION ALL
SELECT 'e_who', coalesce(au, '-') || ' ' || kd, count(*)::text
FROM cm WHERE ca >= timestamptz '2024-10-01 07:00+00'
  AND ca < timestamptz '2025-10-01 07:00+00'
GROUP BY 2
UNION ALL
(SELECT 'e_samp', coalesce(cm.au, '-') || ' ' || cm.id,
  to_char(cm.ca, 'YYYY-MM-DD HH24:MI') || ' | '
  || left(regexp_replace(coalesce(cm.body, ''), '\s+', ' ', 'g'), 160)
FROM cm WHERE cm.au ~ '^EMPLOYEE_00(16|02|05|38)_'
ORDER BY cm.ca DESC NULLS LAST LIMIT 12)
UNION ALL
SELECT 'g_cnt', p.no::text, 'c=' || count(*) FILTER (WHERE cm.kd = 'c')
  || ' r=' || count(*) FILTER (WHERE cm.kd = 'r') || ' rc='
  || count(*) FILTER (WHERE cm.kd = 'rc')
FROM pr p LEFT JOIN cm ON cm.pr_id = p.id
WHERE p.no IN (344, 362, 370, 380, 393, 407, 412, 423, 431, 450, 460, 462)
GROUP BY p.no
UNION ALL
SELECT 'f_user', u.login, coalesce(u.name, '-') || ' ' || coalesce(u.type,
  '-')
FROM github.github_users u WHERE u.login ~ '^EMPLOYEE_00(16|02|09|05|38)_'
ORDER BY 1, 2;
