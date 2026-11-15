"""Gmail tools (StarPM, Scale agent-env mock) over the gmail schema, shaped like the recorded platform outputs.

As measured on the golden corpora (golden_*.json, Opus and Gemini):
- One shared mailbox: every gmail_messages row is visible whatever the persona (the thread count with no query is the
  table's thread count in every seeded db).
- search_threads: the query is split into whitespace terms ("quoted phrases" stay whole); every term must match one
  message (AND, case-insensitive substring) in its subject or decoded body; "OR" is not an operator, it is a term like
  any other; from:x / to:x are substrings of the sender / the To list. A thread is returned when one of its messages
  matches; its messages are the matching ones. Threads newest first (last_internal_date); page 50 by default;
  resultSizeEstimate is the full count; nextPageToken is base64(str(next offset)) without padding.
- Thread summary: id, historyId, snippet, subject, from, to of the thread's newest message (to joined by ", ").
- get_thread: id, historyId, snippet (gmail_threads), messages with the stored payload.
- create_draft (body or htmlBody required, else an error): inserts a DRAFT message (and a gmail_drafts row, and a thread unless replyToMessageId names a message)
  and returns {"id": "r<15 hex>", "message": {id, threadId, labelIds ["DRAFT"], snippet = body[:200]}}.
"""
import base64
import hashlib
import json
import os
import re
import time

import db
from db import lit
from registry import ToolError, ctx, tool

DEFAULT_PAGE = 50


def _err(code, message, reason="notFound"):
    return ToolError({"error": {"code": code, "message": message,
                                "errors": [{"reason": reason, "domain": "global", "message": message}]}})


# The universe clock (project.json universe.clock). Row stamps (created_at/updated_at) stay at it, as the platform's
# do; message dates (internalDate, history ids) follow the run clock (HG_NOW, advanced by registry when HG_T0 is set).
CLOCK = "2026-07-01T14:00:00Z"


def _now_iso():
    if "HG_NOW" not in os.environ:
        return CLOCK
    try:
        return ctx()["now"]
    except KeyError:
        return os.environ.get("HG_NOW", CLOCK)


def _now_ms():
    import calendar
    n = _now_iso()
    return calendar.timegm(time.strptime(n[:19], "%Y-%m-%dT%H:%M:%S")) * 1000


def _created_stamp():
    return os.environ.get("HG_NOW", CLOCK)[:19] + ".000000Z"


def _pystr(v):
    """str() as the platform's Python renders it (None -> "None")."""
    return "None" if v is None else str(v)


def _hex(n, seed=""):
    return hashlib.sha1(f"{seed}{time.time_ns()}{os.getpid()}".encode()).hexdigest()[:n]


def _decode(data):
    if not data:
        return ""
    s = data + "=" * (-len(data) % 4)
    try:
        return base64.urlsafe_b64decode(s.replace("+", "-").replace("/", "_")).decode("utf-8", "replace")
    except Exception:
        return ""


def _body_text(payload):
    if not isinstance(payload, dict):
        return ""
    out = [_decode((payload.get("body") or {}).get("data") or "")]
    for p in payload.get("parts") or []:
        out.append(_body_text(p))
    return "\n".join(x for x in out if x)


def _jl(v):
    if v is None:
        return []
    if isinstance(v, str):
        try:
            return json.loads(v)
        except Exception:
            return []
    return v


def _all_messages():
    return db.rows("select id, thread_id, history_id, label_ids, snippet, internal_date, size_estimate, payload, "
                   "from_address, to_addresses, cc_addresses, subject, has_attachments, ctid::text as ctid "
                   "from gmail.gmail_messages")


def _threads():
    return {t["id"]: t for t in db.rows("select * from gmail.gmail_threads")}


# ------------------------------------------------------------------------------------------------ query language

_TERM = re.compile(r'(-?)(?:(\w+):)?(?:"([^"]*)"|(\S+))')


def _parse(q):
    terms = []
    for neg, op, quoted, bare in _TERM.findall(q or ""):
        val = quoted if quoted else bare
        terms.append((neg == "-", (op or "").lower(), (val or "").lower()))
    return [t for t in terms if t[2] != "" or t[1]]


def _msg_text(m):
    if "_text" not in m:
        m["_text"] = ((m.get("subject") or "") + "\n" + _body_text(m.get("payload"))).lower()
    return m["_text"]


