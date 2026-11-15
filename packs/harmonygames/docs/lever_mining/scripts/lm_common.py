#!/usr/bin/env python3
"""Shared loaders for the lever-mining scripts (read-only over Archive/).

discover_runs(): every unique (sha256) Opus 5.5 trajectory under Archive/, labelled by task and batch.
load_calls(path): one dict per tool call: agent, name, input, visible text (what the model saw), full text
(structuredContent for spilled MCP results), spilled flag, error flag.
"""
import hashlib
import json
import os
import re
import unicodedata

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
ARCHIVE = os.path.join(ROOT, "Archive")
CACHE = os.path.join(os.path.dirname(__file__), "..", "cache")
os.makedirs(CACHE, exist_ok=True)

T015 = "6aea4c1e8540562ad744a6a6_simon_engineering_privacy-request-backlog"
T014 = "6ae4e296e0de9067bdeea173_simon_engineering_q4-data-tool-plan"


def task_label(path):
    parts = path.split(os.sep)
    for p in parts:
        m = re.match(r"t(0\d\d)_", p)
        if m:
            return "T" + m.group(1)
    if T015 in path:
        return "T015"
    if "MCP-harmony games/task/" in path:
        return "T015"
    if T014 in path:
        return "T014"
    for p in parts:
        m = re.match(r"task(0\d\d)_", p)
        if m:
            return "T" + m.group(1)
    m = re.search(r"review_(L1_\d+)", path)
    if m:
        return m.group(1)
    return "?"


def batch_label(path):
    rel = path.split("evidence/runs/")[-1]
    first = rel.split("/")[0]
    m = re.search(r"run[-_ ]?(\d+)", os.path.basename(path)) or re.search(r"run[-_ ]?(\d+)", os.path.basename(os.path.dirname(path)))
    run = m.group(1) if m else "1"
    if "hardness" in path and "v6j_runs" in path:
        run = "h"
    return first, run


def discover_runs(refresh=False):
    out = os.path.join(CACHE, "runs.json")
    if os.path.exists(out) and not refresh:
        return json.load(open(out))
    files, seen = [], set()
    for dp, dn, fn in os.walk(ARCHIVE, followlinks=True):
        rp = os.path.realpath(dp)
        if rp in seen:
            dn[:] = []
            continue
        seen.add(rp)
        if "evidence/runs" not in dp:
            continue
        for f in fn:
            if (f.startswith("trajectory") and f.endswith(".json")) or re.fullmatch(r"run_?\d+\.json", f):
                p = os.path.join(dp, f)
                if os.path.getsize(p) > 10000:
                    head = open(p, "rb").read(200).lstrip()
                    if head.startswith(b"[") and b'"type"' in head:
                        files.append(p)
    by = {}
    for p in sorted(files):
        h = hashlib.sha256(open(p, "rb").read()).hexdigest()[:12]
        by.setdefault(h, []).append(p)
    runs = []
    for h, ps in by.items():
        raw = open(ps[0], "rb").read(300000).decode("utf8", "ignore")
        m = re.search(r'"model"\s*:\s*"([^"]+)"', raw)
        model = m.group(1) if m else "?"
        if not model.startswith("claude-opus-5-5"):
            continue
        labels = sorted({task_label(p) for p in ps})
        # prefer an explicit tNNN_ prefix, else the lowest task number
        pref = [task_label(p) for p in ps if re.search(r"/t0\d\d_", p)]
        task = pref[0] if pref else labels[0]
        # canonical path: the one whose label equals task, shortest
        cands = [p for p in ps if task_label(p) == task] or ps
        canon = sorted(cands, key=lambda p: ("_zip" in p, len(p)))[0]
        b, r = batch_label(canon)
        runs.append({"sha": h, "task": task, "batch": b, "run": r, "model": model,
                     "path": os.path.relpath(canon, ROOT), "copies": len(ps), "bytes": os.path.getsize(canon)})
    runs.sort(key=lambda x: (x["task"], x["batch"], x["run"]))
    import collections
    cnt = collections.Counter((r["task"], r["batch"], r["run"]) for r in runs)
    for r in runs:
        if cnt[(r["task"], r["batch"], r["run"])] > 1:
            r["run"] = r["run"] + "_" + r["sha"][:6]
    json.dump(runs, open(out, "w"), indent=1)
    return runs


