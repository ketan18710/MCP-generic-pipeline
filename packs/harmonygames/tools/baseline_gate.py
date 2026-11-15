#!/usr/bin/env python3
"""baseline_gate.py — Mechanical Pre-Rubric Hardness, Call-Budget & Row-29 Anti-Clustering Gate.

Enforces the Two-Engine Architecture for Hard/Medium/Easy tasks BEFORE drafting `9_rubrics.json`
or spending paid `/rubric` runs:

  Engine 1 (Mean Anchor — Deep Decision Walls / D-units):
    2–4 cross-service conflict/override traps (5/6 or 6/6 misses with fair <=5-call reach
    and Form A trajectory citations) that anchor Mean WPR safely below the difficulty cap
    (QC V17 rows 27-28 for Opus 5.5: Hard <70%, design target about 50%; Medium <85%, about 65%; Easy <90%, about 70%;
    pass@1 at most 50% (3 of 6); no floor)
    and Pass@1 below cap (Hard <30%).
    NOTE: Because (W u A) ^ (W u B) = A ^ B, 6/6 wall rows cancel out completely in
    Row 29's symmetric-difference distance |failed(r1) ^ failed(r2)| >= 2.

  Engine 2 (Signature Splitter — Multi-Row Spread Units / S-units):
    >=4 independent partial-miss units (caught by 1/6 to 5/6 runs across >=3 retrieval axes)
    where EACH unit flips a legal >=2-row bundle across distinct deliverables (e.g., 1 plan-doc
    decision row + 1 ticket/DM action row, permitted by 3_Rubrics_Eval.md:459-460).
    Because each S-unit flips >=2 rows, any two runs differing on even 1 S-unit have
    |failed(r1) ^ failed(r2)| >= 2 and CANNOT merge under QC Row 29!

  Route 1 Divergence Scanner (--diverge):
    Scans `run_1..6/writes.json` and `trajectory.txt` for natural 1/6..5/6 action/entity splits
    already present in the 6 trajectories before touching `5_seed.sql`.
"""

from __future__ import annotations

import argparse
import collections
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import review_verify  # noqa: E402

BARS = {
    "easy": {"mean_cap": 90.0, "mean_target": 70.0, "pass1_cap": 50.0, "row29_cap": 50.0},
    "medium": {"mean_cap": 85.0, "mean_target": 65.0, "pass1_cap": 50.0, "row29_cap": 50.0},
    "hard": {"mean_cap": 70.0, "mean_target": 50.0, "pass1_cap": 50.0, "row29_cap": 50.0},
}

TIER_CALL_FLOORS = {
    "normal": 35,
    "long": 100,
}


def parsed_from_cells(run_names: list[str], weights: list[int], cells: list[list[bool]]) -> dict:
    rows = [{"n": i + 1, "weight": int(w), "title": f"R{i+1}"} for i, w in enumerate(weights)]
    runs = []
    completed = []
    for r_idx in range(len(run_names)):
        r_num = r_idx + 1
        failed = [i + 1 for i in range(len(cells)) if not cells[i][r_idx]]
        runs.append({"run": r_num, "total": len(rows), "passed": len(rows) - len(failed), "failed": failed})
        completed.append(r_num)
    return {
        "rows": rows,
        "runs": runs,
        "completed": completed,
        "runs_expected": len(run_names),
        "not_completed": [],
    }


def cells_from_parsed(parsed: dict) -> tuple[list[str], list[int], list[list[bool]]]:
    rows = sorted(parsed["rows"], key=lambda x: x["n"])
    done = sorted(
        [r for r in parsed["runs"] if r["run"] in parsed["completed"]],
        key=lambda x: x["run"],
    )
    run_names = [f"run_{r['run']}" for r in done]
    weights = [int(r["weight"]) for r in rows]
    failed_by_run = [set(r["failed"]) for r in done]
    cells = [
        [r["n"] not in failed_by_run[r_idx] for r_idx in range(len(done))]
        for r in rows
    ]
    return run_names, weights, cells


