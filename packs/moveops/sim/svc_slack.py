"""Slack tools for the MoveOps simulator: the platform returns Slack Web API shaped JSON ({"ok": true, ...}).

Measured on the golden corpora (MoveOps f0d8, f0da, f708) and the other saved MoveOps runs:
- a message renders as {ts, type, text, channel, user} plus, when set, thread_ts (thread_ts_legacy), reply_count and
  reply_users_count (reply_count > 0), latest_reply (not '' and not 'null'), subtype (kept even as the text 'null'),
  reactions (reactions_json as stored);
- search_public_and_private: the whole query is one case-insensitive substring of the text ("BrightLoop credit"
  matches "BrightLoop credits"; two words not adjacent match nothing); default limit 20; no ordering clause on the
  platform, so rows come in table order: here the heap order (ctid), with rows the seed inserted placed at base
  page 2 (measured: after base rows at (0,7) and (1,9), before base rows from (3,8) on). A few base rows sit
  elsewhere on the platform's heap (BrightLoop, Blessing Okafor, Swift Relocations: same set, other order);
- read_channel / conversations_history: every message of the channel, replies included, newest first; cursor
  "<ts>|<id>" of the page's last message; history's limit is a string, a duration ("1w", "30d") is counted back from
  the platform's wall clock, which ran months past the universe date, so it returns nothing;
- channels_list / search_channels: channel objects with purpose/topic as {"value": ...} and creator when set;
  search_channels matches the name (substring, case-insensitive);
- search_users: substring of name, real name, display name or email;
- send_message: posts as the given user, else as the workspace's first user (moveops_elena_rostova), with a wall
  clock ts; an unknown channel is an ok:false result, not a tool error.
"""
import json, os, re, time, uuid

import db
from registry import ToolError, ctx, tool  # noqa: F401

_CACHE = {}
HEX32 = r"^[0-9a-f]{32}$"
# Sort position of a row a seed inserted: base page 2 (measured over 5 tasks: after base rows at (0,7) and (1,9),
# before base rows from (3,8) on; see the module doc).
SEED_POS = "'(2,0)'::tid"


def _cached(key, fn):
    k = (key, os.environ.get("HG_DB"))
    if k not in _CACHE:
        _CACHE[k] = fn()
    return _CACHE[k]


def _users_list():
    return _cached("users", lambda: db.rows("select * from slack.slack_users order by ctid"))


def _users():
    return {u["id"]: u for u in _users_list()}


def _channels_list():
    return db.rows("select * from slack.slack_channels order by ctid")


def _channels():
    return {c["id"]: c for c in _channels_list()}


def _ok(**kw):
    out = {"ok": True}
    out.update(kw)
    return out


def _fail(err):
    return {"ok": False, "error": err}


def _reactions(v):
    try:
        r = json.loads(v) if v else []
    except Exception:
        return None
    return r or None


def _msg(r):
    m = {"ts": r["ts"], "type": r.get("type") or "message", "text": r.get("text") or "", "channel": r["channel_id"],
         "user": r.get("user_id")}
    if r.get("thread_ts_legacy"):
        m["thread_ts"] = r["thread_ts_legacy"]
    if r.get("reply_count"):
        m["reply_count"] = r["reply_count"]
        m["reply_users_count"] = r.get("reply_users_count") or 0
    if r.get("latest_reply") not in (None, "", "null"):
        m["latest_reply"] = r["latest_reply"]
    if r.get("subtype"):
        m["subtype"] = r["subtype"]
    re_ = _reactions(r.get("reactions_json"))
    if re_:
        m["reactions"] = re_
    return m


def _chan(c):
    o = {"id": c["id"], "name": c.get("name"), "is_channel": bool(c.get("is_channel")),
         "is_private": bool(c.get("is_private")), "is_im": bool(c.get("is_im")), "is_mpim": bool(c.get("is_mpim")),
         "is_archived": bool(c.get("is_archived")), "is_general": bool(c.get("is_general")),
         "num_members": c.get("num_members") or 0, "created": c.get("created_ts")}
    if c.get("topic"):
        o["topic"] = {"value": c["topic"]}
    if c.get("purpose"):
        o["purpose"] = {"value": c["purpose"]}
    if c.get("creator_id"):
        o["creator"] = c["creator_id"]
    return o


def _user(u):
    return {"id": u["id"], "name": u.get("name"), "real_name": u.get("real_name"), "display_name": u.get("display_name"),
            "profile": {"email": u.get("email"), "image_72": u.get("avatar_url"), "display_name": u.get("display_name"),
                        "real_name": u.get("real_name")},
            "is_bot": bool(u.get("is_bot")), "is_admin": bool(u.get("is_admin")), "deleted": bool(u.get("deleted")),
            "tz": u.get("timezone")}


