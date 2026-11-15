"""Airtable tools for the StarPM simulator, fitted to recorded platform outputs (golden_*.json).

Measured platform behaviour:
- One workspace and one base (appPropertyOps); an unknown base id is a NOT_FOUND error.
- Records render as {id, createdTime (the stored created_time text), fields}. Fields are keyed by field NAME in the
  stored jsonb key order (jsonb sorts the field ids by length, then bytes); a singleSelect stored as a choice id (or
  name) renders as the choice object {id, name, color}; empty values ("") are kept.
- list_records_for_table: records ordered by createdTime then id; no pageSize returns every record; with pageSize the
  page carries nextCursor = base64(offset) without padding ("MTAw" = 100) while more remain. recordIds narrows to
  those ids. filters must be an operator object ({"operator": ..., "operands": [...]}); a bare {field: value} map is
  the platform's INVALID_REQUEST_UNKNOWN "Unknown filter operator: None".
- search_records: the query is split into alphanumeric tokens; a record matches when any token is a case-insensitive
  substring of its field values; rank by the number of distinct tokens matched (desc), then the table's physical
  (heap) order, which is the platform's unordered scan order (an UPDATEd row moves to the end). The table may be given
  by id or name.
- search_bases matches the base name (substring); the recorded calls all returned {"bases": [], "askUser": false}.
- Writes: update returns only the fields it set (rendered); create returns the new record with only its given fields,
  createdTime = clock with microseconds; comments return {id, text, createdTime, author, reactions}.
"""
import base64, json, os, random, re, string

import db
from registry import ToolError, ctx, tool

BASE_ERR = "Base '{}' not found"


def _clock():
    if os.environ.get("HG_NOW"):
        return ctx()["now"]
    return "2026-07-01T14:00:00Z"


def _now_us():
    s = _clock().replace("Z", "")
    if "." not in s:
        s += ".000000"
    return s[:26] + "Z"


def _rid(prefix):
    return prefix + "".join(random.choice(string.ascii_letters + string.digits) for _ in range(14))


def _err(kind, msg):
    raise ToolError({"error": {"type": kind, "message": msg}})


def _base(base_id):
    r = db.rows(f"select * from airtable.airtable_bases where id = {db.lit(base_id)}")
    if not r:
        _err("NOT_FOUND", BASE_ERR.format(base_id))
    return r[0]


def _tables(base_id):
    return db.rows(f"select * from airtable.airtable_tables where base_id = {db.lit(base_id)} order by order_idx, id")


def _fields(table_id):
    return db.rows(f"select * from airtable.airtable_fields where table_id = {db.lit(table_id)} "
                   f"order by order_idx, id")


def _table(base_id, ref):
    _base(base_id)
    for t in _tables(base_id):
        if ref in (t["id"], t["name"]) or str(ref).lower() == t["name"].lower():
            return t
    _err("NOT_FOUND", f"Table '{ref}' not found in base '{base_id}'")


def _field_obj(f):
    return {"id": f["id"], "name": f["name"], "type": f["type"], "description": f["description"] or "",
            "options": f["options"] if f["options"] is not None else {}}


def _render_value(f, v):
    if f and f["type"] in ("singleSelect",) and isinstance(v, str) and v:
        for ch in (f["options"] or {}).get("choices", []):
            if v in (ch["id"], ch["name"]):
                return ch
    if f and f["type"] == "multipleSelects" and isinstance(v, list):
        out = []
        for x in v:
            ch = next((c for c in (f["options"] or {}).get("choices", []) if x in (c["id"], c["name"])), None)
            out.append(ch or x)
        return out
    return v


def _render(rec, fmap, only=None):
    out = {}
    for fid, v in (rec.get("fields") or {}).items():
        f = fmap.get(fid)
        if only is not None and fid not in only:
            continue
        out[f["name"] if f else fid] = _render_value(f, v)
    return {"id": rec["id"], "createdTime": rec["created_time"], "fields": out}


