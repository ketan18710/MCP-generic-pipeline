const fs = require('fs');
const path = require('path');
const { PGlite } = require('@electric-sql/pglite');

const ROOT = path.resolve(__dirname, '..');
const schema = `
CREATE SCHEMA gmail; CREATE SCHEMA slack; CREATE SCHEMA trello;
CREATE SCHEMA contacts; CREATE SCHEMA gdrive; CREATE SCHEMA gdocs;
CREATE SCHEMA gcal; CREATE SCHEMA linear;
CREATE TABLE gmail.gmail_users (email_address text PRIMARY KEY, name text);
CREATE TABLE gmail.gmail_threads (id text PRIMARY KEY,
  user_email text REFERENCES gmail.gmail_users(email_address),
  snippet text, history_id text);
CREATE TABLE gmail.gmail_messages (id text PRIMARY KEY,
  thread_id text REFERENCES gmail.gmail_threads(id),
  user_email text REFERENCES gmail.gmail_users(email_address),
  label_ids_json text, trash_removed_labels_json text, snippet text,
  history_id text, internal_date bigint, date timestamptz,
  size_estimate integer, subject text, from_email text, from_name text,
  to_json text, cc_json text, bcc_json text, reply_to_json text,
  body_text text, body_html text, headers_json text, payload_json text,
  in_reply_to text, "references" text, mbox_from text,
  date_parsed_source text, attachments_meta_json text,
  body_text_fts tsvector GENERATED ALWAYS AS
    (to_tsvector('english'::regconfig, COALESCE(body_text, ''::text))) STORED);
CREATE TABLE gmail.gmail_attachments (id text PRIMARY KEY,
  message_id text REFERENCES gmail.gmail_messages(id));
CREATE TABLE slack.slack_users (id text PRIMARY KEY, real_name text, email text);
CREATE TABLE slack.slack_channels (id text PRIMARY KEY, name text,
  is_archived boolean, is_im boolean, is_mpim boolean, members_json text,
  num_members int, creator_id text REFERENCES slack.slack_users(id));
CREATE TABLE slack.slack_messages (id text PRIMARY KEY, ts text,
  channel_id text REFERENCES slack.slack_channels(id), type text,
  user_id text REFERENCES slack.slack_users(id), text text,
  reply_count int, reply_users_count int, is_activity_message boolean,
  reactions_json text, files_json text, attachments_json text,
  created_at timestamptz, client_msg_id text, permalink text,
  metadata_json text, thread_parent_id text REFERENCES slack.slack_messages(id),
  UNIQUE (channel_id, ts));
CREATE TABLE trello.trello_boards (id text PRIMARY KEY, name text, closed boolean);
CREATE TABLE trello.trello_lists (id text PRIMARY KEY, name text,
  "idBoard" text, pos double precision, closed boolean, subscribed boolean,
  "softLimit" text);
CREATE TABLE trello.trello_cards (id text PRIMARY KEY, name text,
  "idBoard" text, "idList" text, "desc" text, pos double precision,
  closed boolean, due timestamptz, "dueComplete" boolean,
  "idMembers_json" text, "idLabels_json" text, "idShort" int,
  "shortLink" text, "shortUrl" text, url text,
  "dateLastActivity" timestamptz, badges_json text);
CREATE TABLE contacts.contacts (first_name text, last_name text, email text);
CREATE TABLE gdrive.drive_files (id text PRIMARY KEY, name text,
  mime_type text, parents_json text, owner_email text,
  shared_with_emails_json text, shared_roles_json text,
  visibility_role text, shared_groups_json text, visibility text,
  owners_json text, modified_time timestamptz, created_time timestamptz,
  size bigint, trashed boolean, starred boolean, content_path text,
  web_view_link text, icon_link text, description text, drive_id text,
  content_text text);
CREATE TABLE gdocs.docs_documents (document_id text PRIMARY KEY, title text,
  owner_email text, shared_with_emails_json text, visibility text,
  body_text text, style_runs_json text, revision_id text,
  drive_file_id text, created_time timestamptz, modified_time timestamptz,
  text_style_runs_json text);
CREATE TABLE gcal.gcal_calendars (calendar_id text PRIMARY KEY,
  owner_email text, "primary" boolean);
CREATE TABLE gcal.gcal_events (event_id text PRIMARY KEY,
  calendar_id text REFERENCES gcal.gcal_calendars(calendar_id),
  summary text, description text, location text, start_ts timestamptz,
  end_ts timestamptz, start_json text, end_json text,
  organizer_email text, creator_email text, attendees_json text,
  status text, visibility text, transparency text, rrule_json text,
  recurring_event_id text, original_start_json text, sequence int,
  created timestamptz, updated timestamptz, hangout_link text,
  ical_uid text, extras_json text);
CREATE TABLE linear.linear_teams (id text PRIMARY KEY, key text, issue_counter int);
CREATE TABLE linear.linear_users (id text PRIMARY KEY, email text, name text);
CREATE TABLE linear.linear_team_memberships (id text PRIMARY KEY,
  team_id text REFERENCES linear.linear_teams(id),
  user_id text REFERENCES linear.linear_users(id));
CREATE TABLE linear.linear_projects (id text PRIMARY KEY,
  team_id text REFERENCES linear.linear_teams(id), name text, summary text,
  description text, lead_id text REFERENCES linear.linear_users(id),
  priority int, state text, start_date text, target_date text, uuid text,
  labels_json text, links_json text, is_archived boolean,
  created_at text, updated_at text);
CREATE TABLE linear.linear_project_teams (id text PRIMARY KEY,
  project_id text REFERENCES linear.linear_projects(id),
  team_id text REFERENCES linear.linear_teams(id), created_at text,
  UNIQUE (team_id, project_id));
CREATE TABLE linear.linear_issues (id text PRIMARY KEY, uuid text,
  project_id text REFERENCES linear.linear_projects(id),
  team_id text REFERENCES linear.linear_teams(id),
  parent_id text REFERENCES linear.linear_issues(id),
  assignee_id text REFERENCES linear.linear_users(id),
  creator_id text REFERENCES linear.linear_users(id), state_id text,
  cycle_id text, identifier text, number int, title text,
  description text, priority int, estimate int, due_date text,
  started_at text, completed_at text, canceled_at text, archived_at text,
  time_in_status_minutes int, labels_json text, links_json text,
  relations_json text, state_history_json text, is_archived boolean,
  created_at text, updated_at text);
CREATE TABLE linear.linear_comments (id text PRIMARY KEY,
  issue_id text REFERENCES linear.linear_issues(id),
  author_id text REFERENCES linear.linear_users(id),
  parent_id text REFERENCES linear.linear_comments(id), body text,
  is_edited boolean, created_at text, updated_at text, sequence int);
`;

