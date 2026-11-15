"""Slack tools for the local hg MCP server (search first; the rest follow the recorded platform outputs)."""
import calendar, json, os, re, time

import db
from registry import ToolError, ctx, tool

MON = {m.lower(): i for i, m in enumerate(calendar.month_name) if m}
MON.update({m.lower(): i for i, m in enumerate(calendar.month_abbr) if m})
VAR = os.environ.get("HG_SLACK_VARIANT", "")


def _me():
    c = ctx()
    key = ("me", c["db"], c["persona"])
    if key not in _CACHE:
        r = db.rows(f"select id from slack.slack_users where email = {db.lit(c['persona'])}")
        _CACHE[key] = r[0]["id"] if r else None
    return _CACHE[key]


_CACHE = {}


def _user_id(v):
    v = v.strip().strip("<>").lstrip("@")
    if re.match(r"^(U|W|EMPLOYEE_)[A-Z0-9_]+$", v):
        return v
    r = db.rows(f"select id from slack.slack_users where lower(coalesce(email,'')) = lower({db.lit(v)}) or lower(name) = lower({db.lit(v)}) or lower(display_name) = lower({db.lit(v)})"
                f" or lower(real_name) = lower({db.lit(v)}) or lower(split_part(email,'@',1)) = lower({db.lit(v)}) limit 1")
    return r[0]["id"] if r else v


def _chan_cond(v):
    v = v.strip().strip("<>").lstrip("#")
    if "|" in v:
        v = v.split("|")[0]
    if re.match(r"^[CDG][A-Z0-9]{6,}$", v):
        return f"m.channel_id = {db.lit(v)}"
    return f"lower(c.name) = lower({db.lit(v)})"


def _day(v):
    v = v.replace("/", "-").strip()
    if re.match(r"^\d{4}-\d{2}-\d{2}", v):
        return v[:10]
    return None


LOC = "(to_timestamp(m.ts::numeric) at time zone 'UTC')"


def _during(v):
    v2 = v.lower().strip()
    if v2 in MON:
        return f"extract(month from {LOC}) = {MON[v2]} and extract(year from {LOC}) = 2025"
    if re.match(r"^\d{4}-\d{2}$", v2):
        return f"to_char({LOC}, 'YYYY-MM') = {db.lit(v2)}"
    if re.match(r"^\d{4}$", v2):
        return f"extract(year from {LOC}) = {int(v2)}"
    if _day(v2):
        return f"{LOC}::date = {db.lit(_day(v2))}::date"
    return None


def _bound(op, v):
    s = str(v).strip()
    if re.match(r"^\d+(\.\d+)?$", s):
        return f"m.ts::numeric {op} {float(s)}"
    d = _day(s)
    if d:
        return f"{LOC}::date {op} {db.lit(d)}::date"
    return None


SEARCH_DOC = "coalesce(m.text, '')"


def _term_cond(t, quoted=False):
    t = t.strip()
    if not t:
        return None
    pat = "%" + t.replace("%", "").replace("_", "\\_") + "%"
    like = f"{SEARCH_DOC} ilike {db.lit(pat)}"
    if quoted:
        return like
    words = re.findall(r"[\w']+", t)
    if not words or re.search(r"[^\w'-]", t):
        return like
    mode = VAR or "ilike_or_fts"
    if mode == "ilike":
        return like
    wbpat = "\\m" + re.escape(t)
    wb = f"{SEARCH_DOC} ~* {db.lit(wbpat)}"
    tsq = " & ".join(w.replace("'", "") for w in words)
    fts = f"to_tsvector('english', {SEARCH_DOC}) @@ to_tsquery('english', {db.lit(tsq)})"
    if mode == "wb_or_fts":
        return f"({wb} or {fts})"
    if mode == "fts":
        return fts
    return f"({like} or {fts})"


