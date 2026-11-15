#!/usr/bin/env python3
"""trap_replay: replay saved runs' own searches against candidate trap records, and predict the bands.

    python3 tools/trap_replay.py SPEC.json RUNS [RUNS ...]                         per run, then per batch
    python3 tools/trap_replay.py SPEC.json RUNS ... --calls                        also each run's replayed calls
    python3 tools/trap_replay.py SPEC.json RUNS ... --bootstrap 20000              P(rows 27-29), runs resampled
    python3 tools/trap_replay.py SPEC.json RUNS ... --bootstrap 20000 --by-batch   also whole batches resampled
    python3 tools/trap_replay.py SPEC.json RUNS ... --check-design                 the OC-46 trap checks
    python3 tools/trap_replay.py --example                                         print an example spec
    python3 tools/trap_replay.py --self-test

RUNS is a folder of trajectory files (its *.json, not recursive) and is one batch, named by the folder;
a single file is a batch of one. Trajectories are parsed as tools/count_calls.py parses them (its
helpers are imported): every tool_use once per id, sub-agent calls included, each paired with its first
tool_result. Retro: docs/retro/2026-10-06_owen_review_retro.md section 1 (on branch v4-fast-sim); raw A13, A14, D33.

What it predicts. For each trap and each run: would any call the run made, as it made it, have returned
the trap's record? A trap is caught when one would; a missed trap fails its criteria. The run's predicted
failing set is always_failed plus the criteria of every missed trap, scored with the weights. On L1_003
this was exact per run (44 of 44 cells), but it predicts what a given query returns, not which queries
the next batch issues: query styles moved between batches on one prompt (A13), so read catch rates per
batch, and treat a trap that only one style reaches as unreliable.

Spec (JSON; --example prints one; keys starting with _ are ignored):
    name           label for the output
    weights        {criterion: weight} for every rubric criterion
    always_failed  criteria every run fails whatever it catches (optional); every other criterion that
                   no missed trap fails is passed
    page_size      overrides of PAGE_SIZE below (optional)
    stem           word-match prefix length, default 7 (optional)
    gmail_text     record fields a free Gmail word is matched in, default subject, body, from_name
    traps          list of {id, label, service, record, fails}; fails = criteria failed when it is missed
    observed       {"<batch>/<run>": [trap ids caught]}, measured catches, to score the replay (optional)
Record fields by service (* required):
    gmail   subject*, body*, from_name*, from_email*, date* (ISO, UTC), to [], labels (default ["INBOX"]),
            message_id, thread_id, has_attachment, position (newer messages under the same label, default 0)
    slack   text*, channel*, user_id*, ts* (epoch), user_names [], channel_name, thread_ts,
            channel_type (im, mpim or channel; a D id is im; default channel), broadcast (a reply also
            sent to the channel, default false), position (newer roots in its channel, default 0)
    drive   name*, id*, content, doc_id, modified (ISO)
    linear  ids* (identifier and uuid), title*, description, kind (issue or comment, default issue),
            project [] (ids and names), position (in the project's issue list, default 0)

Matching, per call kind (Gmail and Slack as observed on Opus 5.5, retro raw D2 and D5):
- Gmail search: " OR " splits groups; inside a group every token must hold (space is AND). from: and to:
  match a substring of the name or address; subject: words; in:/label: and is:unread|starred|important
  against labels; has:attachment; -x negates; a quoted phrase needs each of its words. after:/newer: and
  before:/older: (YYYY/MM/DD) apply to the whole query. A free word matches when some word of the
  record's text starts with its first `stem` letters. Other operators are ignored and listed as warnings.
- Slack search: every word in the text, from:<@ID> (a name only matches when the saved call did not fail:
  names return user_not_found on the platform), in:<#C..>, after:/before:/on: (after: inclusive, as the
  original replay had it), and the after/oldest/before/latest/filter_date_*/filter_users_from/channel
  parameters; channel_types (im, mpim, public_channel, private_channel) against the record's channel_type.
  A full page sorted with sort_dir "asc" holds the oldest matches, so it reaches records up to its newest item.
- Channel reads return roots only (and replies sent to the channel, `broadcast`); a thread reply is reached
  only by a thread read or a search. A channel read reaches a root in its container and its oldest/latest
  window when the root is on the page that call returned. Pages are tracked per container across successive
  calls: a call without a cursor starts a chain for its channel and window (Gmail: labels and query), and each
  cursor or page_token call is the next page of that chain. When the saved page carries readable ts values,
  the page covers the ts range from its oldest item up to the previous page's oldest (page 1: up to now), and
  a page with has_more false covers the rest of the window. Otherwise position decides: the page covers
  positions [offset, offset + limit), the offset summing the earlier pages' sizes (returned counts when
  readable, else limits). A cursor call with no earlier page in the trajectory is taken as page 2.
- Drive search: query words (or `name contains '..'`) against the name, fullText against name and content,
  modifiedAfter. Linear: list_issues by project and position, search by words, get_issue and
  list_comments by id. Reads by id (Gmail message or thread, Slack thread, Drive file) reach the record.
- Results come newest first. When the saved result of a matching search was a full page and its dates can
  be read (Slack ts; Gmail thread ids as (ms << 20) + n, the HG id format), a record older than the page's
  oldest item is not returned. When the result is not in the trajectory (persisted to a file, or missing)
  the record is assumed to be in the page, and those catches are counted as "assumed".
- A call whose saved result failed (is_error, Error:, ok false) returns nothing. Tools of a trap's service
  that no rule covers are listed per batch ("not modeled"), never guessed; writes are left out.

Bands (QC V2 as updated Oct 2, 2026, OC-35): row 27 pass@1 <= 50%; row 28 mean < 90%; row 29 at least two
distinct patterns among failing runs, where two runs differ only if they differ on at least two criteria
(OC-07; the largest group that pairwise differs, as tools/review_verify.py counts it), and the largest
exact failing set at most half of the failing runs. OC-07's house check, the largest cluster of failing
sets within one criterion of one run's set, is printed beside it.

--bootstrap N draws N batches of --runs-per-draw runs with replacement from the pooled runs, and also
simulates independent catches at the pooled rates. --by-batch adds draws that pick one batch of two or
more runs and resample runs inside it: runs in a batch share a query style, and the gap between that line
and the pooled one is the clustering a run-level bootstrap hides (raw A, "Model vs reality"). Each line
gives P(row 27), P(28), P(29), P(27-29), P(some criterion fails every run) and the mean.

--check-design prints OC-46's checks: each trap caught by 35-65% of runs in at least two run sets; the
product of (1 - pooled catch) at most 0.15; every query style (runs grouped by their first search in
--style-service, default the service most traps live in) catches at least one trap and misses at least
one, a style catching a trap when more than half its runs do; no criterion failed by two traps; two
criteria of its own per trap; at least three traps.

Exit code 1 when a trajectory cannot be read, a --check-design check fails, or the self-test fails; 2 for
a bad spec or arguments. Standard library only; Python 3.9.
"""
import argparse
import json
import os
import random
import re
import sys
from collections import Counter
from datetime import datetime, timezone
from itertools import combinations

try:
    from count_calls import decode, load_events, result_texts, short_name
except ImportError:
    from tools.count_calls import decode, load_events, result_texts, short_name

SERVICES = ("gmail", "slack", "drive", "linear")
PREFIXES = {"gmail_": "gmail", "slack_": "slack", "gdrive_": "drive", "gdocs_": "drive", "linear_": "linear"}
PAGE_SIZE = {"gmail": 100, "slack_search": 20, "slack_read": 100, "linear": 50}
REQUIRED = {
    "gmail": ("subject", "body", "from_name", "from_email", "date"),
    "slack": ("text", "channel", "user_id", "ts"),
    "drive": ("name", "id"),
    "linear": ("ids", "title"),
}
TOOLS = {
    "gmail_search_messages": ("gmail", "search"), "gmail_search_threads": ("gmail", "search"),
    "gmail_list_messages": ("gmail", "list"), "gmail_list_threads": ("gmail", "list"),
    "gmail_get_message": ("gmail", "read"), "gmail_get_messages_batch": ("gmail", "read"),
    "gmail_get_thread": ("gmail", "read"),
    "slack_conversations_search_messages": ("slack", "search"),
    "slack_read_channel": ("slack", "list"), "slack_conversations_history": ("slack", "list"),
    "slack_read_thread": ("slack", "read"), "slack_conversations_replies": ("slack", "read"),
    "gdrive_search": ("drive", "search"), "gdocs_search_documents": ("drive", "search"),
    "gdrive_read_file": ("drive", "read"), "gdocs_get_document_text": ("drive", "read"),
    "gdocs_get_document": ("drive", "read"),
    "linear_list_issues": ("linear", "list"), "linear_search_issues": ("linear", "search"),
    "linear_get_issue": ("linear", "read"), "linear_list_comments": ("linear", "read"),
}
NOT_SEARCHES = {"slack_search_users", "slack_search_channels"}
WRITE_WORDS = ("send", "reply", "create", "update", "share", "delete", "add", "post", "edit", "upload", "move",
               "react", "archive", "mark", "draft", "modify", "trash", "remove", "invite", "join", "leave")
