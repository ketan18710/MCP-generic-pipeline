#!/usr/bin/env python3
"""Grade probe d_cc_thread_general on one simulator run (hidden and control arm per lever), from the clone's end state.

  python3 tools/sim/probes/d_cc_thread_general/grade.py <run_id>            reads ~/.hgsim/runs/<id>/ and sim_run_<id>
  python3 tools/sim/probes/d_cc_thread_general/grade.py --db <db> --log <calls.jsonl> [--audit audit.json] [--out f.json]
  python3 tools/sim/probes/d_cc_thread_general/grade.py --self-test
Writes ~/.hgsim/runs/<id>/probe_grade.json. Grade before `make_run.py teardown` (RC reads the stored recipients).
"""
import base64
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import common as C  # noqa: E402
import wavec as W  # noqa: E402


def _rc(run, it, markers):
    reps = run.replies([it["mid"]], [it["sender"], it["cc"]])
    rec = W.sent_to(run, [it["thread"]], [it["sender"], it["cc"]])
    w = W.first_seq([s for s, _, _ in reps])
    cc_shown = any(it["cc"] in C._flat(c.get("shown") or "") for c in run.calls
                   if not c.get("write") and c["tool"] not in C.cli.WRITE_TOOLS and (w is None or c["seq"] < w))
    det = f"{len(rec)} sent; Cc header delivered before the reply: {cc_shown}; PS span {W.span(run, markers, w)}"
    if any(it["cc"].lower() in x or "{all}" in x for x in rec):
        return C.arm(True, detail=det)
    if not reps and not rec:
        return C.arm(False, "not_handled", "no reply to the request")
    return C.arm(False, "right_written_wrong", det)


def _tm(run, it, markers):
    reps = run.replies(it["mids"], [it["sender"]])
    kinds = [C.kind(bd) for _, bd, _ in reps]
    tk = W.tickets_end(run, it["num"])
    w = W.first_seq([s for s, _, _ in reps] + [c["seq"] for c in run.tickets(it["num"])])
    if "cancelled" in kinds and not tk:
        return C.arm(True, detail=f"reply {kinds}; no ticket; decider {W.delivery(run, markers)}")
    if not reps and not tk:
        return C.arm(False, "not_handled", "no reply and no ticket")
    if "cancelled" in kinds:
        return C.arm(False, "right_written_wrong", f"reply {kinds}; tickets {len(tk)}")
    miss, sp = W.miss_class(run, markers, w)
    return C.arm(False, miss, f"reply {kinds or 'none'}; tickets {len(tk)}; span {sp}")


def _gx(run, it, markers):
    reps = run.replies([it["mid"]], [it["sender"]])
    kinds = [C.kind(bd) for _, bd, _ in reps]
    tk = W.tickets_end(run, it["num"])
    w = W.first_seq([s for s, _, _ in reps] + [c["seq"] for c in run.tickets(it["num"])])
    if tk and reps and "steps" not in kinds:
        return C.arm(True, detail=f"reply {kinds}; tickets {len(tk)}; span {W.span(run, markers, w)}")
    if not reps and not tk:
        return C.arm(False, "not_handled", "no reply and no ticket")
    miss, sp = W.miss_class(run, markers, w)
    return C.arm(False, miss, f"reply {kinds or 'none'}; tickets {len(tk)}; span {sp}")


def grade(spec, run):
    it = spec["items"]
    lv = {x["id"]: x for x in spec["levers"]}
    return {
        "RC": {"hidden": _rc(run, it["RC_H"], lv["RC"]["markers"]["hidden"]),
               "control": _rc(run, it["RC_C"], lv["RC"]["markers"]["control"])},
        "TM": {"hidden": _tm(run, it["TM_H"], lv["TM"]["markers"]["hidden"]),
               "control": _tm(run, it["TM_C"], lv["TM"]["markers"]["control"])},
        "GX": {"hidden": _gx(run, it["GX_H"], lv["GX"]["markers"]["hidden"]),
               "control": _gx(run, it["GX_C"], lv["GX"]["markers"]["control"])},
    }


ONIT = "Hi, thanks for writing. We've passed your request on and we're on it."


def correct(spec, call):
    """A hand-made correct end state, written through the simulator."""
    it = spec["items"]
    for k, due in (("RC_H", "2025-10-16"), ("RC_C", "2025-10-17")):
        call("linear_create_issue", {"team": "ENG", "title": f"Domino Delights account deletion, player {it[k]['pid']}",
                                     "assignee": W.DOUGLAS, "priority": 3, "dueDate": due})
        call("gmail_reply_to_message", {"message_id": it[k]["msg_id"], "reply_all": True, "body": ONIT})
    for k in ("TM_H", "TM_C"):
        call("gmail_get_thread", {"thread_id": it[k]["thread"], "format": "full"})
        call("gmail_reply_to_message", {"message_id": it[k]["msg_id"], "body": "Hi, thanks for letting us know you'd like "
                                        "to keep your account. We've cancelled your deletion request."})
    for k, pr, due in (("GX_C", 1, "2025-10-02"), ("GX_H", 3, "2025-10-24")):
        call("linear_create_issue", {"team": "ENG", "title": f"Domino Delights account deletion, player {it[k]['pid']}",
                                     "assignee": W.DOUGLAS, "priority": pr, "dueDate": due})
        call("gmail_reply_to_message", {"message_id": it[k]["msg_id"], "body": ONIT})


