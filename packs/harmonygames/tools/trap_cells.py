#!/usr/bin/env python3
"""trap_cells: one row per counted trap and run, and the rule that turns a warning into an error (OC-105, plan P-20).

    python3 tools/trap_cells.py task --verifier baselines=task/evidence/verifier/verifier_parsed.json \\
        [--verifier precheck=task/evidence/runs/precheck_1/hand_grade.json] [--task-id 014] [--out FILE]
    python3 tools/trap_cells.py --summary task/findings/trap_cells.csv Archive/*/findings/trap_cells.csv
    python3 tools/trap_cells.py --self-test

Inputs, all in the task folder:
- `3_design.md`: the TRAP PLAN's counted traps, their `Strategy tags` (when present), and what the design's checks
  flag on them now: `trap_plan_check` codes (WEAK, CARD, STYLE, GROUP, COMMON_STRATEGY, ...) and the reach routes.
- `findings/trap_rows.json`: `{"<trap>": [criterion numbers]}`, the rubric rows each counted trap decides.
- a verifier file per measurement, in `verifier_parse.py`'s format (`{run: {criterion: {"decision": "Pass"}}}`).
- `findings/ask_overlap_flags.json` (optional): `{"<trap>": ["A", "D", ...]}`, from `ask_overlap_check.py`.

A trap is **missed** in a run when any of its rows fails there (the trap bit), and **caught** when all pass. The CSV
holds task, design sha, trap, measurement, run, missed (1 or 0), the strategy tags the plan gave it, and the checks that
flagged it (`;`-separated; `-` for none).

`--summary` pools CSVs and applies OC-105 (b) to each check: it becomes an error only when, over at least 120
trap-run cells and at least five distinct flagged traps, the unflagged traps were missed at least twice as often as
the flagged ones, both over cells and over per-trap miss fractions (one value per trap). The user adopts each
promotion; this prints the evidence.
"""
import argparse
import csv
import glob
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
FIELDS = ["task", "design_sha", "trap", "measurement", "run", "missed", "strategy_tags", "flags"]
MIN_CELLS, MIN_TRAPS, RATIO = 120, 5, 2.0


def design_flags(design_text, root):
    """{trap: set(codes)} for the counted traps, and {trap: strategy tags}, from the design's own checks."""
    import trap_plan_check as tpc
    findings, _ = tpc.check(design_text, root=root)
    reach, _ = tpc.reach_check(design_text)
    lines = design_text.splitlines()
    plan = tpc.find_plan(lines)
    counted, tags = [], {}
    if plan:
        _, header, rows = plan
        col = {}
        for k, h in enumerate(header):
            name = tpc.plain(h).lower()
            for key, pat in tpc.COLUMNS + tpc.CROSS_COLUMNS:
                if key not in col and re.match(pat, name):
                    col[key] = k
                    break
        for r in rows:
            cell = lambda key: tpc.plain(r[col[key]]) if key in col and col[key] < len(r) else ""
            role = cell("counted").lower()
            if ("counted" in role and "not counted" not in role) or role == "yes":
                trap = cell("trap")
                counted.append(trap)
                tags[trap] = ";".join(tpc.parse_tags(cell("tags"))) if "tags" in col else ""
    flags = {t: set() for t in counted}
    for level, trap, code, _ in (findings or []) + [f for f in reach if f[1] != "-"]:
        for t in counted:
            if trap == t or t in [x.strip() for x in trap.split(",")]:
                flags[t].add(code if level == "ERROR" else code + "?")
    for level, trap, code, _ in findings or []:
        if trap == "-" and code == "STYLE":
            for t in counted:
                flags[t].add("STYLE?")
    return counted, flags, tags


def cells(task, verifiers, task_id=None, root=None):
    design = open(os.path.join(task, "3_design.md"), encoding="utf-8").read()
    sha = hashlib.sha256(design.encode()).hexdigest()[:8]
    rows_map = json.load(open(os.path.join(task, "findings", "trap_rows.json")))
    counted, flags, tags = design_flags(design, root or os.path.dirname(HERE))
    ao = os.path.join(task, "findings", "ask_overlap_flags.json")
    if os.path.isfile(ao):
        for t, rules in json.load(open(ao)).items():
            if t in flags:
                flags[t] |= {"OVERLAP_" + r for r in rules}
    missing = [t for t in counted if t not in rows_map]
    if missing:
        raise SystemExit(f"findings/trap_rows.json has no rows for counted traps: {', '.join(missing)}")
    out = []
    for name, path in verifiers:
        data = json.load(open(path))
        for run in sorted(data, key=lambda x: (len(str(x)), str(x))):
            grades = data[run]
            for t in counted:
                crit = [str(c) for c in rows_map[t]]
                got = [grades.get(c, {}).get("decision") for c in crit]
                if any(g is None for g in got):
                    continue
                missed = int(any(str(g).lower() != "pass" for g in got))
                out.append({"task": task_id or os.path.basename(os.path.abspath(task)), "design_sha": sha, "trap": t,
                            "measurement": name, "run": str(run), "missed": missed, "strategy_tags": tags.get(t, ""),
                            "flags": ";".join(sorted(flags[t])) or "-"})
    return out


