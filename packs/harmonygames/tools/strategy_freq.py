#!/usr/bin/env python3
"""strategy_freq: how saved Opus 5.5 runs actually search and read, by task and by request tag (pipeline update P-10).

    python3 tools/strategy_freq.py [--roots DIR ...] [--config tools/strategy_freq_tasks.json]
    python3 tools/strategy_freq.py --roots DIR ... --check-regression
    python3 tools/strategy_freq.py --roots DIR ... --labelling-sheet OUT.csv [--sheet-size 30]
    python3 tools/strategy_freq.py --self-test

It reads every run JSON under each root's `evidence/runs/` folders (any file name over 20 KB), keeps the runs whose own
`model` fields are mostly `claude-opus-5-5`, drops byte-identical copies (sha256), and labels each run:

| Label | Rule |
|---|---|
| request_nouns_first | a noun from the task's request or spec names (the config) is in one of the run's first ten search queries |
| sender_sweep | five or more Slack searches with `from:` in the query or a non-empty `filter_users_from` |
| action_word_search | three or more searches whose query holds a request verb (config) or a bank handle (config) |
| whole_dm_read | a history read of an IM or group DM that reached `has_more: false`, or 10 or more pages of one |
| language_switch | a search with non-ASCII letters after five or more ASCII-only searches (a Turkish word spelled only with ASCII letters, such as "iptal", is not seen) |
| persisted_page_grep | a shell call that reads a saved tool-result file (`tool-results/`) |
| counter_following | three or more thread or comment reads within two calls after a result that showed them as threaded or commented: a non-zero `reply_count` or `comments`, or a root whose `thread_ts` is its own `ts` (Slack listings show the marker, not the count) |

It prints each label's frequency by task and by request tag, and pages read per channel by container type (IM, group DM,
channel). The labels gate nothing until they pass the hand validation in the plan (P-10): two blind labellers on a
stratified set of at least 30 runs, per-label precision and recall of at least 0.8. `--labelling-sheet` writes that set,
without the tool's labels.
"""
import argparse
import collections
import csv
import glob
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
LABELS = ["request_nouns_first", "sender_sweep", "action_word_search", "whole_dm_read", "language_switch",
          "persisted_page_grep", "counter_following"]
SEARCH_KEYS = ("query", "search_query")


def walk(o, out):
    if isinstance(o, dict):
        t = o.get("type")
        if t in ("tool_use", "tool_call") and "name" in o:
            out.append(("use", o))
        elif t == "tool_result" and "tool_use_id" in o:
            out.append(("result", o))
        for v in o.values():
            walk(v, out)
    elif isinstance(o, list):
        for v in o:
            walk(v, out)


def result_text(content):
    if isinstance(content, list):
        return "\n".join(c.get("text", "") if isinstance(c, dict) else str(c) for c in content)
    return str(content or "")


def result_json(text):
    """The tool's JSON payload, unwrapping {"result": "<json>"}; None when it is not JSON."""
    try:
        d = json.loads(text)
    except (ValueError, TypeError):
        return None
    if isinstance(d, dict) and isinstance(d.get("result"), str):
        try:
            return json.loads(d["result"])
        except ValueError:
            return d
    return d


def iter_dicts(o):
    if isinstance(o, dict):
        yield o
        for v in o.values():
            yield from iter_dicts(v)
    elif isinstance(o, list):
        for v in o:
            yield from iter_dicts(v)


def task_of(path, current_task):
    m = re.search(r"/runs/(t0\d\d)_", path)
    if m:
        return "task" + m.group(1)[1:]
    m = re.search(r"Archive/(task\d+|review_L1_\d+|review_[0-9a-f]{24}|[0-9a-f]{24})", path)
    if m:
        return m.group(1)
    return current_task


