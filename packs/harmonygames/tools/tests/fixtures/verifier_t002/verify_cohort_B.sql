WITH vis AS (
  SELECT c.id, c.name FROM slack.slack_channels c
  WHERE c.members_json LIKE '%EMPLOYEE_0016_SLACK_ID%'
)
SELECT jsonb_build_object(
'status_summaries', (
  SELECT jsonb_agg(jsonb_build_object('at', m.created_at, 'ch', v.name,
    'text', left(m.text, 1200)) ORDER BY m.created_at DESC)
  FROM slack.slack_messages m JOIN vis v ON v.id = m.channel_id
  WHERE m.text ILIKE '%Revo Capital%' OR m.text ILIKE '%Metis Capital%'
     OR m.text ILIKE '%fell apart%' OR m.text ILIKE '%did not convert%'),
'boombit_latest', (
  SELECT jsonb_agg(jsonb_build_object('at', z.created_at, 'uid', z.user_id,
    'text', left(z.text, 600)) ORDER BY z.created_at DESC)
  FROM (SELECT m.created_at, m.user_id, m.text
        FROM slack.slack_messages m JOIN vis v ON v.id = m.channel_id
        WHERE v.name ILIKE '%nbp7547%'
        ORDER BY m.created_at DESC LIMIT 8) z),
'bridge_pitch_investor', (
  SELECT jsonb_agg(jsonb_build_object('at', m.created_at, 'text', left(m.text, 600))
    ORDER BY m.created_at DESC)
  FROM slack.slack_messages m JOIN vis v ON v.id = m.channel_id
  WHERE v.name = 'bridge-pitch'
    AND (m.text ILIKE '%supercell%' OR m.text ILIKE '%sciplay%' OR m.text ILIKE '%invest%')),
'bod_deck_text', (
  SELECT jsonb_agg(left(e.text, 800))
  FROM gslides.slides_page_elements e
  JOIN gslides.slides_presentations p ON p.presentation_id = e.presentation_id
  WHERE p.title ILIKE '%BoD Oct 14 2025%'
    AND (e.text ILIKE '%NCSOFT%' OR e.text ILIKE '%engine%'
         OR e.text ILIKE '%investment%' OR e.text ILIKE '%outreach%')),
'rollic_after_dec', (
  SELECT jsonb_agg(jsonb_build_object('at', m.created_at, 'ch', v.name,
    'text', left(m.text, 600)) ORDER BY m.created_at DESC)
  FROM slack.slack_messages m JOIN vis v ON v.id = m.channel_id
  WHERE m.text ILIKE '%rollic%' AND m.created_at >= '2025-12-01')
) AS result
