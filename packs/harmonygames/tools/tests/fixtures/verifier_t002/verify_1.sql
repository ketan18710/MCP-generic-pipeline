WITH vis AS (
  SELECT c.id, c.name FROM slack.slack_channels c
  WHERE c.members_json LIKE '%EMPLOYEE_0016_SLACK_ID%'
)
SELECT jsonb_build_object(
'udo_channels', (
  SELECT jsonb_agg(jsonb_build_object(
    'id', c.id, 'name', c.name, 'archived', c.is_archived, 'members', c.num_members,
    'robert_member', (c.members_json LIKE '%EMPLOYEE_0016_SLACK_ID%'),
    'msgs', (SELECT count(*) FROM slack.slack_messages m WHERE m.channel_id = c.id),
    'first', (SELECT min(m.created_at) FROM slack.slack_messages m WHERE m.channel_id = c.id),
    'last', (SELECT max(m.created_at) FROM slack.slack_messages m WHERE m.channel_id = c.id)))
  FROM slack.slack_channels c WHERE c.name ILIKE '%udo%'),
'udo_hits_total', (
  SELECT count(*) FROM slack.slack_messages m
  WHERE m.text ~* '(^|[^a-z])udo([^a-z]|$)'),
'udo_hits_robert', (
  SELECT count(*) FROM slack.slack_messages m JOIN vis v ON v.id = m.channel_id
  WHERE m.text ~* '(^|[^a-z])udo([^a-z]|$)'),
'udo_hits_where', (
  SELECT jsonb_agg(jsonb_build_object(
    'channel', v.name, 'at', m.created_at, 'uid', m.user_id, 'snip', left(m.text, 200))
    ORDER BY m.created_at)
  FROM slack.slack_messages m JOIN vis v ON v.id = m.channel_id
  WHERE m.text ~* '(^|[^a-z])udo([^a-z]|$)'),
'live_channels', (
  SELECT jsonb_agg(jsonb_build_object(
    'name', v.name,
    'msgs', (SELECT count(*) FROM slack.slack_messages m WHERE m.channel_id = v.id),
    'first', (SELECT min(m.created_at) FROM slack.slack_messages m WHERE m.channel_id = v.id),
    'last', (SELECT max(m.created_at) FROM slack.slack_messages m WHERE m.channel_id = v.id))
    ORDER BY v.name)
  FROM vis v
  WHERE v.name ILIKE '%publishing-ext%' OR v.name ILIKE '%bridge-pitch%'
     OR v.name ILIKE '%winddown%' OR v.name ILIKE '%mattel%' OR v.name ILIKE '%udo%')
) AS result
