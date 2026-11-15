#!/usr/bin/env python3
"""beacon_check: does a seeded decider light a counter the agent can see? The tool for docs/BANK.md §4's beacon check (B4; pipeline P-13).

    python3 tools/beacon_check.py --base B.sql [--base B2 ...] --seed S.sql [...] (--deciders D.json | --manifest M.md)
                                  [--localdb DATE | --pools DIR | --channel-stats C.json] [--listed ID ...]
    python3 tools/beacon_check.py --before before.json --after after.json (--deciders D.json | --manifest M.md) [...]
    python3 tools/beacon_check.py --self-test

It replays the mock base alone and the base plus seed (`tools/seed_replay/beacon_dump.mjs`, local PGlite), and for the
host of every counted or graded decider compares what a listing shows before and after:
- Slack: the host root's `reply_count`, `reply_users_count` and `latest_reply`. A reply that turns a bare root (0
  replies) into a thread FAILs in a thread-poor channel (B4) and WARNs in a thread-rich one, since a new thread marker
  is what counter-following runs open (task 011's practice since v1.6: replies only under roots that already have
  replies). A reply under a root that already had replies PASSes. A top-level decider shows no counter.
- GitHub and Linear: the record's comment count (issue and PR comments, review comments; Linear comments). 0 to 1 FAILs
  on a record the request lists (`--listed`) or in a repository or team where few records carry comments (task L1_005
  fix10: `comments: 1` on #82 and #38, 0 on every other issue, read by every run), and WARNs otherwise.
A decider whose host is itself seeded (an ask or stop thread) is skipped. Thread-rich means at least 20% of the
channel's roots threaded and at least 20 threaded roots (provisional: B4 names no number; task 011's `#zombie-art` had
147 of 482). Channel shares come from the local dump (`--localdb <date>`, exact for every channel;
docs/v3/LOCAL_DUMP.md), the saved channel dumps (`--pools`), a JSON map (`--channel-stats`), or else UNVERIFIED, which
is a stop. Exit 1 on any FAIL or UNVERIFIED.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
DUMP = os.path.join(HERE, "seed_replay", "beacon_dump.mjs")
RICH_SHARE, RICH_MIN = 0.20, 20


def dump(bases, seeds, out):
    cmd = ["node", DUMP] + sum([["--base", b] for b in bases], []) + sum([["--seed", s] for s in seeds], [])
    r = subprocess.run(cmd + ["--out", out], capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"beacon_dump failed: {r.stderr.strip() or r.stdout.strip()}")
    return json.load(open(out))


def manifest_deciders(path, roles):
    """Rows of a build_seed manifest table: | name | role | `id` | ts | `channel` | sender | parent | time | len |."""
    out = []
    for line in open(path, encoding="utf-8"):
        cells = [c.strip().strip("`") for c in line.strip().strip("|").split("|")]
        if len(cells) >= 7 and cells[1] in roles and re.fullmatch(r"[0-9a-f]{32}", cells[2]):
            out.append({"name": cells[0], "status": cells[1], "service": "slack", "id": cells[2],
                        "ts": cells[3], "channel": cells[4]})
    return out


def channel_stats_from_localdb(date):
    """Roots and threaded roots of every Slack channel in the loaded base (tools/localdb.py), exact."""
    import localdb
    rows = localdb.run_sql("SELECT channel_id AS ch, count(*)::text AS roots, "
                           "count(*) FILTER (WHERE reply_count > 0)::text AS threaded "
                           "FROM slack.slack_messages WHERE thread_parent_id IS NULL GROUP BY channel_id", date)
    return {r["ch"]: {"roots": int(r["roots"]), "threaded": int(r["threaded"]), "source": f"local base {date}"}
            for r in rows}


def channel_stats_from_pools(folder, channel=None):
    try:
        from pool_check import Pools
    except ImportError:
        raise SystemExit("--pools needs tools/pool_check.py (pipeline-update branch); use --localdb <date> instead")
    msgs = Pools(folder, default_channel=channel).dump()["msgs"]
    st = {}
    for m in msgs.values():
        if Pools.is_reply(m):
            continue
        if not m["ch"]:
            continue
        c = st.setdefault(m["ch"], {"roots": 0, "threaded": 0, "source": f"pools dump {os.path.basename(folder)}"})
        c["roots"] += 1
        c["threaded"] += m["rc"] > 0
    return st


def rich(stats):
    return stats["roots"] and stats["threaded"] / stats["roots"] >= RICH_SHARE and stats["threaded"] >= RICH_MIN


def find_slack(snap, d):
    if d.get("id") in snap["slack"]:
        return snap["slack"][d["id"]]
    for m in snap["slack"].values():
        if m["ts"] == d.get("ts") and (not d.get("channel") or m["ch"] == d["channel"]):
            return m
    return None


def check(before, after, deciders, chan_stats, listed):
    rows = []
    listed = set(listed or [])

    def add(d, verdict, why):
        rows.append((verdict, d.get("name", d.get("id")), d.get("status", ""), why))

    for d in deciders:
        svc = d.get("service", "slack")
        if svc == "slack":
            m = find_slack(after, d)
            if not m:
                add(d, "UNVERIFIED", "manifest record not found in base + seed (the seed never writes it or deletes "
                                     "it later: a stale manifest?)")
                continue
            if not m["parent"]:
                add(d, "PASS", "top-level message: no counter")
                continue
            host_after = after["slack"].get(m["parent"])
            host_before = before["slack"].get(m["parent"])
            if host_before is None:
                add(d, "SKIP", f"host {m['parent']} is seeded (an ask or stop thread)")
                continue
            rc0 = host_before["rc"]
            rc1 = (host_after or host_before)["rc"]
            change = (f"host {host_before['ts']} rc {rc0}->{rc1}, ru {host_before['ru']}->{(host_after or {}).get('ru')}"
                      f", latest_reply {host_before['lr']}->{(host_after or {}).get('lr')}")
            if rc0 > 0:
                add(d, "PASS", change + " (already a thread)")
                continue
            st = chan_stats.get(m["ch"])
            if not st:
                add(d, "UNVERIFIED", change + f": bare root turns into a thread; no thread share for {m['ch']}")
            elif rich(st):
                add(d, "WARN", change + f": bare root turns into a thread in a thread-rich channel "
                                        f"({st['threaded']}/{st['roots']} roots threaded); B4 allows it, the marker is new")
            else:
                add(d, "FAIL", change + f": bare root turns into a thread in a thread-poor channel "
                                        f"({st['threaded']}/{st['roots']} roots threaded) (B4)")
            continue
        key, recs, cmap = ("gh", "gh", "gh_comments") if svc == "github" else ("lin", "lin", "lin_comments")
        rec_id = d.get("record") or after[cmap].get(d.get("id"))
        if not rec_id:
            add(d, "UNVERIFIED", f"{svc} manifest record {d.get('id')} not found in base + seed (a stale manifest?)")
            continue
        b, a = before[recs].get(rec_id), after[recs].get(rec_id)
        if b is None:
            add(d, "SKIP", f"record {rec_id} is seeded")
            continue
        n0, n1 = b["comments"], (a or b)["comments"]
        group = "repo" if svc == "github" else "team"
        peers = [r for r in before[recs].values() if r.get(group) == b.get(group)]
        with_c = sum(1 for r in peers if r["comments"] > 0)
        change = f"{rec_id} comments {n0}->{n1}; {with_c}/{len(peers)} records in its {group} have comments"
        if n0 > 0 or n1 == n0:
            add(d, "PASS", change)
        elif rec_id in listed:
            add(d, "FAIL", change + ": 0->1 on a record the request lists")
        elif not peers or with_c / len(peers) < RICH_SHARE:
            add(d, "FAIL", change + f": 0->1 where few records carry comments")
        else:
            add(d, "WARN", change + ": 0->1, the count is new")
    return rows


def report(rows):
    lines = [f"  {v:10} {n:12} {s:8} {why}" for v, n, s, why in rows]
    bad = sum(1 for v, *_ in rows if v in ("FAIL", "UNVERIFIED"))
    warn = sum(1 for v, *_ in rows if v == "WARN")
    lines.append(f"BEACON CHECK: {'FAIL' if bad else 'PASS'} ({bad} fail or unverified, {warn} warn, {len(rows)} deciders)")
    return bad, lines


def self_test():
    fails = []

    def expect(name, rows, want):
        got = [(r[1], r[0]) for r in rows]
        if got != want:
            fails.append(f"{name}: got {got}, want {want}")

    def slack(rows):
        return {r[0]: dict(id=r[0], ts=r[1], ch=r[2], parent=r[3], rc=r[4], ru=r[4] and 1, lr=None) for r in rows}

    poor = [("r%d" % i, "17500000%02d.0" % i, "C1", None, 0, ) for i in range(20)]
    poor[0] = ("r0", "1750000000.0", "C1", None, 2)
    before = {"slack": slack(poor + [("x", "1750000099.0", "C2", None, 3), ("y", "1750000098.0", "C2", None, 0)]),
              "gh": {}, "gh_comments": {}, "lin": {}, "lin_comments": {}}
    after = json.loads(json.dumps(before))
    after["slack"]["r5"]["rc"] = 1
    after["slack"]["d1"] = dict(id="d1", ts="1750001000.0", ch="C1", parent="r5", rc=0, ru=0, lr=None)
    after["slack"]["x"]["rc"] = 4
    after["slack"]["d2"] = dict(id="d2", ts="1750001001.0", ch="C2", parent="x", rc=0, ru=0, lr=None)
    after["slack"]["y"]["rc"] = 1
    after["slack"]["d3"] = dict(id="d3", ts="1750001002.0", ch="C2", parent="y", rc=0, ru=0, lr=None)
    after["slack"]["d4"] = dict(id="d4", ts="1750001003.0", ch="C1", parent=None, rc=0, ru=0, lr=None)
    after["slack"]["ask"] = dict(id="ask", ts="1750001004.0", ch="C1", parent=None, rc=1, ru=1, lr=None)
    after["slack"]["d5"] = dict(id="d5", ts="1750001005.0", ch="C1", parent="ask", rc=0, ru=0, lr=None)
    stats = {"C1": {"roots": 20, "threaded": 1}, "C2": {"roots": 100, "threaded": 30}}
    dec = [{"name": n, "id": n} for n in ("d1", "d2", "d3", "d4", "d5")]
    expect("slack (011-style bare root in a thread-poor channel fails)", check(before, after, dec, stats, []),
           [("d1", "FAIL"), ("d2", "PASS"), ("d3", "WARN"), ("d4", "PASS"), ("d5", "SKIP")])
    expect("slack with no channel share is UNVERIFIED", check(before, after, dec[:1], {}, []), [("d1", "UNVERIFIED")])

    gh = {f"repo#{i}": dict(id=f"repo#{i}", repo="repo", kind="issue", comments=0) for i in range(30, 90)}
    gh["other#1"] = dict(id="other#1", repo="other", kind="pr", comments=2)
    for i in range(2, 12):
        gh[f"other#{i}"] = dict(id=f"other#{i}", repo="other", kind="pr", comments=1 if i < 6 else 0)
    b = {"slack": {}, "gh": gh, "gh_comments": {}, "lin": {}, "lin_comments": {}}
    a = json.loads(json.dumps(b))
    for rec, cid in (("repo#82", "c82"), ("repo#38", "c38"), ("other#1", "o1"), ("other#9", "o9")):
        a["gh"][rec]["comments"] += 1
        a["gh_comments"][cid] = rec
    dec = [{"name": c, "service": "github", "id": c} for c in ("c82", "c38", "o1", "o9")]
    expect("github (L1_005 fix10 #82 and #38 fail)", check(b, a, dec, {}, ["repo#82"]),
           [("c82", "FAIL"), ("c38", "FAIL"), ("o1", "PASS"), ("o9", "WARN")])
    m = os.path.join(tempfile.mkdtemp(), "m.md")
    open(m, "w").write("| TH_POL | decider | `59c2fac62d5737c9d017dc89ba9547c6` | 1752941291.923509 | `C08R8CHB0QL` | robert"
                       " | 1752790834.824279 | 2025-07-19 16:08:11+00 | 73 |\n| A-R1 | ask | `80f58564c5d987020766152451007e1a`"
                       " | 1 | `C1` | x | - | t | 1 |\n")
    got = manifest_deciders(m, {"decider", "graded"})
    if [g["name"] for g in got] != ["TH_POL"] or got[0]["channel"] != "C08R8CHB0QL":
        fails.append(f"manifest parse: {got}")
    if fails:
        print("self-test: FAIL")
        for f in fails:
            print("  " + f)
        return 1
    print("self-test: PASS")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--base", action="append", default=[])
    ap.add_argument("--seed", action="append", default=[])
    ap.add_argument("--before")
    ap.add_argument("--after")
    ap.add_argument("--deciders", help="JSON: a list of {name, status, service, id | ts+channel | record}")
    ap.add_argument("--manifest", help="a build_seed manifest; its decider and graded rows")
    ap.add_argument("--roles", default="decider,graded")
    ap.add_argument("--localdb", metavar="DATE", help="thread shares of every channel from the local dump for this "
                                                       "universe date (tools/localdb.py), exact")
    ap.add_argument("--pools", help="saved pool results with the channel dump (P3), for thread shares")
    ap.add_argument("--pools-channel", help="channel id of a legacy dump that does not name its channel (pf_3)")
    ap.add_argument("--channel-stats", help='JSON: {"C...": {"roots": n, "threaded": m}}')
    ap.add_argument("--listed", nargs="*", default=[], help="record ids the request lists (GitHub or Linear)")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    if a.self_test:
        return self_test()
    if a.deciders:
        dec = json.load(open(a.deciders))
        dec = dec["deciders"] if isinstance(dec, dict) else dec
    elif a.manifest:
        dec = manifest_deciders(a.manifest, set(a.roles.split(",")))
    else:
        ap.error("--deciders or --manifest is required")
    if a.before and a.after:
        before, after = json.load(open(a.before)), json.load(open(a.after))
    elif a.base and a.seed:
        tmp = tempfile.mkdtemp()
        before = dump(a.base, [], os.path.join(tmp, "before.json"))
        after = dump(a.base, a.seed, os.path.join(tmp, "after.json"))
    else:
        ap.error("--base and --seed, or --before and --after, are required")
    stats = {}
    if a.localdb:
        stats.update(channel_stats_from_localdb(a.localdb))
    if a.pools:
        stats.update(channel_stats_from_pools(a.pools, a.pools_channel))
    if a.channel_stats:
        stats.update(json.load(open(a.channel_stats)))
    rows = check(before, after, dec, stats, a.listed)
    bad, lines = report(rows)
    for ch, st in sorted(stats.items()):
        if any(ch == (find_slack(after, d) or {}).get("ch") for d in dec if d.get("service", "slack") == "slack"):
            lines.insert(0, f"  channel {ch}: {st['threaded']}/{st['roots']} roots threaded "
                            f"({'thread-rich' if rich(st) else 'thread-poor'}; {st.get('source', 'given')})")
    print("\n".join(lines))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
