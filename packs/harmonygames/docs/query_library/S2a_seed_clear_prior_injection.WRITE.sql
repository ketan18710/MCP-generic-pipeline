BEGIN;

DELETE FROM linear.linear_issues
 WHERE id = '{{PRIOR_ISSUE_ID}}'
   AND title IN ({{PRIOR_TITLES_QUOTED}});

UPDATE linear.linear_teams
   SET issue_counter = {{COUNTER_SET}}
 WHERE id = '{{TEAM_ID}}'
   AND issue_counter = {{COUNTER_GUARD}};

COMMIT;
