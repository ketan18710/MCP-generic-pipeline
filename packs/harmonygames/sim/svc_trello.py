"""Trello tools for the local hg MCP server, fitted to recorded platform outputs.

Measured platform behaviour:
- trello_search: modelTypes (default all of actions, boards, cards, members, organizations; a comma string or a list);
  a card matches when every query word (or a quoted phrase) is a case-insensitive substring of its name or description;
  cards_filter "open" (default) hides closed cards; cards rank by dateLastActivity desc; card_fields projects a card
  onto id plus the named fields in the platform's key order; actions are comment texts; cards_total counts the cards.
- Card objects carry label objects, checklist ids and the stored badges; pos is a float. Members missing from the
  member table show memberCreator null. Board / card action lists are newest first.
"""
import json, re, uuid
from datetime import datetime, timezone

import db
from registry import ToolError, ctx, tool

Z = "to_char({} at time zone 'UTC', 'YYYY-MM-DD\"T\"HH24:MI:SS\"Z\"')"
CARD_KEYS = ["id", "name", "idBoard", "idList", "desc", "pos", "closed", "dueComplete", "idMembers", "idLabels", "idShort",
             "shortLink", "shortUrl", "url", "badges", "due", "dateLastActivity", "start", "idAttachmentCover", "labels",
             "idChecklists", "checkItemStates"]
CARD_SQL = ('c.id, c.name, c."idBoard", c."idList", c."desc", c.pos, c.closed, c."dueComplete", c."idMembers_json", '
            'c."idLabels_json", c."idShort", c."shortLink", c."shortUrl", c.url, c.badges_json, '
            + Z.format('c.due') + ' as due, ' + Z.format('c."dateLastActivity"') + ' as "dateLastActivity", '
            + Z.format('c.start') + ' as start, c."idAttachmentCover"')
BOARD_KEYS = ["id", "name", "desc", "closed", "url", "shortUrl", "nodeId", "idOrganization", "dateLastActivity",
              "dateLastView", "prefs", "labelNames"]


def _j(s, d=None):
    try:
        v = json.loads(s) if s else None
    except ValueError:
        v = None
    return d if v is None else v


def _now():
    s = ctx()["now"].replace("Z", "+00:00")
    d = datetime.fromisoformat(s)
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def _iso():
    return _now().astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _like(s):
    return "%" + str(s).replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"


def _list_arg(v, default):
    if v is None or v == "":
        return default
    if isinstance(v, list):
        return [str(x).strip() for x in v]
    s = str(v).strip()
    if s.startswith("["):
        try:
            return [str(x).strip() for x in json.loads(s.replace("'", '"'))]
        except ValueError:
            pass
    return [x.strip() for x in s.split(",") if x.strip()]


def _int(v, d):
    try:
        return int(v) if v is not None else d
    except (TypeError, ValueError):
        return d


_MEM = {}


def _members():
    k = ctx()["db"]
    if k not in _MEM:
        _MEM[k] = {m["id"]: m for m in db.rows("select * from trello.trello_members")}
    return _MEM[k]


def _member_obj(m, full=False):
    o = {"id": m["id"], "username": m["username"], "fullName": m["fullName"], "initials": m["initials"] or None}
    if full:
        o = {"id": m["id"], "username": m["username"], "fullName": m["fullName"], "initials": m["initials"] or None,
             "bio": m["bio"] or "", "url": m["url"] or None, "memberType": m["memberType"], "confirmed": bool(m["confirmed"])}
        if not m["initials"]:
            o.pop("initials")
        if not m["url"]:
            o.pop("url")
        return o
    o["avatarUrl"] = m["avatarUrl"] or None
    return o


def _me():
    em = ctx()["persona"].lower()
    local = em.split("@")[0]
    full = " ".join(p.capitalize() for p in re.split(r"[._]", local))
    for m in _members().values():
        if (m["username"] or "").lower() == local or (m["fullName"] or "").lower() == full.lower():
            return m
    return None


def _labels_by_id():
    k = ("labels", ctx()["db"])
    if k not in _MEM:
        _MEM[k] = {l["id"]: l for l in db.rows('select id, name, color, "idBoard" from trello.trello_labels')}
    return _MEM[k]


