WITH p(ch, dy) AS (
  VALUES ('C08R8CHB0QL', '2025-07-16'), ('C08R8CHB0QL', '2025-07-19'),
    ('C08R8CHB0QL', '2025-07-20'), ('C08R8CHB0QL', '2025-07-21'),
    ('C08R8CHB0QL', '2025-07-22'), ('C08R8CHB0QL', '2025-07-23'),
    ('C08R8CHB0QL', '2025-08-05'), ('C08R8CHB0QL', '2025-08-06'),
    ('C08R8CHB0QL', '2025-08-09'), ('C08R8CHB0QL', '2025-08-13'),
    ('C08R8CHB0QL', '2025-08-15'), ('C08R8CHB0QL', '2025-08-16'),
    ('C08R8CHB0QL', '2025-08-19'), ('C08R8CHB0QL', '2025-08-20'),
    ('C08R8CHB0QL', '2025-08-22'), ('C08R8CHB0QL', '2025-08-25'),
    ('C08R8CHB0QL', '2025-08-26'), ('C08R8CHB0QL', '2025-08-27'),
    ('C08R8CHB0QL', '2025-08-28'), ('C08R8CHB0QL', '2025-07-24'),
    ('C08R8CHB0QL', '2025-07-25'), ('C08R8CHB0QL', '2025-09-02'),
    ('C08R8CHB0QL', '2025-09-03'), ('C08R8CHB0QL', '2025-09-04'),
    ('C08R6BF4ENN', '2025-09-30'), ('C08R6BF4ENN', '2025-10-01')
),
m AS (
  SELECT x.channel_id AS ch, x.ts, x.created_at AS ca,
    coalesce(x.thread_ts_legacy, '-') AS tl,
    coalesce(substr(x.user_id, 10, 4), 'bot') AS u
  FROM slack.slack_messages x
  WHERE x.channel_id IN ('C08R8CHB0QL', 'C08R6BF4ENN')
    AND x.created_at >= timestamptz '2025-07-01'
    AND x.created_at < timestamptz '2025-10-01 07:00+00'
),
a AS (
  SELECT substr(x.user_id, 10, 4) AS u, x.created_at AS ca
  FROM slack.slack_messages x
  WHERE x.user_id ~ '^EMPLOYEE_00(05|09|16|02|33|38|12|26)_SLACK_ID$'
    AND x.created_at >= timestamptz '2025-07-16'
    AND x.created_at < timestamptz '2025-10-01 07:00+00'
)
SELECT 'a_control' AS sec, 'msgs_since_0701 ' || ch AS k,
  count(*)::text AS v
FROM m GROUP BY ch
UNION ALL
SELECT 'b_day', p.ch || ' ' || p.dy, count(m.ts) || ' | '
  || coalesce(string_agg(to_char(m.ca, 'HH24:MI:SS') || ' ' || m.u
  || CASE WHEN m.tl NOT IN ('-', m.ts) THEN 'r' ELSE '' END, ', '
  ORDER BY m.ts), '')
FROM p LEFT JOIN m ON m.ch = p.ch AND m.ca >= p.dy::timestamptz
  AND m.ca < p.dy::timestamptz + interval '1 day'
GROUP BY 2
UNION ALL
SELECT 'd_act', u || ' ' || to_char(ca, 'YYYY-MM-DD'),
  count(*) || ' ' || to_char(min(ca), 'HH24:MI') || '-'
  || to_char(max(ca), 'HH24:MI')
FROM a WHERE to_char(ca, 'MM-DD') IN ('07-16', '07-17', '07-18', '07-19',
    '07-21', '07-22', '07-23', '07-28', '07-29', '07-30', '07-31', '08-04',
    '08-05', '08-06', '08-07', '08-08', '08-11', '08-12', '08-13', '08-14',
    '08-15', '08-18', '08-19', '08-20', '08-21', '08-22', '08-25', '08-26',
    '08-27', '08-28', '07-24', '07-25', '09-02', '09-03', '09-04', '09-30')
GROUP BY u, to_char(ca, 'YYYY-MM-DD')
UNION ALL
SELECT 'b_cnt', to_char(ca, 'YYYY-MM-DD'), count(*) || ' all, '
  || count(*) FILTER (WHERE tl IN ('-', ts)) || ' top'
FROM m WHERE ch = 'C08R8CHB0QL' GROUP BY to_char(ca, 'YYYY-MM-DD')
ORDER BY 1, 2;