def _match_term(m, op, val):
    if op == "from":
        return val in (m.get("from_address") or "").lower()
    if op == "to":
        return any(val in str(a).lower() for a in _jl(m.get("to_addresses")))
    if op == "cc":
        return any(val in str(a).lower() for a in _jl(m.get("cc_addresses")))
    if op == "subject":
        return val in (m.get("subject") or "").lower()
    if op == "in" or op == "label":
        return val.upper() in [str(x).upper() for x in _jl(m.get("label_ids"))]
    if op == "is":
        return val.upper() in [str(x).upper() for x in _jl(m.get("label_ids"))]
    if op == "has":
        return bool(m.get("has_attachments")) if val.startswith("attach") else False
    if op:
        # an unknown operator: the platform reads "x:y" as one term
        return f"{op}:{val}" in _msg_text(m)
    return val in _msg_text(m)


def _match(m, terms):
    for neg, op, val in terms:
        ok = _match_term(m, op, val)
        if ok == neg:
            return False
    return True


def _token(offset):
    return base64.b64encode(str(offset).encode()).decode().rstrip("=")


def _offset(tok):
    if not tok:
        return 0
    try:
        s = tok + "=" * (-len(tok) % 4)
        return int(base64.b64decode(s).decode())
    except Exception:
        return 0


_EXPORT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "universe", "data", "StarPM_Base_Universe",
                       "Data", "gmail", "gmail_messages.json")
_RANK = None


def _rank():
    """The platform's natural row order: base rows in the export's order, seeded or written rows after them."""
    global _RANK
    if _RANK is None:
        _RANK = {}
        try:
            for i, x in enumerate(json.load(open(_EXPORT))):
                r = json.loads(x["row_data"]) if isinstance(x.get("row_data"), str) else x
                _RANK.setdefault(r["id"], i)
        except Exception:
            pass
    return _RANK


def _ctid_key(m):
    try:
        a, b = str(m.get("ctid") or "(0,0)").strip("()").split(",")
        return (int(a), int(b))
    except Exception:
        return (0, 0)


def _natural_key(m):
    r = _rank().get(m["id"])
    return (0, r, (0, 0)) if r is not None else (1, int(m.get("internal_date") or 0), _ctid_key(m))


def _sort_key_msg(m):
    return (int(m.get("internal_date") or 0), _natural_key(m))


def _summary_msg(m):
    return {"id": m["id"], "threadId": m["thread_id"], "labelIds": _jl(m.get("label_ids")), "snippet": m.get("snippet") or "",
            "subject": m.get("subject") or "", "from": m.get("from_address") or "", "to": _jl(m.get("to_addresses")),
            "internalDate": str(m.get("internal_date") or "")}


def _visible(m, include_trash):
    labels = [str(x).upper() for x in _jl(m.get("label_ids"))]
    if "DRAFT" in labels:
        return False
    if not include_trash and ("TRASH" in labels or "SPAM" in labels):
        return False
    return True


@tool("search_threads")
def search_threads(args):
    terms = _parse(args.get("query") or "")
    size = args.get("pageSize") or DEFAULT_PAGE
    try:
        size = int(size)
    except Exception:
        size = DEFAULT_PAGE
    size = max(1, size)
    off = _offset(args.get("pageToken"))
    msgs = [m for m in _all_messages() if _visible(m, bool(args.get("includeTrash")))]
    threads = _threads()
    by_thread = {}
    for m in msgs:
        by_thread.setdefault(m["thread_id"], []).append(m)
    hits = []
    for tid, ms in by_thread.items():
        matching = [m for m in ms if _match(m, terms)] if terms else ms
        if not matching:
            continue
        newest = max(ms, key=lambda m: (int(m.get("internal_date") or 0), m["id"]))
        t = threads.get(tid) or {}
        last = int(t.get("last_internal_date") or newest.get("internal_date") or 0)
        hits.append((last, tid, newest, matching, t))
    hits.sort(key=lambda h: (-h[0], h[1]))
    page = hits[off:off + size]
    out = []
    for last, tid, newest, matching, t in page:
        matching = sorted(matching, key=_natural_key)
        head = max(matching, key=lambda m: (int(m.get("internal_date") or 0), _natural_key(m)))
        out.append({"id": tid, "historyId": _pystr(t.get("history_id")) if t else _pystr(newest.get("history_id")),
                    "snippet": t.get("snippet") if t.get("snippet") is not None else (newest.get("snippet") or ""),
                    "subject": head.get("subject") or "", "from": head.get("from_address") or "",
                    "to": ", ".join(str(a) for a in _jl(head.get("to_addresses"))),
                    "messages": [_summary_msg(m) for m in matching]})
    res = {"threads": out, "resultSizeEstimate": len(hits)}
    if off + size < len(hits):
        res["nextPageToken"] = _token(off + size)
    return res


# ---------------------------------------------------------------------------------------------------- get_thread

