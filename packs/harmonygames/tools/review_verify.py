#!/usr/bin/env python3
"""review_verify: the verifier arithmetic for an L1 review, runnable from anywhere.

The parsing tools live at the repo root and a review's data lives in its own folder, so the raw
commands need two different path prefixes and work from neither directory. This resolves both,
picks the right rubric set, and prints the QC gate table with the observed numbers filled in,
ready to paste into the review's 7_verifier.md.

    python3 tools/review_verify.py task/evidence/review_stub --difficulty medium   # QC V17 bars (default, --qc v3)
    python3 tools/review_verify.py review --difficulty easy --not-completed 5
    python3 tools/review_verify.py Archive/review_L1_005_task-6ac674e1 --qc v2
    python3 tools/review_verify.py Archive/review_L1_001 --qc v1
    python3 tools/review_verify.py review --difficulty hard --drop 12 --flip 3:7
    python3 tools/review_verify.py --self-test

Default bars (--qc v3, AGENTS.md §8), which are QC V17's for Opus 5.5 baselines: mean strictly under the
Difficulty mode's cap (row 28: Easy 90, Medium 85, Hard 70), at most 3 of 6 perfect runs (row 27: pass@1
at most 50%; the V3 guideline's looser line of 4 is printed beside it), at least 2 patterns with none
over half the failing runs (row 29), at most 2 errored runs (row 30). The buffer line says
whether the mean sits under the design target (cap - 20; no floor), between target and cap (proceed), or over.

--drop and --flip print the bands as QC will recompute them once it rules on the criteria: QC drops
a criterion it finds invalid and re-reads the runs ("3 runs pass when criteria 12 above is fixed"
failed a task as Too Easy), and a confirmed judge error reverses one decision in one run. The output
is marked ADJUSTED; the unadjusted run stays the record of what the platform showed.

Rubric set: <folder>/5_rubrics_edited.json when it exists, otherwise 5_author_rubrics.json. The
raw paste defaults to <folder>/evidence/verifier_baseline_raw.txt. The verifier page renders an
address in a criterion title as [addr](mailto:addr); those links are collapsed to the bare address
in a temporary copy before parsing, so the raw page is saved as copied and never rewritten.

Row numbers follow QC spec V17 (docs/qc/QC_SPEC.md), the same numbers as V2. --qc v2 keeps V2's single
mean bar (< 90%) for tasks scored under V2; --qc v1 uses the superseded V1 rows (docs/qc/v1/QC_SPEC.md)
for reviews scored before V2, such as L1_001. V17 also sets Opus 4.8 bars (mean < 75%, pass@1 at most
67%), which no option here applies: our baselines are Opus 5.5.
V1 and V2 count failure signatures differently. Row 29 (unchanged in V17) wants at least 2 distinct
patterns among failing rollouts, where two rollouts only differ if they differ on at least 2
rubric results. V1 row 30 wanted at least 3 distinct exact sets, and its worked example counted
an all-passing rollout as one. gate_matrix counts exact sets among failing rollouts only.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tempfile
from contextlib import contextmanager
from itertools import combinations
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
PARSE = REPO / "tools" / "verifier_parse.py"
MATRIX = REPO / "tools" / "gate_matrix.py"
FIXTURE = REPO / "tools" / "fixtures" / "review_smoke"

# Bars from the platform QC spec, keyed by that version's own row numbers. The default "v3" set is QC V17's
# Opus 5.5 bars (Oct 23, 2026): row 28's mean cap by the assigned Difficulty mode, strictly under (also
# docs/v3/DECISIONS_V3.md OC-60), and row 27's at most 3 of 6 perfect runs, with the V3 guideline's own line
# (Overall Task Flow section 14: 5 or more of 6 fails) printed beside it. "v2" is the V2 page (Oct 2, 2026).
CAPS = {"easy": 90.0, "medium": 85.0, "hard": 70.0}
BUFFER = 20.0  # user ruling 2026-11-07: the design target is about cap - 20, with no floor; only the cap gates the bands
BARS = {
    "v3": {
        "errors": (30, "Runs not completed (errored)", "<= 2"),
        "mean": (28, "Mean weighted pass rate", "< cap"),
        "pass1": (27, "Perfect runs (pass@1, Opus 5.5)", "<= 3"),
        "sigs": (29, "Distinct patterns (differ on >= 2)", ">= 2"),
        "share": ("29", "Largest signature share of failing runs", "<= 50%"),
    },
    "v2": {
        "errors": (30, "Runs not completed (errored)", "< 3"),
        "mean": (28, "Mean weighted pass rate", "< 90%"),
        "pass1": (27, "pass@1", "<= 50%"),
        "sigs": (29, "Distinct patterns (differ on >= 2)", ">= 2"),
        "share": ("29", "Largest signature share of failing runs", "<= 50%"),
    },
    "v1": {
        "errors": (35, "Runs not completed (errored)", "< 3"),
        "mean": (29, "Mean weighted pass rate", "< 75%"),
        "pass1": (28, "pass@1", "<= 67%"),
        "sigs": (30, "Distinct failure signatures", ">= 3"),
        "share": ("30", "Largest signature share of failing runs", "<= 50%"),
    },
}


MAILTO = re.compile(r"\[([^\[\]\s]+@[^\[\]\s]+)\]\(mailto:([^()\s]+)\)")
AUTOLINK = re.compile(r"\[([^\[\]\s@]+\.[^\[\]\s@]+)\]\(https?://([^()\s]+)\)")


def collapse_mailto(text: str) -> tuple[str, int]:
    """[addr](mailto:addr) and [domain](http://domain) back to the bare text; a link whose text
    differs from its target is left alone."""
    n = 0

    def plain(m: re.Match) -> str:
        nonlocal n
        if m.group(1).lower() != m.group(2).lower().rstrip("/"):
            return m.group(0)
        n += 1
        return m.group(1)

    return AUTOLINK.sub(plain, MAILTO.sub(plain, text)), n


@contextmanager
def plain_page(raw: Path):
    """The paste as the parser should read it: the file itself, or a temporary copy with its mailto
    links collapsed. Yields (path, links collapsed)."""
    text, n = collapse_mailto(raw.read_bytes().decode("utf-8"))
    if not n:
        yield raw, 0
        return
    with tempfile.TemporaryDirectory() as tmp:
        page = Path(tmp) / raw.name
        page.write_bytes(text.encode("utf-8"))
        yield page, n


def die(msg: str, code: int = 2) -> "NoReturn":  # type: ignore[valid-type]
    print(f"review_verify: {msg}", file=sys.stderr)
    raise SystemExit(code)


def resolve_folder(arg: str) -> Path:
    for cand in (Path(arg), Path.cwd() / arg, REPO / arg):
        if cand.is_dir():
            return cand.resolve()
    die(f"no such review folder: {arg}")


def pick_rubrics(folder: Path) -> Path:
    edited = folder / "5_rubrics_edited.json"
    author = folder / "5_author_rubrics.json"
    chosen = edited if edited.exists() else author
    if not chosen.exists():
        die(f"no rubric set in {folder.name}: expected 5_author_rubrics.json")
    try:
        data = json.loads(chosen.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        die(f"{chosen.name} is not valid JSON: {exc}")
    if not isinstance(data, list) or not data:
        die(
            f"{chosen.name} is still the empty template. Paste the author's rubric array into it "
            "before running the verifier arithmetic."
        )
    return chosen


def run(cmd: list[str]) -> tuple[int, str, str]:
    p = subprocess.run([sys.executable] + cmd, capture_output=True, text=True, cwd=REPO)
    return p.returncode, p.stdout, p.stderr


def patterns(failed_sets: list[tuple]) -> int:
    """QC row 29 (V2, unchanged in V17): how many failing rollouts pairwise differ on at least 2 rubric results.

    "Differ on at least 2" is not transitive, so the page leaves the exact count open when
    rollouts chain one criterion apart. The largest set whose members all differ pairwise is
    the count every reading agrees on as a floor, and the >= 2 bar only needs one such pair.
    Six rollouts at most, so brute force.
    """
    sets = [set(s) for s in failed_sets]
    for k in range(len(sets), 1, -1):
        for group in combinations(sets, k):
            if all(len(a ^ b) >= 2 for a, b in combinations(group, 2)):
                return k
    return min(len(sets), 1)


def absorb_share(failed_sets: list[tuple]) -> tuple[float, float]:
    """QC V17 Row 29 concentration with the < 2 criterion merge rule applied (QC_SPEC.md:494, 513).

    Returns (absorb_ball_pct, component_pct) over failing runs:
      - absorb_ball_pct: max over candidate centers S of |{ r : |failed(r) ^ S| < 2 }| / |failing|
      - component_pct:   largest connected component under edges |a ^ b| < 2, divided by |failing|
    """
    if not failed_sets:
        return 0.0, 0.0
    sets = [set(s) for s in failed_sets]
    n = len(sets)
    ball_max = max(sum(1 for r in sets if len(r ^ center) < 2) for center in sets)
    visited: set[int] = set()
    comp_max = 0
    for i in range(n):
        if i in visited:
            continue
        q = [i]
        visited.add(i)
        cnt = 0
        while q:
            cur = q.pop()
            cnt += 1
            for j in range(n):
                if j not in visited and len(sets[cur] ^ sets[j]) < 2:
                    visited.add(j)
                    q.append(j)
        comp_max = max(comp_max, cnt)
    return 100.0 * ball_max / n, 100.0 * comp_max / n


def adjust(parsed: dict, drop: list[int], flips: list[tuple[int, int]]) -> dict:
    """The bands as QC recomputes them once it rules on the criteria.

    drop:  criteria ruled invalid, removed from the set and from every run's failures.
    flips: (run, criterion) judge errors, the decision reversed in that run only.
    """
    known = {r["n"] for r in parsed["rows"]}
    for n in drop + [c for _, c in flips]:
        if n not in known:
            die(f"criterion {n} is not in the rubric set (1-{max(known)})")
    runs = {r["run"] for r in parsed["runs"]}
    for run_n, _ in flips:
        if run_n not in runs:
            die(f"run {run_n} has no graded block in the paste")
    parsed["rows"] = [r for r in parsed["rows"] if r["n"] not in drop]
    for r in parsed["runs"]:
        failed = set(r["failed"]) - set(drop)
        for run_n, c in flips:
            if r["run"] == run_n and c not in drop:
                failed ^= {c}
        r["total"] = len(parsed["rows"])
        r["failed"] = sorted(failed)
        r["passed"] = r["total"] - len(failed)
    return parsed


def parse_flip(s: str) -> tuple[int, int]:
    m = re.fullmatch(r"(\d+):(\d+)", s)
    if not m:
        die(f"--flip takes RUN:CRITERION, such as 3:12; got {s}")
    return int(m.group(1)), int(m.group(2))


def metrics(parsed: dict) -> dict:
    weight = {r["n"]: r["weight"] for r in parsed["rows"]}
    total = sum(weight.values())
    done = {r["run"]: r for r in parsed["runs"] if r["run"] in parsed["completed"]}

    per_run = {}
    for n, r in sorted(done.items()):
        lost = sum(weight[i] for i in r["failed"] if i in weight)
        per_run[n] = {
            "passed": r["passed"],
            "total": r["total"],
            "wpr": 100.0 * (total - lost) / total if total else 0.0,
            "failed": sorted(r["failed"]),
        }

    perfect = [n for n, v in per_run.items() if not v["failed"]]
    failing = [n for n, v in per_run.items() if v["failed"]]

    sig_failing = {tuple(per_run[n]["failed"]) for n in failing}
    sig_all = {tuple(per_run[n]["failed"]) for n in per_run}  # QC V1 row 30: empty set counts

    share = 0.0
    if failing:
        biggest = max(
            sum(1 for n in failing if tuple(per_run[n]["failed"]) == s) for s in sig_failing
        )
        share = 100.0 * biggest / len(failing)
    fail_tuples = [tuple(per_run[n]["failed"]) for n in failing]
    abs_share, comp_share = absorb_share(fail_tuples)

    all_fail = (
        [n for n in weight if all(n in per_run[r]["failed"] for r in per_run)] if per_run else []
    )

    return {
        "criteria": len(weight),
        "points": total,
        "per_run": per_run,
        "completed": len(per_run),
        "expected": parsed["runs_expected"],
        "not_completed": parsed["not_completed"],
        "mean_wpr": sum(v["wpr"] for v in per_run.values()) / len(per_run) if per_run else 0.0,
        "perfect": perfect,
        "pass_at_1": 100.0 * len(perfect) / len(per_run) if per_run else 0.0,
        "sig_failing": len(sig_failing),
        "sig_all": len(sig_all),
        "patterns": patterns(fail_tuples),
        "share": share,
        "absorb_share": abs_share,
        "component_share": comp_share,
        "all_fail": all_fail,
        "weight": weight,
    }


def verdict(ok: bool) -> str:
    return "yes" if ok else "NO"


def buffer_note(mean: float, difficulty: str) -> str:
    """Where a six-run mean sits against the mode's design target (cap - 20, no floor) and cap."""
    cap = CAPS[difficulty]
    target = cap - BUFFER
    if mean >= cap:
        return f"{mean:.1f}% is at or over the {difficulty} cap {cap:.0f}: the band fails; fix unfair rows, re-grade, else harden the universe"
    if mean > target:
        return (f"{mean:.1f}% is between the {difficulty} target {target:.0f} and cap {cap:.0f}: proceed, no redesign "
                "(the target sizes the design only)")
    return (f"{mean:.1f}% is at or under the {difficulty} target {target:.0f}: proceed if every all-fail row is "
            "justifiable and Row 29 passes (no floor)")


def report(m: dict, qc: str = "v3", difficulty: str | None = None) -> str:
    bars = BARS[qc]
    L: list[str] = []
    L.append(f"{m['criteria']} criteria, {m['points']} points, "
             f"{m['completed']} of {m['expected']} runs completed")
    if m["not_completed"]:
        L.append(f"  errored and excluded from every denominator: run(s) "
                 f"{', '.join(str(x) for x in m['not_completed'])}")
    L.append("")
    for n, v in m["per_run"].items():
        failed = ", ".join(str(x) for x in v["failed"]) or "-"
        L.append(f"  run {n}: {v['passed']}/{v['total']} passed, WPR {v['wpr']:5.1f}, failed {failed}")
    L.append("")

    errored = m["expected"] - m["completed"]
    if qc in ("v2", "v3"):
        sig_obs = f"{m['patterns']} ({m['sig_failing']} exact sets)"
        sig_ok = m["patterns"] >= 2
    else:
        sig_obs = (f"{m['sig_all']}" if m["sig_all"] == m["sig_failing"]
                   else f"{m['sig_all']} ({m['sig_failing']} excl. perfect)")
        sig_ok = m["sig_all"] >= 3
    if qc == "v3":
        cap = CAPS[difficulty]
        mean_bar = ("mean", (bars["mean"][0], f"{bars['mean'][1]} ({difficulty})", f"< {cap:.0f}%"))
        mean_ok = m["mean_wpr"] < cap
        pass_ok = len(m["perfect"]) <= 3
        pass_obs = f"{len(m['perfect'])} of {m['completed']}"
    else:
        mean_bar = ("mean", bars["mean"])
        mean_ok = m["mean_wpr"] < (90 if qc == "v2" else 75)
        pass_ok = m["pass_at_1"] <= (50 if qc == "v2" else 67)
        pass_obs = f"{m['pass_at_1']:.1f}% ({len(m['perfect'])} perfect)"
    abs_sh = m.get("absorb_share", m["share"])
    if qc in ("v2", "v3"):
        share_ok = abs_sh <= 50.0 and m["share"] <= 50.0
        share_obs = (f"{m['share']:.1f}%" if abs(abs_sh - m["share"]) < 0.05
                     else f"{m['share']:.1f}% ({abs_sh:.1f}% merged)")
    else:
        share_ok = m["share"] <= 50.0
        share_obs = f"{m['share']:.1f}%"
    checks = [
        (*bars["errors"], f"{errored} of {m['expected']}", errored < 3),
        (*mean_bar[1], f"{m['mean_wpr']:.1f}%", mean_ok),
        (*bars["pass1"], pass_obs, pass_ok),
        (*bars["sigs"], sig_obs, sig_ok),
        (*bars["share"], share_obs, share_ok),
    ]
    head = "QC V17 row" if qc == "v3" else f"QC {qc.upper()} row"
    L.append(f"  {head}  check                                      bar     "
             "observed                in band")
    for row, name, bar, obs, ok in checks:
        L.append(f"  {str(row):<10} {name:<41} {bar:<7} {obs:<23} {verdict(ok)}")
    L.append("")
    if qc == "v3":
        L.append(f"  V3 guideline's own pass@k line (5 or more of 6 perfect fails): {len(m['perfect'])} perfect, "
                 f"{verdict(len(m['perfect']) <= 4)}")
        L.append(f"  Buffer (target cap - 20, no floor): {buffer_note(m['mean_wpr'], difficulty)}")
        L.append("  Judge the bands only after every row is fair: fix unfair rows and re-grade first (V3 section 14).")
        L.append("")

    if qc in ("v2", "v3") and m["patterns"] != m["sig_failing"]:
        L.append(f"  Note: {m['sig_failing']} exact failing sets, but only {m['patterns']} of them "
                 "pairwise differ on at least 2")
        L.append("  rubric results, which is what QC row 29 counts as distinct patterns.")
        L.append("")
    if qc == "v1" and m["sig_all"] != m["sig_failing"]:
        L.append(f"  Note: the two signature counts differ because {len(m['perfect'])} run(s) "
                 "passed everything.")
        L.append("  QC V1 row 30's worked example counts an all-passing rollout as a distinct")
        L.append("  signature; gate_matrix counts only failing rollouts. Concentration is")
        L.append("  measured across failing rollouts either way.")
        L.append("")

    if m["all_fail"]:
        L.append("  All-fail rows (failed every completed run) - these need a Form A justification,")
        L.append("  and QC row 22 scores them: one invalid is a 3, two or more is a 2.")
        for n in m["all_fail"]:
            L.append(f"    criterion {n} (weight {m['weight'][n]})")
    else:
        L.append("  No all-fail rows. QC row 22 is an automatic 5 and Form A is NA.")
    L.append("")

    if qc in ("v2", "v3"):
        if m["perfect"]:
            L.append(f"  Row 14 tool-call count: take it from the 100% run, "
                     f"run(s) {', '.join(str(x) for x in m['perfect'])}.")
            if len(m["perfect"]) > 1:
                L.append("  The page says \"that run\" and does not say which one when there are")
                L.append("  several; record the count of each.")
        else:
            L.append("  Row 14 tool-call count: no run passed 100%, so it is the average across")
            L.append("  the 6 baseline rollouts.")
        L.append("  Bars: Normal 50-100, Long-Horizon 100-500+; below is a 2, above is a 3."
                 + (" V3 also fails an average below 15." if qc == "v3" else ""))
        L.append("  This tool cannot see tool calls: count them from the trajectories and fill")
        L.append("  row 14 of the table in 7_verifier.md by hand.")
    else:
        if m["perfect"]:
            L.append(f"  BRANCH: Golden available - run(s) {', '.join(str(x) for x in m['perfect'])} "
                     "passed everything.")
            L.append("  Inspect one before taking it: did it genuinely do the work its weight-5")
            L.append("  criteria claim? If yes, hinting is skipped.")
        else:
            L.append("  BRANCH: Silver - no perfect run, so the hint steps are required (QC V1 row 31).")
        L.append("")
        L.append("  Two gates this tool cannot see, both from the trajectories rather than the")
        L.append("  rubrics: QC V1 row 14 (average calls vs the assigned tier) and QC V1 row 27")
        L.append("  (average calls >= 15). Fill those two rows of the table in 7_verifier.md by hand.")
    return "\n".join(L)


def analyse(rubrics: Path, raw: Path, mode: str, not_completed: list[str], runs: int) -> dict:
    cmd = [str(PARSE), "--set", str(rubrics), "--mode", mode]
    if mode == "reference":
        cmd += ["--runs", str(runs)]
        for k in not_completed:
            cmd += ["--not-completed", k]
    with plain_page(raw) as (page, _):
        rc, out, err = run(cmd + [str(page)])
    if rc != 0:
        print(err.rstrip(), file=sys.stderr)
        die(
            "verifier_parse refused the paste, for the reason above. The three causes, in order "
            "of how often they happen:\n"
            "  - a truncated copy: re-select the whole results page, do not edit the file to "
            "make it parse\n"
            "  - the rubric set was edited after the platform graded it, so the titles no longer "
            "join: keep the graded titles in 5_author_rubrics.json and put the revision in "
            "5_rubrics_edited.json\n"
            "  - a run marked --not-completed still has graded rows: an errored rollout has "
            "none, so either drop the flag or paste the page in full"
        )
    return json.loads(out)


def self_test() -> int:
    rubrics = FIXTURE / "rubrics.json"
    raw = FIXTURE / "verifier_raw.txt"
    if not rubrics.exists() or not raw.exists():
        die(f"fixture missing under {FIXTURE}")
    m = metrics(analyse(rubrics, raw, "baseline", [], 6))
    expect = {
        "criteria": 4, "points": 12, "completed": 6,
        "mean_wpr": 70.8, "pass_at_1": 16.7,
        "sig_failing": 5, "sig_all": 6, "patterns": 3, "share": 20.0,
    }
    bad = []
    for k, want in expect.items():
        got = m[k]
        if isinstance(want, float):
            if abs(got - want) > 0.05:
                bad.append(f"{k}: expected {want}, got {got:.1f}")
        elif got != want:
            bad.append(f"{k}: expected {want}, got {got}")
    if m["all_fail"]:
        bad.append(f"all_fail: expected none, got {m['all_fail']}")
    if m["perfect"] != [1]:
        bad.append(f"perfect: expected [1], got {m['perfect']}")

    # The two worked examples in QC row 29 (unchanged in V17): two patterns, then a single one.
    worked = [
        ([(2, 4, 6), (4, 6, 8), (2, 4, 6), (4, 6, 8), (4, 6, 8), (2, 4, 6)], 2),
        ([(2, 4, 6), (4, 6), (2, 4, 6), (4, 6), (4, 6), (2, 4, 6)], 1),
    ]
    for i, (runs, want) in enumerate(worked, 1):
        if patterns(runs) != want:
            bad.append(f"QC row 29 example {i}: expected {want} patterns, got {patterns(runs)}")
    # Worked example 2: 3 runs fail (2,4,6) and 3 fail (4,6) -> exact share 50%, but under the <2 merge rule
    # all 6 merge into 1 pattern (absorb_share = 100%).
    if abs(absorb_share(worked[1][0])[0] - 100.0) > 0.05:
        bad.append(f"QC row 29 example 2 absorb_share: expected 100.0, got {absorb_share(worked[1][0])}")
    # The 3+1+1+1 trap: 3 runs fail (1,2,3), 1 run fails (1,2) (1-row diff), and 2 runs fail far sets (5,6) and (7,8).
    # Exact share is 3/6 = 50.0% and patterns() is 3, but the (1,2,3) neighborhood absorbs (1,2) -> 4/6 = 66.7% FAIL.
    trap_3_1 = [(1, 2, 3), (1, 2, 3), (1, 2, 3), (1, 2), (5, 6), (7, 8)]
    if abs(absorb_share(trap_3_1)[0] - 66.67) > 0.1:
        bad.append(f"3+1 neighborhood trap: expected 66.7% absorb_share, got {absorb_share(trap_3_1)}")
    # Task 014 verifier shape: 4 runs fail S=(1,3,17,18,29,32), run 6 fails S-{18}, run 5 fails (1,3,18) (differs by 3+ rows)
    # -> exact 4/6 = 66.7%, absorb 5/6 = 83.3%.
    t014_shape = [
        (1, 3, 17, 18, 29, 32),
        (1, 3, 17, 18, 29, 32),
        (1, 3, 17, 18, 29, 32),
        (1, 3, 17, 18, 29, 32),
        (1, 3, 18),
        (1, 3, 17, 29, 32),
    ]
    if abs(absorb_share(t014_shape)[0] - 83.33) > 0.1:
        bad.append(f"task 014 shape: expected 83.3% absorb_share, got {absorb_share(t014_shape)}")

    # QC recomputes the bands once it rules on a criterion: drop criterion 1 (weight 5), run 2's
    # only failure, and flip run 6's criterion 2 as a judge error, leaving run 6 failing 4 alone.
    adj = metrics(adjust(analyse(rubrics, raw, "baseline", [], 6), [1], [(6, 2)]))
    if adj["criteria"] != 3 or adj["points"] != 7:
        bad.append(f"adjust: expected 3 criteria / 7 points, got {adj['criteria']} / {adj['points']}")
    if adj["perfect"] != [1, 2]:
        bad.append(f"adjust: expected runs 1 and 2 perfect after the drop, got {adj['perfect']}")
    if adj["per_run"][6]["failed"] != [4]:
        bad.append(f"adjust: run 6 should fail only 4 after the flip, got {adj['per_run'][6]['failed']}")

    # The page as the platform renders it: criterion 4's address as a mailto link in all 6 runs.
    addr = "robert@harmonygames.co"
    with tempfile.TemporaryDirectory() as tmp:
        linked = Path(tmp) / "verifier_raw.txt"
        linked.write_bytes(raw.read_bytes().replace(addr.encode(), f"[{addr}](mailto:{addr})".encode()))
        if collapse_mailto(linked.read_text(encoding="utf-8"))[1] != 6:
            bad.append("mailto: expected 6 links collapsed on the linked fixture")
        lm = metrics(analyse(rubrics, linked, "baseline", [], 6))
        if lm != m:
            bad.append("mailto: the linked page should give the same bands as the plain one")
    kept = "[ops@harmonygames.co](mailto:robert@harmonygames.co)"
    if collapse_mailto(kept) != (kept, 0):
        bad.append("mailto: a link whose text is not its address should be left alone")

    # V3 per-mode caps, strictly under (OC-60): the fixture's 70.8% passes Easy and Medium and fails Hard.
    for diff, want in (("easy", "yes"), ("medium", "yes"), ("hard", "NO")):
        line = [x for x in report(m, "v3", diff).splitlines() if "Mean weighted pass rate" in x]
        if not line or not line[0].rstrip().endswith(want):
            bad.append(f"v3 {diff}: the fixture's 70.8% mean should read {want!r}: {line}")
    at_cap = dict(m, mean_wpr=85.0)
    if not [x for x in report(at_cap, "v3", "medium").splitlines() if "Mean weighted" in x and x.rstrip().endswith("NO")]:
        bad.append("v3 medium: a mean exactly at the 85% cap should fail (strictly under)")
    four = dict(m, perfect=[1, 2, 3, 4])
    rep4 = report(four, "v3", "easy")
    if not [x for x in rep4.splitlines() if "Perfect runs" in x and x.rstrip().endswith("NO")] \
            or "5 or more of 6 perfect fails): 4 perfect, yes" not in rep4:
        bad.append("v3: 4 perfect runs should fail QC V17 row 27 (<= 3) and pass the V3 guideline's line (<= 4)")
    notes = {d: buffer_note(v, d) for d, v in (("easy", 87.0), ("medium", 63.0), ("hard", 71.0))}
    notes["hard_between"] = buffer_note(55.0, "hard")
    if "between" not in notes["easy"] or "at or under" not in notes["medium"] or "at or over" not in notes["hard"] \
            or "between" not in notes["hard_between"]:
        bad.append(f"buffer notes: easy 87 between, medium 63 under target 65, hard 71 over the cap, hard 55 between "
                   f"target 50 and cap: {notes}")

    print(report(m, "v3", "medium"))
    print()
    print(report(m, "v2"))
    print()
    print(report(m, "v1"))
    print()
    if bad:
        for b in bad:
            print(f"SELF-TEST FAIL  {b}")
        return 1
    print("SELF-TEST PASS  the fixture's 9 known values, QC row 29's two worked examples, the "
          "same bands from a page with mailto links, and QC V17's per-mode caps (strictly under), its "
          "row 27 perfect-run line beside the V3 guideline's, and the buffer notes all reproduce.")
    return 0


def load_matrix_json(matrix_path: Path, rubrics_path: Path | None, not_completed: list[str], runs_expected: int) -> dict:
    """Load a pre-parsed verifier matrix JSON (or {run_id: [failed_rows]} map + rubrics JSON)."""
    data = json.loads(matrix_path.read_text(encoding="utf-8"))
    if isinstance(data, dict) and "rows" in data and "runs" in data:
        return data
    if rubrics_path is None or not rubrics_path.exists():
        die("--matrix without 'rows'/'runs' keys requires a valid rubric JSON file")
    rubric_list = json.loads(rubrics_path.read_text(encoding="utf-8"))
    rows = [{"n": i, "weight": int(r.get("weight", 1)), "title": r.get("title", "")}
            for i, r in enumerate(rubric_list, 1)]
    nc = {int(x) for x in not_completed}
    runs_dict = data.get("failed_by_run") or data.get("fails_by_run") or data if isinstance(data, dict) else {}
    runs_out = []
    completed = []
    for r_num in range(1, runs_expected + 1):
        if r_num in nc:
            continue
        raw_r = runs_dict.get(str(r_num), runs_dict.get(r_num))
        if raw_r is None:
            continue
        failed = sorted(int(x) for x in (raw_r.get("failed", raw_r) if isinstance(raw_r, dict) else raw_r))
        runs_out.append({"run": r_num, "total": len(rows), "passed": len(rows) - len(failed), "failed": failed})
        completed.append(r_num)
    return {
        "rows": rows,
        "runs": runs_out,
        "completed": completed,
        "not_completed": sorted(nc),
        "runs_expected": runs_expected,
    }


def main() -> int:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("folder", nargs="?", default="review", help="the review folder (default review/)")
    ap.add_argument("--raw", default="evidence/verifier_baseline_raw.txt",
                    help="raw paste, relative to the review folder")
    ap.add_argument("--matrix", help="JSON matrix file (bypasses raw text parser; for pre-rubric baseline gates)")
    ap.add_argument("--rubrics", help="explicit rubric JSON path when using --matrix")
    ap.add_argument("--json-out", help="write computed metrics + pass/fail booleans to this JSON path")
    ap.add_argument("--not-completed", action="append", default=[], metavar="N",
                    help="a rollout the platform reports as errored; repeat per run")
    ap.add_argument("--runs", type=int, default=6, help="rollouts fired (default 6)")
    ap.add_argument("--qc", choices=sorted(BARS), default="v3",
                    help="bars to score against (default v3, QC V17's Opus 5.5 bars, which need --difficulty; "
                         "v2 or v1 for older tasks)")
    ap.add_argument("--difficulty", choices=sorted(CAPS),
                    help="the assignment's Difficulty mode: sets the QC V17 row 28 mean cap (easy 90, medium 85, hard 70)")
    ap.add_argument("--drop", action="append", type=int, default=[], metavar="N",
                    help="recompute with criterion N removed, as QC does once it rules N invalid; repeat")
    ap.add_argument("--flip", action="append", default=[], metavar="RUN:N",
                    help="reverse criterion N's decision in run RUN (a confirmed judge error); repeat")
    ap.add_argument("--self-test", action="store_true", help="run against the bundled fixture")
    args = ap.parse_args()

    if args.self_test:
        return self_test()
    if not args.folder and not args.matrix:
        ap.print_usage()
        die("name a review folder, or pass --self-test")
    if args.qc == "v3" and not args.difficulty:
        die("QC V17 bars need --difficulty easy|medium|hard (the assignment's Difficulty mode); "
            "pass --qc v2 for a task scored under V2")

    mode = "reference" if args.not_completed else "baseline"
    flips = [parse_flip(f) for f in args.flip]
    if args.matrix:
        mpath = Path(args.matrix).resolve()
        rpath = Path(args.rubrics).resolve() if args.rubrics else None
        if rpath is None and args.folder:
            try:
                rpath = pick_rubrics(resolve_folder(args.folder))
            except SystemExit:
                rpath = None
        parsed = load_matrix_json(mpath, rpath, args.not_completed, args.runs)
        if args.drop or flips:
            parsed = adjust(parsed, args.drop, flips)
        m = metrics(parsed)
        print(report(m, args.qc, args.difficulty))
        if args.json_out:
            cap = CAPS[args.difficulty] if args.qc == "v3" else (90.0 if args.qc == "v2" else 75.0)
            errored = m["expected"] - m["completed"]
            out_data = {
                **m,
                "in_band": (
                    errored < 3
                    and m["mean_wpr"] < cap
                    and len(m["perfect"]) <= 3
                    and m["patterns"] >= 2
                    and m["share"] <= 50.0
                    and m["absorb_share"] <= 50.0
                ),
            }
            Path(args.json_out).write_text(json.dumps(out_data, indent=2) + "\n", encoding="utf-8")
        return 0

    folder = resolve_folder(args.folder)
    rubrics = pick_rubrics(folder)
    raw = folder / args.raw
    if not raw.exists():
        die(f"no raw paste at {raw.relative_to(REPO) if REPO in raw.parents else raw}")
    if not raw.read_text(encoding="utf-8").strip():
        die(
            f"{args.raw} is empty. Select all on the platform's results page and paste it in "
            "whole, tabs included."
        )

    parsed = analyse(rubrics, raw, mode, args.not_completed, args.runs)

    print(f"review   {folder.name}")
    print(f"rubrics  {rubrics.name}")
    print(f"paste    {args.raw}")
    links = collapse_mailto(raw.read_bytes().decode("utf-8"))[1]
    if links:
        print(f"mailto   {links} [addr](mailto:addr) links read as the bare address (the paste file is unchanged)")
    print(f"mode     {mode}")
    print(f"qc spec  {args.qc.upper()}" + (f", Difficulty mode {args.difficulty}" if args.qc == "v3" else ""))
    if args.drop or flips:
        print(f"ADJUSTED, not the platform's numbers: dropped {args.drop or '-'}; "
              f"flipped {', '.join(f'run {r} criterion {c}' for r, c in flips) or '-'}")
        parsed = adjust(parsed, args.drop, flips)
    print()
    m = metrics(parsed)
    print(report(m, args.qc, args.difficulty))
    if args.json_out:
        cap = CAPS[args.difficulty] if args.qc == "v3" else (90.0 if args.qc == "v2" else 75.0)
        errored = m["expected"] - m["completed"]
        out_data = {
            **m,
            "in_band": (
                errored < 3
                and m["mean_wpr"] < cap
                and len(m["perfect"]) <= 3
                and m["patterns"] >= 2
                and m["share"] <= 50.0
                and m["absorb_share"] <= 50.0
            ),
        }
        Path(args.json_out).write_text(json.dumps(out_data, indent=2) + "\n", encoding="utf-8")
    print()
    if args.drop or flips:
        print("-- gate_matrix skipped: it reads the raw paste, so its detail would not match the "
              "adjusted table --")
        return 0
    print("-- gate_matrix, for the per-row detail --")
    cmd = [str(MATRIX), "--set", str(rubrics), "--mode", mode]
    if mode == "reference":
        cmd += ["--runs", str(args.runs)]
        for k in args.not_completed:
            cmd += ["--not-completed", k]
    with plain_page(raw) as (page, _):
        rc, out, err = run(cmd + [str(page)])
    print(out.rstrip() or err.rstrip())
    return 0


if __name__ == "__main__":
    sys.exit(main())
