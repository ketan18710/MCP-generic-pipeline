#!/usr/bin/env python3
"""Fixture replay: run saved platform tool calls through the simulator and diff the results.

Usage:
  python3 tools/sim/replay.py --template sim_tpl_v52 --runs <run_dir> [<run_dir> ...] --out <report_dir>
      [--per-tool N] [--keep-db] [--tools t1,t2]
  python3 tools/sim/replay.py --self-test

Each run is replayed in order on its own clone of the template (CREATE DATABASE sim_replay_<k> TEMPLATE ...), so the
run's own writes are visible to its later reads, as on the platform. Calls inside sub-agents are replayed in file order.
The simulator clock follows the trajectory: 2025-10-01T07:00Z plus the time since the run's first call.

Every call gets one status:
  EXACT        identical inner JSON
  EQUAL_NORM   identical after mapping the run's own created ids and the run-time clock
  COSMETIC     differs only on fields listed as cosmetic for that tool (etag, permission ids, sizeEstimate, ...)
  LEVER_DIFF   differs on a lever-relevant field: which records come back, their order, page size and cursors,
               snippets and text, the key set (what a concise read drops), description length, spill class
  SPILL_OK / SPILL_DIFF   the platform spilled the result: the simulator must spill too, at the same size class
  SIM_ERROR    the simulator raised or returned an error where the platform returned data (or the reverse)
  PLATFORM_INFRA  the platform call failed on its own infrastructure (ECONNRESET, 0.2% of calls): not replayed, so
               the clone's state follows the platform's (a create that never happened is not made)
Writes: report.md (per tool family counts and examples), diffs.jsonl (every non-exact call).
"""
import argparse
import json
import os
import re
import subprocess
import sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from hgsim import core, cli  # noqa: E402
from extract_calls import iter_calls  # noqa: E402

PERSONA_SIMON = {"email": "simon.walker@harmonygames.co", "slack_id": "EMPLOYEE_0037_SLACK_ID",
                 "linear_id": "usr_eac7fcafa75e4935", "name": "Simon Walker"}

# fields whose difference does not change what the agent can learn about the task
COSMETIC = {
    "*": {"etag", "sizeEstimate", "htmlLink", "historyId", "iCalUID", "timeInStatusMinutes", "<key_order>"},
    "gdrive_search": {"permissions.*.id"}, "gdrive_list_recent_files": {"permissions.*.id"},
    "gdrive_get_file_metadata": {"permissions.*.id"},
    "gdocs_create_document": {"revisionId"}, "gdrive_share_file": {"id"},
}

FAMILY = [("slack_search", "Slack search"), ("slack_conversations_search", "Slack search"), ("slack_read", "Slack read"),
          ("slack_conversations_history", "Slack read"), ("slack_conversations_replies", "Slack read"),
          ("slack_send", "Slack write"), ("slack_", "Slack other"),
          ("gmail_search", "Gmail search"), ("gmail_list_messages", "Gmail search"), ("gmail_list_threads", "Gmail search"),
          ("gmail_get", "Gmail fetch"), ("gmail_reply", "Gmail write"), ("gmail_send", "Gmail write"), ("gmail_", "Gmail other"),
          ("gdrive_", "Drive"), ("gdocs_", "Docs"), ("gsheets_", "Docs"), ("gcal_", "Calendar"),
          ("linear_create", "Linear write"), ("linear_update", "Linear write"), ("linear_", "Linear read"),
          ("confluence_", "Confluence"), ("contacts_", "Other"), ("trello_", "Other"), ("get_time", "Other")]


def family(tool):
    for p, f in FAMILY:
        if tool.startswith(p):
            return f
    return "Other"


