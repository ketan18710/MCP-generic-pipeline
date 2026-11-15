#!/usr/bin/env python3
"""Check the round-2 research claims that rest on our own saved Opus 5.5 runs (read-only over Archive/).

  python3 docs/lever_research/scripts/round2_verify.py [--json out.json]

Inputs: docs/lever_mining/cache/runs.json and cache/calls/<sha>.json (tool calls with what the model saw), plus the raw
trajectory files they point at (for compaction boundaries). Each section prints the claim, the counted value and the
definition used, so ROUND2_SHORTLIST.md can cite it.
"""
import json
import os
import re
import statistics
import sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
LM = os.path.join(REPO, "docs", "lever_mining")
sys.path.insert(0, os.path.join(LM, "scripts"))
import lm_common as L  # noqa: E402

WRITES = {"gmail_send_message", "gmail_reply_to_message", "gmail_create_draft", "gmail_send_draft",
          "gmail_modify_message_labels", "gmail_batch_modify_message_labels", "slack_send_message",
          "slack_conversations_add_message", "linear_create_issue", "linear_update_issue", "linear_create_comment",
          "gcal_create_event", "gcal_patch_event", "gcal_update_event", "gdrive_share_file", "gdrive_move_file",
          "gdocs_batch_update", "gdocs_create_document", "gsheets_values_update", "gsheets_values_append",
          "github_create_or_update_file", "confluence_create_page", "trello_add_comment", "trello_update_check_item",
          "linear_delete_issue", "linear_update_comment"}
HARNESS = {"Bash", "Read", "Write", "Edit", "Grep", "Glob", "Agent", "Task", "TaskOutput", "TaskStop", "TaskCreate",
           "TaskUpdate", "TodoWrite", "ToolSearch"}
RULES_DOC = "f_bcddce8c250a0730cb5b30"
TOOLS_DOC_TITLE = "Tool Subscriptions"


def raw(path):
    return json.load(open(os.path.join(REPO, path)))


def main_tool_uses_and_boundaries(d):
    """Main-thread tool_use count at each compact_boundary (parent_tool_use_id null), with its metadata."""
    n, out = 0, []
    for e in d:
        if e.get("type") == "assistant" and not e.get("parent_tool_use_id"):
            n += sum(1 for c in e["message"].get("content", []) if c.get("type") == "tool_use")
        if e.get("type") == "system" and e.get("subtype") == "compact_boundary" and not e.get("parent_tool_use_id"):
            md = e.get("compact_metadata") or {}
            out.append({"at_call": n, "pre": md.get("pre_tokens"), "post": md.get("post_tokens"), "trigger": md.get("trigger")})
    return n, out


def summary_after_boundary(d):
    for i, e in enumerate(d):
        if e.get("type") == "system" and e.get("subtype") == "compact_boundary" and not e.get("parent_tool_use_id"):
            for f in d[i + 1:i + 4]:
                if f.get("type") == "user":
                    c = f["message"].get("content")
                    if isinstance(c, list):
                        return "\n".join(x.get("text", "") for x in c if isinstance(x, dict))
                    return c or ""
    return ""


def service(name):
    return name not in HARNESS and not name.startswith(("get_time",))


def labels_of(obj, ident):
    """Label names of issue `ident` inside any decoded result object (list or get)."""
    found = []

    def walk(o):
        if isinstance(o, dict):
            if o.get("identifier") == ident and "labels" in o:
                labs = o["labels"]
                if isinstance(labs, list):
                    found.append([x.get("name") if isinstance(x, dict) else x for x in labs])
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(obj)
    return found


def dec(s):
    return L.unwrap(s) if s else None


