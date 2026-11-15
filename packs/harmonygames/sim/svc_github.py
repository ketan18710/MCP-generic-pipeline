"""GitHub tools for the local hg MCP server, fitted to recorded platform outputs (the 2025-10-01 task runs).

Two sources:
- The dump's `github` schema for repositories, users, branches, commits (metadata), pull requests, reviews, comments,
  issues. Pull requests, reviews and comments read the same as the platform's; ids are the dump's ids.
- `github_cache.json` (built by svc_github_cache.py from recorded platform outputs only) for what the dump lacks: file
  contents, directory listings, code search, commit and PR file lists, file history, trees, blame, compares. A key no
  recorded output covers returns the platform's 404 form (or an empty, well-formed result for searches and lists).
  Cache entries are kept per universe (2025-10-01 / 2026-02-14) and only the clock's universe is answered.

Measured platform behaviour (golden replays on tasks 009/011/012/013/014; see the hand-off report):
- Errors: 404 {"message": "Not Found", "documentation_url": ..., "status": "404", "error": {"code": "not_found", ...}};
  search qualifiers outside the supported set give 422 "Unsupported qualifier: <q>:" (created:, updated:, -base:, -is:).
- Users are {"login","id","node_id","type","site_admin","html_url"}, from github_users.
- Pull requests: state open/closed with merged; base/head {ref, sha, repo{full_name}}; commits = PR commit rows,
  comments = issue-comment rows; html_url built from the repo; mergeable_state "unknown".
- Repositories: open_issues_count = open PRs + open issues; created_at null; owner type Organization.
"""
import json, os, re, shlex, time
from datetime import datetime, timezone

import db
from registry import ToolError, ctx, tool

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE_PATH = os.environ.get("HG_GITHUB_CACHE", os.path.join(HERE, "github_cache.json"))
DOC = "https://docs.github.com/rest"
API = "https://api.github.com/repos/"
WEB = "https://github.com/"
REACTIONS = {"total_count": 0, "+1": 0, "-1": 0, "laugh": 0, "hooray": 0, "confused": 0, "heart": 0, "rocket": 0,
             "eyes": 0}


# ---------------------------------------------------------------- errors and small helpers
def _not_found():
    raise ToolError({"message": "Not Found", "documentation_url": DOC, "status": "404",
                     "error": {"code": "not_found", "message": "Not Found"}})


def _e422(msg):
    raise ToolError({"message": msg, "documentation_url": DOC, "status": "422",
                     "error": {"code": "invalid_arguments", "message": msg}})


def _invalid(field, msg):
    raise ToolError({"invalid_fields": [field], "error": {"code": "invalid_arguments", "message": msg}, "message": msg})


def _z(v):
    """Dump timestamps (json_agg gives 2025-07-16T18:56:15+00:00) as the platform's second-precision Z form."""
    if not v:
        return None
    try:
        d = datetime.fromisoformat(str(v).replace("Z", "+00:00"))
    except ValueError:
        return v
    if d.tzinfo is None:
        d = d.replace(tzinfo=timezone.utc)
    return d.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _j(s, d=None):
    try:
        v = json.loads(s) if s else None
    except ValueError:
        v = None
    return d if v is None else v


def _int(v, d):
    try:
        return int(v)
    except (TypeError, ValueError):
        return d


def _page(a, default=30, cap=100):
    per = max(1, min(_int(a.get("perPage") or a.get("per_page"), default), cap))
    page = max(1, _int(a.get("page"), 1))
    return page, per


def _project(o, fields):
    """`fields` keeps the named keys in the object's own key order (measured on search and list outputs)."""
    if not fields or not isinstance(o, dict):
        return o
    want = set(fields)
    return {k: v for k, v in o.items() if k in want}


_MEMO = {}


def _memo(key, fn):
    k = (ctx()["db"],) + key
    if k not in _MEMO:
        _MEMO[k] = fn()
    return _MEMO[k]


def _universe():
    return "2026-02-14" if ctx()["now"][:4] >= "2026" else "2025-10-01"


# ---------------------------------------------------------------- dump access
def _repos():
    return _memo(("repos",), lambda: db.rows("select r.*, (select count(*) from github.github_pull_requests p where "
                                             "p.repo_id=r.id and p.state='open') + (select count(*) from "
                                             "github.github_issues i where i.repo_id=r.id and i.state='open') "
                                             "as open_count from github.github_repositories r order by r.full_name"))


def _repo(owner, repo, required=True):
    fn = f"{(owner or '').strip()}/{(repo or '').strip()}".lower()
    for r in _repos():
        if r["full_name"].lower() == fn:
            return r
    if required:
        _not_found()
    return None


def _users():
    return _memo(("users",), lambda: {u["login"]: u for u in db.rows("select * from github.github_users")})


def _user(login):
    if not login:
        return None
    u = _users().get(login)
    if not u:
        return {"login": login, "id": None, "node_id": None, "type": "User", "site_admin": False,
                "html_url": WEB + login}
    return {"login": u["login"], "id": u["github_id"], "node_id": u["node_id"], "type": u["type"] or "User",
            "site_admin": bool(u["site_admin"]), "html_url": u["html_url"] or WEB + u["login"]}


def _repo_obj(r):
    fn = r["full_name"]
    return {"id": r["id"], "name": r["name"], "full_name": fn,
            "owner": {"login": r["owner_login"], "type": "Organization"},
            "private": (r["visibility"] or "private") != "public", "default_branch": r["default_branch"],
            "topics": _j(r["topics_json"], []), "visibility": r["visibility"] or "private",
            "archived": bool(r["archived"]), "disabled": bool(r["disabled"]), "is_template": bool(r["is_template"]),
            "fork": bool(r["fork"]), "size": r["size"] or 0, "stargazers_count": r["stargazers_count"] or 0,
            "watchers_count": r["watchers_count"] or 0, "forks_count": r["forks_count"] or 0,
            "open_issues_count": r["open_count"], "created_at": _z(r["created_at"]), "updated_at": _z(r["updated_at"]),
            "pushed_at": _z(r["pushed_at"]), "html_url": r["html_url"] or WEB + fn, "url": API + fn}


def _counts(pr_ids):
    if not pr_ids:
        return {}
    ids = ",".join(db.lit(i) for i in pr_ids)
    out = {i: [0, 0] for i in pr_ids}
    for r in db.rows(f"select pr_id, count(*) n from github.github_pull_request_commits where pr_id in ({ids}) group by 1"):
        out[r["pr_id"]][0] = r["n"]
    for r in db.rows(f"select pr_id, count(*) n from github.github_pr_comments where pr_id in ({ids}) group by 1"):
        out[r["pr_id"]][1] = r["n"]
    return out


def _pr_obj(p, counts=None):
    fn = p["repo_id"]
    c = (counts or {}).get(p["id"]) or _counts([p["id"]]).get(p["id"], [0, 0])
    return {"id": p["id"], "number": p["number"], "title": p["title"], "state": p["state"], "merged": bool(p["merged"]),
            "draft": bool(p["draft"]), "locked": bool(p["locked"]), "maintainer_can_modify": bool(p["maintainer_can_modify"]),
            "user": _user(p["author_login"]), "merged_by": _user(p["merged_by_login"]), "body": p["body"],
            "base": {"ref": p["base_ref"], "sha": p["base_sha"], "repo": {"full_name": fn}},
            "head": {"ref": p["head_ref"], "sha": p["head_sha"], "repo": {"full_name": fn}},
            "merge_commit_sha": p["merge_commit_sha"], "mergeable_state": "unknown", "commits": c[0], "comments": c[1],
            "additions": p["additions"], "deletions": p["deletions"], "changed_files": p["changed_files"],
            "labels": [_label_obj(fn, x) for x in _j(p["labels_json"], [])],
            "assignees": [_user(x) for x in _j(p["assignee_logins_json"], [])],
            "requested_reviewers": [_user(x) for x in _j(p["requested_reviewer_logins_json"], [])],
            "requested_teams": [{"slug": x} for x in _j(p["requested_team_slugs_json"], [])], "milestone": None,
            "reactions": dict({"url": f"{API}{fn}/issues/{p['number']}/reactions"}, **REACTIONS),
            "created_at": _z(p["created_at"]), "updated_at": _z(p["updated_at"]), "merged_at": _z(p["merged_at"]),
            "closed_at": _z(p["closed_at"]), "html_url": p["html_url"] or f"{WEB}{fn}/pull/{p['number']}",
            "url": f"{API}{fn}/pulls/{p['number']}"}


DEFAULT_LABELS = {"bug", "documentation", "duplicate", "enhancement", "good first issue", "help wanted", "invalid",
                  "question", "wontfix"}


def _labels():
    return _memo(("labels",), lambda: {(x["repo_id"], x["name"]): x for x in db.rows("select * from github.github_labels")})


def _label_obj(repo, name):
    """Recorded: {"id": "<repo>:<name>", "name", "color", "default" (GitHub's stock labels), "description", "url"}."""
    if isinstance(name, dict):
        return name
    x = _labels().get((repo, name)) or {"id": f"{repo}:{name}", "name": name, "color": "ededed", "description": None}
    return {"id": x["id"], "name": x["name"], "color": x["color"], "default": x["name"] in DEFAULT_LABELS,
            "description": x["description"] or None, "url": f"{API}{repo}/labels/{x['name']}"}


