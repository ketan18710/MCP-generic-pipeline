WITH m AS (
  SELECT s.id, substr(s.user_id, 10, 4) AS u,
    lower(coalesce(s.text, '')) AS tx
  FROM slack.slack_messages s
  WHERE s.user_id ~ '{{SENDERS_REGEX}}'
    AND s.created_at >= timestamptz '{{YEAR_BEFORE_TS}}'
    AND s.created_at < timestamptz '{{UNIVERSE_TS}}'
),
t AS (
  SELECT DISTINCT m.u, m.id, btrim(w.tok, '''' || chr(8217)) AS tok
  FROM m, regexp_split_to_table(m.tx, '[^a-z0-9\u00c0-\u017f''\u2019]+')
    AS w(tok)
),
c AS (
  SELECT u, tok, count(*) AS n FROM t
  WHERE length(tok) BETWEEN 1 AND 24 GROUP BY u, tok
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
