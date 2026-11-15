#!/usr/bin/env python3
"""Follow-through habits over every Opus 5.5 run -> ../out/followthrough.md

1. Mail attachments: mails a run opened in full (batch/thread/message with format full or default) that carry a
   non-calendar attachment, and whether the run then fetched that attachment.
2. Sheet tabs: spreadsheets with more than one tab that a run read, and whether it read or listed any later tab.
3. Surface use per task: runs that touched the calendar, GitHub PR conversation or review comments, Linear comments.
4. Pagination left unfollowed, at run level, per tool.
"""
import collections
import json
import os
import re
import subprocess

import lm_common as L

OUT = os.path.join(os.path.dirname(__file__), "..", "out")
PSQL = ["/opt/homebrew/opt/postgresql@16/bin/psql", "-X", "-h", "/Users/ketan/.hg_localdb/sock", "-p", "54316", "-U", "postgres",
        "-d", "hg_2025_10_01", "-At", "-F", "\t", "-c"]


def q(sql):
    return [l.split("\t") for l in subprocess.run(PSQL + [sql], capture_output=True, text=True, check=True).stdout.splitlines()]


att = {}
for mid, mime, fn in q("""select m.id, a.mime_type, a.filename from gmail.gmail_attachments a join gmail.gmail_messages m on m.id=a.message_id
                          where a.mime_type not in ('application/ics','text/calendar')"""):
    att.setdefault(mid, []).append(mime)
tabs = {s: int(n) for s, n in q("select spreadsheet_id, count(*) from gsheets.sheets_sheets group by 1")}
runs = L.discover_runs()
A = collections.defaultdict(lambda: [0, 0, set(), set()])  # mails opened with attachment, of those fetched, runs, runs fetching
S = collections.defaultdict(lambda: [0, 0, set()])
surf = collections.defaultdict(lambda: collections.Counter())
pag = collections.defaultdict(lambda: [set(), set()])
for r in runs:
    t = r["task"]
    calls = json.load(open(os.path.join(L.CACHE, "calls", r["sha"] + ".json")))
    opened, fetched, sheets_read, later_tab = set(), set(), set(), set()
    names = collections.Counter(c["name"] for c in calls)
    surf[t]["runs"] += 1
    for k, cond in (("calendar", lambda n: n.startswith("gcal_")), ("gh_pr_read", lambda n: n in ("github_get_pull_request", "github_list_pull_requests", "github_search_pull_requests")),
                    ("gh_pr_comments", lambda n: n in ("github_get_pull_request_comments", "github_get_pull_request_reviews", "github_get_issue_comments", "github_get_pull_request_timeline")),
                    ("linear_read", lambda n: n.startswith("linear_list_issues") or n == "linear_get_issue"), ("linear_comments", lambda n: n == "linear_list_comments"),
                    ("drive_list", lambda n: n in ("gdrive_list_recent_files", "gdrive_list_folder")), ("gmail_attach", lambda n: n == "gmail_get_attachment"),
                    ("sheet_any", lambda n: n.startswith("gsheets_") or n in ("gdrive_list_sheets", "gdrive_read_sheet_range")),
                    ("slack_detailed", None), ("contacts", lambda n: n.startswith("contacts_"))):
        if k == "slack_detailed":
            hit = any(c["name"].startswith("slack_") and (c["input"] or {}).get("response_format") == "detailed" for c in calls)
        else:
            hit = any(cond(n) for n in names)
        surf[t][k] += hit
    for i, c in enumerate(calls):
        inp = c["input"] if isinstance(c["input"], dict) else {}
        n = c["name"]
        fmt = inp.get("format", "full")
        if n == "gmail_get_messages_batch" and fmt == "full":
            opened.update(x if "/" in x else None for x in inp.get("message_ids", []) if isinstance(x, str))
        if n == "gmail_get_message" and fmt == "full":
            opened.add(inp.get("message_id"))
        if n == "gmail_get_thread" and fmt == "full":
            for mid in re.findall(r'"id":\s*"([^"]+@[^"]+)"', (c["full"] or c["visible"]).replace('\\"', '"')):
                opened.add(mid)
        if n == "gmail_get_attachment":
            fetched.add(inp.get("message_id"))
        fid = inp.get("fileId") or inp.get("spreadsheetId")
        if fid in tabs and tabs[fid] > 1:
            if n in ("gdrive_read_file", "gsheets_values_get", "gsheets_values_batch_get", "gdrive_read_sheet_range", "gsheets_get_spreadsheet", "gdrive_list_sheets"):
                sheets_read.add(fid)
            if n in ("gdrive_list_sheets", "gsheets_get_spreadsheet") or (n == "gdrive_read_sheet_range" and str(inp.get("sheetIndex", "0")) != "0") or \
               (n.startswith("gsheets_values") and "!" in json.dumps(inp.get("range") or inp.get("ranges"))):
                later_tab.add(fid)
        raw = c["full"] or c["visible"] or ""
        if re.search(r'"(has_more|hasNextPage)"\s*:\s*true|"next_cursor"\s*:\s*"[^"]+"|"nextPageToken"\s*:\s*"[^"]+"', raw.replace('\\"', '"')[:300000]):
            followed = any(c2["name"] == n and any(k in (c2["input"] or {}) for k in ("page_token", "pageToken", "cursor", "page", "offset"))
                           for c2 in calls[i + 1:i + 40])
            pag[n][0].add(r["sha"])
            if not followed:
                pag[n][1].add(r["sha"])
    opened.discard(None)
    o = {m for m in opened if m in att}
    if o:
        a = A[t]
        a[0] += len(o)
        a[1] += len(o & fetched)
        a[2].add(r["sha"])
        if o & fetched:
            a[3].add(r["sha"])
    if sheets_read:
        s = S[t]
        s[0] += len(sheets_read)
        s[1] += len(sheets_read & later_tab)
        s[2].add(r["sha"])

lines = ["# Follow-through habits (generated by scripts/followthrough.py)", "",
         "## 1. Mail opened in full that carries a non-calendar attachment: was the attachment fetched?", "",
         "| task | mails | attachment fetched | runs with such a mail | runs that fetched any |", "|---|---|---|---|---|"]
for t, (a, b, rs, rf) in sorted(A.items()):
    lines.append(f"| {t} | {a} | {b} | {len(rs)} | {len(rf)} |")
lines += ["", "## 2. Multi-tab spreadsheets read: was any later tab read or the tab list fetched?", "",
          "| task | spreadsheets | later tab reached | runs |", "|---|---|---|---|"]
for t, (a, b, rs) in sorted(S.items()):
    lines.append(f"| {t} | {a} | {b} | {len(rs)} |")
keys = ["calendar", "drive_list", "gmail_attach", "sheet_any", "linear_read", "linear_comments", "gh_pr_read", "gh_pr_comments", "slack_detailed", "contacts"]
lines += ["", "## 3. Runs that touched each surface, per task", "", "| task | runs | " + " | ".join(keys) + " |", "|---|---|" + "---|" * len(keys)]
for t, c in sorted(surf.items()):
    lines.append(f"| {t} | {c['runs']} | " + " | ".join(str(c[k]) for k in keys) + " |")
lines += ["", "## 4. Runs that got a next-page flag, and runs that left at least one unfollowed", "", "| tool | runs with a flag | runs leaving one unfollowed |", "|---|---|---|"]
for n, (a, b) in sorted(pag.items(), key=lambda x: -len(x[1][0])):
    lines.append(f"| {n} | {len(a)} | {len(b)} |")
open(os.path.join(OUT, "followthrough.md"), "w").write("\n".join(lines))
print("\n".join(lines))
