WITH w(u, r) AS (
  VALUES ('0016', '\mrevive'), ('0016', '\mheart'), ('0016', 'enrage'),
    ('0016', '\mskull'), ('0016', 'trophy'), ('0016', 'lockbox'),
    ('0016', '\mstreak'), ('0016', 'wax seal'), ('0016', 'finale'),
    ('0016', '\mfreeze'), ('0016', 'crystal'), ('0016', 'treasure'),
    ('0016', 'signed off'), ('0016', 'for now'), ('0016', 'later batch'),
    ('0016', '\mdolls?\M'), ('0016', 'proportion'), ('0016', 'can wait'),
    ('0016', 'purple'), ('0016', 'what if'), ('0016', 'up here'),
    ('0016', 'instead'), ('0016', 'could use'), ('0016', 'pops? open'),
    ('0016', '\mbtw\M'), ('0016', '\mskip'), ('0016', '\mscrap'),
    ('0038', 'hazard'), ('0038', 'puddle'), ('0038', '\macid'),
    ('0038', '\mshield'), ('0038', '\mvisor'), ('0038', '\memote'),
    ('0038', 'radial'), ('0038', '\mhorde'), ('0038', 'beacon'),
    ('0038', '\mradar'), ('0038', 'doable'), ('0038', 'one more'),
    ('0038', '\mzemin'), ('0038', '\mefekt'), ('0038', '\myerine'),
    ('0038', '\mkullan'), ('0038', 'bu arada'), ('0038', 'mystery'),
    ('0038', '\mcrate'), ('0038', '\mtile'), ('0038', '\mbtw\M')
),
m AS (
  SELECT substr(user_id, 10, 4) AS u, lower(coalesce(text, '')) AS tx
  FROM slack.slack_messages
  WHERE user_id IN ('EMPLOYEE_0016_SLACK_ID', 'EMPLOYEE_0038_SLACK_ID')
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
