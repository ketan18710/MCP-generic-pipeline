WITH t(g, r) AS (
  VALUES ('f01',
      '(revive|mercy) (token|coin|medal)|canlanma jeton|kalpli alt.n'),
    ('f02', 'trophy vault|vault chest|sezon sand...'),
    ('f03',
      '(boss|raid) (enrage|berserk) (timer|clock|dial)|patron saya.'),
    ('f04', '(daily|login) (streak|calendar) (stamp|seal)|g.nl.k damga'),
    ('f05', '(mystery|lucky) (key|lockbox|crate)|gizemli anahtar'),
    ('f06', '(hazard|acid|poison) (puddle|pool|tile) (ring|border|frame)'),
    ('f07', '(shield|armor) (break|shatter|crack) (overlay|frame|icon)'),
    ('f08', '(squad|clan|team) (emote|sticker) (wheel|tray|drawer)'),
    ('f09', '(endless|horde) (wave|radar|compass) (beacon|banner|dial)'),
    ('f10', '(combo|chain) (freeze|ice) (crystal|frame|border)'),
    ('f11', 'lava ?lamps?'),
    ('f12', 'bird ?houses?'),
    ('f13', 'metronomes?'),
    ('f14', 'gumballs?|harmonicas?|hourglasses?|sundials?')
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
  SELECT 'gh', pr.no::text, e.created_at, coalesce(e.body, '')
  FROM pr JOIN github.github_pr_comments e ON e.pr_id = pr.id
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
FROM h WHERE src <> 'ml_oth' ORDER BY g, d DESC NULLS LAST LIMIT 400)
ORDER BY 1, 2;