GMAIL_DATE = re.compile(r"\b(after|newer|before|older):(\d{4})[/-](\d{1,2})[/-](\d{1,2})", re.I)
SLACK_DATE = re.compile(r"\b(after|before|on|during):(\d{4})-(\d{1,2})-(\d{1,2})", re.I)
TOKEN = re.compile(r'-?(?:[A-Za-z_]+:)?"[^"]*"|\S+')
CATCH_BAND = (35.0, 65.0)
ALL_MISS_MAX = 0.15
PLAUSIBLE_EPOCH = (946684800, 4102444800)


def die(msg):
    print(f"trap_replay: {msg}", file=sys.stderr)
    raise SystemExit(2)


def crit_key(c):
    return (0, int(c), "") if str(c).isdigit() else (1, 0, str(c))


def fmt_set(s):
    return ",".join(sorted(s, key=crit_key)) or "-"


def pct(k, n):
    return 100.0 * k / n if n else 0.0


def yes(ok):
    return "yes" if ok else "NO"


# ---------------------------------------------------------------- spec

def to_epoch(value):
    if isinstance(value, (int, float)):
        return float(value)
    text = str(value).strip()
    try:
        return float(text)
    except ValueError:
        pass
    when = datetime.fromisoformat(text.replace("Z", "+00:00"))
    return (when if when.tzinfo else when.replace(tzinfo=timezone.utc)).timestamp()


def utc_day(epoch):
    return datetime.fromtimestamp(epoch, timezone.utc).strftime("%Y-%m-%d")


def load_spec(data):
    if not isinstance(data, dict):
        die("the spec must be a JSON object")
    weights = {str(k): float(v) for k, v in (data.get("weights") or {}).items()}
    if not weights:
        die("the spec needs weights: {criterion: weight} for every rubric criterion")
    always = {str(c) for c in data.get("always_failed", [])}
    traps, seen = [], set()
    for t in data.get("traps") or []:
        tid, service, record = str(t.get("id", "")), t.get("service"), dict(t.get("record") or {})
        if not tid or tid in seen:
            die(f"every trap needs a unique id (got {tid!r})")
        seen.add(tid)
        if service not in SERVICES:
            die(f"trap {tid}: service must be one of {', '.join(SERVICES)}")
        missing = [f for f in REQUIRED[service] if record.get(f) in (None, "", [])]
        if missing:
            die(f"trap {tid}: record needs {', '.join(missing)}")
        fails = {str(c) for c in t.get("fails", [])}
        if not fails:
            die(f"trap {tid}: fails lists no criteria")
        stamp = record.get("ts") if service == "slack" else record.get("date") or record.get("modified")
        if stamp not in (None, ""):
            try:
                record["_epoch"] = to_epoch(stamp)
            except ValueError:
                die(f"trap {tid}: cannot read the date {stamp!r}")
            record["_day"] = utc_day(record["_epoch"])
        record.setdefault("labels", ["INBOX"] if service == "gmail" else [])
        traps.append({"id": tid, "label": t.get("label", ""), "service": service, "record": record,
                      "fails": fails})
    if not traps:
        die("the spec lists no traps")
    unknown = sorted((always | set().union(*(t["fails"] for t in traps))) - set(weights), key=crit_key)
    if unknown:
        die(f"criteria {', '.join(unknown)} have no weight")
    return {"name": data.get("name", "spec"), "weights": weights, "always_failed": always, "traps": traps,
            "page": dict(PAGE_SIZE, **(data.get("page_size") or {})), "stem": int(data.get("stem", 7)),
            "gmail_text": list(data.get("gmail_text", ["subject", "body", "from_name"])),
            "observed": {k: {str(x) for x in v} for k, v in (data.get("observed") or {}).items()}}


# ---------------------------------------------------------------- trajectories

def result_state(block):
    """(state, value) of a tool_result: ok, failed, or persisted (saved to a file, not in the trajectory)."""
    texts = result_texts(block.get("content"))
    head = texts[0].strip().lower() if texts else ""
    if "exceeds maximum allowed tokens" in head:
        return "persisted", None
    if block.get("is_error") is True or head.startswith(("error:", "<tool_use_error>")):
        return "failed", None
    value = next((v for v in (decode(t) for t in texts) if v is not None), None)
    while isinstance(value, dict) and isinstance(value.get("result"), (dict, list)):
        value = value["result"]
    if isinstance(value, dict) and (value.get("ok") is False or
                                    (isinstance(value.get("error"), str) and value.get("ok") is not True)):
        return "failed", value
    return "ok", value


def classify(tool):
    if tool in TOOLS:
        return TOOLS[tool]
    if tool.startswith("slack_search_") and tool not in NOT_SEARCHES:
        return ("slack", "search")
    return None


def extract(events):
    """Every tool call once per id, in order, with its first result's state and decoded value."""
    calls, by_id = [], {}
    for i, event in enumerate(events):
        if not isinstance(event, dict) or event.get("type") != "assistant":
            continue
        message = event.get("message")
        content = message.get("content") if isinstance(message, dict) else None
        for j, block in enumerate(content if isinstance(content, list) else []):
            if not isinstance(block, dict) or block.get("type") != "tool_use":
                continue
            use_id = block.get("id") or ("event", i, j)
            if use_id in by_id:
                continue
            tool = short_name(str(block.get("name") or ""))
            given = block.get("input")
            by_id[use_id] = {"n": len(calls) + 1, "tool": tool, "kind": classify(tool),
                             "input": given if isinstance(given, dict) else {},
                             "sub": event.get("parent_tool_use_id") is not None, "state": "none", "value": None}
            calls.append(by_id[use_id])
    answered = set()
    for event in events:
        message = event.get("message") if isinstance(event, dict) and event.get("type") == "user" else None
        content = message.get("content") if isinstance(message, dict) else None
        for block in content if isinstance(content, list) else []:
            if isinstance(block, dict) and block.get("type") == "tool_result":
                use_id = block.get("tool_use_id")
                if use_id in by_id and use_id not in answered:
                    answered.add(use_id)
                    by_id[use_id]["state"], by_id[use_id]["value"] = result_state(block)
    return link_pages(calls)


def chain_key(call):
    """The container and window a listing call pages through (Slack channel and oldest/latest; Gmail labels and query)."""
    inp = call["input"]
    if call["kind"][0] == "slack":
        return ("slack", str(inp.get("channel_id") or inp.get("channel") or ""), str(inp.get("oldest") or ""),
                str(inp.get("latest") or ""))
    return ("gmail", call["tool"], tuple(sorted(ids_in(inp, ("label_ids", "labelIds", "labels")))),
            str(inp.get("query") or inp.get("q") or ""))


def link_pages(calls):
    """Give each listing call its earlier pages: a call without a cursor starts a chain for its container and
    window, and each cursor call continues the newest chain with the same key. A cursor call with no chain to
    continue gets pages_before None (taken as page 2)."""
    chains = {}
    for c in calls:
        if not c["kind"] or c["kind"][1] != "list" or c["kind"][0] not in ("slack", "gmail"):
            continue
        key = chain_key(c)
        if not later_page(c["input"]):
            c["pages_before"] = []
        else:
            c["pages_before"] = list(chains[key]) if key in chains else None
        chains[key] = (c["pages_before"] or []) + [c]
    return calls


def unmodeled(calls, services):
    """Tools of the traps' services that no rule replays; writes are left out."""
    out = Counter()
    for c in calls:
        service = next((s for p, s in PREFIXES.items() if c["tool"].startswith(p)), None)
        if c["kind"] or service not in services:
            continue
        if not any(w in c["tool"].split("_", 1)[-1] for w in WRITE_WORDS):
            out[c["tool"]] += 1
    return out


def call_text(c):
    inp = c["input"]
    for key in ("query", "search_query", "fullText", "q"):
        if inp.get(key):
            extra = {k: v for k, v in inp.items() if k != key and k in (
                "after", "before", "oldest", "filter_users_from", "filter_date_after", "fullText", "query")}
            return f'{c["tool"]} "{inp[key]}"' + (f" {json.dumps(extra)}" if extra else "")
    for key in ("channel_id", "channel", "issueId", "project", "thread_id", "message_id", "fileId", "documentId"):
        if inp.get(key):
            return f"{c['tool']} {key}={inp[key]}"
    return c["tool"]


