WITH m AS (
  SELECT substr(s.user_id, 10, 4) AS u, coalesce(s.text, '') AS tx,
    s.created_at AS ca, s.created_at AT TIME ZONE 'UTC' AS cu,
    CASE WHEN s.thread_ts_legacy IS NOT NULL
      AND s.thread_ts_legacy <> s.ts THEN 'rep' ELSE 'root' END AS kd,
    CASE WHEN c.is_im OR c.is_mpim THEN CASE WHEN c.is_im THEN 'dm'
      ELSE 'mpim' END || CASE WHEN c.members_json
      LIKE '%"EMPLOYEE_0009_SLACK_ID"%' THEN 'c' ELSE '' END
      WHEN s.channel_id = 'C08R8CHB0QL' THEN 'zart' ELSE 'chan' END AS pl
  FROM slack.slack_messages s LEFT JOIN slack.slack_channels c
    ON c.id = s.channel_id
  WHERE s.user_id ~ '^EMPLOYEE_00(02|05|09|12|16|26|33|38)_SLACK_ID$'
    AND s.created_at >= timestamptz '2024-10-01 07:00+00'
    AND s.created_at < timestamptz '2025-10-01 07:00+00'
),
g AS (
  SELECT u, CASE WHEN pl IN ('zart', 'chan') THEN pl || '_' || kd
    ELSE pl END AS pl, tx FROM m
  UNION ALL
  SELECT u, 'allchan_' || kd, tx FROM m WHERE pl IN ('zart', 'chan')
),
vc AS (
  SELECT c.id FROM slack.slack_channels c
  WHERE c.members_json LIKE '%"EMPLOYEE_0009_SLACK_ID"%'
)
SELECT 'a_size' AS sec,
  to_char(s.created_at AT TIME ZONE 'UTC', 'YYYY-MM') AS k,
  count(*) || ' msgs ' || sum(char_length(coalesce(s.text, ''))) || ' chars'
  AS v
FROM slack.slack_messages s
WHERE s.channel_id IN (SELECT id FROM vc)
  AND s.created_at >= timestamptz '2025-05-01 00:00+00'
  AND s.created_at < timestamptz '2025-10-01 07:00+00'
GROUP BY 2
UNION ALL
SELECT 'c_prof', u || ' ' || pl, 'n=' || count(*) || ' p50='
  || percentile_disc(0.5) WITHIN GROUP (ORDER BY char_length(tx))
  || ' p75=' || percentile_disc(0.75) WITHIN GROUP (ORDER BY char_length(tx))
  || ' p90=' || percentile_disc(0.9) WITHIN GROUP (ORDER BY char_length(tx))
  || ' lower=' || count(*) FILTER (WHERE tx ~ '^[a-z]')
  || ' curly=' || count(*) FILTER (WHERE strpos(tx, chr(8217)) > 0)
  || ' straight=' || count(*) FILTER (WHERE strpos(tx, '''') > 0)
  || ' mention=' || count(*) FILTER (WHERE strpos(tx, '<@') > 0)
  || ' ascii=' || count(*) FILTER (WHERE tx !~ '[^\x01-\x7e]')
FROM g GROUP BY u, pl
UNION ALL
SELECT 'd_hours', u, string_agg(h || ':' || n, ' ' ORDER BY h)
FROM (SELECT u, extract(hour FROM cu)::int AS h, count(*) AS n
  FROM m GROUP BY 1, 2) z GROUP BY u
UNION ALL
SELECT 'e_wday', u, string_agg(d || ':' || n, ' ' ORDER BY d)
FROM (SELECT u, extract(isodow FROM cu)::int AS d, count(*) AS n
  FROM m GROUP BY 1, 2) z GROUP BY u
UNION ALL
SELECT 'f_act', u || ' ' || mo, string_agg(dy, ' ' ORDER BY dy)
FROM (SELECT u, to_char(cu, 'YYYY-MM') AS mo, to_char(cu, 'DD') || '='
    || count(*) || '@' || to_char(min(cu), 'HH24:MI') || '-'
    || to_char(max(cu), 'HH24:MI') AS dy
  FROM m WHERE ca >= timestamptz '2025-06-01 00:00+00'
  GROUP BY u, to_char(cu, 'YYYY-MM'), to_char(cu, 'DD')) z
GROUP BY u, mo
ORDER BY 1, 2;