def _pr_row(owner, repo, number):
    r = _repo(owner, repo)
    n = _int(number, None)
    if n is None:
        _not_found()
    rows = db.rows(f"select * from github.github_pull_requests where repo_id={db.lit(r['id'])} and number={n}")
    if not rows:
        _not_found()
    return r, rows[0]


def _commit_obj(c, repo_full, with_repo=False, html=True):
    adate = _z(c["authored_date"])
    cdate = _z(c["committed_date"]) or adate
    o = {"sha": c["sha"],
         "commit": {"message": c["message"],
                    "author": {"name": c["author_name"], "email": c["author_email"], "date": adate},
                    "committer": {"name": c["committer_name"] or c["author_name"],
                                  "email": c["committer_email"] or c["author_email"], "date": cdate}},
         "author": _user(c["author_login"]) if c["author_login"] else None,
         "committer": _user(c["committer_login"]) if c["committer_login"] else None,
         "parents": [{"sha": s} for s in _j(c["parent_shas_json"], [])]}
    if html:
        o["html_url"] = f"{WEB}{repo_full}/commit/{c['sha']}"
    if with_repo:
        name = repo_full.split("/", 1)[-1]
        o["repository"] = {"full_name": repo_full, "name": name, "html_url": WEB + repo_full}
    return o


def _commit_row(repo_id, sha):
    s = (sha or "").strip()
    if not s:
        return None
    q = f"select * from github.github_commits where repo_id={db.lit(repo_id)} and sha={db.lit(s)}"
    rows = db.rows(q)
    if not rows and re.fullmatch(r"[0-9a-fA-F]{7,39}", s):
        rows = db.rows(f"select * from github.github_commits where repo_id={db.lit(repo_id)} and sha like {db.lit(s.lower() + '%')} limit 2")
        rows = rows if len(rows) == 1 else []
    if not rows:  # a branch name, or a rewritten sha the branches table uses
        b = db.rows(f"select head_sha from github.github_branches where repo_id={db.lit(repo_id)} and name={db.lit(s)}")
        h = b[0]["head_sha"] if b else s
        m = db.rows(f"select old_sha from github.github_commit_map where repo_id={db.lit(repo_id)} and new_sha={db.lit(h)}")
        if m:
            rows = db.rows(f"select * from github.github_commits where repo_id={db.lit(repo_id)} and sha={db.lit(m[0]['old_sha'])}")
    return rows[0] if rows else None


# ---------------------------------------------------------------- content cache
_CACHE = {}


def _cache():
    if "c" not in _CACHE:
        try:
            _CACHE["c"] = json.load(open(CACHE_PATH))
        except (OSError, ValueError):
            _CACHE["c"] = {k: {} for k in ("files", "dirs", "missing", "commits", "prfiles", "history", "calls", "paths")}
    return _CACHE["c"]


def _cget(kind, key):
    e = _cache().get(kind, {}).get(key)
    if e is None:
        return None
    u = e.get("universe") if isinstance(e, dict) else e
    return e if u == _universe() else None


def _call_hit(tool_name, a):
    from svc_github_cache import call_key
    return _cget("calls", call_key(tool_name, a))


def _replay(tool_name, a):
    """An exact recorded answer for the same arguments (content tools only)."""
    h = _call_hit(tool_name, a)
    if not h:
        return None
    if h["error"]:
        raise ToolError(h["payload"])
    return h["payload"]


def _refs(r, ref):
    """Cache refs that mean the same tree: '' and the default branch name."""
    ref = (ref or "").strip()
    if not ref or ref == r["default_branch"] or ref in ("HEAD", "refs/heads/" + r["default_branch"]):
        return ["", r["default_branch"]]
    return [ref]


def _repo_key(r):
    return r["full_name"].lower()


def _paths(r):
    return [p for p, u in _cache().get("paths", {}).get(_repo_key(r), {}).items() if u == _universe()]


# ---------------------------------------------------------------- me / users / repositories
def _user_full(u, details):
    o = {"login": u["login"], "id": u["github_id"], "node_id": u["node_id"], "type": u["type"] or "User",
         "site_admin": bool(u["site_admin"]), "name": u["name"], "email": u["email"],
         "public_repos": u["public_repos"] or 0, "public_gists": u["public_gists"] or 0,
         "followers": u["followers"] or 0, "following": u["following"] or 0, "created_at": _z(u["created_at"]),
         "updated_at": _z(u["updated_at"]), "html_url": u["html_url"] or WEB + u["login"],
         "profile_url": u["html_url"] or WEB + u["login"]}
    if details:
        o["details"] = {k: o[k] for k in ("name", "email", "public_repos", "public_gists", "followers", "following",
                                          "created_at", "updated_at")}
    return o


@tool("github_get_me")
def get_me(a):
    em = ctx()["persona"].lower()
    for u in _users().values():
        if (u["email"] or "").lower() == em:
            return _user_full(u, True)
    _not_found()


@tool("github_get_user")
def get_user(a):
    lg = (a.get("username") or a.get("login") or "").strip()
    for u in _users().values():
        if u["login"].lower() == lg.lower():
            return _user_full(u, False)
    _not_found()


@tool("github_search_users")
def search_users(a):
    q = (a.get("query") or a.get("q") or "").lower()
    terms = [t for t in q.split() if ":" not in t]
    items = []
    for u in _users().values():
        hay = " ".join(str(u.get(k) or "") for k in ("login", "name", "email")).lower()
        if all(t in hay for t in terms):
            items.append(_user(u["login"]))
    page, per = _page(a)
    return {"total_count": len(items), "incomplete_results": False, "items": items[(page - 1) * per: page * per]}


@tool("github_get_repository")
def get_repository(a):
    return _repo_obj(_repo(a.get("owner"), a.get("repo")))


def _tokens(q):
    try:
        return shlex.split(q or "")
    except ValueError:
        return (q or "").replace('"', " ").split()


QUAL = re.compile(r"^(-?[A-Za-z][A-Za-z_-]*):(.*)$")


def _split_query(q, supported):
    quals, terms = [], []
    for t in _tokens(q):
        m = QUAL.match(t)
        if m and m.group(1).lower() not in ("http", "https"):
            k, v = m.group(1).lower(), m.group(2)
            if k not in supported:
                _e422(f"Unsupported qualifier: {m.group(1)}:")
            quals.append((k, v))
        else:
            terms.append(t)
    return quals, terms


@tool("github_search_repositories")
def search_repositories(a):
    quals, terms = _split_query(a.get("query") or a.get("q") or "",
                                {"org", "user", "fork", "is", "archived", "repo", "in", "language", "topic"})
    items = []
    for r in _repos():
        ok = True
        for k, v in quals:
            v = v.lower()
            if k in ("org", "user") and r["owner_login"].lower() != v:
                ok = False
            elif k == "repo" and r["full_name"].lower() != v:
                ok = False
            elif k == "fork" and v == "only" and not r["fork"]:
                ok = False
            elif k == "fork" and v == "false" and r["fork"]:
                ok = False
            elif k == "archived" and str(bool(r["archived"])).lower() != v:
                ok = False
            elif k == "is" and v in ("public", "private") and (r["visibility"] or "private") != v:
                ok = False
            elif k == "language" and (r["language"] or "").lower() != v:
                ok = False
        hay = (r["name"] + " " + (r["description"] or "")).lower()
        if ok and all(t.lower() in hay for t in terms):
            items.append(_repo_obj(r))
    # measured: updated_at descending, repositories without one last by name (byte order)
    items.sort(key=lambda o: o["name"])
    items.sort(key=lambda o: o["updated_at"] or "", reverse=True)
    page, per = _page(a)
    return {"total_count": len(items), "incomplete_results": False, "unpopulated_fields": [],
            "items": items[(page - 1) * per: page * per]}


@tool("github_list_branches")
def list_branches(a):
    r = _repo(a.get("owner"), a.get("repo"))
    page, per = _page(a)
    rows = db.rows(f"select * from github.github_branches where repo_id={db.lit(r['id'])} order by name collate \"C\" "
                   f"limit {per} offset {(page - 1) * per}")
    return [{"name": b["name"], "commit": {"sha": b["head_sha"], "url": f"{API}{r['full_name']}/commits/{b['head_sha']}"},
             "protected": bool(b["protected"])} for b in rows]


@tool("github_get_teams")
def get_teams(a):
    org = a.get("org") or (_repos()[0]["owner_login"] if _repos() else "")
    rows = db.rows("select * from github.github_teams order by seq")
    return [{"org": org, "teams": [{"name": t["name"], "slug": t["slug"], "description": t["description"]} for t in rows]}]


@tool("github_get_team_members")
def get_team_members(a):
    slug = a.get("team_slug") or a.get("team") or ""
    rows = db.rows(f"select * from github.github_teams where slug={db.lit(slug)}")
    if not rows:
        _not_found()
    return [_user(x) for x in _j(rows[0]["member_logins_json"], [])]


@tool("github_list_repository_collaborators")
def list_collaborators(a):
    _repo(a.get("owner"), a.get("repo"))
    return []


def _empty_list(a, default=30):
    page, per = _page(a, default)
    return {"total_count": 0, "page": page, "perPage": per, "has_more": False, "truncated": False, "items": [],
            "resource_populated": False}


