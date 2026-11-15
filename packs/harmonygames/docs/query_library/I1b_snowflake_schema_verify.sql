WITH sc AS (
  SELECT c.table_name::text AS t, c.column_name::text AS cn,
         c.ordinal_position AS n,
         c.column_name || ':' || c.data_type ||
         CASE WHEN c.is_nullable = 'NO' THEN '!' ELSE '' END AS col
  FROM information_schema.columns c
  WHERE c.table_schema = 'snowflake'
)
SELECT 'a_control' AS sec,
       'GAME_ID on ad_spend_daily, read in task 001' AS k,
       'n=' || count(*)::text ||
       ' expect_1_or_query_is_wrong_or_names_changed_case' AS v
FROM sc
WHERE t = 'wh_analytics__marketing__ad_spend_daily' AND cn = 'GAME_ID'
UNION ALL
SELECT 'b_totals' AS sec,
       'tables, columns, upper-case column names' AS k,
       'tables=' || count(DISTINCT t)::text ||
       ' columns=' || count(*)::text ||
       ' upper=' || count(*) FILTER (WHERE cn <> lower(cn))::text ||
       ' cache_2026-09-14_had_54_tables' AS v
FROM sc
UNION ALL
SELECT 'c_table' AS sec, t AS k,
       string_agg(col, ',' ORDER BY n) AS v
FROM sc
GROUP BY t
ORDER BY 1, 2;
