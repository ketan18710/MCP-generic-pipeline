"""Drive, Docs, Sheets, Calendar, Linear, Confluence, Contacts, Trello and time tools, fitted to saved platform calls."""
import base64
import hashlib
import json
import os
import re
from datetime import datetime, timedelta, timezone

from .core import ToolError, lit, like_esc, iso_z, parse_ts, new_hex


def _j(s, d=None):
    try:
        return json.loads(s) if s else (d if d is not None else [])
    except ValueError:
        return d if d is not None else []


def _ts(v):
    if v is None:
        return None
    if isinstance(v, str):
        try:
            return iso_z(parse_ts(v))
        except ValueError:
            return v
    return v


# ================================================================ Drive / Docs
_DN = {}


def _drive_names(ctx, emails):
    need = [e for e in set(emails) if e not in _DN]
    if need:
        for x in ctx.q(f"SELECT email, display_name FROM gdrive.drive_users WHERE email IN ({','.join(lit(e) for e in need)})"):
            _DN[x["email"]] = x["display_name"]
        for e in need:
            _DN.setdefault(e, e)
    return _DN


def _perm_id(fid, email):
    return hashlib.sha1(f"{fid}:{email}".encode()).hexdigest()[:12]


def _drive_vis(ctx):
    me = ctx.me_email
    return (f"(f.owner_email = {lit(me)} OR f.shared_with_emails_json LIKE {lit('%' + chr(34) + me + chr(34) + '%')} "
            f"OR f.visibility IN ('anyone', 'domain'))")


GDOC = "application/vnd.google-apps.document"
# saved platform file objects never carry webViewLink for these (162 of 162 presentations, 9 of 9 folders)
NO_LINK_MIMES = ("application/vnd.google-apps.presentation", "application/vnd.google-apps.folder")


def _view_link(r):
    did = r.get("drive_id") or r["id"]
    if r["mime_type"] == GDOC:
        return f"https://docs.google.com/document/d/{did}/edit"
    if r["mime_type"] == "application/vnd.google-apps.spreadsheet":
        return f"https://docs.google.com/spreadsheets/d/{did}/edit"
    return r.get("web_view_link") or f"https://drive.google.com/file/d/{did}/view"


def _file(ctx, r):
    owners = _j(r.get("owners_json")) or ([r["owner_email"]] if r.get("owner_email") else [])
    shared = _j(r.get("shared_with_emails_json"))
    roles = _j(r.get("shared_roles_json"), {}) if r.get("shared_roles_json") else {}
    names = _drive_names(ctx, owners + shared)
    perms = [{"id": _perm_id(r["id"], o), "type": "user", "emailAddress": o, "role": "owner", "displayName": names.get(o, o)}
             for o in owners]
    for e in shared:
        role = roles.get(e, "reader") if isinstance(roles, dict) else "reader"
        perms.append({"id": _perm_id(r["id"], e), "type": "user", "emailAddress": e, "role": role, "displayName": names.get(e, e)})
    if r.get("visibility") == "anyone":
        perms.append({"id": _perm_id(r["id"], "anyone"), "type": "anyone", "role": r.get("visibility_role") or "reader"})
    elif r.get("visibility") == "domain":
        perms.append({"id": _perm_id(r["id"], "domain"), "type": "domain", "role": r.get("visibility_role") or "reader"})
    o = {"id": r["id"], "name": r["name"], "mimeType": r["mime_type"], "parents": _j(r.get("parents_json")),
         "owners": [{"emailAddress": x, "displayName": names.get(x, x)} for x in owners], "permissions": perms,
         "shared": bool(shared) or r.get("visibility") in ("anyone", "domain"),
         "modifiedTime": _ts(r["modified_time"]), "createdTime": _ts(r["created_time"])}
    if r.get("size") is not None:
        o["size"] = str(r["size"])
    o["ownedByMe"] = r.get("owner_email") == ctx.me_email
    if r.get("web_view_link") or r["mime_type"] not in NO_LINK_MIMES:
        o["webViewLink"] = _view_link(r)
    if r.get("description"):
        o["description"] = r["description"]
    if r.get("starred"):
        o["starred"] = True
    return o


FCOLS = ("f.id, f.name, f.mime_type, f.parents_json, f.owner_email, f.shared_with_emails_json, f.shared_roles_json, "
         "f.visibility_role, f.visibility, f.owners_json, f.modified_time, f.created_time, f.size, f.trashed, f.starred, "
         "f.web_view_link, f.description, f.drive_id")


def _page_tok(a, key="pageToken"):
    try:
        return int(a.get(key) or 0)
    except ValueError:
        return 0


_ORACLE = {}


def _observed_fulltext(ctx, term):
    """Base-universe files the platform's fullText index returned for this term in saved calls
    (drive_fulltext_observed.json, built by tools/sim/drive_oracle.py); the stored text alone misses them."""
    if not _ORACLE:
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "drive_fulltext_observed.json")
        _ORACLE.update(json.load(open(p))["universes"] if os.path.exists(p) else {"": {}})
    key = re.sub(r"\s+", " ", term.strip().strip('"').strip()).lower()
    return (_ORACLE.get(ctx.universe) or {}).get("terms", {}).get(key, [])


