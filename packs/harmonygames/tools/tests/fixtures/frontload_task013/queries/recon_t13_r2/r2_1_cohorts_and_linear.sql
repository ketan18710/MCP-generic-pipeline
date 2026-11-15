WITH vc AS (
  SELECT c.id FROM slack.slack_channels c
  WHERE c.members_json LIKE '%"EMPLOYEE_0009_SLACK_ID"%'
),
li AS (
  SELECT i.id, i.identifier, i.state_id, i.priority::text AS pri,
    coalesce(p.identifier, '-') AS par,
    coalesce(i.assignee_id, '-') AS asg,
    coalesce(i.creator_id, '-') AS cr,
    to_char(i.created_at::timestamptz, 'YYYY-MM-DD') AS dt,
    i.title, coalesce(i.description, '') AS ds
  FROM linear.linear_issues i
  LEFT JOIN linear.linear_issues p ON p.id = i.parent_id
  WHERE i.team_id = 'team_ZOM'
    AND (i.assignee_id = 'usr_7fe31e7ec8199618'
      OR i.creator_id = 'usr_7fe31e7ec8199618')
    AND i.state_id IN ('Backlog', 'Todo', 'In Progress', 'Canceled')
),
pr AS (
  SELECT q.id, q.number AS no, q.title, coalesce(q.body, '') AS bd,
    coalesce(q.base_ref, '-') AS br, coalesce(q.head_ref, '-') AS hr,
    q.merged::text AS mg,
    to_char(q.merged_at::timestamptz, 'YYYY-MM-DD HH24:MI') AS md
  FROM github.github_pull_requests q
  JOIN github.github_repositories o ON o.id = q.repo_id
  WHERE o.name = 'match3d'
    AND q.number IN (393, 407, 412, 423, 431, 450, 460, 462)
),
t(g, r) AS (
  VALUES ('k_gas', 'gas ?can'),
    ('k_plate', 'solid color plate|egg on plate'),
    ('k_bagel', '\mbagels?\M'),
    ('k_maraca', 'maracas?'),
    ('k_helmet', 'motorcycle helmet'),
    ('k_abacus', 'abacus|protractor|hand ?saw')
),
s AS (
  SELECT CASE WHEN m.channel_id IN (SELECT id FROM vc) THEN 'sl_mem'
    ELSE 'sl_hid' END AS src, m.channel_id || ' ' || m.ts AS ref,
    to_char(m.created_at, 'MM-DD HH24:MI') || ' '
    || coalesce(substr(m.user_id, 10, 4), 'bot') AS d,
    regexp_replace(coalesce(m.text, ''), '\s+', ' ', 'g') AS tx
  FROM slack.slack_messages m
  WHERE m.created_at >= timestamptz '2025-07-01'
    AND m.created_at < timestamptz '2025-10-01 07:00+00'
)
SELECT 'a_control' AS sec, 'expect_1_brainstorm' AS k, count(*)::text AS v
FROM slack.slack_messages m
WHERE m.channel_id = 'C0880U9751A' AND m.ts = '1758300550.745699'
UNION ALL
SELECT 'b_lin', identifier,
  state_id || ' | pri=' || pri || ' | par=' || par || ' | asg=' || asg
  || ' | cr=' || cr || ' | dt=' || dt || ' | ' || title || ' | '
  || left(regexp_replace(ds, '\s+', ' ', 'g'), 140)
FROM li
UNION ALL
SELECT 'c_lcom', li.identifier || ' ' || c.id,
  to_char(c.created_at::timestamptz, 'YYYY-MM-DD') || ' '
  || coalesce(c.author_id, '-')
  || ' | ' || left(regexp_replace(coalesce(c.body, ''), '\s+', ' ', 'g'), 140)
FROM li JOIN linear.linear_comments c ON c.issue_id = li.id
UNION ALL
SELECT 'd_brain', m.ts,
  coalesce(substr(m.user_id, 10, 4), '-') || ' rc=' || m.reply_count
  || ' ru=' || m.reply_users_count || ' lr=' || coalesce(m.latest_reply, '-')
  || ' | ' || left(regexp_replace(coalesce(m.text, ''), '\s+', ' ', 'g'), 140)
FROM slack.slack_messages m
WHERE m.channel_id = 'C0880U9751A'
  AND (m.ts = '1758300550.745699' OR m.thread_ts_legacy = '1758300550.745699')
UNION ALL
SELECT 'e_pr', no::text,
  'mg=' || mg || ' br=' || br || ' md=' || coalesce(md, '-') || ' | '
  || title || ' | ' || left(regexp_replace(bd, '\s+', ' ', 'g'), 180)
FROM pr
UNION ALL
SELECT 'f_hit', t.g || ' ' || s.src || ' ' || s.ref,
  s.d || ' | ' || left(s.tx, 140)
FROM s JOIN t ON lower(s.tx) ~ t.r
ORDER BY 1, 2;
