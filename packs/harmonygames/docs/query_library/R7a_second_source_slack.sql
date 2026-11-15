WITH p0(sid, em, ud, sd) AS (
  VALUES ('{{PERSONA_SLACK_ID}}', lower('{{PERSONA_EMAIL}}'),
    timestamptz '{{UNIVERSE_DATE}}', timestamptz '{{SINCE}}')
),
p AS (
  SELECT coalesce(nullif(sid, ''), (SELECT u.id FROM slack.slack_users u
    WHERE lower(u.email) = p0.em LIMIT 1)) AS sid, ud, sd FROM p0
),
f(k, t, val, shp) AS (
  VALUES {{FACT_ROWS}}
),
ch AS (
  SELECT c.id, CASE WHEN c.members_json LIKE '%"' || p.sid || '"%'
    THEN 'member' WHEN NOT (c.is_private OR c.is_im OR c.is_mpim)
    THEN 'public_nonmember' ELSE 'hidden' END AS vis
  FROM slack.slack_channels c, p
),
h AS (
  SELECT f.k, ch.vis, m.channel_id || ' ' || m.ts AS ref,
    coalesce(m.thread_parent_id, m.id) AS th, m.created_at AS at,
    CASE WHEN m.created_at >= p.ud THEN 'late' WHEN m.created_at < p.sd
      THEN 'early' ELSE 'in' END AS win, f.val, f.shp,
    substring(q.x from '(?i)(.{0,60}(?:' || f.t || ').{0,80})') AS sn
  FROM slack.slack_messages m
  CROSS JOIN LATERAL (SELECT m.text || ' ' || m.attachments_json || ' '
    || m.files_json AS x) q
  JOIN f ON q.x ~* f.t JOIN ch ON ch.id = m.channel_id, p
),
g AS (
  SELECT h.*, coalesce(h.sn ~* h.val, false) AS agr
  FROM h
),
r AS (
  SELECT g.*, row_number() OVER (PARTITION BY g.k, g.vis, g.agr
    ORDER BY g.at DESC) AS rn
  FROM g
)
SELECT 'a_control' AS sec, 'CTRL ' || g.vis AS k,
  count(*) || ' hits expect_nonzero_on_member_or_query_is_wrong' AS v
FROM g WHERE g.k = 'CTRL' GROUP BY g.vis
UNION ALL
SELECT 'b_count', g.k || ' ' || g.vis || ' ' || g.win,
  'hits=' || count(*) || ' agree=' || count(*) FILTER (WHERE g.agr)
  || ' other=' || count(*) FILTER (WHERE NOT g.agr)
  || ' first=' || to_char(min(g.at), 'YYYY-MM-DD')
  || ' last=' || to_char(max(g.at), 'YYYY-MM-DD')
FROM g GROUP BY g.k, g.vis, g.win
UNION ALL
SELECT 'c_value', g.k || ' ' || g.vis || ' ' || lower(z.v[1]),
  count(*) || ' matches; first=' || to_char(min(g.at), 'YYYY-MM-DD')
  || ' last=' || to_char(max(g.at), 'YYYY-MM-DD')
FROM g CROSS JOIN LATERAL regexp_matches(g.sn, g.shp, 'gi') z(v)
GROUP BY g.k, g.vis, lower(z.v[1])
UNION ALL
SELECT CASE WHEN r.agr THEN 'd_agree_' ELSE 'e_other_' END || r.vis,
  r.k || ' ' || r.ref, to_char(r.at, 'YYYY-MM-DD HH24:MI') || ' ' || r.win
  || ' | ' || coalesce(r.sn, '-')
FROM r WHERE r.k <> 'CTRL' AND r.rn <= {{PER_FACT}}
UNION ALL
SELECT 'f_later', r.k || ' ' || r.ref, count(y.id) || ' later in thread; last: '
  || coalesce(left(max(to_char(y.created_at, 'YYYY-MM-DD HH24:MI') || ' '
  || y.text), 150), '-')
FROM r JOIN slack.slack_messages y ON (y.thread_parent_id = r.th
  OR y.id = r.th) AND y.created_at > r.at
  AND y.created_at < (SELECT ud FROM p)
WHERE r.k <> 'CTRL' AND r.rn <= {{PER_FACT}} AND r.vis <> 'hidden'
GROUP BY r.k, r.ref
ORDER BY 1, 2;
