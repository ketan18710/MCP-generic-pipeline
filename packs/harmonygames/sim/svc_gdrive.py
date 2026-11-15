"""Google Drive, Docs, Sheets and Slides tools for the local hg MCP server, fitted to recorded platform outputs.

Measured platform behaviour:
- Visibility: the persona sees a file it owns, a file whose shared list names it, or a file with visibility
  'anyone' / 'domain'. Anything else is "not found" (folders included). Trashed files are hidden.
- gdrive_search: `query` matches the file name, every whitespace word as a case-insensitive substring; `fullText`
  matches the name, the stored text, the description, a document's body or any cell of a spreadsheet's tabs;
  `sharedWithMe` keeps files the persona does not own whose shared list names it. Order: modifiedTime desc, id asc.
  totalCount is the full match count; nextPageToken is "offset:<n>" when more remain. Default pageSize 100.
- File objects: permissions list the owners ("owner"), each shared user (its role, default "reader"), then an
  anyone/domain entry; a permission id is sha256("<fileId>|owner|<email>" / "|user|<email>" / "|anyone" / "|domain")[:12].
  displayName comes from drive_users (the email when unknown). webViewLink is docs.google.com/<kind>/d/<driveId>/edit
  for Docs and Sheets, the stored Drive link for other files, and never shown for Slides or folders.
- gdrive_read_file: a Google Doc that came with the universe (present unchanged in the base dump) returns its stored
  converted text with source_mime (the .docx type); a seeded Doc is rendered from its structure (HEADING_n -> '#'*n,
  list nesting k -> '  '*k + '- '). A spreadsheet returns its first tab as CSV. Other files return the stored text.
- gdocs_get_document_text returns the plain body; an id with no document is the 404 "Document not found".
"""
import csv, hashlib, io, json, os, re, uuid
from datetime import datetime, timezone

import db
from registry import ToolError, ctx, tool

GDOC = "application/vnd.google-apps.document"
GSHEET = "application/vnd.google-apps.spreadsheet"
GSLIDES = "application/vnd.google-apps.presentation"
FOLDER = "application/vnd.google-apps.folder"
DOCX = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
NO_LINK = (GSLIDES, FOLDER)
Z = "to_char({} at time zone 'UTC', 'YYYY-MM-DD\"T\"HH24:MI:SS\"Z\"')"
FCOLS = ("f.id, f.name, f.mime_type, f.parents_json, f.owner_email, f.shared_with_emails_json, f.shared_roles_json, "
         "f.visibility_role, f.visibility, f.owners_json, " + Z.format("f.modified_time") + " as modified_time, "
         + Z.format("f.created_time") + " as created_time, f.size, f.trashed, f.starred, f.web_view_link, f.description, "
         "f.drive_id")


# ---------------------------------------------------------------- helpers
def _now():
    s = ctx()["now"].replace("Z", "+00:00")
    d = datetime.fromisoformat(s)
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def _iso(d=None):
    return (d or _now()).astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _me():
    return ctx()["persona"]


def _j(s, d=None):
    try:
        v = json.loads(s) if s else None
    except ValueError:
        v = None
    return d if v is None else v


def _like(s):
    return "%" + str(s).replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"


def _vis(alias="f"):
    me = _me()
    return (f"({alias}.owner_email = {db.lit(me)} OR {alias}.shared_with_emails_json LIKE {db.lit(_like(chr(34) + me + chr(34)))} "
            f"OR {alias}.visibility IN ('anyone', 'domain'))")


_NAMES = {}


def _names(emails):
    k = ctx()["db"]
    cache = _NAMES.setdefault(k, {})
    need = [e for e in set(emails) if e and e not in cache]
    if need:
        for x in db.rows("select email, display_name from gdrive.drive_users where email in (" + ",".join(db.lit(e) for e in need) + ")"):
            cache.setdefault(x["email"], x["display_name"])
        for e in need:
            cache.setdefault(e, e)
    return cache


def _pid(fid, kind, email=None):
    s = f"{fid}|{kind}" + (f"|{email}" if email is not None else "")
    return hashlib.sha256(s.encode()).hexdigest()[:12]


def _link(r):
    did = r.get("drive_id") or r["id"]
    if r["mime_type"] in NO_LINK:
        return None
    if not r.get("web_view_link"):
        return None
    if r["mime_type"] == GDOC:
        return f"https://docs.google.com/document/d/{did}/edit"
    if r["mime_type"] == GSHEET:
        return f"https://docs.google.com/spreadsheets/d/{did}/edit"
    return r["web_view_link"]


def _file(r):
    owners = _j(r.get("owners_json"), None) or ([r["owner_email"]] if r.get("owner_email") else [])
    shared = _j(r.get("shared_with_emails_json"), [])
    roles = _j(r.get("shared_roles_json"), {}) or {}
    names = _names(owners + shared)
    perms = [{"id": _pid(r["id"], "owner", o), "type": "user", "emailAddress": o, "role": "owner",
              "displayName": names.get(o, o)} for o in owners]
    for e in shared:
        if e in owners:
            continue
        role = roles.get(e, "reader") if isinstance(roles, dict) else "reader"
        perms.append({"id": _pid(r["id"], "user", e), "type": "user", "emailAddress": e, "role": role,
                      "displayName": names.get(e, e)})
    vis = r.get("visibility")
    if vis in ("anyone", "domain"):
        perms.append({"id": _pid(r["id"], vis), "type": vis, "role": r.get("visibility_role") or "reader"})
    o = {"id": r["id"], "name": r["name"], "mimeType": r["mime_type"]}
    ps = _j(r.get("parents_json"), [])
    if ps:
        o["parents"] = ps
    o["owners"] = [{"emailAddress": x, "displayName": names.get(x, x)} for x in owners]
    o["permissions"] = perms
    o["shared"] = bool(shared) or vis in ("anyone", "domain")
    if r.get("modified_time"):
        o["modifiedTime"] = r["modified_time"]
    if r.get("created_time"):
        o["createdTime"] = r["created_time"]
    if r.get("size") is not None:
        o["size"] = str(r["size"])
    o["ownedByMe"] = r.get("owner_email") == _me()
    wl = _link(r)
    if wl:
        o["webViewLink"] = wl
    if r.get("description"):
        o["description"] = r["description"]
    if r.get("starred"):
        o["starred"] = True
    return o