def parse_query(q):
    f = {"terms": [], "neg_terms": [], "in": [], "neg_in": [], "from": [], "neg_from": [], "after": [], "before": [],
         "on": [], "during": [], "is": [], "has": [], "to": [], "with": []}
    for tok in re.findall(r'-?"[^"]*"|\S+', q or ""):
        m = re.match(r'^(-?)(after|before|on|during|in|from|to|is|has|with):(.+)$', tok, re.I)
        if m:
            neg, k, v = m.groups()
            k = k.lower()
            if neg and k in ("in", "from"):
                f["neg_" + k].append(v)
            elif not neg:
                f[k].append(v)
            continue
        if tok.startswith("-") and len(tok) > 1:
            f["neg_terms"].append(tok[1:].strip('"'))
        else:
            f["terms"].append(("Q:" + tok.strip('"')) if tok.startswith('"') else tok)
    # quoted phrases stay whole; bare words are separate terms
    return f


def _scope():
    me = _me()
    return (f"((c.members_json like {db.lit('%' + me + '%')}) or (not c.is_private and not c.is_im and not c.is_mpim))"
            if me else "true")


def search_sql(args, extra_where=()):
    f = parse_query(args.get("query", ""))
    w = [_scope()] + list(extra_where)
    for v in f["after"]:
        b = _bound(">", v)
        b and w.append(b)
    for v in f["before"]:
        b = _bound("<", v)
        b and w.append(b)
    for v in f["on"]:
        d = _day(v)
        d and w.append(f"{LOC}::date = {db.lit(d)}::date")
    for v in f["during"]:
        d = _during(v)
        d and w.append(d)
    for k, op in (("after", ">"), ("before", "<")):
        if args.get(k) not in (None, ""):
            b = _bound(op, args[k])
            b and w.append(b)
    for k in ("filter_date_during", "during"):
        if args.get(k):
            d = _during(str(args[k]).replace(" 2025", "").strip()) or _during(str(args[k]))
            d and w.append(d)
    for k in ("filter_date_on", "on_date", "on"):
        if args.get(k) and _day(str(args[k])):
            w.append(f"{LOC}::date = {db.lit(_day(str(args[k])))}::date")
    if f["in"]:
        w.append("(" + " or ".join(_chan_cond(v) for v in f["in"]) + ")")
    for v in f["neg_in"]:
        w.append("not (" + _chan_cond(v) + ")")
    if f["from"]:
        w.append("(" + " or ".join(f"m.user_id = {db.lit(_user_id(v))}" for v in f["from"]) + ")")
    for v in f["neg_from"]:
        w.append(f"coalesce(m.user_id,'') <> {db.lit(_user_id(v))}")
    for v in f["is"]:
        v = v.lower()
        if v == "thread":
            w.append("(m.thread_parent_id is not null or m.reply_count > 0)")
    for v in f["has"]:
        v = v.lower()
        if v in ("file", "files", "attachment"):
            w.append("m.files_json not in ('[]', '')")
        elif v == "link":
            w.append("m.text like '%<http%'")
    ct = args.get("channel_types")
    if ct:
        parts = []
        cts = [x.strip() for x in str(ct).split(",")]
        if "im" in cts:
            parts.append("c.is_im")
        if "mpim" in cts:
            parts.append("c.is_mpim")
        if "public_channel" in cts:
            parts.append("(not c.is_private and not c.is_im and not c.is_mpim)")
        if "private_channel" in cts:
            parts.append("(c.is_private and not c.is_im and not c.is_mpim)")
        if parts:
            w.append("(" + " or ".join(parts) + ")")
            w.append("c.name not like 'FC:%'")
    if not args.get("include_bots"):
        pass
    for t in f["terms"]:
        tc = _term_cond(t[2:], True) if t.startswith("Q:") else _term_cond(t)
        tc and w.append(tc)
    for t in f["neg_terms"]:
        tc = _term_cond(t)
        tc and w.append(f"not {tc}")
    order = "asc" if str(args.get("sort_dir", "")).lower() == "asc" else "desc"
    return (" from slack.slack_messages m join slack.slack_channels c on c.id = m.channel_id where "
            + " and ".join(w)), order


