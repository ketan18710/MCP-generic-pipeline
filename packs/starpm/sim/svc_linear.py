"""Linear tools for the StarPM simulator (shapes and semantics from the recorded v4-StarPM platform outputs).

Measured on the golden corpora:
- the persona is the logged-in user (assignee "me", isMe, comment and issue authorship);
- list_issues orders by createdAt descending (ties by number descending), default pageSize 25; `query` is one
  case-insensitive substring of title or description; the cursor is the last id of the page;
- timestamps are the stored strings verbatim; writes stamp the clock as 2026-07-01T14:00:00.000000Z;
- save_issue regenerates gitBranchName from the assignee and title (slug cut to 60 characters) and adds "relations": {};
  a state change does not set completedAt.
"""
import base64, json, os, re, uuid

import db
from registry import ToolError, ctx, tool

PRIORITY = {0: "No priority", 1: "Urgent", 2: "High", 3: "Medium", 4: "Low"}
_CACHE = {}


def _now_str():
    now = os.environ.get("HG_NOW") and ctx()["now"] or "2026-07-01T14:00:00Z"
    return now[:19] + ".000000Z"


def _cached(key, fn):
    k = (key, os.environ.get("HG_DB"))
    if k not in _CACHE:
        _CACHE[k] = fn()
    return _CACHE[k]


def _users():
    return _cached("users", lambda: {r["id"]: r for r in db.rows("select * from linear.linear_users")})


def _teams():
    return _cached("teams", lambda: {r["id"]: r for r in db.rows("select * from linear.linear_teams")})


def _states():
    return _cached("states", lambda: {r["id"]: r for r in db.rows("select * from linear.linear_workflow_states")})


def _projects():
    return {r["id"]: r for r in db.rows("select * from linear.linear_projects")}


def _me():
    p = (os.environ.get("HG_PERSONA") or "").lower()
    for u in _users().values():
        if (u.get("email") or "").lower() == p:
            return u
    return None


def _user_ref(u):
    if not u:
        return None
    return {"id": u["id"], "name": u["name"], "displayName": u.get("display_name") or u["name"], "email": u.get("email")}


def _find_user(v):
    if v is None:
        return None
    s = str(v).strip()
    if s.lower() in ("me", "@me", "myself"):
        return _me()
    us = _users()
    if s in us:
        return us[s]
    sl = s.lower().lstrip("@")
    for u in us.values():
        if sl in ((u.get("email") or "").lower(), (u.get("name") or "").lower(), (u.get("display_name") or "").lower()):
            return u
    for u in us.values():
        if sl == (u.get("email") or "").lower().split("@")[0]:
            return u
    return None


def _find_team(v):
    if v is None:
        return None
    s = str(v).strip().lower()
    for t in _teams().values():
        if s in (t["id"].lower(), (t["key"] or "").lower(), (t["name"] or "").lower()):
            return t
    return None


def _find_state(v, team_id=None):
    if v is None:
        return None
    s = str(v).strip().lower()
    sts = [x for x in _states().values() if not team_id or x["team_id"] == team_id]
    for x in sts:
        if s == x["id"].lower() or s == (x["name"] or "").lower():
            return x
    for x in sts:
        if s == (x["type"] or "").lower():
            return x
    return None


def _find_project(v):
    if v is None:
        return None
    s = str(v).strip().lower()
    for p in _projects().values():
        if s in (p["id"].lower(), (p["name"] or "").lower(), (p["slug"] or "").lower()):
            return p
    return None


def _labels(ids):
    if not ids:
        return []
    if isinstance(ids, str):
        try:
            ids = json.loads(ids)
        except Exception:
            ids = []
    if not ids:
        return []
    rows = {r["id"]: r for r in db.rows("select id, name, color from linear.linear_issue_labels")}
    return [{"id": i, "name": rows.get(i, {}).get("name"), "color": rows.get(i, {}).get("color")} for i in ids]


