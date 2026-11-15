WITH t(ch, w) AS (VALUES
{{TERM_ROWS}}
),
g(s) AS (VALUES ('cf_comment'), ('cf_space'), ('cf_version'),
  ('confluence'), ('gh_comment'), ('gh_commit'), ('gh_issue'), ('gh_pr'),
  ('gh_release'), ('gh_repo'), ('linear'), ('linear_comment'),
  ('linear_project'), ('linear_team'), ('trello'), ('trello_action'),
  ('trello_board'), ('trello_check')),
x(s, txt) AS (
  SELECT 'gh_commit', c.message FROM github.github_commits c
  UNION ALL
  SELECT 'gh_pr', concat_ws('|', p.title, p.body)
  FROM github.github_pull_requests p
  UNION ALL
  SELECT 'gh_issue', concat_ws('|', i.title, i.body)
  FROM github.github_issues i
  UNION ALL
  SELECT 'gh_comment', o.body FROM github.github_pr_comments o
  UNION ALL
  SELECT 'gh_comment', v.body FROM github.github_reviews v
  UNION ALL
  SELECT 'gh_comment', e.body FROM github.github_review_comments e
  UNION ALL
  SELECT 'gh_release', concat_ws('|', l.name, l.body)
  FROM github.github_releases l
  UNION ALL
  SELECT 'gh_release', a.message FROM github.github_tags a
  UNION ALL
  SELECT 'gh_repo', concat_ws('|', y.name, y.description)
  FROM github.github_repositories y
  UNION ALL
  SELECT 'gh_repo', b.name FROM github.github_branches b
  UNION ALL
  SELECT 'linear', concat_ws('|', i.title, i.description)
  FROM linear.linear_issues i
  UNION ALL
  SELECT 'linear_comment', m.body FROM linear.linear_comments m
  UNION ALL
  SELECT 'linear_project', concat_ws('|', j.name, j.summary, j.description)
  FROM linear.linear_projects j
  UNION ALL
  SELECT 'linear_team', concat_ws('|', n.name, n.description)
  FROM linear.linear_teams n
  UNION ALL
  SELECT 'trello', concat_ws('|', d.name, d.desc) FROM trello.trello_cards d
  UNION ALL
  SELECT 'trello_action', n.data_json FROM trello.trello_actions n
  UNION ALL
  SELECT 'trello_board', concat_ws('|', b.name, b.desc)
  FROM trello.trello_boards b
  UNION ALL
  SELECT 'trello_board', u.name FROM trello.trello_lists u
  UNION ALL
  SELECT 'trello_check', k.name FROM trello.trello_checklists k
  UNION ALL
  SELECT 'trello_check', q.name FROM trello.trello_check_items q
  UNION ALL
  SELECT 'confluence', concat_ws('|', p.title, p.body)
  FROM confluence.confluence_pages p
  UNION ALL
  SELECT 'cf_comment', o.body FROM confluence.confluence_comments o
  UNION ALL
  SELECT 'cf_version', concat_ws('|', r.title, r.body, r.message)
  FROM confluence.confluence_page_versions r
  UNION ALL
  SELECT 'cf_space', concat_ws('|', z.name, z.description)
  FROM confluence.confluence_spaces z
),
c AS (
  SELECT t.ch, t.w, g.s, count(x.s) AS nr,
         count(x.s) FILTER (WHERE x.txt <> '') AS nt,
         count(x.s) FILTER (WHERE x.txt ILIKE '%' || t.w || '%') AS nh
  FROM t CROSS JOIN g LEFT JOIN x ON x.s = g.s
  GROUP BY t.ch, t.w, g.s
)
SELECT 'a_control' AS sec,
       'surfaces in Q5c of Q5b+Q5c: text rows/rows' AS k,
       string_agg(s || '=' || nt::text || '/' || nr::text, ' '
                  ORDER BY s) ||
       ' expect_text_above_0_wherever_rows_above_0' AS v
FROM (SELECT DISTINCT s, nt, nr FROM c) q
UNION ALL
SELECT 'c_cross' AS sec,
       ch || ' | ' || w AS k,
       string_agg(s || '=' || nh::text, ' ' ORDER BY s) AS v
FROM c
GROUP BY ch, w
ORDER BY 1, 2;