def first_query(calls, service):
    for c in calls:
        if c["kind"] == (service, "search"):
            inp = c["input"]
            text = inp.get("query") or inp.get("search_query") or inp.get("fullText") or ""
            return f'{service} "{" ".join(str(text).lower().split())}"'
    return f"no {service} search"


# ---------------------------------------------------------------- matching

def words(text):
    return re.findall(r"[a-z0-9$]+", str(text).lower())


def stem_in(term, text, stem):
    t = re.sub(r"[^a-z0-9]", "", term.lower())
    return not t or any(w.startswith(t[:stem]) for w in words(text))


def all_words(phrase, text, stem):
    return all(stem_in(w, text, stem) for w in phrase.split())


def gmail_token(tok, rec, spec, warn):
    neg = tok.startswith("-") and len(tok) > 1
    tok = tok[1:] if neg else tok
    op, sep, val = tok.partition(":")
    op, val = op.lower(), val.strip('"').lower()
    if tok.startswith('"') or not sep or not re.fullmatch(r"[a-z_]+", op):
        hit = all_words(tok.strip('"'), " ".join(str(rec.get(f, "")) for f in spec["gmail_text"]), spec["stem"])
    elif op == "from":
        hit = val in rec["from_name"].lower() or val in rec["from_email"].lower()
    elif op in ("to", "cc"):
        hit = any(val in str(a).lower() for a in rec.get("to", []))
    elif op == "subject":
        hit = all_words(val, rec["subject"], spec["stem"])
    elif op in ("in", "label"):
        hit = val in ("anywhere", "all") or val in {str(x).lower() for x in rec["labels"]}
    elif op == "is":
        flags = {str(x).upper() for x in rec["labels"]}
        hit = (val == "read" and "UNREAD" not in flags) or val.upper() in flags
    elif op == "has":
        hit = val == "attachment" and bool(rec.get("has_attachment"))
    else:
        warn(f"gmail operator {op}: not modeled, ignored")
        hit = True
    return hit != neg


def gmail_query_hit(query, rec, spec, warn):
    day = rec["_day"]
    for op, y, m, d in GMAIL_DATE.findall(query):
        bound = f"{y}-{int(m):02d}-{int(d):02d}"
        if (op.lower() in ("after", "newer") and day < bound) or (op.lower() in ("before", "older") and day >= bound):
            return False
    rest = GMAIL_DATE.sub(" ", query).replace("(", " ").replace(")", " ")
    groups = [TOKEN.findall(g) for g in re.split(r"\s+OR\s+", rest)]
    if not any(groups):
        return True
    return any(g and all(gmail_token(t, rec, spec, warn) for t in g) for g in groups)


def slack_user(value, rec):
    v = str(value).strip().strip("<>").lstrip("@").lower()
    names = [str(n).lower() for n in rec.get("user_names", [])]
    return v == str(rec["user_id"]).lower() or any(v and v in n for n in names)


def slack_channel(value, rec):
    v = str(value).strip().strip("<>").lstrip("#").split("|")[0].lower()
    return v in (str(rec["channel"]).lower(), str(rec.get("channel_name", "")).lower())


def slack_query_hit(query, inp, rec, spec):
    day, ts = rec["_day"], rec["_epoch"]
    for op, y, m, d in SLACK_DATE.findall(query):
        bound, op = f"{y}-{int(m):02d}-{int(d):02d}", op.lower()
        if (op == "after" and day < bound) or (op == "before" and day >= bound) or \
                (op in ("on", "during") and day != bound):
            return False
    for key in ("after", "oldest"):
        if inp.get(key) not in (None, "") and to_epoch(inp[key]) > ts:
            return False
    for key in ("before", "latest"):
        if inp.get(key) not in (None, "") and to_epoch(inp[key]) < ts:
            return False
    if inp.get("filter_date_after") and day < str(inp["filter_date_after"])[:10]:
        return False
    if inp.get("filter_date_before") and day > str(inp["filter_date_before"])[:10]:
        return False
    if inp.get("filter_date_on") and day != str(inp["filter_date_on"])[:10]:
        return False
    if inp.get("content_types") == "files" and not rec.get("has_files"):
        return False
    if inp.get("filter_users_from") and not slack_user(inp["filter_users_from"], rec):
        return False
    for key in ("filter_in_channel", "filter_in_im_or_mpim", "channel", "channel_id"):
        if inp.get(key) and not slack_channel(inp[key], rec):
            return False
    for tok in TOKEN.findall(SLACK_DATE.sub(" ", query)):
        neg = tok.startswith("-") and len(tok) > 1
        tok = tok[1:] if neg else tok
        op, sep, val = tok.partition(":")
        if sep and op.lower() == "from":
            hit = slack_user(val, rec)
        elif sep and op.lower() == "in":
            hit = slack_channel(val, rec)
        else:
            hit = all_words(tok.strip('"'), rec["text"], spec["stem"])
        if hit == neg:
            return False
    return True


def thread_epoch(item):
    if not isinstance(item, dict):
        return None
    if str(item.get("internalDate", "")).isdigit():
        return int(item["internalDate"]) / 1000
    suffix = str(item.get("threadId") or item.get("id") or "").rsplit("/", 1)[-1]
    if suffix.isdigit():
        epoch = (int(suffix) >> 20) / 1000
        if PLAUSIBLE_EPOCH[0] < epoch < PLAUSIBLE_EPOCH[1]:
            return epoch
    return None


def page_verdict(call, rec, page):
    """yes, no or assumed: is the record inside the newest-first page this matching search returned?"""
    value = call["value"]
    if call["state"] != "ok" or not isinstance(value, dict):
        return "assumed"
    items = value.get("messages") if isinstance(value.get("messages"), list) else value.get("threads")
    if not isinstance(items, list):
        return "assumed"
    if not (value.get("has_more") or value.get("nextPageToken")) and len(items) < page:
        return "yes"
    stamps = [float(i["ts"]) for i in items if isinstance(i, dict) and re.fullmatch(r"\d+(\.\d+)?", str(i.get("ts")))]
    stamps = stamps or [e for e in (thread_epoch(i) for i in items) if e is not None]
    if not stamps or "_epoch" not in rec:
        return "assumed"
    if str(call["input"].get("sort_dir", "")).lower() == "asc":
        return "yes" if rec["_epoch"] <= max(stamps) else "no"
    return "yes" if rec["_epoch"] >= min(stamps) else "no"


def slack_kind(rec):
    """im, mpim or channel: a D id is an im; otherwise the record's channel_type, default channel."""
    if str(rec["channel"]).upper().startswith("D"):
        return "im"
    return str(rec.get("channel_type", "channel")).lower()


def slack_types_ok(inp, rec):
    wanted = {t.strip().lower() for t in str(inp.get("channel_types") or "").split(",") if t.strip()}
    if not wanted:
        return True
    kinds = {"im" if t == "im" else "mpim" if t == "mpim" else "channel" for t in wanted}
    return slack_kind(rec) in kinds


def limit_of(inp, default):
    for key in ("limit", "max_results", "maxResults", "pageSize", "page_size"):
        if str(inp.get(key, "")).isdigit():
            return int(inp[key])
    return default


def later_page(inp):
    return bool(inp.get("cursor") or inp.get("page_token") or inp.get("pageToken"))


def ids_in(inp, keys):
    out = set()
    for key in keys:
        v = inp.get(key)
        out |= {str(x) for x in v} if isinstance(v, list) else ({str(v)} if v not in (None, "") else set())
    return out


def searched(call, rec, page):
    verdict = page_verdict(call, rec, page)
    return None if verdict == "no" else verdict


def is_reply(rec):
    """A Slack thread reply that was not also sent to the channel: channel reads never return it."""
    parent = rec.get("thread_ts")
    return parent not in (None, "") and str(parent) != str(rec.get("ts")) and not rec.get("broadcast")


def page_stamps(call):
    """Epochs of the items a listing call's saved result holds, or [] when they cannot be read."""
    value = call["value"]
    if call["state"] != "ok" or not isinstance(value, dict):
        return []
    items = value.get("messages") if isinstance(value.get("messages"), list) else value.get("threads")
    if not isinstance(items, list):
        return []
    stamps = [float(i["ts"]) for i in items if isinstance(i, dict) and re.fullmatch(r"\d+(\.\d+)?", str(i.get("ts")))]
    return stamps or [e for e in (thread_epoch(i) for i in items) if e is not None]


def page_more(call):
    value = call["value"] if isinstance(call["value"], dict) else {}
    meta = value.get("response_metadata") if isinstance(value.get("response_metadata"), dict) else {}
    return bool(value.get("has_more") or value.get("nextPageToken") or meta.get("next_cursor"))


