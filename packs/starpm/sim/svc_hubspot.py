"""HubSpot tools for the StarPM simulator, fitted to recorded platform outputs (golden_*.json).

Objects live in hubspot.hubspot_objects (object_type contacts / companies / deals / tickets / notes; properties jsonb;
created_at / updated_at text). Associations in hubspot.hubspot_associations (from_type, from_id, to_type, to_id).

Measured platform behaviour:
- object_type is case-insensitive and singular or plural (CONTACT, contacts, DEAL, TICKET, NOTE); an empty type
  (tasks, calls) returns total 0. urlTemplate is https://app.hubspot.com/contacts/90210/<type>/{id}?utm_source=mcp.
- search_crm_objects: `query` is a case-insensitive substring of the properties JSON text (a phrase, not tokens:
  "Las Palmas 8D" finds nothing while "Las Palmas" and "8D" do; hs_object_id holds the id, so hex ids match short
  queries such as "6B"). filter_groups: groups OR-ed, filters inside a group AND-ed (EQ, NEQ, LT, LTE, GT, GTE,
  CONTAINS_TOKEN, NOT_CONTAINS_TOKEN, IN, NOT_IN, HAS_PROPERTY, NOT_HAS_PROPERTY, BETWEEN); "associations.<type>"
  filters by association. Default order: created_at descending; `sorts` by a property. limit default 100; paging
  {"next": {"after": base64(offset) without padding}} while more remain. `properties` projects onto the listed
  properties that exist on the object, in the stored order. Result: {id, properties, createdAt, updatedAt, archived,
  url (with utm_source, utm_medium, utm_campaign)}.
- get_crm_objects: the found ids in the table's physical (heap) order; url without utm, plus urlTemplate with all utm parts; status COMPLETE.
- manage_crm_objects: update merges properties and sets updatedAt to the clock (hs_lastmodifieddate is left as
  stored); create makes an 18-digit numeric id with the given properties and createdAt = updatedAt = clock, and stores
  the given associations; results carry {id, properties, createdAt, updatedAt, status} and the envelope
  {"results", "status": "COMPLETE", "numErrors": 0}. Unknown actions are errors.
- get_user_details: the logged-in persona's owner (owner_<first>_<last>), include defaults to USER_INFORMATION and
  TOOL_INFORMATION; TEAMS_AND_ROLES adds the primary team.
- get_properties: the named properties that exist, in sort order, with the full property shape. search_properties:
  matchScore = keywords that are substrings of the name or label / number of keywords.
"""
import base64, json, os, random

import db
from registry import ToolError, ctx, tool

HUB = 90210
TYPES = {"contact": "contacts", "company": "companies", "deal": "deals", "ticket": "tickets", "note": "notes",
         "task": "tasks", "call": "calls", "meeting": "meetings", "email": "emails", "product": "products",
         "line_item": "line_items", "quote": "quotes", "lead": "leads", "order": "orders", "cart": "carts",
         "invoice": "invoices", "subscription": "subscriptions", "segment": "segments", "user": "users",
         "campaign": "campaigns", "meeting_event": "meetings"}
TOOL_INFO = {"crmObjectTypeAvailability": {k: {"read": "AVAILABLE", "write": "AVAILABLE"} for k in [
    "CALL", "CAMPAIGN", "CART", "COMPANY", "CONTACT", "DEAL", "EMAIL", "INVOICE", "LEAD", "LINE_ITEM", "MEETING_EVENT",
    "NOTE", "ORDER", "PRODUCT", "QUOTE", "SEGMENT", "SUBSCRIPTION", "TASK", "TICKET", "USER"]},
    "toolAvailability": {k: "AVAILABLE" for k in [
        "get_user_details", "get_organization_details", "search_crm_objects", "get_crm_objects", "manage_crm_objects",
        "search_properties", "get_properties", "search_owners", "get_campaign_contacts_by_type",
        "get_campaign_analytics", "get_campaign_asset_metrics", "submit_feedback", "tool_guidance"]}}
UTM = "utm_source=mcp&utm_medium=ai&utm_campaign=synthetic"


def _clock():
    if os.environ.get("HG_NOW"):
        return ctx()["now"]
    return "2026-07-01T14:00:00Z"


