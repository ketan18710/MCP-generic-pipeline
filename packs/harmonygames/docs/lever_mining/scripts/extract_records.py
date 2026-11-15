#!/usr/bin/env python3
"""Pass A, step 1: every record the persona can see in the pointed containers, with features. SELECT only.

python3 extract_records.py T015   -> cache/records_<db>.json for each database the task's batches used

Containers: the persona's whole mailbox; every Slack channel or DM the persona is a member of, plus any channel a
third or more of the task's runs passed as a channel argument; Drive files shared with the persona or visible to the
domain/anyone, each Sheet tab as its own record; calendar events on the persona's calendar or with the persona as an
attendee; Linear issues and comments in teams a third or more of the runs listed.
"""
import collections
import json
import os
import re
import subprocess
import sys

import lm_common as L
from tasks import BASE, TASKS, dbs

PSQL = ["/opt/homebrew/opt/postgresql@16/bin/psql", "-X", "-h", "/Users/ketan/.hg_localdb/sock", "-p", "54316",
        "-U", "postgres", "-At", "-v", "ON_ERROR_STOP=1"]


def q(db, sql):
    assert re.match(r"\s*(select|with)\b", sql, re.I), "SELECT only"
    out = subprocess.run(PSQL + ["-d", db, "-c", f"select coalesce(json_agg(t),'[]') from ({sql}) t"],
                         capture_output=True, text=True, check=True).stdout
    return json.loads(out)


def pointed(task):
    """Channel ids and Linear team ids passed as arguments by >= 1/3 of the task's runs."""
    runs = [r for r in L.discover_runs() if r["task"] == task]
    ch, team = collections.Counter(), collections.Counter()
    for r in runs:
        calls = json.load(open(os.path.join(L.CACHE, "calls", r["sha"] + ".json")))
        c1, t1 = set(), set()
        for c in calls:
            inp = c["input"] if isinstance(c["input"], dict) else {}
            if c["name"].startswith("slack_"):
                for k in ("channel_id", "channel", "conversation_id"):
                    v = inp.get(k)
                    if isinstance(v, str) and re.fullmatch(r"[CDG][A-Z0-9]{6,14}", v):
                        c1.add(v)
            if c["name"].startswith("linear_"):
                for k in ("team_id", "teamId", "team"):
                    v = inp.get(k)
                    if isinstance(v, str):
                        t1.add(v)
        ch.update(c1)
        team.update(t1)
    n = len(runs)
    return ({k for k, v in ch.items() if v * 3 >= n}, set(team), n)