def gdrive_search(ctx, a):
    w = [_drive_vis(ctx)]
    if not a.get("includeTrashed"):
        w.append("NOT coalesce(f.trashed, false)")
    q = (a.get("query") or "").strip()
    if q:
        for word in q.split():
            w.append(f"f.name ILIKE {lit('%' + like_esc(word) + '%')}")
    ft = (a.get("fullText") or "").strip()
    if ft:
        v = ft.strip('"')
        e = lit('%' + like_esc(v) + '%')
        extra = _observed_fulltext(ctx, v)
        w.append(f"(f.name ILIKE {e} OR f.content_text ILIKE {e} OR f.description ILIKE {e}"
                 + (f" OR f.id IN ({','.join(lit(x) for x in extra)})" if extra else "") + ")")
    if a.get("mimeType"):
        w.append(f"f.mime_type = {lit(a['mimeType'])}")
    if a.get("parentId"):
        w.append(f"f.parents_json LIKE {lit('%' + a['parentId'] + '%')}")
    if a.get("modifiedAfter"):
        w.append(f"f.modified_time >= {lit(a['modifiedAfter'])}")
    if a.get("modifiedBefore"):
        w.append(f"f.modified_time < {lit(a['modifiedBefore'])}")
    if a.get("ownerEmail"):
        w.append(f"f.owner_email = {lit(a['ownerEmail'])}")
    if a.get("sharedWithMe"):
        w.append(f"f.owner_email <> {lit(ctx.me_email)} AND f.shared_with_emails_json LIKE {lit('%' + ctx.me_email + '%')}")
    lim = max(1, min(int(a.get("pageSize") or 100), 1000))
    off = _page_tok(a)
    base = f"FROM gdrive.drive_files f WHERE {' AND '.join(w)}"
    tot = ctx.q1(f"SELECT count(*) AS n {base}")["n"]
    rows = ctx.q(f"SELECT {FCOLS} {base} ORDER BY f.modified_time DESC, f.id OFFSET {off} LIMIT {lim}")
    return {"files": [_file(ctx, r) for r in rows], "nextPageToken": str(off + lim) if off + lim < tot else None,
            "totalCount": tot}


def gdrive_list_recent_files(ctx, a):
    lim = max(1, min(int(a.get("limit") or 25), 1000))
    rows = ctx.q(f"SELECT {FCOLS} FROM gdrive.drive_files f WHERE {_drive_vis(ctx)} AND NOT coalesce(f.trashed, false) "
                 f"ORDER BY f.modified_time DESC, f.id LIMIT {lim}")
    return {"files": [_file(ctx, r) for r in rows]}


def gdrive_list_folder(ctx, a):
    fid = a.get("folderId") or a.get("folder_id") or "root"
    a2 = {"parentId": fid, "pageSize": a.get("pageSize") or 100, "pageToken": a.get("pageToken")}
    return gdrive_search(ctx, a2)


def _getfile(ctx, fid):
    r = ctx.q1(f"SELECT {FCOLS}, f.content_text FROM gdrive.drive_files f WHERE (f.id = {lit(fid)} OR f.drive_id = {lit(fid)}) "
               f"AND {_drive_vis(ctx)}")
    if not r:
        raise ToolError({"error": {"code": 404, "message": f"File not found: {fid}"}})
    return r


def gdrive_get_file_metadata(ctx, a):
    return _file(ctx, _getfile(ctx, a.get("fileId") or a.get("file_id")))


def gdrive_read_file(ctx, a):
    r = _getfile(ctx, a.get("fileId") or a.get("file_id"))
    text = r.get("content_text") or ""
    if text and not text.endswith("\n"):
        text += "\n"
    off = int(a.get("offset") or 0)
    ln = a.get("length")
    t = text[off:off + int(ln)] if ln else text[off:]
    mt = "text/markdown" if r["mime_type"] == GDOC else (r["mime_type"] if r["mime_type"].startswith("text/") else "text/plain")
    return {"mimeType": mt, "text": t, "id": r["id"], "name": r["name"]}


def gdrive_share_file(ctx, a):
    r = _getfile(ctx, a.get("fileId"))
    e = a.get("emailAddress")
    sh = _j(r.get("shared_with_emails_json"))
    if e and e not in sh:
        sh.append(e)
        ctx.ex(f"UPDATE gdrive.drive_files SET shared_with_emails_json = {lit(json.dumps(sh))} WHERE id = {lit(r['id'])}")
    return {"id": _perm_id(r["id"], e), "type": "user", "emailAddress": e, "role": a.get("role") or "reader", "displayName": e,
            "domain": None, "actor": ctx.me_email,
            "file": {"id": r["id"], "name": r["name"], "mimeType": r["mime_type"], "webViewLink": _view_link(r)}}


def _doc_vis(ctx):
    me = ctx.me_email
    return (f"(d.owner_email = {lit(me)} OR d.shared_with_emails_json LIKE {lit('%' + chr(34) + me + chr(34) + '%')} "
            f"OR d.visibility IN ('anyone', 'domain'))")


def _getdoc(ctx, did):
    r = ctx.q1("SELECT d.document_id, d.title, d.owner_email, d.revision_id, d.created_time, d.modified_time, d.body_text, "
               f"d.drive_file_id FROM gdocs.docs_documents d WHERE (d.document_id = {lit(did)} OR d.drive_file_id = {lit(did)} "
               f"OR d.drive_file_id IN (SELECT id FROM gdrive.drive_files WHERE drive_id = {lit(did)})) AND {_doc_vis(ctx)}")
    if not r:
        raise ToolError({"error": {"code": 404, "message": f"Document not found: {did}"}})
    return r


def gdocs_get_document_text(ctx, a):
    r = _getdoc(ctx, a.get("documentId"))
    did = r["drive_file_id"] or r["document_id"]
    f = ctx.q1(f"SELECT name FROM gdrive.drive_files WHERE id = {lit(did)}") or {}
    name = f.get("name") or r["title"]
    text = r["body_text"] or ""
    if text and not text.endswith("\n"):
        text += "\n"
    return {"documentId": did, "title": name, "name": name, "revisionId": r["revision_id"],
            "createdTime": _ts(r["created_time"]), "modifiedTime": _ts(r["modified_time"]), "text": text}


def gdocs_get_document(ctx, a):
    o = gdocs_get_document_text(ctx, a)
    return {"documentId": o["documentId"], "title": o["title"], "revisionId": o["revisionId"],
            "body": {"content": [{"paragraph": {"elements": [{"textRun": {"content": o["text"]}}]}}]}}


