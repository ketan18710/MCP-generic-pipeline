-- HarmonyGames probe library for hgq. Each probe is ONE read-only SELECT (no semicolons, no writes).
-- Header lines directly after the probe marker line:
--   purpose: free text
--   mode:    rows (list of row objects) | row (first row as object) | value (the SELECT returns one jsonb value)
--   cost:    light (metadata, small tables, LIMIT samples) | medium (filtered scan of a big table) | heavy (regex/text scan or unfiltered count on a big table)
--   params:  name[:str|int|ident|list][=default]; name2 ...   (list defaults separate items with |)
-- Placeholders in SQL: {{name}}. str/list values become quoted SQL literals; int and ident are validated.
-- Columns marked (unconfirmed) have not been seen on the platform yet; everything else was confirmed 2026-09-15.

-- @probe schema_tables
-- purpose: All table names grouped by schema
-- mode: value
-- cost: light
SELECT jsonb_object_agg(table_schema, tables)
FROM (
  SELECT table_schema, jsonb_agg(table_name::text ORDER BY table_name) AS tables
  FROM information_schema.tables
  WHERE table_schema NOT IN ('pg_catalog', 'information_schema')
  GROUP BY table_schema
) t

-- @probe schema_columns
-- purpose: Columns (name:type, trailing ! = NOT NULL) for every table in the given schemas
-- mode: value
-- cost: light
-- params: schemas:list=slack|gmail|gdrive|gdocs|gsheets|gslides|gcal|contacts|linear|trello|confluence|github|public
SELECT jsonb_object_agg(tbl, cols)
FROM (
  SELECT table_schema || '.' || table_name AS tbl,
         jsonb_agg(column_name || ':' || data_type || CASE WHEN is_nullable = 'NO' THEN '!' ELSE '' END
                   ORDER BY ordinal_position) AS cols
  FROM information_schema.columns
  WHERE table_schema IN {{schemas}}
  GROUP BY table_schema, table_name
) t

-- @probe columns_like
-- purpose: Columns for tables in one schema whose name matches a LIKE pattern
-- mode: value
-- cost: light
-- params: schema; table_like
SELECT jsonb_object_agg(tbl, cols)
FROM (
  SELECT table_schema || '.' || table_name AS tbl,
         jsonb_agg(column_name || ':' || data_type || CASE WHEN is_nullable = 'NO' THEN '!' ELSE '' END
                   ORDER BY ordinal_position) AS cols
  FROM information_schema.columns
  WHERE table_schema = {{schema}} AND table_name LIKE {{table_like}}
  GROUP BY table_schema, table_name
) t

-- @probe changelog_summary
-- purpose: public._changelog grouped by schema, table, operation
-- mode: rows
-- cost: heavy
-- params: limit:int=50
SELECT schema_name, table_name, operation, count(*) AS n, min("timestamp") AS first_ts, max("timestamp") AS last_ts
FROM public._changelog
GROUP BY schema_name, table_name, operation
ORDER BY n DESC
LIMIT {{limit}}

-- @probe changelog_after
-- purpose: Changelog rows written after a timestamp (use right after pasting a seed block)
-- mode: rows
-- cost: medium
-- params: since_ts; limit:int=100
SELECT id, "timestamp", schema_name, table_name, operation, row_id, left(summary, 200) AS summary
FROM public._changelog
WHERE "timestamp" > {{since_ts}}::timestamptz
ORDER BY id
LIMIT {{limit}}

-- @probe changelog_rows
-- purpose: Changelog rows for specific row_ids (our literal seeded keys)
-- mode: rows
-- cost: medium
-- params: row_ids:list
SELECT id, "timestamp", schema_name, table_name, operation, row_id, left(summary, 200) AS summary
FROM public._changelog
WHERE row_id IN {{row_ids}}
ORDER BY id

-- @probe contacts_search
-- purpose: Contacts whose name or email matches a regex
-- mode: rows
-- cost: light
-- params: pattern; limit:int=20
SELECT contact_id, first_name, last_name, email, job, status
FROM contacts.contacts
WHERE (coalesce(first_name, '') || ' ' || coalesce(last_name, '') || ' ' || coalesce(email, '')) ~* {{pattern}}
ORDER BY first_name
LIMIT {{limit}}

