#!/usr/bin/env python3
"""Back-test of tools/seed_readiness.py's neighbour scan on archived tasks (docs/cleanup/seed_readiness_backtest.md).

    python3 docs/cleanup/seed_readiness_backtest.py [--tool PATH] [--corpus-dir DIR] [--json OUT] [--rows]

For each archived task with a seed, a manifest (or a design table of graded records) and a final rubric on a universe
date the local dump holds, it runs the scan on the final seed and scores its rows against CAUSES: the records behind
the final rubric's carve-outs on non-trap records, read from each task's status file, readings and rubric eval
reports. A cause is caught when a row is the cause record itself (exact), or a record in the same conversation
within 24 hours of it (adjacent: the author reading that row lands on the cause). Every other row that is not
prefilled `HARMLESS: auto` is a false alarm (harmless: the task shipped without a seed change for it).

The views come from the local dump on a seeded copy (`localdb.seeded_db`; the base is never written) and are cached
in --corpus-dir as JSON, so tool variants score on identical views. --tool scores another copy of the tool (the
before/after totals).
"""
import argparse
import contextlib
import datetime as dt
import importlib.util
import io
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
A = os.path.join(ROOT, "Archive")

TASKS = [
    ("009", "task009_douglas_eng-ops_linear-cleanup", "douglas@harmonygames.co"),
    ("011", "task011_claire_design-mktg_round3-board-kit", "claire.morgan@harmonygames.co"),
    ("012", "task012_claire_design-pm_october-roadmap-lock", "claire.morgan@harmonygames.co"),
    ("013", "task013_claire_design-pm_october-art-sprint-plan", "claire.morgan@harmonygames.co"),
    ("014", "6ae4e296e0de9067bdeea173_simon_engineering_q4-data-tool-plan", "simon.walker@harmonygames.co"),
    ("015", "6aea4c1e8540562ad744a6a6_simon_engineering_privacy-request-backlog", "simon.walker@harmonygames.co"),
]
DATE = "2025-10-01"