def _offset(tok):
    if not tok:
        return 0
    m = re.search(r"(\d+)", str(tok))
    return int(m.group(1)) if m else 0


def _int(v, d):
    try:
        return int(v) if v is not None else d
    except (TypeError, ValueError):
        return d


def _getfile(fid, entity="File"):
    fid = (fid or "").strip()
    rows = db.rows(f"select {FCOLS}, f.content_text from gdrive.drive_files f where (f.id = {db.lit(fid)} or f.drive_id = {db.lit(fid)}) "
                   f"and {_vis()} and not coalesce(f.trashed, false) limit 1")
    if not rows:
        raise ToolError({"entity": entity, "identifier": fid,
                         "error": {"code": "not_found", "message": f"{entity} '{fid}' not found."}})
    return rows[0]


# ---------------------------------------------------------------- Drive
def _search(a, extra=None, default_size=100, order="f.modified_time desc nulls last, f.id"):
    w = [_vis()]
    if not a.get("includeTrashed"):
        w.append("not coalesce(f.trashed, false)")
    q = (a.get("query") or "").strip()
    for word in q.split():
        w.append(f"f.name ILIKE {db.lit(_like(word))}")
    ft = (a.get("fullText") or "").strip()
    if ft:
        v = ft.strip('"').strip()
        e = db.lit(_like(v))
        ej = json.dumps(v)[1:-1]  # the term as it is stored in a cell's JSON (non-ASCII escaped)
        ej = f"s.grid_json ILIKE {db.lit(_like(ej))}" if ej != v else "false"
        w.append(f"(f.name ILIKE {e} OR f.content_text ILIKE {e} OR f.description ILIKE {e} "
                 f"OR (f.mime_type = '{GDOC}' AND EXISTS (SELECT 1 FROM gdocs.docs_documents d WHERE d.document_id = f.id AND d.body_text ILIKE {e})) "
                 f"OR (f.mime_type = '{GSHEET}' AND EXISTS (SELECT 1 FROM gsheets.sheets_sheets s WHERE s.spreadsheet_id = f.id "
                 f"AND ((s.grid_json ILIKE {e} AND regexp_replace(s.grid_json, '\\\\u[0-9a-fA-F]{{4}}', ' ', 'g') ILIKE {e}) OR {ej}))) "
                 f"OR (f.mime_type = '{GSLIDES}' AND (EXISTS (SELECT 1 FROM gslides.slides_page_elements s WHERE s.presentation_id = f.id AND s.text ILIKE {e}) "
                 f"OR EXISTS (SELECT 1 FROM gslides.slides_pages s WHERE s.presentation_id = f.id AND s.notes ILIKE {e}))))")
    if a.get("mimeType"):
        w.append(f"f.mime_type = {db.lit(a['mimeType'])}")
    if a.get("mimeTypeNot"):
        w.append(f"f.mime_type <> {db.lit(a['mimeTypeNot'])}")
    pid = a.get("parentId") or a.get("folderId")
    if pid:
        w.append(f"f.parents_json LIKE {db.lit(_like(chr(34) + pid + chr(34)))}")
    if a.get("modifiedAfter"):
        w.append(f"f.modified_time >= {db.lit(a['modifiedAfter'])}::timestamptz")
    if a.get("modifiedBefore"):
        w.append(f"f.modified_time < {db.lit(a['modifiedBefore'])}::timestamptz")
    if a.get("ownerEmail"):
        w.append(f"lower(f.owner_email) = lower({db.lit(a['ownerEmail'])})")
    if a.get("sharedWithMe"):
        me = _me()
        w.append(f"f.owner_email <> {db.lit(me)} AND f.shared_with_emails_json LIKE {db.lit(_like(chr(34) + me + chr(34)))}")
    if a.get("starred"):
        w.append("coalesce(f.starred, false)")
    if extra:
        w.append(extra)
    size = max(1, min(_int(a.get("pageSize") or a.get("limit"), default_size), 1000))
    off = _offset(a.get("pageToken"))
    base = f"from gdrive.drive_files f where {' and '.join(w)}"
    tot = db.rows(f"select count(*) as n {base}")[0]["n"]
    rows = db.rows(f"select {FCOLS} {base} order by {order} offset {off} limit {size}")
    return {"files": [_file(r) for r in rows], "nextPageToken": f"offset:{off + size}" if off + size < tot else None,
            "totalCount": tot}


@tool("gdrive_search")
def gdrive_search(a):
    return _search(a)


@tool("gdrive_list_recent_files")
def gdrive_list_recent_files(a):
    return _search({"pageSize": a.get("limit") or a.get("pageSize") or 25, "pageToken": a.get("pageToken")},
                   extra=f"f.mime_type <> '{FOLDER}'", default_size=25)


