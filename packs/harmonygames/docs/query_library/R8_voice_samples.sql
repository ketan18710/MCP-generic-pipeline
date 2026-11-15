WITH q(k, sid, em) AS (
  VALUES {{SENDER_ROWS}}
),
w(word) AS (
  VALUES {{WORD_ROWS}}
),
s AS (
  SELECT q.k, m.created_at AS at, m.text, c.is_im OR c.is_mpim AS dm,
    row_number() OVER (PARTITION BY q.k ORDER BY m.created_at DESC) AS rn
  FROM q JOIN slack.slack_messages m ON m.user_id = q.sid
  JOIN slack.slack_channels c ON c.id = m.channel_id
  WHERE m.created_at < timestamptz '{{UNIVERSE_DATE}}'
    AND m.created_at >=
      timestamptz '{{UNIVERSE_DATE}}' - interval '365 days'
    AND length(m.text) > 0 AND m.subtype IS NULL
),
o(k, svc, at, x) AS (
  SELECT q.k, 'mail', to_char(g.date, 'YYYY-MM-DD HH24:MI'),
    coalesce(g.subject, '-') || ' | '
    || regexp_replace(coalesce(g.body_text, ''), '\s+', ' ', 'g')
  FROM q JOIN (SELECT DISTINCT ON (split_part(id, '/', 2)) *
    FROM gmail.gmail_messages) g ON lower(g.from_email) = q.em
  UNION ALL
  SELECT q.k, 'linear', left(c.created_at, 16), c.body
  FROM q JOIN linear.linear_users l ON lower(l.email) = q.em
  JOIN linear.linear_comments c ON c.author_id = l.id
  UNION ALL
  SELECT q.k, 'github', to_char(c.created_at, 'YYYY-MM-DD HH24:MI'),
    c.body
  FROM q JOIN github.github_users u ON lower(u.email) = q.em
  JOIN github.github_pr_comments c ON c.author_login = u.login
),
oo AS (
  SELECT o.*, row_number() OVER (PARTITION BY o.k, o.svc
    ORDER BY o.at DESC) AS rn
  FROM o WHERE o.at < '{{UNIVERSE_DATE}}'
)
SELECT 'a_control' AS sec, q.k AS k,
  count(s.k) || ' msgs in 365d expect_nonzero_or_query_is_wrong' AS v
FROM q LEFT JOIN s ON s.k = q.k GROUP BY q.k
UNION ALL
SELECT 'b_style', s.k, 'n=' || count(*)
  || ' lower_start=' || round(avg((s.text ~ '^[a-z]')::int), 2)
  || ' curly_apos='
  || round(avg((s.text LIKE '%' || chr(8217) || '%')::int), 2)
  || ' straight_apos=' || round(avg((s.text LIKE '%''%')::int), 2)
  || ' u_for_you=' || round(avg((s.text ~* '(^| )u( |$)')::int), 2)
  || ' emoji=' || round(avg((s.text ~ ':[a-z0-9_+-]+:')::int), 2)
  || ' ends_punct=' || round(avg((s.text ~ '[.!?]$')::int), 2)
  || ' median_len=' || percentile_cont(0.5) WITHIN GROUP (
    ORDER BY length(s.text))
  || ' dm_share=' || round(avg(s.dm::int), 2)
FROM s GROUP BY s.k
UNION ALL
SELECT 'c_sample', s.k || ' ' || to_char(s.at, 'YYYY-MM-DD HH24:MI')
  || CASE WHEN s.dm THEN ' dm' ELSE ' ch' END, left(s.text, 160)
FROM s WHERE s.rn <= {{PER_SENDER}}
UNION ALL
SELECT 'd_words', s.k || ' ' || w.word,
  count(*) FILTER (WHERE s.text ~* ('\m' || w.word || '\M')) || ' of '
  || count(*) || ' msgs'
FROM s CROSS JOIN w GROUP BY s.k, w.word
UNION ALL
SELECT 'e_other_' || oo.svc, oo.k || ' ' || left(oo.at, 10),
  left(oo.x, 150)
FROM oo WHERE oo.rn <= {{OTHER_PER_SENDER}}
ORDER BY 1, 2;