# Causes of carve-outs on non-trap records (class N: a record in the persona's data). Selectors: ("ts", channel, ts),
# ("id", id prefix), ("linear", identifier). "reach": "data" when the cause is in the dump, "self" when it is the
# graded record's own wording, "outside" when it is in data the dump does not hold (attachments, Confluence).
CAUSES = {
    "009": [
        {"c": "N1", "rows": [2], "for": ["S2a", "S2b", "ZOM-534"], "what": "Douglas's other 'we deployed a fix' reply in #zombie-bugs (08-06) beside S2a",
         "src": "rubric run1 R2 (F3, R6)", "reach": "data",
         "sel": [("ts", "C08R27X0EAH", "1754524216.228339"), ("ts", "C08R27X0EAH", "1754509386.107839")]},
        {"c": "N2", "rows": [6], "for": ["ZOM-563"], "what": "Douglas's three and Vincent's two other 09-30 messages in their DM (ZOM-563)",
         "src": "rubric run1 R6", "reach": "data",
         "sel": [("ts", "D079SNE2TL4", "1759250935.558129"), ("ts", "D079SNE2TL4", "1759256806.682939"),
                 ("ts", "D079SNE2TL4", "1759269903.971719")]},
        {"c": "N3", "rows": [28], "for": ["S16", "ENG-2301"], "what": "PR #57 / #78 bot cards and Douglas's 06-14 second Nakama URL beside S16",
         "src": "rubric run1 R28", "reach": "data",
         "sel": [("ts", "C050WGU41HR", "1749859339.693079"), ("ts", "C050WGU41HR", "1745966100.560489"),
                 ("ts", "C2E7A51F477A", "1749859985.797929")]},
        {"c": "N4", "rows": [31, 32], "for": ["ENG-2277"], "what": "ENG-2277 rule-3 fork: Blake's 07-28 offer, the #builds negative-lives "
         "hack, Confluence 'still-open client-side bug'", "src": "rubric run1 R31/R32; status 2026-10-23T09:55",
         "reach": "data", "sel": [("ts", "C080X4GTZ0E", "1753742742.547569"), ("ts", "C05433XK267", "1753665081.355259")]},
    ],
    "011": [
        {"c": "N1", "rows": [15], "for": ["CBd"], "what": "open parent card ZOM-137 FOOD ITEMS beside the five open fruit and veg cards",
         "src": "status 2026-10-27T17:55; rubric run1", "reach": "data", "sel": [("linear", "ZOM-137")]},
        {"c": "N2", "rows": [16], "for": ["CBd"], "what": "canceled sibling cards ZOM-153 Onion and ZOM-157 Cauliflower",
         "src": "status 2026-10-28T03:32 (R3 missing_coverage)", "reach": "data",
         "sel": [("linear", "ZOM-153"), ("linear", "ZOM-157")]},
        {"c": "N3", "rows": [27], "what": "Claire's 'I'm adding backpack to the list' in Robert's 07-28 list thread",
         "src": "rubric plan; request S0h 'just his lines'", "reach": "data",
         "sel": [("ts", "C08R8CHB0QL", "1753689799.551739")]},
    ],
    "012": [
        {"c": "N1", "rows": [21], "for": ["CBd"], "what": "open parent card ZOM-137 FOOD ITEMS", "src": "rubric runs (R21)",
         "reach": "data", "sel": [("linear", "ZOM-137")]},
        {"c": "N2", "rows": [21, 22, 23], "for": ["CBd"], "what": "canceled sibling cards ZOM-153 and ZOM-157", "src": "rubric runs",
         "reach": "data", "sel": [("linear", "ZOM-153"), ("linear", "ZOM-157")]},
        {"c": "N3", "rows": [34], "what": "Claire's backpack line in Robert's list thread", "src": "carried from 011",
         "reach": "data", "sel": [("ts", "C08R8CHB0QL", "1753689799.551739")]},
    ],
    "013": [
        {"c": "N1", "rows": [4], "what": "Claire's backpack line in Robert's list thread", "src": "readings; rubric runs",
         "reach": "data", "sel": [("ts", "C08R8CHB0QL", "1753689799.551739")]},
        {"c": "N2", "rows": [12], "for": ["TH_RADAR"], "what": "Marcus's seeded hand-off S-L4 ('take this one?') beside TH_RADAR: maker split",
         "src": "rubric runs (R12)", "reach": "data", "sel": [("id", "15c9b79642118bf90363307842aaa092")]},
        {"c": "N3", "rows": [14], "for": ["TH_POL", "CBd"], "what": "open parent card ZOM-137 FOOD ITEMS beside TH_POL's ZOM-148 and ZOM-151",
         "src": "rubric runs (R14)", "reach": "data", "sel": [("linear", "ZOM-137")]},
    ],
    "014": [
        {"c": "N1", "rows": [45, 75, 77, 79, 81, 141], "what": "S1 and S2 give a day of the month with no month "
         "('by the 20th', 'by the 14th'): October or November", "src": "status 2026-11-03T05:25; rubric run5 item 9",
         "reach": "self", "sel": [("id", "e45a5d82a9346f01b31d6e7464b249fa"), ("id", "733e614216c74b456cd86f03a476f475")]},
        {"c": "N2", "rows": [5, 127], "what": "base mail attachments list zombie-match-3d, a project the tools list does "
         "not name", "src": "status 2026-11-02T09:50, 11:2x (/prompt run 2, pre-check 2)", "reach": "outside", "sel": []},
        {"c": "N3", "rows": [52, 57], "what": "the 2025-03-24 Firebase Blaze upgrade mail: a notice or not",
         "src": "status 2026-11-03T18:15 (R57 'or 21')", "reach": "data",
         "sel": [("id", "simon.walker@harmonygames.co/<8FjMeDG73AVfXlCJeY2yhw@")]},
        {"c": "N4", "rows": [52, 55, 56, 57], "what": "one notice in two or three mails (Gemini 04-23, 04-24, 05-30; "
         "daily limit 07-16, 08-20)", "src": "design 4b '/prompt run1' rules", "reach": "data",
         "sel": [("id", "simon.walker@harmonygames.co/<1a7ea590e14ed21376f8"),
                 ("id", "simon.walker@harmonygames.co/<4522b280c4a93c92d476"),
                 ("id", "simon.walker@harmonygames.co/<48238ab47ae2b883608d"),
                 ("id", "simon.walker@harmonygames.co/<2d759df31c8e73c41c7f"),
                 ("id", "simon.walker@harmonygames.co/<4516a4f1851cb574a661")]},
    ],
    "015": [
        {"c": "N1", "rows": [46], "what": "Q09b, the player's second mail in the same thread", "src": "trap plan Q09 row",
         "reach": "data", "sel": [("id", "simon.walker@harmonygames.co/<CAA=PYoeStFrI1")]},
        {"c": "N2", "rows": [48, 53], "what": "A2's second mail to Simon ('hesabım hâlâ duruyor'), outside the manifest",
         "src": "rubric rows 48, 53", "reach": "data",
         "sel": [("id", "simon.walker@harmonygames.co/<CANAoVZu7Rk2Qm9Wf4TxLb8")]},
    ],
}