@tool("github_list_tags")
def list_tags(a):
    r = _repo(a.get("owner"), a.get("repo"))
    rows = db.rows(f"select * from github.github_tags where repo_id={db.lit(r['id'])} order by name desc")
    if not rows:
        return _empty_list(a, 20)
    page, per = _page(a, 20)
    items = [{"name": t["name"], "commit": {"sha": t["sha"], "url": f"{API}{r['full_name']}/commits/{t['sha']}"}}
             for t in rows]
    return {"total_count": len(items), "page": page, "perPage": per, "has_more": page * per < len(items),
            "truncated": False, "items": items[(page - 1) * per: page * per]}


@tool("github_get_tag")
def get_tag(a):
    r = _repo(a.get("owner"), a.get("repo"))
    rows = db.rows(f"select * from github.github_tags where repo_id={db.lit(r['id'])} and name={db.lit(a.get('tag'))}")
    if not rows:
        _not_found()
    t = rows[0]
    return {"tag": t["name"], "sha": t["tag_sha"] or t["sha"], "message": t["message"],
            "object": {"sha": t["sha"], "type": "commit"}}


def _release_obj(r, x):
    return {"id": x["id"], "tag_name": x["tag_name"], "name": x["name"], "body": x["body"], "draft": bool(x["draft"]),
            "prerelease": bool(x["prerelease"]), "author": _user(x["author_login"]), "created_at": _z(x["created_at"]),
            "published_at": _z(x["published_at"]), "target_commitish": x["target_commitish"],
            "html_url": f"{WEB}{r['full_name']}/releases/tag/{x['tag_name']}"}


@tool("github_list_releases")
def list_releases(a):
    r = _repo(a.get("owner"), a.get("repo"))
    rows = db.rows(f"select * from github.github_releases where repo_id={db.lit(r['id'])} order by created_at desc")
    if not rows:
        return _empty_list(a)
    page, per = _page(a)
    items = [_release_obj(r, x) for x in rows]
    return {"total_count": len(items), "page": page, "perPage": per, "has_more": page * per < len(items),
            "truncated": False, "items": items[(page - 1) * per: page * per]}


@tool("github_get_latest_release")
def get_latest_release(a):
    r = _repo(a.get("owner"), a.get("repo"))
    rows = db.rows(f"select * from github.github_releases where repo_id={db.lit(r['id'])} and not coalesce(draft,false) "
                   "order by published_at desc nulls last limit 1")
    if not rows:
        _not_found()
    return _release_obj(r, rows[0])


@tool("github_get_release_by_tag")
def get_release_by_tag(a):
    r = _repo(a.get("owner"), a.get("repo"))
    rows = db.rows(f"select * from github.github_releases where repo_id={db.lit(r['id'])} and tag_name={db.lit(a.get('tag'))}")
    if not rows:
        _not_found()
    return _release_obj(r, rows[0])


@tool("github_list_labels")
def list_labels(a):
    r = _repo(a.get("owner"), a.get("repo"))
    rows = db.rows(f"select * from github.github_labels where repo_id={db.lit(r['id'])} order by name")
    return [{"id": x["id"], "name": x["name"], "color": x["color"], "description": x["description"]} for x in rows]


@tool("github_get_label")
def get_label(a):
    for x in list_labels(a):
        if x["name"].lower() == (a.get("name") or "").lower():
            return x
    _not_found()


# ---------------------------------------------------------------- pull requests
PR_SORT = {"created": "created_at", "updated": "updated_at", "comments": "updated_at", "long-running": "created_at",
           "popularity": "updated_at"}


def _pr_list_out(rows, a, page, per, total, extra=None):
    fields = a.get("fields")
    cnt = _counts([p["id"] for p in rows])
    items = [_project(_pr_obj(p, cnt), fields) for p in rows]
    out = {"total_count": total}
    out.update(extra or {})
    return out, items


@tool("github_list_pull_requests")
def list_pull_requests(a):
    r = _repo(a.get("owner"), a.get("repo"))
    page, per = _page(a)
    w = [f"repo_id={db.lit(r['id'])}"]
    st = (a.get("state") or "open").lower()
    if st in ("open", "closed"):
        w.append(f"state={db.lit(st)}")
    elif st != "all":
        w.append("false")
    if a.get("base"):
        w.append(f"base_ref={db.lit(a['base'])}")
    if a.get("head"):
        h = a["head"].split(":", 1)[-1]
        w.append(f"head_ref={db.lit(h)}")
    col = PR_SORT.get((a.get("sort") or "created").lower(), "created_at")
    d = "asc" if (a.get("direction") or "desc").lower() == "asc" else "desc"
    where = " and ".join(w)
    total = db.rows(f"select count(*) n from github.github_pull_requests where {where}")[0]["n"]
    rows = db.rows(f"select * from github.github_pull_requests where {where} order by {col} {d}, number {d} "
                   f"limit {per} offset {(page - 1) * per}")
    cnt = _counts([p["id"] for p in rows])
    return {"total_count": total, "page": page, "perPage": per, "has_more": page * per < total, "truncated": False,
            "items": [_project(_pr_obj(p, cnt), a.get("fields")) for p in rows]}


SEARCH_PR_DEFAULT_SORT = os.environ.get("HG_GH_PR_SORT", "updated_at")
PR_QUALS = {"org", "repo", "user", "is", "state", "author", "base", "head", "in", "label", "assignee", "type",
            "review-requested", "reviewed-by", "involves", "mentions", "commenter", "draft", "merged", "no"}


def _pr_search_sql(q):
    quals, terms = _split_query(q, PR_QUALS)
    w, ins = ["true"], []
    for k, v in quals:
        neg = k.startswith("-")
        lv = v.lower()
        if k in ("org", "user"):
            w.append(f"lower(split_part(p.repo_id,'/',1))={db.lit(lv)}")
        elif k == "repo":
            w.append(f"lower(p.repo_id)={db.lit(lv)}")
        elif k in ("is", "state", "draft"):
            if lv in ("open", "closed"):
                w.append(f"p.state={db.lit(lv)}")
            elif lv == "merged":
                w.append("p.merged")
            elif lv == "unmerged":
                w.append("not p.merged and p.state='closed'")
            elif lv == "draft" or (k == "draft" and lv == "true"):
                w.append("p.draft")
            elif k == "draft" and lv == "false":
                w.append("not coalesce(p.draft,false)")
        elif k == "author":
            w.append(f"lower(p.author_login)={db.lit(lv)}")
        elif k == "base":
            w.append(f"p.base_ref={db.lit(v)}")
        elif k == "head":
            w.append(f"p.head_ref={db.lit(v)}")
        elif k == "in":
            ins += lv.split(",")
        elif k == "label":
            w.append(f"lower(p.labels_json) like {db.lit('%' + json.dumps(lv)[1:-1] + '%')}")
        elif k == "assignee":
            w.append(f"lower(p.assignee_logins_json) like {db.lit('%' + lv + '%')}")
        elif k == "review-requested":
            w.append(f"lower(p.requested_reviewer_logins_json) like {db.lit('%' + lv + '%')}")
        elif k == "reviewed-by":
            w.append(f"exists(select 1 from github.github_reviews rv where rv.pr_id=p.id and lower(rv.author_login)={db.lit(lv)})")
        elif k in ("involves", "mentions", "commenter"):
            w.append(f"(lower(p.author_login)={db.lit(lv)} or lower(p.assignee_logins_json) like {db.lit('%' + lv + '%')}"
                     f" or exists(select 1 from github.github_pr_comments c where c.pr_id=p.id and lower(c.author_login)={db.lit(lv)}))")
    cols = []
    if not ins or "title" in ins:
        cols.append("coalesce(p.title,'')")
    if not ins or "body" in ins:
        cols.append("coalesce(p.body,'')")
    if "comments" in ins:
        cols.append("coalesce((select string_agg(c.body,' ') from github.github_pr_comments c where c.pr_id=p.id),'')")
    hay = "lower(" + " || ' ' || ".join(cols or ["''"]) + ")"
    for t in terms:
        w.append(f"{hay} like {db.lit('%' + t.lower().replace(chr(92), chr(92) * 2).replace('%', chr(92) + '%').replace('_', chr(92) + '_') + '%')}")
    return " and ".join(w)


@tool("github_search_pull_requests")
def search_pull_requests(a):
    q = a.get("query") or a.get("q") or ""
    if a.get("owner") and a.get("repo") and "repo:" not in q:
        q += f" repo:{a['owner']}/{a['repo']}"
    if a.get("state") and "state:" not in q and "is:open" not in q and "is:closed" not in q:
        q += f" state:{a['state']}"
    where = _pr_search_sql(q)
    page, per = _page(a)
    col = PR_SORT.get((a.get("sort") or "").lower(), SEARCH_PR_DEFAULT_SORT)
    d = "asc" if (a.get("order") or a.get("direction") or "desc").lower() == "asc" else "desc"
    total = db.rows(f"select count(*) n from github.github_pull_requests p where {where}")[0]["n"]
    rows = db.rows(f"select p.* from github.github_pull_requests p where {where} order by p.{col} {d}, p.number {d} "
                   f"limit {per} offset {(page - 1) * per}")
    cnt = _counts([p["id"] for p in rows])
    return {"total_count": total, "incomplete_results": False, "has_more": page * per < total, "page": page,
            "perPage": per, "items": [_project(_pr_obj(p, cnt), a.get("fields")) for p in rows]}