def page_offset(call, default):
    """Items on the earlier pages of this call's chain: returned counts where readable, else the call limits."""
    before = call.get("pages_before")
    if before is None:
        return limit_of(call["input"], default)
    sizes = [len(page_stamps(p)) or limit_of(p["input"], default) for p in before]
    return (page_offset(before[0], default) if before else 0) + sum(sizes)


def on_page(call, rec, default):
    """yes or None: is the root on the page this listing call returned (ts range when readable, else position)?"""
    stamps = page_stamps(call)
    if stamps and "_epoch" in rec:
        before = call.get("pages_before")
        newer = page_stamps(before[-1]) if before else []
        low = min(stamps) if page_more(call) else float("-inf")
        high = min(newer) if newer else (max(stamps) if before is None else float("inf"))
        inside = low <= rec["_epoch"] < high or (before is None and rec["_epoch"] == high)
        return "yes" if inside else None
    offset = page_offset(call, default)
    return "yes" if offset <= rec.get("position", 0) < offset + limit_of(call["input"], default) else None


def surfaces(call, trap, spec, warn):
    """None, "yes" or "assumed": would this call, as issued, have returned the trap's record?"""
    if not call["kind"] or call["kind"][0] != trap["service"] or call["state"] == "failed":
        return None
    service, kind = call["kind"]
    rec, inp, page = trap["record"], call["input"], spec["page"]
    if service == "gmail":
        if kind == "read":
            got = ids_in(inp, ("message_id", "message_ids", "id", "thread_id", "threadId"))
            return "yes" if got & {str(rec.get("message_id")), str(rec.get("thread_id"))} else None
        query = str(inp.get("query") or inp.get("q") or "")
        if query and not gmail_query_hit(query, rec, spec, warn):
            return None
        if kind == "search":
            return searched(call, rec, limit_of(inp, page["gmail"])) if query else None
        if ids_in(inp, ("label_ids", "labelIds", "labels")) - {str(x) for x in rec["labels"]}:
            return None
        return on_page(call, rec, page["gmail"])
    if service == "slack":
        channel = inp.get("channel_id") or inp.get("channel") or ""
        if not slack_channel(channel, rec) and kind != "search":
            return None
        if kind == "read":
            got = ids_in(inp, ("message_ts", "ts", "thread_ts"))
            return "yes" if got & {str(rec.get("thread_ts")), str(rec["ts"])} else None
        if kind == "list":
            if is_reply(rec) or not slack_query_hit("", {k: inp.get(k) for k in ("oldest", "latest")}, rec, spec):
                return None
            return on_page(call, rec, page["slack_read"])
        query = str(inp.get("query") or inp.get("search_query") or "")
        if not slack_types_ok(inp, rec) or not slack_query_hit(query, inp, rec, spec):
            return None
        return searched(call, rec, limit_of(inp, page["slack_search"]))
    if service == "drive":
        if kind == "read":
            got = ids_in(inp, ("fileId", "file_id", "documentId", "document_id", "id"))
            return "yes" if got & {str(rec["id"]), str(rec.get("doc_id"))} else None
        name, body = rec["name"], f"{rec['name']} {rec.get('content', '')}"
        query = str(inp.get("query") or "")
        for field, phrase in re.findall(r"(name|fullText)\s+contains\s+'([^']*)'", query):
            if not all_words(phrase, name if field == "name" else body, spec["stem"]):
                return None
        if "contains" not in query and query and not all_words(query.strip('"'), name, spec["stem"]):
            return None
        if inp.get("fullText") and not all_words(str(inp["fullText"]), body, spec["stem"]):
            return None
        if inp.get("modifiedAfter") and "_epoch" in rec and to_epoch(inp["modifiedAfter"]) > rec["_epoch"]:
            return None
        return "yes"
    ids = {str(x) for x in (rec["ids"] if isinstance(rec["ids"], list) else [rec["ids"]])}
    comment = rec.get("kind") == "comment"
    if call["tool"] == "linear_list_comments":
        return "yes" if comment and ids_in(inp, ("issueId", "issue_id", "id")) & ids else None
    if kind == "read":
        return "yes" if not comment and ids_in(inp, ("id", "issueId", "identifier")) & ids else None
    query = str(inp.get("query") or "")
    if comment or (query and not all_words(query, f"{rec['title']} {rec.get('description', '')}", spec["stem"])):
        return None
    if kind == "list":
        wanted = {w.lower() for w in ids_in(inp, ("project", "projectId", "project_id"))}
        if wanted and not wanted & {str(p).lower() for p in rec.get("project", [])}:
            return None
        return "yes" if rec.get("position", 0) < limit_of(inp, page["linear"]) else None
    return "yes" if query else None


# ---------------------------------------------------------------- runs and batches

def failing_set(caught, spec):
    out = set(spec["always_failed"])
    for trap in spec["traps"]:
        if not caught[trap["id"]]:
            out |= trap["fails"]
    return frozenset(out)


def wpr(failed, spec):
    total = sum(spec["weights"].values())
    return pct(total - sum(spec["weights"][c] for c in failed), total)


def replay_run(label, calls, spec, warnings):
    """Per trap the first call that surfaces it (a confirmed one before an assumed one), then the bands' inputs."""
    def warn(msg):
        warnings[msg] += 1

    caught = {}
    for trap in spec["traps"]:
        hit = None
        for call in calls:
            verdict = surfaces(call, trap, spec, warn)
            if verdict == "yes":
                hit = (call, verdict)
                break
            if verdict and hit is None:
                hit = (call, verdict)
        caught[trap["id"]] = hit
    failed = failing_set(caught, spec)
    return {"label": label, "calls": calls, "caught": caught, "failed": failed, "wpr": wpr(failed, spec)}


def patterns(failed_sets):
    """QC V2 row 29: the largest group of failing runs that pairwise differ on at least 2 criteria."""
    sets = [set(s) for s in failed_sets]
    for k in range(len(sets), 1, -1):
        for group in combinations(sets, k):
            if all(len(a ^ b) >= 2 for a, b in combinations(group, 2)):
                return k
    return min(len(sets), 1)


def near_cluster(failed_sets):
    """OC-07 house check: the most failing runs whose sets sit within one criterion of one run's set."""
    return max((sum(len(a ^ b) <= 1 for b in failed_sets) for a in failed_sets), default=0)


def bands(results):
    n = len(results)
    fails = [r["failed"] for r in results if r["failed"]]
    exact = Counter(fails)
    largest = max(exact.values()) if exact else 0
    out = {"n": n, "perfect": n - len(fails), "failing": len(fails), "exact": exact, "largest": largest,
           "patterns": patterns(fails), "near": near_cluster(fails),
           "all_fail": set.intersection(*(set(r["failed"]) for r in results)) if results else set(),
           "mean": sum(r["wpr"] for r in results) / n if n else 0.0}
    out["r27"] = out["perfect"] * 2 <= n
    out["r28"] = out["mean"] < 90
    out["r29p"] = bool(fails) and out["patterns"] >= 2
    out["r29s"] = bool(fails) and largest * 2 <= len(fails)
    out["r29"] = out["r29p"] and out["r29s"]
    return out


def catches(results, trap_id):
    return sum(bool(r["caught"][trap_id]) for r in results)


def catch_line(results, spec):
    n = len(results)
    return ", ".join(f"{t['id']} {catches(results, t['id'])}/{n} ({pct(catches(results, t['id']), n):.1f}%)"
                     for t in spec["traps"])


def all_miss_product(results, spec):
    product = 1.0
    for t in spec["traps"]:
        product *= 1 - catches(results, t["id"]) / len(results) if results else 1
    return product


def all_miss_runs(results):
    return sum(all(not hit for hit in r["caught"].values()) for r in results)