@tool("gdrive_list_folder")
def gdrive_list_folder(a):
    fid = (a.get("folderId") or a.get("folder_id") or "").strip()
    if fid and fid != "root":
        # the folder only has to exist (it need not be visible); its visible children are listed
        r = db.rows(f"select id from gdrive.drive_files where (id = {db.lit(fid)} or drive_id = {db.lit(fid)}) "
                    f"and mime_type = '{FOLDER}' limit 1")
        if not r:
            raise ToolError({"entity": "Folder", "identifier": fid,
                             "error": {"code": "not_found", "message": f"Folder '{fid}' not found."}})
        fid = r[0]["id"]
    else:
        root = db.rows(f"select id from gdrive.drive_files where mime_type = '{FOLDER}' and name = {db.lit(_me())} "
                       "and (parents_json is null or parents_json = '[]') limit 1")
        fid = root[0]["id"] if root else "__root__"
    return _search({"parentId": fid, "pageSize": a.get("pageSize"), "pageToken": a.get("pageToken")}, order="f.name, f.id")


@tool("gdrive_get_file_metadata")
def gdrive_get_file_metadata(a):
    return _file(_getfile(a.get("fileId") or a.get("file_id")))


@tool("gdrive_get_file_path")
def gdrive_get_file_path(a):
    f = _getfile(a.get("fileId") or a.get("file_id"))
    parts = [f["name"]]
    ps = _j(f.get("parents_json"), [])
    seen = set()
    while ps and ps[0] not in seen and len(parts) < 50:
        seen.add(ps[0])
        r = db.rows(f"select name, parents_json from gdrive.drive_files where id = {db.lit(ps[0])}")
        if not r:
            break
        parts.append(r[0]["name"])
        ps = _j(r[0]["parents_json"], [])
    return {"id": f["id"], "path": "/My Drive/" + "/".join(reversed(parts))}


# ---------------------------------------------------------------- document text
def _base_db():
    if os.environ.get("HG_BASE_DB"):
        return os.environ["HG_BASE_DB"]
    m = re.match(r"(hg_\d{4}_\d{2}_\d{2})", ctx()["db"])
    return m.group(1) if m else "hg_2025_10_01"


_BASE = {}


def _from_base(fid, text):
    """True when the file came with the universe unchanged (the platform has its original export)."""
    key = (_base_db(), fid)
    if key not in _BASE:
        try:
            r = db.rows(f"select content_text from gdrive.drive_files where id = {db.lit(fid)}", db=_base_db())
        except RuntimeError:
            r = []
        _BASE[key] = r[0]["content_text"] if r else None
    return _BASE[key] is not None and _BASE[key] == text


def _render_doc(body, runs):
    if not runs:
        return body if not body or body.endswith("\n") else body + "\n"
    out = []
    for r in sorted(runs, key=lambda x: x.get("start", 0)):
        seg = body[r.get("start", 0):r.get("end", 0)]
        st = r.get("named_style") or "NORMAL_TEXT"
        m = re.match(r"HEADING_(\d)", st)
        pre = ""
        if m:
            pre = "#" * int(m.group(1)) + " "
        elif st == "TITLE":
            pre = "# "
        elif st == "SUBTITLE":
            pre = "## "
        if r.get("list_id"):
            pre = "  " * int(r.get("list_nesting") or 0) + "- "
        out.append(pre + seg)
    return "\n".join(out) + "\n"


def _doc_row(did):
    rows = db.rows("select d.document_id, d.title, d.owner_email, d.revision_id, d.body_text, d.style_runs_json, d.drive_file_id, "
                   + Z.format("d.created_time") + " as created_time, " + Z.format("d.modified_time") + " as modified_time "
                   f"from gdocs.docs_documents d where d.document_id = {db.lit(did)} or d.drive_file_id = {db.lit(did)} limit 1")
    return rows[0] if rows else None


@tool("gdrive_read_file")
def gdrive_read_file(a):
    f = _getfile(a.get("fileId") or a.get("file_id"))
    extra = {}
    if f["mime_type"] == GSHEET:
        tabs = _tabs(f["id"])
        text, mt = (_csv(tabs[0]) if tabs else ""), "text/csv"
    elif f["mime_type"] == GDOC:
        mt = "text/markdown"
        ct = f.get("content_text")
        d = _doc_row(f["id"])
        if ct is not None and _from_base(f["id"], ct) and f["name"].lower().endswith(".docx"):
            text = ct if ct.endswith("\n") else ct + "\n"
            extra["source_mime"] = DOCX
        elif d is not None:
            text = _render_doc(d["body_text"] or "", _j(d.get("style_runs_json"), []))
        else:
            text = (ct or "") + ("" if (ct or "").endswith("\n") else "\n")
    elif f["mime_type"] == GSLIDES:
        mt = "text/plain"
        text = _slides_text(f["id"], marker=True)
    else:
        mt = f["mime_type"] if f["mime_type"].startswith("text/") or f["mime_type"] == "application/json" else "text/plain"
        ct = f.get("content_text") or ""
        text = ct if not ct or ct.endswith("\n") else ct + "\n"
    if a.get("length") is not None or a.get("offset"):
        off = _int(a.get("offset"), 0)
        ln = _int(a.get("length"), len(text) - off)
        return {"id": f["id"], "name": f["name"], "mimeType": mt, "offset": off, "length": ln, "totalLength": len(text),
                "truncated": off + ln < len(text), "text": text[off:off + ln]}
    o = {"mimeType": mt, "text": text}
    o.update(extra)
    o.update({"id": f["id"], "name": f["name"]})
    return o


# ---------------------------------------------------------------- Drive writes
def _new_id():
    return "f_" + uuid.uuid4().hex[:22]


