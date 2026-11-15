#!/usr/bin/env python3
"""Pass A, step 2: per run, which records came back in full, in part, only as a listed ID, or not at all.

python3 classify.py T015 -> cache/attn_T015.json

What the model saw = the visible text of every tool result (main agent and sub-agents kept apart), with Gmail base64
bodies decoded and JSON payloads unwrapped. A spilled result's file counts only through what the run printed back;
its full payload is kept as a separate "file only" layer.

Probes are 6-word windows that occur in exactly one record of the database's pool. A record is
  FULL     if a probe from its last 40% (past word 15) came back (records of 20 words or fewer: any probe),
  PART     if only probes from earlier in the record came back (a snippet, a cut read-back),
  LISTED   if only its ID came back (a search hit list, a thread list),
  NONE     otherwise.
Records with no unique window (pure template copies) are UNPROBED and kept out of the rates.
"""
import base64
import collections
import json
import os
import re
import sys

import lm_common as L
from tasks import TASKS, db_for

N = 6
ID_RES = [re.compile(r"<[^<>\s\"\\]+@[^<>\s\"\\]+>"), re.compile(r"\b\d{10}\.\d{6}\b"), re.compile(r"\bf_[0-9a-f]{22}\b"),
          re.compile(r"\bevt_[0-9a-zA-Z_]{8,40}\b"), re.compile(r"\b[A-Z]{2,5}-\d{1,5}\b"), re.compile(r"\b[0-9a-f]{32}\b")]
B64 = re.compile(r"^[A-Za-z0-9_\-+/=\s]{24,}$")


def strings(o, acc):
    if isinstance(o, str):
        acc.append(o)
    elif isinstance(o, dict):
        for k, v in o.items():
            if k in ("data", "raw") and isinstance(v, str) and B64.match(v[:2000]):
                try:
                    acc.append(base64.urlsafe_b64decode(v + "=" * (-len(v) % 4)).decode("utf8", "ignore"))
                    continue
                except Exception:
                    pass
            strings(v, acc)
    elif isinstance(o, list):
        for v in o:
            strings(v, acc)


def text_of(s):
    o = L.unwrap(s)
    if isinstance(o, str):
        # Bash output may itself be JSON lines; base64 blobs inside it are decoded where they parse
        acc = [o]
        for m in re.finditer(r'"data"\s*:\s*"([A-Za-z0-9_\-+/=]{40,})"', o):
            v = m.group(1)
            try:
                acc.append(base64.urlsafe_b64decode(v + "=" * (-len(v) % 4)).decode("utf8", "ignore"))
            except Exception:
                pass
        return "\n".join(acc)
    acc = []
    strings(o, acc)
    return "\n".join(acc)


def ids_in(s):
    out = set()
    for r in ID_RES:
        out.update(r.findall(s))
    return out


def run_layers(calls):
    lay = {"main": [], "sub": [], "file": []}
    for c in calls:
        if c["name"] in ("Write", "Edit", "TodoWrite", "ToolSearch"):
            continue
        k = "main" if c["agent"] == "main" else "sub"
        if c["spilled"]:
            if c.get("full"):
                lay["file"].append(text_of(c["full"]))
        else:
            lay[k].append(text_of(c["visible"]))
    return {k: "\n".join(v) for k, v in lay.items()}


def build_probes(recs):
    freq = collections.Counter()
    words = []
    for r in recs:
        w = L.norm_words(r["text"])
        words.append(w)
        freq.update(L.ngrams(w, N))
    probes = {}
    meta = []
    for i, (r, w) in enumerate(zip(recs, words)):
        n = len(w)
        # header line: Gmail subject, Drive name, event summary, issue title (Slack has none)
        htxt = r["text"].split("\n", 1)[0] if r["svc"] in ("gmail", "drive", "gcal", "linear") else ""
        hw = len(L.norm_words(htxt))
        body = r["text"][len(htxt):] if htxt else r["text"]
        # Gmail list/metadata calls return a ~100-character snippet of the body; beyond it means the body was opened
        zone = hw + (len(L.norm_words(body.lstrip()[:120])) if r["svc"] == "gmail" else 0)
        bw = n - hw
        late_start = max(zone, hw + int(bw * 0.6)) if bw > 20 else n
        uq = [(j, " ".join(w[j:j + N])) for j in range(max(0, n - N + 1)) if freq[" ".join(w[j:j + N])] == 1]
        if not uq:
            meta.append({"words": n, "probed": False})
            continue
        # level 0: header and snippet zone; 1: body past the snippet; 2: the last 40% of a long body
        z0 = [g for j, g in uq if j < zone][:6]
        z1 = [g for j, g in uq if zone <= j < late_start][:6]
        z2 = [g for j, g in uq if j >= late_start][-6:]
        for lvl, gs in ((0, z0), (1, z1), (2, z2)):
            for g in gs:
                probes[g] = (i, lvl)
        body_in_zone = n <= zone + 2
        meta.append({"words": n, "probed": bool(z1 or z2 or body_in_zone), "lv": [bool(z0), bool(z1), bool(z2)],
                     "body_in_zone": body_in_zone})
    return probes, meta


