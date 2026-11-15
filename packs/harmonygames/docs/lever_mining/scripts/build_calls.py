#!/usr/bin/env python3
"""Parse every run once into cache/calls/<sha>.json (tool calls with visible and full text)."""
import json
import os
import sys

import lm_common as L

out_dir = os.path.join(L.CACHE, "calls")
os.makedirs(out_dir, exist_ok=True)
runs = L.discover_runs(refresh="--refresh" in sys.argv)
bad = []
for r in runs:
    p = os.path.join(out_dir, r["sha"] + ".json")
    if os.path.exists(p):
        continue
    try:
        calls = L.load_calls(r["path"])
    except Exception as e:  # noqa
        bad.append((r["path"], repr(e)[:200]))
        continue
    json.dump(calls, open(p, "w"))
print(len(runs), "runs;", len(bad), "unparsed")
for b in bad:
    print("UNPARSED", b)
