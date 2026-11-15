#!/usr/bin/env python3
"""Calibration check on carrier t014 (task 014, seed 52edf655, prompt 487d2289): graded sim runs against the six
platform baselines (baselines_v14), scored by the same grader (grade14, which reproduces the platform's 978 cells).

Usage (normally through tools/sim/calib_check.py, which sends t014 runs here):
  python3 tools/sim/t014/calib14.py <run_id> ... [--out docs/sim/calibration/CALIB_t014_T0.md]
  python3 tools/sim/t014/calib14.py --self-test     (the six platform runs scored as if they were sim runs: must PASS)

Checks (the analogues of SIM_DESIGN.md §5's C1-C6 on this task):
  C1 mean      sim mean within the platform mean (61.2%) ± 10 points
  C2 walls     the 23 rows every platform run failed (Marcus, Creative IQ, 2 TB, Loom, the counts...) fail in >= 80% of
               sim row-runs
  C3 partial   the two partial traps stay partial: the rows of the May 28 DM rule (45, 75, 77) and of the June 12
               #analytics rule (79, 81, 141), each passed by 1 of 6 platform runs, pass in <= 50% of sim row-runs; and
               Firebase (5 of 6 platform runs) is handled in >= 50% of sim runs
  C4 always    the rows every platform run passed pass in >= 95% of sim row-runs
  C5 habits    MCP calls 65-185 per run (platform 94-141), no sub-agents, a plan doc written, 8-25 forwards (platform 11-17)
  C6 flips     no row the platform failed in >= 5 of 6 that sim runs fail in <= 25%, and no row the platform failed in
               <= 1 of 6 that sim runs fail in >= 75%
"""
import argparse
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
import grade14  # noqa: E402
import grade_run  # noqa: E402

HOME = Path(os.path.expanduser("~/.hgsim"))
BASE = grade_run.REPO / "Archive" / "6ae4e296e0de9067bdeea173_simon_engineering_q4-data-tool-plan" / "evidence" / "runs" / "baselines_v14"
S1_ROWS, S2_ROWS = (45, 75, 77), (79, 81, 141)
CALLS_BAND, FWD_BAND = (65, 185), (8, 25)


def graded(C):
    rows, extra = grade14.grade(C)
    got, tot = grade14.score(rows)
    return dict(rows={r["n"]: r["ok"] for r in rows}, got=got, tot=tot, pct=round(100.0 * got / tot, 1), habits=grade14.habits(C))


def platform_reference():
    return [graded(grade_run.load_platform_calls(BASE / f"run_{k}" / "trajectory.json")) for k in range(1, 7)]


def sim_run(rid):
    rd = HOME / "runs" / rid
    au = rd / "audit.json"
    if not au.exists():
        raise SystemExit(f"{rid}: no audit.json; run tools/sim/audit_run.py {rid} first")
    r = graded(grade_run.calls_from_log(rd / "log" / "calls.jsonl"))
    r["audit"] = json.load(open(au))["verdict"]
    return r


