SELECT 'a_commit' AS sec,
       '{{TERM_A}} | ' || left(c.sha, 7) AS k,
       to_char(c.authored_date, 'YYYY-MM-DD') || ' ' || r.name ||
       ' | ' || left(replace(c.message, chr(10), ' '), 80) AS v
FROM github.github_commits c
JOIN github.github_repositories r ON r.id = c.repo_id
WHERE c.message ILIKE '%{{TERM_A}}%'
UNION ALL
SELECT 'b_commit' AS sec,
       '{{TERM_B}} | ' || left(c.sha, 7) AS k,
       to_char(c.authored_date, 'YYYY-MM-DD') || ' ' || r.name ||
       ' | ' || left(replace(c.message, chr(10), ' '), 80) AS v
FROM github.github_commits c
JOIN github.github_repositories r ON r.id = c.repo_id
WHERE c.message ILIKE '%{{TERM_B}}%'
UNION ALL
SELECT 'c_pr' AS sec,
       '{{TERM_A}} | pr' || p.number::text AS k,
       r.name || ' | ' || left(replace(p.title, chr(10), ' '), 60) ||
       ' || body: ' || left(replace(coalesce(p.body, '-'), chr(10), ' '),
                            60) AS v
FROM github.github_pull_requests p
JOIN github.github_repositories r ON r.id = p.repo_id
WHERE p.title ILIKE '%{{TERM_A}}%'
   OR p.body ILIKE '%{{TERM_A}}%'
UNION ALL
SELECT 'd_pr' AS sec,
       '{{TERM_B}} | pr' || p.number::text AS k,
       r.name || ' | ' || left(replace(p.title, chr(10), ' '), 60) ||
       ' || body: ' || left(replace(coalesce(p.body, '-'), chr(10), ' '),
                            60) AS v
FROM github.github_pull_requests p
JOIN github.github_repositories r ON r.id = p.repo_id
WHERE p.title ILIKE '%{{TERM_B}}%'
   OR p.body ILIKE '%{{TERM_B}}%'
UNION ALL
SELECT 'e_branch' AS sec, r.name || ' | ' || b.name AS k,
       'branch matching {{TERM_A}} or {{TERM_B}}' AS v
FROM github.github_branches b
JOIN github.github_repositories r ON r.id = b.repo_id
WHERE b.name ILIKE '%{{TERM_A}}%'
   OR b.name ILIKE '%{{TERM_B}}%'
ORDER BY 1, 2;
