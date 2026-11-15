#!/usr/bin/env python3
"""Aggregate one probe's per-run grades into the SIM_DESIGN §6 decision.

  python3 tools/sim/probes/tally.py <probe> <run_id> [<run_id> ...] [--json <out>]

Reads ~/.hgsim/runs/<id>/probe_grade.json (written by the probe's grade.py) and meta.json (arm, overlay sha8). Hidden-arm
runs are tallied for the decision; unhide-arm runs are Grok's promotion control and are reported apart. A hidden miss
counts only where its control passed in that run (common.py writes hidden_miss_counts). Runs whose overlay bytes differ
from probe.json are refused: changed bytes make a new probe (§6, "bytes frozen at run 1").

§6 table, on counted misses among the hidden-arm runs:
  3 runs: 0 -> DEFER; 1-3 -> CONTINUE (a 3/3 is only provisional); never promote at 3
  6 runs: <=1 -> DEFER; 2-3 -> CONTINUE; >=4 -> PROMOTE, if the misses also occur in a second layout
  9 runs: <=3 -> DEFER; >=5 -> PROMOTE (4 is left to the coordinator)
Promotion gates (also §6): the control passes in at least n-1 of n runs; every counted miss is mechanism-visible
(reach levers: not_returned or returned_not_opened; write-time levers: right_written_wrong; wave C span levers, cluster
C13: span_lost, the decider delivered long before the write, wavec.py); and in the unhide arm the formerly hidden item
passes in at least n-1 of n runs.
"""
import argparse
import json
import os
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
RUNS = os.path.expanduser("~/.hgsim/runs")
REACH_OK = {"not_returned", "returned_not_opened"}
WRITE_OK = {"right_written_wrong"}
WRITE_LEVERS = {"C10", "D3", "C11"}
SPAN_OK = {"span_lost"}
SPAN_LEVERS = {"C13"}


def decide(n, k):
    if n < 3:
        return "TOO FEW RUNS"
    if n < 6:
        return "DEFER" if k == 0 else ("CONTINUE (provisional 3/3)" if k == n else "CONTINUE")
    if n < 9:
        return "DEFER" if k <= 1 else ("CONTINUE" if k <= 3 else "PROMOTE-ELIGIBLE")
    return "DEFER" if k <= 3 else ("PROMOTE-ELIGIBLE" if k >= 5 else "NO RULE (4 of 9)")


def self_test():
    import tempfile
    assert decide(3, 0) == "DEFER" and decide(3, 2) == "CONTINUE" and decide(3, 3).startswith("CONTINUE (prov")
    assert decide(6, 1) == "DEFER" and decide(6, 3) == "CONTINUE" and decide(6, 4) == "PROMOTE-ELIGIBLE"
    assert decide(9, 3) == "DEFER" and decide(9, 4).startswith("NO RULE") and decide(9, 5) == "PROMOTE-ELIGIBLE"
    probe = "a_tail_cc_order"
    spec = json.load(open(os.path.join(HERE, probe, "probe.json")))
    with tempfile.TemporaryDirectory() as d:
        ids = []
        for i, (h, c) in enumerate([(False, True), (False, False), (True, True)]):
            rid = f"t{i}"
            os.makedirs(os.path.join(d, rid))
            lv = [{"id": x["id"], "cluster": x["cluster"], "hidden": {"pass": h, "miss": None if h else "not_returned"},
                   "control": {"pass": c, "miss": None if c else "not_returned"}, "hidden_miss_counts": (not h) and c}
                  for x in spec["levers"]]
            json.dump({"levers": lv}, open(os.path.join(d, rid, "probe_grade.json"), "w"))
            json.dump({"probe": probe, "arm": "hidden", "overlay_sha8": spec["overlay_sha8"]}, open(os.path.join(d, rid, "meta.json"), "w"))
            ids.append(rid)
        out = os.path.join(d, "t.json")
        assert run([probe] + ids + ["--json", out, "--runs-dir", d]) == 0
        r = json.load(open(out))["levers"]["LT"]
        assert r["n"] == 3 and r["counted_misses"] == 1 and r["void_control_failed"] == 1 and r["decision"] == "CONTINUE", r
    print("tally self-test: PASS")
    return 0


