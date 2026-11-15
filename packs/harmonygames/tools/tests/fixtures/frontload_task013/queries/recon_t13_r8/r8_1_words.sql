WITH w(u, r) AS (
  VALUES ('0005', '\macid'), ('0005', '\mlevels?\M'), ('0005', 'go(es)? out'),
    ('0005', '\monly\M'), ('0005', '\mroom\M'), ('0005', '\mthough\M'),
    ('0005', 'more than'), ('0005', '\mpick'), ('0005', 'need first'),
    ('0005', '\mslips?\M'), ('0005', '\meach\M'), ('0005', '\monce\M'),
    ('0005', '\mwrote\M'), ('0005', '\mwhich\M'), ('0005', '\mstill\M'),
    ('0005', '\mfirst\M'), ('0005', '\mnew thing'), ('0005', '\mmarcus\M'),
    ('0005', '\mhe wrote|his own'), ('0005', '\mcolors?\M'),
    ('0002', '\mtiles?\M'), ('0002', 'on the'), ('0016', '\meither\M'),
    ('0016', '\mcereal'), ('0038', '\mground\M'), ('0038', '\mburst'),
    ('0038', '\mextra effect'), ('0009', '\mthe one\M'), ('0012', '\malso\M')
),
m AS (
  SELECT substr(user_id, 10, 4) AS u, lower(coalesce(text, '')) AS tx
  FROM slack.slack_messages
  WHERE user_id ~ '^EMPLOYEE_00(16|02|38|05|09|12)_SLACK_ID$'
    AND created_at >= timestamptz '2024-10-01 07:00+00'
    AND created_at < timestamptz '2025-10-01 07:00+00'
)
SELECT 'a_control' AS sec, 'msgs_365d ' || u AS k, count(*)::text AS v
FROM m GROUP BY u
UNION ALL
SELECT 'b_word', w.u || ' ' || w.r,
  (SELECT count(*) FROM m WHERE m.u = w.u AND m.tx ~ w.r)::text
FROM w
ORDER BY 1, 2;