def _records(table_id, physical=False):
    order = "ctid" if physical else "created_time, id"
    return db.rows(f"select id, table_id, fields, created_time, last_modified_time from airtable.airtable_records "
                   f"where table_id = {db.lit(table_id)} order by {order}")


def _fid(fields, key):
    """A field id for a name or id given by the caller (case-insensitive name match as a fallback)."""
    for f in fields:
        if key == f["id"] or key == f["name"]:
            return f["id"]
    for f in fields:
        if str(key).lower() == f["name"].lower():
            return f["id"]
    return None


def _store_value(f, v):
    if f and f["type"] == "singleSelect":
        if isinstance(v, dict):
            v = v.get("id") or v.get("name")
        for ch in (f["options"] or {}).get("choices", []):
            if v in (ch["id"], ch["name"]):
                return ch["id"]
    return v


def _text(v):
    if isinstance(v, dict):
        return v.get("name") or json.dumps(v)
    if isinstance(v, list):
        return " ".join(_text(x) for x in v)
    return "" if v is None else str(v)


def _match_filter(flt, rec, fields, fmap):
    op = flt.get("operator") if isinstance(flt, dict) else None
    if op is None:
        _err("INVALID_REQUEST_UNKNOWN", "Unknown filter operator: None")
    ops = flt.get("operands") or []
    o = str(op).lower()
    if o in ("and", "or"):
        res = [_match_filter(x, rec, fields, fmap) for x in ops]
        return all(res) if o == "and" else any(res)
    if o == "not":
        return not _match_filter(ops[0], rec, fields, fmap)
    if len(ops) < 1:
        _err("INVALID_REQUEST_UNKNOWN", f"Unknown filter operator: {op}")
    fid = _fid(fields, ops[0]) or ops[0]
    f = fmap.get(fid)
    raw = (rec.get("fields") or {}).get(fid)
    val = _text(_render_value(f, raw)) if raw is not None else ""
    arg = ops[1] if len(ops) > 1 else None
    a = _text(arg)
    if o in ("=", "eq", "is"):
        return val.lower() == a.lower()
    if o in ("!=", "neq", "isnot"):
        return val.lower() != a.lower()
    if o in ("contains", "has"):
        return a.lower() in val.lower()
    if o in ("doesnotcontain",):
        return a.lower() not in val.lower()
    if o in ("isempty",):
        return val == ""
    if o in ("isnotempty",):
        return val != ""
    if o in (">", "<", ">=", "<="):
        try:
            x, y = float(val), float(a)
        except ValueError:
            x, y = val, a
        return {">": x > y, "<": x < y, ">=": x >= y, "<=": x <= y}[o]
    _err("INVALID_REQUEST_UNKNOWN", f"Unknown filter operator: {op}")


def _cursor_offset(c):
    if not c:
        return 0
    s = str(c)
    try:
        return int(base64.b64decode(s + "=" * (-len(s) % 4)).decode())
    except Exception:
        try:
            return int(s)
        except ValueError:
            return 0


def _cursor(n):
    return base64.b64encode(str(n).encode()).decode().rstrip("=")


@tool("airtable_health")
def airtable_health(a):
    return "airtable is running and healthy.\nDatabase: postgresql - Connected: True"


@tool("ping")
def ping(a):
    return "pong"


@tool("list_workspaces")
def list_workspaces(a):
    w = db.rows("select * from airtable.airtable_workspaces order by id")
    return {"workspaces": [{"id": x["id"], "name": x["name"], "permissionLevel": x["permission_level"]} for x in w]}


@tool("list_bases")
def list_bases(a):
    b = db.rows("select * from airtable.airtable_bases order by created_time, id")
    return {"bases": [{"id": x["id"], "name": x["name"], "permissionLevel": x["permission_level"]} for x in b]}


@tool("search_bases")
def search_bases(a):
    q = a.get("searchQuery")
    if q is None:
        raise ToolError("params must have required property 'searchQuery'")
    b = db.rows(f"select * from airtable.airtable_bases where name ilike {db.lit('%' + str(q) + '%')} "
                f"order by created_time, id")
    return {"bases": [{"id": x["id"], "name": x["name"], "permissionLevel": x["permission_level"]} for x in b],
            "askUser": False}