def concise(m):
    o = {"ts": m["ts"], "type": "message", "text": m["text"], "channel": m["channel_id"], "user": m["user_id"]}
    if m.get("thread_ts"):
        o["thread_ts"] = m["thread_ts"]
    return o


MSG_COLS = ("m.ts, m.text, m.channel_id, m.user_id, m.reply_count, m.files_json,"
            " (select p.ts from slack.slack_messages p where p.id = m.thread_parent_id) as parent_ts")


def _msgs(sql_from, order, limit, offset):
    r = db.rows(f"select {MSG_COLS}, count(*) over () as total {sql_from} order by m.ts::numeric {order} limit {limit} offset {offset}")
    total = r[0]["total"] if r else db.rows(f"select count(*) as n {sql_from}")[0]["n"]
    for x in r:
        x["thread_ts"] = x["parent_ts"] or (x["ts"] if (x.get("reply_count") or 0) > 0 else None)
    return r, total


@tool("slack_search_public_and_private")
def slack_search_public_and_private(args):
    limit = int(args.get("limit") or 20)
    offset = int(args.get("cursor") or 0) if str(args.get("cursor") or "").isdigit() else 0
    sql_from, order = search_sql(args)
    r, total = _msgs(sql_from, order, limit, offset)
    more = offset + len(r) < total
    return {"ok": True, "messages": [concise(x) for x in r], "has_more": more, "total_count": total,
            "response_metadata": {"next_cursor": str(offset + len(r)) if more else ""}}


# ---------------------------------------------------------------- reads beyond search
import base64, hashlib

FILE_KEYS = ("created", "filetype", "id", "is_public", "mimetype", "name", "permalink", "size", "timestamp", "title",
             "url_private", "user")
ROW_COLS = ("m.id, m.ts, m.text, m.channel_id, m.user_id, m.subtype, m.reply_count, m.reply_users_count, m.latest_reply,"
            " m.files_json, m.reactions_json, m.attachments_json, m.thread_parent_id, m.edited_ts, m.edited_user, m.bot_id,"
            " m.client_msg_id, m.permalink, m.metadata_json,"
            " (select p.ts from slack.slack_messages p where p.id = m.thread_parent_id) as parent_ts,"
            " c.name as c_name, c.is_private as c_private, c.is_im as c_im, c.is_mpim as c_mpim,"
            " u.name as u_name, u.real_name as u_real, u.display_name as u_disp, u.email as u_email")
JOINS = (" from slack.slack_messages m join slack.slack_channels c on c.id = m.channel_id"
         " left join slack.slack_users u on u.id = m.user_id")


def _j(s, default):
    try:
        return json.loads(s) if s not in (None, "") else default
    except Exception:
        return default


def _iso(ts):
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(float(ts)))


def _thread_ts(r):
    if r.get("parent_ts"):
        return r["parent_ts"]
    if (r.get("reply_count") or 0) > 0:
        return r["ts"]
    return None


def _permalink(r):
    base = f"https://harmonygamesgroup.slack.com/archives/{r['channel_id']}/p{r['ts'].replace('.', '')}"
    tt = _thread_ts(r)
    return base + (f"?thread_ts={tt}&cid={r['channel_id']}" if tt else "")


