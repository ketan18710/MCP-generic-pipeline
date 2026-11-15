SELECT 'a_which' AS sec, i.id AS k,
       'created=' || coalesce(i.created_at::date::text, '-') ||
       ' len=' || coalesce(length(i.description)::text, '0') ||
       ' title=' || left(coalesce(i.title, '-'), 44) AS v
FROM linear.linear_issues i
WHERE i.id IN ({{ID_WINDOW_QUOTED}})
UNION ALL
SELECT 'b_above_counter' AS sec, 'count' AS k,
       'found=' || count(*)::text || ' expected=0' AS v
FROM linear.linear_issues i
WHERE i.team_id = '{{TEAM_ID}}'
  AND i.number > {{COUNTER}}
ORDER BY 1, 2;