def label_run(events, cfg_task, bank_handles):
    """(labels dict, pages list of (container type, pages)) for one run's events."""
    uses = [o for kind, o in events if kind == "use"]
    results = {o["tool_use_id"]: o for kind, o in events if kind == "result"}
    searches, sender_filtered = [], 0
    mpim_ids, reads = set(), collections.defaultdict(lambda: {"pages": 0, "whole": False})
    persisted = 0
    counter_events = 0
    recent_counts = collections.deque(maxlen=2)
    nouns = [n.lower() for n in (cfg_task or {}).get("nouns", [])]
    verbs = [v.lower() for v in (cfg_task or {}).get("verbs", [])] + [b.lower() for b in bank_handles]
    for u in uses:
        name = u["name"].lower()
        inp = u.get("input") if isinstance(u.get("input"), dict) else {}
        res = results.get(u.get("id"))
        payload = result_json(result_text(res.get("content"))) if res else None
        if payload is not None:
            for d in iter_dicts(payload):
                if d.get("is_mpim") is True and isinstance(d.get("id"), str):
                    mpim_ids.add(d["id"])
        query = next((str(inp[k]) for k in SEARCH_KEYS if k in inp and inp[k]), None)
        if query is not None and "mail" not in name:
            searches.append(query)
            if "slack" in name and ("from:" in query or inp.get("filter_users_from") not in (None, "", [])):
                sender_filtered += 1
        elif "slack" in name and "search" in name and inp.get("filter_users_from") not in (None, "", []):
            sender_filtered += 1
        if name.endswith("slack_read_channel") or "conversations_history" in name:
            ch = str(inp.get("channel_id") or inp.get("channel") or "")
            r = reads[ch]
            r["pages"] += 1
            raw = result_text(res.get("content")) if res else ""
            if re.search(r'\\?"has_more\\?"\s*:\s*false', raw):
                r["whole"] = True
        if name in ("bash", "shell") and "tool-results/" in str(inp.get("command", "")):
            persisted += 1
        thread_ts = str(inp.get("message_ts") or inp.get("thread_ts") or "")
        if ("read_thread" in name or "replies" in name) and thread_ts:
            if any(thread_ts in s for s in recent_counts):
                counter_events += 1
        if ("comments" in name) and inp.get("pull_number") is not None:
            if any(f"pr:{inp.get('pull_number')}" in s for s in recent_counts):
                counter_events += 1
        shown = set()
        if payload is not None:
            for d in iter_dicts(payload):
                rc = d.get("reply_count")
                if d.get("ts") and ((isinstance(rc, int) and rc > 0) or
                                    (d.get("thread_ts") and str(d.get("thread_ts")) == str(d["ts"]))):
                    shown.add(str(d["ts"]))
                cm = d.get("comments")
                if isinstance(cm, int) and cm > 0 and d.get("number") is not None:
                    shown.add(f"pr:{d['number']}")
        recent_counts.append(shown)
    ascii_run, switched = 0, False
    for q in searches:
        if re.search(r"[^\x00-\x7f]", q):
            if ascii_run >= 5:
                switched = True
                break
        else:
            ascii_run += 1
    labels = {
        "request_nouns_first": (any(n in q.lower() for q in searches[:10] for n in nouns) if nouns else None),
        "sender_sweep": sender_filtered >= 5,
        "action_word_search": sum(1 for q in searches if any(v in q.lower() for v in verbs)) >= 3,
        "whole_dm_read": any((ch.startswith("D") or ch in mpim_ids) and (r["whole"] or r["pages"] >= 10)
                             for ch, r in reads.items()),
        "language_switch": switched,
        "persisted_page_grep": persisted >= 1,
        "counter_following": counter_events >= 3,
    }
    pages = [("im" if ch.startswith("D") else "group_dm" if ch in mpim_ids else "channel", r["pages"])
             for ch, r in reads.items() if ch]
    return labels, pages, {"sender_filtered_searches": sender_filtered, "searches": len(searches)}