@tool("list_tables_for_base")
def list_tables_for_base(a):
    base = a.get("baseId")
    _base(base)
    out = []
    for t in _tables(base):
        views = db.rows(f"select * from airtable.airtable_views where table_id = {db.lit(t['id'])} order by order_idx, id")
        out.append({"id": t["id"], "name": t["name"], "primaryFieldId": t["primary_field_id"],
                    "description": t["description"] or "", "fields": [_field_obj(f) for f in _fields(t["id"])],
                    "views": [{"id": v["id"], "name": v["name"], "type": v["type"]} for v in views]})
    return {"tables": out}


@tool("get_table_schema")
def get_table_schema(a):
    base = a.get("baseId")
    _base(base)
    out = []
    for spec in a.get("tables") or []:
        if isinstance(spec, str):
            spec = {"tableId": spec}
        t = _table(base, spec.get("tableId") or spec.get("id") or spec.get("name"))
        fl = _fields(t["id"])
        want = spec.get("fieldIds")
        if want is not None:
            fl = [f for f in fl if f["id"] in want]
        out.append({"id": t["id"], "name": t["name"], "fields": [_field_obj(f) for f in fl]})
    return {"tables": out}


@tool("list_records_for_table")
def list_records_for_table(a):
    t = _table(a.get("baseId"), a.get("tableId"))
    fields = _fields(t["id"])
    fmap = {f["id"]: f for f in fields}
    recs = _records(t["id"])
    if a.get("recordIds"):
        ids = list(a["recordIds"])
        recs = [r for r in recs if r["id"] in ids]
    if a.get("filters"):
        recs = [r for r in recs if _match_filter(a["filters"], r, fields, fmap)]
    for s in reversed(a.get("sort") or []):
        if isinstance(s, dict):
            fid = _fid(fields, s.get("fieldId") or s.get("field")) or s.get("fieldId")
            rev = str(s.get("direction", "asc")).lower().startswith("desc")
            recs.sort(key=lambda r: _text((r.get("fields") or {}).get(fid)), reverse=rev)
    only = None
    if a.get("fieldIds"):
        only = {_fid(fields, x) or x for x in a["fieldIds"]}
    off = _cursor_offset(a.get("cursor"))
    size = a.get("pageSize")
    page = recs[off:off + int(size)] if size else recs[off:]
    out = {"records": [_render(r, fmap, only) for r in page]}
    if size and off + int(size) < len(recs):
        out["nextCursor"] = _cursor(off + int(size))
    return out


_TOK = re.compile(r"[A-Za-z0-9]+")


@tool("search_records")
def search_records(a):
    t = _table(a.get("baseId"), a.get("table") or a.get("tableId"))
    fields = _fields(t["id"])
    fmap = {f["id"]: f for f in fields}
    toks = list(dict.fromkeys(x.lower() for x in _TOK.findall(str(a.get("query") or ""))))
    restrict = a.get("fields")
    if isinstance(restrict, str):
        restrict = [restrict]
    only = {_fid(fields, x) or x for x in restrict} if restrict else None
    scored = []
    for i, r in enumerate(_records(t["id"], physical=True)):
        hay = " ".join(_text(_render_value(fmap.get(k), v)) for k, v in (r.get("fields") or {}).items()
                       if only is None or k in only).lower()
        n = sum(1 for x in toks if x in hay)
        if n:
            scored.append((-n, i, r))
    scored.sort(key=lambda x: (x[0], x[1]))
    return {"records": [_render(r, fmap) for _, _, r in scored]}


def _apply(t, rec_in, fields, typecast=True):
    fmap = {f["id"]: f for f in fields}
    new = {}
    for k, v in (rec_in.get("fields") or {}).items():
        fid = _fid(fields, k)
        if fid is None:
            _err("UNKNOWN_FIELD_NAME", f"Unknown field name: \"{k}\"")
        new[fid] = _store_value(fmap[fid], v)
    return new