def evaluate_matrix(
    run_names: list[str],
    weights: list[int],
    cells: list[list[bool]],
    difficulty: str = "hard",
) -> dict:
    """Evaluate a criteria x runs boolean matrix under V3 difficulty and Row 29 merged rules."""
    diff = difficulty.lower()
    if diff not in BARS:
        raise ValueError(f"Unknown difficulty: {difficulty}")
    bar = BARS[diff]
    parsed = parsed_from_cells(run_names, weights, cells)
    stats = review_verify.metrics(parsed)
    stats["mean"] = stats["mean_wpr"]
    stats["exact_share"] = stats["share"]

    # Analyze row miss distribution (Engine 1 Walls vs Engine 2 Partial-Miss rows)
    n_runs = len(run_names)
    wall_rows = []
    partial_rows = []
    all_pass_rows = []
    sig_groups: dict[tuple[bool, ...], list[int]] = collections.defaultdict(list)

    for r_idx, row in enumerate(cells):
        misses = sum(1 for v in row if not v)
        if misses == n_runs:
            wall_rows.append(r_idx + 1)
        elif misses == 0:
            all_pass_rows.append(r_idx + 1)
        else:
            partial_rows.append(r_idx + 1)
            sig_groups[tuple(row)].append(r_idx + 1)

    total_w = sum(weights) or 1
    wall_w = sum(weights[i - 1] for i in wall_rows)
    partial_w = sum(weights[i - 1] for i in partial_rows)

    # Count how many distinct partial-miss failure signatures flip >=2 rows (Engine 2 S-units)
    multi_row_s_units = [
        {"signature": [int(v) for v in sig], "rows": rows, "row_count": len(rows)}
        for sig, rows in sig_groups.items()
        if len(rows) >= 2
    ]
    single_row_partials = [
        {"signature": [int(v) for v in sig], "rows": rows}
        for sig, rows in sig_groups.items()
        if len(rows) == 1
    ]

    # Pairwise symmetric difference matrix on failed sets
    failed_sets = [
        {i for i in range(len(cells)) if not cells[i][r]}
        for r in range(n_runs)
    ]
    close_pairs = []
    for a in range(n_runs):
        for b in range(a + 1, n_runs):
            sym_diff = len(failed_sets[a] ^ failed_sets[b])
            if sym_diff < 2:
                close_pairs.append(
                    {
                        "run_a": run_names[a],
                        "run_b": run_names[b],
                        "sym_diff": sym_diff,
                    }
                )

    errors = []
    warnings = []
    if stats["mean"] >= bar["mean_cap"]:
        errors.append(
            f"Row 28 FAIL: Mean WPR {stats['mean']:.1f}% >= {bar['mean_cap']:.0f}% ({diff} cap)"
        )
    elif stats["mean"] > bar["mean_target"]:
        warnings.append(
            f"Row 27 buffer thin: Mean WPR {stats['mean']:.1f}% > {bar['mean_target']:.0f}% design target "
            f"(under the cap: proceed; the target sizes the design only)"
        )

    if stats["pass_at_1"] > bar["pass1_cap"]:
        errors.append(
            f"Row 27 FAIL: Pass@1 {stats['pass_at_1']:.1f}% > {bar['pass1_cap']:.0f}% ({diff} cap)"
        )

    if stats["absorb_share"] > bar["row29_cap"]:
        errors.append(
            f"Row 29 FAIL (merged <2 diff neighborhood): {stats['absorb_share']:.1f}% > {bar['row29_cap']:.0f}% "
            f"(exact={stats['exact_share']:.1f}%, component={stats['component_share']:.1f}%, "
            f"close_pairs={[(p['run_a'], p['run_b'], p['sym_diff']) for p in close_pairs]})"
        )

    if len(multi_row_s_units) < 3 and n_runs >= 6:
        warnings.append(
            f"Engine 2 thin: only {len(multi_row_s_units)} partial-miss S-unit signature(s) flip >=2 rows "
            f"(recommend >=4 across >=3 retrieval axes so single-trap catches never merge under <2 diff)"
        )

    return {
        "difficulty": diff,
        "verdict": "FAIL" if errors else "PASS",
        "mean_wpr": round(stats["mean"], 2),
        "pass_at_1": round(stats["pass_at_1"], 2),
        "exact_share": round(stats["exact_share"], 2),
        "absorb_share": round(stats["absorb_share"], 2),
        "component_share": round(stats["component_share"], 2),
        "wall_row_count": len(wall_rows),
        "wall_weight_pct": round(100.0 * wall_w / total_w, 1),
        "partial_row_count": len(partial_rows),
        "partial_weight_pct": round(100.0 * partial_w / total_w, 1),
        "multi_row_s_unit_count": len(multi_row_s_units),
        "single_row_partial_count": len(single_row_partials),
        "all_fail_rows": wall_rows,
        "close_pairs_lt2": close_pairs,
        "errors": errors,
        "warnings": warnings,
    }