def main():
    if sys.argv[1:] == ["--self-test"]:
        return self_test()
    return run(sys.argv[1:])


def run(argv):
    global RUNS
    ap = argparse.ArgumentParser()
    ap.add_argument("probe")
    ap.add_argument("runs", nargs="+")
    ap.add_argument("--json")
    ap.add_argument("--runs-dir", default=RUNS)
    a = ap.parse_args(argv)
    RUNS = a.runs_dir
    spec = json.load(open(os.path.join(HERE, a.probe, "probe.json")))
    want = {"hidden": spec["overlay_sha8"], "unhide": spec["unhide_sha8"]}
    by_arm = {"hidden": [], "unhide": []}
    for rid in a.runs:
        rd = os.path.join(RUNS, rid)
        pg = os.path.join(rd, "probe_grade.json")
        if not os.path.exists(pg):
            print(f"{rid}: no probe_grade.json (run grade.py first)")
            continue
        g = json.load(open(pg))
        meta = json.load(open(os.path.join(rd, "meta.json"))) if os.path.exists(os.path.join(rd, "meta.json")) else {}
        arm = meta.get("arm") or g.get("arm") or "hidden"
        if meta.get("probe") and meta["probe"] != a.probe:
            raise SystemExit(f"{rid} ran probe {meta['probe']}, not {a.probe}")
        sha = meta.get("overlay_sha8") or g.get("overlay_sha8")
        if sha and sha != want.get(arm):
            raise SystemExit(f"{rid}: overlay sha8 {sha} is not this probe's frozen {arm} bytes {want.get(arm)} (a new probe)")
        by_arm.setdefault(arm, []).append((rid, g))
    out = {"probe": a.probe, "overlay_sha8": spec["overlay_sha8"], "levers": {}}
    hid = by_arm["hidden"]
    unh = by_arm["unhide"]
    print(f"probe {a.probe} ({spec['overlay_sha8']}): {len(hid)} hidden-arm runs, {len(unh)} unhide-arm runs")
    for lv in spec["levers"]:
        rows = [next(x for x in g["levers"] if x["id"] == lv["id"]) for _, g in hid]
        n = len(rows)
        counted = [r for r in rows if r["hidden_miss_counts"]]
        k = len(counted)
        ctl = sum(1 for r in rows if r["control"]["pass"])
        void = sum(1 for r in rows if not r["hidden"]["pass"] and not r["control"]["pass"])
        classes = Counter(r["hidden"]["miss"] for r in counted)
        ok_cls = WRITE_OK if lv["cluster"] in WRITE_LEVERS else SPAN_OK if lv["cluster"] in SPAN_LEVERS else REACH_OK
        visible = all(c in ok_cls for c in classes)
        urows = [next(x for x in g["levers"] if x["id"] == lv["id"]) for _, g in unh]
        upass = sum(1 for r in urows if r["hidden"]["pass"])
        d = decide(n, k)
        gates = []
        if d.startswith("PROMOTE"):
            if ctl < n - 1:
                gates.append(f"control passed {ctl}/{n} (< n-1)")
            if not visible:
                gates.append(f"misses not mechanism-visible: {dict(classes)}")
            if len(urows) < 3 or upass < len(urows) - 1:
                gates.append(f"unhide arm: hidden item passed {upass}/{len(urows)} (needs >= n-1 of at least 3)")
            gates.append("needs misses in a second layout (block 2 repack)")
        res = {"n": n, "counted_misses": k, "control_pass": ctl, "void_control_failed": void, "miss_classes": dict(classes),
               "unhide_runs": len(urows), "unhide_hidden_pass": upass, "decision": d, "open_gates": gates}
        out["levers"][lv["id"]] = res
        print(f"{lv['id']:<4} {lv['cluster']:<4} counted misses {k}/{n} (control passed {ctl}/{n}, void {void}) "
              f"classes {dict(classes) or '-'} | unhide pass {upass}/{len(urows)} | {d}"
              + (f" | gates: {'; '.join(gates)}" if gates else ""))
    if a.json:
        json.dump(out, open(a.json, "w"), indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
