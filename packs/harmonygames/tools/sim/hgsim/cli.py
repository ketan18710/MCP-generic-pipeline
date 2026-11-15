"""Dispatcher and command line for the simulator's tool server.

  hg <tool_name> '<json arguments>'    one platform tool call
  hg list_tools                        every tool name with its parameters (the platform's catalog)
  hg describe <tool_name>              one tool's parameters
"""
import json
import os
import stat
import sys
import time
import traceback

from . import core, gmail, slack, others

TOOLS = {}
for mod in (slack, gmail, others):
    TOOLS.update(mod.TOOLS)
for _name in ("github", "sheets"):
    try:
        TOOLS.update(__import__(f"{__package__}.{_name}", fromlist=["TOOLS"]).TOOLS)
    except ModuleNotFoundError as _e:
        if _e.name != f"{__package__}.{_name}":
            raise

WRITE_TOOLS = {"gmail_reply_to_message", "gmail_send_message", "slack_send_message", "linear_create_issue",
               "linear_update_issue", "linear_create_comment", "gdocs_create_document", "gdrive_share_file",
               "linear_delete_issue", "slack_conversations_add_message", "slack_add_reaction", "gmail_modify_message_labels",
               "gmail_batch_modify_message_labels", "gmail_create_draft"}

CATALOG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "catalog")


def catalog():
    out = {}
    obs_p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "catalog_observed.json")
    obs = json.load(open(obs_p)) if os.path.exists(obs_p) else {}
    if os.path.isdir(CATALOG_DIR):
        for fn in sorted(os.listdir(CATALOG_DIR)):
            if fn.endswith(".json"):
                try:
                    for t in json.load(open(os.path.join(CATALOG_DIR, fn))):
                        out[t["name"]] = t.get("parameters", {})
                except Exception:
                    pass
    for name, params in obs.items():
        if name in out:
            for k, v in params.items():
                out[name].setdefault(k, {"required": "optional", "type": v["type"]})
    return out


def catalog_docs():
    """{tool: {"description": str, "params": {param: str}}} for the tools whose schema text is known."""
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "catalog_docs.json")
    if not os.path.exists(p):
        return {}
    d = json.load(open(p))
    out = {t: {"description": v.get("description", ""), "params": dict(v.get("params", {}))} for t, v in d["tools"].items()}
    cat = catalog()
    for t in d.get("param_docs_tools", []):
        for k, txt in d.get("param_docs", {}).items():
            if k in cat.get(t, {}):
                out.setdefault(t, {"description": "", "params": {}})["params"][k] = txt
    return out


def tool_lines(name, params, docs):
    """One tool as list_tools prints it: the signature, then its description and documented parameters, indented."""
    sig = ", ".join(f"{k}{'' if v.get('required') == 'required' else '?'}: {v.get('type')}" for k, v in params.items())
    lines = [f"{name}({sig})"]
    doc = docs.get(name)
    if doc:
        if doc["description"]:
            lines.append(f"    {doc['description']}")
        lines += [f"    - {k}: {doc['params'][k]}" for k in params if k in doc["params"]]
    return lines


def run_tool(ctx, tool, args):
    """Returns (shown, is_error, implemented): `shown` is the platform-form string (envelope or raw error)."""
    fn = TOOLS.get(tool)
    if fn is None:
        if tool in catalog():
            return core.dumps({"error": {"code": 503, "message": f"{tool} is temporarily unavailable"}}), True, False
        return f"Error: No such tool available: mcp__hg__{tool}", True, False
    try:
        res = fn(ctx, args or {})
        if isinstance(res, core.Raw):
            return str(res), False, True
        return core.wrap(core.dumps(res)), False, True
    except core.ToolError as e:
        return core.dumps(e.payload), True, True
    except (KeyError, TypeError, ValueError) as e:
        return core.dumps({"error": {"code": 400, "message": f"invalid arguments: {e}"}}), True, True


def stdout_kind():
    """'piped' or 'redirected to a file' when stdout is a pipe or a regular file (the platform hands every result to the
    agent; only a terminal, a socket or /dev/null is a direct call), else None."""
    try:
        m = os.fstat(sys.stdout.fileno()).st_mode
    except (OSError, ValueError, AttributeError):
        return None
    if stat.S_ISFIFO(m):
        return "piped"
    if stat.S_ISREG(m):
        return "redirected to a file"
    return None


