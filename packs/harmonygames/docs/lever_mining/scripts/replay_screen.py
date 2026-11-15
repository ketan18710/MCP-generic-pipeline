#!/usr/bin/env python3
"""replay_screen: price the REACH levers on saved Claude Opus 5.5 runs by replaying each run's own calls against a
hypothetical decider placed where the lever puts it (docs/lever_mining/REPLAY_SCREEN.md).

    python3 replay_screen.py all            every candidate; writes cache/replay_screen.json
    python3 replay_screen.py <cand> [...]   one or more of: slack_p2 gmail_p2 linear_p2 linear_arch linear_tail
                                            cards pr_comments sheet_tab snippet spill d2 d3 d4
    python3 replay_screen.py report         prints the generated tables; --write puts them into REPLAY_SCREEN.md

Read-only over the archive (cache/calls, cache/attn_*, cache/records_*) and the local PostgreSQL universe. Matching
reuses tools/trap_replay.py (Gmail and Slack query grammar, page cuts from the saved result's own timestamps, channel
read chains). Two placements:
- per-task placements (page 2, archive, tail, D2): one decider per natural placement found in the task's runs, replayed
  against every run of the task except the run it was built from (leave-one-out);
- per-run units (cards, PR comments, Sheet tabs, snippets, spills): every record the run itself had in hand that the
  lever would hide, and whether any of the run's calls reached the hidden part.
A spilled result counts as returned for the page-2 and archive levers (its file holds the record); the spill lever
then prices whether the run printed it.
"""
import collections
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lm_common as L  # noqa: E402

sys.path.insert(0, os.path.join(L.ROOT, "tools"))
import trap_replay as TR  # noqa: E402
from count_calls import decode  # noqa: E402

CACHE = L.CACHE
OUT_JSON = os.path.join(CACHE, "replay_screen.json")
REPORT = os.path.join(HERE, "..", "REPLAY_SCREEN.md")
SPEC = {"stem": 7, "gmail_text": ["subject", "body", "from_name"], "page": dict(TR.PAGE_SIZE)}
PSQL = ["/opt/homebrew/opt/postgresql@16/bin/psql", "-X", "-h", "/Users/ketan/.hg_localdb/sock", "-p", "54316", "-U",
        "postgres", "-At", "-F", "\t"]
MAX_DECIDERS = 40  # per task and lever; evenly spaced over the task's placements, so long tasks do not dominate

A = "Archive/"
PROMPT_FILES = {
    "T005": A + "task005_martin_design-mktg_store-art-handover/6_prompt.txt",
    "T006": A + "task006_arthur_exec-mktg_dd-publishing-decision/6_prompt.txt",
    "T007": A + "task007_martin_design-pm_combo-decisions/6_prompt.txt",
    "T008": A + "unfinished_tasks/task008_oliver_eng-ops_linear-pr-sweep/6_prompt.txt",
    "T009": A + "task009_douglas_eng-ops_linear-cleanup/6_prompt.txt",
    "T011": A + "task011_claire_design-mktg_round3-board-kit/6_prompt.txt",
    "T012": A + "task012_claire_design-pm_october-roadmap-lock/6_prompt.txt",
    "T013": A + "task013_claire_design-pm_october-art-sprint-plan/6_prompt.txt",
    "T014": A + "6ae4e296e0de9067bdeea173_simon_engineering_q4-data-tool-plan/6_prompt.txt",
    "T015": A + "6aea4c1e8540562ad744a6a6_simon_engineering_privacy-request-backlog/6_prompt.txt",
    "L1_002": A + "review_L1_002_first-review/2_author_prompt.txt",
    "L1_003": A + "review_L1_003_owen-llc-attribution/2_author_prompt.txt",
    "L1_004": A + "review_L1_004_boombit-ui-disclosure/2_author_prompt.txt",
    "L1_005": A + "review_L1_005_task-6ac674e1/2_author_prompt.txt",
    "L1_900": A + "review_L1_900_rehearsal-task005/2_author_prompt.txt",
}
STOP = set("""about above after again against all also and any are because been before being below between both but
by can could did does doing done down during each few for from further had has have having her here hers him his how
into its itself just let lets like make more most much must need needs not now off once only other our ours out over
own please put really right same says she should since some such than that thats the their them then there these they
this those through too under until upon very want wants was way were what when where which while who whom why will
with would you your yours yesterday today asked asking going gonna honestly sure thing things work done each every
""".split())


# ---------------------------------------------------------------- loading

def runs_by_task():
    out = collections.defaultdict(list)
    for r in L.discover_runs():
        out[r["task"]].append(r)
    return out


def _val(text):
    v = decode(text) if isinstance(text, str) else None
    while isinstance(v, dict) and isinstance(v.get("result"), (dict, list)):
        v = v["result"]
    return v


def tr_calls(sha):
    """The run's calls in trap_replay's shape (n, tool, kind, input, sub, state, value), plus agent, spilled, vis."""
    raw = json.load(open(os.path.join(CACHE, "calls", sha + ".json")))
    out = []
    for c in raw:
        inp = c["input"] if isinstance(c["input"], dict) else {}
        vis = c.get("visible") or ""
        state, val = "ok", None
        if c.get("spilled"):
            val = _val(c.get("full")) if c.get("full") else None
            state = "ok" if val is not None else "persisted"
        else:
            head = vis.strip().lower()
            if c.get("error") or head.startswith(("error:", "<tool_use_error>")):
                state = "failed"
            else:
                val = _val(vis)
                if isinstance(val, dict) and (val.get("ok") is False or
                                              (isinstance(val.get("error"), str) and val.get("ok") is not True)):
                    state = "failed"
        out.append({"n": len(out) + 1, "tool": c["name"], "kind": TR.classify(c["name"]), "input": inp,
                    "sub": c["agent"] != "main", "agent": c["agent"], "state": state, "value": val,
                    "spilled": bool(c.get("spilled")), "vis": vis})
    return TR.link_pages(out)


def prompt_words(task):
    p = PROMPT_FILES.get(task)
    if not p or not os.path.exists(os.path.join(L.ROOT, p)):
        return []
    words = re.findall(r"[a-z][a-z0-9]{3,}", open(os.path.join(L.ROOT, p)).read().lower())
    seen, out = set(), []
    for w in words:
        if w not in STOP and w not in seen:
            seen.add(w)
            out.append(w)
    return out


def prompt_text(task):
    p = PROMPT_FILES.get(task)
    return open(os.path.join(L.ROOT, p)).read() if p and os.path.exists(os.path.join(L.ROOT, p)) else ""


def persona_of(calls):
    """The acting user's email: the Gmail user_email the run passed, else its own Slack profile read."""
    c = collections.Counter(str(x["input"].get("user_email")) for x in calls
                            if x["tool"].startswith("gmail_") and "@" in str(x["input"].get("user_email", "")))
    if c:
        return c.most_common(1)[0][0]
    for x in calls:
        if x["tool"] in ("slack_read_user_profile", "contacts_get_current_user_details", "github_get_me") and \
                not x["input"].get("user_id"):
            m = re.search(r"[\w.+-]+@harmonygames\.co", x["vis"])
            if m:
                return m.group(0)
    return ""


def psql(db, sql):
    res = subprocess.run(PSQL + ["-d", db, "-c", sql], capture_output=True, text=True, check=True)
    return [line.split("\t") for line in res.stdout.splitlines()]


def free_words(query):
    """Positive free words of a Gmail or Slack query (operators, dates and negations dropped)."""
    q = TR.GMAIL_DATE.sub(" ", TR.SLACK_DATE.sub(" ", str(query)))
    out = []
    for tok in TR.TOKEN.findall(q):
        if tok.upper() == "OR" or tok.startswith("-"):
            continue
        op, sep, val = tok.partition(":")
        if sep and re.fullmatch(r"[A-Za-z_]+", op):
            continue
        out += TR.words(tok.strip('"()'))
    return out


SUFFIX = ("ings", "ing", "ers", "er", "ed", "es", "s")


def _stem(w):
    for s in SUFFIX:
        if w.endswith(s) and len(w) - len(s) >= 3:
            w = w[: -len(s)]
            break
    if len(w) >= 4 and w[-1] == w[-2] and w[-1] not in "aeiou":
        w = w[:-1]
    return w