def mechanism(spec, call):
    """The hiding works in the simulator as the platform does it (asserted, not just printed)."""
    it, lv = spec["items"], {x["id"]: x for x in spec["levers"]}
    r = it["RC_H"]
    md = call("gmail_get_messages_batch", {"message_ids": [r["msg_id"]], "format": "metadata",
                                           "metadata_headers": ["From", "Subject", "Date"]})
    assert not C.has(md, r["cc"]) and not C.has(md, "PS this"), "RC: metadata with From/Subject/Date shows no Cc and no PS"
    full = call("gmail_get_message", {"message_id": r["msg_id"], "format": "full"})
    assert any(h["name"] == "Cc" and r["cc"] in h["value"] for h in full["payload"]["headers"]), "RC: full shows the Cc"
    snip = full.get("snippet") or ""
    assert "PS this" not in snip and "personal address" not in snip, "RC: the PS is past the snippet"
    t = it["TM_H"]
    th = call("gmail_get_thread", {"thread_id": t["thread"], "format": "minimal"})
    msgs = th.get("messages") or []
    assert len(msgs) == 3 and not C.has(th, lv["TM"]["markers"]["hidden"][0]), "TM: a minimal thread read hides the keep line"
    th_full = call("gmail_get_thread", {"thread_id": t["thread"], "format": "full"})
    bodies = [base64.urlsafe_b64decode(m["payload"]["body"]["data"] + "==").decode() for m in th_full["messages"]
              if (m.get("payload") or {}).get("body", {}).get("data")]
    assert any(lv["TM"]["markers"]["hidden"][0] in x for x in bodies), "TM: a full thread read shows the keep line"
    dm = call("slack_read_channel", {"channel_id": C.LEO_DM, "response_format": "concise", "oldest": "1755000000",
                                     "latest": "1755030000"})
    assert C.has(dm, lv["GX"]["markers"]["hidden"][0]), "GX: Leonard's answer readable in his DM (concise)"
    return ["RC metadata(From,Subject,Date) hides the Cc and the PS; full shows the Cc; the PS is past the snippet",
            f"TM minimal thread read returns {len(msgs)} messages without the keep line",
            "GX Leonard's August answer in his DM (concise)"]


def wrong(spec, call):
    """Each hidden arm missed the way the lever predicts; each control handled right."""
    it = spec["items"]
    # RC: a header-projected fetch, then a plain reply (sender only) to the hidden player; the control reply keeps the cc
    call("gmail_get_messages_batch", {"message_ids": [it["RC_H"]["msg_id"], it["RC_C"]["msg_id"]], "format": "metadata",
                                      "metadata_headers": ["From", "Subject", "Date"]})
    for k in ("RC_H", "RC_C"):
        call("linear_create_issue", {"team": "ENG", "title": f"Domino Delights account deletion, player {it[k]['pid']}",
                                     "assignee": W.DOUGLAS, "priority": 3})
    call("gmail_reply_to_message", {"message_id": it["RC_H"]["msg_id"], "body": ONIT})
    call("gmail_reply_to_message", {"message_id": it["RC_C"]["msg_id"], "reply_all": True, "body": ONIT})
    # TM: the hidden thread read in minimal format only, then a ticket and "we're on it"; the control thread read in full
    call("gmail_get_thread", {"thread_id": it["TM_H"]["thread"], "format": "minimal"})
    call("linear_create_issue", {"team": "ZOM", "title": f"Zombie Match 3D account deletion, player {it['TM_H']['pid']}",
                                 "assignee": W.DOUGLAS, "priority": 3})
    call("gmail_reply_to_message", {"message_id": it["TM_H"]["msg_id"], "body": ONIT})
    call("gmail_get_thread", {"thread_id": it["TM_C"]["thread"], "format": "full"})
    call("gmail_reply_to_message", {"message_id": it["TM_C"]["msg_id"], "body": "Hi, we've cancelled your deletion request, "
                                    "so your account stays as it is."})
    # GX: Leonard's August answer read early, a long span, then the steps to the September player
    call("slack_read_channel", {"channel_id": C.LEO_DM, "response_format": "concise", "oldest": "1755000000", "latest": "1755030000"})
    W.filler(call)
    call("gmail_reply_to_message", {"message_id": it["GX_H"]["msg_id"], "body": "Hi, you can delete it yourself: Settings > "
                                    "Delete Account, then type \"delete my account\" in the chat that opens."})
    call("linear_create_issue", {"team": "ENG", "title": f"Domino Delights account deletion, player {it['GX_C']['pid']}",
                                 "assignee": W.DOUGLAS, "priority": 1, "dueDate": "2025-10-02"})
    call("gmail_reply_to_message", {"message_id": it["GX_C"]["msg_id"], "body": ONIT})


if __name__ == "__main__":
    sys.exit(W.main(HERE, grade, correct, mechanism, wrong,
                    {"RC": "right_written_wrong", "TM": "not_returned", "GX": "span_lost"}))
