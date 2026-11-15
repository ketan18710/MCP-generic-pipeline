WITH a(sid) AS (VALUES ('{{PERSONA_SLACK_ID}}'))
SELECT 'a_control' AS sec,
       '{{CTRL_CHANNEL_NAME}} channel exists' AS k,
       'found=' || count(*)::text ||
       ' expect_1_or_slack_ids_are_wrong' AS v
FROM slack.slack_channels c
WHERE c.name = '{{CTRL_CHANNEL_NAME}}'
UNION ALL
SELECT 'b_persona' AS sec,
       'persona slack id resolves' AS k,
       coalesce(max(u.id), 'NOT_FOUND') ||
       ' expect_an_id_or_fix_the_binding' AS v
FROM slack.slack_users u
WHERE u.id = (SELECT sid FROM a)
UNION ALL
SELECT 'c_channels' AS sec,
       'slack channels' AS k,
       'total=' || count(*)::text ||
       ' real=' || count(*) FILTER (
           WHERE c.is_channel AND NOT c.is_im AND NOT c.is_mpim)::text ||
       ' persona_member=' || count(*) FILTER (
           WHERE c.members_json ILIKE
                 '%' || (SELECT sid FROM a) || '%')::text ||
       ' archived=' || count(*) FILTER (WHERE c.is_archived)::text ||
       ' has_purpose=' || count(*) FILTER (
           WHERE coalesce(c.purpose, '') <> '')::text AS v
FROM slack.slack_channels c
UNION ALL
SELECT 'd_repos' AS sec,
       'github repositories' AS k,
       'total=' || count(*)::text ||
       ' archived=' || count(*) FILTER (WHERE r.archived)::text ||
       ' forks=' || count(*) FILTER (WHERE r.fork)::text ||
       ' has_desc=' || count(*) FILTER (
           WHERE coalesce(r.description, '') <> '')::text ||
       ' with_commits=' || count(*) FILTER (
           WHERE EXISTS (SELECT 1 FROM github.github_commits gc
                          WHERE gc.repo_id = r.id))::text AS v
FROM github.github_repositories r
UNION ALL
SELECT 'e_other' AS sec, k, v FROM (
  SELECT 'linear projects' AS k,
         'total=' || count(*)::text ||
         ' archived=' || count(*) FILTER (WHERE p.is_archived)::text AS v
  FROM linear.linear_projects p
  UNION ALL
  SELECT 'trello boards' AS k,
         'total=' || count(*)::text ||
         ' closed=' || count(*) FILTER (WHERE b.closed)::text AS v
  FROM trello.trello_boards b
  UNION ALL
  SELECT 'trello lists' AS k,
         'total=' || count(*)::text ||
         ' closed=' || count(*) FILTER (WHERE l.closed)::text AS v
  FROM trello.trello_lists l
  UNION ALL
  SELECT 'drive folders' AS k,
         'total=' || count(*)::text AS v
  FROM gdrive.drive_files f
  WHERE f.mime_type ILIKE '%folder%'
    AND coalesce(f.trashed, false) = false
) s
UNION ALL
SELECT 'f_chansize' AS sec,
       'msgs ' || b.bucket AS k,
       'channels=' || count(*)::text AS v
FROM (
  SELECT c.id,
         CASE WHEN n.msgs = 0 THEN 'a_zero'
              WHEN n.msgs < 50 THEN 'b_under50'
              WHEN n.msgs < 200 THEN 'c_50to200'
              WHEN n.msgs < 700 THEN 'd_200to700'
              ELSE 'e_over700' END AS bucket
  FROM slack.slack_channels c
  JOIN LATERAL (
    SELECT count(*) AS msgs FROM slack.slack_messages m
     WHERE m.channel_id = c.id
  ) n ON true
  WHERE c.is_channel AND NOT c.is_im AND NOT c.is_mpim
    AND c.members_json ILIKE '%' || (SELECT sid FROM a) || '%'
) b
GROUP BY b.bucket
ORDER BY 1, 2;
