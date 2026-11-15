#!/usr/bin/env python3
"""Generic stage-gate runner: a pack's gates.json, checked in order, with the next action and who acts.

  python3 core/engine/gates.py --pack packs/<name> --task <task folder> [--var difficulty=hard] [--stage N] [--json]
  python3 core/engine/gates.py --self-test

gates.json: {"stages": [{"id": "3", "name": "Seed and prompt", "checks": [CHECK, ...]}, ...]}
CHECK: {"id": "3.9m", "what": "...", "who": "AGENT"|"USER", "kind": KIND, ...}
KINDs:
  file   "paths": [..]                      every path exists and is non-empty
  grep   "path": "..", "regex": ".."        the regex matches the file (any of several paths joined by "|")
  cmd    "cmd": "..", "pass": "<regex>"     the command's output matches pass (exit code ignored unless "exit0": true)
  json   "path": "..", "key": "a.b", "op": "<=|>=|==|!=|in", "value": X
  waiver handled for any check: a line "WAIVE <id>: <reason> (<user>, <YYYY-MM-DD>)" in <task>/WAIVERS.md skips it.
Variables in strings: {task} {pack} {core} {py} {seed8}, the artifact file names {seed} {prompt} {rubric}
(project.json artifacts), and any --var key=value or project.json "vars".
{seed8} is the first 8 hex of sha256 of the task's seed artifact (project.json artifacts.seed).
A failing check is never skipped: the first FAIL is the next action.
"""
import argparse, glob, hashlib, json, os, re, subprocess, sys, tempfile

CORE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
REPO = os.path.dirname(CORE)


def sha8(path):
    try:
        return hashlib.sha256(open(path, "rb").read()).hexdigest()[:8]
    except OSError:
        return "no-file"


def variables(pack, task, extra):
    cfg = json.load(open(os.path.join(pack, "project.json")))
    v = {"task": task, "pack": pack, "core": CORE, "py": sys.executable}
    v.update(cfg.get("vars", {}))
    art = cfg.get("artifacts", {})
    for k in ("seed", "prompt", "rubric"):  # {seed} {prompt} {rubric}: the pack's artifact file names
        if art.get(k):
            v[k] = art[k]
    seed = art.get("seed")
    v["seed8"] = sha8(os.path.join(task, seed)) if seed else "no-seed"
    v.update(extra)
    return v


def fill(s, v):
    return re.sub(r"\{(\w+)\}", lambda m: str(v.get(m.group(1), m.group(0))), s)


def waived(task, cid):
    p = os.path.join(task, "WAIVERS.md")
    if not os.path.exists(p):
        return None
    for line in open(p, encoding="utf-8", errors="replace"):
        m = re.match(rf"\s*-?\s*WAIVE {re.escape(cid)}:\s*(.+\(\S.*,\s*\d{{4}}-\d{{2}}-\d{{2}}\))", line)
        if m:
            return m.group(1)
    return None