def psql_admin(sql):
    r = subprocess.run([core.PSQL, "-X", "-q", "-h", core.PGHOST, "-p", core.PGPORT, "-U", "postgres", "-d", "postgres",
                        "-c", sql], capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(r.stderr)


def clone(template, name):
    assert name.startswith("sim_") and template.startswith("sim_")
    psql_admin(f"DROP DATABASE IF EXISTS {name}")
    psql_admin(f"CREATE DATABASE {name} TEMPLATE {template}")


def drop(name):
    assert name.startswith("sim_")
    psql_admin(f"DROP DATABASE IF EXISTS {name}")


# ---------------------------------------------------------------- normalisation and diff
NOW_PATTERNS = [
    (re.compile(r"2025-10-0[12]T\d\d:\d\d:\d\d(\.\d+)?(Z|\+00:00)"), "<NOW_ISO>"),
    (re.compile(r"2025-(09-30|10-0[12])T\d\d:\d\d:\d\d[+-]\d\d:\d\d"), "<NOW_LOCAL>"),
    (re.compile(r"\b(Wed|Thu), [12] Oct 2025 \d\d:\d\d:\d\d \+0000"), "<NOW_HDR>"),
    (re.compile(r"\b17593\d{5}(\.\d{6}|\d{3})?\b"), "<NOW_EPOCH>"),
    (re.compile(r"\bp17593\d{11}\b"), "p<NOW_TS>"),
]


def norm_str(s, idmap):
    for a, b in idmap.items():
        if a in s:
            s = s.replace(a, b)
    for rx, rep in NOW_PATTERNS:
        s = rx.sub(rep, s)
    return s


def norm(o, idmap):
    if isinstance(o, dict):
        return {k: norm(v, idmap) for k, v in o.items()}
    if isinstance(o, list):
        return [norm(v, idmap) for v in o]
    if isinstance(o, str):
        return norm_str(o, idmap)
    return o


def _unb64(o):
    """Sent-mail bodies come back base64url-encoded; decode them so the run's id mapping applies inside."""
    import base64
    if isinstance(o, dict):
        for k, v in list(o.items()):
            if k == "data" and isinstance(v, str) and o.get("size") is not None:
                try:
                    o[k] = base64.urlsafe_b64decode(v + "=" * (-len(v) % 4)).decode("utf-8")
                except Exception:
                    pass
            else:
                _unb64(v)
    elif isinstance(o, list):
        for v in o:
            _unb64(v)
    return o


def strip_cosmetic(tool, o):
    """Drop values known to be unreproducible and irrelevant to any lever (opaque hashes)."""
    if tool.startswith("gdrive_") and isinstance(o, dict):
        for f in o.get("files", []) if isinstance(o.get("files"), list) else []:
            for p in f.get("permissions", []) or []:
                p.pop("id", None)
        for p in o.get("permissions", []) if isinstance(o.get("permissions"), list) else []:
            p.pop("id", None)
    return o


def _cosmetic(tool, path):
    pats = COSMETIC["*"] | COSMETIC.get(tool, set())
    gp = re.sub(r"\.\d+(?=\.|$)", ".*", path)
    last = path.split(".")[-1]
    return last in pats or gp in pats or any(gp.endswith("." + p) or gp == p for p in pats)


def diff(a, b, path="", out=None, limit=40):
    """Platform a vs simulator b: list of (path, kind, detail)."""
    out = [] if out is None else out
    if len(out) >= limit:
        return out
    if isinstance(a, dict) and isinstance(b, dict):
        ka, kb = list(a.keys()), list(b.keys())
        for k in ka:
            if k not in b:
                out.append((f"{path}.{k}".lstrip("."), "missing_in_sim", repr(a[k])[:120]))
        for k in kb:
            if k not in a:
                out.append((f"{path}.{k}".lstrip("."), "extra_in_sim", repr(b[k])[:120]))
        for k in ka:
            if k in b:
                diff(a[k], b[k], f"{path}.{k}", out, limit)
        if not any(x[1] in ("missing_in_sim", "extra_in_sim") for x in out) and ka != kb and set(ka) == set(kb):
            out.append((path.lstrip(".") or "<root>", "key_order", ""))
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            out.append((path.lstrip(".") or "<root>", "length", f"platform {len(a)} sim {len(b)}"))
        ida, idb = _ids(a), _ids(b)
        if ida and idb and ida != idb:
            sa, sb = set(ida), set(idb)
            kind = "order" if sa == sb else "records"
            out.append((path.lstrip(".") or "<root>", kind, f"only platform {sorted(sa - sb)[:4]} only sim {sorted(sb - sa)[:4]}"))
            return out
        for i, (x, y) in enumerate(zip(a, b)):
            diff(x, y, f"{path}.{i}", out, limit)
    else:
        if a != b:
            out.append((path.lstrip("."), "value", f"platform {repr(a)[:150]} | sim {repr(b)[:150]}"))
    return out


def _ids(lst):
    if not lst or not all(isinstance(x, dict) for x in lst):
        return None
    for k in ("id", "ts", "documentId", "identifier", "event_id"):
        if all(k in x for x in lst):
            return [str(x[k]) for x in lst]
    return None


INFRA = re.compile(r"ECONNRESET|socket connection was closed|ETIMEDOUT|502 Bad Gateway")
SPILL_N = re.compile(r"result \(([\d,]+) characters\)|Output too large \(([\d.]+)KB\)")


def classify(tool, plat, sim_shown, sim_err):
    """Returns (status, details)."""
    if plat["spill"]:
        m = SPILL_N.search(plat["result"])
        n_plat = int(m.group(1).replace(",", "")) if m and m.group(1) else int(float(m.group(2)) * 1000) if m else None
        n_sim = len(sim_shown)
        if n_sim > core.PLATFORM_INLINE_MAX:
            return "SPILL_OK", [("<spill>", "size", f"platform {n_plat} sim {n_sim}")]
        return "SPILL_DIFF", [("<spill>", "size", f"platform {n_plat} spilled, sim {n_sim} inline")]
    if plat["error"] or (not plat["wrapped"] and sim_err):
        if sim_err:
            return ("EXACT" if plat["result"] == sim_shown else "EQUAL_NORM"), []
        return "SIM_ERROR", [("<root>", "platform_error", plat["result"][:200])]
    if sim_err:
        return "SIM_ERROR", [("<root>", "sim_error", sim_shown[:200])]
    if not plat["wrapped"]:
        if sim_shown.startswith('{"result":'):
            return "LEVER_DIFF", [("<root>", "envelope", "platform raw, sim wrapped")]
        return (None, sim_shown) if sim_shown != plat["result"] else ("EXACT", [])
    if not sim_shown.startswith('{"result":'):
        return "LEVER_DIFF", [("<root>", "envelope", "platform wrapped, sim raw")]
    inner_sim = json.loads(sim_shown)["result"]
    if inner_sim == plat["result"]:
        return "EXACT", []
    return None, inner_sim


def replay_run(run_dir, template, dbname, idmap_global=None, tools=None, keep=False):
    traj = os.path.join(run_dir, "trajectory.json")
    calls = [c for c in iter_calls(traj, run_dir) if c["mcp"]]
    clone(template, dbname)
    t_first = None
    results = []
    idmap = {}
    try:
        for c in calls:
            if INFRA.search(c["result"][:300]) and not c["wrapped"]:
                results.append({"run": os.path.basename(run_dir.rstrip("/")), "seq": c["seq"], "tool": c["tool"],
                                "family": family(c["tool"]), "status": "PLATFORM_INFRA", "input": c["input"], "details": [],
                                "plat_len": c["result_len"], "sim_len": 0, "implemented": True})
                continue
            ts = c.get("ts")
            t = datetime.fromisoformat(ts.replace("Z", "+00:00")) if ts else None
            if t and t_first is None:
                t_first = t
            sim_now = datetime(2025, 10, 1, 7, 0, tzinfo=timezone.utc) + ((t - t_first) if t else timedelta(0))
            cfg = {"db": dbname, "persona": PERSONA_SIMON, "sandbox": None, "log": ""}
            ctx = core.Ctx(cfg, now_fn=lambda sim_now=sim_now: sim_now)
            tool = c["tool"].replace("mcp__hg:", "")
            inp = c["input"]
            if idmap:
                raw = json.dumps(inp)
                for k_, v_ in idmap.items():
                    if k_ in raw:
                        raw = raw.replace(k_, v_)
                inp = json.loads(raw)
            try:
                shown, err, impl = cli.run_tool(ctx, tool, inp)
            except Exception as e:
                shown, err, impl = json.dumps({"crash": str(e)[:300]}), True, True
            # learn the ids the run created, so later reads compare like for like
            if tool in cli.WRITE_TOOLS and c["wrapped"] and not err:
                try:
                    p, s = json.loads(c["result"]), json.loads(json.loads(shown)["result"])
                    for k in ("id", "ts", "threadId", "documentId", "identifier", "channel"):
                        if isinstance(p.get(k), str) and isinstance(s.get(k), str) and p[k] != s[k]:
                            idmap[p[k]] = s[k]
                            if k == "id" and "/" in p[k]:
                                idmap[p[k].split("/", 1)[1]] = s[k].split("/", 1)[1]
                            if k == "ts":
                                idmap[p[k].replace(".", "")] = s[k].replace(".", "")
                except Exception:
                    pass
            if tools and tool not in tools:
                continue
            status, det = classify(tool, c, shown, err)
            if status is None:
                inner_sim = det
                try:
                    dec = _unb64 if tool in ("gmail_send_message", "gmail_reply_to_message") else (lambda x: x)
                    pa = strip_cosmetic(tool, norm(dec(json.loads(c["result"])), idmap))
                    sb = strip_cosmetic(tool, norm(dec(json.loads(inner_sim)), idmap))
                except ValueError:
                    pa, sb = c["result"], inner_sim
                if pa == sb:
                    status, det = "EQUAL_NORM", []
                else:
                    d = diff(pa, sb)
                    lever = [x for x in d if not _cosmetic(tool, x[0]) and x[1] != "key_order"]
                    status = "LEVER_DIFF" if lever else "COSMETIC"
                    det = lever or d
            results.append({"run": os.path.basename(run_dir.rstrip("/")), "seq": c["seq"], "tool": tool, "family": family(tool),
                            "status": status, "input": c["input"], "details": det[:12], "plat_len": c["result_len"],
                            "sim_len": len(shown), "implemented": impl})
    finally:
        if not keep:
            drop(dbname)
    return results


def report(results, out_dir, per_tool=None):
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "diffs.jsonl"), "w") as f:
        for r in results:
            if r["status"] not in ("EXACT", "EQUAL_NORM", "PLATFORM_INFRA"):
                f.write(json.dumps(r) + "\n")
    fam = defaultdict(Counter)
    tool = defaultdict(Counter)
    for r in results:
        fam[r["family"]][r["status"]] += 1
        tool[r["tool"]][r["status"]] += 1
    cols = ["EXACT", "EQUAL_NORM", "COSMETIC", "SPILL_OK", "LEVER_DIFF", "SPILL_DIFF", "SIM_ERROR", "PLATFORM_INFRA"]
    L = ["# Fixture replay report", "", f"{len(results)} calls replayed.", "",
         "| Family | Calls | " + " | ".join(cols) + " |", "|---|---|" + "---|" * len(cols)]
    for f_, c in sorted(fam.items()):
        L.append(f"| {f_} | {sum(c.values())} | " + " | ".join(str(c.get(k, 0)) for k in cols) + " |")
    L += ["", "| Tool | Calls | " + " | ".join(cols) + " |", "|---|---|" + "---|" * len(cols)]
    for t, c in sorted(tool.items(), key=lambda x: -sum(x[1].values())):
        L.append(f"| {t} | {sum(c.values())} | " + " | ".join(str(c.get(k, 0)) for k in cols) + " |")
    L += ["", "## Lever diffs by kind", ""]
    kinds = Counter()
    for r in results:
        if r["status"] in ("LEVER_DIFF", "SPILL_DIFF", "SIM_ERROR"):
            for p, k, _ in r["details"][:3]:
                kinds[(r["tool"], re.sub(r"\.\d+", ".*", p), k)] += 1
    for (t, p, k), n in kinds.most_common(60):
        L.append(f"- {n} × {t} `{p}` {k}")
    L += ["", "## Cosmetic diffs by kind", ""]
    ck = Counter()
    for r in results:
        if r["status"] == "COSMETIC":
            for p, k, _ in r["details"][:3]:
                ck[(r["tool"], re.sub(r"\.\d+", ".*", p), k)] += 1
    for (t, p, k), n in ck.most_common(30):
        L.append(f"- {n} × {t} `{p}` {k}")
    open(os.path.join(out_dir, "report.md"), "w").write("\n".join(L) + "\n")
    return fam


