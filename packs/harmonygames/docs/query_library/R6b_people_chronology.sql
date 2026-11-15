WITH q(k, sid, em, fn, ln) AS (
  VALUES {{PEOPLE_ROWS}}
),
s AS (
  SELECT q.k, m.created_at AS at, m.text
  FROM q JOIN slack.slack_messages m ON m.user_id = q.sid
),
o AS (
  SELECT q.k, m.created_at AS at, m.text, 'slack' AS src
  FROM q JOIN slack.slack_messages m ON (m.text LIKE '%<@' || q.sid || '>%'
    OR m.text ~* ('\m' || q.fn || ' ' || q.ln || '\M'))
    AND m.user_id IS DISTINCT FROM q.sid
  UNION ALL
  SELECT q.k, g.date, coalesce(g.subject, '') || ' | '
    || coalesce(g.body_text, ''), 'gmail'
  FROM q JOIN gmail.gmail_messages g
    ON g.body_text ~* ('\m' || q.fn || ' ' || q.ln || '\M')
    AND lower(g.from_email) <> q.em
)
SELECT 'a_control' AS sec, q.k AS k,
  count(s.k) || ' own slack msgs expect_nonzero_or_query_is_wrong' AS v
FROM q LEFT JOIN s ON s.k = q.k GROUP BY q.k
UNION ALL
SELECT 'b_slack_span', s.k, count(*) || ' msgs; first='
  || to_char(min(s.at), 'YYYY-MM-DD') || ' last='
  || to_char(max(s.at), 'YYYY-MM-DD') || ' pre_2025-10-01='
  || count(*) FILTER (WHERE s.at < '2025-10-01') || ' to_2026-02-14='
  || count(*) FILTER (WHERE s.at >= '2025-10-01' AND s.at < '2026-02-14')
  || ' after_2026-02-14=' || count(*) FILTER (WHERE s.at >= '2026-02-14')
FROM s GROUP BY s.k
UNION ALL
SELECT 'c_hours_utc', h.k, string_agg(h.hr || ':' || h.n, ' ' ORDER BY h.hr)
FROM (SELECT s.k, extract(hour FROM s.at)::int AS hr, count(*) AS n
  FROM s GROUP BY 1, 2) h
GROUP BY h.k
UNION ALL
SELECT 'c_weekday_utc', h.k, string_agg(h.d || ':' || h.n, ' ' ORDER BY h.d)
FROM (SELECT s.k, extract(isodow FROM s.at)::int AS d, count(*) AS n
  FROM s GROUP BY 1, 2) h
GROUP BY h.k
UNION ALL
SELECT 'c_mail_hours_utc', q.k, string_agg(h.hr || ':' || h.n, ' '
  ORDER BY h.hr)
FROM q JOIN (SELECT lower(g.from_email) AS em, extract(hour FROM g.date)::int
  AS hr, count(DISTINCT split_part(g.id, '/', 2)) AS n
  FROM gmail.gmail_messages g GROUP BY 1, 2) h ON h.em = q.em
GROUP BY q.k
UNION ALL
SELECT 'd_first_mention', o.k || ' ' || o.src, count(*) || ' mentions; first='
  || to_char(min(o.at), 'YYYY-MM-DD HH24:MI')
FROM o GROUP BY o.k, o.src
UNION ALL
(SELECT 'e_depart_words', x.k || ' ' || x.src || ' '
  || to_char(x.at, 'YYYY-MM-DD'), left(x.text, 160)
FROM (SELECT k, at, text, 'own' AS src FROM s UNION ALL
  SELECT k, at, text, src FROM o) x
WHERE x.text ~*
  '{{DEPART_RE}}'
  AND x.at >= timestamptz '{{UNIVERSE_DATE}}' - interval '150 days'
ORDER BY x.at DESC LIMIT {{LIMIT}})
ORDER BY 1, 2;