def status_of(lv_seen, m):
    """FULL, CUT (body past the snippet came back but not its end), PART (header or snippet only)."""
    has0, has1, has2 = m["lv"]
    if 2 in lv_seen or (1 in lv_seen and not has2):
        return "FULL"
    if 1 in lv_seen:
        return "CUT"
    if 0 in lv_seen:
        return "FULL" if m["body_in_zone"] else "PART"
    return None


def scan(text, probes):
    w = L.norm_words(text)
    hit = collections.defaultdict(set)
    for j in range(len(w) - N + 1):
        g = " ".join(w[j:j + N])
        p = probes.get(g)
        if p:
            hit[p[0]].add(p[1])
    return hit


def rec_ids(r):
    if r["svc"] == "gmail":
        m = re.search(r"(<[^>]+>)", r["id"])
        return {m.group(1)} if m else {r["id"]}
    if r["svc"] == "slack":
        return {r["ts"], r["id"]}
    if r["svc"] == "drive":
        return {r["file_id"]}
    return {r["id"]}


def main(task):
    cfg = TASKS[task]
    runs = [r for r in L.discover_runs() if r["task"] == task]
    by_db = collections.defaultdict(list)
    for r in runs:
        db = db_for(task, r["batch"])
        if db:
            by_db[db].append(r)
    out = {"task": task, "runs": {}, "records": {}, "db_records": {}}
    for db, rs in sorted(by_db.items()):
        recs = json.load(open(os.path.join(L.CACHE, f"records_{task}_{db}.json")))["records"]
        probes, meta = build_probes(recs)
        out["db_records"][db] = [r["svc"] + ":" + r["id"] for r in recs]
        idx = collections.defaultdict(list)
        for i, r in enumerate(recs):
            for t in rec_ids(r):
                idx[t].append(i)
        for i, r in enumerate(recs):
            key = r["svc"] + ":" + r["id"]
            if key not in out["records"]:
                rr = {k: v for k, v in r.items() if k != "text"}
                rr["chars"] = len(r["text"])
                rr["text_head"] = r["text"][:160]
                rr.update(meta[i])
                out["records"][key] = rr
        for r in rs:
            calls = json.load(open(os.path.join(L.CACHE, "calls", r["sha"] + ".json")))
            lay = run_layers(calls)
            status = {}
            hits = {k: scan(v, probes) for k, v in lay.items()}
            vis_ids = ids_in(lay["main"] + "\n" + lay["sub"])
            for i, r2 in enumerate(recs):
                if not meta[i]["probed"]:
                    st = "UNPROBED"
                else:
                    hm, hs, hf = hits["main"].get(i, set()), hits["sub"].get(i, set()), hits["file"].get(i, set())
                    st = status_of(hm | hs, meta[i])
                    if st is None:
                        st = "LISTED" if rec_ids(r2) & vis_ids else "NONE"
                    elif not hm or status_of(hm, meta[i]) != st:
                        st += "_SUB"
                    if not st.startswith("FULL") and status_of(hf, meta[i]) == "FULL":
                        st += "+FILE"
                if st != "NONE":
                    status[r2["svc"] + ":" + r2["id"]] = st
            out["runs"][L.run_key(r)] = {"db": db, "batch": r["batch"], "status": status,
                                        "n_records": len(recs), "sha": r["sha"]}
            c = collections.Counter(v.split("+")[0].replace("_SUB", "") for v in status.values())
            print(L.run_key(r), db[-8:], dict(c), flush=True)
    json.dump(out, open(os.path.join(L.CACHE, f"attn_{task}.json"), "w"))


if __name__ == "__main__":
    main(sys.argv[1])
