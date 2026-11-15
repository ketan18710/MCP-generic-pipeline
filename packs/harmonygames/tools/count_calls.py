"""count_calls: count tool calls in agent trajectory files (Claude Code stream-JSON).

    python3 tools/count_calls.py task/v8/runs/*.json             one report per file, then a totals line
    python3 tools/count_calls.py task/v8/runs                    same; a directory means its *.json files
    python3 tools/count_calls.py run1.json --top 5               only the five most-called tools
    python3 tools/count_calls.py task/v8/runs --tier long        also place the net counts in a tier band
    python3 tools/count_calls.py task/v8/runs/*.json --json      machine-readable output
    python3 tools/count_calls.py --self-test                     check the counts on a built-in trajectory

A trajectory is a JSON list of events (JSON lines also work), each with type system, assistant, user or
result. The counting rules:

A tool call is a tool_use block in an assistant event's message.content, counted once per id; the same
block seen again in a later event is not counted twice. It is an MCP call when its name starts with mcp__.
It is inside a sub-agent when its event's parent_tool_use_id is not null. Spawns are calls named Agent or
Task. Per-tool counts use the short name, the part after the last __, so one tool on two MCP servers is
counted together. Models are counted once per assistant message id, since one API message can span
several events.

Blocked, errored, repeated and net calls. QC V2 row 14 says blocked and repeated calls don't count toward
the tier, so the tier is compared on the net count (OC-06); a plain error is not excluded.
A call is blocked when the first text of its first tool_result (matched by tool_use_id), stripped of
whitespace, starts with Permission denied, Blocked, Access denied or Forbidden, in any case. A call is
errored (a diagnostic only) when it is not blocked and its result has is_error true or starts with Error:
or <tool_use_error>. A result that overflowed the token limit and was saved to a file is errored, not
blocked. A call with no result is neither; it is counted as no_result. A call is repeated when an earlier
call in the same file had the same full tool name and the same input (json.dumps with sort_keys) and that
earlier call was neither blocked nor errored. Main-agent and sub-agent calls are compared together, since
one file is one rollout. A retry after a failure is recovery, not repetition. net_all and net_mcp count the
calls that are neither blocked nor repeated; a call that is both is excluded once. Round 3 (R3B-02)
changed the net from "neither errored nor repeated" to this.

--tier normal|long says whether the net all and net MCP counts sit under, inside or over the band: Normal
50-100, Long-Horizon 100 and up. Under the band is Wrong Horizon (a Fail); over Normal is Borderline
Horizon (a non-fail 3). Several files also get the average net counts per file, and --tier checks that
average, since QC V2 row 14 grades the six-rollout average when no run scored 100% (when one did, read
that run's own line).

read_channel is the short name slack_read_channel. A call counts as using a cursor when input.cursor is
non-empty. Thread reads are slack_read_thread, slack_conversations_replies and any other tool whose short
name contains thread or replies.

Thread replies come from tool_result blocks in user events, once per tool_use_id. Their content is a
string or a list of {type: text, text} blocks. Each text is parsed as JSON, unwrapping a JSON-encoded
string and a result field that is itself a JSON string. Any object with both ts and thread_ts, where the
two differ, is a reply. A reply counts each time a result returns it, split into slack_read_channel (by
subtype, e.g. thread_broadcast) and other tools (by tool). Text that does not parse is skipped; MCP results
with no parseable text are counted as skipped so the gap is visible.

Lower bounds. A Workflow call runs its sub-agents outside the export: their calls never appear in the file
(L1_003 D12: 24 calls in the file, agentCount 66). A file is a LOWER BOUND, on the all and the MCP counts
alike, when it has a Workflow call that no event names as its parent_tool_use_id and that fanned out: the
TaskOutput result for its task id reports agentCount above 0, or, with no agentCount, its script calls
agent() or was run from a saved scriptPath. Every count for that file, and every total or average it
enters, is a floor.

Wasted calls (a diagnostic; the net count is unchanged): a Bash call whose result says "command not
found" (no jq in the agent container, D9), a peer_list call that returned an empty list, and a Workflow
that ran no agents.

--json prints {"files": [...]}, plus "totals" when several files are given; with --tier each gets a "tier"
entry. Each file carries "lower_bound" (the reasons, empty when the count is exact) and "wasted". --top
applies to both outputs. Exit code 1 when a file cannot be read or the self-test fails.
Standard library only; Python 3.9.
"""
import argparse
import glob
import json
import os
import re
import sys
from collections import Counter

SPAWN_TOOLS = {"Agent", "Task"}
READ_CHANNEL = "slack_read_channel"
THREAD_TOOLS = {"slack_read_thread", "slack_conversations_replies"}
MAX_DECODE_DEPTH = 5
BLOCKED_PREFIXES = ("permission denied", "blocked", "access denied", "forbidden")
ERROR_PREFIXES = ("error:", "<tool_use_error>")
TOOL_USE_KEYS = ("all", "mcp", "sub_agent", "spawns", "blocked", "errored", "repeated", "no_result",
                 "net_all", "net_mcp")
