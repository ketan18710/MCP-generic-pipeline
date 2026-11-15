WITH w(u, r) AS (
  VALUES ('0005', 'the july'), ('0005', '\mspecs?\M'), ('0005', 'one''s'),
    ('0005', '\mfinished'), ('0005', '\mdropped'), ('0005', 'new thing'),
    ('0005', 'still waiting'), ('0005', '\mthen\M'), ('0005', 'july 28'),
    ('0005', 'his lines'), ('0005', 'by item'), ('0005', 'not colou?r'),
    ('0005', 'made it into'), ('0005', '\mmain\M'), ('0005', 'since his'),
    ('0005', 'the rest'), ('0005', 'done already'), ('0005', '\mfruit'),
    ('0005', '\mveg'), ('0005', 'don''t touch'), ('0005', 'tomorrow''s'),
    ('0005', 'can you post'), ('0005', 'the art'), ('0005', 'will do it'),
    ('0005', 'someone said'), ('0005', 'just say'), ('0005', 'ones too'),
    ('0005', 'got finished'), ('0005', 'got dropped'),
    ('0009', 'next week'), ('0009', 'start it'), ('0009', '\mfinished'),
    ('0009', 'three star'), ('0009', '\mthing\M'), ('0009', '\mwanted'),
    ('0009', 'level end'), ('0009', 'veggie'), ('0009', '\mdrop\M'),
    ('0009', '\mcards?\M'), ('0009', 'already have'), ('0009', 'look like'),
    ('0009', 'material'), ('0009', 'look bad'), ('0009', '\mflat\M'),
    ('0009', 'tamamd.r te.ekk'), ('0009', '\mfruit'),
    ('0012', 'g.nl.k'), ('0012', 'damga'), ('0012', '\mi.i\M'),
    ('0012', 'vard. ya'), ('0012', 'iptal'), ('0012', 'istemiyor'),
    ('0012', 'art.k'), ('0012', '\monu\M'), ('0012', 'robert'),
    ('0012', 'ettik'),
    ('0026', '\mbana\M'), ('0026', '\mi.i\M'), ('0026', 'hat.rl'),
    ('0026', 'musun'), ('0026', 'marcus'''), ('0026', 'oyunda'),
    ('0026', '\m.u an\M'), ('0026', '\monu\M'), ('0026', 'bitirdim')
),
m AS (
  SELECT substr(user_id, 10, 4) AS u, lower(coalesce(text, '')) AS tx
  FROM slack.slack_messages
  WHERE user_id ~ '^EMPLOYEE_00(05|09|12|26)_SLACK_ID$'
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