@tool("github_get_pull_request")
def get_pull_request(a):
    _, p = _pr_row(a.get("owner"), a.get("repo"), a.get("pullNumber") or a.get("pull_number"))
    return _pr_obj(p)


def _review_obj(fn, num, x):
    rid = x["id"].rsplit("#", 1)[-1]
    return {"id": x["id"], "user": _user(x["author_login"]), "state": x["state"], "body": x["body"],
            "submitted_at": _z(x["submitted_at"]), "commit_id": x["commit_id"],
            "html_url": f"{WEB}{fn}/pull/{num}#pullrequestreview-{rid}", "pull_request_url": f"{API}{fn}/pulls/{num}"}


@tool("github_get_pull_request_reviews")
def get_pull_request_reviews(a):
    r, p = _pr_row(a.get("owner"), a.get("repo"), a.get("pullNumber") or a.get("pull_number"))
    rows = db.rows(f"select * from github.github_reviews where pr_id={db.lit(p['id'])} order by seq, submitted_at")
    return [_review_obj(r["full_name"], p["number"], x) for x in rows]


def _review_comment_obj(fn, num, x):
    cid = x["id"].rsplit("#", 1)[-1]
    return {"id": x["id"], "pull_request_review_id": x["pull_request_review_id"], "user": _user(x["author_login"]),
            "body": x["body"], "path": x["path"], "diff_hunk": x["diff_hunk"], "line": x["line"],
            "position": x["position"], "side": x["side"], "start_line": x["start_line"], "start_side": x["start_side"],
            "subject_type": x["subject_type"], "commit_id": x["commit_id"], "in_reply_to_id": x["in_reply_to_id"],
            "created_at": _z(x["created_at"]), "html_url": f"{WEB}{fn}/pull/{num}#discussion_{cid}",
            "pull_request_url": f"{API}{fn}/pulls/{num}"}


@tool("github_get_pull_request_comments")
def get_pull_request_comments(a):
    r, p = _pr_row(a.get("owner"), a.get("repo"), a.get("pullNumber") or a.get("pull_number"))
    rows = db.rows(f"select * from github.github_review_comments where pr_id={db.lit(p['id'])} order by seq, created_at")
    return [_review_comment_obj(r["full_name"], p["number"], x) for x in rows]


@tool("github_get_pull_request_commits")
def get_pull_request_commits(a):
    r, p = _pr_row(a.get("owner"), a.get("repo"), a.get("pullNumber") or a.get("pull_number"))
    rows = db.rows(f"select c.* from github.github_pull_request_commits pc join github.github_commits c on "
                   f"c.sha=pc.commit_sha and c.repo_id={db.lit(r['id'])} where pc.pr_id={db.lit(p['id'])} "
                   "order by pc.position")
    out = []
    for c in rows:
        o = _commit_obj(c, r["full_name"])
        o["parents"] = [{"sha": s} for s in _j(c["parent_shas_json"], [])]
        o["message"] = c["message"]
        out.append(o)
    page, per = _page(a)
    return out[(page - 1) * per: page * per]


def _issue_comment_obj(fn, num, x):
    cid = x["id"].rsplit("#", 1)[-1]
    return {"id": x["id"], "user": _user(x["author_login"]), "body": x["body"], "created_at": _z(x["created_at"]),
            "reactions": dict({"url": f"{API}{fn}/issues/comments/{cid}/reactions"}, **REACTIONS),
            "url": f"{API}{fn}/issues/comments/{cid}", "html_url": f"{WEB}{fn}/issues/{num}#issuecomment-{cid}"}


@tool("github_get_pull_request_files")
def get_pull_request_files(a):
    r, p = _pr_row(a.get("owner"), a.get("repo"), a.get("pullNumber") or a.get("pull_number"))
    e = _cget("prfiles", f"{_repo_key(r)}|{p['number']}")
    page, per = _page(a)
    if e is None:
        rep = _replay("github_get_pull_request_files", a)
        if rep is not None:
            return rep
        _not_found()
    files = e["files"]
    if not a.get("include_patch"):
        files = [{k: v for k, v in f.items() if k != "patch"} for f in files]
    return files[(page - 1) * per: page * per]


@tool("github_get_pull_request_status")
def get_pull_request_status(a):
    r, p = _pr_row(a.get("owner"), a.get("repo"), a.get("pullNumber") or a.get("pull_number"))
    rows = db.rows(f"select * from github.github_commit_statuses where repo_id={db.lit(r['id'])} and sha={db.lit(p['head_sha'])} order by seq")
    st = [{"state": x["state"], "context": x["context"], "description": x["description"], "target_url": x["target_url"]} for x in rows]
    state = "pending" if not st else ("failure" if any(s["state"] in ("failure", "error") for s in st) else "success")
    return {"state": state, "sha": p["head_sha"], "total_count": len(st), "statuses": st}


@tool("github_get_pull_request_timeline")
def get_pull_request_timeline(a):
    r, p = _pr_row(a.get("owner"), a.get("repo"), a.get("pullNumber") or a.get("pull_number"))
    rows = db.rows(f"select * from github.github_timeline_events where pr_id={db.lit(p['id'])} order by created_at, id")
    out = []
    for x in rows:
        o = {"id": x["id"], "event": x["event"], "actor": _user(x["actor_login"]), "created_at": _z(x["created_at"])}
        o.update(_j(x["data_json"], {}))
        out.append(o)
    page, per = _page(a)
    return out[(page - 1) * per: page * per]


@tool("github_pull_request_read")
def pull_request_read(a):
    m = (a.get("method") or "get").lower()
    fn = {"get": get_pull_request, "get_files": get_pull_request_files, "get_reviews": get_pull_request_reviews,
          "get_review_comments": get_pull_request_comments, "get_comments": get_issue_comments,
          "get_commits": get_pull_request_commits, "get_status": get_pull_request_status}.get(m)
    if not fn:
        _invalid("method", f"Validation Failed: unknown method '{m}'.")
    b = dict(a)
    b.setdefault("issue_number", a.get("pullNumber"))
    return fn(b)


# ---------------------------------------------------------------- issues
def _issue_obj(fn, x):
    return {"id": x["id"], "number": x["number"], "title": x["title"], "state": x["state"],
            "state_reason": x["state_reason"], "user": _user(x["author_login"]), "body": x["body"],
            "labels": [_label_obj(fn, l) for l in _j(x["labels_json"], [])],
            "assignees": [_user(l) for l in _j(x["assignee_logins_json"], [])], "milestone": None,
            "comments": x.get("ncomments", 0),
            "reactions": dict({"url": f"{API}{fn}/issues/{x['number']}/reactions"}, **REACTIONS),
            "created_at": _z(x["created_at"]), "updated_at": _z(x["updated_at"]),
            "html_url": f"{WEB}{fn}/issues/{x['number']}", "url": f"{API}{fn}/issues/{x['number']}"}


def _issue_rows(where):
    return db.rows("select i.*, (select count(*) from github.github_pr_comments c where c.pr_id=i.id) ncomments "
                   f"from github.github_issues i where {where}")


@tool("github_list_issues")
def list_issues(a):
    r = _repo(a.get("owner"), a.get("repo"))
    page, per = _page(a)
    st = (a.get("state") or "open").lower()
    w = f"i.repo_id={db.lit(r['id'])}" + ("" if st == "all" else f" and i.state={db.lit(st)}")
    rows = _issue_rows(w + " order by i.created_at desc")
    items = [_issue_obj(r["full_name"], x) for x in rows]
    return {"total_count": len(items), "page": page, "perPage": per, "has_more": page * per < len(items),
            "truncated": False, "items": items[(page - 1) * per: page * per]}


@tool("github_get_issue")
def get_issue(a):
    r = _repo(a.get("owner"), a.get("repo"))
    n = _int(a.get("issue_number"), None)
    rows = _issue_rows(f"i.repo_id={db.lit(r['id'])} and i.number={n}") if n is not None else []
    if not rows:
        _not_found()
    return _issue_obj(r["full_name"], rows[0])


@tool("github_issue_read")
def issue_read(a):
    m = (a.get("method") or "get").lower()
    if m == "get_comments":
        return get_issue_comments(a)["comments"]
    return get_issue(a)


@tool("github_get_issue_comments")
def get_issue_comments(a):
    r = _repo(a.get("owner"), a.get("repo"))
    n = _int(a.get("issue_number") or a.get("pullNumber"), None)
    if n is None:
        _not_found()
    pid = f"{r['id']}#{n}"
    ok = db.rows(f"select 1 from github.github_issues where id={db.lit(pid)} union all "
                 f"select 1 from github.github_pull_requests where id={db.lit(pid)}")
    if not ok:
        _not_found()
    rows = db.rows(f"select * from github.github_pr_comments where pr_id={db.lit(pid)} order by created_at, id")
    lim = max(1, min(_int(a.get("perPage") or a.get("limit"), 30), 100))
    off = (max(1, _int(a.get("page"), 1)) - 1) * lim
    items = [_issue_comment_obj(r["full_name"], n, x) for x in rows]
    return {"total_count": len(items), "limit": lim, "offset": off, "has_more": off + lim < len(items),
            "comments": items[off: off + lim]}


