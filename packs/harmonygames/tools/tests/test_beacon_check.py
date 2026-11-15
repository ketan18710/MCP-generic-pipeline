#!/usr/bin/env python3
"""End-to-end beacon check through PGlite on a tiny base and seed (tools/tests/fixtures/beacon/)."""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
FIX = os.path.join(HERE, "fixtures", "beacon")

WANT = {"d_bare": "FAIL", "d_thread": "PASS", "d_top": "PASS", "gh82": "FAIL"}


def main():
    stats = os.path.join(tempfile.mkdtemp(), "stats.json")
    json.dump(json.load(open(os.path.join(FIX, "deciders.json")))["channel_stats"], open(stats, "w"))
    r = subprocess.run([sys.executable, os.path.join(REPO, "tools", "beacon_check.py"),
                        "--base", os.path.join(FIX, "base.sql"), "--seed", os.path.join(FIX, "seed.sql"),
                        "--deciders", os.path.join(FIX, "deciders.json"), "--channel-stats", stats],
                       capture_output=True, text=True)
    got = {}
    for line in r.stdout.splitlines():
        parts = line.split()
        if len(parts) > 2 and parts[1] in WANT:
            got[parts[1]] = parts[0]
    fails = [f"{k}: got {got.get(k)}, want {v}" for k, v in WANT.items() if got.get(k) != v]
    if r.returncode != 1:
        fails.append(f"exit {r.returncode}, want 1 (a FAIL is present)")
    print("test_beacon_check: " + ("PASS" if not fails else "FAIL"))
    for f in fails:
        print("  " + f)
    if fails:
        print(r.stdout + r.stderr)
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
