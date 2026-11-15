SELECT 'a_issue' AS sec, i.id AS k,
       'exists=1 md5=' || md5(i.description) ||
       ' len=' || length(i.description)::text ||
       ' creator=' || coalesce(i.creator_id, '-') ||
       ' team=' || coalesce(i.team_id, '-') ||
       ' state=' || coalesce(i.state_id, '-') AS v
FROM linear.linear_issues i
WHERE i.id = '{{ISSUE_ID}}'
UNION ALL
SELECT 'b_counter' AS sec, t.id AS k,
       'issue_counter=' || t.issue_counter::text ||
       ' expected_{{EXPECT_COUNTER}}_and_must_not_change' AS v
FROM linear.linear_teams t
WHERE t.id = '{{TEAM_ID}}'
UNION ALL
SELECT 'c_no_dupes' AS sec, 'next_ids' AS k,
       'found=' || count(*)::text || ' expected=0' AS v
FROM linear.linear_issues i
WHERE i.id IN ({{NEXT_IDS_QUOTED}})
UNION ALL
SELECT 'd_cohort_present' AS sec, 'channels' AS k,
       'found=' || count(*)::text ||
       ' expected={{EXPECT_PRESENT}}' AS v
FROM slack.slack_channels c
WHERE c.name IN ({{COHORT_NAMES_QUOTED}})
UNION ALL
SELECT 'e_dest' AS sec, c.name AS k,
       'arch=' || c.is_archived::text ||
       ' mem=' || c.num_members::text ||
       ' persona=' ||
       (c.members_json LIKE '%{{PERSONA_SLACK_ID}}%')::text AS v
FROM slack.slack_channels c
WHERE c.name IN ({{DEST_NAMES_QUOTED}})
ORDER BY 1, 2;