@tool("gdrive_share_file")
def gdrive_share_file(a):
    f = _getfile(a.get("fileId"))
    e = (a.get("emailAddress") or "").strip()
    role = a.get("role") or "reader"
    typ = a.get("type") or "user"
    sh = _j(f.get("shared_with_emails_json"), [])
    roles = _j(f.get("shared_roles_json"), {}) or {}
    if e and e not in sh and e != f.get("owner_email"):
        sh.append(e)
    if e:
        roles[e] = role
    now = _now()
    db.execute(f"update gdrive.drive_files set shared_with_emails_json = {db.lit(json.dumps(sh))}, "
               f"shared_roles_json = {db.lit(json.dumps(roles))} where id = {db.lit(f['id'])}")
    for tbl, col in (("gdocs.docs_documents", "document_id"), ("gsheets.sheets_spreadsheets", "spreadsheet_id"),
                     ("gslides.slides_presentations", "presentation_id")):
        db.execute(f"update {tbl} set shared_with_emails_json = {db.lit(json.dumps(sh))} where {col} = {db.lit(f['id'])}")
    name = _names([e]).get(e, e)
    return {"id": _pid(f["id"], "user", e), "type": typ, "emailAddress": e, "role": role, "displayName": name,
            "domain": None, "actor": _me(),
            "file": {"id": f["id"], "name": f["name"], "mimeType": f["mime_type"], "webViewLink": _link(dict(f, web_view_link=f.get("web_view_link") or "x"))}}


def _insert_file(fid, name, mime, parents, content=None, size=None, description=None):
    now = _iso()
    me = _me()
    did = fid
    wl = None if mime in NO_LINK else f"https://drive.google.com/file/d/{did}/view"
    db.execute("insert into gdrive.drive_files (id, name, mime_type, parents_json, owner_email, shared_with_emails_json, visibility, "
               "owners_json, modified_time, created_time, size, trashed, starred, web_view_link, description, drive_id, content_text) "
               f"values ({db.lit(fid)}, {db.lit(name)}, {db.lit(mime)}, {db.lit(json.dumps(parents))}, {db.lit(me)}, '[]', 'private', "
               f"{db.lit(json.dumps([me]))}, {db.lit(now)}, {db.lit(now)}, {db.lit(size)}, false, false, {db.lit(wl)}, "
               f"{db.lit(description)}, {db.lit(did)}, {db.lit(content)})")
    return now


def _my_root():
    r = db.rows(f"select id from gdrive.drive_files where mime_type = '{FOLDER}' and name = {db.lit(_me())} "
                "and (parents_json is null or parents_json = '[]') limit 1")
    return [r[0]["id"]] if r else []


@tool("gdrive_create_file")
def gdrive_create_file(a):
    name = a.get("name") or a.get("title") or "Untitled"
    mime = a.get("mimeType") or "text/plain"
    content = a.get("content") or a.get("text") or a.get("body") or ""
    parents = [a["parentId"]] if a.get("parentId") else (a.get("parents") or _my_root())
    fid = _new_id()
    _insert_file(fid, name, mime, parents, content, len(content.encode()), a.get("description"))
    return _file(_getfile(fid))


@tool("gdrive_create_folder")
def gdrive_create_folder(a):
    name = a.get("name") or "Untitled folder"
    parents = [a["parentId"]] if a.get("parentId") else _my_root()
    fid = "d_" + uuid.uuid4().hex[:22]
    _insert_file(fid, name, FOLDER, parents)
    return _file(_getfile(fid))


@tool("gdrive_trash_file")
def gdrive_trash_file(a):
    f = _getfile(a.get("fileId"))
    db.execute(f"update gdrive.drive_files set trashed = true, modified_time = {db.lit(_iso())} where id = {db.lit(f['id'])}")
    return {"id": f["id"], "name": f["name"], "trashed": True}


# ---------------------------------------------------------------- Docs
def _doc_vis(did):
    """The document row if the persona can see its Drive file (or the document itself)."""
    d = _doc_row(did)
    if not d:
        f = db.rows(f"select id from gdrive.drive_files where drive_id = {db.lit(did)} limit 1")
        d = _doc_row(f[0]["id"]) if f else None
    if not d:
        return None
    fid = d["drive_file_id"] or d["document_id"]
    ok = db.rows(f"select f.name from gdrive.drive_files f where f.id = {db.lit(fid)} and {_vis()} and not coalesce(f.trashed, false)")
    if not ok:
        ok2 = db.rows(f"select 1 from gdocs.docs_documents f where f.document_id = {db.lit(d['document_id'])} and {_vis()}")
        if not ok2 or db.rows(f"select 1 from gdrive.drive_files where id = {db.lit(fid)}"):
            return None
        d["name"] = d["title"]
    else:
        d["name"] = ok[0]["name"]
    return d


def _doc_404(did):
    raise ToolError({"error": {"code": 404, "message": f"Document not found: {did}", "status": "NOT_FOUND"}})


@tool("gdocs_get_document_text")
def gdocs_get_document_text(a):
    did = (a.get("documentId") or "").strip()
    d = _doc_vis(did)
    if not d:
        _doc_404(did)
    text = d["body_text"] or ""
    if text and not text.endswith("\n"):
        text += "\n"
    return {"documentId": d["document_id"], "title": d["name"], "name": d["name"], "revisionId": d["revision_id"],
            "createdTime": d["created_time"], "modifiedTime": d["modified_time"], "text": text}


def _doc_body(text):
    content = [{"startIndex": 0, "endIndex": 1}]
    i = 1
    for line in text.splitlines(keepends=True):
        content.append({"startIndex": i, "endIndex": i + len(line),
                        "paragraph": {"elements": [{"startIndex": i, "endIndex": i + len(line), "textRun": {"content": line}}]}})
        i += len(line)
    return {"content": content}


@tool("gdocs_get_document")
def gdocs_get_document(a):
    did = (a.get("documentId") or "").strip()
    d = _doc_vis(did)
    if not d:
        _doc_404(did)
    return {"documentId": d["document_id"], "title": d["name"], "revisionId": d["revision_id"], "body": _doc_body(d["body_text"] or "")}