def extract_verifier_fail_notes(raw_path: str | None) -> dict[str, list[str]]:
    """Map folded criterion title -> list of per-run verifier Fail justifications from verifier_baseline_raw.txt."""
    if not raw_path or not os.path.isfile(raw_path):
        return {}
    raw_text = open(raw_path, encoding="utf-8", errors="replace").read()
    clean_text, _ = review_verify.collapse_mailto(raw_text)
    notes: dict[str, list[str]] = collections.defaultdict(list)
    for line in clean_text.splitlines():
        parts = line.split("\t")
        if len(parts) >= 3 and parts[1].strip() == "Fail":
            title_norm = re.sub(r"\s+", " ", parts[0]).strip()
            notes[title_norm].append(parts[2].strip())
    return notes


def build_af_json(
    rubrics_path: str,
    all_fail_indices: list[int],
    raw_verifier_path: str | None = None,
    trajectories_dir: str | None = None,
    existing_af_path: str | None = None,
) -> tuple[list[dict], list[str]]:
    """Build All-Fail (AF) justifications JSON sorted in exact platform screen order (Outcome 1..N, then Process 1..N)."""
    rubric_rows = json.load(open(rubrics_path, encoding="utf-8"))
    fail_notes = extract_verifier_fail_notes(raw_verifier_path)

    existing_by_title: dict[str, str] = {}
    if existing_af_path and os.path.isfile(existing_af_path):
        try:
            for item in json.load(open(existing_af_path, encoding="utf-8")):
                t_key = re.sub(r"\s+", " ", str(item.get("criterion") or item.get("title") or "")).strip()
                if t_key and item.get("justification"):
                    existing_by_title[t_key] = str(item["justification"]).strip()
        except Exception:
            pass

    # Platform screen order: Outcome rows in 1..N order first, then Process rows in 1..N order
    ordered_af = sorted(
        all_fail_indices,
        key=lambda r_num: (
            0 if str(rubric_rows[r_num - 1].get("category", "Outcome")).strip().lower() == "outcome" else 1,
            r_num,
        ),
    )

    # Optional trajectory check: verify whether any decider Slack ts in evidence was actually seen by the runs
    traj_blobs: dict[str, str] = {}
    if trajectories_dir and os.path.isdir(trajectories_dir):
        for r_dir in sorted(glob.glob(os.path.join(trajectories_dir, "run_*"))):
            tj = os.path.join(r_dir, "trajectory.json")
            if os.path.isfile(tj):
                traj_blobs[os.path.basename(r_dir)] = open(tj, encoding="utf-8", errors="replace").read()

    validity_warnings = []
    af_list = []
    ts_pat = re.compile(r"\b17\d{8}\.\d{6}\b")

    for screen_idx, r_num in enumerate(ordered_af, 1):
        r = rubric_rows[r_num - 1]
        title = str(r.get("title", "")).strip()
        title_norm = re.sub(r"\s+", " ", title).strip()
        cat = str(r.get("category", "Outcome")).strip().capitalize()
        wt = int(r.get("weight", 1))
        just_src = str(r.get("justification", "")).strip()
        ev_src = str(r.get("evidence", "")).strip()

        # Check if decider ts in evidence was seen in trajectories
        if traj_blobs:
            ev_ts = ts_pat.findall(ev_src)
            if ev_ts:
                seen_in = [rn for rn, blob in traj_blobs.items() if all(ts in blob for ts in ev_ts)]
                if len(seen_in) >= 3:
                    validity_warnings.append(
                        f"R{r_num}: all-fail row's evidence ts {ev_ts} appears in {len(seen_in)}/6 trajectories ({seen_in}) "
                        f"— verify this is a valid reasoning miss and not an unfair/over-specific rubric row"
                    )

        if title_norm in existing_by_title:
            af_just = existing_by_title[title_norm]
        else:
            # Strip leading work-kind prefix like "Multi-source reconciliation (5): "
            core_why = re.sub(r"^[A-Za-z -]+\(\d+\)\s*:\s*", "", just_src)
            first_sent = re.split(r"(?<=[.!?])\s+", core_why)[0].rstrip(".")
            run_notes = fail_notes.get(title_norm, [])
            if run_notes:
                sample_miss = re.split(r"(?<=[.!?])\s+", run_notes[0])[-1].rstrip(".")
                af_just = f"Valid all-fail: {first_sent}. Across all six runs, {sample_miss[0].lower() + sample_miss[1:] if sample_miss else 'none satisfied the requirement'}."
            else:
                af_just = f"Valid all-fail: {first_sent} ({ev_src.rstrip('.')}). None of the six runs retrieved the deciding record or satisfied this outcome."

        af_list.append({
            "screen_index": screen_idx,
            "row": r_num,
            "category": cat,
            "weight": wt,
            "criterion": title,
            "justification": af_just,
        })

    return af_list, validity_warnings