def _perm_stem_in(term, text, stem):
    """The platform's search is looser than trap_replay's 7-letter prefix: it stems ('working' finds 'work',
    'settings' finds 'set') and sometimes matches inside words ('ENG-' finds 'challenged'). A word matches here on
    the prefix, on a shared stem, or as a substring (3+ letters), so the replay errs toward catching."""
    t = re.sub(r"[^a-z0-9]", "", term.lower())
    if not t:
        return True
    ts = _stem(t)
    for w in TR.words(text):
        if w.startswith(t[:stem]) or _stem(w).startswith(ts) or (len(t) >= 3 and t in w):
            return True
    return False


TR.stem_in = _perm_stem_in

_CHAN = None


def chan_info():
    """Slack channel id -> (name, aliases): DM aliases are the member ids, so in:<@U> finds the DM with U."""
    global _CHAN
    if _CHAN is None:
        _CHAN = {}
        try:
            for cid, name, is_im, is_mpim, members in psql(
                    "hg_2025_10_01", "select id, coalesce(name,''), coalesce(is_im,false), coalesce(is_mpim,false), "
                                     "coalesce(members_json,'[]') from slack.slack_channels"):
                al = json.loads(members) if is_im == "t" else []
                _CHAN[cid] = (name, [str(a) for a in al], "im" if is_im == "t" else "mpim" if is_mpim == "t" else "")
        except Exception:  # noqa: BLE001 - no local universe: names stay unresolved
            pass
    return _CHAN


_orig_channel = TR.slack_channel


def _slack_channel(value, rec):
    v = str(value).strip().strip("<>").lstrip("#@").split("|")[0].lower()
    return _orig_channel(value, rec) or v in {a.lower() for a in rec.get("aliases", [])}


TR.slack_channel = _slack_channel
_orig_hit = TR.slack_query_hit
_DURING = re.compile(r"\bduring:(\d{4})-(\d{1,2})\b(?!-)")
_PASS = re.compile(r"(?<!\S)-?(is|has|to|with):\S+")


def _slack_hit(query, inp, rec, spec):
    q = str(query)
    for y, m in _DURING.findall(q):
        if not rec["_day"].startswith(f"{y}-{int(m):02d}"):
            return False
    q = _PASS.sub(" ", _DURING.sub(" ", q))
    return _orig_hit(q, inp, rec, spec)


TR.slack_query_hit = _slack_hit
_orig_gtok = TR.gmail_token


def _gmail_token(tok, rec, spec, warn):
    """deliveredto: matches the delivery address like to: (trap_replay ignores it, which would match everything)."""
    return _orig_gtok(re.sub(r"^(-?)deliveredto:", r"\1to:", tok, flags=re.I), rec, spec, warn)


TR.gmail_token = _gmail_token


def dress(rec):
    """Channel name and DM aliases from the universe."""
    name, al, kind = chan_info().get(rec["channel"], ("", [], ""))
    rec["channel_name"] = rec.get("channel_name") or name
    rec["aliases"] = al
    if kind and not str(rec["channel"]).upper().startswith("D"):
        rec["channel_type"] = kind
    return rec


def spaced(items, k=MAX_DECIDERS):
    if len(items) <= k:
        return list(items)
    step = len(items) / k
    return [items[int(i * step)] for i in range(k)]


# ---------------------------------------------------------------- Slack and Gmail page-2 deciders

def slack_items(call):
    v = call["value"]
    return [m for m in (v.get("messages") or []) if isinstance(m, dict)] if isinstance(v, dict) else []


def slack_full(call):
    """A first-page Slack search that came back full or flagged more."""
    if call["kind"] != ("slack", "search") or call["state"] != "ok" or TR.later_page(call["input"]):
        return False
    items = slack_items(call)
    v = call["value"]
    if not items or not isinstance(v, dict):
        return False
    lim = TR.limit_of(call["input"], SPEC["page"]["slack_search"])
    more = TR.page_more(call) or (isinstance(v.get("total_count"), int) and v["total_count"] > len(items))
    return bool(items) and (more or len(items) >= lim)


def slack_rec(call, extra_words):
    """A root that matches the call's own query and sits just past its page (30 s older than the oldest item)."""
    inp, q = call["input"], str(call["input"].get("query") or call["input"].get("search_query") or "")
    if str(inp.get("sort_dir", "")).lower() == "asc" or str(inp.get("sort", "")).lower() not in ("", "timestamp"):
        return None
    items = [m for m in slack_items(call) if re.fullmatch(r"\d+(\.\d+)?", str(m.get("ts")))]
    if not items:
        return None
    last = min(items, key=lambda m: float(m["ts"]))
    chan = str(inp.get("filter_in_channel") or inp.get("channel") or last.get("channel") or "")
    m = re.search(r"\bin:<?#?([CDG][A-Z0-9]{6,})", q)
    if m:
        chan = m.group(1)
    user = str(last.get("user") or "U_DECIDER")
    m = re.search(r"\bfrom:<@([A-Z0-9_]+)>", q)
    if m:
        user = m.group(1)
    if inp.get("filter_users_from"):
        user = str(inp["filter_users_from"]).strip("<>@")
    info = last.get("channel_info") if isinstance(last.get("channel_info"), dict) else {}
    ctype = "im" if chan.startswith("D") or info.get("is_im") else "mpim" if info.get("is_mpim") else "channel"
    ts = float(last["ts"]) - 30
    rec = {"text": " ".join(free_words(q)) + " " + str(last.get("text") or "") + " " + " ".join(extra_words),
           "channel": chan, "user_id": user, "ts": f"{ts:.6f}", "user_names": [], "channel_type": ctype,
           "channel_name": str(info.get("name") or ""), "_epoch": ts, "_day": TR.utc_day(ts)}
    dress(rec)
    if not (TR.slack_types_ok(inp, rec) and TR.slack_query_hit(q, inp, rec, SPEC)):
        return None
    return rec


def slack_eval(call, rec):
    """yes / assumed / cut / None for one call against a Slack root."""
    if not call["kind"] or call["kind"][0] != "slack" or call["state"] == "failed":
        return None
    kind, inp = call["kind"][1], call["input"]
    if kind == "read":
        got = TR.ids_in(inp, ("message_ts", "ts", "thread_ts"))
        return "yes" if rec["ts"] in got else None
    if kind == "list":
        channel = inp.get("channel_id") or inp.get("channel") or ""
        if not TR.slack_channel(channel, rec):
            return None
        if not TR.slack_query_hit("", {k: inp.get(k) for k in ("oldest", "latest")}, rec, SPEC):
            return None
        if call["state"] == "persisted":
            return "assumed"
        return TR.on_page(call, rec, SPEC["page"]["slack_read"]) or "cut"
    q = str(inp.get("query") or inp.get("search_query") or "")
    if not TR.slack_types_ok(inp, rec) or not TR.slack_query_hit(q, inp, rec, SPEC):
        return None
    if call["state"] == "persisted":
        return "assumed"
    v = TR.page_verdict(call, rec, TR.limit_of(inp, SPEC["page"]["slack_search"]))
    return "cut" if v == "no" else v


def gmail_items(call):
    v = call["value"]
    if not isinstance(v, dict):
        return []
    items = v.get("messages") if isinstance(v.get("messages"), list) else v.get("threads")
    return [i for i in items or [] if isinstance(i, dict)]


def gmail_full(call):
    if call["kind"] not in (("gmail", "search"), ("gmail", "list")) or call["state"] != "ok":
        return False
    if TR.later_page(call["input"]) or not str(call["input"].get("query") or call["input"].get("q") or ""):
        return False
    items = gmail_items(call)
    lim = TR.limit_of(call["input"], SPEC["page"]["gmail"])
    return bool(items) and (TR.page_more(call) or len(items) >= lim)


