#!/usr/bin/env python3
"""rubric_lock_check.py — Exact 5-field rubric row-hash lock verifier & Fix-List applicator.

Mirrors the platform's internal `pkg/tools/hg_rubric_ledger.py` row_hash:
  sha256(json.dumps({
    "title": norm(r["title"]),
    "weight": str(r["weight"]).strip(),
    "category": norm(r["category"]),
    "justification": norm(r["justification"]),
    "evidence": norm(r["evidence"]),
  }, ensure_ascii=True, sort_keys=True))[:16]

Key insight from Round 2 Audit (E2):
  Because the row hash covers ALL FIVE fields while the markdown report (`runN.md`)
  only prints `title` and `weight` in the Fix List (`-> "The Agent ..."`),
  modifying `justification` or `evidence` on a row that only needed a title/weight
  tweak breaks the hash and forces a re-review (`EDITED` / `NEW`) on the next `/rubric` run.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys

FIELDS = ("title", "weight", "category", "justification", "evidence")


def norm(val) -> str:
    if val is None:
        return ""
    return re.sub(r"\s+", " ", str(val)).strip()


def canonical_row(row: dict) -> dict:
    ann = row.get("annotations") or {}

    def field(name: str) -> str:
        val = (
            row.get("category", ann.get("rubric_category", ""))
            if name == "category"
            else row.get(name, ann.get(name, ""))
        )
        return " ".join(str(val if val is not None else "").split())

    graded = {name: field(name) for name in FIELDS}
    graded["category"] = graded["category"].lower()
    return graded


def row_hash(row: dict) -> str:
    """Exact match to pkg/tools/hg_rubric_ledger.py:row_hash and local_gate_check.py:row_hash."""
    payload = json.dumps(canonical_row(row), sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def title_weight_hash(row: dict) -> str:
    payload = json.dumps(
        {"title": norm(row.get("title", "")), "weight": str(row.get("weight", "")).strip()},
        ensure_ascii=True,
        sort_keys=True,
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]


def parse_fixlist_markdown(md_text: str) -> dict[int, dict]:
    """Extract Fix-List table rows from a /rubric markdown report (`runN.md`)."""
    fixes = {}
    for line in md_text.splitlines():
        s = line.strip()
        if not s.startswith("|"):
            continue
        parts = [p.strip() for p in s.split("|")[1:-1]]
        if len(parts) < 5 or not parts[0].isdigit():
            continue
        idx = int(parts[0])
        cat, wt, issue, fix_cell = parts[1], parts[2], parts[3], parts[4]
        checked = "(checked)" in fix_cell
        # Extract suggested title after `->`
        sug_title = None
        m_title = re.search(r'->\s*[`"]?(The Agent [^`"\n]+)[`"]?', fix_cell)
        if m_title:
            sug_title = norm(m_title.group(1).rstrip("`\""))
        # Extract suggested weight change if any, e.g. (weight 5 -> 3) or weight column
        sug_weight = None
        m_wt = re.search(r"\bweight\s+\d+\s*->\s*(\d+)", fix_cell, re.I)
        if m_wt:
            sug_weight = int(m_wt.group(1))
        elif "->" in wt:
            m_wcol = re.search(r"->\s*(\d+)", wt)
            if m_wcol:
                sug_weight = int(m_wcol.group(1))
        fixes[idx] = {
            "index": idx,
            "category": cat,
            "weight_col": wt,
            "issue": issue,
            "fix_cell": fix_cell,
            "checked": checked,
            "suggested_title": sug_title,
            "suggested_weight": sug_weight,
        }
    return fixes


def compare_rubrics(prev_rows: list[dict], curr_rows: list[dict], fixes: dict[int, dict] | None = None) -> dict:
    """Compare prev_rows and curr_rows under the exact 5-field hash and optional Fix List."""
    prev_by_hash = {}
    for idx, r in enumerate(prev_rows, 1):
        prev_by_hash.setdefault(row_hash(r), []).append(idx)

    locked = []
    edited_title_only = []
    edited_citation = []
    new_or_split = []
    unflagged_mutations = []

    for idx, r in enumerate(curr_rows, 1):
        h = row_hash(r)
        if h in prev_by_hash:
            locked.append(idx)
            continue
        if idx <= len(prev_rows):
            p = prev_rows[idx - 1]
            c_can = canonical_row(r)
            p_can = canonical_row(p)
            cit_changed = (
                c_can["category"] != p_can["category"]
                or c_can["justification"] != p_can["justification"]
                or c_can["evidence"] != p_can["evidence"]
            )
            if cit_changed:
                edited_citation.append(idx)
            else:
                edited_title_only.append(idx)
            if fixes is not None and idx not in fixes:
                unflagged_mutations.append(
                    {
                        "index": idx,
                        "reason": "row was NOT in Fix List but its 5-field hash changed",
                        "changed_fields": [f for f in FIELDS if c_can[f] != p_can[f]],
                    }
                )
        else:
            new_or_split.append(idx)

    # Check if any Fix-List row modified justification/evidence unnecessarily when issue was title/weight only
    unnecessary_citation_edits = []
    if fixes:
        for idx, fx in sorted(fixes.items()):
            if idx <= len(prev_rows) and idx <= len(curr_rows):
                p_can = canonical_row(prev_rows[idx - 1])
                c_can = canonical_row(curr_rows[idx - 1])
                issue_up = fx["issue"].upper()
                needs_citation = any(
                    kw in issue_up for kw in ("EVIDENCE", "JUSTIFICATION", "QUOTE", "FACT", "SOURCE", "CATEGORY")
                )
                if not needs_citation and (
                    c_can["justification"] != p_can["justification"] or c_can["evidence"] != p_can["evidence"]
                ):
                    unnecessary_citation_edits.append(idx)

    return {
        "prev_count": len(prev_rows),
        "curr_count": len(curr_rows),
        "locked_count": len(locked),
        "edited_title_only_count": len(edited_title_only),
        "edited_citation_count": len(edited_citation),
        "new_or_split_count": len(new_or_split),
        "unflagged_mutations": unflagged_mutations,
        "unnecessary_citation_edits": unnecessary_citation_edits,
        "locked_indices": locked,
    }


def apply_fixlist(prev_rows: list[dict], fixes: dict[int, dict]) -> tuple[list[dict], list[dict]]:
    """Apply (checked) title/weight fixes onto prev_rows without mutating justification/evidence."""
    out = [dict(r) for r in prev_rows]
    manual_needed = []
    applied = 0
    for idx, fx in sorted(fixes.items()):
        if idx < 1 or idx > len(out):
            manual_needed.append({"index": idx, "reason": "index out of range (split/added row)"})
            continue
        row = out[idx - 1]
        if fx["checked"] and fx["suggested_title"] and "SPLIT" not in fx["fix_cell"].upper():
            row["title"] = fx["suggested_title"]
            if fx["suggested_weight"] is not None:
                row["weight"] = fx["suggested_weight"]
            applied += 1
        else:
            manual_needed.append({"index": idx, "issue": fx["issue"], "fix_cell": fx["fix_cell"]})
    return out, manual_needed


def self_test() -> int:
    r1 = {
        "title": "The Agent sends a direct message to Lena Park.",
        "weight": 5,
        "category": " Critical",
        "justification": "Mode-B derived from Slack.",
        "evidence": "Slack DM `123`.",
    }
    r1_ws = {
        "title": "The Agent  sends a direct message to Lena Park. ",
        "weight": "5",
        "category": "Critical",
        "justification": "Mode-B  derived from Slack.",
        "evidence": "Slack DM `123`.",
    }
    assert row_hash(r1) == row_hash(r1_ws), "whitespace normalization must match hg_rubric_ledger.py"
    r1_cit = dict(r1, evidence="Slack DM `123` (updated).")
    assert row_hash(r1) != row_hash(r1_cit), "5-field hash must change when evidence changes"

    md = """
