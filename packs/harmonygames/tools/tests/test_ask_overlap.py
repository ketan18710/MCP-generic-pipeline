#!/usr/bin/env python3
"""Pins P-12's measured acceptance and validation on the saved cases, so a rule or tokenizer change shows up."""
import io
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
CASES = os.path.join(HERE, "fixtures", "ask_overlap", "cases.json")
POOLS = os.path.join(HERE, "fixtures", "frontload_task013", "queries", "proto_frontload")

EXPECTED = [
    "012v1/G2        expect flag  plan rules FAIL  plan + D PASS",
    "    caught by a search   6/9 flagged",
    "    held (missed)        1/7 flagged  [013v5/TH_DUST]",
    "    caught by a search   8/9 flagged",
    "    held (missed)        2/7 flagged  [013v4.6/T_JUL, 013v5/TH_DUST]",
    "    caught by a search   9/9 flagged",
    "ACCEPTANCE (plan rules as written) FAIL",
]


def main():
    tool = os.path.join(REPO, "tools", "ask_overlap_check.py")
    st = subprocess.run([sys.executable, tool, "--self-test"], capture_output=True, text=True)
    out = subprocess.run([sys.executable, tool, CASES, "--pools", POOLS, "--acceptance", "--quiet"],
                         capture_output=True, text=True).stdout
    fails = [] if st.returncode == 0 else ["self-test: " + st.stdout.strip()]
    fails += [f"missing line: {e!r}" for e in EXPECTED if e not in out]
    fails += [f"unexpected FAIL: {l.strip()}" for l in io.StringIO(out)
              if "plan rules FAIL" in l and "012v1/G2" not in l]
    fails += [f"plan + D FAIL: {l.strip()}" for l in io.StringIO(out) if "plan + D FAIL" in l]
    sys.path.insert(0, os.path.join(REPO, "tools"))
    import localdb
    if localdb.available("2025-10-01"):
        loc = subprocess.run([sys.executable, tool, CASES, "--localdb", "2025-10-01", "--persona",
                              "EMPLOYEE_0009_SLACK_ID", "--acceptance", "--quiet"], capture_output=True, text=True).stdout
        fails += [f"local dump, missing line: {e!r}" for e in EXPECTED if e not in loc]
        fails += [f"local dump, plan + D FAIL: {l.strip()}" for l in io.StringIO(loc) if "plan + D FAIL" in l]
        print("  (also checked on the local dump, 2025-10-01)")
    print("test_ask_overlap: " + ("PASS" if not fails else "FAIL"))
    for f in fails:
        print("  " + f)
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