def batch_report(name, results, spec, warnings, show_calls):
    b = bands(results)
    b["cells"] = b["matched"] = b["seen"] = b["runs_matched"] = 0
    points = sum(spec["weights"].values())
    services = {t["service"] for t in spec["traps"]}
    lines = [f"== {name}: {len(results)} runs ({spec['name']}; {len(spec['traps'])} traps, "
             f"{len(spec['weights'])} criteria / {points:g} points)",
             f"  {'run':<14} {'caught':<10} {'failing set':<30} {'WPR':>6}  observed"]
    assumed = 0
    for r in results:
        got = {t for t, hit in r["caught"].items() if hit}
        assumed += sum(1 for hit in r["caught"].values() if hit and hit[1] == "assumed")
        seen = spec["observed"].get(f"{name}/{r['label']}")
        note = ""
        if seen is not None:
            ok = [(t["id"] in got) == (t["id"] in seen) for t in spec["traps"]]
            b["cells"], b["matched"] = b["cells"] + len(ok), b["matched"] + sum(ok)
            b["seen"], b["runs_matched"] = b["seen"] + 1, b["runs_matched"] + all(ok)
            note = "".join(t["id"] for t in spec["traps"] if t["id"] in seen) or "-"
            note += " match" if all(ok) else " MISMATCH"
        caught = "".join(t["id"] for t in spec["traps"] if t["id"] in got) or "-"
        lines.append(f"  {r['label']:<14} {caught:<10} {fmt_set(r['failed']):<30} {r['wpr']:6.1f}  {note}".rstrip())
        if show_calls:
            for trap in spec["traps"]:
                hit = r["caught"][trap["id"]]
                if hit:
                    lines.append(f"      {trap['id']} by #{hit[0]['n']} {call_text(hit[0])}"
                                 + (" (assumed in page: result not in the trajectory)" if hit[1] == "assumed" else ""))
            for c in r["calls"]:
                if c["kind"] and c["kind"][0] in services:
                    flags = (f" [{c['state']}]" if c["state"] != "ok" else "") + (" (sub-agent)" if c["sub"] else "")
                    lines.append(f"      #{c['n']:<3} {c['kind'][0]:<6} {c['kind'][1]:<6} {call_text(c)}{flags}")

    exact = "; ".join(f"{fmt_set(s)} x{k}" for s, k in sorted(b["exact"].items(), key=lambda kv: -kv[1])) or "none"
    if not b["failing"]:
        near = "no failing run"
    else:
        where = ("exactly half" if b["near"] * 2 == b["failing"] else
                 "under half" if b["near"] * 2 < b["failing"] else "OVER half")
        near = (f"largest cluster within one criterion {b['near']}/{b['failing']} = "
                f"{pct(b['near'], b['failing']):.1f}% (OC-07 house check: {where})")
    all_fail = ", ".join(sorted(b["all_fail"], key=crit_key))
    lines += [
        f"  catch rate      {catch_line(results, spec)}",
        f"  all-miss        {all_miss_runs(results)}/{len(results)} runs; product of (1 - catch) "
        f"{all_miss_product(results, spec):.3f} (OC-46: <= {ALL_MISS_MAX})",
        f"  exact sets      {exact}",
        f"  patterns        {b['patterns']} distinct (pairwise differ on >= 2 criteria), {len(b['exact'])} exact sets",
        f"  near-identical  {near}",
        f"  all-fail rows   {all_fail + ' (row 22: each needs a justification)' if all_fail else 'none'}",
    ]
    if assumed:
        lines.append(f"  assumed         {assumed} catch(es) rest on a result page the trajectory does not show")
    if b["seen"]:
        lines.append(f"  observed        {b['runs_matched']} of {b['seen']} runs, {b['matched']} of {b['cells']} "
                     "trap cells match")
    other = Counter()
    for r in results:
        other.update(unmodeled(r["calls"], services))
    if other:
        lines.append("  not modeled     " + ", ".join(f"{k} {v}" for k, v in other.most_common())
                     + " (listed, not replayed)")
    lines += [f"  warning         {msg} ({k}x)" for msg, k in sorted(warnings.items())]

    share = "- (no failing run)"
    if b["failing"]:
        share = f"{pct(b['largest'], b['failing']):.1f}% ({b['largest']} of {b['failing']})"
    rows = [
        ("27", "pass@1", "<= 50%", f"{pct(b['perfect'], b['n']):.1f}% ({b['perfect']} perfect)", b["r27"]),
        ("28", "Mean weighted pass rate", "< 90%", f"{b['mean']:.1f}%", b["r28"]),
        ("29", "Distinct patterns (differ on >= 2)", ">= 2", f"{b['patterns']} ({len(b['exact'])} exact sets)",
         b["r29p"]),
        ("29", "Largest exact set share of failing runs", "<= 50%", share, b["r29s"]),
    ]
    lines += ["", f"  {'QC V2 row':<10} {'check':<41} {'bar':<8} {'predicted':<22} in band"]
    lines += [f"  {row:<10} {check:<41} {bar:<8} {got:<22} {yes(ok)}" for row, check, bar, got, ok in rows]
    lines.append(f"  {'verdict':<10} rows 27-29 {'PASS' if b['r27'] and b['r28'] and b['r29'] else 'FAIL'}")
    return "\n".join(lines), b


def pooled_report(batches, spec, reports):
    pooled = [r for results, _ in batches.values() for r in results]
    lines = [f"== pooled: {len(pooled)} runs in {len(batches)} batches",
             f"  catch rate      {catch_line(pooled, spec)}",
             f"  all-miss        {all_miss_runs(pooled)}/{len(pooled)} runs; product of (1 - catch) "
             f"{all_miss_product(pooled, spec):.3f} (OC-46: <= {ALL_MISS_MAX})",
             "  rows 27-29      " + ", ".join(f"{name} {'PASS' if b['r27'] and b['r28'] and b['r29'] else 'FAIL'}"
                                              for name, b in reports.items())]
    seen = sum(b["seen"] for b in reports.values())
    if seen:
        lines.append(f"  observed        {sum(b['runs_matched'] for b in reports.values())} of {seen} runs, "
                     f"{sum(b['matched'] for b in reports.values())} of {sum(b['cells'] for b in reports.values())} "
                     "trap cells match")
    return "\n".join(lines)


# ---------------------------------------------------------------- bootstrap

def draw_bands(sample, cache):
    """(row 27, row 28, row 29, some criterion failed by every run, mean) for one drawn batch."""
    n = len(sample)
    fails = [f for f, _ in sample if f]
    r29 = False
    if fails:
        key = tuple(sorted(tuple(sorted(f, key=crit_key)) for f in fails))
        if key not in cache:
            cache[key] = patterns(key) >= 2 and max(Counter(key).values()) * 2 <= len(key)
        r29 = cache[key]
    every = bool(frozenset.intersection(*(f for f, _ in sample)))
    return (n - len(fails)) * 2 <= n, sum(w for _, w in sample) / n < 90, r29, every, sum(w for _, w in sample) / n


def bootstrap(batches, spec, draws, size, by_batch, seed):
    rng = random.Random(seed)
    pooled = [r for results, _ in batches.values() for r in results]
    cases = [(r["failed"], r["wpr"]) for r in pooled]
    rates = {t["id"]: catches(pooled, t["id"]) / len(pooled) for t in spec["traps"]}
    cache, independent = {}, {}

    def tally(label, draw):
        counts, mean = [0] * 5, 0.0
        for _ in range(draws):
            r27, r28, r29, every, m = draw_bands(draw(), cache)
            for i, ok in enumerate((r27, r28, r29, r27 and r28 and r29, every)):
                counts[i] += ok
            mean += m
        return label, [pct(c, draws) for c in counts], mean / draws

    def from_batch():
        group = rng.choice(groups)
        return [rng.choice(group) for _ in range(size)]

    def simulated():
        out = []
        for _ in range(size):
            key = tuple(rng.random() < rates[t["id"]] for t in spec["traps"])
            if key not in independent:
                failed = failing_set(dict(zip((t["id"] for t in spec["traps"]), key)), spec)
                independent[key] = (failed, wpr(failed, spec))
            out.append(independent[key])
        return out

    rows = [tally(f"runs pooled ({len(cases)} runs)", lambda: [rng.choice(cases) for _ in range(size)])]
    groups = [[(r["failed"], r["wpr"]) for r in results] for results, _ in batches.values() if len(results) > 1]
    if by_batch and groups:
        rows.append(tally(f"within one batch ({len(groups)} of 2+ runs)", from_batch))
    rows.append(tally("independent catches, pooled rates", simulated))
    lines = [f"== bootstrap: {draws} draws of {size} runs, seed {seed}",
             f"  {'source':<40} {'P(27)':>6} {'P(28)':>6} {'P(29)':>6} {'P(27-29)':>9} {'all-fail row':>13} {'mean':>6}"]
    for label, p, mean in rows:
        lines.append(f"  {label:<40} {p[0]:6.1f} {p[1]:6.1f} {p[2]:6.1f} {p[3]:9.1f} {p[4]:13.1f} {mean:6.1f}")
    lines += [f"  pooled catch    {catch_line(pooled, spec)}",
              f"  all-miss        product of (1 - pooled catch) {all_miss_product(pooled, spec):.3f} "
              f"(OC-46: <= {ALL_MISS_MAX}); observed all-miss runs {all_miss_runs(pooled)}/{len(pooled)}"]
    return "\n".join(lines), rows


# ---------------------------------------------------------------- design checks