-- @probe slack_users_search
-- purpose: Slack users whose name, display name or email matches a regex
-- mode: rows
-- cost: light
-- params: pattern; limit:int=20
SELECT id, name, real_name, display_name, email, deleted, is_bot
FROM slack.slack_users
WHERE (coalesce(name, '') || ' ' || coalesce(real_name, '') || ' ' || coalesce(display_name, '') || ' ' || coalesce(email, '')) ~* {{pattern}}
LIMIT {{limit}}

-- @probe slack_users_by_id
-- purpose: Slack users by id
-- mode: rows
-- cost: light
-- params: ids:list
SELECT id, name, real_name, display_name, email, deleted, is_bot
FROM slack.slack_users
WHERE id IN {{ids}}

-- @probe slack_user_activity
-- purpose: One Slack user's message count, first and last message
-- mode: row
-- cost: medium
-- params: slack_user_id
SELECT count(*) AS msgs, min(created_at) AS first_msg, max(created_at) AS last_msg
FROM slack.slack_messages
WHERE user_id = {{slack_user_id}}

-- @probe slack_user_channels
-- purpose: Channels a Slack user is a member of (total + first N by name)
-- mode: value
-- cost: light
-- params: slack_user_id; limit:int=300
SELECT jsonb_build_object(
         'total', count(*),
         'channels', coalesce(jsonb_agg(jsonb_build_object('id', id, 'name', name, 'private', is_private, 'members', num_members)
                                        ORDER BY name) FILTER (WHERE rn <= {{limit}}), '[]'::jsonb))
FROM (
  SELECT id, name, is_private, num_members, row_number() OVER (ORDER BY name) AS rn
  FROM slack.slack_channels
  WHERE members_json LIKE '%' || {{slack_user_id}} || '%'
) t

-- @probe slack_user_posting
-- purpose: Channels where a Slack user posted in a date window, with counts
-- mode: rows
-- cost: medium
-- params: slack_user_id; since; until=@universe; limit:int=30
SELECT c.id, c.name, count(*) AS msgs, max(m.created_at) AS last_msg
FROM slack.slack_messages m
JOIN slack.slack_channels c ON c.id = m.channel_id
WHERE m.user_id = {{slack_user_id}}
  AND m.created_at >= {{since}}::timestamptz AND m.created_at < {{until}}::timestamptz
GROUP BY c.id, c.name
ORDER BY last_msg DESC
LIMIT {{limit}}

-- @probe slack_user_messages
-- purpose: A Slack user's latest messages in a date window
-- mode: rows
-- cost: medium
-- params: slack_user_id; since; until=@universe; limit:int=30; maxlen:int=200
SELECT m.created_at, c.name AS channel, left(m.text, {{maxlen}}) AS text
FROM slack.slack_messages m
JOIN slack.slack_channels c ON c.id = m.channel_id
WHERE m.user_id = {{slack_user_id}}
  AND m.created_at >= {{since}}::timestamptz AND m.created_at < {{until}}::timestamptz
ORDER BY m.created_at DESC
LIMIT {{limit}}

-- @probe slack_search
-- purpose: Slack messages matching a regex in a date window (all channels)
-- mode: rows
-- cost: heavy
-- params: pattern; since=@universe-105d; until=@universe; limit:int=40; maxlen:int=200
SELECT m.created_at, c.id AS channel_id, c.name AS channel, m.user_id, left(m.text, {{maxlen}}) AS text
FROM slack.slack_messages m
JOIN slack.slack_channels c ON c.id = m.channel_id
WHERE m.created_at >= {{since}}::timestamptz AND m.created_at < {{until}}::timestamptz
  AND m.text ~* {{pattern}}
ORDER BY m.created_at DESC
LIMIT {{limit}}

