SELECT 'a_no_prior' AS k,
       'prior_rows=' || count(*)::text ||
       ' expect_0_or_a_competing_method_doc_is_live' AS v
FROM linear.linear_issues
WHERE id = '{{PRIOR_ISSUE_ID}}'
UNION ALL
SELECT 'b_channel' AS k,
       'rows=' || count(*)::text ||
       ' name=' || coalesce(max(name), '-') ||
       ' priv=' || coalesce(max(is_private::text), '-') ||
       ' arch=' || coalesce(max(is_archived::text), '-') ||
       ' nmem=' || coalesce(max(num_members)::text, '-') ||
       ' persona=' || coalesce(
           max((members_json ILIKE '%{{PERSONA_SLACK_ID}}%')::text), '-') ||
       ' other=' || coalesce(
           max((members_json ILIKE '%{{OTHER_SLACK_ID}}%')::text), '-') ||
       ' expect_{{EXPECT_CHANNEL}}' AS v
FROM slack.slack_channels
WHERE id = '{{SEEDED_CHANNEL_ID}}'
UNION ALL
SELECT 'c_messages' AS k,
       'rows=' || count(*)::text ||
       ' distinct_ids=' || count(DISTINCT id)::text ||
       ' human=' || count(*) FILTER (
           WHERE subtype IS NULL
             AND bot_id IS NULL
             AND coalesce(is_activity_message, false) = false
             AND coalesce(btrim(text), '') <> '')::text ||
       ' first=' || coalesce(to_char(min(created_at), 'MM-DD HH24:MI'), '-') ||
       ' last=' || coalesce(to_char(max(created_at), 'MM-DD HH24:MI'), '-') ||
       ' late=' || count(*) FILTER (
           WHERE created_at >= '{{UNIVERSE_DATE}}')::text ||
       ' expect_{{EXPECT_MESSAGES}}' AS v
FROM slack.slack_messages
WHERE channel_id = '{{SEEDED_CHANNEL_ID}}'
UNION ALL
SELECT 'd_cohort' AS k,
       'member=' || count(*) FILTER (
           WHERE c.members_json ILIKE '%{{PERSONA_SLACK_ID}}%')::text ||
       ' public_or_member=' || count(*)::text ||
       ' expect_{{EXPECT_REACHABLE}}' AS v
FROM slack.slack_channels c
WHERE c.is_channel AND NOT c.is_im AND NOT c.is_mpim
  AND (NOT c.is_private
       OR c.members_json ILIKE '%{{PERSONA_SLACK_ID}}%')
UNION ALL
SELECT 'e_no_dupe' AS k,
       'same_name_channels=' || count(*)::text ||
       ' expect_1' AS v
FROM slack.slack_channels
WHERE name ILIKE '%{{SEEDED_CHANNEL_NAME}}%'
ORDER BY 1;
