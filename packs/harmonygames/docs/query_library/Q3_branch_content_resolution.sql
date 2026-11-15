SELECT 'a_branch' AS sec,
       r.name || ' | ' || b.name AS k,
       'head_sha=' || coalesce(left(b.head_sha, 7), '-') ||
       ' resolves=' ||
       (EXISTS (SELECT 1 FROM github.github_commits c
                 WHERE c.sha = b.head_sha))::text ||
       ' protected=' || coalesce(b.protected::text, '-') ||
       ' default=' || coalesce(b.is_default::text, '-') AS v
FROM github.github_branches b
JOIN github.github_repositories r ON r.id = b.repo_id
WHERE r.name = '{{REPO}}'
  AND (b.name ILIKE '%{{BRANCH_PAT_A}}%'
       OR b.name ILIKE '%{{BRANCH_PAT_B}}%')
UNION ALL
SELECT 'b_headcommit' AS sec,
       r.name || ' | ' || b.name AS k,
       to_char(c.authored_date, 'YYYY-MM-DD') || ' ' ||
       coalesce(c.author_name, '-') || ' | ' ||
       left(replace(c.message, chr(10), ' '), 70) AS v
FROM github.github_branches b
JOIN github.github_repositories r ON r.id = b.repo_id
JOIN github.github_commits c ON c.sha = b.head_sha
WHERE r.name = '{{REPO}}'
  AND (b.name ILIKE '%{{BRANCH_PAT_A}}%'
       OR b.name ILIKE '%{{BRANCH_PAT_B}}%')
UNION ALL
SELECT 'c_pr_into' AS sec,
       'pr' || p.number::text || ' -> ' || coalesce(p.base_ref, '-') AS k,
       'head=' || coalesce(p.head_ref, '-') ||
       ' merged=' || coalesce(p.merged::text, '-') ||
       ' at=' || coalesce(to_char(p.merged_at, 'YYYY-MM-DD'), '-') ||
       ' files=' || coalesce(p.changed_files::text, '-') ||
       ' +' || coalesce(p.additions::text, '-') ||
       ' | ' || left(replace(p.title, chr(10), ' '), 46) AS v
FROM github.github_pull_requests p
JOIN github.github_repositories r ON r.id = p.repo_id
WHERE r.name = '{{REPO}}'
  AND (p.base_ref ILIKE '%{{BRANCH_PAT_A}}%'
       OR p.head_ref ILIKE '%{{BRANCH_PAT_A}}%'
       OR p.base_ref ILIKE '%{{BRANCH_PAT_B}}%'
       OR p.head_ref ILIKE '%{{BRANCH_PAT_B}}%')
ORDER BY 1, 2;