def _issue(r, relations=False):
    us = _users()
    t = _teams().get(r["team_id"])
    st = _states().get(r["state_id"])
    pr = r.get("priority")
    pr = 0 if pr is None else pr
    o = {
        "id": r["id"], "identifier": r["id"], "uuid": r.get("uuid"), "title": r.get("title"),
        "description": r.get("description"), "number": r.get("number"), "url": r.get("url") or "",
        "gitBranchName": r.get("git_branch_name") or "",
        "priority": {"value": pr, "name": PRIORITY.get(pr, str(pr))},
        "estimate": r.get("estimate"), "dueDate": r.get("due_date") or None, "completedAt": r.get("completed_at") or None,
        "isArchived": bool(r.get("is_archived")), "labels": _labels(r.get("label_ids")),
        "team": {"id": t["id"], "name": t["name"], "key": t["key"]} if t else None,
        "state": {"id": st["id"], "name": st["name"], "type": st["type"], "color": st["color"]} if st else None,
        "assignee": _user_ref(us.get(r.get("assignee_id"))),
        "creator": _user_ref(us.get(r.get("creator_id"))),
        "project": {"id": r["project_id"]} if r.get("project_id") else None,
        "cycle": {"id": r["cycle_id"]} if r.get("cycle_id") else None,
        "milestone": {"id": r["milestone_id"]} if r.get("milestone_id") else None,
        "parent": {"id": r["parent_id"]} if r.get("parent_id") else None,
        "createdAt": r.get("created_at"), "updatedAt": r.get("updated_at"),
        "slaStartedAt": r.get("sla_started_at") or None, "slaMediumRiskAt": r.get("sla_medium_risk_at") or None,
        "slaHighRiskAt": r.get("sla_high_risk_at") or None, "slaBreachesAt": r.get("sla_breaches_at") or None,
        "slaType": r.get("sla_type") or None,
    }
    if relations:
        o["relations"] = _relations(r["id"])
    return o


def _relations(iid):
    """Measured: {"related": ["OPS-232"]}: the issue's own relation rows keyed by type, values are identifiers."""
    rows = db.rows(f"select * from linear.linear_issue_relations where issue_id = {db.lit(iid)} order by id")
    out = {}
    for x in rows:
        out.setdefault(x["type"], []).append(x["related_issue_id"])
    return out


def _get_row(iid):
    if iid is None:
        return None
    s = str(iid).strip()
    r = db.rows(f"select * from linear.linear_issues where id = {db.lit(s)} or uuid = {db.lit(s)} or upper(id) = upper({db.lit(s)}) limit 1")
    return r[0] if r else None


def _page_size(a, default=25):
    v = a.get("pageSize")
    try:
        v = int(v)
    except (TypeError, ValueError):
        return default
    return max(1, min(v, 250))


def _offset_from_cursor(cur, ids):
    if not cur:
        return 0
    if cur in ids:
        return ids.index(cur) + 1
    try:
        d = json.loads(base64.b64decode(cur + "=" * (-len(cur) % 4)).decode())
        return int(d.get("offset", 0))
    except Exception:
        return 0


def _date_cond(col, op, v):
    s = str(v).strip()
    if not s:
        return None
    if re.match(r"^\d{4}-\d{2}-\d{2}$", s):
        s = s + "T00:00:00-05:00"
    return f"nullif({col},'')::timestamptz {op} {db.lit(s)}::timestamptz"


@tool("list_issues")
def list_issues(a):
    w = []
    if not a.get("includeArchived"):
        w.append("not coalesce(i.is_archived, false)")
    if a.get("team"):
        t = _find_team(a["team"])
        w.append(f"i.team_id = {db.lit(t['id'] if t else a['team'])}")
    if a.get("assignee"):
        u = _find_user(a["assignee"])
        w.append(f"i.assignee_id = {db.lit(u['id'] if u else a['assignee'])}")
    if a.get("project"):
        p = _find_project(a["project"])
        w.append(f"i.project_id = {db.lit(p['id'] if p else a['project'])}")
    if a.get("state"):
        st = _find_state(a["state"])
        w.append(f"i.state_id = {db.lit(st['id'] if st else a['state'])}")
    if a.get("priority") is not None:
        try:
            w.append(f"coalesce(i.priority,0) = {int(a['priority'])}")
        except (TypeError, ValueError):
            pass
    if a.get("parent"):
        pr = _get_row(a["parent"])
        w.append(f"i.parent_id = {db.lit(pr['id'] if pr else a['parent'])}")
    if a.get("cycle"):
        w.append(f"i.cycle_id = {db.lit(a['cycle'])}")
    if a.get("label"):
        w.append(f"i.label_ids::text ilike {db.lit('%' + str(a['label']) + '%')}")
    for k, col, op in (("createdAfter", "i.created_at", ">="), ("createdBefore", "i.created_at", "<="),
                       ("dueAfter", "i.due_date", ">="), ("dueBefore", "i.due_date", "<=")):
        if a.get(k):
            c = _date_cond(col, op, a[k])
            c and w.append(c)
    q = a.get("query")
    if q:
        pat = "%" + str(q).replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"
        w.append(f"(i.title ilike {db.lit(pat)} or coalesce(i.description,'') ilike {db.lit(pat)})")
    sql = ("select i.* from linear.linear_issues i" + (" where " + " and ".join(w) if w else "")
           + " order by nullif(i.created_at,'')::timestamptz desc nulls last, i.number desc nulls last, i.id desc")
    rows = db.rows(sql)
    n = _page_size(a)
    off = _offset_from_cursor(a.get("cursor"), [r["id"] for r in rows])
    page = rows[off:off + n]
    out = {"issues": [_issue(r) for r in page], "hasNextPage": off + n < len(rows)}
    if out["hasNextPage"]:
        out["cursor"] = page[-1]["id"]
    return out


