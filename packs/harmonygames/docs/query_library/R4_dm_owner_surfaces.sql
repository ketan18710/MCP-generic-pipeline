WITH p0(sid, em, ud, sd) AS (
  VALUES ('{{PERSONA_SLACK_ID}}', lower('{{PERSONA_EMAIL}}'),
    timestamptz '{{UNIVERSE_DATE}}', {{SINCE_DAYS}})
),
p AS (
  SELECT coalesce(nullif(sid, ''), (SELECT u.id FROM slack.slack_users u
    WHERE lower(u.email) = p0.em LIMIT 1)) AS sid, em, ud, sd FROM p0
),
d AS (
  SELECT c.id, c.is_mpim, c.num_members,
    (SELECT string_agg(t, ',') FROM (SELECT btrim(x, ' "') AS t
      FROM regexp_split_to_table(btrim(c.members_json, '[] '), ',') x) q
     WHERE t <> p.sid) AS others
  FROM slack.slack_channels c, p
  WHERE (c.is_im OR c.is_mpim) AND c.members_json LIKE '%"' || p.sid || '"%'
),
s AS (
  SELECT d.id, d.is_mpim, d.num_members, d.others, count(m.id) AS n,
    count(m.id) FILTER (
      WHERE m.created_at >= p.ud - make_interval(days => p.sd)) AS rec,
    count(m.id) FILTER (WHERE m.thread_parent_id IS NOT NULL) AS thr,
    count(m.id) FILTER (WHERE m.user_id = p.sid) AS mine,
    max(m.created_at) AS last_at
  FROM d LEFT JOIN slack.slack_messages m ON m.channel_id = d.id
    AND m.created_at < (SELECT ud FROM p), p
  GROUP BY d.id, d.is_mpim, d.num_members, d.others
),
o AS (
  SELECT s.*, u.real_name, lower(u.email) AS ue, u.deleted
  FROM s LEFT JOIN slack.slack_users u ON u.id = s.others AND NOT s.is_mpim
)
SELECT 'a_control' AS sec, 'dm_and_group_dm_channels' AS k,
  count(*) || ' expect_nonzero_or_query_is_wrong' AS v
FROM d
UNION ALL
(SELECT 'b_im', coalesce(o.real_name, o.others) || ' ' || o.id,
  'n=' || o.n || ' recent=' || o.rec || ' persona=' || o.mine
  || ' thread_replies=' || o.thr
  || ' last=' || coalesce(to_char(o.last_at, 'YYYY-MM-DD'), '-')
  || ' deleted=' || coalesce(o.deleted::text, '-')
  || ' linear_open=' || (SELECT count(*) FROM linear.linear_issues i
    JOIN linear.linear_users l ON l.id = i.assignee_id
    WHERE lower(l.email) = o.ue AND coalesce(i.completed_at, '') = ''
      AND coalesce(i.canceled_at, '') = '')
  || ' gh_prs=' || (SELECT count(*) FROM github.github_pull_requests r
    JOIN github.github_users g ON g.login = r.author_login
    WHERE lower(g.email) = o.ue)
  || ' drive_shared_with_persona=' || (SELECT count(*)
    FROM gdrive.drive_files f WHERE lower(f.owner_email) = o.ue
      AND f.shared_with_emails_json ILIKE '%"' || (SELECT em FROM p) || '"%')
  || ' gcal_shared=' || (SELECT count(*) FROM gcal.gcal_events e
    WHERE lower(e.organizer_email) = o.ue
      AND e.attendees_json ILIKE '%"' || (SELECT em FROM p) || '"%')
FROM o WHERE NOT o.is_mpim AND o.n > 0
ORDER BY o.rec DESC, o.n DESC LIMIT {{LIMIT}})
UNION ALL
(SELECT 'c_mpim', o.id || ' members=' || o.num_members,
  'n=' || o.n || ' recent=' || o.rec || ' persona=' || o.mine
  || ' last=' || coalesce(to_char(o.last_at, 'YYYY-MM-DD'), '-')
  || ' | ' || left(o.others, 120)
FROM o WHERE o.is_mpim AND o.n > 0
ORDER BY o.rec DESC, o.n DESC LIMIT {{LIMIT}})
ORDER BY 1, 2;