def _now_us():
    s = _clock().replace("Z", "")
    if "." not in s:
        s += ".000000"
    return s[:26] + "Z"


def _otype(t):
    s = str(t or "").strip().lower().replace("-", "_")
    if s.startswith("0-"):
        s = {"0-1": "contacts", "0-2": "companies", "0-3": "deals", "0-5": "tickets"}.get(s, s)
    if s in TYPES:
        return TYPES[s]
    if s.endswith("s"):
        return s
    return s + "s"


def _tpl(ot, utm="utm_source=mcp"):
    return f"https://app.hubspot.com/contacts/{HUB}/{ot}/{{id}}?{utm}"


def _proj(props, want):
    props = props or {}
    if not want:
        return dict(props)
    w = set(want)
    return {k: v for k, v in props.items() if k in w}


def _b64(n):
    return base64.b64encode(str(n).encode()).decode().rstrip("=")


def _unb64(s):
    if s in (None, ""):
        return 0
    s = str(s)
    try:
        return int(base64.b64decode(s + "=" * (-len(s) % 4)).decode())
    except Exception:
        try:
            return int(s)
        except ValueError:
            return 0


def _like(s):
    return "%" + str(s).replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"


def _objs(ot, q=None):
    w = f" and properties::text ilike {db.lit(_like(q))}" if q not in (None, "") else ""
    return db.rows(f"select object_type, id, properties, created_at, updated_at, archived_at from hubspot.hubspot_objects "
                   f"where object_type = {db.lit(ot)} and archived_at is null{w} order by ctid")


def _assoc(ot, oid, to):
    return {r["to_id"] for r in db.rows(
        f"select to_id from hubspot.hubspot_associations where from_type = {db.lit(ot)} and from_id = {db.lit(oid)} "
        f"and to_type = {db.lit(to)}")}


def _num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def _cmp(a, b):
    x, y = _num(a), _num(b)
    if x is not None and y is not None:
        return (x > y) - (x < y)
    a, b = "" if a is None else str(a), "" if b is None else str(b)
    return (a > b) - (a < b)


def _filter_ok(o, f):
    name = f.get("propertyName") or ""
    op = str(f.get("operator") or "EQ").upper()
    val = f.get("value")
    if name.startswith("associations."):
        ids = _assoc(o["object_type"], o["id"], _otype(name.split(".", 1)[1]))
        vals = f.get("values") or [val]
        if op in ("EQ", "IN"):
            return any(str(v) in ids for v in vals)
        if op in ("NEQ", "NOT_IN"):
            return not any(str(v) in ids for v in vals)
        return bool(ids) if op == "HAS_PROPERTY" else not ids
    p = o.get("properties") or {}
    if name in ("hs_object_id", "id") and name not in p:
        pv = o["id"]
    else:
        pv = p.get(name)
    if op == "HAS_PROPERTY":
        return pv not in (None, "")
    if op == "NOT_HAS_PROPERTY":
        return pv in (None, "")
    sv = "" if pv is None else (json.dumps(pv) if isinstance(pv, (dict, list)) else str(pv))
    if isinstance(pv, bool):
        sv = "true" if pv else "false"
    if op == "EQ":
        return sv.lower() == str(val).lower() if val is not None else pv is None
    if op == "NEQ":
        return sv.lower() != str(val).lower()
    if op in ("IN", "NOT_IN"):
        vals = [str(v).lower() for v in (f.get("values") or ([] if val is None else [val]))]
        return (sv.lower() in vals) == (op == "IN")
    if op == "CONTAINS_TOKEN":
        return str(val).strip("*").lower() in sv.lower()
    if op == "NOT_CONTAINS_TOKEN":
        return str(val).strip("*").lower() not in sv.lower()
    if pv is None:
        return False
    if op == "BETWEEN":
        return _cmp(pv, val) >= 0 and _cmp(pv, f.get("highValue")) <= 0
    c = _cmp(pv, val)
    return {"GT": c > 0, "GTE": c >= 0, "LT": c < 0, "LTE": c <= 0}.get(op, False)