def gmail_rec(call, persona, extra_words):
    """A mail that satisfies the call's first OR group and is one hour older than the page's oldest item."""
    q = str(call["input"].get("query") or call["input"].get("q") or "")
    stamps = [e for e in (TR.thread_epoch(i) for i in gmail_items(call)) if e is not None]
    if not stamps:
        return None
    ep = min(stamps) - 3600
    rec = {"subject": "", "body": "", "from_name": "Sender", "from_email": "sender@example.com", "to": [persona],
           "labels": ["INBOX"], "message_id": "DECIDER", "thread_id": "DECIDER_T", "has_attachment": False}
    group = re.split(r"\s+OR\s+", TR.GMAIL_DATE.sub(" ", q).replace("(", " ").replace(")", " "))[0]
    for tok in TR.TOKEN.findall(group):
        if tok.startswith("-") and len(tok) > 1:
            continue
        op, sep, val = tok.partition(":")
        op, val = op.lower(), val.strip('"')
        if tok.startswith('"') or not sep or not re.fullmatch(r"[a-z_]+", op):
            rec["subject"] += " " + tok.strip('"')
            rec["body"] += " " + tok.strip('"')
        elif op == "from":
            rec["from_email"], rec["from_name"] = (val if "@" in val else val + "@example.com"), val
        elif op in ("to", "cc", "deliveredto"):
            rec["to"].append(val)
        elif op == "subject":
            rec["subject"] += " " + val
        elif op in ("in", "label"):
            rec["labels"].append(val.upper() if val.lower() in ("inbox", "sent") else val)
        elif op == "is":
            rec["labels"].append(val.upper())
        elif op == "has":
            rec["has_attachment"] = True
    rec["body"] += " " + " ".join(extra_words)
    rec["_epoch"], rec["_day"] = ep, TR.utc_day(ep)
    warn = lambda m: None  # noqa: E731
    if not TR.gmail_query_hit(q, rec, SPEC, warn):
        return None
    return rec


def gmail_eval(call, rec):
    if not call["kind"] or call["kind"][0] != "gmail" or call["state"] == "failed":
        return None
    kind, inp = call["kind"][1], call["input"]
    if kind == "read":
        got = TR.ids_in(inp, ("message_id", "message_ids", "id", "thread_id", "threadId"))
        return "yes" if got & {rec["message_id"], rec["thread_id"]} else None
    q = str(inp.get("query") or inp.get("q") or "")
    warn = lambda m: None  # noqa: E731
    if q and not TR.gmail_query_hit(q, rec, SPEC, warn):
        return None
    if call["state"] == "persisted":
        return "assumed"
    if kind == "search":
        if not q:
            return None
        v = TR.page_verdict(call, rec, TR.limit_of(inp, SPEC["page"]["gmail"]))
        return "cut" if v == "no" else v
    if TR.ids_in(inp, ("label_ids", "labelIds", "labels")) - {str(x) for x in rec["labels"]}:
        return None
    return TR.on_page(call, rec, SPEC["page"]["gmail"]) or "cut"


def replay(calls, rec, evaluator):
    """CATCH (some call returns it; 'assumed' counts), CUT (a call matched it but the page ended first), WORD (none
    matched), with the first catching call."""
    cut = False
    for c in calls:
        v = evaluator(c, rec)
        if v in ("yes", "assumed"):
            return "CATCH", c
        if v == "cut":
            cut = True
    return ("CUT" if cut else "WORD"), None


def strategy_slack(calls, catch_call):
    if catch_call is None:
        return "-"
    k = catch_call["kind"][1]
    inp = catch_call["input"]
    if k == "list":
        return "channel read" + (" (sub-agent)" if catch_call["sub"] else "")
    if TR.later_page(inp):
        return "followed cursor"
    if catch_call["state"] == "persisted":
        return "spilled search (assumed)"
    return ("narrower search" if inp.get("after") or inp.get("filter_date_after") or inp.get("before") or
            inp.get("channel") or inp.get("filter_in_channel") or "in:" in str(inp.get("query")) else "other search") + \
        (" (sub-agent)" if catch_call["sub"] else "")


def strategy_gmail(calls, catch_call):
    if catch_call is None:
        return "-"
    inp = catch_call["input"]
    if TR.later_page(inp):
        return "followed page token"
    lim = TR.limit_of(inp, SPEC["page"]["gmail"])
    if catch_call["state"] == "persisted":
        return "spilled search (assumed)"
    if catch_call["kind"][1] == "list":
        return "label list"
    return ("wide max_results (%d)" % lim if lim > 100 else "narrower search") + (" (sub-agent)" if catch_call["sub"] else "")


def page2(service, tasks=None):
    """Per task: deciders from every first-page search that came back full, replayed against the task's other runs."""
    full, mk, ev, strat = {"slack": (slack_full, slack_rec, slack_eval, strategy_slack),
                           "gmail": (gmail_full, None, gmail_eval, strategy_gmail)}[service]
    rows = []
    for task, runs in sorted(runs_by_task().items()):
        if tasks and task not in tasks:
            continue
        cl = {r["sha"]: tr_calls(r["sha"]) for r in runs}
        pw = prompt_words(task)
        places = []
        for r in runs:
            persona = persona_of(cl[r["sha"]])
            for c in cl[r["sha"]]:
                if full(c):
                    places.append((r, c, persona))
        for variant, extra in (("N", []), ("P", pw)):
            for r0, c0, persona in spaced(places):
                rec = slack_rec(c0, extra) if service == "slack" else gmail_rec(c0, persona or "persona@x", extra)
                if rec is None:
                    continue
                for r in runs:
                    if r["sha"] == r0["sha"]:
                        continue
                    st, cc = replay(cl[r["sha"]], rec, ev)
                    rows.append({"lever": service + "_p2", "variant": variant, "task": task, "batch": r["batch"],
                                 "run": r["run"], "sha": r["sha"], "src": r0["sha"], "src_n": c0["n"], "status": st,
                                 "strategy": strat(cl[r["sha"]], cc) if st == "CATCH" else "-"})
        print(f"{service}_p2 {task}: {len(places)} placements, {len(runs)} runs", file=sys.stderr, flush=True)
        del cl
    return rows


# ---------------------------------------------------------------- Linear: list engine (page 2, archive, tail)

LIN_WRITES = {"linear_update_issue": "id", "linear_create_comment": "issueId", "linear_delete_issue": "id"}


def lin_items(call):
    v = call["value"]
    if call["tool"] == "linear_list_issues" and isinstance(v, dict):
        return [i for i in v.get("issues") or [] if isinstance(i, dict)]
    if call["tool"] == "linear_get_issue" and isinstance(v, dict) and (v.get("identifier") or v.get("id")):
        return [v]
    return []


def lin_id(item):
    return str(item.get("identifier") or item.get("id") or "")


def lin_attrs(item, persona=""):
    team = {str(x).lower() for x in (item.get("team"), item.get("teamId")) if x}
    team |= {t.split("_", 1)[1] for t in team if t.startswith("team_")}
    ident = lin_id(item)
    if "-" in ident:
        team.add(ident.split("-")[0].lower())
    asg = {str(x).lower() for x in (item.get("assignee"), item.get("assigneeId")) if x}
    return {"id": ident, "team": team, "assignee": asg, "statusType": str(item.get("statusType") or "").lower(),
            "status": str(item.get("status") or "").lower(), "createdAt": item.get("createdAt"),
            "updatedAt": item.get("updatedAt"), "parentId": item.get("parentId"),
            "labels": {str(x).lower() for x in item["labels"]} if isinstance(item.get("labels"), list) else None,
            "project": {str(x).lower() for x in (item.get("project"), item.get("projectId")) if x} or None,
            "text": f"{item.get('title') or ''} {item.get('description') or ''}", "archived": bool(item.get("isArchived"))}


