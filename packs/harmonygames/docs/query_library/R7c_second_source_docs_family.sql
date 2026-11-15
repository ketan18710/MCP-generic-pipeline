WITH p(em, mb, ud, sd) AS (
  VALUES (lower('{{PERSONA_EMAIL}}'),
    lower('{{PERSONA_MAILBOX}}'),
    timestamptz '{{UNIVERSE_DATE}}', timestamptz '{{SINCE}}')
),
px AS (
  SELECT p.*, '"(' || replace(em, '.', '[.]') || '|'
    || replace(mb, '.', '[.]') || ')"' AS rx FROM p
),
f(k, t, val, shp) AS (
  VALUES {{FACT_ROWS}}
),
src(svc, ref, at, ow, sh, vz, x) AS (
  SELECT 'gcal', e.calendar_id || ' ' || e.event_id, e.start_ts,
    e.organizer_email, e.attendees_json, 'private',
    coalesce(e.summary, '') || ' | ' || coalesce(e.description, '')
    || ' | ' || coalesce(e.location, '')
  FROM gcal.gcal_events e
  UNION ALL
  SELECT 'drive', d.id, d.modified_time, d.owner_email,
    d.shared_with_emails_json, d.visibility, d.name || ' | '
    || coalesce(d.description, '') || ' | ' || coalesce(d.content_text, '')
  FROM gdrive.drive_files d
  UNION ALL
  SELECT 'docs', o.document_id, o.modified_time, o.owner_email,
    o.shared_with_emails_json, o.visibility,
    o.title || ' | ' || coalesce(o.body_text, '')
  FROM gdocs.docs_documents o
  UNION ALL
  SELECT 'sheets', s.spreadsheet_id || ' ' || t.title, s.modified_time,
    s.owner_email, s.shared_with_emails_json, s.visibility,
    s.title || ' | ' || coalesce(t.grid_json, '')
  FROM gsheets.sheets_spreadsheets s
  JOIN gsheets.sheets_sheets t ON t.spreadsheet_id = s.spreadsheet_id
  UNION ALL
  SELECT 'slides', s.presentation_id, s.modified_time, s.owner_email,
    s.shared_with_emails_json, s.visibility, s.title || ' | '
    || coalesce((SELECT string_agg(e.text, ' ')
      FROM gslides.slides_page_elements e
      WHERE e.presentation_id = s.presentation_id), '')
  FROM gslides.slides_presentations s
),
g AS (
  SELECT f.k, s.svc, s.ref, s.at, f.val, f.shp,
    CASE WHEN lower(s.ow) IN (px.em, px.mb) OR s.sh ~* px.rx THEN 'shared'
      WHEN coalesce(s.vz, 'private') NOT IN ('private', '')
      THEN 'domain_' || s.vz ELSE 'hidden' END AS vis,
    CASE WHEN s.at >= px.ud THEN 'late' WHEN s.at < px.sd THEN 'early'
      ELSE 'in' END AS win,
    substring(s.x from '(?i)(.{0,60}(?:' || f.t || ').{0,80})') AS sn
  FROM src s JOIN f ON s.x ~* f.t, px
),
r AS (
  SELECT g.*, coalesce(g.sn ~* g.val, false) AS agr,
    row_number() OVER (PARTITION BY g.k, g.svc, g.vis,
      coalesce(g.sn ~* g.val, false) ORDER BY g.at DESC) AS rn
  FROM g
)
SELECT 'a_control' AS sec, 'CTRL ' || r.svc || ' ' || r.vis AS k,
  count(*) || ' hits expect_nonzero_somewhere_or_query_is_wrong' AS v
FROM r WHERE r.k = 'CTRL' GROUP BY r.svc, r.vis
UNION ALL
SELECT 'b_count', r.k || ' ' || r.svc || ' ' || r.vis || ' ' || r.win,
  'hits=' || count(*) || ' agree=' || count(*) FILTER (WHERE r.agr)
  || ' other=' || count(*) FILTER (WHERE NOT r.agr)
  || ' first=' || coalesce(to_char(min(r.at), 'YYYY-MM-DD'), '-')
  || ' last=' || coalesce(to_char(max(r.at), 'YYYY-MM-DD'), '-')
FROM r GROUP BY r.k, r.svc, r.vis, r.win
UNION ALL
SELECT 'c_value', r.k || ' ' || r.svc || ' ' || r.vis || ' '
  || lower(z.v[1]), count(*) || ' matches'
FROM r CROSS JOIN LATERAL regexp_matches(r.sn, r.shp, 'gi') z(v)
GROUP BY r.k, r.svc, r.vis, lower(z.v[1])
UNION ALL
SELECT CASE WHEN r.agr THEN 'd_agree_' ELSE 'e_other_' END || r.vis,
  r.k || ' ' || r.svc || ' ' || r.ref,
  coalesce(to_char(r.at, 'YYYY-MM-DD HH24:MI'), '-') || ' ' || r.win
  || ' | ' || coalesce(r.sn, '-')
FROM r WHERE r.k <> 'CTRL' AND r.rn <= {{PER_FACT}}
ORDER BY 1, 2;