-- @probe slack_search_in_channels
-- purpose: Slack messages matching a regex in specific channels and a date window
-- mode: rows
-- cost: heavy
-- params: channel_ids:list; pattern; since=@universe-105d; until=@universe; limit:int=40; maxlen:int=200
SELECT m.created_at, c.id AS channel_id, c.name AS channel, m.user_id, left(m.text, {{maxlen}}) AS text
FROM slack.slack_messages m
JOIN slack.slack_channels c ON c.id = m.channel_id
WHERE c.id IN {{channel_ids}}
  AND m.created_at >= {{since}}::timestamptz AND m.created_at < {{until}}::timestamptz
  AND m.text ~* {{pattern}}
ORDER BY m.created_at DESC
LIMIT {{limit}}

-- @probe slack_channel_messages
-- purpose: Latest messages in a channel (by channel name) in a date window
-- mode: rows
-- cost: medium
-- params: channel_name; since=2000-01-01; until=@universe; limit:int=30; maxlen:int=200
SELECT m.created_at, m.user_id, left(m.text, {{maxlen}}) AS text
FROM slack.slack_messages m
JOIN slack.slack_channels c ON c.id = m.channel_id
WHERE c.name = {{channel_name}}
  AND m.created_at >= {{since}}::timestamptz AND m.created_at < {{until}}::timestamptz
ORDER BY m.created_at DESC
LIMIT {{limit}}

-- @probe slack_channels_by_name
-- purpose: Channels by name, with a membership flag for member_id
-- mode: rows
-- cost: light
-- params: names:list; member_id
SELECT id, name, is_private, num_members, (members_json LIKE '%' || {{member_id}} || '%') AS is_member
FROM slack.slack_channels
WHERE name IN {{names}}

-- @probe slack_channels_by_id
-- purpose: Channels by id, with a membership flag for member_id
-- mode: rows
-- cost: light
-- params: ids:list; member_id
SELECT id, name, is_private, num_members, (members_json LIKE '%' || {{member_id}} || '%') AS is_member
FROM slack.slack_channels
WHERE id IN {{ids}}

-- @probe slack_message_fulltext
-- purpose: Full text of Slack messages matching an ILIKE pattern
-- mode: rows
-- cost: heavy
-- params: like; limit:int=5; maxlen:int=3000
SELECT m.created_at, c.name AS channel, m.user_id, left(m.text, {{maxlen}}) AS text
FROM slack.slack_messages m
JOIN slack.slack_channels c ON c.id = m.channel_id
WHERE m.text ILIKE {{like}}
ORDER BY m.created_at
LIMIT {{limit}}

-- @probe gmail_mailboxes
-- purpose: Gmail mailboxes by message count
-- mode: rows
-- cost: medium
-- params: limit:int=30
SELECT user_email, count(*) AS msgs, max(date) AS last_msg
FROM gmail.gmail_messages
GROUP BY user_email
ORDER BY msgs DESC
LIMIT {{limit}}

-- @probe gmail_mailbox_recent
-- purpose: A mailbox's messages in a date window (date, from, subject)
-- mode: rows
-- cost: medium
-- params: email; since; until=@universe; limit:int=40
SELECT date, from_email, left(subject, 160) AS subject
FROM gmail.gmail_messages
WHERE user_email = {{email}}
  AND date >= {{since}}::timestamptz AND date < {{until}}::timestamptz
ORDER BY date DESC
LIMIT {{limit}}

-- @probe gmail_subject_search
-- purpose: A mailbox's messages whose subject matches a regex
-- mode: rows
-- cost: medium
-- params: email; pattern; since=2000-01-01; until=@universe; limit:int=40
SELECT date, from_email, left(subject, 160) AS subject
FROM gmail.gmail_messages
WHERE user_email = {{email}}
  AND date >= {{since}}::timestamptz AND date < {{until}}::timestamptz
  AND subject ~* {{pattern}}
ORDER BY date DESC
LIMIT {{limit}}

-- @probe drive_owned_recent
-- purpose: Drive files owned by an email, modified since a date
-- mode: rows
-- cost: medium
-- params: email; since; limit:int=40
SELECT id, name, mime_type, parents_json, modified_time
FROM gdrive.drive_files
WHERE owner_email = {{email}} AND modified_time >= {{since}}::timestamptz
ORDER BY modified_time DESC
LIMIT {{limit}}