TIERS = {"normal": ("Normal", 50, 100), "long": ("Long-Horizon", 100, None)}
WORKFLOW, TASK_OUTPUT, PEER_LIST = "Workflow", "TaskOutput", "peer_list"
AGENT_CALL = re.compile(r"\bagent\s*\(")
AGENT_COUNT = re.compile(r'"agentCount"\s*:\s*(\d+)')
TASK_ID = re.compile(r"Task ID:\s*(\S+)")
NOT_FOUND = re.compile(r"(\S+): command not found")


def short_name(name):
    return name.rsplit("__", 1)[-1]


def is_thread_read(short):
    return short in THREAD_TOOLS or "thread" in short or "replies" in short


def ranked(counter):
    return dict(sorted(counter.items(), key=lambda kv: (-kv[1], kv[0])))


def limited(tools, top):
    return tools if top is None else dict(list(tools.items())[:top])


def parse_events(text):
    try:
        data = json.loads(text)
    except ValueError:
        events = []
        for number, line in enumerate(text.splitlines(), 1):
            if line.strip():
                try:
                    events.append(json.loads(line))
                except ValueError:
                    raise ValueError(f"not a JSON list and line {number} is not JSON") from None
        return events
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        return [data]
    raise ValueError("expected a JSON list of events")


def load_events(path):
    with open(path, encoding="utf-8") as fh:
        return parse_events(fh.read())


def result_texts(content):
    if isinstance(content, str):
        return [content]
    if isinstance(content, dict):
        content = [content]
    if not isinstance(content, list):
        return []
    texts = []
    for block in content:
        if isinstance(block, str):
            texts.append(block)
        elif isinstance(block, dict) and isinstance(block.get("text"), str):
            texts.append(block["text"])
    return texts


def is_blocked(block):
    """True when a tool_result block's first text starts with a blocked prefix (a denied call)."""
    texts = result_texts(block.get("content"))
    return bool(texts) and texts[0].strip().lower().startswith(BLOCKED_PREFIXES)


def is_errored(block):
    """True when a tool_result block that is not blocked has is_error true or starts with an error prefix."""
    if is_blocked(block):
        return False
    if block.get("is_error") is True:
        return True
    texts = result_texts(block.get("content"))
    return bool(texts) and texts[0].strip().lower().startswith(ERROR_PREFIXES)


def repeated_calls(uses, failed):
    """Ids of calls whose name and input match an earlier call in the file that did not fail."""
    repeated, succeeded = set(), set()
    for use_id, use in uses.items():
        key = (use["name"], use["key"])
        if key in succeeded:
            repeated.add(use_id)
        if use_id not in failed:
            succeeded.add(key)
    return repeated


def decode(text, depth=0):
    """The JSON value of text with string layers and a string result field unwrapped; None if it does not parse."""
    if depth > MAX_DECODE_DEPTH:
        return None
    try:
        value = json.loads(text)
    except (ValueError, RecursionError):
        return None
    if isinstance(value, str):
        return decode(value, depth + 1)
    if isinstance(value, dict) and isinstance(value.get("result"), str):
        inner = decode(value["result"], depth + 1)
        if inner is not None:
            value = dict(value, result=inner)
    return value


def dicts(value):
    stack = [value]
    while stack:
        item = stack.pop()
        if isinstance(item, dict):
            yield item
            stack.extend(item.values())
        elif isinstance(item, list):
            stack.extend(item)


def is_reply(message):
    ts, thread_ts = message.get("ts"), message.get("thread_ts")
    if ts in (None, "") or thread_ts in (None, ""):
        return False
    return str(ts) != str(thread_ts)


def hidden_fan_out(uses, texts, parents):
    """Reasons the file's counts are a floor, one per Workflow whose agents ran outside the export,
    and the ids of Workflows that ran no agents."""
    agents_by_task = {}
    for use_id, use in uses.items():
        if short_name(use["name"]) == TASK_OUTPUT:
            found = AGENT_COUNT.search(texts.get(use_id, ""))
            if found:
                agents_by_task[str(use["input"].get("task_id"))] = int(found.group(1))
    reasons, idle = [], []
    for use_id, use in uses.items():
        if short_name(use["name"]) != WORKFLOW or use_id in parents:
            continue
        task = TASK_ID.search(texts.get(use_id, ""))
        agents = agents_by_task.get(task.group(1)) if task else None
        script = str(use["input"].get("script") or "")
        if agents:
            reasons.append(f"Workflow {use_id} ran {agents} agents (TaskOutput agentCount); their calls are not in the export")
        elif agents is None and AGENT_CALL.search(script):
            reasons.append(f"Workflow {use_id} script calls agent(); no agentCount, and the agents' calls are not in the export")
        elif agents is None and not script and use["input"].get("scriptPath"):
            reasons.append(f"Workflow {use_id} ran a saved script; no agentCount, and its calls are not in the export")
        else:
            idle.append(use_id)
    return reasons, idle


