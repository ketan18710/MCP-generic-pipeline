#!/usr/bin/env python3
"""One local rollout: headless Claude Code on the task prompt, with only the local hg MCP server, on a fresh copy of the
seeded dump. Saves the stream-json trajectory in the platform's export shape (a JSON list) and the write list the
graders read.

  python3 core/sim/rollout.py --seed-db hg_2025_10_01_s783b62fb --persona claire.morgan@harmonygames.co \
      --prompt task/6_prompt.txt --out <dir>/run_1 [--model 'claude-opus-5-5[1m]'] [--timeout-min 60] [--keep-db]

Safety: --restricted (no Bash or other code-running tools, user/project settings ignored, file tools confined to an
empty working directory plus the CLI's own tool-results folder), --strict-mcp-config (only the local hg server).
"""
import argparse, json, os, shutil, subprocess, sys, tempfile, time, uuid

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pack  # noqa: E402
CFG = pack.load()
PREFIX = pack.tool_prefix(CFG)
PGBIN = pack.pg_bin(CFG)
PGENV = pack.pg_env(CFG)
WRITE_WORDS = ("send", "create", "update", "reply", "post", "delete", "add", "upload", "move", "archive", "forward",
               "draft", "modify", "set", "remove", "patch", "insert", "write", "merge", "comment", "label", "assign",
               "batch_update", "copy", "share", "import", "trash")


def sh(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, env=PGENV, **kw)


def make_db(seed, name):
    for i in range(30):
        p = sh([f"{PGBIN}/createdb", "-T", seed, name])
        if p.returncode == 0:
            return
        if "being accessed by other users" not in p.stderr:
            raise SystemExit(f"createdb failed: {p.stderr.strip()}")
        time.sleep(2)
    raise SystemExit("createdb: template stayed busy for 60 s")


WRITES = pack.write_tools(CFG)


def is_write(name):
    short = pack.strip_prefix(name)
    if WRITES is not None:
        return short in WRITES
    verb = short.split("_", 1)[-1]
    return any(verb.startswith(w) for w in WRITE_WORDS)


def write_list(traj):
    calls, out, final = {}, [], ""
    for e in traj:
        if e.get("type") == "assistant":
            for x in e["message"].get("content", []):
                if x.get("type") == "tool_use":
                    calls[x["id"]] = x
        elif e.get("type") == "user" and isinstance(e.get("message", {}).get("content"), list):
            for x in e["message"]["content"]:
                if x.get("type") == "tool_result" and x["tool_use_id"] in calls:
                    c = calls[x["tool_use_id"]]
                    if pack.is_mcp(c["name"]) and is_write(c["name"]):
                        cc = x.get("content")
                        s = cc if isinstance(cc, str) else json.dumps(cc)
                        out.append((pack.strip_prefix(c["name"]), c["input"], bool(x.get("is_error")), s[:600]))
        elif e.get("type") == "result":
            final = e.get("result") or ""
    lines = ["# Every write the agent made, with its arguments and whether the tool returned an error, and the final response", ""]
    for i, (n, a, err, res) in enumerate(out, 1):
        lines.append(f"## Write {i}: {n} ({'error' if err else 'ok'})")
        for k, v in a.items():
            lines.append(f"{k}: {v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)}")
        lines.append(f"result: {res}")
        lines.append("")
    lines += ["## Final response", final, ""]
    return "\n".join(lines), len(out)


