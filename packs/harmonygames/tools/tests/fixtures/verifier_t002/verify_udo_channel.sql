SELECT jsonb_build_object(
'channel', (
  SELECT jsonb_build_object('id', c.id, 'name', c.name, 'archived', c.is_archived,
    'robert_member', (c.members_json LIKE '%EMPLOYEE_0016_SLACK_ID%'))
  FROM slack.slack_channels c WHERE c.id = 'C09QKR2AR3J'),
'messages', (
  SELECT jsonb_agg(jsonb_build_object('at', m.created_at, 'uid', m.user_id,
    'reply_to', m.thread_parent_id, 'text', left(m.text, 500)) ORDER BY m.created_at DESC)
  FROM slack.slack_messages m
  WHERE m.channel_id = 'C09QKR2AR3J'),
'udo_in_gmail', (
  SELECT jsonb_agg(jsonb_build_object('at', g.date, 'subj', g.subject,
    'from', g.from_email, 'text', left(g.body_text, 400)) ORDER BY g.date DESC)
  FROM gmail.gmail_messages g
  WHERE g.user_email = 'robert@harmonygames.co'
    AND g.from_email NOT LIKE 'SVC%'
    AND (g.subject ILIKE '%udo games%' OR g.body_text ILIKE '%udo games%'))
) AS result