def wasted_calls(uses, texts, idle_workflows):
    wasted = Counter()
    for use_id, use in uses.items():
        short, text = short_name(use["name"]), texts.get(use_id, "")
        missing = NOT_FOUND.search(text) if short == "Bash" else None
        if missing:
            wasted[f"Bash {missing.group(1).rsplit('/', 1)[-1]}: command not found"] += 1
        elif short == PEER_LIST and decode(text) in ([], {"result": []}):
            wasted["empty peer_list"] += 1
    wasted["Workflow that ran no agents"] += len(idle_workflows)
    by_kind = ranked(+wasted)
    return {"total": sum(by_kind.values()), "by_kind": by_kind}


def count(events, label=""):
    uses = {}
    models = Counter()
    seen_messages = set()
    parents = {e.get("parent_tool_use_id") for e in events if isinstance(e, dict)} - {None}
    for i, event in enumerate(events):
        if not isinstance(event, dict) or event.get("type") != "assistant":
            continue
        message = event.get("message")
        if not isinstance(message, dict):
            continue
        message_id = message.get("id") or ("event", i)
        if message_id not in seen_messages:
            seen_messages.add(message_id)
            if message.get("model"):
                models[str(message["model"])] += 1
        content = message.get("content")
        if not isinstance(content, list):
            continue
        for j, block in enumerate(content):
            if not isinstance(block, dict) or block.get("type") != "tool_use":
                continue
            use_id = block.get("id") or ("event", i, j)
            if use_id in uses:
                continue
            tool_input = block.get("input")
            uses[use_id] = {
                "name": str(block.get("name") or ""),
                "input": tool_input if isinstance(tool_input, dict) else {},
                "key": json.dumps(tool_input, sort_keys=True),
                "sub": event.get("parent_tool_use_id") is not None,
            }

    tools = Counter(short_name(u["name"]) for u in uses.values())
    reads = [u for u in uses.values() if short_name(u["name"]) == READ_CHANNEL]
    per_channel = Counter(str(u["input"]["channel_id"]) for u in reads if u["input"].get("channel_id"))
    busiest = per_channel.most_common(1)
    thread_reads = Counter(s for s in (short_name(u["name"]) for u in uses.values()) if is_thread_read(s))

    channel_replies = Counter()
    other_replies = Counter()
    unparsed = 0
    answered = set()
    errored = set()
    blocked = set()
    kept_texts = {}
    for event in events:
        if not isinstance(event, dict) or event.get("type") != "user":
            continue
        message = event.get("message")
        content = message.get("content") if isinstance(message, dict) else None
        if not isinstance(content, list):
            continue
        for block in content:
            if not isinstance(block, dict) or block.get("type") != "tool_result":
                continue
            use_id = block.get("tool_use_id")
            if use_id is None or use_id in answered:
                continue
            answered.add(use_id)
            if use_id in uses and is_blocked(block):
                blocked.add(use_id)
            elif use_id in uses and is_errored(block):
                errored.add(use_id)
            name = uses.get(use_id, {}).get("name", "")
            short = short_name(name) or "(unknown tool)"
            texts = result_texts(block.get("content"))
            if short in (WORKFLOW, TASK_OUTPUT, PEER_LIST, "Bash"):
                kept_texts[use_id] = "\n".join(texts)
            values = [v for v in (decode(t) for t in texts) if v is not None]
            if texts and not values and name.startswith("mcp__"):
                unparsed += 1
            for value in values:
                for item in dicts(value):
                    if not is_reply(item):
                        continue
                    if short == READ_CHANNEL:
                        channel_replies[str(item.get("subtype") or "none")] += 1
                    else:
                        other_replies[short] += 1

    repeated = repeated_calls(uses, errored | blocked)
    kept = [u for use_id, u in uses.items() if use_id not in blocked and use_id not in repeated]
    lower_bound, idle_workflows = hidden_fan_out(uses, kept_texts, parents)
    return {
        "file": label,
        "tool_use": {
            "all": len(uses),
            "mcp": sum(u["name"].startswith("mcp__") for u in uses.values()),
            "sub_agent": sum(u["sub"] for u in uses.values()),
            "spawns": sum(u["name"] in SPAWN_TOOLS for u in uses.values()),
            "blocked": len(blocked),
            "errored": len(errored),
            "repeated": len(repeated),
            "no_result": sum(use_id not in answered for use_id in uses),
            "net_all": len(kept),
            "net_mcp": sum(u["name"].startswith("mcp__") for u in kept),
        },
        "models": ranked(models),
        "tools": ranked(tools),
        "read_channel": {
            "calls": len(reads),
            "with_cursor": sum(bool(u["input"].get("cursor")) for u in reads),
            "channels": len(per_channel),
            "max_on_one_channel": busiest[0][1] if busiest else 0,
            "busiest_channel": busiest[0][0] if busiest else None,
        },
        "thread_reads": {"total": sum(thread_reads.values()), "by_tool": ranked(thread_reads)},
        "thread_replies": {
            "read_channel": {"total": sum(channel_replies.values()), "by_subtype": ranked(channel_replies)},
            "other": {"total": sum(other_replies.values()), "by_tool": ranked(other_replies)},
        },
        "unparsed_mcp_results": unparsed,
        "lower_bound": lower_bound,
        "wasted": wasted_calls(uses, kept_texts, idle_workflows),
    }