def scan(roots, config, current_task="task013", model="claude-opus-5-5"):
    files = set()
    for root in roots:
        for pat in ("**/evidence/runs/**/*.json", "evidence/runs/**/*.json"):
            for f in glob.glob(os.path.join(root, pat), recursive=True):
                if os.path.getsize(f) > 20000:
                    files.add(os.path.abspath(f))
    seen, runs, skipped = set(), [], collections.Counter()
    for f in sorted(files):
        raw = open(f, "rb").read()
        h = hashlib.sha256(raw).hexdigest()
        if h in seen:
            skipped["duplicate"] += 1
            continue
        seen.add(h)
        text = raw.decode("utf-8", "ignore")
        models = collections.Counter(re.findall(r'"model"\s*:\s*"([a-z0-9.\-\[\]]+)"', text))
        if not models:
            skipped["no model field"] += 1
            continue
        if models.most_common(1)[0][0] != model:
            skipped["other model"] += 1
            continue
        try:
            data = json.loads(text)
        except ValueError:
            skipped["not json"] += 1
            continue
        events = []
        walk(data, events)
        if not any(kind == "use" for kind, _ in events):
            skipped["no tool calls"] += 1
            continue
        task = task_of(f, current_task)
        cfg_task = config["tasks"].get(task)
        labels, pages, counts = label_run(events, cfg_task, config.get("bank_handles", []))
        runs.append({"path": f, "sha": h[:12], "task": task, "labels": labels, "pages": pages, "counts": counts,
                     "tags": sorted((cfg_task or {}).get("tags", {}))})
    return runs, skipped


def pct(values, q):
    if not values:
        return "-"
    s = sorted(values)
    return str(s[min(len(s) - 1, int(q * len(s)))])


def report(runs, skipped):
    lines = [f"runs: {len(runs)} unique {''} (skipped: {dict(skipped)})"]
    by_task = collections.defaultdict(list)
    for r in runs:
        by_task[r["task"]].append(r)
    head = "  " + f"{'task':16}{'runs':>5}" + "".join(f"{l[:12]:>14}" for l in LABELS)
    lines += ["", "By task (runs with the label / runs where it applies)", head]
    for t in sorted(by_task):
        rs = by_task[t]
        cells = []
        for l in LABELS:
            vals = [r["labels"][l] for r in rs if r["labels"][l] is not None]
            cells.append(f"{sum(vals)}/{len(vals)}" if vals else "-")
        lines.append("  " + f"{t:16}{len(rs):>5}" + "".join(f"{c:>14}" for c in cells))
    lines += ["", "By request tag (runs of tagged tasks only)"]
    tags = sorted({t for r in runs for t in r["tags"]})
    for tag in tags:
        rs = [r for r in runs if tag in r["tags"]]
        cells = []
        for l in LABELS:
            vals = [r["labels"][l] for r in rs if r["labels"][l] is not None]
            cells.append(f"{l}={sum(vals)}/{len(vals)}" if vals else f"{l}=-")
        lines.append(f"  {tag:18} {len(rs):3} runs: " + ", ".join(cells))
    untagged = [r for r in runs if not r["tags"]]
    vals = [r["labels"]["sender_sweep"] for r in untagged]
    lines.append(f"  {'untagged':18} {len(untagged):3} runs: sender_sweep={sum(vals)}/{len(vals)}")
    lines += ["", "Pages read per channel, by container type (median / 80th percentile / max, over channel reads)"]
    pg = collections.defaultdict(list)
    for r in runs:
        for kind, n in r["pages"]:
            pg[kind].append(n)
    for kind in sorted(pg):
        v = pg[kind]
        lines.append(f"  {kind:9} {len(v):5} channel reads: {pct(v, 0.5)} / {pct(v, 0.8)} / {max(v)}")
    return lines


