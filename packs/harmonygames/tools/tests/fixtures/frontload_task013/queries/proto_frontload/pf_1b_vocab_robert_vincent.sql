WITH m AS (
  SELECT s.id, substr(s.user_id, 10, 4) AS u,
    lower(coalesce(s.text, '')) AS tx
  FROM slack.slack_messages s
  WHERE s.user_id IN ('EMPLOYEE_0016_SLACK_ID', 'EMPLOYEE_0012_SLACK_ID')
    AND s.created_at >= timestamptz '2024-10-01 07:00+00'
    AND s.created_at < timestamptz '2025-10-01 07:00+00'
),
t AS (
  SELECT DISTINCT m.u, m.id, w.tok
  FROM m, regexp_split_to_table(m.tx, '[^a-z0-9\u00c0-\u017f]+') AS w(tok)
  WHERE length(w.tok) BETWEEN 1 AND 24
),
c AS (
  SELECT u, tok, count(*) AS n FROM t GROUP BY u, tok
),
b AS (
  SELECT u, left(tok, 1) AS bk, count(*) AS nt,
    string_agg(tok || ':' || n, ' ' ORDER BY tok) AS lst
  FROM c GROUP BY u, left(tok, 1)
)
SELECT 'a_control' AS sec, 'msgs_365d ' || u AS k, count(*)::text AS v
FROM m GROUP BY u
UNION ALL
SELECT 'a_tokens', 'distinct_tokens ' || u, count(*)::text
FROM c GROUP BY u
UNION ALL
SELECT 'a_count', 'b_voc|a_control', (SELECT count(*) FROM b) || '|'
  || (SELECT count(DISTINCT u) FROM m)
UNION ALL
SELECT 'b_voc', u || ' ' || bk, nt || ' | ' || lst
FROM b
ORDER BY 1, 2;
