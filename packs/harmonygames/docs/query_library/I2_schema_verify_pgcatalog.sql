SELECT n.nspname AS s, c.relname AS t,
       string_agg(a.attname, ',' ORDER BY a.attnum) AS cols
FROM pg_class c
JOIN pg_namespace n ON n.oid = c.relnamespace
JOIN pg_attribute a ON a.attrelid = c.oid
WHERE c.relkind = 'r'
  AND a.attnum > 0
  AND NOT a.attisdropped
  AND n.nspname IN ('trello', 'linear', 'github', 'slack', 'gmail',
                    'gdrive', 'gdocs', 'gsheets', 'gslides', 'gcal',
                    'contacts', 'confluence')
  AND c.relname NOT LIKE '%workspace_contract%'
GROUP BY 1, 2
ORDER BY 1, 2;
