#!/usr/bin/env python3
"""Extract (tool, input, result) pairs from saved platform trajectories (stream-json lists).

Usage:
  python3 tools/sim/extract_calls.py <trajectory.json> [...] --out calls.jsonl
  python3 tools/sim/extract_calls.py --tally <trajectory.json> [...]
  python3 tools/sim/extract_calls.py --self-test

Each output line: {"run", "seq", "tool", "input", "result", "result_len", "wrapped", "spill", "error",
"parent", "ts"}. `tool` drops the `mcp__hg__` prefix. `result` is the inner JSON string the platform
returned inside {"result": "..."} (the string the agent saw, unwrapped once), or the raw text for
spill notices and errors. Sub-agent calls carry their parent tool_use id in `parent`.
"""
import argparse
import json
import os
import sys
from collections import Counter

PREFIX = "mcp__hg__"
SPILL_MARKERS = ("exceeds maximum allowed tokens", "Output has been saved to", "too large", "saved to")


def _content_text(content):
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for c in content:
            if isinstance(c, dict) and c.get("type") == "text":
                parts.append(c.get("text", ""))
            elif isinstance(c, str):
                parts.append(c)
        return "".join(parts)
    return json.dumps(content)


def unwrap(text):
    """Return (inner, wrapped). Platform results arrive as {"result": "<json string>"}."""
    try:
        obj = json.loads(text)
    except Exception:
        return text, False
    if isinstance(obj, dict) and set(obj.keys()) == {"result"} and isinstance(obj["result"], str):
        return obj["result"], True
    return text, False


def iter_calls(path, run_label=None):
    raw = open(path).read()
    try:
        events = json.loads(raw)
    except ValueError:
        events = []
        for line in raw.splitlines():
            line = line.strip()
            if line:
                try:
                    events.append(json.loads(line))
                except ValueError:
                    pass
    if isinstance(events, dict):
        events = events.get("messages") or events.get("events") or []
    run = run_label or path
    uses = {}
    order = []
    for ev in events:
        msg = ev.get("message") or {}
        content = msg.get("content")
        if ev.get("type") == "assistant" and isinstance(content, list):
            for c in content:
                if isinstance(c, dict) and c.get("type") == "tool_use":
                    uses[c["id"]] = {"name": c["name"], "input": c.get("input", {}),
                                     "parent": ev.get("parent_tool_use_id"), "ts": ev.get("timestamp")}
                    order.append(c["id"])
        elif ev.get("type") == "user" and isinstance(content, list):
            for c in content:
                if isinstance(c, dict) and c.get("type") == "tool_result":
                    u = uses.get(c.get("tool_use_id"))
                    if u is None:
                        continue
                    u["raw"] = _content_text(c.get("content"))
                    u["is_error"] = bool(c.get("is_error"))
                    u["rts"] = ev.get("timestamp")
    seq = 0
    for tid in order:
        u = uses[tid]
        if "raw" not in u:
            continue
        name = u["name"]
        tool = name[len(PREFIX):] if name.startswith(PREFIX) else name
        inner, wrapped = unwrap(u["raw"])
        spill = (not wrapped) and any(m in u["raw"] for m in SPILL_MARKERS) and name.startswith(PREFIX)
        yield {"run": run, "seq": seq, "id": tid, "tool": tool, "mcp": name.startswith(PREFIX),
               "input": u["input"], "result": inner, "result_len": len(u["raw"]), "wrapped": wrapped,
               "spill": spill, "error": u["is_error"], "parent": u["parent"], "ts": u["ts"]}
        seq += 1


def self_test():
    import tempfile
    ev = [
        {"type": "assistant", "message": {"content": [{"type": "tool_use", "id": "t1", "name": "mcp__hg__x", "input": {"a": 1}}]}},
        {"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": "t1",
                                                   "content": json.dumps({"result": json.dumps({"ok": True})})}]}},
        {"type": "assistant", "message": {"content": [{"type": "tool_use", "id": "t2", "name": "mcp__hg__y", "input": {}}]}},
        {"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": "t2",
                                                   "content": [{"type": "text", "text": "Error: result (60,000 characters) exceeds maximum allowed tokens. Output has been saved to /x"}]}]}},
    ]
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        json.dump(ev, f)
    calls = list(iter_calls(f.name, "r"))
    os.unlink(f.name)
    assert len(calls) == 2 and calls[0]["tool"] == "x" and calls[0]["wrapped"] and json.loads(calls[0]["result"]) == {"ok": True}
    assert calls[1]["spill"] and not calls[1]["wrapped"]
    print("extract_calls self-test: PASS")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("paths", nargs="*")
    ap.add_argument("--out")
    ap.add_argument("--tally", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    allc = []
    for p in a.paths:
        label = os.path.relpath(os.path.dirname(p)) if os.path.basename(p) == "trajectory.json" else p
        allc.extend(iter_calls(p, label))
    if a.tally:
        cnt = Counter(c["tool"] for c in allc)
        for k, v in cnt.most_common():
            print(f"{v:6d} {k}")
        print("spills:", sum(c["spill"] for c in allc), "of", sum(c["mcp"] for c in allc), "mcp calls")
    if a.out:
        with open(a.out, "w") as f:
            for c in allc:
                f.write(json.dumps(c) + "\n")
        print(f"wrote {len(allc)} calls to {a.out}")


if __name__ == "__main__":
    sys.exit(main())