def _card(r, fields=None):
    labs = _labels_by_id()
    idl = _j(r.get("idLabels_json"), [])
    o = {"id": r["id"], "name": r["name"], "idBoard": r["idBoard"], "idList": r["idList"], "desc": r["desc"] or "",
         "pos": float(r["pos"]) if r.get("pos") is not None else None, "closed": bool(r["closed"]),
         "dueComplete": bool(r["dueComplete"]), "idMembers": _j(r.get("idMembers_json"), []), "idLabels": idl,
         "idShort": r["idShort"], "shortLink": r["shortLink"], "shortUrl": r["shortUrl"], "url": r["url"],
         "badges": _j(r.get("badges_json"), {}), "due": r.get("due"), "dateLastActivity": r.get("dateLastActivity"),
         "start": r.get("start"), "idAttachmentCover": r.get("idAttachmentCover"),
         "labels": [{"id": l, "name": labs[l]["name"], "color": labs[l]["color"], "idBoard": labs[l]["idBoard"]} for l in idl if l in labs],
         "idChecklists": [x["id"] for x in db.rows(f'select id from trello.trello_checklists where "idCard" = {db.lit(r["id"])} order by pos, id')],
         "checkItemStates": [{"idCheckItem": x["id"], "state": "complete"} for x in db.rows(
             'select i.id from trello.trello_check_items i join trello.trello_checklists c on c.id = i."idChecklist" '
             f'where c."idCard" = {db.lit(r["id"])} and i.state = \'complete\' order by c.pos, i.pos, i.id')]}
    if fields:
        want = set(fields) | {"id"}
        if fields == ["all"]:
            return o
        o = {k: v for k, v in o.items() if k in want}
    return o


def _action(r):
    m = _members().get(r["idMemberCreator"])
    return {"id": r["id"], "type": r["type"], "date": r["date"], "idMemberCreator": r["idMemberCreator"], "idBoard": r["idBoard"],
            "idCard": r["idCard"], "data": _j(r.get("data_json"), {}), "memberCreator": _member_obj(m) if m else None}


ACT_SQL = 'a.id, a.type, ' + Z.format("a.date") + ' as date, a."idMemberCreator", a."idBoard", a."idCard", a.data_json'


def _board(r, fields=None):
    o = {"id": r["id"], "name": r["name"], "desc": r["desc"] or "", "closed": bool(r["closed"]), "url": r["url"],
         "shortUrl": r["shortUrl"], "nodeId": r["nodeId"], "idOrganization": r["idOrganization"],
         "dateLastActivity": r.get("dateLastActivity"), "dateLastView": r.get("dateLastView"),
         "prefs": _j(r.get("prefs_json"), {}), "labelNames": _j(r.get("labelNames_json"), {})}
    if fields and fields != ["all"]:
        want = set(fields) | {"id"}
        o = {k: v for k, v in o.items() if k in want}
    return o


BOARD_SQL = ('b.id, b.name, b."desc", b.closed, b.url, b."shortUrl", b."nodeId", b."idOrganization", '
             + Z.format('b."dateLastActivity"') + ' as "dateLastActivity", ' + Z.format('b."dateLastView"')
             + ' as "dateLastView", b.prefs_json, b."labelNames_json"')


def _terms(q):
    q = (q or "").strip()
    phrases = re.findall(r'"([^"]+)"', q)
    rest = re.sub(r'"[^"]+"', " ", q)
    return [p.strip() for p in phrases if p.strip()] + [w for w in rest.split() if w]


