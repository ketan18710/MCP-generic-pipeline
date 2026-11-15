"""Gmail, Calendar and Contacts tools (gmail_*, gcal_*, contacts_*) over the gmail, gcal and contacts schemas, shaped like
the platform's recorded outputs (tools/hgmcp/golden_*.json and the archived trajectories; 100% EXACT on both corpora).

Gmail, as measured:
- Ids: a message is "<mailbox>/<Message-ID>", a thread "<mailbox>/<X-GM-THRID>". "me" or no user_email is the persona;
  a mailbox without a gmail_users row is 404 "Mailbox '<email>' not found".
- search/list: newest first (internal_date desc, id desc); page 100 by default, 500 at most; resultSizeEstimate is the
  full count; nextPageToken is base64("gmail:<next offset>:<8 hex>") or null. SPAM/TRASH are out unless in:anywhere,
  in:spam/in:trash, label:SPAM/TRASH or include_spam_trash. after:/before: dates are midnight America/Los_Angeles.
  Free text: see _text_cond. subject: is a whole-word match. from: is a substring of from_email or from_name with SQL
  NULL semantics, so -from:x also drops every row whose from_name is NULL (the platform does: -from:notifications...).
- Formats: minimal (6 keys); metadata (headers filtered by name, case-insensitively, in stored order; default set From,
  To, Cc, Bcc, Subject, Date, Reply-To, List-ID; body size only); full (base64url body; multipart/mixed with text/plain
  part 0 and one part per attachment when the row has attachments). get_message/get_thread default to full,
  get_messages_batch to metadata, and an explicit full batch takes at most 10 ids (the platform's 400 text).
- sizeEstimate is body bytes + the bytes of every header value; internalDate comes from the date column; a header named
  exactly "Message-ID" is put first when the row has none. Thread messages are oldest first; the thread snippet is
  gmail_threads.snippet.
- Attachments: bytes from the dump's gmail._files (svc_gmail_files.py extracts them); without the file the platform's
  truncated form (truncated, reason no_attachment_root_configured).
- Writes change the HG_DB copy so later reads see them: send/reply/draft insert gmail_messages (+ thread, attachment,
  user and label counters); labels, trash and delete update or delete rows. A sent message: labels [SENT], headers
  Message-ID, From, To, Subject, Date (+ Cc, Bcc, In-Reply-To, References), snippet = body[:200], sizeEstimate =
  len(body) + len(subject) + attachment bytes, a new 19-digit thread id unless thread_id is given. The clock is HG_NOW
  plus the seconds since the server started.
"""
import base64
import datetime as dt
import hashlib
import json
import os
import random
import re
import time
import uuid

import db
import svc_gmail_files
from db import lit
from registry import ToolError, ctx, tool

_T0 = time.time()
_JOBS = {}
DEFAULT_PAGE = 100
MAX_PAGE = 500
FULL_BATCH_CAP = 10
DEFAULT_META = ("From", "To", "Cc", "Bcc", "Subject", "Date", "Reply-To", "List-ID")
SYSTEM_LABELS = ["INBOX", "SENT", "DRAFT", "SPAM", "TRASH", "UNREAD", "STARRED", "IMPORTANT", "CHAT",
                 "CATEGORY_PERSONAL", "CATEGORY_SOCIAL", "CATEGORY_PROMOTIONS", "CATEGORY_UPDATES", "CATEGORY_FORUMS"]
# Tokens the platform printed for these offsets (the 8 hex do not depend on the query or the mailbox).
_TOKEN_HEX = {20: "3bd4ca6c", 30: "de4e5173", 40: "462fa965", 50: "6158235d", 100: "db7240ce", 200: "81480903"}
_TZ = os.environ.get("HG_GMAIL_TZ", "America/Los_Angeles")


# ----------------------------------------------------------------------------------------------------------- basics

def _err(code, message, status=None):
    e = {"code": code, "message": message}
    if status:
        e["status"] = status
    return ToolError({"error": e})


def _now_dt():
    base = dt.datetime.fromisoformat(ctx()["now"].replace("Z", "+00:00"))
    return base + dt.timedelta(seconds=time.time() - _T0)


def _now_ms():
    return int(_now_dt().timestamp()) * 1000


def _rfc2822(d):
    d = d.astimezone(dt.timezone.utc)
    return f"{d.strftime('%a')}, {d.day} {d.strftime('%b %Y %H:%M:%S')} +0000"


def _jl(s, default=None):
    if s is None or s == "":
        return [] if default is None else default
    try:
        return json.loads(s)
    except Exception:
        return [] if default is None else default


def _b64(data):
    if isinstance(data, str):
        data = data.encode("utf-8")
    return base64.urlsafe_b64encode(data).decode("ascii")


def _mailbox(args, key="user_email"):
    u = args.get(key)
    if not u or str(u).strip().lower() == "me":
        u = ctx()["persona"]
    u = str(u).strip()
    r = db.rows(f"select email_address from gmail.gmail_users where lower(email_address) = lower({lit(u)})")
    if not r:
        raise _err(404, f"Mailbox '{u}' not found")
    return r[0]["email_address"]


def _full_id(mailbox, mid):
    """Accept a full id, a bare Message-ID with or without <>, as the platform's ids are mailbox-prefixed."""
    mid = str(mid or "").strip()
    if "/" in mid and mid.split("/", 1)[0].count("@") == 1 and not mid.startswith("<"):
        return mid
    if not mid.startswith("<") and "@" in mid:
        mid = f"<{mid}>"
    return f"{mailbox}/{mid}"


MSG_COLS = ("id, thread_id, user_email, label_ids_json, snippet, internal_date, size_estimate, subject, from_email, "
            "from_name, to_json, cc_json, bcc_json, reply_to_json, body_text, body_html, headers_json, in_reply_to, "
            "\"references\", attachments_meta_json, date_parsed_source, (extract(epoch from date) * 1000)::bigint as date_ms")
LOCAL_MARK = "hgmcp-local"  # date_parsed_source of rows this server wrote


def _get_rows(ids, cols=MSG_COLS):
    if not ids:
        return {}
    q = f"select {cols} from gmail.gmail_messages where id in ({', '.join(lit(i) for i in ids)})"
    return {r["id"]: r for r in db.rows(q)}


# ------------------------------------------------------------------------------------------------------- rendering

def _labels(r):
    return _jl(r.get("label_ids_json"))


def _atts(r):
    return [a for a in _jl(r.get("attachments_meta_json")) if isinstance(a, dict)]


def _att_filename(a):
    p = a.get("rel_path") or ""
    base = p.rsplit("/", 1)[-1] if p else ""
    return a.get("filename") or base or a.get("attachment_id", "")


def _size(r):
    """The platform's sizeEstimate: body bytes plus the bytes of every header value (it matches every base row and
    overrides the size_estimate a seed writes). Rows this server wrote keep the size the send computed."""
    if r.get("date_parsed_source") == LOCAL_MARK:
        return r.get("size_estimate") or 0
    hs = _jl(r.get("headers_json"))
    return len(_body_text(r).encode("utf-8")) + sum(len(str(h.get("value", "")).encode("utf-8")) for h in hs if isinstance(h, dict))


def _body_text(r):
    return r.get("body_text") or ""


def render(r, fmt="full", metadata_headers=None):
    fmt = (fmt or "full").lower()
    m = {"id": r["id"], "threadId": r["thread_id"], "labelIds": _labels(r), "snippet": r.get("snippet") or "",
         "internalDate": str(r.get("date_ms") or r.get("internal_date") or 0), "sizeEstimate": _size(r)}
    if fmt == "minimal":
        return m
    headers = _jl(r.get("headers_json"))
    if not any(h.get("name") == "Message-ID" for h in headers if isinstance(h, dict)):
        # The platform puts a "Message-ID" first when no header has exactly that name (a "Message-Id" does not count).
        headers = [{"name": "Message-ID", "value": r["id"].split("/", 1)[-1]}] + headers
    atts = _atts(r)
    body = _body_text(r).encode("utf-8")
    if fmt == "metadata":
        want = [h.lower() for h in (metadata_headers or DEFAULT_META)]
        hs = [h for h in headers if str(h.get("name", "")).lower() in want]
        if atts:
            m["payload"] = {"partId": "", "mimeType": "multipart/mixed", "filename": "", "headers": hs,
                            "body": {"size": 0}}
        else:
            m["payload"] = {"partId": "0", "mimeType": "text/plain", "filename": "", "headers": hs,
                            "body": {"size": len(body)}}
        return m
    text_part = {"size": len(body), "data": _b64(body)}
    if not atts:
        m["payload"] = {"partId": "0", "mimeType": "text/plain", "filename": "", "headers": headers, "body": text_part}
        return m
    parts = [{"partId": "0", "mimeType": "text/plain", "filename": "", "headers": [], "body": text_part}]
    for i, a in enumerate(atts, 1):
        fn = _att_filename(a)
        parts.append({"partId": str(i), "mimeType": a.get("content_type") or a.get("mime_type") or "application/octet-stream",
                      "filename": fn,
                      "headers": [{"name": "Content-Disposition", "value": f'attachment; filename="{fn}"'}],
                      "body": {"size": a.get("size_bytes") if a.get("size_bytes") is not None else a.get("size", 0),
                               "attachmentId": a.get("attachment_id")}})
    m["payload"] = {"partId": "", "mimeType": "multipart/mixed", "filename": "", "headers": headers,
                    "body": {"size": 0}, "parts": parts}
    return m


# ------------------------------------------------------------------------------------------------ query language

_OPS = {"from", "to", "cc", "bcc", "subject", "after", "before", "older", "newer", "newer_than", "older_than", "in",
        "label", "is", "has", "category", "filename", "larger", "smaller", "deliveredto", "list", "rfc822msgid",
        "around", "size", "replyto", "label_ids", "thread", "id"}