@tool("get_issue")
def get_issue(a):
    r = _get_row(a.get("id"))
    if not r:
        raise ToolError({"error": f"Issue not found: {a.get('id')}"})
    return {"issue": _issue(r, relations=bool(a.get("includeRelations")))}


def _comment(c):
    return {"id": c["id"], "body": c.get("body"), "author": _user_ref(_users().get(c.get("author_id"))),
            "parentId": c.get("parent_id") or None, "createdAt": c.get("created_at"), "updatedAt": c.get("updated_at"),
            "quotedText": c.get("quoted_text") or None, "resolvedAt": c.get("resolved_at") or None,
            **({"issueId": c["issue_id"]} if c.get("issue_id") else {}),
            **({"projectId": c["project_id"]} if c.get("project_id") else {})}


@tool("list_comments")
def list_comments(a):
    w = ["archived_at is null or archived_at = ''"]
    if a.get("issueId"):
        r = _get_row(a["issueId"])
        w.append(f"issue_id = {db.lit(r['id'] if r else a['issueId'])}")
    for k, col in (("projectId", "project_id"), ("initiativeId", "initiative_id"), ("documentId", "document_id"),
                   ("milestoneId", "milestone_id")):
        if a.get(k):
            w.append(f"{col} = {db.lit(a[k])}")
    rows = db.rows("select * from linear.linear_comments where (" + ") and (".join(w) + ")"
                   " order by nullif(created_at,'')::timestamptz asc nulls last, id")
    n = _page_size(a, 50)
    off = _offset_from_cursor(a.get("cursor"), [r["id"] for r in rows])
    page = rows[off:off + n]
    out = {"comments": [_comment(c) for c in page], "hasNextPage": off + n < len(rows)}
    if out["hasNextPage"]:
        out["cursor"] = page[-1]["id"]
    return out


def _team_obj(t):
    return {"id": t["id"], "name": t["name"], "key": t["key"], "description": t.get("description"),
            "icon": t.get("icon") or None, "color": t.get("color") or None, "isArchived": bool(t.get("is_archived")),
            "createdAt": t.get("created_at"), "updatedAt": t.get("updated_at")}


@tool("list_teams")
def list_teams(a):
    ts = sorted(_teams().values(), key=lambda t: t["id"])
    q = (a.get("query") or "").lower()
    if q:
        ts = [t for t in ts if q in (t["name"] or "").lower() or q in (t["key"] or "").lower()]
    return {"teams": [_team_obj(t) for t in ts], "hasNextPage": False}


@tool("get_team")
def get_team(a):
    t = _find_team(a.get("id"))
    if not t:
        raise ToolError({"error": f"Team not found: {a.get('id')}"})
    return {"team": _team_obj(t)}


def _user_obj(u):
    me = _me()
    return {"id": u["id"], "name": u["name"], "displayName": u.get("display_name") or u["name"], "email": u.get("email"),
            "isActive": bool(u.get("is_active")), "isMe": bool(me and me["id"] == u["id"])}