def _resolve_channel(v):
    s = str(v or "").strip()
    m = re.match(r"^<#([A-Za-z0-9]+)(\|[^>]*)?>$", s)
    if m:
        s = m.group(1)
    chans = _channels()
    if s in chans:
        return chans[s]
    n = s.lstrip("#").lower()
    for c in chans.values():
        if n and (c.get("name") or "").lower() == n:
            return c
    return None


def _like(t):
    return "%" + t.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"


def _int(v, default):
    try:
        return int(str(v).strip())
    except (TypeError, ValueError):
        return default


def _table_order():
    """Base rows in heap order; rows a seed or the run inserted (a non-hex id, or a ts two days past the universe
    clock: the sim stamps writes with the wall clock) go together at SEED_POS, in their own heap order."""
    from datetime import datetime, timezone
    now = ctx()["now"]
    cut = int(datetime.strptime(now[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc).timestamp()) + 2 * 86400
    return (f"case when m.id ~ '{HEX32}' and m.ts::numeric < {cut} then m.ctid else {SEED_POS} end, m.ctid")


@tool("slack_search_public_and_private")
def slack_search_public_and_private(a):
    q = str(a.get("query") or "")
    n = max(1, _int(a.get("limit"), 20))
    w = ["not coalesce(m.is_activity_message, false)"]
    if q:
        w.append(f"coalesce(m.text,'') ilike {db.lit(_like(q))}")
    rows = db.rows("select m.* from slack.slack_messages m where " + " and ".join(w) + f" order by {_table_order()} limit {n}")
    return _ok(messages=[_msg(r) for r in rows])


@tool("slack_search_public")
def slack_search_public(a):
    return slack_search_public_and_private(a)


def _uid(v):
    s = str(v or "").strip().strip("<>").lstrip("@")
    for u in _users_list():
        if s and s.lower() in (u["id"].lower(), (u.get("name") or "").lower(), (u.get("real_name") or "").lower(),
                               (u.get("display_name") or "").lower(), (u.get("email") or "").lower()):
            return u["id"]
    return s


@tool("slack_conversations_search_messages")
def slack_conversations_search_messages(a):
    """No recorded call (0 in the 42 runs): the search_public_and_private semantics plus the catalog's filters,
    dates on the America/Los_Angeles day; the shape is the measured {"ok": true, "messages": [...]}."""
    q = str(a.get("search_query") or "")
    n = max(1, _int(a.get("limit"), 20))
    w = ["not coalesce(m.is_activity_message, false)"]
    if q:
        w.append(f"coalesce(m.text,'') ilike {db.lit(_like(q))}")
    for k in ("filter_in_channel", "filter_in_im_or_mpim"):
        if a.get(k):
            c = _resolve_channel(a[k])
            w.append(f"m.channel_id = {db.lit(c['id'] if c else str(a[k]))}")
    if a.get("filter_users_from"):
        w.append(f"m.user_id = {db.lit(_uid(a['filter_users_from']))}")
    if a.get("filter_threads_only"):
        w.append("(coalesce(m.thread_ts_legacy,'') <> '' or coalesce(m.thread_parent_id,'') <> '')")
    day = "(to_timestamp(m.ts::numeric) at time zone 'America/Los_Angeles')::date"
    for k, op in (("filter_date_after", ">"), ("filter_date_before", "<"), ("filter_date_on", "=")):
        v = re.match(r"^\d{4}-\d{2}-\d{2}", str(a.get(k) or ""))
        if v:
            w.append(f"{day} {op} {db.lit(v.group(0))}::date")
    off = _int(a.get("cursor"), 0) if a.get("cursor") else 0
    rows = db.rows("select m.* from slack.slack_messages m where " + " and ".join(w)
                   + f" order by {_table_order()} limit {n + 1} offset {off}")
    out = _ok(messages=[_msg(r) for r in rows[:n]])
    if len(rows) > n:
        out["response_metadata"] = {"next_cursor": str(off + n)}
    return out


def _channel_rows(cid, include_activity=False):
    act = "" if include_activity else " and not coalesce(m.is_activity_message, false)"
    return db.rows(f"select m.* from slack.slack_messages m where m.channel_id = {db.lit(cid)}{act} "
                   "order by m.ts::numeric desc, m.id desc")


def _page(rows, cursor, n):
    off = 0
    if cursor and "|" in str(cursor):
        ts, mid = str(cursor).split("|", 1)
        for i, r in enumerate(rows):
            if r["ts"] == ts and r["id"] == mid:
                off = i + 1
                break
    page = rows[off:off + n]
    more = off + n < len(rows)
    return page, (f"{page[-1]['ts']}|{page[-1]['id']}" if more and page else None)


_DUR = {"d": 86400, "w": 7 * 86400, "m": 30 * 86400}


@tool("slack_read_channel")
def slack_read_channel(a):
    c = _resolve_channel(a.get("channel") or a.get("channel_id"))
    if not c:
        return _fail(f"channel_not_found: {a.get('channel') or a.get('channel_id')!r}")
    rows = _channel_rows(c["id"])
    page, nxt = _page(rows, a.get("cursor"), max(1, _int(a.get("limit"), 100)))
    return _ok(messages=[_msg(r) for r in page], next_cursor=nxt)


@tool("slack_conversations_history")
def slack_conversations_history(a):
    c = _resolve_channel(a.get("channel_id") or a.get("channel"))
    if not c:
        return _fail(f"channel_not_found: {a.get('channel_id') or a.get('channel')!r}")
    rows = _channel_rows(c["id"], bool(a.get("include_activity_messages")))
    lim = str(a.get("limit") if a.get("limit") is not None else "100").strip().lower()
    m = re.match(r"^(\d+)([dwm])$", lim)
    if m:  # a duration counts back from the wall clock, as the platform's server does
        since = time.time() - int(m.group(1)) * _DUR[m.group(2)]
        rows = [r for r in rows if float(r["ts"]) >= since]
        n = len(rows) or 1
    else:
        n = max(1, _int(lim, 100))
    page, nxt = _page(rows, a.get("cursor"), n)
    out = _ok(messages=[_msg(r) for r in page], has_more=bool(nxt))
    if nxt:
        out["response_metadata"] = {"next_cursor": nxt}
    return out


@tool("slack_read_thread")
def slack_read_thread(a):
    c = _resolve_channel(a.get("channel") or a.get("channel_id"))
    if not c:
        return _fail(f"channel_not_found: {a.get('channel') or a.get('channel_id')!r}")
    ts = str(a.get("thread_ts") or a.get("message_ts") or "")
    par = db.rows(f"select m.* from slack.slack_messages m where m.channel_id = {db.lit(c['id'])} and m.ts = {db.lit(ts)} limit 1")
    if not par:
        return _fail("thread_not_found")
    p = par[0]
    reps = db.rows(f"select m.* from slack.slack_messages m where m.channel_id = {db.lit(c['id'])} and m.id <> {db.lit(p['id'])} "
                   f"and (m.thread_ts_legacy = {db.lit(ts)} or m.thread_parent_id = {db.lit(p['id'])}) "
                   "order by m.ts::numeric, m.id")
    page, nxt = _page([p] + reps, a.get("cursor"), max(1, _int(a.get("limit"), 100)))
    return _ok(messages=[_msg(r) for r in page], next_cursor=nxt)


@tool("slack_conversations_replies")
def slack_conversations_replies(a):
    out = slack_read_thread(dict(a, channel=a.get("channel_id")))
    if out.get("ok"):
        nxt = out.pop("next_cursor")
        out["has_more"] = bool(nxt)
        if nxt:
            out["response_metadata"] = {"next_cursor": nxt}
    return out


def _types(a):
    t = str(a.get("channel_types") or "public_channel,private_channel,mpim,im")
    return {x.strip() for x in t.split(",") if x.strip()}


def _ctype(c):
    if c.get("is_im"):
        return "im"
    if c.get("is_mpim"):
        return "mpim"
    return "private_channel" if c.get("is_private") else "public_channel"


@tool("slack_channels_list")
def slack_channels_list(a):
    ty = _types(a)
    rows = [c for c in _channels_list() if _ctype(c) in ty]
    n = max(1, _int(a.get("limit"), 100))
    off = _int(a.get("cursor"), 0) if a.get("cursor") else 0
    page = rows[off:off + n]
    nxt = str(off + n) if off + n < len(rows) else ""
    return _ok(channels=[_chan(c) for c in page], response_metadata={"next_cursor": nxt})


@tool("slack_search_channels")
def slack_search_channels(a):
    q = str(a.get("query") or "").lower().lstrip("#")
    rows = [c for c in _channels_list() if not c.get("is_im") and not c.get("is_mpim")
            and (not q or q in (c.get("name") or "").lower())]
    if not a.get("include_archived"):
        rows = [c for c in rows if not c.get("is_archived")]
    rows = rows[:max(1, _int(a.get("limit"), 100))]
    return _ok(channels=[_chan(c) for c in rows])


@tool("slack_search_users")
def slack_search_users(a):
    q = str(a.get("query") or "").lower().lstrip("@")
    rows = []
    for u in _users_list():
        hay = [(u.get(k) or "").lower() for k in ("id", "name", "real_name", "display_name", "email")]
        if not q or any(q in h for h in hay):
            rows.append(u)
    rows = rows[:max(1, _int(a.get("limit"), 100))]
    return _ok(users=[_user(u) for u in rows])


@tool("slack_list_channel_members")
def slack_list_channel_members(a):
    c = _resolve_channel(a.get("channel") or a.get("channel_id"))
    if not c:
        return _fail(f"channel_not_found: {a.get('channel') or a.get('channel_id')!r}")
    try:
        mem = json.loads(c.get("members_json") or "[]")
    except Exception:
        mem = []
    return _ok(members=mem, response_metadata={"next_cursor": ""})


@tool("slack_read_user_profile")
def slack_read_user_profile(a):
    uid = a.get("user_id") or a.get("user")
    u = _users().get(uid)
    if not u:
        return _fail("user_not_found")
    return _ok(user=_user(u))


@tool("slack_health")
def slack_health(a):
    return "slack is running and healthy.\nDatabase: postgresql - Connected: True"


# ---------------------------------------------------------------- writes

def _default_user():
    us = _users_list()
    return us[0]["id"] if us else None


def _new_ts():
    """Wall-clock ts with microseconds, as the platform stamps a posted message."""
    t = time.time()
    return f"{int(t)}.{int((t - int(t)) * 1e6):06d}"


@tool("slack_send_message")
def slack_send_message(a):
    ch = a.get("channel") or a.get("channel_id")
    c = _resolve_channel(ch)
    if not c:
        return _fail(f"channel_not_found: {ch!r}")
    text = a.get("text") if a.get("text") is not None else a.get("message")
    uid = a.get("user") or a.get("user_id") or _default_user()
    ts = _new_ts()
    tts = str(a.get("thread_ts") or "") or None
    parent = None
    if tts:
        par = db.rows(f"select id from slack.slack_messages where channel_id = {db.lit(c['id'])} and ts = {db.lit(tts)} limit 1")
        parent = par[0]["id"] if par else None
    mid = uuid.uuid4().hex
    db.execute(
        "insert into slack.slack_messages (id, ts, text, type, user_id, channel_id, created_at, files_json, reply_count, "
        "latest_reply, reactions_json, attachments_json, metadata_json, thread_parent_id, thread_ts_legacy, "
        "reply_users_count, is_activity_message) values "
        f"({db.lit(mid)}, {db.lit(ts)}, {db.lit(text)}, 'message', {db.lit(uid)}, {db.lit(c['id'])}, "
        f"to_char(to_timestamp({ts}) at time zone 'UTC', 'YYYY-MM-DD\"T\"HH24:MI:SS\"+00:00\"'), '[]', 0, NULL, '[]', '[]', "
        f"'{{}}', {db.lit(parent)}, {db.lit(tts)}, 0, false)")
    if parent:
        db.execute(
            "update slack.slack_messages p set reply_count = (select count(*) from slack.slack_messages r where "
            f"r.thread_parent_id = p.id or (r.thread_ts_legacy = p.ts and r.id <> p.id and r.channel_id = p.channel_id)), "
            "reply_users_count = (select count(distinct r.user_id) from slack.slack_messages r where "
            f"r.thread_parent_id = p.id or (r.thread_ts_legacy = p.ts and r.id <> p.id and r.channel_id = p.channel_id)), "
            f"latest_reply = {db.lit(ts)} where p.id = {db.lit(parent)}")
    return _ok(ts=ts, channel=c["id"], message={"text": text, "user": uid})


@tool("slack_conversations_add_message")
def slack_conversations_add_message(a):
    return slack_send_message({"channel": a.get("channel_id"), "text": a.get("payload"), "thread_ts": a.get("thread_ts"),
                               "user": a.get("user_id")})


@tool("slack_create_conversation")
def slack_create_conversation(a):
    """Measured: {"ok": true, "channel": {id: "D" + 10 hex (is_im) or "C"..., name, flags, num_members 0, created,
    creator when given}}."""
    is_im = bool(a.get("is_im"))
    cid = ("D" if is_im else "C") + uuid.uuid4().hex[:10].upper()
    now = int(time.time())
    mem = json.dumps(list(a.get("user_ids") or []))
    cr = a.get("creator")
    db.execute("insert into slack.slack_channels (id, name, is_im, topic, is_mpim, purpose, created_ts, creator_id, is_channel, "
               "is_general, is_private, is_archived, num_members, members_json) values "
               f"({db.lit(cid)}, {db.lit(a.get('name') or cid)}, {db.lit(is_im)}, '', false, '', {now}, {db.lit(cr)}, "
               f"{db.lit(not is_im)}, false, {db.lit(bool(a.get('is_private')))}, false, 0, {db.lit(mem)})")
    o = {"id": cid, "name": a.get("name") or cid, "is_channel": not is_im, "is_private": bool(a.get("is_private")),
         "is_im": is_im, "is_mpim": False, "is_archived": False, "is_general": False, "num_members": 0, "created": now}
    if cr:
        o["creator"] = cr
    return _ok(channel=o)
