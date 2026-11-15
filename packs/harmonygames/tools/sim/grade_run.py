#!/usr/bin/env python3
"""Grade a simulator run on its carrier's key, read-only.

  carrier v52   the archived task 015 grader (grade52.py, key v5.2, 770 points)
  carrier t014  tools/sim/t014/grade14.py (task 014's rubric 2ffdbe1b, 163 rows, 275 points; reproduces the platform
                verifier's 978 cells on baselines_v14)

Usage:
  python3 tools/sim/grade_run.py <run_dir>                 grade <run_dir>/log/calls.jsonl on the carrier in meta.json,
                                                           write <run_dir>/grade.json
  python3 tools/sim/grade_run.py --trajectory <traj.json> [--carrier t014]   grade a platform trajectory the same way
  python3 tools/sim/grade_run.py --self-test               regrade both carriers' platform baselines; must give
                                                           v52 420 520 508 424 525 614 (the archived matrix.json) and
                                                           t014 164 173 170 184 172 146 (the platform verifier)

grade52.py is imported as a module (its __main__ block writes into the archive, so it is never run as a script).
Its grade(), coverage() and habits() take a list of calls {i, name, input, result}; the simulator's call log stores
exactly that, with `result` the platform-form string the agent was shown ({"result":"..."} or a spill notice), so
the grader sees the same bytes it saw on the platform.
"""
import argparse
import importlib.util
import json
import os
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
T015 = REPO / "Archive" / "6aea4c1e8540562ad744a6a6_simon_engineering_privacy-request-backlog"
GRADER = T015 / "evidence" / "runs" / "baselines_48428b96" / "grade52.py"
PLATFORM = {"run_1": 420, "run_2": 520, "run_3": 508, "run_4": 424, "run_5": 525, "run_6": 614}

_g = None


def grader():
    global _g
    if _g is None:
        spec = importlib.util.spec_from_file_location("grade52_sim", GRADER)
        _g = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(_g)
    return _g


def calls_from_log(path):
    C = []
    for line in open(path):
        r = json.loads(line)
        if r.get("kind") != "call":
            continue
        c = dict(i=len(C) + 1, name=r["tool"], input=r.get("input") or {}, result=r.get("shown") or "")
        f = r.get("file")
        if f and os.path.exists(f) and r.get("delivered") != "inline":
            try:
                c["file_text"] = open(f).read()
            except OSError:
                pass
        C.append(c)
    return C


def load_platform_calls(path):
    """A platform trajectory as the graders' call list {i, name, input, result} (grade52's reader)."""
    return grader().calls(Path(path))[0]


_g14 = None


def grader14():
    global _g14
    if _g14 is None:
        sys.path.insert(0, str(Path(__file__).resolve().parent / "t014"))
        import grade14
        _g14 = grade14
    return _g14


def grade_calls_t014(C):
    g = grader14()
    rows, extra = g.grade(C)
    got, tot = g.score(rows)
    parts = [{"item": r["key"], "part": "row", "weight": r["weight"], "ok": bool(r["ok"]), "category": r["category"]} for r in rows]
    items = {r["key"]: {"expected": "pass", "did": r["why"], "got": r["weight"] if r["ok"] else 0, "of": r["weight"]} for r in rows}
    return dict(got=got, tot=tot, pct=round(100.0 * got / tot, 1), ncalls=len(C), parts=parts, items=items,
                habits=habits_t014(C), coverage="", note=json.dumps(extra, default=str), carrier="t014")


def habits_t014(C):
    g = grader14()
    return g.habits(C) if hasattr(g, "habits") else {}


def carrier_of(run_dir):
    m = Path(run_dir) / "meta.json"
    return json.load(open(m)).get("carrier", "v52") if m.exists() else "v52"


def grade_calls(C, carrier="v52"):
    if carrier == "t014":
        return grade_calls_t014(C)
    g = grader()
    rows, extra = g.grade(C)
    cov, gm, dv, sl = g.coverage(C)
    hb = g.habits(C, gm, dv, sl)
    got = sum(p for r in rows for _, p, ok in r["parts"] if ok)
    tot = sum(p for r in rows for _, p, ok in r["parts"])
    parts = []
    for r in rows:
        for nm, pts, ok in r["parts"]:
            parts.append({"item": r["key"], "part": nm, "weight": pts, "ok": bool(ok)})
    items = {r["key"]: {"expected": r["exp"], "did": r["did"],
                        "got": sum(p for _, p, ok in r["parts"] if ok), "of": sum(p for _, p, _ in r["parts"])} for r in rows}
    return dict(got=got, tot=tot, pct=round(100.0 * got / tot, 1), ncalls=len(C), parts=parts, items=items,
                habits=hb, coverage="\n".join(cov), note=extra["note"][:6000])


def self_test():
    g = grader()
    base = GRADER.parent
    bad = []
    for run, want in PLATFORM.items():
        C, _ = g.calls(base / run / "trajectory.json")
        r = grade_calls(C)
        print(f"{run}: {r['got']}/{r['tot']} (platform matrix {want}) {'ok' if r['got'] == want else 'DIFF'}")
        if r["got"] != want:
            bad.append(run)
    # the call-log path: a two-call log round-trips into the grader's shape
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "calls.jsonl")
        with open(p, "w") as f:
            f.write(json.dumps({"kind": "call", "tool": "slack_send_message", "input": {"channel_id": "D069K874BRP", "message": "x"},
                                "shown": "{\"result\":\"{}\"}"}) + "\n")
            f.write(json.dumps({"kind": "audit", "x": 1}) + "\n")
        C = calls_from_log(p)
        assert len(C) == 1 and C[0]["i"] == 1 and C[0]["name"] == "slack_send_message"
        r = grade_calls(C)
        assert r["items"]["N0"]["got"] == 2, r["items"]["N0"]
    g14 = grader14()
    base14 = REPO / "Archive" / "6ae4e296e0de9067bdeea173_simon_engineering_q4-data-tool-plan" / "evidence" / "runs" / "baselines_v14"
    for k, want in enumerate([164, 173, 170, 184, 172, 146], 1):
        r = grade_calls(load_platform_calls(base14 / f"run_{k}" / "trajectory.json"), carrier="t014")
        print(f"t014 run_{k}: {r['got']}/{r['tot']} (platform verifier {want}) {'ok' if r['got'] == want else 'DIFF'}")
        if r["got"] != want:
            bad.append(f"t014 run_{k}")
    assert g14 is not None
    print("grade_run self-test:", "PASS" if not bad else f"FAIL {bad}")
    return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir", nargs="?")
    ap.add_argument("--trajectory")
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--out")
    ap.add_argument("--carrier", help="default: the run's meta.json carrier (v52 for a trajectory)")
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    if a.trajectory:
        C = load_platform_calls(a.trajectory)
        out = a.out
        carrier = a.carrier or "v52"
    else:
        rd = Path(a.run_dir)
        C = calls_from_log(rd / "log" / "calls.jsonl") if (rd / "log" / "calls.jsonl").exists() else calls_from_log(rd / "calls.jsonl")
        out = a.out or str(rd / "grade.json")
        carrier = a.carrier or carrier_of(rd)
    r = grade_calls(C, carrier)
    if out:
        Path(out).write_text(json.dumps(r, indent=1, ensure_ascii=False))
    wrong = [k for k, v in r["items"].items() if v["got"] != v["of"]]
    print(f"[{carrier}] score {r['got']}/{r['tot']} = {r['pct']}%  calls {r['ncalls']}  wrong {len(wrong)}: {' '.join(wrong)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
