"""Tool registry, context and output rendering for the local hg MCP server.

Each service module (svc_*.py) registers functions with @tool("name"). A function takes the call's arguments and returns
the payload dict the platform would return; raise ToolError(payload) for a platform-style error.
"""
import importlib, json, os, pkgutil

TOOLS = {}
DESCRIPTIONS = {}
# Tools whose platform output is the payload itself as indented JSON text, not {"result": "<json string>"}.
PLAIN = set()  # tools whose output is bare JSON: the pack's sim.plain_output_tools


class ToolError(Exception):
    def __init__(self, payload):
        super().__init__(json.dumps(payload)[:200])
        self.payload = payload


def tool(name, description=None):
    def deco(fn):
        TOOLS[name] = fn
        if description:
            DESCRIPTIONS[name] = description
        return fn
    return deco


CFG = {}


def _clock():
    """HG_NOW (default: the pack's universe.clock), advanced by the seconds since HG_T0 when a rollout sets it."""
    import calendar, time
    now = os.environ.get("HG_NOW") or CFG.get("universe", {}).get("clock")
    if not now:
        raise SystemExit("no clock: set the pack's universe.clock (or HG_NOW)")
    t0 = os.environ.get("HG_T0")
    if not t0:
        return now
    base = calendar.timegm(time.strptime(now[:19], "%Y-%m-%dT%H:%M:%S"))
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(base + max(0.0, time.time() - float(t0))))


def ctx():
    return {"db": os.environ["HG_DB"], "persona": os.environ["HG_PERSONA"], "now": _clock()}


def render(name, payload, is_err):
    """The platform's wire form: {"result": "<json string>"}, or {"result": "<plain text>"} for a str payload.
    Errors are bare JSON, or, when the pack sets sim.error_style "error_executing", the text
    'Error executing tool <name>: <json>'."""
    if is_err:
        if CFG.get("sim", {}).get("error_style") == "error_executing":
            return f"Error executing tool {name}: {json.dumps(payload)}"
        return json.dumps(payload)
    if name in PLAIN:
        return json.dumps(payload, indent=2)
    # The platform's outer wrapper is compact ({"result":"...") and the inner JSON keeps default spacing; measured on
    # the recorded outputs of HarmonyGames, StarPM and MoveOps (2026-11-15). Output size decides whether the CLI
    # inlines a result or cuts it, so the bytes matter.
    if isinstance(payload, str):
        return json.dumps({"result": payload}, separators=(",", ":"))
    return json.dumps({"result": json.dumps(payload)}, separators=(",", ":"))


def load_services():
    import sys
    import pack as _pack
    cfg = _pack.load()
    CFG.update(cfg)
    here = _pack.path(cfg, cfg.get("sim", {}).get("services_dir", "sim"))
    if here not in sys.path:
        sys.path.insert(0, here)
    PLAIN.update(cfg.get("sim", {}).get("plain_output_tools", []))
    skip = set(filter(None, os.environ.get("HG_SKIP_SERVICES", "").split(",")))
    for m in pkgutil.iter_modules([here]):
        if m.name.startswith("svc_") and m.name not in skip:
            try:
                importlib.import_module(m.name)
            except Exception as e:  # a module being edited must not take the whole server down
                import sys
                print(f"hgmcp: service {m.name} not loaded: {type(e).__name__}: {e}", file=sys.stderr)


load_services()
