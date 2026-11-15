SELECT jsonb_build_object(
'boards', (
  SELECT jsonb_agg(jsonb_build_object(
    'id', b.id, 'name', b.name, 'closed', b.closed,
    'dateLastActivity', b."dateLastActivity", 'dateLastView', b."dateLastView",
    'url', b.url, 'shortUrl', b."shortUrl", 'idOrganization', b."idOrganization",
    'lists', (SELECT jsonb_agg(jsonb_build_object(
        'id', l.id, 'name', l.name, 'pos', l.pos, 'closed', l.closed,
        'cards', (SELECT count(*) FROM trello.trello_cards c WHERE c."idList" = l.id))
        ORDER BY l.pos)
      FROM trello.trello_lists l WHERE l."idBoard" = b.id))
    ORDER BY b.name)
  FROM trello.trello_boards b),
'idshort_max', (
  SELECT jsonb_agg(jsonb_build_object('board', b.name,
    'max_idShort', (SELECT max(c."idShort") FROM trello.trello_cards c WHERE c."idBoard" = b.id),
    'cards', (SELECT count(*) FROM trello.trello_cards c WHERE c."idBoard" = b.id))
    ORDER BY b.name)
  FROM trello.trello_boards b),
'idshort_global_max', (SELECT max("idShort") FROM trello.trello_cards),
'card_samples', (
  SELECT jsonb_agg(to_jsonb(c)) FROM (
    SELECT * FROM trello.trello_cards ORDER BY "dateLastActivity" DESC NULLS LAST LIMIT 3) c),
'action_samples', (
  SELECT jsonb_agg(to_jsonb(a)) FROM (
    SELECT * FROM trello.trello_actions ORDER BY date DESC LIMIT 3) a),
'list_samples', (
  SELECT jsonb_agg(to_jsonb(l)) FROM (
    SELECT * FROM trello.trello_lists LIMIT 3) l),
'members', (
  SELECT jsonb_agg(jsonb_build_object('id', m.id, 'username', m.username,
    'fullName', m."fullName", 'memberType', m."memberType") ORDER BY m."fullName")
  FROM trello.trello_members m),
'totals', jsonb_build_object(
  'cards', (SELECT count(*) FROM trello.trello_cards),
  'actions', (SELECT count(*) FROM trello.trello_actions),
  'lists', (SELECT count(*) FROM trello.trello_lists),
  'boards', (SELECT count(*) FROM trello.trello_boards))
) AS result
