"""Slack tools for the StarPM simulator: the platform returns markdown text inside the JSON result.

Measured on the golden corpora (v4-StarPM):
- messages flagged is_activity_message are invisible (read, search and context);
- times render in America/Los_Angeles with the zone abbreviation (PDT), although the universe zone is Chicago;
- search: every bare word must occur (case-insensitive substring) in the text, quoted phrases whole; newest first;
  default limit 20; cursor base64("offset:N"); each hit carries up to 10 top-level channel messages before and after,
  and a message already printed in full is later printed as "[See result above]";
- read_channel: newest first, all visible messages including replies, default limit 100, cursor "<ts>|<id>";
- pagination_info for the last page is the literal text "End of results - No more pages available.\\n".
"""
import base64, json, os, re, time
from datetime import datetime, timezone

try:
    from zoneinfo import ZoneInfo
    _LA = ZoneInfo("America/Los_Angeles")
except Exception:  # pragma: no cover
    _LA = None

import db
from registry import ToolError, ctx, tool

END = "End of results - No more pages available.\\n"
HOST = "https://synthetic.slack.com"
_CACHE = {}


def _cached(key, fn):
    k = (key, os.environ.get("HG_DB"))
    if k not in _CACHE:
        _CACHE[k] = fn()
    return _CACHE[k]


def _users():
    return _cached("users", lambda: {r["id"]: r for r in db.rows("select * from slack.slack_users")})


def _channels():
    return {r["id"]: r for r in db.rows("select * from slack.slack_channels")}


def _me():
    p = (os.environ.get("HG_PERSONA") or "").lower()
    for u in _users().values():
        if (u.get("email") or "").lower() == p:
            return u
    return None


def _uname(uid):
    u = _users().get(uid)
    if not u:
        return uid or "Unknown"
    return u.get("real_name") or u.get("display_name") or u.get("name") or uid


def _t(ts):
    d = datetime.fromtimestamp(float(ts), tz=timezone.utc)
    if _LA:
        d = d.astimezone(_LA)
        return d.strftime("%Y-%m-%d %H:%M:%S ") + d.tzname()
    return d.strftime("%Y-%m-%d %H:%M:%S UTC")


def _plink(cid, ts):
    return f"{HOST}/archives/{cid}/p{str(ts).replace('.', '')}"


def _cname(c):
    if c.get("is_im"):
        return "DM"
    return "#" + (c.get("name") or c["id"])


VISIBLE = "not coalesce(m.is_activity_message, false)"


def _visible_channel_ids(private_ok):
    me = _me()
    out = []
    for c in _channels().values():
        is_priv = c.get("is_private") or c.get("is_im") or c.get("is_mpim")
        if not is_priv:
            out.append(c["id"])
        elif private_ok and me and me["id"] in (c.get("members_json") or ""):
            out.append(c["id"])
    return out


def _resolve_channel(v):
    s = str(v or "").strip()
    m = re.match(r"^<#([A-Z0-9]+)(\|[^>]*)?>$", s)
    if m:
        s = m.group(1)
    chans = _channels()
    if s in chans:
        return chans[s]
    n = s.lstrip("#").lower()
    for c in chans.values():
        if (c.get("name") or "").lstrip("#").lower() == n:
            return c
    return None


def _resolve_user(v):
    s = str(v or "").strip().strip("<>").lstrip("@")
    us = _users()
    if s in us:
        return us[s]
    sl = s.lower()
    for u in us.values():
        if sl in ((u.get("name") or "").lower(), (u.get("real_name") or "").lower(),
                  (u.get("display_name") or "").lower(), (u.get("email") or "").lower()):
            return u
    for u in us.values():
        if sl and sl == (u.get("real_name") or "").lower().split(" ")[0]:
            return u
    return None