@tool("gdocs_search_documents")
def gdocs_search_documents(a):
    w = [_vis(), "not coalesce(f.trashed, false)", f"f.mime_type = '{GDOC}'"]
    for word in (a.get("query") or "").split():
        w.append(f"f.name ILIKE {db.lit(_like(word))}")
    if a.get("fullText"):
        e = db.lit(_like(str(a["fullText"]).strip('"')))
        w.append(f"(f.name ILIKE {e} OR d.body_text ILIKE {e})")
    size = max(1, min(_int(a.get("pageSize") or a.get("limit"), 25), 200))
    rows = db.rows("select d.document_id, f.name, d.revision_id, f.owner_email, " + Z.format("f.modified_time") + " as modified_time, "
                   + Z.format("f.created_time") + " as created_time, f.id as fid from gdocs.docs_documents d join gdrive.drive_files f "
                   f"on f.id = coalesce(d.drive_file_id, d.document_id) where {' and '.join(w)} order by f.modified_time desc, f.id limit {size}")
    docs = [{"documentId": r["document_id"], "title": r["name"], "name": r["name"], "revisionId": r["revision_id"],
             "owners": [r["owner_email"]] if r["owner_email"] else [], "modifiedTime": r["modified_time"],
             "createdTime": r["created_time"], "driveFileId": r["fid"]} for r in rows]
    return {"documents": docs, "totalResults": len(docs)}


@tool("gdocs_create_document")
def gdocs_create_document(a):
    title = a.get("title") or "Untitled document"
    body = a.get("bodyText") or a.get("body") or ""
    did = uuid.uuid4().hex[:24]
    rev = uuid.uuid4().hex[:20]
    now = _insert_file(did, title, GDOC, _my_root(), body, len(body.encode()))
    db.execute("insert into gdocs.docs_documents (document_id, title, owner_email, shared_with_emails_json, visibility, body_text, "
               "style_runs_json, revision_id, drive_file_id, created_time, modified_time, text_style_runs_json) values "
               f"({db.lit(did)}, {db.lit(title)}, {db.lit(_me())}, '[]', 'private', {db.lit(body)}, '[]', {db.lit(rev)}, {db.lit(did)}, "
               f"{db.lit(now)}, {db.lit(now)}, '[]')")
    db.execute(f"update gdrive.drive_files set web_view_link = {db.lit('https://docs.google.com/document/d/' + did + '/edit')} "
               f"where id = {db.lit(did)}")
    return {"documentId": did, "title": title, "name": title, "revisionId": rev, "driveFileId": did, "driveVisible": True,
            "owners": [_me()], "createdTime": now, "modifiedTime": now}


def _can_write(d):
    me = _me()
    if d.get("owner_email") == me:
        return True
    f = db.rows(f"select shared_roles_json from gdrive.drive_files where id = {db.lit(d['drive_file_id'] or d['document_id'])}")
    roles = _j(f[0]["shared_roles_json"], {}) if f else {}
    return isinstance(roles, dict) and roles.get(me) in ("writer", "owner", "editor")


@tool("gdocs_batch_update")
def gdocs_batch_update(a):
    did = (a.get("documentId") or "").strip()
    d = _doc_vis(did)
    if not d:
        _doc_404(did)
    if not _can_write(d):
        raise ToolError({"error": {"code": 403, "message": "The user does not have sufficient permissions for this document.",
                                   "status": "PERMISSION_DENIED"}})
    text = d["body_text"] or ""
    replies = []
    for req in a.get("requests") or []:
        if "insertText" in req:
            it = req["insertText"]
            s = it.get("text", "")
            if "location" in it:
                idx = max(0, int(it["location"].get("index", 1)) - 1)
                text = text[:idx] + s + text[idx:]
            else:
                text = text + s
            replies.append({})
        elif "deleteContentRange" in req:
            rg = req["deleteContentRange"].get("range", {})
            s0, e0 = max(0, int(rg.get("startIndex", 1)) - 1), max(0, int(rg.get("endIndex", 1)) - 1)
            text = text[:s0] + text[e0:]
            replies.append({})
        elif "replaceAllText" in req:
            rt = req["replaceAllText"]
            old = (rt.get("containsText") or {}).get("text", "")
            n = text.count(old) if old else 0
            if old:
                text = text.replace(old, rt.get("replaceText", ""))
            replies.append({"replaceAllText": {"occurrencesChanged": n}} if n else {"replaceAllText": {}})
        else:
            replies.append({})
    now = _iso()
    rev = uuid.uuid4().hex[:20]
    db.execute(f"update gdocs.docs_documents set body_text = {db.lit(text)}, revision_id = {db.lit(rev)}, modified_time = {db.lit(now)} "
               f"where document_id = {db.lit(d['document_id'])}")
    db.execute(f"update gdrive.drive_files set content_text = {db.lit(text)}, modified_time = {db.lit(now)} "
               f"where id = {db.lit(d['drive_file_id'] or d['document_id'])}")
    return {"documentId": d["document_id"], "driveFileId": d["drive_file_id"] or d["document_id"], "modifiedTime": now,
            "replies": replies, "writeControl": {"requiredRevisionId": rev}}


# ---------------------------------------------------------------- Sheets
def _tabs(sid):
    return db.rows(f"select sheet_id, title, index, row_count, column_count, grid_json from gsheets.sheets_sheets "
                   f"where spreadsheet_id = {db.lit(sid)} order by index, sheet_id")


def _grid(tab):
    g = _j(tab.get("grid_json"), [])
    return g if isinstance(g, list) else []


def _cell_csv(v):
    if v is None:
        return ""
    if isinstance(v, bool):
        return "True" if v else "False"
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    return str(v)