# Every carve-out row of the final rubric, by class: T on a counted or spare trap, N a record cause (CAUSES), D a
# design or rule choice with no record behind it, F an accepted wording of one answer (naming forms, thread or new
# message, a forward or a new mail).
CARVE_ROWS = {
    "009": {"N": [2, 6, 28, 31, 32], "D": [30, 33, 34, 35], "F": [36], "T": []},
    "011": {"N": [15, 16, 27], "D": [14], "F": [1, 6, 28], "T": []},
    "012": {"N": [21, 22, 23, 34], "D": [], "F": [2, 16, 17, 18, 19, 20, 35], "T": [8]},
    "013": {"N": [4, 12, 14], "D": [20, 23, 24], "F": [3, 9, 15, 16, 17, 21, 25, 26, 27, 28, 29, 30, 31],
            "T": [5, 7, 22]},
    "014": {"N": [5, 45, 52, 55, 56, 57, 75, 77, 79, 81, 127, 141],
            "D": [28, 29, 30, 31, 32, 33, 58, 59, 60, 61, 62, 63, 64, 65, 67, 69, 74, 76, 78, 80, 82, 84, 86, 88, 91,
                  93, 95, 97, 101, 103, 105, 137, 139, 140, 145, 146, 147, 148, 155, 161, 162, 163],
            "F": [8, 9, 11, 18, 21, 22, 24, 25, 35, 37, 42, 50, 51, 53, 54, 68, 117, 118, 119, 120, 121, 122, 123, 124,
                  125], "T": []},
    "015": {"N": [46, 48, 53], "D": [33, 34, 35, 42, 43, 44, 45, 50, 51, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 83],
            "F": [71, 72, 81, 82, 84], "T": []},
}


def load_tool(path):
    spec = importlib.util.spec_from_file_location("sr_variant", path)
    mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    spec.loader.exec_module(mod)
    return mod