def _search_rows(ot, a):
    rs = _objs(ot, a.get("query"))
    groups = a.get("filter_groups") or a.get("filterGroups") or []
    if groups:
        rs = [r for r in rs if any(all(_filter_ok(r, f) for f in (g.get("filters") or [])) for g in groups)]
    sorts = a.get("sorts") or []
    if sorts:
        for s in reversed(sorts):
            if isinstance(s, str):
                s = {"propertyName": s.lstrip("-"), "direction": "DESCENDING" if s.startswith("-") else "ASCENDING"}
            pn = s.get("propertyName")
            rev = str(s.get("direction", "ASCENDING")).upper().startswith("DESC")
            key = (lambda r, pn=pn: _sortkey(r, pn))
            rs.sort(key=key, reverse=rev)
    else:
        rs.sort(key=lambda r: r.get("created_at") or "", reverse=True)
    return rs


def _sortkey(r, pn):
    p = r.get("properties") or {}
    if pn in ("createdate", "createdAt") and p.get(pn) is None:
        v = r.get("created_at")
    elif pn in ("hs_lastmodifieddate", "updatedAt", "lastmodifieddate") and p.get(pn) is None:
        v = r.get("updated_at")
    else:
        v = p.get(pn)
    n = _num(v)
    return (0, n, "") if n is not None else (1, 0, "" if v is None else str(v))


def _result(r, want, ot):
    return {"id": r["id"], "properties": _proj(r.get("properties"), want), "createdAt": r.get("created_at"),
            "updatedAt": r.get("updated_at"), "archived": r.get("archived_at") is not None,
            "url": f"https://app.hubspot.com/contacts/{HUB}/{ot}/{r['id']}?{UTM}"}


@tool("hubspot_health")
def hubspot_health(a):
    return "hubspot is running and healthy.\nDatabase: postgresql - Connected: True"


@tool("search_crm_objects")
def search_crm_objects(a):
    ot = _otype(a.get("object_type") or a.get("objectType"))
    rs = _search_rows(ot, a)
    lim = a.get("limit")
    try:
        lim = int(lim) if lim not in (None, "") else 100
    except (TypeError, ValueError):
        lim = 100
    lim = max(1, min(lim, 200))
    off = _unb64(a.get("after") or a.get("offset"))
    page = rs[off:off + lim]
    out = {"total": len(rs), "results": [_result(r, a.get("properties"), ot) for r in page],
           "urlTemplate": _tpl(ot)}
    if off + lim < len(rs):
        out["paging"] = {"next": {"after": _b64(off + lim)}}
    return out


@tool("get_crm_objects")
def get_crm_objects(a):
    ot = _otype(a.get("object_type") or a.get("objectType"))
    ids = [str(x) for x in (a.get("object_ids") or a.get("objectIds") or [])]
    if not ids:
        return {"results": [], "status": "COMPLETE"}
    rs = db.rows(f"select object_type, id, properties, created_at, updated_at, archived_at from hubspot.hubspot_objects "
                 f"where object_type = {db.lit(ot)} and id in ({', '.join(db.lit(i) for i in ids)}) "
                 f"order by ctid")
    out = []
    for r in rs:
        out.append({"id": r["id"], "properties": _proj(r.get("properties"), a.get("properties")),
                    "createdAt": r.get("created_at"), "updatedAt": r.get("updated_at"),
                    "archived": r.get("archived_at") is not None,
                    "url": f"https://app.hubspot.com/contacts/{HUB}/{ot}/{r['id']}",
                    "urlTemplate": _tpl(ot, UTM)})
    res = {"results": out, "status": "COMPLETE"}
    missing = [i for i in ids if i not in {r["id"] for r in rs}]
    if missing:
        res["numErrors"] = len(missing)
        res["errors"] = [{"status": "error", "category": "OBJECT_NOT_FOUND",
                          "message": f"Could not get some {ot} objects, they may be deleted or not exist.",
                          "context": {"ids": missing}}]
    return res


def _owner_id():
    p = ctx()["persona"] or ""
    r = db.rows(f"select id from hubspot.hubspot_owners where lower(email) = lower({db.lit(p)})")
    return r[0]["id"] if r else None


