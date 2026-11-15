#!/usr/bin/env python3
"""StarPM golden corpora from the archived platform trajectories (stdlib only), with core/sim/make_corpus.py semantics.

  python3 packs/starpm/tools/make_golden.py                 # every task in TASKS whose seeded DB exists
  python3 packs/starpm/tools/make_golden.py --task 6a62cca28baa8e61615012b4

For each task it reads the trajectories with `git -C <repo> show <ref>:<path>` (read only), saves a copy under
packs/starpm/universe/data/trajectories/<task>/ (git-ignored), and writes
- sim/golden_<short>.json: the Opus (Claude Code stream-json) runs, one entry per universe-server tool call with its
  recorded output: {run, tool, input, output, before_write, db, persona, model}, exactly the core corpus fields
  (model added). `output` is the tool_result content as recorded ({"result": "<json string>"}).
- sim/golden_<short>_gemini.json: the Gemini runs, converted separately (their harness differs): tool_use/tool_result
  events joined by tool_id; a successful output, which Gemini records bare, is wrapped as {"result": <output>} so
  core/sim/golden.py parses both corpora alike; an error output is kept raw with "is_error": true.
Rules:
- Only the universe server's tools are kept: Opus `mcp__mcp_<8 hex>__<tool>`, Gemini `mcp_mcp<8 hex>_<tool>`, prefix
  stripped. Other servers in the Opus init (peeragentsmcp) and built-ins (Read, Bash, Task...) are skipped.
- before_write: true until the run's first call to a tool in sim/write_tools.json (the explicit list, not verb guessing);
  the first write itself and everything after it are before_write false.
- The DB is the task's seeded copy built by load_universe.py --task (seed.sql sha8); the persona is the task's
  2_Persona.txt name as first.last@starpm.com, or, when that file is empty, the email of the Linear user the run's own
  outputs mark "isMe": true.
"""
import argparse, collections, hashlib, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PACK = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import load_universe as lu  # noqa: E402

SIM = os.path.join(PACK, "sim")
TRAJ = os.path.join(lu.DATA, "trajectories")
OPUS_RE = re.compile(r"^mcp__mcp_[0-9a-f]{8}__(.+)$")
GEM_RE = re.compile(r"^mcp_mcp[0-9a-f]{8}_(.+)$")
TASKS = {  # task -> corpus short name; the four with inject SQL first, then the changelog-only ones
    "6a62cca28baa8e61615012b4": "12b4",
    "hvac_readiness_signoff_6a62cca2": "hvac_readiness_signoff",
    "alamo_hvac_toofeasy_6a601ed7": "alamo_hvac_toofeasy",
    "makeready_closeout_11b_deferred_floor": "makeready_closeout",
    "6a601ed7c6008d15eb965fa4": "5fa4",
    "6a601ed7c6008d15eb965fce": "5fce",
    "6a6525cd79712508d8dafd7b": "fd7b",
    "6a6525cd79712508d8dafd97": "fd97",
    "6a5edd8f8ff3d52983052955": "2955",
    "6a5edd8f8ff3d52983052961": "2961",
    "6a5edd8f8ff3d52983052969": "2969",
}


def writes():
    d = json.load(open(os.path.join(SIM, "write_tools.json")))
    return set(d if isinstance(d, list) else d["write_tools"])


def persona_from_file(text, emails):
    for line in (text or "").splitlines():
        m = re.match(r"^\s*(?:Name:\s*)?([A-Z][a-z]+) ([A-Z][a-z]+)\b", line)
        if m and m.group(1) != "Persona":
            e = f"{m.group(1).lower()}.{m.group(2).lower()}@starpm.com"
            if e in emails:
                return e
    return None


def find_isme(o):
    if isinstance(o, dict):
        if o.get("isMe") is True and isinstance(o.get("email"), str):
            return o["email"]
        for v in o.values():
            r = find_isme(v)
            if r:
                return r
    elif isinstance(o, list):
        for v in o:
            r = find_isme(v)
            if r:
                return r
    return None


def inner(s):
    try:
        o = json.loads(s)
        if isinstance(o, dict) and isinstance(o.get("result"), str):
            return json.loads(o["result"])
        return o
    except Exception:
        return None


def opus_calls(traj):
    calls, out = {}, []
    for e in traj:
        if not isinstance(e, dict):
            continue
        if e.get("type") == "assistant":
            for x in e["message"].get("content", []):
                if x.get("type") == "tool_use":
                    calls[x["id"]] = (x["name"], x["input"])
        elif e.get("type") == "user" and isinstance(e.get("message", {}).get("content"), list):
            for x in e["message"]["content"]:
                if x.get("type") == "tool_result" and x.get("tool_use_id") in calls:
                    n, i = calls.pop(x["tool_use_id"])
                    m = OPUS_RE.match(n)
                    if not m:
                        continue
                    cc = x.get("content")
                    out.append((m.group(1), i, cc if isinstance(cc, str) else json.dumps(cc), bool(x.get("is_error"))))
    return out