def gdocs_search_documents(ctx, a):
    w = [_doc_vis(ctx)]
    if a.get("query"):
        for word in a["query"].split():
            w.append(f"d.title ILIKE {lit('%' + like_esc(word) + '%')}")
    if a.get("fullText"):
        e = lit('%' + like_esc(a["fullText"]) + '%')
        w.append(f"(d.title ILIKE {e} OR d.body_text ILIKE {e})")
    lim = max(1, min(int(a.get("pageSize") or a.get("limit") or 25), 200))
    rows = ctx.q("SELECT d.document_id, d.title, d.owner_email, d.revision_id, d.created_time, d.modified_time, d.drive_file_id "
                 f"FROM gdocs.docs_documents d WHERE {' AND '.join(w)} ORDER BY d.modified_time DESC LIMIT {lim}")
    dn = {x["id"]: x["name"] for x in ctx.q("SELECT id, name FROM gdrive.drive_files WHERE id IN (" +
          (",".join(lit(r["drive_file_id"] or r["document_id"]) for r in rows) or "NULL") + ")")}
    docs = [{"documentId": r["drive_file_id"] or r["document_id"], "title": dn.get(r["drive_file_id"] or r["document_id"], r["title"]),
             "name": dn.get(r["drive_file_id"] or r["document_id"], r["title"]),
             "revisionId": r["revision_id"], "owners": [r["owner_email"]], "modifiedTime": _ts(r["modified_time"]),
             "createdTime": _ts(r["created_time"]), "driveFileId": r["drive_file_id"] or r["document_id"]} for r in rows]
    return {"documents": docs, "totalResults": len(docs)}


def gdocs_create_document(ctx, a):
    now = ctx.now()
    did = new_hex()[:24]
    title = a.get("title") or "Untitled document"
    body = a.get("bodyText") or ""
    ctx.ex("INSERT INTO gdocs.docs_documents (document_id, title, owner_email, shared_with_emails_json, visibility, body_text, "
           f"revision_id, drive_file_id, created_time, modified_time) VALUES ({lit(did)}, {lit(title)}, {lit(ctx.me_email)}, "
           f"'[]', 'private', {lit(body)}, {lit(new_hex()[:10])}, {lit(did)}, {lit(iso_z(now))}, {lit(iso_z(now))})")
    ctx.ex("INSERT INTO gdrive.drive_files (id, name, mime_type, parents_json, owner_email, shared_with_emails_json, visibility, "
           f"owners_json, modified_time, created_time, size, trashed, starred, content_text) VALUES ({lit(did)}, {lit(title)}, "
           f"{lit(GDOC)}, '[]', {lit(ctx.me_email)}, '[]', 'private', {lit(json.dumps([ctx.me_email]))}, {lit(iso_z(now))}, "
           f"{lit(iso_z(now))}, {len(body.encode())}, false, false, {lit(body)})")
    return {"documentId": did, "title": title, "name": title, "revisionId": new_hex()[:20], "driveFileId": did, "driveVisible": True,
            "owners": [ctx.me_email], "createdTime": iso_z(now), "modifiedTime": iso_z(now)}


def gsheets_search_spreadsheets(ctx, a):
    me = ctx.me_email
    w = [f"(s.owner_email = {lit(me)} OR s.shared_with_emails_json LIKE {lit('%' + me + '%')} OR s.visibility IN ('anyone','domain'))"]
    for word in (a.get("query") or "").split():
        w.append(f"s.title ILIKE {lit('%' + like_esc(word) + '%')}")
    rows = ctx.q(f"SELECT spreadsheet_id, title, owner_email, modified_time FROM gsheets.sheets_spreadsheets s WHERE {' AND '.join(w)} "
                 f"ORDER BY modified_time DESC LIMIT {int(a.get('pageSize') or 25)}")
    return {"spreadsheets": [{"spreadsheetId": r["spreadsheet_id"], "title": r["title"], "owner": r["owner_email"],
                              "modifiedTime": _ts(r["modified_time"])} for r in rows], "totalResults": len(rows),
            "nextPageToken": None}


# ================================================================ Calendar
def _cal_ids(ctx):
    rows = ctx.q(f"SELECT calendar_id FROM gcal.gcal_calendar_list WHERE user_email = {lit(ctx.me_email)} AND NOT coalesce(deleted, false)")
    return [r["calendar_id"] for r in rows] or [ctx.me_email]


def _event(ctx, r):
    me = ctx.me_email
    att = []
    for x in _j(r.get("attendees_json")):
        y = {"email": x.get("email"), "responseStatus": x.get("responseStatus") or "needsAction"}
        for k in ("organizer", "optional", "displayName", "comment"):
            if x.get(k):
                y[k] = x[k]
        if x.get("email") == me:
            y["self"] = True
        att.append(y)
    eid = r["event_id"]
    html = "https://www.google.com/calendar/event?eid=" + base64.b64encode(f"{eid} {r['calendar_id']}".encode()).decode().rstrip("=")
    ex = _j(r.get("extras_json"), {}) or {}
    upd = r.get("updated")
    return {"kind": "calendar#event", "etag": '"' + str(abs(hash(eid + str(upd))) % 10**16).rjust(16, "3") + '"', "id": eid,
            "iCalUID": r.get("ical_uid"), "htmlLink": html, "status": r.get("status") or "confirmed",
            "summary": r.get("summary"), "description": r.get("description"), "location": r.get("location"),
            "start": _j(r.get("start_json"), {}) or {"dateTime": _ts(r.get("start_ts"))},
            "end": _j(r.get("end_json"), {}) or {"dateTime": _ts(r.get("end_ts"))},
            "organizer": {"email": r.get("organizer_email"), "self": r.get("organizer_email") == me, "displayName": r.get("organizer_email")},
            "creator": {"email": r.get("creator_email"), "self": r.get("creator_email") == me, "displayName": r.get("creator_email")},
            "attendees": att, "visibility": r.get("visibility"), "transparency": r.get("transparency") or "opaque",
            "recurrence": _j(r.get("rrule_json")), "recurringEventId": r.get("recurring_event_id"),
            "originalStartTime": _j(r.get("original_start_json"), None) if r.get("original_start_json") else None,
            "sequence": r.get("sequence") or 0, "created": _ts(r.get("created")), "updated": _ts(upd),
            "hangoutLink": r.get("hangout_link"), "reminders": ex.get("reminders") or {"useDefault": True},
            "colorId": ex.get("colorId"), "guestsCanInviteOthers": ex.get("guestsCanInviteOthers", True),
            "guestsCanModify": ex.get("guestsCanModify", False), "guestsCanSeeOtherGuests": ex.get("guestsCanSeeOtherGuests", True),
            "extendedProperties": None, "conferenceData": None, "attachments": [], "eventType": "default", "source": None,
            "anyoneCanAddSelf": False, "attendeesOmitted": False, "privateCopy": False}