def totals(results):
    def summed(get):
        total = Counter()
        for r in results:
            total.update(get(r))
        return ranked(total)

    tool_use = {key: sum(r["tool_use"][key] for r in results) for key in TOOL_USE_KEYS}
    files = max(len(results), 1)
    thread_reads = summed(lambda r: r["thread_reads"]["by_tool"])
    by_subtype = summed(lambda r: r["thread_replies"]["read_channel"]["by_subtype"])
    by_tool = summed(lambda r: r["thread_replies"]["other"]["by_tool"])
    wasted = summed(lambda r: r["wasted"]["by_kind"])
    return {
        "files": len(results),
        "tool_use": tool_use,
        "net_average": {"all": round(tool_use["net_all"] / files, 1), "mcp": round(tool_use["net_mcp"] / files, 1)},
        "models": summed(lambda r: r["models"]),
        "tools": summed(lambda r: r["tools"]),
        "read_channel": {
            "calls": sum(r["read_channel"]["calls"] for r in results),
            "with_cursor": sum(r["read_channel"]["with_cursor"] for r in results),
        },
        "thread_reads": {"total": sum(thread_reads.values()), "by_tool": thread_reads},
        "thread_replies": {
            "read_channel": {"total": sum(by_subtype.values()), "by_subtype": by_subtype},
            "other": {"total": sum(by_tool.values()), "by_tool": by_tool},
        },
        "unparsed_mcp_results": sum(r["unparsed_mcp_results"] for r in results),
        "lower_bound": [f"{r['file']}: {reason}" for r in results for reason in r["lower_bound"]],
        "wasted": {"total": sum(wasted.values()), "by_kind": wasted},
    }


def listing(counts):
    return ", ".join(f"{name} {n}" for name, n in counts.items())


def tier_check(net_all, net_mcp, tier):
    """Where the net all and net MCP counts sit against the tier band."""
    name, low, high = TIERS[tier]

    def verdict(n):
        if n < low:
            return "under (Wrong Horizon)"
        if high is not None and n > high:
            return "over (Borderline Horizon)"
        return "inside"

    band = f"{name} {low}-{high}" if high else f"{name} {low}+"
    return {"band": band, "net_all": verdict(net_all), "net_mcp": verdict(net_mcp)}


def floor(n, lower):
    return f"{n} (LOWER BOUND)" if lower else f"{n}"


def tier_text(net_all, net_mcp, tier, lower=False):
    check = tier_check(net_all, net_mcp, tier)
    return (f"{check['band']}: net all {floor(net_all, lower)} {check['net_all']}, "
            f"net MCP {floor(net_mcp, lower)} {check['net_mcp']}")


def render(stats, top=None, tier=None):
    use, reads = stats["tool_use"], stats["read_channel"]
    replies, lower, wasted = stats["thread_replies"], bool(stats["lower_bound"]), stats["wasted"]
    excluded = use["all"] - use["net_all"]
    lines = [
        f"== {stats['file']}",
        f"  tool_use       all {floor(use['all'], lower)}, MCP {floor(use['mcp'], lower)}, "
        f"in sub-agents {use['sub_agent']}, Agent/Task spawns {use['spawns']}",
        f"  net (tier)     all {floor(use['net_all'], lower)}, MCP {floor(use['net_mcp'], lower)}; excluded {excluded}: "
        f"blocked {use['blocked']}, repeated {use['repeated']}, both {use['blocked'] + use['repeated'] - excluded} "
        f"(kept, as diagnostics: errored {use['errored']}, no result {use['no_result']})",
    ]
    lines += [f"  LOWER BOUND    {reason}" for reason in stats["lower_bound"]]
    if tier:
        lines.append("  tier           " + tier_text(use["net_all"], use["net_mcp"], tier, lower))
    lines.append(f"  wasted         {wasted['total']}" + (f" ({listing(wasted['by_kind'])}; net unchanged)"
                                                         if wasted["total"] else ""))
    lines += [
        "  models         " + (", ".join(f"{m} ({n})" for m, n in stats["models"].items()) or "none"),
        "  tools",
    ]
    shown = limited(stats["tools"], top)
    lines += [f"    {n:>5}  {name}" for name, n in shown.items()]
    if len(shown) < len(stats["tools"]):
        lines.append(f"           ({len(stats['tools']) - len(shown)} more tools)")
    line = f"  read_channel   {reads['calls']} calls, {reads['with_cursor']} with cursor, {reads['channels']} channels"
    if reads["busiest_channel"]:
        line += f", max {reads['max_on_one_channel']} reads on {reads['busiest_channel']}"
    lines.append(line)
    line = f"  thread reads   {stats['thread_reads']['total']}"
    if stats["thread_reads"]["total"]:
        line += f" ({listing(stats['thread_reads']['by_tool'])})"
    lines.append(line)
    lines.append("  thread replies returned")
    split = replies["read_channel"]["by_subtype"]
    lines.append(f"    {replies['read_channel']['total']:>5}  by slack_read_channel"
                 + (f" (subtype {listing(split)})" if split else ""))
    split = replies["other"]["by_tool"]
    lines.append(f"    {replies['other']['total']:>5}  by other tools" + (f" ({listing(split)})" if split else ""))
    lines.append(f"  skipped        {stats['unparsed_mcp_results']} MCP results with no parseable JSON")
    return "\n".join(lines)


