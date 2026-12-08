#!/usr/bin/env python3
"""Check a pack's project.json before the simulator or gates use it (BOOTSTRAP.md step 1).

  python3 core/checks/pack_check.py packs/<name> [--db]
  python3 core/checks/pack_check.py --self-test

ERROR: a required key is missing (packs/_template/README.md), a "<placeholder>" is left, or a file it names is missing.
WARN:  tool coverage under 50% of the platform's names (a PASS says the config is complete, not that the tools are),
       registered tools the platform does not list, or a gate file that names another project's artifact files.
--db also checks that universe.base_db exists in the local PostgreSQL.
Exit 0 on 0 ERROR. Tool quality is measured by core/sim/golden.py (its STRICT line), never by this check.
"""
import json, os, subprocess, sys, tempfile

REQ = ["artifacts.seed", "artifacts.prompt", "artifacts.rubric", "universe.base_db", "universe.clock",
       "sim.mcp_server_name", "sim.services_dir", "sim.tool_names_file", "rollout.model", "difficulty.caps"]
FILES = ["sim.tool_names_file", "sim.descriptions_file", "sim.write_tools_file", "gates"]
LISTS = ["sim.param_schema_files", "sim.golden_corpora"]


def get(c, key):
    for k in key.split("."):
        c = c.get(k) if isinstance(c, dict) else None
    return c


def placeholders(o, at=""):
    if isinstance(o, dict):
        for k, v in o.items():
            yield from placeholders(v, f"{at}.{k}" if at else k)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from placeholders(v, f"{at}[{i}]")
    elif isinstance(o, str) and o.startswith("<") and ">" in o:
        yield at


def check(pack, db=False):
    errs = []
    p = os.path.join(pack, "project.json")
    try:
        c = json.load(open(p))
    except Exception as e:
        return [f"cannot read {p}: {type(e).__name__}: {e}"]
    errs += [f"placeholder left: {k}" for k in placeholders(c)]
    # A pack whose difficulty is not a score cap (BOOTSTRAP.md step 2) sets difficulty.engine = "pack" and names its
    # own tool in difficulty.tool; it then needs no difficulty.caps.
    pack_engine = get(c, "difficulty.engine") == "pack"
    req = [k for k in REQ if not (pack_engine and k == "difficulty.caps")]
    errs += [f"missing required key: {k}" for k in req if get(c, k) in (None, "", {}, [])]
    if pack_engine:
        t = get(c, "difficulty.tool")
        if not isinstance(t, str) or not os.path.exists(os.path.join(pack, t)):
            errs.append(f"difficulty.tool: file not found: {t}")
    for k in FILES:
        v = get(c, k)
        if isinstance(v, str) and not v.startswith("<") and not os.path.exists(os.path.join(pack, v)):
            errs.append(f"{k}: file not found: {v}")
    for k in LISTS:
        for v in get(c, k) or []:
            if isinstance(v, str) and not v.startswith("<") and not os.path.exists(os.path.join(pack, v)):
                errs.append(f"{k}: file not found: {v}")
    sd = get(c, "sim.services_dir")
    if isinstance(sd, str) and not sd.startswith("<"):
        d = os.path.join(pack, sd)
        if not os.path.isdir(d) or not any(f.startswith("svc_") and f.endswith(".py") for f in os.listdir(d)):
            errs.append(f"sim.services_dir: no svc_*.py in {sd}")
    caps = get(c, "difficulty.caps")
    if isinstance(caps, dict) and not all(isinstance(v, (int, float)) for v in caps.values()):
        errs.append("difficulty.caps: every cap must be a number")
    if db and not errs:
        pg = get(c, "universe.pg") or {}
        host, port = pg.get("host") or os.environ.get("PGHOST"), pg.get("port") or os.environ.get("PGPORT")
        if not host or not port:  # core has no default cluster
            return errs + ["universe.pg.host / universe.pg.port not set (nor PGHOST / PGPORT): no database cluster named"]
        env = dict(os.environ, PGHOST=os.path.expanduser(str(host)), PGPORT=str(port), PGUSER=pg.get("user", "postgres"))
        r = subprocess.run([os.path.join(pg.get("bin", "/opt/homebrew/opt/postgresql@16/bin"), "psql"), "-Atc",
                            f"select 1 from pg_database where datname = '{c['universe']['base_db']}'", "postgres"],
                           capture_output=True, text=True, env=env)
        if r.stdout.strip() != "1":
            errs.append(f"universe.base_db {c['universe']['base_db']} is not in the local PostgreSQL ({(r.stderr or 'absent').strip()[:120]})")
    return errs


