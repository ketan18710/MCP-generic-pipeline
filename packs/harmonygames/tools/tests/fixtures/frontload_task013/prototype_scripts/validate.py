"""validate: do the front-load prototype's results reproduce what task 013's later rounds measured?

    python3 task/qc/frontload_proto/validate.py

Reads task/queries/proto_frontload/pf_*.result.json and recomputes, from them alone, the answers rounds 4-8
saved: per-sender word counts (b_word), #zombie-art lengths (f_len, f_jlen), Vincent's DM style and hours
(d_vin, e_vin_hours), language share (c_lang), daily activity (d_act), #zombie-art day counts and day lists
(b_cnt, b_day), sender volume after a date (j_vol zart=), and every thread, root and host read (c_thr, d_thr,
k_thr, e_root, i_jul). Each check prints MATCH / DIFF counts and the first differences. The kill conditions
K-PF.1 to K-PF.6 are in task/queries/proto_frontload/README.md.
"""
import collections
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
SENDERS = ["0002", "0005", "0009", "0012", "0016", "0026", "0033", "0038"]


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


def saved(rel):
    rows = load(os.path.join(Q, rel))
    if rows is None:
        sys.exit(f"missing saved result {rel}")
    return rows


def single_token(pat):
    p = pat.replace("\\m", "").replace("\\M", "").replace("\\y", "")
    return not re.search(r"[ '\-/]|\\s|\\\.|\.\{|\.\*|\.\+", p)


def py_regex(pat):
    return re.compile(pat.replace("\\m", "^").replace("\\M", "$").replace("\\y", r"\b"))


class Report:
    def __init__(self):
        self.lines = []
        self.verdicts = {}

    def say(self, s=""):
        self.lines.append(s)
        print(s)


def check_vocab(rep):
    rep.say("== VOCAB (pf_1a-c) against every saved b_word")
    voc = collections.defaultdict(dict)
    msgs, ntok = {}, {}
    trunc = []
    missing = []
    for f in sorted(glob.glob(os.path.join(PF, "pf_1*.result.json"))):
        rows = load(f)
        if rows is None:
            missing.append(os.path.basename(f))
            continue
        for r in rows:
            if r["sec"] == "a_control" and r["k"].startswith("msgs_365d"):
                msgs[r["k"].split()[1]] = int(r["v"])
            elif r["sec"] == "a_tokens":
                ntok[r["k"].split()[1]] = int(r["v"])
            elif r["sec"] == "b_voc":
                u = r["k"].split()[0]
                head, _, lst = str(r["v"]).partition(" | ")
                items = [x.rsplit(":", 1) for x in lst.split(" ") if ":" in x]
                if len(items) != int(head):
                    trunc.append((r["k"], int(head), len(items)))
                for tok, n in items:
                    voc[u][tok] = int(n)
    if missing:
        rep.say(f"  not saved yet: {', '.join(missing)}")
    for u in sorted(ntok):
        got = len(voc[u])
        rep.say(f"  {u}: {msgs.get(u, '?')} messages, {ntok[u]} distinct tokens, {got} parsed"
                + ("" if got == ntok[u] else "  <-- SHORT"))
    if trunc:
        rep.say(f"  TRUNCATED cells: {trunc[:5]}")
    old = {}
    for rel in ["recon_t13_r4/r4_1_words_a.result.json", "recon_t13_r4/r4_2_words_b.result.json"]:
        for r in saved(rel):
            if r["sec"] == "a_control" and r["k"].startswith("msgs_365d"):
                old[r["k"].split()[1]] = int(r["v"])
    moved = {u: (old[u], msgs[u]) for u in old if u in msgs and old[u] != msgs[u]}
    rep.say(f"  msgs_365d against round 4: {'same for all' if not moved else 'MOVED ' + str(moved)}")
    rep.verdicts["K-PF.3"] = "fired" if moved else "not fired"

    agree = disagree = phrase = 0
    exact = 0
    diffs = []
    drift = []
    files = ["recon_t13_r4/r4_1_words_a", "recon_t13_r4/r4_2_words_b", "recon_t13_r5/r5_1_words_c",
             "recon_t13_r6/r6_1a_words_a", "recon_t13_r6/r6_1b_words_b", "recon_t13_r6/r6b_1_words_silence",
             "recon_t13_r7/r7_1_words", "recon_t13_r8/r8_1_words"]
    for rel in files:
        for r in saved(rel + ".result.json"):
            if r["sec"] != "b_word":
                continue
            u, _, pat = r["k"].partition(" ")
            if u not in voc:
                continue
            if not single_token(pat):
                phrase += 1
                continue
            rx = py_regex(pat)
            derived = sum(n for t, n in voc[u].items() if rx.search(t))
            was = int(r["v"])
            if (derived > 0) == (was > 0):
                agree += 1
                exact += derived == was
                if was and derived != was:
                    drift.append((derived / was, f"{u} {pat!r} saved {was} table {derived}"))
            else:
                disagree += 1
                diffs.append(f"{os.path.basename(rel)} {u} {pat!r}: saved {was}, table {derived}")
    rep.say(f"  single-word b_word items: {agree + disagree}; zero/non-zero agree {agree}, disagree {disagree};"
            f" exact count {exact}; multi-word skipped {phrase}")
    for d in diffs[:15]:
        rep.say("    DIFF " + d)
    if drift:
        drift.sort()
        below = sum(1 for r, _ in drift if r < 1)
        rep.say(f"  non-exact counts: {len(drift)} ({below} below saved, {len(drift) - below} above);"
                f" ratio table/saved min {drift[0][0]:.2f}, median {drift[len(drift) // 2][0]:.2f},"
                f" max {drift[-1][0]:.2f}")
        for r, s in drift[:3] + drift[-3:]:
            rep.say(f"    {r:.2f} {s}")
    if agree + disagree:
        rep.verdicts["K-PF.4"] = "PASS" if disagree == 0 else f"{disagree} to explain"