@tool("list_users")
def list_users(a):
    us = sorted(_users().values(), key=lambda u: u["id"])
    q = (a.get("query") or "").lower()
    if q:
        us = [u for u in us if q in (u["name"] or "").lower() or q in (u.get("email") or "").lower()
              or q in (u.get("display_name") or "").lower()]
    n = _page_size(a, 25)
    off = _offset_from_cursor(a.get("cursor"), [u["id"] for u in us])
    page = us[off:off + n]
    out = {"users": [_user_obj(u) for u in page], "hasNextPage": off + n < len(us)}
    if out["hasNextPage"]:
        out["cursor"] = page[-1]["id"]
    return out


@tool("get_user")
def get_user(a):
    u = _find_user(a.get("query") or a.get("id"))
    if not u:
        q = (a.get("query") or "").lower()
        u = next((x for x in _users().values() if q and q in (x["name"] or "").lower()), None)
    if not u:
        raise ToolError({"error": f"User not found: {a.get('query')}"})
    return {"user": _user_obj(u)}


def _status_obj(s):
    return {"id": s["id"], "name": s["name"], "type": s["type"], "color": s["color"],
            "position": float(s["position"]) if s.get("position") is not None else None, "description": s.get("description") or ""}


@tool("list_issue_statuses")
def list_issue_statuses(a):
    t = _find_team(a.get("team"))
    sts = [s for s in _states().values() if not t or s["team_id"] == t["id"]]
    return {"statuses": [_status_obj(s) for s in sorted(sts, key=lambda s: s["position"] or 0)]}


@tool("get_issue_status")
def get_issue_status(a):
    t = _find_team(a.get("team"))
    s = _find_state(a.get("id") or a.get("name"), t["id"] if t else None)
    if not s:
        raise ToolError({"error": f"Status not found: {a.get('id') or a.get('name')}"})
    return {"status": _status_obj(s)}


@tool("list_issue_labels")
def list_issue_labels(a):
    rows = db.rows("select * from linear.linear_issue_labels order by name")
    return {"labels": [{"id": r["id"], "name": r["name"], "color": r.get("color"), "description": r.get("description") or ""}
                       for r in rows], "hasNextPage": False}


def _project_obj(p):
    teams = _teams()
    tids = p.get("team_ids") or []
    if isinstance(tids, str):
        tids = json.loads(tids or "[]")
    state = p.get("state") or "backlog"
    pr = p.get("priority") or 0
    return {"id": p["id"], "name": p["name"], "slug": p.get("slug"), "summary": p.get("summary") or "",
            "description": p.get("description") or "", "state": state,
            "status": {"id": state, "name": state.replace("_", " ").title(), "type": state},
            "priority": {"value": pr, "name": PRIORITY.get(pr, str(pr))}, "icon": p.get("icon") or None,
            "color": p.get("color") or None, "startDate": p.get("start_date") or None,
            "targetDate": p.get("target_date") or None, "startDateResolution": p.get("start_date_resolution") or None,
            "targetDateResolution": p.get("target_date_resolution") or None,
            "lead": _user_ref(_users().get(p.get("lead_id"))),
            "teams": [{"id": t, "name": teams[t]["name"], "key": teams[t]["key"]} for t in tids if t in teams],
            "initiativeIds": p.get("initiative_ids") or [], "labelIds": p.get("label_ids") or [],
            "createdAt": p.get("created_at"), "updatedAt": p.get("updated_at"), "archivedAt": p.get("archived_at") or None}


@tool("list_projects")
def list_projects(a):
    ps = sorted(_projects().values(), key=lambda p: (p.get("created_at") or "", p["id"]), reverse=True)
    q = (a.get("query") or "").lower()
    if q:
        ps = [p for p in ps if q in (p["name"] or "").lower()]
    if a.get("team"):
        t = _find_team(a["team"])
        ps = [p for p in ps if t and t["id"] in json.dumps(p.get("team_ids") or [])]
    if a.get("state"):
        ps = [p for p in ps if (p.get("state") or "").lower() == str(a["state"]).lower()]
    n = _page_size(a, 50)
    off = _offset_from_cursor(a.get("cursor"), [p["id"] for p in ps])
    page = ps[off:off + n]
    out = {"projects": [_project_obj(p) for p in page], "hasNextPage": off + n < len(ps)}
    if out["hasNextPage"]:
        out["cursor"] = page[-1]["id"]
    return out