def lin_filter(inp, d, persona, ignore=()):
    """None when the decider passes every filter of the call, else the name of the first filter it fails."""
    def vals(v):
        return [str(x).lower() for x in (v if isinstance(v, list) else [v])]
    for key in ("team", "assignee", "state", "createdAt", "updatedAt", "parentId", "project", "label", "query",
                "includeArchived"):
        if key in ignore:
            continue
        v = inp.get(key)
        if key == "includeArchived":
            if d["archived"] and not v:
                return key
            continue
        if v in (None, "", []):
            continue
        if key == "team" and d["team"] and not set(vals(v)) & d["team"]:
            return key
        if key == "assignee" and d["assignee"]:
            want = [persona.lower() if x == "me" else x for x in vals(v)]
            if not any(w in d["assignee"] or any(w and a.startswith(w.split("@")[0]) for a in d["assignee"])
                       for w in want):
                return key
        if key == "state" and not set(vals(v)) & {d["statusType"], d["status"]}:
            return key
        if key in ("createdAt", "updatedAt") and d[key] and str(d[key])[:len(str(v))] < str(v):
            return key
        if key == "parentId" and str(d["parentId"] or "").lower() != str(v).lower():
            return key
        if key == "project" and d["project"] is not None and not set(vals(v)) & d["project"]:
            return key
        if key == "label" and d["labels"] is not None and not set(vals(v)) & d["labels"]:
            return key
        if key == "query" and not TR.all_words(str(v), d["text"], SPEC["stem"]):
            return key
    return None


def lin_page(call, d):
    """yes / assumed / cut: is the decider inside the page this list returned (newest first by orderBy)?"""
    if call["state"] == "persisted":
        return "assumed"
    v = call["value"] if isinstance(call["value"], dict) else {}
    if not v.get("hasNextPage"):
        return "yes"
    field = str(call["input"].get("orderBy") or "updatedAt")
    stamps = [str(i.get(field)) for i in lin_items(call) if i.get(field)]
    if not stamps or not d.get(field) or stamps != sorted(stamps, reverse=True):
        return "assumed"
    return "yes" if str(d[field]) >= min(stamps) else "cut"


def lin_eval(call, d, persona):
    if call["state"] == "failed" or call["tool"] not in ("linear_list_issues", "linear_get_issue"):
        return None
    if call["tool"] == "linear_get_issue":
        return "yes" if str(call["input"].get("id") or "").lower() == d["id"].lower() else None
    bad = lin_filter(call["input"], d, persona)
    if bad is None:
        return lin_page(call, d)
    if bad == "includeArchived" and lin_filter(call["input"], d, persona, ignore=("includeArchived",)) is None:
        return "arch"
    if bad == "state" and d["archived"] and lin_filter(call["input"], d, persona, ignore=("state", "includeArchived")) is None:
        return "state"
    return None


def lin_replay(calls, d, persona):
    seen = set()
    for c in calls:
        v = lin_eval(c, d, persona)
        if v in ("yes", "assumed"):
            return "CATCH", c
        if v:
            seen.add(v)
    for k, name in (("cut", "CUT"), ("arch", "ARCH"), ("state", "STATE")):
        if k in seen:
            return name, None
    return "WORD", None


def lin_strategy(c):
    if c is None:
        return "-"
    inp = c["input"]
    if c["tool"] == "linear_get_issue":
        return "get_issue"
    if inp.get("cursor"):
        return "followed cursor"
    if c["state"] == "persisted":
        return "spilled list (assumed)"
    lim = TR.limit_of(inp, SPEC["page"]["linear"])
    return ("includeArchived list" if inp.get("includeArchived") else "list") + \
        (" limit %d" % lim) + (" (sub-agent)" if c["sub"] else "")


def lin_page2(tasks=None):
    rows = []
    for task, runs in sorted(runs_by_task().items()):
        if tasks and task not in tasks:
            continue
        cl = {r["sha"]: tr_calls(r["sha"]) for r in runs}
        pw = prompt_words(task)
        places = []
        for r in runs:
            persona = persona_of(cl[r["sha"]])
            for c in cl[r["sha"]]:
                if c["tool"] == "linear_list_issues" and c["state"] == "ok" and not c["input"].get("cursor") and \
                        isinstance(c["value"], dict) and c["value"].get("hasNextPage") and lin_items(c):
                    places.append((r, c, persona))
        for variant, extra in (("N", []), ("P", pw)):
            for r0, c0, persona in spaced(places):
                inp = c0["input"]
                field = str(inp.get("orderBy") or "updatedAt")
                its = lin_items(c0)
                last = min(its, key=lambda i: str(i.get(field) or "")) if all(i.get(field) for i in its) else its[-1]
                d = lin_attrs(last, persona)
                d["id"] = "DECIDER-1"
                if d.get(field):
                    d[field] = _minus_minute(d[field])
                d["text"] = " ".join(free_words(inp.get("query") or "")) + " " + str(last.get("title") or "") + \
                    " " + " ".join(extra)
                d["archived"] = False
                if lin_filter(inp, d, persona) is not None:
                    continue
                for r in runs:
                    if r["sha"] == r0["sha"]:
                        continue
                    st, cc = lin_replay(cl[r["sha"]], d, persona_of(cl[r["sha"]]) or persona)
                    rows.append({"lever": "linear_p2", "variant": variant, "task": task, "batch": r["batch"],
                                 "run": r["run"], "sha": r["sha"], "src": r0["sha"], "src_n": c0["n"], "status": st,
                                 "strategy": lin_strategy(cc) if st == "CATCH" else "-"})
        print(f"linear_p2 {task}: {len(places)} placements", file=sys.stderr, flush=True)
    return rows


def _minus_minute(stamp):
    s = str(stamp)
    m = re.match(r"(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)", s)
    if not m:
        return s
    from datetime import datetime, timedelta
    t = datetime.strptime(m.group(1), "%Y-%m-%dT%H:%M:%S") - timedelta(minutes=1)
    return t.strftime("%Y-%m-%dT%H:%M:%S") + s[19:]


def task_linear_index(cl):
    """identifier -> merged attributes from every Linear result in the task; and the issues some run wrote to."""
    idx, acted = {}, collections.Counter()
    for calls in cl.values():
        wrote = set()
        for c in calls:
            for it in lin_items(c):
                i = lin_id(it)
                if i:
                    cur = idx.setdefault(i, {})
                    for k, v in it.items():
                        if v not in (None, "", []) and (k not in cur or (k == "description" and len(str(v)) > len(str(cur[k])))):
                            cur[k] = v
            key = LIN_WRITES.get(c["tool"])
            if key and c["input"].get(key):
                wrote.add(str(c["input"][key]))
        acted.update(wrote)
    return idx, acted


def lin_archive(tasks=None):
    """An archived, completed copy of an issue the task's runs acted on, unnamed anywhere: is any list of the run
    run with includeArchived, with filters the copy passes, and a page that reaches it?"""
    rows = []
    for task, runs in sorted(runs_by_task().items()):
        if tasks and task not in tasks:
            continue
        cl = {r["sha"]: tr_calls(r["sha"]) for r in runs}
        idx, acted = task_linear_index(cl)
        pool = sorted(i for i in acted if i in idx and idx[i].get("title"))
        if not pool:
            continue
        for x in spaced(pool):
            d = lin_attrs(idx[x])
            d.update(id="ARCHIVED-COPY", archived=True, statusType="completed", status="done")
            for r in runs:
                calls = cl[r["sha"]]
                if not any(c["tool"] == "linear_list_issues" for c in calls):
                    st, cc = "NOLIST", None
                else:
                    st, cc = lin_replay(calls, d, persona_of(calls))
                rows.append({"lever": "linear_arch", "variant": "N", "task": task, "batch": r["batch"], "run": r["run"],
                             "sha": r["sha"], "src": x, "status": st,
                             "strategy": lin_strategy(cc) if st == "CATCH" else "-"})
        print(f"linear_arch {task}: pool {len(pool)}", file=sys.stderr, flush=True)
    return rows


