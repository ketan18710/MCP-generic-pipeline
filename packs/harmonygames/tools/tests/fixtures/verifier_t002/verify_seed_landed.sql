SELECT jsonb_build_object(
'card', (
  SELECT jsonb_agg(jsonb_build_object(
    'id', c.id, 'name', c.name, 'idShort', c."idShort", 'pos', c.pos,
    'idList', c."idList", 'idBoard', c."idBoard", 'closed', c.closed,
    'shortLink', c."shortLink", 'shortUrl', c."shortUrl",
    'dateLastActivity', c."dateLastActivity", 'desc_chars', length(c."desc"),
    'desc_exact', (md5(c."desc") = 'c9fbb3f8d2d2288b62a4afeefcfbad55')))
  FROM trello.trello_cards c WHERE c.id = '698cac308c6db44c256c5d65'),
'action', (
  SELECT jsonb_agg(jsonb_build_object('id', a.id, 'type', a.type, 'date', a.date,
    'idCard', a."idCard", 'creator', a."idMemberCreator"))
  FROM trello.trello_actions a WHERE a.id = '698cac30f00b8c21d3670cfd'),
'board_after_update', (
  SELECT jsonb_build_object('name', b.name, 'dateLastActivity', b."dateLastActivity",
    'moved', (b."dateLastActivity" = '2026-02-11T16:20:00+00:00'))
  FROM trello.trello_boards b WHERE b.id = '66da196af476ab78deaa0cef'),
'bd_follow_up_list_now', (
  SELECT jsonb_agg(jsonb_build_object('idShort', c."idShort", 'name', c.name,
    'pos', c.pos, 'closed', c.closed) ORDER BY c.pos)
  FROM trello.trello_cards c WHERE c."idList" = '670015c2ecd45b634d5eec81'),
'searchable', (
  SELECT count(*) FROM trello.trello_cards c
  WHERE c."desc" ILIKE '%target list I posted in executives%')
) AS result
