#!/usr/bin/env python3
"""Cross-task pivot of attention.json: one line per class, mean open rate per task (records in brackets).

python3 pivot.py PEER [min_records]  -> ../out/pivot_<POP>.md
"""
import json
import os
import sys

OUT = os.path.join(os.path.dirname(__file__), "..", "out")
pop = sys.argv[1] if len(sys.argv) > 1 else "PEER"
mn = int(sys.argv[2]) if len(sys.argv) > 2 else 3
res = json.load(open(os.path.join(OUT, "attention.json")))
tasks = list(res)
keys = sorted({k for t in tasks for k in res[t]["agg"][pop]})
lines = [f"# Pivot, population {pop} (mean per-record full-open rate; records in brackets; '-' = under {mn} records)", "",
         "| class | " + " | ".join(tasks) + " | tasks under 30% | listed+part share (pooled) |",
         "|---|" + "---|" * (len(tasks) + 2)]
for k in keys:
    cells, low, lp, tot = [], 0, 0, 0
    for t in tasks:
        v = res[t]["agg"][pop].get(k)
        if not v or v["records"] < mn or v["mean_open"] is None:
            cells.append("-")
            continue
        cells.append(f"{100 * v['mean_open']:.0f}% ({v['records']})")
        low += v["mean_open"] < 0.30
        c = v["cells"]
        lp += c.get("listed", 0) + c.get("part", 0) + c.get("cut", 0)
        tot += sum(c.get(g, 0) for g in ("full", "cut", "part", "listed", "none"))
    if all(c == "-" for c in cells):
        continue
    lines.append(f"| {k.replace('|', ' · ').lstrip(' ·')} | " + " | ".join(cells) + f" | {low} | {100 * lp / tot if tot else 0:.0f}% |")
open(os.path.join(OUT, f"pivot_{pop}.md"), "w").write("\n".join(lines))
print("\n".join(lines))