def _cell_val(v):
    if v is None:
        return ""
    if isinstance(v, bool):
        return "TRUE" if v else "FALSE"
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    return str(v)


def _csv(tab):
    g = _grid(tab)
    width = max([len(r) for r in g] + [0])
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\r\n")
    for row in g:
        w.writerow([_cell_csv(c) for c in row] + [""] * (width - len(row)))
    return buf.getvalue()


def _props(t):
    return {"sheetId": t["sheet_id"], "title": t["title"], "index": t["index"], "sheetType": "GRID",
            "gridProperties": {"rowCount": t["row_count"], "columnCount": t["column_count"]}}


def _sheet(sid):
    sid = (sid or "").strip()
    rows = db.rows("select s.spreadsheet_id, s.title, s.owner_email, s.drive_file_id, " + Z.format("s.created_time") + " as created_time, "
                   + Z.format("s.modified_time") + " as modified_time, f.name as file_name from gsheets.sheets_spreadsheets s "
                   "join gdrive.drive_files f on f.id = coalesce(s.drive_file_id, s.spreadsheet_id) "
                   f"where (s.spreadsheet_id = {db.lit(sid)} or f.id = {db.lit(sid)} or f.drive_id = {db.lit(sid)}) and {_vis()} limit 1")
    if not rows:
        raise ToolError({"error": {"code": 404, "message": f"Spreadsheet not found: {sid}", "status": "NOT_FOUND"}})
    return rows[0]


def _col(letters):
    n = 0
    for ch in letters.upper():
        n = n * 26 + (ord(ch) - 64)
    return n


def _letters(n):
    s = ""
    while n > 0:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s


def _split_range(rng, tabs):
    rng = (rng or "").strip()
    a1 = rng
    if "!" in rng:
        name, a1 = rng.rsplit("!", 1)
        name = name.strip().strip("'")
        tab = next((t for t in tabs if t["title"] == name), None)
        if tab is None:
            raise ToolError({"error": {"code": 400, "message": f"Unable to parse range: {rng}", "status": "INVALID_ARGUMENT"}})
    else:
        named = next((t for t in tabs if t["title"] == rng.strip("'")), None)
        if named is not None:
            return named, None, f"{named['title']}!A1:{_letters(named['column_count'])}{named['row_count']}"
        tab = tabs[0] if tabs else None
        if tab is None:
            raise ToolError({"error": {"code": 400, "message": f"Unable to parse range: {rng}", "status": "INVALID_ARGUMENT"}})
    if not a1:
        return tab, None, f"{tab['title']}!A1:{_letters(tab['column_count'])}{tab['row_count']}"
    if not re.fullmatch(r"[A-Za-z]{0,3}\d*(:[A-Za-z]{0,3}\d*)?", a1):
        raise ToolError({"error": {"code": 400, "message": f"Unable to parse range: {rng}", "status": "INVALID_ARGUMENT"}})
    return tab, a1, f"{tab['title']}!{a1}"


def _bounds(a1):
    parts = a1.split(":")
    m0 = re.fullmatch(r"([A-Za-z]*)(\d*)", parts[0])
    m1 = re.fullmatch(r"([A-Za-z]*)(\d*)", parts[1]) if len(parts) > 1 else m0
    c0 = _col(m0.group(1)) if m0.group(1) else 1
    r0 = int(m0.group(2)) if m0.group(2) else 1
    c1 = _col(m1.group(1)) if m1.group(1) else 10 ** 6
    r1 = int(m1.group(2)) if m1.group(2) else 10 ** 9
    return r0, c0, r1, c1


def _slice(tab, a1):
    g = _grid(tab)
    if a1:
        r0, c0, r1, c1 = _bounds(a1)
        g = [row[c0 - 1:c1] for row in g[r0 - 1:r1]]
    out = []
    for row in g:
        vals = [_cell_val(c) for c in row]
        while vals and vals[-1] == "":
            vals.pop()
        out.append(vals)
    while out and not out[-1]:
        out.pop()
    return out


def _value_range(tabs, rng, major="ROWS"):
    tab, a1, echo = _split_range(rng, tabs)
    vals = _slice(tab, a1)
    if (major or "ROWS").upper() == "COLUMNS":
        width = max([len(x) for x in vals] + [0])
        vals = [[row[i] if i < len(row) else "" for row in vals] for i in range(width)]
        for col in vals:
            while col and col[-1] == "":
                col.pop()
    o = {"range": echo, "majorDimension": (major or "ROWS").upper()}
    if vals:
        o["values"] = vals
    return o


@tool("gdrive_list_sheets")
def gdrive_list_sheets(a):
    r = _sheet(a.get("spreadsheetId"))
    sid = r["spreadsheet_id"]
    return {"sheets": [dict({"spreadsheetId": sid}, **_props(t)) for t in _tabs(sid)]}


@tool("gdrive_read_sheet_range")
def gdrive_read_sheet_range(a):
    r = _sheet(a.get("spreadsheetId"))
    sid = r["spreadsheet_id"]
    idx = _int(a.get("sheetIndex"), 0)
    tab = next((t for t in _tabs(sid) if t["index"] == idx), None)
    if tab is None:
        raise ToolError({"error": {"code": 400, "message": f"sheetIndex {idx} out of range", "status": "INVALID_ARGUMENT"}})
    return {"spreadsheetId": sid, "sheetIndex": idx, "mimeType": "text/csv", "text": _csv(tab)}


def _cell_obj(v):
    if v in (None, ""):
        return {}
    if isinstance(v, bool):
        ev = {"boolValue": v}
    elif isinstance(v, (int, float)):
        ev = {"numberValue": v}
    else:
        ev = {"stringValue": str(v)}
    return {"userEnteredValue": ev, "effectiveValue": ev, "formattedValue": _cell_val(v)}