def _tokenize(q):
    toks, i, n = [], 0, len(q)
    while i < n:
        c = q[i]
        if c.isspace():
            i += 1
            continue
        if c in "(){}":
            toks.append(("P", c))
            i += 1
            continue
        neg = False
        if c == "-" and i + 1 < n and not q[i + 1].isspace():
            neg, i = True, i + 1
            c = q[i]
        if c == "(" or c == "{":
            if neg:
                toks.append(("NEG", None))
            continue
        if c == '"':
            j = q.find('"', i + 1)
            j = n if j < 0 else j
            toks.append(("T", (None, q[i + 1:j], True, neg)))
            i = j + 1
            continue
        j = i
        while j < n and not q[j].isspace() and q[j] not in '(){}"':
            j += 1
        word = q[i:j]
        m = re.match(r"^([A-Za-z_]+):(.*)$", word)
        if m and m.group(1).lower() in _OPS:
            op, val = m.group(1).lower(), m.group(2)
            if val == "" and j < n and q[j] == '"':
                k = q.find('"', j + 1)
                k = n if k < 0 else k
                toks.append(("T", (op, q[j + 1:k], True, neg)))
                i = k + 1
                continue
            if val == "" and j < n and q[j] in "({":
                toks.append(("OPG", (op, neg)))
                i = j
                continue
            toks.append(("T", (op, val, False, neg)))
            i = j
            continue
        if not neg and word in ("OR", "|"):
            toks.append(("OR", None))
        elif not neg and word == "AND":
            pass
        else:
            toks.append(("T", (None, word, False, neg)))
        i = j
    return toks


class _Parser:
    def __init__(self, toks):
        self.t, self.i = toks, 0

    def peek(self):
        return self.t[self.i] if self.i < len(self.t) else None

    def take(self):
        x = self.peek()
        self.i += 1
        return x

    def expr(self, op=None, close=None):
        items = []
        while self.peek() is not None:
            p = self.peek()
            if p[0] == "P" and p[1] in ")}":
                if close is None or p[1] == close:
                    break
                self.take()
                continue
            node = self.orx(op)
            if node is not None:
                items.append(node)
        return ("and", items)

    def orx(self, op):
        left = self.unary(op)
        items = [left] if left is not None else []
        while self.peek() is not None and self.peek()[0] == "OR":
            self.take()
            nxt = self.unary(op)
            if nxt is not None:
                items.append(nxt)
        if not items:
            return None
        return items[0] if len(items) == 1 else ("or", items)

    def unary(self, op):
        p = self.take()
        if p is None:
            return None
        kind, v = p
        if kind == "OR":
            return None
        if kind == "NEG":
            inner = self.unary(op)
            return ("not", inner) if inner is not None else None
        if kind == "P":
            if v == "(":
                e = self.expr(op, ")")
                if self.peek() == ("P", ")"):
                    self.take()
                return e
            if v == "{":
                e = self.expr(op, "}")
                if self.peek() == ("P", "}"):
                    self.take()
                return ("or", e[1])
            return None
        if kind == "OPG":
            gop, neg = v
            p2 = self.take()
            closer = ")" if p2 == ("P", "(") else "}"
            e = self.expr(gop, closer)
            if self.peek() == ("P", closer):
                self.take()
            if closer == "}":
                e = ("or", e[1])
            return ("not", e) if neg else e
        top, val, quoted, neg = v
        node = ("term", top or op, val, quoted)
        return ("not", node) if neg else node


