"""Gmail tools, fitted to the platform's saved calls. Ids are '<mailbox>/<Message-ID>'; bodies only in format=full."""
import base64
import json
import os
import random
import re
from datetime import datetime, timedelta, timezone

from .core import ToolError, lit, like_esc, new_hex

COLS = ("id, thread_id, user_email, label_ids_json, snippet, internal_date, size_estimate, subject, from_email, from_name, "
        "to_json, cc_json, bcc_json, reply_to_json, body_text, body_html, headers_json, attachments_meta_json, date, "
        "(floor(extract(epoch from date)) * 1000)::bigint AS date_ms")
DEFAULT_BOX_LABELS_HIDDEN = ("TRASH", "SPAM")
DEFAULT_META = ("Date", "Subject", "From", "To", "Cc")
PAGE_HASH = "6158235d"


def box(ctx, a):
    u = (a.get("user_email") or "").strip()
    return ctx.me_email if u in ("", "me", "@me") else u


def _b64(s):
    return base64.urlsafe_b64encode(s.encode("utf-8")).decode("ascii")


def _nbytes(s):
    return len((s or "").encode("utf-8"))


def _headers(r):
    try:
        return json.loads(r["headers_json"] or "[]")
    except ValueError:
        return []


def _atts(ctx, r):
    try:
        meta = json.loads(r["attachments_meta_json"] or "[]")
    except ValueError:
        meta = []
    if not meta:
        return []
    rows = ctx.q(f"SELECT id, message_id, filename, mime_type, size FROM gmail.gmail_attachments WHERE message_id = {lit(r['id'])}")
    by = {x["id"].rsplit("|", 1)[-1]: x for x in rows}
    out = []
    for m in meta:
        aid = m.get("attachment_id")
        x = by.get(aid, {})
        out.append({"id": aid, "filename": x.get("filename") or m.get("filename") or "",
                    "mime": x.get("mime_type") or m.get("content_type") or "application/octet-stream",
                    "size": x.get("size") or m.get("size") or 0})
    return out


def _payload(ctx, r, fmt, meta_headers=None):
    hs = _headers(r)
    if not any(h.get("name") == "Message-ID" for h in hs):  # 'Message-Id' alone gets one prepended (task 014, Metabase notice)
        hs = [{"name": "Message-ID", "value": r["id"].split("/", 1)[-1]}] + hs
    if fmt == "metadata":
        want = {h.lower() for h in (meta_headers or DEFAULT_META)}
        hs = [h for h in hs if h["name"].lower() in want]
    atts = _atts(ctx, r)
    body = r["body_text"] or ""
    html = r.get("body_html") or ""
    ctype = next((h["value"] for h in _headers(r) if h["name"].lower() == "content-type"), "")
    if atts:
        p = {"partId": "", "mimeType": "multipart/mixed", "filename": "", "headers": hs, "body": {"size": 0}}
        if fmt == "full":
            parts = [{"partId": "0", "mimeType": "text/plain", "filename": "", "headers": [],
                      "body": {"size": _nbytes(body), "data": _b64(body)}}]
            for i, a in enumerate(atts, 1):
                parts.append({"partId": str(i), "mimeType": a["mime"], "filename": a["filename"],
                              "headers": [{"name": "Content-Disposition", "value": f"attachment; filename=\"{a['filename']}\""}],
                              "body": {"size": a["size"], "attachmentId": a["id"]}})
            p["parts"] = parts
        return p
    if html and not body:
        p = {"partId": "0", "mimeType": "text/html", "filename": "", "headers": hs, "body": {"size": _nbytes(html)}}
        if fmt == "full":
            p["body"]["data"] = _b64(html)
        return p
    if html and body:
        p = {"partId": "", "mimeType": "multipart/alternative", "filename": "", "headers": hs, "body": {"size": 0}}
        if fmt == "full":
            p["parts"] = [{"partId": "0", "mimeType": "text/plain", "filename": "", "headers": [],
                           "body": {"size": _nbytes(body), "data": _b64(body)}},
                          {"partId": "1", "mimeType": "text/html", "filename": "", "headers": [],
                           "body": {"size": _nbytes(html), "data": _b64(html)}}]
        return p
    p = {"partId": "0", "mimeType": "text/plain", "filename": "", "headers": hs, "body": {"size": _nbytes(body)}}
    if fmt == "full":
        p["body"]["data"] = _b64(body)
    return p


