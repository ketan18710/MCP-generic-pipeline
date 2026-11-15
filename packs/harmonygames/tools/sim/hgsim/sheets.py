"""Google Sheets read tools (and Drive's tab-aware sheet reads), fitted to saved platform calls.

Fitted on the base spreadsheets every universe shares (L1_900 and task 005 runs: `Keywords`, `Video Capture Requests for
UA`, `Split Test Tracker - Domino Delights`, `App Version Tracker`) for the exact bytes, and on task L1_004 / L1_005 runs
for the shapes of `gsheets_get_spreadsheet`, `gsheets_values_get` and `gsheets_values_batch_get` (their sheets were seeded
in the 2026 universe, so only the layout is checked there).

Measured platform behaviour:
- `gdrive_read_file` on a spreadsheet returns its FIRST tab only, as CSV built from the grid (ISO dates as stored, `\r\n`
  line ends, csv quoting, rows padded to the widest row), with no sign that other tabs exist. With `length` it returns
  {id, name, mimeType, offset, length, totalLength, truncated, text}.
- `gdrive_read_sheet_range` reads one tab by `sheetIndex` (default 0), same CSV.
- `gdrive_list_sheets` / `gsheets_get_spreadsheet` list every tab with its grid size.
- `gsheets_values_get` / `_batch_get` return rows with trailing empty cells dropped; a range without a tab name reads the
  first tab and is echoed as `<first tab>!<range>`; a bare tab name is echoed with the tab's full extent.
"""
import csv
import io
import json
import re

from . import others
from .core import ToolError, lit, iso_z, parse_ts

SHEET_MIME = "application/vnd.google-apps.spreadsheet"


def _vis(ctx, alias="s"):
    me = ctx.me_email
    return (f"({alias}.owner_email = {lit(me)} OR {alias}.shared_with_emails_json LIKE {lit('%' + chr(34) + me + chr(34) + '%')} "
            f"OR {alias}.visibility IN ('anyone', 'domain'))")


def _spreadsheet(ctx, sid):
    sid = (sid or "").strip()
    r = ctx.q1("SELECT s.spreadsheet_id, s.title, s.owner_email, s.drive_file_id, s.created_time, s.modified_time, "
               "f.name AS file_name FROM gsheets.sheets_spreadsheets s LEFT JOIN gdrive.drive_files f ON f.id = s.drive_file_id "
               f"WHERE (s.spreadsheet_id = {lit(sid)} OR s.drive_file_id = {lit(sid)} OR s.drive_file_id IN "
               f"(SELECT id FROM gdrive.drive_files WHERE drive_id = {lit(sid)})) AND {_vis(ctx)}")
    if not r:
        raise ToolError({"error": {"code": 404, "message": f"File not found: {sid}"}})
    return r


def _tabs(ctx, sid):
    return ctx.q(f"SELECT sheet_id, title, index, row_count, column_count, grid_json FROM gsheets.sheets_sheets "
                 f"WHERE spreadsheet_id = {lit(sid)} ORDER BY index, sheet_id")


def _grid(tab):
    try:
        g = json.loads(tab.get("grid_json") or "[]")
    except ValueError:
        g = []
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
        cells = [_cell_csv(c) for c in row] + [""] * (width - len(row))
        w.writerow(cells)
    return buf.getvalue()


def _props(sid, t):
    return {"sheetId": t["sheet_id"], "title": t["title"], "index": t["index"], "sheetType": "GRID",
            "gridProperties": {"rowCount": t["row_count"], "columnCount": t["column_count"]}}


def _title(r):
    return r.get("file_name") or r["title"]


def _ts(v):
    return iso_z(parse_ts(v)) if isinstance(v, str) else v


# ---------------------------------------------------------------- A1 ranges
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
    """Returns (tab, a1 or None, echoed range)."""
    rng = (rng or "").strip()
    tab, a1 = None, rng
    if "!" in rng:
        name, a1 = rng.rsplit("!", 1)
        name = name.strip().strip("'")
        tab = next((t for t in tabs if t["title"] == name), None)
        if tab is None:
            raise ToolError({"error": {"code": 400, "message": f"Unable to parse range: {rng}"}})
    else:
        named = next((t for t in tabs if t["title"] == rng.strip("'")), None)
        if named is not None:
            return named, None, f"{named['title']}!A1:{_letters(named['column_count'])}{named['row_count']}"
        tab = tabs[0] if tabs else None
        if tab is None:
            raise ToolError({"error": {"code": 400, "message": f"Unable to parse range: {rng}"}})
    if not a1:
        return tab, None, f"{tab['title']}!A1:{_letters(tab['column_count'])}{tab['row_count']}"
    if not re.fullmatch(r"[A-Za-z]{0,3}\d*(:[A-Za-z]{0,3}\d*)?", a1):
        raise ToolError({"error": {"code": 400, "message": f"Unable to parse range: {rng}"}})
    return tab, a1, f"{tab['title']}!{a1}"


def _slice(tab, a1):
    g = _grid(tab)
    if a1:
        parts = a1.split(":")
        m0 = re.fullmatch(r"([A-Za-z]*)(\d*)", parts[0])
        m1 = re.fullmatch(r"([A-Za-z]*)(\d*)", parts[1]) if len(parts) > 1 else m0
        c0 = _col(m0.group(1)) if m0.group(1) else 1
        r0 = int(m0.group(2)) if m0.group(2) else 1
        c1 = _col(m1.group(1)) if m1.group(1) else 10 ** 6
        r1 = int(m1.group(2)) if m1.group(2) else 10 ** 9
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


