#!/usr/bin/env python3
"""BOOTSTRAP step 0: inventory a new project's material and choose a donor pack, before building anything.

  python3 core/checks/inventory.py <material dir>                 # a local folder
  python3 core/checks/inventory.py --git <repo> <ref> [<path>]    # a git ref, read with ls-tree/show only
      [--names <file>]   tool names the platform's agent sees (a trajectory with an init line, a JSON list, or a
                         {name: ...} catalog); found automatically in the first trajectory when omitted
  python3 core/checks/inventory.py --self-test

Prints:
1. The layout: trajectory files grouped by the folder pattern they sit in (so a model-folder assumption cannot
   silently build an empty corpus), verifier pages, rubric, prompt, seed or inject, changelog, schema and tool-catalog
   files, with sizes. Zero-byte files are flagged, because placeholders are common in exports.
2. The tool names' overlap with each existing pack's registered tools: how much a donor's svc files can carry.
Nothing is written anywhere.
"""
import collections, glob, json, os, re, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
KINDS = [
    ("trajectory", re.compile(r"(?i)(run\d*_?trajectory|trajectory[-_]?run|trajectory)\.json$")),
    ("verifier page", re.compile(r"(?i)verifier.*\.(txt|md)$")),
    ("rubric", re.compile(r"(?i)rubric.*\.json$")),
    ("prompt", re.compile(r"(?i)prompt.*\.txt$")),
    ("seed or inject", re.compile(r"(?i)(seed|inject).*\.sql$")),
    ("changelog", re.compile(r"(?i)changelog.*\.json$")),
    ("schema", re.compile(r"(?i)schema.*\.json$")),
    ("tool catalog", re.compile(r"(?i)(tool|server).*(catalog|details|list).*\.json$")),
]


def files_local(root):
    out = []
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if d not in (".git", "node_modules", "__pycache__")]
        for f in fn:
            p = os.path.join(dp, f)
            out.append((os.path.relpath(p, root), os.path.getsize(p)))
    return out


def files_git(repo, ref, path):
    r = subprocess.run(["git", "-C", repo, "ls-tree", "-r", "-l", ref, "--", path or "."], capture_output=True, text=True)
    out = []
    for line in r.stdout.splitlines():
        meta, name = line.split("\t", 1)
        size = meta.split()[3]
        out.append((name, int(size) if size.isdigit() else 0))
    return out


def pattern(rel):
    """The folder pattern of a file: task-id-like and run-like parts replaced, so runs group by layout."""
    parts = rel.split("/")[:-1]
    norm = [re.sub(r"^[0-9a-f]{12,}$|^.*_[0-9a-f]{6,}$", "<task>", p) for p in parts]
    norm = [re.sub(r"(?i)^run[_ ]?\d+$", "<run>", p) for p in norm]
    return "/".join(norm[-3:]) or "."


def tool_names(path_or_obj):
    o = path_or_obj
    if isinstance(o, str):
        o = json.load(open(o))
    if isinstance(o, list) and o and isinstance(o[0], dict) and o[0].get("type") == "system":
        o = o[0].get("tools", [])
    if isinstance(o, dict):
        o = o.get("tools", list(o.keys()))
    raw = [t.get("name") if isinstance(t, dict) else t for t in o]
    raw = [n for n in raw if isinstance(n, str)]
    rx = re.compile(r"^mcp__.+?__|^mcp_mcp[0-9a-f]{8}_")
    if any(rx.match(n) for n in raw):  # an init line: keep only MCP tools, and not the platform's peer-agent server
        raw = [n for n in raw if rx.match(n) and not n.startswith("mcp__peeragentsmcp__")]
    return {rx.sub("", n) for n in raw}