def fmt_msg(ctx, r, fmt="full", meta_headers=None):
    m = {"id": r["id"], "threadId": r["thread_id"], "labelIds": json.loads(r["label_ids_json"] or "[]"),
         "snippet": r["snippet"] or "", "internalDate": str(r.get("date_ms") or r["internal_date"]), "sizeEstimate": r["size_estimate"]}
    if fmt in ("full", "metadata"):
        m["payload"] = _payload(ctx, r, fmt, meta_headers)
    return m


def _get(ctx, mb, mid):
    mid = mid.strip()
    cand = [mid if "/" in mid else f"{mb}/{mid}"]
    return ctx.q1(f"SELECT {COLS} FROM gmail.gmail_messages WHERE user_email = {lit(mb)} AND id IN ({','.join(lit(c) for c in cand)})")


def _fmt_arg(a, default="full"):
    f = (a.get("format") or default).lower()
    return f if f in ("full", "metadata", "minimal", "raw") else default


def get_message(ctx, a):
    mb = box(ctx, a)
    r = _get(ctx, mb, a.get("message_id") or a.get("id") or "")
    if not r:
        raise ToolError({"error": {"code": 404, "message": f"Message '{a.get('message_id')}' not found in {mb}"}})
    return fmt_msg(ctx, r, _fmt_arg(a), a.get("metadata_headers"))


def get_messages_batch(ctx, a):
    mb = box(ctx, a)
    ids = a.get("message_ids") or []
    fmt = _fmt_arg(a, "metadata")
    if fmt == "full" and len(ids) > 10:
        raise ToolError({"error": {"code": 400, "message": "format='full' is limited to 10 ids per batch (about 12 KB per "
                                   f"ingested message against the result cap); got {len(ids)}. Use format='metadata' or "
                                   "'minimal', or smaller batches"}})
    out, nf = [], []
    for i in ids:
        r = _get(ctx, mb, i)
        if r:
            out.append(fmt_msg(ctx, r, fmt, a.get("metadata_headers")))
        else:
            nf.append(i)
    return {"messages": out, "not_found": nf}


def get_thread(ctx, a):
    mb = box(ctx, a)
    tid = (a.get("thread_id") or "").strip()
    if "/" not in tid:
        tid = f"{mb}/{tid}"
    rows = ctx.q(f"SELECT {COLS} FROM gmail.gmail_messages WHERE user_email = {lit(mb)} AND thread_id = {lit(tid)} "
                 "ORDER BY internal_date ASC, id ASC")
    if not rows:
        raise ToolError({"error": {"code": 404, "message": f"Thread not found: {a.get('thread_id')}"}})
    fmt = _fmt_arg(a)
    off = int(a.get("offset") or 0)
    lim = int(a.get("limit") or 0) or len(rows)
    sel = rows[off:off + lim]
    return {"id": tid, "snippet": rows[-1]["snippet"] or "",
            "messages": [fmt_msg(ctx, r, fmt, a.get("metadata_headers")) for r in sel]}


# ---------------------------------------------------------------- search
def _date(v, end=False):
    v = v.strip().replace("-", "/")
    if re.fullmatch(r"\d+", v):
        return int(v) * 1000
    y, m, d = (int(x) for x in v.split("/")[:3])
    from zoneinfo import ZoneInfo
    dt = datetime(y, m, d, tzinfo=ZoneInfo("America/Los_Angeles"))  # the mailbox's day: after:2025/01/01 skips 02:40Z (task 014)
    return int(dt.timestamp() * 1000)


def _word_rx(w):
    """subject: terms match whole words (subject:sunset misses 'Sunsetting'; task 014 run_3 #80)."""
    return r"(^|[^[:alnum:]_])" + re.sub(r"([\\.^$|?*+()\[\]{}])", r"\\\1", w) + r"($|[^[:alnum:]_])"


def _txt(col_expr, v):
    return f"({col_expr}) ILIKE {lit('%' + like_esc(v) + '%')} ESCAPE '\\'"


FROM_EXPR = "coalesce(from_email,'') || ' ' || coalesce(from_name,'')"


def _from_sql(v):
    """The platform's from: is (from_email ILIKE x OR from_name ILIKE x) with SQL NULLs kept, so a negated from: also drops
    every mail with no sender name (task 014: -from:<anything> drops the 262 nameless Crashlytics/SES mails; run_3 #22,
    run_5 #25), while from:notifications.google.com finds none (run_3 #76)."""
    e = lit('%' + like_esc(v) + '%')
    return f"(from_email ILIKE {e} ESCAPE '\\' OR from_name ILIKE {e} ESCAPE '\\')"