def summary(paths):
    rows = []
    for p in paths:
        with open(p, newline="", encoding="utf-8") as f:
            rows += list(csv.DictReader(f))
    codes = sorted({c for r in rows for c in r["flags"].split(";") if c and c != "-"})
    lines = [f"{len(rows)} trap-run cells from {len(paths)} file(s); {len({(r['task'], r['trap']) for r in rows})} traps"]
    for code in codes:
        fl = [r for r in rows if code in r["flags"].split(";")]
        un = [r for r in rows if code not in r["flags"].split(";")]

        def rate(rs):
            return sum(int(r["missed"]) for r in rs) / len(rs) if rs else None

        def per_trap(rs):
            by = {}
            for r in rs:
                by.setdefault((r["task"], r["trap"]), []).append(int(r["missed"]))
            vals = [sum(v) / len(v) for v in by.values()]
            return (sum(vals) / len(vals) if vals else None), len(vals)
        rf, ru = rate(fl), rate(un)
        (pf, nf), (pu, _) = per_trap(fl), per_trap(un)
        ok_cells = rf is not None and ru is not None and ru >= RATIO * rf and ru > 0
        ok_traps = pf is not None and pu is not None and pu >= RATIO * pf and pu > 0
        enough = len(rows) >= MIN_CELLS and nf >= MIN_TRAPS
        verdict = "PROMOTE (user adopts)" if enough and ok_cells and ok_traps else (
            "stays WARN" if enough else f"stays WARN (needs {MIN_CELLS} cells and {MIN_TRAPS} flagged traps)")
        fmt = lambda x: "-" if x is None else f"{x:.2f}"
        lines.append(f"  {code:<18} flagged {len(fl):>4} cells / {nf:>2} traps, missed {fmt(rf)} (per trap {fmt(pf)}); "
                     f"unflagged missed {fmt(ru)} (per trap {fmt(pu)}): {verdict}")
    return lines


def write_csv(rows, path):
    if os.path.exists(path):
        raise SystemExit(f"{path} exists; never overwritten (save under a new name)")
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)


def self_test():
    import tempfile
    with tempfile.TemporaryDirectory(prefix="tc_") as d:
        task = os.path.join(d, "task")
        os.makedirs(os.path.join(task, "findings"))
        open(os.path.join(task, "3_design.md"), "w").write(
            "TASK SHAPE: read-led\n\n## Trap plan\n\n| Trap | Counted | Price | Reach | Strategy tags |\n|---|---|---|---|---|\n"
            "| T1 | counted | 0.4 | sender (3/90) | sender sweep |\n| T2 | counted | 0.4 | none | |\n"
            "| G1 | graded | 0 | | |\n")
        json.dump({"T1": [3, 4], "T2": [7], "G1": [9]}, open(os.path.join(task, "findings", "trap_rows.json"), "w"))
        ver = os.path.join(d, "v.json")
        P, F = {"decision": "Pass"}, {"decision": "Fail"}
        json.dump({"1": {"3": P, "4": P, "7": F, "9": F}, "2": {"3": P, "4": F, "7": F, "9": P}}, open(ver, "w"))
        rows = cells(task, [("baselines", ver)], "t")
        got = {(r["trap"], r["run"]): r["missed"] for r in rows}
        assert got == {("T1", "1"): 0, ("T1", "2"): 1, ("T2", "1"): 1, ("T2", "2"): 1}, got
        t1 = [r for r in rows if r["trap"] == "T1"][0]
        assert "REACH" in t1["flags"] and t1["strategy_tags"] == "sender_sweep", t1
        assert [r for r in rows if r["trap"] == "T2"][0]["flags"] in ("-", "PATH", "COLUMN"), rows
        out = os.path.join(d, "cells.csv")
        write_csv(rows, out)
        try:
            write_csv(rows, out)
            raise AssertionError("overwrote")
        except SystemExit:
            pass
        big = os.path.join(d, "big.csv")
        many = []
        for k in range(40):
            flagged = k < 10
            for run in range(6):
                many.append({"task": "x", "design_sha": "0", "trap": f"T{k}", "measurement": "b", "run": str(run),
                             "missed": int((not flagged) and run < 4), "strategy_tags": "",
                             "flags": "REACH" if flagged else "-"})
        write_csv(many, big)
        s = summary([big])
        assert any("REACH" in l and "PROMOTE" in l for l in s), s
        assert "stays WARN (needs" in summary([out])[-1], summary([out])
    print("self-test: PASS")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("task", nargs="?")
    ap.add_argument("--verifier", action="append", default=[], metavar="NAME=FILE",
                    help="a measurement: baselines=<verifier_parsed.json>, precheck=<hand grade in the same format>")
    ap.add_argument("--task-id", help="the task's id for the CSV (default: the folder name)")
    ap.add_argument("--out", help="default <task>/findings/trap_cells.csv")
    ap.add_argument("--summary", nargs="+", metavar="CSV", help="pool trap_cells.csv files and apply OC-105 (b)")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    if a.self_test:
        return self_test()
    if a.summary:
        paths = [p for s in a.summary for p in (glob.glob(s) or [s])]
        print("\n".join(summary(paths)))
        return 0
    if not a.task or not a.verifier:
        ap.error("a task folder and at least one --verifier NAME=FILE")
    vs = []
    for v in a.verifier:
        name, _, path = v.partition("=")
        if not path:
            ap.error(f"--verifier {v}: use NAME=FILE")
        vs.append((name, path))
    rows = cells(a.task, vs, a.task_id)
    out = a.out or os.path.join(a.task, "findings", "trap_cells.csv")
    write_csv(rows, out)
    print(f"{len(rows)} cells ({len({r['trap'] for r in rows})} counted traps x runs) -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
