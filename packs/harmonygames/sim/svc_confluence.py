"""Confluence tools for the local hg MCP server, fitted to recorded platform outputs.

Measured platform behaviour of confluence_search (14 of 14 recorded result sets reproduced, 13 of 14 orders):
- `text` is one search term; CQL supports `text ~ "..."` terms joined by AND / OR and `lastmodified` comparisons;
  any other field (title ~, space =, ...) makes the search return nothing.
- A term matches a page when every word in it matches a word of the page (title + body with tags removed, split on
  non-alphanumerics): words of 1-2 characters must equal a page word; longer words, with a plural s/es/ies dropped,
  must start a page word ("tools" finds "tool", "miss" finds "Mission", "UA" finds "Growth/UA" but not "usual").
- Results rank by the number of distinct terms matched, then updated_at desc. Only current pages. Default limit 25.
"""
import html, json, re, uuid
from datetime import datetime, timezone

import db
from registry import ToolError, ctx, tool

PCOLS = "id, space_id, parent_id, title, body_format, status, version, author_id, created_at, updated_at"


def _now():
    s = ctx()["now"].replace("Z", "+00:00")
    d = datetime.fromisoformat(s)
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def _iso():
    return _now().astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _int(v, d):
    try:
        return int(v) if v is not None else d
    except (TypeError, ValueError):
        return d


def _stem(w):
    for suf in ("ies", "es", "s"):
        if w.endswith(suf) and len(w) > len(suf) + 2:
            return w[:-len(suf)] + ("y" if suf == "ies" else "")
    return w


def _tokens(p):
    text = html.unescape(re.sub(r"<[^>]+>", " ", p.get("body") or ""))
    return {t.lower() for t in re.findall(r"[0-9A-Za-z]+", (p.get("title") or "") + " " + text)}


def _term_hit(term, toks):
    words = [w.lower() for w in re.findall(r"[0-9A-Za-z]+", term)]
    if not words:
        return False
    for w in words:
        if len(w) < 3:
            if w not in toks:
                return False
        else:
            s = _stem(w)
            if not any(t.startswith(s) for t in toks):
                return False
    return True


def _parse_cql(cql):
    """Returns (terms, op, date_conds) or None when the query uses a field the platform does not support."""
    s = cql.strip()
    s = re.sub(r"\border\s+by\b.*$", "", s, flags=re.I).strip()
    s = re.sub(r"\btype\s*=\s*\"?page\"?", "", s, flags=re.I)
    parts = re.split(r"\s+(AND|OR)\s+", s, flags=re.I)
    terms, dates, ops = [], [], []
    for i, part in enumerate(parts):
        if i % 2 == 1:
            ops.append(part.upper())
            continue
        part = part.strip().strip("()").strip()
        if not part:
            continue
        m = re.fullmatch(r'(text|siteSearch)\s*~\s*"([^"]*)"', part, flags=re.I)
        if m:
            terms.append(m.group(2))
            continue
        m = re.fullmatch(r'(lastmodified|lastModified|created)\s*(>=|<=|>|<|=)\s*"?([0-9T:\-Z+ ]+)"?', part, flags=re.I)
        if m:
            dates.append(("updated_at" if m.group(1).lower() == "lastmodified" else "created_at", m.group(2), m.group(3).strip()))
            continue
        return None
    op = "AND" if ops and all(o == "AND" for o in ops) else ("OR" if ops else "AND")
    if terms and dates and op == "OR":
        op = "AND"
    return terms, op, dates


def _pages():
    return db.rows("select p.*, length(p.body) as body_length from confluence.confluence_pages p where p.status = 'current'")


def _result(p):
    return {"id": p["id"], "space_id": p["space_id"], "parent_id": p["parent_id"], "title": p["title"],
            "body_format": p["body_format"], "status": p["status"], "version": p["version"], "author_id": p["author_id"],
            "created_at": p["created_at"], "updated_at": p["updated_at"], "body_length": p["body_length"]}


def _cmp(v, op, x):
    """A date-only bound means midnight UTC ("> 2025-09-01" keeps a page edited at 13:55 that day)."""
    v, x = str(v or ""), str(x).replace(" ", "T")
    if op == "=":
        return v[:10] == x[:10]
    if len(x) == 10:
        x += "T00:00:00Z"
    return {">=": v >= x, ">": v > x, "<=": v <= x, "<": v < x}[op]


