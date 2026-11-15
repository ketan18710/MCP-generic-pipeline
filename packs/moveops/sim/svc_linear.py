"""Linear tools for the MoveOps simulator (linear_<verb>), fitted to the recorded platform outputs of the 42 MoveOps runs.

Tables: linear.linear_users, linear_teams, linear_team_memberships, linear_projects, linear_issues, linear_comments.
There is no workflow-state table: issues carry a bare state_id text (state_todo, state_in_progress, ...).

Measured platform behaviour:
- An issue is its stored row verbatim in a fixed key order (ISSUE below); labels / links / relations are the parsed
  labels_json / links_json / relations_json; identifier is NULL on every base row.
- list_issues: `query` is one case-insensitive substring of title or description (a phrase, not tokens: "Park
  Cleveland Austin Swift" finds nothing); project / team / assignee / state / label / parentId filters; order
  created_at descending; `limit` (default 50) with next_cursor = base64(next offset) without padding ("MTA" after 10)
  while more remain, else null; `offset` or that cursor (as `cursor` / `after`) starts a page.
- list_comments(issueId): the issue's comments, created_at ascending, stored keys verbatim.
- list_teams: updated_at descending (OPS 2026-04-21, TEAM_RELOC 2026-02-25, ENG 2026-02-01 matches the record).
- list_issue_statuses(team): [{"name": <state_id>, "issueCount": n}] over the team's issues, count descending.
- Writes act as one fixed Linear user, Alejandro Fuentes ("me" resolves to him and he authors comments in tasks whose
  personas differ); timestamps are the clock (second precision, Z).
  create_issue: id issue_<32 hex>, number = the team's max number + 1, identifier <TEAM KEY>-<number>, creator_id
  null, state_id the given text verbatim (default "Todo"), labels as given (default []), links / relations [].
  update_issue: given fields set, state verbatim, completed_at untouched, updated_at = clock.
  create_comment: id comment_<32 hex>, author the fixed user, is_edited false.
"""
import base64, json, os, uuid

import db
from registry import ToolError, ctx, tool

ME_ID = os.environ.get("HG_LINEAR_ME", "moveops_alejandro_fuentes")
ISSUE = ["id", "project_id", "team_id", "parent_id", "assignee_id", "creator_id", "state_id", "cycle_id", "identifier",
         "number", "title", "description", "priority", "estimate", "due_date", "started_at", "completed_at",
         "canceled_at", "archived_at", "time_in_status_minutes", "labels", "links", "relations", "is_archived",
         "created_at", "updated_at"]
JSONCOLS = {"labels": "labels_json", "links": "links_json", "relations": "relations_json"}
COMMENT = ["id", "issue_id", "author_id", "parent_id", "body", "is_edited", "created_at", "updated_at"]
TEAM = ["id", "name", "key", "description", "is_archived", "created_at", "updated_at"]
TS = "nullif({c},'')::timestamptz"


def _now():
    return ctx()["now"][:19] + "Z"


def _users():
    return db.rows("select * from linear.linear_users order by id")


def _teams():
    return db.rows("select * from linear.linear_teams")


def _jl(v):
    if v in (None, ""):
        return []
    if isinstance(v, list):
        return v
    try:
        o = json.loads(v)
    except Exception:
        return []
    return o if isinstance(o, list) else []


def _issue(r):
    return {k: (_jl(r.get(JSONCOLS[k])) if k in JSONCOLS else r.get(k)) for k in ISSUE}


def _find_user(v):
    if v in (None, ""):
        return None
    s = str(v).strip().lower().lstrip("@")
    us = _users()
    if s in ("me", "myself"):
        s = ME_ID.lower()
    for u in us:
        if s in (u["id"].lower(), (u.get("email") or "").lower(), (u.get("name") or "").lower(),
                 (u.get("display_name") or "").lower()):
            return u
    for u in us:
        if s == (u.get("email") or "").lower().split("@")[0]:
            return u
    return None


def _find_team(v):
    if v in (None, ""):
        return None
    s = str(v).strip().lower()
    for t in _teams():
        if s in (t["id"].lower(), (t.get("key") or "").lower(), (t.get("name") or "").lower()):
            return t
    return None


