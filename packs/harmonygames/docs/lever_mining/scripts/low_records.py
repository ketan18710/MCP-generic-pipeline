#!/usr/bin/env python3
"""List seeded (or peer-relevant) records opened in full by under 30% of the runs that had them.

python3 low_records.py T015 [SEEDED|PEER] [svc]
"""
import collections
import json
import os
import sys

import lm_common as L
from report_attention import grp

task = sys.argv[1]
pop = sys.argv[2] if len(sys.argv) > 2 else "SEEDED"
svc = sys.argv[3] if len(sys.argv) > 3 else None
A = json.load(open(os.path.join(L.CACHE, f"attn_{task}.json")))
F = json.load(open(os.path.join(L.CACHE, f"features_{task}.json")))
present = {db: set(ks) for db, ks in A["db_records"].items()}
cnt = collections.defaultdict(collections.Counter)
for rk, run in A["runs"].items():
    for k in present[run["db"]]:
        cnt[k][grp(run["status"].get(k))] += 1
rows = []
for k, c in cnt.items():
    if c.get("unprobed"):
        continue
    n = sum(c.values())
    if pop == "SEEDED" and not F[k]["seeded"]:
        continue
    if pop == "PEER" and not c.get("full"):
        continue
    if svc and F[k]["svc"] != svc:
        continue
    if c.get("full", 0) / n < 0.30:
        r = A["records"][k]
        f = F[k]
        rows.append((c.get("full", 0) / n, k, n, dict(c), f, (r.get("subject") or r.get("name") or r.get("text_head") or "")[:90].replace("\n", " ")))
rows.sort(key=lambda x: (x[4]["svc"], x[0]))
for o, k, n, c, f, s in rows:
    tag = ",".join(f"{d}={f[d]}" for d in ("genre", "sender", "age", "position", "thread", "chan_kind", "format", "length", "language", "attachment") if d in f)
    print(f"{o * 100:3.0f}% n={n:2d} {c} | {tag} | {s}")
print(len(rows), "records")