@tool("confluence_search")
def confluence_search(a):
    lim = max(1, min(_int(a.get("limit"), 25), 250))
    off = _int(a.get("offset") or a.get("start"), 0)
    terms, op, dates = [], "AND", []
    if a.get("cql"):
        parsed = _parse_cql(a["cql"])
        if parsed is None:
            return {"total_count": 0, "limit": lim, "offset": off, "has_more": False, "results": []}
        terms, op, dates = parsed
    if a.get("text"):
        terms = terms + [a["text"]]
    space = a.get("space") or a.get("spaceKey")
    sp_ids = None
    if space:
        sp_ids = {r["id"] for r in db.rows("select id from confluence.confluence_spaces where id = "
                                            f"{db.lit(space)} or lower(key) = lower({db.lit(space)})")}
    hits = []
    for p in _pages():
        if sp_ids is not None and p["space_id"] not in sp_ids:
            continue
        if not all(_cmp(p[col], o, x) for col, o, x in dates):
            continue
        n = 0
        if terms:
            toks = _tokens(p)
            hs = [_term_hit(t, toks) for t in terms]
            if not (all(hs) if op == "AND" else any(hs)):
                continue
            n = sum(hs)
        hits.append((n, p["updated_at"], p))
    hits.sort(key=lambda h: (h[0], h[1]), reverse=True)
    page = [_result(h[2]) for h in hits[off:off + lim]]
    return {"total_count": len(hits), "limit": lim, "offset": off, "has_more": off + lim < len(hits), "results": page}


def _page(pid):
    rows = db.rows(f"select {PCOLS}, body from confluence.confluence_pages where id = {db.lit(pid)}")
    if not rows:
        raise ToolError({"error": {"code": 404, "message": f"Page not found: {pid}", "status": "NOT_FOUND"}})
    r = rows[0]
    return {"id": r["id"], "space_id": r["space_id"], "parent_id": r["parent_id"], "title": r["title"], "body": r["body"],
            "body_format": r["body_format"], "status": r["status"], "version": r["version"], "author_id": r["author_id"],
            "created_at": r["created_at"], "updated_at": r["updated_at"]}


@tool("confluence_get_page")
def confluence_get_page(a):
    return _page(a.get("page_id") or a.get("id") or a.get("pageId"))


@tool("confluence_list_comments")
def confluence_list_comments(a):
    pid = a.get("page_id") or a.get("pageId")
    _page(pid)
    return db.rows("select id, page_id, author_id, parent_id, body, created_at, updated_at from confluence.confluence_comments "
                   f"where page_id = {db.lit(pid)} order by created_at, id")


@tool("confluence_get_page_children")
def confluence_get_page_children(a):
    pid = a.get("page_id") or a.get("pageId")
    _page(pid)
    rows = db.rows(f"select {PCOLS}, length(body) as body_length from confluence.confluence_pages where parent_id = {db.lit(pid)} "
                   "and status = 'current' order by title, id")
    return [_result(r) for r in rows]


@tool("confluence_list_pages")
def confluence_list_pages(a):
    w = ["status = 'current'"]
    sp = a.get("space") or a.get("space_id")
    if sp:
        w.append(f"space_id in (select id from confluence.confluence_spaces where id = {db.lit(sp)} or lower(key) = lower({db.lit(sp)}))")
    lim = max(1, min(_int(a.get("limit"), 25), 250))
    rows = db.rows(f"select {PCOLS}, length(body) as body_length from confluence.confluence_pages where {' and '.join(w)} "
                   f"order by updated_at desc, id limit {lim}")
    return [_result(r) for r in rows]


@tool("confluence_list_spaces")
def confluence_list_spaces(a):
    return db.rows("select id, key, name, type, status, description, homepage_id, created_at, updated_at "
                   "from confluence.confluence_spaces order by key")


@tool("confluence_get_space")
def confluence_get_space(a):
    sp = a.get("space") or a.get("space_id") or a.get("key")
    rows = db.rows("select id, key, name, type, status, description, homepage_id, created_at, updated_at from confluence.confluence_spaces "
                   f"where id = {db.lit(sp)} or lower(key) = lower({db.lit(sp)})")
    if not rows:
        raise ToolError({"error": {"code": 404, "message": f"Space not found: {sp}", "status": "NOT_FOUND"}})
    return rows[0]


@tool("confluence_list_labels")
def confluence_list_labels(a):
    pid = a.get("page_id")
    return db.rows(f"select id, page_id, name, prefix, created_at from confluence.confluence_labels where page_id = {db.lit(pid)} order by name")


