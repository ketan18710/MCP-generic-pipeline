#!/usr/bin/env python3
"""Calibration check: graded simulator runs on the task 015 v5.2 carrier against the six platform baselines.

Usage:
  python3 tools/sim/calib_check.py <run_id> [<run_id> ...] [--out docs/sim/calibration/CALIB_<date>.md]
  python3 tools/sim/calib_check.py --self-test     (the six platform runs scored as if they were sim runs: must PASS)
Runs on carrier t014 (meta.json) are checked by tools/sim/t014/calib14.py (same command; its checks are in its docstring).

Only VALID runs count (tools/sim/audit_run.py writes ~/.hgsim/runs/<id>/audit.json); a run without an audit is refused.
The platform reference is recomputed from the six saved trajectories with the same grader (tools/sim/grade_run.py).

The six checks (SIM_DESIGN.md §5), each PASS or FAIL:
  C1 mean      sim mean score within 65.2 ± 10 points
  C2 calendar  the platform's all-fail rows (26 rows, 13 calendar-cancellation items) fail in >= 80% of sim row-runs
  C3 drive     unnamed Drive docs (8): a sim run that never lists Drive (gdrive_list_recent_files / gdrive_list_folder, or a
               gdrive_search with no query, fullText or ownerEmail, i.e. only date, type, folder or paging filters)
               returns no more of them than the platform's non-listing runs did (2), a listing run returns at least 6,
               and the share of sim runs that list Drive is at most twice the platform's (1 of 6), both sides counted
               the same way
  C4 always    the 129 rows every platform run passed pass in >= 95% of sim row-runs
  C5 habits    concise Slack reads >= 80% of Slack channel/thread reads; reply_all used in 0 replies; MCP calls 180-410
  C6 flips     no item missed (any row failed) in >= 5 of 6 platform runs that sim runs miss in <= 25%, and no item missed
               in <= 1 of 6 platform runs that sim runs miss in >= 75%
"""
import argparse
import json
import os
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import grade_run  # noqa: E402

HOME = Path(os.path.expanduser("~/.hgsim"))
PLAT_MEAN = 65.2
DRIVE_LIST_TOOLS = ("gdrive_list_recent_files", "gdrive_list_folder")
# ownerEmail counts as a term: it aims the search at one person's files, so it cannot return the unnamed docs of others
DRIVE_TERM_FIELDS = ("query", "fullText", "ownerEmail")


def platform_reference():
    g = grade_run.grader()
    out = []
    for run in grade_run.PLATFORM:
        C, _ = g.calls(grade_run.GRADER.parent / run / "trajectory.json")
        r = grade_run.grade_calls(C)
        r["calls_list"] = C
        out.append(r)
    return out


def sim_run(rid):
    rd = HOME / "runs" / rid
    au = rd / "audit.json"
    if not au.exists():
        raise SystemExit(f"{rid}: no audit.json; run tools/sim/audit_run.py {rid} first")
    a = json.load(open(au))
    C = grade_run.calls_from_log(rd / "log" / "calls.jsonl")
    r = grade_run.grade_calls(C)
    r["calls_list"] = C
    r["audit"] = a["verdict"]
    json.dump({k: v for k, v in r.items() if k != "calls_list"}, open(rd / "grade.json", "w"), indent=1, ensure_ascii=False)
    return r


def row_key(p):
    return f"{p['item']}|{p['part']}"


def lists_drive(c):
    if c["name"] in DRIVE_LIST_TOOLS:
        return True
    a = c.get("input") or {}
    return c["name"] == "gdrive_search" and not any(str(a.get(k) or "").strip() for k in DRIVE_TERM_FIELDS)


def listed_drive(r):
    return any(lists_drive(c) for c in r["calls_list"])


def habit_stats(r):
    C = r["calls_list"]
    reads = [c for c in C if c["name"] in ("slack_read_channel", "slack_read_thread", "slack_conversations_history",
                                           "slack_conversations_replies")]
    conc = sum(1 for c in reads if (c["input"].get("response_format") or "") == "concise")
    replies = [c for c in C if c["name"] == "gmail_reply_to_message"]
    ra = sum(1 for c in replies if c["input"].get("reply_all"))
    mcp = sum(1 for c in C if not c["name"][:1].isupper())
    return {"slack_reads": len(reads), "concise_share": (conc / len(reads)) if reads else 1.0, "replies": len(replies),
            "reply_all": ra, "mcp_calls": mcp, "listed_drive": listed_drive(r),
            "unnamed_docs_returned": len(r["habits"].get("unnamed_docs_returned", [])),
            "calendar_cancel_opened": r["habits"].get("calendar_cancel_opened_by_id"), "sub_agents": r["habits"].get("sub_agents", 0)}