@tool("manage_crm_objects")
def manage_crm_objects(a):
    ot = _otype(a.get("object_type") or a.get("objectType"))
    act = str(a.get("action") or "").lower()
    objs = a.get("objects") or []
    now = _now_us()
    res = []
    if act in ("update", "upsert"):
        for o in objs:
            oid = str(o.get("id") or o.get("objectId") or "")
            cur = db.rows(f"select properties, created_at from hubspot.hubspot_objects where object_type = {db.lit(ot)} "
                          f"and id = {db.lit(oid)}")
            if not cur:
                raise ToolError({"status": "error", "message": f"Object {oid} of type {ot} not found",
                                 "category": "OBJECT_NOT_FOUND"})
            db.execute(f"update hubspot.hubspot_objects set properties = coalesce(properties, '{{}}'::jsonb) || "
                       f"{db.lit(json.dumps(o.get('properties') or {}))}::jsonb, updated_at = {db.lit(now)} "
                       f"where object_type = {db.lit(ot)} and id = {db.lit(oid)}")
            r = db.rows(f"select properties, created_at, updated_at from hubspot.hubspot_objects where id = {db.lit(oid)}")[0]
            res.append({"id": oid, "properties": r["properties"], "createdAt": r["created_at"],
                        "updatedAt": r["updated_at"], "status": "COMPLETE"})
    elif act == "create":
        for o in objs:
            oid = str(random.randint(10 ** 17, 10 ** 18 - 1))
            props = dict(o.get("properties") or {})
            db.execute(f"insert into hubspot.hubspot_objects (object_type, id, properties, created_at, updated_at) values "
                       f"({db.lit(ot)}, {db.lit(oid)}, {db.lit(json.dumps(props))}::jsonb, {db.lit(now)}, {db.lit(now)})")
            for asc in o.get("associations") or []:
                to = asc.get("targetObjectId") or (asc.get("to") or {}).get("id")
                tt = _otype(asc.get("targetObjectType") or asc.get("toObjectType") or "")
                if to:
                    db.execute(f"insert into hubspot.hubspot_associations (from_type, from_id, to_type, to_id, labels) "
                               f"values ({db.lit(ot)}, {db.lit(oid)}, {db.lit(tt)}, {db.lit(str(to))}, '[]'::jsonb), "
                               f"({db.lit(tt)}, {db.lit(str(to))}, {db.lit(ot)}, {db.lit(oid)}, '[]'::jsonb)")
            stored = db.rows(f"select properties from hubspot.hubspot_objects where id = {db.lit(oid)}")[0]["properties"]
            res.append({"id": oid, "properties": stored, "createdAt": now, "updatedAt": now, "status": "COMPLETE"})
    elif act in ("delete", "archive"):
        for o in objs:
            oid = o if isinstance(o, str) else str(o.get("id") or o.get("objectId") or "")
            db.execute(f"update hubspot.hubspot_objects set archived_at = {db.lit(now)} where object_type = {db.lit(ot)} "
                       f"and id = {db.lit(oid)}")
            res.append({"id": oid, "status": "COMPLETE"})
    else:
        raise ToolError({"status": "error", "message": f"Invalid action '{a.get('action')}'. "
                                                       f"Expected one of: create, update, delete"})
    return {"results": res, "status": "COMPLETE", "numErrors": 0}


@tool("get_user_details")
def get_user_details(a):
    p = ctx()["persona"] or ""
    r = db.rows(f"select * from hubspot.hubspot_owners where lower(email) = lower({db.lit(p)})")
    if r:
        o = r[0]
        uid = "user_" + o["id"].split("owner_", 1)[-1]
        info = {"ownerId": o["id"], "userId": uid, "email": o["email"], "firstName": o["first_name"],
                "lastName": o["last_name"]}
    else:
        stem = p.split("@")[0].replace(".", "_")
        uid = "user_" + stem
        parts = p.split("@")[0].split(".")
        info = {"ownerId": "owner_" + stem, "userId": uid, "email": p, "firstName": parts[0].title(),
                "lastName": parts[-1].title() if len(parts) > 1 else ""}
    inc = [str(x).upper() for x in (a.get("include") or ["USER_INFORMATION", "TOOL_INFORMATION"])]
    out = {"userId": uid, "hubId": HUB}
    if "USER_INFORMATION" in inc:
        out["userInformation"] = info
    if "TOOL_INFORMATION" in inc:
        out["toolInformation"] = TOOL_INFO
    if "TEAMS_AND_ROLES" in inc:
        teams = db.rows("select * from hubspot.hubspot_teams order by id")
        mine = next((t for t in teams if info["ownerId"] in (t.get("member_owner_ids") or [])), teams[0] if teams else None)
        out["teamsAndRoles"] = {"primaryTeam": {"id": mine["id"], "name": mine["name"],
                                                "memberOwnerIds": mine.get("member_owner_ids") or []} if mine else None,
                                "jobTitle": "", "seats": [], "directReports": []}
    return out


