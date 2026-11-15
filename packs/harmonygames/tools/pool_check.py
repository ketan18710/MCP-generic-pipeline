#!/usr/bin/env python3
"""pool_check: answer the standard recon questions offline from the front-load pools (pipeline update P-7).

    python3 tools/pool_check.py --pools DIR [--window-start YYYY-MM-DD] load
    python3 tools/pool_check.py --pools DIR word SENDER PATTERN
    python3 tools/pool_check.py --pools DIR depth PATTERN --after "YYYY-MM-DD HH:MM"
    python3 tools/pool_check.py --pools DIR volume SENDER --after "YYYY-MM-DD[ HH:MM]" [--channel C]
    python3 tools/pool_check.py --pools DIR day CHANNEL YYYY-MM-DD
    python3 tools/pool_check.py --pools DIR thread CHANNEL ROOT_TS
    python3 tools/pool_check.py --self-test

DIR holds the saved results of the pool pastes (docs/query_library/pools/, or the task 013 prototype's pf_* files):
word tables (P1/pf_1), the voice profile (P2/pf_2), container dumps (P3/pf_3), the member-window time map (P4a/pf_4a)
and chunk tables (P4b/pf_4b-d). Patterns are PostgreSQL regular expressions, matched as the old Explorer queries matched
them (`lower(text) ~ pattern`):
- load: parsed counts against each file's own count rows, so a cut or short result shows before anything is read.
- word: messages by SENDER in the 365-day word table whose words match; a pattern that spans words (a space, `\\s`, a
  `.*`, an escaped dot, or an apostrophe when the table split at apostrophes) is reported as not answerable.
- depth: member-visible messages newer than --after that match; exact when the pattern has no space and touches no
  chunk with daily counts, otherwise a range (a phrase is bounded by the messages holding all its words).
- volume: a sender's member-visible messages after a date (from the time map), or in one channel (from its dump or,
  with the new four-field time map, from the map).
- day / thread: the day list ("N | HH:MM:SS sender[r], ...") and every message of a thread, from the container dumps.

--self-test re-derives, through this API, every answer task 013's rounds 4-8 saved, from the fixture copies in
tools/tests/fixtures/frontload_task013/, and checks the match totals the prototype reports recorded.
"""
import argparse
import collections
import datetime
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FIXTURES = os.path.join(HERE, "tests", "fixtures", "frontload_task013", "queries")
DAILY_THRESHOLD = 300


def load(path):
    if not os.path.exists(path) or os.path.getsize(path) == 0:
        return None
    data = json.load(open(path))
    if isinstance(data, dict):
        for key in ("rows", "data", "result", "results"):
            if key in data:
                return data[key]
    return data


def epoch(text):
    text = text.strip()
    fmt = "%Y-%m-%d %H:%M" if " " in text else "%Y-%m-%d"
    return int(datetime.datetime.strptime(text, fmt).replace(tzinfo=datetime.timezone.utc).timestamp())


def pg_to_py(pattern):
    """A PostgreSQL ARE pattern as a Python regex for matching inside one word or chunk."""
    p = pattern.replace("''", "'")
    return p.replace("\\m", r"(?<!\w)(?=\w)").replace("\\M", r"(?<=\w)(?!\w)").replace("\\y", r"\b")


def top_alternatives(pattern):
    out, depth, cur = [], 0, ""
    for ch in pattern:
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


def spans_words(pattern, apostrophes_kept):
    p = pattern.replace("\\m", "").replace("\\M", "").replace("\\y", "")
    bad = r"[ \-/]|\\s|\\\.|\.\{|\.\*|\.\+"
    if not apostrophes_kept:
        bad += "|'"
    return bool(re.search(bad, p))