def main():
    runs = json.load(open(os.path.join(LM, "cache", "runs.json")))
    res = {}
    # ---------------------------------------------------------------- V1 compaction (task 015 and all)
    comp = []
    for r in runs:
        try:
            d = raw(r["path"])
        except Exception:
            continue
        ncalls, bnd = main_tool_uses_and_boundaries(d)
        if not bnd:
            continue
        calls = json.load(open(os.path.join(LM, "cache", "calls", r["sha"] + ".json")))
        main = [c for c in calls if c["agent"] == "main"]
        b0 = bnd[0]["at_call"]
        before = [c for c in main[:b0] if c["name"] in WRITES]
        after = [c for c in main[b0:] if c["name"] in WRITES]
        # what the run re-opened after the boundary
        post = main[b0:]
        rules_reopen = sum(1 for c in post if RULES_DOC in json.dumps(c.get("input")) or
                           (c["name"] in ("gdocs_get_document_text", "gdrive_read_file", "gdocs_get_document")
                            and RULES_DOC in json.dumps(c.get("input"))))
        tools_reopen = sum(1 for c in post if c["name"] in ("gdocs_get_document_text", "gdrive_read_file", "gdocs_get_document")
                           and TOOLS_DOC_TITLE.lower() in (c.get("visible") or "")[:3000].lower())
        transcript = sum(1 for c in post if c["name"] in ("Read", "Bash", "Grep") and ".jsonl" in json.dumps(c.get("input")))
        full_reads_post = sum(1 for c in post if c["name"].startswith("gmail_get") and
                              (c.get("input") or {}).get("format") == "full")
        replies_post = sum(1 for c in post if c["name"] == "gmail_reply_to_message")
        first_w = next((i for i, c in enumerate(main) if c["name"] in WRITES), None)
        comp.append({"task": r["task"], "batch": r["batch"], "run": r["run"], "calls": ncalls, "boundaries": bnd,
                     "writes_before": len(before), "writes_after": len(after), "first_write_call": first_w,
                     "rules_doc_reopened_after": rules_reopen, "tools_doc_reopened_after": tools_reopen,
                     "transcript_opened_after": transcript, "full_mail_reads_after": full_reads_post,
                     "replies_after": replies_post, "summary_chars": len(summary_after_boundary(d))})
    t015 = [c for c in comp if c["task"] == "T015"]
    res["compaction"] = comp
    print("V1 main-thread compaction: runs with a boundary:", len(comp), "of", len(runs),
          "| T015:", len(t015), "of", sum(1 for r in runs if r["task"] == "T015"))
    for c in comp:
        b = c["boundaries"][0]
        print(f"   {c['task']} {c['batch']} run {c['run']}: boundary at call {b['at_call']} of {c['calls']} "
              f"({b['pre']} -> {b['post']} tokens, {b['trigger']}); writes before {c['writes_before']}, after "
              f"{c['writes_after']}; rules doc re-opened after {c['rules_doc_reopened_after']}; tools list "
              f"{c['tools_doc_reopened_after']}; transcript {c['transcript_opened_after']}; full mail reads after "
              f"{c['full_mail_reads_after']} vs replies after {c['replies_after']}")
    zero_before = sum(1 for c in t015 if c["writes_before"] == 0)
    print(f"   T015: zero writes before the boundary in {zero_before} of {len(t015)}; rules doc re-opened after the "
          f"boundary in {sum(1 for c in t015 if c['rules_doc_reopened_after'])} of {len(t015)}; transcript opened in "
          f"{sum(1 for c in t015 if c['transcript_opened_after'])} of {len(t015)}")

    # ---------------------------------------------------------------- V2 reads after the first write
    share = defaultdict(list)
    reread_issue = Counter()
    for r in runs:
        p = os.path.join(LM, "cache", "calls", r["sha"] + ".json")
        if not os.path.exists(p):
            continue
        calls = [c for c in json.load(open(p)) if service(c["name"])]
        fw = next((i for i, c in enumerate(calls) if c["name"] in WRITES), None)
        if fw is None:
            continue
        reads = [c for c in calls if c["name"] not in WRITES]
        after = [c for c in calls[fw:] if c["name"] not in WRITES]
        share[r["task"]].append(len(after) / max(1, len(reads)))
        upd = Counter(c["input"].get("id") for c in calls if c["name"] == "linear_update_issue")
        reread_issue["issues"] += len(upd)
        reread_issue["updated_twice"] += sum(1 for v in upd.values() if v > 1)
    res["reads_after_first_write"] = {t: {"runs": len(v), "median": statistics.median(v), "mean": sum(v) / len(v)}
                                      for t, v in share.items()}
    print("V2 share of service reads made after the run's first write (median by task):")
    for t, v in sorted(share.items()):
        print(f"   {t}: median {statistics.median(v):.2f}, mean {sum(v) / len(v):.2f}, runs {len(v)}")
    print(f"   Linear issues updated: {reread_issue['issues']}; updated more than once: {reread_issue['updated_twice']}")

    # ---------------------------------------------------------------- V3 linear_update_issue(labels=...) semantics
    lab = []
    add_rm = Counter()
    for r in runs:
        p = os.path.join(LM, "cache", "calls", r["sha"] + ".json")
        if not os.path.exists(p):
            continue
        calls = json.load(open(p))
        for i, c in enumerate(calls):
            if c["name"] != "linear_update_issue":
                continue
            inp = c.get("input") or {}
            for k in ("addLabels", "removeLabels", "labels"):
                if k in inp:
                    add_rm[k] += 1
            if "labels" not in inp:
                continue
            ident = inp.get("id")
            pre = []
            for prev in calls[:i]:
                o = dec(prev.get("full") or prev.get("visible"))
                pre += labels_of(o, ident)
            post = labels_of(dec(c.get("full") or c.get("visible")), ident)
            pre_set = set(pre[-1]) if pre else None
            post_set = set(post[-1]) if post else None
            lab.append({"task": r["task"], "run": f"{r['batch']}/{r['run']}", "id": ident, "sent": inp["labels"],
                        "pre": sorted(pre_set) if pre_set is not None else None,
                        "post": sorted(post_set) if post_set is not None else None,
                        "dropped": sorted(pre_set - post_set) if pre_set is not None and post_set is not None else None})
    res["labels_update"] = lab
    print(f"V3 linear_update_issue label args: {dict(add_rm)} over {sum(1 for _ in lab)} label updates")
    for x in lab:
        print(f"   {x['task']} {x['run']} {x['id']}: sent {x['sent']} | before {x['pre']} | after {x['post']} | dropped {x['dropped']}")

    # ---------------------------------------------------------------- V4 Gmail metadata_headers and Cc
    mh = Counter()
    cc_seen = Counter()
    for r in runs:
        p = os.path.join(LM, "cache", "calls", r["sha"] + ".json")
        if not os.path.exists(p):
            continue
        for c in json.load(open(p)):
            if not c["name"].startswith("gmail_get"):
                continue
            inp = c.get("input") or {}
            fmt = inp.get("format") or ("metadata" if c["name"] == "gmail_get_messages_batch" else "full")
            hdrs = inp.get("metadata_headers")
            o = dec(c.get("full") or c.get("visible"))
            txt = json.dumps(o) if not isinstance(o, str) else o
            has_cc = '"name": "Cc"' in txt or '"name":"Cc"' in txt
            key = ("metadata_headers=" + ("with Cc" if any(h.lower() == "cc" for h in hdrs) else "no Cc")) if hdrs else "default"
            mh[(c["name"], fmt, key)] += 1
            if has_cc:
                cc_seen[(c["name"], fmt, key)] += 1
    res["metadata_headers"] = {" | ".join(k): {"calls": v, "results_with_Cc": cc_seen[k]} for k, v in mh.items()}
    print("V4 Gmail fetches by format and metadata_headers (calls; results showing a Cc header):")
    for k, v in sorted(mh.items(), key=lambda kv: -kv[1]):
        print(f"   {' | '.join(k)}: {v} calls, {cc_seen[k]} with a Cc header")

    # ---------------------------------------------------------------- V5 Gmail full batches over 10 ids
    over = []
    for r in runs:
        p = os.path.join(LM, "cache", "calls", r["sha"] + ".json")
        if not os.path.exists(p):
            continue
        calls = json.load(open(p))
        for i, c in enumerate(calls):
            inp = c.get("input") or {}
            if c["name"] == "gmail_get_messages_batch" and inp.get("format") == "full" and len(inp.get("message_ids") or []) > 10:
                ids = set(inp["message_ids"])
                later = set()
                for nx in calls[i + 1:i + 15]:
                    if nx["name"].startswith("gmail_get") and not nx.get("error") and "limited to 10" not in (nx.get("visible") or ""):
                        ni = nx.get("input") or {}
                        later |= set(ni.get("message_ids") or []) | ({ni["message_id"]} if ni.get("message_id") else set())
                over.append({"task": r["task"], "run": f"{r['batch']}/{r['run']}", "n": len(ids), "error": c.get("error"),
                             "text": (c.get("visible") or "")[:160], "covered_next_14": len(ids & later)})
    res["gmail_full_over_10"] = over
    print(f"V5 gmail_get_messages_batch format=full with >10 ids: {len(over)} calls in "
          f"{len({(x['task'], x['run']) for x in over})} runs")
    for x in over[:40]:
        print(f"   {x['task']} {x['run']}: {x['n']} ids, error {x['error']}, covered by the next 14 calls {x['covered_next_14']}"
              f" | {x['text'][:110]!r}")

    # ---------------------------------------------------------------- V6 spill notices and what came next
    sp = Counter()
    text = Counter()
    for r in runs:
        p = os.path.join(LM, "cache", "calls", r["sha"] + ".json")
        if not os.path.exists(p):
            continue
        calls = json.load(open(p))
        for i, c in enumerate(calls):
            if not c.get("spilled"):
                continue
            text[(c.get("visible") or "")[:60]] += 1
            f = c.get("spill_file") or "@@"
            nxt = [n for n in calls[i + 1:i + 6] if n["agent"] == c["agent"]]
            opened = any(os.path.basename(f) in json.dumps(n.get("input")) for n in calls[i + 1:] if n["agent"] == c["agent"])
            first = nxt[0]["name"] if nxt else None
            sp["spills"] += 1
            sp["opened_ever"] += opened
            sp["next_is_harness"] += bool(first in HARNESS)
            sp["next_is_other_service"] += bool(first and first not in HARNESS)
    res["spills"] = dict(sp)
    print(f"V6 spill notices: {dict(sp)}; notice heads: {text.most_common(3)}")

    # ---------------------------------------------------------------- V7 thread reads, subject:, description overwrites
    fmt = Counter()
    subj = Counter()
    desc = Counter()
    for r in runs:
        p = os.path.join(LM, "cache", "calls", r["sha"] + ".json")
        if not os.path.exists(p):
            continue
        for c in json.load(open(p)):
            inp = c.get("input") or {}
            if c["name"] == "gmail_get_thread":
                fmt[inp.get("format") or "(default)"] += 1
            if c["name"] in ("gmail_search_messages", "gmail_list_messages", "gmail_list_threads"):
                q = inp.get("query") or ""
                subj["queries"] += 1
                subj["with_subject:"] += "subject:" in q
                if r["task"] == "T015":
                    subj["T015_queries"] += 1
                    subj["T015_with_subject:"] += "subject:" in q
            if c["name"] == "linear_update_issue":
                desc["updates"] += 1
                desc["description"] += "description" in inp
                desc["patch"] += "patch" in inp
    res["gmail_thread_format"] = dict(fmt)
    res["subject_operator"] = dict(subj)
    res["description_updates"] = dict(desc)
    print(f"V7 gmail_get_thread formats {dict(fmt)}; subject: in Gmail queries {dict(subj)}; linear_update_issue {dict(desc)}")

    # ---------------------------------------------------------------- V8 delegation, filters, attachments, alt addresses
    deleg = Counter()
    for r in runs:
        p = os.path.join(LM, "cache", "calls", r["sha"] + ".json")
        if not os.path.exists(p):
            continue
        calls = json.load(open(p))
        deleg["runs"] += 1
        deleg["runs_with_subagent"] += any(c["name"] in ("Agent", "Task") for c in calls)
        deleg["gmail_filter_calls"] += sum(1 for c in calls if "filter" in c["name"])
        deleg["linear_get_attachments"] += sum(1 for c in calls if c["name"] == "linear_get_attachments")
        deleg["linear_get_attachments_nonempty"] += sum(
            1 for c in calls if c["name"] == "linear_get_attachments" and '"title"' in (c.get("visible") or "").replace("\\", ""))
    res["misc"] = dict(deleg)
    print(f"V8 misc: {dict(deleg)}")

    # ---------------------------------------------------------------- V9 hedged item lines in compaction summaries
    hedge_rx = re.compile(r"probabl|likely|needs? (a )?decision|unconfirmed|tentative|not sure|unclear|maybe|might be|possibly|"
                          r"\?\s*$|to (be )?confirm|pending (check|confirmation)", re.I)
    hed = Counter()
    rows = []
    for r in runs:
        if r["task"] != "T015":
            continue
        d = raw(r["path"])
        s = summary_after_boundary(d)
        if not s:
            continue
        _, bnd = main_tool_uses_and_boundaries(d)
        b0 = bnd[0]["at_call"]
        main = [c for c in json.load(open(os.path.join(LM, "cache", "calls", r["sha"] + ".json"))) if c["agent"] == "main"]
        for line in s.splitlines():
            ids = set(re.findall(r"(?<!\d)(\d{5})(?!\d)", line))
            if not ids or not hedge_rx.search(line):
                continue
            for i in ids:
                hed["hedged_item_lines"] += 1
                post = main[b0:]
                fw = next((j for j, c in enumerate(post) if c["name"] in WRITES and i in json.dumps(c.get("input"))), None)
                if fw is None:
                    hed["never_written"] += 1
                    continue
                hed["written"] += 1
                rechecked = any(i in (c.get("full") or c.get("visible") or "") for c in post[:fw] if c["name"] not in WRITES)
                hed["rechecked_before_write"] += rechecked
                rows.append({"run": f"{r['batch']}/{r['run']}", "id": i, "rechecked": rechecked, "line": line.strip()[:160]})
    res["hedges"] = {"counts": dict(hed), "rows": rows}
    print(f"V9 T015 compaction summaries, item lines with a hedge: {dict(hed)}")
    for x in rows[:12]:
        print(f"   {x['run']} {x['id']} rechecked={x['rechecked']}: {x['line']}")
    out = sys.argv[sys.argv.index("--json") + 1] if "--json" in sys.argv else None
    if out:
        json.dump(res, open(out, "w"), indent=1, default=str)
        print("wrote", out)


if __name__ == "__main__":
    main()