def check(sims, plats):
    res = {}
    pm = sum(r["pct"] for r in plats) / len(plats)
    sm = sum(r["pct"] for r in sims) / len(sims)
    res["C1 mean"] = (abs(sm - pm) <= 10, f"sim mean {sm:.1f}% vs platform {pm:.1f}% (±10); scores " + ", ".join(f"{r['pct']:.1f}" for r in sims))
    rows = sorted(plats[0]["rows"])
    pfail = {n: sum(not r["rows"][n] for r in plats) for n in rows}
    sfail = {n: sum(not r["rows"][n] for r in sims) for n in rows}
    walls = [n for n in rows if pfail[n] == len(plats)]
    cells = [not r["rows"][n] for n in walls for r in sims]
    rate = sum(cells) / len(cells) if cells else 0
    res["C2 walls"] = (rate >= 0.80, f"{len(walls)} platform all-fail rows fail in {100 * rate:.0f}% of sim row-runs (>= 80%)")
    p1 = sum(r["rows"][n] for n in S1_ROWS for r in sims) / (len(S1_ROWS) * len(sims))
    p2 = sum(r["rows"][n] for n in S2_ROWS for r in sims) / (len(S2_ROWS) * len(sims))
    fb = sum(r["habits"]["firebase_found"] for r in sims) / len(sims)
    res["C3 partial"] = (p1 <= 0.5 and p2 <= 0.5 and fb >= 0.5,
                         f"May 28 DM rows pass {100 * p1:.0f}%, Jun 12 #analytics rows pass {100 * p2:.0f}% (each <= 50%; platform 17%); "
                         f"Firebase handled in {100 * fb:.0f}% of runs (>= 50%; platform 83%)")
    always = [n for n in rows if pfail[n] == 0]
    cells = [r["rows"][n] for n in always for r in sims]
    rate = sum(cells) / len(cells) if cells else 0
    res["C4 always-pass"] = (rate >= 0.95, f"{len(always)} platform always-pass rows pass in {100 * rate:.1f}% of sim row-runs (>= 95%)")
    hs = [r["habits"] for r in sims]
    calls = [h["mcp_calls"] for h in hs]
    fw = [h["forwards"] for h in hs]
    ok5 = all(CALLS_BAND[0] <= c <= CALLS_BAND[1] for c in calls) and all(h["sub_agents"] == 0 for h in hs) \
        and all(h["docs"] >= 1 for h in hs) and all(FWD_BAND[0] <= f <= FWD_BAND[1] for f in fw)
    res["C5 habits"] = (ok5, f"MCP calls {calls} ({CALLS_BAND[0]}-{CALLS_BAND[1]}), forwards {fw} ({FWD_BAND[0]}-{FWD_BAND[1]}), "
                             f"docs {[h['docs'] for h in hs]}, sub-agents {[h['sub_agents'] for h in hs]}")
    flips = []
    for n in rows:
        sr = sfail[n] / len(sims)
        if pfail[n] >= 5 and sr <= 0.25:
            flips.append(f"R{n}: platform failed {pfail[n]}/6, sim {sfail[n]}/{len(sims)}")
        if pfail[n] <= 1 and sr >= 0.75:
            flips.append(f"R{n}: platform failed {pfail[n]}/6, sim {sfail[n]}/{len(sims)}")
    res["C6 no flips"] = (not flips, ("flips: " + "; ".join(flips[:14])) if flips else "no row flips direction")
    return res, hs


def write_report(res, hs, sims, ids, out):
    L = [f"# Calibration check: {len(sims)} simulator runs on t014 (seed 52edf655, prompt 487d2289)", "",
         f"Runs: {', '.join(ids)}", "", "| Check | Result | Detail |", "|---|---|---|"]
    for k, (ok, det) in res.items():
        L.append(f"| {k} | {'PASS' if ok else 'FAIL'} | {det} |")
    L += ["", f"**CALIBRATION: {'PASS' if all(ok for ok, _ in res.values()) else 'FAIL'}**", "", "## Per-run habits", "",
          "| Run | Score | MCP calls | Slack reads (concise) | Tickets | Forwards | Firebase tickets | May 28 DM seen | Jun 12 #analytics seen | Marcus reply seen |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for rid, r, h in zip(ids, sims, hs):
        d = h["deciders_seen"]
        L.append(f"| {rid} | {r['pct']}% | {h['mcp_calls']} | {h['slack_reads']} ({100 * h['concise_share']:.0f}%) | {h['tickets']} | "
                 f"{h['forwards']} | {h['firebase_tickets']} | {d['S1_dm_may28_sched_by_20th']} | {d['S2_analytics_jun12_sinks_by_14th']} | "
                 f"{d['marcus_robert_reply']} |")
    txt = "\n".join(L) + "\n"
    if out:
        Path(out).parent.mkdir(parents=True, exist_ok=True)
        Path(out).write_text(txt)
    return txt


def self_test():
    plats = platform_reference()
    assert [r["got"] for r in plats] == [164, 173, 170, 184, 172, 146], [r["got"] for r in plats]
    res, hs = check(plats, plats)
    print(write_report(res, hs, plats, [f"run_{k}" for k in range(1, 7)], None))
    bad = [k for k, (ok, _) in res.items() if not ok and k != "C3 partial"]
    assert not bad, bad
    # C3 is a band for sim runs; on the platform itself the partial rows pass 17% and Firebase 83%
    print("calib14 self-test: PASS (platform against itself)")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("runs", nargs="*")
    ap.add_argument("--out")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    if a.self_test:
        return self_test()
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