def parse_prof(rows):
    out = {}
    for r in rows:
        if r["sec"] == "c_prof":
            out[r["k"]] = dict(x.split("=", 1) for x in r["v"].split())
    return out


def check_profile(rep):
    rep.say("== PROFILE (pf_2) against r6_4b, r4_3, r6_4a, r6_1b")
    rows = load(os.path.join(PF, "pf_2_profile.result.json"))
    if rows is None:
        rep.say("  not saved yet")
        return
    prof = parse_prof(rows)
    m = d = 0
    old = [r.get("v", r.get("?column?")) for r in saved("recon_t13_r6/r6_4b_lengths.result.json")]
    keys = ["0005 allchan_root"] + [f"{u} zart_{k}" for u in SENDERS for k in ("rep", "root")]
    for k, v in zip(keys, old):
        p = prof.get(k)
        mine = f"{p['n']} p50={p['p50']} p75={p['p75']} p90={p['p90']}" if p else "absent"
        if mine == v:
            m += 1
        else:
            d += 1
            rep.say(f"    DIFF f_len {k}: saved {v!r}, profile {mine!r}")
    rep.say(f"  f_len/f_jlen (17 rows, mapped by ORDER BY as K-R6.1 records): match {m}, diff {d}")

    r43 = {(r["sec"], r["k"]): r["v"] for r in saved("recon_t13_r4/r4_3_slots_hosts_profile.result.json")}
    p = prof.get("0012 dmc")
    sv = dict(x.split("=", 1) for x in r43[("d_vin", "style dm_claire")].split())
    if p:
        n = int(p["n"])
        mine = {"n": str(n)}
        for f in ("lower", "curly", "straight", "mention"):
            mine[f] = f"{int(p[f]) / n:.2f}"
        same = all(mine[f] == sv[f] for f in mine)
        rep.say(f"  d_vin dm_claire: saved {sv}, profile {mine}: {'MATCH' if same else 'DIFF'}")
    hrs = {r["k"]: r["v"] for r in rows if r["sec"] == "d_hours"}
    same = hrs.get("0012") == r43[("e_vin_hours", "utc")]
    rep.say(f"  e_vin_hours: {'MATCH' if same else 'DIFF saved ' + r43[('e_vin_hours', 'utc')] + ' profile ' + str(hrs.get('0012'))}")

    act = {}
    for r in rows:
        if r["sec"] == "f_act":
            u, mo = r["k"].split()
            for x in r["v"].split():
                dd, rest = x.split("=", 1)
                n, span = rest.split("@")
                act[f"{u} {mo}-{dd}"] = f"{n} {span}"
    m = d = 0
    for r in saved("recon_t13_r6/r6_4a_slots.result.json"):
        if r["sec"] == "d_act":
            if act.get(r["k"]) == r["v"]:
                m += 1
            else:
                d += 1
                if d <= 5:
                    rep.say(f"    DIFF d_act {r['k']}: saved {r['v']!r}, profile {act.get(r['k'])!r}")
    rep.say(f"  d_act: match {m}, diff {d}")

    for r in saved("recon_t13_r6/r6_1b_words_b.result.json"):
        if r["sec"] == "c_lang":
            u = r["k"].split()[0]
            a, b = prof.get(f"{u} zart_root", {}), prof.get(f"{u} zart_rep", {})
            n = int(a.get("n", 0)) + int(b.get("n", 0))
            asc = int(a.get("ascii", 0)) + int(b.get("ascii", 0))
            mine = f"{n} msgs, ascii_only={asc}"
            rep.say(f"  c_lang {u}: saved {r['v']!r}, profile {mine!r}: {'MATCH' if mine == r['v'] else 'DIFF'}")

    size = [(r["k"], r["v"]) for r in rows if r["sec"] == "a_size"]
    tot = 0
    for k, v in size:
        rep.say(f"  a_size {k}: {v}")
        if k >= "2025-06":
            tot += int(v.split()[0])
    rep.say(f"  member-visible messages 2025-06-01 to the clock: {tot}")
    rep.verdicts["K-PF.6"] = ("window dump feasible" if tot <= 7500 else "window dump too large; token table instead")