class Pools:
    """The saved pool results in one folder, loaded on first use."""

    def __init__(self, folder, default_channel=None, window_epoch=1748736000):
        self.folder = folder
        self.default_channel = default_channel
        self.window_epoch = window_epoch
        self._cache = {}

    def _files(self, *globs):
        out = []
        for g in globs:
            out += glob.glob(os.path.join(self.folder, g))
        return sorted(set(out))

    def _once(self, key, fn):
        if key not in self._cache:
            self._cache[key] = fn()
        return self._cache[key]

    # ---- word tables -------------------------------------------------------------------------------------
    def vocab(self):
        def build():
            voc, msgs, ntok, trunc = collections.defaultdict(dict), {}, {}, []
            for f in self._files("pf_1*.result.json", "P1*.result.json"):
                for r in load(f) or []:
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
            kept = any("'" in t or "\u2019" in t for words in voc.values() for t in words)
            return {"voc": voc, "msgs": msgs, "ntok": ntok, "trunc": trunc, "apostrophes_kept": kept}
        return self._once("vocab", build)

    def word(self, sender, pattern):
        v = self.vocab()
        if sender not in v["voc"]:
            return {"answerable": False, "why": f"no word table for sender {sender}"}
        if spans_words(pattern, v["apostrophes_kept"]):
            return {"answerable": False, "why": "the pattern spans words; the table answers single words"}
        rx = re.compile(pg_to_py(pattern))
        n = sum(c for t, c in v["voc"][sender].items() if rx.search(t))
        return {"answerable": True, "count": n,
                "note": "sum over matching words; 0 against non-zero is exact, a positive count may run high"}

    # ---- voice profile -----------------------------------------------------------------------------------
    def profile(self):
        def build():
            prof, hours, act, size = {}, {}, {}, []
            for f in self._files("pf_2*.result.json", "P2*.result.json"):
                for r in load(f) or []:
                    if r["sec"] == "c_prof":
                        key = r["k"].replace(" home_", " zart_")
                        prof[key] = dict(x.split("=", 1) for x in r["v"].split())
                    elif r["sec"] == "d_hours":
                        hours[r["k"]] = r["v"]
                    elif r["sec"] == "f_act":
                        u, mo = r["k"].split()
                        for x in r["v"].split():
                            dd, rest = x.split("=", 1)
                            n, span = rest.split("@")
                            act[f"{u} {mo}-{dd}"] = f"{n} {span}"
                    elif r["sec"] == "a_size":
                        size.append((r["k"], r["v"]))
            return {"prof": prof, "hours": hours, "act": act, "size": size}
        return self._once("profile", build)

    # ---- container dumps ---------------------------------------------------------------------------------
    def dump(self):
        def build():
            msgs, counts = {}, {}
            for f in self._files("pf_3*.result.json", "P3*.result.json"):
                rows = load(f) or []
                chan = next((r["k"] for r in rows if r["sec"] == "a_chan"), self.default_channel)
                got = 0
                for r in rows:
                    if r["sec"] == "a_control":
                        counts[os.path.basename(f)] = int(r["v"])
                    if r["sec"] != "d_msg":
                        continue
                    got += 1
                    head, _, rest = r["v"].partition(" | ")
                    dt, tm, u, p, rc, ru, lr = head.split(" ")
                    files = re.search(r"\[files: ([^\]]*)\]$", rest)
                    msgs[(chan, r["k"])] = dict(
                        ch=chan, ts=r["k"], day=dt, tm=tm, u=u, tl=p[2:], rc=int(rc[3:]), ru=int(ru[3:]),
                        lr=lr[3:], text=re.sub(r" \[files: [^\]]*\]$", "", rest),
                        files=files.group(1) if files else "")
                counts[os.path.basename(f) + " parsed"] = got
            return {"msgs": msgs, "counts": counts}
        return self._once("dump", build)

    @staticmethod
    def is_reply(m):
        return m["tl"] not in ("-", m["ts"])

    def day_messages(self, channel, date):
        return sorted((m for m in self.dump()["msgs"].values() if m["ch"] == channel and m["day"] == date),
                      key=lambda m: m["ts"])

    def day(self, channel, date):
        ms = self.day_messages(channel, date)
        return f"{len(ms)} | " + ", ".join(f"{m['tm']} {m['u']}{'r' if self.is_reply(m) else ''}" for m in ms)

    def thread(self, channel, root_ts):
        return sorted((m for m in self.dump()["msgs"].values()
                       if m["ch"] == channel and (m["ts"] == root_ts or m["tl"] == root_ts)), key=lambda m: m["ts"])

    def message(self, channel, ts):
        return self.dump()["msgs"].get((channel, ts))

    # ---- member-window time map and chunk tables ---------------------------------------------------------
    def times(self):
        def build():
            files = self._files("pf_4a*.result.json", "P4a*.result.json")
            rows = load(files[0]) if files else None
            if rows is None:
                return None
            chans = {}
            for r in rows:
                if r["sec"] == "b_chan":
                    chans[int(r["k"])] = r["v"]
            ep, us, ch, par = [None], [None], [None], [None]
            total = next((int(r["v"]) for r in rows if r["sec"] == "a_control"), None)
            trunc = []
            blocks = sorted((r for r in rows if r["sec"] == "b_time"), key=lambda r: r["k"])
            for r in blocks:
                head, _, lst = r["v"].partition(" | ")
                items = lst.split(",")
                if len(items) != int(head):
                    trunc.append((r["k"], len(items), int(head)))
                for x in items:
                    parts = x.split("/")
                    g = int(parts[0])
                    cur = (ep[-1] if len(ep) > 1 else self.window_epoch) + g
                    ep.append(cur)
                    us.append(parts[1] if len(parts) > 1 and parts[1] else None)
                    ch.append(chans.get(int(parts[2])) if len(parts) > 2 and parts[2] else None)
                    par.append(parts[3] if len(parts) > 3 else None)
            return {"ep": ep, "u": us, "ch": ch, "parent": par, "total": total, "trunc": trunc,
                    "four_field": bool(chans)}
        return self._once("times", build)

    def chunks(self):
        def build():
            exact, daily, notes, totals = {}, {}, [], {}
            for f in self._files("pf_4[bcd]_*.result.json", "P4b*.result.json"):
                rows = load(f)
                if rows is None:
                    notes.append(f"  not saved yet: {os.path.basename(f)}")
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
                            notes.append(f"  TRUNCATED c_tok {r['k']!r}: {len(items)} of {head}")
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
                notes.append(f"  {os.path.basename(f)}: {got} chunks parsed of {want}"
                             + ("" if got == want else "  <-- SHORT"))
            return {"exact": exact, "daily": daily, "notes": notes, "totals": totals, "parts": {}}
        return self._once("chunks", build)

    def report(self):
        """Load notes: parsed counts against each file's own count rows, and any truncated cell."""
        out = []
        v = self.vocab()
        for u in sorted(v["ntok"]):
            got = len(v["voc"][u])
            out.append(f"  word table {u}: {v['ntok'][u]} tokens, {got} parsed" + ("" if got == v["ntok"][u] else "  <-- SHORT"))
        out += [f"  TRUNCATED word cell {t}" for t in v["trunc"]]
        t = self.times()
        if t:
            out.append(f"  time map: {t['total']} messages, {len(t['ep']) - 1} parsed"
                       + ("" if t["total"] == len(t["ep"]) - 1 else "  <-- SHORT")
                       + ("; four-field (channel, parent)" if t["four_field"] else "; two-field"))
            out += [f"  TRUNCATED time block {x}" for x in t["trunc"]]
        out += self.chunks()["notes"]
        return out

    def _part(self, pat):
        c = self.chunks()
        if pat not in c["parts"]:
            rx = re.compile(pg_to_py(pat))
            s, dl = set(), []
            for tok, ids in c["exact"].items():
                if rx.search(tok):
                    s |= ids
            for tok, dd in c["daily"].items():
                if rx.search(tok):
                    dl.append(dd)
            c["parts"][pat] = (s, dl)
        return c["parts"][pat]

    def _query(self, pattern):
        definite, daily, upper, unknown = set(), [], set(), False
        for alt in top_alternatives(pattern):
            if re.search(r" |\\s", alt):
                sets = []
                for p in [x for x in re.split(r" |\\s\+?", alt) if x]:
                    s, dl = self._part(p)
                    if not dl:
                        sets.append(s)
                if not sets:
                    unknown = True
                    continue
                upper |= set.intersection(*sets)
            else:
                s, dl = self._part(alt)
                definite |= s
                daily += dl
        return definite, daily, upper, unknown

    def depth(self, pattern, after_epoch):
        """(low, high or None, exact) count of member-visible messages newer than after_epoch matching pattern."""
        ep = self.times()["ep"]
        definite, daily, upper, unknown = self._query(pattern)
        d = sum(1 for i in definite if ep[i] > after_epoch)
        cday = (after_epoch - self.window_epoch) // 86400
        full = [sum(k for day, k in dd.items() if day > cday) for dd in daily]
        part = sum(k for dd in daily for day, k in dd.items() if day == cday)
        up = sum(1 for i in upper if ep[i] > after_epoch and i not in definite)
        exact = not daily and not upper and not unknown
        return max([d] + full), (None if unknown else d + sum(full) + part + up), exact

    def volume(self, sender, after_epoch, channel=None):
        if channel is None:
            t = self.times()
            return sum(1 for i in range(1, len(t["ep"])) if t["u"][i] == sender and t["ep"][i] > after_epoch)
        t = self.times()
        if t and t["four_field"]:
            return sum(1 for i in range(1, len(t["ep"]))
                       if t["u"][i] == sender and t["ch"][i] == channel and t["ep"][i] > after_epoch)
        cut = datetime.datetime.fromtimestamp(after_epoch, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")
        return sum(1 for m in self.dump()["msgs"].values()
                   if m["ch"] == channel and m["u"] == sender and f"{m['day']}T{m['tm']}" > cut)


# ---- self-test: re-derive task 013's saved answers through the API -----------------------------------------
SENDERS = ["0002", "0005", "0009", "0012", "0016", "0026", "0033", "0038"]
HOME = "C08R8CHB0QL"


def self_test(fixtures=FIXTURES):
    pools = Pools(os.path.join(fixtures, "proto_frontload"), default_channel=HOME)

    def saved(rel):
        rows = load(os.path.join(fixtures, rel))
        if rows is None:
            sys.exit(f"missing fixture {rel}")
        return rows

    tally = collections.Counter()
    problems = []

    def rec(name, ok, detail):
        tally[(name, ok)] += 1
        if not ok and len(problems) < 12:
            problems.append(f"{name}: {detail}")

    # word tables: every single-word b_word item of rounds 4-8
    for rel in ["recon_t13_r4/r4_1_words_a", "recon_t13_r4/r4_2_words_b", "recon_t13_r5/r5_1_words_c",
                "recon_t13_r6/r6_1a_words_a", "recon_t13_r6/r6_1b_words_b", "recon_t13_r6/r6b_1_words_silence",
                "recon_t13_r7/r7_1_words", "recon_t13_r8/r8_1_words"]:
        for r in saved(rel + ".result.json"):
            if r["sec"] != "b_word":
                continue
            u, _, pat = r["k"].partition(" ")
            ans = pools.word(u, pat)
            if not ans["answerable"]:
                tally["word_skipped"] += 1
                continue
            was = int(r["v"])
            rec("word zero/non-zero", (ans["count"] > 0) == (was > 0), f"{u} {pat!r} saved {was} got {ans['count']}")
            tally["word_exact"] += ans["count"] == was

    # voice profile
    prof = pools.profile()
    keys = ["0005 allchan_root"] + [f"{u} zart_{k}" for u in SENDERS for k in ("rep", "root")]
    for k, v in zip(keys, [r.get("v", r.get("?column?")) for r in saved("recon_t13_r6/r6_4b_lengths.result.json")]):
        p = prof["prof"].get(k)
        rec("profile f_len", bool(p) and f"{p['n']} p50={p['p50']} p75={p['p75']} p90={p['p90']}" == v, f"{k} {v}")
    r43 = {(r["sec"], r["k"]): r["v"] for r in saved("recon_t13_r4/r4_3_slots_hosts_profile.result.json")}
    sv = dict(x.split("=", 1) for x in r43[("d_vin", "style dm_claire")].split())
    p = prof["prof"]["0012 dmc"]
    n = int(p["n"])
    rec("profile d_vin", str(n) == sv["n"] and all(f"{int(p[f]) / n:.2f}" == sv[f]
                                                     for f in ("lower", "curly", "straight", "mention")), str(sv))
    rec("profile hours", prof["hours"].get("0012") == r43[("e_vin_hours", "utc")], "e_vin_hours")
    for r in saved("recon_t13_r6/r6_4a_slots.result.json"):
        if r["sec"] == "d_act":
            rec("profile d_act", prof["act"].get(r["k"]) == r["v"], r["k"])
    for r in saved("recon_t13_r6/r6_1b_words_b.result.json"):
        if r["sec"] == "c_lang":
            u = r["k"].split()[0]
            a, b = prof["prof"].get(f"{u} zart_root", {}), prof["prof"].get(f"{u} zart_rep", {})
            mine = f"{int(a.get('n', 0)) + int(b.get('n', 0))} msgs, ascii_only={int(a.get('ascii', 0)) + int(b.get('ascii', 0))}"
            rec("profile c_lang", mine == r["v"], r["k"])

    # container dump: day counts, day lists, after-date volume, thread and root reads
    for r in saved("recon_t13_r6/r6_4a_slots.result.json"):
        if r["sec"] == "b_cnt":
            ms = pools.day_messages(HOME, r["k"])
            rec("dump b_cnt", f"{len(ms)} all, {sum(1 for m in ms if not pools.is_reply(m))} top" == r["v"], r["k"])
    for r in saved("recon_t13_r7/r7_2_tokens_days.result.json"):
        if r["sec"] == "b_cnt":
            rec("dump b_cnt", str(len(pools.day_messages(HOME, r["k"]))) == r["v"], r["k"])
    for rel in ["recon_t13_r4/r4_3_slots_hosts_profile", "recon_t13_r6/r6_4a_slots"]:
        for r in saved(rel + ".result.json"):
            if r["sec"] == "b_day" and r["k"].startswith(HOME):
                rec("dump b_day", pools.day(HOME, r["k"].split()[1]) == r["v"], r["k"])
    for rel in ["recon_t13_r6/r6_3b_people", "recon_t13_r7/r7_2_tokens_days", "recon_t13_r8/r8_2_tokens"]:
        for r in saved(rel + ".result.json"):
            if r["sec"] != "j_vol":
                continue
            u, _, when = r["k"].partition(" after ")
            zart = re.search(r"zart=(\d+)", r["v"]).group(1)
            rec("dump j_vol zart", str(pools.volume(u, epoch(when), channel=HOME)) == zart, r["k"])
            member = re.search(r"member_all=(\d+)", r["v"]).group(1)
            rec("window j_vol member_all", str(pools.volume(u, epoch(when))) == member, r["k"])

    def norm(t):
        return re.sub(r"\s+", " ", t).strip()

    for rel, sec in [("recon_t13_r4/r4_3_slots_hosts_profile", "c_thr"), ("recon_t13_r5/r5_2_alias_host", "d_thr"),
                     ("recon_t13_r6/r6_3a_hosts", "d_thr"), ("recon_t13_r6/r6_3c_candidate_threads", "k_thr"),
                     ("recon_t13_r6/r6b_2_threads_brian", "k_thr")]:
        for r in saved(rel + ".result.json"):
            if r["sec"] != sec:
                continue
            ts = r["k"].split()[-1]
            m = pools.message(HOME, ts)
            hm = re.match(r"(\d\d-\d\d) (\d\d:\d\d:\d\d) (\S+)", r["v"])
            body = re.sub(r" ?\[file [^\]]*\]$", "", r["v"].partition(" | ")[2])
            ok = bool(m and hm and hm.group(1) == m["day"][5:] and hm.group(2) == m["tm"] and hm.group(3) == m["u"]
                      and norm(m["text"]).startswith(norm(body)[: max(0, len(norm(body)) - 1)]))
            rec("dump thread reads", ok, f"{rel} {ts}")
    for r in saved("recon_t13_r6/r6_3a_hosts.result.json"):
        if r["sec"] == "e_root":
            m = pools.message(HOME, r["k"].split()[0])
            svr = dict(x.split("=", 1) for x in r["v"].split(" files=")[0].split() if "=" in x)
            sv_files = r["v"].split(" files=", 1)[1] if " files=" in r["v"] else "-"
            ok = bool(m) and (str(m["rc"]) == svr["rc"] and str(m["ru"]) == svr["ru"] and m["lr"] == svr["lr"]
                              and not pools.is_reply(m)
                              and ((sv_files == "-" and not m["files"]) or (sv_files != "-" and sv_files in m["files"])))
            rec("dump root counters", ok, r["k"])
    for r in saved("recon_t13_r7/r7_3_reads.result.json"):
        if r["sec"] == "e_root":
            m = pools.message(HOME, r["k"])
            hm = re.match(r"(\S+) rc=(\d+) lr=(\S+) \| ", r["v"])
            ok = bool(m and hm and m["u"] == hm.group(1) and str(m["rc"]) == hm.group(2) and m["lr"] == hm.group(3))
            if ok:
                body = norm(r["v"].split(" | ", 1)[1].rsplit(" | files=", 1)[0])
                ok = norm(m["text"]).startswith(body[: max(0, len(body) - 1)])
            rec("dump root counters", ok, r["k"])
    for r in saved("recon_t13_r6/r6_3b_people.result.json"):
        if r["sec"] == "i_jul":
            m = pools.message(HOME, r["k"])
            hm = re.match(r"rc=(\d+) lr=(\S+)", r["v"])
            rec("dump root counters", bool(m and hm and str(m["rc"]) == hm.group(1) and m["lr"] == hm.group(2)), r["k"])

    # member-window depth: every c_tok item of rounds 6-8 inside the window
    for rel in ["recon_t13_r6/r6_2c_tokens", "recon_t13_r7/r7_2_tokens_days", "recon_t13_r8/r8_2_tokens"]:
        sql = open(os.path.join(fixtures, rel + ".sql")).read()
        vals = {g: (rx, dd) for g, rx, dd in re.findall(r"\('(t\d\d)',\s*'((?:[^']|'')*)',\s*'([0-9: -]+)'\)", sql)}
        for r in saved(rel + ".result.json"):
            if r["sec"] != "c_tok":
                continue
            rx, dd = vals[r["k"].split()[0]]
            cut = epoch(dd)
            if cut < pools.window_epoch:
                tally["depth_before_window"] += 1
                continue
            n = int(re.search(r"newer\w*=(\d+)", r["v"]).group(1))
            lo, hi, exact = pools.depth(rx.replace("''", "'"), cut)
            if exact:
                tally["depth_exact"] += 1
                tally["depth_exact_equal"] += lo == n
            else:
                rec("depth range holds", lo <= n and (hi is None or n <= hi), f"{rel} {rx!r} saved {n} got {lo}..{hi}")
            shallow = n < 50
            side = "shallow" if hi is not None and hi < 50 else "deep" if lo >= 50 else "either"
            if side != "either":
                rec("depth same side of 50", (side == "shallow") == shallow, f"{rel} {rx!r} saved {n} got {lo}..{hi}")

    expected = {
        ("word zero/non-zero", True): 276, "word_exact": 219,
        ("profile f_len", True): 17, ("profile d_vin", True): 1, ("profile hours", True): 1,
        ("profile d_act", True): 268, ("profile c_lang", True): 2,
        ("dump b_cnt", True): 92, ("dump b_day", True): 30, ("dump j_vol zart", True): 22,
        ("window j_vol member_all", True): 22, ("dump thread reads", True): 420, ("dump root counters", True): 39,
        "depth_exact": 52, "depth_exact_equal": 49, ("depth range holds", True): 16,
        ("depth same side of 50", True): 67,
    }
    failed = [f"{k}: expected {v}, got {tally.get(k, 0)}" for k, v in expected.items() if tally.get(k, 0) != v]
    failed += new_format_checks()
    failed += [f"{key[0]}: {tally[key]} wrong" for key in list(tally)
               if isinstance(key, tuple) and key[1] is False and tally[key]]
    for k, v in expected.items():
        label = k if isinstance(k, str) else k[0]
        print(f"  {label:26} {tally.get(k, 0):4}  (expected {v})")
    for p in problems:
        print("    " + p)
    if failed:
        print("SELF-TEST FAIL\n  " + "\n  ".join(failed))
        return 1
    print("SELF-TEST PASS")
    return 0


def new_format_checks():
    """The P-2 formats: apostrophes kept in word tables, a four-field time map, a dump that names its channel."""
    import tempfile
    out = []
    with tempfile.TemporaryDirectory() as d:
        def put(name, rows):
            with open(os.path.join(d, name), "w") as f:
                json.dump(rows, f)
        put("P1_vocab.result.json", [
            {"sec": "a_control", "k": "msgs_365d 0002", "v": "3"},
            {"sec": "a_tokens", "k": "distinct_tokens 0002", "v": "2"},
            {"sec": "b_voc", "k": "0002 i", "v": "2 | i'll:2 it:1"}])
        put("P4a_window_times.result.json", [
            {"sec": "a_control", "k": "window_msgs", "v": "3"},
            {"sec": "b_chan", "k": "0001", "v": "C1"}, {"sec": "b_chan", "k": "0002", "v": "D1"},
            {"sec": "b_time", "k": "000", "v": "3 | 10/0002/1/,5/0002/2/,5/0016/1/2"}])
        put("P3_container_dump.result.json", [
            {"sec": "a_chan", "k": "C1", "v": "2"},
            {"sec": "a_control", "k": "rows_in_range", "v": "2"},
            {"sec": "d_msg", "k": "100.1", "v": "2025-06-01 00:00:10 0002 p=- rc=1 ru=1 lr=100.3 | root"},
            {"sec": "d_msg", "k": "100.3", "v": "2025-06-01 00:00:20 0016 p=100.1 rc=0 ru=0 lr=- | reply"}])
        p = Pools(d, window_epoch=epoch("2025-06-01"))
        w = p.word("0002", "i.ll")
        if not (w["answerable"] and w["count"] == 2):
            out.append(f"new format: apostrophe word not answered ({w})")
        if p.volume("0002", epoch("2025-06-01"), channel="C1") != 1:
            out.append("new format: four-field channel volume wrong")
        if p.times()["parent"][3] != "2":
            out.append("new format: parent back-reference not read")
        if p.day("C1", "2025-06-01") != "2 | 00:00:10 0002, 00:00:20 0016r":
            out.append(f"new format: day list wrong ({p.day('C1', '2025-06-01')})")
    print(f"  {'new formats (P-2)':26} {'ok' if not out else 'FAIL'}")
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--pools", help="folder of saved pool results")
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--default-channel", help="channel id for dumps saved without an a_chan row")
    ap.add_argument("--window-start", default="2025-06-01", help="the time map's WINDOW_START (default: task 013's)")
    ap.add_argument("--after")
    ap.add_argument("--channel")
    ap.add_argument("command", nargs="?")
    ap.add_argument("args", nargs="*")
    a = ap.parse_args(argv)
    if a.self_test:
        return self_test()
    if not a.pools or not a.command:
        ap.error("--pools and a command are required (or --self-test)")
    pools = Pools(a.pools, default_channel=a.default_channel, window_epoch=epoch(a.window_start))
    if a.command == "load":
        print("\n".join(pools.report()))
    elif a.command == "word":
        print(json.dumps(pools.word(a.args[0], a.args[1])))
    elif a.command == "depth":
        lo, hi, exact = pools.depth(a.args[0], epoch(a.after))
        print(json.dumps({"low": lo, "high": hi, "exact": exact}))
    elif a.command == "volume":
        print(pools.volume(a.args[0], epoch(a.after), channel=a.channel))
    elif a.command == "day":
        print(pools.day(a.args[0], a.args[1]))
    elif a.command == "thread":
        for m in pools.thread(a.args[0], a.args[1]):
            print(f"{m['day']} {m['tm']} {m['u']} {'reply' if Pools.is_reply(m) else 'root'} | {m['text'][:160]}")
    else:
        ap.error(f"unknown command {a.command}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