def _find_project(v):
    if v in (None, ""):
        return None
    s = str(v).strip().lower()
    for p in db.rows("select id, name from linear.linear_projects"):
        if s in (p["id"].lower(), (p.get("name") or "").lower()):
            return p
    return None


def _get_row(iid):
    if iid in (None, ""):
        return None
    s = str(iid).strip()
    r = db.rows(f"select * from linear.linear_issues where id = {db.lit(s)} or upper(identifier) = upper({db.lit(s)}) "
                f"limit 1")
    return r[0] if r else None


def _like(q):
    return "%" + str(q).replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"


def _int(v, default):
    try:
        return int(v)
    except (TypeError, ValueError):
        return default


def _offset(a):
    for k in ("cursor", "after"):
        c = a.get(k)
        if c:
            try:
                return int(base64.b64decode(str(c) + "=" * (-len(str(c)) % 4)).decode())
            except Exception:
                return _int(c, 0)
    return max(0, _int(a.get("offset"), 0))


def _cur(n):
    return base64.b64encode(str(n).encode()).decode().rstrip("=")


@tool("linear_health")
def linear_health(a):
    return {"status": "ok"}


@tool("linear_list_issues")
def linear_list_issues(a):
    w = []
    if not a.get("includeArchived"):
        w.append("not coalesce(is_archived, false)")
    for key, col, find in (("team", "team_id", _find_team), ("project", "project_id", _find_project),
                           ("assignee", "assignee_id", _find_user)):
        if a.get(key):
            o = find(a[key])
            w.append(f"{col} = {db.lit(o['id'] if o else a[key])}")
    if a.get("state"):
        w.append(f"lower(state_id) = lower({db.lit(a['state'])})")
    if a.get("parentId"):
        w.append(f"parent_id = {db.lit(a['parentId'])}")
    if a.get("cycle"):
        w.append(f"cycle_id = {db.lit(a['cycle'])}")
    if a.get("label"):
        w.append(f"exists (select 1 from json_array_elements_text(nullif(labels_json,'')::json) l "
                 f"where lower(l) = lower({db.lit(a['label'])}))")
    for key, op, col in (("createdAt", ">=", "created_at"), ("updatedAt", ">=", "updated_at")):
        if a.get(key):
            w.append(f"{TS.format(c=col)} {op} {db.lit(a[key])}::timestamptz")
    if a.get("query"):
        p = db.lit(_like(a["query"]))
        w.append(f"(title ilike {p} or coalesce(description,'') ilike {p})")
    order = "updated_at" if a.get("orderBy") == "updatedAt" else "created_at"
    rows = db.rows("select * from linear.linear_issues" + (" where " + " and ".join(w) if w else "")
                   + f" order by {TS.format(c=order)} desc nulls last, number desc nulls last, id")
    n = max(1, min(_int(a.get("limit"), 50), 250))
    off = _offset(a)
    page = rows[off:off + n]
    return {"issues": [_issue(r) for r in page], "next_cursor": _cur(off + n) if off + n < len(rows) else None}


@tool("linear_get_issue")
def linear_get_issue(a):
    r = _get_row(a.get("id"))
    if not r:
        raise ToolError({"error": f"Issue {a.get('id')} not found"})
    return _issue(r)


@tool("linear_list_comments")
def linear_list_comments(a):
    r = _get_row(a.get("issueId"))
    iid = r["id"] if r else a.get("issueId")
    rows = db.rows(f"select * from linear.linear_comments where issue_id = {db.lit(iid)} "
                   f"order by {TS.format(c='created_at')} asc nulls last, id")
    n = max(1, min(_int(a.get("limit"), 50), 250))
    off = _offset(a)
    page = rows[off:off + n]
    return {"comments": [{k: c.get(k) for k in COMMENT} for c in page],
            "next_cursor": _cur(off + n) if off + n < len(rows) else None}


