"""Email tools (MoveOps, Scale agent-env mock) over email.emails, shaped like the recorded platform outputs.

As measured on the golden corpora (golden_f0d8/f0da/f708.json) and the other saved MoveOps trajectories:
- One shared mailbox: every email.emails row is visible whatever the persona (Zara's searches return mail to Mina).
- Folders: folder_name defaults to INBOX and is matched case-insensitively (the seeds wrote some rows as 'inbox');
  the output folder is upper-cased.
- search_emails: the query is ONE case-insensitive substring (no tokenising: "Tessa Moreno BrightLoop" finds nothing
  while "Tessa Moreno" and "BrightLoop" do), matched in subject, content, sender or a recipient address (not cc).
  Newest first; ties by email_id ascending. Output {"emails": [...], "next_cursor": ...}: no limit returns every
  match with next_cursor null; with `limit` a page and next_cursor as in list_emails ("MjA" after 20).
- list_emails: same order, offset/limit; next_cursor is base64(str(next offset)) without padding ("MTU" after 15), or
  null on the last page.
- get_email_by_id: the email dict; a miss in the folder is a normal result
  {"error": "email_not_found", "message": "Email <id> not found in <FOLDER>"}.
- Record keys in order: email_id, folder, sender, recipients, subject, content, cc, parent_id, attachments, timestamp,
  is_read. timestamp is UTC "YYYY-MM-DDTHH:MM:SSZ" (the db keeps offsets such as -07:00).
- send_email / reply_to_email write a SENT row and return {"email_id": "<32 hex>"}.
"""
import base64
import datetime as dt
import json
import os
import uuid

import db
from db import lit
from registry import ToolError, ctx, tool

DEFAULT_LIST_LIMIT = 10  # 6_Server_Tools_Details.json list_emails default (every recorded call passed a limit)

COLS = "email_id, folder, sender, recipients_json, cc_json, subject, content, timestamp, parent_id, is_read, attachments_json"


def _jl(v, empty):
    if v is None:
        return empty
    if isinstance(v, str):
        try:
            return json.loads(v)
        except Exception:
            return empty
    return v


def _utc(ts):
    """'2026-04-24T16:20:00-07:00' -> datetime in UTC (None when unparseable)."""
    if not ts:
        return None
    s = str(ts).strip().replace("Z", "+00:00")
    try:
        d = dt.datetime.fromisoformat(s)
    except ValueError:
        return None
    if d.tzinfo is None:
        d = d.replace(tzinfo=dt.timezone.utc)
    return d.astimezone(dt.timezone.utc)


def _ts_out(ts):
    d = _utc(ts)
    return d.strftime("%Y-%m-%dT%H:%M:%SZ") if d else ts


def _out(r):
    return {"email_id": r["email_id"], "folder": (r.get("folder") or "").upper(), "sender": r.get("sender"),
            "recipients": _jl(r.get("recipients_json"), []), "subject": r.get("subject"), "content": r.get("content"),
            "cc": _jl(r.get("cc_json"), []), "parent_id": r.get("parent_id"),
            "attachments": _jl(r.get("attachments_json"), {}), "timestamp": _ts_out(r.get("timestamp")),
            "is_read": r.get("is_read")}


def _folder(args, key="folder_name"):
    return str(args.get(key) or "INBOX").strip()


def _in_folder(folder):
    return db.rows(f"select {COLS} from email.emails where upper(folder) = upper({lit(folder)})")


_MIN = dt.datetime.min.replace(tzinfo=dt.timezone.utc)


def _sorted(rs):
    rs = sorted(rs, key=lambda r: r["email_id"])
    return sorted(rs, key=lambda r: _utc(r.get("timestamp")) or _MIN, reverse=True)


def _cursor(off):
    return base64.b64encode(str(off).encode()).decode().rstrip("=")


def _int(v, default):
    try:
        return int(v)
    except (TypeError, ValueError):
        return default


def _offset(args):
    """offset as given, else a next_cursor (base64 of the offset) passed back as cursor."""
    if args.get("offset") is not None:
        return _int(args.get("offset"), 0)
    tok = args.get("cursor")
    if not tok:
        return 0
    tok = str(tok)
    try:
        return int(base64.b64decode(tok + "=" * (-len(tok) % 4)).decode())
    except Exception:
        return _int(tok, 0)


