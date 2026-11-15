#!/usr/bin/env python3
"""Failure spread on local rollouts before any platform step: QC row 29 patterns and the wall share of the loss.

  python3 core/sim/spread_check.py --rubric 9_rubrics.json --grades grades_A.json --runs-dir <dir with run_N/run_meta.json>
PASS needs: at least 2 failure patterns (runs whose failed sets differ by fewer than 2 rows count as one), no pattern over
half of the valid runs, and all-fail rows carrying at most a third of the mean loss (AGENTS §8: many partial traps, never
a few walls). Runs with no write are invalid and left out.
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import pack  # noqa: E402
import argparse, json, os


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rubric", required=True); ap.add_argument("--grades", required=True); ap.add_argument("--runs-dir", required=True)
    ap.add_argument("--max-wall-share", type=float, default=1 / 3)
    a = ap.parse_args()
    r = json.load(open(a.rubric)); w = {f"R{i}": pack.row_weight(x) for i, x in enumerate(r, 1)}; tot = sum(w.values())
    g = json.load(open(a.grades))["cells"]
    valid = [k for k in g if json.load(open(os.path.join(a.runs_dir, k, "run_meta.json"))).get("writes", 0) > 0]
    fs = {k: frozenset(x for x in w if g[k].get(x, {}).get("verdict") != "PASS") for k in valid}
    groups = []
    for k in valid:
        for G in groups:
            if len(fs[k] ^ fs[G[0]]) < 2:
                G.append(k); break
        else:
            groups.append([k])
    allf = set.intersection(*[set(v) for v in fs.values()]) if fs else set()
    loss = sum(sum(w[x] for x in fs[k]) for k in valid) / max(1, len(valid))
    share = sum(w[x] for x in allf) / loss if loss else 0.0
    ok = len(groups) >= 2 and max(len(G) for G in groups) * 2 <= len(valid) and share <= a.max_wall_share and len(valid) >= 4
    print(f"valid runs {len(valid)}; patterns {len(groups)}, largest {max(len(G) for G in groups) if groups else 0}; "
          f"all-fail rows {sorted(allf, key=lambda s: int(s[1:]))} = {100 * share:.0f}% of mean loss")
    print(f"SPREAD CHECK: {'PASS' if ok else 'FAIL'}" + ("" if len(valid) >= 4 else " (fewer than 4 valid runs)"))


if __name__ == "__main__":
    main()