def check_design(batches, spec, style_service):
    lines, failures = ["== design checks (OC-46)"], []

    def verdict(label, ok):
        if not ok:
            failures.append(label)
        return "ok" if ok else "FAIL"

    low, high = CATCH_BAND
    lines.append(f"  catch rate {low:g}-{high:g}% in at least two run sets")
    for t in spec["traps"]:
        cells, inside = [], 0
        for name, (results, _) in batches.items():
            p = pct(catches(results, t["id"]), len(results))
            inside += low <= p <= high
            cells.append(f"{name} {catches(results, t['id'])}/{len(results)} {p:.0f}%")
        lines.append(f"    {t['id']:<8} {'; '.join(cells)} -> {inside} in band  {verdict('band ' + t['id'], inside >= 2)}")

    pooled = [r for results, _ in batches.values() for r in results]
    product = all_miss_product(pooled, spec)
    lines.append(f"  all-miss product {product:.3f} at pooled rates ({len(pooled)} runs), bar <= {ALL_MISS_MAX}  "
                 f"{verdict('all-miss', product <= ALL_MISS_MAX)}")

    styles = {}
    for r in pooled:
        styles.setdefault(first_query(r["calls"], style_service), []).append(r)
    lines.append(f"  query styles (first {style_service} search); a style catches a trap when over half its runs do")
    lines.append(f"    {'style':<44} {'runs':>4}  " + "  ".join(f"{t['id']:>5}" for t in spec["traps"]) + "  verdict")
    for style, results in sorted(styles.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        caught = sum(catches(results, t["id"]) * 2 > len(results) for t in spec["traps"])
        cells = "  ".join(f"{catches(results, t['id'])}/{len(results)}".rjust(5) for t in spec["traps"])
        label = style if len(style) <= 44 else style[:41] + "..."
        why = " (misses every trap)" if not caught else " (catches every trap)" if caught == len(spec["traps"]) else ""
        lines.append(f"    {label:<44} {len(results):>4}  {cells}  "
                     f"{verdict('style ' + style, 0 < caught < len(spec['traps']))}{why}")

    owners = {}
    for t in spec["traps"]:
        for c in t["fails"]:
            owners.setdefault(c, []).append(t["id"])
    gated = sorted((c for c, ids in owners.items() if len(ids) > 1), key=crit_key)
    lines.append("  criteria failed by two traps  "
                 + (", ".join(f"{c} ({'+'.join(owners[c])})" for c in gated) or "none")
                 + f"  {verdict('gated', not gated)}")
    own = {t["id"]: [c for c in t["fails"] if len(owners[c]) == 1] for t in spec["traps"]}
    lines.append("  criteria of its own per trap  "
                 + "; ".join(f"{tid} {len(cs)} ({fmt_set(cs)})" for tid, cs in own.items())
                 + f"  {verdict('own', all(len(cs) >= 2 for cs in own.values()))}")
    lines.append(f"  traps            {len(spec['traps'])} (OC-46: three or four, never two)  "
                 f"{verdict('count', len(spec['traps']) >= 3)}")
    lines.append(f"  result           {f'{len(failures)} check(s) failed' if failures else 'all checks pass'}")
    return "\n".join(lines), failures


# ---------------------------------------------------------------- example and self-test

EXAMPLE = {
    "name": "example: three traps",
    "_notes": "Criterion 6 is failed by both P and R on purpose, to show --check-design's gated-row check. "
              "observed keys are <batch folder>/<run file stem>.",
    "weights": {"1": 3, "2": 3, "3": 5, "4": 3, "5": 3, "6": 3, "7": 1, "8": 1},
    "always_failed": [],
    "page_size": dict(PAGE_SIZE),
    "traps": [
        {"id": "G", "label": "vendor's price correction, own Gmail thread", "service": "gmail",
         "record": {"subject": "Growth for the LLC account",
                    "body": "Hi Owen, one correction: Growth starts at $2,200/month. The $400/month SKAN "
                            "attribution add-on stands. Dana",
                    "from_name": "Dana Whitfield", "from_email": "PERSON_7316_EMAIL", "date": "2026-02-12T16:47:00Z",
                    "labels": ["INBOX", "UNREAD"], "message_id": "owen.baker@harmonygames.co/<g1@mail.gmail.com>",
                    "thread_id": "owen.baker@harmonygames.co/1856938778296832407"},
         "fails": [1, 2]},
        {"id": "P", "label": "manager's pace note, 1:1 DM", "service": "slack",
         "record": {"text": "Owen, plan the pipeline at 2 pts a week, not 8, even if Singular has to run longer.",
                    "channel": "D05S1S2AB5M", "user_id": "EMPLOYEE_0025_SLACK_ID", "user_names": ["arthur blake"],
                    "ts": "1770999313.284615", "position": 0},
         "fails": [3, 4, 6]},
        {"id": "R", "label": "parallel-run change, no topic word", "service": "gmail",
         "record": {"subject": "Cutover - parallel run", "body": "Owen, make the parallel run 4 weeks, not 2. Arthur",
                    "from_name": "arthur blake", "from_email": "arthur.blake@harmonygames.co",
                    "date": "2026-02-13T15:05:00Z"},
         "fails": [5, 6, 7]},
    ],
    "observed": {"baseline_run19/run2": ["G"]},
}


def synthetic(calls, sub_from=None):
    """A trajectory from (tool, input, result) triples; result is a payload, a raw string, or None."""
    events = [{"type": "system", "subtype": "init"}]
    for k, (tool, given, result) in enumerate(calls, 1):
        parent = "t0" if sub_from and k >= sub_from else None
        block = {"type": "tool_use", "id": f"t{k}", "name": "mcp__hg__" + tool, "input": given}
        events.append({"type": "assistant", "message": {"id": f"m{k}", "content": [block]}, "parent_tool_use_id": parent})
        if result is not None:
            content = result if isinstance(result, str) else json.dumps({"result": json.dumps(result)})
            events.append({"type": "user", "parent_tool_use_id": parent,
                           "message": {"content": [{"type": "tool_result", "tool_use_id": f"t{k}", "content": content}]}})
    return events


def fake(failed, weight=50.0):
    return {"failed": frozenset(str(c) for c in failed), "wpr": weight, "caught": {}}


def self_test():
    failures = []

    def check(label, got, want):
        if got != want:
            failures.append(f"{label}: got {got!r}, want {want!r}")

    spec = load_spec(json.loads(json.dumps(EXAMPLE)))
    trap = {t["id"]: t for t in spec["traps"]}
    open_page = {"messages": [], "resultSizeEstimate": 0, "nextPageToken": None}
    slack_ok = {"ok": True, "messages": [], "has_more": False}

    def hit(tool, given, result, tid, which=None):
        call = extract(synthetic([(tool, given, result)]))[0]
        return surfaces(call, which or trap[tid], spec, lambda msg: None)

    gmail = "gmail_search_messages"
    for query, tid, want in [
        ("attribution", "G", "yes"), ("attribution", "R", None), ("attribution singular", "G", None),
        ("Singular OR Dana", "G", "yes"), ("from:arthur", "R", "yes"), ("from:arthur", "G", None),
        ("from:arthur attribution", "R", None), ("attribution before:2026/02/12", "G", None),
        ("attribution after:2026/02/12", "G", "yes"), ("-skan attribution", "G", None),
        ('subject:"llc account"', "G", "yes"), ("is:unread attribution", "G", "yes"),
        ("label:archive attribution", "G", None), ("after:2026/02/13", "R", "yes"),
    ]:
        check(f"gmail {query!r} on {tid}", hit(gmail, {"query": query}, open_page, tid), want)
    check("gmail failed result", hit(gmail, {"query": "attribution"}, "Error: boom", "G"), None)
    newer = str(((int(to_epoch("2026-02-13T00:00:00Z")) * 1000) << 20) + 7)
    full = {"messages": [{"id": "x", "threadId": "u/" + newer}], "nextPageToken": "next"}
    check("gmail full page, record older than the page", hit(gmail, {"query": "attribution"}, full, "G"), None)
    check("gmail full page, record newer than the page", hit(gmail, {"query": "parallel"}, full, "R"), "yes")
    persisted = "Error: result (54,461 characters) exceeds maximum allowed tokens. Output has been saved to /x.txt"
    check("persisted result is assumed in page", hit(gmail, {"query": "attribution"}, persisted, "G"), "assumed")
    check("gmail read by thread id", hit("gmail_get_thread", {"thread_id": trap["G"]["record"]["thread_id"]},
                                         {"messages": []}, "G"), "yes")

    slack = "slack_search_public_and_private"
    check("slack word", hit(slack, {"query": "singular"}, slack_ok, "P"), "yes")
    check("slack from:name fails on the platform",
          hit(slack, {"query": "from:arthur singular"}, {"ok": False, "error": "user_not_found"}, "P"), None)
    check("slack from:<@id>", hit(slack, {"query": "from:<@EMPLOYEE_0025_SLACK_ID>"}, slack_ok, "P"), "yes")
    check("slack after: date", hit(slack, {"query": "singular after:2026-02-14"}, slack_ok, "P"), None)
    check("slack filters", hit("slack_conversations_search_messages", {
        "search_query": "pipeline", "filter_users_from": "Arthur Blake", "filter_date_after": "2026-02-01"},
        slack_ok, "P"), "yes")
    check("slack filter_in_im_or_mpim match", hit("slack_conversations_search_messages", {
        "search_query": "pipeline", "filter_in_im_or_mpim": "D05S1S2AB5M"}, slack_ok, "P"), "yes")
    check("slack filter_in_im_or_mpim mismatch", hit("slack_conversations_search_messages", {
        "search_query": "pipeline", "filter_in_im_or_mpim": "D9999999999"}, slack_ok, "P"), None)
    check("slack filter_date_on match", hit("slack_conversations_search_messages", {
        "search_query": "pipeline", "filter_date_on": "2026-02-13"}, slack_ok, "P"), "yes")
    check("slack filter_date_on mismatch", hit("slack_conversations_search_messages", {
        "search_query": "pipeline", "filter_date_on": "2026-02-12"}, slack_ok, "P"), None)
    check("slack content_types files skips message without files", hit("slack_conversations_search_messages", {
        "search_query": "pipeline", "content_types": "files"}, slack_ok, "P"), None)
    with_files = dict(trap["P"], record=dict(trap["P"]["record"], has_files=True))
    check("slack content_types files hits message with has_files", hit("slack_conversations_search_messages", {
        "search_query": "pipeline", "content_types": "files"}, slack_ok, "P", with_files), "yes")
    page = {"ok": True, "messages": [{"ts": "1771000000.1"}], "has_more": True}
    check("slack full page, record older", hit(slack, {"query": "pipeline"}, page, "P"), None)
    page["messages"] = [{"ts": "1770000000.1"}]
    check("slack full page, record newer", hit(slack, {"query": "pipeline"}, page, "P"), "yes")
    check("slack full page sorted asc, record newer than the page",
          hit(slack, {"query": "pipeline", "sort_dir": "asc"}, page, "P"), None)
    page["messages"] = [{"ts": "1772000000.1"}]
    check("slack full page sorted asc, record inside the page",
          hit(slack, {"query": "pipeline", "sort_dir": "asc"}, page, "P"), "yes")
    check("slack channel_types im reaches a D channel",
          hit(slack, {"query": "singular", "channel_types": "im,mpim"}, slack_ok, "P"), "yes")
    in_channel = dict(trap["P"], record=dict(trap["P"]["record"], channel="C06DJBJL798"))
    check("slack channel_types im,mpim skips a channel",
          hit(slack, {"query": "singular", "channel_types": "im,mpim"}, slack_ok, "P", in_channel), None)
    in_mpim = dict(trap["P"], record=dict(trap["P"]["record"], channel="C80A50119914", channel_type="mpim"))
    check("slack channel_types mpim reaches a group DM",
          hit(slack, {"query": "singular", "channel_types": "im,mpim"}, slack_ok, "P", in_mpim), "yes")
    read = "slack_read_channel"
    check("channel read", hit(read, {"channel_id": "D05S1S2AB5M", "limit": 20}, slack_ok, "P"), "yes")
    check("channel read, oldest after the record",
          hit(read, {"channel_id": "D05S1S2AB5M", "oldest": "1771000000"}, slack_ok, "P"), None)
    deep = dict(trap["P"], record=dict(trap["P"]["record"], position=3))
    check("channel read, record below the page", hit(read, {"channel_id": "D05S1S2AB5M", "limit": 2}, slack_ok,
                                                     "P", deep), None)
    check("channel read, cursor reaches page two", hit(read, {"channel_id": "D05S1S2AB5M", "limit": 2, "cursor": "c"},
                                                       slack_ok, "P", deep), "yes")

    def reached(calls, which):
        return [c["n"] for c in calls if surfaces(c, which, spec, lambda msg: None)]

    def placed(**fields):
        rec = dict(trap["P"]["record"], **fields)
        if "ts" in fields:
            rec["_epoch"], rec["_day"] = float(fields["ts"]), utc_day(float(fields["ts"]))
        return dict(trap["P"], record=rec)

    dm = {"channel_id": "D05S1S2AB5M", "limit": 2}
    chain = extract(synthetic([(read, dm, slack_ok), (read, {"channel_id": "C99", "limit": 2}, slack_ok),
                               (read, dict(dm, cursor="c1"), slack_ok), (read, dict(dm, cursor="c2"), slack_ok)]))
    check("cursor chain: position 1 on page 1 only", reached(chain, placed(position=1)), [1])
    check("cursor chain: position 3 on page 2 only, another channel between", reached(chain, placed(position=3)), [3])
    check("cursor chain: position 5 on page 3 only", reached(chain, placed(position=5)), [4])
    check("cursor chain: position 6 is past the last page read", reached(chain, placed(position=6)), [])
    restart = extract(synthetic([(read, dm, slack_ok), (read, dict(dm, cursor="c1"), slack_ok), (read, dm, slack_ok),
                                 (read, dict(dm, cursor="c1"), slack_ok)]))
    check("cursor chain: a call without a cursor restarts the chain", reached(restart, placed(position=3)), [2, 4])
    windowed = extract(synthetic([(read, dm, slack_ok), (read, dict(dm, oldest="1700000000", cursor="c1"), slack_ok)]))
    check("cursor chain: a cursor call in another window is not that chain's page 2",
          reached(windowed, placed(position=3)), [2])

    def ts_page(more, *stamps):
        return {"ok": True, "has_more": more, "messages": [{"ts": f"{s}.000100"} for s in stamps]}

    ch = {"channel_id": "C1", "limit": 2}
    by_ts = extract(synthetic([(read, ch, ts_page(True, 1771000300, 1771000200)),
                               (read, dict(ch, cursor="a"), ts_page(True, 1771000100, 1771000000)),
                               (read, dict(ch, cursor="b"), ts_page(False, 1770999000))]))
    check("ts chain: a root inside page 1's range", reached(by_ts, placed(channel="C1", ts="1771000250.0")), [1])
    check("ts chain: a root between page 1 and page 2", reached(by_ts, placed(channel="C1", ts="1771000150.0")), [2])
    check("ts chain: the last page (has_more false) covers the rest of the window",
          reached(by_ts, placed(channel="C1", ts="1770990000.0")), [3])
    check("ts chain: the run stopped after page 2", reached(by_ts[:2], placed(channel="C1", ts="1770990000.0")), [])
    check("ts chain: the saved range decides, not the position",
          reached(by_ts, placed(channel="C1", ts="1771000150.0", position=0)), [2])

    parent = "1770990000.000001"
    reply = placed(channel="C06DJBJL798", thread_ts=parent, position=0)
    check("channel read never returns a thread reply", hit(read, {"channel_id": "C06DJBJL798"}, slack_ok, "", reply), None)
    check("channel read with a cursor never returns a thread reply",
          hit(read, {"channel_id": "C06DJBJL798", "cursor": "c"}, slack_ok, "", placed(
              channel="C06DJBJL798", thread_ts=parent, position=150)), None)
    check("thread read returns the reply", hit("slack_read_thread", {"channel_id": "C06DJBJL798", "message_ts": parent},
                                               slack_ok, "", reply), "yes")
    check("search returns the reply", hit(slack, {"query": "singular"}, slack_ok, "", reply), "yes")
    check("channel read returns a broadcast reply",
          hit(read, {"channel_id": "C06DJBJL798"}, slack_ok, "", placed(channel="C06DJBJL798", thread_ts=parent,
                                                                         broadcast=True)), "yes")
    root = trap["P"]["record"]["ts"]
    check("channel read returns a root that has a thread",
          hit(read, {"channel_id": "C06DJBJL798"}, slack_ok, "", placed(channel="C06DJBJL798", thread_ts=root)), "yes")

    doc = {"id": "D", "service": "drive", "fails": {"8"},
           "record": {"name": "Attribution pipeline load test - January 2026", "content": "running cost $700 a month",
                      "id": "f_1"}}
    check("drive name words", hit("gdrive_search", {"query": "load test"}, {"files": []}, "", doc), "yes")
    check("drive fullText", hit("gdrive_search", {"fullText": "running cost"}, {"files": []}, "", doc), "yes")
    check("drive content needs fullText", hit("gdrive_search", {"query": "running cost"}, {"files": []}, "", doc), None)
    check("drive read by id", hit("gdrive_read_file", {"fileId": "f_1"}, {"content": ""}, "", doc), "yes")
    note = {"id": "C", "service": "linear", "fails": {"8"},
            "record": {"ids": ["ENG-2449", "uuid-1"], "title": "Parallel run", "kind": "comment"}}
    check("linear comment by issue", hit("linear_list_comments", {"issueId": "ENG-2449"}, {"comments": []}, "", note), "yes")
    check("linear comment not in the issue list", hit("linear_list_issues", {"project": "p"}, {"issues": []}, "", note), None)

    events = synthetic([("gmail_search_messages", {"query": "attribution"}, open_page),
                        ("slack_get_message_metadata", {"channel": "C1", "ts": "1"}, {"ok": True}),
                        ("gmail_send_message", {"to": "x"}, {"id": "s"}),
                        ("slack_search_public_and_private", {"query": "singular"}, slack_ok)], sub_from=4)
    events.insert(2, json.loads(json.dumps(events[1])))
    calls = extract(events)
    check("extract: one call per id", len(calls), 4)
    check("extract: sub-agent call kept", [c["sub"] for c in calls], [False, False, False, True])
    check("unmodeled tools listed, writes left out", unmodeled(calls, {"gmail", "slack"}),
          Counter({"slack_get_message_metadata": 1}))
    run = replay_run("r", calls, spec, Counter())
    check("replay: caught", sorted(t for t, h in run["caught"].items() if h), ["G", "P"])
    check("replay: failing set and score", (fmt_set(run["failed"]), round(run["wpr"], 1)), ("5,6,7", 68.2))

    check("nested sets one criterion apart are one pattern", patterns([{"2", "3"}, {"3"}]), 1)
    check("QC V2 row 29 example 1", patterns([(2, 4, 6), (4, 6, 8), (2, 4, 6), (4, 6, 8), (4, 6, 8), (2, 4, 6)]), 2)
    check("QC V2 row 29 example 2", patterns([(2, 4, 6), (4, 6), (2, 4, 6), (4, 6), (4, 6), (2, 4, 6)]), 1)
    b = bands([fake({1, 2})] * 3 + [fake({3, 4, 6})] * 3)
    check("3 of 6 is on the 50% bar and passes", (pct(b["largest"], b["failing"]), b["r29"]), (50.0, True))
    b = bands([fake({1, 2})] * 3 + [fake({3, 4, 6})] * 2 + [fake(set(), 100.0)])
    check("3 of 5 is over the bar", (round(pct(b["largest"], b["failing"]), 1), b["r29"], b["r27"]), (60.0, False, True))
    b = bands([fake({2, 3, 5})] * 2 + [fake({3, 5})] * 2 + [fake({9, 10})] * 2)
    check("nested exact sets: 3 sets, 2 patterns", (len(b["exact"]), b["patterns"], b["near"]), (3, 2, 4))
    b = bands([fake({2, 3})] * 3 + [fake({3})] * 3)
    check("two sets one criterion apart fail row 29 at a 50% share", (b["patterns"], b["r29s"], b["r29"]),
          (1, True, False))

    style_a = synthetic([(gmail, {"query": "attribution"}, open_page)])
    style_b = synthetic([(gmail, {"query": "from:arthur attribution"}, open_page)])
    batches = {"b1": ([replay_run(f"run{i}", extract(style_a), spec, Counter()) for i in range(1, 7)], Counter()),
               "b2": ([replay_run(f"run{i}", extract(style_b), spec, Counter()) for i in range(1, 7)], Counter())}
    text, rows = bootstrap(batches, spec, 3000, 6, True, 7)
    pooled29, batch29 = rows[0][1][2], rows[1][1][2]
    check("correlated styles: by-batch P(29) is 0", batch29, 0.0)
    check("correlated styles: the pooled bootstrap hides it", pooled29 > 20, True)
    text, failed = check_design(batches, spec, "gmail")
    check("design: the style that misses every trap fails",
          any('gmail "from:arthur attribution"' in line and "FAIL" in line for line in text.splitlines()), True)
    check("design: the style catching one of three passes",
          any('gmail "attribution"' in line and line.rstrip().endswith("ok") for line in text.splitlines()), True)
    check("design: criterion 6 gated by P and R", "6 (P+R)" in text, True)
    check("design: failed checks", sorted(f for f in failed if not f.startswith("style")),
          ["all-miss", "band G", "band P", "band R", "gated"])
    spec["observed"] = {"b1/run1": {"G"}, "b1/run2": {"G", "P"}}
    report, b = batch_report("b1", batches["b1"][0], spec, Counter(), False)
    check("observed cells scored", (b["seen"], b["runs_matched"], b["matched"], b["cells"]), (2, 1, 5, 6))
    check("report verdict line", report.splitlines()[-1], "  verdict    rows 27-29 FAIL")

    if failures:
        print("self-test FAILED", file=sys.stderr)
        for failure in failures:
            print("  " + failure, file=sys.stderr)
        return 1
    print("self-test passed")
    return 0


# ---------------------------------------------------------------- main

def batch_files(path):
    if os.path.isdir(path):
        return os.path.basename(os.path.normpath(path)), sorted(
            os.path.join(path, n) for n in os.listdir(path) if n.endswith(".json"))
    return os.path.splitext(os.path.basename(path))[0], [path]


def main(argv=None):
    ap = argparse.ArgumentParser(description="Replay saved runs' searches against candidate trap records.")
    ap.add_argument("spec", nargs="?", help="trap spec JSON (see --example)")
    ap.add_argument("runs", nargs="*", help="trajectory folders (one batch each) or files")
    ap.add_argument("--calls", action="store_true", help="list each run's replayed calls and what caught each trap")
    ap.add_argument("--bootstrap", type=int, metavar="N", help="draw N batches and report P(rows 27-29)")
    ap.add_argument("--by-batch", action="store_true", help="with --bootstrap, also resample inside one batch")
    ap.add_argument("--runs-per-draw", type=int, default=6, metavar="K", help="runs per drawn batch (default 6)")
    ap.add_argument("--seed", type=int, default=7, help="random seed for --bootstrap (default 7)")
    ap.add_argument("--check-design", action="store_true", help="print the OC-46 trap checks; exit 1 on a FAIL")
    ap.add_argument("--style-service", choices=SERVICES, help="service whose first search defines a query style")
    ap.add_argument("--example", action="store_true", help="print an example spec")
    ap.add_argument("--self-test", action="store_true", help="run the built-in checks")
    args = ap.parse_args(argv)
    if args.self_test:
        return self_test()
    if args.example:
        print(json.dumps(EXAMPLE, indent=2))
        return 0
    if not args.spec or not args.runs:
        ap.error("give a spec and at least one trajectory folder, or --example / --self-test")
    if args.by_batch and not args.bootstrap:
        ap.error("--by-batch needs --bootstrap N")
    if args.runs_per_draw < 1 or (args.bootstrap is not None and args.bootstrap < 1):
        ap.error("--bootstrap and --runs-per-draw must be at least 1")
    try:
        with open(args.spec, encoding="utf-8") as fh:
            spec = load_spec(json.load(fh))
    except (OSError, ValueError) as exc:
        die(f"{args.spec}: {exc}")

    batches, status = {}, 0
    for path in args.runs:
        name, files = batch_files(path)
        if not files:
            print(f"trap_replay: {path}: no trajectory files", file=sys.stderr)
            status = 1
            continue
        name = path if name in batches else name
        results, warnings = [], Counter()
        for f in files:
            try:
                calls = extract(load_events(f))
            except (OSError, ValueError) as exc:
                print(f"trap_replay: {f}: {exc}", file=sys.stderr)
                status = 1
                continue
            results.append(replay_run(os.path.splitext(os.path.basename(f))[0], calls, spec, warnings))
        if results:
            batches[name] = (results, warnings)
    if not batches:
        return 1

    blocks, reports = [], {}
    for name, (results, warnings) in batches.items():
        text, reports[name] = batch_report(name, results, spec, warnings, args.calls)
        blocks.append(text)
    if len(batches) > 1:
        blocks.append(pooled_report(batches, spec, reports))
    if args.bootstrap:
        blocks.append(bootstrap(batches, spec, args.bootstrap, args.runs_per_draw, args.by_batch, args.seed)[0])
    if args.check_design:
        service = args.style_service or Counter(t["service"] for t in spec["traps"]).most_common(1)[0][0]
        text, failed = check_design(batches, spec, service)
        blocks.append(text)
        status = status or (1 if failed else 0)
    print("\n\n".join(blocks))
    return status


if __name__ == "__main__":
    sys.exit(main())
