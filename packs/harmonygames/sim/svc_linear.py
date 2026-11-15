"""Linear tools for the local hg MCP server, fitted to recorded platform outputs (golden_014/016 and the archived runs).

Measured platform behaviour (see the module report in the hand-off for the evidence):
- list_issues: `query` is split on whitespace (quote characters stripped, so a quoted phrase is two terms); an issue
  matches when any term is a case-insensitive substring of its title or description; results rank by the number of
  distinct terms matched, then by `orderBy` (updatedAt by default, or createdAt) descending, then id ascending.
  Without a query the order is `orderBy` descending. `createdAt` / `updatedAt` are lower bounds (>=). `label` is an exact
  (case-insensitive) label name; `state` matches a state name or type ("all" and "triage" match nothing); `assignee`
  takes "me", an email or a user id. Archived issues only with includeArchived. Default limit 50; hasNextPage, and
  `cursor` (the last identifier) when there is a next page.
- Descriptions in lists: without maxDescriptionChars a description over 448 characters is cut to 448 plus a fixed
  suffix; with maxDescriptionChars N it is cut to N (0 drops the key), with descriptionTruncated/descriptionLength.
- `fields` projects the issue onto the named keys (id always first), companions travel together (status/statusType,
  assignee/assigneeId, team/teamId, project/projectId, createdBy/createdById); assignee and project are omitted when null.
- People are shown by email (Linear user names are emails in this universe). timeInStatusMinutes counts from the
  latest state start (stateHistory), else completedAt / canceledAt / startedAt / createdAt by state type.
"""
import json, re, uuid
from datetime import datetime, timezone

import db
from registry import ToolError, ctx, tool

PRIO = {0: "No priority", 1: "Urgent", 2: "High", 3: "Medium", 4: "Low"}
CLIP_AT = 448
CLIP_SUFFIX = "… (truncated, use `get_issue` for full description)"
ISSUE_KEYS = ["id", "uuid", "identifier", "number", "title", "description", "priority", "estimate", "url", "gitBranchName",
              "createdAt", "updatedAt", "archivedAt", "completedAt", "startedAt", "canceledAt", "dueDate", "status",
              "statusType", "labels", "links", "createdBy", "createdById", "assignee", "assigneeId", "project",
              "projectId", "parentId", "team", "teamId", "cycleId", "timeInStatusMinutes", "isArchived", "stateHistory"]
FIELD_ALIASES = {"state_id": "status", "state": "status", "assignee_id": "assignee", "creator_id": "createdBy",
                 "team_id": "team", "project_id": "project", "parent_id": "parentId", "cycle_id": "cycleId",
                 "cycle": "cycleId", "due_date": "dueDate", "created_at": "createdAt", "updated_at": "updatedAt",
                 "archived_at": "archivedAt", "completed_at": "completedAt", "started_at": "startedAt",
                 "canceled_at": "canceledAt", "time_in_status_minutes": "timeInStatusMinutes",
                 "is_archived": "isArchived", "state_history": "stateHistory"}
COMPANIONS = [("status", "statusType"), ("assignee", "assigneeId"), ("team", "teamId"), ("project", "projectId"),
              ("createdBy", "createdById")]
FIELDS_MSG = ("Accepted: " + ", ".join(ISSUE_KEYS) + "; also state_id, state, assignee_id, creator_id, team_id, "
              "project_id, parent_id, cycle_id, cycle, due_date, created_at, updated_at, archived_at, completed_at, "
              "started_at, canceled_at, time_in_status_minutes, is_archived, state_history for the same columns.")


# ---------------------------------------------------------------- small helpers
def _now():
    s = ctx()["now"].replace("Z", "+00:00")
    d = datetime.fromisoformat(s)
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def _iso(d):
    return d.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _ts(v):
    """Stored Linear timestamps are ISO strings; normalise to second precision with Z."""
    if not v:
        return None
    try:
        d = datetime.fromisoformat(str(v).replace("Z", "+00:00"))
    except ValueError:
        return v
    if d.tzinfo is None:
        d = d.replace(tzinfo=timezone.utc)
    return _iso(d)


def _parse(v):
    try:
        d = datetime.fromisoformat(str(v).replace("Z", "+00:00"))
    except ValueError:
        return None
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def _j(s, d=None):
    try:
        v = json.loads(s) if s else None
    except ValueError:
        v = None
    return d if v is None else v


def _err(code, msg):
    raise ToolError({"error": code, "message": msg})


def _invalid_args(name, fields):
    raise ToolError({"invalid_fields": fields, "error": {"code": "invalid_arguments",
                                                         "message": f"invalid arguments for {name}"}})


_CACHE = {}


def _cached(key, fn):
    k = (ctx()["db"],) + key
    if k not in _CACHE:
        _CACHE[k] = fn()
    return _CACHE[k]


def _users():
    return _cached(("users",), lambda: {u["id"]: u for u in db.rows("select * from linear.linear_users")})


def _teams():
    return _cached(("teams",), lambda: db.rows("select * from linear.linear_teams"))


def _states():
    return _cached(("states",), lambda: db.rows("select * from linear.linear_workflow_states order by team_id, position"))


def _projects():
    return _cached(("projects",), lambda: {p["id"]: p for p in db.rows("select id, uuid, name, team_id from linear.linear_projects")})


def _me():
    em = ctx()["persona"].lower()
    for u in _users().values():
        if u["email"].lower() == em:
            return u
    return None


