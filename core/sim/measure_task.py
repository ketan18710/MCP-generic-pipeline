#!/usr/bin/env python3
"""Local difficulty and spread measurement of a task before any platform step (gate 3.9m, AGENTS §3 stage 3, §8).

  python3 core/sim/measure_task.py <task folder> --persona <email> --difficulty easy|medium|hard [--runs 8]
      [--rubric <folder>/9_rubrics.json] [--prompt <folder>/6_prompt.txt] [--seed <folder>/5_seed.sql] [--harden]

1. Builds a template database from the base dump plus the task's seed (and 5_seed_harden.sql with --harden).
2. Runs N headless Opus 5.5 rollouts in the frozen setting C2 (clean env, default mode, effort medium; see
   docs/cleanup/PIPELINE_FIX_2026-11-15.md), in parallel.
3. Grades them with the calibrated local grader (99.7% cell agreement with the platform).
4. Runs with no write are invalid (the platform's rate is 0/36); they are re-run once.
5. Checks and writes <folder>/evidence/local_measure/REPORT_<seed8>.md ending in "LOCAL MEASURE: PASS <seed8>" or FAIL.
   - band: the local mean is at most the cap minus 10. The simulator is within ±10 on most tasks, but its worst
     back-test error was 24, so the platform pre-check still confirms.
   - spread (QC row 29): at least 2 failure patterns, none over half the valid runs, and all-fail rows at most a third
     of the mean loss.
   - tier: the mean local MCP calls are at least 125. Local calls ran 0.8–1.9× the platform's, with a median of about
     1.25×, against the Long-Horizon mean of 100+.
   - valid runs: at least 6.
"""
import argparse, concurrent.futures as cf, hashlib, json, os, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import pack  # noqa: E402
CFG = pack.load()
PGBIN = pack.pg_bin(CFG)
PGENV = pack.pg_env(CFG)
D = CFG.get("difficulty", {})
CAPS = {k: float(v) for k, v in D.get("caps", {"easy": 90, "medium": 85, "hard": 70}).items()}
MARGIN = float(D.get("band_margin", 10))
WALL_SHARE = float(D.get("max_wall_share", 1 / 3))
TIER_CALLS = float(D.get("tier_min_local_calls", 125))
BASE_DB = CFG.get("universe", {}).get("base_db") or sys.exit("project.json universe.base_db is not set")
MIN_VALID = int(D.get("min_valid_runs", 6))
# Which checks block the gate; the rest are reported as ADVISORY. HarmonyGames blocks on all five (QC row 29 is a
# platform rule there); a platform without a spread rule (StarPM) lists only the ones its own QC sets.
BLOCKING = set(D.get("blocking_checks", ["valid", "band", "spread", "walls", "tier"]))


def sh(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, env=PGENV)


def build_template(name, files):
    for _ in range(60):
        p = sh([f"{PGBIN}/createdb", "-T", BASE_DB, name])
        if p.returncode == 0:
            break
        if "already exists" in p.stderr:
            sh([f"{PGBIN}/dropdb", name]); continue
        time.sleep(3)
    for f in files:
        p = sh([f"{PGBIN}/psql", "-X", "-q", "-v", "ON_ERROR_STOP=1", "-d", name, "-f", f])
        if p.returncode:
            raise SystemExit(f"seed failed on {f}: {p.stderr[-400:]}")


def rollout(tpl, persona, prompt, out):
    subprocess.run([sys.executable, os.path.join(HERE, "rollout.py"), "--seed-db", tpl, "--persona", persona, "--prompt", prompt,
                    "--out", out, "--timeout-min", "60", "--effort", CFG.get("rollout", {}).get("effort", "medium")], cwd=REPO, capture_output=True)
    return json.load(open(os.path.join(out, "run_meta.json")))


