#!/usr/bin/env python3
"""Visibility audit: how often saved runs open a record they were shown only in cut form, by stratum.

  python3 core/sim/expansion_audit.py --inventory ~/.hgmcp_runs/backtest_inventory.json [--extra traj.json ...]
      [--out docs/cleanup/EXPANSION_PRICES.md]

A decider placed where the open rate is p is missed with probability about 1 - p. Place partial traps where p is
0.3-0.7; strata with p near 0 are walls (at most a third of the planned loss, AGENTS §8). Strata:
  gmail   mails shown by search/list (ids) or a metadata batch (snippet), opened later in full; by sender kind and
          by position in the result list
  slack   thread roots with replies shown by a channel read, thread opened later; by reply count
  search  Slack searches that report more results than they return, next page requested
  drive   files shown by a Drive/Docs search, content read later
  linear  issues shown by a list, opened later with get_issue
  dm      DM and group-DM channels shown by a channel list, history read later
"""
import argparse, collections, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pack  # noqa: E402
PREFIX = pack.tool_prefix(pack.load()) if os.environ.get("EP_PACK") else "mcp__hg__"

REPO = os.getcwd()  # paths in the inventory are relative to --root (default: the current directory)
AUTO = re.compile(r"calendar|noreply|no-reply|notification|digest|jira|linear\.app|slack|github|google|trello|figma|unity|apple|testflight", re.I)


def events(path):
    t = json.load(open(path))
    calls = {}
    for e in t:
        if not isinstance(e, dict):
            continue
        if e.get("type") == "assistant":
            for x in e["message"].get("content", []):
                if x.get("type") == "tool_use":
                    calls[x["id"]] = (pack.strip_prefix(x["name"]), x["input"])
        elif e.get("type") == "user" and isinstance(e.get("message", {}).get("content"), list):
            for x in e["message"]["content"]:
                if x.get("type") == "tool_result" and x["tool_use_id"] in calls:
                    cc = x.get("content")
                    yield calls[x["tool_use_id"]], (cc if isinstance(cc, str) else json.dumps(cc))


def payload(s):
    try:
        o = json.loads(s)
        return json.loads(o["result"]) if isinstance(o, dict) and isinstance(o.get("result"), str) else o
    except Exception:
        return None


STOP = set("about after again against also another because before being below between both could does doing during each from have having here into itself just more most myself other ought over same should some such than that their them then there these they this those through under until very were what when where which while whom with would your yours yourself everyone something".split())


def words(t):
    return {w for w in re.findall(r"[a-z][a-z0-9&]{4,}", (t or "").lower()) if w not in STOP}


