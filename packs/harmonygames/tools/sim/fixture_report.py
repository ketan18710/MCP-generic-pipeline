#!/usr/bin/env python3
"""Merge replay report folders into one per-family table (the fixture gate's evidence).

Usage: python3 tools/sim/fixture_report.py <replay_dir> [<replay_dir> ...] [--md]
       python3 tools/sim/fixture_report.py --self-test
Reads each folder's report.md family table and diffs.jsonl; prints the merged table (markdown with --md) and the
lever-diff kinds per family, so the gate can be read in one place.
"""
import json
import os
import re
import sys
from collections import Counter, defaultdict

COLS = ["EXACT", "EQUAL_NORM", "COSMETIC", "SPILL_OK", "LEVER_DIFF", "SPILL_DIFF", "SIM_ERROR", "PLATFORM_INFRA"]


def family_table(report_md):
    rows, hdr = {}, None
    for line in open(report_md):
        if line.startswith("| Family |"):
            hdr = [c.strip() for c in line.strip().strip("|").split("|")]
            continue
        if hdr and line.startswith("| ") and not line.startswith("|---"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if cells[0] == "Tool":
                break
            rows[cells[0]] = {h: int(v) for h, v in zip(hdr[1:], cells[1:]) if v.isdigit()}
        elif hdr and not line.strip():
            if rows:
                break
    return rows


def merge(dirs):
    fam = defaultdict(Counter)
    kinds = defaultdict(Counter)
    for d in dirs:
        for f, c in family_table(os.path.join(d, "report.md")).items():
            fam[f].update(c)
        p = os.path.join(d, "diffs.jsonl")
        if os.path.exists(p):
            for line in open(p):
                r = json.loads(line)
                if r["status"] in ("LEVER_DIFF", "SPILL_DIFF", "SIM_ERROR"):
                    for path, kind, _ in r["details"][:2]:
                        kinds[r["family"]][(r["tool"], re.sub(r"\.\d+", ".*", path), kind)] += 1
    return fam, kinds


def render(fam, kinds):
    L = ["| Family | Calls | " + " | ".join(COLS) + " | Lever-clean share |", "|---|---|" + "---|" * (len(COLS) + 1)]
    for f, c in sorted(fam.items()):
        n = c.get("Calls", sum(c.get(k, 0) for k in COLS))
        clean = sum(c.get(k, 0) for k in ("EXACT", "EQUAL_NORM", "COSMETIC", "SPILL_OK", "PLATFORM_INFRA"))
        L.append(f"| {f} | {n} | " + " | ".join(str(c.get(k, 0)) for k in COLS) + f" | {100 * clean / max(n, 1):.1f}% |")
    L.append("")
    for f in sorted(kinds):
        L.append(f"**{f}**: " + "; ".join(f"{n}× {t} `{p}` {k}" for (t, p, k), n in kinds[f].most_common(8)))
        L.append("")
    return "\n".join(L)


def self_test():
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        open(os.path.join(d, "report.md"), "w").write(
            "# x\n\n| Family | Calls | EXACT | LEVER_DIFF |\n|---|---|---|---|\n| Slack read | 3 | 2 | 1 |\n\n| Tool | Calls |\n")
        open(os.path.join(d, "diffs.jsonl"), "w").write(json.dumps(
            {"family": "Slack read", "tool": "slack_read_channel", "status": "LEVER_DIFF", "details": [["messages.3.ts", "value", ""]]}) + "\n")
        fam, kinds = merge([d, d])
        assert fam["Slack read"]["Calls"] == 6 and fam["Slack read"]["LEVER_DIFF"] == 2
        assert kinds["Slack read"][("slack_read_channel", "messages.*.ts", "value")] == 2
        assert "66.7%" in render(fam, kinds)
    print("fixture_report self-test: PASS")


if __name__ == "__main__":
    if sys.argv[1:2] == ["--self-test"]:
        self_test()
        sys.exit(0)
    dirs = [a for a in sys.argv[1:] if not a.startswith("--")]
    print(render(*merge(dirs)))