@tool("update_records_for_table")
def update_records_for_table(a):
    t = _table(a.get("baseId"), a.get("tableId"))
    fields = _fields(t["id"])
    fmap = {f["id"]: f for f in fields}
    now = _now_us()
    me = _me()
    out = []
    for rin in a.get("records") or []:
        rid = rin.get("id")
        cur = db.rows(f"select id, fields, created_time from airtable.airtable_records where id = {db.lit(rid)} "
                      f"and table_id = {db.lit(t['id'])}")
        if not cur:
            _err("NOT_FOUND", f"Record '{rid}' not found")
        new = _apply(t, rin, fields)
        db.execute(f"update airtable.airtable_records set fields = coalesce(fields, '{{}}'::jsonb) || "
                   f"{db.lit(json.dumps(new))}::jsonb, last_modified_time = {db.lit(now)}, "
                   f"last_modified_by_id = {db.lit(me['id'] if me else None)} where id = {db.lit(rid)}")
        shown = db.rows(f"select {db.lit(json.dumps(new))}::jsonb as fields")[0]["fields"]
        out.append(_render({"id": rid, "created_time": cur[0]["created_time"], "fields": shown}, fmap))
    return {"records": out}


@tool("create_records_for_table")
def create_records_for_table(a):
    t = _table(a.get("baseId"), a.get("tableId"))
    fields = _fields(t["id"])
    fmap = {f["id"]: f for f in fields}
    now = _now_us()
    me = _me()
    out = []
    for rin in a.get("records") or []:
        new = _apply(t, rin, fields)
        rid = _rid("rec")
        db.execute(f"insert into airtable.airtable_records (id, table_id, fields, created_time, last_modified_time, "
                   f"created_by_id, last_modified_by_id) values ({db.lit(rid)}, {db.lit(t['id'])}, "
                   f"{db.lit(json.dumps(new))}::jsonb, {db.lit(now)}, {db.lit(now)}, "
                   f"{db.lit(me['id'] if me else None)}, {db.lit(me['id'] if me else None)})")
        # the platform echoes the given fields in the order given
        shown = {}
        for k, v in new.items():
            shown[k] = v
        r = _render({"id": rid, "created_time": now, "fields": shown}, fmap)
        out.append(r)
    return {"records": out}


@tool("delete_records_for_table")
def delete_records_for_table(a):
    t = _table(a.get("baseId"), a.get("tableId"))
    out = []
    for rid in a.get("recordIds") or []:
        db.execute(f"delete from airtable.airtable_records where id = {db.lit(rid)} and table_id = {db.lit(t['id'])}")
        out.append({"id": rid, "deleted": True})
    return {"records": out}


def _me():
    p = ctx()["persona"]
    r = db.rows(f"select * from airtable.airtable_users where lower(email) = lower({db.lit(p)})")
    return r[0] if r else None


def _comment(c, users):
    u = users.get(c["author_id"]) or {"id": c["author_id"], "name": None, "email": None}
    out = {"id": c["id"], "text": c["text_body"], "createdTime": c["created_time"],
           "author": {"id": u["id"], "name": u["name"], "email": u["email"]}, "reactions": []}
    if c.get("parent_comment_id"):
        out["parentCommentId"] = c["parent_comment_id"]
    return out


@tool("list_record_comments")
def list_record_comments(a):
    _table(a.get("baseId"), a.get("tableId"))
    cs = db.rows(f"select * from airtable.airtable_comments where record_id = {db.lit(a.get('recordId'))} "
                 f"order by created_time, id")
    users = {u["id"]: u for u in db.rows("select * from airtable.airtable_users")}
    return {"comments": [_comment(c, users) for c in cs]}


