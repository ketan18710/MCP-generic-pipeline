#!/usr/bin/env python3
"""Pass B: read-tool defaults that hide data, measured on every Opus 5.5 run -> ../out/tool_defaults.md / .json

Per read tool: calls, runs, how often each parameter is set and its values; from the results: items returned when a
size parameter is omitted, pagination flags (nextPageToken / has_more / next_cursor) and whether the same run then
called the tool again with a page token or cursor, and truncation markers in the text.
"""
import collections
import json
import os
import re

import lm_common as L

OUT = os.path.join(os.path.dirname(__file__), "..", "out")
os.makedirs(OUT, exist_ok=True)
READ = re.compile(r"^(gmail_(search|list|get)|slack_(search|read|conversations_(history|replies|search)|channels_list|get|list)|"
                  r"gdrive_(search|list|read|get)|gdocs_(get|search)|gsheets_(values|get|search)|gcal_(list|search|get|freebusy)|"
                  r"linear_(list|get)|github_(get|list|search|compare)|trello_(get|search|list)|confluence_(get|search|list)|"
                  r"gslides_get|contacts_(search|get))")
PAGE_KEYS = ("page_token", "pageToken", "cursor", "page", "next_cursor", "offset")
SIZE_KEYS = ("limit", "max_results", "maxResults", "pageSize", "perPage", "cards_limit", "max_bytes", "length")
ITEM_KEYS = ("messages", "threads", "files", "events", "items", "issues", "results", "matches", "comments", "channels",
             "nodes", "data", "pull_requests", "commits", "pages", "cards", "users", "replies", "attachments", "values")
TRUNC = re.compile(r"(?i)(\[truncated|truncated\]|\(truncated|…\s*\[|more characters|chars omitted|output truncated|"
                   r"\.\.\. \(\d+ more|description truncated|content truncated|\[\+\d+ chars\])")


def items(o):
    if isinstance(o, list):
        return len(o)
    if isinstance(o, dict):
        for k in ITEM_KEYS:
            v = o.get(k)
            if isinstance(v, list):
                return len(v)
            if isinstance(v, dict):
                n = items(v)
                if n is not None:
                    return n
    return None


def more(o, raw):
    if isinstance(o, dict):
        for k in ("nextPageToken", "next_page_token", "next_cursor", "nextCursor", "endCursor"):
            v = o.get(k)
            if v:
                return True
        for k in ("has_more", "hasMore", "hasNextPage", "has_next_page", "incomplete_results"):
            if o.get(k) is True:
                return True
        for v in o.values():
            if isinstance(v, dict) and more(v, ""):
                return True
    return bool(re.search(r'"(has_more|hasNextPage)"\s*:\s*true|"next_cursor"\s*:\s*"[^"]+"|"nextPageToken"\s*:\s*"[^"]+"', raw[:200000]))


def main():
    runs = L.discover_runs()
    T = collections.defaultdict(lambda: {"calls": 0, "runs": set(), "tasks": set(), "param": collections.Counter(),
                                         "vals": collections.defaultdict(collections.Counter), "items_default": collections.Counter(),
                                         "more": 0, "more_followed": 0, "trunc": 0, "spilled": 0, "err": 0, "runs_override": collections.defaultdict(set)})
    for r in runs:
        calls = json.load(open(os.path.join(L.CACHE, "calls", r["sha"] + ".json")))
        for i, c in enumerate(calls):
            n = c["name"]
            if not READ.match(n):
                continue
            t = T[n]
            t["calls"] += 1
            t["runs"].add(r["sha"])
            t["tasks"].add(r["task"])
            inp = c["input"] if isinstance(c["input"], dict) else {}
            for k, v in inp.items():
                t["param"][k] += 1
                t["runs_override"][k].add(r["sha"])
                if k not in ("query", "message_ids", "id", "issueId", "channel_id", "thread_id", "message_id", "documentId",
                             "fileId", "owner", "repo", "path", "sha", "search_query", "text", "cql", "q", "pullNumber",
                             "message_ts", "attachment_id", "spreadsheetId", "ranges", "sql", "user_id", "folderId", "cardId"):
                    t["vals"][k][json.dumps(v)[:40]] += 1
            raw = c["full"] or c["visible"] or ""
            if c["spilled"]:
                t["spilled"] += 1
            if c["error"] or raw.startswith("Error") and not c["spilled"]:
                t["err"] += 1
                continue
            o = L.unwrap(raw)
            if not any(k in inp for k in SIZE_KEYS):
                k = items(o)
                if k is not None:
                    t["items_default"][k] += 1
            if more(o if isinstance(o, dict) else {}, raw if isinstance(raw, str) else ""):
                t["more"] += 1
                # followed: a later call of the same tool in the same agent with a page parameter
                for c2 in calls[i + 1:i + 40]:
                    if c2["name"] == n and c2["agent"] == c["agent"] and any(k in (c2["input"] or {}) for k in PAGE_KEYS):
                        t["more_followed"] += 1
                        break
            if TRUNC.search(raw[:400000] if isinstance(raw, str) else ""):
                t["trunc"] += 1
    res = {}
    lines = ["# Read-tool defaults (generated by scripts/tool_defaults.py over every Opus 5.5 run)", "",
             "| tool | calls | runs | tasks | params set: count (runs) | values (top) | items when no size param (top) | "
             "pagination flag on | of those followed | truncation marker | spilled |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for n, t in sorted(T.items(), key=lambda x: -x[1]["calls"]):
        ps = ", ".join(f"{k}={v} ({len(t['runs_override'][k])})" for k, v in t["param"].most_common())
        vs = "; ".join(f"{k}: " + ", ".join(f"{a}×{b}" for a, b in c.most_common(4)) for k, c in t["vals"].items())
        it = ", ".join(f"{a}×{b}" for a, b in t["items_default"].most_common(4))
        res[n] = {"calls": t["calls"], "runs": len(t["runs"]), "tasks": sorted(t["tasks"]), "params": dict(t["param"]),
                  "param_runs": {k: len(v) for k, v in t["runs_override"].items()},
                  "values": {k: dict(c.most_common(8)) for k, c in t["vals"].items()}, "items_default": dict(t["items_default"].most_common(8)),
                  "more": t["more"], "more_followed": t["more_followed"], "trunc": t["trunc"], "spilled": t["spilled"], "err": t["err"]}
        lines.append(f"| {n} | {t['calls']} | {len(t['runs'])} | {len(t['tasks'])} | {ps} | {vs[:600]} | {it} | {t['more']} | "
                     f"{t['more_followed']} | {t['trunc']} | {t['spilled']} |")
    json.dump(res, open(os.path.join(OUT, "tool_defaults.json"), "w"), indent=1)
    open(os.path.join(OUT, "tool_defaults.md"), "w").write("\n".join(lines))
    print(f"{len(runs)} runs; wrote tool_defaults.md")


if __name__ == "__main__":
    main()
