WITH vc AS (
  SELECT c.id FROM slack.slack_channels c
  WHERE c.members_json LIKE '%"EMPLOYEE_0009_SLACK_ID"%'
),
m AS (
  SELECT row_number() OVER (ORDER BY s.created_at, s.ts, s.channel_id) AS i,
    floor(extract(epoch FROM s.created_at))::bigint AS ep,
    lower(coalesce(s.text, '')) AS tx
  FROM slack.slack_messages s
  WHERE s.channel_id IN (SELECT id FROM vc)
    AND s.created_at >= timestamptz '2025-06-01 00:00+00'
    AND s.created_at < timestamptz '2025-10-01 07:00+00'
),
t AS (
  SELECT DISTINCT w.tok, m.i, m.ep
  FROM m, regexp_split_to_table(m.tx, '\s+') AS w(tok)
  WHERE length(w.tok) BETWEEN 1 AND 80 AND w.tok !~ '^[a-r]'
),
n AS (SELECT tok, count(*) AS c FROM t GROUP BY tok),
d AS (
  SELECT t.tok, t.i, t.i - lag(t.i, 1, 0::bigint) OVER (PARTITION BY t.tok
    ORDER BY t.i) AS g
  FROM t JOIN n ON n.tok = t.tok AND n.c <= 300
),
l AS (
  SELECT tok, string_agg(g::text, ',' ORDER BY i) AS l FROM d GROUP BY tok
  UNION ALL
  SELECT tok, '=' || sum(k) || ';' || string_agg(dy || 'x' || k, ','
    ORDER BY dy)
  FROM (SELECT t.tok, (t.ep - 1748736000) / 86400 AS dy, count(*) AS k
    FROM t JOIN n ON n.tok = t.tok AND n.c > 300 GROUP BY 1, 2) z
  GROUP BY tok
),
b AS (
  SELECT left(tok, 2) AS bk, count(*) AS nt,
    string_agg(tok || chr(9) || l, ' ' ORDER BY tok) AS lst
  FROM l GROUP BY left(tok, 2)
)
SELECT 'a_control' AS sec, 'window_msgs' AS k, count(*)::text AS v FROM m
UNION ALL
SELECT 'a_tokens', 'distinct_chunks', count(*)::text FROM n
UNION ALL
SELECT 'a_count', 'c_tok|a_control', (SELECT count(*) FROM b) || '|1'
UNION ALL
SELECT 'c_tok', bk, nt || ' | ' || lst FROM b
ORDER BY 1, 2;