FULLTEXT = "coalesce(subject,'') || ' ' || coalesce(body_text,'') || ' ' || coalesce(from_name,'') || ' ' || coalesce(from_email,'') || ' ' || coalesce(to_json,'') || ' ' || coalesce(cc_json,'')"


OPS = {"from", "to", "cc", "bcc", "subject", "after", "before", "newer", "older", "newer_than", "older_than", "in", "label",
       "is", "has", "filename", "category", "rfc822msgid", "deliveredto", "list"}


def _free(v):
    return FREE(v)


def _free_fts(v):
    pat = "\\m" + re.sub(r"([.^$*+?()\[\]{}|\\])", r"\\\1", v) + "\\M"
    return (f"(body_text_fts @@ plainto_tsquery('english', {lit(v)}) OR coalesce(subject,'') ~* {lit(pat)} OR "
            + (f"coalesce(body_text,'') ~* {lit(pat)} OR " if " " not in v else "") +
            f"(coalesce(from_email,'') || ' ' || coalesce(from_name,'') || ' ' || coalesce(to_json,'') || ' ' || "
            f"coalesce(cc_json,'')) ILIKE {lit('%' + like_esc(v) + '%')})")


FREE = _free_fts


def _atom(ctx, tok, negated=False):
    neg = tok.startswith("-") and len(tok) > 1
    if neg:
        tok = tok[1:]
    m = re.match(r"([a-zA-Z0-9_]+):(.*)", tok)
    sql = None
    if m and m.group(2).startswith("(") and m.group(2).endswith(")") and m.group(1).lower() in OPS:
        inner = [x for x in re.findall(r'"[^"]*"|\S+', m.group(2)[1:-1]) if x.upper() not in ("OR", "AND")]
        joiner = " OR " if " OR " in m.group(2) else " AND "
        sql = "(" + joiner.join(_atom(ctx, f"{m.group(1)}:{x}", negated=neg or negated) for x in inner) + ")" if inner else "TRUE"
        return f"NOT ({sql})" if neg else sql
    if m and m.group(1).lower() in OPS:
        k, v = m.group(1).lower(), m.group(2).strip().strip('"')
        if v.lower() == "me" and k in ("from", "to", "cc", "bcc"):
            v = ctx.me_email
        if k == "from":
            sql = _from_sql(v)
        elif k in ("to", "cc", "bcc"):
            col = {"to": "coalesce(to_json,'') || coalesce(cc_json,'') || coalesce(bcc_json,'')", "cc": "coalesce(cc_json,'')",
                   "bcc": "coalesce(bcc_json,'')"}[k]
            sql = _txt(col, v)
        elif k == "subject":
            sql = " AND ".join(f"coalesce(subject,'') ~* {lit(_word_rx(w))}" for w in v.split()) or "TRUE"
        elif k in ("after", "newer"):
            sql = f"internal_date >= {_date(v)}"
        elif k in ("before", "older"):
            sql = f"internal_date < {_date(v)}"
        elif k in ("newer_than", "older_than"):
            n, u = int(re.match(r"(\d+)", v).group(1)), v[-1]
            days = {"d": 1, "w": 7, "m": 30, "y": 365}.get(u, 1) * n
            cut = int((ctx.now() - timedelta(days=days)).timestamp() * 1000)
            sql = f"internal_date {'>=' if k == 'newer_than' else '<'} {cut}"
        elif k == "in" or k == "label":
            lab = {"sent": "SENT", "inbox": "INBOX", "trash": "TRASH", "spam": "SPAM", "drafts": "DRAFT", "draft": "DRAFT",
                   "starred": "STARRED", "important": "IMPORTANT", "unread": "UNREAD"}.get(v.lower(), v)
            if v.lower() in ("anywhere", "all"):
                sql = "TRUE"
            else:
                sql = f"label_ids_json LIKE {lit('%' + chr(34) + lab + chr(34) + '%')}"
        elif k == "is":
            lab = {"unread": "UNREAD", "starred": "STARRED", "important": "IMPORTANT"}.get(v.lower())
            if v.lower() == "read":
                sql = "label_ids_json NOT LIKE '%\"UNREAD\"%'"
            elif lab:
                sql = f"label_ids_json LIKE {lit('%' + chr(34) + lab + chr(34) + '%')}"
        elif k == "has" and v.lower() == "attachment":
            sql = "coalesce(attachments_meta_json,'[]') <> '[]'"
        elif k == "filename":
            sql = _txt("coalesce(attachments_meta_json,'')", v)
        elif k == "category":
            sql = f"label_ids_json LIKE {lit('%CATEGORY_' + v.upper() + '%')}"
        elif k == "rfc822msgid":
            sql = _txt("id", v)
        elif k == "deliveredto":
            sql = _txt("coalesce(headers_json,'')", v)
        elif k == "list":
            sql = _txt("coalesce(headers_json,'')", v)
    if sql is None:
        v = tok.strip('"')
        sql = _free(v) if v else "TRUE"
    return f"NOT ({sql})" if neg else sql