# ---------------------------------------------------------------- search
@tool("trello_search")
def trello_search(a):
    terms = _terms(a.get("query"))
    types = _list_arg(a.get("modelTypes"), ["actions", "boards", "cards", "members", "organizations"])
    types = [t.lower() for t in types]
    if "all" in types:
        types = ["actions", "boards", "cards", "members", "organizations"]
    out = {"actions": [], "boards": [], "cards": [], "members": [], "organizations": []}
    boards = _list_arg(a.get("idBoards"), [])
    if "cards" in types and terms:
        w = [f"(c.name || ' ' || coalesce(c.\"desc\", '')) ILIKE {db.lit(_like(t))}" for t in terms]
        if (a.get("cards_filter") or "open").lower() != "all":
            w.append("not coalesce(c.closed, false)")
        if boards and boards != ["mine"]:
            w.append('c."idBoard" in (' + ",".join(db.lit(b) for b in boards) + ")")
        lim = max(1, min(_int(a.get("cards_limit"), 1000), 1000))
        rows = db.rows(f"select {CARD_SQL} from trello.trello_cards c where {' and '.join(w)} "
                       f'order by c."dateLastActivity" desc nulls last, c.id limit {lim}')
        fields = _list_arg(a.get("card_fields"), None)
        out["cards"] = [_card(r, fields) for r in rows]
    if "boards" in types and terms:
        w = [f"b.name ILIKE {db.lit(_like(t))}" for t in terms]
        rows = db.rows(f"select {BOARD_SQL} from trello.trello_boards b where {' and '.join(w)} order by b.\"dateLastActivity\" desc, b.id")
        out["boards"] = [_board(r, _list_arg(a.get("board_fields"), None)) for r in rows[:_int(a.get("boards_limit"), 10)]]
    if "actions" in types and terms:
        w = ["a.type = 'commentCard'"] + [f"(a.data_json::json #>> '{{text}}') ILIKE {db.lit(_like(t))}" for t in terms]
        if boards and boards != ["mine"]:
            w.append('a."idBoard" in (' + ",".join(db.lit(b) for b in boards) + ")")
        rows = db.rows(f"select {ACT_SQL} from trello.trello_actions a where {' and '.join(w)} order by a.date desc, a.id "
                       f"limit {_int(a.get('actions_limit'), 1000)}")
        out["actions"] = [_action(r) for r in rows]
    if "members" in types and terms:
        ms = [m for m in _members().values()
              if all(t.lower() in ((m["fullName"] or "") + " " + (m["username"] or "")).lower() for t in terms)]
        out["members"] = [_member_obj(m, full=True) for m in ms[:_int(a.get("members_limit"), 8)]]
    if "organizations" in types and terms:
        rows = db.rows("select * from trello.trello_organizations")
        out["organizations"] = [{"id": o["id"], "name": o["name"], "displayName": o["displayName"], "desc": o["desc"] or "",
                                 "website": o["website"]} for o in rows
                                if all(t.lower() in ((o["name"] or "") + " " + (o["displayName"] or "")).lower() for t in terms)]
    out["cards_total"] = len(out["cards"])
    return out


# ---------------------------------------------------------------- boards and lists
@tool("trello_list_boards")
def trello_list_boards(a):
    f = (a.get("filter") or "all").lower()
    w = ["true"]
    if f == "open":
        w.append("not b.closed")
    elif f == "closed":
        w.append("b.closed")
    rows = db.rows(f"select {BOARD_SQL} from trello.trello_boards b where {' and '.join(w)} order by b.name, b.id")
    return [_board(r, _list_arg(a.get("fields"), None)) for r in rows]


def _board_row(bid):
    rows = db.rows(f'select {BOARD_SQL} from trello.trello_boards b where b.id = {db.lit(bid)} or b."shortUrl" like {db.lit("%/" + str(bid))}')
    if not rows:
        raise ToolError({"error": f"Board not found: {bid}", "code": "not_found"})
    return rows[0]


def _card_rows(where, order='c.pos, c.id'):
    return db.rows(f"select {CARD_SQL} from trello.trello_cards c where {where} order by {order}")


def _list_obj(l, card_count):
    return {"id": l["id"], "name": l["name"], "idBoard": l["idBoard"], "pos": float(l["pos"]) if l["pos"] is not None else None,
            "closed": bool(l["closed"]), "subscribed": bool(l["subscribed"]), "softLimit": l["softLimit"], "cardCount": card_count}


def _card_filter(f, alias="c"):
    f = (f or "open").lower()
    if f == "closed":
        return f"{alias}.closed"
    if f == "all":
        return "true"
    return f"not coalesce({alias}.closed, false)"