def _dm_for(uid, create=True):
    """The persona's DM channel with a user (platform ids are D + 10 random hex; here a stable hash of the pair)."""
    me = _me()
    mid = me["id"] if me else None
    for c in _channels().values():
        if c.get("is_im"):
            mem = c.get("members_json") or ""
            if uid in mem and (mid is None or mid in mem or mid == uid):
                return c
    import hashlib
    cid = "D" + hashlib.md5(f"{mid}|{uid}".encode()).hexdigest()[:10].upper()
    mem = json.dumps([x for x in (mid, uid) if x])
    if not create:  # a read never writes: an unopened DM reads as empty under the id it will get
        return {"id": cid, "name": cid, "is_im": True, "is_private": True, "members_json": mem}
    db.execute("insert into slack.slack_channels (id, name, is_channel, is_private, is_im, is_mpim, is_archived, is_general, "
               "num_members, topic, purpose, created_ts, creator_id, members_json, is_shared, is_ext_shared) values "
               f"({db.lit(cid)}, {db.lit(cid)}, false, true, true, false, false, false, {2 if mid and mid != uid else 1}, '', '', "
               f"{_clock_epoch()}, {db.lit(mid)}, {db.lit(mem)}, false, false)")
    return _channels()[cid]


def _target(v, create=False):
    """A channel from an id, a mention or a name; a user id or mention gives the DM (opened by a write)."""
    c = _resolve_channel(v)
    if c:
        return c
    s = str(v or "").strip()
    m = re.match(r"^<@([A-Z0-9]+)(\|[^>]*)?>$", s)
    uid = m.group(1) if m else s
    if uid in _users():
        return _dm_for(uid, create)
    return None


def _like(t):
    return "%" + t.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"


def _offset(cur):
    if not cur:
        return 0
    try:
        s = base64.b64decode(cur + "=" * (-len(cur) % 4)).decode()
        m = re.match(r"offset:(\d+)", s)
        if m:
            return int(m.group(1))
    except Exception:
        pass
    return 0


def _cursor(off):
    return base64.b64encode(f"offset:{off}".encode()).decode()


def _limit(a, default=20, cap=None):
    try:
        n = int(a.get("limit")) if a.get("limit") is not None else default
    except (TypeError, ValueError):
        n = default
    n = max(1, n)
    return min(n, cap) if cap else n


def _parse_query(q):
    f = {"terms": [], "in": [], "from": [], "after": [], "before": [], "on": [], "during": [], "neg": [], "has": [],
         "is": []}
    for tok in re.findall(r'-?"[^"]*"|\S+', q or ""):
        m = re.match(r'^(-?)(after|before|on|during|in|from|is|has|to|with):(.+)$', tok, re.I)
        if m:
            neg, k, v = m.groups()
            k = k.lower()
            if k in f and not neg:
                f[k].append(v.strip('"'))
            continue
        if tok.startswith("-") and len(tok) > 1:
            f["neg"].append(tok[1:].strip('"'))
        elif tok.startswith('"'):
            ph = tok.strip('"')
            ph and f["terms"].append(ph)
        else:
            f["terms"].append(tok)
    return f


def _day(v):
    m = re.match(r"^(\d{4})-(\d{1,2})-(\d{1,2})", v.strip())
    return f"{int(m.group(1)):04d}-{int(m.group(2)):02d}-{int(m.group(3)):02d}" if m else None


LOCAL = "(to_timestamp(m.ts::numeric) at time zone 'America/Los_Angeles')"


def _search(a, private_ok):
    q = a.get("query", "")
    f = _parse_query(q)
    w = [VISIBLE]
    cids = _visible_channel_ids(private_ok)
    w.append("m.channel_id in (" + ",".join(db.lit(c) for c in cids) + ")" if cids else "false")
    # measured: in: takes only a channel mention or id (<#C001>); names, even "#maintenance", are an error.
    # from: takes only a user mention or id (<@U...>); a bare name is an error.
    for v in f["in"]:
        m = re.match(r"^<#([A-Z0-9]+)(\|[^>]*)?>$", v) or re.match(r"^([CDG][A-Z0-9]{2,})$", v)
        c = _channels().get(m.group(1)) if m else None
        if not c:
            raise ToolError({"error": f"invalid_channel:{v}"})
        w.append(f"m.channel_id = {db.lit(c['id'])}")
    if f["from"]:
        parts = []
        for v in f["from"]:
            m = re.match(r"^<@([A-Z0-9]+)(\|[^>]*)?>$", v) or re.match(r"^(U[A-Z0-9]{4,})$", v)
            u = _users().get(m.group(1)) if m else None
            if not u:
                raise ToolError({"error": f"invalid_user:{v}"})
            parts.append(f"m.user_id = {db.lit(u['id'])}")
        w.append("(" + " or ".join(parts) + ")")
    for k, op in (("after", ">"), ("before", "<"), ("on", "=")):
        for v in f[k]:
            d = _day(v)
            if d:
                w.append(f"{LOCAL}::date {op} {db.lit(d)}::date")
    for t in f["terms"]:
        w.append(f"coalesce(m.text,'') ilike {db.lit(_like(t))}")
    for t in f["neg"]:
        w.append(f"coalesce(m.text,'') not ilike {db.lit(_like(t))}")
    order = "asc" if str(a.get("sort_dir", "")).lower() == "asc" else "desc"
    return db.rows("select m.* from slack.slack_messages m where " + " and ".join(w)
                   + f" order by m.ts::numeric {order}, m.id {order}")


