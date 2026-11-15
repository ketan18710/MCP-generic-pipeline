WITH p0(sid, em, ud, od, cre) AS (
  VALUES ('{{PERSONA_SLACK_ID}}', lower('{{PERSONA_EMAIL}}'),
    timestamptz '{{UNIVERSE_DATE}}', {{OLD_DAYS}},
    '{{CLOSE_RE}}')
),
p AS (
  SELECT coalesce(nullif(sid, ''), (SELECT u.id FROM slack.slack_users u
    WHERE lower(u.email) = p0.em LIMIT 1)) AS sid, ud, od, cre FROM p0
),
ch AS (
  SELECT c.id, c.name FROM slack.slack_channels c, p
  WHERE c.members_json LIKE '%"' || p.sid || '"%'
    AND NOT c.is_im AND NOT c.is_archived
    AND (c.name ~* '{{CHANNEL_RE}}' OR c.id IN ({{CHANNEL_IDS_QUOTED}}))
),
r AS (
  SELECT m.id, m.channel_id, m.created_at, m.text
  FROM slack.slack_messages m JOIN ch ON ch.id = m.channel_id, p
  WHERE m.thread_parent_id IS NULL AND m.reply_count >= 2
    AND m.created_at < p.ud - make_interval(days => p.od)
),
x AS (
  SELECT r.id, count(*) AS n, max(y.created_at) AS last_at,
    min(y.created_at) FILTER (WHERE y.text ~* p.cre) AS cl,
    string_agg(y.text, ' ') AS rtx
  FROM r JOIN slack.slack_messages y ON y.thread_parent_id = r.id, p
  WHERE y.created_at < p.ud
  GROUP BY r.id
),
z AS (
  SELECT r.*, x.n, x.last_at, x.cl, r.text || ' ' || x.rtx AS all_tx,
    (SELECT count(*) FROM slack.slack_messages y
     WHERE y.thread_parent_id = r.id AND y.created_at > x.cl
       AND y.created_at < (SELECT ud FROM p)) AS aft,
    (SELECT count(*) FROM slack.slack_messages w
     WHERE w.channel_id = r.channel_id AND w.thread_parent_id IS NULL
       AND w.created_at > r.created_at
       AND w.created_at < (SELECT ud FROM p)) AS newer
  FROM r JOIN x ON x.id = r.id
),
k AS (
  SELECT * FROM z
  WHERE z.aft > 0 OR z.last_at > z.created_at + interval '14 days'
)
SELECT 'a_control' AS sec, 'channels_in_scope' AS k,
  count(*) || ' expect_nonzero_or_query_is_wrong' AS v
FROM ch
UNION ALL
SELECT 'b_channel', ch.name || ' ' || ch.id,
  count(z.id) || ' old roots; ' || count(z.id) FILTER (WHERE z.aft > 0)
  || ' with replies after a closing reply; ' || count(z.id) FILTER (
    WHERE z.last_at > z.created_at + interval '14 days')
  || ' answered 14d+ after the root; max newer roots='
  || coalesce(max(z.newer), 0)
FROM ch LEFT JOIN z ON z.channel_id = ch.id
GROUP BY ch.name, ch.id
UNION ALL
(SELECT 'c_root', ch.name || ' ' || k.id,
  'root=' || to_char(k.created_at, 'YYYY-MM-DD')
  || ' close=' || coalesce(to_char(k.cl, 'YYYY-MM-DD'), '-')
  || ' last=' || to_char(k.last_at, 'YYYY-MM-DD')
  || ' n=' || k.n || ' after_close=' || k.aft
  || ' newer_roots=' || k.newer || ' | ' || left(k.text, 140)
FROM k JOIN ch ON ch.id = k.channel_id
ORDER BY k.aft DESC, k.last_at DESC LIMIT {{LIMIT}})
UNION ALL
(SELECT 'd_late_reply', k.id || ' ' || y.ts,
  to_char(y.created_at, 'YYYY-MM-DD HH24:MI') || ' '
  || coalesce(y.user_id, '-') || ' | ' || left(y.text, 160)
FROM k JOIN slack.slack_messages y ON y.thread_parent_id = k.id
WHERE k.aft > 0 AND y.created_at > k.cl
  AND y.created_at < (SELECT ud FROM p)
ORDER BY k.aft DESC, y.created_at LIMIT {{LIMIT}})
UNION ALL
(SELECT 'e_ref_linear', k.id || ' ' || i.identifier,
  coalesce(s.name, '-') || ' completed='
  || coalesce(left(i.completed_at, 10), '-') || ' canceled='
  || coalesce(left(i.canceled_at, 10), '-') || ' updated='
  || left(i.updated_at, 10)
FROM k CROSS JOIN LATERAL regexp_matches(k.all_tx,
  '\m([A-Z]{2,6}-[0-9]{1,5})\M', 'g') q(v)
JOIN linear.linear_issues i ON i.identifier = q.v[1]
LEFT JOIN linear.linear_workflow_states s ON s.id = i.state_id
LIMIT {{LIMIT}})
UNION ALL
(SELECT 'e_ref_pr', k.id || ' ' || q.v[1] || '#' || q.v[2],
  coalesce(pr.state, '-') || ' merged=' || coalesce(pr.merged::text, '-')
  || ' updated=' || to_char(pr.updated_at, 'YYYY-MM-DD')
FROM k CROSS JOIN LATERAL regexp_matches(k.all_tx,
  '([A-Za-z0-9_.-]+)/pull/([0-9]+)', 'g') q(v)
JOIN github.github_repositories g ON g.name = q.v[1]
JOIN github.github_pull_requests pr ON pr.repo_id = g.id
  AND pr.number = q.v[2]::int
LIMIT {{LIMIT}})
ORDER BY 1, 2;
