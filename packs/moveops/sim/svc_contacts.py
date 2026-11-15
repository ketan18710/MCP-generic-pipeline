"""Contacts tools (contacts_*) over contacts.contacts, shaped like the recorded platform outputs.

As measured on the golden corpora:
- A contact is the row itself (contact_id, first_name, last_name, is_user, gender, age, nationality, city_living,
  country, status, job, description, phone, email, address), with the row's NULLs. MoveOps: is_user is the stored flag
  (true for the 22 @moveops.com staff; the platform returned true for Marcus Thorne and Hana Kim to other personas),
  not StarPM's "the persona's own contact".
- contacts_search_contacts: the whole query is one case-insensitive substring of first_name, last_name or email
  (a full name "Robert Finley" finds nothing; the job is not searched: "fire" misses the "Fire Extinguisher ..."
  technician). Results ordered by last_name, first_name; {"contacts": [...], "next_cursor": null}.
- contacts_get_contacts / contacts_show_data: every contact in that order, `limit` per page (default 100), next_cursor
  base64(str(next offset)) without padding ("NTA" after 50, MoveOps; StarPM gave the bare offset) or null.
"""
import base64
import hashlib
import json
import os
import time

import db
from db import lit
from registry import ToolError, tool

COLS = ("contact_id", "first_name", "last_name", "is_user", "gender", "age", "nationality", "city_living", "country",
        "status", "job", "description", "phone", "email", "address")
ORDER = "order by lower(last_name), lower(first_name), contact_id"
DEFAULT_LIMIT = 100


def _out(r):
    return {k: r.get(k) for k in COLS}


def _cursor_out(off):
    return base64.b64encode(str(off).encode()).decode().rstrip("=")


def _cursor_in(tok):
    if not tok:
        return 0
    tok = str(tok)
    try:
        return int(base64.b64decode(tok + "=" * (-len(tok) % 4)).decode())
    except Exception:
        return int(tok)


def _page(where, args):
    try:
        limit = int(args.get("limit") or DEFAULT_LIMIT)
    except Exception:
        limit = DEFAULT_LIMIT
    limit = max(1, limit)
    try:
        off = int(args["offset"]) if args.get("offset") is not None else _cursor_in(args.get("cursor"))
    except Exception:
        off = 0
    off = max(0, off)
    rows = db.rows(f"select {', '.join(COLS)} from contacts.contacts {where} {ORDER}")
    page = rows[off:off + limit]
    nxt = _cursor_out(off + limit) if off + limit < len(rows) else None
    return {"contacts": [_out(r) for r in page], "next_cursor": nxt}


@tool("contacts_search_contacts")
def contacts_search_contacts(args):
    q = str(args.get("query") or "").strip()
    if not q:
        return _page("", args)
    pat = lit("%" + q.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%")
    return _page(f"where first_name ilike {pat} or last_name ilike {pat} or coalesce(email, '') ilike {pat}", args)


@tool("contacts_get_contacts")
def contacts_get_contacts(args):
    return _page("", args)


@tool("contacts_show_data")
def contacts_show_data(args):
    return _page("", args)


def _get(cid):
    r = db.rows(f"select {', '.join(COLS)} from contacts.contacts where contact_id = {lit(cid)}")
    return r[0] if r else None


@tool("contacts_get_contact")
def contacts_get_contact(args):
    cid = str(args.get("contact_id") or "").strip()
    r = _get(cid)
    if not r:
        raise ToolError({"error": f"Contact with ID '{cid}' not found"})
    return _out(r)


EDITABLE = ("first_name", "last_name", "gender", "age", "nationality", "city_living", "country", "status", "job",
            "description", "phone", "email", "address")


@tool("contacts_add_new_contact")
def contacts_add_new_contact(args):
    fn, ln = str(args.get("first_name") or "").strip(), str(args.get("last_name") or "").strip()
    if not fn or not ln:
        raise ToolError({"error": "first_name and last_name are required"})
    cid = hashlib.md5(f"{fn}{ln}{time.time_ns()}{os.getpid()}".encode()).hexdigest()
    vals = {"contact_id": cid, "first_name": fn, "last_name": ln, "is_user": False}
    for k in EDITABLE[2:]:
        if args.get(k) is not None:
            vals[k] = args[k]
    vals.setdefault("gender", "Unknown")
    vals.setdefault("status", "Unknown")
    cols = list(vals)
    db.execute(f"insert into contacts.contacts ({', '.join(cols)}) values ({', '.join(lit(vals[c]) for c in cols)})")
    return _out(_get(cid))


@tool("contacts_edit_contact")
def contacts_edit_contact(args):
    cid = str(args.get("contact_id") or "").strip()
    if not _get(cid):
        raise ToolError({"error": f"Contact with ID '{cid}' not found"})
    upd = args.get("updates") or {}
    if isinstance(upd, str):
        try:
            upd = json.loads(upd)
        except Exception:
            upd = {}
    sets = [f"{k} = {lit(v)}" for k, v in upd.items() if k in EDITABLE]
    if sets:
        db.execute(f"update contacts.contacts set {', '.join(sets)} where contact_id = {lit(cid)}")
    return _out(_get(cid))


@tool("contacts_delete_contact")
def contacts_delete_contact(args):
    cid = str(args.get("contact_id") or "").strip()
    r = _get(cid)
    if not r:
        raise ToolError({"error": f"Contact with ID '{cid}' not found"})
    db.execute(f"delete from contacts.contacts where contact_id = {lit(cid)}")
    return {"success": True, "message": f"Contact '{cid}' deleted", "contact_id": cid}


@tool("contacts_health")
def contacts_health(args):
    return "contacts is running and healthy.\nDatabase: postgresql - Connected: True"