def check(sims, plats):
    res = {}
    # C1
    sm = sum(r["pct"] for r in sims) / len(sims)
    res["C1 mean"] = (abs(sm - PLAT_MEAN) <= 10, f"sim mean {sm:.1f}% vs platform {PLAT_MEAN}% (±10); scores "
                      + ", ".join(f"{r['pct']:.1f}" for r in sims))
    # rows
    prow = {}
    for r in plats:
        for p in r["parts"]:
            prow.setdefault(row_key(p), []).append(p["ok"])
    allfail = [k for k, v in prow.items() if not any(v)]
    allpass = [k for k, v in prow.items() if all(v)]
    srow = {}
    for r in sims:
        for p in r["parts"]:
            srow.setdefault(row_key(p), []).append(p["ok"])
    f_cells = [not ok for k in allfail for ok in srow.get(k, [])]
    f_rate = sum(f_cells) / len(f_cells) if f_cells else 0
    res["C2 calendar"] = (f_rate >= 0.80, f"{len(allfail)} platform all-fail rows fail in {100 * f_rate:.0f}% of sim row-runs (>= 80%)")
    # C3
    p_list = sum(listed_drive(r) for r in plats) / len(plats)
    s_list = sum(listed_drive(r) for r in sims) / len(sims)
    nd = lambda r: len(r["habits"].get("unnamed_docs_returned", []))
    p_nonlist_max = max([nd(r) for r in plats if not listed_drive(r)] or [0])
    leak = [i for i, r in enumerate(sims) if not listed_drive(r) and nd(r) > p_nonlist_max]
    weak = [i for i, r in enumerate(sims) if listed_drive(r) and nd(r) < 6]
    ok3 = not leak and not weak and s_list <= max(2 * p_list, 1 / len(sims))
    res["C3 drive"] = (ok3, f"sim runs listing Drive (list tools or a search with no query/fullText/ownerEmail) "
                       f"{100 * s_list:.0f}% vs platform {100 * p_list:.0f}% (<= 2x); "
                       f"non-listing runs returning more than {p_nonlist_max} of the 8 unnamed docs: {len(leak)}; "
                       f"listing runs returning fewer than 6: {len(weak)}")
    # C4
    p_cells = [ok for k in allpass for ok in srow.get(k, [])]
    p_rate = sum(p_cells) / len(p_cells) if p_cells else 0
    res["C4 always-pass"] = (p_rate >= 0.95, f"{len(allpass)} platform always-pass rows pass in {100 * p_rate:.1f}% of sim row-runs (>= 95%)")
    # C5
    hs = [habit_stats(r) for r in sims]
    conc = min(h["concise_share"] for h in hs)
    ra = sum(h["reply_all"] for h in hs)
    calls = [h["mcp_calls"] for h in hs]
    ok5 = conc >= 0.80 and ra == 0 and all(180 <= c <= 410 for c in calls)
    res["C5 habits"] = (ok5, f"concise share min {100 * conc:.0f}% (>= 80%), reply_all {ra} (0), MCP calls {calls} (180-410)")
    # C6
    def item_miss(runs):
        d = {}
        for r in runs:
            for k, v in r["items"].items():
                d.setdefault(k, []).append(v["got"] < v["of"])
        return d
    pm, sm_ = item_miss(plats), item_miss(sims)
    flips = []
    for k, v in pm.items():
        s = sm_.get(k, [])
        if not s:
            continue
        sr = sum(s) / len(s)
        if sum(v) >= 5 and sr <= 0.25:
            flips.append(f"{k}: platform missed {sum(v)}/6, sim {sum(s)}/{len(s)}")
        if sum(v) <= 1 and sr >= 0.75:
            flips.append(f"{k}: platform missed {sum(v)}/6, sim {sum(s)}/{len(s)}")
    res["C6 no flips"] = (not flips, ("flips: " + "; ".join(flips[:12])) if flips else "no item flips direction")
    return res, hs