def render_totals(total, tier=None):
    use, replies, average = total["tool_use"], total["thread_replies"], total["net_average"]
    lower = bool(total["lower_bound"])
    head = f"== average of {total['files']} files"
    return "\n".join([
        f"== totals, {total['files']} files: all {floor(use['all'], lower)}, MCP {floor(use['mcp'], lower)}, "
        f"in sub-agents {use['sub_agent']}, spawns {use['spawns']}; net all {floor(use['net_all'], lower)}, "
        f"MCP {floor(use['net_mcp'], lower)} (blocked {use['blocked']}, "
        f"repeated {use['repeated']}; kept: errored {use['errored']}, no result {use['no_result']}); "
        f"read_channel {total['read_channel']['calls']} "
        f"calls, {total['read_channel']['with_cursor']} with cursor; thread reads {total['thread_reads']['total']}; "
        f"thread replies {replies['read_channel']['total']} by read_channel, {replies['other']['total']} by other tools; "
        f"skipped {total['unparsed_mcp_results']}; wasted {total['wasted']['total']}",
        *[f"  LOWER BOUND    {reason}" for reason in total["lower_bound"]],
        f"{head}, {tier_text(average['all'], average['mcp'], tier, lower)}" if tier
        else f"{head}: net all {floor(average['all'], lower)}, net MCP {floor(average['mcp'], lower)}",
    ])


def as_json(results, top=None, tier=None):
    def trimmed(stats, net_all, net_mcp):
        out = dict(stats, tools=limited(stats["tools"], top))
        if tier:
            out["tier"] = tier_check(net_all, net_mcp, tier)
        return out

    out = {"files": [trimmed(r, r["tool_use"]["net_all"], r["tool_use"]["net_mcp"]) for r in results]}
    if len(results) > 1:
        total = totals(results)
        out["totals"] = trimmed(total, total["net_average"]["all"], total["net_average"]["mcp"])
    return json.dumps(out, indent=2)


def expand(paths):
    """Files to count. A directory of runs in the saved layout (run_*/trajectory*.json, AGENTS.md section 11) means
    those trajectories, not the matrix, gate JSON or _zip copies beside them; any other directory means its *.json files."""
    files = []
    for path in paths:
        if os.path.isdir(path):
            runs = sorted(glob.glob(os.path.join(path, "run_*", "trajectory*.json")))
            files += runs or [os.path.join(path, n) for n in sorted(os.listdir(path)) if n.endswith(".json")]
        else:
            files.append(path)
    return files