@tool("email_search_emails")
def email_search_emails(args):
    q = str(args.get("query") or "").lower()
    hits = []
    for r in _in_folder(_folder(args)):
        text = "\n".join([r.get("subject") or "", r.get("content") or "", r.get("sender") or ""]
                         + [str(a) for a in _jl(r.get("recipients_json"), [])]).lower()
        if q in text:
            hits.append(r)
    hits = _sorted(hits)
    off = max(0, _offset(args))
    lim = _int(args.get("limit"), 0)
    if lim <= 0:
        # no limit: every match (the cut recordings' sizes equal the full result's to one character)
        return {"emails": [_out(r) for r in hits[off:]], "next_cursor": None}
    page = hits[off:off + lim]
    return {"emails": [_out(r) for r in page], "next_cursor": _cursor(off + lim) if off + lim < len(hits) else None}


@tool("email_list_emails")
def email_list_emails(args):
    rs = _sorted(_in_folder(_folder(args)))
    off = max(0, _offset(args))
    lim = max(1, _int(args.get("limit"), DEFAULT_LIST_LIMIT))
    page = rs[off:off + lim]
    return {"emails": [_out(r) for r in page], "next_cursor": _cursor(off + lim) if off + lim < len(rs) else None}


def _get(eid, folder):
    r = db.rows(f"select {COLS} from email.emails where email_id = {lit(eid)} and upper(folder) = upper({lit(folder)})")
    return r[0] if r else None


def _not_found(eid, folder):
    return {"error": "email_not_found", "message": f"Email {eid} not found in {folder}"}


@tool("email_get_email_by_id")
def email_get_email_by_id(args):
    eid = str(args.get("email_id") or "")
    folder = _folder(args)
    r = _get(eid, folder)
    return _out(r) if r else _not_found(eid, folder)


@tool("email_get_email_by_index")
def email_get_email_by_index(args):
    folder = _folder(args)
    rs = _sorted(_in_folder(folder))
    i = _int(args.get("idx"), -1)
    if 0 <= i < len(rs):
        return _out(rs[i])
    return {"error": "index_out_of_range", "message": f"Index {args.get('idx')} out of range for {folder}"}


# -------------------------------------------------------------------------------------------------------- writes

def _now_db():
    """The run clock as the db stores timestamps ('+00:00')."""
    try:
        n = ctx()["now"]
    except KeyError:
        n = os.environ.get("HG_NOW", "2026-04-26T16:00:00Z")
    d = _utc(n) or dt.datetime.now(dt.timezone.utc)
    return d.strftime("%Y-%m-%dT%H:%M:%S+00:00")


def _addrs(v):
    if v is None:
        return []
    if isinstance(v, str):
        return [a.strip() for a in v.split(",") if a.strip()]
    return [str(a).strip() for a in v if str(a).strip()]


def _attachments(paths):
    out = {}
    for p in _addrs(paths):
        out[os.path.basename(p) or p] = {"path": p}
    return out


def _insert(sender, recipients, cc, subject, content, parent_id, attachments):
    eid = uuid.uuid4().hex
    db.execute("insert into email.emails (email_id, folder, sender, recipients_json, cc_json, subject, content, "
               "timestamp, parent_id, is_read, attachments_json) values ("
               f"{lit(eid)}, 'SENT', {lit(sender)}, {lit(json.dumps(recipients))}, {lit(json.dumps(cc))}, "
               f"{lit(subject)}, {lit(content)}, {lit(_now_db())}, {lit(parent_id)}, true, "
               f"{lit(json.dumps(attachments))})")
    return {"email_id": eid}


@tool("email_send_email")
def email_send_email(args):
    sender = str(args.get("sender") or "").strip()
    if not sender:
        raise ToolError({"error": "invalid_request", "message": "sender is required"})
    return _insert(sender, _addrs(args.get("recipients")), _addrs(args.get("cc")), args.get("subject") or "",
                   args.get("content") or "", None, _attachments(args.get("attachment_paths")))


@tool("email_reply_to_email")
def email_reply_to_email(args):
    eid = str(args.get("email_id") or "")
    folder = _folder(args)
    orig = _get(eid, folder)
    if not orig:
        return _not_found(eid, folder)
    subj = orig.get("subject") or ""
    if not subj.lower().startswith("re:"):
        subj = "Re: " + subj
    sender = str(args.get("sender") or "").strip()
    to = [orig["sender"]] if orig.get("sender") else []
    return _insert(sender, to, _addrs(args.get("cc")), subj, args.get("content") or "", eid, {})


@tool("email_health")
def email_health(args):
    return "email is running and healthy."