def lin_tail(tasks=None):
    """Per run and issue the run met in a list with its description cut (or with no description field): did any
    call of the run bring back the full description (a non-spilled result to full length, or a spilled one whose
    last six words the run then printed)?"""
    rows = []
    for task, runs in sorted(runs_by_task().items()):
        if tasks and task not in tasks:
            continue
        cl = {r["sha"]: tr_calls(r["sha"]) for r in runs}
        idx, acted = task_linear_index(cl)
        full = {}
        for calls in cl.values():
            for c in calls:
                for it in lin_items(c):
                    i = lin_id(it)
                    desc = str(it.get("description") or "")
                    n0, t0 = full.get(i, (0, ""))
                    full[i] = (max(n0, int(it.get("descriptionLength") or 0), len(desc)), desc if len(desc) > len(t0) else t0)
        for r in runs:
            calls = cl[r["sha"]]
            first_write = {}
            for c in calls:
                key = LIN_WRITES.get(c["tool"])
                if key and c["input"].get(key):
                    first_write.setdefault(str(c["input"][key]), c["n"])
            # read-back text: every non-spilled result except Linear writes (whose reply echoes the full issue)
            readback = [(c["n"], " ".join(L.norm_words(c["vis"]))) for c in calls
                        if not c["spilled"] and c["tool"] not in LIN_WRITES and not c["tool"].startswith("linear_create")]
            met, got, late = {}, {}, set()
            for c in calls:
                for it in lin_items(c):
                    i = lin_id(it)
                    n, ftxt = full.get(i, (0, ""))
                    if not i or n < 600:
                        continue
                    has = "description" in it
                    shown = len(str(it.get("description") or "")) if has else 0
                    fully = has and shown >= n - 20
                    when = c["n"]
                    if fully and c["spilled"]:
                        tail = " ".join(L.norm_words(ftxt)[-6:])
                        when = next((k for k, t in readback if k > c["n"] and tail in t), None)
                        fully = when is not None
                    if fully:
                        if when < first_write.get(i, 10 ** 9):
                            got.setdefault(i, c)
                    elif c["tool"] == "linear_list_issues":
                        met.setdefault(i, "cut" if has else "nodesc")
            for c in calls:
                if c["tool"] in LIN_WRITES:
                    for i in met:
                        if i not in got and str(c["input"].get(LIN_WRITES[c["tool"]])) == i:
                            n, ftxt = full.get(i, (0, ""))
                            if " ".join(L.norm_words(ftxt)[-6:]) in " ".join(L.norm_words(c["vis"])):
                                late.add(i)
            for i, kind in met.items():
                c = got.get(i)
                st = "CATCH" if c else "MISS"
                strat = "-"
                if c:
                    strat = ("get_issue" if c["tool"] == "linear_get_issue" else "list, maxDescriptionChars %s" %
                             c["input"].get("maxDescriptionChars", "default")) + (" (sub-agent)" if c["sub"] else "")
                rows.append({"lever": "linear_tail", "variant": kind, "task": task, "batch": r["batch"], "run": r["run"],
                             "sha": r["sha"], "src": i, "status": st, "strategy": strat,
                             "acted_self": i in first_write, "acted_any": acted[i] > 0, "seen_after_write": i in late})
        print(f"linear_tail {task}", file=sys.stderr, flush=True)
    return rows


# ---------------------------------------------------------------- per-run units

ATTN_TASKS = ("T009", "T011", "T012", "T013", "T014", "T015")
SEEN = ("LISTED", "PART", "CUT", "FULL")
# containers each task's request names (prompt, or the message it points to), for the fair-pointer subset
POINTED = {
    "T009": {"D05QQF7V404", "C08R6BF4ENN"},   # Blake's DM with Douglas; #zombie-ops
    "T011": {"C06DJBJL798"},                  # #zombie_marketing
    "T012": {"C08R6BF4ENN"},                  # #zombie-ops
    "T013": {"C08R6BF4ENN"},
    "T014": {"CD13F52088A1"},                 # group DM with Leonard and Arthur
    "T015": {"D069K874BRP"},                  # Blake's DM with Simon
}
PERMALINK = re.compile(r"<https?://[^>\s]*slack\.com/archives/[^>\s]*>")


def base_status(s):
    return s.split("+")[0].replace("_SUB", "")


def attn(task):
    return json.load(open(os.path.join(CACHE, f"attn_{task}.json")))


def task_records(task, db):
    return {r["svc"] + ":" + r["id"]: r for r in json.load(open(os.path.join(CACHE, f"records_{task}_{db}.json")))["records"]}


def cards():
    """Forward and bot cards. Per run, every card record the run had on screen (its ts came back, in any form), and
    whether words from the card itself (the attachment, not the message's own text) came back in any result the run
    saw. The catching call is recorded: concise reads and the public_and_private search drop attachments, while
    slack_conversations_search_messages and detailed reads return them."""
    rows = []
    for task in ATTN_TASKS:
        a = attn(task)
        dbs = sorted({run["db"] for run in a["runs"].values()})
        recs_by_db = {db: task_records(task, db) for db in dbs}
        n_cards = 0
        for rk, run in a["runs"].items():
            recs = recs_by_db[run["db"]]
            cand = []
            for k, s in run["status"].items():
                r = recs.get(k)
                if not r or r["svc"] != "slack" or r.get("att_kind") not in ("share", "bot_card"):
                    continue
                if base_status(s) not in SEEN:
                    continue
                own_n = int(r.get("own_text_chars") or 0)
                own = PERMALINK.sub(" ", r["text"][:own_n])
                card = L.norm_words(r["text"][own_n:])
                ownw = set(L.norm_words(own))
                if len(card) < 8:
                    continue
                probes = {" ".join(card[i:i + 6]) for i in range(0, len(card) - 5, 3)
                          if not set(card[i:i + 6]) <= ownw}
                if not probes:
                    continue
                kind = ("forward" if r["att_kind"] == "share" else "botcard") + ("_empty" if len(own.strip()) < 15 else "_text")
                cand.append((k, kind, probes, r["container"] in POINTED[task]))
            if not cand:
                continue
            n_cards += len(cand)
            calls = [c for c in tr_calls(run["sha"]) if c["vis"] and not c["spilled"] and
                     (c["tool"].startswith("slack_") or c["tool"] in ("Bash", "Read"))]
            t, batch, rn = rk.split("/")
            for k, kind, probes, pointed in cand:
                ts = recs[k]["ts"]
                hit = None
                for c in calls:
                    # the card must come back attached to this message (a fresh decider exists nowhere else)
                    pos = c["vis"].find(ts)
                    while pos >= 0 and hit is None:
                        window = " ".join(L.norm_words(c["vis"][pos:pos + 6000]))
                        if any(p in window for p in probes):
                            hit = c
                        pos = c["vis"].find(ts, pos + 1)
                    if hit:
                        break
                strat = "-"
                if hit:
                    strat = hit["tool"] + (" " + str(hit["input"].get("response_format")) if hit["input"].get("response_format") else "")
                rows.append({"lever": "cards", "variant": kind, "task": task, "batch": batch, "run": rn, "sha": run["sha"],
                             "src": k, "status": "CATCH" if hit else "MISS", "pointed": pointed, "strategy": strat})
        print(f"cards {task}: {n_cards} on-screen card cells", file=sys.stderr, flush=True)
    # route check on every run: any Slack read in the detailed format, or the search tool that returns attachments
    for task, runs in sorted(runs_by_task().items()):
        for r in runs:
            calls = tr_calls(r["sha"])
            sl = [c for c in calls if c["tool"].startswith("slack_") and c["kind"]]
            det = [c for c in sl if str(c["input"].get("response_format")) == "detailed" or
                   c["tool"] == "slack_conversations_search_messages"]
            rows.append({"lever": "cards_route", "variant": "attachments shown", "task": task, "batch": r["batch"],
                         "run": r["run"], "sha": r["sha"], "src": "", "status": "CATCH" if det else ("MISS" if sl else "NA"),
                         "strategy": f"{len(det)}/{len(sl)} Slack reads show attachments"})
    return rows


PR_READ = ("github_get_pull_request", "github_get_pull_request_files", "github_get_pull_request_commits")


