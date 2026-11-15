WITH t(g, r) AS (
  VALUES ('b01', 'milestone chest'), ('b02', 'cracked glass'),
    ('b03', 'glass layer'), ('b04', 'big fights?'),
    ('b05', 'ye.il efekt'), ('b06', 'fights at the end'),
    ('b07', 'purple one'), ('b08', 'long green one')
),
vc AS (
  SELECT c.id FROM slack.slack_channels c
  WHERE c.members_json LIKE '%"EMPLOYEE_0009_SLACK_ID"%'
),
x AS (
  SELECT CASE WHEN m.channel_id IN (SELECT id FROM vc) THEN 'sl_mem'
    ELSE 'sl_hid' END AS src, m.channel_id || ' ' || m.ts AS ref,
    m.created_at AS d, coalesce(m.text, '') || ' '
    || coalesce(m.files_json, '') || ' '
    || coalesce(m.attachments_json, '') AS tx
  FROM slack.slack_messages m
  UNION ALL
  SELECT 'gh', q.number::text, q.created_at,
    coalesce(q.title, '') || ' ' || coalesce(q.body, '')
  FROM github.github_pull_requests q
  UNION ALL
  SELECT 'gh', e.pr_id::text, e.created_at, coalesce(e.body, '')
  FROM github.github_pr_comments e
  UNION ALL
  SELECT 'li', i.identifier, NULL::timestamptz,
    i.title || ' ' || coalesce(i.description, '') FROM linear.linear_issues i
  UNION ALL
  SELECT CASE WHEN g.from_email LIKE '%harmonygames%' THEN 'ml_hg'
    WHEN g.from_email ~ '(github|linear)' THEN 'ml_ntf' ELSE 'ml_oth' END,
    split_part(g.user_email, '@', 1) || ' ' || coalesce(g.subject, ''),
    g.date, coalesce(g.subject, '') || ' ' || coalesce(g.body_text, '')
  FROM gmail.gmail_messages g
  UNION ALL
  SELECT 'dc', d.title, NULL::timestamptz,
    coalesce(d.title, '') || ' ' || coalesce(d.body_text, '')
  FROM gdocs.docs_documents d
),
h AS (
  SELECT t.g, t.r, x.src, x.ref, x.d,
    lower(regexp_replace(x.tx, '\s+', ' ', 'g')) AS tx
  FROM x JOIN t ON lower(x.tx) ~ t.r
  WHERE x.d IS NULL OR x.d < timestamptz '2025-10-01 07:00+00'
)
SELECT 'a_control' AS sec, 'expect_1_stun_root' AS k, count(*)::text AS v
FROM slack.slack_messages s WHERE s.channel_id = 'C08R8CHB0QL'
  AND s.ts = '1753868743.744179'
UNION ALL
SELECT 'b_n', g || ' ' || src, count(*)::text FROM h GROUP BY 1, 2
UNION ALL
(SELECT 'c_hit', g || ' ' || src || ' ' || left(ref, 40),
  coalesce(to_char(d, 'YYYY-MM-DD HH24:MI'), '-') || ' | '
  || coalesce(substring(tx FROM '(.{0,60}' || r || '.{0,60})'), '')
FROM h WHERE src <> 'ml_oth' ORDER BY g, d DESC NULLS LAST LIMIT 120)
UNION ALL
SELECT 'd_thr', s.ts, to_char(s.created_at, 'MM-DD HH24:MI:SS') || ' '
  || coalesce(substr(s.user_id, 10, 4), 'bot') || ' rc=' || s.reply_count
  || ' | ' || left(regexp_replace(coalesce(s.text, ''), '\s+', ' ', 'g'), 70)
FROM slack.slack_messages s WHERE s.channel_id = 'C08R8CHB0QL'
  AND (s.ts = '1753868743.744179'
    OR s.thread_ts_legacy = '1753868743.744179')
ORDER BY 1, 2;