def _content_text(c):
    if isinstance(c, str):
        return c
    if isinstance(c, list):
        return "\n".join(x.get("text", "") if isinstance(x, dict) else str(x) for x in c)
    return json.dumps(c)


def load_calls(path):
    """Tool calls in order. agent = 'main' or the Task tool_use id that spawned the sub-agent."""
    full = os.path.join(ROOT, path) if not os.path.isabs(path) else path
    d = json.load(open(full))
    calls, by_id = [], {}
    for e in d:
        t = e.get("type")
        if t == "assistant":
            for c in e["message"].get("content", []):
                if c.get("type") == "tool_use":
                    rec = {"i": len(calls), "id": c["id"], "agent": e.get("parent_tool_use_id") or "main",
                           "name": c["name"].replace("mcp__hg__", ""), "input": c.get("input", {}),
                           "visible": "", "full": "", "spilled": False, "error": False, "ts": e.get("timestamp")}
                    calls.append(rec)
                    by_id[c["id"]] = rec
        elif t == "user":
            cont = e["message"].get("content")
            if not isinstance(cont, list):
                continue
            for c in cont:
                if c.get("type") != "tool_result":
                    continue
                rec = by_id.get(c.get("tool_use_id"))
                if rec is None:
                    continue
                vis = _content_text(c.get("content"))
                rec["visible"] = vis
                rec["error"] = bool(c.get("is_error"))
                tur = e.get("tool_use_result")
                if vis.startswith("Error: result (") and "exceeds maximum allowed tokens" in vis:
                    rec["spilled"] = True
                    m = re.search(r"saved to (\S+?)\.?\n", vis)
                    rec["spill_file"] = m.group(1).rstrip(".") if m else None
                    if isinstance(tur, dict):
                        sc = tur.get("structuredContent")
                        rec["full"] = sc.get("result", json.dumps(sc)) if isinstance(sc, dict) else _content_text(sc)
                else:
                    rec["full"] = vis
    return calls


def unwrap(s):
    """Decode the nested JSON-in-JSON tool payloads into plain text (best effort)."""
    out = s
    for _ in range(3):
        try:
            o = json.loads(out)
        except Exception:
            break
        if isinstance(o, dict) and set(o.keys()) == {"result"} and isinstance(o["result"], str):
            out = o["result"]
            continue
        return o
    return out


TR = str.maketrans({"ı": "i", "İ": "i", "ş": "s", "Ş": "s", "ğ": "g", "Ğ": "g", "ç": "c", "Ç": "c", "ö": "o",
                    "Ö": "o", "ü": "u", "Ü": "u", "’": "'", "‘": "'"})
_ESC = re.compile(r"\\u([0-9a-fA-F]{4})")


def norm_words(s):
    """Lower-case alnum words; JSON escapes and Turkish letters folded, so probes match across formats."""
    if not s:
        return []
    s = _ESC.sub(lambda m: chr(int(m.group(1), 16)), s)
    s = s.replace("\\n", " ").replace("\\t", " ").replace("\\r", " ").replace('\\"', '"').replace("\\'", "'")
    s = s.translate(TR)
    s = unicodedata.normalize("NFKD", s)
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    return re.findall(r"[a-z0-9]+", s.lower())


def ngrams(words, n=6):
    return {" ".join(words[i:i + n]) for i in range(max(0, len(words) - n + 1))}


def run_key(r):
    return f'{r["task"]}/{r["batch"]}/{r["run"]}'


if __name__ == "__main__":
    import collections
    rs = discover_runs(refresh=True)
    c = collections.Counter((r["task"], r["batch"]) for r in rs)
    for k, v in sorted(c.items()):
        print(k, v)
    print(len(rs), "Opus 5.5 runs")
