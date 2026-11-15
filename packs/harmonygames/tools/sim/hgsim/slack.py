"""Slack tools, fitted to the platform's saved calls (task 015 v5.2 and neighbours)."""
import base64
import json
import re
from datetime import datetime, timezone

from .core import ToolError, lit, like_esc, iso_z

WS = "https://harmonygamesgroup.slack.com/archives"


def member_like(uid):
    return lit('%"' + uid + '"%')


def _vis(ctx, alias="c"):
    """Channels the persona can read: public channels plus every conversation the persona is a member of."""
    return (f"(({alias}.members_json LIKE {member_like(ctx.me_slack)}) OR "
            f"(NOT {alias}.is_private AND NOT {alias}.is_im AND NOT {alias}.is_mpim))")


def _users(ctx, ids):
    ids = [i for i in set(ids) if i]
    if not ids:
        return {}
    rows = ctx.q("SELECT id, name, real_name, display_name, email, avatar_url, is_bot, is_admin, deleted, timezone "
                 f"FROM slack.slack_users WHERE id IN ({','.join(lit(i) for i in ids)})")
    return {r["id"]: r for r in rows}


def _chans(ctx, ids):
    ids = [i for i in set(ids) if i]
    if not ids:
        return {}
    rows = ctx.q("SELECT id, name, is_private, is_im, is_mpim, members_json FROM slack.slack_channels "
                 f"WHERE id IN ({','.join(lit(i) for i in ids)})")
    return {r["id"]: r for r in rows}