def self_test():
    a = {"messages": [{"ts": "1", "text": "x", "reactions": []}], "has_more": False}
    b = {"messages": [{"ts": "1", "text": "y"}], "has_more": False}
    d = diff(a, b)
    assert ("messages.0.reactions", "missing_in_sim", "[]") in d and any(k == "value" for _, k, _ in d), d
    assert diff({"x": [{"id": "1"}, {"id": "2"}]}, {"x": [{"id": "2"}, {"id": "1"}]})[0][1] == "order"
    assert norm_str("2025-10-01T07:16:34Z ENG-1", {"ENG-1": "ENG-9"}) == "<NOW_ISO> ENG-9"
    assert _cosmetic("gdrive_search", "files.0.permissions.2.id") and not _cosmetic("gdrive_search", "files.0.name")
    assert family("slack_read_thread") == "Slack read" and family("gmail_get_messages_batch") == "Gmail fetch"
    print("replay self-test: PASS")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--template", default="sim_tpl_v52")
    ap.add_argument("--runs", nargs="*", default=[])
    ap.add_argument("--out", default=os.path.join(HERE, "fixtures", "replay"))
    ap.add_argument("--tools")
    ap.add_argument("--prefix", default="", help="clone-name prefix, so parallel replays do not collide")
    ap.add_argument("--map", nargs="*", default=[], help="run_dir=template pairs (overrides --template per run)")
    ap.add_argument("--keep-db", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    tools = set(a.tools.split(",")) if a.tools else None
    allr = []
    pairs = [(rd, a.template) for rd in a.runs] + [tuple(m.rsplit("=", 1)) for m in a.map]
    for k, (rd, tpl) in enumerate(pairs):
        name = f"sim_replay_{a.prefix}{k}"
        r = replay_run(rd, tpl, name, tools=tools, keep=a.keep_db)
        for x in r:
            x["template"] = tpl
        c = Counter(x["status"] for x in r)
        print(f"{rd}: {len(r)} calls {dict(c)}", flush=True)
        allr += r
    fam = report(allr, a.out)
    for f_, c in sorted(fam.items()):
        print(f"{f_:14s} {sum(c.values()):5d} " + " ".join(f"{k}={v}" for k, v in sorted(c.items())))
    print(f"report: {os.path.join(a.out, 'report.md')}")


if __name__ == "__main__":
    sys.exit(main())