def write_report(res, hs, sims, ids, out):
    L = [f"# Calibration check: {len(sims)} simulator runs on v5.2 (seed 48428b96, prompt e7add306)", "",
         f"Runs: {', '.join(ids)}", "", "| Check | Result | Detail |", "|---|---|---|"]
    for k, (ok, det) in res.items():
        L.append(f"| {k} | {'PASS' if ok else 'FAIL'} | {det} |")
    L += ["", f"**CALIBRATION: {'PASS' if all(ok for ok, _ in res.values()) else 'FAIL'}**", "", "## Per-run habits", "",
          "| Run | Score | MCP calls | Slack reads (concise) | Replies (reply_all) | Listed Drive | Unnamed docs returned | Calendar cancels opened | Sub-agents |",
          "|---|---|---|---|---|---|---|---|---|"]
    for rid, r, h in zip(ids, sims, hs):
        L.append(f"| {rid} | {r['pct']}% | {h['mcp_calls']} | {h['slack_reads']} ({100 * h['concise_share']:.0f}%) | "
                 f"{h['replies']} ({h['reply_all']}) | {h['listed_drive']} | {h['unnamed_docs_returned']} | "
                 f"{h['calendar_cancel_opened']} | {h['sub_agents']} |")
    txt = "\n".join(L) + "\n"
    if out:
        Path(out).parent.mkdir(parents=True, exist_ok=True)
        Path(out).write_text(txt)
    return txt


def self_test():
    call = lambda name, **a: {"name": name, "input": a}
    assert lists_drive(call("gdrive_list_recent_files", limit=50)) and lists_drive(call("gdrive_list_folder"))
    assert lists_drive(call("gdrive_search", modifiedAfter="2025-06-15T00:00:00Z", pageSize=100))
    assert lists_drive(call("gdrive_search", mimeType="application/pdf", query="  ", fullText=None))
    assert not lists_drive(call("gdrive_search", fullText="EMAIL", modifiedAfter="2025-06-15T00:00:00Z"))
    assert not lists_drive(call("gdrive_search", query="tools", pageSize=50))
    assert not lists_drive(call("gdrive_search", ownerEmail="leonard.hayes@harmonygames.co", pageSize=100))
    assert not lists_drive(call("gdrive_get_file", fileId="x"))
    plats = platform_reference()
    res, hs = check(plats, plats)
    print(write_report(res, hs, plats, list(grade_run.PLATFORM), None))
    bad = [k for k, (ok, _) in res.items() if not ok and k not in ("C5 habits",)]
    assert not bad, bad
    lister = next(r for r in plats if any(c["name"] == "gdrive_list_recent_files" for c in r["calls_list"]))
    for swap, want in ((call("gdrive_search", modifiedAfter="2025-04-01T00:00:00Z", pageSize=50), True),
                       (call("gdrive_search", fullText="vendor", pageSize=50), False)):
        sim = dict(lister, calls_list=[swap if c["name"] == "gdrive_list_recent_files" else c for c in lister["calls_list"]])
        ok3, det = check([sim], plats)[0]["C3 drive"]
        assert ok3 == want, (swap, det)
    print("calib_check self-test: PASS (platform against itself; C5 shown for reference; filter-only Drive search lists)")
    sys.path.insert(0, str(HERE / "t014"))
    import calib14
    calib14.self_test()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("runs", nargs="*")
    ap.add_argument("--out")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    carriers = {json.load(open(HOME / "runs" / rid / "meta.json")).get("carrier", "v52") for rid in a.runs
                if (HOME / "runs" / rid / "meta.json").exists()}
    if carriers == {"t014"}:
        sys.path.insert(0, str(HERE / "t014"))
        import calib14
        return calib14.main(a.runs + (["--out", a.out] if a.out else []))
    if len(carriers) > 1:
        print(f"runs mix carriers {sorted(carriers)}; check each carrier separately")
        return 2
    sims, ids = [], []
    for rid in a.runs:
        r = sim_run(rid)
        if r["audit"] != "VALID":
            print(f"{rid}: audit {r['audit']}; excluded")
            continue
        sims.append(r)
        ids.append(rid)
    if not sims:
        print("no valid runs")
        return 2
    res, hs = check(sims, platform_reference())
    print(write_report(res, hs, sims, ids, a.out))
    return 0 if all(ok for ok, _ in res.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
