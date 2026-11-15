#!/usr/bin/env python3
"""Weighted score per run from a grader file ({"cells": {"run_1": {"R1": {"verdict": "PASS"|"FAIL"}}}}) and the rubric.

  python3 core/sim/score.py --rubric task/9_rubrics.json grader.json [more graders: cells must agree or are listed]
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import pack  # noqa: E402
import argparse, json


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rubric", required=True)
    ap.add_argument("graders", nargs="+")
    a = ap.parse_args()
    rub = json.load(open(a.rubric))
    w = {f"R{i}": pack.row_weight(r) for i, r in enumerate(rub, 1)}
    tot = sum(w.values())
    gs = [json.load(open(g))["cells"] for g in a.graders]
    runs = sorted(gs[0], key=lambda k: int(k.split("_")[-1]) if k.split("_")[-1].isdigit() else k)
    scores, fails = {}, {}
    for run in runs:
        pts, failed, split = 0, [], []
        for rid in w:
            vs = [g.get(run, {}).get(rid, {}).get("verdict", "FAIL").upper() for g in gs]
            if len(set(vs)) > 1:
                split.append(rid)
            if vs[0] == "PASS":
                pts += w[rid]
            else:
                failed.append(rid)
        scores[run] = 100.0 * pts / tot
        fails[run] = failed
        print(f"{run}: {scores[run]:.1f}%  failed {len(failed)}  splits {split if split else 0}")
    mean = sum(scores.values()) / len(scores)
    p1 = 100.0 * sum(1 for r in runs if not fails[r]) / len(runs)
    allf = [rid for rid in w if all(rid in fails[r] for r in runs)]
    print(f"MEAN {mean:.1f}% over {len(runs)} runs; pass@1 (every row passes) {p1:.1f}%; perfect {sum(1 for v in scores.values() if v >= 99.999)}; all-fail {allf}")


if __name__ == "__main__":
    main()