def check_regression(runs):
    """The P-10 regression: the update plan's §1.4 recount (sender sweeps by task)."""
    want = {"task011": (12, 21), "task012": (7, 13), "task013": (1, 8)}
    out, ok = [], True
    by_task = collections.defaultdict(list)
    for r in runs:
        by_task[r["task"]].append(r["labels"]["sender_sweep"])
    for t, (k, n) in want.items():
        got = (sum(by_task[t]), len(by_task[t]))
        if not by_task[t]:
            out.append(f"  {t}: no runs under these roots (skipped)")
            continue
        good = got == (k, n)
        ok &= good
        out.append(f"  {t}: sender sweep {got[0]}/{got[1]} (expected {k}/{n}) {'OK' if good else 'DIFF'}")
    others = [x for t, v in by_task.items() if t not in want for x in v]
    good = sum(others) == 0
    ok &= good
    out.append(f"  other tasks and reviews: sender sweep {sum(others)}/{len(others)} (expected 0) {'OK' if good else 'DIFF'}")
    total = sum(len(v) for v in by_task.values())
    sweeps = sum(sum(v) for v in by_task.values())
    if all(by_task[t] for t in want):
        good = (sweeps, total) == (20, 157)
        ok &= good
        out.append(f"  all: {sweeps}/{total} (expected 20/157) {'OK' if good else 'DIFF'}")
    return ok, out


def labelling_sheet(runs, path, size=30, seed=13):
    """A stratified set with at least five runs per label the tool marks positive, written blind (no tool labels)."""
    import random
    rnd = random.Random(seed)
    chosen = []
    for l in LABELS:
        pos = [r for r in runs if r["labels"][l] and r not in chosen]
        rnd.shuffle(pos)
        chosen += pos[:5]
    rest = [r for r in runs if r not in chosen]
    rnd.shuffle(rest)
    chosen += rest[: max(0, size - len(chosen))]
    rnd.shuffle(chosen)
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["run", "task", "sha12"] + [f"{l} (yes/no)" for l in LABELS] + ["notes"])
        for r in chosen:
            w.writerow([os.path.relpath(r["path"], REPO) if r["path"].startswith(REPO) else r["path"], r["task"],
                        r["sha"]] + [""] * len(LABELS) + [""])
    key = path + ".key.json"
    with open(key, "w") as f:
        json.dump({r["sha"]: r["labels"] for r in chosen}, f, indent=1)
    return len(chosen), key


def score_sheet(sheet, key_path, threshold=0.8):
    """Per-label precision and recall of the tool against a settled hand-labelled sheet (yes/no cells)."""
    key = json.load(open(key_path))
    rows = list(csv.DictReader(open(sheet)))
    out, ok = [], True
    for l in LABELS:
        col = f"{l} (yes/no)"
        tp = fp = fn = n = 0
        for r in rows:
            hand = (r.get(col) or "").strip().lower()
            tool = key.get(r["sha12"], {}).get(l)
            if hand not in ("yes", "no") or tool is None:
                continue
            n += 1
            h = hand == "yes"
            tp += tool and h
            fp += tool and not h
            fn += (not tool) and h
        prec = tp / (tp + fp) if tp + fp else None
        rec = tp / (tp + fn) if tp + fn else None
        positives = tp + fn
        good = positives >= 5 and prec is not None and rec is not None and prec >= threshold and rec >= threshold
        ok &= good
        fmt = lambda x: "-" if x is None else f"{x:.2f}"
        out.append(f"  {l:22} cells {n:3}  hand positives {positives:3}  precision {fmt(prec)}  recall {fmt(rec)}  "
                   f"{'USABLE' if good else 'NOT USABLE'}")
    return ok, out


