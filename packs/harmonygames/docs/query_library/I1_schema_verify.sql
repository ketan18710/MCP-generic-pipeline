SELECT c.table_schema AS s, c.table_name AS t,
       string_agg(c.column_name, ',' ORDER BY c.ordinal_position) AS cols
FROM information_schema.columns c
WHERE c.table_schema IN ('trello', 'linear', 'github', 'slack', 'gmail',
                         'gdrive', 'gdocs', 'gsheets', 'gslides', 'gcal',
                         'contacts', 'confluence')
  AND c.table_name NOT LIKE '%workspace_contract%'
GROUP BY 1, 2
ORDER BY 1, 2;
