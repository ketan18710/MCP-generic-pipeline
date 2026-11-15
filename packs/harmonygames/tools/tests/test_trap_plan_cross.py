#!/usr/bin/env python3
"""P-9 calibration: trap_plan_check's cross-row checks on six back-filled designs, against the plan's expected results.

Prints one block per design and pins the measured outcome, so a change in the rules shows up. Exit 1 when a pinned
outcome or one of the plan's mechanical expectations (grouping, the page-1 rows) changes.
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "tools"))
import trap_plan_check as tpc  # noqa: E402

FIX = os.path.join(HERE, "fixtures", "trap_plan_cross")

PINNED = {
    "013v4.6": {"groups": 6, "codes": {"GROUP", "COMMON_STRATEGY"},
                "common": {"sender_sweep", "language_switch", "whole_dm_read"}, "cap": set()},
    "013v5": {"groups": 6, "codes": {"GROUP", "STRATEGY_CAP", "COMMON_STRATEGY"}, "common": {"whole_dm_read"},
              "cap": {"whole_dm_read"}},
    "012v2": {"groups": 5, "codes": {"GROUP", "COMMON_STRATEGY"}, "common": {"sender_sweep"}, "cap": set()},
    "011v5.0": {"groups": 6, "codes": {"GROUP", "COMMON_STRATEGY"}, "common": {"action_word_search"}, "cap": set()},
    "011v6": {"groups": 3, "codes": {"STRATEGY_CAP", "COMMON_STRATEGY"},
              "common": {"action_word_search", "sender_sweep"}, "cap": {"action_word_search"}},
    "009v0.6": {"groups": 4, "codes": {"GROUP"}, "common": set(), "cap": set()},
}


def main():
    cal = json.load(open(os.path.join(FIX, "calibration.json")))
    freq = json.load(open(os.path.join(FIX, "strategy_freq.json")))
    fails = []
    for d in cal["designs"]:
        rows = [dict(r) for r in d["rows"]]
        findings, info = tpc.cross_row(rows, freq, d["request_tags"])
        codes = {c for _, _, c, _ in findings}
        common = {m.split(",")[0] for _, _, c, m in findings if c == "COMMON_STRATEGY"}
        cap = {m.split(" ")[0] for _, _, c, m in findings if c == "STRATEGY_CAP"}
        groups = [t.split(", ") for _, t, c, _ in findings if c == "GROUP"]
        n_groups = int(info[0].split(" in ")[1].split()[0])
        counted = sum(r["kind"] == "counted" for r in rows)
        print(f"== {d['name']}  ({d['source']})")
        print("\n".join("   " + l for l in info))
        for lvl, trap, code, msg in findings:
            print(f"   {lvl} {code} {trap}: {msg}")
        print(f"   plan expects: {d['expect']}" + (f"; mine: {d['expect_mine']}" if d.get("expect_mine") else ""))
        if "expect_codes" in d:
            for code, tags in d["expect_codes"].items():
                got = common if code == "COMMON_STRATEGY" else cap
                if not set(tags) <= got:
                    fails.append(f"{d['name']}: expected {code} on {tags}, got {sorted(got)}")
        for g in d.get("expect_groups", []):
            if not any(set(g) <= set(x) for x in groups):
                fails.append(f"{d['name']}: expected one group holding {g}, got {groups}")
        merged = counted - n_groups
        verdict = []
        if d["name"] in ("011v5.0", "011v6", "009v0.6"):
            verdict.append("item 4 " + ("FLAGS: too strict as written, stays WARN (plan rule)" if common
                                        else "does not flag, as expected"))
            verdict.append(f"item 1 merges {merged} of {counted}" + (" (over half: loosen item 1, plan rule)"
                                                                     if merged > counted / 2 else ", within half"))
            if cap:
                verdict.append(f"item 3 (B5 cap) ERRORs on {sorted(cap)} for a design that passed its batch")
        if verdict:
            print("   calibration: " + "; ".join(verdict))
        p = PINNED[d["name"]]
        got = {"groups": n_groups, "codes": codes, "common": common, "cap": cap}
        for k in p:
            if p[k] != got[k]:
                fails.append(f"{d['name']}: pinned {k} {p[k]!r}, got {got[k]!r}")
    r = subprocess.run([sys.executable, os.path.join(REPO, "tools", "trap_plan_check.py"),
                        os.path.join(FIX, "013v5_trap_plan.md"), "--root", REPO], capture_output=True, text=True)
    weak = sorted(l.split(": ")[0].split(None, 2)[2].split(" (")[0] for l in r.stdout.splitlines()
                  if l.startswith("ERROR WEAK"))
    print(f"== 013v5 real table, P-9.2 page-1 fix and docs/BANK.md D2 (owner DM used alone): WEAK on {weak}")
    if weak != sorted(["T_JUL", "TH_RIB", "TH_SLOT", "TH_DAY", "TH_CRATE", "TH_STICK"]):
        fails.append(f"page-1 rows: got {weak}")
    print("test_trap_plan_cross: " + ("PASS" if not fails else "FAIL"))
    for f in fails:
        print("  " + f)
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