class _Skip(Exception):
    pass


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder"); ap.add_argument("--persona", required=True)
    ap.add_argument("--difficulty", required=True, choices=sorted(CAPS)); ap.add_argument("--runs", type=int, default=8)
    ap.add_argument("--rubric"); ap.add_argument("--prompt"); ap.add_argument("--seed"); ap.add_argument("--harden", action="store_true")
    ap.add_argument("--rescore", action="store_true", help="reuse the saved runs (and grades_A.json if present); no new rollouts")
    a = ap.parse_args()
    F = os.path.abspath(a.folder)
    seed = a.seed or os.path.join(F, "5_seed.sql")
    rubric = a.rubric or os.path.join(F, "9_rubrics.json")
    prompt = a.prompt or os.path.join(F, "6_prompt.txt")
    files = [seed] + ([os.path.join(F, "5_seed_harden.sql")] if a.harden else [])
    seed8 = hashlib.sha256(b"".join(open(f, "rb").read() for f in files)).hexdigest()[:8]
    out = os.path.join(F, "evidence", "local_measure", seed8)
    os.makedirs(out, exist_ok=True)
    tpl = f"eptpl_{os.path.basename(CFG['_dir'])}_{seed8}"
    if a.rescore:
        valid, redo = [], []
        for i in range(1, a.runs + 1):
            d = os.path.join(out, f"run_{i}")
            for c in (d, d + "_rerun"):
                if os.path.exists(os.path.join(c, "run_meta.json")) and json.load(open(os.path.join(c, "run_meta.json"))).get("writes"):
                    valid.append(c); break
            if os.path.exists(d + "_rerun"):
                redo.append(d)
    else:
        build_template(tpl, files)
    try:
        if a.rescore:
            raise _Skip
        dirs = [os.path.join(out, f"run_{i}") for i in range(1, a.runs + 1)]
        with cf.ThreadPoolExecutor(a.runs) as ex:
            metas = list(ex.map(lambda d: rollout(tpl, a.persona, prompt, d), dirs))
        redo = [d for d, m in zip(dirs, metas) if not m.get("writes")]
        with cf.ThreadPoolExecutor(max(1, len(redo))) as ex:
            list(ex.map(lambda d: rollout(tpl, a.persona, prompt, d + "_rerun"), redo))
        valid = [d for d, m in zip(dirs, metas) if m.get("writes")] + \
                [d + "_rerun" for d in redo if json.load(open(os.path.join(d + "_rerun", "run_meta.json"))).get("writes")]
    except _Skip:
        pass
    finally:
        if not a.rescore:
            sh([f"{PGBIN}/dropdb", tpl])
    grades = os.path.join(out, "grades_A.json")
    if not (a.rescore and os.path.exists(grades)):
        subprocess.run([sys.executable, os.path.join(HERE, "grade.py"), "--rubric", rubric, "--runs"] + valid + ["--out", grades,
                    "--parallel", str(min(8, len(valid)))], cwd=REPO, capture_output=True)
    rub = json.load(open(rubric)); w = {f"R{i}": pack.row_weight(x) for i, x in enumerate(rub, 1)}; tot = sum(w.values())
    cells = json.load(open(grades))["cells"]
    fs = {k: frozenset(x for x in w if cells[k].get(x, {}).get("verdict") != "PASS") for k in cells}
    scores = {k: 100.0 * (tot - sum(w[x] for x in fs[k])) / tot for k in cells}
    mean = sum(scores.values()) / max(1, len(scores))
    groups = []
    for k in fs:
        for G in groups:
            if len(fs[k] ^ fs[G[0]]) < 2:
                G.append(k); break
        else:
            groups.append([k])
    allf = set.intersection(*[set(v) for v in fs.values()]) if fs else set()
    loss = sum(sum(w[x] for x in v) for v in fs.values()) / max(1, len(fs))
    wall = sum(w[x] for x in allf) / loss if loss else 0.0
    calls = [json.load(open(os.path.join(d, "run_meta.json"))).get("mcp_calls", 0) for d in valid]
    mc = sum(calls) / max(1, len(calls))
    cap = CAPS[a.difficulty]
    metric = D.get("metric", "mean_weighted_score")
    p1 = 100.0 * sum(1 for k in fs if not fs[k]) / max(1, len(fs))
    value = p1 if metric == "pass_at_1_all_rows" else mean
    checks = [
        ("valid", f"valid runs >= {MIN_VALID}", len(valid) >= MIN_VALID),
        ("band", f"band: local {metric} {value:.1f} <= cap {cap:.0f} - {MARGIN:.0f}", value <= cap - MARGIN),
        ("spread", f"spread: {len(groups)} patterns, largest {max((len(G) for G in groups), default=0)}/{len(fs)}",
         len(groups) >= 2 and max(len(G) for G in groups) * 2 <= len(fs)),
        ("walls", f"walls: all-fail rows carry {100 * wall:.0f}% of the mean loss (<= {100 * WALL_SHARE:.0f}%)", wall <= WALL_SHARE),
        ("tier", f"tier: mean local MCP calls {mc:.0f} >= {TIER_CALLS:.0f}", mc >= TIER_CALLS),
    ]
    ok = all(v for k, _, v in checks if k in BLOCKING)
    rep = [f"# Local measure, seed {seed8} ({'with harden' if a.harden else 'base'}), {time.strftime('%Y-%m-%dT%H:%M%z')}", "",
           f"Runs: {len(valid)} valid of {a.runs} (+{len(redo)} re-run). Scores: {', '.join(f'{scores[k]:.1f}' for k in sorted(scores))}. Mean {mean:.1f}%.",
           f"All-fail rows: {sorted(allf, key=lambda s: int(s[1:]))}. Calls: {calls}.", ""]
    rep += [f"- {('PASS' if v else 'FAIL') if k in BLOCKING else ('advisory ok' if v else 'ADVISORY')} {t}" for k, t, v in checks]
    rep += ["", f"LOCAL MEASURE: {'PASS' if ok else 'FAIL'} {seed8}"]
    path = os.path.join(F, "evidence", "local_measure", f"REPORT_{seed8}.md")
    open(path, "w").write("\n".join(rep) + "\n")
    print("\n".join(rep))


if __name__ == "__main__":
    main()
