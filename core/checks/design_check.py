#!/usr/bin/env python3
"""Design check before seeding: traps are priced from measurements, spread across access paths, and not wall-heavy.

  python3 core/checks/design_check.py <task>/design.json [--max-wall-share 0.3333] [--max-partials-per-path 1]
design.json: {"rubric_points": N, "traps": [{"id", "access_path", "weight", "miss_rate", "rate_source"}]}
- every trap names a rate_source: a bank entry id with evidence on this model, or a local probe report (never "paper");
- a trap with miss_rate above 0.85 is a WALL; walls may carry at most max_wall_share of the planned loss;
- at most max_partials_per_path partial traps (0.3-0.85) on one access path (misses on one path move together);
- planned loss = sum(weight * miss_rate).
"""
import argparse, collections, json, sys


def check(d, max_wall, per_path):
    errs, traps = [], d.get("traps", [])
    loss = sum(t["weight"] * t["miss_rate"] for t in traps)
    wall = sum(t["weight"] * t["miss_rate"] for t in traps if t["miss_rate"] > 0.85)
    for t in traps:
        if not t.get("rate_source") or "paper" in str(t.get("rate_source")).lower():
            errs.append(f"{t['id']}: miss_rate has no measured source")
    paths = collections.Counter(t["access_path"] for t in traps if 0.3 <= t["miss_rate"] <= 0.85)
    for p, n in paths.items():
        if n > per_path:
            errs.append(f"access path {p!r} carries {n} partial traps (limit {per_path}): they fail together")
    if loss and wall / loss > max_wall:
        errs.append(f"walls carry {100 * wall / loss:.0f}% of the planned loss (limit {100 * max_wall:.0f}%)")
    return errs, loss, wall


def main(argv=None):
    ap = argparse.ArgumentParser(); ap.add_argument("design", nargs="?")
    ap.add_argument("--max-wall-share", type=float, default=1 / 3); ap.add_argument("--max-partials-per-path", type=int, default=1)
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    if a.self_test:
        good = {"rubric_points": 100, "traps": [{"id": "T1", "access_path": "notification-snippet", "weight": 3, "miss_rate": 1.0, "rate_source": "bank:P2"},
                                                {"id": "T2", "access_path": "dm", "weight": 5, "miss_rate": 0.6, "rate_source": "probe:x"},
                                                {"id": "T3", "access_path": "search-vocabulary", "weight": 5, "miss_rate": 0.5, "rate_source": "probe:y"},
                                                {"id": "T4", "access_path": "structured-scope", "weight": 5, "miss_rate": 0.5, "rate_source": "probe:z"}]}
        assert not check(good, 1 / 3, 1)[0]
        bad = {"traps": good["traps"] + [{"id": "T5", "access_path": "dm", "weight": 5, "miss_rate": 0.5, "rate_source": "paper"}]}
        assert len(check(bad, 1 / 3, 1)[0]) == 2
        print("self-test: PASS"); return 0
    d = json.load(open(a.design))
    errs, loss, wall = check(d, a.max_wall_share, a.max_partials_per_path)
    pts = d.get("rubric_points") or 0
    print(f"planned loss {loss:.1f} points" + (f" ({100 * loss / pts:.0f}% of {pts})" if pts else "") + f"; walls {wall:.1f}")
    for e in errs:
        print("ERROR", e)
    print(f"DESIGN CHECK: {'PASS' if not errs else 'FAIL'}")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
