SELECT 'a_chan' AS sec, k, v FROM (
  SELECT c.name AS k,
         'id=' || c.id ||
         ' created_ts=' || c.created_ts::text ||
         ' creator=' || coalesce(c.creator_id, 'NULL') ||
         ' nmem=' || c.num_members::text ||
         ' topic=' || CASE WHEN c.topic IS NULL THEN 'NULL'
                           ELSE '[' || left(c.topic, 20) || ']' END ||
         ' purpose=' || CASE WHEN c.purpose IS NULL THEN 'NULL'
                             ELSE '[' || left(c.purpose, 20) || ']' END ||
         ' members=' || left(c.members_json, 60) AS v,
         row_number() OVER (ORDER BY c.created_ts DESC) AS rn
  FROM slack.slack_channels c
  WHERE c.is_private AND c.is_channel
    AND NOT c.is_im AND NOT c.is_mpim
    AND c.num_members BETWEEN 2 AND 6
) s WHERE rn <= 4
UNION ALL
SELECT 'b_msg' AS sec, k, v FROM (
  SELECT left(m.id, 34) AS k,
         'ts=' || m.ts ||
         ' type=' || m.type ||
         ' user=' || coalesce(m.user_id, 'NULL') ||
         ' created_at=' || to_char(m.created_at,
                                   'YYYY-MM-DD"T"HH24:MI:SSOF') ||
         ' rc=' || m.reply_count::text ||
         ' ruc=' || m.reply_users_count::text ||
         ' act=' || left(m.is_activity_message::text, 1) ||
         ' react=' || left(m.reactions_json, 12) ||
         ' files=' || left(m.files_json, 12) ||
         ' att=' || left(m.attachments_json, 12) ||
         ' meta=' || left(m.metadata_json, 12) ||
         ' cmid=' || CASE WHEN m.client_msg_id IS NULL THEN 'NULL'
                          ELSE left(m.client_msg_id, 16) END ||
         ' plink=' || CASE WHEN m.permalink IS NULL THEN 'NULL'
                           ELSE left(m.permalink, 34) END AS v,
         row_number() OVER (ORDER BY m.created_at DESC) AS rn
  FROM slack.slack_messages m
  WHERE m.subtype IS NULL
    AND m.bot_id IS NULL
    AND coalesce(btrim(m.text), '') <> ''
    AND m.created_at >= '{{RECENT_SINCE}}'
) s WHERE rn <= 6
UNION ALL
SELECT 'c_idshape' AS sec,
       'slack_messages.id charlen' AS k,
       'min=' || min(length(m.id))::text ||
       ' max=' || max(length(m.id))::text ||
       ' sample=' || min(m.id) AS v
FROM slack.slack_messages m
UNION ALL
SELECT 'd_idshape' AS sec,
       'slack_channels.id charlen' AS k,
       'min=' || min(length(c.id))::text ||
       ' max=' || max(length(c.id))::text ||
       ' sample=' || min(c.id) AS v
FROM slack.slack_channels c
UNION ALL
SELECT 'e_collision' AS sec,
       '{{NEW_CHANNEL_NAME}} name free?' AS k,
       'existing=' || count(*)::text ||
       ' expect_0_or_pick_another_name' AS v
FROM slack.slack_channels c
WHERE c.name ILIKE '%{{NEW_CHANNEL_NAME}}%'
ORDER BY 1, 2;