def _ctx_rows(cid):
    return db.rows(f"select m.ts, m.id, m.user_id, m.text from slack.slack_messages m where m.channel_id = {db.lit(cid)} "
                   f"and {VISIBLE} and (m.thread_parent_id is null or m.thread_parent_id = '') order by m.ts::numeric, m.id")


def _thread_ctx_rows(parent_id):
    """A reply's context: its parent and the parent's other direct replies, oldest first (activity flags ignored)."""
    return db.rows(f"select m.ts, m.id, m.user_id, m.text from slack.slack_messages m where m.id = {db.lit(parent_id)} "
                   f"or m.thread_parent_id = {db.lit(parent_id)} order by m.ts::numeric, m.id")


def _search_text(a, private_ok):
    q = a.get("query", "")
    ct = str(a.get("content_types") or "messages").lower()
    if "message" not in ct:
        return {"results": f"# Search Results for: {q}\n\n## Files (0 results)", "pagination_info": END}
    rows = _search(a, private_ok)
    n = _limit(a, 20, 20)
    off = _offset(a.get("cursor"))
    page = rows[off:off + n]
    total = len(page)
    out = [f"# Search Results for: {q}\n\n## Messages ({total} results)"]
    printed = set()
    include_ctx = a.get("include_context", True) is not False
    chans = _channels()
    ctx_cache = {}
    blocks = []
    for i, m in enumerate(page, 1):
        c = chans.get(m["channel_id"], {"id": m["channel_id"], "name": m["channel_id"]})
        b = [f"### Result {i} of {total}",
             f"Channel: {_cname(c)} (ID: {c['id']})",
             f"From: {_uname(m['user_id'])} (ID: {m['user_id']}) ",
             f"Time: {_t(m['ts'])}",
             f"Message_ts: {m['ts']}",
             f"Permalink: [link]({_plink(c['id'], m['ts'])}"
             + (f"?thread_ts={m['thread_ts_legacy']}&cid={c['id']}" if m.get("thread_parent_id") and m.get("thread_ts_legacy") else "")
             + ")",
             "Text: ",
             m.get("text") or ""]
        printed.add(m["ts"] + "|" + m["channel_id"])
        if include_ctx:
            if m.get("thread_parent_id"):
                crow = _thread_ctx_rows(m["thread_parent_id"])
            else:
                if c["id"] not in ctx_cache:
                    ctx_cache[c["id"]] = _ctx_rows(c["id"])
                crow = ctx_cache[c["id"]]
            key = float(m["ts"])
            before = [x for x in crow if float(x["ts"]) < key or (float(x["ts"]) == key and x["id"] < m["id"])][-10:]
            after = [x for x in crow if float(x["ts"]) > key or (float(x["ts"]) == key and x["id"] > m["id"])][:10]
            for label, lst in (("Context before: ", before), ("Context after: ", after)):
                if not lst:
                    continue
                b.append(label)
                for x in lst:
                    k = x["ts"] + "|" + c["id"]
                    if k in printed:
                        b.append(f"- [See result above] From: {_uname(x['user_id'])} (ID: {x['user_id']}) Message_ts: {x['ts']}")
                    else:
                        printed.add(k)
                        b.append(f"- From: {_uname(x['user_id'])} (ID: {x['user_id']}) ")
                        b.append(f"  Message_ts: {x['ts']}")
                        b.append(f"  {x.get('text') or ''}")
        blocks.append("\n".join(b) + "\n\n---\n")
    if blocks:
        out.append("\n".join(blocks))
    more = off + n < len(rows)
    return {"results": "\n".join(out),
            "pagination_info": (f"For the next page of results use cursor `{_cursor(off + n)}`\n" if more else END)}