| # | Category | Weight | Issue | Fix (`->` exact replacement) |
|---|---|---|---|---|
| 1 | Critical | 5 | `TITLE_WORDING` | -> "The Agent sends a direct message to Lena Park with the summary." (checked) |
"""
    fixes = parse_fixlist_markdown(md)
    assert 1 in fixes and fixes[1]["checked"] is True
    updated, manual = apply_fixlist([r1], fixes)
    assert not manual
    assert updated[0]["title"] == "The Agent sends a direct message to Lena Park with the summary."
    assert updated[0]["evidence"] == r1["evidence"]

    # Verify byte-for-byte parity with pkg/tools/hg_rubric_ledger.py
    here = os.path.dirname(os.path.abspath(__file__))
    ledger_path = os.path.join(os.path.dirname(here), "docs/evals_v2/received_2026-10-11/pkg/tools/hg_rubric_ledger.py")
    if os.path.isfile(ledger_path):
        import importlib.util
        spec = importlib.util.spec_from_file_location("hg_rubric_ledger", ledger_path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        r_ann = {"annotations": {"title": "The Agent x.", "rubric_category": "OUTCOME", "justification": "j", "evidence": "e"}, "weight": 5}
        for sample in (r1, r1_ws, r1_cit, r_ann):
            assert row_hash(sample) == mod.row_hash(sample), "row_hash must equal hg_rubric_ledger.row_hash"

    print("self-test: PASS")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Verify 5-field rubric row-hash locking and apply (checked) Fix Lists.")
    ap.add_argument("--prev", help="Previous rubric JSON (submitted or platform candidate)")
    ap.add_argument("--curr", help="Current rubric JSON to verify")
    ap.add_argument("--report", help="Optional /rubric markdown report (runN.md) containing the Fix List table")
    ap.add_argument("--apply-fixlist", help="Apply (checked) fixes from runN.md onto --prev and write to --out")
    ap.add_argument("--out", help="Output rubric JSON for --apply-fixlist")
    ap.add_argument("--strict", action="store_true", help="Exit 1 if any non-Fix-List row changed hash")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args(argv)

    if args.self_test:
        return self_test()

    if args.apply_fixlist:
        if not args.prev or not args.out:
            ap.error("--apply-fixlist requires --prev and --out")
        prev_rows = json.load(open(args.prev, encoding="utf-8"))
        fixes = parse_fixlist_markdown(open(args.apply_fixlist, encoding="utf-8").read())
        updated, manual = apply_fixlist(prev_rows, fixes)
        json.dump(updated, open(args.out, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
        print(
            f"FIXLIST APPLY: {len(fixes) - len(manual)}/{len(fixes)} auto-applied (preserving justification/evidence); "
            f"{len(manual)} require manual DELTA edit -> {args.out}"
        )
        for m in manual[:10]:
            print(f"  MANUAL row #{m['index']}: {m.get('issue', m.get('reason', ''))}")
        return 0

    if not args.prev or not args.curr:
        ap.error("--prev and --curr are required (or use --self-test / --apply-fixlist)")

    prev_rows = json.load(open(args.prev, encoding="utf-8"))
    curr_rows = json.load(open(args.curr, encoding="utf-8"))
    fixes = parse_fixlist_markdown(open(args.report, encoding="utf-8").read()) if args.report else None
    res = compare_rubrics(prev_rows, curr_rows, fixes)

    status = "PASS"
    if res["unflagged_mutations"]:
        status = "FAIL"
    print(
        f"RUBRIC LOCK CHECK: {status} | prev={res['prev_count']} curr={res['curr_count']} | "
        f"LOCKED(unchanged)={res['locked_count']} EDITED_TITLE={res['edited_title_only_count']} "
        f"EDITED_CITATION={res['edited_citation_count']} NEW={res['new_or_split_count']}"
    )
    if res["unflagged_mutations"]:
        print(f"  ERROR: {len(res['unflagged_mutations'])} row(s) not in Fix List changed 5-field hash:")
        for u in res["unflagged_mutations"][:10]:
            print(f"    row #{u['index']}: changed {u['changed_fields']} ({u['reason']})")
    if res["unnecessary_citation_edits"]:
        print(
            f"  WARN: {len(res['unnecessary_citation_edits'])} Fix-List row(s) modified justification/evidence "
            f"when issue was title/weight only (triggers DELTA re-review): {res['unnecessary_citation_edits'][:15]}"
        )
    return 1 if (args.strict and status == "FAIL") else 0


if __name__ == "__main__":
    sys.exit(main())