const base = `
CREATE SCHEMA snowflake;
CREATE TABLE snowflake.wh_analytics__marketing__singular_installs_raw ("SINGULAR_ID" text, "INSTALL_TIME" timestamp, "APP_ID" text, "MEDIA_SOURCE" text, "COST_USD" numeric(12,4));
CREATE TABLE snowflake.wh_analytics__marketing__install_attribution ("INSTALL_ID" text, "INSTALL_TS" timestamp, "GAME_ID" text, "MEDIA_SOURCE" text, "COST_USD" numeric(12,4), "IS_ORGANIC" boolean);
CREATE TABLE snowflake.wh_analytics__marketing__ad_spend_daily ("GAME_ID" text, "DATE" date, "SPEND_USD" numeric(12,2), "INSTALLS" int, "CHANNEL" text);
INSERT INTO snowflake.wh_analytics__marketing__singular_installs_raw
 SELECT 'd'||g, timestamp '2025-12-20 10:00' + (g||' minutes')::interval, 'combo_fighter','meta', CASE WHEN g=1 THEN 590.3713-134*4.3700 ELSE 4.3700 END FROM generate_series(1,135) g;
INSERT INTO snowflake.wh_analytics__marketing__singular_installs_raw
 SELECT 'j'||g, timestamp '2026-01-05 10:00' + (g||' minutes')::interval, 'combo_fighter','meta', CASE WHEN g=1 THEN 2508.1294-404*6.1900 ELSE 6.1900 END FROM generate_series(1,405) g;
INSERT INTO snowflake.wh_analytics__marketing__singular_installs_raw
 SELECT 'f'||g, timestamp '2026-02-02 10:00' + (g||' minutes')::interval, 'combo_fighter','meta', CASE WHEN g=1 THEN 956.4507-74*12.7500 ELSE 12.7500 END FROM generate_series(1,75) g;
INSERT INTO snowflake.wh_analytics__marketing__install_attribution
 SELECT "SINGULAR_ID", "INSTALL_TIME", "APP_ID", "MEDIA_SOURCE", "COST_USD", false FROM snowflake.wh_analytics__marketing__singular_installs_raw;
INSERT INTO snowflake.wh_analytics__marketing__install_attribution
 SELECT 'o'||g, timestamp '2026-01-10 10:00', 'combo_fighter', 'organic', 0, true FROM generate_series(1,250) g;

CREATE TABLE snowflake.wh_analytics__marketing__install_events ("INSTALL_ID" text, "DATE" date, "GAME_ID" text, "CHANNEL" text, "CPI_USD" numeric, "IS_ORGANIC" boolean);
INSERT INTO snowflake.wh_analytics__marketing__install_events
 SELECT "SINGULAR_ID", "INSTALL_TIME"::date, "APP_ID", "MEDIA_SOURCE", "COST_USD", false FROM snowflake.wh_analytics__marketing__singular_installs_raw;
INSERT INTO snowflake.wh_analytics__marketing__install_events
 SELECT 'o'||g, date '2026-01-10', 'combo_fighter', 'organic', 0, true FROM generate_series(1,250) g;
INSERT INTO gcal.gcal_calendars VALUES ('arthur.blake@harmonygames.co','arthur.blake@harmonygames.co',true),('leonard.hayes@harmonygames.co','leonard.hayes@harmonygames.co',true);
INSERT INTO snowflake.wh_analytics__marketing__ad_spend_daily VALUES
 ('combo_fighter','2025-12-20',710.04,135,'meta'),('combo_fighter','2026-01-05',2843.84,405,'meta'),('combo_fighter','2026-02-02',956.45,75,'meta');

INSERT INTO gmail.gmail_users VALUES
 ('owen.baker@harmonygames.co','Owen Baker'),
 ('arthur.blake@harmonygames.co','Arthur Blake');
INSERT INTO gmail.gmail_threads VALUES
 ('owen.baker@harmonygames.co/1852997399660608562','owen.baker@harmonygames.co','x',NULL);
INSERT INTO gmail.gmail_messages (id, thread_id, user_email, from_email, to_json, body_text)
VALUES ('owen.baker@harmonygames.co/<base@x>','owen.baker@harmonygames.co/1852997399660608562',
 'owen.baker@harmonygames.co','PERSON_0024_EMAIL','[{"email": "owen.baker@harmonygames.co", "name": "Owen Baker"}]','hello');
INSERT INTO contacts.contacts VALUES ('Arthur','Blake','arthur.blake@harmonygames.co'),
 ('Martin','Walsh','martin.walsh@harmonygames.co');
INSERT INTO slack.slack_users VALUES
 ('EMPLOYEE_0021_SLACK_ID','Owen Baker','owen.baker@harmonygames.co'),
 ('EMPLOYEE_0025_SLACK_ID','Arthur Blake','arthur.blake@harmonygames.co'),
 ('EMPLOYEE_0038_SLACK_ID','Leonard Hayes','leonard.hayes@harmonygames.co'),
 ('EMPLOYEE_0003_SLACK_ID','Martin Walsh','martin.walsh@harmonygames.co');
INSERT INTO slack.slack_channels VALUES
 ('CCAAF40CA560','mpdm-leonard.hayes--owen.baker--arthur.blake-1',false,false,true,
  '["EMPLOYEE_0021_SLACK_ID","EMPLOYEE_0025_SLACK_ID","EMPLOYEE_0038_SLACK_ID"]',3,NULL),
 ('CENGBOTS','engineering-bots',false,false,false,
  '["EMPLOYEE_0021_SLACK_ID","EMPLOYEE_0025_SLACK_ID","EMPLOYEE_0003_SLACK_ID"]',3,NULL);
INSERT INTO trello.trello_boards VALUES ('b1','UA/BD Pipeline',false);
INSERT INTO gcal.gcal_calendars VALUES ('owen.baker@harmonygames.co','owen.baker@harmonygames.co',true);
INSERT INTO linear.linear_teams VALUES ('team_ENG','ENG',2437);
INSERT INTO linear.linear_users VALUES
 ('usr_4e13bd40cc73d0fc','owen.baker@harmonygames.co','Owen Baker'),
 ('usr_cc3e90160f490686','arthur.blake@harmonygames.co','Arthur Blake'),
 ('usr_martin00000000','martin.walsh@harmonygames.co','Martin Walsh');
`;