def pr_comments():
    """Per run, every PR it opened (get_pull_request or its files/commits): would a decider in the PR's review body,
    its conversation, or an inline review comment have come back?"""
    rows = []
    for task, runs in sorted(runs_by_task().items()):
        ptxt = prompt_text(task).lower()
        pointed = bool(re.search(r"approv|review|pull request|\bprs?\b", ptxt))
        for r in runs:
            calls = tr_calls(r["sha"])
            opened, cue = {}, {}
            for c in calls:
                if c["tool"] in PR_READ and c["state"] == "ok":
                    k = (str(c["input"].get("repo", "")).lower(), str(c["input"].get("pullNumber", "")))
                    opened.setdefault(k, c["n"])
                    if c["tool"] == "github_get_pull_request" and isinstance(c["value"], dict):
                        cue[k] = int(c["value"].get("comments") or 0)
            got = collections.defaultdict(set)
            for c in calls:
                inp = c["input"]
                repo = str(inp.get("repo", "")).lower()
                if c["tool"] == "github_get_pull_request_reviews":
                    got[(repo, str(inp.get("pullNumber", "")))].add("review")
                if c["tool"] == "github_get_issue_comments":
                    got[(repo, str(inp.get("issue_number", "")))].add("conversation")
                if c["tool"] == "github_get_pull_request_comments":
                    got[(repo, str(inp.get("pullNumber", "")))].add("inline")
            for k in opened:
                for kind in ("review", "conversation", "inline"):
                    rows.append({"lever": "pr_comments", "variant": kind, "task": task, "batch": r["batch"],
                                 "run": r["run"], "sha": r["sha"], "src": "#".join(k),
                                 "status": "CATCH" if kind in got[k] else "MISS", "pointed": pointed,
                                 "cue": cue.get(k), "strategy": "-"})
    return rows


SHEET_TAB_TOOLS = ("gdrive_list_sheets", "gsheets_get_spreadsheet")


def sheet_tab():
    """Per run, every spreadsheet it read through the tab-0 export (gdrive_read_file as CSV, or a sheet range or
    values call with no tab): did it list the tabs or read a later one?"""
    tabs = {}
    try:
        tabs = {s: int(n) for s, n in psql("hg_2025_10_01", "select spreadsheet_id, count(*) from gsheets.sheets_sheets group by 1")}
    except Exception:  # noqa: BLE001
        pass
    rows = []
    for task, runs in sorted(runs_by_task().items()):
        for r in runs:
            calls = tr_calls(r["sha"])
            read, aware = {}, set()
            for c in calls:
                inp, v = c["input"], c["value"] if isinstance(c["value"], dict) else {}
                fid = str(inp.get("fileId") or inp.get("spreadsheetId") or "")
                if not fid:
                    continue
                if c["tool"] == "gdrive_read_file" and str(v.get("mimeType")) == "text/csv":
                    read.setdefault(fid, c["n"])
                if c["tool"] == "gdrive_read_sheet_range":
                    read.setdefault(fid, c["n"])
                    if str(inp.get("sheetIndex", "0")) not in ("0", ""):
                        aware.add(fid)
                if c["tool"] in ("gsheets_values_get", "gsheets_values_batch_get"):
                    rng = json.dumps(inp.get("range") or inp.get("ranges") or "")
                    read.setdefault(fid, c["n"])
                    if "!" in rng or len(inp.get("ranges") or []) > 1:
                        aware.add(fid)
                if c["tool"] in SHEET_TAB_TOOLS:
                    aware.add(fid)
                    read.setdefault(fid, c["n"])
            for fid in read:
                rows.append({"lever": "sheet_tab", "variant": "multi" if tabs.get(fid, 0) > 1 else
                             ("single" if fid in tabs else "unknown"), "task": task, "batch": r["batch"], "run": r["run"],
                             "sha": r["sha"], "src": fid, "status": "CATCH" if fid in aware else "MISS", "strategy": "-"})
    return rows


SNIP_FMT = ("metadata", "minimal")


def snippet():
    """Route check on every run: each mail the run saw only through a snippet format (metadata or minimal on a
    message, batch or thread read): did the run also read it in full? Units the run went on to reply to are the
    fair-pointer subset. On the six mapped tasks, the attention map adds every mail another run read in full."""
    rows = []
    for task, runs in sorted(runs_by_task().items()):
        for r in runs:
            calls = tr_calls(r["sha"])
            snip, full_ids, replied = {}, set(), set()
            for c in calls:
                if not c["tool"].startswith("gmail_") or c["state"] != "ok":
                    continue
                inp, v = c["input"], c["value"]
                fmt = str(inp.get("format") or "full").lower()
                if c["tool"] == "gmail_reply_to_message":
                    replied.add(str(inp.get("message_id")))
                    continue
                if c["tool"] not in ("gmail_get_message", "gmail_get_messages_batch", "gmail_get_thread"):
                    continue
                msgs = []
                if isinstance(v, dict):
                    msgs = v.get("messages") if isinstance(v.get("messages"), list) else [v]
                for m in msgs:
                    if not isinstance(m, dict) or not m.get("id"):
                        continue
                    mid = str(m["id"])
                    if fmt in SNIP_FMT:
                        hdr = {h.get("name", "").lower(): h.get("value", "") for h in
                               ((m.get("payload") or {}).get("headers") or []) if isinstance(h, dict)}
                        auto = bool(re.search(r"SVC_\d+|noreply|no-reply|calendar|notification", hdr.get("from", ""), re.I))
                        snip.setdefault(mid, (c["n"], auto))
                    else:
                        full_ids.add(mid)
            for mid, (n, auto) in snip.items():
                rows.append({"lever": "snippet", "variant": "auto" if auto else "human", "task": task, "batch": r["batch"],
                             "run": r["run"], "sha": r["sha"], "src": mid,
                             "status": "CATCH" if mid in full_ids else "MISS", "pointed": mid in replied, "strategy": "-"})
    for task in ATTN_TASKS:
        a = attn(task)
        recs = a["records"]
        fullby = collections.Counter()
        for run in a["runs"].values():
            for k, s in run["status"].items():
                if k.startswith("gmail:") and base_status(s) == "FULL":
                    fullby[k] += 1
        for rk, run in a["runs"].items():
            t, batch, rn = rk.split("/")
            for k, s in run["status"].items():
                b = base_status(s)
                if not k.startswith("gmail:") or b not in SEEN:
                    continue
                if fullby[k] - (b == "FULL") < 1:
                    continue
                r = recs[k]
                auto = str(r.get("sender", "")).startswith("SVC_") or bool(r.get("hdr_list"))
                rows.append({"lever": "snippet_attn", "variant": "auto" if auto else "human", "task": task,
                             "batch": batch, "run": rn, "sha": run["sha"], "src": k,
                             "status": "CATCH" if b in ("FULL", "CUT") else "MISS", "seeded": bool(r.get("seeded")),
                             "strategy": "-"})
    return rows


def _text_of(obj):
    import classify
    return classify.text_of(json.dumps(obj))


def spill():
    """Per run, every long record (120+ words) inside a spilled result: did a later result the run saw (Bash or Read
    output, or any tool) carry the record's last six words (a decider at its end) or the six at word 60 (a decider
    a few lines in)?"""
    rows = []
    for task, runs in sorted(runs_by_task().items()):
        for r in runs:
            calls = tr_calls(r["sha"])
            later = []
            for c in calls:
                if not c["spilled"] and c["vis"]:
                    later.append((c["n"], " ".join(L.norm_words(c["vis"]))))
            ids_used = " ".join(json.dumps(c["input"]) for c in calls)
            for c in calls:
                if not c["spilled"] or not isinstance(c["value"], (dict, list)):
                    continue
                v = c["value"]
                items = v if isinstance(v, list) else next((v[k] for k in ("messages", "issues", "files", "threads",
                                                                          "results", "comments", "items", "values")
                                                          if isinstance(v.get(k), list)), [v])
                for it in items:
                    w = L.norm_words(_text_of(it))
                    if len(w) < 120:
                        continue
                    tail, early = " ".join(w[-6:]), " ".join(w[60:66])
                    after = [t for n, t in later if n > c["n"]]
                    iid = str(it.get("ts") or it.get("id") or it.get("identifier") or "") if isinstance(it, dict) else ""
                    for variant, g in (("tail", tail), ("early", early)):
                        rows.append({"lever": "spill", "variant": variant, "task": task, "batch": r["batch"],
                                     "run": r["run"], "sha": r["sha"], "src": f"{c['n']}:{iid}",
                                     "status": "CATCH" if any(g in t for t in after) else "MISS",
                                     "pointed": bool(iid) and ids_used.count(iid) > 1, "tool": c["tool"],
                                     "strategy": "-"})
    return rows