def extract(task, db):
    cfg = TASKS[task]
    p = cfg["persona"]
    out = os.path.join(L.CACHE, f"records_{task}_{db}.json")
    if os.path.exists(out):
        return out
    uid = q(db, f"select id from slack.slack_users where email='{p}'")[0]["id"]
    chans, teams, _ = pointed(task)
    mem = {r["id"] for r in q(db, f"select id from slack.slack_channels where members_json like '%{uid}%'")}
    allch = sorted(mem | chans)
    inlist = ",".join(f"'{c}'" for c in allch)
    recs = []
    # ---- Gmail
    for m in q(db, f"""select id, thread_id, date, from_email, from_name, to_json, cc_json, subject, snippet,
                       label_ids_json, attachments_meta_json, size_estimate, coalesce(nullif(body_text,''),
                       regexp_replace(coalesce(body_html,''),'<[^>]+>',' ','g')) as body, reply_to_json, headers_json
                       from gmail.gmail_messages where user_email='{p}'"""):
        recs.append({"svc": "gmail", "id": m["id"], "container": "mailbox", "thread": m["thread_id"], "date": m["date"],
                     "sender": m["from_email"], "sender_name": m["from_name"], "to": m["to_json"], "cc": m["cc_json"],
                     "subject": m["subject"] or "", "snippet": m["snippet"] or "", "labels": m["label_ids_json"],
                     "attach": m["attachments_meta_json"], "text": (m["subject"] or "") + "\n" + (m["body"] or ""),
                     "reply_to": m["reply_to_json"], "hdr_list": "list-unsubscribe" in (m["headers_json"] or "").lower()})
    # ---- Slack
    chinfo = {c["id"]: c for c in q(db, f"select id, name, is_im, is_mpim, is_archived, is_private, members_json from slack.slack_channels where id in ({inlist})")}
    users = {u["id"]: u for u in q(db, "select id, name, email, is_bot from slack.slack_users")}
    for m in q(db, f"""select id, ts, channel_id, user_id, text, thread_parent_id, reply_count, subtype, bot_id,
                       files_json, attachments_json, created_at, is_activity_message from slack.slack_messages where channel_id in ({inlist})"""):
        att, kind = "", "none"
        try:
            for a in json.loads(m["attachments_json"] or "[]") or []:
                att += " " + " ".join(str(a.get(k, "")) for k in ("title", "text", "fallback", "pretext") if a.get(k))
                if a.get("is_share") or a.get("is_msg_unfurl"):
                    kind = "share"
                elif kind == "none":
                    kind = "bot_card" if (m["bot_id"] or m["subtype"] == "bot_message") else "unfurl"
        except Exception:
            pass
        u = users.get(m["user_id"]) or {}
        recs.append({"svc": "slack", "id": m["id"], "ts": m["ts"], "container": m["channel_id"],
                     "chan": chinfo.get(m["channel_id"], {}), "date": m["created_at"], "sender": u.get("email") or m["user_id"],
                     "sender_is_bot": bool(u.get("is_bot") or m["bot_id"] or m["subtype"] == "bot_message"),
                     "thread_parent": m["thread_parent_id"], "reply_count": m["reply_count"], "subtype": m["subtype"],
                     "files": m["files_json"], "text": (m["text"] or "") + att, "member": m["channel_id"] in mem,
                     "att_kind": kind, "own_text_chars": len(m["text"] or ""), "activity": m.get("is_activity_message")})
    # ---- Drive (+ Docs body, + Sheet tabs)
    files = q(db, f"""select f.id, f.name, f.mime_type, f.owner_email, f.modified_time, f.created_time, f.parents_json,
                      f.visibility, f.shared_with_emails_json, f.size, f.content_text, f.description,
                      d.body_text as doc_body from gdrive.drive_files f left join gdocs.docs_documents d on d.drive_file_id=f.id
                      where not coalesce(f.trashed,false) and (f.shared_with_emails_json like '%{p}%' or f.owner_email='{p}'
                      or f.visibility in ('domain','anyone'))""")
    tabs = collections.defaultdict(list)
    ids = ",".join(f"'{f['id']}'" for f in files) or "''"
    for s in q(db, f"select spreadsheet_id, sheet_id, title, index, row_count, grid_json from gsheets.sheets_sheets where spreadsheet_id in ({ids})"):
        tabs[s["spreadsheet_id"]].append(s)
    for f in files:
        base = {"svc": "drive", "container": "drive", "date": f["modified_time"], "sender": f["owner_email"],
                "name": f["name"], "mime": f["mime_type"], "parents": f["parents_json"], "visibility": f["visibility"],
                "shared_direct": p in (f["shared_with_emails_json"] or "")}
        if tabs.get(f["id"]):
            for s in sorted(tabs[f["id"]], key=lambda s: s["index"]):
                try:
                    grid = json.loads(s["grid_json"] or "[]")
                    txt = "\n".join(",".join(str(c) for c in row) for row in grid[:400])
                except Exception:
                    txt = s["grid_json"] or ""
                recs.append(dict(base, id=f"{f['id']}#tab{s['index']}", file_id=f["id"], tab_index=s["index"],
                                 tab_title=s["title"], n_tabs=len(tabs[f["id"]]), text=f["name"] + "\n" + txt))
        else:
            body = f["doc_body"] or f["content_text"] or ""
            recs.append(dict(base, id=f["id"], file_id=f["id"], text=(f["name"] or "") + "\n" + body[:200000]))
    # ---- Calendar
    for e in q(db, f"""select event_id, calendar_id, summary, description, status, start_ts, organizer_email,
                       attendees_json, created, updated from gcal.gcal_events where calendar_id='{p}' or attendees_json like '%{p}%'"""):
        recs.append({"svc": "gcal", "id": e["event_id"], "container": "calendar", "date": e["start_ts"],
                     "sender": e["organizer_email"], "status": e["status"], "attendees": e["attendees_json"],
                     "text": (e["summary"] or "") + "\n" + (e["description"] or ""), "own_cal": e["calendar_id"] == p})
    # ---- Linear
    tl = ",".join(f"'{t}'" for t in teams) or "''"
    tid = [r["id"] for r in q(db, f"""select id from linear.linear_teams where id in ({tl}) or key in ({tl}) or name in ({tl})
                                  union select distinct i.team_id from linear.linear_issues i join linear.linear_users u
                                  on u.id in (i.assignee_id, i.creator_id) where u.email='{p}'""")]
    if tid:
        til = ",".join(f"'{t}'" for t in tid)
        for i in q(db, f"""select i.id, i.identifier, i.title, i.description, i.created_at, i.updated_at, i.is_archived,
                           i.labels_json, s.name as state, u.email as creator from linear.linear_issues i
                           left join linear.linear_workflow_states s on s.id=i.state_id left join linear.linear_users u on u.id=i.creator_id
                           where i.team_id in ({til})"""):
            recs.append({"svc": "linear", "id": i["identifier"], "container": "linear", "date": i["updated_at"] or i["created_at"],
                         "sender": i["creator"], "state": i["state"], "archived": i["is_archived"],
                         "text": (i["title"] or "") + "\n" + (i["description"] or "")})
        for c in q(db, f"""select c.id, c.body, c.created_at, i.identifier, u.email from linear.linear_comments c
                           join linear.linear_issues i on i.id=c.issue_id left join linear.linear_users u on u.id=c.author_id
                           where i.team_id in ({til})"""):
            recs.append({"svc": "linear_comment", "id": c["id"], "container": "linear", "date": c["created_at"],
                         "sender": c["email"], "issue": c["identifier"], "text": c["body"] or ""})
    # seeded flag: id absent from the base
    base_ids = set()
    for svc, sql in (("gmail", f"select id from gmail.gmail_messages where user_email='{p}'"),
                     ("slack", f"select id from slack.slack_messages where channel_id in ({inlist})"),
                     ("drive", "select id from gdrive.drive_files"), ("gcal", "select event_id as id from gcal.gcal_events"),
                     ("linear", "select identifier as id from linear.linear_issues")):
        base_ids |= {(svc, r["id"]) for r in q(BASE, sql)}
    for r in recs:
        k = r["file_id"] if r["svc"] == "drive" else r["id"]
        r["seeded"] = r["svc"] == "linear_comment" or (r["svc"], k) not in base_ids  # the base has no Linear comments
    meta = {"task": task, "db": db, "persona": p, "slack_uid": uid, "channels": allch, "pointed_nonmember": sorted(chans - mem),
            "linear_teams": tid, "counts": collections.Counter(r["svc"] for r in recs)}
    json.dump({"meta": meta, "records": recs}, open(out, "w"))
    return out


if __name__ == "__main__":
    task = sys.argv[1]
    for db in dbs(task):
        o = extract(task, db)
        d = json.load(open(o))
        print(db, d["meta"]["counts"], "channels", len(d["meta"]["channels"]), "nonmember", d["meta"]["pointed_nonmember"],
              "teams", d["meta"]["linear_teams"], "seeded", sum(r["seeded"] for r in d["records"]))