function blocks(sql) {
  return sql.split(/\n\s*\n(?=BEGIN;)/).map(b => b.trim()).filter(Boolean);
}

(async () => {
  const db = new PGlite();
  await db.exec("SET TIME ZONE 'UTC'");
  await db.exec(schema);
  await db.exec(base);
  const seed = fs.readFileSync(path.join(ROOT, 'Archive/review_L1_003_owen-llc-attribution/3_author_seed.sql'), 'utf8');
  try { await db.exec(seed); console.log('author seed: OK'); }
  catch (e) { console.log('author seed: ERROR', e.message); process.exit(1); }
  const fix = fs.readFileSync(path.join(ROOT, 'Archive/review_L1_003_owen-llc-attribution/evidence/ours/fix/injection.sql'), 'utf8');
  const parts = fix.split('-- FIX ON TOP OF THE SEED ABOVE'); const bs = blocks(parts[1].slice(parts[1].indexOf('BEGIN;')));
  for (let i = 0; i < bs.length; i++) {
    try { await db.exec(bs[i]); console.log(`fix block ${i + 1}: OK`); }
    catch (e) {
      console.log(`fix block ${i + 1}: ERROR ${e.message}`);
      try { await db.exec('ROLLBACK'); } catch (_) {}
    }
  }
  const q = async (label, sql) => {
    const r = await db.query(sql);
    console.log(`\n### ${label} (${r.rows.length})`);
    for (const row of r.rows) console.log(JSON.stringify(row));
  };
  await q('gmail messages (seeded)', `SELECT id, thread_id, history_id, internal_date,
    date, subject, from_email, from_name, label_ids_json, to_json, reply_to_json,
    in_reply_to, bcc_json, attachments_meta_json, mbox_from, date_parsed_source,
    size_estimate, length(body_text) AS blen, snippet,
    body_text_fts IS NOT NULL AS fts FROM gmail.gmail_messages
    WHERE id <> 'owen.baker@harmonygames.co/<base@x>' ORDER BY date`);
  await q('gmail threads', `SELECT * FROM gmail.gmail_threads ORDER BY id`);
  await q('thread id >> 20 vs internal_date', `SELECT m.subject,
    (split_part(m.thread_id,'/',2)::bigint >> 20) = m.internal_date AS ok
    FROM gmail.gmail_messages m WHERE m.from_name IS NOT NULL`);
  await q('bodies', `SELECT subject, body_text FROM gmail.gmail_messages
    WHERE from_name IS NOT NULL ORDER BY date`);
  await q('headers', `SELECT subject, headers_json FROM gmail.gmail_messages
    WHERE from_name IS NOT NULL ORDER BY date`);
  await q('drive', `SELECT id, name, parents_json, owner_email,
    shared_with_emails_json, drive_id, web_view_link, content_path, size,
    created_time, modified_time, content_text FROM gdrive.drive_files`);
  await q('docs', `SELECT document_id, title, revision_id, drive_file_id,
    created_time, modified_time, body_text = (SELECT content_text FROM
    gdrive.drive_files WHERE id = d.drive_file_id) AS same_body
    FROM gdocs.docs_documents d`);
  await q('slack', `SELECT * FROM slack.slack_messages`);
  await q('slack ts vs created_at', `SELECT ts, extract(epoch FROM created_at)::numeric(20,6)::text AS ep FROM slack.slack_messages`);
  await q('trello', `SELECT (SELECT count(*) FROM trello.trello_cards) AS cards,
    (SELECT count(*) FROM trello.trello_lists) AS lists`);
  await q('gcal', `SELECT * FROM gcal.gcal_events`);
  await q('linear projects', `SELECT * FROM linear.linear_projects`);
  await q('linear project teams', `SELECT * FROM linear.linear_project_teams`);
  await q('linear issues', `SELECT id, uuid, identifier, project_id IS NOT NULL AS inproj,
    state_id, estimate, title, started_at, completed_at, canceled_at,
    created_at, updated_at, time_in_status_minutes FROM linear.linear_issues ORDER BY number`);
  await q('number order vs created_at (expect 0 inversions)', `SELECT count(*) AS inversions FROM linear.linear_issues a JOIN linear.linear_issues b ON b.number = a.number + 1 WHERE b.created_at < a.created_at`);
  await q('updated_at before latest comment (expect 0)', `SELECT count(*) FROM linear.linear_issues i JOIN (SELECT issue_id, max(created_at) mx FROM linear.linear_comments GROUP BY 1) c ON c.issue_id = i.id WHERE c.mx > i.updated_at`);
  await q('.000Z left (expect 0)', `SELECT (SELECT count(*) FROM linear.linear_issues WHERE created_at LIKE '%.000Z' OR updated_at LIKE '%.000Z' OR started_at LIKE '%.000Z' OR completed_at LIKE '%.000Z' OR canceled_at LIKE '%.000Z') + (SELECT count(*) FROM linear.linear_comments WHERE created_at LIKE '%.000Z' OR updated_at LIKE '%.000Z') + (SELECT count(*) FROM linear.linear_projects WHERE created_at LIKE '%.000Z') + (SELECT count(*) FROM linear.linear_project_teams WHERE created_at LIKE '%.000Z') AS n`);
  await q('mintegral left (expect 0)', `SELECT (SELECT count(*) FROM linear.linear_issues WHERE title ILIKE '%mintegral%' OR description ILIKE '%mintegral%' OR title LIKE '%6 networks%' OR description ILIKE '%six UA%') + (SELECT count(*) FROM linear.linear_comments WHERE body ILIKE '%mintegral%') AS n`);
  await q('linear comments', `SELECT id, issue_id, author_id, left(body, 50) AS body,
    created_at FROM linear.linear_comments ORDER BY issue_id, sequence`);
  await q('in-scope points (control)', `WITH lc AS (SELECT DISTINCT ON (c.issue_id)
    c.issue_id, c.body FROM linear.linear_comments c ORDER BY c.issue_id, c.created_at DESC),
    r AS (SELECT i.*, lc.body, (i.state_id IN ('Done','Canceled')) AS closed,
    coalesce(lc.body ~* '^(no, )?post-cutover|dupe', false) AS outs,
    coalesce(substring(lc.body from 'is an? ([0-9]+)')::int, i.estimate) AS eff
    FROM linear.linear_issues i LEFT JOIN lc ON lc.issue_id = i.id
    WHERE i.project_id IS NOT NULL)
    SELECT count(*) AS n, count(*) FILTER (WHERE closed) AS closed,
    sum(eff) FILTER (WHERE NOT closed AND NOT outs AND estimate IS NOT NULL) AS in_scope,
    sum(estimate) FILTER (WHERE NOT closed) AS field_sum FROM r`);
  await q('ENG-4201 description', `SELECT description FROM linear.linear_issues WHERE id = 'ENG-4201'`);
  await q('snowflake CF monthly cost vs spend', `WITH r AS (SELECT to_char("INSTALL_TIME",'YYYY-MM') ym, sum("COST_USD") c FROM snowflake.wh_analytics__marketing__singular_installs_raw GROUP BY 1), a AS (SELECT to_char("INSTALL_TS",'YYYY-MM') ym, sum("COST_USD") c FROM snowflake.wh_analytics__marketing__install_attribution GROUP BY 1), d AS (SELECT to_char("DATE",'YYYY-MM') ym, sum("SPEND_USD") c FROM snowflake.wh_analytics__marketing__ad_spend_daily GROUP BY 1) SELECT r.ym, r.c raw_cost, a.c attr_cost, d.c spend FROM r JOIN a USING (ym) JOIN d USING (ym) ORDER BY 1`);
  await q('CF per-install equality across 3 tables (expect 0 0)', `SELECT (SELECT count(*) FROM snowflake.wh_analytics__marketing__singular_installs_raw s JOIN snowflake.wh_analytics__marketing__install_events e ON e."INSTALL_ID"=s."SINGULAR_ID" WHERE s."COST_USD" IS DISTINCT FROM e."CPI_USD") AS sr_vs_ie, (SELECT count(*) FROM snowflake.wh_analytics__marketing__install_attribution a JOIN snowflake.wh_analytics__marketing__install_events e ON e."INSTALL_ID"=a."INSTALL_ID" WHERE a."COST_USD" IS DISTINCT FROM e."CPI_USD") AS ia_vs_ie`);
  await q('install_events CF month vs spend', `SELECT to_char("DATE",'YYYY-MM') ym, sum("CPI_USD") FROM snowflake.wh_analytics__marketing__install_events WHERE NOT "IS_ORGANIC" GROUP BY 1 ORDER BY 1`);
  await q('calendar copies', `SELECT event_id, calendar_id, ical_uid, attendees_json FROM gcal.gcal_events ORDER BY calendar_id`);
  await q('ENG-4230/4234 text', `SELECT i.id, i.description, (SELECT string_agg(body, ' / ') FROM linear.linear_comments c WHERE c.issue_id = i.id) cm FROM linear.linear_issues i WHERE i.id IN ('ENG-4230','ENG-4234')`);

  await q('LOCAL HOURS outside 08-18 (expect 0 rows)', `WITH x AS (
    SELECT 'owen comment '||c.issue_id k, (c.created_at::timestamptz AT TIME ZONE 'America/El_Salvador') l FROM linear.linear_comments c WHERE c.author_id='usr_4e13bd40cc73d0fc'
    UNION ALL SELECT 'arthur comment '||c.issue_id, (c.created_at::timestamptz AT TIME ZONE 'America/New_York') FROM linear.linear_comments c WHERE c.author_id='usr_cc3e90160f490686'
    UNION ALL SELECT 'issue created '||i.id, (i.created_at::timestamptz AT TIME ZONE 'America/El_Salvador') FROM linear.linear_issues i
    UNION ALL SELECT 'issue started '||i.id, (i.started_at::timestamptz AT TIME ZONE 'America/El_Salvador') FROM linear.linear_issues i WHERE i.started_at IS NOT NULL
    UNION ALL SELECT 'issue completed '||i.id, (i.completed_at::timestamptz AT TIME ZONE 'America/El_Salvador') FROM linear.linear_issues i WHERE i.completed_at IS NOT NULL
    UNION ALL SELECT 'arthur mail '||m.subject, (m.date AT TIME ZONE 'America/New_York') FROM gmail.gmail_messages m WHERE m.from_name='arthur blake'
    UNION ALL SELECT 'slack '||m.id, (m.created_at AT TIME ZONE 'America/New_York') FROM slack.slack_messages m
    UNION ALL SELECT 'gcal created '||e.event_id, (e.created AT TIME ZONE 'America/New_York') FROM gcal.gcal_events e)
    SELECT k, l::text FROM x WHERE extract(hour FROM l) < 8 OR extract(hour FROM l) >= 18 ORDER BY 1`);
  await q('dana/rachel local (PT)', `SELECT subject, (date AT TIME ZONE 'America/Los_Angeles')::text FROM gmail.gmail_messages WHERE from_name IN ('Dana Whitfield','Rachel Ng')`);
  await q('thread id >> 20 = internal_date (expect all true)', `SELECT subject, date::text, (split_part(thread_id,'/',2)::bigint >> 20) = internal_date ok, (headers_json LIKE '%'||split_part(thread_id,'/',2)||'%') hdr_ok, mbox_from FROM gmail.gmail_messages WHERE from_name IS NOT NULL ORDER BY date`);
  await q('orphan threads (expect 0)', `SELECT count(*) FROM gmail.gmail_threads t WHERE NOT EXISTS (SELECT 1 FROM gmail.gmail_messages m WHERE m.thread_id=t.id)`);
  await q('renumber', `SELECT (SELECT count(*) FROM linear.linear_issues WHERE id LIKE 'ENG-42__') eng42, (SELECT count(*) FROM linear.linear_issues WHERE number BETWEEN 2438 AND 2478) eng24, (SELECT min(id)||'..'||max(id) FROM linear.linear_issues) ids, (SELECT count(*) FROM linear.linear_comments WHERE body LIKE '%ENG-42%' OR issue_id LIKE 'ENG-42%') old_refs, (SELECT issue_counter FROM linear.linear_teams WHERE key='ENG') counter, (SELECT count(*) FROM linear.linear_issues WHERE identifier<>id) id_ne_ident`);
  await q('comment refs now', `SELECT issue_id, body FROM linear.linear_comments WHERE body LIKE '%ENG-%' ORDER BY issue_id`);
  await q('order checks after retime', `SELECT (SELECT c.created_at FROM linear.linear_comments c JOIN linear.linear_issues i ON i.id=c.issue_id WHERE i.title LIKE 'iOS SKAN 4%') AS eng_skan_comment, (SELECT date::text FROM gmail.gmail_messages WHERE subject LIKE 'LLC attribution%') AS method_email, (SELECT date::text FROM gmail.gmail_messages WHERE subject='LLC tooling budget') AS limit_email, (SELECT created_at::text FROM slack.slack_messages) slack, (SELECT max(created_at) FROM linear.linear_comments) last_comment`);
  await q('linear team counter', `SELECT * FROM linear.linear_teams`);
})();
