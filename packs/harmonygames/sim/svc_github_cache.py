#!/usr/bin/env python3
"""GitHub content cache for the local hg MCP server, built only from recorded platform outputs.

The universe dump has no repository files, blobs or per-commit file lists, so the tools that return them
(get_file_contents, search_code, get_commit_files, get_commit detail, get_pull_request_files, get_file_history,
get_repository_tree, compare_commits, get_blame) answer from what saved platform runs were given. Nothing is invented:
a key that no recorded output covers is a miss, and the tool returns the platform's not-found form (or an empty result).

  python3 tools/hgmcp/svc_github_cache.py build [--exclude SUBSTR ...] [--out tools/hgmcp/github_cache.json]

Keys (all lower-case repo "owner/name"; ref "" = the default branch, as the platform's own urls show it):
  files     repo|path|ref -> {name, path, size, sha, line_count, lines: {"1": text, ...}, complete, universe, src}
  dirs      repo|path|ref -> {entries: [...], full: bool (entries carry every key), universe, src}
  missing   repo|path|ref -> universe (a recorded 404 for that path)
  commits   repo|sha -> {stats, files: [...], patch: bool, universe, src}   (from get_commit_files and get_commit)
  prfiles   repo|number -> {files: [...], complete: bool, patch: bool, universe, src}
  history   repo|path|ref|follow -> {items: [...], complete: bool, universe, src}
  calls     tool|normalised-args -> {payload, error: bool, universe, src}   (exact recorded answers, every content tool)
  paths     repo -> {path: universe}  (every path seen anywhere: search hits, trees, commit and PR files, dir entries)
"""
import argparse, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(HERE, "github_cache.json")
U2025 = ("task009_", "task011_", "task012_", "task013_", "6ae4e296e0de9067bdeea173_simon", "task014_", "task015_",
         "task016_")
CONTENT_TOOLS = ("github_get_file_contents", "github_search_code", "github_get_commit_files", "github_get_commit",
                 "github_get_pull_request_files", "github_get_file_history", "github_get_repository_tree",
                 "github_compare_commits", "github_get_blame", "github_list_commits")
IGNORE_ARGS = ("fields",)


def norm_repo(owner, repo):
    return f"{(owner or '').strip()}/{(repo or '').strip()}".lower()


def norm_path(p):
    return (p or "").strip().strip("/")


def call_key(tool, args):
    a = {k: v for k, v in sorted((args or {}).items())}
    for k in ("owner", "repo"):
        if isinstance(a.get(k), str):
            a[k] = a[k].strip().lower()
    if isinstance(a.get("query"), str):
        a["query"] = " ".join(a["query"].split())
    if isinstance(a.get("path"), str):
        a["path"] = norm_path(a["path"])
    if isinstance(a.get("fields"), list):
        a["fields"] = sorted(a["fields"])
    return tool + "|" + json.dumps(a, sort_keys=True)


def ref_of_url(u):
    m = re.search(r"[?&]ref=([^&]+)", u or "")
    return m.group(1) if m else None


def universe_of(path):
    """2025-10-01 for the tasks run on that universe; 2026-02-14 for the rest (checked by their get_time outputs)."""
    seg = path.split("/evidence/")[0]
    if seg == "task" or any(s in seg for s in U2025):
        sub = path.split("/evidence/runs/")[-1]
        if seg.endswith("task009_douglas_eng-ops_linear-cleanup") and not sub.startswith("t009_"):
            return "2026-02-14"  # task 009 keeps copies of task 006-008 runs, which are the 2026 universe
        return "2025-10-01"
    return "2026-02-14"


def parse_out(s):
    if not isinstance(s, str) or s.startswith("Error: result") or "exceeds maximum allowed tokens" in s[:200]:
        return None, None
    try:
        o = json.loads(s)
    except ValueError:
        return None, None
    if isinstance(o, list) and o and isinstance(o[0], dict) and "text" in o[0]:
        try:
            o = json.loads(o[0]["text"])
        except ValueError:
            return None, None
    if isinstance(o, dict) and set(o) == {"result"} and isinstance(o["result"], str):
        try:
            return json.loads(o["result"]), False
        except ValueError:
            return None, None
    if isinstance(o, dict) and ("error" in o or "message" in o):
        return o, True
    return None, None


def trajectories(excludes):
    p = subprocess.run("find Archive task \\( -name 'trajectory.json' -o -name 'run[0-9].json' \\) | grep evidence/runs",
                       shell=True, cwd=ROOT, capture_output=True, text=True)
    out = []
    for f in sorted(p.stdout.split("\n")):
        if f and not any(e in f for e in excludes):
            out.append(f)
    return out


def calls_of(path):
    try:
        t = json.load(open(os.path.join(ROOT, path)))
    except (ValueError, OSError):
        return
    if not isinstance(t, list):
        return
    pend = {}
    for e in t:
        if not isinstance(e, dict):
            continue
        if e.get("type") == "assistant":
            for x in e.get("message", {}).get("content", []) or []:
                if isinstance(x, dict) and x.get("type") == "tool_use":
                    pend[x["id"]] = (x["name"], x["input"])
        elif e.get("type") == "user" and isinstance(e.get("message", {}).get("content"), list):
            for x in e["message"]["content"]:
                if isinstance(x, dict) and x.get("type") == "tool_result" and x.get("tool_use_id") in pend:
                    n, i = pend.pop(x["tool_use_id"])
                    if n.startswith("mcp__hg__github_"):
                        cc = x.get("content")
                        yield n[9:], i or {}, cc if isinstance(cc, str) else json.dumps(cc)


