#!/usr/bin/env python3
"""Local hg MCP server: the platform's `mcp__hg__*` tools over the local universe dump (stdio JSON-RPC, stdlib only).

Env: HG_DB (the run's database, a copy of the seeded dump), HG_PERSONA (the persona's email), HG_NOW (ISO UTC clock,
default 2025-10-01T07:00:00Z), HG_LOG (optional JSONL call log). Tool names are the 358 the platform's runs list
(`observed_schema.json`); parameters are the union of what saved runs passed plus the 2026-10-11 catalog. A tool with no
local implementation returns an error, so the model sees it exists but cannot use it.
"""
import json, os, sys, time, traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import registry  # noqa: E402

import pack  # noqa: E402
CFG = pack.load()


def _jtype(t):
    t = (t or "string").replace(" ", "")
    parts = [p for p in t.split("|") if p and p != "any"]
    m = {"string": "string", "integer": "integer", "number": "number", "boolean": "boolean", "array": "array",
         "object": "object", "null": "null", "int": "integer", "str": "string", "bool": "boolean", "list": "array",
         "dict": "object", "float": "number", "NoneType": "null"}
    out = sorted({m.get(p, "string") for p in parts}) or ["string"]
    return out[0] if len(out) == 1 else out


def tool_list():
    """The tools the agent sees: names from the pack's tool_names_file, parameters and descriptions from its catalogs.
    A catalog entry's parameters may be the {param: {"required", "type"}} form or a JSON schema with "properties"."""
    sim = CFG.get("sim", {})
    obs = json.load(open(pack.path(CFG, sim.get("tool_names_file", "sim/observed_schema.json"))))
    cat, descs = {}, {}
    for c in sim.get("param_schema_files", []) + ([sim["descriptions_file"]] if sim.get("descriptions_file") else []):
        for x in json.load(open(pack.path(CFG, c))):
            cat.setdefault(x["name"], x.get("parameters") or {})
            if x.get("description"):
                descs.setdefault(x["name"], x["description"])
    tools = []
    for name in obs["tools"]:
        props, req = {}, []
        spec = cat.get(name, {})
        if isinstance(spec, dict) and spec.get("type") == "object" and isinstance(spec.get("properties"), dict):
            props = {k: dict(v) for k, v in spec["properties"].items()}
            req = list(spec.get("required", []))
        else:
            for k, v in spec.items():
                props[k] = {"type": _jtype(v.get("type") if isinstance(v, dict) else v)}
                if isinstance(v, dict) and v.get("required") == "required":
                    req.append(k)
        for k, v in obs.get("observed_params", {}).get(name, {}).items():
            props.setdefault(k, {"type": _jtype(v["type"])})
        for k in props:
            t = props[k].get("type")
            if t == "array" or (isinstance(t, list) and "array" in t):
                props[k].setdefault("items", {})
        svc, _, rest = name.partition("_")
        desc = registry.DESCRIPTIONS.get(name) or descs.get(name) or f"{svc.capitalize()}: {rest.replace('_', ' ')}."
        tools.append({"name": name, "description": desc, "inputSchema": {"type": "object", "properties": props, "required": req}})
    return tools


def call(name, args):
    fn = registry.TOOLS.get(name)
    if fn is None:
        return {"error": {"code": 501, "message": f"{name} is not available in this environment", "status": "UNIMPLEMENTED"}}, True
    try:
        return fn(args or {}), False
    except registry.ToolError as e:
        return e.payload, True
    except Exception as e:  # a server bug: say so, the way a platform 500 would
        traceback.print_exc(file=sys.stderr)
        return {"error": {"code": 500, "message": f"internal error: {type(e).__name__}", "status": "INTERNAL"}}, True


def main():
    log = os.environ.get("HG_LOG")
    tools = None
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        msg = json.loads(line)
        mid, method = msg.get("id"), msg.get("method")
        if mid is None:
            continue  # notifications
        if method == "initialize":
            res = {"protocolVersion": msg.get("params", {}).get("protocolVersion", "2025-06-18"),
                   "capabilities": {"tools": {}}, "serverInfo": {"name": pack.server_name(CFG), "version": "eval-pipeline-0.1"}}
        elif method == "tools/list":
            tools = tools or tool_list()
            res = {"tools": tools}
        elif method == "tools/call":
            p = msg.get("params", {})
            t0 = time.time()
            payload, is_err = call(p.get("name"), p.get("arguments"))
            text = registry.render(p.get("name"), payload, is_err)
            res = {"content": [{"type": "text", "text": text}], "isError": is_err}
            if log:
                with open(log, "a") as f:
                    f.write(json.dumps({"t": round(time.time() - t0, 3), "name": p.get("name"), "args": p.get("arguments"),
                                        "error": is_err, "bytes": len(text)}) + "\n")
        elif method == "ping":
            res = {}
        else:
            sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": "method not found"}}) + "\n")
            sys.stdout.flush()
            continue
        sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": mid, "result": res}) + "\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
