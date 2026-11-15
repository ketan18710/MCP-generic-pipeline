WITH w(u, r) AS (
  VALUES ('0016', 'level complete'), ('0016', '3 stars?'),
    ('0016', '\mitems\M'),
    ('0016', 'holding'), ('0016', 'saw the'), ('0016', '\mbusy\M'),
    ('0016', 'keep these'), ('0002', '\mgreen\M'), ('0002', '\mvfx\M'),
    ('0002', '\macid'), ('0002', '\mlevels?\M'), ('0002', 'goes there'),
    ('0002', 'will ask'), ('0002', '\mfirst\M'), ('0002', 'for now'),
    ('0002', 'can you take'), ('0033', '\mshield'), ('0033', '\mgood\M'),
    ('0033', 'testing'), ('0033', 'when it.s'), ('0033', 'can do'),
    ('0038', '\mgreen\M'), ('0038', '\mpings?\M'), ('0038', 'next wave'),
    ('0038', 'nothing big'), ('0038', '\mlook\M'), ('0005', 'devam'),
    ('0005', 'ekran'), ('0005', 'alt.n'), ('0005', 'since then'),
    ('0005', 'everything else'), ('0005', 'even if'), ('0005', 'done or'),
    ('0009', 'banner'), ('0009', 'level complete'), ('0009', 'do it'),
    ('0009', 'still open'), ('0009', 'tickets?'), ('0012', '\mdaily\M'),
    ('0012', '\mstamp'), ('0026', '\mhey\M'), ('0026', '\mgave\M'),
    ('0026', 'you gave')
),
m AS (
  SELECT substr(user_id, 10, 4) AS u, lower(coalesce(text, '')) AS tx
  FROM slack.slack_messages
  WHERE user_id ~ '^EMPLOYEE_00(16|02|33|38|05|09|12|26)_SLACK_ID$'
    AND created_at >= timestamptz '2024-10-01 07:00+00'
    AND created_at < timestamptz '2025-10-01 07:00+00'
),
t(g, r) AS (
  VALUES ('n1', 'radar.?tower'), ('n2', 'wave.?siren'), ('n3', 'horde.?siren')
),
x AS (
  SELECT 'sl' AS src, s.channel_id || ' ' || s.ts AS ref,
    lower(coalesce(s.text, '')) AS tx FROM slack.slack_messages s
  WHERE s.created_at < timestamptz '2025-10-01 07:00+00'
    AND s.text ~* '(radar|siren)'
  UNION ALL
  SELECT 'li', i.identifier, lower(i.title || ' ' || coalesce(i.description,
    '')) FROM linear.linear_issues i
  WHERE i.title ~* '(radar|siren)' OR i.description ~* '(radar|siren)'
  UNION ALL
  SELECT 'gh', q.number::text, lower(coalesce(q.title, '') || ' '
    || coalesce(q.body, '')) FROM github.github_pull_requests q
  WHERE q.title ~* '(radar|siren)' OR q.body ~* '(radar|siren)'
)
SELECT 'a_control' AS sec, 'msgs_365d ' || u AS k, count(*)::text AS v
FROM m GROUP BY u
UNION ALL
SELECT 'b_word', w.u || ' ' || w.r,
  (SELECT count(*) FROM m WHERE m.u = w.u AND m.tx ~ w.r)::text
FROM w
UNION ALL
SELECT 'c_sil', t.g || ' ' || t.r || ' ' || x.src, x.ref
FROM t JOIN x ON x.tx ~ t.r
UNION ALL
SELECT 'c_sil_n', t.g || ' ' || t.r,
  (SELECT count(*) FROM x WHERE x.tx ~ t.r)::text
FROM t
ORDER BY 1, 2;