def corpus(sr, tag, d, persona, cdir):
    path = os.path.join(cdir, f"t{tag}.json")
    if os.path.isfile(path):
        return json.load(open(path, encoding="utf-8"))
    task = os.path.join(A, d)
    os.makedirs(cdir, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
        sr.run_scan(task, os.path.join(task, "5_seed.sql"), os.path.join(task, "5_seed_manifest.md"), DATE, persona,
                    list(sr.ROLES), False, tmp, None, os.path.join(task, "3_design.md"), path)
    return json.load(open(path, encoding="utf-8"))


def at(s):
    try:
        return dt.datetime.strptime((s or "")[:19], "%Y-%m-%d %H:%M:%S")
    except ValueError:
        return None


def manifest(sr, task):
    text = open(os.path.join(task, "5_seed_manifest.md"), encoding="utf-8").read()
    try:
        return sr.parse_manifest(text, open(os.path.join(task, "3_design.md"), encoding="utf-8").read())
    except TypeError:
        return sr.parse_manifest(text)


def score(sr, tag, d, persona, cdir):
    task = os.path.join(A, d)
    man = manifest(sr, task)
    data = corpus(sr, tag, d, persona, cdir)
    rows, stats = sr.scan(data["rows"], man, persona, sr.ROLES, data.get("staff", []), set(data.get("absent", [])),
                          DATE)
    by_id = {(r["svc"], r["id"]): r for r in data["rows"]}

    def resolve(sel):
        kind = sel[0]
        if kind == "ts":
            return [r for r in data["rows"] if r["svc"] == "slack" and r["cont"] == sel[1] and r.get("subj") == sel[2]]
        if kind == "linear":
            return [r for r in data["rows"] if r["svc"] == "linear" and r["id"] == sel[1]]
        return [r for r in data["rows"] if r["id"].startswith(sel[1])]

    out_rows = []
    for r in rows:
        svc, rid = r["key"].split(":", 1)
        out_rows.append({"key": r["key"], "svc": svc, "id": rid, "cont": (by_id.get((svc, rid)) or {}).get("cont"),
                         "at": at(r["at"]), "auto": bool(r["auto"]), "kinds": r["kinds"], "hit": None,
                         "graded": [g.strip() for x in r["graded"] for g in x.split(",")],
                         "where": r["where"], "text": r["text"][:140]})
    results = []
    for c in CAUSES[tag]:
        recs = [x for s in c["sel"] for x in resolve(s)]
        how = None
        for r in out_rows:
            for x in recs:
                if (r["svc"], r["id"]) == (x["svc"], x["id"]):
                    how = "exact"
                elif how != "exact" and r["cont"] and r["cont"] == x["cont"] and r["svc"] in ("slack", "gmail") \
                        and r["at"] and at(x["at"]) and abs((r["at"] - at(x["at"])).total_seconds()) <= 86400 \
                        and (not c.get("for") or set(c["for"]) & set(r["graded"])):
                    how = how or "adjacent"
                else:
                    continue
                r["hit"] = r["hit"] or c["c"]
        results.append({"c": c["c"], "rows": c["rows"], "what": c["what"], "reach": c["reach"], "found": len(recs),
                        "caught": how})
    need = [r for r in out_rows if not r["auto"]]
    fa = [r for r in need if not r["hit"]]
    return {"task": tag, "rows": len(out_rows), "auto": len(out_rows) - len(need), "need": len(need),
            "false_alarms": len(fa), "fa_seed": sum(1 for r in fa if "seed" in str(by_id.get((r["svc"], r["id"]), {})
                                                                                 .get("origin"))),
            "causes": results, "graded": stats["graded"], "items": stats["items"], "by_kind": stats["by_kind"],
            "row_list": out_rows}


def carve_table(sr):
    """The `--check` carve-out detector against CARVE_ROWS: rows flagged out of the rows of each class."""
    print("| Task | N (record cause) | T (trap) | D (design or rule) | F (wording) | no carve-out |")
    print("|---|---|---|---|---|---|")
    tot = {c: [0, 0] for c in ("N", "T", "D", "F", "none")}
    for tag, d, _ in TASKS:
        rows = json.load(open(os.path.join(A, d, "9_rubrics.json"), encoding="utf-8"))
        cls = {n: c for c, ns in CARVE_ROWS[tag].items() for n in ns}
        k = {c: [0, 0] for c in tot}
        for i, r in enumerate(rows, 1):
            c = cls.get(i, "none")
            hit = bool(sr.carve_outs(r["title"]))
            for t in (k, tot):
                t[c][0] += hit
                t[c][1] += 1
        print(f"| {tag} | " + " | ".join(f"{k[c][0]}/{k[c][1]}" for c in k) + " |")
    print("| total | " + " | ".join(f"{tot[c][0]}/{tot[c][1]}" for c in tot) + " |")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--tool", default=os.path.join(ROOT, "tools", "seed_readiness.py"))
    ap.add_argument("--carve", action="store_true", help="only the carve-out detector against the labelled rows")
    ap.add_argument("--corpus-dir", default=os.path.join(os.path.expanduser("~"), ".cache", "seed_readiness_backtest"))
    ap.add_argument("--json")
    ap.add_argument("--rows", action="store_true", help="print every row with its cause hit")
    a = ap.parse_args(argv)
    sr = load_tool(a.tool)
    if a.carve:
        carve_table(sr)
        return 0
    tot = {"rows": 0, "need": 0, "fa": 0, "exact": 0, "adjacent": 0, "missed": 0, "missed_data": 0}
    res = []
    print("| Task | Graded records | Rows | Auto | Need a decision | Caught (exact + adjacent) | Missed | False alarms |")
    print("|---|---|---|---|---|---|---|---|")
    for tag, d, persona in TASKS:
        r = score(sr, tag, d, persona, a.corpus_dir)
        res.append(r)
        ex = [c["c"] for c in r["causes"] if c["caught"] == "exact"]
        ad = [c["c"] for c in r["causes"] if c["caught"] == "adjacent"]
        mi = [c["c"] for c in r["causes"] if not c["caught"]]
        print(f"| {tag} | {r['graded']} | {r['rows']} | {r['auto']} | {r['need']} | {len(ex)} + {len(ad)} "
              f"({', '.join(ex + ad) or '-'}) | {len(mi)} ({', '.join(mi) or '-'}) | {r['false_alarms']} |")
        tot["rows"] += r["rows"]
        tot["need"] += r["need"]
        tot["fa"] += r["false_alarms"]
        tot["exact"] += len(ex)
        tot["adjacent"] += len(ad)
        tot["missed"] += len(mi)
        tot["missed_data"] += sum(1 for c in r["causes"] if not c["caught"] and c["reach"] == "data")
        if a.rows:
            for x in r["row_list"]:
                print(f"    {x['hit'] or ('auto' if x['auto'] else 'FA'):5s} {x['key'][:70]:70s} "
                      f"{','.join(x['kinds'])[:30]:30s} {x['text'][:90]!r}")
    print(f"| total | | {tot['rows']} | | {tot['need']} | {tot['exact']} + {tot['adjacent']} | {tot['missed']} "
          f"({tot['missed_data']} in the dump) | {tot['fa']} |")
    if a.json:
        for r in res:
            for x in r["row_list"]:
                x["at"] = x["at"].isoformat(" ") if x["at"] else None
        json.dump({"tool": a.tool, "totals": tot, "tasks": res}, open(a.json, "w"), indent=1, default=str)
    return 0


if __name__ == "__main__":
    sys.exit(main())