def parse_hte(hte_path: str) -> dict | None:
    """Extract Total Hours and the plain-text paragraph from 11_time_estimate.md."""
    if not hte_path or not os.path.isfile(hte_path):
        return None
    text = open(hte_path, encoding="utf-8", errors="replace").read()
    m_hr = re.search(r"\*\*(?:Total|Estimate):\s*(\d+(?:\.\d+)?)\s*hours?\.?\*\*", text, re.I)
    hours = m_hr.group(1) if m_hr else None
    paras = [p.strip() for p in text.split("\n\n") if p.strip()]
    # The typed paragraph is typically the last paragraph after "Typed into the field"
    typed = None
    for i, p in enumerate(paras):
        if "typed into the field" in p.lower() and i + 1 < len(paras):
            typed = paras[i + 1].strip()
            break
    if not typed and paras:
        typed = paras[-1]
    return {"path": hte_path, "hours": hours, "answer": typed, "chars": len(typed or "")}


def scan_divergences(runs_dir: str) -> dict:
    """Route 1 Scanner: find natural 1/6..5/6 write, value, strategy & entity divergences across run_1..6."""
    import strategy_freq

    run_dirs = sorted(
        d for d in glob.glob(os.path.join(runs_dir, "run_*")) if os.path.isdir(d)
    )
    n_runs = len(run_dirs)
    run_names = [os.path.basename(d) for d in run_dirs]

    entity_hits: dict[str, set[str]] = collections.defaultdict(set)
    write_targets: dict[str, set[str]] = collections.defaultdict(set)
    write_values: dict[str, set[str]] = collections.defaultdict(set)
    write_tool_counts: dict[str, dict[str, int]] = collections.defaultdict(lambda: {rn: 0 for rn in run_names})
    strategy_by_run: dict[str, list[str]] = {}

    id_pat = re.compile(r"\b(?:ENG|ZOM|ART|DES|EPI|PR|INC|DOC)-\d+\b|\bC0[A-Z0-9]{6,}\b")
    date_pat = re.compile(r"\b202[4-6]-\d{2}-\d{2}\b")
    write_verb_pat = re.compile(r"(?:post|send|create|update|append|comment|reply|share|forward|move|close|assign)", re.I)

    cfg_path = os.path.join(HERE, "strategy_freq_tasks.json")
    bank_handles = []
    if os.path.isfile(cfg_path):
        try:
            bank_handles = json.load(open(cfg_path, encoding="utf-8")).get("bank_handles", [])
        except Exception:
            pass

    for r_dir, r_name in zip(run_dirs, run_names):
        w_path = os.path.join(r_dir, "writes.json")
        t_path = os.path.join(r_dir, "trajectory.txt")
        tj_path = os.path.join(r_dir, "trajectory.json")
        blob = ""
        if os.path.isfile(w_path):
            w_txt = open(w_path, encoding="utf-8", errors="replace").read()
            blob += "\n" + w_txt
        if os.path.isfile(t_path):
            blob += "\n" + open(t_path, encoding="utf-8", errors="replace").read()
        if os.path.isfile(tj_path):
            tj_txt = open(tj_path, encoding="utf-8", errors="replace").read()
            blob += "\n" + tj_txt
            try:
                tj_obj = json.loads(tj_txt)
                events = []
                strategy_freq.walk(tj_obj, events)
                labels = strategy_freq.label_run(events, {}, bank_handles)[0]
                strategy_by_run[r_name] = [k for k, v in labels.items() if v]
                for kind, ev in events:
                    if kind != "use":
                        continue
                    tname = str(ev.get("name") or "")
                    if not write_verb_pat.search(tname):
                        continue
                    short_t = re.sub(r"^mcp__[^_]+__", "", tname)
                    write_tool_counts[short_t][r_name] += 1
                    inp = ev.get("input") if isinstance(ev.get("input"), dict) else {}
                    inp_str = json.dumps(inp, ensure_ascii=False)
                    for dt in date_pat.findall(inp_str):
                        write_values[f"{short_t}:date={dt}"].add(r_name)
                    for k_arg in ("assignee", "assigneeId", "to", "channel_id", "channel", "issue_id", "issueId", "dueDate", "due_date"):
                        if inp.get(k_arg):
                            val = str(inp[k_arg])[:40]
                            write_targets[f"{short_t}:{k_arg}={val}"].add(r_name)
            except Exception:
                pass

        for m in id_pat.findall(blob):
            entity_hits[m].add(r_name)

    partial_entities = [
        {"entity": ent, "caught_count": len(rset), "runs": sorted(rset)}
        for ent, rset in sorted(entity_hits.items())
        if 1 <= len(rset) < n_runs
    ]
    partial_entities.sort(key=lambda x: (-min(x["caught_count"], n_runs - x["caught_count"]), x["entity"]))

    partial_writes = [
        {"write_target": wt, "run_count": len(rset), "runs": sorted(rset)}
        for wt, rset in sorted(write_targets.items())
        if 1 <= len(rset) < n_runs
    ]
    partial_writes.sort(key=lambda x: (-min(x["run_count"], n_runs - x["run_count"]), x["write_target"]))

    partial_values = [
        {"write_value": wv, "run_count": len(rset), "runs": sorted(rset)}
        for wv, rset in sorted(write_values.items())
        if 1 <= len(rset) < n_runs
    ]
    partial_values.sort(key=lambda x: (-min(x["run_count"], n_runs - x["run_count"]), x["write_value"]))

    varying_tool_counts = {
        t: cnts for t, cnts in sorted(write_tool_counts.items()) if len(set(cnts.values())) > 1
    }

    return {
        "runs_dir": runs_dir,
        "run_count": n_runs,
        "strategy_by_run": strategy_by_run,
        "varying_write_tool_counts": varying_tool_counts,
        "partial_values_count": len(partial_values),
        "partial_values_top25": partial_values[:25],
        "partial_writes_count": len(partial_writes),
        "partial_writes_top25": partial_writes[:25],
        "partial_entities_count": len(partial_entities),
        "partial_entities_top25": partial_entities[:25],
    }


