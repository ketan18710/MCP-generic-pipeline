WITH a(fid) AS (VALUES ('{{CTRL_FILE_ID}}')),
t(ch, w) AS (VALUES
{{TERM_ROWS}}
),
g(s) AS (VALUES ('docs'), ('drive'), ('gcal'), ('gcal_cal'), ('gmail'),
  ('sf_key'), ('sf_review'), ('sheets'), ('slack'), ('slack_chan'),
  ('slack_draft'), ('slack_file'), ('slides')),
x(s, txt) AS (
  SELECT 'drive', concat_ws('|', f.name, f.description, f.content_text)
  FROM gdrive.drive_files f
  UNION ALL
  SELECT 'docs', concat_ws('|', d.title, d.body_text)
  FROM gdocs.docs_documents d
  UNION ALL
  SELECT 'sheets', concat_ws('|', h.title, h.grid_json)
  FROM gsheets.sheets_sheets h
  UNION ALL
  SELECT 'slides', e.text FROM gslides.slides_page_elements e
  UNION ALL
  SELECT 'gcal', concat_ws('|', v.summary, v.description, v.location)
  FROM gcal.gcal_events v
  UNION ALL
  SELECT 'gcal_cal', concat_ws('|', k.summary, k.description)
  FROM gcal.gcal_calendars k
  UNION ALL
  SELECT 'gmail', concat_ws('|', m.subject, m.body_text)
  FROM gmail.gmail_messages m
  UNION ALL
  SELECT 'slack', l.text FROM slack.slack_messages l
  UNION ALL
  SELECT 'slack_chan', concat_ws('|', c.name, c.topic, c.purpose)
  FROM slack.slack_channels c
  UNION ALL
  SELECT 'slack_file',
         concat_ws('|', i.name, i.title, i.preview, i.content_inline)
  FROM slack.slack_files i
  UNION ALL
  SELECT 'slack_draft', r.text FROM slack.slack_drafts r
  UNION ALL
  SELECT 'slack_draft', q.text FROM slack.slack_scheduled_messages q
  UNION ALL
  SELECT 'sf_review', concat_ws('|', r."TITLE", r."BODY")
  FROM snowflake.wh_analytics__marketing__store_reviews r
  UNION ALL
  SELECT 'sf_review', r."REVIEW_TEXT"
  FROM snowflake.wh_analytics__marketing__app_store_reviews r
  UNION ALL
  SELECT 'sf_key', concat_ws('|', s."GAME_ID", s."NETWORK", s."CAMPAIGN_KEY")
  FROM snowflake.wh_analytics__marketing__ad_spend s
  UNION ALL
  SELECT 'sf_key', concat_ws('|', u."TITLE_ID", u."NETWORK_NAME",
                             u."CAMPAIGN_KEY")
  FROM snowflake.wh_analytics__marketing__ua_spend_unified_v2 u
),
c AS (
  SELECT t.ch, t.w, g.s, count(x.s) AS nr,
         count(x.s) FILTER (WHERE x.txt <> '') AS nt,
         count(x.s) FILTER (WHERE x.txt ILIKE '%' || t.w || '%') AS nh
  FROM t CROSS JOIN g LEFT JOIN x ON x.s = g.s
  GROUP BY t.ch, t.w, g.s
)
SELECT 'a_control' AS sec,
       'body readable on proven file' AS k,
       'len=' || coalesce(length(f.content_text), 0)::text ||
       ' expect_nonzero_or_bodies_are_not_queryable' AS v
FROM gdrive.drive_files f
WHERE f.id = (SELECT fid FROM a)
UNION ALL
SELECT 'a_control' AS sec,
       'surfaces in Q5b of Q5b+Q5c: text rows/rows' AS k,
       string_agg(s || '=' || nt::text || '/' || nr::text, ' '
                  ORDER BY s) ||
       ' expect_text_above_0_wherever_rows_above_0' AS v
FROM (SELECT DISTINCT s, nt, nr FROM c) q
UNION ALL
SELECT 'c_cross' AS sec,
       ch || ' | ' || w AS k,
       string_agg(s || '=' || nh::text, ' ' ORDER BY s) AS v
FROM c
GROUP BY ch, w
ORDER BY 1, 2;