@tool("slack_search_public")
def slack_search_public(a):
    return _search_text(a, private_ok=False)


@tool("slack_search_public_and_private")
def slack_search_public_and_private(a):
    return _search_text(a, private_ok=True)


def _ctype(c):
    if c.get("is_im"):
        return "im"
    if c.get("is_mpim"):
        return "mpim"
    return "private_channel" if c.get("is_private") else "public_channel"


@tool("slack_search_channels")
def slack_search_channels(a):
    q = a.get("query", "") or ""
    ql = q.lower().lstrip("#")
    me = _me()
    rows = []
    for c in sorted(_channels().values(), key=lambda c: (c.get("name") or "").lstrip("#").lower()):
        if c.get("is_im") or c.get("is_mpim"):
            continue
        if c.get("is_private") and not (me and me["id"] in (c.get("members_json") or "")):
            continue
        if c.get("is_archived") and not a.get("include_archived"):
            continue
        name = (c.get("name") or "").lstrip("#").lower()
        hay = name + " " + (c.get("topic") or "").lower() + " " + (c.get("purpose") or "").lower()
        if ql and ql not in hay:
            continue
        rows.append(c)
    n = _limit(a, 20)
    off = _offset(a.get("cursor"))
    page = rows[off:off + n]
    out = [f"# Search Results for: {q}\n\n## Channels ({len(page)} results)"]
    blocks = []
    for i, c in enumerate(page, 1):
        cr = c.get("creator_id")
        b = [f"### Result {i} of {len(page)}", f"Name: {_cname(c)}"]
        if cr:
            b.append(f"Creator: {_uname(cr)} (<@{cr}|{_uname(cr)}>)")
        if c.get("created_ts"):
            b.append(f"Created: {_t(c['created_ts'])}")
        b.append(f"Permalink: [link]({HOST}/archives/{c['id']})")
        if c.get("topic"):
            b.append(f"Topic: {c['topic']}")
        if c.get("purpose"):
            b.append(f"Purpose: {c['purpose']}")
        b.append(f"Is Archived: {'true' if c.get('is_archived') else 'false'}")
        b.append(f"Channel Type: {_ctype(c)}")
        blocks.append("\n".join(b) + "\n\n---\n")
    if blocks:
        out.append("\n".join(blocks))
    more = off + n < len(rows)
    return {"results": "\n".join(out),
            "pagination_info": (f"For the next page of results use cursor `{_cursor(off + n)}`\n" if more else END)}


@tool("slack_search_users")
def slack_search_users(a):
    q = a.get("query", "") or ""
    ql = q.lower().lstrip("@")
    rows = []
    for u in sorted(_users().values(), key=lambda u: u["id"]):
        if u.get("deleted"):
            continue
        hay = " ".join((u.get(k) or "").lower() for k in ("name", "real_name", "display_name", "email", "title"))
        if ql and not all(t in hay for t in ql.split()):
            continue
        rows.append(u)
    n = _limit(a, 20)
    off = _offset(a.get("cursor"))
    page = rows[off:off + n]
    out = [f"# Search Results for: {q}\n\n## Users ({len(page)} results)"]
    blocks = []
    for i, u in enumerate(page, 1):
        b = [f"### Result {i} of {len(page)}", f"Name: {_uname(u['id'])}", f"User ID: {u['id']}"]
        if u.get("title"):
            b.append(f"Title: {u['title']}")
        if u.get("email"):
            b.append(f"Email: {u['email']}")
        if u.get("timezone"):
            b.append(f"Timezone: {u['timezone']}")
        b.append(f"Permalink: [link]({HOST}/team/{u['id']})")
        blocks.append("\n".join(b) + "\n\n---\n")
    if blocks:
        out.append("\n".join(blocks))
    more = off + n < len(rows)
    return {"results": "\n".join(out),
            "pagination_info": (f"For the next page of results use cursor `{_cursor(off + n)}`\n" if more else END)}