@tool("gsheets_get_spreadsheet")
def gsheets_get_spreadsheet(a):
    if a.get("ranges") is not None and not isinstance(a.get("ranges"), list):
        raise ToolError({"invalid_fields": ["ranges"], "error": {"code": "invalid_arguments",
                                                                 "message": "invalid arguments for gsheets_get_spreadsheet"}})
    r = _sheet(a.get("spreadsheetId"))
    sid = r["spreadsheet_id"]
    sheets = []
    for t in _tabs(sid):
        s = {"properties": _props(t)}
        if a.get("includeGridData"):
            g = _grid(t)
            s["data"] = [{"rowData": [{"values": [_cell_obj(c) for c in row]} for row in g]}]
        sheets.append(s)
    title = r["file_name"] or r["title"]
    return {"spreadsheetId": sid, "title": title, "properties": {"title": title},
            "owners": [r["owner_email"]] if r["owner_email"] else [], "sheets": sheets,
            "spreadsheetUrl": f"https://docs.google.com/spreadsheets/d/{sid}/edit", "driveFileId": r["drive_file_id"] or sid,
            "createdTime": r["created_time"], "modifiedTime": r["modified_time"]}


@tool("gsheets_values_get")
def gsheets_values_get(a):
    r = _sheet(a.get("spreadsheetId"))
    return _value_range(_tabs(r["spreadsheet_id"]), a.get("range"), a.get("majorDimension"))


@tool("gsheets_values_batch_get")
def gsheets_values_batch_get(a):
    rngs = a.get("ranges")
    if rngs is not None and not isinstance(rngs, list):
        raise ToolError({"invalid_fields": ["ranges"], "error": {"code": "invalid_arguments",
                                                                 "message": "invalid arguments for gsheets_values_batch_get"}})
    r = _sheet(a.get("spreadsheetId"))
    tabs = _tabs(r["spreadsheet_id"])
    return {"spreadsheetId": r["spreadsheet_id"], "valueRanges": [_value_range(tabs, x, a.get("majorDimension")) for x in rngs or []]}


@tool("gsheets_search_spreadsheets")
def gsheets_search_spreadsheets(a):
    w = [_vis(), "not coalesce(f.trashed, false)"]
    for word in (a.get("query") or "").split():
        w.append(f"f.name ILIKE {db.lit(_like(word))}")
    size = max(1, min(_int(a.get("pageSize") or a.get("limit"), 25), 200))
    off = _offset(a.get("pageToken"))
    base = f"from gsheets.sheets_spreadsheets s join gdrive.drive_files f on f.id = coalesce(s.drive_file_id, s.spreadsheet_id) where {' and '.join(w)}"
    tot = db.rows(f"select count(*) as n {base}")[0]["n"]
    rows = db.rows("select s.spreadsheet_id, f.name, f.owner_email, " + Z.format("f.modified_time") + " as modified_time, "
                   + Z.format("f.created_time") + f" as created_time, f.id as fid {base} order by f.modified_time desc, f.id offset {off} limit {size}")
    return {"spreadsheets": [{"spreadsheetId": r["spreadsheet_id"], "title": r["name"],
                              "owners": [r["owner_email"]] if r["owner_email"] else [], "modifiedTime": r["modified_time"],
                              "createdTime": r["created_time"], "driveFileId": r["fid"]} for r in rows],
            "totalResults": tot, "nextPageToken": f"offset:{off + size}" if off + size < tot else None}


def _parse_values(values, option):
    out = []
    for row in values or []:
        cells = []
        for v in row:
            if isinstance(v, str) and (option or "").upper() == "USER_ENTERED":
                s = v.strip()
                if re.fullmatch(r"-?\d+", s):
                    v = int(s)
                elif re.fullmatch(r"-?\d*\.\d+", s):
                    v = float(s)
                elif s.upper() in ("TRUE", "FALSE"):
                    v = s.upper() == "TRUE"
            cells.append(v)
        out.append(cells)
    return out


def _write_grid(sid, tab, r0, c0, vals):
    g = [list(row) for row in _grid(tab)]
    for i, row in enumerate(vals):
        rr = r0 - 1 + i
        while len(g) <= rr:
            g.append([])
        for j, v in enumerate(row):
            cc = c0 - 1 + j
            while len(g[rr]) <= cc:
                g[rr].append("")
            g[rr][cc] = v
    rows = max(tab["row_count"] or 0, len(g))
    cols = max([tab["column_count"] or 0] + [len(x) for x in g])
    db.execute(f"update gsheets.sheets_sheets set grid_json = {db.lit(json.dumps(g))}, row_count = {rows}, column_count = {cols} "
               f"where spreadsheet_id = {db.lit(sid)} and sheet_id = {tab['sheet_id']}")
    now = _iso()
    db.execute(f"update gsheets.sheets_spreadsheets set modified_time = {db.lit(now)} where spreadsheet_id = {db.lit(sid)}")
    db.execute(f"update gdrive.drive_files set modified_time = {db.lit(now)} where id = {db.lit(sid)}")


@tool("gsheets_values_update")
def gsheets_values_update(a):
    r = _sheet(a.get("spreadsheetId"))
    sid = r["spreadsheet_id"]
    tabs = _tabs(sid)
    tab, a1, echo = _split_range(a.get("range"), tabs)
    r0, c0 = (1, 1) if not a1 else _bounds(a1)[:2]
    vals = _parse_values(a.get("values"), a.get("valueInputOption"))
    _write_grid(sid, tab, r0, c0, vals)
    ncols = max([len(x) for x in vals] + [0])
    end = f"{_letters(c0 + ncols - 1)}{r0 + len(vals) - 1}" if vals and ncols else f"{_letters(c0)}{r0}"
    return {"spreadsheetId": sid, "updatedRange": f"{tab['title']}!{_letters(c0)}{r0}:{end}", "updatedRows": len(vals),
            "updatedColumns": ncols, "updatedCells": sum(len(x) for x in vals)}