def msg_out(r, detailed):
    o = {"ts": r["ts"], "type": "message", "text": r["text"], "channel": r["channel_id"], "user": r["user_id"]}
    tt = _thread_ts(r)
    if tt:
        o["thread_ts"] = tt
    if r.get("subtype"):
        o["subtype"] = r["subtype"]
    if not detailed:
        return o
    if (r.get("reply_count") or 0) > 0 and not r.get("parent_ts"):
        o["reply_count"] = r["reply_count"]
        o["reply_users_count"] = r.get("reply_users_count") or 0
        o["latest_reply"] = r.get("latest_reply")
    reac = _j(r.get("reactions_json"), [])
    if reac:
        o["reactions"] = [{"count": x.get("count"), "name": x.get("name"), "users": x.get("users", [])} for x in reac]
    files = _j(r.get("files_json"), [])
    if files:
        o["files"] = [{k: f.get(k) for k in FILE_KEYS if k in f} for f in files]
    att = _j(r.get("attachments_json"), [])
    if att:
        o["attachments"] = att
    o["channel_info"] = {"id": r["channel_id"], "name": r["c_name"], "is_private": r["c_private"], "is_im": r["c_im"],
                         "is_mpim": r["c_mpim"]}
    if r.get("user_id"):
        o["user_profile"] = {"id": r["user_id"], "name": r.get("u_name") or r["user_id"], "real_name": r.get("u_real") or r["user_id"],
                             "display_name": r.get("u_disp") or r["user_id"], "email": r.get("u_email")}
    o["time"] = _iso(r["ts"])
    o["permalink"] = _permalink(r)
    if "reply_count" in o and o.get("latest_reply"):
        o["latest_reply_time"] = _iso(o["latest_reply"])
    return o


def _cursor_make(ts, chan):
    return base64.b64encode(f"ts:{ts}|{hashlib.md5(chan.encode()).hexdigest()}".encode()).decode()


def _cursor_ts(cur):
    if not cur:
        return None
    try:
        s = base64.b64decode(cur).decode()
        if s.startswith("ts:"):
            return s[3:].split("|")[0]
    except Exception:
        pass
    return None


def _resolve_channel(ch):
    ch = (ch or "").strip().lstrip("#")
    if re.match(r"^(U|W|EMPLOYEE_|PERSON_)", ch):  # a user id: their DM with the persona
        me = _me()
        r = db.rows(f"select id from slack.slack_channels where is_im and members_json like {db.lit('%' + ch + '%')}"
                    f" and members_json like {db.lit('%' + me + '%')} limit 1")
        return r[0]["id"] if r else ch
    if not re.match(r"^[CDG][A-Z0-9]{6,}$", ch):
        r = db.rows(f"select id from slack.slack_channels where lower(name) = lower({db.lit(ch)}) limit 1")
        return r[0]["id"] if r else ch
    return ch


def _not_found():
    raise ToolError({"ok": False, "error": "channel_not_found"})


def _history(args, detailed_default):
    ch = _resolve_channel(args.get("channel_id") or args.get("channel"))
    if not db.rows(f"select 1 from slack.slack_channels where id = {db.lit(ch)}"):
        _not_found()
    limit = int(args.get("limit") or 100)
    w = [f"m.channel_id = {db.lit(ch)}", "(m.thread_parent_id is null or m.subtype = 'thread_broadcast')"]
    if not args.get("include_activity_messages"):
        w.append("not m.is_activity_message")
    if args.get("oldest") not in (None, ""):
        w.append(f"m.ts::numeric >= {float(args['oldest'])}")
    if args.get("latest") not in (None, ""):
        w.append(f"m.ts::numeric <= {float(args['latest'])}")
    cts = _cursor_ts(args.get("cursor"))
    if cts:
        w.append(f"m.ts::numeric < {float(cts)}")
    rs = db.rows(f"select {ROW_COLS} {JOINS} where {' and '.join(w)} order by m.ts::numeric desc limit {limit + 1}")
    more = len(rs) > limit
    rs = rs[:limit]
    fmt = args.get("response_format")
    detailed = (fmt != "concise") if fmt else detailed_default
    return {"ok": True, "messages": [msg_out(r, detailed) for r in rs], "has_more": more,
            "response_metadata": {"next_cursor": _cursor_make(rs[-1]["ts"], ch) if more and rs else ""}}


@tool("slack_read_channel")
def slack_read_channel(args):
    return _history(args, True)


@tool("slack_conversations_history")
def slack_conversations_history(args):
    return _history(args, True)


