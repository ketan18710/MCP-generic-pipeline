WITH p(em, mb, ud, sd) AS (
  VALUES (lower('{{PERSONA_EMAIL}}'),
    lower('{{PERSONA_MAILBOX}}'),
    timestamptz '{{UNIVERSE_DATE}}', timestamptz '{{SINCE}}')
),
f(k, t, val, shp) AS (
  VALUES {{FACT_ROWS}}
),
m AS (
  SELECT coalesce(nullif(split_part(g.id, '/', 2), ''), g.id) AS mid,
    min(g.date) AS at,
    count(DISTINCT g.user_email) AS boxes,
    bool_or(lower(g.user_email) IN (p.em, p.mb)) AS vis,
    min(g.thread_id) FILTER (WHERE lower(g.user_email) IN (p.em, p.mb))
      AS th,
    min(coalesce(g.subject, '') || ' | ' || regexp_replace(coalesce(
      g.body_text, ''), '\nOn [^\n]*wrote:.*$|(\n>[^\n]*)+', ' ', 'g')
      || ' | ' || coalesce((SELECT string_agg(a.filename, ' ')
        FROM gmail.gmail_attachments a WHERE a.message_id = g.id), ''))
      AS x
  FROM gmail.gmail_messages g, p
  GROUP BY 1
),
g AS (
  SELECT f.k, CASE WHEN m.vis THEN 'visible' ELSE 'hidden' END AS vis,
    m.mid, m.boxes, m.th, m.at, f.shp,
    CASE WHEN m.at >= p.ud THEN 'late' WHEN m.at < p.sd THEN 'early'
      ELSE 'in' END AS win,
    substring(m.x from '(?i)(.{0,60}(?:' || f.t || ').{0,80})') AS sn,
    f.val
  FROM m JOIN f ON m.x ~* f.t, p
),
r AS (
  SELECT g.*, coalesce(g.sn ~* g.val, false) AS agr,
    row_number() OVER (PARTITION BY g.k, g.vis,
      coalesce(g.sn ~* g.val, false) ORDER BY g.at DESC) AS rn
  FROM g
)
SELECT 'a_control' AS sec, 'CTRL ' || r.vis AS k,
  count(*) || ' messages expect_nonzero_on_visible_or_query_is_wrong' AS v
FROM r WHERE r.k = 'CTRL' GROUP BY r.vis
UNION ALL
SELECT 'b_count', r.k || ' ' || r.vis || ' ' || r.win,
  'msgs=' || count(*) || ' agree=' || count(*) FILTER (WHERE r.agr)
  || ' other=' || count(*) FILTER (WHERE NOT r.agr)
  || ' first=' || to_char(min(r.at), 'YYYY-MM-DD')
  || ' last=' || to_char(max(r.at), 'YYYY-MM-DD')
FROM r GROUP BY r.k, r.vis, r.win
UNION ALL
SELECT 'c_value', r.k || ' ' || r.vis || ' ' || lower(z.v[1]),
  count(*) || ' matches; first=' || to_char(min(r.at), 'YYYY-MM-DD')
  || ' last=' || to_char(max(r.at), 'YYYY-MM-DD')
FROM r CROSS JOIN LATERAL regexp_matches(r.sn, r.shp, 'gi') z(v)
GROUP BY r.k, r.vis, lower(z.v[1])
UNION ALL
SELECT CASE WHEN r.agr THEN 'd_agree_' ELSE 'e_other_' END || r.vis,
  r.k || ' ' || left(r.mid, 50), to_char(r.at, 'YYYY-MM-DD HH24:MI')
  || ' ' || r.win || ' boxes=' || r.boxes || ' | ' || coalesce(r.sn, '-')
FROM r WHERE r.k <> 'CTRL' AND r.rn <= {{PER_FACT}}
UNION ALL
SELECT 'f_later', r.k || ' ' || left(r.mid, 50), count(y.id)
  || ' later in the thread; last: ' || coalesce(left(max(to_char(y.date,
  'YYYY-MM-DD') || ' ' || coalesce(y.subject, '') || ' / '
  || coalesce(y.snippet, '')), 150), '-')
FROM r JOIN gmail.gmail_messages y ON y.thread_id = r.th AND y.date > r.at
WHERE r.k <> 'CTRL' AND r.rn <= {{PER_FACT}} AND r.vis = 'visible'
GROUP BY r.k, r.mid
ORDER BY 1, 2;