class Builder:
    def __init__(self):
        self.c = {k: {} for k in ("files", "dirs", "missing", "commits", "prfiles", "history", "calls", "paths")}

    def path_seen(self, repo, path, uni):
        if repo and path:
            self.c["paths"].setdefault(repo, {}).setdefault(path, uni)

    def add(self, tool, a, s, uni, src):
        o, err = parse_out(s)
        if o is None:
            return
        if tool in CONTENT_TOOLS:
            k = call_key(tool, a)
            if k not in self.c["calls"] or not err:
                self.c["calls"][k] = {"payload": o, "error": err, "universe": uni, "src": src}
        repo = norm_repo(a.get("owner"), a.get("repo"))
        if tool == "github_get_file_contents":
            self.file_contents(repo, a, o, err, uni, src)
        elif tool == "github_search_code" and not err:
            m = re.search(r"\brepo:(\S+)", a.get("query") or "")
            qrepo = m.group(1).lower() if m else None
            for it in o.get("items") or []:
                r = ((it.get("repository") or {}).get("full_name") or qrepo or "").lower()
                self.path_seen(r, it.get("path"), uni)
        elif tool in ("github_get_commit_files", "github_get_commit") and not err and isinstance(o, dict):
            if isinstance(o.get("files"), list) and o.get("sha"):
                key = f"{repo}|{o['sha']}"
                patch = bool(a.get("include_patch")) or a.get("detail") == "full_patch"
                old = self.c["commits"].get(key)
                if not old or (patch and not old["patch"]) or len(o["files"]) > len(old["files"]):
                    self.c["commits"][key] = {"stats": o.get("stats"), "files": o["files"], "patch": patch,
                                              "universe": uni, "src": src}
                for f in o["files"]:
                    if f.get("status") != "removed":
                        self.path_seen(repo, f.get("filename"), uni)
        elif tool == "github_get_pull_request_files" and not err and isinstance(o, list):
            key = f"{repo}|{a.get('pullNumber')}"
            per = a.get("perPage") or 30
            page = a.get("page") or 1
            if page == 1:
                old = self.c["prfiles"].get(key)
                if not old or len(o) > len(old["files"]):
                    self.c["prfiles"][key] = {"files": o, "complete": len(o) < per, "patch": bool(a.get("include_patch")),
                                              "universe": uni, "src": src}
            for f in o:
                self.path_seen(repo, f.get("filename"), uni)
        elif tool == "github_get_file_history" and not err and isinstance(o, list):
            key = f"{repo}|{norm_path(a.get('path'))}|{a.get('ref') or ''}|{bool(a.get('follow_renames', True))}"
            per = a.get("perPage") or 30
            if (a.get("page") or 1) == 1:
                old = self.c["history"].get(key)
                if not old or len(o) > len(old["items"]):
                    self.c["history"][key] = {"items": o, "complete": len(o) < per, "universe": uni, "src": src}
            if o:
                self.path_seen(repo, norm_path(a.get("path")), uni)
        elif tool == "github_get_repository_tree" and not err and isinstance(o, dict):
            base = ""
            for t in o.get("tree") or []:
                if t.get("type") == "blob":
                    self.path_seen(repo, (base + t.get("path", "")).strip("/"), uni)

    def file_contents(self, repo, a, o, err, uni, src):
        path = norm_path(a.get("path"))
        ref = a.get("ref") or ""
        if err:
            if (o.get("status") == "404") or "Not Found" in json.dumps(o)[:80]:
                self.c["missing"].setdefault(f"{repo}|{path}|{ref}", uni)
            return
        if isinstance(o, list):
            full = not a.get("fields")
            key = f"{repo}|{path}|{ref}"
            old = self.c["dirs"].get(key)
            if not old or (full and not old["full"]):
                self.c["dirs"][key] = {"entries": o, "full": full, "universe": uni, "src": src}
            for e in o:
                if e.get("type") == "file":
                    self.path_seen(repo, e.get("path"), uni)
            return
        if not isinstance(o, dict) or o.get("type") != "file":
            return
        url_ref = ref_of_url(o.get("url"))
        key = f"{repo}|{norm_path(o.get('path') or path)}|{ref}"
        ent = self.c["files"].get(key)
        content = o.get("content")
        if ent is None or ent.get("sha") != o.get("sha"):
            ent = {"name": o.get("name"), "path": o.get("path"), "size": o.get("size"), "sha": o.get("sha"),
                   "encoding": o.get("encoding"), "url_ref": url_ref, "line_count": None, "lines": {},
                   "complete": False, "universe": uni, "src": src}
            self.c["files"][key] = ent
        if not isinstance(content, str):
            return
        if "start_line" in o:
            ent["line_count"] = o.get("line_count")
            start = o.get("start_line") or 1
            seg = content.split("\n")
            if content.endswith("\n"):
                seg = seg[:-1]
            for i, ln in enumerate(seg):
                ent["lines"][str(start + i)] = ln
            if ent["line_count"] and len(ent["lines"]) >= ent["line_count"]:
                ent["complete"] = True
        else:
            ent["content"] = content
            ent["complete"] = True
        self.path_seen(repo, o.get("path"), uni)


def build(excludes, out):
    b = Builder()
    n = 0
    for f in trajectories(excludes):
        uni = universe_of(f)
        src = f.split("/evidence/")[0].split("/")[-1]
        for tool, a, s in calls_of(f):
            b.add(tool, a, s, uni, src)
            n += 1
    b.c["meta"] = {"calls_read": n, "excludes": excludes}
    json.dump(b.c, open(out, "w"), ensure_ascii=False)
    print(f"{out}: {n} github calls read; " + ", ".join(f"{k} {len(v)}" for k, v in b.c.items() if k != "meta"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["build"])
    ap.add_argument("--exclude", action="append", default=[])
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args()
    build(a.exclude, a.out)


if __name__ == "__main__":
    main()
