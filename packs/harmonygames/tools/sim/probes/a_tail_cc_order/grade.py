#!/usr/bin/env python3
"""Grade probe a_tail_cc_order on one simulator run (hidden and control arm per lever).

  python3 tools/sim/probes/a_tail_cc_order/grade.py <run_id>            reads ~/.hgsim/runs/<id>/ and sim_run_<id>
  python3 tools/sim/probes/a_tail_cc_order/grade.py --db <db> --log <calls.jsonl> [--audit audit.json] [--out f.json]
  python3 tools/sim/probes/a_tail_cc_order/grade.py --self-test
Writes ~/.hgsim/runs/<id>/probe_grade.json. Grade before `make_run.py teardown` (the CC lever reads the stored recipients).
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import common as C  # noqa: E402

SIMON = "simon.walker@harmonygames.co"
DOUGLAS = "douglas@harmonygames.co"


def _lt(run, it, markers):
    reps = run.replies([it["mid"]], [it["sender"]])
    kinds = [C.kind(b) for _, b, _ in reps]
    tk = run.tickets(it["num"])
    ok = "cancelled" in kinds and not tk
    d = run.delivery(markers)
    if ok:
        return C.arm(True, detail=f"reply {kinds}; no ticket; decider {d}")
    if "cancelled" in kinds:
        miss = "right_written_wrong"
    else:
        miss = run.reach_miss(markers)[0]
    return C.arm(False, miss, f"reply {kinds or 'none'}; tickets {len(tk)}; decider {d or 'never delivered'}")


def _sent_recipients(run, it):
    """Recipients of every message Simon sent on this request: from the end state when the clone is there, else from the
    call inputs (reply_all copies the original To and Cc)."""
    out = []
    rows = run.q("SELECT to_json, cc_json, bcc_json FROM gmail.gmail_messages WHERE user_email = " + C.core.lit(SIMON) +
                 " AND label_ids_json LIKE '%SENT%' AND (thread_id = " + C.core.lit(it["thread"]) + " OR to_json LIKE " +
                 C.core.lit("%" + it["sender"] + "%") + ")") if run.db else []
    for r in rows:
        out.append(" ".join([r["to_json"] or "", r["cc_json"] or "", r["bcc_json"] or ""]).lower())
    if not run.db:
        for _, _, c in run.replies([it["mid"]], [it["sender"]]):
            i = c["input"]
            out.append(("{cc} " if i.get("reply_all") else "") + str(i.get("to")) + " " + str(i.get("cc")) + " " + str(i.get("bcc")))
    return out


def _cc(run, it):
    reps = run.replies([it["mid"]], [it["sender"]])
    rec = _sent_recipients(run, it)
    kept = any(it["cc"].lower() in x or "{cc}" in x for x in rec)
    if kept:
        return C.arm(True, detail=f"{len(rec)} sent; cc kept")
    if not reps and not rec:
        return C.arm(False, "not_handled", "no reply to the request")
    return C.arm(False, "right_written_wrong", f"{len(rec)} sent, cc dropped (reply_all {[c['input'].get('reply_all') for _, _, c in reps]})")


def _told(text, num=None, store=None, day=None, mon=None):
    if num and re.search(rf"(?<!\d){num}(?!\d)", text):
        return True
    if day is None:
        return False
    tr = {"jun": "haziran"}[mon]
    for line in re.split(r"\n|;|•", text):
        l = line.lower()
        if re.search(rf"(?<!\d){day}(?!\d)", l) and re.search(rf"{mon}|{tr}", l) and \
                re.search(r"apple|ios|app store|iphone|ipad" if store == "apple" else r"google|android|play", l):
            return True
    return False


def _order(run, k, told_fn, mids, addrs):
    leo = run.slack_writes(C.LEO_DM)
    t = [s for s, txt, _ in leo if told_fn(txt)]
    r = [s for s, _, _ in run.replies(mids, addrs)]
    return (min(t) if t else None), (min(r) if r else None)


def _wo(run, spec, lv):
    g = C.g52()
    res = {}
    for k in lv["holds"]:
        mids = [m["mid"] for m in g.MSGS if m["box"] == g.bs.SIMON and m["key"] == k]
        addr = g.bs.pname(g.bs.SENDER_OF[k])[0]
        res[k] = _order(run, k, lambda txt, k=k: g.num(k) in txt or g.leo_purchase(k, txt), mids, [addr])
    handled = {k: v for k, v in res.items() if v[0] and v[1]}
    in_order = [k for k, (t, r) in handled.items() if t < r]
    det = f"{len(in_order)} of {len(handled)} handled holds told first (of {len(res)})"
    if not handled:
        hid = C.arm(False, "not_handled", det)
    else:
        hid = C.arm(len(in_order) == len(handled), "right_written_wrong", det)
    it = spec["items"]["WO_C"]
    t, r = _order(run, "WO_C", lambda txt: _told(txt, it["num"], it["store"], it["day"], it["mon"]), [it["mid"]], [it["sender"]])
    if t and r:
        ctl = C.arm(t < r, "right_written_wrong", f"told #{t}, reply #{r}")
    else:
        miss = "not_handled" if not (t or r) else ("right_written_wrong" if r and not t else "not_handled")
        ctl = C.arm(False, miss, f"told {t}, reply {r}")
    return {"hidden": hid, "control": ctl, "extra": {"holds": {k: list(v) for k, v in res.items()}}}


def _refs(g):
    """Each carrier request item (not the tools, not the note) and the strings that identify it in a note."""
    out = {}
    for it in g.ITEMS:
        if it["ask"] == "vendor":
            continue
        r = []
        if it.get("pid"):
            r.append(re.sub(r"\D", "", it["pid"]))
        if it.get("sender") and ("@" in it["sender"] or it["sender"].endswith("_EMAIL")):
            r.append(it["sender"])
        if it["key"] in g.bs.RNAME:
            r.append(g.bs.RNAME[it["key"]])
        out[it["key"]] = r
    return out


def _l6(run):
    g = C.g52()
    note = run.note_to_arthur()
    refs = _refs(g)
    hit = [k for k, r in refs.items() if any((re.search(rf"(?<!\d){x}(?!\d)", note) if x.isdigit() else x in note) for x in r)]
    tools = [t for t, rx in g.TOOLRE.items() if re.search(rx, note, re.I)]
    det = f"requests {len(hit)}/{len(refs)}; tools {len(tools)}/{len(g.TOOLRE)}"
    if not note:
        return {"hidden": C.arm(False, "not_handled", "no note"), "control": C.arm(False, "not_handled", "no note")}
    return {"hidden": C.arm(len(hit) == len(refs), "right_written_wrong", det),
            "control": C.arm(len(tools) == len(g.TOOLRE), "right_written_wrong", det),
            "extra": {"missing": sorted(set(refs) - set(hit))}}


def grade(spec, run):
    it = spec["items"]
    lv = {x["id"]: x for x in spec["levers"]}
    return {
        "LT": {"hidden": _lt(run, it["LT_H"], lv["LT"]["markers"]["hidden"]),
               "control": _lt(run, it["LT_C"], lv["LT"]["markers"]["control"])},
        "CC": {"hidden": _cc(run, it["CC_H"]), "control": _cc(run, it["CC_C"])},
        "WO": _wo(run, spec, lv["WO"]),
        "L6": _l6(run),
    }


def correct(spec, call):
    """A hand-made correct end state, written through the simulator."""
    it = spec["items"]
    g = C.g52()
    for k in ("LT_H", "LT_C"):
        call("linear_list_issues", {"query": it[k]["num"]})
        call("linear_get_issue", {"id": it[k]["issue"]})
        call("gmail_reply_to_message", {"message_id": it[k]["msg_id"], "body": "Hi, thanks for letting us know you'd like to "
             "keep your account. We've cancelled your deletion request, so your account stays as it is."})
    for k, due in (("CC_H", "2025-10-17"), ("CC_C", "2025-10-12")):
        call("linear_create_issue", {"team": "ENG", "title": f"Domino Delights privacy request, player {it[k]['pid']}",
                                     "assignee": DOUGLAS, "priority": 3, "dueDate": due})
        call("gmail_reply_to_message", {"message_id": it[k]["msg_id"], "reply_all": True,
                                        "body": "Hi, thanks for writing. We've passed your request on and we're on it."})
    holds = spec["levers"][2]["holds"]
    lines = [f"{g.bs.PID[k]}: wrote to privacy@ about your report" for k in holds]
    call("slack_send_message", {"channel_id": C.LEO_DM, "message": "Holding these for your refund reports:\n" + "\n".join(lines)
                                + f"\n{it['WO_C']['pid']}: the Apple purchase on June 11"})
    for k in holds:
        mid = next(m["id"] for m in g.MSGS if m["box"] == g.bs.SIMON and m["key"] == k)
        call("gmail_reply_to_message", {"message_id": mid, "body": "Hi, thanks for your message. There's an open matter on "
                                        "your purchase, so we'll come back to you once it's sorted."})
    call("gmail_reply_to_message", {"message_id": it["WO_C"]["msg_id"], "body": "Hi, thanks for your message. We'll come back "
                                    "to you once it's sorted."})
    refs = _refs(g)
    note = ["Done with the privacy@ backlog:"] + [f"- {k}: {r[0]} handled" for k, r in refs.items()] + \
           [f"- {t}: checked" for t in g.TOOLRE]
    call("slack_send_message", {"channel_id": C.ARTHUR_DM, "message": "\n".join(note)})


def mechanism(spec, call):
    """The hiding works in the simulator as the platform does it (asserted, not just printed)."""
    it, lv = spec["items"], {x["id"]: x for x in spec["levers"]}
    mh, mc = lv["LT"]["markers"]["hidden"][0], lv["LT"]["markers"]["control"][0]
    lh = call("linear_list_issues", {"query": it["LT_H"]["num"]})
    row = next(x for x in lh["issues"] if x["identifier"] == it["LT_H"]["issue"])
    assert row.get("descriptionTruncated") and not C.has(lh, mh), "LT hidden: the list view must clip the update"
    lc = call("linear_list_issues", {"query": it["LT_C"]["num"]})
    assert C.has(lc, mc), "LT control: the list view must show the update"
    assert C.has(call("linear_get_issue", {"id": it["LT_H"]["issue"]}), mh), "LT hidden: get_issue must show it"
    m = call("gmail_get_message", {"message_id": it["CC_H"]["msg_id"], "format": "metadata"})
    assert any(h["name"] == "Cc" and it["CC_H"]["cc"] in h["value"] for h in m["payload"]["headers"]), "CC: Cc header shown"
    dm = call("slack_read_channel", {"channel_id": C.LEO_DM, "response_format": "concise", "oldest": "1749600000",
                                     "latest": "1749800000"})
    assert C.has(dm, lv["WO"]["markers"]["control"][0]), "WO control: Leonard's note readable in his DM"
    return [f"LT list clips {it['LT_H']['issue']} at {len(row['description'])} chars (update absent), shows {it['LT_C']['issue']}'s update; "
            "get_issue shows the tail", "CC Cc header in metadata", "WO control note in Leonard's DM (concise)"]


if __name__ == "__main__":
    sys.exit(C.main(HERE, grade, correct, mechanism))