def load_cfg():
    p = os.environ.get("HGSIM_CFG")
    if not p:
        tok = os.environ.get("HGSIM_TOKEN")
        if tok:
            p = os.path.expanduser(f"~/.hgsim/runs/{tok}/cfg.json")
    if not p or not os.path.exists(p):
        sys.stderr.write("tool server is not configured for this workspace\n")
        sys.exit(2)
    return json.load(open(p))


def self_test():
    """No database: delivery bands, envelope, raw results, refusals, catalog."""
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        ctx = core.Ctx({"db": "sim_x", "persona": {"email": "a@b", "slack_id": "U", "linear_id": "L"}, "sandbox": d, "log": ""})
        small = core.wrap(core.dumps({"x": "y" * 100}))
        assert core.deliver(ctx, "t", small, 1)[1] == "inline" and small.startswith('{"result":"{\\"x\\"')
        mid = core.wrap(core.dumps({"x": "y" * 30000}))
        out, cls, path = core.deliver(ctx, "t", mid, 2)
        assert cls == "terminal_overflow" and open(path).read() == mid and len(out) < 400
        big = core.wrap(core.dumps({"x": "y" * 60000}))
        out, cls, path = core.deliver(ctx, "t", big, 3)
        assert cls == "platform_spill" and out.startswith("Error: result (") and "exceeds maximum allowed tokens" in out
        assert f"{len(big):,} characters" in out and open(path).read() == big
        assert core.deliver(ctx, "t", mid, 4, mode="platform")[1] == "inline"
    for bad in core.PROTECTED_DBS + ("hg_other",):
        try:
            core.Ctx({"db": bad, "persona": {"email": "a", "slack_id": "b", "linear_id": "c"}})
            raise AssertionError(f"accepted {bad}")
        except SystemExit:
            pass
    ctx = core.Ctx({"db": "sim_x", "persona": {"email": "a", "slack_id": "b", "linear_id": "c"}, "log": ""})
    s, err, impl = run_tool(ctx, "no_such_tool", {})
    assert err and not impl and s.startswith("Error: No such tool available")
    cat = catalog()
    assert len(cat) >= 300 and "channel_types" in cat["slack_search_public_and_private"]
    assert all(t in cat for t in TOOLS), [t for t in TOOLS if t not in cat]
    s, err, impl = run_tool(ctx, "trello_get_board", {})
    assert err and not impl and "temporarily unavailable" in s
    docs = catalog_docs()
    for t in ("slack_read_channel", "slack_read_thread", "slack_search_public_and_private", "slack_list_channel_members"):
        assert docs[t]["params"]["response_format"] == "`detailed` or `concise`. Defaults to `detailed`", t
    assert all(t in cat for t in docs), [t for t in docs if t not in cat]
    lines = tool_lines("slack_read_channel", cat["slack_read_channel"], docs)
    assert lines[0].startswith("slack_read_channel(channel_id: string") and lines[-1].endswith("Defaults to `detailed`")
    assert tool_lines("gmail_get_message", cat["gmail_get_message"], docs)[0].startswith("gmail_get_message(")
    with tempfile.TemporaryFile("w") as f:
        old, sys.stdout = sys.stdout, f
        try:
            assert stdout_kind() == "redirected to a file"
        finally:
            sys.stdout = old
    r, w = os.pipe()
    with os.fdopen(w, "w") as f:
        old, sys.stdout = sys.stdout, f
        try:
            assert stdout_kind() == "piped"
        finally:
            sys.stdout = old
    os.close(r)
    with open(os.devnull, "w") as f:
        old, sys.stdout = sys.stdout, f
        try:
            assert stdout_kind() is None
        finally:
            sys.stdout = old
    with core.watchdog(0.2):
        pass
    try:
        with core.watchdog(0.2):
            time.sleep(2)
        raise AssertionError("watchdog did not fire")
    except core.CallTimeout:
        pass
    print(f"hgsim cli self-test: PASS ({len(TOOLS)} tools implemented, {len(cat)} in the catalog)")
    return 0


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ("-h", "--help", "help"):
        print(__doc__.strip())
        return 0
    if argv[0] == "--self-test":
        return self_test()
    if argv[0] == "list_tools":
        cat, docs = catalog(), catalog_docs()
        pre = argv[1] if len(argv) > 1 else ""
        lines, n = [], 0
        for name in sorted(cat):
            if pre and not name.startswith(pre):
                continue
            n += 1
            lines += tool_lines(name, cat[name], docs)
        text = "\n".join(lines) + "\n"
        if len(text) <= core.CURSOR_INLINE_MAX:
            sys.stdout.write(text)
            return 0
        cfg = load_cfg()
        rdir = os.path.join(cfg.get("sandbox") or "/tmp", "results")
        os.makedirs(rdir, exist_ok=True)
        path = os.path.join(rdir, "tools.txt")
        open(path, "w").write(text)
        svc = {}
        for name in cat:
            svc[name.split("_")[0]] = svc.get(name.split("_")[0], 0) + 1
        print(f"{n} tools; the full list with parameters is in {path} . "
              f"`list_tools <service>` lists one service: " + ", ".join(f"{k} ({v})" for k, v in sorted(svc.items())))
        return 0
    if argv[0] == "describe":
        cat, docs = catalog(), catalog_docs()
        if len(argv) < 2 or argv[1] not in cat:
            print(json.dumps({argv[1] if len(argv) > 1 else "": "unknown tool"}, indent=1))
            return 0
        doc = docs.get(argv[1], {"description": "", "params": {}})
        params = {k: dict(v, **({"description": doc["params"][k]} if k in doc["params"] else {})) for k, v in cat[argv[1]].items()}
        print(json.dumps({argv[1]: dict(({"description": doc["description"]} if doc["description"] else {}), parameters=params)},
                         indent=1))
        return 0
    cfg = load_cfg()
    ctx = core.Ctx(cfg)
    tool = argv[0]
    if tool.startswith("mcp__hg__"):
        tool = tool[len("mcp__hg__"):]
    raw = argv[1] if len(argv) > 1 else "{}"
    piped = stdout_kind()
    if piped:
        msg = (f"Error: tool output cannot be {piped}. Call the tool directly, one call per command: "
               f"{os.path.join(cfg.get('sandbox') or '.', 'hg')} {tool} '<json arguments>'\n")
        sys.stderr.write(msg)
        try:
            sys.stdout.write(msg)
            sys.stdout.flush()
        except OSError:
            pass
        core.log_call(ctx, {"kind": "refused", "tool": tool, "raw": raw[:2000], "stdout": piped, "wall": time.time()})
        return 2
    try:
        args = json.loads(raw) if raw.strip() else {}
        if not isinstance(args, dict):
            raise ValueError("arguments must be a JSON object")
    except ValueError as e:
        print(f"Error: arguments are not a JSON object: {e}")
        core.log_call(ctx, {"kind": "badargs", "tool": tool, "raw": raw[:2000], "wall": time.time()})
        return 1
    seq = core.next_seq(ctx)
    t0 = time.time()
    core.log_start(ctx, {"seq": seq, "tool": tool, "input": args, "pid": os.getpid(), "wall": t0})
    budget = cfg.get("call_budget")
    timed_out = False
    try:
        if budget and seq > budget:
            shown, is_err, impl = "Error: the tool-call limit for this session has been reached; no more tool calls will run.", True, True
        else:
            with core.watchdog(core.CALL_TIMEOUT_S):
                shown, is_err, impl = run_tool(ctx, tool, args)
    except core.CallTimeout:
        timed_out = True
        shown, is_err, impl = core.INFRA_ERROR, True, True
        core.log_call(ctx, {"kind": "crash", "seq": seq, "tool": tool, "input": args, "trace": "timeout"})
    except Exception as e:
        shown, is_err, impl = core.dumps({"error": {"code": 500, "message": "internal error"}}), True, True
        core.log_call(ctx, {"kind": "crash", "seq": seq, "tool": tool, "input": args, "trace": traceback.format_exc()[-3000:]})
    out, cls, path = core.deliver(ctx, tool, shown, seq)
    core.log_call(ctx, {"kind": "call", "seq": seq, "tool": tool, "input": args, "shown": shown, "len": len(shown),
                        "delivered": cls, "file": path, "error": is_err, "implemented": impl,
                        "write": tool in WRITE_TOOLS, "sim_time": core.iso_z(ctx.now()), "wall": t0,
                        "ms": int(1000 * (time.time() - t0)), **({"timeout": True} if timed_out else {})})
    sys.stdout.write(out)
    if not out.endswith("\n"):
        sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