@tool("create_record_comment")
def create_record_comment(a):
    t = _table(a.get("baseId"), a.get("tableId"))
    rid = a.get("recordId")
    if not db.rows(f"select id from airtable.airtable_records where id = {db.lit(rid)}"):
        _err("NOT_FOUND", f"Record '{rid}' not found")
    me = _me() or {"id": "usr_" + ctx()["persona"].split("@")[0].replace(".", "_"), "name": None,
                   "email": ctx()["persona"]}
    cid = _rid("com")
    now = _now_us()
    db.execute(f"insert into airtable.airtable_comments (id, base_id, table_id, record_id, author_id, text_body, "
               f"parent_comment_id, created_time, last_updated_time, mentioned_ids) values ({db.lit(cid)}, "
               f"{db.lit(a.get('baseId'))}, {db.lit(t['id'])}, {db.lit(rid)}, {db.lit(me['id'])}, "
               f"{db.lit(a.get('text'))}, {db.lit(a.get('parentCommentId'))}, {db.lit(now)}, {db.lit(now)}, '[]'::jsonb)")
    return _comment({"id": cid, "text_body": a.get("text"), "created_time": now, "author_id": me["id"],
                     "parent_comment_id": a.get("parentCommentId")}, {me["id"]: me})


@tool("list_pages_for_base")
def list_pages_for_base(a):
    base = a.get("baseId")
    _base(base)
    out = []
    for i in db.rows(f"select * from airtable.airtable_interfaces where base_id = {db.lit(base)} order by id"):
        pages = db.rows(f"select * from airtable.airtable_pages where interface_id = {db.lit(i['id'])} "
                        f"order by order_idx, id")
        out.append({"id": i["id"], "name": i["name"],
                    "pages": [dict({"id": p["id"], "name": p["name"], "pageType": p["page_type"],
                                    "sourceTableId": p["source_table_id"]}, **(p["config"] or {})) for p in pages]})
    return {"interfaces": out}


# ---- tools with no recorded calls: shapes follow the recorded read tools (list_tables_for_base, records)

def _page(base_id, page_id):
    _base(base_id)
    r = db.rows(f"select * from airtable.airtable_pages where base_id = {db.lit(base_id)} and id = {db.lit(page_id)}")
    if not r:
        _err("NOT_FOUND", f"Page '{page_id}' not found")
    return r[0]


@tool("list_records_for_page")
def list_records_for_page(a):
    p = _page(a.get("baseId"), a.get("pageId"))
    args = {"baseId": a.get("baseId"), "tableId": p["source_table_id"]}
    for k in ("filters", "pageSize", "cursor"):
        if a.get(k) is not None:
            args[k] = a[k]
    return list_records_for_table(args)


@tool("get_record_for_page")
def get_record_for_page(a):
    path = a.get("path") or {}
    rid = path.get("recordId") or path.get("id")
    if path.get("pageId"):
        tid = _page(a.get("baseId"), path["pageId"])["source_table_id"]
    else:
        r = db.rows(f"select table_id from airtable.airtable_records where id = {db.lit(rid)}")
        if not r:
            _err("NOT_FOUND", f"Record '{rid}' not found")
        tid = r[0]["table_id"]
    out = list_records_for_table({"baseId": a.get("baseId"), "tableId": tid, "recordIds": [rid]})["records"]
    if not out:
        _err("NOT_FOUND", f"Record '{rid}' not found")
    return out[0]


def _new_field(table_id, spec, idx, primary=False):
    fid = _rid("fld")
    db.execute(f"insert into airtable.airtable_fields (id, table_id, name, type, description, options, order_idx, "
               f"is_primary) values ({db.lit(fid)}, {db.lit(table_id)}, {db.lit(spec.get('name'))}, "
               f"{db.lit(spec.get('type') or 'singleLineText')}, {db.lit(spec.get('description') or '')}, "
               f"{db.lit(json.dumps(spec.get('options') or {}))}::jsonb, {idx}, {db.lit(primary)})")
    return db.rows(f"select * from airtable.airtable_fields where id = {db.lit(fid)}")[0]


def _table_obj(t):
    views = db.rows(f"select * from airtable.airtable_views where table_id = {db.lit(t['id'])} order by order_idx, id")
    return {"id": t["id"], "name": t["name"], "primaryFieldId": t["primary_field_id"],
            "description": t["description"] or "", "fields": [_field_obj(f) for f in _fields(t["id"])],
            "views": [{"id": v["id"], "name": v["name"], "type": v["type"]} for v in views]}