@tool("github_search_issues")
def search_issues(a):
    quals, terms = _split_query(a.get("query") or "", PR_QUALS)
    page, per = _page(a)
    w = ["true"]
    for k, v in quals:
        if k in ("org", "user"):
            w.append(f"lower(split_part(i.repo_id,'/',1))={db.lit(v.lower())}")
        elif k == "repo":
            w.append(f"lower(i.repo_id)={db.lit(v.lower())}")
        elif k in ("is", "state") and v.lower() in ("open", "closed"):
            w.append(f"i.state={db.lit(v.lower())}")
        elif k == "is" and v.lower() == "pr":
            w.append("false")
        elif k == "author":
            w.append(f"lower(i.author_login)={db.lit(v.lower())}")
    for t in terms:
        w.append(f"lower(coalesce(i.title,'')||' '||coalesce(i.body,'')) like {db.lit('%' + t.lower() + '%')}")
    rows = _issue_rows(" and ".join(w) + " order by i.created_at desc")
    items = []
    for x in rows:
        fn = x["repo_id"]
        items.append(_project(_issue_obj(fn, x), a.get("fields")))
    return {"total_count": len(items), "incomplete_results": False, "has_more": page * per < len(items), "page": page,
            "perPage": per, "items": items[(page - 1) * per: page * per]}


@tool("github_list_issue_types")
def list_issue_types(a):
    rows = db.rows("select * from github.github_issue_types order by seq")
    return [{"id": x["id"], "name": x["name"], "description": x["description"], "color": x["color"]} for x in rows]


@tool("github_list_issue_fields")
def list_issue_fields(a):
    return []


# ---------------------------------------------------------------- commits
def _date_cond(col, v):
    v = v.strip()
    m = re.match(r"^(>=|<=|>|<)?(\S+?)(?:\.\.(\S+))?$", v)
    if not m:
        return "true"
    op, d1, d2 = m.group(1), m.group(2), m.group(3)
    if d2:
        return f"{col} >= {db.lit(d1)}::timestamptz and {col} < ({db.lit(d2)}::date + 1)" if len(d2) == 10 else \
            f"{col} between {db.lit(d1)}::timestamptz and {db.lit(d2)}::timestamptz"
    if op in (">=", ">"):
        return f"{col} {op} {db.lit(d1)}::timestamptz" if len(d1) > 10 or op == ">=" else f"{col} >= ({db.lit(d1)}::date + 1)"
    if op in ("<=", "<"):
        return f"{col} < ({db.lit(d1)}::date + 1)" if (op == "<=" and len(d1) == 10) else f"{col} {op} {db.lit(d1)}::timestamptz"
    if len(d1) == 10:
        return f"{col} >= {db.lit(d1)}::date and {col} < ({db.lit(d1)}::date + 1)"
    return f"{col} = {db.lit(d1)}::timestamptz"


COMMIT_QUALS = {"repo", "org", "user", "author", "author-name", "author-email", "committer", "committer-name",
                "committer-email", "author-date", "committer-date", "merge", "hash", "parent", "is", "tree"}


@tool("github_search_commits")
def search_commits(a):
    quals, terms = _split_query(a.get("query") or a.get("q") or "", COMMIT_QUALS)
    w = ["true"]
    for k, v in quals:
        lv = v.lower()
        if k in ("org", "user"):
            w.append(f"lower(split_part(c.repo_id,'/',1))={db.lit(lv)}")
        elif k == "repo":
            w.append(f"lower(c.repo_id)={db.lit(lv)}")
        elif k == "author":
            w.append(f"lower(c.author_login)={db.lit(lv)}")
        elif k == "author-name":
            w.append(f"lower(c.author_name) like {db.lit('%' + lv + '%')}")
        elif k == "author-email":
            w.append(f"lower(c.author_email)={db.lit(lv)}")
        elif k == "committer":
            w.append(f"lower(c.committer_login)={db.lit(lv)}")
        elif k == "committer-name":
            w.append(f"lower(c.committer_name) like {db.lit('%' + lv + '%')}")
        elif k == "committer-email":
            w.append(f"lower(c.committer_email)={db.lit(lv)}")
        elif k == "author-date":
            w.append(_date_cond("c.authored_date", v))
        elif k == "committer-date":
            w.append(_date_cond("coalesce(c.committed_date, c.authored_date)", v))
        elif k == "hash":
            w.append(f"c.sha like {db.lit(lv + '%')}")
        elif k == "merge":
            w.append(("" if lv == "true" else "not ") + "(coalesce(c.parent_shas_json,'') like '%,%')")
    for t in terms:
        w.append(f"lower(c.message) like {db.lit('%' + t.lower() + '%')}")
    where = " and ".join(w)
    page, per = _page(a)
    sort = (a.get("sort") or "").lower()
    col = "coalesce(c.committed_date, c.authored_date)" if sort == "committer-date" else "c.authored_date"
    d = "asc" if (a.get("order") or "desc").lower() == "asc" else "desc"
    total = db.rows(f"select count(*) n from github.github_commits c where {where}")[0]["n"]
    rows = db.rows(f"select c.* from github.github_commits c where {where} order by {col} {d}, c.sha "
                   f"limit {per} offset {(page - 1) * per}")
    items = [_project(_commit_obj(c, c["repo_id"], with_repo=True), a.get("fields")) for c in rows]
    return {"total_count": total, "incomplete_results": False, "has_more": page * per < total, "page": page,
            "perPage": per, "items": items}


def _path_commits(r, path):
    """Shas whose recorded file list touches `path` (a file or a folder prefix); None when nothing is recorded."""
    p = (path or "").strip("/")
    hits, any_rec = set(), False
    pref = _repo_key(r) + "|"
    for k, e in _cache().get("commits", {}).items():
        if not k.startswith(pref) or e.get("universe") != _universe():
            continue
        any_rec = True
        for f in e["files"]:
            fn = f.get("filename") or ""
            if fn == p or fn.startswith(p + "/") or f.get("previous_filename") == p:
                hits.add(k.split("|", 1)[1])
                break
    for k, e in _cache().get("history", {}).items():
        if k.startswith(pref) and e.get("universe") == _universe():
            hp = k.split("|")[2]
            if hp == p or hp.startswith(p + "/"):
                hits.update(i["sha"] for i in e["items"])
    return hits if (hits or any_rec) else None


@tool("github_list_commits")
def list_commits(a):
    r = _repo(a.get("owner"), a.get("repo"))
    page, per = _page(a)
    if a.get("path"):
        rep = _replay("github_list_commits", a)
        if rep is not None:
            return rep
    w = [f"c.repo_id={db.lit(r['id'])}"]
    if a.get("sha"):
        s = a["sha"].strip()
        isbranch = db.rows(f"select 1 from github.github_branches where repo_id={db.lit(r['id'])} and name={db.lit(s)}")
        if not isbranch:
            c = _commit_row(r["id"], s)
            if not c:
                _not_found()
            w.append(f"c.authored_date <= {db.lit(c['authored_date'])}::timestamptz")
    if a.get("since"):
        w.append(f"c.authored_date >= {db.lit(a['since'])}::timestamptz")
    if a.get("until"):
        u = a["until"]
        w.append(f"c.authored_date <= {db.lit(u)}::timestamptz" if len(u) > 10 else f"c.authored_date < ({db.lit(u)}::date + 1)")
    if a.get("author"):
        au = a["author"].lower()
        w.append(f"(lower(c.author_login)={db.lit(au)} or lower(c.author_email)={db.lit(au)} or lower(c.author_name)={db.lit(au)})")
    if a.get("path"):
        shas = _path_commits(r, a["path"]) or set()
        w.append("c.sha in (" + (",".join(db.lit(s) for s in shas) or "''") + ")")
    where = " and ".join(w)
    total = db.rows(f"select count(*) n from github.github_commits c where {where}")[0]["n"]
    rows = db.rows(f"select c.* from github.github_commits c where {where} order by c.authored_date desc, c.sha "
                   f"limit {per} offset {(page - 1) * per}")
    return {"total_count": total, "page": page, "perPage": per, "has_more": page * per < total, "truncated": False,
            "items": [_project(_commit_obj(c, r["full_name"]), a.get("fields")) for c in rows]}


def _commit_files_entry(r, sha):
    return _cget("commits", f"{_repo_key(r)}|{sha}")


@tool("github_get_commit")
def get_commit(a):
    r = _repo(a.get("owner"), a.get("repo"))
    detail = a.get("detail")
    if detail is not None and detail not in ("none", "stats", "full_patch"):
        _invalid("detail", f"Validation Failed: `detail` must be \"none\", \"stats\" or \"full_patch\", got '{detail}'.")
    c = _commit_row(r["id"], a.get("sha"))
    if not c:
        _not_found()
    o = _commit_obj(c, r["full_name"])
    detail = detail or "stats"
    if detail != "none":
        e = _commit_files_entry(r, c["sha"])
        if e is not None:
            o["stats"] = e["stats"]
            files = e["files"]
            if detail != "full_patch":
                files = [{k: v for k, v in f.items() if k != "patch"} for f in files]
            o["files"] = files
        else:
            o["stats"] = {"additions": 0, "deletions": 0, "total": 0}
            o["files"] = []
    return o


@tool("github_get_commit_files")
def get_commit_files(a):
    r = _repo(a.get("owner"), a.get("repo"))
    c = _commit_row(r["id"], a.get("sha"))
    sha = c["sha"] if c else (a.get("sha") or "")
    e = _commit_files_entry(r, sha)
    if e is None:
        rep = _replay("github_get_commit_files", a)
        if rep is not None:
            return rep
        _not_found()
    files = e["files"]
    if not a.get("include_patch"):
        files = [{k: v for k, v in f.items() if k != "patch"} for f in files]
    page, per = _page(a, 300, 3000)
    return {"sha": sha, "stats": e["stats"], "files": files}