-- @probe drive_search
-- purpose: Drive files whose name matches a regex
-- mode: rows
-- cost: medium
-- params: pattern; limit:int=30
SELECT id, name, mime_type, owner_email, shared_with_emails_json, modified_time
FROM gdrive.drive_files
WHERE name ~* {{pattern}}
ORDER BY modified_time DESC
LIMIT {{limit}}

-- @probe sheets_search
-- purpose: Spreadsheets whose title matches a regex
-- mode: rows
-- cost: light
-- params: pattern; limit:int=20
SELECT spreadsheet_id, title, owner_email, shared_with_emails_json, modified_time
FROM gsheets.sheets_spreadsheets
WHERE title ~* {{pattern}}
ORDER BY modified_time DESC
LIMIT {{limit}}

-- @probe linear_teams
-- purpose: Linear teams
-- mode: rows
-- cost: light
SELECT id, key, name
FROM linear.linear_teams
ORDER BY key

-- @probe linear_search
-- purpose: Linear issues whose title matches a regex, updated since a date
-- mode: rows
-- cost: light
-- params: pattern; since=2000-01-01; limit:int=30
SELECT identifier, title, state_id, updated_at
FROM linear.linear_issues
WHERE updated_at >= {{since}} AND title ~* {{pattern}}
ORDER BY updated_at DESC
LIMIT {{limit}}

-- @probe confluence_spaces
-- purpose: Confluence spaces
-- mode: rows
-- cost: light
SELECT id, key, name
FROM confluence.confluence_spaces
ORDER BY key

-- @probe confluence_pages
-- purpose: Confluence pages in given spaces (columns title/author_id/updated_at unconfirmed)
-- mode: rows
-- cost: light
-- params: spaces:list; limit:int=30
SELECT id, space_id, title, author_id, updated_at
FROM confluence.confluence_pages
WHERE space_id IN {{spaces}}
ORDER BY updated_at DESC
LIMIT {{limit}}

-- @probe trello_boards
-- purpose: Trello boards by last activity
-- mode: rows
-- cost: light
SELECT id, name, closed, "dateLastActivity"
FROM trello.trello_boards
ORDER BY "dateLastActivity" DESC

-- @probe trello_board_cards
-- purpose: Recent cards on a Trello board with their list
-- mode: rows
-- cost: light
-- params: board_id; limit:int=30
SELECT l.name AS list, c.name AS card, c.closed, c."dateLastActivity" AS last_activity
FROM trello.trello_cards c
JOIN trello.trello_lists l ON l.id = c."idList"
WHERE c."idBoard" = {{board_id}}
ORDER BY c."dateLastActivity" DESC
LIMIT {{limit}}

-- @probe table_count
-- purpose: Row count of one table
-- mode: row
-- cost: heavy
-- params: table:ident
SELECT count(*) AS n
FROM {{table}}

-- @probe table_sample
-- purpose: First N rows of one table, all columns (for ID/format sampling)
-- mode: rows
-- cost: light
-- params: table:ident; limit:int=3
SELECT *
FROM {{table}}
LIMIT {{limit}}

-- @probe table_row_estimates
-- purpose: Estimated rows and on-disk size per table in given schemas (catalog only, no table scans)
-- mode: value
-- cost: light
-- params: schemas:list
SELECT jsonb_object_agg(n.nspname || '.' || c.relname,
                        jsonb_build_object('est_rows', c.reltuples::bigint, 'size', pg_size_pretty(pg_total_relation_size(c.oid))))
FROM pg_class c
JOIN pg_namespace n ON n.oid = c.relnamespace
WHERE c.relkind IN ('r', 'p') AND n.nspname IN {{schemas}}

-- ===== Failure-mechanism finders (V3 mechanisms; DECISIONS E4.4, H3.9) =====
-- Thread columns come from the prior schema and are unconfirmed, so they are read via to_jsonb(row) ->> 'col':
-- a missing column gives empty results, not an error.