@tool("slack_read_channel")
def slack_read_channel(a):
    c = _target(a.get("channel_id"))
    if not c:
        raise ToolError({"error": "channel_not_found"})
    rows = db.rows(f"select m.ts, m.id, m.user_id, m.text from slack.slack_messages m where m.channel_id = {db.lit(c['id'])} "
                   f"and {VISIBLE} order by m.ts::numeric desc, m.id desc")
    n = _limit(a, 100)
    off = 0
    cur = a.get("cursor")
    if cur:
        if "|" in cur:
            ts, mid = cur.split("|", 1)
            for i, r in enumerate(rows):
                if r["ts"] == ts and r["id"] == mid:
                    off = i + 1
                    break
    page = rows[off:off + n]
    blocks = [f"=== Message from {_uname(m['user_id'])} ({m['user_id']}) at {_t(m['ts'])} === \nMessage TS: {m['ts']}\n"
              f"{m.get('text') or ''}\n" for m in page]
    text = f"Channel: {_cname(c)} ({c['id']})\n" + ("\n" + "\n".join(blocks) if blocks else "")
    more = off + n < len(rows)
    return {"messages": text,
            "pagination_info": (f"For the next page of results use cursor `{page[-1]['ts']}|{page[-1]['id']}`\n"
                                if more and page else END)}


@tool("slack_read_thread")
def slack_read_thread(a):
    c = _resolve_channel(a.get("channel_id"))
    if not c:
        raise ToolError({"error": "channel_not_found"})
    ts = str(a.get("message_ts") or "")
    par = db.rows(f"select * from slack.slack_messages m where m.channel_id = {db.lit(c['id'])} and m.ts = {db.lit(ts)} limit 1")
    if not par:
        raise ToolError({"error": "thread_not_found"})
    p = par[0]
    reps = db.rows(f"select * from slack.slack_messages m where m.channel_id = {db.lit(c['id'])} and "
                   f"(m.thread_parent_id = {db.lit(p['id'])} or m.thread_ts_legacy = {db.lit(ts)}) and m.id <> {db.lit(p['id'])} "
                   f"order by m.ts::numeric, m.id")  # activity flags ignored, as in a search hit's thread context
    n = _limit(a, 100)
    reps = reps[:n]
    s = (f"=== THREAD PARENT MESSAGE ===\nFrom: {_uname(p['user_id'])} ({p['user_id']})\nTime: {_t(p['ts'])}\n"
         f"Message TS: {p['ts']}\n{p.get('text') or ''}\n\n=== THREAD REPLIES ({len(reps)} total) ===\n")
    for i, r in enumerate(reps, 1):
        s += (f"\n--- Reply {i} of {len(reps)} ---\nFrom: {_uname(r['user_id'])} ({r['user_id']})\nTime: {_t(r['ts'])}\n"
              f"Message TS: {r['ts']}\n{r.get('text') or ''}\n")
    return {"messages": s, "pagination_info": "There are no more messages available.\n"}


@tool("slack_read_user_profile")
def slack_read_user_profile(a):
    """Measured: {"result": "User ID: ...\nUsername: ...\n...Restricted: No\n"} (the persona when user_id is omitted)."""
    uid = a.get("user_id") or (_me() or {}).get("id")
    u = _users().get(uid) or _resolve_user(uid)
    if not u:
        raise ToolError({"error": "user_not_found"})
    yn = lambda v: "Yes" if v else "No"
    status = " ".join(x for x in (u.get("status_emoji"), u.get("status_text")) if x)
    lines = [f"User ID: {u['id']}", f"Username: {u.get('name') or ''}", f"Display Name: {u.get('display_name') or ''}",
             f"Real Name: {u.get('real_name') or ''}", f"Pronouns: {u.get('pronouns') or ''}", f"Title: {u.get('title') or ''}",
             f"Email: {u.get('email') or ''}", f"Organization Name: {u.get('organization_name') or ''}",
             f"Phone: {u.get('phone') or ''}", f"Status: {status}", f"Timezone: {u.get('timezone') or ''}"]
    if a.get("include_locale"):
        lines.append(f"Locale: {u.get('locale') or ''}")
    lines += [f"Admin: {yn(u.get('is_admin'))}", f"Owner: {yn(u.get('is_owner'))}", f"Bot: {yn(u.get('is_bot'))}",
              f"Restricted: {yn(u.get('is_restricted'))}"]
    return {"result": "\n".join(lines) + "\n"}