def _prop_rows(ot):
    return db.rows(f"select * from hubspot.hubspot_properties where object_type = {db.lit(ot)} order by sort_idx, name")


def _prop_full(p):
    return {"name": p["name"], "label": p["label"], "description": p["description"], "type": p["type"],
            "fieldType": p["field_type"], "groupName": p["group_name"], "options": p["options"] or [],
            "archived": bool(p["archived"]), "calculated": bool(p["calculated"]), "hidden": bool(p["hidden"])}


@tool("get_properties")
def get_properties(a):
    ot = _otype(a.get("objectType") or a.get("object_type"))
    names = a.get("propertyNames")
    rows = _prop_rows(ot)
    if names:
        rows = [p for p in rows if p["name"] in set(names)]
    return {"results": [_prop_full(p) for p in rows]}


@tool("search_properties")
def search_properties(a):
    ot = _otype(a.get("objectType") or a.get("object_type"))
    kws = [str(k).lower() for k in (a.get("keywords") or [])]
    if a.get("query"):
        kws += [str(a["query"]).lower()]
    out = []
    for p in _prop_rows(ot):
        d = {"name": p["name"], "label": p["label"], "description": p["description"], "type": p["type"],
             "fieldType": p["field_type"], "groupName": p["group_name"]}
        if kws:
            hit = sum(1 for k in kws if k in p["name"].lower() or k in (p["label"] or "").lower())
            if not hit:
                continue
            d["matchScore"] = hit / len(kws)
        out.append(d)
    if kws:
        out.sort(key=lambda d: -d["matchScore"])
    lim = a.get("limit")
    if lim:
        out = out[:int(lim)]
    return {"results": out}


@tool("search_owners")
def search_owners(a):
    rs = db.rows("select * from hubspot.hubspot_owners order by id")
    q = str(a.get("searchQuery") or "").lower()
    ids = set(a.get("ownerIds") or [])
    if q:
        rs = [r for r in rs if q in f"{r['first_name']} {r['last_name']} {r['email']}".lower()]
    if ids:
        rs = [r for r in rs if r["id"] in ids]
    off = int(a.get("offset") or 0)
    lim = int(a.get("limit") or 100)
    page = rs[off:off + lim]
    return {"results": [{"id": r["id"], "email": r["email"], "firstName": r["first_name"], "lastName": r["last_name"],
                         "userId": r.get("user_id"), "type": r.get("type"), "archived": not r.get("is_active", True),
                         "teams": r.get("teams") or [], "createdAt": r.get("created_at")} for r in page],
            "total": len(rs)}


@tool("get_organization_details")
def get_organization_details(a):
    return {"hubId": HUB, "accountType": "STANDARD", "timeZone": "America/Chicago", "companyCurrency": "USD",
            "uiDomain": "app.hubspot.com", "dataHostingLocation": "na1"}


@tool("tool_guidance")
def tool_guidance(a):
    return {"toolsWithNoInstructions": {str(n): "NO_INSTRUCTIONS" for n in (a.get("toolNames") or [])}}


@tool("submit_feedback")
def submit_feedback(a):
    return {"status": "SUCCESS", "message": "Feedback submitted"}


@tool("get_campaign_contacts_by_type")
def get_campaign_contacts_by_type(a):
    return {"results": [], "total": 0}


@tool("get_campaign_analytics")
def get_campaign_analytics(a):
    return {"results": []}


@tool("get_campaign_asset_metrics")
def get_campaign_asset_metrics(a):
    return {"results": []}
