WITH vis AS (
  SELECT c.id, c.name FROM slack.slack_channels c
  WHERE c.members_json LIKE '%EMPLOYEE_0016_SLACK_ID%'
),
biz AS (
  SELECT id, name FROM vis
  WHERE name IN ('executives','bridge-pitch','admin_foundersonly','winddown',
                 'mattel_proposal','prototype','company-internal')
     OR name ILIKE '%nbp7547%' OR name ILIKE '%-udo'
),
terms AS (
  SELECT unnest(ARRAY['TapNation','CrazyGames','Kwalee','Habby','NCSOFT','Azur Games',
    'Voodoo','Supercell','Boombit','Supercent','Behold','InnoGames','Tencent',
    'Joy Games','Rollic','HOMA Pitch','Saygames','Mattel','Netflix','Apple Arcade']) AS term
),
sl AS (
  SELECT t.term, m.created_at, b.name AS ch, m.user_id, left(m.text,400) AS text,
         row_number() OVER (PARTITION BY t.term ORDER BY m.created_at DESC) AS rn
  FROM terms t
  JOIN slack.slack_messages m ON m.text ILIKE '%' || t.term || '%'
  JOIN biz b ON b.id = m.channel_id
),
gm AS (
  SELECT t.term, g.date, g.subject, g.from_email, left(g.body_text,400) AS text,
         row_number() OVER (PARTITION BY t.term ORDER BY g.date DESC) AS rn
  FROM terms t
  JOIN gmail.gmail_messages g
    ON (g.body_text ILIKE '%' || t.term || '%' OR g.subject ILIKE '%' || t.term || '%')
  WHERE g.user_email = 'robert@harmonygames.co'
    AND g.from_email NOT LIKE 'SVC%'
    AND g.subject NOT ILIKE '%Last Week in Gaming%'
    AND g.subject NOT ILIKE '%receipt%'
    AND g.subject NOT ILIKE '%invoice%'
)
SELECT jsonb_build_object(
'per_term', (
  SELECT jsonb_agg(jsonb_build_object(
    'term', t.term,
    'slack', (SELECT jsonb_agg(jsonb_build_object('at', s.created_at, 'ch', s.ch,
                'uid', s.user_id, 'text', s.text) ORDER BY s.created_at DESC)
              FROM sl s WHERE s.term = t.term AND s.rn <= 3),
    'gmail', (SELECT jsonb_agg(jsonb_build_object('at', g.date, 'subj', g.subject,
                'from', g.from_email, 'text', g.text) ORDER BY g.date DESC)
              FROM gm g WHERE g.term = t.term AND g.rn <= 3)
  ) ORDER BY t.term)
  FROM terms t)
) AS result
