#!/usr/bin/env python3
"""Print replay diffs for one tool: python3 tools/sim/show_diffs.py <report_dir> <tool> [N] [--status S]"""
import json
import os
import sys
import tempfile

if sys.argv[1:2] == ["--self-test"]:
    with tempfile.TemporaryDirectory() as t:
        open(os.path.join(t, "diffs.jsonl"), "w").write(json.dumps({"tool": "x", "status": "LEVER_DIFF", "run": "r", "seq": 1,
            "input": {}, "plat_len": 1, "sim_len": 2, "details": [["a", "value", "p | s"]]}) + "\n")
        import subprocess
        out = subprocess.run([sys.executable, __file__, t, "x"], capture_output=True, text=True).stdout
        assert "LEVER_DIFF r 1" in out and "a value p | s" in out, out
    print("show_diffs self-test: PASS")
    sys.exit(0)

d, tool = sys.argv[1], sys.argv[2]
n = int(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[3].isdigit() else 3
st = sys.argv[sys.argv.index("--status") + 1] if "--status" in sys.argv else None
k = 0
for line in open(f"{d}/diffs.jsonl"):
    r = json.loads(line)
    if r["tool"] != tool or (st and r["status"] != st):
        continue
    print(r["status"], r["run"], r["seq"], json.dumps(r["input"])[:300], f"plat_len={r['plat_len']} sim_len={r['sim_len']}")
    for p, kind, det in r["details"][:8]:
        print("   ", p, kind, det[:400])
    k += 1
    if k >= n:
        break
