WITH people(u) AS (VALUES {{PEOPLE}}),
mem AS (
  SELECT c.id, c.name, CASE WHEN c.is_im THEN 'im' WHEN c.is_mpim THEN 'mpim'
    WHEN c.is_private THEN 'private' ELSE 'public' END AS kind
  FROM slack.slack_channels c
  WHERE c.members_json LIKE '%"{{PERSONA_SLACK_ID}}"%'
),
y AS (
  SELECT m.id, m.ts::numeric AS ts, m.channel_id AS ch, m.user_id AS u,
    m.text AS tx, m.thread_parent_id AS par, m.reply_count AS rc
  FROM slack.slack_messages m JOIN mem ON mem.id = m.channel_id
  WHERE m.ts::numeric > extract(epoch FROM timestamptz '{{CLOCK}}') - 365 * 86400
    AND m.ts::numeric <= extract(epoch FROM timestamptz '{{CLOCK}}')
),
w AS (
  SELECT * FROM y
  WHERE y.ts >= extract(epoch FROM timestamptz '{{WINDOW_START}}')
)
SELECT 'a_container' AS sec, mem.kind || ' ' || mem.id || ' ' || coalesce(mem.name, '') AS k,
  'window msgs=' || count(w.id) || ' roots=' || count(w.id) FILTER (WHERE w.par IS NULL)
  || ' threaded_roots=' || count(w.id) FILTER (WHERE w.par IS NULL AND w.rc > 0)
  || ' pages_at_100=' || ceil(count(w.id) / 100.0)::int AS v
FROM mem LEFT JOIN w ON w.ch = mem.id
GROUP BY mem.kind, mem.id, mem.name
UNION ALL
SELECT 'b_hours', p.u, string_agg(h.hr || ':' || h.n, ' ' ORDER BY h.hr)
FROM people p JOIN (
  SELECT y.u, extract(hour FROM to_timestamp(y.ts::double precision) AT TIME ZONE 'UTC')::int AS hr,
    count(*) AS n
  FROM y GROUP BY 1, 2
) h ON h.u = p.u
GROUP BY p.u
UNION ALL
SELECT 'c_length', y.u, 'n=' || count(*) || ' p50=' ||
  percentile_cont(0.5) WITHIN GROUP (ORDER BY length(y.tx))::int || ' p90=' ||
  percentile_cont(0.9) WITHIN GROUP (ORDER BY length(y.tx))::int
FROM y JOIN people p ON p.u = y.u
GROUP BY y.u
UNION ALL
SELECT 'd_sample', s.u || ' ' || s.ts, left(s.tx, 200)
FROM (
  SELECT y.*, row_number() OVER (PARTITION BY y.u ORDER BY y.ts DESC) AS rn
  FROM y JOIN people p ON p.u = y.u
  WHERE length(y.tx) BETWEEN 20 AND 400
) s
WHERE s.rn <= 12
ORDER BY 1, 2
