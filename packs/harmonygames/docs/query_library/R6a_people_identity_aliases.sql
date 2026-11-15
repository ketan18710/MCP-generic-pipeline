WITH q(k, sid, em, fn, ln) AS (
  VALUES {{PEOPLE_ROWS}}
),
a(re) AS (
  VALUES ('({{ALIAS_RE}})')
),
al(src, v) AS (
  SELECT 'slack', lower(z[1]) FROM slack.slack_messages m, a,
    regexp_matches(m.text, a.re, 'gi') z
  UNION ALL
  SELECT 'linear', lower(z[1]) FROM linear.linear_issues i, a,
    regexp_matches(i.title || ' ' || coalesce(i.description, ''),
      a.re, 'gi') z
  UNION ALL
  SELECT 'trello', lower(z[1]) FROM trello.trello_cards c, a,
    regexp_matches(c.name || ' ' || coalesce(c."desc", ''),
      a.re, 'gi') z
  UNION ALL
  SELECT 'github_pr', lower(z[1]) FROM github.github_pull_requests r, a,
    regexp_matches(coalesce(r.title, '') || ' ' || coalesce(r.head_ref, '')
      || ' ' || coalesce(r.body, ''), a.re, 'gi') z
  UNION ALL
  SELECT 'github_branch', lower(z[1]) FROM github.github_branches b, a,
    regexp_matches(b.name, a.re, 'gi') z
  UNION ALL
  SELECT 'confluence', lower(z[1]) FROM confluence.confluence_pages g, a,
    regexp_matches(g.title || ' ' || g.body, a.re, 'gi') z
)
SELECT 'a_control' AS sec, q.k AS k,
  'slack_user_rows=' || count(u.id) || ' expect_1_or_query_is_wrong' AS v
FROM q LEFT JOIN slack.slack_users u ON u.id = q.sid GROUP BY q.k
UNION ALL
SELECT 'b_slack_names', q.k, string_agg(u.id || ' ' || coalesce(u.real_name,
  '-') || ' / ' || coalesce(u.display_name, '-') || ' / ' || coalesce(u.name,
  '-') || ' ' || coalesce(u.email, '-') || ' del=' || u.deleted || ' tz='
  || u.timezone, '; ')
FROM q JOIN slack.slack_users u ON u.real_name ILIKE '%' || q.fn || '%'
  OR u.display_name ILIKE q.fn || '%' OR u.email ILIKE q.fn || '%'
GROUP BY q.k
UNION ALL
SELECT 'c_contacts', q.k, count(*) || ' rows: ' || string_agg(c.first_name
  || ' ' || c.last_name || ' ' || coalesce(c.email, '-') || ' '
  || coalesce(c.status, '-'), '; ')
FROM q JOIN contacts.contacts c ON c.first_name ILIKE q.fn
  OR c.last_name ILIKE q.ln GROUP BY q.k
UNION ALL
SELECT 'd_ids', q.k, 'linear=' || coalesce((SELECT string_agg(l.id
  || ' active=' || l.is_active, ',') FROM linear.linear_users l
  WHERE lower(l.email) = q.em), 'NONE')
  || ' github=' || coalesce((SELECT string_agg(g.login, ',')
    FROM github.github_users g WHERE lower(g.email) = q.em), 'NONE')
  || ' trello=' || coalesce((SELECT string_agg(t.id, ',')
    FROM trello.trello_members t WHERE t."fullName" ILIKE q.fn || ' '
      || q.ln), 'NONE')
  || ' confluence=' || coalesce((SELECT string_agg(c.id || ' active='
    || c.is_active, ',') FROM confluence.confluence_users c
    WHERE lower(c.email) = q.em), 'NONE')
FROM q
UNION ALL
SELECT 'e_mail_names', q.k, string_agg(DISTINCT coalesce(g.from_name, '-')
  || ' <' || g.from_email || '>', '; ')
FROM q JOIN gmail.gmail_messages g ON lower(g.from_email) = q.em
  OR g.from_name ILIKE q.fn || ' ' || q.ln GROUP BY q.k
UNION ALL
SELECT 'f_alias', al.v, count(*) || ' hits: ' || string_agg(DISTINCT al.src,
  ',')
FROM al GROUP BY al.v
UNION ALL
SELECT 'g_masked', 'person_tokens_in_slack', count(*)::text
FROM slack.slack_messages m WHERE m.text ~ '\[(PERSON|ORG)_NAME_[0-9]+\]'
ORDER BY 1, 2;