@tool("slack_list_channel_members")
def slack_list_channel_members(a):
    c = _resolve_channel(a.get("channel_id"))
    if not c:
        raise ToolError({"error": "channel_not_found"})
    try:
        mem = json.loads(c.get("members_json") or "[]")
    except Exception:
        mem = []
    lines = [f"# Members of {_cname(c)} ({len(mem)} members)", ""]
    for uid in mem:
        lines.append(f"- {_uname(uid)} ({uid})")
    return {"members": "\n".join(lines) + "\n", "pagination_info": END}


@tool("slack_health")
def slack_health(a):
    return "slack is running and healthy.\nDatabase: postgresql - Connected: True"


# ---------------------------------------------------------------- writes

def _clock_epoch():
    now = ctx()["now"] if os.environ.get("HG_NOW") else "2026-07-01T14:00:00Z"
    return int(datetime.strptime(now[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc).timestamp())


def _new_ts(cid):
    base = _clock_epoch()
    have = {r["ts"] for r in db.rows(f"select ts from slack.slack_messages where channel_id = {db.lit(cid)} "
                                     f"and ts like {db.lit(str(base) + '.%')}")}
    i = 0
    while f"{base}.{i:06d}" in have:
        i += 1
    return f"{base}.{i:06d}"


@tool("slack_send_message")
def slack_send_message(a):
    c = _target(a.get("channel_id"), create=True)
    if not c:
        raise ToolError({"error": "channel_not_found"})
    if not (a.get("message") or "").strip():
        raise ToolError({"error": "no_text"})
    me = _me()
    ts = _new_ts(c["id"])
    import uuid
    mid = uuid.uuid4().hex
    parent_id = None
    tts = a.get("thread_ts")
    if tts:
        par = db.rows(f"select id, reply_users_count from slack.slack_messages where channel_id = {db.lit(c['id'])} "
                      f"and ts = {db.lit(str(tts))} limit 1")
        if par:
            parent_id = par[0]["id"]
    db.execute(
        "insert into slack.slack_messages (id, ts, channel_id, type, user_id, text, thread_parent_id, thread_ts_legacy, "
        "reply_count, reply_users_count, latest_reply, is_activity_message, reactions_json, files_json, attachments_json, "
        f"created_at) values ({db.lit(mid)}, {db.lit(ts)}, {db.lit(c['id'])}, 'message', {db.lit(me['id'] if me else None)}, "
        f"{db.lit(a['message'])}, {db.lit(parent_id)}, {db.lit(str(tts) if parent_id else None)}, 0, 0, NULL, false, '[]', "
        f"'[]', '[]', to_timestamp({float(ts)}))")
    if parent_id:
        db.execute(f"update slack.slack_messages set reply_count = coalesce(reply_count,0) + 1, latest_reply = {db.lit(ts)} "
                   f"where id = {db.lit(parent_id)}")
    link = _plink(c["id"], ts) + (f"?thread_ts={tts}&cid={c['id']}" if tts else "")
    return {"channel_id": c["id"], "message_ts": ts, "permalink": link, "result": "Message sent."}


@tool("slack_send_message_draft")
def slack_send_message_draft(a):
    c = _target(a.get("channel_id"), create=True)
    if not c:
        raise ToolError({"error": "channel_not_found"})
    import uuid
    me = _me()
    did = "Dr" + uuid.uuid4().hex[:10].upper()
    db.execute(f"insert into slack.slack_drafts (id, channel_id, owner_id, text, thread_ts, created_ts) values "
               f"({db.lit(did)}, {db.lit(c['id'])}, {db.lit(me['id'] if me else None)}, {db.lit(a.get('message'))}, "
               f"{db.lit(a.get('thread_ts'))}, {_clock_epoch()})")
    if c.get("is_im"):
        other = next((u for u in json.loads(c.get("members_json") or "[]") if not me or u != me["id"]), None)
        name = _uname(other) if other else c["id"]
    else:
        name = (c.get("name") or c["id"]).lstrip("#")
    return {"channel_link": f"{HOST}/archives/{c['id']}", "widget_id": str(uuid.uuid4()), "draft_id": did,
            "channel_info": {"channel_id": c["id"], "name": name, "is_dm": bool(c.get("is_im"))},
            "result": "Draft message is created. They can edit it before sending."}


# ---------------------------------------------------------------- tools with no recorded calls (best-effort shapes)

@tool("slack_get_reactions")
def slack_get_reactions(a):
    c = _target(a.get("channel_id"))
    if not c:
        raise ToolError({"error": "channel_not_found"})
    rows = db.rows(f"select emoji_name, user_id from slack.slack_reactions where channel_id = {db.lit(c['id'])} "
                   f"and message_ts = {db.lit(str(a.get('message_ts')))} order by id")
    by = {}
    for r in rows:
        by.setdefault(r["emoji_name"], []).append(r["user_id"])
    if not by:
        return {"result": "No reactions found on this message."}
    return {"result": "\n".join(f":{k}: {len(v)} ({', '.join(_uname(u) for u in v)})" for k, v in by.items()) + "\n"}


@tool("slack_add_reaction")
def slack_add_reaction(a):
    c = _target(a.get("channel_id"))
    if not c:
        raise ToolError({"error": "channel_not_found"})
    me = _me()
    emoji = str(a.get("emoji") or "").strip(":")
    nid = (db.rows("select coalesce(max(id),0)+1 n from slack.slack_reactions")[0]["n"])
    db.execute(f"insert into slack.slack_reactions (id, channel_id, message_ts, emoji_name, user_id, created_ts) values "
               f"({nid}, {db.lit(c['id'])}, {db.lit(str(a.get('message_ts')))}, {db.lit(emoji)}, "
               f"{db.lit(me['id'] if me else None)}, {_clock_epoch()})")
    return {"result": f"Reaction :{emoji}: added."}


@tool("slack_schedule_message")
def slack_schedule_message(a):
    c = _target(a.get("channel_id"), create=True)
    if not c:
        raise ToolError({"error": "channel_not_found"})
    import uuid
    me = _me()
    sid = "Q" + uuid.uuid4().hex[:10].upper()
    post_at = int(a.get("post_at") or _clock_epoch() + 3600)
    try:
        db.execute(f"insert into slack.slack_scheduled_messages (id, channel_id, owner_id, text, post_at, thread_ts, "
                   f"reply_broadcast, status, created_ts) values ({db.lit(sid)}, {db.lit(c['id'])}, "
                   f"{db.lit(me['id'] if me else None)}, {db.lit(a.get('message'))}, {post_at}, {db.lit(a.get('thread_ts'))}, "
                   f"{db.lit(bool(a.get('reply_broadcast')))}, 'scheduled', {_clock_epoch()})")
    except RuntimeError:
        pass
    return {"channel_id": c["id"], "scheduled_message_id": sid, "post_at": post_at, "result": "Message scheduled."}


@tool("slack_search_emojis")
def slack_search_emojis(a):
    q = a.get("query", "")
    return {"results": f"# Search Results for: {q}\n\n## Emojis (0 results)", "pagination_info": END}


@tool("slack_read_file")
def slack_read_file(a):
    raise ToolError({"error": "file_not_found"})


@tool("slack_read_canvas")
def slack_read_canvas(a):
    rows = db.rows(f"select * from slack.slack_canvases where id = {db.lit(a.get('canvas_id'))}")
    if not rows:
        raise ToolError({"error": "canvas_not_found"})
    r = rows[0]
    return {"result": json.dumps(r, default=str)}