@tool("get_project")
def get_project(a):
    p = _find_project(a.get("id"))
    if not p:
        raise ToolError({"error": f"Project not found: {a.get('id')}"})
    return {"project": _project_obj(p)}


@tool("list_documents")
def list_documents(a):
    return {"documents": [], "hasNextPage": False}


@tool("list_cycles")
def list_cycles(a):
    return {"cycles": [], "hasNextPage": False}


@tool("list_initiatives")
def list_initiatives(a):
    return {"initiatives": [], "hasNextPage": False}


@tool("list_project_labels")
def list_project_labels(a):
    return {"labels": [], "hasNextPage": False}


@tool("linear_health")
def linear_health(a):
    return "linear is running and healthy.\nDatabase: postgresql - Connected: True"


# ---------------------------------------------------------------- writes

def _slug(s):
    s = re.sub(r"[^a-z0-9]+", "-", (s or "").lower()).strip("-")
    return s


def _branch(assignee, number, title):
    who = _slug(assignee["name"]) if assignee else ""
    tail = _slug(title)[:60].strip("-")
    head = f"ops-{number}-{tail}" if tail else f"ops-{number}"
    return f"{who}/{head}" if who else head


def _priority_val(v):
    if v is None:
        return None
    try:
        return int(v)
    except (TypeError, ValueError):
        m = {n.lower(): k for k, n in PRIORITY.items()}
        return m.get(str(v).lower())


def _rel_writes(iid, a):
    for key, typ, rev in (("blocks", "blocks", False), ("blockedBy", "blocks", True),
                          ("relatedTo", "related", False), ("duplicateOf", "duplicate", False)):
        for other in a.get(key) or []:
            o = _get_row(other)
            if not o:
                continue
            src, dst = (o["id"], iid) if rev else (iid, o["id"])
            db.execute(f"insert into linear.linear_issue_relations (id, issue_id, related_issue_id, type) values "
                       f"({db.lit('rel_' + uuid.uuid4().hex[:16])}, {db.lit(src)}, {db.lit(dst)}, {db.lit(typ)})")
    for key, typ, rev in (("removeBlocks", "blocks", False), ("removeBlockedBy", "blocks", True),
                          ("removeRelatedTo", "related", False)):
        for other in a.get(key) or []:
            o = _get_row(other)
            if not o:
                continue
            src, dst = (o["id"], iid) if rev else (iid, o["id"])
            db.execute(f"delete from linear.linear_issue_relations where issue_id = {db.lit(src)} and "
                       f"related_issue_id = {db.lit(dst)} and type = {db.lit(typ)}")