def synthetic_trajectory():
    def wrapped(payload):
        return json.dumps({"result": json.dumps(payload)})

    def call(use_id, name, tool_input):
        return {"type": "tool_use", "id": use_id, "name": name, "input": tool_input}

    def assistant(message_id, model, blocks, parent=None):
        message = {"id": message_id, "model": model, "role": "assistant", "content": blocks}
        return {"type": "assistant", "message": message, "parent_tool_use_id": parent}

    def result(use_id, content, parent=None, error=None):
        block = {"type": "tool_result", "tool_use_id": use_id, "content": content}
        if error is not None:
            block["is_error"] = error
        return {"type": "user", "message": {"role": "user", "content": [block]}, "parent_tool_use_id": parent}

    read = "mcp__srv__slack_read_channel"
    page = {"ok": True, "messages": [
        {"ts": "1.0", "thread_ts": "1.0", "text": "thread root"},
        {"ts": "2.0", "thread_ts": "1.0", "subtype": "thread_broadcast", "text": "reply also sent to channel"},
        {"ts": "3.0", "text": "plain message"},
    ]}
    replies = {"messages": [{"ts": "1.0", "thread_ts": "1.0"}, {"ts": "4.0", "thread_ts": "1.0"},
                            {"thread_ts": "1.0", "reply_count": 1}]}
    return [
        {"type": "system", "subtype": "init"},
        assistant("m1", "main-model", [{"type": "text", "text": "Reading the channel."}]),
        assistant("m1", "main-model", [call("t1", read, {"channel_id": "C1"})]),
        assistant("m1", "main-model", [call("t1", read, {"channel_id": "C1"})]),
        result("t1", wrapped(page)),
        result("t1", wrapped(page)),
        assistant("m2", "main-model", [call("t2", read, {"channel_id": "C1", "cursor": "abc"}),
                                       call("t3", read, {"channel_id": "C2", "cursor": ""})]),
        result("t2", [{"type": "text", "text": wrapped({"ok": True, "messages": []})}]),
        result("t3", "Error: result exceeds maximum allowed tokens"),
        assistant("m3", "main-model", [call("t4", "Agent", {"prompt": "read the thread"}),
                                       call("t5", "Task", {"prompt": "check"})]),
        assistant("s1", "sub-model", [call("t6", "mcp__srv__slack_conversations_replies",
                                           {"channel_id": "C1", "ts": "1.0"})], parent="t4"),
        result("t6", json.dumps(json.dumps(replies)), parent="t4"),
        assistant("s2", "sub-model", [call("t7", "mcp__srv__slack_read_thread",
                                           {"channel_id": "C2", "ts": "9.0"})], parent="t4"),
        assistant("s3", "sub-model", [call("t12", read, {"channel_id": "C1"})], parent="t4"),
        result("t12", wrapped({"ok": True, "messages": []}), parent="t4"),
        result("t4", [{"type": "text", "text": "Sub-agent summary, not JSON."}]),
        assistant("m4", "main-model", [call("t8", "Bash", {"command": "ls"}),
                                       call("t9", "mcp__other__gmail_get_thread", {"id": "x"})]),
        result("t8", "notes.txt"),
        assistant("m5", "main-model", [call("t10", "Read", {"file_path": "missing.txt"})]),
        result("t10", "File does not exist.", error=True),
        assistant("m6", "main-model", [call("t11", "Read", {"file_path": "missing.txt"})]),
        result("t11", "Error handling is covered in notes.txt", error=False),
        assistant("m7", "main-model", [call("t13", "Bash", {"command": "ls"}),
                                       call("t14", "mcp__srv__slack_search_public", {"query": "x"})]),
        result("t13", "  blocked by PreToolUse hook"),
        result("t14", [{"type": "text", "text": "\n<TOOL_USE_ERROR>Invalid query</TOOL_USE_ERROR>"}]),
        result("t8", "Error: a later result for t8 is ignored", error=True),
        {"type": "result", "subtype": "success"},
    ]


def fan_out_trajectory():
    """A Workflow that fans out with its agents' calls missing, one with no agentCount whose script calls
    agent(), one run from a saved script, one that runs no agents, one whose agent's call is in the file,
    a jq failure and an empty peer_list."""
    def turn(message_id, use_id, name, tool_input, content, parent=None):
        return [
            {"type": "assistant", "parent_tool_use_id": parent, "message": {"id": message_id, "model": "m", "content": [
                {"type": "tool_use", "id": use_id, "name": name, "input": tool_input}]}},
            {"type": "user", "parent_tool_use_id": parent, "message": {"content": [
                {"type": "tool_result", "tool_use_id": use_id, "content": content}]}},
        ]

    fan = "export const meta = {name: 'x'}\nreturn await parallel(args.map(id => () => agent(`read ${id}`)))"
    launched = "Workflow launched in background. Task ID: {}\nSummary: x"
    return (
        turn("a1", "w1", "Workflow", {"script": fan, "args": ["A", "B"]}, launched.format("tk1"))
        + turn("a2", "o1", "TaskOutput", {"task_id": "tk1", "block": True},
               '<task_type>local_workflow</task_type>\n<output>\n{"summary": "x", "agentCount": 66}\n</output>')
        + turn("a3", "w2", "Workflow", {"script": "export const meta = {name: 'noop'}\nreturn 1"}, launched.format("tk2"))
        + turn("a4", "w3", "Workflow", {"script": fan}, launched.format("tk3"))
        + turn("s1", "c1", "mcp__hg__linear_list_comments", {"issueId": "A"}, "[]", parent="w3")
        + turn("a5", "w4", "Workflow", {"scriptPath": "/root/wf.js"}, launched.format("tk4"))
        + turn("a6", "w5", "Workflow", {"script": fan, "args": ["C"]}, launched.format("tk5"))
        + turn("a7", "b1", "Bash", {"command": "jq '.messages' out.txt"}, "/bin/bash: line 1: jq: command not found")
        + turn("a8", "p1", "mcp__peeragentsmcp__peer_list", {}, '{"result":[]}')
    )


