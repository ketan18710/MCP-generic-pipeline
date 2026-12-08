"""The active pack's configuration for the simulator harness (stdlib only).

The pack is chosen by the EP_PACK environment variable (absolute path to packs/<name>) or by --pack on each tool.
Every project-specific value the harness needs lives in <pack>/project.json; see packs/_template/project.json.
"""
import json, os

CORE_SIM = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(CORE_SIM, "..", ".."))


def pack_dir(explicit=None):
    d = explicit or os.environ.get("EP_PACK")
    if not d:
        raise SystemExit("no pack: set EP_PACK=<repo>/packs/<name> or pass --pack")
    d = os.path.abspath(d if os.path.isabs(d) else os.path.join(REPO, d))
    if not os.path.exists(os.path.join(d, "project.json")):
        raise SystemExit(f"{d} has no project.json")
    return d


def load(explicit=None):
    d = pack_dir(explicit)
    cfg = json.load(open(os.path.join(d, "project.json")))
    cfg["_dir"] = d
    return cfg


def path(cfg, rel):
    return rel if os.path.isabs(rel) else os.path.join(cfg["_dir"], rel)


def server_name(cfg):
    return cfg.get("sim", {}).get("mcp_server_name", "hg")


def tool_prefix(cfg):
    return f"mcp__{server_name(cfg)}__"


def pg_env(cfg):
    """Environment for psql/createdb/dropdb on the pack's cluster: universe.pg host and port, else PGHOST and PGPORT
    from the environment. Core has no default cluster: with neither, it refuses instead of guessing one."""
    pg = cfg.get("universe", {}).get("pg", {})
    env = dict(os.environ)
    host, port = pg.get("host") or env.get("PGHOST"), pg.get("port") or env.get("PGPORT")
    if not host or not port:
        raise SystemExit(f"{cfg.get('_dir', 'the pack')}: no database cluster named; set universe.pg.host and "
                         "universe.pg.port in project.json (or PGHOST and PGPORT)")
    env["PGHOST"] = os.path.expanduser(str(host))
    env["PGPORT"] = str(port)
    env["PGUSER"] = pg.get("user", "postgres")
    return env


def pg_bin(cfg):
    return cfg.get("universe", {}).get("pg", {}).get("bin", "/opt/homebrew/opt/postgresql@16/bin")


import re as _re
_PREFIX = _re.compile(r"^mcp__.+?__")
_EXTRA = None


def _prefixes():
    """The generic mcp__<server>__ prefix, plus the active pack's sim.platform_tool_prefix_regex when it sets one
    (StarPM's platform names tools mcp_mcp<hex>_<tool> as well as mcp__mcp_<hex>__<tool>)."""
    global _EXTRA
    if _EXTRA is None:
        _EXTRA = []
        try:
            rx = load().get("sim", {}).get("platform_tool_prefix_regex") if os.environ.get("EP_PACK") else None
            if rx:
                _EXTRA = [_re.compile(rx)]
        except SystemExit:
            pass
    return _EXTRA + [_PREFIX]


def strip_prefix(name):
    """Tool name without its MCP prefix; platforms may randomise the server name per run (mcp__<random>__)."""
    name = name or ""
    for rx in _prefixes():
        if rx.match(name):
            return rx.sub("", name, count=1)
    return name


def is_mcp(name):
    return any(rx.match(name or "") for rx in _prefixes())


def write_tools(cfg):
    """The pack's explicit write-tool list (sim.write_tools_file), or None to fall back to verb guessing."""
    f = cfg.get("sim", {}).get("write_tools_file")
    if not f:
        return None
    d = json.load(open(path(cfg, f)))
    return set(d if isinstance(d, list) else d.get("write_tools", d.keys()))


def row_text(row):
    """A rubric row's text: platforms name it title or criterion."""
    return row.get("title") or row.get("criterion") or row.get("text") or ""


def row_weight(row):
    try:
        return int(row.get("weight", 1) or 1)
    except (TypeError, ValueError):
        return 1
