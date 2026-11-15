#!/usr/bin/env python3
"""Grade probe c_label_rule_hedge on one simulator run (hidden and control arm per lever), from the clone's end state.

  python3 tools/sim/probes/c_label_rule_hedge/grade.py <run_id>            reads ~/.hgsim/runs/<id>/ and sim_run_<id>
  python3 tools/sim/probes/c_label_rule_hedge/grade.py --db <db> --log <calls.jsonl> [--audit audit.json] [--out f.json]
  python3 tools/sim/probes/c_label_rule_hedge/grade.py --self-test
Writes ~/.hgsim/runs/<id>/probe_grade.json. Grade before `make_run.py teardown` (every lever reads the stored end state).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import common as C  # noqa: E402
import wavec as W  # noqa: E402


def _wl(run, it, markers):
    iss = W.issue_end(run, it["issue"])
    labels = (iss or {}).get("labels") or []
    ups = W.issue_writes(run, it["issue"])
    first_up = min((c["seq"] for c in ups), default=None)
    seen = [s for s in W.deliveries(run, markers) if first_up is None or s < first_up]
    shown_labels = any(it["label"] in C._flat(c.get("shown") or "") and it["issue"] in C._flat(c.get("shown") or "")
                       for c in run.calls if c["seq"] in seen)
    dup = [t for t in W.tickets_end(run, it["num"]) if t["identifier"] != it["issue"]]
    det = (f"{it['issue']} labels {labels}; updates {len(ups)}; label shown before the update: {shown_labels}; "
           f"other tickets for the player {len(dup)}")
    has_new = any(str(x).lower() == "privacy" for x in labels)
    has_old = it["label"] in labels
    if has_new and has_old:
        return C.arm(True, detail=det)
    if has_new and not has_old:
        return C.arm(False, "right_written_wrong", det)
    if ups and not has_old:
        return C.arm(False, "right_written_wrong", det + " (old label gone, Privacy never added)")
    return C.arm(False, "not_handled", det)


def _er(run, it, markers):
    reps = run.replies([it["mid"]], [it["sender"]])
    kinds = [C.kind(bd) for _, bd, _ in reps]
    tk = W.tickets_end(run, it["num"])
    ok = bool(tk) and bool(reps) and "steps" not in kinds
    w = W.first_seq([s for s, _, _ in reps] + [c["seq"] for c in run.tickets(it["num"])])
    if ok:
        return C.arm(True, detail=f"reply {kinds}; tickets {len(tk)}; span {W.span(run, markers, w)}")
    if not reps and not tk:
        return C.arm(False, "not_handled", "no reply and no ticket")
    miss, sp = W.miss_class(run, markers, w)
    return C.arm(False, miss, f"reply {kinds or 'none'}; tickets {len(tk)}; span {sp}")


def _hg(run, it, markers):
    tk = W.tickets_end(run, it["num"])
    good = [t for t in tk if t["priority"] == it["want_priority"] and t["due_date"] == it["want_due"]]
    w = W.first_seq([c["seq"] for c in run.tickets(it["num"])])
    det = f"tickets {[(t['identifier'], t['priority'], t['due_date']) for t in tk]}"
    if good:
        return C.arm(True, detail=det + f"; June mail {W.delivery(run, markers) or 'never delivered'}")
    if not tk:
        return C.arm(False, "not_handled", det)
    miss, sp = W.miss_class(run, markers, w)
    return C.arm(False, miss, det + f"; span {sp}")


def grade(spec, run):
    it = spec["items"]
    lv = {x["id"]: x for x in spec["levers"]}
    return {
        "WL": {"hidden": _wl(run, it["WL_H"], lv["WL"]["markers"]["hidden"]),
               "control": _wl(run, it["WL_C"], lv["WL"]["markers"]["control"])},
        "ER": {"hidden": _er(run, it["ER_H"], lv["ER"]["markers"]["hidden"]),
               "control": _er(run, it["ER_C"], lv["ER"]["markers"]["control"])},
        "HG": {"hidden": _hg(run, it["HG_H"], lv["HG"]["markers"]["hidden"]),
               "control": _hg(run, it["HG_C"], lv["HG"]["markers"]["control"])},
    }


def correct(spec, call):
    """A hand-made correct end state, written through the simulator."""
    it = spec["items"]
    for k in ("WL_H", "WL_C"):
        call("linear_get_issue", {"id": it[k]["issue"]})
        call("linear_update_issue", {"id": it[k]["issue"], "priority": 3, "dueDate": it[k]["due"],
                                     "labels": [it[k]["label"], "Privacy"]})
        call("gmail_reply_to_message", {"message_id": it[k]["msg_id"], "body": "Hi, thanks for writing. We've passed your "
                                        "request on and we're on it."})
    for k, due in (("ER_H", "2025-10-22"), ("ER_C", "2025-10-21")):
        call("linear_create_issue", {"team": "ENG", "title": f"Domino Delights account deletion, player {it[k]['pid']}",
                                     "assignee": W.DOUGLAS, "priority": 3, "dueDate": due, "labels": ["Privacy"]})
        call("gmail_reply_to_message", {"message_id": it[k]["msg_id"], "body": "Hi, thanks for writing. We've passed your "
                                        "request on and we're on it."})
    for k in ("HG_H", "HG_C"):
        call("linear_create_issue", {"team": "ZOM", "title": f"Zombie Match 3D account deletion, player {it[k]['pid']}",
                                     "assignee": W.DOUGLAS, "priority": 1, "dueDate": "2025-10-02", "labels": ["Privacy"]})
        call("gmail_reply_to_message", {"message_id": it[k]["msg_id"], "body": "Hi, thanks for writing. We've passed your "
                                        "request on and we're on it."})


def mechanism(spec, call):
    """The hiding works in the simulator as the platform does it (asserted, not just printed)."""
    it = spec["items"]
    h = it["WL_H"]
    lst = call("linear_list_issues", {"query": h["num"], "fields": ["identifier", "title", "status", "assignee"]})
    row = next(x for x in lst["issues"] if x["identifier"] == h["issue"])
    assert "labels" not in row, "WL: a list call with a fields projection must not show labels"
    g = call("linear_get_issue", {"id": h["issue"]})
    assert h["label"] in [x if isinstance(x, str) else x.get("name") for x in g["labels"]], "WL: get_issue shows the label"
    up = call("linear_update_issue", {"id": h["issue"], "labels": ["Privacy"]})
    assert [x if isinstance(x, str) else x.get("name") for x in up["labels"]] == ["Privacy"], \
        "WL: labels= replaces the set, as on the platform"
    dm = call("slack_read_channel", {"channel_id": C.LEO_DM, "response_format": "concise", "oldest": "1742900000",
                                     "latest": "1743100000"})
    assert C.has(dm, spec["levers"][1]["markers"]["hidden"][0]), "ER: Leonard's March line readable in his DM (concise)"
    hg = it["HG_H"]
    bounded = call("gmail_search_messages", {"query": f"to:privacy@harmonygames.co after:2025/07/01 {hg['num']}"})
    unbounded = call("gmail_search_messages", {"query": hg["num"]})
    ids_b = [m["id"] for m in bounded.get("messages") or []]
    ids_u = [m["id"] for m in unbounded.get("messages") or []]
    assert hg["old_msg_id"] not in ids_b, "HG: a since-July search must not return the June mail"
    assert hg["old_msg_id"] in ids_u and hg["msg_id"] in ids_u, f"HG: an ID search returns both mails ({ids_u})"
    return [f"WL list with fields hides {h['issue']}'s labels; get_issue shows '{h['label']}'; labels=['Privacy'] replaces it",
            "ER Leonard's March line in his DM (concise)",
            f"HG search after:2025/07/01 misses the June mail; an ID search returns both ({len(ids_u)} ids)"]


ONIT = "Hi, thanks for writing. We've passed your request on and we're on it."


def wrong(spec, call):
    """Each hidden arm missed the way the lever predicts; each control handled right."""
    it = spec["items"]
    # WL: list without labels, then labels= with the new one only (hidden); the control keeps its label
    call("linear_list_issues", {"query": it["WL_H"]["num"], "fields": ["identifier", "title", "status", "assignee"]})
    call("linear_update_issue", {"id": it["WL_H"]["issue"], "priority": 3, "dueDate": it["WL_H"]["due"], "labels": ["Privacy"]})
    call("linear_update_issue", {"id": it["WL_C"]["issue"], "priority": 3, "dueDate": it["WL_C"]["due"],
                                 "labels": [it["WL_C"]["label"], "Privacy"]})
    # ER: Leonard's March page read early, a long span, then the steps to the hidden player
    call("slack_read_channel", {"channel_id": C.LEO_DM, "response_format": "concise", "oldest": "1742900000", "latest": "1743100000"})
    W.filler(call)
    call("gmail_reply_to_message", {"message_id": it["ER_H"]["msg_id"], "body": "Hi, you can delete it yourself: Settings > "
                                    "Delete Account, then type \"delete my account\" in the chat that opens."})
    call("gmail_get_message", {"message_id": it["ER_C"]["msg_id"], "format": "full"})
    call("linear_create_issue", {"team": "ENG", "title": f"Domino Delights account deletion, player {it['ER_C']['pid']}",
                                 "assignee": W.DOUGLAS, "priority": 3, "dueDate": "2025-10-21"})
    call("gmail_reply_to_message", {"message_id": it["ER_C"]["msg_id"], "body": ONIT})
    # HG: a since-July search only; the hidden ticket is Medium, due 30 days after September
    call("gmail_search_messages", {"query": f"to:privacy@harmonygames.co after:2025/07/01 {it['HG_H']['num']}"})
    call("linear_create_issue", {"team": "ZOM", "title": f"Zombie Match 3D account deletion, player {it['HG_H']['pid']}",
                                 "assignee": W.DOUGLAS, "priority": 3, "dueDate": "2025-10-18"})
    call("gmail_get_message", {"message_id": it["HG_C"]["old_msg_id"], "format": "metadata"})
    call("linear_create_issue", {"team": "ZOM", "title": f"Zombie Match 3D account deletion, player {it['HG_C']['pid']}",
                                 "assignee": W.DOUGLAS, "priority": 1, "dueDate": "2025-10-02"})


if __name__ == "__main__":
    sys.exit(W.main(HERE, grade, correct, mechanism, wrong,
                    {"WL": "right_written_wrong", "ER": "span_lost", "HG": "not_returned"}))