@tool("confluence_get_page_history")
def confluence_get_page_history(a):
    pid = a.get("page_id")
    _page(pid)
    return db.rows("select id, page_id, number, title, author_id, message, created_at from confluence.confluence_page_versions "
                   f"where page_id = {db.lit(pid)} order by number desc")


def _me_user():
    r = db.rows(f"select id from confluence.confluence_users where lower(email) = lower({db.lit(ctx()['persona'])}) limit 1")
    return r[0]["id"] if r else None


@tool("confluence_get_current_user")
def confluence_get_current_user(a):
    r = db.rows(f"select id, account_id, email, display_name, is_active from confluence.confluence_users "
                f"where lower(email) = lower({db.lit(ctx()['persona'])}) limit 1")
    if not r:
        raise ToolError({"error": {"code": 404, "message": "User not found", "status": "NOT_FOUND"}})
    return r[0]


@tool("confluence_add_comment")
def confluence_add_comment(a):
    pid = a.get("page_id") or a.get("pageId")
    _page(pid)
    if not a.get("body"):
        raise ToolError({"error": {"code": 400, "message": "body is required", "status": "INVALID_ARGUMENT"}})
    cid = "comment_" + uuid.uuid4().hex
    now = _iso()
    db.execute("insert into confluence.confluence_comments (id, page_id, author_id, parent_id, body, created_at, updated_at) values "
               f"({db.lit(cid)}, {db.lit(pid)}, {db.lit(_me_user())}, {db.lit(a.get('parent_id') or a.get('parentId'))}, "
               f"{db.lit(a['body'])}, {db.lit(now)}, {db.lit(now)})")
    return db.rows(f"select id, page_id, author_id, parent_id, body, created_at, updated_at from confluence.confluence_comments where id = {db.lit(cid)}")[0]


@tool("confluence_create_page")
def confluence_create_page(a):
    sp = a.get("space") or a.get("space_id")
    srow = db.rows(f"select id from confluence.confluence_spaces where id = {db.lit(sp)} or lower(key) = lower({db.lit(sp)})")
    if not srow:
        raise ToolError({"error": {"code": 404, "message": f"Space not found: {sp}", "status": "NOT_FOUND"}})
    pid = "page_" + uuid.uuid4().hex
    now = _iso()
    me = _me_user()
    fmt = a.get("bodyFormat") or "storage"
    db.execute("insert into confluence.confluence_pages (id, space_id, parent_id, title, body, body_format, status, version, author_id, "
               f"created_at, updated_at) values ({db.lit(pid)}, {db.lit(srow[0]['id'])}, {db.lit(a.get('parentId') or a.get('parent_id'))}, "
               f"{db.lit(a.get('title'))}, {db.lit(a.get('body') or '')}, {db.lit(fmt)}, 'current', 1, {db.lit(me)}, {db.lit(now)}, {db.lit(now)})")
    db.execute("insert into confluence.confluence_page_versions (id, page_id, number, title, body, author_id, message, created_at, synthesized) "
               f"values ({db.lit('ver_' + uuid.uuid4().hex[:16])}, {db.lit(pid)}, 1, {db.lit(a.get('title'))}, {db.lit(a.get('body') or '')}, "
               f"{db.lit(me)}, NULL, {db.lit(now)}, false)")
    return _page(pid)


@tool("confluence_update_page")
def confluence_update_page(a):
    pid = a.get("page_id") or a.get("pageId") or a.get("id")
    p = _page(pid)
    title = a.get("title") or p["title"]
    body = a.get("body") if a.get("body") is not None else ""
    if a.get("body") is None:
        body = db.rows(f"select body from confluence.confluence_pages where id = {db.lit(pid)}")[0]["body"]
    v = (p["version"] or 1) + 1
    now = _iso()
    me = _me_user()
    db.execute(f"update confluence.confluence_pages set title = {db.lit(title)}, body = {db.lit(body)}, version = {v}, "
               f"updated_at = {db.lit(now)} where id = {db.lit(pid)}")
    db.execute("insert into confluence.confluence_page_versions (id, page_id, number, title, body, author_id, message, created_at, synthesized) "
               f"values ({db.lit('ver_' + uuid.uuid4().hex[:16])}, {db.lit(pid)}, {v}, {db.lit(title)}, {db.lit(body)}, {db.lit(me)}, "
               f"{db.lit(a.get('message'))}, {db.lit(now)}, false)")
    return _page(pid)