def _thread(args):
    ch = _resolve_channel(args.get("channel_id") or args.get("channel"))
    ts = str(args.get("message_ts") or args.get("thread_ts") or args.get("ts") or "")
    root = db.rows(f"select m.id, m.thread_parent_id from slack.slack_messages m where m.channel_id = {db.lit(ch)} and m.ts = {db.lit(ts)}")
    if not root:
        raise ToolError({"ok": False, "error": "thread_not_found"})
    rid = root[0]["thread_parent_id"] or root[0]["id"]
    limit = int(args.get("limit") or 1000)
    rs = db.rows(f"select {ROW_COLS} {JOINS} where m.id = {db.lit(rid)} or m.thread_parent_id = {db.lit(rid)}"
                 f" order by m.ts::numeric asc limit {limit + 1}")
    more = len(rs) > limit
    rs = rs[:limit]
    root_ts = next((r["ts"] for r in rs if r["id"] == rid), ts)
    out = []
    fmt = args.get("response_format")
    for r in rs:
        o = msg_out(r, fmt != "concise")
        o["thread_ts"] = root_ts
        out.append(o)
    return {"ok": True, "messages": out, "has_more": more, "response_metadata": {"next_cursor": ""}}


@tool("slack_read_thread")
def slack_read_thread(args):
    return _thread(args)


@tool("slack_conversations_replies")
def slack_conversations_replies(args):
    return _thread(args)


@tool("slack_conversations_search_messages")
def slack_conversations_search_messages(args):
    q = args.get("search_query") or ""
    extra = []
    a = {"query": q, "limit": args.get("limit") or 20}
    if args.get("filter_in_channel"):
        extra.append(_chan_cond(str(args["filter_in_channel"])))
    if args.get("filter_users_from"):
        extra.append(f"m.user_id = {db.lit(_user_id(str(args['filter_users_from'])))}")
    for k, op in (("filter_date_after", ">"), ("filter_date_before", "<")):
        if args.get(k):
            b = _bound(op, args[k])
            b and extra.append(b)
    if args.get("filter_date_during"):
        d = _during(str(args["filter_date_during"]))
        d and extra.append(d)
    if args.get("filter_date_on") and _day(str(args["filter_date_on"])):
        extra.append(f"{LOC}::date = {db.lit(_day(str(args['filter_date_on'])))}::date")
    if args.get("filter_threads_only"):
        extra.append("(m.thread_parent_id is not null or m.reply_count > 0)")
    # trailing * is a prefix search
    terms = []
    for t in q.split():
        if t.endswith("*") and len(t) > 1:
            pat = t[:-1].replace("%", "") + "%"
            extra.append(f"coalesce(m.text,'') ~* {db.lit(chr(92) + 'm' + re.escape(t[:-1]))}")
        else:
            terms.append(t)
    a["query"] = " ".join(terms)
    sql_from, order = search_sql(a, extra)
    limit = int(a["limit"])
    offset = int(args.get("cursor") or 0) if str(args.get("cursor") or "").isdigit() else 0
    rs = db.rows(f"select {ROW_COLS}, count(*) over () as total {JOINS.replace(' from slack.slack_messages m join slack.slack_channels c on c.id = m.channel_id', '')} "
                 if False else
                 f"select {ROW_COLS}, count(*) over () as total {sql_from.replace(' from slack.slack_messages m join slack.slack_channels c on c.id = m.channel_id', JOINS, 1)}"
                 f" order by m.ts::numeric {order} limit {limit} offset {offset}")
    total = rs[0]["total"] if rs else 0
    more = offset + len(rs) < total
    return {"ok": True, "messages": [msg_out(r, True) for r in rs], "has_more": more, "total_count": total,
            "response_metadata": {"next_cursor": str(offset + len(rs)) if more else ""}}


def _jobs_path():
    return os.path.join(os.environ.get("HG_STATE") or "/tmp", "slack_jobs.json")


def _jobs():
    try:
        return json.load(open(_jobs_path()))
    except Exception:
        return {}