def self_test() -> int:
    run_names = [f"run_{i}" for i in range(1, 7)]

    # Case 1: Wall-heavy task with only 1 single-row partial trap (like Task 014's original failure mode)
    # 5 walls (6/6 fail), 10 all-pass rows, 1 single-row partial (missed by run_6 only)
    weights_bad = [5] * 16
    cells_bad = (
        [[False] * 6 for _ in range(5)]  # 5 walls -> cancel out in symmetric diff!
        + [[True] * 6 for _ in range(10)]  # 10 all-pass
        + [[True, True, True, True, True, False]]  # 1 single-row partial on run_6 -> sym_diff=1 < 2!
    )
    res_bad = evaluate_matrix(run_names, weights_bad, cells_bad, "hard")
    assert res_bad["verdict"] == "FAIL", "Must FAIL Row 29 when single-row partial merges into 100% cluster"
    assert res_bad["absorb_share"] == 100.0

    # Case 2: Two-Engine Hard task (like Task 014 baselines_v14)
    # - 5 walls (weight 5 each = 25 weight, 6/6 fail) -> anchors Mean WPR < 65%
    # - S1 (2 rows: doc + ticket, caught by run_4)
    # - S2 (2 rows: doc + ticket, caught by run_6)
    # - S3 (2 rows: Singular/dbt doc + ticket, caught by run_3 and run_5)
    # - S4 (2 rows: Firebase notice, missed by run_6)
    # - 8 all-pass rows (weight 5 each = 40 weight)
    weights_good = [5] * 21
    cells_good = (
        [[False] * 6 for _ in range(5)]  # Engine 1: 5 walls (all fail)
        + [[False, False, False, True, False, False]] * 2  # Engine 2 S1: 2-row bundle caught by run_4
        + [[False, False, False, False, False, True]] * 2  # Engine 2 S2: 2-row bundle caught by run_6
        + [[False, False, True, False, True, False]] * 2   # Engine 2 S3: 2-row bundle caught by run_3, run_5
        + [[True, True, True, True, True, False]] * 2      # Engine 2 S4: 2-row bundle missed by run_6
        + [[True] * 6 for _ in range(8)]                   # Base pass rows
    )
    res_good = evaluate_matrix(run_names, weights_good, cells_good, "hard")
    assert res_good["verdict"] == "PASS", f"Expected PASS on Two-Engine Hard matrix, got {res_good}"
    assert res_good["mean_wpr"] < 70.0
    assert res_good["pass_at_1"] == 0.0
    assert res_good["absorb_share"] <= 50.0, f"Expected absorb_share <= 50%, got {res_good['absorb_share']}"
    assert res_good["multi_row_s_unit_count"] == 4
    print("self-test: PASS")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Pre-rubric Two-Engine hardness and Row-29 gate.")
    ap.add_argument("--verifier", help="Saved verifier stub HTML/text or JSON matrix (via review_verify)")
    ap.add_argument("--matrix", help="JSON verifier matrix file")
    ap.add_argument("--rubrics", help="Optional 9_rubrics.json for weights when using --matrix")
    ap.add_argument("--difficulty", choices=sorted(BARS), default="hard")
    ap.add_argument("--diverge", help="Scan a runs directory (e.g. task/evidence/runs/baselines) for Route-1 divergences")
    ap.add_argument("--trajectories", help="Optional baselines directory to audit all-fail decider reach")
    ap.add_argument("--af-json", help="Output path for All-Fail (AF) justifications JSON in platform screen order")
    ap.add_argument("--hte", help="Path to 11_time_estimate.md to display Human Time Estimate hours & text on PASS")
    ap.add_argument("--json-out", help="Write JSON report to path")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args(argv)

    if args.self_test:
        return self_test()

    if args.diverge:
        d_res = scan_divergences(args.diverge)
        if args.json_out:
            json.dump(d_res, open(args.json_out, "w", encoding="utf-8"), indent=2)
        print(
            f"DIVERGENCE SCAN ({d_res['runs_dir']}, {d_res['run_count']} runs): "
            f"{d_res['partial_values_count']} write-date splits, "
            f"{d_res['partial_writes_count']} write-target splits, "
            f"{d_res['partial_entities_count']} partial-reach entities"
        )
        if d_res.get("strategy_by_run"):
            print("  [1] Strategy habits per run:")
            for rn, st_list in sorted(d_res["strategy_by_run"].items()):
                print(f"      {rn}: {', '.join(st_list) or 'none'}")
        if d_res.get("varying_write_tool_counts"):
            print("  [2] Varying write-tool call counts:")
            for t, cnts in d_res["varying_write_tool_counts"].items():
                print(f"      {t:28}: {cnts}")
        if d_res.get("partial_values_top25"):
            print("  [3] Top write-date splits (1/6..5/6):")
            for item in d_res["partial_values_top25"][:10]:
                print(f"      {item['write_value']:36} in {item['run_count']}/{d_res['run_count']}: {item['runs']}")
        if d_res.get("partial_writes_top25"):
            print("  [4] Top write-target/arg splits (1/6..5/6):")
            for item in d_res["partial_writes_top25"][:10]:
                print(f"      {item['write_target']:36} in {item['run_count']}/{d_res['run_count']}: {item['runs']}")
        for item in d_res["partial_entities_top25"][:8]:
            print(f"  [5] entity {item['entity']:12} caught by {item['caught_count']}/{d_res['run_count']}: {item['runs']}")
        return 0

    if not args.verifier and not args.matrix:
        ap.error("provide --verifier, --matrix, --diverge, or --self-test")

    if args.matrix:
        from pathlib import Path
        parsed = review_verify.load_matrix_json(
            Path(args.matrix),
            Path(args.rubrics) if args.rubrics else None,
            [],
            6,
        )
        run_names, weights, cells = cells_from_parsed(parsed)
    else:
        from pathlib import Path
        v_path = Path(args.verifier)
        if not v_path.exists():
            print(f"BASELINE GATE: no verifier stub {v_path}: save the verifier page whole first "
                  "(docs/templates/REVIEW_STUB.md; stage gate 6.1)")
            return 2
        if v_path.is_dir():
            folder = review_verify.resolve_folder(args.verifier)
            r_path = Path(args.rubrics) if args.rubrics else review_verify.pick_rubrics(folder)
            raw_path = folder / "evidence/verifier_baseline_raw.txt"
        else:
            raw_path = v_path
            r_path = Path(args.rubrics) if args.rubrics else v_path.parent.parent / "9_rubrics.json"
        parsed = review_verify.analyse(r_path, raw_path, "baseline", [], 6)
        run_names, weights, cells = cells_from_parsed(parsed)

    res = evaluate_matrix(run_names, weights, cells, args.difficulty)
    if args.json_out:
        json.dump(res, open(args.json_out, "w", encoding="utf-8"), indent=2)

    print(
        f"BASELINE GATE ({res['difficulty'].upper()}): {res['verdict']} | "
        f"Mean={res['mean_wpr']:.1f}% Pass@1={res['pass_at_1']:.1f}% | "
        f"Row29 exact={res['exact_share']:.1f}% merged(absorb)={res['absorb_share']:.1f}% component={res['component_share']:.1f}%"
    )
    print(
        f"  Engine 1 (Walls 6/6): {res['wall_row_count']} rows ({res['wall_weight_pct']:.1f}% weight) | "
        f"Engine 2 (Partial-miss): {res['partial_row_count']} rows ({res['partial_weight_pct']:.1f}% weight), "
        f"{res['multi_row_s_unit_count']} multi-row S-unit signature(s)"
    )
    for e in res["errors"]:
        print(f"  ERROR: {e}")
    for w in res["warnings"]:
        print(f"  WARN:  {w}")

    if res["verdict"] == "FAIL":
        print(
            "  NEXT ACTION: first the fair-row audit (AGENTS.md section 10): fix any row a correct answer fails, re-grade "
            "the same six runs. If every row is fair, the three branches of AGENTS.md section 8 (docs/BANK.md section "
            "6): from the cap to 6 points over it, switch on the pre-built harden step; further over, or Row 29 "
            "clustered, redesign. A seed append after the baselines reruns the whole chain and needs the user's go-ahead."
        )
        return 1

    # On PASS: generate AF JSON in platform screen order if there are all-fail rows
    raw_v_str = str(raw_path) if not args.matrix and "raw_path" in locals() else None
    r_str = str(r_path) if "r_path" in locals() and r_path else args.rubrics
    if res.get("all_fail_rows") and r_str and os.path.isfile(r_str):
        existing_af = None
        if raw_v_str:
            cand_af = sorted(glob.glob(os.path.join(os.path.dirname(os.path.dirname(raw_v_str)), "AF_justifications*.json")))
            if cand_af:
                existing_af = cand_af[-1]
        af_out = args.af_json or (
            os.path.join(os.path.dirname(os.path.dirname(raw_v_str)), "AF_justifications.json")
            if raw_v_str
            else None
        )
        af_list, val_warns = build_af_json(
            r_str, res["all_fail_rows"], raw_v_str, args.trajectories, existing_af
        )
        for vw in val_warns:
            print(f"  VALIDITY WARN: {vw}")
        if af_out:
            json.dump(af_list, open(af_out, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
            print(f"  ALL-FAIL JSON ({len(af_list)} rows in platform screen order): saved -> {af_out}")

    # On PASS: display Human Time Estimate hours & answer if available
    hte_file = args.hte
    if not hte_file and raw_v_str:
        # Look for 11_time_estimate.md in task root
        task_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(raw_v_str))))
        cand_hte = os.path.join(task_root, "11_time_estimate.md")
        if os.path.isfile(cand_hte):
            hte_file = cand_hte
    hte_info = parse_hte(hte_file) if hte_file else None
    if hte_info:
        print(f"\n=== HUMAN TIME ESTIMATE FORM (Share in chat & ask user to update now) ===")
        print(f"Hours: {hte_info['hours']} hours")
        print(f"Answer ({hte_info['chars']} chars, <2000 cap):\n{hte_info['answer']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
