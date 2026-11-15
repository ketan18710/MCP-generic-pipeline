#!/usr/bin/env python3
"""Grade runs with headless Claude Code graders (one grader process per run, in parallel), per GRADER_BRIEF.md.

  python3 core/sim/grade.py --rubric <rubric.json> --runs <dir_with_writes.md> [...] --out <grades.json>
      [--label A] [--model claude-opus-5-5] [--parallel 6]
Each run directory needs writes.md (rollout.py writes it; for platform trajectories use --from-trajectory). The merged
output has the grader-file shape score.py reads, with run keys run_1.. in the order given.
"""
import argparse, concurrent.futures as cf, hashlib, json, os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rollout  # noqa: E402


def grade_one(rubric, writes_md, label, model, workroot):
    work = tempfile.mkdtemp(prefix="grade_", dir=workroot)
    shutil.copy(rubric, os.path.join(work, "rubric.json"))
    shutil.copy(writes_md, os.path.join(work, "run_1.md"))
    shutil.copy(os.path.join(HERE, "GRADER_BRIEF.md"), os.path.join(work, "GRADER_BRIEF.md"))
    sha = hashlib.sha256(open(rubric, "rb").read()).hexdigest()
    prompt = (f"Follow GRADER_BRIEF.md in this folder exactly. The rubric is rubric.json (sha256 {sha}). There is one run: "
              f"run_1.md is its writes.md. Grade every row R1..R{len(json.load(open(rubric)))} for run_1 and write the JSON "
              f"to grades.json in this folder, grader label \"{label}\".")
    cmd = ["claude", "-p", prompt, "--model", model, "--restricted", "--tools", "Read,Write,Grep,Glob",
           "--allowedTools", "Read", "Write", "Grep", "Glob", "--output-format", "json"]
    p = subprocess.run(cmd, cwd=work, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=1800)
    out = os.path.join(work, "grades.json")
    if not os.path.exists(out):
        return None, f"no grades.json (rc {p.returncode}): {p.stdout[-300:]} {p.stderr[-300:]}"
    try:
        g = json.load(open(out))
        return g["cells"].get("run_1") or next(iter(g["cells"].values())), None
    except Exception as e:
        return None, f"bad grades.json: {e}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rubric", required=True)
    ap.add_argument("--runs", nargs="+", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--label", default="A")
    ap.add_argument("--model", default="claude-opus-5-5")
    ap.add_argument("--parallel", type=int, default=6)
    ap.add_argument("--from-trajectory", action="store_true", help="make writes.md from each run's trajectory.json first")
    a = ap.parse_args()
    workroot = os.path.join(os.path.dirname(os.path.abspath(a.out)), "_grading")
    os.makedirs(workroot, exist_ok=True)
    jobs = []
    for n, d in enumerate(a.runs, 1):
        tj = d if d.endswith(".json") else os.path.join(d, "trajectory.json")
        wm = os.path.join(d, "writes.md") if not d.endswith(".json") else ""
        if a.from_trajectory or not os.path.exists(wm):
            traj = json.load(open(tj))
            text, _ = rollout.write_list(traj)
            wm = os.path.join(workroot, f"run{n}_writes.md")
            open(wm, "w").write(text)
        jobs.append(wm)
    cells, errs = {}, {}
    with cf.ThreadPoolExecutor(a.parallel) as ex:
        futs = {ex.submit(grade_one, a.rubric, wm, a.label, a.model, workroot): i for i, wm in enumerate(jobs, 1)}
        for f in cf.as_completed(futs):
            i = futs[f]
            c, e = f.result()
            if c is None:
                errs[f"run_{i}"] = e
            else:
                cells[f"run_{i}"] = c
    json.dump({"grader": a.label, "rubric_sha256": hashlib.sha256(open(a.rubric, "rb").read()).hexdigest(),
               "runs": a.runs, "cells": dict(sorted(cells.items(), key=lambda kv: int(kv[0].split("_")[1]))), "errors": errs},
              open(a.out, "w"), indent=1)
    print(f"graded {len(cells)}/{len(jobs)}; errors {errs if errs else 0}")


if __name__ == "__main__":
    main()
