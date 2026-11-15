#!/usr/bin/env python3
"""Drive full-text index of base-universe files, as the platform's saved calls show it.

The platform's gdrive_search `fullText` index for base-universe files differs from the stored text (it returns files
whose stored content lacks the term). Seeded files match by plain substring on name, content and description (22 of 22
distinct calls on v5.2). On base files the substring rule never returns a file the platform did not (0 of 88 distinct
uncapped calls on universe 2025-10-01, 6 tasks, 3 personas) but misses the extra files the platform's index holds (21
calls). This tool records, per universe and normalised term, the base files any saved platform call returned for that
term; the tool server adds exactly those (still filtered by the caller's visibility and the other arguments). A term no
saved call used gets the substring rule only, so the simulator never returns a base file the platform has not been seen
to return for that term.

Usage:
  python3 tools/sim/drive_oracle.py --build [--db sim_chk_x]    rewrite tools/sim/hgsim/drive_fulltext_observed.json from
                                                               docs/lever_mining/cache (saved Opus 5.5 trajectories)
  python3 tools/sim/drive_oracle.py --check [--db sim_chk_x]    per distinct uncapped platform call: does the server's
                                                               fullText result equal the platform's (base and seeded files)
  python3 tools/sim/drive_oracle.py --self-test
--db is a sim_* clone of a carrier (base = its drive files minus the seed's _changelog inserts); without it a scratch
clone of v52 is made and dropped.
"""
import argparse
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
from hgsim import core, others  # noqa: E402

CACHE = os.path.join(REPO, "docs", "lever_mining", "cache")
OUT = os.path.join(HERE, "hgsim", "drive_fulltext_observed.json")
# universe 2025-10-01 tasks with their personas (1_assignment.md of each archived task)
PERSONA = {"T009": "douglas@harmonygames.co", "T010": "claire.morgan@harmonygames.co", "T011": "claire.morgan@harmonygames.co",
           "T012": "claire.morgan@harmonygames.co", "T013": "claire.morgan@harmonygames.co",
           "T014": "simon.walker@harmonygames.co", "T015": "simon.walker@harmonygames.co"}
UNIVERSE = "2025-10-01"


def norm_term(t):
    return re.sub(r"\s+", " ", (t or "").strip().strip('"').strip()).lower()


def _files(text):
    try:
        o = json.loads(text)
        o = json.loads(o["result"]) if isinstance(o, dict) and "result" in o else o
    except (ValueError, TypeError, KeyError):
        return None
    if not isinstance(o, dict) or "files" not in o:
        return None
    return o


def platform_calls():
    """Every saved, non-spilled platform gdrive_search with fullText on universe 2025-10-01: (task, input, result)."""
    runs = {r["sha"]: r for r in json.load(open(os.path.join(CACHE, "runs.json")))}
    for f in sorted(glob.glob(os.path.join(CACHE, "calls", "*.json"))):
        r = runs.get(os.path.basename(f)[:-5])
        if not r or r["task"] not in PERSONA:
            continue
        for c in json.load(open(f)):
            if c["name"] != "gdrive_search" or not (c.get("input") or {}).get("fullText") or c.get("spilled"):
                continue
            o = _files(c.get("full") or "")
            if o is not None:
                yield r["task"], c["input"], o


def base_ids(ctx):
    seeded = {x["row_id"] for x in ctx.q("SELECT row_id FROM public._changelog WHERE table_name = 'drive_files' "
                                         "AND operation = 'INSERT'")}
    return {x["id"] for x in ctx.q("SELECT id FROM gdrive.drive_files")} - seeded


def _ctx(db, email):
    return core.Ctx({"db": db, "persona": {"email": email, "slack_id": "-", "linear_id": "-"}, "log": "",
                     "universe": UNIVERSE})


def build(db):
    base = base_ids(_ctx(db, PERSONA["T015"]))
    terms, n = {}, 0
    for task, inp, o in platform_calls():
        n += 1
        ids = {f["id"] for f in o["files"]} & base
        terms.setdefault(norm_term(inp["fullText"]), set()).update(ids)
    doc = {"_about": "Base-universe Drive files the platform's fullText index returned, per normalised term "
                     "(tools/sim/drive_oracle.py --build; read by hgsim/others.py gdrive_search).",
           "universes": {UNIVERSE: {"calls": n, "terms": {k: sorted(v) for k, v in sorted(terms.items())}}}}
    json.dump(doc, open(OUT, "w"), indent=1)
    others._ORACLE.clear()
    return n, len(terms), sum(1 for v in terms.values() if v)


def check(db):
    """Distinct uncapped platform calls: the server's file set against the platform's, split base / seeded."""
    c0 = _ctx(db, PERSONA["T015"])
    base = base_ids(c0)
    present = {x["id"] for x in c0.q("SELECT id FROM gdrive.drive_files")}
    seen, res = set(), {"exact": 0, "differ": 0, "skipped_other_seed": 0, "examples": []}
    for task, inp, o in platform_calls():
        k = (task, json.dumps(inp, sort_keys=True))
        if k in seen or (o.get("totalCount") or 0) > len(o["files"]) or o.get("nextPageToken"):
            continue
        seen.add(k)
        plat = {f["id"] for f in o["files"]}
        if (plat - base and task != "T015") or plat - present:
            res["skipped_other_seed"] += 1        # that run's seeded files are not in this clone
            continue
        got = {f["id"] for f in others.gdrive_search(_ctx(db, PERSONA[task]), dict(inp, pageSize=1000))["files"]}
        if task != "T015":
            got &= base
        if got == plat:
            res["exact"] += 1
        else:
            res["differ"] += 1
            if len(res["examples"]) < 10:
                res["examples"].append({"task": task, "input": inp, "only_platform": sorted(plat - got)[:5],
                                        "only_sim": sorted(got - plat)[:5]})
    return res


def self_test():
    assert norm_term(' "Data  Processing" ') == "data processing"
    assert _files('{"result": "{\\"files\\": [], \\"totalCount\\": 0}"}') == {"files": [], "totalCount": 0}
    assert _files("Error: x") is None
    doc = json.load(open(OUT))
    terms = doc["universes"][UNIVERSE]["terms"]
    assert "tools" in terms and "f_7b5b5148a0e433d177b559" in terms["tools"], "observed extra base file for 'tools'"
    assert terms.get("data processing") == [], "the platform returned no base file for 'data processing'"
    print(f"drive_oracle self-test: PASS ({len(terms)} terms from {doc['universes'][UNIVERSE]['calls']} saved calls)")
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--build", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--db")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    if not (a.build or a.check):
        ap.print_help()
        return 0
    import make_run
    db, made = a.db, False
    if not db:
        db, made = make_run.scratch_clone("v52"), True
    try:
        if a.build:
            n, t, nz = build(db)
            print(f"wrote {OUT}: {n} saved calls, {t} terms ({nz} with extra base files)")
        if a.check:
            r = check(db)
            print(json.dumps(r, indent=1))
    finally:
        if made:
            make_run.drop_scratch(db)
    return 0


if __name__ == "__main__":
    sys.exit(main())