@tool("github_compare_commits")
def compare_commits(a):
    r = _repo(a.get("owner"), a.get("repo"))
    rep = _replay("github_compare_commits", a)
    if rep is not None:
        return rep
    _not_found()


# ---------------------------------------------------------------- files and code
def _file_payload(r, ent, ref, a):
    fn = r["full_name"]
    path = ent["path"]
    from urllib.parse import quote
    qp = quote(path)
    shown_ref = ref or ent.get("url_ref") or r["default_branch"]
    o = {"type": "file", "encoding": ent.get("encoding") or "utf-8", "name": ent["name"], "path": path,
         "size": ent["size"], "sha": ent["sha"]}
    content = ent.get("content")
    lines = None
    if content is None:
        lines = ent.get("lines") or {}
    sl, el = a.get("start_line"), a.get("end_line")
    if sl is None and el is None:
        if content is None:
            if not ent.get("complete"):
                return None
            n = ent.get("line_count") or len(lines)
            content = "\n".join(lines[str(i)] for i in range(1, n + 1))
        o["content"] = content
    else:
        if content is not None:
            all_lines = content.split("\n")
            if content.endswith("\n"):
                all_lines = all_lines[:-1]
            n = len(all_lines)
            get = lambda i: all_lines[i - 1]
        else:
            n = ent.get("line_count") or 0
            get = lambda i: lines.get(str(i))
        s = max(1, _int(sl, 1))
        e = min(n, _int(el, n)) if el is not None else n
        seg = [get(i) for i in range(s, e + 1)]
        if any(x is None for x in seg):
            return None
        o["content"] = "\n".join(seg) + ("\n" if seg and e < n else "")
        o.update({"start_line": s, "end_line": e, "line_count": n})
    o.update({"url": f"{API}{fn}/contents/{qp}?ref={shown_ref}", "git_url": f"{API}{fn}/git/blobs/{ent['sha']}",
              "html_url": f"{WEB}{fn}/blob/{shown_ref}/{qp}",
              "download_url": f"https://raw.githubusercontent.com/{fn}/{shown_ref}/{qp}"})
    return o


@tool("github_get_file_contents")
def get_file_contents(a):
    r = _repo(a.get("owner"), a.get("repo"))
    path = (a.get("path") or "").strip().strip("/")
    rk = _repo_key(r)
    for ref in _refs(r, a.get("ref")):
        ent = _cget("files", f"{rk}|{path}|{ref}")
        if ent:
            out = _file_payload(r, ent, a.get("ref"), a)
            if out is not None:
                return out
        d = _cget("dirs", f"{rk}|{path}|{ref}")
        if d:
            fields = a.get("fields")
            if not fields and not d["full"]:
                continue
            if not fields:
                return d["entries"]
            # measured: the requested fields plus path, in the entry's own key order
            want = set(fields) | {"path"}
            out = [{k: e[k] for k in e if k in want} for e in d["entries"]]
            if all(want <= set(o) for o in out):
                return out
    rep = _replay("github_get_file_contents", a)
    if rep is not None:
        return rep
    _not_found()


def _code_query(q):
    """repo:, org:, path:, in:path, filename:, extension:, language: and bare terms (the measured qualifiers)."""
    quals, terms = [], []
    for t in _tokens(q):
        m = QUAL.match(t)
        if m and m.group(1).lower() in ("repo", "org", "user", "path", "in", "filename", "extension", "language", "-path",
                                         "-filename", "-extension"):
            quals.append((m.group(1).lower(), m.group(2)))
        else:
            terms.append(t)
    return quals, terms


@tool("github_search_code")
def search_code(a):
    fields = a.get("fields")
    ok = {"name", "path", "repository", "sha", "text_matches"}
    if fields:
        bad = [f for f in fields if f not in ok]
        if bad:
            _invalid("fields", "Validation Failed: `fields` has unknown name(s) " + ", ".join(f"'{b}'" for b in bad) +
                     "; valid names: name, path, repository, sha, text_matches.")
    rep = _replay("github_search_code", a)
    if rep is not None:
        return rep
    # nearest recorded answer to the same query (other page size or fields): re-page and re-project its items
    from svc_github_cache import call_key
    qn = " ".join((a.get("query") or "").split())
    page, per = _page(a)
    best = None
    for k, e in _cache().get("calls", {}).items():
        if not k.startswith("github_search_code|") or e.get("universe") != _universe() or e["error"]:
            continue
        args = json.loads(k.split("|", 1)[1])
        if args.get("query") != qn:
            continue
        have = set().union(*[set(i) for i in e["payload"]["items"]]) if e["payload"]["items"] else set()
        if fields and not set(fields) <= have and e["payload"]["items"]:
            continue
        p0, n0 = _int(args.get("page"), 1), len(e["payload"]["items"])
        if p0 == 1 and (best is None or n0 > len(best["payload"]["items"])):
            best = e
    if best is not None:
        pl = best["payload"]
        items = pl["items"]
        tot = pl["total_count"]
        sl = items[(page - 1) * per: page * per]
        if (page - 1) * per + len(sl) <= len(items) and (len(sl) == per or page * per >= tot):
            return {"total_count": tot, "incomplete_results": False, "has_more": page * per < tot, "page": page,
                    "perPage": per, "items": [_project(i, fields) for i in sl]}
    # path-only queries over the paths seen in recorded outputs (lower bound on the platform's index)
    quals, terms = _code_query(a.get("query") or "")
    inpath = any(k == "in" and "path" in v.lower() for k, v in quals)
    repos = [v.lower() for k, v in quals if k == "repo"]
    if not repos:
        return {"total_count": 0, "incomplete_results": False, "has_more": False, "page": page, "perPage": per, "items": []}
    items = []
    for rr in repos:
        r = next((x for x in _repos() if x["full_name"].lower() == rr), None)
        if not r:
            continue
        for p in sorted(_paths(r)):
            lp = p.lower()
            name = lp.rsplit("/", 1)[-1]
            okp = True
            for k, v in quals:
                lv = v.lower().strip('"')
                if k == "path" and not (lp.startswith(lv.strip("/") + "/") or lp == lv.strip("/") or lv in lp):
                    okp = False
                elif k == "-path" and lv in lp:
                    okp = False
                elif k == "filename" and lv not in name:
                    okp = False
                elif k == "extension" and not name.endswith("." + lv.lstrip(".")):
                    okp = False
                elif k == "-extension" and name.endswith("." + lv.lstrip(".")):
                    okp = False
            if not okp:
                continue
            if terms and not inpath:
                continue  # content terms: the dump has no file text, so only cached answers can match them
            if terms and not all(t.lower().strip('"') in lp for t in terms):
                continue
            items.append({"name": p.rsplit("/", 1)[-1], "path": p,
                          "repository": {"full_name": r["full_name"], "name": r["name"]}})
    tot = len(items)
    sl = items[(page - 1) * per: page * per]
    return {"total_count": tot, "incomplete_results": False, "has_more": page * per < tot, "page": page, "perPage": per,
            "items": [_project(i, fields or ["path"]) for i in sl]}


@tool("github_get_file_history")
def get_file_history(a):
    r = _repo(a.get("owner"), a.get("repo"))
    path = (a.get("path") or "").strip().strip("/")
    page, per = _page(a)
    rk = _repo_key(r)
    fol = bool(a.get("follow_renames", True))
    for ref in [a.get("ref") or ""] + ([""] if a.get("ref") in (r["default_branch"],) else []):
        for f in (fol, not fol):
            e = _cget("history", f"{rk}|{path}|{ref}|{f}")
            if e and (e["complete"] or len(e["items"]) >= page * per):
                return e["items"][(page - 1) * per: page * per]
    rep = _replay("github_get_file_history", a)
    if rep is not None:
        return rep
    if _cget("missing", f"{rk}|{path}|") or not any(p == path for p in _paths(r)):
        _not_found()
    return []


@tool("github_get_repository_tree")
def get_repository_tree(a):
    _repo(a.get("owner"), a.get("repo"))
    rep = _replay("github_get_repository_tree", a)
    if rep is not None:
        return rep
    _not_found()


@tool("github_get_blame")
def get_blame(a):
    _repo(a.get("owner"), a.get("repo"))
    rep = _replay("github_get_blame", a)
    if rep is not None:
        return rep
    _not_found()


@tool("github_submit_search_code")
def submit_search_code(a):
    return search_code(a)


@tool("github_list_commit_statuses")
def list_commit_statuses(a):
    r = _repo(a.get("owner"), a.get("repo"))
    rows = db.rows(f"select * from github.github_commit_statuses where repo_id={db.lit(r['id'])} and sha={db.lit(a.get('sha') or a.get('ref'))} order by seq")
    return [{"id": x["id"], "state": x["state"], "context": x["context"], "description": x["description"],
             "target_url": x["target_url"], "created_at": _z(x["created_at"]), "updated_at": _z(x["updated_at"])} for x in rows]


