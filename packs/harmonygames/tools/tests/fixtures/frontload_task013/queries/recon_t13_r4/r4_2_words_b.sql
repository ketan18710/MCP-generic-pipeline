WITH w(u, r) AS (
  VALUES ('0005', 'locking'), ('0005', 'breakdown'), ('0005', 'double book'),
    ('0005', 'on hold'), ('0005', 'ruled out'), ('0005', 'swapped'),
    ('0005', 'maracas'), ('0005', 'helmet'), ('0005', '\msprint'),
    ('0005', '\mkuzum'), ('0005', 'bo.ver'), ('0005', 'gerek kalmad'),
    ('0005', '\mchats?\M'), ('0005', 'threads'), ('0005', 'urgent'),
    ('0005', 'capacity'), ('0005', 'already done'), ('0005', '\mthanks'),
    ('0002', '\myah\M'), ('0002', 'wait on'), ('0002', '\mhud\M'),
    ('0002', 'paused'), ('0002', 'shader'), ('0002', 'this week'),
    ('0002', 'take this'), ('0002', 'tomorrow'), ('0002', '\mswamped'),
    ('0033', 'sketch'), ('0033', 'options'), ('0033', '\marmou?r'),
    ('0033', 'pieces'), ('0033', 'picked'), ('0033', '\mbtw\M'),
    ('0033', 'will try'), ('0033', 'reward grid'), ('0033', 'pass the'),
    ('0012', 'takvim'), ('0012', 'm.h.r'), ('0012', '\mikon'),
    ('0012', 'beklet'), ('0012', 'ba.la'), ('0012', '.imdilik'),
    ('0012', '\mui\M'), ('0026', 'devret'), ('0026', 'sonraya'),
    ('0026', 'b.rak'), ('0026', '\mhook'), ('0026', 'laz.m'),
    ('0026', '\m.nce\M'), ('0009', 'tamamd.r'), ('0009', 'anlad.m'),
    ('0009', '\molur\M'), ('0009', 'acele'), ('0009', 'not ald'),
    ('0009', '\mokey'), ('0009', 'bekleriz'), ('0009', 'cereal'),
    ('0009', 'cardboard'), ('0009', '\mlets\M'), ('0009', '\mleave')
),
m AS (
  SELECT substr(user_id, 10, 4) AS u, lower(coalesce(text, '')) AS tx
  FROM slack.slack_messages
  WHERE user_id ~ '^EMPLOYEE_00(05|02|33|12|26|09)_SLACK_ID$'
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
