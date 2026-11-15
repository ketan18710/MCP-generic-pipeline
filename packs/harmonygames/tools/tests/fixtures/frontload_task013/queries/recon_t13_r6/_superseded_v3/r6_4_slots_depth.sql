WITH p(ch, dy) AS (
  VALUES ('D079SND6FJ8', '2025-08-05'), ('D079SND6FJ8', '2025-08-06'),
    ('D079SND6FJ8', '2025-08-07'), ('D079SND6FJ8', '2025-08-12'),
    ('D076Y0SDV18', '2025-07-15'), ('D076Y0SDV18', '2025-07-17'),
    ('D076Y0SDV18', '2025-07-21'), ('D076Y0SDV18', '2025-07-24'),
    ('C80A50119914', '2025-07-15'), ('C80A50119914', '2025-07-16'),
    ('C80A50119914', '2025-07-17'), ('C80A50119914', '2025-07-18'),
    ('C08R8CHB0QL', '2025-08-01'), ('C08R8CHB0QL', '2025-08-05'),
    ('C08R8CHB0QL', '2025-09-26'), ('C08R8CHB0QL', '2025-09-29'),
    ('C08R6BF4ENN', '2025-09-30'), ('C08R6BF4ENN', '2025-10-01')
),
q(ch, t) AS (
  VALUES ('D079SND6FJ8', '2025-08-05 12:00+00'),
    ('D079SND6FJ8', '2025-08-12 12:00+00'),
    ('D076Y0SDV18', '2025-07-15 12:00+00'),
    ('D076Y0SDV18', '2025-07-24 12:00+00'),
    ('C80A50119914', '2025-07-15 12:00+00'),
    ('C80A50119914', '2025-07-17 12:00+00'),
    ('C80A50119914', '2025-07-18 18:00+00')
),
m AS (
  SELECT x.channel_id AS ch, x.ts, x.created_at AS ca,
    coalesce(x.thread_ts_legacy, '-') AS tl,
    coalesce(substr(x.user_id, 10, 4), 'bot') AS u
  FROM slack.slack_messages x
  WHERE x.channel_id IN ('D079SND6FJ8', 'D076Y0SDV18', 'C80A50119914',
      'C08R8CHB0QL', 'C08R6BF4ENN')
    AND x.created_at >= timestamptz '2025-07-01'
    AND x.created_at < timestamptz '2025-10-01 07:00+00'
),
a AS (
  SELECT substr(x.user_id, 10, 4) AS u, x.created_at AS ca
  FROM slack.slack_messages x
  WHERE x.user_id ~ '^EMPLOYEE_00(12|26|09|33|16|05)_SLACK_ID$'
    AND x.created_at >= timestamptz '2025-07-14'
    AND x.created_at < timestamptz '2025-10-01 07:00+00'
)
SELECT 'a_control' AS sec, 'msgs_since_0701 ' || ch AS k,
  count(*)::text AS v
FROM m GROUP BY ch
UNION ALL
SELECT 'b_cnt', ch || ' ' || to_char(ca, 'YYYY-MM-DD'), count(*)::text
FROM m WHERE ch NOT IN ('C08R8CHB0QL', 'C08R6BF4ENN')
GROUP BY ch, to_char(ca, 'YYYY-MM-DD')
UNION ALL
SELECT 'b_day', p.ch || ' ' || p.dy, count(m.ts) || ' | '
  || coalesce(string_agg(to_char(m.ca, 'HH24:MI:SS') || ' ' || m.u
  || CASE WHEN m.tl NOT IN ('-', m.ts) THEN 'r' ELSE '' END, ', '
  ORDER BY m.ts), '')
FROM p LEFT JOIN m ON m.ch = p.ch AND m.ca >= p.dy::timestamptz
  AND m.ca < p.dy::timestamptz + interval '1 day'
GROUP BY 2
UNION ALL
SELECT 'c_depth', q.ch || ' after ' || q.t,
  (SELECT count(*) FROM m WHERE m.ch = q.ch
    AND m.ca > q.t::timestamptz)::text
FROM q
UNION ALL
SELECT 'd_act', u || ' ' || to_char(ca, 'YYYY-MM-DD'),
  count(*) || ' ' || to_char(min(ca), 'HH24:MI') || '-'
  || to_char(max(ca), 'HH24:MI')
FROM a WHERE to_char(ca, 'YYYY-MM-DD') IN ('2025-07-15', '2025-07-17',
    '2025-07-21', '2025-07-24', '2025-07-29', '2025-07-30', '2025-07-31',
    '2025-08-05', '2025-08-06', '2025-08-07', '2025-08-12', '2025-09-26',
    '2025-09-29', '2025-09-30')
GROUP BY u, to_char(ca, 'YYYY-MM-DD')
ORDER BY 1, 2;