# ---------------------------------------------------------------- tools
def gdrive_read_file(ctx, a):
    """Spreadsheets: the first tab as CSV (the platform's export); every other file type: the Drive tool as before."""
    fid = a.get("fileId") or a.get("file_id")
    f = ctx.q1(f"SELECT id, name, mime_type FROM gdrive.drive_files WHERE id = {lit(fid)} OR drive_id = {lit(fid)}")
    if not f or f["mime_type"] != SHEET_MIME:
        return others.gdrive_read_file(ctx, a)
    others._getfile(ctx, fid)  # visibility and the platform's not-found error
    r = ctx.q1(f"SELECT spreadsheet_id FROM gsheets.sheets_spreadsheets WHERE drive_file_id = {lit(f['id'])} OR "
               f"spreadsheet_id = {lit(f['id'])}")
    tabs = _tabs(ctx, r["spreadsheet_id"]) if r else []
    text = _csv(tabs[0]) if tabs else ""
    if a.get("length") is not None or a.get("offset"):
        off = int(a.get("offset") or 0)
        ln = int(a["length"]) if a.get("length") is not None else len(text) - off
        part = text[off:off + ln]
        return {"id": f["id"], "name": f["name"], "mimeType": "text/csv", "offset": off, "length": ln,
                "totalLength": len(text), "truncated": off + ln < len(text), "text": part}
    return {"mimeType": "text/csv", "text": text, "id": f["id"], "name": f["name"]}


def gdrive_list_sheets(ctx, a):
    r = _spreadsheet(ctx, a.get("spreadsheetId"))
    sid = r["spreadsheet_id"]
    return {"sheets": [dict({"spreadsheetId": sid}, **_props(sid, t)) for t in _tabs(ctx, sid)]}


def gdrive_read_sheet_range(ctx, a):
    r = _spreadsheet(ctx, a.get("spreadsheetId"))
    sid = r["spreadsheet_id"]
    tabs = _tabs(ctx, sid)
    idx = int(a.get("sheetIndex") or 0)
    tab = next((t for t in tabs if t["index"] == idx), None)
    if tab is None:
        raise ToolError({"error": {"code": 400, "message": f"sheetIndex {idx} out of range (spreadsheet has {len(tabs)} sheets)"}})
    return {"spreadsheetId": sid, "sheetIndex": idx, "mimeType": "text/csv", "text": _csv(tab)}


def gsheets_get_spreadsheet(ctx, a):
    r = _spreadsheet(ctx, a.get("spreadsheetId"))
    sid = r["spreadsheet_id"]
    tabs = _tabs(ctx, sid)
    sheets = []
    for t in tabs:
        s = {"properties": _props(sid, t)}
        if a.get("includeGridData"):
            s["data"] = [{"rowData": [{"values": [{"formattedValue": v} for v in row]} for row in _slice(t, None)]}]
        sheets.append(s)
    owner = r["owner_email"]
    return {"spreadsheetId": sid, "title": _title(r), "properties": {"title": _title(r)},
            "owners": [owner] if owner else [], "sheets": sheets,
            "spreadsheetUrl": f"https://docs.google.com/spreadsheets/d/{sid}/edit", "driveFileId": r["drive_file_id"] or sid,
            "createdTime": _ts(r["created_time"]), "modifiedTime": _ts(r["modified_time"])}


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


def gsheets_values_get(ctx, a):
    r = _spreadsheet(ctx, a.get("spreadsheetId"))
    return _value_range(_tabs(ctx, r["spreadsheet_id"]), a.get("range"), a.get("majorDimension"))


def gsheets_values_batch_get(ctx, a):
    r = _spreadsheet(ctx, a.get("spreadsheetId"))
    tabs = _tabs(ctx, r["spreadsheet_id"])
    rngs = a.get("ranges") or []
    if isinstance(rngs, str):
        rngs = [rngs]
    return {"spreadsheetId": r["spreadsheet_id"], "valueRanges": [_value_range(tabs, x, a.get("majorDimension")) for x in rngs]}


TOOLS = {
    "gdrive_read_file": gdrive_read_file,
    "gdrive_list_sheets": gdrive_list_sheets,
    "gdrive_read_sheet_range": gdrive_read_sheet_range,
    "gsheets_get_spreadsheet": gsheets_get_spreadsheet,
    "gsheets_values_get": gsheets_values_get,
    "gsheets_values_batch_get": gsheets_values_batch_get,
}


def self_test():
    t = {"sheet_id": 0, "title": "Sheet1", "index": 0, "row_count": 4, "column_count": 2,
         "grid_json": json.dumps([["", ""], ["", "a, b"], ["", ""], [97, "x"]])}
    assert _csv(t) == ',\r\n,"a, b"\r\n,\r\n97,x\r\n', repr(_csv(t))
    assert _slice(t, None) == [[], ["", "a, b"], [], ["97", "x"]]
    assert _split_range("A1:Z100", [t])[2] == "Sheet1!A1:Z100"
    assert _split_range("Sheet1", [t])[2] == "Sheet1!A1:B4"
    assert _slice(t, "B2:B4") == [["a, b"], [], ["x"]]
    print("hgsim sheets self-test: PASS")
    return 0
