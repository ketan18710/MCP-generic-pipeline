WITH p0(sid, em, ud) AS (
  VALUES ('{{PERSONA_SLACK_ID}}', lower('{{PERSONA_EMAIL}}'),
    timestamptz '{{UNIVERSE_DATE}}')
),
p AS (
  SELECT coalesce(nullif(sid, ''), (SELECT u.id FROM slack.slack_users u
    WHERE lower(u.email) = p0.em LIMIT 1)) AS sid, em, ud FROM p0
),
fo AS (
  SELECT f.id, f.name, f.owner_email FROM gdrive.drive_files f, p
  WHERE f.mime_type LIKE '%folder'
    AND (lower(f.owner_email) = p.em
      OR f.shared_with_emails_json ILIKE '%"' || p.em || '"%')
)
SELECT 'a_control' AS sec, 'folders_owned_or_shared' AS k,
  count(*) || ' expect_count_from_R1_f_drive_folder' AS v
FROM fo
UNION ALL
(SELECT 'b_folder', fo.name || ' ' || fo.id,
  count(c.id) || ' children; owners=' || count(DISTINCT c.owner_email)
  || ' body=' || count(c.id) FILTER (WHERE length(c.content_text) > 0)
  || ' shared_to_persona=' || count(c.id) FILTER (
    WHERE c.shared_with_emails_json ILIKE '%"' || p.em || '"%'
      OR lower(c.owner_email) = p.em)
FROM fo JOIN gdrive.drive_files c ON c.parents_json LIKE '%' || fo.id || '%', p
GROUP BY fo.name, fo.id
ORDER BY count(c.id) DESC LIMIT {{LIMIT}})
UNION ALL
(SELECT 'c_linear_project', coalesce(pr.name, '-') || ' ' || i.team_id,
  count(DISTINCT i.id) || ' issues; open=' || count(DISTINCT i.id) FILTER (
    WHERE coalesce(i.completed_at, '') = ''
      AND coalesce(i.canceled_at, '') = '')
  || ' comments=' || count(cm.id)
  || ' issues_with_comments=' || count(DISTINCT cm.issue_id)
FROM linear.linear_issues i
LEFT JOIN linear.linear_projects pr ON pr.id = i.project_id
LEFT JOIN linear.linear_comments cm ON cm.issue_id = i.id
GROUP BY pr.name, i.team_id
ORDER BY count(DISTINCT i.id) DESC LIMIT {{LIMIT}})
UNION ALL
(SELECT 'd_github_repo', r.name,
  count(DISTINCT pr.id) || ' PRs; comments=' || count(DISTINCT pc.id)
  || ' commented_prs=' || count(DISTINCT pc.pr_id)
  || ' last_pr=' || coalesce(to_char(max(pr.created_at), 'YYYY-MM-DD'), '-')
FROM github.github_repositories r
LEFT JOIN github.github_pull_requests pr ON pr.repo_id = r.id
  AND pr.created_at < (SELECT ud FROM p)
LEFT JOIN github.github_pr_comments pc ON pc.pr_id = pr.id
GROUP BY r.name
ORDER BY count(DISTINCT pr.id) DESC LIMIT {{LIMIT}})
UNION ALL
(SELECT 'e_trello_board', b.name || ' ' || b.id,
  count(c.id) || ' cards; with_desc=' || count(c.id) FILTER (
    WHERE length(c."desc") > 0)
  || ' open=' || count(c.id) FILTER (WHERE NOT coalesce(c.closed, false))
FROM trello.trello_boards b
LEFT JOIN trello.trello_cards c ON c."idBoard" = b.id
GROUP BY b.name, b.id
ORDER BY count(c.id) DESC LIMIT {{LIMIT}})
UNION ALL
(SELECT 'f_slack_member', c.name || ' ' || c.id,
  count(m.id) || ' msgs in 90d; roots=' || count(m.id) FILTER (
    WHERE m.thread_parent_id IS NULL)
  || ' threaded=' || count(m.id) FILTER (WHERE m.reply_count > 0)
  || ' posters=' || count(DISTINCT m.user_id)
FROM slack.slack_channels c
JOIN slack.slack_messages m ON m.channel_id = c.id, p
WHERE c.members_json LIKE '%"' || p.sid || '"%' AND NOT c.is_im
  AND m.created_at >= p.ud - interval '90 days' AND m.created_at < p.ud
GROUP BY c.name, c.id
ORDER BY count(m.id) DESC LIMIT {{LIMIT}})
ORDER BY 1, 2;