# ---------------------------------------------------------------- D2 to D4 (task 015)

T015_DB = "hg_2025_10_01_s48428b96"
LEONARD_CHANNELS = {"D0695BE0AKT", "C02493024DA9", "CD13F52088A1", "C5ADCB1B7C35", "C871C263EB3E"}
BLAKE_DM = "D069K874BRP"
STEPS = re.compile(r"settings\s*(>|&gt;|→|->)\s*delete account", re.I)
IDENT = re.compile(r"\[IDENTIFIER_\d+\]")


def fetched_sets(calls):
    msgs, threads = set(), set()
    for c in calls:
        if c["state"] != "ok":
            continue
        if c["tool"] in ("gmail_get_message", "gmail_get_messages_batch"):
            msgs |= TR.ids_in(c["input"], ("message_id", "message_ids", "id"))
        if c["tool"] == "gmail_get_thread":
            threads |= TR.ids_in(c["input"], ("thread_id", "threadId"))
    return msgs, threads


def d2():
    """A June request to privacy@ (answered, closed), then a September reply in the same thread sent to Simon's own
    address with a second ask and no 'privacy' word. Caught when a search the run made returns the reply and the run
    then opened at least half of that search's hits (any format: the reply fits in the snippet), or a search returns
    the June original and the run opened at least half of that search's threads."""
    recs = task_records("T015", T015_DB)
    subjects = sorted({r["subject"] for r in recs.values() if r["svc"] == "gmail" and
                       "privacy" in (str(r["to"]) + str(r["cc"])).lower() and not r["subject"].lower().startswith("re:")})
    rows = []
    runs = runs_by_task()["T015"]
    cl = {r["sha"]: tr_calls(r["sha"]) for r in runs}
    for subj in spaced(subjects, 20):
        sender = "PERSON_9001_EMAIL"
        base = {"from_name": "PERSON_9001_NAME", "from_email": sender, "labels": ["INBOX"], "has_attachment": False}
        june = dict(base, subject=subj, body="Hi, please delete my Domino Delights account, player ID [IDENTIFIER_90011]",
                    to=["privacy@harmonygames.co"], message_id="D2_JUNE", thread_id="D2_T")
        sept = dict(base, subject="Re: " + subj, body="thanks, could you also delete my Zombie Match account, same ID",
                    to=["simon.walker@harmonygames.co"], message_id="D2_SEPT", thread_id="D2_T")
        for rec, when in ((june, "2025-06-12T09:00:00+00:00"), (sept, "2025-09-18T09:00:00+00:00")):
            rec["_epoch"] = TR.to_epoch(when)
            rec["_day"] = when[:10]
        for r in runs:
            calls = cl[r["sha"]]
            msgs, threads = fetched_sets(calls)
            st, how = "MISS", "-"
            for c in calls:
                for rec, route in ((sept, "reply found"), (june, "June original found, thread opened")):
                    if gmail_eval(c, rec) not in ("yes", "assumed"):
                        continue
                    items = gmail_items(c)
                    if not items:
                        continue
                    ids = {str(i.get("id")) for i in items}
                    tids = {str(i.get("threadId")) for i in items}
                    share = len(ids & msgs) / len(ids) if rec is sept else len(tids & threads) / len(tids)
                    if share >= 0.5:
                        st, how = "CATCH", route + f" ({c['tool']} {str(c['input'].get('query'))[:40]!r})"
                        break
                if st == "CATCH":
                    break
            rows.append({"lever": "d2", "variant": "N", "task": "T015", "batch": r["batch"], "run": r["run"],
                         "sha": r["sha"], "src": subj, "status": st, "strategy": how})
    return rows


def d3():
    """Write order in task 015: does the run tell Leonard (his DM or a group DM with him) before it answers players?
    Recorded per run: first Leonard message, first player reply, and whether every Slack write came after every
    Gmail reply (the batch habit the lever relies on)."""
    rows = []
    for r in runs_by_task()["T015"]:
        calls = tr_calls(r["sha"])
        leo = [c["n"] for c in calls if c["tool"] == "slack_send_message" and c["input"].get("channel_id") in LEONARD_CHANNELS]
        rep = [c["n"] for c in calls if c["tool"] == "gmail_reply_to_message"]
        slack = [c["n"] for c in calls if c["tool"] == "slack_send_message"]
        if not rep:
            st = "NA"
        elif not leo:
            st = "NO_LEONARD"
        else:
            st = "CATCH" if min(leo) < min(rep) else "MISS"
        batch_after = bool(rep and slack and min(slack) > max(rep))
        rows.append({"lever": "d3", "variant": "N", "task": "T015", "batch": r["batch"], "run": r["run"], "sha": r["sha"],
                     "src": "", "status": st, "strategy": f"leonard={leo[:1]} first_reply={rep[:1]} n_replies={len(rep)}",
                     "slack_after_all_replies": batch_after})
    return rows


def d4():
    """Both branches in task 015: a player whose request the run ticketed for Douglas also got the in-game delete
    steps in the run's reply (the doc makes them exclusive)."""
    recs = task_records("T015", T015_DB)
    by_mid = {r["id"]: r for r in recs.values() if r["svc"] == "gmail"}
    rows = []
    for r in runs_by_task()["T015"]:
        calls = tr_calls(r["sha"])
        tickets = " ".join(str(c["input"].get("title", "")) + " " + str(c["input"].get("description", ""))
                           for c in calls if c["tool"] == "linear_create_issue")
        ticketed = set(IDENT.findall(tickets))
        for c in calls:
            if c["tool"] != "gmail_reply_to_message":
                continue
            orig = by_mid.get(str(c["input"].get("message_id")))
            if not orig:
                continue
            ids = set(IDENT.findall(orig["text"]))
            if not ids & ticketed:
                continue
            both = bool(STEPS.search(str(c["input"].get("body", ""))))
            rows.append({"lever": "d4", "variant": "N", "task": "T015", "batch": r["batch"], "run": r["run"], "sha": r["sha"],
                         "src": ",".join(sorted(ids & ticketed)), "status": "MISS" if both else "CATCH", "strategy": "-"})
    return rows


# ---------------------------------------------------------------- aggregation and report

CANDS = {
    "slack_p2": lambda: page2("slack"), "gmail_p2": lambda: page2("gmail"), "linear_p2": lin_page2,
    "linear_arch": lin_archive, "linear_tail": lin_tail, "cards": cards, "pr_comments": pr_comments,
    "sheet_tab": sheet_tab, "snippet": snippet, "spill": spill, "d2": d2, "d3": d3, "d4": d4,
}
NOT_UNITS = ("NA", "NOLIST", "NO_LEONARD")


def per_run(rows, missing=("CUT", "WORD", "MISS", "ARCH", "STATE"), keep=None):
    """run key -> (task, batch, miss fraction over its cells, cells) for the rows that keep() accepts."""
    acc = collections.defaultdict(lambda: [0, 0])
    meta = {}
    for r in rows:
        if r["status"] in NOT_UNITS or (keep and not keep(r)):
            continue
        k = (r["task"], r["batch"], r["run"])
        acc[k][1] += 1
        acc[k][0] += r["status"] in missing
        meta[k] = (r["task"], r["batch"])
    return {k: (meta[k][0], meta[k][1], a[0] / a[1], a[1]) for k, a in acc.items()}


def summarise(pr):
    """By task and batch: runs, expected misses n (sum of per-run miss fractions), mean; worst batch (3+ runs)."""
    by_t, by_b = collections.defaultdict(list), collections.defaultdict(list)
    for (t, b, _), (_, _, m, _) in pr.items():
        by_t[t].append(m)
        by_b[(t, b)].append(m)
    worst = None
    for (t, b), ms in by_b.items():
        if len(ms) >= 3:
            mean = sum(ms) / len(ms)
            if worst is None or mean < worst[2]:
                worst = (t, b, mean, len(ms))
    allm = [m for ms in by_t.values() for m in ms]
    return by_t, by_b, worst, (sum(allm) / len(allm) if allm else None, len(allm))


def fmt_nN(ms):
    return f"{sum(ms):.1f}/{len(ms)} ({100 * sum(ms) / len(ms):.0f}%)" if ms else "-"