BUILTINS = ["Read", "Grep", "Glob", "Write", "Edit", "Task", "TodoWrite"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed-db", required=True)
    ap.add_argument("--persona", required=True)
    ap.add_argument("--prompt", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--model", default=CFG.get("rollout", {}).get("model", "claude-opus-5-5[1m]"))
    ap.add_argument("--now", default=CFG.get("universe", {}).get("clock", "2025-10-01T07:00:00Z"))
    ap.add_argument("--timeout-min", type=float, default=60)
    ap.add_argument("--keep-db", action="store_true")
    ap.add_argument("--effort", default=CFG.get("rollout", {}).get("effort", ""), help="pass --effort to the CLI (low, medium, high, xhigh, max); empty = CLI default")
    ap.add_argument("--permission-mode", default=CFG.get("rollout", {}).get("permission_mode", "default"))
    a = ap.parse_args()

    out = os.path.abspath(a.out)
    os.makedirs(out, exist_ok=True)
    tag = f"eprun_{os.path.basename(CFG['_dir'])}_" + uuid.uuid4().hex[:10]
    # The run's working folder lives outside every git repository. Inside one, the CLI puts that repository's git
    # status, recent commit subjects and git user name into the agent's system prompt (lesson SIM-17).
    work = tempfile.mkdtemp(prefix="ep_cwd_", dir=os.environ.get("EP_ROLLOUT_TMP") or tempfile.gettempdir())
    if subprocess.run(["git", "-C", work, "rev-parse", "--is-inside-work-tree"], capture_output=True, text=True).stdout.strip() == "true":
        raise SystemExit(f"rollout working folder {work} is inside a git repository; set EP_ROLLOUT_TMP outside any repo")
    state = os.path.join(out, "state")
    for d in (work, state):
        os.makedirs(d, exist_ok=True)
    make_db(a.seed_db, tag)
    mcp = {"mcpServers": {pack.server_name(CFG): {"command": sys.executable, "args": [os.path.join(HERE, "server.py")],
                                 "env": {"EP_PACK": CFG["_dir"], "PGHOST": PGENV["PGHOST"], "PGPORT": PGENV["PGPORT"], "PGUSER": PGENV["PGUSER"],
                                         "HG_DB": tag, "HG_PERSONA": a.persona, "HG_NOW": a.now, "HG_STATE": state,
                                         "HG_BASE_DB": CFG.get("universe", {}).get("base_db", ""),
                                         "HG_T0": str(time.time()), "HG_LOG": os.path.join(out, "mcp_calls.jsonl"),
                                         "PATH": os.environ.get("PATH", ""),
                                         "HG_SKIP_SERVICES": os.environ.get("HG_SKIP_SERVICES", ""),
                                         "HG_GITHUB_CACHE": os.environ.get("HG_GITHUB_CACHE", "")}}}}
    srv = mcp["mcpServers"][pack.server_name(CFG)]
    srv["env"] = {k: v for k, v in srv["env"].items() if v != ""}
    cfg = os.path.join(out, "mcp.json")
    json.dump(mcp, open(cfg, "w"), indent=1)
    prompt = open(a.prompt).read().strip()
    slug = "-" + work.strip("/").replace("/", "-").replace(" ", "-").replace(".", "-")
    results_dir = os.path.expanduser(f"~/.claude/projects/{slug}")
    os.makedirs(results_dir, exist_ok=True)
    builtins = [t for t in CFG.get("rollout", {}).get("builtin_tools", BUILTINS) if t != "Bash"]  # Bash stays off locally
    cmd = [os.environ.get("HG_CLAUDE_BIN") or "claude", "-p", prompt, "--model", a.model, "--restricted", "--tools", ",".join(builtins),
           "--strict-mcp-config", "--mcp-config", cfg, "--allowedTools", f"mcp__{pack.server_name(CFG)}", *builtins, "--permission-mode", a.permission_mode, "--add-dir", results_dir, "--output-format", "stream-json", "--verbose"]
    if a.effort:
        cmd += ["--effort", a.effort]
    md = CFG.get("rollout", {}).get("model_date")
    if md:
        # The platform's container clock is the universe date, so its agent's "today" is that date (StarPM runs say
        # "today (July 1, 2026)"). The local CLI reads the machine clock, so the date is stated in the system prompt.
        cmd += ["--append-system-prompt", f"The environment's current date is {md}. Treat it as today's date; it overrides any other date in this context."]
    json.dump({"cmd": cmd, "db": tag, "seed_db": a.seed_db, "persona": a.persona, "started": time.time()},
              open(os.path.join(out, "run_meta.json"), "w"), indent=1)
    t0 = time.time()
    with open(os.path.join(out, "trajectory.jsonl"), "w") as f, open(os.path.join(out, "stderr.txt"), "w") as ferr:
        try:
            # a clean environment: nothing from the coordinator's own Claude Code or IDE session leaks into the run
            keep = ("PATH", "HOME", "USER", "LOGNAME", "SHELL", "LANG", "LC_ALL", "TMPDIR", "TERM")
            env = {k: os.environ[k] for k in keep if k in os.environ}
            env["CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC"] = "1"
            p = subprocess.run(cmd, cwd=work, stdin=subprocess.DEVNULL, stdout=f, stderr=ferr, timeout=a.timeout_min * 60, env=env)
            rc = p.returncode
        except subprocess.TimeoutExpired:
            rc = "timeout"
    shutil.copytree(work, os.path.join(out, "cwd"), dirs_exist_ok=True)  # what the agent left in its folder
    shutil.rmtree(work, ignore_errors=True)
    traj = []
    for line in open(os.path.join(out, "trajectory.jsonl")):
        line = line.strip()
        if line:
            try:
                traj.append(json.loads(line))
            except Exception:
                pass
    json.dump(traj, open(os.path.join(out, "trajectory.json"), "w"))
    wl, n = write_list(traj)
    open(os.path.join(out, "writes.md"), "w").write(wl)
    mcp_calls = sum(1 for _ in open(os.path.join(out, "mcp_calls.jsonl"))) if os.path.exists(os.path.join(out, "mcp_calls.jsonl")) else 0
    meta = json.load(open(os.path.join(out, "run_meta.json")))
    meta.update({"rc": rc, "minutes": round((time.time() - t0) / 60, 1), "writes": n, "mcp_calls": mcp_calls})
    json.dump(meta, open(os.path.join(out, "run_meta.json"), "w"), indent=1)
    if not a.keep_db:
        sh([f"{PGBIN}/dropdb", tag])
    print(json.dumps(meta))


if __name__ == "__main__":
    main()