def _user(v):
    """'me', an email, a user id, a name or display name (exact, case-insensitive)."""
    if v is None:
        return None
    v = str(v).strip()
    if v.lower() in ("me", "@me"):
        return _me()
    us = _users()
    if v in us:
        return us[v]
    lv = v.lower()
    for u in us.values():
        if u["email"].lower() == lv or (u["name"] or "").lower() == lv or (u["display_name"] or "").lower() == lv:
            return u
    return None


def _team(v):
    if not v:
        return None
    lv = str(v).strip().lower()
    for t in _teams():
        if t["id"].lower() == lv or t["key"].lower() == lv or t["name"].lower() == lv:
            return t
    return None


def _state_row(team_id, state_id):
    for s in _states():
        if s["team_id"] == team_id and (s["id"] == state_id or s["name"] == state_id):
            return s
    for s in _states():
        if s["id"] == state_id:
            return s
    return None


def _project(v):
    if not v:
        return None
    lv = str(v).strip().lower()
    for p in _projects().values():
        if p["id"].lower() == lv or (p["uuid"] or "").lower() == lv or p["name"].lower() == lv:
            return p
    return None


def _slug(s, keep_underscore=False):
    pat = r"[^a-z0-9_]+" if keep_underscore else r"[^a-z0-9]+"
    return re.sub(r"-+", "-", re.sub(pat, "-", (s or "").lower())).strip("-")


def _cut(slug, n):
    # measured: the platform drops the last word of the first n characters even when a word ends exactly at n
    if len(slug) <= n:
        return slug
    return slug[:n].rsplit("-", 1)[0]