def parse_query(ctx, q):
    toks = re.findall(r'-?[a-zA-Z0-9_]+:"[^"]*"|-?[a-zA-Z0-9_]+:\([^)]*\)|-?"[^"]*"|\(|\)|\{|\}|[^\s(){}]+', q or "")
    parts, pending_or = [], False
    groups = []
    i = 0
    out = []
    while i < len(toks):
        t = toks[i]
        if t in ("(", ")", "{", "}"):
            out.append(t)
        elif t == "OR":
            out.append("OR")
        else:
            out.append(_atom(ctx, t))
        i += 1
    # assemble: implicit AND, explicit OR binds tighter between neighbours, braces mean OR inside
    sql, stack, cur, ops = [], [], [], []
    def flush(lst, brace=False):
        res, j = [], 0
        while j < len(lst):
            x = lst[j]
            if j + 2 < len(lst) and lst[j + 1] == "OR":
                grp = [x]
                while j + 2 < len(lst) and lst[j + 1] == "OR":
                    grp.append(lst[j + 2]); j += 2
                res.append("(" + " OR ".join(grp) + ")")
            elif x != "OR":
                res.append(x)
            j += 1
        if not res:
            return "TRUE"
        return "(" + (" OR " if brace else " AND ").join(res) + ")"
    for t in out:
        if t in ("(", "{"):
            stack.append((cur, t)); cur = []
        elif t in (")", "}") and stack:
            inner = flush(cur, brace=(t == "}"))
            cur, _ = stack.pop()
            cur.append(inner)
        else:
            cur.append(t)
    while stack:
        inner = flush(cur)
        cur, _ = stack.pop()
        cur.append(inner)
    where = flush(cur)
    q_low = (q or "").lower()
    if "in:trash" not in q_low and "in:spam" not in q_low and "in:anywhere" not in q_low:
        where += " AND label_ids_json NOT LIKE '%\"TRASH\"%' AND label_ids_json NOT LIKE '%\"SPAM\"%'"
    return where


def _dec_page(t):
    if not t:
        return 0
    try:
        return int(base64.b64decode(str(t).encode() + b"==").decode().split(":")[1])
    except Exception:
        try:
            return int(t)
        except ValueError:
            return 0


def search_messages(ctx, a, threads=False):
    mb = box(ctx, a)
    lim = int(a.get("max_results") or a.get("maxResults") or 100)
    lim = max(1, min(lim, 500))
    off = _dec_page(a.get("page_token") or a.get("pageToken"))
    where = parse_query(ctx, a.get("query") or a.get("q") or "")
    if a.get("label_ids"):
        for lab in a["label_ids"]:
            where += f" AND label_ids_json LIKE {lit('%' + chr(34) + lab + chr(34) + '%')}"
    base = f"FROM gmail.gmail_messages WHERE user_email = {lit(mb)} AND {where}"
    tot = ctx.q1(f"SELECT count(*) AS n {base}")["n"]
    rows = ctx.q(f"SELECT id, thread_id {base} ORDER BY internal_date DESC, id DESC OFFSET {off} LIMIT {lim}")
    nxt = base64.b64encode(f"gmail:{off + lim}:{PAGE_HASH}".encode()).decode() if off + lim < tot else None
    return {"messages": [{"id": r["id"], "threadId": r["thread_id"]} for r in rows], "resultSizeEstimate": tot,
            "nextPageToken": nxt}


def list_messages(ctx, a):
    a = dict(a)
    q = a.get("query") or a.get("q") or ""
    if a.get("include_spam_trash"):
        q += " in:anywhere"
    a["query"] = q
    return search_messages(ctx, a)