def _cal_where(ctx, a, cal_ids):
    w = [f"e.calendar_id IN ({','.join(lit(c) for c in cal_ids)})"]
    if a.get("timeMin"):
        w.append(f"e.end_ts > {lit(a['timeMin'])}")
    if a.get("timeMax"):
        w.append(f"e.start_ts < {lit(a['timeMax'])}")
    if not a.get("showDeleted"):
        w.append("coalesce(e.status, 'confirmed') <> 'cancelled'")
    q = (a.get("q") or "").strip()
    if q:
        for word in q.split():
            e = lit('%' + like_esc(word) + '%')
            w.append(f"(e.summary ILIKE {e} OR e.description ILIKE {e} OR e.location ILIKE {e} OR e.attendees_json ILIKE {e} "
                     f"OR e.organizer_email ILIKE {e})")
    return w


def gcal_list_events(ctx, a):
    cid = a.get("calendarId") or "primary"
    cal_ids = [ctx.me_email] if cid == "primary" else [cid]
    w = _cal_where(ctx, a, cal_ids)
    lim = max(1, min(int(a.get("maxResults") or 250), 2500))
    off = _page_tok(a)
    rows = ctx.q(f"SELECT * FROM gcal.gcal_events e WHERE {' AND '.join(w)} ORDER BY e.start_ts, e.event_id OFFSET {off} LIMIT {lim + 1}")
    more = len(rows) > lim
    cal = ctx.q1(f"SELECT summary, time_zone, access_role FROM gcal.gcal_calendars WHERE calendar_id = {lit(cal_ids[0])}") or {}
    o = {"kind": "calendar#events", "items": [_event(ctx, r) for r in rows[:lim]], "totalResults": min(len(rows), lim),
         "summary": cal.get("summary"), "timeZone": cal.get("time_zone"), "accessRole": cal.get("access_role") or "owner",
         "defaultReminders": []}
    if more:
        o["nextPageToken"] = str(off + lim)
    return o


def gcal_search_events(ctx, a):
    w = _cal_where(ctx, dict(a, showDeleted=False), [ctx.me_email])
    lim = max(1, min(int(a.get("maxResults") or 50), 250))
    rows = ctx.q(f"SELECT * FROM gcal.gcal_events e WHERE {' AND '.join(w)} ORDER BY e.start_ts, e.event_id LIMIT {lim}")
    return {"kind": "calendar#eventSearch", "items": [_event(ctx, r) for r in rows], "totalResults": len(rows)}


def gcal_get_event(ctx, a):
    r = ctx.q1(f"SELECT * FROM gcal.gcal_events WHERE event_id = {lit(a.get('eventId'))}")
    if not r:
        raise ToolError({"error": {"code": 404, "message": "Not Found"}})
    return _event(ctx, r)


# ================================================================ Linear
PRIO = {0: "No priority", 1: "Urgent", 2: "High", 3: "Medium", 4: "Low"}


def _lin_user(ctx, v, exact=False):
    if not v:
        return None
    if v in ("me", "@me"):
        v = ctx.me_linear
    r = ctx.q1(f"SELECT * FROM linear.linear_users WHERE id = {lit(v)} OR lower(email) = lower({lit(v)}) OR "
               f"lower(name) = lower({lit(v)}) OR lower(display_name) = lower({lit(v)}) ORDER BY id LIMIT 1")
    if r or exact:
        return r
    return ctx.q1(f"SELECT * FROM linear.linear_users WHERE name ILIKE {lit(v + '%')} OR email ILIKE {lit(v + '%')} ORDER BY id LIMIT 1")


def _lin_team(ctx, v):
    if not v:
        return None
    return ctx.q1(f"SELECT * FROM linear.linear_teams WHERE id = {lit(v)} OR key = {lit(v)} OR name ILIKE {lit(v)} LIMIT 1")


def _slug(s):
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", (s or "").lower())).strip("-")


def _cut(slug, n):
    return slug if len(slug) <= n else slug[:n].rsplit("-", 1)[0]


def _bslug(s):
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9_]+", "-", (s or "").lower())).strip("-")


CLIP_SUFFIX = "\u2026 (truncated, use `get_issue` for full description)"


ICOLS = ("i.*, s.name AS state_name, s.type AS state_type, t.name AS team_name, t.key AS team_key, "
         "ua.name AS assignee_name, uc.name AS creator_name")
IJOIN = ("FROM linear.linear_issues i LEFT JOIN linear.linear_workflow_states s ON (s.id = i.state_id OR "
         "(s.team_id = i.team_id AND s.name = i.state_id)) "
         "LEFT JOIN linear.linear_teams t ON t.id = i.team_id LEFT JOIN linear.linear_users ua ON ua.id = i.assignee_id "
         "LEFT JOIN linear.linear_users uc ON uc.id = i.creator_id")