def self_test():
    def use(i, name, **inp):
        return {"type": "tool_use", "id": f"u{i}", "name": name, "input": inp}

    def res(i, payload):
        return {"type": "tool_result", "tool_use_id": f"u{i}", "content": json.dumps({"result": json.dumps(payload)})}

    ev = []
    i = 0
    for q in ["revive token", "banner", "a", "b", "c"]:
        i += 1
        ev += [use(i, "mcp__hg__slack_search_public_and_private", query=q), res(i, {"messages": []})]
    for p in ["Julia", "Robert", "Marcus", "Martin", "Leonard"]:
        i += 1
        ev += [use(i, "mcp__hg__slack_conversations_search_messages", search_query="swap", filter_users_from=p),
               res(i, {"messages": [{"ts": f"10{i}.1", "reply_count": 2}]})]
    i += 1
    ev += [use(i, "mcp__hg__slack_search_public_and_private", query="vazgeçtik"), res(i, {})]
    i += 1
    ev += [use(i, "mcp__hg__slack_read_channel", channel_id="D123"), res(i, {"messages": [], "has_more": False})]
    for k in range(3):
        i += 1
        prev = i - 1
        ev += [use(i, "mcp__hg__slack_search_public_and_private", query="x"),
               res(i, {"messages": [{"ts": f"20{k}.1", "reply_count": 1}]})]
        i += 1
        ev += [use(i, "mcp__hg__slack_read_thread", channel_id="C1", message_ts=f"20{k}.1"), res(i, {"messages": []})]
    i += 1
    ev += [use(i, "Bash", command="cd /x/tool-results/ && jq . f.txt"), res(i, "ok")]
    cfg = {"nouns": ["revive"], "verbs": ["swap"]}
    labels, pages, counts = label_run([(("use" if e["type"] == "tool_use" else "result"), e) for e in ev], cfg,
                                      ["instead"])
    want = {"request_nouns_first": True, "sender_sweep": True, "action_word_search": True, "whole_dm_read": True,
            "language_switch": True, "persisted_page_grep": True, "counter_following": True}
    bad = {k: labels[k] for k in want if labels[k] != want[k]}
    empty, _, _ = label_run([], {"nouns": ["revive"]}, [])
    bad.update({f"empty {k}": v for k, v in empty.items() if v not in (False,)})
    print("self-test:", "PASS" if not bad else f"FAIL {bad}")
    return 0 if not bad else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--roots", nargs="*", default=[os.path.join(REPO, "Archive"), os.path.join(REPO, "task")])
    ap.add_argument("--config", default=os.path.join(HERE, "strategy_freq_tasks.json"))
    ap.add_argument("--current-task", default="task013", help="name for runs found under a live task/ folder")
    ap.add_argument("--check-regression", action="store_true")
    ap.add_argument("--labelling-sheet")
    ap.add_argument("--sheet-size", type=int, default=30)
    ap.add_argument("--score-sheet", help="a settled, hand-labelled sheet; scored against its .key.json")
    ap.add_argument("--json", help="write per-task run and label counts, with each task's request tags")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    if a.self_test:
        return self_test()
    if a.score_sheet:
        ok, lines = score_sheet(a.score_sheet, a.score_sheet.rsplit(".", 1)[0] + ".csv.key.json"
                                if not os.path.exists(a.score_sheet + ".key.json") else a.score_sheet + ".key.json")
        print("\n".join(lines) + f"\nLABELS {'ALL USABLE' if ok else 'NOT ALL USABLE'} (precision and recall >= 0.8, "
              "at least five hand positives)")
        return 0 if ok else 1
    config = json.load(open(a.config))
    runs, skipped = scan([r for r in a.roots if os.path.isdir(r)], config, a.current_task)
    print("\n".join(report(runs, skipped)))
    rc = 0
    if a.check_regression:
        ok, lines = check_regression(runs)
        print("\nRegression (plan §1.4)\n" + "\n".join(lines) + f"\nREGRESSION {'PASS' if ok else 'FAIL'}")
        rc = 0 if ok else 1
    if a.json:
        tasks = {}
        for r in runs:
            t = tasks.setdefault(r["task"], {"tags": sorted(config.get("tasks", {}).get(r["task"], {}).get("tags", {})),
                                             "runs": 0, "hits": {l: 0 for l in LABELS}})
            t["runs"] += 1
            for l in LABELS:
                t["hits"][l] += bool(r["labels"][l])
        json.dump({"labels": LABELS, "tasks": tasks}, open(a.json, "w"), indent=1, sort_keys=True)
        print(f"\nper-task label counts -> {a.json} (for trap_plan_check.py --strategy-freq)")
    if a.labelling_sheet:
        n, key = labelling_sheet(runs, a.labelling_sheet, a.sheet_size)
        print(f"\nlabelling sheet: {n} runs -> {a.labelling_sheet} (tool labels kept apart in {key}; do not open it "
              "before both labellers finish)")
    return rc


if __name__ == "__main__":
    sys.exit(main())