def self_test():
    failures = []

    def check(label, got, want):
        if got != want:
            failures.append(f"{label}: got {got!r}, want {want!r}")

    events = synthetic_trajectory()
    stats = count(events, "synthetic")
    check("tool_use", stats["tool_use"], {
        "all": 14, "mcp": 8, "sub_agent": 3, "spawns": 2,
        "blocked": 1, "errored": 3, "repeated": 2, "no_result": 3, "net_all": 12, "net_mcp": 7})
    check("blocked", stats["tool_use"]["blocked"], 1)
    check("errored", stats["tool_use"]["errored"], 3)
    check("repeated", stats["tool_use"]["repeated"], 2)
    check("net_all (errors kept, blocked and repeated out)", stats["tool_use"]["net_all"], 12)
    check("net_mcp", stats["tool_use"]["net_mcp"], 7)
    check("blocked rule", [is_blocked(block) for block in (
        {"content": "Permission denied"}, {"content": "  BLOCKED by hook"}, {"content": "Access denied: scope"},
        {"content": "Forbidden"}, {"content": "Error: result exceeds maximum allowed tokens"},
        {"is_error": True, "content": "File does not exist."}, {})],
        [True, True, True, True, False, False, False])
    check("error rule", [is_errored(block) for block in (
        {"is_error": True, "content": "fine"},
        {"content": " error: x"},
        {"content": [{"type": "text", "text": "<tool_use_error>x</tool_use_error>"}]},
        {"content": "Permission denied"},
        {"content": "BLOCKED by hook"},
        {"content": "Errors: none"},
        {"content": [{"type": "text", "text": "ok"}, {"type": "text", "text": "Error: second text"}]},
        {"is_error": False, "content": "done"},
        {},
    )], [True, True, True, False, False, False, False, False, False])
    check("models", list(stats["models"].items()), [("main-model", 7), ("sub-model", 3)])
    check("tools", list(stats["tools"].items()), [
        ("slack_read_channel", 4), ("Bash", 2), ("Read", 2), ("Agent", 1), ("Task", 1), ("gmail_get_thread", 1),
        ("slack_conversations_replies", 1), ("slack_read_thread", 1), ("slack_search_public", 1)])
    check("read_channel", stats["read_channel"], {
        "calls": 4, "with_cursor": 1, "channels": 2, "max_on_one_channel": 3, "busiest_channel": "C1"})
    check("thread_reads", stats["thread_reads"], {"total": 3, "by_tool": {
        "gmail_get_thread": 1, "slack_conversations_replies": 1, "slack_read_thread": 1}})
    check("thread_replies", stats["thread_replies"], {
        "read_channel": {"total": 1, "by_subtype": {"thread_broadcast": 1}},
        "other": {"total": 1, "by_tool": {"slack_conversations_replies": 1}}})
    check("unparsed_mcp_results", stats["unparsed_mcp_results"], 2)

    as_lines = "\n".join(json.dumps(e) for e in events)
    check("JSON lines input", count(parse_events(as_lines), "synthetic"), stats)
    check("JSON list input", count(parse_events(json.dumps(events)), "synthetic"), stats)

    both = totals([stats, stats])
    check("totals tool_use", both["tool_use"], {
        "all": 28, "mcp": 16, "sub_agent": 6, "spawns": 4,
        "blocked": 2, "errored": 6, "repeated": 4, "no_result": 6, "net_all": 24, "net_mcp": 14})
    check("totals net_average", both["net_average"], {"all": 12.0, "mcp": 7.0})
    check("totals read_channel", both["read_channel"], {"calls": 8, "with_cursor": 2})
    check("totals replies", both["thread_replies"]["read_channel"]["total"], 2)
    check("--top 2", list(limited(stats["tools"], 2)), ["slack_read_channel", "Bash"])
    check("text output", "all 14, MCP 8, in sub-agents 3" in render(stats, 2), True)
    check("net line", "net (tier)     all 12, MCP 7; excluded 2: blocked 1, repeated 2, both 1 "
          "(kept, as diagnostics: errored 3, no result 3)" in render(stats), True)
    check("totals line", "; net all 24, MCP 14 (blocked 2, repeated 4; kept: errored 6, no result 6);"
          in render_totals(both), True)
    check("average line", render_totals(both).splitlines()[-1], "== average of 2 files: net all 12.0, net MCP 7.0")
    check("tier bands", [tier_check(n, n, tier)["net_all"] for tier, n in (
        ("normal", 49), ("normal", 50), ("normal", 100), ("normal", 101), ("long", 99), ("long", 100), ("long", 600))],
        ["under (Wrong Horizon)", "inside", "inside", "over (Borderline Horizon)", "under (Wrong Horizon)",
         "inside", "inside"])
    check("tier line", "  tier           Long-Horizon 100+: net all 12 under (Wrong Horizon), net MCP 7 under "
          "(Wrong Horizon)" in render(stats, tier="long"), True)
    check("tier average line", render_totals(both, "normal").splitlines()[-1],
          "== average of 2 files, Normal 50-100: net all 12.0 under (Wrong Horizon), net MCP 7.0 under (Wrong Horizon)")
    check("json output", len(json.loads(as_json([stats, stats], 2))["totals"]["tools"]), 2)
    check("json tier", json.loads(as_json([stats, stats], 2, "normal"))["totals"]["tier"], {
        "band": "Normal 50-100", "net_all": "under (Wrong Horizon)", "net_mcp": "under (Wrong Horizon)"})
    check("exact count", (stats["lower_bound"], stats["wasted"]), ([], {"total": 0, "by_kind": {}}))
    check("exact count text", "LOWER BOUND" in render(stats, tier="normal") + render_totals(both, "normal"), False)

    fan = count(fan_out_trajectory(), "fan_out")
    check("fan-out counts", (fan["tool_use"]["all"], fan["tool_use"]["mcp"], fan["tool_use"]["sub_agent"]), (9, 2, 1))
    check("fan-out reasons", [reason.split(" ", 2)[1] for reason in fan["lower_bound"]], ["w1", "w4", "w5"])
    check("fan-out agentCount", "Workflow w1 ran 66 agents (TaskOutput agentCount)" in fan["lower_bound"][0], True)
    check("wasted", fan["wasted"], {"total": 3, "by_kind": {
        "Bash jq: command not found": 1, "Workflow that ran no agents": 1, "empty peer_list": 1}})
    text = render(fan, tier="normal")
    check("fan-out all and MCP marked", ("tool_use       all 9 (LOWER BOUND), MCP 2 (LOWER BOUND)" in text,
                                         "net (tier)     all 9 (LOWER BOUND), MCP 2 (LOWER BOUND);" in text,
                                         "net all 9 (LOWER BOUND) under (Wrong Horizon), net MCP 2 (LOWER BOUND)" in text,
                                         "  LOWER BOUND    Workflow w1 ran 66 agents" in text), (True, True, True, True))
    check("wasted line", "  wasted         3 (Bash jq: command not found 1, Workflow that ran no agents 1, "
          "empty peer_list 1; net unchanged)" in text, True)
    mixed = totals([stats, fan])
    check("totals carry the floor", (len(mixed["lower_bound"]), mixed["lower_bound"][0].startswith("fan_out: Workflow w1")),
          (3, True))
    check("average marked", render_totals(mixed).splitlines()[-1],
          "== average of 2 files: net all 10.5 (LOWER BOUND), net MCP 4.5 (LOWER BOUND)")
    check("json lower bound", len(json.loads(as_json([stats, fan]))["files"][1]["lower_bound"]), 3)
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        for sub in ("run_1", "run_2", "_zip"):
            os.makedirs(os.path.join(d, sub))
            open(os.path.join(d, sub, "trajectory.json"), "w").write("[]")
        open(os.path.join(d, "matrix.json"), "w").write("{}")
        check("a runs folder means its run_*/trajectory.json files",
              [os.path.relpath(f, d) for f in expand([d])],
              [os.path.join("run_1", "trajectory.json"), os.path.join("run_2", "trajectory.json")])

    if failures:
        print("self-test FAILED", file=sys.stderr)
        for failure in failures:
            print("  " + failure, file=sys.stderr)
        return 1
    print("self-test passed")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description="Count tool calls in agent trajectory JSON files.")
    parser.add_argument("paths", nargs="*", help="trajectory JSON files, or directories of them")
    parser.add_argument("--top", type=int, metavar="N", help="show only the N most-called tools")
    parser.add_argument("--json", action="store_true", help="print machine-readable JSON")
    parser.add_argument("--tier", choices=sorted(TIERS), help="say where the net counts sit in this tier's band")
    parser.add_argument("--self-test", action="store_true", help="check the counts on a built-in trajectory")
    args = parser.parse_args(argv)
    if args.self_test:
        return self_test()
    if args.top is not None and args.top < 1:
        parser.error("--top must be at least 1")
    files = expand(args.paths)
    if not files:
        parser.error("give at least one trajectory file or directory, or --self-test")

    results, status = [], 0
    for path in files:
        try:
            results.append(count(load_events(path), path))
        except (OSError, ValueError) as exc:
            print(f"count_calls: {path}: {exc}", file=sys.stderr)
            status = 1
    if args.json:
        print(as_json(results, args.top, args.tier))
    elif results:
        blocks = [render(r, args.top, args.tier) for r in results]
        if len(results) > 1:
            blocks.append(render_totals(totals(results), args.tier))
        print("\n\n".join(blocks))
    return status


if __name__ == "__main__":
    sys.exit(main())
