WITH t(g, r) AS (
  VALUES ('g01', 'medal.?ribbon'), ('g02', 'victory.?ribbon'),
    ('g03', 'star.?banner'), ('g04', 'spark.?trail'),
    ('g05', 'slot.?sparkle'), ('g06', 'match.?glint'),
    ('g07', 'slot.?effect'), ('g08', 'three star thing'),
    ('g09', 'screen.?edge.?flash'), ('g10', 'co-?op sticker|sticker.?menu'),
    ('g11', 'g.nl.k damga|damga i.i'), ('g12', 'mystery.?crate'),
    ('g13', 'combo.?freeze|freeze.?crystal'),
    ('g14', 'puddle.?ring|hazard.?puddle'),
    ('g15', 'revive.?token|kalpli alt'), ('g16', 'endless.?wave|wave.?beacon'),
    ('g17', 'squad.?emote|emote.?wheel'),
    ('g18', 'shield.?break|break.?overlay'),
    ('g19', 'streak.?stamp|daily.?stamp'), ('g20', 'devam ekran'),
    ('g21', 'long green'), ('k01', 'maracas'), ('k02', 'cheerleader'),
    ('k03', 'motorcycle helmet'), ('k04', 'zom-1[0-9][0-9]')
),
vc AS (
  SELECT c.id FROM slack.slack_channels c
  WHERE c.members_json LIKE '%"EMPLOYEE_0009_SLACK_ID"%'
),
pr AS (
  SELECT q.id, q.number AS no, q.title, q.body, q.created_at
  FROM github.github_pull_requests q
  JOIN github.github_repositories o ON o.id = q.repo_id
  WHERE o.name = 'match3d'
),
x AS (
  SELECT CASE WHEN m.channel_id IN (SELECT id FROM vc) THEN 'sl_mem'
    ELSE 'sl_hid' END AS src, m.channel_id || ' ' || m.ts AS ref,
    m.created_at AS d, coalesce(m.text, '') || ' '
    || coalesce(m.files_json, '') || ' '
    || coalesce(m.attachments_json, '') AS tx
  FROM slack.slack_messages m
  UNION ALL
  SELECT 'gh', no::text, created_at,
    coalesce(title, '') || ' ' || coalesce(body, '') FROM pr
  UNION ALL
  SELECT 'gh', pr.no::text || ' c', e.created_at, coalesce(e.body, '')
  FROM pr JOIN github.github_pr_comments e ON e.pr_id = pr.id
  UNION ALL
  SELECT 'gh', pr.no::text || ' r', v.submitted_at, coalesce(v.body, '')
  FROM pr JOIN github.github_reviews v ON v.pr_id = pr.id
  UNION ALL
  SELECT 'gh', pr.no::text || ' rc', e.created_at, coalesce(e.body, '')
  FROM pr JOIN github.github_review_comments e ON e.pr_id = pr.id
  UNION ALL
  SELECT 'li', i.identifier, NULL::timestamptz,
    i.title || ' ' || coalesce(i.description, '') FROM linear.linear_issues i
  UNION ALL
  SELECT 'li', 'cm ' || c.id, NULL::timestamptz, coalesce(c.body, '')
  FROM linear.linear_comments c
  UNION ALL
  SELECT CASE WHEN g.from_email LIKE '%harmonygames%' THEN 'ml_hg'
    WHEN g.from_email ~ '(github|linear)' THEN 'ml_ntf' ELSE 'ml_oth' END,
    split_part(g.user_email, '@', 1) || ' ' || coalesce(g.subject, ''),
    g.date, coalesce(g.subject, '') || ' ' || coalesce(g.body_text, '')
  FROM gmail.gmail_messages g
  UNION ALL
  SELECT 'dr', f.name, NULL::timestamptz, coalesce(f.name, '')
  FROM gdrive.drive_files f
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
SELECT 'a_control' AS sec, 'expect_1_m3_pr462' AS k, count(*)::text AS v
FROM pr WHERE no = 462
UNION ALL
SELECT 'b_n', g || ' ' || src, count(*)::text FROM h GROUP BY 1, 2
UNION ALL
(SELECT 'c_hit', g || ' ' || src || ' ' || left(ref, 70),
  coalesce(to_char(d, 'YYYY-MM-DD HH24:MI'), '-') || ' | '
  || coalesce(substring(tx FROM '(.{0,80}' || r || '.{0,80})'), '')
FROM h WHERE src <> 'ml_oth' AND g LIKE 'g%'
ORDER BY g, d DESC NULLS LAST LIMIT 300)
ORDER BY 1, 2;