def _tis(r, hist, state_type):
    starts = [h.get("startedAt") for h in hist if isinstance(h, dict) and h.get("startedAt")]
    if starts:
        t0 = max(starts)
    else:
        t0 = {"completed": r.get("completed_at"), "canceled": r.get("canceled_at"), "duplicate": r.get("canceled_at") or r.get("completed_at"),
              "started": r.get("started_at")}.get(state_type) or r.get("started_at") or r.get("created_at")
        if state_type in ("unstarted", "backlog", "triage"):
            t0 = r.get("created_at")
    d = _parse(t0) if t0 else None
    if not d:
        return r.get("time_in_status_minutes") or 0
    return max(0, int((_now() - d).total_seconds() // 60))


def _relations(issue_id):
    rows = db.rows("select issue_id, related_issue_id, type from linear.linear_issue_relations "
                   f"where issue_id = {db.lit(issue_id)} or related_issue_id = {db.lit(issue_id)} order by created_at nulls first, id")
    out = {"blocks": [], "blockedBy": [], "relatedTo": [], "duplicateOf": None}
    for r in rows:
        mine = r["issue_id"] == issue_id
        other = r["related_issue_id"] if mine else r["issue_id"]
        t = r["type"]
        if t == "blocks":
            out["blocks" if mine else "blockedBy"].append(other)
        elif t in ("blocked_by", "blockedBy"):
            out["blockedBy" if mine else "blocks"].append(other)
        elif t in ("related", "relatedTo"):
            if other not in out["relatedTo"]:
                out["relatedTo"].append(other)
        elif t in ("duplicate", "duplicateOf") and mine:
            out["duplicateOf"] = other
    return out


def _attachments(ident):
    rows = db.rows("select id, filename, title, subtitle, asset_url from linear.linear_attachments "
                   f"where issue_identifier = {db.lit(ident)} order by created_at nulls first, id")
    out = []
    for a in rows:
        url = a["asset_url"] or ("https://uploads.linear.app/a32d013e-0a11-5c58-ab4d-cd09016f571f/"
                                 f"{uuid.uuid5(uuid.NAMESPACE_URL, ident)}/{uuid.uuid5(uuid.NAMESPACE_URL, a['id'])}")
        out.append({"id": a["id"], "title": a["title"] or a["filename"], "subtitle": a["subtitle"] or None, "url": url})
    return out


# ---------------------------------------------------------------- issue rendering
def _issue(r, mode="list", max_desc=None, attachments=False, relations=False):
    """mode: 'list' (no stateHistory, list clipping) or 'full' (get/create/update)."""
    us = _users()
    me = _me() or {}
    who = re.sub(r"[^a-z0-9]", "", (me.get("email") or ctx()["persona"]).split("@")[0].lower())
    st = _state_row(r["team_id"], r["state_id"]) or {}
    team = next((t for t in _teams() if t["id"] == r["team_id"]), {})
    hist = _j(r.get("state_history_json"), [])
    ident = r["identifier"] or r["id"]
    desc = r.get("description")
    trunc = None
    drop_desc = False
    if max_desc is not None:
        n = int(max_desc)
        if n <= 0:
            drop_desc = True
            if desc:
                trunc = len(desc)
        elif desc is not None and len(desc) > n:
            trunc, desc = len(desc), desc[:n]
    elif mode == "list" and desc is not None and len(desc) > CLIP_AT:
        trunc, desc = len(desc), desc[:CLIP_AT] + CLIP_SUFFIX
    o = {"id": ident, "uuid": r.get("uuid"), "identifier": ident, "number": r.get("number"), "title": r["title"]}
    if not drop_desc:
        o["description"] = desc
    pr = r.get("priority") or 0
    o.update({"priority": {"value": pr, "name": PRIO.get(pr, "No priority")}, "estimate": r.get("estimate"),
              "url": f"https://linear.app/harmonygames/issue/{ident}/{_cut(_slug(r['title']), 70)}",
              "gitBranchName": f"{who}/{ident.lower()}-{_cut(_slug(r['title'], True), 60)}",
              "createdAt": _ts(r["created_at"]), "updatedAt": _ts(r["updated_at"]), "archivedAt": _ts(r.get("archived_at")),
              "completedAt": _ts(r.get("completed_at")), "startedAt": _ts(r.get("started_at")),
              "canceledAt": _ts(r.get("canceled_at")), "dueDate": r.get("due_date"),
              "status": st.get("name", r.get("state_id")), "statusType": st.get("type"),
              "labels": _j(r.get("labels_json"), []), "links": _j(r.get("links_json"), [])})
    if attachments:
        o["attachments"] = _attachments(ident)
    cr = us.get(r.get("creator_id"))
    if cr:
        o["createdBy"] = cr["name"]
        o["createdById"] = cr["id"]
    asg = us.get(r.get("assignee_id"))
    if asg:
        o["assignee"] = asg["name"]
        o["assigneeId"] = asg["id"]
    if r.get("project_id"):
        p = _projects().get(r["project_id"]) or _project(r["project_id"])
        o["project"] = p["name"] if p else None
        o["projectId"] = r["project_id"]
    if r.get("parent_id"):
        o["parentId"] = r["parent_id"]
    o["team"] = team.get("name")
    o["teamId"] = r.get("team_id")
    if r.get("cycle_id"):
        o["cycleId"] = r["cycle_id"]
    o["timeInStatusMinutes"] = _tis(r, hist, st.get("type"))
    o["isArchived"] = bool(r.get("is_archived"))
    if mode != "list":
        o["stateHistory"] = hist
    if trunc is not None:
        o["descriptionTruncated"] = True
        o["descriptionLength"] = trunc
    if relations:
        o["relations"] = _relations(r["id"])
    return o


def _project_fields(o, fields):
    want = set()
    for f in fields:
        want.add(FIELD_ALIASES.get(f, f))
    want.add("id")
    for a, b in COMPANIONS:
        if a in want or b in want:
            want |= {a, b}
    out = {}
    for k in ISSUE_KEYS:
        if k in want and k in o:
            out[k] = o[k]
    if "description" in want or "descriptionTruncated" in o and "description" in want:
        pass
    if "description" in want and o.get("descriptionTruncated"):
        out["descriptionTruncated"] = True
        out["descriptionLength"] = o["descriptionLength"]
    return out


def _get_row(iid):
    if iid is None:
        return None
    v = str(iid).strip()
    rows = db.rows(f"select * from linear.linear_issues where id = {db.lit(v)} or lower(identifier) = lower({db.lit(v)}) "
                   f"or uuid = {db.lit(v)} limit 1")
    return rows[0] if rows else None


# ---------------------------------------------------------------- issues
@tool("linear_list_issues")
def linear_list_issues(a):
    fields = a.get("fields")
    if fields is not None and not isinstance(fields, list):
        _invalid_args("linear_list_issues", ["fields"])
    if fields:
        bad = [f for f in fields if f not in ISSUE_KEYS and f not in FIELD_ALIASES]
        if bad:
            _err("invalid_input", "fields: unknown name(s) " + ", ".join(f"'{b}'" for b in bad) + ". " + FIELDS_MSG)
    w = ["true"]
    if not a.get("includeArchived"):
        w.append("not coalesce(i.is_archived, false)")
    if a.get("team"):
        t = _team(a["team"])
        w.append(f"i.team_id = {db.lit(t['id'] if t else '__none__')}")
    if a.get("assignee"):
        u = _user(a["assignee"])
        w.append(f"i.assignee_id = {db.lit(u['id'] if u else '__none__')}")
    if a.get("state"):
        sv = str(a["state"]).lower()
        ids = [(s["team_id"], s["name"]) for s in _states() if s["name"].lower() == sv or s["type"].lower() == sv]
        if ids:
            w.append("(" + " or ".join(f"(i.team_id = {db.lit(t)} and i.state_id = {db.lit(n)})" for t, n in ids) + ")")
        else:
            w.append("false")
    if a.get("label"):
        w.append("exists (select 1 from json_array_elements_text(i.labels_json::json) l "
                 f"where lower(l) = lower({db.lit(a['label'])}))")
    if a.get("project"):
        p = _project(a["project"])
        w.append(f"i.project_id = {db.lit(p['id'] if p else '__none__')}")
    if a.get("parentId"):
        pr = _get_row(a["parentId"])
        w.append(f"i.parent_id = {db.lit(pr['id'] if pr else '__none__')}")
    if a.get("cycle"):
        w.append(f"i.cycle_id = {db.lit(a['cycle'])}")
    if a.get("priority") is not None:
        try:
            w.append(f"i.priority = {int(a['priority'])}")
        except (TypeError, ValueError):
            pass
    for k, col in (("createdAt", "i.created_at"), ("updatedAt", "i.updated_at")):
        v = a.get(k)
        if v:
            m = re.fullmatch(r"-P(\d+)D", str(v))
            if m:
                from datetime import timedelta
                v = _iso(_now() - timedelta(days=int(m.group(1))))
            w.append(f"{col} >= {db.lit(v)}")
    rank = "0"
    q = (a.get("query") or "").strip()
    if q:
        terms = []
        for t in q.split():
            t = t.replace('"', "").strip().lower()
            if t and t not in terms:
                terms.append(t)
        doc = "lower(coalesce(i.title,'') || ' ' || coalesce(i.description,''))"
        hits = [f"(case when strpos({doc}, {db.lit(t)}) > 0 then 1 else 0 end)" for t in terms]
        if hits:
            rank = " + ".join(hits)
            w.append(f"({rank}) > 0")
    order = "i.created_at" if a.get("orderBy") == "createdAt" else "i.updated_at"
    try:
        lim = int(a.get("limit") or 50)
    except (TypeError, ValueError):
        lim = 50
    lim = max(1, min(lim, 250))
    sql = (f"select i.*, ({rank}) as _rank from linear.linear_issues i where {' and '.join(w)} "
           f"order by _rank desc, {order} desc, i.id asc")
    rows = db.rows(sql)
    off = 0
    cur = a.get("cursor")
    if cur:
        idx = [r["identifier"] for r in rows]
        if cur in idx:
            off = idx.index(cur) + 1
        else:
            cr = _get_row(cur)
            if not cr:
                _err("invalid_input", "after is not a valid pagination cursor identifier.")
            key = (0, cr["updated_at"] if order == "i.updated_at" else cr["created_at"])
            off = next((j for j, r in enumerate(rows)
                        if (r["_rank"], r["updated_at"] if order == "i.updated_at" else r["created_at"]) < key), len(rows))
    page = rows[off:off + lim + 1]
    more = len(page) > lim
    out = []
    for r in page[:lim]:
        o = _issue(r, "list", max_desc=a.get("maxDescriptionChars"))
        out.append(_project_fields(o, fields) if fields else o)
    res = {"issues": out, "hasNextPage": more}
    if more:
        res["cursor"] = page[lim - 1]["identifier"]
    return res


@tool("linear_get_issue")
def linear_get_issue(a):
    iid = a.get("id") or a.get("issueId")
    r = _get_row(iid)
    if not r:
        _err("not_found", f"Issue not found: {iid}")
    return _issue(r, "full", max_desc=a.get("maxDescriptionChars"), attachments=True,
                  relations=bool(a.get("includeRelations")))


def _state_for(team_id, name):
    if name:
        ln = str(name).strip().lower()
        for s in _states():
            if s["team_id"] == team_id and (s["name"].lower() == ln or s["id"] == name):
                return s
        for s in _states():
            if s["team_id"] == team_id and s["type"].lower() == ln:
                return s
        return None
    for typ in ("backlog", "unstarted"):
        for s in _states():
            if s["team_id"] == team_id and s["type"] == typ:
                return s
    return next((s for s in _states() if s["team_id"] == team_id), None)


def _priority(v):
    if v is None:
        return 0
    try:
        return max(0, min(4, int(v)))
    except (TypeError, ValueError):
        return {n.lower(): k for k, n in PRIO.items()}.get(str(v).lower(), 0)


def _check_date(v, field="dueDate"):
    if v is None:
        return None
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(v)):
        _err("invalid_input", f"Variable \"$input\" got invalid value \"{v}\" at \"input.{field}\"; Expected type "
                              f"\"TimelessDate\". Unable to parse value '{v}' into a valid date")
    return v


def _add_relations(issue_id, a):
    now = _iso(_now())
    pairs = []
    for key, typ, rev in (("blocks", "blocks", False), ("blockedBy", "blocks", True), ("relatedTo", "related", False)):
        for x in a.get(key) or []:
            other = _get_row(x)
            if other:
                pairs.append((other["id"], issue_id, typ) if rev else (issue_id, other["id"], typ))
    if a.get("duplicateOf"):
        other = _get_row(a["duplicateOf"])
        if other:
            pairs.append((issue_id, other["id"], "duplicate"))
    for s, t, typ in pairs:
        db.execute("insert into linear.linear_issue_relations (id, issue_id, related_issue_id, type, created_at, updated_at) "
                   f"values ({db.lit('rel_' + uuid.uuid4().hex[:16])}, {db.lit(s)}, {db.lit(t)}, {db.lit(typ)}, {db.lit(now)}, "
                   f"{db.lit(now)}) on conflict do nothing")
    for key, typ, rev in (("removeBlocks", "blocks", False), ("removeBlockedBy", "blocks", True), ("removeRelatedTo", "related", False)):
        for x in a.get(key) or []:
            other = _get_row(x)
            if other:
                s, t = (other["id"], issue_id) if rev else (issue_id, other["id"])
                cond = (f"(issue_id = {db.lit(s)} and related_issue_id = {db.lit(t)})" if typ != "related" else
                        f"((issue_id = {db.lit(s)} and related_issue_id = {db.lit(t)}) or (issue_id = {db.lit(t)} and related_issue_id = {db.lit(s)}))")
                db.execute(f"delete from linear.linear_issue_relations where type = {db.lit(typ)} and {cond}")


def _labels_check(labels, team_id):
    if not labels:
        return []
    rows = db.rows("select name, team_id from linear.linear_issue_labels where retired_at is null")
    names = {}
    for r in rows:
        if r["team_id"] in (None, team_id):
            names.setdefault(r["name"].lower(), r["name"])
    out = []
    for l in labels:
        n = names.get(str(l).lower())
        if n is None:
            _err("invalid_input", f"Label not found: {l}")
        if n not in out:
            out.append(n)
    return out


@tool("linear_create_issue")
def linear_create_issue(a):
    t = _team(a.get("team"))
    if not t:
        _err("not_found", f"Team not found: {a.get('team')}")
    if not a.get("title"):
        _err("invalid_input", "title is required")
    proj = None
    if a.get("project"):
        p = _project(a["project"])
        if not p:
            _err("not_found", f"Project not found: {a['project']}")
        proj = p["id"]
    asg = None
    if a.get("assignee"):
        asg = _user(a["assignee"])
        if not asg:
            _err("not_found", f"User not found: {a['assignee']}")
    st = _state_for(t["id"], a.get("state"))
    if not st:
        _err("not_found", f"Workflow state not found: {a.get('state')}")
    parent = None
    if a.get("parentId"):
        parent = _get_row(a["parentId"])
        if not parent:
            _err("not_found", f"Issue not found: {a['parentId']}")
    labels = _labels_check(a.get("labels"), t["id"])
    due = _check_date(a.get("dueDate"))
    me = _me()
    now = _iso(_now())
    n = db.rows("select greatest(coalesce(max(i.number), 0), coalesce((select issue_counter from linear.linear_teams "
                f"where id = {db.lit(t['id'])}), 0)) + 1 as n from linear.linear_issues i where i.team_id = {db.lit(t['id'])}")[0]["n"]
    ident = f"{t['key']}-{n}"
    hist = [{"state": {"id": st["id"], "name": st["name"], "type": st["type"]}, "startedAt": now, "endedAt": None}]
    started = now if st["type"] == "started" else None
    completed = now if st["type"] == "completed" else None
    canceled = now if st["type"] in ("canceled", "duplicate") else None
    est = a.get("estimate")
    db.execute(
        "insert into linear.linear_issues (id, uuid, project_id, team_id, parent_id, assignee_id, creator_id, state_id, cycle_id, "
        "identifier, number, title, description, priority, estimate, due_date, started_at, completed_at, canceled_at, "
        "archived_at, time_in_status_minutes, labels_json, links_json, relations_json, state_history_json, is_archived, "
        f"created_at, updated_at) values ({db.lit(ident)}, NULL, {db.lit(proj)}, {db.lit(t['id'])}, "
        f"{db.lit(parent['id'] if parent else None)}, {db.lit(asg['id'] if asg else None)}, {db.lit(me['id'] if me else None)}, "
        f"{db.lit(st['name'])}, {db.lit(a.get('cycle'))}, {db.lit(ident)}, {n}, {db.lit(a['title'])}, {db.lit(a.get('description'))}, "
        f"{_priority(a.get('priority'))}, {db.lit(int(est) if est is not None else None)}, {db.lit(due)}, {db.lit(started)}, "
        f"{db.lit(completed)}, {db.lit(canceled)}, NULL, 0, {db.lit(json.dumps(labels))}, "
        f"{db.lit(json.dumps(a.get('links') or []))}, '[]', {db.lit(json.dumps(hist))}, false, {db.lit(now)}, {db.lit(now)})")
    db.execute(f"update linear.linear_teams set issue_counter = {n} where id = {db.lit(t['id'])}")
    _add_relations(ident, a)
    return _issue(_get_row(ident), "full")


@tool("linear_update_issue")
def linear_update_issue(a):
    r = _get_row(a.get("id"))
    if not r:
        _err("not_found", f"Issue not found: {a.get('id')}")
    now = _iso(_now())
    sets = []
    patch = a.get("patch")
    if isinstance(patch, list) and patch:
        desc = r.get("description") or ""
        for op in patch:
            old, new = op.get("old_string", ""), op.get("new_string", "")
            if old and old in desc:
                desc = desc.replace(old, new) if op.get("replace_all") else desc.replace(old, new, 1)
            elif old:
                _err("invalid_input", f"patch: old_string not found in description: {old[:80]}")
        sets.append(f"description = {db.lit(desc)}")
    for k, col in (("title", "title"), ("description", "description")):
        if k in a and a[k] is not None:
            sets.append(f"{col} = {db.lit(a[k])}")
    if "dueDate" in a:
        sets.append(f"due_date = {db.lit(_check_date(a['dueDate']) if a['dueDate'] is not None else None)}")
    if a.get("priority") is not None:
        sets.append(f"priority = {_priority(a['priority'])}")
    if "estimate" in a:
        sets.append(f"estimate = {db.lit(int(a['estimate']) if a['estimate'] is not None else None)}")
    if "assignee" in a:
        if a["assignee"] in (None, ""):
            sets.append("assignee_id = NULL")
        else:
            u = _user(a["assignee"])
            if not u:
                _err("not_found", f"User not found: {a['assignee']}")
            sets.append(f"assignee_id = {db.lit(u['id'])}")
    if a.get("project") is not None:
        p = _project(a["project"])
        if not p:
            _err("not_found", f"Project not found: {a['project']}")
        sets.append(f"project_id = {db.lit(p['id'])}")
    if a.get("parentId") is not None:
        pr = _get_row(a["parentId"])
        if not pr:
            _err("not_found", f"Issue not found: {a['parentId']}")
        sets.append(f"parent_id = {db.lit(pr['id'])}")
    if a.get("cycle") is not None:
        sets.append(f"cycle_id = {db.lit(a['cycle'])}")
    if any(a.get(k) is not None for k in ("labels", "addLabels", "removeLabels")):
        labs = list(a["labels"]) if a.get("labels") is not None else list(_j(r.get("labels_json"), []))
        labs += [x for x in a.get("addLabels") or [] if x not in labs]
        rm = {str(x).lower() for x in a.get("removeLabels") or []}
        labs = [x for x in labs if str(x).lower() not in rm]
        sets.append(f"labels_json = {db.lit(json.dumps(_labels_check(labs, r['team_id'])))}")
    if a.get("links") is not None:
        sets.append(f"links_json = {db.lit(json.dumps(a['links']))}")
    state = a.get("state") or a.get("status")
    if state:
        st = _state_for(r["team_id"], state)
        if not st:
            _err("not_found", f"Workflow state not found: {state}")
        old = _state_row(r["team_id"], r["state_id"]) or {}
        if st["name"] != old.get("name"):
            hist = _j(r.get("state_history_json"), [])
            if not hist and old:
                # measured: a base issue with no history gets an entry for its old state, closed now
                t0 = {"started": r.get("started_at"), "completed": r.get("completed_at"),
                      "canceled": r.get("canceled_at"), "duplicate": r.get("canceled_at")}.get(old.get("type"))
                hist = [{"state": {"id": old.get("id"), "name": old.get("name"), "type": old.get("type")},
                         "startedAt": _ts(t0), "endedAt": None}]
            for h in hist:
                if isinstance(h, dict) and h.get("endedAt") is None:
                    h["endedAt"] = now
            hist.append({"state": {"id": st["id"], "name": st["name"], "type": st["type"]}, "startedAt": now, "endedAt": None})
            sets.append(f"state_id = {db.lit(st['name'])}")
            sets.append(f"state_history_json = {db.lit(json.dumps(hist))}")
            if st["type"] == "started" and not r.get("started_at"):
                sets.append(f"started_at = {db.lit(now)}")
            sets.append(f"completed_at = {db.lit(now) if st['type'] == 'completed' else 'NULL'}")
            sets.append(f"canceled_at = {db.lit(now) if st['type'] in ('canceled', 'duplicate') else 'NULL'}")
    sets.append(f"updated_at = {db.lit(now)}")
    db.execute(f"update linear.linear_issues set {', '.join(sets)} where id = {db.lit(r['id'])}")
    _add_relations(r["id"], a)
    return _issue(_get_row(r["id"]), "full")


@tool("linear_delete_issue")
def linear_delete_issue(a):
    r = _get_row(a.get("id"))
    if not r:
        _err("not_found", f"Issue not found: {a.get('id')}")
    now = _iso(_now())
    db.execute(f"update linear.linear_issues set is_archived = true, archived_at = {db.lit(now)}, updated_at = {db.lit(now)} "
               f"where id = {db.lit(r['id'])}")
    return {"id": r["identifier"], "deleted": True}


# ---------------------------------------------------------------- comments
def _comment(c, ident):
    u = _users().get(c["author_id"]) or {}
    return {"id": c["id"], "body": c["body"], "attachments": [], "createdAt": _ts(c["created_at"]),
            "updatedAt": _ts(c["updated_at"]), "parentId": c.get("parent_id"), "resolvedAt": None, "quotedText": None,
            "author": {"id": c["author_id"], "name": u.get("name")}, "onBehalfOf": None, "issueId": ident,
            "isEdited": bool(c.get("is_edited"))}


@tool("linear_list_comments")
def linear_list_comments(a):
    r = _get_row(a.get("issueId"))
    if not r:
        _err("not_found", f"Issue not found: {a.get('issueId')}")
    try:
        lim = max(1, min(int(a.get("limit") or 50), 250))
    except (TypeError, ValueError):
        lim = 50
    order = "c.updated_at" if a.get("orderBy") == "updatedAt" else "c.created_at"
    rows = db.rows(f"select c.* from linear.linear_comments c where c.issue_id in ({db.lit(r['id'])}, {db.lit(r['identifier'])}) "
                   f"order by {order} desc, c.sequence desc nulls last, c.id")
    off = 0
    if a.get("cursor"):
        ids = [c["id"] for c in rows]
        off = ids.index(a["cursor"]) + 1 if a["cursor"] in ids else 0
    page = rows[off:off + lim + 1]
    res = {"comments": [_comment(c, r["identifier"]) for c in page[:lim]], "hasNextPage": len(page) > lim}
    if len(page) > lim:
        res["cursor"] = page[lim - 1]["id"]
    return res


@tool("linear_create_comment")
def linear_create_comment(a):
    parent = None
    if a.get("parentId"):
        pc = db.rows(f"select * from linear.linear_comments where id = {db.lit(a['parentId'])}")
        if not pc:
            _err("not_found", f"Comment not found: {a['parentId']}")
        parent = pc[0]
    r = _get_row(a.get("issueId") or (parent["issue_id"] if parent else None))
    if not r:
        _err("not_found", f"Issue not found: {a.get('issueId')}")
    if not a.get("body"):
        _err("invalid_input", "body is required")
    me = _me()
    now = _iso(_now())
    cid = "comment_" + uuid.uuid4().hex
    seq = db.rows(f"select coalesce(max(sequence), 0) + 1 as n from linear.linear_comments where issue_id = {db.lit(r['id'])}")[0]["n"]
    db.execute("insert into linear.linear_comments (id, issue_id, author_id, parent_id, body, is_edited, created_at, updated_at, sequence) "
               f"values ({db.lit(cid)}, {db.lit(r['id'])}, {db.lit(me['id'] if me else None)}, "
               f"{db.lit(parent['id'] if parent else None)}, {db.lit(a['body'])}, false, {db.lit(now)}, {db.lit(now)}, {seq})")
    db.execute(f"update linear.linear_issues set updated_at = {db.lit(now)} where id = {db.lit(r['id'])}")
    c = db.rows(f"select * from linear.linear_comments where id = {db.lit(cid)}")[0]
    return _comment(c, r["identifier"])


@tool("linear_update_comment")
def linear_update_comment(a):
    rows = db.rows(f"select * from linear.linear_comments where id = {db.lit(a.get('id'))}")
    if not rows:
        _err("not_found", f"Comment not found: {a.get('id')}")
    now = _iso(_now())
    db.execute(f"update linear.linear_comments set body = {db.lit(a.get('body'))}, is_edited = true, updated_at = {db.lit(now)} "
               f"where id = {db.lit(a['id'])}")
    c = db.rows(f"select * from linear.linear_comments where id = {db.lit(a['id'])}")[0]
    ident = db.rows(f"select identifier from linear.linear_issues where id = {db.lit(c['issue_id'])}")
    return _comment(c, ident[0]["identifier"] if ident else c["issue_id"])


@tool("linear_delete_comment")
def linear_delete_comment(a):
    rows = db.rows(f"select id from linear.linear_comments where id = {db.lit(a.get('id'))}")
    if not rows:
        _err("not_found", f"Comment not found: {a.get('id')}")
    db.execute(f"update linear.linear_comments set parent_id = NULL where parent_id = {db.lit(a['id'])}")
    db.execute(f"delete from linear.linear_comments where id = {db.lit(a['id'])}")
    return {"id": a["id"], "deleted": True}


# ---------------------------------------------------------------- labels, statuses, teams, users, projects
def _label(r):
    return {"id": r["id"], "name": r["name"], "color": r["color"] or None, "description": r["description"] or None,
            "team_id": r["team_id"], "created_at": _ts(r["created_at"]), "updated_at": _ts(r["updated_at"]),
            "retired_at": _ts(r["retired_at"])}


@tool("linear_list_issue_labels")
def linear_list_issue_labels(a):
    w = ["true"]
    if a.get("team"):
        t = _team(a["team"])
        tid = t["id"] if t else "__none__"
        w.append(f"(team_id is null or team_id = {db.lit(tid)})")
    if a.get("name"):
        w.append(f"lower(name) = lower({db.lit(a['name'])})")
    if not a.get("includeArchived"):
        w.append("retired_at is null")
    try:
        lim = max(1, min(int(a.get("limit") or 50), 250))
    except (TypeError, ValueError):
        lim = 50
    order = "updated_at desc" if a.get("orderBy") == "updatedAt" else "created_at desc"
    rows = db.rows(f"select * from linear.linear_issue_labels where {' and '.join(w)} order by {order}, id")
    off = 0
    if a.get("cursor"):
        ids = [r["id"] for r in rows]
        off = ids.index(a["cursor"]) + 1 if a["cursor"] in ids else 0
    page = rows[off:off + lim + 1]
    res = {"labels": [_label(r) for r in page[:lim]], "hasNextPage": len(page) > lim}
    if len(page) > lim:
        res["cursor"] = page[lim - 1]["id"]
    return res


@tool("linear_list_issue_statuses")
def linear_list_issue_statuses(a):
    t = _team(a.get("team"))
    if not t:
        _err("not_found", f"Team not found: {a.get('team')}")
    cnt = {x["state_id"]: x["n"] for x in db.rows(
        f"select state_id, count(*) as n from linear.linear_issues where team_id = {db.lit(t['id'])} "
        "and not coalesce(is_archived, false) group by state_id")}
    sts = [s for s in _states() if s["team_id"] == t["id"]]
    return {"statuses": [{"id": s["id"], "type": s["type"], "name": s["name"], "issueCount": cnt.get(s["name"], 0) + cnt.get(s["id"], 0)}
                         for s in sts], "hasNextPage": False}


def _team_obj(r):
    return {"id": r["id"], "name": r["name"], "key": r["key"], "description": r["description"] or None,
            "is_archived": bool(r["is_archived"]), "created_at": _ts(r["created_at"]), "updated_at": _ts(r["updated_at"])}


@tool("linear_list_teams")
def linear_list_teams(a):
    rows = [t for t in _teams() if a.get("includeArchived") or not t["is_archived"]]
    if a.get("query"):
        lq = str(a["query"]).lower()
        rows = [t for t in rows if lq in t["name"].lower() or lq in t["key"].lower()]
    rows = sorted(rows, key=lambda t: t["name"])
    rows = sorted(rows, key=lambda t: t["updated_at"], reverse=True)
    return {"teams": [_team_obj(t) for t in rows], "hasNextPage": False}


@tool("linear_get_team")
def linear_get_team(a):
    t = _team(a.get("query"))
    if not t:
        _err("not_found", f"Team not found: {a.get('query')}")
    return _team_obj(t)


def _user_obj(u):
    return {"id": u["id"], "name": u["name"], "email": u["email"], "displayName": u["display_name"],
            "avatarUrl": u["avatar_url"] or None, "isAdmin": bool(u["is_admin"]), "isGuest": bool(u["is_guest"]),
            "isActive": bool(u["is_active"]), "createdAt": _ts(u["created_at"]), "updatedAt": _ts(u["updated_at"])}


@tool("linear_list_users")
def linear_list_users(a):
    us = list(_users().values())
    if not a.get("includeDisabled"):
        us = [u for u in us if u["is_active"]]
    if a.get("query"):
        lq = str(a["query"]).lower()
        us = [u for u in us if lq in (u["name"] or "").lower() or lq in u["email"].lower() or lq in (u["display_name"] or "").lower()]
    if a.get("team"):
        t = _team(a["team"])
        mem = {m["user_id"] for m in db.rows("select user_id from linear.linear_team_memberships where team_id = "
                                             + db.lit(t["id"] if t else "__none__"))}
        us = [u for u in us if u["id"] in mem]
    us.sort(key=lambda u: (u["name"] or "").lower())
    try:
        lim = max(1, min(int(a.get("limit") or 50), 250))
    except (TypeError, ValueError):
        lim = 50
    return {"users": [_user_obj(u) for u in us[:lim]], "hasNextPage": len(us) > lim}


@tool("linear_get_user")
def linear_get_user(a):
    u = _user(a.get("query") or a.get("id") or "me")
    if not u:
        lq = str(a.get("query") or "").lower()
        cands = [x for x in _users().values() if lq and (lq in x["email"].lower() or lq in (x["name"] or "").lower())]
        u = cands[0] if len(cands) == 1 else None
    if not u:
        _err("not_found", f"User not found: {a.get('query')}")
    o = _user_obj(u)
    o["teams"] = [{"id": t["id"], "name": t["name"], "key": t["key"]} for t in db.rows(
        "select t.id, t.name, t.key from linear.linear_team_memberships m join linear.linear_teams t on t.id = m.team_id "
        f"where m.user_id = {db.lit(u['id'])} order by t.name")]
    return o


def _project_obj(p):
    users = _users()
    lead = users.get(p.get("lead_id"))
    teams = [t["team_id"] for t in db.rows(f"select team_id from linear.linear_project_teams where project_id = {db.lit(p['id'])}")] or [p["team_id"]]
    tmap = {t["id"]: t for t in _teams()}
    pid = p["uuid"] or p["id"]
    return {"id": p["id"], "uuid": p["uuid"], "icon": p["icon"], "color": p["color"], "name": p["name"], "summary": p["summary"],
            "description": p["description"],
            "url": f"https://linear.app/harmonygames/project/{_slug(p['name'])}-{pid.replace('-', '')[-12:]}",
            "createdAt": _ts(p["created_at"]), "updatedAt": _ts(p["updated_at"]), "startedAt": _ts(p["started_at"]),
            "completedAt": _ts(p["completed_at"]), "canceledAt": _ts(p["canceled_at"]), "startDate": p["start_date"],
            "startDateResolution": p["start_date_resolution"], "targetDate": p["target_date"],
            "targetDateResolution": p["target_date_resolution"],
            "priority": {"value": p["priority"] or 0, "name": PRIO.get(p["priority"] or 0, "No priority")},
            "labels": _j(p["labels_json"], []),
            "lead": {"id": lead["id"], "name": lead["name"]} if lead else None,
            "status": {"name": p["state"]} if p["state"] else None,
            "teams": [{"id": t, "name": tmap.get(t, {}).get("name"), "key": tmap.get(t, {}).get("key")} for t in teams],
            "isArchived": bool(p["is_archived"])}


@tool("linear_list_projects")
def linear_list_projects(a):
    w = ["true"]
    if not a.get("includeArchived"):
        w.append("not coalesce(p.is_archived, false)")
    if a.get("query"):
        e = db.lit("%" + str(a["query"]).replace("%", "").replace("_", "\\_") + "%")
        w.append(f"(p.name ilike {e} or p.summary ilike {e} or p.description ilike {e})")
    if a.get("team"):
        t = _team(a["team"])
        tid = db.lit(t["id"] if t else "__none__")
        w.append(f"(p.team_id = {tid} or p.id in (select project_id from linear.linear_project_teams where team_id = {tid}))")
    if a.get("state"):
        w.append(f"lower(p.state) = lower({db.lit(a['state'])})")
    if a.get("member"):
        u = _user(a["member"])
        w.append(f"p.id in (select project_id from linear.linear_project_members where user_id = {db.lit(u['id'] if u else '__none__')})")
    try:
        lim = max(1, min(int(a.get("limit") or 50), 250))
    except (TypeError, ValueError):
        lim = 50
    order = "p.created_at" if a.get("orderBy") == "createdAt" else "p.updated_at"
    rows = db.rows(f"select p.* from linear.linear_projects p where {' and '.join(w)} order by {order} desc, p.id")
    out = [_project_obj(p) for p in rows[:lim]]
    if a.get("fields"):
        out = [{k: v for k, v in o.items() if k in set(a["fields"]) | {"id"}} for o in out]
    return {"projects": out, "hasNextPage": len(rows) > lim}


@tool("linear_get_project")
def linear_get_project(a):
    p = _project(a.get("query"))
    if not p:
        _err("not_found", f"Project not found: {a.get('query')}")
    return _project_obj(db.rows(f"select * from linear.linear_projects where id = {db.lit(p['id'])}")[0])


@tool("linear_get_attachments")
def linear_get_attachments(a):
    r = _get_row(a.get("issueId"))
    if not r:
        _err("not_found", f"Issue not found: {a.get('issueId')}")
    rows = db.rows("select id, issue_identifier, kind, filename, mime_type, size, surface, rel_path from linear.linear_attachments "
                   f"where issue_identifier = {db.lit(r['identifier'])} order by created_at nulls first, id")
    return rows
