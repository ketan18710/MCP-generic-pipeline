#!/usr/bin/env python3
"""Golden test for the local hg MCP server: replay recorded platform calls and compare outputs.

  HG_DB=hg_2025_10_01_s783b62fb HG_PERSONA=claire.morgan@harmonygames.co \
    python3 core/sim/golden.py core/sim/golden_016.json [--tool NAME] [--show N] [--out report.json]

Only calls made before the run's first write are replayed (later reads may see the run's own writes). Calls whose
recorded output was cut by the client ("exceeds maximum allowed tokens") are skipped. Classes per call:
EXACT (same JSON), IDS (same record ids in the same order), SET (same ids, other order), PARTIAL (some overlap),
MISS (no overlap or wrong shape), SHAPE (no record ids on either side, same top-level keys, different content: not a
match), ERRMATCH (both errors), ERRDIFF (one side an error), UNIMPL (the tool is not implemented).
The STRICT line is the number to report: EXACT plus ERRMATCH over every replayable call, unimplemented ones included.
Record id keys are ID_KEYS plus the pack's sim.id_keys (project.json).
"""
import argparse, collections, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import registry  # noqa: E402

ID_KEYS = ("ts", "id", "Id", "identifier", "message_id", "messageId", "email_id", "threadId", "file_id", "event_id",
           "contact_id", "key", "name")
try:
    import pack as _pack
    ID_KEYS = ID_KEYS + tuple(_pack.load().get("sim", {}).get("id_keys", []))
except SystemExit:
    pass


def parse_recorded(s):
    if "exceeds maximum allowed tokens" in s[:200]:
        return None, None
    try:
        o = json.loads(s)
    except Exception:
        return None, None
    if isinstance(o, list) and o and isinstance(o[0], dict) and "text" in o[0]:
        try:
            return json.loads(o[0]["text"]), False
        except Exception:
            return None, None
    if isinstance(o, dict) and set(o) == {"result"} and isinstance(o["result"], str):
        try:
            return json.loads(o["result"]), False
        except Exception:
            return o["result"], False
    return o, True  # a bare JSON object is the platform's error form


def ids(o, acc=None):
    """The sequence of record ids found in lists of dicts, depth first."""
    acc = [] if acc is None else acc
    if isinstance(o, dict):
        for v in o.values():
            ids(v, acc)
    elif isinstance(o, list):
        for it in o:
            if isinstance(it, dict):
                k = next((it[k] for k in ID_KEYS if k in it and isinstance(it[k], (str, int))), None)
                if k is not None:
                    acc.append(str(k))
            ids(it, acc)
    return acc


def norm(o):
    return json.dumps(o, sort_keys=True)


def classify(exp, exp_err, got, got_err):
    if exp_err or got_err:
        return "ERRMATCH" if exp_err and got_err else "ERRDIFF"
    if norm(exp) == norm(got):
        return "EXACT"
    a, b = ids(exp), ids(got)
    if a == b:
        return "IDS"
    if a and set(a) == set(b):
        return "SET"
    if set(a) & set(b):
        return "PARTIAL"
    if not a and not b and isinstance(exp, dict) and isinstance(got, dict) and set(exp) == set(got):
        return "SHAPE"
    return "MISS"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("corpus", nargs="+")
    ap.add_argument("--tool", action="append")
    ap.add_argument("--show", type=int, default=0, help="print N mismatches per tool")
    ap.add_argument("--out")
    a = ap.parse_args()
    cases = []
    for p in a.corpus:
        cases += [c for c in json.load(open(p)) if c.get("before_write")]
    by = collections.defaultdict(collections.Counter)
    bad = collections.defaultdict(list)
    for c in cases:
        name = c["tool"]
        if a.tool and name not in a.tool:
            continue
        exp, exp_err = parse_recorded(c["output"])
        if exp is None:
            by[name]["SKIP"] += 1
            continue
        if name not in registry.TOOLS:
            by[name]["UNIMPL"] += 1
            continue
        if c.get("db"):
            os.environ["HG_DB"] = c["db"]
        if c.get("persona"):
            os.environ["HG_PERSONA"] = c["persona"]
        try:
            got = registry.TOOLS[name](dict(c["input"]))
            got_err = False
        except registry.ToolError as e:
            got, got_err = e.payload, True
        except Exception as e:
            got, got_err = {"exception": repr(e)[:300]}, True
        k = classify(exp, exp_err, got, got_err)
        by[name][k] += 1
        if k not in ("EXACT", "IDS", "ERRMATCH"):
            bad[name].append({"input": c["input"], "class": k, "expected": exp, "got": got})
    good = ("EXACT", "IDS", "ERRMATCH")
    tot_ok = tot = 0
    allc = collections.Counter()
    for cnt in by.values():
        allc.update(cnt)
    for name, cnt in sorted(by.items(), key=lambda kv: -sum(kv[1].values())):
        n = sum(v for k, v in cnt.items() if k not in ("SKIP", "UNIMPL"))
        ok = sum(cnt[k] for k in good)
        tot += n; tot_ok += ok
        rate = f"{ok}/{n} = {ok / n:.0%}" if n else "-"
        print(f"{name:45s} {rate:16s} {dict(cnt)}")
        for b in bad[name][: a.show]:
            print("   IN ", json.dumps(b["input"])[:300])
            print("   EXP", json.dumps(b["expected"])[:400])
            print("   GOT", json.dumps(b["got"])[:400])
    print(f"TOTAL replayed {tot}, matching {tot_ok} ({tot_ok / tot:.0%})" if tot else "TOTAL 0")
    strict_n = tot + allc["UNIMPL"]
    strict_ok = allc["EXACT"] + allc["ERRMATCH"]
    print(f"STRICT exact {strict_ok}/{strict_n} ({strict_ok / strict_n:.1%}) over every replayable call; "
          f"IDS {allc['IDS']}, SET {allc['SET']}, PARTIAL {allc['PARTIAL']}, SHAPE {allc['SHAPE']}, MISS {allc['MISS']}, "
          f"ERRDIFF {allc['ERRDIFF']}, UNIMPL {allc['UNIMPL']}, cut outputs skipped {allc['SKIP']}" if strict_n else "STRICT 0")
    if a.out:
        json.dump({k: v for k, v in bad.items()}, open(a.out, "w"), indent=1, default=str)


if __name__ == "__main__":
    main()