def _ts_time(ts):
    return datetime.fromtimestamp(float(ts), timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _permalink(m):
    p = f"{WS}/{m['channel_id']}/p{m['ts'].replace('.', '')}"
    if m.get("thread_ts_legacy"):
        p += f"?thread_ts={m['thread_ts_legacy']}&cid={m['channel_id']}"
    return p


MSG_COLS = ("m.id, m.ts, m.channel_id, m.type, m.user_id, m.text, m.thread_parent_id, m.thread_ts_legacy, m.reply_count, "
            "m.reply_users_count, m.latest_reply, m.is_activity_message, m.subtype, m.reactions_json, m.files_json, "
            "m.attachments_json, m.bot_id, m.permalink")


FILE_KEYS = {"created", "filetype", "id", "is_public", "mimetype", "name", "permalink", "size", "timestamp", "title",
             "url_private", "user"}


def _profile(u, uid):
    if not u:
        return {"id": uid, "name": uid, "real_name": uid, "display_name": uid, "email": None}
    return {"id": u["id"], "name": u["real_name"] or u["name"], "real_name": u["real_name"],
            "display_name": u["display_name"], "email": u["email"]}


def fmt_messages(ctx, rows, concise, search=False):
    chans = _chans(ctx, [r["channel_id"] for r in rows]) if not concise else {}
    mem = []
    for c in chans.values():
        if c.get("is_im") or c.get("is_mpim"):
            c["members"] = json.loads(c.get("members_json") or "[]")
            mem += c["members"]
    users = _users(ctx, [r["user_id"] for r in rows] + mem) if not concise else {}
    users_all = users
    out = []
    for r in rows:
        m = {"ts": r["ts"], "type": r["type"] or "message", "text": r["text"] or "", "channel": r["channel_id"],
             "user": r["user_id"]}
        if r.get("user_id") is None:
            m.pop("user")
        if r.get("thread_ts_legacy"):
            m["thread_ts"] = r["thread_ts_legacy"]
        if concise and r.get("subtype"):
            m["subtype"] = r["subtype"]
        if not concise:
            if r.get("reply_count"):
                m["reply_count"] = r["reply_count"]
                m["reply_users_count"] = r["reply_users_count"]
                m["latest_reply"] = r["latest_reply"]
            if r.get("subtype"):
                m["subtype"] = r["subtype"]
            re_ = json.loads(r["reactions_json"]) if r.get("reactions_json") else []
            if re_:
                m["reactions"] = re_
            fi = json.loads(r["files_json"]) if r.get("files_json") else []
            if fi:
                m["files"] = [{k: f[k] for k in sorted(f) if k in FILE_KEYS} for f in fi]
            at = json.loads(r["attachments_json"]) if r.get("attachments_json") else []
            if at:
                m["attachments"] = at
            c = chans.get(r["channel_id"]) or {}
            m["channel_info"] = {"id": r["channel_id"], "name": None if c.get("is_im") else c.get("name"),
                                 "is_private": bool(c.get("is_private")) if not c.get("is_im") else False,
                                 "is_im": bool(c.get("is_im")), "is_mpim": bool(c.get("is_mpim"))}
            m["user_profile"] = None if r.get("user_id") is None else _profile(users.get(r["user_id"]), r["user_id"])
            m["time"] = _ts_time(r["ts"])
            m["permalink"] = _permalink(r)
            if search and (c.get("is_im") or c.get("is_mpim")):
                m["participants"] = [_profile(users_all.get(x), x) for x in c.get("members", [])]
            if r.get("latest_reply") and r.get("reply_count"):
                m["latest_reply_time"] = _ts_time(r["latest_reply"])
        out.append(m)
    return out


def resolve_channel(ctx, ch, open_dm=False):
    """A channel id, a #name, or a user id / user name (their DM with the persona; a send opens it if it does not exist,
    as the platform did for a message to a user id: channel D09898E8101, task 014 run_1)."""
    if not ch:
        raise ToolError({"ok": False, "error": "channel_not_found"})
    ch = ch.strip()
    if ch.startswith("#"):
        ch = ch[1:]
    r = ctx.q1(f"SELECT id FROM slack.slack_channels WHERE id = {lit(ch)}")
    if r:
        return r["id"]
    r = ctx.q1(f"SELECT id FROM slack.slack_channels WHERE name = {lit(ch)} ORDER BY is_archived LIMIT 1")
    if r:
        return r["id"]
    u = ctx.q1(f"SELECT id FROM slack.slack_users WHERE id = {lit(ch)} OR name = {lit(ch)} OR email = {lit(ch)} LIMIT 1")
    if u:
        r = ctx.q1("SELECT id FROM slack.slack_channels WHERE is_im AND members_json LIKE "
                   f"{member_like(u['id'])} AND members_json LIKE {member_like(ctx.me_slack)} LIMIT 1")
        if r:
            return r["id"]
        if open_dm and u["id"] != ctx.me_slack:
            return _open_dm(ctx, u["id"])
    raise ToolError({"ok": False, "error": "channel_not_found"})


def _open_dm(ctx, uid):
    import hashlib
    cid = "D09" + hashlib.sha1(f"{ctx.me_slack}|{uid}".encode()).hexdigest()[:8].upper()
    if not ctx.q1(f"SELECT id FROM slack.slack_channels WHERE id = {lit(cid)}"):
        mem = json.dumps(sorted([ctx.me_slack, uid]))
        ctx.ex("INSERT INTO slack.slack_channels (id, name, is_channel, is_private, is_im, is_mpim, is_archived, is_general, "
               f"num_members, created_ts, creator_id, members_json) VALUES ({lit(cid)}, {lit(cid)}, false, true, true, false, false, "
               f"false, 2, {int(ctx.now().timestamp())}, {lit(ctx.me_slack)}, {lit(mem)})")
    return cid


def _can_read(ctx, cid):
    r = ctx.q1(f"SELECT 1 AS ok FROM slack.slack_channels c WHERE c.id = {lit(cid)} AND {_vis(ctx)}")
    return bool(r)


def _concise(a):
    return (a.get("response_format") or "detailed") == "concise"


def _cursor(a):
    try:
        return int(a.get("cursor") or 0)
    except ValueError:
        return 0


def enc_cursor(row):
    return base64.b64encode(f"ts:{row['ts']}|{row['id']}".encode()).decode()


def enc_search_cursor(row):
    return base64.b64encode(f"search:m={row['ts']}%7C{row['id']};d=d;s=all".encode()).decode()


def dec_search_cursor(c):
    try:
        t = base64.b64decode(c.encode() + b"==").decode()
        m = re.match(r"search:m=([\d.]+)%7C([^;]+)", t)
        return (m.group(1), m.group(2)) if m else dec_cursor(c)
    except Exception:
        return None


def dec_cursor(c):
    if not c:
        return None
    try:
        t = base64.b64decode(c.encode() + b"==").decode()
        m = re.match(r"ts:([\d.]+)\|(.*)", t)
        return (m.group(1), m.group(2)) if m else None
    except Exception:
        return None


def _limit(a, default, cap=1000):
    try:
        n = int(a.get("limit") if a.get("limit") not in (None, "") else default)
    except ValueError:
        n = default
    return max(1, min(n, cap))


def _page(rows, offset, limit):
    page = rows[offset:offset + limit]
    more = offset + limit < len(rows)
    return page, more, (str(offset + limit) if more else "")


def read_channel(ctx, a, history=False):
    cid = resolve_channel(ctx, a.get("channel_id") or a.get("channel"))
    if not _can_read(ctx, cid):
        raise ToolError({"ok": False, "error": "not_in_channel"})
    conc = _concise(a)
    lim = _limit(a, 100 if conc else 25) if not history else _limit(a, 100)
    cur = dec_cursor(a.get("cursor"))
    w = [f"m.channel_id = {lit(cid)}", "(m.thread_parent_id IS NULL OR m.subtype = 'thread_broadcast')"]
    if cur:
        w.append(f"(m.ts::numeric, m.id) < ({cur[0]}, {lit(cur[1])})")
    if not a.get("include_activity_messages"):
        w.append("NOT coalesce(m.is_activity_message, false)")
    if a.get("oldest"):
        w.append(f"m.ts::numeric >= {float(a['oldest'])}")
    if a.get("latest"):
        lt = str(a["latest"])
        w.append(f"floor(m.ts::numeric) <= {int(float(lt))}" if "." not in lt else f"m.ts::numeric <= {float(lt)}")
    rows = ctx.q(f"SELECT {MSG_COLS} FROM slack.slack_messages m WHERE {' AND '.join(w)} "
                 f"ORDER BY m.ts::numeric DESC, m.id DESC LIMIT {lim + 1}")
    more = len(rows) > lim
    rows = rows[:lim]
    return {"ok": True, "messages": fmt_messages(ctx, rows, conc), "has_more": more,
            "response_metadata": {"next_cursor": enc_cursor(rows[-1]) if more else ""}}


def conversations_history(ctx, a):
    a = dict(a)
    a["response_format"] = "detailed"
    return read_channel(ctx, a, history=True)


def read_thread(ctx, a):
    cid = resolve_channel(ctx, a.get("channel_id") or a.get("channel"))
    if not _can_read(ctx, cid):
        raise ToolError({"ok": False, "error": "not_in_channel"})
    ts = a.get("message_ts") or a.get("thread_ts") or a.get("ts")
    conc = _concise(a)
    lim = _limit(a, 100)
    off = _cursor(a)
    par = ctx.q1(f"SELECT id, thread_ts_legacy FROM slack.slack_messages WHERE channel_id = {lit(cid)} AND ts = {lit(ts)}")
    if not par:
        raise ToolError({"ok": False, "error": "thread_not_found"})
    w = [f"m.channel_id = {lit(cid)}", f"(m.id = {lit(par['id'])} OR m.thread_parent_id = {lit(par['id'])})"]
    cur = dec_cursor(a.get("cursor"))
    if cur:
        w.append(f"(m.ts::numeric, m.id) > ({cur[0]}, {lit(cur[1])})")
        off = 0
    if not a.get("include_activity_messages"):
        w.append("NOT coalesce(m.is_activity_message, false)")
    if a.get("oldest"):
        w.append(f"m.ts::numeric >= {float(a['oldest'])}")
    rows = ctx.q(f"SELECT {MSG_COLS} FROM slack.slack_messages m WHERE {' AND '.join(w)} "
                 f"ORDER BY m.ts::numeric ASC, m.id ASC LIMIT {lim + 1}")
    more = len(rows) > lim
    rows = rows[:lim]
    return {"ok": True, "messages": fmt_messages(ctx, rows, conc), "has_more": more,
            "response_metadata": {"next_cursor": enc_cursor(rows[-1]) if more else ""}}


# ---------------------------------------------------------------- search
def _date_bound(s, end=False):
    s = str(s).strip()
    if re.fullmatch(r"\d+(\.\d+)?", s):
        return float(s)
    d = datetime.fromisoformat(s[:10]).replace(tzinfo=timezone.utc)
    return d.timestamp() + (86400 if end else 0)


def _term_sql(term):
    return TERM(term)


def _term_sql_v1(term):
    if term.startswith("-") and len(term) > 1:
        return f"NOT {_term_sql_v1(term[1:])}"
    phrase = term.startswith('"') and term.endswith('"') and " " in term
    star = term.endswith("*")
    t = term.strip('"').rstrip("*")
    if not t:
        return "TRUE"
    esc = like_esc(t)
    if star:
        pat = "\\m" + re.sub(r"([.^$*+?()\[\]{}|\\])", r"\\\1", t)
        return f"(m.text ~* {lit(pat)})"
    if phrase:
        return f"(m.text ILIKE {lit('%' + esc + '%')} ESCAPE '\\')"
    return (f"(m.text ILIKE {lit('%' + esc + '%')} ESCAPE '\\' OR "
            f"m.text_fts @@ plainto_tsquery('english', {lit(t)}))")


TERM = None


def parse_slack_query(ctx, q):
    """Slack search grammar: words (all must match), "phrases", from:<@U>, in:#chan / in:<#C>, after:, before:, on:,
    during:, is:thread, has:link."""
    w = []
    toks = re.findall(r'"[^"]*"|\S+', q or "")
    for tok in toks:
        low = tok.lower()
        m = re.match(r"(-?)(from|in|after|before|on|during|is|has|to|with):(.*)", tok, re.I)
        if m and m.group(1) and m.group(2).lower() not in ("from", "in"):
            m = None
        if m:
            neg = bool(m.group(1))
            k, v = m.group(2).lower(), m.group(3).strip()
            n0 = len(w)
            if k == "from":
                uid = re.sub(r"^<@|>$", "", v).lstrip("@")
                u = ctx.q1(f"SELECT id FROM slack.slack_users WHERE id = {lit(uid)} OR lower(display_name) = lower({lit(uid)}) "
                           f"OR lower(real_name) = lower({lit(uid)}) OR lower(email) = lower({lit(uid)}) LIMIT 1")
                if not u:
                    raise ToolError({"ok": False, "error": "user_not_found", "warning": f"user '{v}' did not resolve"})
                w.append(f"m.user_id = {lit(u['id'])}")
            elif k == "in":
                cv = re.sub(r"^<[#@]([^|>]+).*>$", r"\1", v).lstrip("#").lstrip("@")
                try:
                    cid = resolve_channel(ctx, cv)
                except ToolError:
                    cid = cv
                w.append(f"m.channel_id = {lit(cid)}")
            elif k == "after":
                w.append(f"m.ts::numeric >= {_date_bound(v, end=True)}")
            elif k == "before":
                w.append(f"m.ts::numeric < {_date_bound(v)}")
            elif k == "on":
                w.append(f"m.ts::numeric >= {_date_bound(v)} AND m.ts::numeric < {_date_bound(v, end=True)}")
            elif k == "during":
                if re.fullmatch(r"\d{4}-\d{2}", v):
                    y, mo = map(int, v.split("-"))
                    a0 = datetime(y, mo, 1, tzinfo=timezone.utc).timestamp()
                    a1 = datetime(y + (mo == 12), mo % 12 + 1, 1, tzinfo=timezone.utc).timestamp()
                    w.append(f"m.ts::numeric >= {a0} AND m.ts::numeric < {a1}")
                else:
                    w.append(f"m.ts::numeric >= {_date_bound(v)} AND m.ts::numeric < {_date_bound(v, end=True)}")
            elif k == "is" and v.lower() == "thread":
                w.append("m.thread_ts_legacy IS NOT NULL")
            elif k == "has" and v.lower() == "link":
                w.append("m.text LIKE '%http%'")
            else:
                w.append(_term_sql(tok))
            if neg and len(w) == n0 + 1:
                w[-1] = f"NOT ({w[-1]})"
            continue
        if low in ("and",):
            continue
        w.append(_term_sql(tok))
    return w


def _search(ctx, where, conc, limit, cursor):
    base = (f"FROM slack.slack_messages m JOIN slack.slack_channels c ON c.id = m.channel_id "
            f"WHERE {_vis(ctx)} AND NOT coalesce(m.is_activity_message, false) AND {' AND '.join(where or ['TRUE'])}")
    tot = ctx.q1(f"SELECT count(*) AS n {base}")["n"]
    cur = dec_search_cursor(cursor) if cursor else None
    if cur:
        base += f" AND (m.ts::numeric, m.id) < ({cur[0]}, {lit(cur[1])})"
    rows = ctx.q(f"SELECT {MSG_COLS} {base} ORDER BY m.ts::numeric DESC, m.id DESC LIMIT {limit + 1}")
    more = len(rows) > limit
    rows = rows[:limit]
    return {"ok": True, "messages": fmt_messages(ctx, rows, conc, search=True), "has_more": more, "total_count": tot,
            "response_metadata": {"next_cursor": enc_search_cursor(rows[-1]) if more else ""}}


def _types_where(a):
    t = a.get("channel_types")
    if not t:
        return []
    types = {x.strip() for x in str(t).split(",")}
    cond = []
    if "public_channel" in types:
        cond.append("(NOT c.is_private AND NOT c.is_im AND NOT c.is_mpim)")
    if "private_channel" in types:
        cond.append("(c.is_private AND NOT c.is_im AND NOT c.is_mpim)")
    if "im" in types:
        cond.append("c.is_im")
    if "mpim" in types:
        cond.append("c.is_mpim")
    return ["(" + (" OR ".join(cond) or "FALSE") + ")"]


def search_public_and_private(ctx, a):
    q = a.get("query") or ""
    where = parse_slack_query(ctx, q) + _types_where(a)
    if a.get("after"):
        where.append(f"m.ts::numeric >= {_date_bound(str(a['after']))}")
    if a.get("before"):
        where.append(f"m.ts::numeric < {_date_bound(str(a['before']))}")
    return _search(ctx, where, _concise(a), _limit(a, 20, 100), a.get("cursor"))


def conversations_search_messages(ctx, a):
    where = parse_slack_query(ctx, a.get("search_query") or "") + _types_where(a)
    if a.get("filter_in_channel"):
        where.append(f"m.channel_id = {lit(resolve_channel(ctx, a['filter_in_channel']))}")
    if a.get("filter_in_im_or_mpim"):
        where.append(f"m.channel_id = {lit(resolve_channel(ctx, a['filter_in_im_or_mpim']))}")
    if a.get("filter_users_from"):
        v = re.sub(r"^<@|>$", "", a["filter_users_from"].strip())
        u = ctx.q1(f"SELECT id FROM slack.slack_users WHERE id = {lit(v)} OR name = {lit(v)} OR email = {lit(v)} LIMIT 1")
        where.append(f"m.user_id = {lit(u['id'] if u else v)}")
    if a.get("filter_date_after"):
        where.append(f"m.ts::numeric >= {_date_bound(a['filter_date_after'], end=True)}")
    if a.get("filter_date_before"):
        where.append(f"m.ts::numeric < {_date_bound(a['filter_date_before'])}")
    if a.get("filter_date_on"):
        v = a["filter_date_on"]
        where.append(f"m.ts::numeric >= {_date_bound(v)} AND m.ts::numeric < {_date_bound(v, end=True)}")
    if a.get("filter_threads_only"):
        where.append("m.thread_ts_legacy IS NOT NULL")
    return _search(ctx, where, False, _limit(a, 20, 100), a.get("cursor"))


# ---------------------------------------------------------------- users, channels
def _user_obj(u):
    return {"id": u["id"], "name": u["real_name"] or u["name"], "real_name": u["real_name"],
            "display_name": u["display_name"],
            "profile": {"email": u["email"], "image_72": u.get("avatar_url"), "display_name": u["display_name"],
                        "real_name": u["real_name"]},
            "is_bot": bool(u["is_bot"]), "is_admin": bool(u["is_admin"]), "deleted": bool(u["deleted"]),
            "tz": u.get("timezone")}


def search_users(ctx, a):
    q = (a.get("query") or "").strip()
    e = lit("%" + like_esc(q) + "%")
    rows = ctx.q("SELECT * FROM slack.slack_users WHERE "
                 f"real_name ILIKE {e} OR name ILIKE {e} OR display_name ILIKE {e} OR email ILIKE {e} ORDER BY real_name, id "
                 f"LIMIT {_limit(a, 20, 200)}")
    return {"ok": True, "users": [_user_obj(u) for u in rows], "has_more": False, "total_count": len(rows),
            "response_metadata": {"next_cursor": ""}}


def read_user_profile(ctx, a):
    uid = a.get("user_id") or ctx.me_slack
    u = ctx.q1(f"SELECT * FROM slack.slack_users WHERE id = {lit(uid)} OR lower(email) = lower({lit(uid)}) ORDER BY id = {lit(uid)} DESC LIMIT 1")
    if not u:
        raise ToolError({"ok": False, "error": "user_not_found"})
    if _concise(a):
        return {"ok": True, "user": {"id": u["id"], "name": u["real_name"] or u["name"], "real_name": u["real_name"],
                                     "display_name": u["display_name"], "email": u["email"]}}
    return {"ok": True, "user": _user_obj(u)}


def _chan_obj(c):
    o = {"id": c["id"], "name": c["name"], "is_channel": bool(c["is_channel"]), "is_private": bool(c["is_private"]),
         "is_im": bool(c["is_im"]), "is_mpim": bool(c["is_mpim"]), "is_archived": bool(c["is_archived"]),
         "is_general": bool(c["is_general"]), "num_members": c["num_members"], "created": int(c["created_ts"] or 0)}
    if c.get("topic"):
        o["topic"] = {"value": c["topic"]}
    if c.get("purpose"):
        o["purpose"] = {"value": c["purpose"]}
    if c.get("creator_id"):
        o["creator"] = c["creator_id"]
    return o


def channels_list(ctx, a):
    types = [t.strip() for t in (a.get("channel_types") or "public_channel").split(",")]
    cond = []
    if "public_channel" in types:
        cond.append("(NOT c.is_private AND NOT c.is_im AND NOT c.is_mpim)")
    if "private_channel" in types:
        cond.append("(c.is_private AND NOT c.is_im AND NOT c.is_mpim)")
    if "im" in types:
        cond.append("c.is_im")
    if "mpim" in types:
        cond.append("c.is_mpim")
    me = member_like(ctx.me_slack)
    lim = _limit(a, 100, 1000)
    off = _cursor(a)
    rows = ctx.q(f"SELECT * FROM slack.slack_channels c WHERE ({' OR '.join(cond) or 'FALSE'}) AND "
                 f"(c.members_json LIKE {me} OR (NOT c.is_private AND NOT c.is_im AND NOT c.is_mpim)) "
                 f"ORDER BY c.id OFFSET {off} LIMIT {lim + 1}")
    more = len(rows) > lim
    return {"ok": True, "channels": [_chan_obj(c) for c in rows[:lim]],
            "response_metadata": {"next_cursor": str(off + lim) if more else ""}}


def search_channels(ctx, a):
    q = (a.get("query") or "").lstrip("#")
    types = [t.strip() for t in (a.get("channel_types") or "public_channel").split(",")]
    cond = []
    if "public_channel" in types:
        cond.append("(NOT c.is_private AND NOT c.is_im AND NOT c.is_mpim)")
    if "private_channel" in types:
        cond.append("(c.is_private AND NOT c.is_im AND NOT c.is_mpim)")
    w = [f"({' OR '.join(cond) or 'FALSE'})", _vis(ctx), f"(c.name ILIKE {lit('%' + like_esc(q) + '%')} OR "
         f"c.purpose ILIKE {lit('%' + like_esc(q) + '%')} OR c.topic ILIKE {lit('%' + like_esc(q) + '%')})"]
    if not a.get("include_archived"):
        w.append("NOT c.is_archived")
    allrows = ctx.q(f"SELECT * FROM slack.slack_channels c WHERE {' AND '.join(w)} ORDER BY c.name")
    lim = _limit(a, 20, 200)
    off = 0
    cur = a.get("cursor") or ""
    if cur:
        try:
            off = int(base64.b64decode(cur + "=" * (-len(cur) % 4)).decode().split(":", 1)[1])
        except Exception:
            off = 0
    rows = allrows[off:off + lim]
    more = off + lim < len(allrows)
    if _concise(a):
        chans = [{"id": c["id"], "name": c["name"], "is_private": bool(c["is_private"]), "is_archived": bool(c["is_archived"]),
                  "creator": c.get("creator_id")} for c in rows]
    else:
        chans = [_chan_obj(c) for c in rows]
    return {"ok": True, "channels": chans, "has_more": more, "total_count": len(allrows),
            "response_metadata": {"next_cursor": base64.b64encode(f"page:{off + lim}".encode()).decode() if more else ""}}


def get_conversation(ctx, a):
    cid = resolve_channel(ctx, a.get("channel") or a.get("channel_id"))
    c = ctx.q1(f"SELECT * FROM slack.slack_channels WHERE id = {lit(cid)}")
    return {"ok": True, "channel": _chan_obj(c)}


def list_channel_members(ctx, a):
    cid = resolve_channel(ctx, a.get("channel") or a.get("channel_id"))
    c = ctx.q1(f"SELECT members_json FROM slack.slack_channels WHERE id = {lit(cid)}")
    mem = json.loads(c["members_json"] or "[]")
    us = {u["id"]: u for u in ctx.q("SELECT * FROM slack.slack_users WHERE id IN (" + (",".join(lit(m) for m in mem) or "NULL") + ")")}
    out = []
    for m in mem:
        u = us.get(m)
        if _concise(a):
            out.append({"id": m, "name": (u["real_name"] or u["name"]) if u else m, "display_name": u["display_name"] if u else m})
        elif u:
            out.append(_user_obj(u))
        else:
            out.append({"id": m, "name": m, "real_name": m, "display_name": m, "profile": {"email": None, "image_72": None,
                        "display_name": m, "real_name": m}, "is_bot": False, "is_admin": False, "deleted": False, "tz": None})
    return {"ok": True, "members": out, "response_metadata": {"next_cursor": ""}}


def get_reactions(ctx, a):
    cid = resolve_channel(ctx, a.get("channel_id") or a.get("channel"))
    ts = a.get("timestamp") or a.get("message_ts") or a.get("ts")
    r = ctx.q1(f"SELECT {MSG_COLS} FROM slack.slack_messages m WHERE m.channel_id = {lit(cid)} AND m.ts = {lit(ts)}")
    if not r:
        raise ToolError({"ok": False, "error": "message_not_found"})
    return {"ok": True, "type": "message", "channel": cid,
            "message": {"ts": r["ts"], "text": r["text"], "user": r["user_id"],
                        "reactions": json.loads(r["reactions_json"] or "[]")}}


# ---------------------------------------------------------------- writes
def send_message(ctx, a):
    cid = resolve_channel(ctx, a.get("channel_id") or a.get("channel"), open_dm=True)
    text = a.get("message") if a.get("message") is not None else a.get("text", "")
    thread_ts = a.get("thread_ts")
    now = ctx.now()
    sec = int(now.timestamp())
    taken = ctx.q(f"SELECT ts FROM slack.slack_messages WHERE ts LIKE {lit(str(sec) + '.%')} AND id LIKE 'sim_%'")
    ts = f"{sec}.{len(taken):06d}"
    mid = "sim_" + ts.replace(".", "")
    parent = None
    if thread_ts:
        parent = ctx.q1(f"SELECT id FROM slack.slack_messages WHERE channel_id = {lit(cid)} AND ts = {lit(thread_ts)}")
        if not parent:
            raise ToolError({"ok": False, "error": "thread_not_found",
                             "warning": f"thread_ts={thread_ts} names no message in {cid}"})
    sub = "thread_broadcast" if (thread_ts and a.get("reply_broadcast")) else None
    ctx.ex("INSERT INTO slack.slack_messages (id, ts, channel_id, type, user_id, text, thread_parent_id, thread_ts_legacy, "
           "reply_count, reply_users_count, is_activity_message, subtype, reactions_json, files_json, attachments_json, "
           f"metadata_json, created_at) VALUES ({lit(mid)}, {lit(ts)}, {lit(cid)}, 'message', {lit(ctx.me_slack)}, {lit(text)}, "
           f"{lit(parent['id'] if parent else None)}, {lit(thread_ts if thread_ts else None)}, 0, 0, false, {lit(sub)}, "
           f"'[]', '[]', '[]', '{{}}', to_timestamp({sec}))")
    if parent:
        ctx.ex(f"UPDATE slack.slack_messages SET reply_count = coalesce(reply_count,0) + 1, latest_reply = {lit(ts)}, "
               f"thread_ts_legacy = coalesce(thread_ts_legacy, ts) WHERE id = {lit(parent['id'])}")
    msg = {"text": text, "user": ctx.me_slack}
    link = f"{WS}/{cid}/p{ts.replace('.', '')}"
    out = {"ok": True, "ts": ts, "channel": cid, "message": msg}
    if thread_ts:
        msg["thread_ts"] = thread_ts
        link += f"?thread_ts={thread_ts}&cid={cid}"
    out["message_link"] = link
    out["message_context"] = {"message_ts": ts, "channel_id": cid}
    if thread_ts:
        out["thread_ts"] = thread_ts
    return out


def add_message(ctx, a):
    b = dict(a)
    b["message"] = a.get("payload") if a.get("payload") is not None else a.get("message", "")
    return send_message(ctx, b)


def add_reaction(ctx, a):
    cid = resolve_channel(ctx, a.get("channel_id") or a.get("channel"))
    ts = a.get("message_ts") or a.get("timestamp") or a.get("ts")
    r = ctx.q1(f"SELECT id, reactions_json FROM slack.slack_messages WHERE channel_id = {lit(cid)} AND ts = {lit(ts)}")
    if not r:
        raise ToolError({"ok": False, "error": "message_not_found"})
    name = (a.get("emoji") or a.get("name") or "").strip(":")
    rs = json.loads(r["reactions_json"] or "[]")
    for x in rs:
        if x.get("name") == name:
            if ctx.me_slack not in x.get("users", []):
                x["users"] = x.get("users", []) + [ctx.me_slack]
                x["count"] = len(x["users"])
            break
    else:
        rs.append({"count": 1, "name": name, "users": [ctx.me_slack]})
    ctx.ex(f"UPDATE slack.slack_messages SET reactions_json = {lit(json.dumps(rs))} WHERE id = {lit(r['id'])}")
    return {"ok": True}


TOOLS = {
    "slack_conversations_add_message": add_message,
    "slack_add_reaction": add_reaction,
    "slack_read_channel": read_channel,
    "slack_conversations_history": conversations_history,
    "slack_read_thread": read_thread,
    "slack_conversations_replies": read_thread,
    "slack_search_public_and_private": search_public_and_private,
    "slack_search_public": search_public_and_private,
    "slack_conversations_search_messages": conversations_search_messages,
    "slack_search_users": search_users,
    "slack_read_user_profile": read_user_profile,
    "slack_channels_list": channels_list,
    "slack_search_channels": search_channels,
    "slack_get_conversation": get_conversation,
    "slack_list_channel_members": list_channel_members,
    "slack_get_reactions": get_reactions,
    "slack_send_message": send_message,
}


def _term_word_fts(term):
    """Whole-word match (case-insensitive) or English full-text; a quoted phrase must appear as written."""
    phrase = term.startswith('"') and term.endswith('"')
    t = term.strip('"')
    star = t.endswith("*")
    t = t.rstrip("*")
    if not t:
        return "TRUE"
    if phrase:
        return f"(m.text ILIKE {lit('%' + like_esc(t) + '%')} ESCAPE '\\')"
    pat = "\\m" + re.sub(r"([.^$*+?()\[\]{}|\\])", r"\\\1", t) + ("" if star else "\\M")
    return f"(m.text ~* {lit(pat)} OR m.text_fts @@ plainto_tsquery('english', {lit(t)}))"


def _term_word(term):
    phrase = term.startswith('"') and term.endswith('"')
    t = term.strip('"')
    star = t.endswith("*")
    t = t.rstrip("*")
    if not t:
        return "TRUE"
    if phrase:
        return f"(m.text ILIKE {lit('%' + like_esc(t) + '%')} ESCAPE '\\')"
    pat = "\\m" + re.sub(r"([.^$*+?()\[\]{}|\\])", r"\\\1", t) + ("" if star else "\\M")
    return f"(m.text ~* {lit(pat)})"


TERM = _term_sql_v1