@tool("linear_list_teams")
def linear_list_teams(a):
    ts = db.rows(f"select * from linear.linear_teams order by {TS.format(c='updated_at')} desc nulls last, id")
    if not a.get("includeArchived"):
        ts = [t for t in ts if not t.get("is_archived")]
    q = (a.get("query") or "").lower()
    if q:
        ts = [t for t in ts if q in (t.get("name") or "").lower() or q in (t.get("key") or "").lower()]
    off = max(0, _int(a.get("offset"), 0))
    n = max(1, min(_int(a.get("limit"), 50), 250))
    page = ts[off:off + n]
    return {"teams": [{k: t.get(k) for k in TEAM} for t in page],
            "next_cursor": _cur(off + n) if off + n < len(ts) else None}


@tool("linear_get_team")
def linear_get_team(a):
    t = _find_team(a.get("query") or a.get("id"))
    if not t:
        raise ToolError({"error": f"Team {a.get('query')} not found"})
    return {k: t.get(k) for k in TEAM}


@tool("linear_list_issue_statuses")
def linear_list_issue_statuses(a):
    t = _find_team(a.get("team"))
    w = f"where team_id = {db.lit(t['id'] if t else a.get('team'))}" if a.get("team") else ""
    rows = db.rows(f"select state_id as name, count(*)::int as \"issueCount\" from linear.linear_issues {w} "
                   f"group by state_id order by 2 desc, 1")
    return {"statuses": rows, "next_cursor": None}


# ---------------------------------------------------------------- writes

def _set_cols(a, r_team_id=None):
    """Column -> value for the fields a create or update passes."""
    c = {}
    if "title" in a:
        c["title"] = a["title"]
    if "description" in a:
        c["description"] = a["description"]
    if "assignee" in a:
        u = _find_user(a["assignee"]) if a["assignee"] not in (None, "") else None
        c["assignee_id"] = u["id"] if u else (a["assignee"] or None)
    if "project" in a:
        p = _find_project(a["project"]) if a["project"] not in (None, "") else None
        c["project_id"] = p["id"] if p else (a["project"] or None)
    if "parentId" in a:
        c["parent_id"] = a["parentId"]
    if "priority" in a:
        c["priority"] = _int(a["priority"], None)
    if "state" in a and a["state"] not in (None, ""):
        c["state_id"] = a["state"]
    if "dueDate" in a:
        c["due_date"] = a["dueDate"]
    if "estimate" in a:
        c["estimate"] = _int(a["estimate"], None)
    if "cycle" in a:
        c["cycle_id"] = a["cycle"]
    if "labels" in a:
        c["labels_json"] = json.dumps(list(a["labels"] or []))
    if "links" in a:
        c["links_json"] = json.dumps(list(a["links"] or []))
    return c


@tool("linear_create_issue")
def linear_create_issue(a):
    t = _find_team(a.get("team"))
    if not t:
        raise ToolError({"error": f"Team {a.get('team')} not found"})
    if not a.get("title"):
        raise ToolError({"error": "title is required"})
    now = _now()
    num = db.rows(f"select coalesce(max(number), 0) + 1 as n from linear.linear_issues where team_id = {db.lit(t['id'])}")[0]["n"]
    c = {"id": "issue_" + uuid.uuid4().hex, "team_id": t["id"], "state_id": "Todo", "identifier": f"{t['key']}-{num}",
         "number": num, "labels_json": "[]", "links_json": "[]", "relations_json": "[]", "is_archived": False,
         "created_at": now, "updated_at": now, "priority": 0}
    c.update(_set_cols(a))
    cols = ", ".join(c)
    db.execute(f"insert into linear.linear_issues ({cols}) values ({', '.join(db.lit(v) for v in c.values())})")
    return _issue(_get_row(c["id"]))


@tool("linear_update_issue")
def linear_update_issue(a):
    r = _get_row(a.get("id"))
    if not r:
        raise ToolError({"error": f"Issue {a.get('id')} not found"})
    c = _set_cols(a)
    c["updated_at"] = _now()
    sets = ", ".join(f"{k} = {db.lit(v)}" for k, v in c.items())
    db.execute(f"update linear.linear_issues set {sets} where id = {db.lit(r['id'])}")
    return _issue(_get_row(r["id"]))