def _make_table(base_id, name, fields, description=None):
    if not fields:
        _err("INVALID_REQUEST_UNKNOWN", "A table needs at least one field")
    tid = _rid("tbl")
    n = len(_tables(base_id))
    db.execute(f"insert into airtable.airtable_tables (id, base_id, name, description, primary_field_id, order_idx) "
               f"values ({db.lit(tid)}, {db.lit(base_id)}, {db.lit(name)}, {db.lit(description or '')}, NULL, {n})")
    first = None
    for i, spec in enumerate(fields):
        f = _new_field(tid, spec, i, primary=(i == 0))
        first = first or f["id"]
    db.execute(f"update airtable.airtable_tables set primary_field_id = {db.lit(first)} where id = {db.lit(tid)}")
    db.execute(f"insert into airtable.airtable_views (id, table_id, name, type, order_idx) values "
               f"({db.lit(_rid('viw'))}, {db.lit(tid)}, 'Grid view', 'grid', 0)")
    return _table_obj(db.rows(f"select * from airtable.airtable_tables where id = {db.lit(tid)}")[0])


@tool("create_table")
def create_table(a):
    _base(a.get("baseId"))
    return _make_table(a.get("baseId"), a.get("name"), a.get("fields") or [], a.get("description"))


@tool("update_table")
def update_table(a):
    t = _table(a.get("baseId"), a.get("tableId"))
    sets = []
    if a.get("name") is not None:
        sets.append(f"name = {db.lit(a['name'])}")
    if a.get("description") is not None:
        sets.append(f"description = {db.lit(a['description'])}")
    if sets:
        db.execute(f"update airtable.airtable_tables set {', '.join(sets)} where id = {db.lit(t['id'])}")
    return _table_obj(db.rows(f"select * from airtable.airtable_tables where id = {db.lit(t['id'])}")[0])


@tool("create_field")
def create_field(a):
    t = _table(a.get("baseId"), a.get("tableId"))
    spec = a.get("field") or {}
    if not spec.get("name"):
        _err("INVALID_REQUEST_UNKNOWN", "Field name is required")
    if _fid(_fields(t["id"]), spec["name"]):
        _err("DUPLICATE_OR_EMPTY_FIELD_NAME", f"Field name '{spec['name']}' already exists")
    return _field_obj(_new_field(t["id"], spec, len(_fields(t["id"]))))


@tool("update_field")
def update_field(a):
    t = _table(a.get("baseId"), a.get("tableId"))
    fid = a.get("fieldId")
    if not db.rows(f"select id from airtable.airtable_fields where id = {db.lit(fid)} and table_id = {db.lit(t['id'])}"):
        _err("NOT_FOUND", f"Field '{fid}' not found")
    sets = []
    if a.get("name") is not None:
        sets.append(f"name = {db.lit(a['name'])}")
    if a.get("description") is not None:
        sets.append(f"description = {db.lit(a['description'])}")
    if a.get("options") is not None:
        sets.append(f"options = {db.lit(json.dumps(a['options']))}::jsonb")
    if sets:
        db.execute(f"update airtable.airtable_fields set {', '.join(sets)} where id = {db.lit(fid)}")
    return _field_obj(db.rows(f"select * from airtable.airtable_fields where id = {db.lit(fid)}")[0])


@tool("create_base")
def create_base(a):
    ws = a.get("workspaceId")
    if not db.rows(f"select id from airtable.airtable_workspaces where id = {db.lit(ws)}"):
        _err("NOT_FOUND", f"Workspace '{ws}' not found")
    bid = _rid("app")
    db.execute(f"insert into airtable.airtable_bases (id, workspace_id, name, permission_level, created_time) values "
               f"({db.lit(bid)}, {db.lit(ws)}, {db.lit(a.get('name'))}, 'create', {db.lit(_now_us())})")
    tables = [_make_table(bid, t.get("name"), t.get("fields") or [], t.get("description"))
              for t in (a.get("tables") or [])]
    return {"id": bid, "tables": tables}
