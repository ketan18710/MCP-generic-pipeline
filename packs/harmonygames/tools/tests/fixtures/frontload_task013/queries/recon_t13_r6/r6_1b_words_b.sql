WITH w(u, r) AS (
  VALUES ('0005', 'the july'), ('0005', '\mspecs?\M'),
    ('0005', 'got finished'), ('0005', 'got dropped'), ('0005', 'just say'),
    ('0005', 'new thing'), ('0005', 'still waiting'), ('0005', '\mthen\M'),
    ('0005', 'july 28'), ('0005', 'his lines'), ('0005', 'by item'),
    ('0005', 'not colou?r'), ('0005', 'made it into'), ('0005', '\mmain\M'),
    ('0005', 'since his'), ('0005', 'someone said'), ('0005', 'the rest'),
    ('0005', 'ones too'), ('0005', '\mpaused\M'), ('0005', 'done already'),
    ('0005', '\mfruit'), ('0005', '\mveg'), ('0005', 'don''t touch'),
    ('0005', 'tomorrow''s'), ('0005', 'can you post'), ('0005', 'the art'),
    ('0005', 'will do it'), ('0005', 'love it'), ('0005', '\msketch'),
    ('0005', 'a few'), ('0005', 'i''ll pass'), ('0005', '\mshare'),
    ('0005', '\mscore'), ('0005', 'busy enough'), ('0005', 'that screen'),
    ('0009', 'next week'), ('0009', 'start it'), ('0009', '\mfinished'),
    ('0009', 'three star'), ('0009', '\mthing\M'), ('0009', 'you wanted'),
    ('0009', 'level end'), ('0009', 'veggie'), ('0009', '\mdrop\M'),
    ('0009', '\mcards?\M'), ('0009', 'already have'), ('0009', 'look like'),
    ('0009', 'material'), ('0009', 'look bad'), ('0009', '\mflat\M'),
    ('0009', '\mfruit'), ('0009', 'is ready'), ('0009', '\mready\M'),
    ('0009', 'level clear'), ('0009', 'the three'), ('0009', '\mgone\M'),
    ('0012', 'one per day'), ('0012', 'per day'), ('0012', '\micon'),
    ('0012', 'cancell?ed'), ('0012', 'doesn''t want'), ('0012', 'anymore'),
    ('0012', '\mthe one\M'), ('0012', '\mwant\M'), ('0012', 'streak'),
    ('0012', 'is off'),
    ('0026', '\mradar'), ('0026', '\mone\M'), ('0026', 'you handed'),
    ('0026', 'handed me'), ('0026', '\min now\M'), ('0026', '\mthe\M'),
    ('0026', 'wrapped'), ('0026', 'the one for'), ('0026', '\mhanded')
),
m AS (
  SELECT substr(user_id, 10, 4) AS u, lower(coalesce(text, '')) AS tx,
    channel_id AS ch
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
UNION ALL
SELECT 'c_lang', u || ' zart', count(*) || ' msgs, ascii_only='
  || count(*) FILTER (WHERE tx !~ '[^\x01-\x7e]')
FROM m WHERE ch = 'C08R8CHB0QL' AND u IN ('0012', '0026')
GROUP BY u
ORDER BY 1, 2;
