SELECT 'a_contacts' AS sec,
       c.contact_id AS k,
       coalesce(c.first_name, '-') || ' ' || coalesce(c.last_name, '-')
         || ' | ' || coalesce(c.job, '-')
         || ' | ' || coalesce(c.email, '-')
         || ' | is_user=' || coalesce(c.is_user::text, '-') AS v
FROM contacts.contacts c
WHERE c.first_name ILIKE '%{{FIRST_NAME}}%'
   OR c.last_name ILIKE '%{{LAST_NAME}}%'
   OR c.email ILIKE '%{{LAST_NAME}}%'
UNION ALL
SELECT 'b_slack_user', u.id,
       coalesce(u.real_name, '-') || ' | ' || coalesce(u.name, '-')
         || ' | ' || coalesce(u.email, '-')
         || ' | deleted=' || coalesce(u.deleted::text, '-')
FROM slack.slack_users u
WHERE u.real_name ILIKE '%{{FIRST_NAME}}%'
   OR u.name ILIKE '%{{LAST_NAME}}%'
   OR u.email ILIKE '%{{LAST_NAME}}%'
UNION ALL
SELECT 'c_linear_user', l.id,
       coalesce(l.name, '-') || ' | ' || coalesce(l.email, '-')
         || ' | active=' || coalesce(l.is_active::text, '-')
FROM linear.linear_users l
WHERE l.name ILIKE '%{{LAST_NAME}}%'
   OR l.email ILIKE '%{{LAST_NAME}}%'
UNION ALL
SELECT 'd_gmail_mailbox', m.user_email, count(*)::text
FROM gmail.gmail_messages m
WHERE m.user_email ILIKE '%{{FIRST_NAME}}%'
   OR m.user_email ILIKE '%{{LAST_NAME}}%'
GROUP BY 1, 2
UNION ALL
SELECT 'e_drive_owner', f.owner_email, count(*)::text
FROM gdrive.drive_files f
WHERE f.owner_email ILIKE '%{{FIRST_NAME}}%'
   OR f.owner_email ILIKE '%{{LAST_NAME}}%'
GROUP BY 1, 2
UNION ALL
SELECT 'f_share_full_local', '{{EMAIL_LOCALPART}}@', count(*)::text
FROM gdrive.drive_files f
WHERE f.shared_with_emails_json ILIKE '%{{EMAIL_LOCALPART}}@%'
UNION ALL
SELECT 'g_share_surname_local', '{{LAST_NAME}}@', count(*)::text
FROM gdrive.drive_files f
WHERE f.shared_with_emails_json ILIKE '%{{LAST_NAME}}@%'
UNION ALL
SELECT 'h_channel', c.name,
       count(m.id)::text
         || ' msgs | ' || coalesce(min(m.created_at)::text, '-')
         || ' .. ' || coalesce(max(m.created_at)::text, '-')
         || ' | late=' || count(m.id) FILTER (
              WHERE m.created_at >= '{{UNIVERSE_DATE}}')::text
         || ' | ' || c.id
         || ' | ' || coalesce(c.members_json, '-')
FROM slack.slack_channels c
LEFT JOIN slack.slack_messages m ON m.channel_id = c.id
GROUP BY c.name, c.id, c.members_json
ORDER BY 1, 2;