def list_threads(ctx, a):
    r = search_messages(ctx, a)
    seen, ids = set(), []
    for m in r["messages"]:
        if m["threadId"] not in seen:
            seen.add(m["threadId"])
            ids.append(m["threadId"])
    info = {x["thread_id"]: x for x in ctx.q(
        "SELECT m.thread_id, count(*) AS n, (array_agg(m.snippet ORDER BY m.internal_date DESC, m.id DESC))[1] AS last_snip, "
        "(array_agg(m.snippet ORDER BY m.internal_date ASC, m.id ASC))[1] AS first_snip, max(t.snippet) AS t_snip "
        "FROM gmail.gmail_messages m LEFT JOIN gmail.gmail_threads t ON t.id = m.thread_id "
        f"WHERE m.user_email = {lit(box(ctx, a))} AND m.thread_id IN ({','.join(lit(t) for t in ids) or 'NULL'}) GROUP BY m.thread_id")}
    th = [{"id": t, "snippet": THREAD_SNIPPET(info.get(t, {})), "messageCount": int(info.get(t, {}).get("n") or 0),
           "historyId": None} for t in ids]
    return {"threads": th, "nextPageToken": r["nextPageToken"], "resultSizeEstimate": len(th)}


def THREAD_SNIPPET(x):
    """A thread's snippet is its newest message's (336 of 336 threads in task 015's saved calls)."""
    return x.get("last_snip") or ""


def list_users(ctx, a):
    r = ctx.q1(f"SELECT email_address, messages_total, threads_total FROM gmail.gmail_users WHERE email_address = {lit(ctx.me_email)}")
    return {"users": [{"emailAddress": r["email_address"], "messagesTotal": r["messages_total"],
                       "threadsTotal": r["threads_total"]}] if r else []}


def get_profile(ctx, a):
    mb = box(ctx, a)
    r = ctx.q1(f"SELECT * FROM gmail.gmail_users WHERE email_address = {lit(mb)}")
    if not r:
        raise ToolError({"error": {"code": 404, "message": "user not found"}})
    return {"emailAddress": r["email_address"], "messagesTotal": r["messages_total"], "threadsTotal": r["threads_total"],
            "historyId": r["history_id"]}


def list_labels(ctx, a):
    mb = box(ctx, a)
    rows = ctx.q("SELECT l.id, l.name, l.type, l.message_list_visibility, l.label_list_visibility, u.messages_total, "
                 "u.messages_unread, u.threads_total, u.threads_unread FROM gmail.gmail_labels l LEFT JOIN "
                 f"gmail.gmail_label_user_counters u ON u.label_id = l.id AND u.user_email = {lit(mb)} "
                 "WHERE (l.type = 'system' AND l.id NOT IN ('CHAT', 'ARCHIVED')) OR u.label_id IS NOT NULL ORDER BY l.name")
    return {"labels": [{"id": r["id"], "name": r["name"], "type": r["type"],
                        "messageListVisibility": r["message_list_visibility"],
                        "labelListVisibility": r["label_list_visibility"], "messagesTotal": r["messages_total"] or 0,
                        "messagesUnread": r["messages_unread"] or 0, "threadsTotal": r["threads_total"] or 0,
                        "threadsUnread": r["threads_unread"] or 0} for r in rows]}


def get_label(ctx, a):
    lid = a.get("label_id") or a.get("id")
    r = ctx.q1(f"SELECT * FROM gmail.gmail_labels WHERE id = {lit(lid)} OR name = {lit(lid)}")
    if not r:
        raise ToolError({"error": {"code": 404, "message": "label not found"}})
    u = ctx.q1(f"SELECT * FROM gmail.gmail_label_user_counters WHERE label_id = {lit(r['id'])} AND user_email = {lit(box(ctx, a))}") or {}
    return {"id": r["id"], "name": r["name"], "type": r["type"], "messageListVisibility": r["message_list_visibility"],
            "labelListVisibility": r["label_list_visibility"], "messagesTotal": u.get("messages_total", 0),
            "messagesUnread": u.get("messages_unread", 0), "threadsTotal": u.get("threads_total", 0),
            "threadsUnread": u.get("threads_unread", 0)}