def load_dump():
    msgs = {}
    counts = {}
    for f in sorted(glob.glob(os.path.join(PF, "pf_3*.result.json"))):
        rows = load(f)
        if rows is None:
            continue
        got = 0
        for r in rows:
            if r["sec"] == "a_control":
                counts[os.path.basename(f)] = int(r["v"])
            if r["sec"] != "d_msg":
                continue
            got += 1
            head, _, rest = r["v"].partition(" | ")
            dt, tm, u, p, rc, ru, lr = head.split(" ")
            text = re.sub(r" \[files: [^\]]*\]$", "", rest)
            files = re.search(r"\[files: ([^\]]*)\]$", rest)
            msgs[r["k"]] = dict(ts=r["k"], day=dt, tm=tm, u=u, tl=p[2:], rc=int(rc[3:]), ru=int(ru[3:]),
                                lr=lr[3:], text=text, files=files.group(1) if files else "")
        counts[os.path.basename(f) + " parsed"] = got
    return msgs, counts


def is_reply(m):
    return m["tl"] not in ("-", m["ts"])


def check_dump(rep):
    rep.say("== DUMP_ZART (pf_3a-b) against b_cnt, b_day, j_vol, thread and root reads")
    msgs, counts = load_dump()
    if not msgs:
        rep.say("  not saved yet")
        return
    rep.say(f"  rows: {counts}")
    by_day = collections.defaultdict(list)
    for m in msgs.values():
        by_day[m["day"]].append(m)
    tally = collections.Counter()

    def rec(sec, ok, msg):
        tally[(sec, ok)] += 1
        if not ok and tally[(sec, False)] <= 4:
            rep.say(f"    DIFF {sec}: {msg}")

    for r in saved("recon_t13_r6/r6_4a_slots.result.json"):
        if r["sec"] == "b_cnt":
            ms = by_day.get(r["k"], [])
            mine = f"{len(ms)} all, {sum(1 for m in ms if not is_reply(m))} top"
            rec("b_cnt r6_4a", mine == r["v"], f"{r['k']} saved {r['v']!r} dump {mine!r}")
    for r in saved("recon_t13_r7/r7_2_tokens_days.result.json"):
        if r["sec"] == "b_cnt":
            mine = str(len(by_day.get(r["k"], [])))
            rec("b_cnt r7_2", mine == r["v"], f"{r['k']} saved {r['v']} dump {mine}")

    for rel in ["recon_t13_r4/r4_3_slots_hosts_profile", "recon_t13_r6/r6_4a_slots"]:
        for r in saved(rel + ".result.json"):
            if r["sec"] == "b_day" and r["k"].startswith("C08R8CHB0QL"):
                day = r["k"].split()[1]
                ms = sorted(by_day.get(day, []), key=lambda m: m["ts"])
                mine = f"{len(ms)} | " + ", ".join(f"{m['tm']} {m['u']}{'r' if is_reply(m) else ''}" for m in ms)
                rec("b_day " + os.path.basename(rel)[:4], mine == r["v"], f"{day} counts saved {r['v'][:12]!r} dump {mine[:12]!r}")

    for rel in ["recon_t13_r6/r6_3b_people", "recon_t13_r7/r7_2_tokens_days", "recon_t13_r8/r8_2_tokens"]:
        for r in saved(rel + ".result.json"):
            if r["sec"] != "j_vol":
                continue
            u, _, when = r["k"].partition(" after ")
            when = when if " " in when else when + " 00:00"
            cut = when.replace(" ", "T") + (":00" if len(when) == 16 else "")
            n = sum(1 for m in msgs.values() if m["u"] == u and f"{m['day']}T{m['tm']}" > cut)
            was = re.search(r"zart=(\d+)", r["v"]).group(1)
            rec("j_vol zart " + os.path.basename(rel)[:4], str(n) == was, f"{r['k']} saved {was} dump {n}")

    def norm(t):
        return re.sub(r"\s+", " ", t).strip()

    def thread_row(sec, ts, v):
        m = msgs.get(ts)
        if not m:
            rec(sec, False, f"{ts} not in dump")
            return
        hm = re.match(r"(\d\d-\d\d) (\d\d:\d\d:\d\d) (\S+)", v)
        if hm:
            ok = hm.group(1) == m["day"][5:] and hm.group(2) == m["tm"] and hm.group(3) == m["u"]
            body = v.partition(" | ")[2]
            body = re.sub(r" ?\[file [^\]]*\]$", "", body)
            ok = ok and norm(m["text"]).startswith(norm(body)[: max(0, len(norm(body)) - 1)])
            rec(sec, ok, f"{ts} saved {v[:70]!r} dump {m['day'][5:]} {m['tm']} {m['u']} | {m['text'][:40]!r}")

    for rel, sec in [("recon_t13_r4/r4_3_slots_hosts_profile", "c_thr"), ("recon_t13_r5/r5_2_alias_host", "d_thr"),
                     ("recon_t13_r6/r6_3a_hosts", "d_thr"), ("recon_t13_r6/r6_3c_candidate_threads", "k_thr"),
                     ("recon_t13_r6/r6b_2_threads_brian", "k_thr")]:
        for r in saved(rel + ".result.json"):
            if r["sec"] == sec:
                thread_row(f"{sec} {os.path.basename(rel)[:5]}", r["k"].split()[-1], r["v"])

    for r in saved("recon_t13_r6/r6_3a_hosts.result.json"):
        if r["sec"] == "e_root":
            ts = r["k"].split()[0]
            m = msgs.get(ts)
            sv = dict(x.split("=", 1) for x in r["v"].split(" files=")[0].split() if "=" in x)
            sv_files = r["v"].split(" files=", 1)[1] if " files=" in r["v"] else "-"
            if not m:
                rec("e_root r6_3a", False, f"{ts} not in dump")
                continue
            f1 = m["files"].split("; ")[0] if m["files"] else "-"
            files_ok = (sv_files == "-" and not m["files"]) or (sv_files != "-" and sv_files in m["files"])
            ok = (str(m["rc"]) == sv["rc"] and str(m["ru"]) == sv["ru"] and m["lr"] == sv["lr"]
                  and sv["top"] == "true" and not is_reply(m) and files_ok)
            rec("e_root r6_3a", ok, f"{ts} saved {r['v']!r} dump rc={m['rc']} ru={m['ru']} lr={m['lr']} files={f1}")
    for r in saved("recon_t13_r7/r7_3_reads.result.json"):
        if r["sec"] == "e_root":
            m = msgs.get(r["k"])
            hm = re.match(r"(\S+) rc=(\d+) lr=(\S+) \| ", r["v"])
            ok = bool(m and hm and m["u"] == hm.group(1) and str(m["rc"]) == hm.group(2) and m["lr"] == hm.group(3))
            if ok:
                body = norm(r["v"].split(" | ", 1)[1].rsplit(" | files=", 1)[0])
                ok = norm(m["text"]).startswith(body[: max(0, len(body) - 1)])
            rec("e_root r7_3", ok, f"{r['k']} saved {r['v'][:60]!r}")
    for r in saved("recon_t13_r6/r6_3b_people.result.json"):
        if r["sec"] == "i_jul":
            m = msgs.get(r["k"])
            hm = re.match(r"rc=(\d+) lr=(\S+)", r["v"])
            ok = bool(m and hm and str(m["rc"]) == hm.group(1) and m["lr"] == hm.group(2))
            rec("i_jul r6_3b", ok, f"{r['k']} saved {r['v'][:40]!r}")

    total_ok = sum(v for (s, ok), v in tally.items() if ok)
    total_bad = sum(v for (s, ok), v in tally.items() if not ok)
    for sec in sorted({s for s, _ in tally}):
        rep.say(f"  {sec:22} match {tally[(sec, True)]:4}  diff {tally[(sec, False)]}")
    rep.say(f"  all dump checks: match {total_ok}, diff {total_bad}")
    rep.verdicts["K-PF.5"] = "PASS" if total_bad == 0 else f"{total_bad} to explain"


def main():
    rep = Report()
    check_vocab(rep)
    rep.say()
    check_profile(rep)
    rep.say()
    check_dump(rep)
    rep.say()
    rep.say("Verdicts: " + ", ".join(f"{k} {v}" for k, v in sorted(rep.verdicts.items())))
    out = "validate_report.txt" if PF == os.path.join(Q, "proto_frontload") else "validate_report_mock.txt"
    with open(os.path.join(HERE, out), "w") as f:
        f.write("\n".join(rep.lines) + "\n")


if __name__ == "__main__":
    main()
