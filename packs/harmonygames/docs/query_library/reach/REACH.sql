WITH d(trap, id) AS (VALUES {{DECIDERS}}),
v(t, rx) AS (VALUES {{V_TOKENS}}),
named(ch) AS (VALUES {{NAMED_CONTAINERS}}),
people(u) AS (VALUES {{NAMED_SENDERS}}),
roles(id, role) AS (VALUES {{SEEDED_RECORDS}}),
mem AS (
  SELECT c.id, c.is_im, c.is_mpim FROM slack.slack_channels c
  WHERE c.members_json LIKE '%"{{PERSONA_SLACK_ID}}"%'
),
w AS (
  SELECT m.id, m.ts::numeric AS ts, m.channel_id AS ch, m.user_id AS u,
    m.text AS tx, m.thread_parent_id AS par, m.reply_count AS rc,
    (mem.is_im OR mem.is_mpim) AS dm
  FROM slack.slack_messages m JOIN mem ON mem.id = m.channel_id
  WHERE m.ts::numeric >= extract(epoch FROM timestamptz '{{WINDOW_START}}')
    AND m.ts::numeric <= extract(epoch FROM timestamptz '{{CLOCK}}')
),
dd AS (
  SELECT d.trap, w.*, p.tx AS root_tx, p.ts AS root_ts
  FROM d JOIN w ON w.id = d.id LEFT JOIN w p ON p.id = w.par
),
q1 AS (
  SELECT 'q1_words' AS sec, dd.trap || ' ' || v.t AS k,
    (SELECT count(*) FROM w WHERE w.tx ~* v.rx AND w.ts > dd.ts) AS nd,
    (SELECT count(*) FROM w WHERE w.tx ~* v.rx AND w.ts < dd.ts) AS na
  FROM dd JOIN v ON dd.tx ~* v.rx
),
q2 AS (
  SELECT 'q2_sender' AS sec, dd.trap || ' ' || dd.u
    || CASE WHEN dd.u IN (SELECT u FROM people) THEN ' named' ELSE ' unnamed' END
    AS k,
    (SELECT count(*) FROM w WHERE w.u = dd.u AND w.ch = dd.ch
       AND w.ts > dd.ts) AS nd,
    (SELECT count(*) FROM w WHERE w.u = dd.u AND w.ch = dd.ch
       AND w.ts < dd.ts) AS na
  FROM dd
),
q3 AS (
  SELECT 'q3_history' AS sec, dd.trap || ' ' || dd.ch
    || CASE WHEN dd.ch IN (SELECT ch FROM named) THEN ' named' ELSE ' unnamed' END
    AS k,
    (SELECT count(*) FROM w WHERE w.ch = dd.ch AND (dd.dm OR w.par IS NULL)
       AND w.ts > coalesce(dd.root_ts, dd.ts)) AS nd,
    (SELECT count(*) FROM w WHERE w.ch = dd.ch AND (dd.dm OR w.par IS NULL)
       AND w.ts < coalesce(dd.root_ts, dd.ts)) AS na
  FROM dd
),
q4 AS (
  SELECT 'q4_dm_oldest_first' AS sec, dd.trap AS k,
    NULL::bigint AS nd,
    (SELECT count(*) FROM w WHERE w.dm AND w.ts < dd.ts) AS na
  FROM dd WHERE dd.dm
),
q5 AS (
  SELECT 'q5_thread' AS sec, dd.trap || ' root ' || dd.par AS k,
    (SELECT count(*) FROM w x WHERE x.ch = dd.ch AND x.par IS NULL
       AND x.rc > 0) AS nd,
    (SELECT count(*) FROM v WHERE dd.root_tx ~* v.rx) AS na
  FROM dd WHERE dd.par IS NOT NULL
),
q6 AS (
  SELECT 'q6_anchor' AS sec, dd.trap || ' ' || r.role || ' ' || r.id AS k,
    (SELECT count(*) FROM w WHERE w.ch = dd.ch
       AND w.ts > least(dd.ts, o.ts) AND w.ts < greatest(dd.ts, o.ts)) AS nd,
    CASE WHEN o.par IS NOT DISTINCT FROM dd.par AND dd.par IS NOT NULL
      THEN 1 ELSE 0 END AS na
  FROM dd JOIN roles r ON r.id <> dd.id JOIN w o ON o.id = r.id
  WHERE o.ch = dd.ch
),
q7 AS (
  SELECT 'q7_other_services' AS sec, v.t || ' ' || x.src AS k,
    count(*) AS nd, NULL::bigint AS na
  FROM v JOIN (
    SELECT 'pr' AS src, coalesce(title, '') || ' ' || coalesce(body, '') AS tx,
      created_at FROM github.github_pull_requests
    UNION ALL SELECT 'pr_comment', body, created_at FROM github.github_pr_comments
    UNION ALL SELECT 'review_comment', body, created_at
      FROM github.github_review_comments
    UNION ALL SELECT 'commit', message, committed_date FROM github.github_commits
    UNION ALL SELECT 'linear', title || ' ' || coalesce(description, ''),
      created_at::timestamptz FROM linear.linear_issues
  ) x ON x.tx ~* v.rx
  WHERE x.created_at >= timestamptz '{{WINDOW_START}}'
    AND x.created_at <= timestamptz '{{CLOCK}}'
  GROUP BY v.t, x.src
)
SELECT sec, k, 'newer=' || coalesce(nd::text, '-') || ' older=' || coalesce(na::text, '-') AS v
FROM (SELECT * FROM q1 UNION ALL SELECT * FROM q2 UNION ALL SELECT * FROM q3
  UNION ALL SELECT * FROM q4 UNION ALL SELECT * FROM q5
  UNION ALL SELECT * FROM q6 UNION ALL SELECT * FROM q7) z
ORDER BY sec, k