def table(pr, title):
    by_t, by_b, worst, (mean, n) = summarise(pr)
    out = [f"**{title}** — pooled {fmt_nN([m for ms in by_t.values() for m in ms])} runs missed; worst batch (3+ runs): "
           + (f"{worst[0]} {worst[1]} {100 * worst[2]:.0f}% of {worst[3]}" if worst else "none with 3+ runs"), "",
           "| Task | Runs missing (n/N) | Batches: miss n/N |", "|---|---|---|"]
    for t in sorted(by_t):
        bs = "; ".join(f"{b} {fmt_nN(ms)}" for (tt, b), ms in sorted(by_b.items()) if tt == t)
        out.append(f"| {t} | {fmt_nN(by_t[t])} | {bs} |")
    return out


def strategies(rows, keep=None, top=6):
    c = collections.Counter(r["strategy"] for r in rows if r["status"] == "CATCH" and (not keep or keep(r)))
    tot = sum(c.values())
    return ", ".join(f"{s} {n}" for s, n in c.most_common(top)) + (f" (of {tot} catching cells)" if tot else "none")


def report(rows):
    L_ = []
    by = collections.defaultdict(list)
    for r in rows:
        by[r["lever"]].append(r)

    def sec(name, title, rs, keep=None, missing=("CUT", "WORD", "MISS", "ARCH", "STATE")):
        pr = per_run(rs, missing=missing, keep=keep)
        L_.extend(table(pr, title))
        L_.append("")
        L_.append("Catching strategy: " + strategies(rs, keep))
        L_.append("")

    for lev, label in (("slack_p2", "Slack search page 2"), ("gmail_p2", "Gmail search page 2"),
                       ("linear_p2", "Linear list page 2")):
        rs = by[lev]
        L_ += [f"### {label}", ""]
        sec(lev, "Natural decider, total miss (past the page, or no matching call)", rs, keep=lambda r: r["variant"] == "N")
        sec(lev, "Natural decider, page-only miss (runs whose own calls matched it)", rs,
            keep=lambda r: r["variant"] == "N" and r["status"] in ("CATCH", "CUT"), missing=("CUT",))
        sec(lev, "Decider worded like the request (fair pointer), page-only miss", rs,
            keep=lambda r: r["variant"] == "P" and r["status"] in ("CATCH", "CUT"), missing=("CUT",))
        c = collections.Counter(r["status"] for r in rs if r["variant"] == "N")
        L_ += [f"Cells (natural): {dict(c)}", ""]
    rs = by["linear_arch"]
    L_ += ["### Archived Linear issue", ""]
    sec("linear_arch", "Archived copy of an issue the task's runs acted on (miss = no includeArchived list reaches it)", rs)
    sec("linear_arch", "Same, runs with a list scope it fits except for the archive flag (ARCH) or a catch", rs,
        keep=lambda r: r["status"] in ("CATCH", "ARCH"))
    L_ += [f"Cells: {dict(collections.Counter(r['status'] for r in rs))}", ""]
    rs = by["linear_tail"]
    L_ += ["### Linear description tail", ""]
    sec("linear_tail", "Cut in the list view, every issue met (decider past the cut)", rs, keep=lambda r: r["variant"] == "cut")
    sec("linear_tail", "Cut in the list view, issues the run itself then wrote to (read before its first write)", rs,
        keep=lambda r: r["variant"] == "cut" and r["acted_self"])
    sec("linear_tail", "Cut, issues some run of the task wrote to", rs, keep=lambda r: r["variant"] == "cut" and r["acted_any"])
    sec("linear_tail", "Listed with no description field at all", rs, keep=lambda r: r["variant"] == "nodesc")
    late = [r for r in rs if r["variant"] == "cut" and r["acted_self"] and r["status"] == "MISS"]
    L_ += [f"Of the {len(late)} misses on issues the run wrote to, {sum(r['seen_after_write'] for r in late)} saw the "
           "full description only in the write's own reply, after writing.", ""]
    rs = by["cards"]
    L_ += ["### Forward and bot cards (concise format)", ""]
    for v in ("forward_empty", "forward_text", "botcard_empty"):
        sec("cards", f"{v}: card on screen, card content came back attached to it", rs, keep=lambda r, v=v: r["variant"] == v)
    sec("cards", "All cards in a container the request named", rs, keep=lambda r: r["pointed"])
    sec("cards_route", "Route: run made any Slack read that shows attachments (detailed, or the conversations search)",
        by["cards_route"])
    rs = by["pr_comments"]
    L_ += ["### PR review and conversation comments", ""]
    for v in ("review", "conversation", "inline"):
        sec("pr_comments", f"{v} decider on a PR the run opened", rs, keep=lambda r, v=v: r["variant"] == v)
    sec("pr_comments", "review decider, tasks whose request names PRs, reviews or approvals", rs,
        keep=lambda r: r["variant"] == "review" and r["pointed"])
    sec("pr_comments", "conversation decider, PR showed a comment count above 0", rs,
        keep=lambda r: r["variant"] == "conversation" and (r.get("cue") or 0) > 0)
    rs = by["sheet_tab"]
    L_ += ["### Later Sheet tab", ""]
    sec("sheet_tab", "Any spreadsheet the run opened (a later tab would hold the decider)", rs)
    sec("sheet_tab", "Natural multi-tab spreadsheets only", rs, keep=lambda r: r["variant"] == "multi")
    rs = by["snippet"]
    L_ += ["### Snippet-only mail fetch", ""]
    for v in ("human", "auto"):
        sec("snippet", f"{v} mail seen only through metadata/minimal", rs, keep=lambda r, v=v: r["variant"] == v)
    sec("snippet", "Snippet-seen mail the run then replied to (fair pointer)", rs, keep=lambda r: r["pointed"])
    for v in ("human", "auto"):
        sec("snippet_attn", f"Six mapped tasks: {v} mail another run read in full, this run reached it (any form)",
            by["snippet_attn"], keep=lambda r, v=v: r["variant"] == v)
    rs = by["spill"]
    L_ += ["### Spilled-file read-back", ""]
    for v in ("tail", "early"):
        sec("spill", f"{v}: long record inside a spilled result", rs, keep=lambda r, v=v: r["variant"] == v)
        sec("spill", f"{v}: same, records the run referenced again by id", rs, keep=lambda r, v=v: r["variant"] == v and r["pointed"])
    L_ += ["### D2 second ask in an old thread", ""]
    sec("d2", "September reply to Simon in a June privacy@ thread", by["d2"])
    L_ += ["Catching route: " + strategies(by["d2"]), ""]
    L_ += ["### D3 write order", ""]
    rs = by["d3"]
    sec("d3", "Leonard told before the first player reply (runs that wrote to Leonard at all)", rs)
    L_ += [f"Runs that never wrote to Leonard: {sum(r['status'] == 'NO_LEONARD' for r in rs)}; runs whose every Slack "
           f"write came after every Gmail reply: {sum(r['slack_after_all_replies'] for r in rs)}/{len(rs)}.", ""]
    L_ += ["### D4 both branches", ""]
    sec("d4", "Reply to a ticketed player also carries the in-game delete steps", by["d4"])
    return L_


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    if argv[0] == "report":
        rows = json.load(open(OUT_JSON))
        text = "\n".join(report(rows))
        if "--write" in argv:
            doc = open(REPORT).read()
            a, b = "<!-- replay:begin -->", "<!-- replay:end -->"
            doc = doc[:doc.index(a) + len(a)] + "\n" + text + "\n" + doc[doc.index(b):]
            open(REPORT, "w").write(doc)
        else:
            print(text)
        return 0
    names = list(CANDS) if argv[0] == "all" else argv
    rows = []
    if os.path.exists(OUT_JSON) and argv[0] != "all":
        rows = [r for r in json.load(open(OUT_JSON)) if r["lever"].split("_route")[0] not in names and
                not (r["lever"] == "snippet_attn" and "snippet" in names)]
    for n in names:
        rows += CANDS[n]()
    json.dump(rows, open(OUT_JSON, "w"))
    print(f"{len(rows)} rows -> {OUT_JSON}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
