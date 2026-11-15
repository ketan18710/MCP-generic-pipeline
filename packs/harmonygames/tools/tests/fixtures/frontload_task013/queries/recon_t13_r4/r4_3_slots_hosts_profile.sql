WITH p(dy) AS (
  VALUES ('2025-07-17'), ('2025-07-18'), ('2025-07-29'), ('2025-07-30'),
    ('2025-08-07'), ('2025-08-08')
),
m AS (
  SELECT x.ts, x.created_at AS ca, x.user_id AS uid,
    coalesce(x.thread_ts_legacy, '-') AS tl,
    coalesce(substr(x.user_id, 10, 4), 'bot') AS u,
    left(regexp_replace(coalesce(x.text, ''), '\s+', ' ', 'g'), 60) AS tx
  FROM slack.slack_messages x
  WHERE x.channel_id = 'C08R8CHB0QL'
    AND x.created_at >= timestamptz '2025-07-17'
    AND x.created_at < timestamptz '2025-08-09'
),
h(ts) AS (
  VALUES ('1752748474.088489'), ('1752790834.824279'),
    ('1753801046.425799'), ('1754579213.783579'), ('1754409885.078209')
),
v AS (
  SELECT x.channel_id AS ch, coalesce(x.text, '') AS tx, x.created_at AS ca
  FROM slack.slack_messages x
  WHERE x.user_id = 'EMPLOYEE_0012_SLACK_ID'
    AND x.created_at >= timestamptz '2024-10-01 07:00+00'
    AND x.created_at < timestamptz '2025-10-01 07:00+00'
),
r AS (
  SELECT CASE WHEN x.thread_ts_legacy IS NULL OR x.thread_ts_legacy = x.ts
    THEN 'root' ELSE 'reply' END AS kind, length(x.text) AS n
  FROM slack.slack_messages x
  WHERE x.user_id = 'EMPLOYEE_0016_SLACK_ID'
    AND x.channel_id = 'C08R8CHB0QL' AND length(x.text) > 0
    AND x.created_at >= timestamptz '2025-01-01'
    AND x.created_at < timestamptz '2025-10-01 07:00+00'
)
SELECT 'a_control' AS sec, 'expect_5_hosts' AS k, count(*)::text AS v
FROM slack.slack_messages s WHERE s.channel_id = 'C08R8CHB0QL'
  AND s.ts IN (SELECT ts FROM h)
UNION ALL
SELECT 'b_day', 'C08R8CHB0QL ' || p.dy, count(m.ts) || ' | '
  || coalesce(string_agg(to_char(m.ca, 'HH24:MI:SS') || ' ' || m.u
  || CASE WHEN m.tl NOT IN ('-', m.ts) THEN 'r' ELSE '' END, ', '
  ORDER BY m.ts), '')
FROM p LEFT JOIN m ON m.ca >= p.dy::timestamptz
  AND m.ca < p.dy::timestamptz + interval '1 day'
GROUP BY 2
UNION ALL
SELECT 'c_thr', m.tl || ' ' || m.ts, to_char(m.ca, 'MM-DD HH24:MI:SS')
  || ' ' || m.u || ' | ' || m.tx
FROM m WHERE m.tl IN (SELECT ts FROM h)
UNION ALL
SELECT 'd_vin', 'style ' || CASE WHEN v.ch = 'D079SND6FJ8' THEN 'dm_claire'
  ELSE 'other' END, 'n=' || count(*)
  || ' lower=' || round(avg((v.tx ~ '^[a-z]')::int), 2)
  || ' curly=' || round(avg((v.tx LIKE '%' || chr(8217) || '%')::int), 2)
  || ' straight=' || round(avg((v.tx LIKE '%''%')::int), 2)
  || ' mention=' || round(avg((v.tx LIKE '%<@%')::int), 2)
  || ' med=' || percentile_cont(0.5) WITHIN GROUP (ORDER BY length(v.tx))
  || ' p90=' || percentile_cont(0.9) WITHIN GROUP (ORDER BY length(v.tx))
FROM v GROUP BY 2
UNION ALL
SELECT 'e_vin_hours', 'utc', string_agg(h1 || ':' || n1, ' ' ORDER BY h1)
FROM (SELECT extract(hour FROM ca)::int AS h1, count(*) AS n1
  FROM v GROUP BY 1) z
UNION ALL
SELECT 'f_rob_len', kind, 'n=' || count(*)
  || ' p50=' || percentile_cont(0.5) WITHIN GROUP (ORDER BY n)
  || ' p75=' || percentile_cont(0.75) WITHIN GROUP (ORDER BY n)
  || ' p90=' || percentile_cont(0.9) WITHIN GROUP (ORDER BY n)
FROM r GROUP BY kind
ORDER BY 1, 2;