@tool("gsheets_values_append")
def gsheets_values_append(a):
    r = _sheet(a.get("spreadsheetId"))
    sid = r["spreadsheet_id"]
    tabs = _tabs(sid)
    tab, a1, echo = _split_range(a.get("range"), tabs)
    g = _grid(tab)
    last = len(g)
    while last and not any(str(c).strip() for c in g[last - 1] if c is not None):
        last -= 1
    c0 = _bounds(a1)[1] if a1 else 1
    vals = _parse_values(a.get("values"), a.get("valueInputOption"))
    _write_grid(sid, tab, last + 1, c0, vals)
    ncols = max([len(x) for x in vals] + [0])
    rng = f"{tab['title']}!{_letters(c0)}{last + 1}:{_letters(c0 + max(ncols, 1) - 1)}{last + max(len(vals), 1)}"
    return {"spreadsheetId": sid, "tableRange": echo,
            "updates": {"spreadsheetId": sid, "updatedRange": rng, "updatedRows": len(vals), "updatedColumns": ncols,
                        "updatedCells": sum(len(x) for x in vals)}}


# ---------------------------------------------------------------- Slides
def _slides_text(pid, marker=False):
    pages = db.rows(f"select object_id, index, notes from gslides.slides_pages where presentation_id = {db.lit(pid)} order by index, object_id")
    els = db.rows("select page_object_id, text, ordinal, table_json from gslides.slides_page_elements "
                  f"where presentation_id = {db.lit(pid)} order by page_object_id, ordinal nulls last, object_id")
    by = {}
    for e in els:
        by.setdefault(e["page_object_id"], []).append(e)
    chunks = []
    for i, p in enumerate(pages, 1):
        texts = [e["text"].rstrip("\n") for e in by.get(p["object_id"], []) if e.get("text")]
        body = "\n".join(texts)
        chunks.append((f"--- Slide {i} ---\n" if marker else "") + body)
    return ("\n".join(chunks) if marker else "\n\n".join(chunks)) + ("\n" if marker and chunks else "")


def _pres(pid):
    pid = (pid or "").strip()
    rows = db.rows("select p.presentation_id, p.revision_id, p.owner_email, f.name, " + Z.format("f.modified_time") + " as modified_time, "
                   + Z.format("f.created_time") + " as created_time from gslides.slides_presentations p join gdrive.drive_files f "
                   f"on f.id = coalesce(p.drive_file_id, p.presentation_id) where (p.presentation_id = {db.lit(pid)} or f.drive_id = {db.lit(pid)}) "
                   f"and {_vis()} limit 1")
    if not rows:
        raise ToolError({"error": {"code": 404, "message": f"Presentation not found: {pid}", "status": "NOT_FOUND"}})
    return rows[0]


@tool("gslides_get_presentation_text")
def gslides_get_presentation_text(a):
    p = _pres(a.get("presentationId"))
    n = db.rows(f"select count(*) as n from gslides.slides_pages where presentation_id = {db.lit(p['presentation_id'])}")[0]["n"]
    return {"presentationId": p["presentation_id"], "title": p["name"], "revisionId": p["revision_id"], "slideCount": n,
            "text": _slides_text(p["presentation_id"])}


@tool("gslides_search_presentations")
def gslides_search_presentations(a):
    w = [_vis(), "not coalesce(f.trashed, false)"]
    for word in (a.get("query") or "").split():
        w.append(f"f.name ILIKE {db.lit(_like(word))}")
    size = max(1, min(_int(a.get("pageSize") or a.get("limit"), 25), 200))
    rows = db.rows("select p.presentation_id, p.revision_id, f.name, f.owner_email, " + Z.format("f.modified_time") + " as modified_time, "
                   + Z.format("f.created_time") + " as created_time, f.id as fid from gslides.slides_presentations p join gdrive.drive_files f "
                   f"on f.id = coalesce(p.drive_file_id, p.presentation_id) where {' and '.join(w)} order by f.modified_time desc, f.id limit {size + 1}")
    return {"presentations": [{"presentationId": r["presentation_id"], "title": r["name"], "revisionId": r["revision_id"],
                               "owners": [r["owner_email"]] if r["owner_email"] else [], "modifiedTime": r["modified_time"],
                               "createdTime": r["created_time"], "driveFileId": r["fid"]} for r in rows[:size]],
            "totalResults": len(rows[:size]), "nextPageToken": None}


@tool("gslides_get_presentation")
def gslides_get_presentation(a):
    p = _pres(a.get("presentationId"))
    pid = p["presentation_id"]
    pages = db.rows(f"select object_id, index, layout, notes from gslides.slides_pages where presentation_id = {db.lit(pid)} order by index")
    els = db.rows("select page_object_id, object_id, kind, text, placeholder_type from gslides.slides_page_elements "
                  f"where presentation_id = {db.lit(pid)} order by page_object_id, ordinal nulls last, object_id")
    by = {}
    for e in els:
        o = {"objectId": e["object_id"]}
        if e.get("text") is not None:
            o["shape"] = {"shapeType": "TEXT_BOX", "text": {"textElements": [{"textRun": {"content": e["text"]}}]}}
        by.setdefault(e["page_object_id"], []).append(o)
    return {"presentationId": pid, "title": p["name"], "revisionId": p["revision_id"],
            "slides": [{"objectId": s["object_id"], "pageElements": by.get(s["object_id"], [])} for s in pages]}