@tool("save_issue")
def save_issue(a):
    now = _now_str()
    if a.get("id"):
        r = _get_row(a["id"])
        if not r:
            raise ToolError({"error": f"Issue not found: {a['id']}"})
        sets = {}
        if a.get("title") is not None:
            sets["title"] = a["title"]
        if a.get("description") is not None:
            sets["description"] = a["description"]
        if "assignee" in a:
            u = _find_user(a["assignee"]) if a["assignee"] not in (None, "") else None
            sets["assignee_id"] = u["id"] if u else None
        if a.get("state") is not None:
            st = _find_state(a["state"], r["team_id"])
            if not st:
                raise ToolError({"error": f"State not found: {a['state']}"})
            sets["state_id"] = st["id"]
        if a.get("priority") is not None:
            sets["priority"] = _priority_val(a["priority"])
        if a.get("project") is not None:
            p = _find_project(a["project"])
            sets["project_id"] = p["id"] if p else None
        if a.get("dueDate") is not None:
            sets["due_date"] = a["dueDate"] or None
        if a.get("estimate") is not None:
            sets["estimate"] = a["estimate"]
        if a.get("parentId") is not None:
            pr = _get_row(a["parentId"])
            sets["parent_id"] = pr["id"] if pr else a["parentId"]
        if a.get("labels") is not None:
            sets["label_ids"] = json.dumps(a["labels"])
        if a.get("team") is not None:
            t = _find_team(a["team"])
            if t:
                sets["team_id"] = t["id"]
        merged = dict(r, **sets)
        assignee = _users().get(merged.get("assignee_id"))
        sets["git_branch_name"] = _branch(assignee, r["number"], merged.get("title"))
        sets["updated_at"] = now
        sql = ", ".join(f"{k} = {db.lit(v)}" + ("::jsonb" if k == "label_ids" else "") for k, v in sets.items())
        db.execute(f"update linear.linear_issues set {sql} where id = {db.lit(r['id'])}")
        _rel_writes(r["id"], a)
        return {"issue": _issue(_get_row(r["id"]), relations=True)}
    # create
    t = _find_team(a.get("team")) or next(iter(_teams().values()))
    if not a.get("title"):
        raise ToolError({"error": "title is required to create an issue"})
    me = _me()
    num = db.rows(f"select next_issue_number n from linear.linear_teams where id = {db.lit(t['id'])}")[0]["n"] or 1
    db.execute(f"update linear.linear_teams set next_issue_number = {num + 1} where id = {db.lit(t['id'])}")
    ident = f"{t['key']}-{num}"
    st = _find_state(a.get("state"), t["id"]) if a.get("state") else None  # measured: no state given -> state null
    if a.get("state") and not st:
        raise ToolError({"error": f"State not found: {a['state']}"})
    assignee = None
    if a.get("assignee") not in (None, ""):
        assignee = _find_user(a["assignee"])
    p = _find_project(a.get("project")) if a.get("project") else None
    parent = _get_row(a.get("parentId")) if a.get("parentId") else None
    vals = {
        "id": ident, "uuid": str(uuid.uuid4()), "team_id": t["id"], "title": a["title"],
        "description": a.get("description"), "number": num, "state_id": st["id"] if st else None,
        "project_id": p["id"] if p else None, "parent_id": parent["id"] if parent else None,
        "assignee_id": assignee["id"] if assignee else None, "creator_id": me["id"] if me else None,
        "priority": _priority_val(a.get("priority")) or 0, "estimate": a.get("estimate"),
        "due_date": a.get("dueDate"), "label_ids": json.dumps(a.get("labels") or []), "is_archived": False,
        "url": f"https://linear.app/synthetic/issue/{ident}", "git_branch_name": _branch(assignee or None, num, a["title"]),
        "created_at": now, "updated_at": now,
    }
    cols = ", ".join(vals)
    vs = ", ".join(db.lit(v) + ("::jsonb" if k == "label_ids" else "") for k, v in vals.items())
    db.execute(f"insert into linear.linear_issues ({cols}) values ({vs})")
    _rel_writes(ident, a)
    return {"issue": _issue(_get_row(ident), relations=True)}


@tool("save_comment")
def save_comment(a):
    now = _now_str()
    me = _me()
    if a.get("id"):
        r = db.rows(f"select * from linear.linear_comments where id = {db.lit(a['id'])}")
        if not r:
            raise ToolError({"error": f"Comment not found: {a['id']}"})
        sets = {"updated_at": now}
        if a.get("body") is not None:
            sets["body"] = a["body"]
        db.execute("update linear.linear_comments set " + ", ".join(f"{k} = {db.lit(v)}" for k, v in sets.items())
                   + f" where id = {db.lit(a['id'])}")
        return {"comment": _comment(db.rows(f"select * from linear.linear_comments where id = {db.lit(a['id'])}")[0])}
    issue_id = None
    if a.get("issueId"):
        r = _get_row(a["issueId"])
        if not r:
            raise ToolError({"error": f"Issue not found: {a['issueId']}"})
        issue_id = r["id"]
    if not a.get("body"):
        raise ToolError({"error": "body is required"})
    cid = str(uuid.uuid4())
    vals = {"id": cid, "author_id": me["id"] if me else None, "body": a["body"], "parent_id": a.get("parentId"),
            "issue_id": issue_id, "project_id": a.get("projectId"), "initiative_id": a.get("initiativeId"),
            "document_id": a.get("documentId"), "milestone_id": a.get("milestoneId"), "quoted_text": a.get("quotedText"),
            "created_at": now, "updated_at": now}
    db.execute(f"insert into linear.linear_comments ({', '.join(vals)}) values ({', '.join(db.lit(v) for v in vals.values())})")
    return {"comment": _comment(db.rows(f"select * from linear.linear_comments where id = {db.lit(cid)}")[0])}


@tool("delete_comment")
def delete_comment(a):
    db.execute(f"delete from linear.linear_comments where id = {db.lit(a.get('id'))}")
    return {"success": True}
