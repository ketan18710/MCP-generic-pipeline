"""Airtable tools for the MoveOps simulator, fitted to recorded platform outputs (golden_*.json).

Rewritten from the StarPM copy: MoveOps names the tools airtable_<verb> and keeps one airtable.tables row per table
with its fields and views as JSON text columns, and one airtable.records row per record with fields as JSON text keyed
by field NAME (StarPM had separate fields/views tables and fields keyed by id).

Measured platform behaviour:
- list_bases: every base ordered by id, {"bases": [{id, name}], "next_cursor": null}.
- list_tables: tables of the base ordered by id. detail_level "full" (the default) gives {id, name, base_id,
  description, fields (stored objects as is), views}; "identifiersOnly" keeps fields as {id, name, type} only;
  "tableIdentifiersOnly" gives {id, name}. A base with no tables (or an unknown base) gives an empty list.
- describe_table: one table object of the list_tables shape for that detail_level.
- Records render as {id, table_id, fields (stored JSON, stored key order), created_time, modified_time}, ordered by id
  in byte order (COLLATE "C"). list_records pages with limit (default 50) and cursor = base64(offset) without padding
  ("NTA" = 50); next_cursor is null on the last page.
- search_records: case-insensitive substring of the value in the named field; a field the table lacks matches nothing
  (no error).
- update_records: merges the given fields into each record, sets modified_time to the clock, and returns the list of
  full updated records.
"""
import base64, json

import db
from registry import ToolError, ctx, tool


def _err(msg):
    raise ToolError({"error": msg})


def _tables(base_id):
    return db.rows(f"select id, name, base_id, description, fields, views from airtable.tables "
                   f"where base_id = {db.lit(base_id)} order by id collate \"C\"")


def _j(s, default):
    if s is None or s == "":
        return default
    try:
        return json.loads(s)
    except Exception:
        return default


def _table_obj(t, detail):
    if detail == "tableIdentifiersOnly":
        return {"id": t["id"], "name": t["name"]}
    fields = _j(t["fields"], [])
    if detail == "identifiersOnly":
        fields = [{"id": f.get("id"), "name": f.get("name"), "type": f.get("type")} for f in fields]
    return {"id": t["id"], "name": t["name"], "base_id": t["base_id"], "description": t["description"],
            "fields": fields, "views": _j(t["views"], [])}


def _find_table(base_id, ref):
    ref = "" if ref is None else str(ref)
    ts = _tables(base_id)
    for t in ts:
        if ref in (t["id"], t["name"]):
            return t
    for t in ts:
        if ref.lower() == (t["name"] or "").lower():
            return t
    _err(f"Table '{ref}' not found in base '{base_id}'")


def _rec(r):
    return {"id": r["id"], "table_id": r["table_id"], "fields": _j(r["fields"], {}),
            "created_time": r["created_time"], "modified_time": r["modified_time"]}


def _records(table_id):
    return [_rec(r) for r in db.rows(
        f"select id, table_id, fields, created_time, modified_time from airtable.records "
        f"where table_id = {db.lit(table_id)} order by id collate \"C\"")]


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


def _text(v):
    if v is None:
        return ""
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (dict, list)):
        return json.dumps(v)
    return str(v)


@tool("airtable_health")
def airtable_health(a):
    return {"status": "healthy", "service": "airtable"}


@tool("airtable_list_bases")
def list_bases(a):
    bases = db.rows("select id, name from airtable.bases order by id collate \"C\"")
    return {"bases": [{"id": b["id"], "name": b["name"]} for b in bases], "next_cursor": None}


@tool("airtable_list_tables")
def list_tables(a):
    detail = a.get("detail_level") or "full"
    return {"tables": [_table_obj(t, detail) for t in _tables(a.get("base_id"))], "next_cursor": None}


@tool("airtable_describe_table")
def describe_table(a):
    t = _find_table(a.get("base_id"), a.get("table_id"))
    return _table_obj(t, a.get("detail_level") or "full")


@tool("airtable_list_records")
def list_records(a):
    t = _find_table(a.get("base_id"), a.get("table_name"))
    recs = _records(t["id"])
    limit = a.get("limit") or a.get("max_records") or 50
    try:
        limit = int(limit)
    except (TypeError, ValueError):
        limit = 50
    off = _cursor_offset(a.get("cursor"))
    page = recs[off:off + limit]
    nxt = _cursor(off + limit) if off + limit < len(recs) else None
    return {"records": page, "next_cursor": nxt}


@tool("airtable_get_record")
def get_record(a):
    t = _find_table(a.get("base_id"), a.get("table_name"))
    for r in _records(t["id"]):
        if r["id"] == a.get("record_id"):
            return r
    _err(f"Record '{a.get('record_id')}' not found")


@tool("airtable_search_records")
def search_records(a):
    t = _find_table(a.get("base_id"), a.get("table_name"))
    field, value = a.get("field_name"), _text(a.get("value")).lower()
    out = []
    for r in _records(t["id"]):
        f = r["fields"]
        if field in f and value in _text(f[field]).lower():
            out.append(r)
    lim = a.get("limit")
    if isinstance(lim, int) and lim > 0:
        out = out[:lim]
    return {"records": out, "next_cursor": None}


@tool("airtable_update_records")
def update_records(a):
    t = _find_table(a.get("base_id"), a.get("table_id"))
    now = ctx()["now"]
    out = []
    for item in a.get("records") or []:
        rid = item.get("id")
        r = db.rows(f"select id, table_id, fields, created_time, modified_time from airtable.records "
                    f"where id = {db.lit(rid)} and table_id = {db.lit(t['id'])}")
        if not r:
            _err(f"Record '{rid}' not found")
        rec = _rec(r[0])
        rec["fields"].update(item.get("fields") or {})
        rec["modified_time"] = now
        db.execute(f"update airtable.records set fields = {db.lit(json.dumps(rec['fields']))}, "
                   f"modified_time = {db.lit(now)} where id = {db.lit(rid)}")
        out.append(rec)
    return out
