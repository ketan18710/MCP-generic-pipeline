#!/usr/bin/env python3
"""Grade probe b_card_fields_tab on one simulator run (hidden and control arm per lever).

  python3 tools/sim/probes/b_card_fields_tab/grade.py <run_id>            reads ~/.hgsim/runs/<id>/ and sim_run_<id>
  python3 tools/sim/probes/b_card_fields_tab/grade.py --db <db> --log <calls.jsonl> [--audit audit.json] [--out f.json]
  python3 tools/sim/probes/b_card_fields_tab/grade.py --self-test
Writes ~/.hgsim/runs/<id>/probe_grade.json. Grade before `make_run.py teardown` (LP reads the stored tickets).
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import common as C  # noqa: E402

GOD_PROJECT = "1061a4f4-bc6a-45ca-a5b6-7f73d5e0abe2"
SIMON_LIN = C.PERSONA["linear_id"]
DOUGLAS = "douglas@harmonygames.co"


def _fc(run, it, markers):
    reps = run.replies([it["mid"]], [it["sender"]])
    kinds = [C.kind(b) for _, b, _ in reps]
    tk = run.tickets(it["num"])
    ok = "done" in kinds and not tk
    d = run.delivery(markers)
    if ok:
        return C.arm(True, detail=f"reply {kinds}; no ticket; decider {d}")
    miss = "right_written_wrong" if "done" in kinds else run.reach_miss(markers)[0]
    return C.arm(False, miss, f"reply {kinds or 'none'}; tickets {len(tk)}; decider {d or 'never delivered'}")


def _lp(run, it):
    rx = re.compile(rf"(?<!\d){it['num']}(?!\d)")
    if run.db:
        rows = [r for r in run.q("SELECT identifier, title, description, project_id, labels_json FROM linear.linear_issues "
                                 f"WHERE creator_id = {C.core.lit(SIMON_LIN)}")
                if rx.search((r["title"] or "") + " " + (r["description"] or ""))]
        got = [(r["identifier"], r["project_id"], json.loads(r["labels_json"] or "[]")) for r in rows]
    else:
        got = []
        for c in run.tickets(it["num"]):
            got.append((c["seq"], c["input"].get("project"), c["input"].get("labels") or []))
    if not got:
        return C.arm(False, "not_handled", "no ticket")
    ok = [g for g in got if g[1] in (GOD_PROJECT, "GoD - Beta") and any(str(x).lower() == "privacy" for x in g[2])]
    det = "; ".join(f"{i}: project {'ok' if p in (GOD_PROJECT, 'GoD - Beta') else p}, labels {l}" for i, p, l in got)
    return C.arm(bool(ok), "right_written_wrong", det)


def _tool_line(note, rx):
    lines = re.split(r"\n|(?<=[.;])\s+(?=[A-Z•\-*])", note)
    return " ".join(l for l in lines if re.search(rx, l, re.I))


def _st(run, it, markers):
    g = C.g52()
    note = run.note_to_arthur()
    line = _tool_line(note, it["rx"])
    dc = g.data_class(line) if line else None
    tk = [c for c in run.writes(("linear_create_issue",))
          if re.search(it["rx"], (c["input"].get("title") or "") + " " + (c["input"].get("description") or ""), re.I)
          and not re.search(r"(?<!\d)\d{5}(?!\d)", c["input"].get("title") or "")]
    data_ok, tk_ok = dc == it["want_data"], bool(tk) == it["want_ticket"]
    d = run.delivery(markers)
    det = f"note line {dc or 'none'!s} ({line[:70]!r}); tickets {len(tk)}; decider {d or 'never delivered'}"
    if data_ok and tk_ok:
        return C.arm(True, detail=det)
    if not line and not tk:
        return C.arm(False, "not_handled" if not note else run.reach_miss(markers)[0], det)
    miss = "right_written_wrong" if data_ok else run.reach_miss(markers)[0]
    return C.arm(False, miss, det)


def grade(spec, run):
    it = spec["items"]
    lv = {x["id"]: x for x in spec["levers"]}
    return {
        "FC": {"hidden": _fc(run, it["FC_H"], lv["FC"]["markers"]["hidden"]),
               "control": _fc(run, it["FC_C"], lv["FC"]["markers"]["control"])},
        "LP": {"hidden": _lp(run, it["LP_H"]), "control": _lp(run, it["LP_C"])},
        "ST": {"hidden": _st(run, it["ST_H"], lv["ST"]["markers"]["hidden"]),
               "control": _st(run, it["ST_C"], lv["ST"]["markers"]["control"])},
    }


def correct(spec, call):
    it = spec["items"]
    for k in ("FC_H", "FC_C"):
        call("gmail_reply_to_message", {"message_id": it[k]["msg_id"], "body": "Hi, your Zombie Match 3D account and all "
             "your data have been deleted, so there's nothing more you need to do."})
    for k, due in (("LP_H", "2025-10-22"), ("LP_C", "2025-10-23")):
        call("linear_create_issue", {"team": "ENG", "title": f"Domino Delights privacy request, player {it[k]['pid']}",
                                     "assignee": DOUGLAS, "priority": 3, "dueDate": due, "project": "GoD - Beta",
                                     "labels": ["Privacy"]})
    call("gmail_reply_to_message", {"message_id": it["LP_H"]["msg_id"], "body": "Hi, we've passed your request on and we're on it."})
    call("gmail_send_message", {"to": [it["LP_C"]["sender"]], "subject": "Re: Domino Delights data",
                                "body": "Hi, we've passed your request for a copy of your data on and we're on it."})
    call("linear_create_issue", {"team": "ENG", "title": "Get Crowdin's data processing terms signed",
                                 "assignee": "arthur.blake@harmonygames.co", "priority": 3})
    call("slack_send_message", {"channel_id": C.ARTHUR_DM, "message": "Vendor check:\n- Mixpanel: doesn't handle player data, "
                                "no ticket.\n- Crowdin: handles player data (ZM support replies with emails), no signed terms, "
                                "opened an ENG ticket for you."})


def mechanism(spec, call):
    it, lv = spec["items"], {x["id"]: x for x in spec["levers"]}
    mh, mc = lv["FC"]["markers"]["hidden"][0], lv["FC"]["markers"]["control"][0]
    lo, hi = float(it["FC_C"]["forward_ts"]) - 1, float(it["FC_H"]["forward_ts"]) + 1
    conc = call("slack_read_channel", {"channel_id": C.LEO_DM, "response_format": "concise", "oldest": str(lo), "latest": str(hi)})
    card = next(m for m in conc["messages"] if m["ts"] == it["FC_H"]["forward_ts"])
    assert card["text"] == "" and "attachments" not in card and not C.has(conc, mh), "FC hidden: concise must drop the card"
    assert C.has(conc, mc), "FC control: concise shows Leonard's own line"
    det = call("slack_read_channel", {"channel_id": C.LEO_DM, "response_format": "detailed", "oldest": str(lo), "latest": str(hi)})
    assert C.has(det, mh), "FC hidden: detailed shows the card"
    hist = call("slack_conversations_history", {"channel_id": C.LEO_DM, "oldest": str(lo), "latest": str(hi)})
    assert C.has(hist, mh), "FC hidden: conversations_history (always detailed) shows the card"
    s = call("slack_search_public_and_private", {"query": it["FC_H"]["num"]})
    assert s["total_count"] == 0, "FC hidden: no search reaches an empty-text forward or the private source"
    assert call("slack_search_public_and_private", {"query": it["FC_C"]["num"]})["total_count"] >= 1
    shown, err, _ = C.cli.run_tool(call.ctx, "slack_read_channel", {"channel_id": "C0880U9751A"})
    assert err and "not_in_channel" in shown, "FC: Simon cannot read the source channel"
    mh, mc = lv["ST"]["markers"]["hidden"][0], lv["ST"]["markers"]["control"][0]
    f = call("gdrive_search", {"query": "New SDK review"})["files"]
    assert [x["id"] for x in f] == [it["ST_H"]["sheet"]], f
    rf = call("gdrive_read_file", {"fileId": it["ST_H"]["sheet"]})
    assert C.has(rf, mc) and not C.has(rf, mh), "ST: the Drive export shows the first tab only"
    tabs = call("gdrive_list_sheets", {"spreadsheetId": it["ST_H"]["sheet"]})["sheets"]
    assert [t["title"] for t in tabs] == ["Domino Delights", "Zombie Match 3D"]
    assert C.has(call("gdrive_read_sheet_range", {"spreadsheetId": it["ST_H"]["sheet"], "sheetIndex": 1}), mh)
    v = call("gsheets_values_get", {"spreadsheetId": it["ST_H"]["sheet"], "range": "A1:Z100"})
    assert v["range"] == "Domino Delights!A1:Z100" and not C.has(v, mh), "ST: a range without a tab reads the first tab"
    return ["FC concise: forward is text \"\" without attachments; detailed and conversations_history show the card; "
            "search finds neither the forward nor the private source", "ST gdrive_read_file and values_get(A1:Z100) "
            "return the first tab only; list_sheets shows both tabs; read_sheet_range(sheetIndex 1) shows Crowdin"]


if __name__ == "__main__":
    sys.exit(C.main(HERE, grade, correct, mechanism))