def _full_msg(m):
    return {"id": m["id"], "threadId": m["thread_id"], "labelIds": _jl(m.get("label_ids")), "snippet": m.get("snippet") or "",
            "historyId": _pystr(m.get("history_id")), "internalDate": _pystr(m.get("internal_date")),
            "sizeEstimate": m.get("size_estimate") or 0, "payload": m.get("payload") or {}}


@tool("get_thread")
def get_thread(args):
    tid = str(args.get("threadId") or "").strip()
    t = db.rows(f"select * from gmail.gmail_threads where id = {lit(tid)}")
    ms = db.rows("select id, thread_id, history_id, label_ids, snippet, internal_date, size_estimate, payload, "
                 f"from_address, to_addresses, subject from gmail.gmail_messages where thread_id = {lit(tid)}")
    if not t and not ms:
        raise _err(404, f"Thread '{tid}' not found")
    t = t[0] if t else {}
    ms.sort(key=_sort_key_msg)
    newest = max(ms, key=lambda m: int(m.get("internal_date") or 0)) if ms else {}
    return {"id": tid, "historyId": _pystr(t.get("history_id")) if t else _pystr(newest.get("history_id")),
            "snippet": t.get("snippet") if t.get("snippet") is not None else newest.get("snippet", ""),
            "messages": [_full_msg(m) for m in ms]}


# ------------------------------------------------------------------------------------------------------- drafts

def _persona():
    try:
        return ctx()["persona"]
    except KeyError:
        return os.environ.get("HG_PERSONA", "")


def _b64(text):
    return base64.urlsafe_b64encode(text.encode("utf-8")).decode("ascii")


def _addr_list(v):
    if v is None:
        return []
    if isinstance(v, str):
        return [a.strip() for a in v.split(",") if a.strip()]
    return [str(a).strip() for a in v if str(a).strip()]