def get_attachment(ctx, a):
    mb = box(ctx, a)
    r = _get(ctx, mb, a.get("message_id") or "")
    if not r:
        raise ToolError({"error": {"code": 404, "message": "Message not found"}})
    aid = str(a.get("attachment_id") or "")
    x = ctx.q1(f"SELECT id, filename, mime_type, size, data_b64 FROM gmail.gmail_attachments WHERE message_id = {lit(r['id'])} "
               f"AND (id = {lit(aid)} OR id = {lit(r['id'] + '|' + aid)})")
    if not x:
        raise ToolError({"error": {"code": 404, "message": "Attachment not found"}})
    meta = next((m for m in json.loads(r["attachments_meta_json"] or "[]") if m.get("attachment_id") == aid), {})
    obs = _observed_attachments().get(f"{r['id']}|{aid}", {})
    data = x["data_b64"] or obs.get("data") or ""
    rel = obs.get("rel_path") or meta.get("rel_path") or f"attachments/{mb}/{r['thread_id'].split('/', 1)[-1]}/{x['filename']}"
    sb = ctx.cfg.get("sandbox")
    if sb:
        absp = os.path.join(sb, rel)
        if data and not os.path.exists(absp):
            os.makedirs(os.path.dirname(absp), exist_ok=True)
            with open(absp, "wb") as f:
                f.write(base64.b64decode(data + "=" * (-len(data) % 4)))
    else:
        absp = "/data/root/" + rel
    size = obs.get("size") if obs.get("size") is not None else x["size"]
    return {"attachmentId": aid, "filename": x["filename"], "mimeType": x["mime_type"], "size": size, "rel_path": rel,
            "abs_path": absp, "data": data, "data_b64": data}


_OBS = None


def _observed_attachments():
    """Attachment bytes the platform returned in saved runs (the universe dump carries none): message id|attachment id."""
    global _OBS
    if _OBS is None:
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "attachments_observed.json")
        _OBS = json.load(open(p)) if os.path.exists(p) else {}
    return _OBS


# ---------------------------------------------------------------- writes
def _date_hdr(d):
    return d.strftime("%a, ") + str(d.day) + d.strftime(" %b %Y %H:%M:%S +0000")


def _addr(s):
    m = re.search(r"<([^>]+)>", s or "")
    return (m.group(1) if m else (s or "")).strip()


def _store_sent(ctx, mb, tid, to, cc, bcc, subject, body, extra_headers):
    now = ctx.now()
    hexid = new_hex()
    msgid = f"<{hexid}@mail.gmail.com>"
    mid = f"{mb}/{msgid}"
    hs = [{"name": "Message-ID", "value": msgid}, {"name": "From", "value": mb}, {"name": "To", "value": ", ".join(to)},
          {"name": "Subject", "value": subject}, {"name": "Date", "value": _date_hdr(now)}]
    if cc:
        hs.append({"name": "Cc", "value": ", ".join(cc)})
    if bcc:
        hs.append({"name": "Bcc", "value": ", ".join(bcc)})
    hs += extra_headers
    idate = int(now.timestamp()) * 1000
    snippet = body[:200]
    if not ctx.q1(f"SELECT 1 AS x FROM gmail.gmail_threads WHERE id = {lit(tid)}"):
        ctx.ex(f"INSERT INTO gmail.gmail_threads (id, user_email, snippet) VALUES ({lit(tid)}, {lit(mb)}, {lit(snippet[:100])})")
    ctx.ex("INSERT INTO gmail.gmail_messages (id, thread_id, user_email, label_ids_json, snippet, internal_date, date, "
           "size_estimate, subject, from_email, from_name, to_json, cc_json, bcc_json, body_text, headers_json, "
           "attachments_meta_json) VALUES "
           f"({lit(mid)}, {lit(tid)}, {lit(mb)}, '[\"SENT\"]', {lit(snippet)}, {idate}, to_timestamp({idate // 1000}), "
           f"{len(body)}, {lit(subject)}, {lit(mb)}, NULL, {lit(json.dumps(to))}, {lit(json.dumps(cc or []))}, "
           f"{lit(json.dumps(bcc or []))}, {lit(body)}, {lit(json.dumps(hs))}, '[]')")
    out = {"id": mid, "threadId": tid, "labelIds": ["SENT"], "snippet": snippet, "internalDate": str(idate),
           "sizeEstimate": len(body) + 18,
           "payload": {"partId": "0", "mimeType": "text/plain", "filename": "", "headers": hs,
                       "body": {"size": _nbytes(body), "data": _b64(body)}},
           "senderEmail": mb, "recipientEmails": list(to) + list(cc or []) + list(bcc or [])}
    return out