@tool("trello_get_lists")
def trello_get_lists(a):
    b = _board_row(a.get("boardId"))
    f = (a.get("filter") or "open").lower()
    w = [f'l."idBoard" = {db.lit(b["id"])}']
    if f == "open":
        w.append("not l.closed")
    elif f == "closed":
        w.append("l.closed")
    lists = db.rows(f"select * from trello.trello_lists l where {' and '.join(w)} order by l.pos, l.id")
    out = []
    cf = a.get("cards")
    for l in lists:
        cards = _card_rows(f'c."idList" = {db.lit(l["id"])} and ' + _card_filter("open" if cf in (None, "none") else cf))
        o = _list_obj(l, len([c for c in _card_rows(f'c."idList" = {db.lit(l["id"])} and not coalesce(c.closed, false)')]))
        if cf and cf != "none":
            fields = _list_arg(a.get("card_fields"), None)
            o["cards"] = [_card(c, fields) for c in cards]
        out.append(o)
    return out


def _paged_cards(where, a, default_limit=50):
    lim = max(1, min(_int(a.get("limit"), default_limit), 1000))
    off = _int(a.get("offset"), 0)
    rows = _card_rows(where)
    fields = _list_arg(a.get("fields"), None)
    return {"total_count": len(rows), "limit": lim, "offset": off, "has_more": off + lim < len(rows),
            "cards": [_card(r, fields) for r in rows[off:off + lim]]}


@tool("trello_get_cards_in_list")
def trello_get_cards_in_list(a):
    return _paged_cards(f'c."idList" = {db.lit(a.get("listId"))} and ' + _card_filter(a.get("filter")), a)


@tool("trello_get_cards_on_board")
def trello_get_cards_on_board(a):
    b = _board_row(a.get("boardId"))
    return _paged_cards(f'c."idBoard" = {db.lit(b["id"])} and ' + _card_filter(a.get("filter")), a)


@tool("trello_get_labels_on_board")
def trello_get_labels_on_board(a):
    b = _board_row(a.get("boardId"))
    return db.rows(f'select id, name, color, "idBoard" from trello.trello_labels where "idBoard" = {db.lit(b["id"])} order by name, id')


def _checklist(cl):
    items = db.rows(f'select id, name, state, "idChecklist", pos, ' + Z.format("due") + ' as due, "idMember" from trello.trello_check_items '
                    f'where "idChecklist" = {db.lit(cl["id"])} order by pos, id')
    for i in items:
        i["pos"] = float(i["pos"]) if i["pos"] is not None else None
    return {"id": cl["id"], "name": cl["name"], "idCard": cl["idCard"], "idBoard": cl["idBoard"],
            "pos": float(cl["pos"]) if cl["pos"] is not None else None, "checkItems": items}


@tool("trello_get_checklists_on_board")
def trello_get_checklists_on_board(a):
    b = _board_row(a.get("boardId"))
    rows = db.rows(f'select * from trello.trello_checklists where "idBoard" = {db.lit(b["id"])} order by pos, id')
    return [{"id": c["id"], "name": c["name"], "idCard": c["idCard"], "idBoard": c["idBoard"],
             "pos": float(c["pos"]) if c["pos"] is not None else None} for c in rows]


@tool("trello_get_checklist")
def trello_get_checklist(a):
    rows = db.rows(f"select * from trello.trello_checklists where id = {db.lit(a.get('checklistId'))}")
    if not rows:
        raise ToolError({"error": f"Checklist not found: {a.get('checklistId')}", "code": "not_found"})
    return _checklist(rows[0])


@tool("trello_get_board")
def trello_get_board(a):
    b = _board_row(a.get("boardId"))
    o = _board(b, _list_arg(a.get("fields"), None))
    mem = a.get("members")
    if mem and mem != "none":
        ids = _j(db.rows(f'select "memberIds_json" from trello.trello_boards where id = {db.lit(b["id"])}')[0]["memberIds_json"], [])
        o["members"] = [_member_obj(_members()[m], full=True) for m in ids if m in _members()]
    lists = a.get("lists")
    if lists and lists != "none":
        o["lists"] = trello_get_lists({"boardId": b["id"], "filter": lists})
    cards = a.get("cards")
    if cards and cards != "none":
        o["cards"] = [_card(r) for r in _card_rows(f'c."idBoard" = {db.lit(b["id"])} and ' + _card_filter(cards))]
    if a.get("checklists") and a.get("checklists") != "none":
        o["checklists"] = [_checklist(c) for c in db.rows(f'select * from trello.trello_checklists where "idBoard" = {db.lit(b["id"])} order by pos, id')]
    return o


