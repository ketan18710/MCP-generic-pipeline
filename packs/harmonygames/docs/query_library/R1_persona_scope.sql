WITH p0(sid, em, mb, ud) AS (
  VALUES ('{{PERSONA_SLACK_ID}}', lower('{{PERSONA_EMAIL}}'),
    lower('{{PERSONA_MAILBOX}}'), timestamptz '{{UNIVERSE_DATE}}')
),
p AS (
  SELECT coalesce(nullif(sid, ''), (SELECT u.id FROM slack.slack_users u
    WHERE lower(u.email) = p0.em LIMIT 1)) AS sid, em,
    coalesce(nullif(mb, ''), em) AS mb, ud,
    '"(' || replace(em, '.', '[.]') || '|'
    || replace(coalesce(nullif(mb, ''), em), '.', '[.]') || ')"' AS rx
  FROM p0
),
ch AS (
  SELECT c.*, c.members_json LIKE '%"' || p.sid || '"%' AS mem
  FROM slack.slack_channels c, p
)
SELECT 'a_control' AS sec, 'persona_slack_user ' || coalesce(p.sid, '-') AS k,
  'rows=' || count(u.id) || ' expect_1_or_query_is_wrong' AS v
FROM p LEFT JOIN slack.slack_users u ON u.id = p.sid GROUP BY p.sid
UNION ALL
SELECT 'b_slack', CASE WHEN is_im THEN 'im' WHEN is_mpim THEN 'mpim'
  WHEN is_private THEN 'private' ELSE 'public' END
  || CASE WHEN mem THEN '_member' ELSE '_nonmember' END
  || CASE WHEN is_archived THEN '_archived' ELSE '' END,
  count(*) || ' channels'
FROM ch GROUP BY 2
UNION ALL
SELECT 'c_slack_msgs', CASE WHEN ch.mem THEN 'member'
  ELSE 'public_nonmember' END,
  'before=' || count(*) FILTER (WHERE m.created_at < p.ud)
  || ' late=' || count(*) FILTER (WHERE m.created_at >= p.ud)
FROM slack.slack_messages m JOIN ch ON ch.id = m.channel_id, p
WHERE ch.mem OR NOT (ch.is_private OR ch.is_im OR ch.is_mpim)
GROUP BY 2
UNION ALL
SELECT 'd_gmail_box', g.user_email,
  'msgs=' || count(*) || ' late=' || count(*) FILTER (WHERE g.date >= p.ud)
  || ' sent=' || count(*) FILTER (WHERE lower(g.from_email) IN (p.em, p.mb))
FROM gmail.gmail_messages g, p
WHERE lower(g.user_email) IN (p.mb, p.em)
  OR lower(g.user_email) LIKE split_part(p.em, '.', 1) || '@%'
GROUP BY g.user_email
UNION ALL
SELECT 'd_gmail_elsewhere', 'msgs_naming_persona_in_other_boxes',
  count(*) || ' subjects_absent_from_persona_box=' || count(*) FILTER (
    WHERE NOT EXISTS (SELECT 1 FROM gmail.gmail_messages h
      WHERE lower(h.user_email) IN (p.mb, p.em)
        AND h.subject = g.subject))
FROM gmail.gmail_messages g, p
WHERE lower(g.user_email) NOT IN (p.mb, p.em) AND g.date < p.ud
  AND (lower(g.from_email) IN (p.em, p.mb) OR g.to_json ~* p.rx
    OR g.cc_json ~* p.rx)
UNION ALL
SELECT 'e_gcal', CASE WHEN lower(c.owner_email) IN (p.em, p.mb) THEN 'own '
  ELSE 'shared ' END || c.calendar_id,
  count(e.event_id) || ' events late='
  || count(e.event_id) FILTER (WHERE e.start_ts >= p.ud)
FROM gcal.gcal_calendars c
LEFT JOIN gcal.gcal_events e ON e.calendar_id = c.calendar_id, p
WHERE lower(c.owner_email) IN (p.em, p.mb)
  OR c.shared_with_emails_json ~* p.rx
GROUP BY 2
UNION ALL
SELECT 'e_gcal_invited', 'events_listing_persona_as_attendee',
  count(*) || ' late=' || count(*) FILTER (WHERE e.start_ts >= p.ud)
FROM gcal.gcal_events e, p WHERE e.attendees_json ~* p.rx
UNION ALL
SELECT 'f_drive', CASE WHEN lower(f.owner_email) IN (p.em, p.mb)
  THEN 'owned' WHEN f.shared_with_emails_json ~* p.rx THEN 'shared'
  ELSE 'other_vis_' || coalesce(f.visibility, '-') END
  || CASE WHEN f.mime_type LIKE '%folder' THEN '_folder' ELSE '' END,
  count(*) || ' body=' || count(*) FILTER (WHERE length(f.content_text) > 0)
  || ' late=' || count(*) FILTER (WHERE f.modified_time >= p.ud)
FROM gdrive.drive_files f, p
GROUP BY 2
UNION ALL
SELECT 'g_docs_slides', 'docs', count(*) || ' owned_or_shared'
FROM gdocs.docs_documents d, p
WHERE lower(d.owner_email) IN (p.em, p.mb) OR d.shared_with_emails_json ~* p.rx
UNION ALL
SELECT 'g_docs_slides', 'slides', count(*) || ' owned_or_shared'
FROM gslides.slides_presentations s, p
WHERE lower(s.owner_email) IN (p.em, p.mb) OR s.shared_with_emails_json ~* p.rx
UNION ALL
SELECT 'h_confluence', 'persona_user_row', coalesce(string_agg(c.id
  || ' active=' || c.is_active, '; '), 'NONE')
FROM confluence.confluence_users c, p WHERE lower(c.email) IN (p.em, p.mb)
ORDER BY 1, 2;