@tool("linear_create_comment")
def linear_create_comment(a):
    r = _get_row(a.get("issueId"))
    if not r:
        raise ToolError({"error": f"Issue {a.get('issueId')} not found"})
    now = _now()
    c = {"id": "comment_" + uuid.uuid4().hex, "issue_id": r["id"], "author_id": ME_ID, "parent_id": a.get("parentId"),
         "body": a.get("body"), "is_edited": False, "created_at": now, "updated_at": now}
    db.execute(f"insert into linear.linear_comments ({', '.join(c)}) values ({', '.join(db.lit(v) for v in c.values())})")
    return c


# ------------------------------------------------ never called in the 42 runs: shapes inferred, not measured
# (the stored row verbatim, the measured pattern of every recorded linear read; labels_json parsed as labels)

PROJECT = ["id", "name", "summary", "description", "team_id", "lead_id", "state", "priority", "start_date",
           "target_date", "labels", "is_archived", "created_at", "updated_at"]
USER = ["id", "name", "display_name", "email", "avatar_url", "is_active", "created_at", "updated_at"]


def _project(p):
    return {k: (_jl(p.get("labels_json")) if k == "labels" else p.get(k)) for k in PROJECT}


@tool("linear_list_projects")
def linear_list_projects(a):
    ps = db.rows(f"select * from linear.linear_projects order by {TS.format(c='created_at')} desc nulls last, id")
    if not a.get("includeArchived"):
        ps = [p for p in ps if not p.get("is_archived")]
    if a.get("team"):
        t = _find_team(a["team"])
        ps = [p for p in ps if p.get("team_id") == (t["id"] if t else a["team"])]
    if a.get("state"):
        ps = [p for p in ps if (p.get("state") or "").lower() == str(a["state"]).lower()]
    q = (a.get("query") or "").lower()
    if q:
        ps = [p for p in ps if q in (p.get("name") or "").lower()]
    off = max(0, _int(a.get("offset"), 0))
    n = max(1, min(_int(a.get("limit"), 50), 250))
    return {"projects": [_project(p) for p in ps[off:off + n]],
            "next_cursor": _cur(off + n) if off + n < len(ps) else None}


@tool("linear_get_project")
def linear_get_project(a):
    p = _find_project(a.get("query") or a.get("id"))
    if not p:
        raise ToolError({"error": f"Project {a.get('query')} not found"})
    return _project(db.rows(f"select * from linear.linear_projects where id = {db.lit(p['id'])}")[0])


@tool("linear_list_users")
def linear_list_users(a):
    us = _users()
    if not a.get("includeDisabled"):
        us = [u for u in us if u.get("is_active") is not False]
    if a.get("team"):
        t = _find_team(a["team"])
        mem = {m["user_id"] for m in db.rows("select user_id from linear.linear_team_memberships where team_id = "
                                             + db.lit(t["id"] if t else a["team"]))}
        us = [u for u in us if u["id"] in mem]
    q = (a.get("query") or "").lower()
    if q:
        us = [u for u in us if q in (u.get("name") or "").lower() or q in (u.get("email") or "").lower()
              or q in (u.get("display_name") or "").lower()]
    n = max(1, min(_int(a.get("limit"), 50), 250))
    off = _offset(a)
    return {"users": [{k: u.get(k) for k in USER} for u in us[off:off + n]],
            "next_cursor": _cur(off + n) if off + n < len(us) else None}


@tool("linear_get_user")
def linear_get_user(a):
    u = _find_user(a.get("query") or a.get("id"))
    if not u:
        raise ToolError({"error": f"User {a.get('query')} not found"})
    return {k: u.get(k) for k in USER}


@tool("linear_list_issue_labels")
def linear_list_issue_labels(a):
    w = ""
    if a.get("team"):
        t = _find_team(a["team"])
        w = f"where team_id = {db.lit(t['id'] if t else a['team'])}"
    rows = db.rows("select l, count(*)::int as n from linear.linear_issues, "
                   f"json_array_elements_text(coalesce(nullif(labels_json,''),'[]')::json) l {w} group by l order by l")
    return {"labels": [{"name": r["l"], "issueCount": r["n"]} for r in rows], "next_cursor": None}


@tool("linear_list_cycles")
def linear_list_cycles(a):
    return {"cycles": [], "next_cursor": None}