# ---------------------------------------------------------------- actions
def _actions(where, a, default_filter="all"):
    f = _list_arg(a.get("filter"), [default_filter])
    w = [where]
    if f and f != ["all"]:
        w.append("a.type in (" + ",".join(db.lit(x) for x in f) + ")")
    since = a.get("since")
    if since:
        if re.fullmatch(r"[0-9a-f]{24}", str(since)):
            ts = datetime.fromtimestamp(int(str(since)[:8], 16), tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        else:
            ts = since
        w.append(f"a.date > {db.lit(ts)}::timestamptz")
    if a.get("before"):
        w.append(f"a.date < {db.lit(a['before'])}::timestamptz")
    return db.rows(f"select {ACT_SQL} from trello.trello_actions a where {' and '.join(w)} order by a.date desc, a.id desc")


@tool("trello_get_board_actions")
def trello_get_board_actions(a):
    b = _board_row(a.get("boardId"))
    rows = _actions(f'a."idBoard" = {db.lit(b["id"])}', a)
    return [_action(r) for r in rows[:max(1, min(_int(a.get("limit"), 50), 1000))]]


def _card_row(cid):
    rows = db.rows(f'select {CARD_SQL} from trello.trello_cards c where c.id = {db.lit(cid)} or c."shortLink" = {db.lit(cid)}')
    if not rows:
        raise ToolError({"error": f"Card not found: {cid}", "code": "not_found"})
    return rows[0]


@tool("trello_get_card_actions")
def trello_get_card_actions(a):
    c = _card_row(a.get("cardId"))
    rows = _actions(f'a."idCard" = {db.lit(c["id"])}', a, "commentCard")
    lim = max(1, min(_int(a.get("limit"), 50), 1000))
    off = _int(a.get("offset"), 0)
    return {"total_count": len(rows), "limit": lim, "offset": off, "has_more": off + lim < len(rows),
            "actions": [_action(r) for r in rows[off:off + lim]]}


@tool("trello_get_comments")
def trello_get_comments(a):
    c = _card_row(a.get("cardId"))
    rows = _actions(f'a."idCard" = {db.lit(c["id"])} and a.type = \'commentCard\'', {})
    lim = max(1, min(_int(a.get("limit"), 50), 1000))
    off = _int(a.get("offset"), 0)
    return {"total_count": len(rows), "limit": lim, "offset": off, "has_more": off + lim < len(rows),
            "comments": [_action(r) for r in rows[off:off + lim]]}


def _attachments(cid):
    rows = db.rows('select id, name, url, "mimeType", bytes, ' + Z.format("date") + ' as date, "idMember", "isUpload" '
                   f'from trello.trello_attachments where "idCard" = {db.lit(cid)} order by date, id')
    return rows


@tool("trello_get_attachments")
def trello_get_attachments(a):
    c = _card_row(a.get("cardId"))
    return _attachments(c["id"])


@tool("trello_get_card")
def trello_get_card(a):
    att = a.get("attachments")
    if att is not None and not isinstance(att, bool) and att != "cover":
        raise ToolError({"error": "attachments must be true, false, or \"cover\"", "code": "invalid_value"})
    c = _card_row(a.get("cardId"))
    o = _card(c, _list_arg(a.get("fields"), None))
    if att:
        o["attachments"] = _attachments(c["id"])
    mem = a.get("members")
    if mem is True or (isinstance(mem, str) and mem.lower() == "true"):
        o["members"] = [_member_obj(_members()[m], full=True) for m in _j(c.get("idMembers_json"), []) if m in _members()]
    cl = a.get("checklists")
    if cl and cl != "none":
        o["checklists"] = [_checklist(x) for x in db.rows(f'select * from trello.trello_checklists where "idCard" = {db.lit(c["id"])} order by pos, id')]
    if a.get("actions"):
        o["actions"] = [_action(r) for r in _actions(f'a."idCard" = {db.lit(c["id"])}', {"filter": a.get("actions")})]
    return o


@tool("trello_get_me")
def trello_get_me(a):
    m = _me()
    if not m:
        raise ToolError({"error": "Member not found", "code": "not_found"})
    o = _member_obj(m, full=True)
    o["actingAs"] = "claimed_persona"
    return o


@tool("trello_get_member")
def trello_get_member(a):
    v = str(a.get("memberId") or a.get("id") or a.get("username") or "me")
    m = _me() if v == "me" else next((x for x in _members().values() if v in (x["id"], x["username"])), None)
    if not m:
        raise ToolError({"error": f"Member not found: {v}", "code": "not_found"})
    return _member_obj(m, full=True)


@tool("trello_get_board_members")
def trello_get_board_members(a):
    b = _board_row(a.get("boardId"))
    ids = _j(db.rows(f'select "memberIds_json" from trello.trello_boards where id = {db.lit(b["id"])}')[0]["memberIds_json"], [])
    return [_member_obj(_members()[m], full=True) for m in ids if m in _members()]


# ---------------------------------------------------------------- writes
def _oid():
    return format(int(_now().timestamp()), "08x") + uuid.uuid4().hex[:16]


def _insert_action(typ, card, data):
    me = _me()
    aid = _oid()
    now = _iso()
    db.execute('insert into trello.trello_actions (id, type, date, "idMemberCreator", "idBoard", "idCard", data_json) values '
               f'({db.lit(aid)}, {db.lit(typ)}, {db.lit(now)}, {db.lit(me["id"] if me else None)}, {db.lit(card["idBoard"])}, '
               f'{db.lit(card["id"])}, {db.lit(json.dumps(data))})')
    db.execute(f'update trello.trello_cards set "dateLastActivity" = {db.lit(now)} where id = {db.lit(card["id"])}')
    db.execute(f'update trello.trello_boards set "dateLastActivity" = {db.lit(now)} where id = {db.lit(card["idBoard"])}')
    return _action(db.rows(f"select {ACT_SQL} from trello.trello_actions a where a.id = {db.lit(aid)}")[0])


def _refs(card):
    b = db.rows(f'select id, name, "shortUrl" from trello.trello_boards where id = {db.lit(card["idBoard"])}')[0]
    l = db.rows(f'select id, name from trello.trello_lists where id = {db.lit(card["idList"])}')
    return ({"id": b["id"], "name": b["name"], "shortLink": (b["shortUrl"] or "").rsplit("/", 1)[-1]},
            {"id": l[0]["id"], "name": l[0]["name"]} if l else None)


@tool("trello_add_comment")
def trello_add_comment(a):
    c = _card_row(a.get("cardId"))
    if not a.get("text"):
        raise ToolError({"error": "text is required", "code": "invalid_value"})
    board, lst = _refs(c)
    data = {"text": a["text"], "card": {"id": c["id"], "idShort": c["idShort"], "name": c["name"], "shortLink": c["shortLink"]},
            "list": lst, "board": board}
    out = _insert_action("commentCard", c, data)
    badges = _j(c.get("badges_json"), {}) or {}
    badges["comments"] = int(badges.get("comments") or 0) + 1
    db.execute(f"update trello.trello_cards set badges_json = {db.lit(json.dumps(badges))} where id = {db.lit(c['id'])}")
    return out


@tool("trello_update_check_item")
def trello_update_check_item(a):
    rows = db.rows(f"select * from trello.trello_check_items where id = {db.lit(a.get('checkItemId'))}")
    if not rows:
        raise ToolError({"error": f"Check item not found: {a.get('checkItemId')}", "code": "not_found"})
    sets = []
    if a.get("state"):
        st = "complete" if str(a["state"]).lower() in ("complete", "true", "checked") else "incomplete"
        sets.append(f"state = {db.lit(st)}")
    if a.get("name"):
        sets.append(f"name = {db.lit(a['name'])}")
    if sets:
        db.execute(f"update trello.trello_check_items set {', '.join(sets)} where id = {db.lit(a['checkItemId'])}")
    if a.get("cardId"):
        c = _card_row(a["cardId"])
        board, lst = _refs(c)
        _insert_action("updateCheckItemStateOnCard", c, {"checkItem": {"id": a["checkItemId"], "state": a.get("state")},
                                                         "card": {"id": c["id"], "name": c["name"]}, "board": board})
    r = db.rows(f'select id, name, state, "idChecklist", pos, ' + Z.format("due") + ' as due, "idMember" '
                f"from trello.trello_check_items where id = {db.lit(a['checkItemId'])}")[0]
    r["pos"] = float(r["pos"]) if r["pos"] is not None else None
    return r


@tool("trello_create_card")
def trello_create_card(a):
    lst = db.rows(f"select * from trello.trello_lists where id = {db.lit(a.get('idList') or a.get('listId'))}")
    if not lst:
        raise ToolError({"error": f"List not found: {a.get('idList') or a.get('listId')}", "code": "not_found"})
    l = lst[0]
    cid = _oid()
    n = db.rows(f'select coalesce(max("idShort"), 0) + 1 as n from trello.trello_cards where "idBoard" = {db.lit(l["idBoard"])}')[0]["n"]
    pos = db.rows(f'select coalesce(max(pos), 0) + 16384 as p from trello.trello_cards where "idList" = {db.lit(l["id"])}')[0]["p"]
    short = uuid.uuid4().hex[:8]
    now = _iso()
    name = a.get("name") or ""
    slug = re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", name.lower())).strip("-")
    badges = {"attachments": 0, "attachmentsByType": {"trello": {"board": 0, "card": 0}}, "checkItems": 0, "checkItemsChecked": 0,
              "checkItemsEarliestDue": None, "comments": 0, "description": bool(a.get("desc")), "due": a.get("due"),
              "dueComplete": False, "externalSource": None, "fogbugz": "", "lastUpdatedByAi": False, "location": False,
              "maliciousAttachments": 0, "start": None, "votes": 0}
    db.execute('insert into trello.trello_cards (id, name, "idBoard", "idList", "desc", pos, closed, due, "dueComplete", "idMembers_json", '
               '"idLabels_json", "idShort", "shortLink", "shortUrl", url, "dateLastActivity", badges_json) values '
               f'({db.lit(cid)}, {db.lit(name)}, {db.lit(l["idBoard"])}, {db.lit(l["id"])}, {db.lit(a.get("desc") or "")}, {pos}, false, '
               f'{db.lit(a.get("due"))}, false, {db.lit(json.dumps(_list_arg(a.get("idMembers"), [])))}, '
               f'{db.lit(json.dumps(_list_arg(a.get("idLabels"), [])))}, {n}, {db.lit(short)}, {db.lit("https://trello.com/c/" + short)}, '
               f'{db.lit(f"https://trello.com/c/{short}/{n}-{slug}")}, {db.lit(now)}, {db.lit(json.dumps(badges))})')
    c = _card_row(cid)
    board, lstref = _refs(c)
    _insert_action("createCard", c, {"card": {"id": cid, "name": name, "idShort": n, "shortLink": short}, "list": lstref, "board": board})
    return _card(_card_row(cid))


@tool("trello_update_card")
def trello_update_card(a):
    c = _card_row(a.get("cardId"))
    sets = []
    for k, col in (("name", "name"), ("desc", '"desc"'), ("due", "due"), ("start", "start")):
        if k in a:
            sets.append(f"{col} = {db.lit(a[k])}")
    for k, col in (("closed", "closed"), ("dueComplete", '"dueComplete"')):
        if k in a:
            sets.append(f"{col} = {db.lit(bool(a[k]) if not isinstance(a[k], str) else a[k].lower() == 'true')}")
    if a.get("idList"):
        sets.append(f'"idList" = {db.lit(a["idList"])}')
    if a.get("pos") is not None:
        try:
            sets.append(f"pos = {float(a['pos'])}")
        except (TypeError, ValueError):
            pass
    if "idMembers" in a:
        sets.append(f'"idMembers_json" = {db.lit(json.dumps(_list_arg(a["idMembers"], [])))}')
    if "idLabels" in a:
        sets.append(f'"idLabels_json" = {db.lit(json.dumps(_list_arg(a["idLabels"], [])))}')
    if sets:
        db.execute(f"update trello.trello_cards set {', '.join(sets)} where id = {db.lit(c['id'])}")
    board, lst = _refs(c)
    _insert_action("updateCard", c, {"card": {"id": c["id"], "name": c["name"], "idShort": c["idShort"], "shortLink": c["shortLink"]},
                                     "list": lst, "board": board, "old": {}})
    return _card(_card_row(c["id"]))


@tool("trello_move_card")
def trello_move_card(a):
    return trello_update_card({"cardId": a.get("cardId"), "idList": a.get("idList") or a.get("listId"), "pos": a.get("pos")})


@tool("trello_archive_card")
def trello_archive_card(a):
    return trello_update_card({"cardId": a.get("cardId"), "closed": True})
