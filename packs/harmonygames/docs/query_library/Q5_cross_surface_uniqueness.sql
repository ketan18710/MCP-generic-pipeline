WITH t(ch, w) AS (VALUES
{{TERM_ROWS}}
), a(email) AS (VALUES ('{{PERSONA_EMAIL}}'))
SELECT 'a_control' AS sec,
       'body readable on proven file' AS k,
       'len=' || coalesce(length(f.content_text), 0)::text ||
       ' expect_nonzero_or_bodies_are_not_queryable' AS v
FROM gdrive.drive_files f
WHERE f.id = '{{CTRL_FILE_ID}}'
UNION ALL
SELECT 'b_snip' AS sec, k, v FROM (
  SELECT t.ch || ' | ' || left(f.name, 34) AS k,
         f.id || ' :: ' ||
         left(regexp_replace(
           substr(f.content_text,
                  greatest(position(lower(t.w) in
                                    lower(f.content_text)) - 70, 1),
                  240),
           '\s+', ' ', 'g'), 200) AS v,
         row_number() OVER (PARTITION BY t.ch
                            ORDER BY length(f.content_text) DESC) AS rn
  FROM t
  JOIN gdrive.drive_files f
    ON f.content_text ILIKE '%' || t.w || '%'
   AND coalesce(f.trashed, false) = false
   AND (f.owner_email = (SELECT email FROM a)
        OR f.shared_with_emails_json ILIKE
           '%' || (SELECT email FROM a) || '%')
) s
WHERE rn <= 4
UNION ALL
SELECT 'c_cross' AS sec,
       t.ch || ' | ' || t.w AS k,
       'drive_body=' || (SELECT count(*) FROM gdrive.drive_files f
                          WHERE f.content_text ILIKE
                                '%' || t.w || '%')::text ||
       ' slack=' || (SELECT count(*) FROM slack.slack_messages m
                      WHERE m.text ILIKE '%' || t.w || '%')::text ||
       ' gh_commit=' || (SELECT count(*) FROM github.github_commits c
                          WHERE c.message ILIKE
                                '%' || t.w || '%')::text ||
       ' linear=' || (SELECT count(*) FROM linear.linear_issues i
                       WHERE i.title ILIKE '%' || t.w || '%'
                          OR i.description ILIKE
                             '%' || t.w || '%')::text ||
       ' trello=' || (SELECT count(*) FROM trello.trello_cards d
                       WHERE d.name ILIKE '%' || t.w || '%'
                          OR d.desc ILIKE '%' || t.w || '%')::text AS v
FROM t
ORDER BY 1, 2;
