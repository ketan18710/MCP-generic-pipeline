WITH w(u, r) AS (
  VALUES ('0002', 'at all'), ('0002', '\mput\M'), ('0002', '\mnew\M'),
    ('0002', 'i.ll'), ('0002', '\mthere\M'), ('0002', '\mmake\M'),
    ('0016', 'sparkly'), ('0016', '\mspark'), ('0016', 'swap the'),
    ('0016', 'zom-1'), ('0016', '\mzom-\d'), ('0016', 'flying in'),
    ('0038', '\mmonsters?\M'), ('0038', 'come in'), ('0038', 'when they'),
    ('0038', '\mspawn'), ('0026', '\mwave'), ('0026', 'horde'),
    ('0026', '\mtower'), ('0026', '\mradar'), ('0026', '\mpings?\M'),
    ('0026', '\malso\M'), ('0033', '\mflash'), ('0033', '\mbreak'),
    ('0033', 'overlay'), ('0033', '\mpops?\M'), ('0033', '\mscreen'),
    ('0005', 'july'), ('0005', '\mdrop'), ('0005', '\mlines?\M'),
    ('0005', '28th'), ('0005', '\mpause'), ('0005', '\msorted\M'),
    ('0005', '\mswap'), ('0005', 'finished'), ('0005', '\mchats?\M'),
    ('0005', '\mcards?\M'), ('0005', 'urgent'), ('0005', '\msync\M'),
    ('0005', '\mlock'), ('0005', 'breakdown'), ('0005', '\mcolou?r'),
    ('0005', '\mitems?\M'), ('0005', 'said no'), ('0005', 'on hold'),
    ('0005', '\mlater\M'), ('0005', 'waiting'), ('0005', 'made it'),
    ('0005', '\mlist\M'), ('0005', 'cancel'), ('0005', '\mfive\M'),
    ('0005', '\m5\M'), ('0005', '\mopen\M'), ('0005', 'not doing'),
    ('0009', 'cereal'), ('0009', '\mout\M'), ('0009', '\mno\M'),
    ('0009', '\mflat\M'), ('0009', '\mstar'), ('0012', '\mper day')
),
m AS (
  SELECT substr(user_id, 10, 4) AS u, lower(coalesce(text, '')) AS tx
  FROM slack.slack_messages
  WHERE user_id ~ '^EMPLOYEE_00(16|02|33|38|05|09|12|26)_SLACK_ID$'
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