def _issue(ctx, r, full=True, max_desc=None, attachments=None, list_clip=False):
    me = ctx.q1c(f"SELECT name, email FROM linear.linear_users WHERE id = {lit(ctx.me_linear)}") or {}
    who = re.sub(r"[^a-z0-9]", "", (me.get("email") or "").split("@")[0].lower())
    ident = r["identifier"]
    desc = r.get("description")
    clipped = None
    if desc is not None and max_desc is not None and len(desc) > int(max_desc):
        clipped, desc = len(desc), desc[:int(max_desc)]
    elif desc is not None and max_desc is None and list_clip and len(desc) > 500:
        clipped, desc = len(desc), desc[:448] + CLIP_SUFFIX
    hist = list(_j(r.get("state_history_json")))
    starts = [h.get("startedAt") for h in hist if h.get("startedAt")] or \
        [x for x in (r.get("completed_at"), r.get("canceled_at"), r.get("started_at"), r.get("created_at")) if x]
    tis = r.get("time_in_status_minutes") or 0
    if starts:
        try:
            tis = max(0, int((ctx.now() - parse_ts(max(_ts(x) for x in starts))).total_seconds() // 60))
        except ValueError:
            pass
    o = {"id": ident, "uuid": r.get("uuid"), "identifier": ident, "number": r["number"], "title": r["title"],
         "description": desc, **({"descriptionTruncated": True, "descriptionLength": clipped} if clipped else {}),
         "priority": {"value": r.get("priority") or 0, "name": PRIO.get(r.get("priority") or 0)},
         "estimate": r.get("estimate"),
         "url": f"https://linear.app/harmonygames/issue/{ident}/{_cut(_slug(r['title']), 70)}",
         "gitBranchName": f"{who}/{ident.lower()}-" + _cut(_bslug(r['title']), 60),
         "createdAt": _ts(r["created_at"]),
         "updatedAt": _ts(r["updated_at"]), "archivedAt": _ts(r.get("archived_at")), "completedAt": _ts(r.get("completed_at")),
         "startedAt": _ts(r.get("started_at")), "canceledAt": _ts(r.get("canceled_at")), "dueDate": r.get("due_date"),
         "status": r.get("state_name"), "statusType": r.get("state_type"), "labels": _j(r.get("labels_json")),
         "links": _j(r.get("links_json"))}
    if attachments is not None:
        o["attachments"] = attachments
    o.update({"createdBy": r.get("creator_name"), "createdById": r.get("creator_id"), "assignee": r.get("assignee_name"),
              "assigneeId": r.get("assignee_id")})
    if r.get("project_id"):
        pr = ctx.q1c(f"SELECT name FROM linear.linear_projects WHERE id = {lit(r['project_id'])} OR uuid = {lit(r['project_id'])}")
        o["project"] = pr["name"] if pr else None
        o["projectId"] = r["project_id"]
    if r.get("parent_id"):
        o["parentId"] = r["parent_id"]
    o.update({"team": r.get("team_name"), "teamId": r.get("team_id"),
              "timeInStatusMinutes": tis, "isArchived": bool(r.get("is_archived")),
              "stateHistory": hist})
    return o


def linear_get_issue(ctx, a):
    iid = a.get("id") or a.get("issueId")
    r = ctx.q1(f"SELECT {ICOLS} {IJOIN} WHERE i.identifier = {lit(iid)} OR i.id = {lit(iid)} OR i.uuid = {lit(iid)}")
    if not r:
        raise ToolError({"error": f"Issue not found: {iid}"})
    atts = ctx.q(f"SELECT id, title, subtitle, asset_url, filename, created_at FROM linear.linear_attachments "
                 f"WHERE issue_identifier = {lit(r['identifier'])}")
    return _issue(ctx, r, max_desc=a.get("maxDescriptionChars"),
                  attachments=[{"id": x["id"], "title": x["title"], "subtitle": x["subtitle"], "url": x["asset_url"],
                                "filename": x["filename"], "createdAt": _ts(x["created_at"])} for x in atts])


LIST_DEFAULT_FIELDS = ["id", "identifier", "title", "priority", "createdAt", "dueDate", "status", "statusType", "assignee",
                       "assigneeId", "team", "teamId"]


def linear_list_issues(ctx, a):
    w = ["TRUE"]
    if not a.get("includeArchived"):
        w.append("NOT coalesce(i.is_archived, false)")
    q = (a.get("query") or "").strip()
    rank = "0"
    if q:
        doc = "(coalesce(i.title,'') || ' ' || coalesce(i.description,''))"
        ors, hits = [], []
        for word in re.findall(r'[^\s"]+', q):
            e = lit('%' + like_esc(word) + '%')
            ors.append(f"({doc} ILIKE {e} OR i.identifier ILIKE {e})")
            hits.append(f"(CASE WHEN {doc} ILIKE {e} OR i.identifier ILIKE {e} THEN 1 ELSE 0 END)")
        w.append("(" + " OR ".join(ors) + ")")
        rank = " + ".join(hits)
    if a.get("team"):
        t = _lin_team(ctx, a["team"])
        w.append(f"i.team_id = {lit(t['id'] if t else a['team'])}")
    if a.get("assignee"):
        u = _lin_user(ctx, a["assignee"], exact=True)
        w.append(f"i.assignee_id = {lit(u['id'] if u else a['assignee'])}")
    if a.get("state"):
        w.append(f"(s.name ILIKE {lit(a['state'])} OR s.type ILIKE {lit(a['state'])})")
    if a.get("parentId"):
        w.append(f"i.parent_id = {lit(a['parentId'])}")
    for k, col in (("createdAt", "i.created_at"), ("updatedAt", "i.updated_at")):
        v = a.get(k)
        if v:
            m = re.fullmatch(r"-P(\d+)D", v)
            if m:
                v = iso_z(ctx.now() - timedelta(days=int(m.group(1))))
            w.append(f"{col} >= {lit(v)}")
    order = "i.created_at" if a.get("orderBy") == "createdAt" else "i.updated_at"
    lim = max(1, min(int(a.get("limit") or 50), 250))
    allrows = ctx.q(f"SELECT {ICOLS}, ({rank}) AS _rank {IJOIN} WHERE {' AND '.join(w)} ORDER BY _rank DESC, {order} DESC, i.identifier")
    off = 0
    if a.get("cursor"):
        idx = [x["identifier"] for x in allrows]
        off = idx.index(a["cursor"]) + 1 if a["cursor"] in idx else _page_tok(a, "cursor")
    rows = allrows[off:off + lim + 1]
    more = len(rows) > lim
    fields = a.get("fields")
    out = []
    for r in rows[:lim]:
        full = _issue(ctx, r, max_desc=a.get("maxDescriptionChars"), list_clip=True)
        full.pop("stateHistory", None)
        if not fields:
            out.append(full)
            continue
        want = set(fields) | {"id"}
        if "description" in want:
            want |= {"descriptionTruncated", "descriptionLength"}
        if "status" in want:
            want.add("statusType")
        if "assignee" in want:
            want.add("assigneeId")
        if "team" in want:
            want.add("teamId")
        o = {}
        for k in full:
            if k in want:
                if k in ("assignee", "assigneeId") and full.get("assignee") is None:
                    continue
                o[k] = full[k]
        out.append(o)
    o = {"issues": out, "hasNextPage": more}
    if more:
        o["cursor"] = rows[lim - 1]["identifier"]
    return o


def linear_list_teams(ctx, a):
    rows = ctx.q("SELECT * FROM linear.linear_teams ORDER BY updated_at DESC, name")
    return {"teams": [{"id": r["id"], "name": r["name"], "key": r["key"], "description": r["description"],
                       "is_archived": bool(r["is_archived"]), "created_at": _ts(r["created_at"]),
                       "updated_at": _ts(r["updated_at"])} for r in rows], "hasNextPage": False}


def _luser(r):
    return {"id": r["id"], "name": r["name"], "email": r["email"], "displayName": r["display_name"],
            "avatarUrl": r.get("avatar_url"), "isAdmin": bool(r["is_admin"]), "isGuest": bool(r["is_guest"]),
            "isActive": bool(r["is_active"]), "createdAt": _ts(r["created_at"]), "updatedAt": _ts(r["updated_at"])}


def linear_list_users(ctx, a):
    w = ["TRUE"]
    if a.get("query"):
        e = lit('%' + like_esc(a["query"]) + '%')
        w.append(f"(name ILIKE {e} OR email ILIKE {e} OR display_name ILIKE {e})")
    rows = ctx.q(f"SELECT * FROM linear.linear_users WHERE {' AND '.join(w)} ORDER BY name LIMIT {int(a.get('limit') or 50)}")
    return {"users": [_luser(r) for r in rows], "hasNextPage": False}


def linear_get_user(ctx, a):
    u = _lin_user(ctx, a.get("query") or a.get("id") or "me")
    if not u:
        raise ToolError({"error": "User not found"})
    o = _luser(u)
    o["teams"] = [{"id": t["id"], "name": t["name"], "key": t["key"]} for t in ctx.q(
        f"SELECT t.id, t.name, t.key FROM linear.linear_team_memberships m JOIN linear.linear_teams t ON t.id = m.team_id "
        f"WHERE m.user_id = {lit(u['id'])} ORDER BY t.key")]
    return o


def linear_list_comments(ctx, a):
    iid = a.get("issueId")
    r = ctx.q1(f"SELECT id, identifier FROM linear.linear_issues WHERE identifier = {lit(iid)} OR id = {lit(iid)}")
    if not r:
        raise ToolError({"error": f"Issue not found: {iid}"})
    rows = ctx.q("SELECT c.*, u.name AS uname FROM linear.linear_comments c LEFT JOIN linear.linear_users u ON u.id = c.author_id "
                 f"WHERE c.issue_id IN ({lit(r['id'])}, {lit(r['identifier'])}) ORDER BY c.created_at")
    return {"comments": [{"id": c["id"], "body": c["body"], "user": c["uname"], "userId": c["author_id"],
                          "parentId": c["parent_id"], "createdAt": _ts(c["created_at"]), "updatedAt": _ts(c["updated_at"])}
                         for c in rows], "hasNextPage": False}


def _state_for(ctx, team_id, name=None):
    if name:
        s = ctx.q1(f"SELECT * FROM linear.linear_workflow_states WHERE team_id = {lit(team_id)} AND (name ILIKE {lit(name)} OR type ILIKE {lit(name)}) LIMIT 1")
        if s:
            return s
    return ctx.q1(f"SELECT * FROM linear.linear_workflow_states WHERE team_id = {lit(team_id)} AND type = 'backlog' ORDER BY position LIMIT 1") \
        or ctx.q1(f"SELECT * FROM linear.linear_workflow_states WHERE team_id = {lit(team_id)} ORDER BY position LIMIT 1")


def _lin_project(ctx, v):
    if not v:
        return None
    p = ctx.q1(f"SELECT id FROM linear.linear_projects WHERE id = {lit(v)} OR uuid = {lit(v)} OR lower(name) = lower({lit(v)}) LIMIT 1")
    if not p:
        raise ToolError({"error": f"Project not found: {v}"})
    return p["id"]


REL_KEYS = (("relatedTo", "related"), ("blocks", "blocks"), ("blockedBy", "blocked_by"))


def _relations(old, a):
    rel = list(old or [])
    for key, kind in REL_KEYS:
        for x in a.get(key) or []:
            if {"type": kind, "issue": x} not in rel:
                rel.append({"type": kind, "issue": x})
        for x in a.get("remove" + key[0].upper() + key[1:]) or []:
            rel = [r for r in rel if not (r.get("type") == kind and r.get("issue") == x)]
    if a.get("duplicateOf"):
        rel = [r for r in rel if r.get("type") != "duplicate"] + [{"type": "duplicate", "issue": a["duplicateOf"]}]
    return rel


def linear_create_issue(ctx, a):
    t = _lin_team(ctx, a.get("team"))
    if not t:
        raise ToolError({"error": f"Team not found: {a.get('team')}"})
    proj = _lin_project(ctx, a.get("project"))
    num = ctx.q1(f"SELECT greatest(coalesce(max(number),0), coalesce((SELECT issue_counter FROM linear.linear_teams WHERE id = {lit(t['id'])}),0)) + 1 AS n "
                 f"FROM linear.linear_issues WHERE team_id = {lit(t['id'])}")["n"]
    ident = f"{t['key']}-{num}"
    u = _lin_user(ctx, a.get("assignee")) if a.get("assignee") else None
    st = _state_for(ctx, t["id"], a.get("state"))
    now = iso_z(ctx.now())
    pr = a.get("priority")
    try:
        pr = int(pr) if pr is not None else 0
    except ValueError:
        pr = {v.lower(): k for k, v in PRIO.items()}.get(str(pr).lower(), 0)
    hist = [{"state": {"id": st["id"], "name": st["name"], "type": st["type"]}, "startedAt": now, "endedAt": None}]
    labels = a.get("labels") or []
    iid = "sim_" + new_hex()[:16]
    ctx.ex("INSERT INTO linear.linear_issues (id, uuid, project_id, team_id, assignee_id, creator_id, state_id, identifier, number, "
           "title, description, priority, due_date, labels_json, links_json, relations_json, state_history_json, is_archived, "
           f"time_in_status_minutes, created_at, updated_at) VALUES ({lit(iid)}, NULL, {lit(proj)}, {lit(t['id'])}, "
           f"{lit(u['id'] if u else None)}, {lit(ctx.me_linear)}, {lit(st['id'])}, {lit(ident)}, {num}, {lit(a.get('title'))}, "
           f"{lit(a.get('description'))}, {pr}, {lit(a.get('dueDate'))}, {lit(json.dumps(labels))}, "
           f"{lit(json.dumps(a.get('links') or []))}, {lit(json.dumps(_relations([], a)))}, "
           f"{lit(json.dumps(hist))}, false, 0, {lit(now)}, {lit(now)})")
    ctx.ex(f"UPDATE linear.linear_teams SET issue_counter = {num} WHERE id = {lit(t['id'])}")
    r = ctx.q1(f"SELECT {ICOLS} {IJOIN} WHERE i.id = {lit(iid)}")
    return _issue(ctx, r)


def linear_update_issue(ctx, a):
    iid = a.get("id")
    r = ctx.q1(f"SELECT {ICOLS} {IJOIN} WHERE i.identifier = {lit(iid)} OR i.id = {lit(iid)}")
    if not r:
        raise ToolError({"error": f"Issue not found: {iid}"})
    sets = []
    ops = a.get("patch") if isinstance(a.get("patch"), list) else []
    patch = dict(a.get("patch") or {}) if isinstance(a.get("patch"), dict) else {}
    patch.update({k: v for k, v in a.items() if k not in ("id", "patch")})
    if ops:
        desc = r.get("description") or ""
        for op in ops:
            old, new = op.get("old_string", ""), op.get("new_string", "")
            if old and old in desc:
                desc = desc.replace(old, new) if op.get("replace_all") else desc.replace(old, new, 1)
        patch.setdefault("description", desc)
    m = {"title": "title", "description": "description", "dueDate": "due_date", "priority": "priority", "estimate": "estimate"}
    for k, col in m.items():
        if k in patch:
            sets.append(f"{col} = {lit(patch[k])}")
    if "assignee" in patch:
        u = _lin_user(ctx, patch["assignee"])
        sets.append(f"assignee_id = {lit(u['id'] if u else None)}")
    if "state" in patch:
        st = _state_for(ctx, r["team_id"], patch["state"])
        sets.append(f"state_id = {lit(st['id'])}")
    if patch.get("project") is not None:
        sets.append(f"project_id = {lit(_lin_project(ctx, patch['project']))}")
    if any(patch.get(k) is not None for k in ("labels", "addLabels", "removeLabels")):
        labs = list(patch["labels"]) if patch.get("labels") is not None else list(_j(r.get("labels_json")))
        labs += [x for x in patch.get("addLabels") or [] if x not in labs]
        labs = [x for x in labs if x not in (patch.get("removeLabels") or [])]
        sets.append(f"labels_json = {lit(json.dumps(labs))}")
    if any(patch.get(k) for k, _ in REL_KEYS) or patch.get("duplicateOf") or \
            any(patch.get("remove" + k[0].upper() + k[1:]) for k, _ in REL_KEYS):
        sets.append(f"relations_json = {lit(json.dumps(_relations(_j(r.get('relations_json')), patch)))}")
    sets.append(f"updated_at = {lit(iso_z(ctx.now()))}")
    ctx.ex(f"UPDATE linear.linear_issues SET {', '.join(sets)} WHERE id = {lit(r['id'])}")
    r = ctx.q1(f"SELECT {ICOLS} {IJOIN} WHERE i.id = {lit(r['id'])}")
    return _issue(ctx, r)


def linear_create_comment(ctx, a):
    iid = a.get("issueId")
    r = ctx.q1(f"SELECT id FROM linear.linear_issues WHERE identifier = {lit(iid)} OR id = {lit(iid)}")
    if not r:
        raise ToolError({"error": f"Issue not found: {iid}"})
    cid = "comment_" + new_hex()
    now = iso_z(ctx.now())
    ctx.ex("INSERT INTO linear.linear_comments (id, issue_id, author_id, body, is_edited, created_at, updated_at) VALUES "
           f"({lit(cid)}, {lit(r['id'])}, {lit(ctx.me_linear)}, {lit(a.get('body'))}, false, {lit(now)}, {lit(now)})")
    return {"id": cid, "body": a.get("body"), "attachments": [], "createdAt": now, "updatedAt": now, "parentId": None,
            "resolvedAt": None, "quotedText": None, "author": {"id": ctx.me_linear, "name": ctx.me_email}, "onBehalfOf": None,
            "issueId": iid, "isEdited": False}


def linear_delete_issue(ctx, a):
    iid = a.get("id")
    r = ctx.q1(f"SELECT id, identifier FROM linear.linear_issues WHERE identifier = {lit(iid)} OR id = {lit(iid)}")
    if not r:
        raise ToolError({"error": f"Issue not found: {iid}"})
    ctx.ex(f"UPDATE linear.linear_issues SET is_archived = true, archived_at = {lit(iso_z(ctx.now()))} WHERE id = {lit(r['id'])}")
    return {"id": r["identifier"], "deleted": True}


def linear_list_projects(ctx, a):
    rows = ctx.q("SELECT id, name, state, team_id, target_date FROM linear.linear_projects ORDER BY name LIMIT 100")
    return {"projects": rows, "hasNextPage": False}


# ================================================================ Confluence
def confluence_search(ctx, a):
    w = ["p.status = 'current'"]
    txt = a.get("text")
    cql = a.get("cql")
    if cql and not txt:
        m = re.search(r'text\s*~\s*"([^"]+)"', cql) or re.search(r'title\s*~\s*"([^"]+)"', cql)
        txt = m.group(1) if m else None
    if txt:
        e = lit('%' + like_esc(txt) + '%')
        w.append(f"(p.title ILIKE {e} OR to_tsvector('english', coalesce(p.title,'') || ' ' || coalesce(p.body,'')) "
                 f"@@ plainto_tsquery('english', {lit(txt)}))")
    if a.get("title"):
        w.append(f"p.title ILIKE {lit('%' + like_esc(a['title']) + '%')}")
    if a.get("space"):
        w.append(f"p.space_id IN (SELECT id FROM confluence.confluence_spaces WHERE key = {lit(a['space'])} OR id = {lit(a['space'])})")
    lim = int(a.get("limit") or 25)
    base = f"FROM confluence.confluence_pages p WHERE {' AND '.join(w)}"
    tot = ctx.q1(f"SELECT count(*) AS n {base}")["n"]
    rows = ctx.q(f"SELECT p.id, p.space_id, p.parent_id, p.title, p.body_format, p.status, p.version, p.author_id, p.created_at, "
                 f"p.updated_at, length(p.body) AS body_length {base} ORDER BY p.updated_at DESC LIMIT {lim}")
    for r in rows:
        r["created_at"] = _ts(r["created_at"])
        r["updated_at"] = _ts(r["updated_at"])
    return {"total_count": tot, "limit": lim, "offset": 0, "has_more": tot > lim, "results": rows}


def confluence_get_page(ctx, a):
    r = ctx.q1(f"SELECT * FROM confluence.confluence_pages WHERE id = {lit(a.get('page_id') or a.get('id'))}")
    if not r:
        raise ToolError({"error": "Page not found"})
    r["created_at"] = _ts(r["created_at"])
    r["updated_at"] = _ts(r["updated_at"])
    return r


# ================================================================ Contacts, Trello, time
CONTACT_COLS = ("contact_id, first_name, last_name, is_user, gender, age, nationality, city_living, country, status, job, "
                "description, phone, email, address, created_at, updated_at, source")


def _contact(ctx, r, me=False):
    c = dict(r)
    c["is_user"] = bool(me)
    c["created_at"], c["updated_at"] = _ts(c.get("created_at")), _ts(c.get("updated_at"))
    c["memberships"] = ["myContacts"]
    return c


def contacts_search_contacts(ctx, a):
    e = lit('%' + like_esc(a.get("query") or "") + '%')
    rows = ctx.q(f"SELECT {CONTACT_COLS} FROM contacts.contacts "
                 f"WHERE first_name ILIKE {e} OR last_name ILIKE {e} OR email ILIKE {e} OR (first_name || ' ' || last_name) ILIKE {e} "
                 "ORDER BY last_name, first_name LIMIT 25")
    return {"contacts": [_contact(ctx, r) for r in rows], "next_cursor": None, "total": len(rows)}


def contacts_get_current_user_details(ctx, a):
    r = ctx.q1(f"SELECT {CONTACT_COLS} FROM contacts.contacts WHERE email = {lit(ctx.me_email)}")
    return _contact(ctx, r, me=True) if r else {"email": ctx.me_email}


def trello_search(ctx, a):
    e = lit('%' + like_esc(a.get("query") or "") + '%')
    rows = ctx.q(f'SELECT id, name, "idBoard", "idList", "desc", pos, closed, "dueComplete", "idMembers_json", "idLabels_json", '
                 f'"idShort", "shortLink", "shortUrl", url, badges_json, due, "dateLastActivity", start, "idAttachmentCover" '
                 f'FROM trello.trello_cards WHERE name ILIKE {e} OR "desc" ILIKE {e} ORDER BY "dateLastActivity" DESC LIMIT 25')
    cards = []
    for r in rows:
        c = {k: r[k] for k in ("id", "name", "idBoard", "idList", "desc", "pos", "closed", "dueComplete")}
        c["idMembers"] = _j(r["idMembers_json"])
        c["idLabels"] = _j(r["idLabels_json"])
        c.update({k: r[k] for k in ("idShort", "shortLink", "shortUrl", "url")})
        c["badges"] = _j(r["badges_json"], {})
        c.update({"due": _ts(r["due"]), "dateLastActivity": _ts(r["dateLastActivity"]), "start": _ts(r["start"]),
                  "idAttachmentCover": r["idAttachmentCover"], "labels": []})
        cards.append(c)
    return {"actions": [], "boards": [], "cards": cards, "members": [], "organizations": [], "cards_total": len(cards)}


def get_time(ctx, a):
    from .core import Raw
    now = ctx.now()
    tz = a.get("time_zone")
    if tz:
        try:
            from zoneinfo import ZoneInfo
            loc = now.astimezone(ZoneInfo(tz))
            return Raw(json.dumps({"current_time": iso_z(now), "time_zone": tz,
                                   "local_time": loc.strftime("%Y-%m-%dT%H:%M:%S%z")[:-2] + ":" + loc.strftime("%z")[-2:]}, indent=2))
        except Exception:
            pass
    return Raw(json.dumps({"current_time": iso_z(now)}, indent=2))


TOOLS = {
    "gdrive_search": gdrive_search, "gdrive_list_recent_files": gdrive_list_recent_files, "gdrive_list_folder": gdrive_list_folder,
    "gdrive_get_file_metadata": gdrive_get_file_metadata, "gdrive_read_file": gdrive_read_file, "gdrive_share_file": gdrive_share_file,
    "gdocs_get_document_text": gdocs_get_document_text, "gdocs_get_document": gdocs_get_document,
    "gdocs_search_documents": gdocs_search_documents, "gdocs_create_document": gdocs_create_document,
    "gsheets_search_spreadsheets": gsheets_search_spreadsheets,
    "gcal_list_events": gcal_list_events, "gcal_search_events": gcal_search_events, "gcal_get_event": gcal_get_event,
    "linear_get_issue": linear_get_issue, "linear_list_issues": linear_list_issues, "linear_list_teams": linear_list_teams,
    "linear_list_users": linear_list_users, "linear_get_user": linear_get_user, "linear_list_comments": linear_list_comments,
    "linear_create_issue": linear_create_issue, "linear_update_issue": linear_update_issue,
    "linear_create_comment": linear_create_comment, "linear_list_projects": linear_list_projects,
    "linear_delete_issue": linear_delete_issue,
    "confluence_search": confluence_search, "confluence_get_page": confluence_get_page,
    "contacts_search_contacts": contacts_search_contacts, "contacts_get_current_user_details": contacts_get_current_user_details,
    "trello_search": trello_search, "get_time": get_time,
}
