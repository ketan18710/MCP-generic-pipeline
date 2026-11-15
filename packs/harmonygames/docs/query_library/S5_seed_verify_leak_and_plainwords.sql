SELECT 'a_applied' AS sec, i.id AS k,
       'len=' || length(i.description)::text ||
       ' md5=' || md5(i.description) ||
       ' is_final=' ||
       (md5(i.description) =
        '{{EXPECT_MD5}}')::text AS v
FROM linear.linear_issues i
WHERE i.id = '{{ISSUE_ID}}'
UNION ALL
SELECT 'a_title' AS sec, i.id AS k,
       'title=' || coalesce(i.title, '-') ||
       ' stale_title_gone=' ||
       (i.title NOT ILIKE '%{{STALE_TITLE_WORD}}%')::text AS v
FROM linear.linear_issues i
WHERE i.id = '{{ISSUE_ID}}'
UNION ALL
SELECT 'b_counter_untouched' AS sec, t.id AS k,
       'issue_counter=' || t.issue_counter::text ||
       ' expected={{EXPECT_COUNTER}}' AS v
FROM linear.linear_teams t
WHERE t.id = '{{TEAM_ID}}'
UNION ALL
SELECT 'c_no_new_issue' AS sec, 'next_ids' AS k,
       'found=' || count(*)::text || ' expected=0' AS v
FROM linear.linear_issues i
WHERE i.id IN ({{NEXT_IDS_QUOTED}})
UNION ALL
SELECT 'd_plainwords' AS sec, w.word AS k,
       'present=' ||
       (i.description ILIKE '%' || w.word || '%')::text AS v
FROM linear.linear_issues i
CROSS JOIN (VALUES {{PLAIN_WORDS_VALUES}}) AS w(word)
WHERE i.id = '{{ISSUE_ID}}'
UNION ALL
SELECT 'e_no_answer_leak' AS sec, w.word AS k,
       'leaked=' ||
       (i.description ILIKE '%' || w.word || '%')::text ||
       ' expected=false' AS v
FROM linear.linear_issues i
CROSS JOIN (VALUES {{LEAK_WORDS_VALUES}}) AS w(word)
WHERE i.id = '{{ISSUE_ID}}'
ORDER BY 1, 2;
