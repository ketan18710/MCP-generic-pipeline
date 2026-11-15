WITH w(u, r) AS (
  VALUES ('0016', '\mlets\M'), ('0016', 'milestone'), ('0016', '\mmix\M'),
    ('0016', 'big fight'), ('0016', 'thoughts'), ('0016', 'up top'),
    ('0016', 'last wave'), ('0016', '\mseal'), ('0016', 'need it'),
    ('0016', 'confetti'), ('0016', 'gold coin'), ('0016', 'popup'),
    ('0033', 'cracked'), ('0033', '\mglass'), ('0033', '\mlayer'),
    ('0033', '\mliked\M'), ('0033', '\mclean'), ('0033', 'calendar'),
    ('0033', '\mmenu'), ('0038', 'ye.il'), ('0038', '\mflash'),
    ('0038', 'screen'), ('0038', '\mpops?\M'), ('0038', 'team chat'),
    ('0002', '\mhold\M'), ('0002', 'thoughts'), ('0002', 'not this week'),
    ('0002', 'can you take'), ('0002', '\mhud\M'), ('0002', '\mtry it'),
    ('0005', '\mtouch'), ('0005', 'update'), ('0005', 'waiting'),
    ('0005', 'said no'), ('0005', 'take it off'), ('0005', 'who made'),
    ('0005', '\mfirst\M'), ('0005', 'second'), ('0005', '\mthird'),
    ('0005', '\msync'), ('0005', '\mlinear'), ('0005', '\mpaused?\M'),
    ('0026', 'elimdeki'), ('0026', '\m.eyi\M'), ('0026', '\mbitir'),
    ('0009', '\mkuzum'), ('0009', 'sa.ol'), ('0009', 'te.ekk'),
    ('0009', 'listeden'), ('0009', '\mgone\M'), ('0009', 'too close'),
    ('0009', 'wants the')
),
m AS (
  SELECT substr(user_id, 10, 4) AS u, lower(coalesce(text, '')) AS tx
  FROM slack.slack_messages
  WHERE user_id ~ '^EMPLOYEE_00(16|33|38|02|05|26|09)_SLACK_ID$'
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