@tool("slack_submit_search")
def slack_submit_search(args):
    jid = hashlib.md5(json.dumps(args, sort_keys=True).encode()).hexdigest()
    j = _jobs()
    j[jid] = {"args": args, "polls": 0}
    try:
        json.dump(j, open(_jobs_path(), "w"))
    except Exception:
        pass
    return {"job_id": jid, "status": "pending"}


@tool("slack_get_job_status")
def slack_get_job_status(args):
    j = _jobs().get(str(args.get("job_id")))
    st = "completed" if j and j.get("polls", 0) >= 1 else "pending"
    return {"job_id": args.get("job_id"), "status": st}


@tool("slack_get_job_result")
def slack_get_job_result(args):
    jid = str(args.get("job_id"))
    jobs = _jobs()
    j = jobs.get(jid)
    if not j or j.get("polls", 0) < 1:
        if j:
            j["polls"] = j.get("polls", 0) + 1
            try:
                json.dump(jobs, open(_jobs_path(), "w"))
            except Exception:
                pass
        return {"job_id": args.get("job_id"), "status": "pending"}
    return slack_search_public_and_private(dict(j["args"]))


def _user_row(uid):
    r = db.rows(f"select id, name, real_name, display_name, email, is_bot, deleted, timezone from slack.slack_users where id = {db.lit(uid)}")
    return r[0] if r else None


@tool("slack_read_user_profile")
def slack_read_user_profile(args):
    uid = _user_id(str(args.get("user_id") or args.get("user") or _me()))
    u = _user_row(uid)
    if not u:
        raise ToolError({"ok": False, "error": "user_not_found"})
    o = {"id": u["id"], "name": u["name"], "real_name": u["real_name"], "display_name": u["display_name"], "email": u["email"]}
    if args.get("response_format") != "concise":
        o.update({"is_bot": u["is_bot"], "deleted": u["deleted"], "tz": u.get("timezone")})
    return {"ok": True, "user": o}


@tool("slack_search_users")
def slack_search_users(args):
    q = str(args.get("query") or "")
    rs = db.rows(f"select id, name, real_name, display_name, email from slack.slack_users where real_name ilike {db.lit('%' + q + '%')}"
                 f" or display_name ilike {db.lit('%' + q + '%')} or coalesce(email,'') ilike {db.lit('%' + q + '%')} order by id limit {int(args.get('limit') or 20)}")
    return {"ok": True, "users": rs, "has_more": False, "response_metadata": {"next_cursor": ""}}


def _chan_out(c, concise=False):
    if concise:
        return {"id": c["id"], "name": c["name"], "is_private": c["is_private"], "is_archived": c["is_archived"], "creator": c.get("creator_id")}
    o = {"id": c["id"], "name": c["name"], "is_channel": c["is_channel"], "is_private": c["is_private"], "is_im": c["is_im"],
         "is_mpim": c["is_mpim"], "is_archived": c["is_archived"], "is_general": c["is_general"], "num_members": c["num_members"],
         "created": int(float(c["created_ts"])) if c.get("created_ts") not in (None, "") else 0}
    if c.get("topic"):
        o["topic"] = {"value": c["topic"]}
    if c.get("purpose"):
        o["purpose"] = {"value": c["purpose"]}
    if c.get("creator_id"):
        o["creator"] = c["creator_id"]
    return o


def _type_cond(ct):
    if not ct:
        return "true"
    cts = [x.strip() for x in str(ct).split(",")]
    parts = []
    if "im" in cts:
        parts.append("is_im")
    if "mpim" in cts:
        parts.append("is_mpim")
    if "public_channel" in cts:
        parts.append("(not is_private and not is_im and not is_mpim)")
    if "private_channel" in cts:
        parts.append("(is_private and not is_im)")
    return "(" + " or ".join(parts) + ")" if parts else "true"


