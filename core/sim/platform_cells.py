#!/usr/bin/env python3
"""A saved platform verifier page -> grader-format cells, so platform and local grades compare row by row.

  python3 core/sim/platform_cells.py <page.txt|md> <rubric.json> <out.json>
Rows are matched by title (mailto links collapsed, whitespace normalised). Unmatched titles are reported.
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pack  # noqa: E402


def norm(t):
    t = re.sub(r"\[([^\]]+)\]\(mailto:[^)]+\)", r"\1", t)
    t = t.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    return re.sub(r"\s+", " ", t).strip()


def parse(page, rubric):
    titles = [norm(pack.row_text(r)) for r in rubric]
    idx = {t: i for i, t in enumerate(titles, 1)}
    text = open(page, encoding="utf-8", errors="replace").read()
    parts = re.split(r"^\s*Run #(\d+)\s*$", text, flags=re.M)
    cells, unmatched = {}, set()
    for i in range(1, len(parts), 2):
        run = f"run_{int(parts[i])}"
        cells.setdefault(run, {})
        for line in parts[i + 1].splitlines():
            cols = line.split("\t")
            if len(cols) >= 2 and cols[1].strip() in ("Pass", "Fail"):
                t = norm(cols[0])
                k = idx.get(t)
                if k is None:
                    unmatched.add(t[:80])
                    continue
                cells[run][f"R{k}"] = {"verdict": cols[1].strip().upper(), "reason": (cols[2] if len(cols) > 2 else "")[:200]}
    return cells, unmatched


if __name__ == "__main__":
    page, rub, out = sys.argv[1:4]
    rubric = json.load(open(rub))
    cells, un = parse(page, rubric)
    json.dump({"grader": "platform", "cells": cells}, open(out, "w"), indent=1)
    print(f"runs {len(cells)}; cells per run {[len(v) for v in cells.values()]}; rubric rows {len(rubric)}; unmatched titles {len(un)}")
    for t in list(un)[:5]:
        print("  unmatched:", t)
