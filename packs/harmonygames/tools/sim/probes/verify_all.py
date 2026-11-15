#!/usr/bin/env python3
"""Run every probe's self-test (each clones and drops its own sim_chk_* databases), plus the Sheets tools' unit test.

  python3 tools/sim/probes/verify_all.py            all probes under tools/sim/probes/<name>/ that have a grade.py
  python3 tools/sim/probes/verify_all.py <name> ...  only these
Exit 1 if any self-test fails. Each probe also checks that its probe.json sha8s match the overlay bytes on disk.
"""
import hashlib
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SIM = os.path.dirname(HERE)


def probes():
    return sorted(d for d in os.listdir(HERE) if os.path.exists(os.path.join(HERE, d, "grade.py"))
                  and os.path.exists(os.path.join(HERE, d, "probe.json")))


def sha8(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()[:8]


def main():
    names = sys.argv[1:] or probes()
    bad = []
    r = subprocess.run([sys.executable, "-c", "import sys; sys.path.insert(0, %r); from hgsim import sheets; sys.exit(sheets.self_test())" % SIM],
                       capture_output=True, text=True)
    print(r.stdout.strip() or r.stderr.strip())
    if r.returncode:
        bad.append("hgsim.sheets")
    r = subprocess.run([sys.executable, os.path.join(HERE, "tally.py"), "--self-test"], capture_output=True, text=True)
    print(r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr.strip())
    if r.returncode:
        bad.append("tally")
    for n in names:
        d = os.path.join(HERE, n)
        spec = json.load(open(os.path.join(d, "probe.json")))
        for fn, key in (("overlay.sql", "overlay_sha8"), ("unhide.sql", "unhide_sha8")):
            if sha8(os.path.join(d, fn)) != spec.get(key):
                print(f"probe {n}: {fn} sha8 {sha8(os.path.join(d, fn))} differs from probe.json {spec.get(key)} (rebuild)")
                bad.append(n)
        r = subprocess.run([sys.executable, os.path.join(d, "grade.py"), "--self-test"], capture_output=True, text=True)
        print((r.stdout + r.stderr).strip())
        if r.returncode:
            bad.append(n)
    print("verify_all:", "PASS" if not bad else f"FAIL {sorted(set(bad))}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