-- @probe mech_thread_replies
-- purpose: [M3 buried reply / hurdle a] Slack thread replies matching a regex in given channels, beside their parent, with how many replies came after
-- mode: rows
-- cost: heavy
-- params: channel_ids:list; pattern; since=@universe-105d; until=@universe; limit:int=40; maxlen:int=220
WITH r AS (
  SELECT m.id, m.created_at, m.channel_id, m.user_id, m.text, to_jsonb(m) ->> 'thread_parent_id' AS parent_id
  FROM slack.slack_messages m
  WHERE m.channel_id IN {{channel_ids}}
    AND m.created_at >= {{since}}::timestamptz AND m.created_at < {{until}}::timestamptz
)
SELECT c.name AS channel, p.created_at AS parent_at, p.user_id AS parent_user, left(p.text, {{maxlen}}) AS parent_text,
       r.created_at AS reply_at, r.user_id AS reply_user, left(r.text, {{maxlen}}) AS reply_text,
       (SELECT count(*) FROM r r2 WHERE r2.parent_id = r.parent_id AND r2.created_at > r.created_at) AS later_replies
FROM r
JOIN slack.slack_messages p ON p.channel_id = r.channel_id
                           AND p.created_at >= {{since}}::timestamptz - interval '90 days' AND p.created_at < {{until}}::timestamptz
                           AND (p.id = r.parent_id OR to_jsonb(p) ->> 'ts' = r.parent_id)
JOIN slack.slack_channels c ON c.id = r.channel_id
WHERE r.parent_id IS NOT NULL AND r.parent_id <> r.id
  AND r.text ~* {{pattern}}
ORDER BY r.created_at DESC
LIMIT {{limit}}

-- @probe mech_gmail_threads
-- purpose: [M3 on email] Threads in one mailbox with 2+ messages in a window: subject, count, first and last sender
-- mode: rows
-- cost: medium
-- params: email; since; until=@universe; limit:int=30
SELECT t.thread_id, count(*) AS msgs, min(t.date) AS first_at, max(t.date) AS last_at,
       left(min(t.subject), 140) AS subject,
       (array_agg(t.from_email ORDER BY t.date))[1] AS first_from,
       (array_agg(t.from_email ORDER BY t.date DESC))[1] AS last_from
FROM (
  SELECT to_jsonb(g) ->> 'thread_id' AS thread_id, g.date, g.subject, g.from_email
  FROM gmail.gmail_messages g
  WHERE g.user_email = {{email}} AND g.date >= {{since}}::timestamptz AND g.date < {{until}}::timestamptz
) t
WHERE t.thread_id IS NOT NULL
GROUP BY t.thread_id
HAVING count(*) >= 2
ORDER BY last_at DESC
LIMIT {{limit}}

-- @probe mech_beacon_check
-- purpose: [H3.9(d) beacon check] Hit counts per service for one search term an agent would use (run on design terms before seeding)
-- mode: value
-- cost: heavy
-- params: term; since=@universe-258d; until=@universe
SELECT jsonb_build_object(
  'term', {{term}},
  'slack_messages', (SELECT count(*) FROM slack.slack_messages
                     WHERE created_at >= {{since}}::timestamptz AND created_at < {{until}}::timestamptz AND text ILIKE '%' || {{term}} || '%'),
  'gmail_subjects', (SELECT count(*) FROM gmail.gmail_messages
                     WHERE date >= {{since}}::timestamptz AND date < {{until}}::timestamptz AND subject ILIKE '%' || {{term}} || '%'),
  'drive_names', (SELECT count(*) FROM gdrive.drive_files WHERE name ILIKE '%' || {{term}} || '%'),
  'linear_issues', (SELECT count(*) FROM linear.linear_issues i
                    WHERE (coalesce(i.title, '') || ' ' || coalesce(to_jsonb(i) ->> 'description', '')) ILIKE '%' || {{term}} || '%'),
  'confluence_pages', (SELECT count(*) FROM confluence.confluence_pages p WHERE to_jsonb(p)::text ILIKE '%' || {{term}} || '%'),
  'trello_cards', (SELECT count(*) FROM trello.trello_cards c
                   WHERE (coalesce(c.name, '') || ' ' || coalesce(to_jsonb(c) ->> 'desc', '')) ILIKE '%' || {{term}} || '%')
)