def pack_tools(pack):
    code = ("import sys, json; sys.path.insert(0, %r); import registry; registry.load_services(); "
            "print(json.dumps(sorted(registry.TOOLS)))" % os.path.join(REPO, "core", "sim"))
    r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, env=dict(os.environ, EP_PACK=pack))
    try:
        return set(json.loads(r.stdout.strip().splitlines()[-1]))
    except Exception:
        return set()


def report(files, read, names_src=None):
    lines = [f"files: {len(files)}"]
    kinds = collections.defaultdict(list)
    for rel, size in files:
        for k, rx in KINDS:
            if rx.search(os.path.basename(rel)):
                kinds[k].append((rel, size)); break
    for k, _ in KINDS:
        fs = kinds.get(k, [])
        zero = sum(1 for _, s in fs if s == 0)
        lines.append(f"\n{k}: {len(fs)} files" + (f", {zero} EMPTY (0 bytes)" if zero else ""))
        by = collections.Counter(pattern(r) for r, _ in fs)
        for pat, n in by.most_common(6):
            ex = next(os.path.basename(r) for r, _ in fs if pattern(r) == pat)
            lines.append(f"  {n:4d}  {pat}/  e.g. {ex}")
    names = set()
    if names_src:
        names = tool_names(names_src)
    else:
        for rel, size in kinds.get("trajectory", []):
            if size:
                try:
                    names = tool_names(json.loads(read(rel)))
                except Exception:
                    names = set()
                if names:
                    lines.append(f"\ntool names from the init line of {rel}")
                    break
    mcp = names
    lines.append(f"\ntool names: {len(mcp)} MCP tools")
    if mcp:
        for pk in sorted(glob.glob(os.path.join(REPO, "packs", "*", "project.json"))):
            pd = os.path.dirname(pk)
            if os.path.basename(pd).startswith("_"):
                continue
            t = pack_tools(pd)
            ov = len(mcp & t)
            lines.append(f"  donor {os.path.basename(pd):14s} registers {len(t):4d}; overlap {ov} of {len(mcp)} ({100 * ov / len(mcp):.0f}%)")
        lines.append("  Overlap of names is an upper bound: shared names can still answer in another shape. Copy the donor and run")
        lines.append("  core/sim/golden.py; its STRICT line is the real reuse rate.")
    return "\n".join(lines)


def main(argv=None):
    a = list(sys.argv[1:] if argv is None else argv)
    if a and a[0] == "--self-test":
        return self_test()
    names = None
    if "--names" in a:
        i = a.index("--names"); names = a[i + 1]; del a[i:i + 2]
    if a and a[0] == "--git":
        repo, ref = a[1], a[2]
        path = a[3] if len(a) > 3 else ""
        files = files_git(repo, ref, path)
        read = lambda rel: subprocess.run(["git", "-C", repo, "show", f"{ref}:{rel}"], capture_output=True, text=True).stdout
    elif a:
        root = a[0]
        files = files_local(root)
        read = lambda rel: open(os.path.join(root, rel), encoding="utf-8", errors="replace").read()
    else:
        print(__doc__); return 2
    print(report(files, read, names))
    return 0


def self_test():
    with tempfile.TemporaryDirectory() as d:
        t = os.path.join(d, "Previous_Tasks", "x", "6a44223e9b26707c9994f0d8", "Agent_Responses")
        os.makedirs(t)
        json.dump([{"type": "system", "subtype": "init", "tools": ["Bash", "mcp__mcp_1a2b3c4d__slack_read_thread", "mcp__s__get_issue"]}],
                  open(os.path.join(t, "Run1_Trajectory.json"), "w"))
        open(os.path.join(os.path.dirname(t), "10_Rubrics_Platform.json"), "w").close()
        out = report(files_local(d), lambda rel: open(os.path.join(d, rel)).read())
        assert "trajectory: 1 files" in out and "<task>/Agent_Responses/" in out, out
        assert "rubric: 1 files, 1 EMPTY" in out, out
        assert "tool names: 2 MCP tools" in out, out
    print("self-test: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
