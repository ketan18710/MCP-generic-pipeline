WITH t(ch, w) AS (VALUES
{{TERM_ROWS}}
), a(email) AS (VALUES ('{{PERSONA_EMAIL}}'))
SELECT 'a_control' AS sec,
       '{{CTRL_FILE_LABEL}}' AS k,
       'owner=' || coalesce(f.owner_email, '-') ||
       ' vis=' || coalesce(f.visibility, '-') ||
       ' role=' || coalesce(f.visibility_role, '-') ||
       ' inshare=' ||
       (f.shared_with_emails_json ILIKE '%' ||
        (SELECT email FROM a) || '%')::text ||
       ' expect_inshare_true_or_acl_logic_is_wrong' AS v
FROM gdrive.drive_files f
WHERE f.id = '{{CTRL_FILE_ID}}'
UNION ALL
SELECT 'b_visvalues' AS sec,
       'visibility=' || coalesce(f.visibility, 'NULL') AS k,
       'files=' || count(*)::text AS v
FROM gdrive.drive_files f
GROUP BY coalesce(f.visibility, 'NULL')
UNION ALL
SELECT 'c_reach' AS sec,
       t.ch || ' | ' || t.w AS k,
       'files=' || count(f.id)::text ||
       ' owned=' || count(f.id) FILTER (
           WHERE f.owner_email = (SELECT email FROM a))::text ||
       ' shared=' || count(f.id) FILTER (
           WHERE f.shared_with_emails_json ILIKE
                 '%' || (SELECT email FROM a) || '%')::text ||
       ' domainvis=' || count(f.id) FILTER (
           WHERE f.visibility IS NOT NULL
             AND f.visibility NOT IN ('private', 'restricted'))::text ||
       ' hasbody=' || count(f.id) FILTER (
           WHERE f.content_text IS NOT NULL
             AND length(f.content_text) > 200)::text AS v
FROM t
LEFT JOIN gdrive.drive_files f
       ON f.name ILIKE '%' || t.w || '%'
      AND coalesce(f.trashed, false) = false
GROUP BY t.ch, t.w
UNION ALL
SELECT 'd_files' AS sec, k, v FROM (
  SELECT t.ch || ' | ' || left(f.name, 40) AS k,
         f.id || ' own=' ||
         coalesce(split_part(f.owner_email, '@', 1), '-') ||
         ' vis=' || coalesce(f.visibility, '-') ||
         ' share=' ||
         (f.shared_with_emails_json ILIKE
          '%' || (SELECT email FROM a) || '%')::text ||
         ' body=' || coalesce(length(f.content_text), 0)::text ||
         ' path=' || (f.content_path IS NOT NULL)::text AS v,
         row_number() OVER (PARTITION BY t.ch
                            ORDER BY length(f.content_text) DESC NULLS LAST)
           AS rn
  FROM t
  JOIN gdrive.drive_files f
    ON f.name ILIKE '%' || t.w || '%'
   AND coalesce(f.trashed, false) = false
  WHERE t.ch NOT LIKE 'NEG%'
) s
WHERE rn <= 8
ORDER BY 1, 2;
