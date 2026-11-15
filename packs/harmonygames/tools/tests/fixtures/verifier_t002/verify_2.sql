WITH vis AS (
  SELECT c.id, c.name FROM slack.slack_channels c
  WHERE c.members_json LIKE '%EMPLOYEE_0016_SLACK_ID%'
),
terms AS (
  SELECT unnest(ARRAY['Rollic','Boombit','Voodoo','Habby','Supercent','Supercell',
    'TapNation','Crazygames','Kwalee','UDO','HOMA','Saygames','Azur','InnoGames',
    'Tencent','NCSOFT','Behold','Joy Games','Bogazici','Bo']) AS term
)
SELECT jsonb_build_object(
'rollic_files', (
  SELECT jsonb_agg(jsonb_build_object(
    'name', f.name, 'owner', f.owner_email, 'created', f.created_time,
    'shared_robert', (coalesce(f.shared_with_emails_json, '') LIKE '%robert@harmonygames.co%'))
    ORDER BY f.name)
  FROM gdrive.drive_files f WHERE f.name ILIKE '%rollic%'),
'roster_message', (
  SELECT jsonb_agg(jsonb_build_object(
    'id', m.id, 'ts', m.ts, 'at', m.created_at, 'uid', m.user_id,
    'replies', m.reply_count, 'chars', length(m.text), 'head', left(m.text, 500)))
  FROM slack.slack_messages m
  WHERE m.ts LIKE '1760952786%'
     OR (m.text ILIKE '%Joy Games%' AND m.text ILIKE '%Ventures%')),
'bod_decks', (
  SELECT jsonb_agg(jsonb_build_object(
    'name', f.name, 'owner', f.owner_email, 'created', f.created_time,
    'shared_robert', (coalesce(f.shared_with_emails_json, '') LIKE '%robert@harmonygames.co%'))
    ORDER BY f.created_time DESC)
  FROM gdrive.drive_files f WHERE f.name ILIKE '%BoD%'),
'cohort_reach', (
  SELECT jsonb_agg(jsonb_build_object(
    'term', t.term,
    'slack_all', (SELECT count(*) FROM slack.slack_messages m WHERE m.text ILIKE '%' || t.term || '%'),
    'slack_robert', (SELECT count(*) FROM slack.slack_messages m JOIN vis v ON v.id = m.channel_id
                     WHERE m.text ILIKE '%' || t.term || '%'),
    'drive_titles', (SELECT count(*) FROM gdrive.drive_files f WHERE f.name ILIKE '%' || t.term || '%'))
    ORDER BY t.term)
  FROM terms t)
) AS result