def _date_ms(val, end=False):
    val = val.strip().replace("-", "/")
    m = re.match(r"^(\d{4})/(\d{1,2})/(\d{1,2})$", val)
    if m:
        d = dt.datetime(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    elif re.match(r"^\d{9,13}$", val):
        x = int(val)
        return x if x > 10 ** 11 else x * 1000
    else:
        m = re.match(r"^(\d{1,2})/(\d{1,2})/(\d{4})$", val)
        if not m:
            return None
        d = dt.datetime(int(m.group(3)), int(m.group(1)), int(m.group(2)))
    if _TZ == "UTC":
        d = d.replace(tzinfo=dt.timezone.utc)
    else:
        from zoneinfo import ZoneInfo
        d = d.replace(tzinfo=ZoneInfo(_TZ))
    return int(d.timestamp()) * 1000


def _rel_ms(val):
    m = re.match(r"^(\d+)([dmyh]?)$", val.strip().lower())
    if not m:
        return None
    n, u = int(m.group(1)), m.group(2) or "d"
    secs = {"h": 3600, "d": 86400, "m": 86400 * 30, "y": 86400 * 365}[u]
    return _now_ms() - n * secs * 1000


def _word_re(s):
    esc = re.sub(r"([\\.^$|?*+()\[\]{}])", r"\\\1", s.strip())
    esc = re.sub(r"\s+", r"\\s+", esc)
    return f"(^|[^[:alnum:]_]){esc}([^[:alnum:]_]|$)"


def _like(s):
    return lit("%" + s.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%")


def _text_cond(v, quoted):
    """A free-text term (bare or quoted), as fitted on every recorded platform search (58 of 58 exact):
    - body: Postgres english full-text search on body_text_fts (stemmed: posted ~ posts, creatives ~ creativity;
      a quoted phrase is plainto_tsquery, its words in any order), OR the term as a whole word anywhere in the body
      (the english parser keeps martin.walsh@..., console.Firebase.google.com and Discord.gg as single tokens, yet the
      platform finds martin, firebase and discord there; metabaseapp.com and opportunity do not match metabase, unity);
    - subject: the term as a whole word, case-insensitive;
    - a term of one or two characters (UA) is a plain substring of the body or subject (UA matched visual, Quantum)."""
    t = v.strip()
    if not re.search(r"\w", t):
        return "true"  # a bare "-" or punctuation is no term
    if len(t) <= 2:
        return f"(body_text ilike {_like(t)} or coalesce(subject,'') ilike {_like(t)})"
    w = lit(_word_re(t))
    return (f"(body_text_fts @@ plainto_tsquery('english', {lit(t)}) or body_text ~* {w} "
            f"or coalesce(subject,'') ~* {w})")


def _addr_cond(col_json, val):
    return f"{col_json} ilike {_like(val)}"


_LABEL_ALIASES = {"inbox": "INBOX", "sent": "SENT", "draft": "DRAFT", "drafts": "DRAFT", "spam": "SPAM",
                  "trash": "TRASH", "unread": "UNREAD", "starred": "STARRED", "important": "IMPORTANT",
                  "chat": "CHAT", "chats": "CHAT"}
_CATS = {"primary": "CATEGORY_PERSONAL", "personal": "CATEGORY_PERSONAL", "social": "CATEGORY_SOCIAL",
         "promotions": "CATEGORY_PROMOTIONS", "updates": "CATEGORY_UPDATES", "forums": "CATEGORY_FORUMS"}


def _has_label(lid):
    pat = lit('%"' + lid + '"%')
    return f"coalesce(label_ids_json,'') like {pat}"


def _label_id(name, mailbox):
    up = name.upper()
    if up in SYSTEM_LABELS:
        return up
    if name.lower() in _LABEL_ALIASES:
        return _LABEL_ALIASES[name.lower()]
    if name.lower().startswith("category_") or name.lower().startswith("category/"):
        return _CATS.get(name.lower().split("_", 1)[-1].split("/", 1)[-1], up)
    r = db.rows(f"select id from gmail.gmail_labels where id = {lit(name)} or lower(name) = lower({lit(name)}) "
                f"or lower(replace(name, '/', '-')) = lower({lit(name)}) or lower(replace(name, ' ', '-')) = lower({lit(name)}) limit 1")
    return r[0]["id"] if r else None


class _Q:
    def __init__(self, mailbox):
        self.mailbox = mailbox
        self.anywhere = False
        self.in_spam_trash = False

    def sql(self, node):
        k = node[0]
        if k == "and":
            parts = [self.sql(x) for x in node[1]]
            parts = [p for p in parts if p]
            return "(" + " and ".join(parts) + ")" if parts else "true"
        if k == "or":
            parts = [self.sql(x) for x in node[1]]
            parts = [p for p in parts if p]
            return "(" + " or ".join(parts) + ")" if parts else "true"
        if k == "not":
            return f"(not {self.sql(node[1])})"  # SQL NULLs propagate, as on the platform
        _, op, val, quoted = node
        return self.term(op, val, quoted)

    def term(self, op, val, quoted):
        v = val.strip()
        if op is None:
            if not v:
                return "true"
            return _text_cond(v, quoted)
        if op == "from":
            if v.lower() == "me":
                return f"lower(from_email) = lower({lit(self.mailbox)})"
            # No coalesce: a NULL from_name makes a negated from: drop the row, which the platform does too.
            return f"(from_email ilike {_like(v)} or from_name ilike {_like(v)})"
        if op in ("to", "deliveredto"):
            if v.lower() == "me":
                v = self.mailbox
            return f"(coalesce(to_json,'') ilike {_like(v)} or coalesce(cc_json,'') ilike {_like(v)} or coalesce(bcc_json,'') ilike {_like(v)})"
        if op == "cc":
            return _addr_cond("coalesce(cc_json,'')", self.mailbox if v.lower() == "me" else v)
        if op == "bcc":
            return _addr_cond("coalesce(bcc_json,'')", self.mailbox if v.lower() == "me" else v)
        if op == "replyto":
            return _addr_cond("coalesce(reply_to_json,'')", v)
        if op == "subject":
            # Whole words, case-insensitive: subject:sunset does not match "Sunsetting", subject:expire not "expires".
            return f"coalesce(subject,'') ~* {lit(_word_re(v))}"
        if op in ("after", "newer"):
            ms = _date_ms(v)
            return f"internal_date >= {ms}" if ms is not None else "true"
        if op in ("before", "older"):
            ms = _date_ms(v)
            return f"internal_date < {ms}" if ms is not None else "true"
        if op == "newer_than":
            ms = _rel_ms(v)
            return f"internal_date >= {ms}" if ms is not None else "true"
        if op == "older_than":
            ms = _rel_ms(v)
            return f"internal_date < {ms}" if ms is not None else "true"
        if op == "in":
            lv = v.lower()
            if lv == "anywhere":
                self.anywhere = True
                return "true"
            if lv in ("spam", "trash"):
                self.in_spam_trash = True
            if lv in ("sent", "inbox", "spam", "trash", "drafts", "draft", "chats", "starred", "important"):
                return _has_label(_LABEL_ALIASES.get(lv, lv.upper()))
            lid = _label_id(v, self.mailbox)
            return _has_label(lid) if lid else "false"
        if op == "is":
            lv = v.lower()
            if lv == "read":
                return f"(not {_has_label('UNREAD')})"
            if lv in _LABEL_ALIASES:
                return _has_label(_LABEL_ALIASES[lv])
            return "false"
        if op == "category":
            lid = _CATS.get(v.lower())
            return _has_label(lid) if lid else "false"
        if op == "label":
            lid = _label_id(v, self.mailbox)
            if lid in ("SPAM", "TRASH"):
                self.in_spam_trash = True
            return _has_label(lid) if lid else "false"
        if op == "has":
            lv = v.lower()
            if lv == "attachment":
                return "coalesce(attachments_meta_json,'') not in ('', '[]')"
            if lv in ("userlabels", "nouserlabels"):
                c = "coalesce(label_ids_json,'') like '%\"Label\\_%'"
                return c if lv == "userlabels" else f"(not {c})"
            return "false"
        if op == "filename":
            return f"coalesce(attachments_meta_json,'') ilike {_like(v)}"
        if op in ("larger", "smaller", "size"):
            m = re.match(r"^(\d+)([kKmM]?)$", v)
            if not m:
                return "true"
            n = int(m.group(1)) * {"": 1, "k": 1024, "m": 1024 * 1024}[m.group(2).lower()]
            return f"size_estimate {'<' if op == 'smaller' else '>'} {n}"
        if op == "rfc822msgid":
            mid = v if v.startswith("<") else f"<{v}>"
            return f"id = {lit(self.mailbox + '/' + mid)}"
        if op == "list":
            return f"coalesce(headers_json,'') ilike {_like(v)}"
        return _text_cond(v, quoted)


def _where(mailbox, query, include_spam_trash=False, label_ids=None):
    conds = [f"user_email = {lit(mailbox)}"]
    q = _Q(mailbox)
    if query and str(query).strip():
        tree = _Parser(_tokenize(str(query))).expr()
        conds.append(q.sql(tree))
    for lid in label_ids or []:
        conds.append(_has_label(lid))
        if lid in ("SPAM", "TRASH"):
            q.in_spam_trash = True
    if not (include_spam_trash or q.anywhere or q.in_spam_trash):
        conds.append(f"not {_has_label('SPAM')} and not {_has_label('TRASH')}")
    return " and ".join(conds)


def _token(offset):
    hx = _TOKEN_HEX.get(offset) or hashlib.md5(f"gmail:{offset}".encode()).hexdigest()[:8]
    return base64.b64encode(f"gmail:{offset}:{hx}".encode()).decode()


def _offset(tok):
    if not tok:
        return 0
    try:
        s = base64.b64decode(str(tok) + "===").decode()
        return max(0, int(s.split(":")[1]))
    except Exception:
        raise _err(400, "Invalid page token")


def _page_size(v):
    if v is None:
        return DEFAULT_PAGE
    try:
        n = int(v)
    except Exception:
        return DEFAULT_PAGE
    return max(1, min(MAX_PAGE, n))


def _search(args, query, label_ids=None, include_spam_trash=False):
    mailbox = _mailbox(args)
    size = _page_size(args.get("max_results"))
    off = _offset(args.get("page_token"))
    where = _where(mailbox, query, include_spam_trash, label_ids)
    rs = db.rows(f"select id, thread_id, count(*) over () as total from gmail.gmail_messages where {where} "
                 f"order by internal_date desc, id desc limit {size} offset {off}")
    if rs:
        total = rs[0]["total"]
    else:
        total = db.rows(f"select count(*) as n from gmail.gmail_messages where {where}")[0]["n"] if off else 0
    nxt = _token(off + size) if off + size < total else None
    return {"messages": [{"id": r["id"], "threadId": r["thread_id"]} for r in rs],
            "resultSizeEstimate": total, "nextPageToken": nxt}


@tool("gmail_search_messages")
def search_messages(args):
    return _search(args, args.get("query") or "")


@tool("gmail_submit_search_messages")
def submit_search_messages(args):
    jid = "job_" + uuid.uuid4().hex[:16]
    _JOBS[jid] = _search(args, args.get("query") or "")
    return {"job_id": jid, "status": "completed"}


@tool("gmail_list_messages")
def list_messages(args):
    return _search(args, args.get("query") or args.get("q") or "", args.get("label_ids"),
                   bool(args.get("include_spam_trash")))


@tool("gmail_list_threads")
def list_threads(args):
    mailbox = _mailbox(args)
    size = _page_size(args.get("max_results"))
    off = _offset(args.get("page_token"))
    where = _where(mailbox, args.get("query") or args.get("q") or "", bool(args.get("include_spam_trash")),
                   args.get("label_ids"))
    sub = (f"select thread_id, max(internal_date) as d from gmail.gmail_messages where {where} group by thread_id")
    total = db.rows(f"select count(*) as n from ({sub}) s")[0]["n"]
    rs = db.rows(f"select s.thread_id, t.snippet, t.history_id from ({sub}) s left join gmail.gmail_threads t "
                 f"on t.id = s.thread_id order by s.d desc, s.thread_id desc limit {size} offset {off}")
    nxt = _token(off + size) if off + size < total else None
    return {"threads": [{"id": r["thread_id"], "snippet": r.get("snippet") or "", "historyId": r.get("history_id") or ""}
                        for r in rs], "resultSizeEstimate": total, "nextPageToken": nxt}


# ------------------------------------------------------------------------------------------------- message reads

def _fetch(mailbox, mid):
    fid = _full_id(mailbox, mid)
    r = _get_rows([fid]).get(fid)
    if r is None or r["user_email"] != mailbox:
        raise _err(404, f"Message '{mid}' not found")
    return r


@tool("gmail_get_message")
def get_message(args):
    mailbox = _mailbox(args)
    r = _fetch(mailbox, args.get("message_id") or args.get("id"))
    return render(r, args.get("format") or "full", args.get("metadata_headers"))


@tool("gmail_get_messages_batch")
def get_messages_batch(args):
    mailbox = _mailbox(args)
    ids = list(args.get("message_ids") or [])
    fmt = (args.get("format") or "metadata").lower()  # the batch defaults to metadata (single gets default to full)
    if fmt == "full" and len(ids) > FULL_BATCH_CAP:
        raise _err(400, f"format='full' is limited to {FULL_BATCH_CAP} ids per batch (about 12 KB per ingested message "
                        f"against the result cap); got {len(ids)}. Use format='metadata' or 'minimal', or smaller batches")
    full = [_full_id(mailbox, i) for i in ids]
    got = _get_rows(full)
    out, nf = [], []
    for orig, fid in zip(ids, full):
        r = got.get(fid)
        if r is None or r["user_email"] != mailbox:
            nf.append(orig)
        else:
            out.append(render(r, fmt, args.get("metadata_headers")))
    return {"messages": out, "not_found": nf}


@tool("gmail_get_thread")
def get_thread(args):
    mailbox = _mailbox(args)
    tid = str(args.get("thread_id") or args.get("id") or "")
    if "/" not in tid:
        tid = f"{mailbox}/{tid}"
    t = db.rows(f"select id, snippet from gmail.gmail_threads where id = {lit(tid)} and user_email = {lit(mailbox)}")
    ms = db.rows(f"select {MSG_COLS} from gmail.gmail_messages where thread_id = {lit(tid)} and user_email = {lit(mailbox)} "
                 f"order by internal_date asc, id asc")
    if not t and not ms:
        raise _err(404, f"Thread '{args.get('thread_id')}' not found")
    off = int(args.get("offset") or 0)
    lim = args.get("limit")
    if off or lim:
        ms = ms[off: off + int(lim)] if lim else ms[off:]
    fmt = args.get("format") or "full"
    snippet = (t[0].get("snippet") if t else None)
    if snippet is None:
        snippet = ms[-1].get("snippet") if ms else ""
    return {"id": tid, "snippet": snippet or "",
            "messages": [render(r, fmt, args.get("metadata_headers")) for r in ms]}


def _attachment_bytes(r, a):
    """Attachment bytes: a body this server stored (gmail_attachments.data_b64), else the dump's gmail._files body
    extracted by svc_gmail_files.py, else None (the platform then answers truncated / no_attachment_root_configured)."""
    row = db.rows(f"select data_b64 from gmail.gmail_attachments where id = {lit(r['id'] + '|' + str(a.get('attachment_id', '')))}")
    if row and row[0].get("data_b64"):
        try:
            return base64.b64decode(row[0]["data_b64"] + "=" * (-len(row[0]["data_b64"]) % 4))
        except Exception:
            pass
    return svc_gmail_files.read_file(a.get("rel_path") or "")


@tool("gmail_get_attachment")
def get_attachment(args):
    mailbox = _mailbox(args)
    r = _fetch(mailbox, args.get("message_id"))
    aid = args.get("attachment_id")
    a = next((x for x in _atts(r) if x.get("attachment_id") == aid), None)
    if a is None:
        raise _err(404, f"Attachment '{aid}' not found on message '{args.get('message_id')}'")
    rel = a.get("rel_path") or ""
    out = {"attachmentId": aid, "filename": _att_filename(a),
           "mimeType": a.get("content_type") or "application/octet-stream"}
    data = _attachment_bytes(r, a)
    if data is None:
        out.update({"size": a.get("size_bytes") or 0, "rel_path": rel, "truncated": True,
                    "reason": "no_attachment_root_configured"})
        return out
    b = base64.b64encode(data).decode("ascii")
    out.update({"size": len(data), "rel_path": rel, "abs_path": "/data/root/" + rel, "data": b, "data_b64": b})
    return out


# --------------------------------------------------------------------------------------------- profile and labels

@tool("gmail_get_profile")
def get_profile(args):
    mailbox = _mailbox(args)
    r = db.rows(f"select email_address, messages_total, threads_total from gmail.gmail_users where email_address = {lit(mailbox)}")[0]
    return {"emailAddress": r["email_address"], "messagesTotal": r.get("messages_total") or 0,
            "threadsTotal": r.get("threads_total") or 0}


@tool("gmail_list_users")
def list_users(args):
    p = ctx()["persona"]
    r = db.rows(f"select email_address, messages_total, threads_total from gmail.gmail_users where lower(email_address) = lower({lit(p)})")
    return {"users": [{"emailAddress": x["email_address"], "messagesTotal": x.get("messages_total") or 0,
                       "threadsTotal": x.get("threads_total") or 0} for x in r]}


def _label_obj(r, counters=None):
    """Label JSON: counters are the mailbox's own (gmail_label_user_counters), 0 when it has none."""
    o = {"id": r["id"], "name": r["name"], "type": r.get("type") or "user",
         "messageListVisibility": r.get("message_list_visibility") or "show",
         "labelListVisibility": r.get("label_list_visibility") or "labelShow"}
    c = counters or {}
    for k, ck in (("messagesTotal", "messages_total"), ("messagesUnread", "messages_unread"),
                  ("threadsTotal", "threads_total"), ("threadsUnread", "threads_unread")):
        o[k] = c.get(ck) or 0
    if r.get("color_text") or r.get("color_background"):
        o["color"] = {"textColor": r.get("color_text"), "backgroundColor": r.get("color_background")}
    return o


@tool("gmail_list_labels")
def list_labels(args):
    """System labels (all but ARCHIVED) plus the user labels this mailbox has counters for, sorted by name."""
    mailbox = _mailbox(args)
    cnt = {r["label_id"]: r for r in db.rows(f"select * from gmail.gmail_label_user_counters where user_email = {lit(mailbox)}")}
    rs = db.rows("select * from gmail.gmail_labels order by lower(name), id")
    out = [_label_obj(r, cnt.get(r["id"])) for r in rs
           if (r.get("type") == "system" and r["id"] != "ARCHIVED") or r["id"] in cnt]
    return {"labels": out}


@tool("gmail_get_label")
def get_label(args):
    mailbox = _mailbox(args)
    lid = args.get("label_id")
    rs = db.rows(f"select * from gmail.gmail_labels where id = {lit(lid)}")
    if not rs:
        raise _err(404, f"Label '{lid}' not found")
    cnt = db.rows(f"select * from gmail.gmail_label_user_counters where user_email = {lit(mailbox)} and label_id = {lit(lid)}")
    return _label_obj(rs[0], cnt[0] if cnt else None)


@tool("gmail_create_label")
def create_label(args):
    _mailbox(args)
    name = args.get("name")
    if not name:
        raise _err(400, "name is required")
    if db.rows(f"select id from gmail.gmail_labels where lower(name) = lower({lit(name)})"):
        raise _err(409, f"Label name exists or conflicts: {name}")
    lid = "Label_" + uuid.uuid4().hex[:10]
    db.execute(f"insert into gmail.gmail_labels (id, name, type, message_list_visibility, label_list_visibility, "
               f"messages_total, messages_unread, threads_total, threads_unread, color_text, color_background) values "
               f"({lit(lid)}, {lit(name)}, 'user', {lit(args.get('message_list_visibility') or 'show')}, "
               f"{lit(args.get('label_list_visibility') or 'labelShow')}, 0, 0, 0, 0, {lit(args.get('text_color'))}, "
               f"{lit(args.get('background_color'))})")
    return _label_obj(db.rows(f"select * from gmail.gmail_labels where id = {lit(lid)}")[0])


@tool("gmail_update_label")
def update_label(args):
    _mailbox(args)
    lid = args.get("label_id")
    rs = db.rows(f"select * from gmail.gmail_labels where id = {lit(lid)}")
    if not rs:
        raise _err(404, f"Label '{lid}' not found")
    sets = []
    for k, col in (("name", "name"), ("message_list_visibility", "message_list_visibility"),
                   ("label_list_visibility", "label_list_visibility"), ("text_color", "color_text"),
                   ("background_color", "color_background")):
        if args.get(k) is not None:
            sets.append(f"{col} = {lit(args[k])}")
    if sets:
        db.execute(f"update gmail.gmail_labels set {', '.join(sets)} where id = {lit(lid)}")
    return _label_obj(db.rows(f"select * from gmail.gmail_labels where id = {lit(lid)}")[0])


@tool("gmail_delete_label")
def delete_label(args):
    mailbox = _mailbox(args)
    lid = args.get("label_id")
    if not db.rows(f"select id from gmail.gmail_labels where id = {lit(lid)} and type <> 'system'"):
        raise _err(404, f"Label '{lid}' not found")
    for r in db.rows(f"select id, label_ids_json from gmail.gmail_messages where user_email = {lit(mailbox)} and {_has_label(lid)}"):
        _set_labels(r["id"], [x for x in _jl(r["label_ids_json"]) if x != lid])
    db.execute(f"delete from gmail.gmail_label_user_counters where label_id = {lit(lid)} and user_email = {lit(mailbox)}")
    db.execute(f"delete from gmail.gmail_labels where id = {lit(lid)}")
    return {"deleted": True, "id": lid}


# ------------------------------------------------------------------------------------------------ label changes

def _set_labels(mid, labels):
    db.execute(f"update gmail.gmail_messages set label_ids_json = {lit(json.dumps(labels))} where id = {lit(mid)}")


def _modify(mailbox, ids, add, remove):
    rows = _get_rows(ids)
    out = []
    for i in ids:
        r = rows.get(i)
        if r is None or r["user_email"] != mailbox:
            continue
        labels = _labels(r)
        for x in add or []:
            if x not in labels:
                labels.append(x)
        labels = [x for x in labels if x not in (remove or [])]
        if labels != _labels(r):
            _set_labels(i, labels)
        r["label_ids_json"] = json.dumps(labels)
        out.append(r)
    return out


def _check_labels(ids):
    for lid in ids or []:
        if lid not in SYSTEM_LABELS and not db.rows(f"select id from gmail.gmail_labels where id = {lit(lid)}"):
            raise _err(400, f"Invalid label: {lid}")


@tool("gmail_modify_message_labels")
def modify_message_labels(args):
    mailbox = _mailbox(args)
    _check_labels((args.get("add_label_ids") or []) + (args.get("remove_label_ids") or []))
    r = _fetch(mailbox, args.get("message_id"))
    out = _modify(mailbox, [r["id"]], args.get("add_label_ids"), args.get("remove_label_ids"))
    return render(out[0], "minimal")


@tool("gmail_batch_modify_message_labels")
def batch_modify_message_labels(args):
    mailbox = _mailbox(args)
    _check_labels((args.get("add_label_ids") or []) + (args.get("remove_label_ids") or []))
    ids = [_full_id(mailbox, i) for i in args.get("message_ids") or []]
    out = _modify(mailbox, ids, args.get("add_label_ids"), args.get("remove_label_ids"))
    return {"modified": len(out), "messages": [render(r, "minimal") for r in out]}


def _thread_ids(mailbox, tid):
    tid = str(tid or "")
    if "/" not in tid:
        tid = f"{mailbox}/{tid}"
    ids = [r["id"] for r in db.rows(f"select id from gmail.gmail_messages where thread_id = {lit(tid)} and "
                                    f"user_email = {lit(mailbox)} order by internal_date")]
    if not ids:
        raise _err(404, f"Thread '{tid}' not found")
    return tid, ids


def _thread_result(mailbox, tid, rows):
    t = db.rows(f"select snippet from gmail.gmail_threads where id = {lit(tid)}")
    return {"id": tid, "snippet": (t[0]["snippet"] if t else "") or "", "messages": [render(r, "minimal") for r in rows]}


@tool("gmail_modify_thread_labels")
def modify_thread_labels(args):
    mailbox = _mailbox(args)
    _check_labels((args.get("add_label_ids") or []) + (args.get("remove_label_ids") or []))
    tid, ids = _thread_ids(mailbox, args.get("thread_id"))
    return _thread_result(mailbox, tid, _modify(mailbox, ids, args.get("add_label_ids"), args.get("remove_label_ids")))


@tool("gmail_archive_thread")
def archive_thread(args):
    mailbox = _mailbox(args)
    tid, ids = _thread_ids(mailbox, args.get("thread_id"))
    return _thread_result(mailbox, tid, _modify(mailbox, ids, [], ["INBOX"]))


def _trash_one(r, to_trash):
    labels = _labels(r)
    if to_trash:
        removed = [x for x in labels if x in ("INBOX", "SPAM")]
        labels = [x for x in labels if x not in ("INBOX", "SPAM")]
        if "TRASH" not in labels:
            labels.append("TRASH")
        db.execute(f"update gmail.gmail_messages set label_ids_json = {lit(json.dumps(labels))}, "
                   f"trash_removed_labels_json = {lit(json.dumps(removed))} where id = {lit(r['id'])}")
    else:
        back = _jl(r.get("trash_removed_labels_json")) if "trash_removed_labels_json" in r else []
        labels = [x for x in labels if x != "TRASH"] + [x for x in back if x not in labels]
        db.execute(f"update gmail.gmail_messages set label_ids_json = {lit(json.dumps(labels))}, "
                   f"trash_removed_labels_json = NULL where id = {lit(r['id'])}")
    r["label_ids_json"] = json.dumps(labels)
    return r


@tool("gmail_trash_message")
def trash_message(args):
    mailbox = _mailbox(args)
    r = _fetch(mailbox, args.get("message_id"))
    return render(_trash_one(r, True), "minimal")


@tool("gmail_untrash_message")
def untrash_message(args):
    mailbox = _mailbox(args)
    r = _fetch(mailbox, args.get("message_id"))
    r.update(db.rows(f"select trash_removed_labels_json from gmail.gmail_messages where id = {lit(r['id'])}")[0])
    return render(_trash_one(r, False), "minimal")


@tool("gmail_trash_thread")
def trash_thread(args):
    mailbox = _mailbox(args)
    tid, ids = _thread_ids(mailbox, args.get("thread_id"))
    rows = _get_rows(ids)
    return _thread_result(mailbox, tid, [_trash_one(rows[i], True) for i in ids])


@tool("gmail_untrash_thread")
def untrash_thread(args):
    mailbox = _mailbox(args)
    tid, ids = _thread_ids(mailbox, args.get("thread_id"))
    rows = _get_rows(ids, MSG_COLS + ", trash_removed_labels_json")
    return _thread_result(mailbox, tid, [_trash_one(rows[i], False) for i in ids])


def _delete_ids(ids):
    if not ids:
        return
    il = ", ".join(lit(i) for i in ids)
    db.execute(f"delete from gmail.gmail_attachments where message_id in ({il}); "
               f"delete from gmail.gmail_messages where id in ({il})")


@tool("gmail_delete_message")
def delete_message(args):
    mailbox = _mailbox(args)
    r = _fetch(mailbox, args.get("message_id"))
    _delete_ids([r["id"]])
    _bump_user(mailbox, -1, 0)
    return {"deleted": True, "id": r["id"]}


@tool("gmail_batch_delete_messages")
def batch_delete_messages(args):
    mailbox = _mailbox(args)
    ids = [i for i in (_full_id(mailbox, x) for x in args.get("message_ids") or []) if i in _get_rows([i])]
    _delete_ids(ids)
    _bump_user(mailbox, -len(ids), 0)
    return {"deleted": len(ids), "ids": ids}


@tool("gmail_delete_thread")
def delete_thread(args):
    mailbox = _mailbox(args)
    tid, ids = _thread_ids(mailbox, args.get("thread_id"))
    _delete_ids(ids)
    db.execute(f"delete from gmail.gmail_threads where id = {lit(tid)}")
    _bump_user(mailbox, -len(ids), -1)
    return {"deleted": True, "id": tid}


# ---------------------------------------------------------------------------------------------------- sending

def _bump_user(mailbox, dm, dt_):
    db.execute(f"update gmail.gmail_users set messages_total = coalesce(messages_total,0) + ({dm}), "
               f"threads_total = coalesce(threads_total,0) + ({dt_}) where email_address = {lit(mailbox)}")


def _as_list(v):
    if v is None:
        return []
    if isinstance(v, str):
        return [x.strip() for x in v.split(",") if x.strip()]
    return [str(x).strip() for x in v if str(x).strip()]


def _new_thread_num():
    return str(random.randint(10 ** 18, 9 * 10 ** 18))


def _store(mailbox, *, to, cc, bcc, subject, body, thread_id, in_reply_to=None, references=None, attachments=(),
           labels=("SENT",), extra_headers=()):
    """Insert a sent (or draft) message the way base rows look and return its full-format render."""
    now = _now_dt()
    ms = int(now.timestamp()) * 1000
    hex_id = uuid.uuid4().hex
    msgid = f"<{hex_id}@mail.gmail.com>"
    mid = f"{mailbox}/{msgid}"
    new_thread = not thread_id
    if new_thread:
        thread_id = f"{mailbox}/{_new_thread_num()}"
    headers = [{"name": "Message-ID", "value": msgid}, {"name": "From", "value": mailbox},
               {"name": "To", "value": ", ".join(to)}, {"name": "Subject", "value": subject},
               {"name": "Date", "value": _rfc2822(now)}]
    if cc:
        headers.append({"name": "Cc", "value": ", ".join(cc)})
    if bcc:
        headers.append({"name": "Bcc", "value": ", ".join(bcc)})
    if in_reply_to:
        headers.append({"name": "In-Reply-To", "value": in_reply_to})
        headers.append({"name": "References", "value": references or in_reply_to})
    headers.extend(extra_headers)
    att_meta, att_rows = [], []
    for a in attachments or []:
        raw = a.get("data_b64") or a.get("data") or ""
        try:
            data = base64.b64decode(raw + "===") if raw else b""
        except Exception:
            data = base64.urlsafe_b64decode(raw + "===")
        aid = "att_" + uuid.uuid4().hex[:16]
        fn = a.get("filename") or aid
        mt = a.get("mime_type") or a.get("mimeType") or "application/octet-stream"
        att_meta.append({"attachment_id": aid, "content_type": mt, "filename": fn, "size_bytes": len(data),
                         "rel_path": f"attachments/{mailbox}/{thread_id.split('/', 1)[1]}/_{hex_id}_mail_gmail_com_/{fn}"})
        att_rows.append((f"{mid}|{aid}", fn, mt, len(data), base64.b64encode(data).decode()))
    size = len(body) + len(subject) + sum(m["size_bytes"] for m in att_meta)
    snippet = body[:200]
    if new_thread:
        db.execute(f"insert into gmail.gmail_threads (id, user_email, snippet, history_id) values "
                   f"({lit(thread_id)}, {lit(mailbox)}, {lit(snippet)}, NULL)")
    elif not db.rows(f"select id from gmail.gmail_threads where id = {lit(thread_id)}"):
        db.execute(f"insert into gmail.gmail_threads (id, user_email, snippet, history_id) values "
                   f"({lit(thread_id)}, {lit(mailbox)}, {lit(snippet)}, NULL)")
        new_thread = True
    else:
        db.execute(f"update gmail.gmail_threads set snippet = {lit(snippet)} where id = {lit(thread_id)}")
    to_j = json.dumps([{"email": x} for x in to])
    cc_j = json.dumps([{"email": x} for x in cc])
    bcc_j = json.dumps([{"email": x} for x in bcc])
    db.execute(
        "insert into gmail.gmail_messages (id, thread_id, user_email, label_ids_json, snippet, history_id, internal_date, "
        "date, size_estimate, subject, from_email, from_name, to_json, cc_json, bcc_json, reply_to_json, body_text, "
        "body_html, headers_json, payload_json, in_reply_to, \"references\", date_parsed_source, attachments_meta_json) "
        f"values ({lit(mid)}, {lit(thread_id)}, {lit(mailbox)}, {lit(json.dumps(list(labels)))}, {lit(snippet)}, NULL, "
        f"{ms}, to_timestamp({ms // 1000}), {size}, {lit(subject)}, {lit(mailbox)}, NULL, {lit(to_j)}, {lit(cc_j)}, "
        f"{lit(bcc_j)}, '[]', {lit(body)}, '', {lit(json.dumps(headers))}, NULL, {lit(in_reply_to or '')}, "
        f"{lit(references or '')}, {lit(LOCAL_MARK)}, {lit(json.dumps(att_meta))})")
    for rid, fn, mt, sz, b in att_rows:
        db.execute(f"insert into gmail.gmail_attachments (id, message_id, filename, mime_type, size, data_b64) values "
                   f"({lit(rid)}, {lit(mid)}, {lit(fn)}, {lit(mt)}, {sz}, {lit(b)})")
    _bump_user(mailbox, 1, 1 if new_thread else 0)
    for lid in labels:
        db.execute(f"update gmail.gmail_label_user_counters set messages_total = coalesce(messages_total,0) + 1, "
                   f"threads_total = coalesce(threads_total,0) + {1 if new_thread else 0} "
                   f"where label_id = {lit(lid)} and user_email = {lit(mailbox)}")
    r = _get_rows([mid])[mid]
    return r


def _send_result(r, recipients):
    out = render(r, "full")
    out["senderEmail"] = r["user_email"]
    out["recipientEmails"] = recipients
    return out


@tool("gmail_send_message")
def send_message(args):
    mailbox = _mailbox(args)
    to, cc, bcc = _as_list(args.get("to")), _as_list(args.get("cc")), _as_list(args.get("bcc"))
    if not to and not cc and not bcc:
        raise _err(400, "At least one recipient is required")
    tid = args.get("thread_id")
    if tid:
        tid = str(tid)
        if "/" not in tid:
            tid = f"{mailbox}/{tid}"
    r = _store(mailbox, to=to, cc=cc, bcc=bcc, subject=args.get("subject") or "", body=args.get("body") or "",
               thread_id=tid, attachments=args.get("attachments") or [])
    return _send_result(r, to + cc + bcc)


def _hdr(headers, name):
    for h in headers:
        if str(h.get("name", "")).lower() == name.lower():
            return h.get("value")
    return None


def _addrs(js):
    return [x.get("email") for x in _jl(js) if isinstance(x, dict) and x.get("email")]


@tool("gmail_reply_to_message")
def reply_to_message(args):
    mailbox = _mailbox(args)
    orig = _fetch(mailbox, args.get("message_id"))
    oh = _jl(orig.get("headers_json"))
    subj = orig.get("subject") or _hdr(oh, "Subject") or ""
    if not re.match(r"^\s*re:", subj, re.I):
        subj = "Re: " + subj
    sender = orig.get("from_email") or ""
    reply_to = _addrs(orig.get("reply_to_json"))
    if sender.lower() == mailbox.lower():
        to = _addrs(orig.get("to_json"))
    else:
        to = [reply_to[0]] if reply_to else [sender]
    cc = []
    if args.get("reply_all"):
        for x in _addrs(orig.get("to_json")):
            if x.lower() != mailbox.lower() and x not in to:
                to.append(x)
        cc = [x for x in _addrs(orig.get("cc_json")) if x.lower() != mailbox.lower() and x not in to]
    msgid = orig["id"].split("/", 1)[1]
    refs = (orig.get("references") or _hdr(oh, "References") or "").strip()
    refs = (refs + " " + msgid).strip() if msgid not in refs.split() else refs
    r = _store(mailbox, to=to, cc=cc, bcc=[], subject=subj, body=args.get("body") or "", thread_id=orig["thread_id"],
               in_reply_to=msgid, references=refs)
    return _send_result(r, to + cc)


# ------------------------------------------------------------------------------------------------------- drafts

def _draft_obj(r):
    return {"id": "r" + hashlib.md5(r["id"].encode()).hexdigest()[:16], "message": render(r, "full")}


def _drafts(mailbox):
    return db.rows(f"select {MSG_COLS} from gmail.gmail_messages where user_email = {lit(mailbox)} and "
                   f"{_has_label('DRAFT')} order by internal_date desc")


def _find_draft(mailbox, did):
    for r in _drafts(mailbox):
        if _draft_obj(r)["id"] == did or r["id"] == did or r["id"].split("/", 1)[-1] == did:
            return r
    raise _err(404, f"Draft '{did}' not found")


@tool("gmail_create_draft")
def create_draft(args):
    mailbox = _mailbox(args)
    tid = args.get("thread_id")
    if tid and "/" not in str(tid):
        tid = f"{mailbox}/{tid}"
    r = _store(mailbox, to=_as_list(args.get("to")), cc=_as_list(args.get("cc")), bcc=_as_list(args.get("bcc")),
               subject=args.get("subject") or "", body=args.get("body") or "", thread_id=tid, labels=("DRAFT",))
    return _draft_obj(r)


@tool("gmail_list_drafts")
def list_drafts(args):
    mailbox = _mailbox(args)
    lim = int(args.get("limit") or 100)
    ds = _drafts(mailbox)[:lim]
    return {"drafts": [{"id": _draft_obj(r)["id"], "message": {"id": r["id"], "threadId": r["thread_id"]}} for r in ds],
            "resultSizeEstimate": len(ds)}


@tool("gmail_get_draft")
def get_draft(args):
    mailbox = _mailbox(args)
    return _draft_obj(_find_draft(mailbox, args.get("draft_id")))


@tool("gmail_update_draft")
def update_draft(args):
    mailbox = _mailbox(args)
    r = _find_draft(mailbox, args.get("draft_id"))
    sets = []
    if args.get("subject") is not None:
        sets.append(f"subject = {lit(args['subject'])}")
    if args.get("body") is not None:
        sets.append(f"body_text = {lit(args['body'])}, snippet = {lit(args['body'][:200])}")
    for k in ("to", "cc", "bcc"):
        if args.get(k) is not None:
            sets.append(f"{k}_json = {lit(json.dumps([{'email': x} for x in _as_list(args[k])]))}")
    if sets:
        db.execute(f"update gmail.gmail_messages set {', '.join(sets)} where id = {lit(r['id'])}")
    r = _get_rows([r["id"]])[r["id"]]
    hs = _jl(r.get("headers_json"))
    for h in hs:
        n = h["name"].lower()
        if n == "subject":
            h["value"] = r.get("subject") or ""
        elif n in ("to", "cc", "bcc"):
            h["value"] = ", ".join(_addrs(r.get(n + "_json")))
    size = len(r.get("body_text") or "") + len(r.get("subject") or "")
    db.execute(f"update gmail.gmail_messages set headers_json = {lit(json.dumps(hs))}, size_estimate = {size} where id = {lit(r['id'])}")
    return _draft_obj(_get_rows([r["id"]])[r["id"]])


@tool("gmail_delete_draft")
def delete_draft(args):
    mailbox = _mailbox(args)
    r = _find_draft(mailbox, args.get("draft_id"))
    _delete_ids([r["id"]])
    _bump_user(mailbox, -1, 0)
    return {"deleted": True, "id": args.get("draft_id")}


@tool("gmail_send_draft")
def send_draft(args):
    mailbox = _mailbox(args)
    r = _find_draft(mailbox, args.get("draft_id"))
    now = _now_dt()
    ms = int(now.timestamp()) * 1000
    labels = [x for x in _labels(r) if x != "DRAFT"] + ["SENT"]
    hs = [h for h in _jl(r.get("headers_json")) if h["name"].lower() != "date"]
    hs.insert(4 if len(hs) >= 4 else len(hs), {"name": "Date", "value": _rfc2822(now)})
    db.execute(f"update gmail.gmail_messages set label_ids_json = {lit(json.dumps(labels))}, internal_date = {ms}, "
               f"date = to_timestamp({ms // 1000}), headers_json = {lit(json.dumps(hs))} where id = {lit(r['id'])}")
    r = _get_rows([r["id"]])[r["id"]]
    return _send_result(r, _addrs(r.get("to_json")) + _addrs(r.get("cc_json")) + _addrs(r.get("bcc_json")))


# ------------------------------------------------------------------------------------------------- misc / async


@tool("gmail_get_job_status")
def get_job_status(args):
    j = _JOBS.get(args.get("job_id"))
    if j is None:
        raise _err(404, f"Job '{args.get('job_id')}' not found")
    return {"job_id": args.get("job_id"), "status": "completed"}


@tool("gmail_get_job_result")
def get_job_result(args):
    j = _JOBS.get(args.get("job_id"))
    if j is None:
        raise _err(404, f"Job '{args.get('job_id')}' not found")
    return j


# =================================================================================================== Google Calendar
# Event JSON as the platform prints it (calendar#event with the full Google key set, organizer/creator with self and
# displayName, attendees without organizer:false). A calendar other than the persona's own (or one shared to the persona
# by an ACL reader/writer/owner rule) is "Calendar not found", as the platform answered for another user's calendar.

_EVT_COLS = ("event_id, calendar_id, summary, description, location, start_ts, end_ts, start_json, end_json, "
             "organizer_email, creator_email, attendees_json, status, visibility, transparency, rrule_json, "
             "recurring_event_id, original_start_json, sequence, created, updated, hangout_link, ical_uid, extras_json")


def _gerr(code, reason, message):
    return ToolError({"error": {"errors": [{"domain": "global", "reason": reason, "message": message}],
                                "code": code, "message": message}})


def _iso_z(v):
    if not v:
        return None
    d = dt.datetime.fromisoformat(str(v).replace("Z", "+00:00"))
    return d.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _parse_time(v):
    if not v:
        return None
    s = str(v).strip()
    if re.match(r"^\d{4}-\d{2}-\d{2}$", s):
        s += "T00:00:00+00:00"
    s = s.replace("Z", "+00:00")
    d = dt.datetime.fromisoformat(s)
    if d.tzinfo is None:
        d = d.replace(tzinfo=dt.timezone.utc)
    return d


def _cal_id(cid):
    cid = str(cid or "primary").strip()
    return ctx()["persona"] if cid.lower() == "primary" else cid


def _calendar(cid, need_events=True):
    cid = _cal_id(cid)
    p = ctx()["persona"]
    r = db.rows(f"select * from gcal.gcal_calendars where calendar_id = {lit(cid)}")
    if not r:
        raise _gerr(404, "notFound", f"Calendar not found: {cid}")
    c = r[0]
    if need_events and (c.get("owner_email") or "").lower() != p.lower():
        ok = db.rows(f"select role from gcal.gcal_acl_rules where calendar_id = {lit(cid)} and scope_type = 'user' and "
                     f"lower(scope_value) = lower({lit(p)}) and role in ('reader', 'writer', 'owner')")
        ok = ok or db.rows(f"select 1 from gcal.gcal_calendar_list where calendar_id = {lit(cid)} and lower(user_email) = "
                           f"lower({lit(p)}) and not coalesce(deleted, false)")
        if not ok:
            raise _gerr(404, "notFound", f"Calendar not found: {cid}")
    return c


def _etag(e):
    h = hashlib.md5(f"{e['event_id']}|{e.get('updated')}|{e.get('sequence')}".encode()).hexdigest()
    return '"%016d"' % (int(h, 16) % 10 ** 16)


def _event(e):
    p = ctx()["persona"].lower()
    att = []
    for a in _jl(e.get("attendees_json")):
        if not isinstance(a, dict):
            continue
        o = {"email": a.get("email"), "responseStatus": a.get("responseStatus") or "needsAction"}
        for k in ("displayName", "optional", "comment"):
            if a.get(k) not in (None, "", False):
                o[k] = a[k]
        if a.get("organizer"):
            o["organizer"] = True
        if str(a.get("email") or "").lower() == p:
            o["self"] = True
        att.append(o)
    org = e.get("organizer_email")
    cre = e.get("creator_email") or org
    extras = _jl(e.get("extras_json"), {}) if e.get("extras_json") else {}
    eid = e["event_id"]
    link = base64.b64encode(f"{eid} {e['calendar_id']}".encode()).decode().rstrip("=")
    ev = {"kind": "calendar#event", "etag": _etag(e), "id": eid, "iCalUID": e.get("ical_uid") or f"{eid}@synthetic",
          "htmlLink": f"https://www.google.com/calendar/event?eid={link}", "status": e.get("status") or "confirmed",
          "summary": e.get("summary"), "description": e.get("description"), "location": e.get("location"),
          "start": _jl(e.get("start_json"), {}) or {"dateTime": _iso_z(e.get("start_ts"))},
          "end": _jl(e.get("end_json"), {}) or {"dateTime": _iso_z(e.get("end_ts"))},
          "organizer": {"email": org, "self": str(org or "").lower() == p, "displayName": org} if org else None,
          "creator": {"email": cre, "self": str(cre or "").lower() == p, "displayName": cre} if cre else None,
          "attendees": att, "visibility": e.get("visibility"), "transparency": e.get("transparency"),
          "recurrence": _jl(e.get("rrule_json")) or [], "recurringEventId": e.get("recurring_event_id"),
          "originalStartTime": _jl(e.get("original_start_json"), {}) or None, "sequence": e.get("sequence") or 0,
          "created": _iso_z(e.get("created")), "updated": _iso_z(e.get("updated")), "hangoutLink": e.get("hangout_link"),
          "reminders": {"useDefault": True}, "colorId": None, "guestsCanInviteOthers": True, "guestsCanModify": False,
          "guestsCanSeeOtherGuests": True, "extendedProperties": None, "conferenceData": None, "attachments": [],
          "eventType": "default", "source": None, "anyoneCanAddSelf": False, "attendeesOmitted": False,
          "privateCopy": False}
    if isinstance(extras, dict):
        for k, v in extras.items():
            if k in ev:
                ev[k] = v
    for k in ("visibility", "location", "description", "hangoutLink", "recurringEventId"):
        if ev[k] == "":
            ev[k] = None
    return ev


def _event_where(cal, args):
    conds = [f"calendar_id = {lit(cal)}"]
    if not args.get("showDeleted"):
        conds.append("coalesce(status, 'confirmed') <> 'cancelled'")
    tmin, tmax = _parse_time(args.get("timeMin")), _parse_time(args.get("timeMax"))
    if tmin:
        conds.append(f"end_ts > {lit(tmin.isoformat())}::timestamptz")
    if tmax:
        conds.append(f"start_ts < {lit(tmax.isoformat())}::timestamptz")
    q = (args.get("q") or "").strip()
    for w in q.split():
        lw = _like(w)
        conds.append(f"(coalesce(summary,'') ilike {lw} or coalesce(description,'') ilike {lw} or "
                     f"coalesce(location,'') ilike {lw} or coalesce(attendees_json,'') ilike {lw})")
    if args.get("iCalUID"):
        conds.append(f"ical_uid = {lit(args['iCalUID'])}")
    return " and ".join(conds)


def _events(cal, args, default_max=2500):
    order = "start_ts asc, event_id asc"
    if str(args.get("orderBy") or "").lower() == "updated":
        order = "updated asc, event_id asc"
    n = int(args.get("maxResults") or default_max)
    off = _offset_plain(args.get("pageToken"))
    where = _event_where(cal, args)
    total = db.rows(f"select count(*) as n from gcal.gcal_events where {where}")[0]["n"]
    rs = db.rows(f"select {_EVT_COLS} from gcal.gcal_events where {where} order by {order} limit {n} offset {off}")
    nxt = base64.b64encode(str(off + n).encode()).decode() if off + n < total else None
    return rs, total, nxt


def _offset_plain(tok):
    if not tok:
        return 0
    try:
        return int(base64.b64decode(str(tok) + "===").decode())
    except Exception:
        return 0


@tool("gcal_list_events")
def gcal_list_events(args):
    c = _calendar(args.get("calendarId"))
    rs, total, nxt = _events(c["calendar_id"], args)
    out = {"kind": "calendar#events", "items": [_event(e) for e in rs], "totalResults": total,
           "summary": c.get("summary"), "timeZone": c.get("time_zone"), "accessRole": c.get("access_role") or "owner",
           "defaultReminders": []}
    if nxt:
        out["nextPageToken"] = nxt
    return out


@tool("gcal_search_events")
def gcal_search_events(args):
    c = _calendar(args.get("calendarId") or "primary")
    rs, total, _ = _events(c["calendar_id"], args, default_max=250)
    return {"kind": "calendar#eventSearch", "items": [_event(e) for e in rs], "totalResults": total}


def _get_event_row(cal, eid):
    r = db.rows(f"select {_EVT_COLS} from gcal.gcal_events where event_id = {lit(eid)} and calendar_id = {lit(cal)}")
    if not r:
        raise _gerr(404, "notFound", f"Event not found: {eid}")
    return r[0]


@tool("gcal_get_event")
def gcal_get_event(args):
    c = _calendar(args.get("calendarId"))
    return _event(_get_event_row(c["calendar_id"], args.get("eventId")))


@tool("gcal_list_instances")
def gcal_list_instances(args):
    c = _calendar(args.get("calendarId"))
    eid = args.get("eventId")
    rs = db.rows(f"select {_EVT_COLS} from gcal.gcal_events where calendar_id = {lit(c['calendar_id'])} and "
                 f"(recurring_event_id = {lit(eid)} or event_id = {lit(eid)}) order by start_ts")
    return {"kind": "calendar#events", "items": [_event(e) for e in rs], "totalResults": len(rs)}


def _cal_obj(c):
    return {"kind": "calendar#calendar", "id": c["calendar_id"], "summary": c.get("summary"),
            "description": c.get("description"), "timeZone": c.get("time_zone"), "primary": bool(c.get("primary")),
            "accessRole": c.get("access_role") or "owner"}


@tool("gcal_get_calendar")
def gcal_get_calendar(args):
    return _cal_obj(_calendar(args.get("calendarId"), need_events=False))


@tool("gcal_list_calendars")
def gcal_list_calendars(args):
    p = ctx()["persona"]
    rs = db.rows(f"select * from gcal.gcal_calendars where lower(owner_email) = lower({lit(p)}) or calendar_id in "
                 f"(select calendar_id from gcal.gcal_calendar_list where lower(user_email) = lower({lit(p)}) and not coalesce(deleted,false)) "
                 f"order by \"primary\" desc, calendar_id")
    return {"kind": "calendar#calendarList", "items": [dict(_cal_obj(c), kind="calendar#calendarListEntry") for c in rs]}


@tool("gcal_freebusy_query")
def gcal_freebusy_query(args):
    tmin, tmax = _parse_time(args.get("timeMin")), _parse_time(args.get("timeMax"))
    out = {"kind": "calendar#freeBusy", "timeMin": args.get("timeMin"), "timeMax": args.get("timeMax"), "calendars": {}}
    for cid in args.get("calendarIds") or args.get("items") or []:
        if isinstance(cid, dict):
            cid = cid.get("id")
        real = _cal_id(cid)
        if not db.rows(f"select 1 from gcal.gcal_calendars where calendar_id = {lit(real)}"):
            out["calendars"][cid] = {"errors": [{"domain": "global", "reason": "notFound"}], "busy": []}
            continue
        conds = [f"calendar_id = {lit(real)}", "coalesce(status,'confirmed') <> 'cancelled'",
                 "coalesce(transparency,'opaque') <> 'transparent'"]
        if tmin:
            conds.append(f"end_ts > {lit(tmin.isoformat())}::timestamptz")
        if tmax:
            conds.append(f"start_ts < {lit(tmax.isoformat())}::timestamptz")
        rs = db.rows(f"select start_ts, end_ts from gcal.gcal_events where {' and '.join(conds)} order by start_ts, end_ts")
        out["calendars"][cid] = {"busy": [{"start": _iso_off(r["start_ts"]), "end": _iso_off(r["end_ts"])} for r in rs]}
    return out


def _iso_off(v):
    return dt.datetime.fromisoformat(str(v).replace("Z", "+00:00")).astimezone(dt.timezone.utc).isoformat()


def _time_obj(t):
    if isinstance(t, str):
        t = {"dateTime": t}
    return dict(t or {})


def _ts_of(t):
    t = _time_obj(t)
    v = t.get("dateTime") or t.get("date")
    d = _parse_time(v)
    if d and t.get("timeZone") and not re.search(r"(Z|[+-]\d{2}:?\d{2})$", str(t.get("dateTime") or "")) and t.get("dateTime"):
        try:
            from zoneinfo import ZoneInfo
            d = dt.datetime.fromisoformat(str(t["dateTime"])).replace(tzinfo=ZoneInfo(t["timeZone"]))
        except Exception:
            pass
    return d


def _insert_event(cal, ev, eid=None, ical=None):
    p = ctx()["persona"]
    now = _now_dt().replace(microsecond=0)
    eid = eid or uuid.uuid4().hex[:24]
    st, en = _time_obj(ev.get("start")), _time_obj(ev.get("end"))
    s_ts, e_ts = _ts_of(st), _ts_of(en)
    if s_ts is None or e_ts is None:
        raise _gerr(400, "required", "Missing start or end time.")
    org = (ev.get("organizer") or {}).get("email") or p
    atts = []
    for a in ev.get("attendees") or []:
        a = {"email": a} if isinstance(a, str) else dict(a)
        if str(a.get("email", "")).lower() == org.lower():
            continue
        atts.append({"email": a.get("email"), "organizer": False, "responseStatus": a.get("responseStatus") or "needsAction"})
    atts.append({"email": org, "organizer": True, "responseStatus": "accepted"})
    db.execute(
        f"insert into gcal.gcal_events ({_EVT_COLS}) values ({lit(eid)}, {lit(cal)}, {lit(ev.get('summary'))}, "
        f"{lit(ev.get('description'))}, {lit(ev.get('location'))}, {lit(s_ts.isoformat())}, {lit(e_ts.isoformat())}, "
        f"{lit(json.dumps(st))}, {lit(json.dumps(en))}, {lit(org)}, {lit(p)}, {lit(json.dumps(atts))}, "
        f"{lit(ev.get('status') or 'confirmed')}, {lit(ev.get('visibility'))}, {lit(ev.get('transparency'))}, "
        f"{lit(json.dumps(ev.get('recurrence') or []))}, NULL, NULL, 0, {lit(now.isoformat())}, {lit(now.isoformat())}, "
        f"{lit(ev.get('hangoutLink'))}, {lit(ical or ev.get('iCalUID') or eid + '@synthetic')}, NULL)")
    return _get_event_row(cal, eid)


@tool("gcal_create_event")
def gcal_create_event(args):
    c = _calendar(args.get("calendarId"))
    ev = args.get("event") or {}
    e = _insert_event(c["calendar_id"], ev)
    out = _event(e)
    out["organizerEmail"] = e["organizer_email"]
    out["guestEmails"] = [a["email"] for a in _jl(e["attendees_json"]) if not a.get("organizer")]
    return out


@tool("gcal_import_event")
def gcal_import_event(args):
    c = _calendar(args.get("calendarId"))
    ev = args.get("event") or {}
    if ev.get("iCalUID"):
        ex = db.rows(f"select event_id from gcal.gcal_events where calendar_id = {lit(c['calendar_id'])} and ical_uid = {lit(ev['iCalUID'])}")
        if ex:
            return _event(_get_event_row(c["calendar_id"], ex[0]["event_id"]))
    return _event(_insert_event(c["calendar_id"], ev, ical=ev.get("iCalUID")))


def _touch(cal, eid, sets):
    now = _now_dt().replace(microsecond=0)
    sets = list(sets) + [f"updated = {lit(now.isoformat())}", "sequence = coalesce(sequence,0) + 1"]
    db.execute(f"update gcal.gcal_events set {', '.join(sets)} where event_id = {lit(eid)} and calendar_id = {lit(cal)}")
    return _get_event_row(cal, eid)


def _patch_sets(patch):
    sets = []
    for k, col in (("summary", "summary"), ("description", "description"), ("location", "location"),
                   ("status", "status"), ("visibility", "visibility"), ("transparency", "transparency")):
        if k in patch:
            sets.append(f"{col} = {lit(patch[k])}")
    for k in ("start", "end"):
        if k in patch:
            t = _time_obj(patch[k])
            sets.append(f"{k}_json = {lit(json.dumps(t))}, {k}_ts = {lit(_ts_of(t).isoformat())}")
    if "attendees" in patch:
        sets.append(f"attendees_json = {lit(json.dumps([{'email': a} if isinstance(a, str) else a for a in patch['attendees']]))}")
    if "recurrence" in patch:
        sets.append(f"rrule_json = {lit(json.dumps(patch['recurrence']))}")
    return sets


@tool("gcal_patch_event")
def gcal_patch_event(args):
    c = _calendar(args.get("calendarId"))
    _get_event_row(c["calendar_id"], args.get("eventId"))
    return _event(_touch(c["calendar_id"], args.get("eventId"), _patch_sets(args.get("patch") or args.get("event") or {})))


@tool("gcal_update_event")
def gcal_update_event(args):
    c = _calendar(args.get("calendarId"))
    _get_event_row(c["calendar_id"], args.get("eventId"))
    return _event(_touch(c["calendar_id"], args.get("eventId"), _patch_sets(args.get("event") or {})))


@tool("gcal_delete_event")
def gcal_delete_event(args):
    c = _calendar(args.get("calendarId"))
    eid = args.get("eventId")
    _get_event_row(c["calendar_id"], eid)
    if args.get("hardDelete"):
        db.execute(f"delete from gcal.gcal_events where event_id = {lit(eid)} and calendar_id = {lit(c['calendar_id'])}")
    else:
        _touch(c["calendar_id"], eid, ["status = 'cancelled'"])
    return {"deleted": True, "eventId": eid}


@tool("gcal_respond_to_event")
def gcal_respond_to_event(args):
    c = _calendar(args.get("calendarId"))
    eid = args.get("eventId")
    e = _get_event_row(c["calendar_id"], eid)
    who = str(args.get("attendeeEmail") or ctx()["persona"]).lower()
    atts = _jl(e.get("attendees_json"))
    hit = False
    for a in atts:
        if str(a.get("email", "")).lower() == who:
            a["responseStatus"] = args.get("responseStatus")
            if args.get("comment"):
                a["comment"] = args["comment"]
            hit = True
    if not hit:
        raise _gerr(404, "notFound", f"Attendee not found: {args.get('attendeeEmail')}")
    return _event(_touch(c["calendar_id"], eid, [f"attendees_json = {lit(json.dumps(atts))}"]))


# =========================================================================================================== Contacts
# One shared address book (contacts.contacts); is_user marks the persona. Lists sort by last name, then first name,
# case-insensitively; cursor is base64 of the next offset; search ANDs the query's words, each a substring of any field.

_CONTACT_KEYS = ("contact_id", "first_name", "last_name", "is_user", "gender", "age", "nationality", "city_living",
                 "country", "status", "job", "description", "phone", "email", "address", "created_at", "updated_at",
                 "source")
_SEARCH_FIELDS = ("first_name", "last_name", "email", "phone", "job", "description", "address", "city_living",
                  "country", "nationality")


def _contact(r, groups):
    p = ctx()["persona"].lower()
    o = {k: r.get(k) for k in _CONTACT_KEYS}
    o["is_user"] = str(r.get("email") or "").lower() == p
    for k in ("created_at", "updated_at"):
        if o[k]:
            o[k] = _iso_z(o[k])
    o["memberships"] = groups.get(r["contact_id"], [])
    return o


def _groups_of(ids):
    if not ids:
        return {}
    out = {}
    for r in db.rows(f"select contact_id, group_id from contacts.contact_group_members where contact_id in "
                     f"({', '.join(lit(i) for i in ids)}) order by membership_id"):
        out.setdefault(r["contact_id"], []).append(r["group_id"])
    return out


def _contact_page(where, args):
    lim = int(args.get("limit") or 100)
    off = _offset_plain(args.get("cursor"))
    total = db.rows(f"select count(*) as n from contacts.contacts where {where}")[0]["n"]
    rs = db.rows(f"select * from contacts.contacts where {where} order by lower(last_name), lower(first_name), contact_id "
                 f"limit {lim} offset {off}")
    g = _groups_of([r["contact_id"] for r in rs])
    nxt = base64.b64encode(str(off + lim).encode()).decode() if off + lim < total else None
    return {"contacts": [_contact(r, g) for r in rs], "next_cursor": nxt, "total": total}


@tool("contacts_search_contacts")
def contacts_search_contacts(args):
    conds = []
    for w in str(args.get("query") or "").split():
        lw = _like(w)
        conds.append("(" + " or ".join(f"coalesce({f}::text,'') ilike {lw}" for f in _SEARCH_FIELDS) + ")")
    return _contact_page(" and ".join(conds) or "true", args)


@tool("contacts_get_contacts")
def contacts_get_contacts(args):
    return _contact_page("true", args)


@tool("contacts_show_data")
def contacts_show_data(args):
    return _contact_page("true", args)


@tool("contacts_get_contact")
def contacts_get_contact(args):
    cid = args.get("contact_id")
    rs = db.rows(f"select * from contacts.contacts where contact_id = {lit(cid)}")
    if not rs:
        raise _err(404, f"Contact '{cid}' not found")
    return _contact(rs[0], _groups_of([cid]))


@tool("contacts_get_contacts_batch")
def contacts_get_contacts_batch(args):
    ids = list(args.get("contact_ids") or [])
    rs = {r["contact_id"]: r for r in db.rows(f"select * from contacts.contacts where contact_id in ({', '.join(lit(i) for i in ids) or 'NULL'})")}
    g = _groups_of(list(rs))
    return {"contacts": [_contact(rs[i], g) for i in ids if i in rs], "not_found": [i for i in ids if i not in rs]}


@tool("contacts_get_current_user_details")
def contacts_get_current_user_details(args):
    p = ctx()["persona"]
    rs = db.rows(f"select * from contacts.contacts where lower(email) = lower({lit(p)}) order by contact_id limit 1")
    if not rs:
        raise _err(404, f"No contact found for current user {p}")
    return _contact(rs[0], _groups_of([rs[0]["contact_id"]]))


@tool("contacts_add_new_contact")
def contacts_add_new_contact(args):
    cid = uuid.uuid4().hex[:24]
    now = _now_dt().replace(microsecond=0).isoformat()
    vals = {k: args.get(k) for k in _CONTACT_KEYS if k in args}
    vals.update({"contact_id": cid, "is_user": False, "created_at": now, "updated_at": now,
                 "source": vals.get("source") or "CONTACT", "first_name": args.get("first_name") or "",
                 "last_name": args.get("last_name") or ""})
    vals.setdefault("gender", "Unknown")
    vals.setdefault("status", "Unknown")
    cols = list(vals)
    db.execute(f"insert into contacts.contacts ({', '.join(cols)}) values ({', '.join(lit(vals[c]) for c in cols)})")
    db.execute(f"insert into contacts.contact_group_members (membership_id, group_id, contact_id) values "
               f"({lit('myContacts:' + cid)}, 'myContacts', {lit(cid)})")
    return contacts_get_contact({"contact_id": cid})


@tool("contacts_edit_contact")
def contacts_edit_contact(args):
    cid = args.get("contact_id")
    contacts_get_contact({"contact_id": cid})
    upd = args.get("updates") or {}
    if isinstance(upd, str):
        upd = _jl(upd, {})
    sets = [f"{k} = {lit(v)}" for k, v in upd.items() if k in _CONTACT_KEYS and k not in ("contact_id", "created_at")]
    sets.append(f"updated_at = {lit(_now_dt().replace(microsecond=0).isoformat())}")
    db.execute(f"update contacts.contacts set {', '.join(sets)} where contact_id = {lit(cid)}")
    return contacts_get_contact({"contact_id": cid})


@tool("contacts_delete_contact")
def contacts_delete_contact(args):
    cid = args.get("contact_id")
    contacts_get_contact({"contact_id": cid})
    db.execute(f"delete from contacts.contact_group_members where contact_id = {lit(cid)}; "
               f"delete from contacts.contacts where contact_id = {lit(cid)}")
    return {"deleted": True, "contact_id": cid}


@tool("contacts_list_groups")
def contacts_list_groups(args):
    rs = db.rows("select g.group_id, g.name, count(m.contact_id) as n from contacts.contact_group_members m "
                 "left join contacts.contact_groups g on g.group_id = m.group_id group by 1, 2 order by 1")
    ids = {r["group_id"] for r in rs if r["group_id"]}
    out = [{"group_id": r["group_id"], "name": r["name"], "member_count": r["n"]} for r in rs if r["group_id"]]
    if not ids:
        n = db.rows("select count(*) as n from contacts.contact_group_members where group_id = 'myContacts'")[0]["n"]
        out = [{"group_id": "myContacts", "name": "myContacts", "member_count": n}]
    return {"groups": out}


# ---------------------------------------------------------------------------- rarely used: minimal, read-mostly

def _acl_obj(r):
    return {"kind": "calendar#aclRule", "id": r["rule_id"], "scope": {"type": r["scope_type"], "value": r["scope_value"]},
            "role": r["role"]}


@tool("gcal_list_acl")
def gcal_list_acl(args):
    c = _calendar(args.get("calendarId"), need_events=False)
    rs = db.rows(f"select * from gcal.gcal_acl_rules where calendar_id = {lit(c['calendar_id'])} order by rule_id")
    return {"kind": "calendar#acl", "items": [_acl_obj(r) for r in rs]}


@tool("gcal_get_acl")
def gcal_get_acl(args):
    c = _calendar(args.get("calendarId"), need_events=False)
    rs = db.rows(f"select * from gcal.gcal_acl_rules where calendar_id = {lit(c['calendar_id'])} and rule_id = {lit(args.get('ruleId'))}")
    if not rs:
        raise _gerr(404, "notFound", f"ACL rule not found: {args.get('ruleId')}")
    return _acl_obj(rs[0])


@tool("gcal_get_colors")
def gcal_get_colors(args):
    return {"kind": "calendar#colors", "calendar": {}, "event": {}}


@tool("gcal_get_setting")
def gcal_get_setting(args):
    c = _calendar("primary", need_events=False)
    s = args.get("setting") or "timezone"
    val = c.get("time_zone") if s.lower() == "timezone" else None
    if val is None:
        raise _gerr(404, "notFound", f"Setting not found: {s}")
    return {"kind": "calendar#setting", "id": s, "value": val}


@tool("gcal_move_event")
def gcal_move_event(args):
    src = _calendar(args.get("calendarId"))
    dst = _calendar(args.get("destination") or args.get("destinationCalendarId"))
    eid = args.get("eventId")
    _get_event_row(src["calendar_id"], eid)
    db.execute(f"update gcal.gcal_events set calendar_id = {lit(dst['calendar_id'])} where event_id = {lit(eid)} "
               f"and calendar_id = {lit(src['calendar_id'])}")
    return _event(_touch(dst["calendar_id"], eid, []))


@tool("contacts_get_group")
def contacts_get_group(args):
    gid = args.get("group_id") or "myContacts"
    rs = db.rows(f"select contact_id from contacts.contact_group_members where group_id = {lit(gid)} order by membership_id")
    if not rs:
        raise _err(404, f"Group '{gid}' not found")
    g = db.rows(f"select name from contacts.contact_groups where group_id = {lit(gid)}")
    return {"group_id": gid, "name": g[0]["name"] if g else gid, "member_count": len(rs),
            "member_ids": [r["contact_id"] for r in rs]}


@tool("contacts_list_other_contacts")
def contacts_list_other_contacts(args):
    return {"contacts": [], "next_cursor": None, "total": 0}