def reply_to_message(ctx, a):
    mb = box(ctx, a)
    r = _get(ctx, mb, a.get("message_id") or "")
    if not r:
        raise ToolError({"error": {"code": 404, "message": f"Message not found: {a.get('message_id')}"}})
    hs = {h["name"].lower(): h["value"] for h in _headers(r)}
    sender = r["from_email"] or _addr(hs.get("from", ""))
    to = [sender]
    cc = []
    if a.get("reply_all"):  # the original To stay in To, the original Cc in Cc (12 saved L1_005 results)
        for col, dest in (("to_json", to), ("cc_json", cc)):
            for x in json.loads(r[col] or "[]"):
                e = _addr(x) if isinstance(x, str) else _addr(x.get("email", ""))
                if e and e.lower() != mb.lower() and e not in to and e not in cc:
                    dest.append(e)
    subj = r["subject"] or ""
    if not subj.lower().startswith("re:"):
        subj = "Re: " + subj
    orig = r["id"].split("/", 1)[1]
    refs = (hs.get("references", "") + " " + orig).strip() if hs.get("references") else orig
    extra = [{"name": "In-Reply-To", "value": orig}, {"name": "References", "value": refs}]
    return _store_sent(ctx, mb, r["thread_id"], to, cc, [], subj, a.get("body") or "", extra)


def send_message(ctx, a):
    mb = box(ctx, a)
    to = a.get("to") or []
    to = to if isinstance(to, list) else [to]
    cc = a.get("cc") or []
    bcc = a.get("bcc") or []
    tid = a.get("thread_id")
    if tid:
        tid = tid if "/" in tid else f"{mb}/{tid}"
    else:
        tid = f"{mb}/{random.randint(10**18, 9 * 10**18)}"
    return _store_sent(ctx, mb, tid, to, cc, bcc, a.get("subject") or "", a.get("body") or "", [])


def modify_labels(ctx, a, ids=None):
    mb = box(ctx, a)
    out = []
    for mid in ids or [a.get("message_id")]:
        r = _get(ctx, mb, mid or "")
        if not r:
            raise ToolError({"error": {"code": 404, "message": f"Message '{mid}' not found in {mb}"}})
        labs = json.loads(r["label_ids_json"] or "[]")
        labs = [x for x in labs if x not in (a.get("remove_label_ids") or [])]
        labs += [x for x in (a.get("add_label_ids") or []) if x not in labs]
        ctx.ex(f"UPDATE gmail.gmail_messages SET label_ids_json = {lit(json.dumps(labs))} WHERE id = {lit(r['id'])}")
        out.append({"id": r["id"], "threadId": r["thread_id"], "labelIds": labs})
    return out[0] if ids is None else {"messages": out}


def batch_modify_labels(ctx, a):
    return modify_labels(ctx, a, ids=a.get("message_ids") or [])


def create_draft(ctx, a):
    mb = box(ctx, a)
    to = a.get("to") or []
    tid = a.get("thread_id")
    tid = (tid if "/" in tid else f"{mb}/{tid}") if tid else f"{mb}/{random.randint(10**18, 9 * 10**18)}"
    m = _store_sent(ctx, mb, tid, to if isinstance(to, list) else [to], a.get("cc") or [], a.get("bcc") or [],
                    a.get("subject") or "", a.get("body") or "", [])
    ctx.ex(f"UPDATE gmail.gmail_messages SET label_ids_json = '[\"DRAFT\"]' WHERE id = {lit(m['id'])}")
    m["labelIds"] = ["DRAFT"]
    return {"id": "r" + str(abs(hash(m["id"])) % 10**19), "message": m}


TOOLS = {
    "gmail_modify_message_labels": modify_labels,
    "gmail_batch_modify_message_labels": batch_modify_labels,
    "gmail_create_draft": create_draft,
    "gmail_search_messages": search_messages,
    "gmail_list_messages": list_messages,
    "gmail_list_threads": list_threads,
    "gmail_get_message": get_message,
    "gmail_get_messages_batch": get_messages_batch,
    "gmail_get_thread": get_thread,
    "gmail_list_users": list_users,
    "gmail_get_profile": get_profile,
    "gmail_list_labels": list_labels,
    "gmail_get_label": get_label,
    "gmail_get_attachment": get_attachment,
    "gmail_reply_to_message": reply_to_message,
    "gmail_send_message": send_message,
}