def run_check(c, v):
    k = c.get("kind")
    if k == "file":
        miss = [fill(p, v) for p in c["paths"] if not (os.path.exists(fill(p, v)) and os.path.getsize(fill(p, v)) > 0)]
        return (not miss), ("missing: " + ", ".join(miss)) if miss else ""
    if k == "grep":
        rx = re.compile(fill(c["regex"], v), re.M)
        for p in fill(c["path"], v).split("|"):
            for f in glob.glob(p):
                if rx.search(open(f, encoding="utf-8", errors="replace").read()):
                    return True, f
        return False, f"no match for /{fill(c['regex'], v)}/ in {fill(c['path'], v)}"
    if k == "cmd":
        p = subprocess.run(fill(c["cmd"], v), shell=True, capture_output=True, text=True, cwd=REPO)
        out = (p.stdout or "") + (p.stderr or "")
        ok = bool(re.search(fill(c["pass"], v), out, re.M)) and (p.returncode == 0 or not c.get("exit0"))
        return ok, "" if ok else (out.strip().splitlines() or ["(no output)"])[-1][:200]
    if k == "json":
        try:
            o = json.load(open(fill(c["path"], v)))
        except Exception as e:
            return False, f"cannot read {fill(c['path'], v)}: {type(e).__name__}"
        for part in c["key"].split("."):
            o = o.get(part) if isinstance(o, dict) else None
        val, op = c.get("value"), c.get("op", "==")
        ok = {"<=": lambda: o is not None and o <= val, ">=": lambda: o is not None and o >= val, "==": lambda: o == val,
              "!=": lambda: o != val, "in": lambda: o in val}[op]()
        return ok, "" if ok else f"{c['key']} = {o!r}, needs {op} {val!r}"
    return False, f"unknown kind {k!r}"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--pack"); ap.add_argument("--task"); ap.add_argument("--var", action="append", default=[])
    ap.add_argument("--stage"); ap.add_argument("--json", action="store_true"); ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    if a.self_test:
        return self_test()
    pack, task = os.path.abspath(a.pack), os.path.abspath(a.task)
    cfg = json.load(open(os.path.join(pack, "project.json")))
    gates = json.load(open(os.path.join(pack, cfg.get("gates", "gates.json"))))
    v = variables(pack, task, dict(x.split("=", 1) for x in a.var))
    results, nxt = [], None
    for st in gates["stages"]:
        if a.stage and st["id"] != a.stage:
            continue
        for c in st["checks"]:
            w = waived(task, c["id"])
            if w:
                results.append((c, "WAIVED", w)); continue
            ok, why = run_check(c, v)
            results.append((c, "PASS" if ok else "FAIL", why))
            if not ok and nxt is None:
                nxt = c
    if a.json:
        print(json.dumps([{"id": c["id"], "status": s, "why": w} for c, s, w in results], indent=1))
    else:
        for c, s, w in results:
            print(f"  {s:6s} {c['id']:6s} {c.get('who', 'AGENT'):5s} {c['what']}" + (f"  [{w}]" if w and s != "PASS" else ""))
        print("GATES: " + (f"next: {nxt['id']} {nxt.get('who', 'AGENT')}: {nxt['what']}" if nxt else "all PASS"))
    return 1 if nxt else 0


def self_test():
    with tempfile.TemporaryDirectory() as d:
        pack, task = os.path.join(d, "pack"), os.path.join(d, "task")
        os.makedirs(pack); os.makedirs(task)
        json.dump({"artifacts": {"seed": "seed.sql"}}, open(os.path.join(pack, "project.json"), "w"))
        json.dump({"stages": [{"id": "1", "checks": [
            {"id": "1.1", "what": "seed exists", "kind": "file", "paths": ["{task}/seed.sql"]},
            {"id": "1.2", "what": "report names the seed", "kind": "grep", "path": "{task}/report.md", "regex": "PASS {seed8}"},
            {"id": "1.3", "what": "mean under cap", "kind": "json", "path": "{task}/m.json", "key": "mean", "op": "<=", "value": 60}]}]},
                  open(os.path.join(pack, "gates.json"), "w"))
        assert main(["--pack", pack, "--task", task]) == 1
        open(os.path.join(task, "seed.sql"), "w").write("BEGIN; COMMIT;\n")
        s8 = sha8(os.path.join(task, "seed.sql"))
        open(os.path.join(task, "report.md"), "w").write(f"LOCAL MEASURE: PASS {s8}\n")
        json.dump({"mean": 72}, open(os.path.join(task, "m.json"), "w"))
        assert main(["--pack", pack, "--task", task]) == 1  # 1.3 fails
        open(os.path.join(task, "WAIVERS.md"), "w").write("WAIVE 1.3: measured on the platform instead (ketan, 2026-11-15)\n")
        assert main(["--pack", pack, "--task", task]) == 0
    print("self-test: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