def gemini_calls(traj):
    calls, out = {}, []
    for e in traj:
        if e.get("type") == "tool_use":
            calls[e["tool_id"]] = (e["tool_name"], e.get("parameters", {}))
        elif e.get("type") == "tool_result" and e.get("tool_id") in calls:
            n, i = calls.pop(e["tool_id"])
            m = GEM_RE.match(n)
            if not m:
                continue
            o = e.get("output")
            o = o if isinstance(o, str) else json.dumps(o)
            ok = e.get("status") == "success"
            out.append((m.group(1), i, json.dumps({"result": o}) if ok else o, not ok))
    return out


def build(task, short, W, emails):
    ref = lu.TASK_REFS.get(task, "v4-StarPM")
    base = f"{lu.TASKS_PATH}/{task}"
    seed = os.path.join(lu.SEEDS, task, "seed.sql")
    if not os.path.exists(seed):
        print(f"{task}: no seed.sql (run load_universe.py --task {task}); skipped")
        return None
    db = f"{lu.BASE_DB}_s{lu.sha8(seed)}"
    if not lu.db_exists(db):
        print(f"{task}: seeded DB {db} missing; skipped")
        return None
    persona = persona_from_file(lu.git_show(ref, f"{base}/2_Persona.txt"), emails)
    files = sorted(n for _, n in lu.git_ls(ref, f"{base}/Agent_Responses") if n.endswith("_Trajectory.json"))
    res = {}
    for model, reader in (("opus", opus_calls), ("gemini", gemini_calls)):
        corpus, per_run = [], {}
        for f in files:
            if f"/{model.capitalize()}/" not in f:
                continue
            raw = lu.git_show(ref, f)
            if not raw or not raw.strip():
                per_run[f] = "empty (errored run)"
                continue
            local = os.path.join(TRAJ, task, model.capitalize(), os.path.basename(f))
            os.makedirs(os.path.dirname(local), exist_ok=True)
            open(local, "w").write(raw)
            traj = json.loads(raw)
            calls = reader(traj)
            p = persona
            if not p:
                for _, _, o, _ in calls:
                    p = find_isme(inner(o))
                    if p:
                        break
            wrote = False
            for tool, inp, out, err in calls:
                if tool in W:
                    wrote = True
                c = {"run": os.path.relpath(local, PACK), "tool": tool, "input": inp, "output": out,
                     "before_write": not wrote, "db": db, "persona": p, "model": model}
                if err:
                    c["is_error"] = True
                corpus.append(c)
            per_run[f] = len(calls)
        name = f"golden_{short}.json" if model == "opus" else f"golden_{short}_gemini.json"
        if corpus:
            json.dump(corpus, open(os.path.join(SIM, name), "w"))
        res[model] = {"file": f"sim/{name}" if corpus else None, "runs": sum(1 for v in per_run.values() if isinstance(v, int)),
                      "calls": len(corpus), "before_write": sum(c["before_write"] for c in corpus),
                      "persona": sorted({c["persona"] or "?" for c in corpus}),
                      "by_tool": collections.Counter(c["tool"] for c in corpus if c["before_write"])}
        print(f"{task} [{model}] {res[model]['file']}: {res[model]['runs']} runs, {len(corpus)} calls, "
              f"{res[model]['before_write']} before the first write; db {db}; persona {res[model]['persona']}")
    return {"task": task, "short": short, "ref": ref, "db": db, **res}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--task", action="append")
    a = ap.parse_args()
    W = writes()
    q = "SELECT email FROM linear.linear_users UNION SELECT email FROM contacts.contacts"
    emails = set(lu.psql(lu.BASE_DB, q).stdout.split())
    out = []
    for t in a.task or TASKS:
        r = build(t, TASKS.get(t, t[-4:]), W, emails)
        if r:
            out.append(r)
    summ = os.path.join(SIM, "golden_index.json")
    old = json.load(open(summ)) if os.path.exists(summ) and a.task else []
    keep = {r["task"] for r in out}
    allr = [r for r in old if r["task"] not in keep] + out
    json.dump(allr, open(summ, "w"), indent=1, default=dict)
    print(f"index: {os.path.relpath(summ, PACK)} ({len(allr)} tasks)")


if __name__ == "__main__":
    main()
