#!/usr/bin/env python3
"""Golden corpus from saved platform trajectories: every hg tool call with its recorded output, flagged before_write.

  python3 core/sim/make_corpus.py --db <seeded db> --persona <email> --out corpus.json traj1.json [traj2.json ...]
"""
import argparse, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pack  # noqa: E402
PREFIX = pack.tool_prefix(pack.load()) if os.environ.get("EP_PACK") else "mcp__hg__"
from rollout import is_write  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", required=True)
    ap.add_argument("--persona", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("trajectories", nargs="+")
    a = ap.parse_args()
    corpus = []
    for f in a.trajectories:
        t = json.load(open(f))
        calls, wrote = {}, False
        for e in t:
            if not isinstance(e, dict):
                continue
            if e.get("type") == "assistant":
                for x in e["message"].get("content", []):
                    if x.get("type") == "tool_use":
                        calls[x["id"]] = (x["name"], x["input"])
            elif e.get("type") == "user" and isinstance(e.get("message", {}).get("content"), list):
                for x in e["message"]["content"]:
                    if x.get("type") == "tool_result" and x["tool_use_id"] in calls:
                        n, i = calls.pop(x["tool_use_id"])
                        if not pack.is_mcp(n):
                            continue
                        if is_write(n):
                            wrote = True
                        cc = x.get("content")
                        s = cc if isinstance(cc, str) else json.dumps(cc)
                        corpus.append({"run": f, "tool": pack.strip_prefix(n), "input": i, "output": s, "before_write": not wrote,
                                       "db": a.db, "persona": a.persona})
    json.dump(corpus, open(a.out, "w"))
    print(f"{a.out}: {len(corpus)} calls, {sum(c['before_write'] for c in corpus)} before the first write")


if __name__ == "__main__":
    main()
