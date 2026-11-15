"""depth_validate: does the member-window chunk table reproduce the search-depth counts rounds 6-8 measured?

    python3 task/qc/frontload_proto/depth_validate.py [--results <dir>]

Reads pf_4a (message times and senders, 06-01 to the clock, every channel Claire is in) and pf_4b-d (every
whitespace-delimited chunk with the messages it appears in; chunks in more than 300 messages carry daily
counts instead). For each saved c_tok item of r6_2c, r7_2 and r8_2 it rebuilds the newer-than-decider count:
exact when the pattern has no space and touches no daily-count chunk; otherwise a range (a phrase is bounded
by the messages holding all its words). It also rebuilds j_vol member_all and checks the < 50 decision
(K-R7.3 to K-R8.8) and the window share of the all-time count. Kill conditions K-PF.7 to K-PF.10 are in
task/queries/proto_frontload/README.md.
"""
import collections
import datetime
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
Q = os.path.abspath(os.path.join(HERE, "..", "..", "queries"))
PF = os.path.join(Q, "proto_frontload")
if "--results" in sys.argv:
    PF = os.path.abspath(sys.argv[sys.argv.index("--results") + 1])
EPOCH0 = 1748736000
DEEP = 50


def load(p):
    if not os.path.exists(p) or os.path.getsize(p) == 0:
        return None
    d = json.load(open(p))
    if isinstance(d, dict):
        for k in ("rows", "data", "result", "results"):
            if k in d:
                d = d[k]
                break
    return d


def epoch(s):
    s = s.strip()
    fmt = "%Y-%m-%d %H:%M" if " " in s else "%Y-%m-%d"
    return int(datetime.datetime.strptime(s, fmt).replace(tzinfo=datetime.timezone.utc).timestamp())


def load_times(out):
    rows = load(os.path.join(PF, "pf_4a_window_times.result.json"))
    if rows is None:
        sys.exit("pf_4a_window_times.result.json not saved")
    ep, us = [None], [None]
    total = None
    cur = EPOCH0
    for r in sorted((r for r in rows if r["sec"] == "b_time"), key=lambda r: r["k"]):
        head, _, lst = r["v"].partition(" | ")
        items = lst.split(",")
        if len(items) != int(head):
            out.append(f"  TRUNCATED b_time {r['k']}: {len(items)} of {head}")
        for x in items:
            g, _, u = x.partition("/")
            cur += int(g)
            ep.append(cur)
            us.append(u or None)
    for r in rows:
        if r["sec"] == "a_control":
            total = int(r["v"])
    return ep, us, total


def load_chunks(out):
    exact, daily = {}, {}
    totals = {}
    for f in sorted(glob.glob(os.path.join(PF, "pf_4[bcd]_*.result.json"))):
        rows = load(f)
        if rows is None:
            out.append(f"  not saved yet: {os.path.basename(f)}")
            continue
        want = got = 0
        for r in rows:
            if r["sec"] == "a_tokens":
                want = int(r["v"])
            elif r["sec"] == "a_control":
                totals[os.path.basename(f)] = int(r["v"])
            elif r["sec"] == "c_tok":
                head, _, lst = r["v"].partition(" | ")
                items = lst.split(" ") if lst else []
                if len(items) != int(head):
                    out.append(f"  TRUNCATED c_tok {r['k']!r}: {len(items)} of {head}")
                for it in items:
                    tok, _, l = it.partition("\t")
                    got += 1
                    if l.startswith("="):
                        dd = {}
                        for x in l.split(";", 1)[1].split(","):
                            day, _, k = x.partition("x")
                            dd[int(day)] = int(k)
                        daily[tok] = dd
                    else:
                        s, cur = set(), 0
                        for g in l.split(","):
                            cur += int(g)
                            s.add(cur)
                        exact[tok] = s
        out.append(f"  {os.path.basename(f)}: {got} chunks parsed of {want}" + ("" if got == want else "  <-- SHORT"))
    return exact, daily, totals


def pg2py(p):
    p = p.replace("''", "'")
    p = p.replace("\\m", r"(?<!\w)(?=\w)").replace("\\M", r"(?<=\w)(?!\w)").replace("\\y", r"\b")
    return re.compile(p)


def top_alternatives(p):
    out, depth, cur = [], 0, ""
    for ch in p:
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        if ch == "|" and depth == 0:
            out.append(cur)
            cur = ""
        else:
            cur += ch
    out.append(cur)
    return out


class Index:
    def __init__(self, exact, daily):
        self.exact, self.daily = exact, daily
        self.cache = {}

    def part(self, pat):
        if pat not in self.cache:
            rx = pg2py(pat)
            s, dl = set(), []
            for tok, ids in self.exact.items():
                if rx.search(tok):
                    s |= ids
            for tok, dd in self.daily.items():
                if rx.search(tok):
                    dl.append(dd)
            self.cache[pat] = (s, dl)
        return self.cache[pat]

    def query(self, pat):
        """(definite set, daily dicts, phrase upper-bound set, unknown phrase?)"""
        definite, daily, upper, unknown = set(), [], set(), False
        for alt in top_alternatives(pat):
            if re.search(r" |\\s", alt):
                parts = [x for x in re.split(r" |\\s\+?", alt) if x]
                sets = []
                for p in parts:
                    s, dl = self.part(p)
                    if not dl:
                        sets.append(s)
                if not sets:
                    unknown = True
                    continue
                upper |= set.intersection(*sets)
            else:
                s, dl = self.part(alt)
                definite |= s
                daily += dl
        return definite, daily, upper, unknown