@tool("github_get_check_runs")
def get_check_runs(a):
    r = _repo(a.get("owner"), a.get("repo"))
    ref = a.get("ref") or a.get("sha")
    rows = db.rows(f"select * from github.github_check_runs where repo_id={db.lit(r['id'])} and head_sha={db.lit(ref)} order by seq")
    return {"total_count": len(rows), "check_runs": [{"id": x["id"], "name": x["name"], "status": x["status"],
                                                      "conclusion": x["conclusion"], "started_at": _z(x["started_at"]),
                                                      "completed_at": _z(x["completed_at"])} for x in rows]}


# ---------------------------------------------------------------- writes (persisted into HG_DB, platform-shaped)
def _now():
    return ctx()["now"][:19] + "Z"


def _agent():
    return {"login": "agent", "id": "0", "type": "User", "site_admin": False, "html_url": WEB + "agent"}


@tool("github_create_issue")
def create_issue(a):
    r = _repo(a.get("owner"), a.get("repo"))
    if not (a.get("title") or "").strip():
        _invalid("title", "Validation Failed: `title` is required.")
    n = db.rows(f"select greatest(coalesce((select max(number) from github.github_issues where repo_id={db.lit(r['id'])}),0),"
                f"coalesce((select max(number) from github.github_pull_requests where repo_id={db.lit(r['id'])}),0)) + 1 n")[0]["n"]
    iid = f"{r['id']}#{n}"
    now = _now()
    db.execute("insert into github.github_issues (id, repo_id, number, title, state, author_login, body, labels_json, "
               "assignee_logins_json, created_at, updated_at) values "
               f"({db.lit(iid)}, {db.lit(r['id'])}, {n}, {db.lit(a['title'])}, 'open', 'agent', {db.lit(a.get('body'))}, "
               f"{db.lit(json.dumps(a.get('labels') or []))}, {db.lit(json.dumps(a.get('assignees') or []))}, "
               f"{db.lit(now)}, {db.lit(now)})")
    fn = r["full_name"]
    return {"id": iid, "number": n, "title": a["title"], "state": "open", "state_reason": None, "user": _agent(),
            "body": a.get("body"), "labels": [{"name": l} for l in a.get("labels") or []],
            "assignees": [_user(x) for x in a.get("assignees") or []], "milestone": None, "comments": 0,
            "reactions": dict({"url": f"{API}{fn}/issues/{n}/reactions"}, **REACTIONS), "created_at": now,
            "updated_at": now, "html_url": f"{WEB}{fn}/issues/{n}", "url": f"{API}{fn}/issues/{n}"}


@tool("github_issue_write")
def issue_write(a):
    if (a.get("method") or "create").lower() == "create":
        return create_issue(a)
    return update_issue(a)


@tool("github_update_issue")
def update_issue(a):
    r = _repo(a.get("owner"), a.get("repo"))
    n = _int(a.get("issue_number"), None)
    iid = f"{r['id']}#{n}"
    if not db.rows(f"select 1 from github.github_issues where id={db.lit(iid)}"):
        _not_found()
    sets = [f"updated_at={db.lit(_now())}"]
    for k, col in (("title", "title"), ("body", "body"), ("state", "state"), ("state_reason", "state_reason")):
        if a.get(k) is not None:
            sets.append(f"{col}={db.lit(a[k])}")
    if a.get("state") == "closed":
        sets.append(f"closed_at={db.lit(_now())}")
    if a.get("labels") is not None:
        sets.append(f"labels_json={db.lit(json.dumps(a['labels']))}")
    if a.get("assignees") is not None:
        sets.append(f"assignee_logins_json={db.lit(json.dumps(a['assignees']))}")
    db.execute(f"update github.github_issues set {', '.join(sets)} where id={db.lit(iid)}")
    return get_issue({"owner": a.get("owner"), "repo": a.get("repo"), "issue_number": n})


@tool("github_add_issue_comment")
def add_issue_comment(a):
    r = _repo(a.get("owner"), a.get("repo"))
    n = _int(a.get("issue_number") or a.get("pullNumber"), None)
    pid = f"{r['id']}#{n}"
    if not db.rows(f"select 1 from github.github_issues where id={db.lit(pid)} union all select 1 from github.github_pull_requests where id={db.lit(pid)}"):
        _not_found()
    k = db.rows(f"select count(*) n from github.github_pr_comments where pr_id={db.lit(pid)}")[0]["n"] + 1
    cid = f"{pid}#c_{k}"
    while db.rows(f"select 1 from github.github_pr_comments where id={db.lit(cid)}"):
        k += 1
        cid = f"{pid}#c_{k}"
    now = _now()
    db.execute("insert into github.github_pr_comments (id, pr_id, author_login, body, created_at, updated_at) values "
               f"({db.lit(cid)}, {db.lit(pid)}, 'agent', {db.lit(a.get('body'))}, {db.lit(now)}, {db.lit(now)})")
    o = _issue_comment_obj(r["full_name"], n, {"id": cid, "author_login": "agent", "body": a.get("body"), "created_at": now})
    o["user"] = _agent()
    return o


def _next_seq(table, pr_id):
    return db.rows(f"select coalesce(max(seq),0)+1 n from github.{table} where pr_id={db.lit(pr_id)}")[0]["n"]


@tool("github_create_pull_request_review")
def create_pull_request_review(a):
    r, p = _pr_row(a.get("owner"), a.get("repo"), a.get("pullNumber") or a.get("pull_number"))
    ev = (a.get("event") or "COMMENT").upper()
    state = {"APPROVE": "APPROVED", "REQUEST_CHANGES": "CHANGES_REQUESTED", "COMMENT": "COMMENTED"}.get(ev, "PENDING")
    k = db.rows(f"select count(*) n from github.github_reviews where pr_id={db.lit(p['id'])}")[0]["n"] + 1
    rid = f"{p['id']}#rev_{k}"
    now = _now()
    db.execute("insert into github.github_reviews (id, pr_id, author_login, state, body, submitted_at, commit_id, seq) values "
               f"({db.lit(rid)}, {db.lit(p['id'])}, 'agent', {db.lit(state)}, {db.lit(a.get('body'))}, {db.lit(now)}, "
               f"{db.lit(a.get('commitId') or a.get('commit_id') or p['head_sha'])}, {_next_seq('github_reviews', p['id'])})")
    o = _review_obj(r["full_name"], p["number"], {"id": rid, "author_login": "agent", "state": state,
                                                  "body": a.get("body"), "submitted_at": now,
                                                  "commit_id": a.get("commitId") or p["head_sha"]})
    o["user"] = _agent()
    return o


@tool("github_pull_request_review_write")
def pull_request_review_write(a):
    return create_pull_request_review(a)


@tool("github_create_pull_request_review_comment")
def create_pull_request_review_comment(a):
    r, p = _pr_row(a.get("owner"), a.get("repo"), a.get("pullNumber") or a.get("pull_number"))
    k = db.rows(f"select count(*) n from github.github_review_comments where pr_id={db.lit(p['id'])}")[0]["n"] + 1
    cid = f"{p['id']}#rc_{k}"
    now = _now()
    db.execute("insert into github.github_review_comments (id, pr_id, author_login, body, path, line, side, commit_id, "
               f"in_reply_to_id, created_at, seq) values ({db.lit(cid)}, {db.lit(p['id'])}, 'agent', {db.lit(a.get('body'))}, "
               f"{db.lit(a.get('path'))}, {db.lit(_int(a.get('line'), None))}, {db.lit(a.get('side'))}, "
               f"{db.lit(a.get('commitId') or p['head_sha'])}, {db.lit(a.get('in_reply_to') or a.get('commentId'))}, "
               f"{db.lit(now)}, {_next_seq('github_review_comments', p['id'])})")
    rows = db.rows(f"select * from github.github_review_comments where id={db.lit(cid)}")
    o = _review_comment_obj(r["full_name"], p["number"], rows[0])
    o["user"] = _agent()
    return o


@tool("github_add_reply_to_pull_request_comment")
def add_reply_to_pull_request_comment(a):
    b = dict(a)
    b["in_reply_to"] = a.get("commentId") or a.get("comment_id")
    return create_pull_request_review_comment(b)


@tool("github_add_comment_to_pending_review")
def add_comment_to_pending_review(a):
    return create_pull_request_review_comment(a)


@tool("github_create_branch")
def create_branch(a):
    r = _repo(a.get("owner"), a.get("repo"))
    name = a.get("branch") or ""
    if db.rows(f"select 1 from github.github_branches where repo_id={db.lit(r['id'])} and name={db.lit(name)}"):
        _e422("Reference already exists")
    src = a.get("from_branch") or r["default_branch"]
    b = db.rows(f"select head_sha from github.github_branches where repo_id={db.lit(r['id'])} and name={db.lit(src)}")
    if not b:
        _not_found()
    sha = b[0]["head_sha"]
    db.execute("insert into github.github_branches (id, repo_id, name, head_sha, protected, is_default) values "
               f"({db.lit(r['id'] + ':' + name)}, {db.lit(r['id'])}, {db.lit(name)}, {db.lit(sha)}, false, false)")
    return {"ref": f"refs/heads/{name}", "url": f"{API}{r['full_name']}/git/refs/heads/{name}",
            "object": {"sha": sha, "type": "commit", "url": f"{API}{r['full_name']}/git/commits/{sha}"}}