@tool("slack_channels_list")
def slack_channels_list(args):
    me = _me()
    w = [f"(members_json like {db.lit('%' + me + '%')} or (not is_private and not is_im and not is_mpim))",
         _type_cond(args.get("channel_types") or args.get("types"))]
    if args.get("exclude_archived"):
        w.append("not is_archived")
    try:
        cur = base64.b64decode(args.get("cursor") or "").decode()
        if cur.startswith("cid:"):
            w.append(f"id > {db.lit(cur[4:])}")
    except Exception:
        pass
    limit = int(args.get("limit") or 100)
    rs = db.rows(f"select * from slack.slack_channels where {' and '.join(w)} order by id collate \"C\" limit {limit + 1}")
    more = len(rs) > limit
    rs = rs[:limit]
    return {"ok": True, "channels": [_chan_out(c) for c in rs],
            "response_metadata": {"next_cursor": base64.b64encode(f"cid:{rs[-1]['id']}".encode()).decode() if more and rs else ""}}


@tool("slack_search_channels")
def slack_search_channels(args):
    q = str(args.get("query") or "")
    me = _me()
    w = [f"name ilike {db.lit('%' + q + '%')}", _type_cond(args.get("channel_types")), "not is_im", "not is_mpim",
         f"(members_json like {db.lit('%' + me + '%')} or not is_private)"]
    if not args.get("include_archived"):
        w.append("not is_archived")
    limit = int(args.get("limit") or 20)
    off = 0
    try:
        cur = base64.b64decode(args.get("cursor") or "").decode()
        if cur.startswith("page:"):
            off = int(cur[5:])
    except Exception:
        off = 0
    rs = db.rows(f"select *, count(*) over () as total from slack.slack_channels where {' and '.join(w)} order by name collate \"C\" limit {limit} offset {off}")
    total = rs[0]["total"] if rs else 0
    more = off + len(rs) < total
    concise = args.get("response_format") == "concise"
    return {"ok": True, "channels": [_chan_out(c, concise) for c in rs], "has_more": more, "total_count": total,
            "response_metadata": {"next_cursor": base64.b64encode(f"page:{off + len(rs)}".encode()).decode() if more else ""}}


@tool("slack_get_conversation")
def slack_get_conversation(args):
    ch = _resolve_channel(args.get("channel") or args.get("channel_id"))
    rs = db.rows(f"select * from slack.slack_channels where id = {db.lit(ch)}")
    if not rs:
        _not_found()
    return {"ok": True, "channel": _chan_out(rs[0])}


@tool("slack_list_channel_members")
def slack_list_channel_members(args):
    ch = _resolve_channel(args.get("channel_id") or args.get("channel"))
    rs = db.rows(f"select members_json from slack.slack_channels where id = {db.lit(ch)}")
    if not rs:
        _not_found()
    ids = _j(rs[0]["members_json"], [])
    us = {u["id"]: u for u in db.rows("select id, real_name, display_name from slack.slack_users where id in ("
                                       + ",".join(db.lit(i) for i in ids) + ")")} if ids else {}
    return {"ok": True, "members": [{"id": i, "name": (us.get(i) or {}).get("real_name") or i,
                                      "display_name": (us.get(i) or {}).get("display_name") or i} for i in sorted(ids)],
            "response_metadata": {"next_cursor": ""}}


@tool("slack_get_message_metadata")
def slack_get_message_metadata(args):
    ch = _resolve_channel(args.get("channel") or args.get("channel_id"))
    rs = db.rows(f"select {ROW_COLS} {JOINS} where m.channel_id = {db.lit(ch)} and m.ts = {db.lit(str(args.get('ts') or args.get('message_ts')))}")
    if not rs:
        raise ToolError({"ok": False, "error": "message_not_found"})
    r = rs[0]
    return {"ok": True, "id": r["id"], "ts": r["ts"], "channel_id": r["channel_id"], "text": r["text"], "user": r["user_id"],
            "thread_ts": r.get("parent_ts"), "edited": ({"ts": r["edited_ts"], "user": r["edited_user"]} if r.get("edited_ts") else None),
            "bot_id": r.get("bot_id"), "client_msg_id": r.get("client_msg_id"), "permalink": _permalink(r).split("?")[0],
            "metadata": _j(r.get("metadata_json"), {})}