def _iso_header(ms):
    import datetime as dt
    return dt.datetime.fromtimestamp(ms / 1000, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S+00:00")


def _new_id(table, col="id", n=16, prefix=""):
    for _ in range(20):
        i = prefix + _hex(n - len(prefix))
        if not db.rows(f"select 1 from {table} where {col} = {lit(i)}"):
            return i
    return prefix + _hex(n - len(prefix))


@tool("create_draft")
def create_draft(args):
    to, cc, bcc = _addr_list(args.get("to")), _addr_list(args.get("cc")), _addr_list(args.get("bcc"))
    subject = args.get("subject") or ""
    body = args.get("body")
    if body is None and args.get("htmlBody") is None:
        # the platform errors on a draft without a body (fd7b Gemini: subject, to and cc only)
        raise _err(400, "Either body or htmlBody is required", "invalidArgument")
    if body is None:
        body = re.sub(r"<[^>]+>", "", args.get("htmlBody") or "")
    reply_to = args.get("replyToMessageId")
    me = _persona()
    now = _now_ms()
    stamp = _created_stamp()
    thread_id = None
    parent = None
    if reply_to:
        r = db.rows(f"select id, thread_id, payload from gmail.gmail_messages where id = {lit(str(reply_to))}")
        if not r:
            raise _err(404, f"Message '{reply_to}' not found")
        parent = r[0]
        thread_id = parent["thread_id"]
    mid = _new_id("gmail.gmail_messages")
    did = _new_id("gmail.gmail_drafts", n=16, prefix="r")
    headers = [{"name": "From", "value": me}]
    if to:
        headers.append({"name": "To", "value": ", ".join(to)})
    if cc:
        headers.append({"name": "Cc", "value": ", ".join(cc)})
    if bcc:
        headers.append({"name": "Bcc", "value": ", ".join(bcc)})
    headers += [{"name": "Subject", "value": subject}, {"name": "Date", "value": _iso_header(now)},
                {"name": "Message-ID", "value": f"<{mid}@gmail-mock>"}]
    if parent:
        headers += [{"name": "In-Reply-To", "value": f"<{parent['id']}@gmail-mock>"},
                    {"name": "References", "value": f"<{parent['id']}@gmail-mock>"}]
    raw = body.encode("utf-8")
    payload = {"body": {"data": _b64(body), "size": len(raw)}, "parts": [], "partId": "", "headers": headers,
               "filename": "", "mimeType": "text/plain"}
    size = len(raw) + sum(len(h["value"].encode("utf-8")) for h in headers)
    snippet = body[:200]
    sql = []
    if not thread_id:
        thread_id = _new_id("gmail.gmail_threads")
        norm = re.sub(r"^(re|fwd?):\s*", "", subject, flags=re.I).lower()
        sql.append("insert into gmail.gmail_threads (id, history_id, snippet, subject_normalized, last_internal_date, "
                   f"created_at) values ({lit(thread_id)}, {lit(str(now))}, {lit(snippet)}, {lit(norm)}, "
                   f"{lit(str(now))}, {lit(stamp)})")
    sql.append("insert into gmail.gmail_messages (id, thread_id, history_id, label_ids, snippet, internal_date, "
               "size_estimate, payload, from_address, to_addresses, cc_addresses, subject, has_attachments, created_at, "
               f"updated_at) values ({lit(mid)}, {lit(thread_id)}, {lit(str(now))}, '[\"DRAFT\"]'::jsonb, {lit(snippet)}, "
               f"{lit(str(now))}, {size}, {lit(json.dumps(payload))}::jsonb, {lit(me)}, {lit(json.dumps(to))}::jsonb, "
               f"{lit(json.dumps(cc))}::jsonb, {lit(subject)}, false, {lit(stamp)}, {lit(stamp)})")
    sql.append(f"insert into gmail.gmail_drafts (id, message_id, created_at, updated_at) values ({lit(did)}, {lit(mid)}, "
               f"{lit(stamp)}, {lit(stamp)})")
    db.execute("begin; " + "; ".join(sql) + "; commit;")
    return {"id": did, "message": {"id": mid, "threadId": thread_id, "labelIds": ["DRAFT"], "snippet": snippet}}


@tool("list_drafts")
def list_drafts(args):
    terms = _parse(args.get("query") or "")
    size = int(args.get("pageSize") or DEFAULT_PAGE)
    off = _offset(args.get("pageToken"))
    rows = db.rows("select d.id as draft_id, d.created_at as d_created, m.id, m.thread_id, m.label_ids, m.snippet, "
                   "m.subject, m.payload, m.from_address, m.to_addresses, m.cc_addresses, m.internal_date "
                   "from gmail.gmail_drafts d join gmail.gmail_messages m on m.id = d.message_id")
    rows = [r for r in rows if _match(r, terms)]
    rows.sort(key=lambda r: (-int(r.get("internal_date") or 0), r["draft_id"]))
    page = rows[off:off + size]
    res = {"drafts": [{"id": r["draft_id"], "message": {"id": r["id"], "threadId": r["thread_id"],
                                                         "labelIds": _jl(r.get("label_ids")),
                                                         "snippet": r.get("snippet") or ""}} for r in page],
           "resultSizeEstimate": len(rows)}
    if off + size < len(rows):
        res["nextPageToken"] = _token(off + size)
    return res


# ------------------------------------------------------------------------------------------------------- labels

SYSTEM_LABELS = ["INBOX", "SENT", "DRAFT", "SPAM", "TRASH", "UNREAD", "STARRED", "IMPORTANT", "CATEGORY_PERSONAL",
                 "CATEGORY_SOCIAL", "CATEGORY_PROMOTIONS", "CATEGORY_UPDATES", "CATEGORY_FORUMS"]


def _label_out(r):
    o = {"id": r["id"], "name": r.get("name") or r["id"], "type": r.get("type") or "user"}
    if r.get("message_list_visibility"):
        o["messageListVisibility"] = r["message_list_visibility"]
    if r.get("label_list_visibility"):
        o["labelListVisibility"] = r["label_list_visibility"]
    if r.get("text_color") or r.get("background_color"):
        o["color"] = {"textColor": r.get("text_color"), "backgroundColor": r.get("background_color")}
    return o


@tool("list_labels")
def list_labels(args):
    user = db.rows("select * from gmail.gmail_labels order by id")
    have = {r["id"] for r in user}
    labels = [{"id": s, "name": s, "type": "system"} for s in SYSTEM_LABELS if s not in have] + [_label_out(r) for r in user]
    return {"labels": labels}


@tool("create_label")
def create_label(args):
    name = str(args.get("displayName") or "").strip()
    if not name:
        raise _err(400, "displayName is required", "invalidArgument")
    if db.rows(f"select 1 from gmail.gmail_labels where lower(name) = lower({lit(name)})") or name.upper() in SYSTEM_LABELS:
        raise _err(409, f"Label '{name}' already exists", "duplicate")
    lid = "Label_" + _hex(12)
    color = args.get("color") or {}
    db.execute("insert into gmail.gmail_labels (id, name, type, message_list_visibility, label_list_visibility, "
               f"text_color, background_color) values ({lit(lid)}, {lit(name)}, 'user', "
               f"{lit(args.get('messageListVisibility'))}, {lit(args.get('labelListVisibility'))}, "
               f"{lit(color.get('textColor'))}, {lit(color.get('backgroundColor'))})")
    return _label_out(db.rows(f"select * from gmail.gmail_labels where id = {lit(lid)}")[0])


@tool("update_label")
def update_label(args):
    lid = str(args.get("labelId") or "")
    r = db.rows(f"select * from gmail.gmail_labels where id = {lit(lid)}")
    if not r:
        raise _err(404, f"Label '{lid}' not found")
    sets = []
    if args.get("displayName"):
        sets.append(f"name = {lit(args['displayName'])}")
    if args.get("messageListVisibility"):
        sets.append(f"message_list_visibility = {lit(args['messageListVisibility'])}")
    if args.get("labelListVisibility"):
        sets.append(f"label_list_visibility = {lit(args['labelListVisibility'])}")
    color = args.get("color") or {}
    if color:
        sets.append(f"text_color = {lit(color.get('textColor'))}, background_color = {lit(color.get('backgroundColor'))}")
    if sets:
        db.execute(f"update gmail.gmail_labels set {', '.join(sets)} where id = {lit(lid)}")
    return _label_out(db.rows(f"select * from gmail.gmail_labels where id = {lit(lid)}")[0])


@tool("delete_label")
def delete_label(args):
    lid = str(args.get("labelId") or "")
    if lid.upper() in SYSTEM_LABELS:
        raise _err(400, f"System label '{lid}' cannot be deleted", "invalidArgument")
    if not db.rows(f"select 1 from gmail.gmail_labels where id = {lit(lid)}"):
        raise _err(404, f"Label '{lid}' not found")
    db.execute(f"update gmail.gmail_messages set label_ids = label_ids - {lit(lid)} where label_ids ? {lit(lid)}; "
               f"delete from gmail.gmail_labels where id = {lit(lid)}")
    return {"success": True, "labelId": lid}


def _relabel(where, add, remove):
    rows = db.rows(f"select id, thread_id, label_ids from gmail.gmail_messages where {where}")
    if not rows:
        return []
    sql = []
    for r in rows:
        labels = [x for x in _jl(r.get("label_ids")) if x not in remove]
        labels += [x for x in add if x not in labels]
        sql.append(f"update gmail.gmail_messages set label_ids = {lit(json.dumps(labels))}::jsonb, updated_at = "
                   f"{lit(_created_stamp())} where id = {lit(r['id'])}")
        r["label_ids"] = labels
    db.execute("begin; " + "; ".join(sql) + "; commit;")
    return rows


def _check_labels(ids):
    ids = [str(i) for i in (ids or [])]
    user = {r["id"] for r in db.rows("select id from gmail.gmail_labels")}
    for i in ids:
        if i not in user and i.upper() not in SYSTEM_LABELS:
            raise _err(404, f"Label '{i}' not found")
    return [i.upper() if i.upper() in SYSTEM_LABELS else i for i in ids]


def _thread_out(tid, rows):
    return {"id": tid, "messages": [{"id": r["id"], "threadId": r["thread_id"], "labelIds": r["label_ids"]} for r in rows]}


@tool("label_thread")
def label_thread(args):
    tid = str(args.get("threadId") or "")
    rows = _relabel(f"thread_id = {lit(tid)}", _check_labels(args.get("labelIds")), [])
    if not rows:
        raise _err(404, f"Thread '{tid}' not found")
    return _thread_out(tid, rows)


@tool("unlabel_thread")
def unlabel_thread(args):
    tid = str(args.get("threadId") or "")
    rows = _relabel(f"thread_id = {lit(tid)}", [], _check_labels(args.get("labelIds")))
    if not rows:
        raise _err(404, f"Thread '{tid}' not found")
    return _thread_out(tid, rows)


@tool("label_message")
def label_message(args):
    mid = str(args.get("messageId") or "")
    rows = _relabel(f"id = {lit(mid)}", _check_labels(args.get("labelIds")), [])
    if not rows:
        raise _err(404, f"Message '{mid}' not found")
    r = rows[0]
    return {"id": r["id"], "threadId": r["thread_id"], "labelIds": r["label_ids"]}


@tool("unlabel_message")
def unlabel_message(args):
    mid = str(args.get("messageId") or "")
    rows = _relabel(f"id = {lit(mid)}", [], _check_labels(args.get("labelIds")))
    if not rows:
        raise _err(404, f"Message '{mid}' not found")
    r = rows[0]
    return {"id": r["id"], "threadId": r["thread_id"], "labelIds": r["label_ids"]}


@tool("gmail_health")
def gmail_health(args):
    return "gmail is running and healthy.\nDatabase: postgresql - Connected: True"