@tool("github_delete_branch")
def delete_branch(a):
    r = _repo(a.get("owner"), a.get("repo"))
    name = a.get("branch") or ""
    if not db.rows(f"select 1 from github.github_branches where repo_id={db.lit(r['id'])} and name={db.lit(name)}"):
        _not_found()
    db.execute(f"delete from github.github_branches where repo_id={db.lit(r['id'])} and name={db.lit(name)}")
    return {"deleted": True, "ref": f"refs/heads/{name}"}


def _fake_sha(*parts):
    import hashlib
    return hashlib.sha1("\0".join(str(p) for p in parts).encode()).hexdigest()


@tool("github_create_or_update_file")
def create_or_update_file(a):
    """Recorded: {"content": {name, path, sha, size, type, url, html_url, git_url}, "commit": {sha, message,
    author{name:"agent"}, url, html_url}}. The file's text goes into this process's cache view only (no dump table
    holds files); the commit row is written to github_commits so later commit reads see it."""
    r = _repo(a.get("owner"), a.get("repo"))
    path = (a.get("path") or "").strip("/")
    br = a.get("branch") or r["default_branch"]
    content = a.get("content") or ""
    blob = _fake_sha("blob", path, content)
    now = _now()
    csha = _fake_sha("commit", r["id"], path, content, now)
    db.execute("insert into github.github_commits (sha, repo_id, message, authored_date, committed_date, author_login, "
               "author_name, author_email, committer_login, committer_name, committer_email, parent_shas_json) values "
               f"({db.lit(csha)}, {db.lit(r['id'])}, {db.lit(a.get('message'))}, {db.lit(now)}, {db.lit(now)}, null, "
               f"'agent', null, null, 'agent', null, '[]')")
    db.execute(f"update github.github_branches set head_sha={db.lit(csha)} where repo_id={db.lit(r['id'])} and name={db.lit(br)}")
    c = _cache()
    rk = _repo_key(r)
    ref = "" if br == r["default_branch"] else br
    c["files"][f"{rk}|{path}|{ref}"] = {"name": path.rsplit("/", 1)[-1], "path": path, "size": len(content.encode()),
                                        "sha": blob, "encoding": "utf-8", "url_ref": br, "content": content,
                                        "complete": True, "universe": _universe(), "src": "write"}
    c.setdefault("paths", {}).setdefault(rk, {})[path] = _universe()
    c["commits"][f"{rk}|{csha}"] = {"stats": {"additions": content.count("\n") + 1, "deletions": 0,
                                              "total": content.count("\n") + 1},
                                    "files": [{"filename": path, "status": "added", "additions": content.count("\n") + 1,
                                               "deletions": 0, "changes": content.count("\n") + 1}],
                                    "patch": False, "universe": _universe(), "src": "write"}
    fn = r["full_name"]
    from urllib.parse import quote
    qp = quote(path)
    return {"content": {"name": path.rsplit("/", 1)[-1], "path": path, "sha": blob, "size": len(content.encode()),
                        "type": "file", "url": f"{API}{fn}/contents/{qp}?ref={br}",
                        "html_url": f"{WEB}{fn}/blob/{br}/{qp}", "git_url": f"{API}{fn}/git/blobs/{blob}"},
            "commit": {"sha": csha, "message": a.get("message"), "author": {"name": "agent"},
                       "url": f"{API}{fn}/git/commits/{csha}", "html_url": f"{WEB}{fn}/commit/{csha}"}}


@tool("github_push_files")
def push_files(a):
    out = None
    for f in a.get("files") or []:
        out = create_or_update_file({"owner": a.get("owner"), "repo": a.get("repo"), "branch": a.get("branch"),
                                     "path": f.get("path"), "content": f.get("content"), "message": a.get("message")})
    if out is None:
        _invalid("files", "Validation Failed: `files` must not be empty.")
    return {"ref": f"refs/heads/{a.get('branch')}", "object": {"sha": out["commit"]["sha"], "type": "commit"}}


@tool("github_delete_file")
def delete_file(a):
    r = _repo(a.get("owner"), a.get("repo"))
    path = (a.get("path") or "").strip("/")
    br = a.get("branch") or r["default_branch"]
    c = _cache()
    ref = "" if br == r["default_branch"] else br
    if not c["files"].pop(f"{_repo_key(r)}|{path}|{ref}", None):
        _not_found()
    csha = _fake_sha("delete", r["id"], path, _now())
    return {"content": None, "commit": {"sha": csha, "message": a.get("message"), "author": {"name": "agent"},
                                        "html_url": f"{WEB}{r['full_name']}/commit/{csha}"}}


@tool("github_create_pull_request")
def create_pull_request(a):
    r = _repo(a.get("owner"), a.get("repo"))
    head, base = a.get("head") or "", a.get("base") or r["default_branch"]
    hb = db.rows(f"select head_sha from github.github_branches where repo_id={db.lit(r['id'])} and name={db.lit(head)}")
    bb = db.rows(f"select head_sha from github.github_branches where repo_id={db.lit(r['id'])} and name={db.lit(base)}")
    if not hb or not bb:
        _e422("Validation Failed: head or base branch not found")
    n = db.rows(f"select greatest(coalesce((select max(number) from github.github_issues where repo_id={db.lit(r['id'])}),0),"
                f"coalesce((select max(number) from github.github_pull_requests where repo_id={db.lit(r['id'])}),0)) + 1 n")[0]["n"]
    pid = f"{r['id']}#{n}"
    now = _now()
    db.execute("insert into github.github_pull_requests (id, repo_id, number, title, state, merged, draft, locked, "
               "maintainer_can_modify, author_login, body, base_ref, head_ref, base_sha, head_sha, additions, deletions, "
               "changed_files, labels_json, assignee_logins_json, requested_reviewer_logins_json, created_at, updated_at, "
               f"requested_team_slugs_json) values ({db.lit(pid)}, {db.lit(r['id'])}, {n}, {db.lit(a.get('title'))}, "
               f"'open', false, {db.lit(bool(a.get('draft')))}, false, true, 'agent', {db.lit(a.get('body'))}, "
               f"{db.lit(base)}, {db.lit(head)}, {db.lit(bb[0]['head_sha'])}, {db.lit(hb[0]['head_sha'])}, 0, 0, 0, '[]', "
               f"'[]', '[]', {db.lit(now)}, {db.lit(now)}, '[]')")
    return get_pull_request({"owner": a.get("owner"), "repo": a.get("repo"), "pullNumber": n})


@tool("github_update_pull_request")
def update_pull_request(a):
    r, p = _pr_row(a.get("owner"), a.get("repo"), a.get("pullNumber") or a.get("pull_number"))
    sets = [f"updated_at={db.lit(_now())}"]
    for k in ("title", "body", "state", "base"):
        if a.get(k) is not None:
            sets.append(f"{'base_ref' if k == 'base' else k}={db.lit(a[k])}")
    if a.get("state") == "closed":
        sets.append(f"closed_at={db.lit(_now())}")
    if a.get("reviewers") is not None:
        sets.append(f"requested_reviewer_logins_json={db.lit(json.dumps(a['reviewers']))}")
    db.execute(f"update github.github_pull_requests set {', '.join(sets)} where id={db.lit(p['id'])}")
    return get_pull_request(a)


@tool("github_merge_pull_request")
def merge_pull_request(a):
    r, p = _pr_row(a.get("owner"), a.get("repo"), a.get("pullNumber") or a.get("pull_number"))
    if p["state"] != "open":
        _e422("Pull Request is not mergeable")
    sha = _fake_sha("merge", p["id"], _now())
    db.execute(f"update github.github_pull_requests set state='closed', merged=true, merged_by_login='agent', "
               f"merged_at={db.lit(_now())}, closed_at={db.lit(_now())}, merge_commit_sha={db.lit(sha)} where id={db.lit(p['id'])}")
    return {"sha": sha, "merged": True, "message": "Pull Request successfully merged"}


@tool("github_request_reviewers")
def request_reviewers(a):
    r, p = _pr_row(a.get("owner"), a.get("repo"), a.get("pullNumber") or a.get("pull_number"))
    cur = _j(p["requested_reviewer_logins_json"], [])
    for x in a.get("reviewers") or []:
        if x not in cur:
            cur.append(x)
    db.execute(f"update github.github_pull_requests set requested_reviewer_logins_json={db.lit(json.dumps(cur))} where id={db.lit(p['id'])}")
    return get_pull_request(a)


@tool("github_remove_requested_reviewers")
def remove_requested_reviewers(a):
    r, p = _pr_row(a.get("owner"), a.get("repo"), a.get("pullNumber") or a.get("pull_number"))
    cur = [x for x in _j(p["requested_reviewer_logins_json"], []) if x not in (a.get("reviewers") or [])]
    db.execute(f"update github.github_pull_requests set requested_reviewer_logins_json={db.lit(json.dumps(cur))} where id={db.lit(p['id'])}")
    return get_pull_request(a)


@tool("github_create_label")
def create_label(a):
    r = _repo(a.get("owner"), a.get("repo"))
    lid = f"{r['id']}:{a.get('name')}"
    db.execute("insert into github.github_labels (id, repo_id, name, color, description) values "
               f"({db.lit(lid)}, {db.lit(r['id'])}, {db.lit(a.get('name'))}, {db.lit(a.get('color'))}, {db.lit(a.get('description'))})")
    return {"id": lid, "name": a.get("name"), "color": a.get("color"), "description": a.get("description")}


@tool("github_label_write")
def label_write(a):
    return create_label(a)