def count_range(q, ep, cut):
    definite, daily, upper, unknown = q
    d = sum(1 for i in definite if ep[i] > cut)
    cday = (cut - EPOCH0) // 86400
    full = [sum(k for day, k in dd.items() if day > cday) for dd in daily]
    part = sum(k for dd in daily for day, k in dd.items() if day == cday)
    up = sum(1 for i in upper if ep[i] > cut and i not in definite)
    lo = max([d] + full)
    hi = d + sum(full) + part + up
    exact = not daily and not upper and not unknown
    return lo, (None if unknown else hi), exact


def saved_items():
    files = [("recon_t13_r6/r6_2c_tokens", "r6_2c"), ("recon_t13_r7/r7_2_tokens_days", "r7_2"),
             ("recon_t13_r8/r8_2_tokens", "r8_2")]
    out = []
    for rel, tag in files:
        sql = open(os.path.join(Q, rel + ".sql")).read()
        vals = {g: (r, dd) for g, r, dd in re.findall(r"\('(t\d\d)',\s*'((?:[^']|'')*)',\s*'([0-9: -]+)'\)", sql)}
        for row in load(os.path.join(Q, rel + ".result.json")):
            if row["sec"] != "c_tok":
                continue
            g = row["k"].split()[0]
            r, dd = vals[g]
            a = int(re.search(r"all=(\d+)", row["v"]).group(1))
            n = int(re.search(r"newer\w*=(\d+)", row["v"]).group(1))
            out.append((tag, g, r.replace("''", "'"), dd, a, n))
    return out


def main():
    lines = []
    say = lambda s="": (lines.append(s), print(s))
    notes = []
    ep, us, total = load_times(notes)
    exact, daily, totals = load_chunks(notes)
    say("== WINDOW TABLE (pf_4a-d)")
    for n in notes:
        say(n)
    say(f"  window messages: time map {total}, parsed {len(ep) - 1}; chunk files {sorted(set(totals.values()))}")
    say(f"  chunks: {len(exact)} with message lists, {len(daily)} with daily counts")
    idx = Index(exact, daily)

    say()
    say("== c_tok newer-than-decider (r6_2c, r7_2, r8_2)")
    stats = collections.Counter()
    for tag, g, r, dd, a, n in saved_items():
        cut = epoch(dd)
        q = idx.query(r)
        if cut < EPOCH0:
            lo, hi, ex = count_range(q, ep, EPOCH0 - 1)
            stats["out_of_window"] += 1
            say(f"  {tag} {g} {r!r} @{dd}: before the window; window count {lo}..{hi}, saved newer {n}")
            continue
        lo, hi, ex = count_range(q, ep, cut)
        if ex:
            stats["exact_items"] += 1
            stats["exact_match" if lo == n else "exact_diff"] += 1
        else:
            stats["range_items"] += 1
            stats["range_holds" if (lo <= n and (hi is None or n <= hi)) else "range_misses"] += 1
        sv = n < DEEP
        dv = "shallow" if hi is not None and hi < DEEP else "deep" if lo >= DEEP else "either"
        agree = (dv == "shallow" and sv) or (dv == "deep" and not sv)
        stats["decision_" + ("agree" if agree else "either" if dv == "either" else "DISAGREE")] += 1
        wlo, whi, _ = count_range(q, ep, EPOCH0 - 1)
        stats["older_hits_outside_window" if a > (whi if whi is not None else wlo) else "all_within_window"] += 1
        if a > 5 and whi is not None and whi <= 5:
            stats["bridge_needs_all_time"] += 1
        flag = "" if (ex and lo == n) or (not ex and agree) else "   <--"
        rng = f"{lo}" if ex else f"{lo}..{'?' if hi is None else hi}"
        say(f"  {tag} {g} {r[:28]!r:30} @{dd:16} saved newer {n:4} table {rng:9} {'exact' if ex else 'range'}"
            f"  <50: saved {'yes' if sv else 'no '} table {dv}{flag}")
    say("  " + ", ".join(f"{k} {v}" for k, v in sorted(stats.items())))

    say()
    say("== j_vol member_all (r6_3b, r7_2, r8_2)")
    m = d = 0
    for rel in ["recon_t13_r6/r6_3b_people", "recon_t13_r7/r7_2_tokens_days", "recon_t13_r8/r8_2_tokens"]:
        for row in load(os.path.join(Q, rel + ".result.json")):
            if row["sec"] != "j_vol":
                continue
            u, _, when = row["k"].partition(" after ")
            cut = epoch(when)
            got = sum(1 for i in range(1, len(ep)) if us[i] == u and ep[i] > cut)
            was = int(re.search(r"member_all=(\d+)", row["v"]).group(1))
            if got == was:
                m += 1
            else:
                d += 1
                say(f"    DIFF {os.path.basename(rel)} {row['k']}: saved {was}, table {got}")
    say(f"  match {m}, diff {d}")
    with open(os.path.join(HERE, "depth_validate_report.txt" if PF.endswith("proto_frontload")
                           else "depth_validate_report_mock.txt"), "w") as f:
        f.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
