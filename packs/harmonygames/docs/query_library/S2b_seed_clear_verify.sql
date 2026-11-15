SELECT 'prior_issue_rows' AS k,
       count(*)::text || ' expect_0' AS v
FROM linear.linear_issues WHERE id = '{{PRIOR_ISSUE_ID}}'
UNION ALL
SELECT 'issue_counter' AS k,
       coalesce(max(issue_counter)::text, '-') ||
       ' expect_{{COUNTER_SET}}' AS v
FROM linear.linear_teams WHERE id = '{{TEAM_ID}}'
ORDER BY 1;