def _file_row(fid):
    rs = db.rows(f"select * from slack.slack_files where id = {db.lit(fid)}")
    return rs[0] if rs else None


@tool("slack_read_file")
def slack_read_file(args):
    f = _file_row(str(args.get("file_id") or ""))
    if not f:
        raise ToolError({"ok": False, "error": "file_not_found"})
    meta = _j(f.get("metadata_json") or f.get("raw_json") or "{}", {})
    raise ToolError({"ok": False, "error": "file_content_unavailable",
                     "message": "The bytes of this file are not stored in this environment; only its metadata is available.",
                     "file": {k: f.get(k) for k in f if k not in ("content", "raw_json")}})


@tool("slack_list_files")
def slack_list_files(args):
    w = ["true"]
    if args.get("channel") or args.get("channel_id"):
        ch = _resolve_channel(args.get("channel") or args.get("channel_id"))
        w.append(f"channel_id = {db.lit(ch)}")
    if args.get("user"):
        w.append(f"user_id = {db.lit(_user_id(str(args['user'])))}")
    rs = db.rows(f"select * from slack.slack_files where {' and '.join(w)} order by created desc limit {int(args.get('limit') or args.get('count') or 100)}")
    return {"ok": True, "files": rs, "has_more": False, "total_count": len(rs), "response_metadata": {"next_cursor": ""}}


# ---------------------------------------------------------------- writes (into the run's own database copy)
def _now_ts():
    t = time.time()
    base = time.mktime(time.strptime(ctx()["now"][:19], "%Y-%m-%dT%H:%M:%S")) - time.timezone
    # the run clock advances with wall time from HG_NOW's start
    start = float(os.environ.get("HG_T0") or t)
    return f"{base + (t - start):.6f}"


@tool("slack_send_message")
def slack_send_message(args):
    ch = _resolve_channel(args.get("channel_id") or args.get("channel"))
    me = _me()
    if not db.rows(f"select 1 from slack.slack_channels where id = {db.lit(ch)}"):
        _not_found()
    text = args.get("message") or args.get("text") or ""
    sec = int(float(_now_ts()))
    while db.rows(f"select 1 from slack.slack_messages where channel_id = {db.lit(ch)} and ts = {db.lit(f'{sec}.000000')}"):
        sec += 1
    ts = f"{sec}.000000"
    parent = None
    tt = args.get("thread_ts")
    if tt:
        p = db.rows(f"select id from slack.slack_messages where channel_id = {db.lit(ch)} and ts = {db.lit(str(tt))}")
        parent = p[0]["id"] if p else None
    mid = hashlib.md5(f"{ch}{ts}{text}".encode()).hexdigest()
    db.execute("insert into slack.slack_messages (id, ts, channel_id, type, user_id, text, thread_parent_id, thread_ts_legacy, reply_count,"
               " reply_users_count, latest_reply, is_activity_message, subtype, reactions_json, files_json, attachments_json, created_at,"
               " metadata_json) values ("
               + ", ".join(db.lit(v) for v in (mid, ts, ch, "message", me, text, parent, str(tt) if tt else None, 0, 0, None, False, None,
                                                  "[]", "[]", "[]")) + f", to_timestamp({float(ts)}), '{{}}')")
    if parent:
        db.execute(f"update slack.slack_messages set reply_count = reply_count + 1, latest_reply = {db.lit(ts)} where id = {db.lit(parent)}")
    o = {"ok": True, "ts": ts, "channel": ch, "message": {"text": text, "user": me}}
    link = f"https://harmonygamesgroup.slack.com/archives/{ch}/p{ts.replace('.', '')}"
    if tt:
        o["message"]["thread_ts"] = str(tt)
        link += f"?thread_ts={tt}&cid={ch}"
    o["message_link"] = link
    o["message_context"] = {"message_ts": ts, "channel_id": ch}
    if tt:
        o["thread_ts"] = str(tt)
    return o