def warnings(pack):
    """Tool coverage against the platform's names, and gate files naming other artifacts. Needs a loadable pack."""
    w = []
    c = json.load(open(os.path.join(pack, "project.json")))
    core_sim = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sim")
    code = ("import sys, json; sys.path.insert(0, %r); import registry, server; registry.load_services(); "
            "names = [t['name'] for t in server.tool_list()]; print(json.dumps([names, sorted(registry.TOOLS)]))" % core_sim)
    r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, env=dict(os.environ, EP_PACK=pack))
    try:
        names, impl = json.loads(r.stdout.strip().splitlines()[-1])
        listed = set(names)
        cov = len(listed & set(impl))
        line = f"tool coverage: {cov} of {len(listed)} platform names implemented ({100 * cov / max(1, len(listed)):.0f}%)"
        w.append(("INFO" if cov * 2 >= len(listed) else "WARN", line))
        extra = sorted(set(impl) - listed)
        if extra:
            w.append(("WARN", f"{len(extra)} registered tools the platform does not list: {', '.join(extra[:8])}"))
    except Exception:
        w.append(("WARN", "could not load the pack's services: " + ((r.stderr or "").strip().splitlines() or ["?"])[-1][:160]))
    g = os.path.join(pack, c.get("gates", "gates.json"))
    if os.path.exists(g):
        txt = open(g).read()
        art = set((c.get("artifacts") or {}).values())
        for lit in ("5_seed.sql", "6_prompt.txt", "9_rubrics.json", "9_Universe_inject.sql", "5_Prompt.txt"):
            if lit in txt and lit not in art:
                w.append(("WARN", f"{os.path.basename(g)} names {lit}, which is not one of this pack's artifacts; use {{seed}} {{prompt}} {{rubric}}"))
    return w


def main(argv=None):
    a = argv if argv is not None else sys.argv[1:]
    if a and a[0] == "--self-test":
        return self_test()
    if not a:
        print(__doc__); return 2
    errs = check(os.path.abspath(a[0]), db="--db" in a)
    for e in errs:
        print("ERROR", e)
    if not errs:
        for lvl, m in warnings(os.path.abspath(a[0])):
            print(lvl, m)
    print(f"PACK CHECK: {'PASS' if not errs else 'FAIL'} {a[0]} ({len(errs)} ERROR)")
    return 1 if errs else 0


def self_test():
    here = os.path.dirname(os.path.abspath(__file__))
    tpl = os.path.join(here, "..", "..", "packs", "_template")
    assert check(tpl), "the template must FAIL: it is all placeholders"
    with tempfile.TemporaryDirectory() as d:
        os.makedirs(os.path.join(d, "sim"))
        open(os.path.join(d, "sim", "svc_x.py"), "w").write("")
        json.dump(["t1"], open(os.path.join(d, "sim", "names.json"), "w"))
        cfg = {"artifacts": {"seed": "s.sql", "prompt": "p.txt", "rubric": "r.json"},
               "universe": {"base_db": "x", "clock": "2026-01-01T00:00:00Z"},
               "sim": {"mcp_server_name": "x", "services_dir": "sim", "tool_names_file": "sim/names.json"},
               "rollout": {"model": "m"}, "difficulty": {"caps": {"hard": 70}}}
        json.dump(cfg, open(os.path.join(d, "project.json"), "w"))
        assert check(d) == [], check(d)
        cfg["sim"]["write_tools_file"] = "sim/missing.json"
        json.dump(cfg, open(os.path.join(d, "project.json"), "w"))
        assert any("not found" in e for e in check(d))
    print("self-test: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