def audit(paths, prompts):
    shown, opened = collections.Counter(), collections.Counter()

    def bump(k, hit):
        shown[k] += 1
        opened[k] += 1 if hit else 0

    for p in paths:
        pw = prompts.get(p, set())
        ev = list(events(p))
        g_txt, s_txt = {}, {}
        g_seen, g_open, s_roots, s_open, d_seen, d_open, l_seen, l_open, dm_seen, dm_open = {}, set(), {}, set(), set(), set(), set(), set(), set(), set()
        more = []
        for (n, i), s in ev:
            r = payload(s)
            if n in ("gmail_search_messages", "gmail_list_messages") and isinstance(r, dict):
                for rank, m in enumerate(r.get("messages") or []):
                    g_seen.setdefault(m.get("id"), ("id-only", rank))
            elif n == "gmail_get_messages_batch" and isinstance(r, dict):
                full = (i.get("format") or "metadata") == "full"
                for m in r.get("messages") or []:
                    if full:
                        g_open.add(m.get("id"))
                        continue
                    hdr = {h.get("name", "").lower(): h.get("value", "") for h in (m.get("payload", {}).get("headers") or [])}
                    kind = "automated" if AUTO.search(hdr.get("from", "") + " " + hdr.get("subject", "")) else "colleague"
                    g_txt[m.get("id")] = hdr.get("subject", "") + " " + (m.get("snippet") or "")
                    prev = g_seen.get(m.get("id"), (None, 99))
                    g_seen[m.get("id")] = (kind, prev[1])
            elif n == "gmail_get_message":
                g_open.add(i.get("message_id"))
            elif n == "gmail_get_thread" and isinstance(r, dict):
                for m in r.get("messages") or []:
                    g_open.add(m.get("id"))
            elif n in ("slack_read_channel", "slack_conversations_history") and isinstance(r, dict):
                ch = i.get("channel_id") or i.get("channel")
                for m in r.get("messages") or []:
                    if m.get("thread_ts") == m.get("ts"):
                        s_roots[(ch, m["ts"])] = m.get("reply_count")
                        s_txt[(ch, m["ts"])] = m.get("text") or ""
            elif n in ("slack_read_thread", "slack_conversations_replies"):
                s_open.add((i.get("channel_id") or i.get("channel"), str(i.get("message_ts") or i.get("thread_ts") or i.get("ts"))))
            elif n == "slack_search_public_and_private" and isinstance(r, dict):
                more.append((json.dumps({k: v for k, v in i.items() if k != "cursor"}, sort_keys=True), bool(r.get("has_more")), bool(i.get("cursor"))))
            elif n in ("gdrive_search", "gdocs_search_documents") and isinstance(r, dict):
                for f in (r.get("files") or r.get("documents") or []):
                    d_seen.add(f.get("id"))
            elif n in ("gdrive_read_file", "gdocs_get_document_text", "gdocs_get_document", "gdrive_get_file_content"):
                d_open.add(i.get("file_id") or i.get("fileId") or i.get("document_id") or i.get("documentId") or i.get("id"))
            elif n in ("linear_list_issues", "linear_search_issues") and isinstance(r, dict):
                for x in r.get("issues") or []:
                    l_seen.add(x.get("identifier") or x.get("id"))
            elif n == "linear_get_issue":
                l_open.add(str(i.get("id") or i.get("issueId") or i.get("identifier")))
            elif n in ("slack_channels_list",) and isinstance(r, dict):
                for c in r.get("channels") or []:
                    if c.get("is_im") or c.get("is_mpim"):
                        dm_seen.add(c.get("id"))
            if n in ("slack_read_channel", "slack_conversations_history"):
                ch = i.get("channel_id") or i.get("channel") or ""
                if ch.startswith("D") or ch in dm_seen:
                    dm_open.add(ch)
        for mid, (kind, rank) in g_seen.items():
            if mid:
                bump(f"gmail · {kind}", mid in g_open)
                if mid in g_txt:
                    bump(f"gmail · {kind} · {'on-topic' if words(g_txt[mid]) & pw else 'off-topic'}", mid in g_open)
                bump(f"gmail · rank {'1-10' if rank < 10 else ('11-50' if rank < 50 else '51+')}", mid in g_open)
        for key, rc in s_roots.items():
            b = "unknown" if rc is None else ("1-2" if rc <= 2 else ("3-9" if rc <= 9 else "10+"))
            bump(f"slack thread · replies {b}", key in s_open)
            bump(f"slack thread · {'on-topic' if words(s_txt.get(key)) & pw else 'off-topic'} root", key in s_open)
        seen_q = {}
        for q, has_more, is_page in more:
            if is_page:
                seen_q[q] = True
        for q, has_more, is_page in more:
            if has_more and not is_page:
                bump("search · next page after a cut result", seen_q.get(q, False))
        for x in d_seen:
            bump("drive · file shown by search", x in d_open)
        for x in l_seen:
            bump("linear · issue shown by list", x in l_open)
        for x in dm_seen:
            bump("dm · DM shown by channel list", x in dm_open)
    return shown, opened, len(paths)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--inventory", required=True, help="JSON list of {prompt_file, run_dirs:[trajectory paths]}")
    ap.add_argument("--root", default=os.getcwd(), help="directory the inventory paths are relative to")
    ap.add_argument("--extra", nargs="*", default=[])
    ap.add_argument("--out")
    a = ap.parse_args()
    global REPO
    REPO = os.path.abspath(a.root)
    inv = json.load(open(a.inventory))
    paths, prompts = [], {}
    for t in inv:
        pw = words(open(os.path.join(REPO, t["prompt_file"])).read())
        for f in t["run_dirs"]:
            fp = os.path.join(REPO, f); paths.append(fp); prompts[fp] = pw
    for f in a.extra:
        fp = os.path.join(REPO, f); paths.append(fp); prompts[fp] = set()
    shown, opened, n = audit(paths, prompts)
    lines = [f"# Expansion prices from {n} saved platform runs", "",
             "| Stratum | Shown | Opened | Open rate | Miss price | Use |", "|---|---|---|---|---|---|"]
    for k in sorted(shown):
        p = opened[k] / shown[k] if shown[k] else 0
        use = "wall (at most a third of loss)" if p < 0.15 else ("partial" if p <= 0.7 else "caught")
        lines.append(f"| {k} | {shown[k]} | {opened[k]} | {p:.0%} | {1 - p:.2f} | {use} |")
    text = "\n".join(lines) + "\n"
    print(text)
    if a.out:
        open(a.out, "w").write(text)


if __name__ == "__main__":
    main()
