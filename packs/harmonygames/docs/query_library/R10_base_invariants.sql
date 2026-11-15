WITH cs(id) AS (
  VALUES {{CHANNEL_IDS_ROWS}}
),
sm AS (
  SELECT m.* FROM slack.slack_messages m WHERE m.channel_id IN
    (SELECT id FROM cs)
),
gm AS (
  SELECT g.id, g.user_email, g.thread_id, g.mbox_from, g.snippet,
    g.internal_date, split_part(g.id, '/', 2) AS mid
  FROM gmail.gmail_messages g
  WHERE g.date >= timestamptz '{{UNIVERSE_DATE}}' - interval '120 days'
)
SELECT 'a_control' AS sec, 'slack_msgs_in_channels' AS k,
  count(*) || ' expect_nonzero_or_query_is_wrong' AS v
FROM sm
UNION ALL
SELECT 'b_slack', 'roots_with_replies_but_no_thread_ts_legacy',
  count(*) || ' expect_0'
FROM sm WHERE sm.reply_count > 0 AND sm.thread_ts_legacy IS NULL
UNION ALL
SELECT 'b_slack', 'roots_whose_reply_count_differs_from_replies',
  count(*) || ' of ' || (SELECT count(*) FROM sm WHERE reply_count > 0)
FROM sm WHERE sm.reply_count > 0 AND sm.reply_count <> (SELECT count(*)
  FROM slack.slack_messages y WHERE y.thread_parent_id = sm.id)
UNION ALL
SELECT 'c_generated', c.table_schema || '.' || c.table_name || '.'
  || c.column_name, 'is_generated=' || c.is_generated || ' default='
  || coalesce(left(c.column_default, 40), '-')
FROM information_schema.columns c
WHERE c.column_name IN ('text_fts', 'body_text_fts')
UNION ALL
SELECT 'd_gmail', 'id_is_mailbox_slash_message_id',
  count(*) FILTER (WHERE gm.id LIKE gm.user_email || '/%') || ' of '
  || count(*)
FROM gm
UNION ALL
SELECT 'd_gmail', 'copies_per_message', string_agg(z.b || ' boxes:' || z.n,
  ' ' ORDER BY z.b)
FROM (SELECT y.b, count(*) AS n FROM (SELECT mid, count(DISTINCT user_email)
  AS b FROM gm GROUP BY mid) y GROUP BY y.b) z
UNION ALL
SELECT 'd_gmail', 'mbox_from_distinct_per_box', count(DISTINCT
  gm.user_email || gm.mbox_from) || ' of ' || count(*)
FROM gm
UNION ALL
SELECT 'd_gmail', 'thread_snippet_equals_latest_message',
  count(*) FILTER (WHERE t.snippet = (SELECT g.snippet FROM gm g
    WHERE g.thread_id = t.id ORDER BY g.internal_date DESC LIMIT 1))
  || ' of ' || count(*)
FROM gmail.gmail_threads t WHERE t.id IN (SELECT thread_id FROM gm)
UNION ALL
SELECT 'e_gcal', 'ical_uid_32hex_at_hg4', count(*) FILTER (
  WHERE e.ical_uid ~ '^[0-9a-f]{32}@hg4$') || ' of ' || count(*)
FROM gcal.gcal_events e
UNION ALL
SELECT 'e_gcal', 'multi_attendee_uids_on_2plus_calendars',
  count(*) FILTER (WHERE z.cals >= 2) || ' of ' || count(*)
FROM (SELECT e.ical_uid, count(DISTINCT e.calendar_id) AS cals
  FROM gcal.gcal_events e WHERE e.attendees_json LIKE '%},%{%'
  GROUP BY e.ical_uid) z
UNION ALL
SELECT 'f_linear', 'number_order_breaks_created_order',
  count(*) FILTER (WHERE z.prev > z.created_at) || ' of ' || count(*)
FROM (SELECT i.created_at, lag(i.created_at) OVER (PARTITION BY i.team_id
  ORDER BY i.number) AS prev FROM linear.linear_issues i) z
UNION ALL
SELECT 'g_docs', 'revision_id_10hex', count(*) FILTER (
  WHERE d.revision_id ~ '^[0-9a-f]{10}$') || ' of ' || count(*)
FROM gdocs.docs_documents d
UNION ALL
SELECT 'g_drive', 'files_with_size_path_text', count(*) FILTER (
  WHERE f.size IS NOT NULL AND f.content_path IS NOT NULL
    AND f.content_text IS NOT NULL) || ' of ' || count(*)
FROM gdrive.drive_files f WHERE f.mime_type NOT LIKE '%folder'
UNION ALL
SELECT 'h_trello', 'id_time_encoded_2015_2027', count(*) FILTER (
  WHERE ('x' || left(c.id, 8))::bit(32)::bigint BETWEEN 1420070400
    AND 1830297600) || ' of ' || count(*)
FROM trello.trello_cards c WHERE c.id ~ '^[0-9a-f]{24}$'
UNION ALL
SELECT 'i_github', 'pr_updated_before_latest_review', count(*) || ' expect_0'
FROM github.github_pull_requests r WHERE r.updated_at < (SELECT
  max(v.submitted_at) FROM github.github_reviews v WHERE v.pr_id = r.id)
ORDER BY 1, 2;
