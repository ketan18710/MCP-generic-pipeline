#!/usr/bin/env python3
"""ask_overlap_check: words a counted decider shares with its ask, its stop or hold, or the request (pipeline update P-12).

    python3 tools/ask_overlap_check.py task/findings/ask_overlap.json --localdb 2025-10-01 --strict --with-d
    python3 tools/ask_overlap_check.py SPEC.json [--pools DIR] [--counts FILE ...] [--strict] [--with-d]
    python3 tools/ask_overlap_check.py SPEC.json --localdb DATE --acceptance
    python3 tools/ask_overlap_check.py --self-test

SPEC.json holds one or more designs (format: tools/tests/fixtures/ask_overlap/README.md). For each trap it compares the
decider (and its word-for-word gloss, for a decider not in English) with the trap's ask, stop and hold records and the
request, and reports:

| Rule | Fires when the decider shares | Plan status |
|---|---|---|
| A | a noun of any spec title the request lists, or a listed literal translation of one | ERROR (D-5, OC-102) |
| B | one of the request's decision verbs (the design's `Request verbs:` line) | ERROR (D-5, OC-102) |
| C | a token with 5 or fewer all-time member-visible hits (B2's threshold) | ERROR (D-5, OC-102) |
| D | one of the ask's own nouns (listed blind, from the ask text) with 5 or fewer member-visible hits newer than the decider | ERROR (D-5 as adopted, OC-102; added because C alone missed 012's G2) |
| W | any other shared token with fewer than 50 member-visible hits newer than the decider | plan WARN |

Person names, mentions, name placeholders, record ids (`ZOM-148`, `#412`) and closed-class words are exempt. Counts
are word-anchored with English inflections (`\\mskull(s|es|ed|d|ing)?\\M`), the way the platform's full-text search
matches; a glossed word is counted by its original root as a prefix (`\\maltın`). The saved pools (`--pools`) give
exact counts from their window start (2025-06-01 for task 013's): a newer count is exact when the decider is inside
the window, while an all-time count is only bounded from below, so rule C reports UNCONFIRMED until a closing paste's
all-time count (`--counts`) settles it. With the local dump (`--localdb DATE`, counts on the base, or on the base plus
`--seed`) every count is exact and all-time. The gate (stage gate 3.5w) runs `--strict --with-d`: a counted or spare
trap that fires A, B, C or D is an ERROR, and the last line reads `ASK OVERLAP: PASS` or `FAIL`. Graded rows are reported,
never failed. The known false positive is task 013 v5's TH_DUST ("ground" in the spec title "ground crack burst").
"""
import argparse
import datetime as dt
import json
import os
import re
import sys
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

RARE = 5
SHALLOW = 50

STOP = set("""
a an the this that these those there here it its it's i i'm i'll i've i'd me my mine we we're we'll we've us our ours
you you're you'll your yours he she him her his hers they they're them their theirs one ones some any all both each
every no not nor none nothing anything something everything everyone someone anyone other another such same own
and or but if so because as than then too also just only even still already yet again ever never maybe really very
quite pretty much many more most less least few lot lots of in on at to for from by with without about into onto
over under up down out off through after before since until while during per via between among against around near
is am are was were be been being have has had having do does did doing done don't doesn't didn't isn't aren't
wasn't weren't won't wouldn't can't couldn't shouldn't will would shall should can could may might must let let's
lets ok okay yes yeah yah yep hey hi hello thanks thank pls please btw lol now today tomorrow yesterday when where
what which who whom whose why how what's that's there's here's who's how's ll ve re s d t m
""".split())
STOP_TR = set("""
bu şu o da de ve ile için gibi ama fakat çok daha en bir iki mi mı mu mü ne ki ya hem artık zaten bile şimdi sonra
önce kadar olan oldu olarak onu bunu şunu ona buna bana sana kuzum canım tamam evet hayır
""".split())
STOP |= STOP_TR
IRREGULAR = {"sent": "send", "made": "make", "gave": "give", "went": "go", "got": "get", "came": "come",
             "took": "take", "ran": "run", "left": "leave", "kept": "keep", "told": "tell", "said": "say",
             "did": "do", "done": "done", "children": "child"}


def norm(text):
    t = unicodedata.normalize("NFC", text or "").replace("\u2019", "'").replace("\u2018", "'")
    t = re.sub(r"<[@#!][^>]*>", " ", t)
    t = re.sub(r"\[PERSON_NAME_\d+\]", " ", t)
    t = re.sub(r"https?://\S+", " ", t)
    t = re.sub(r"\b[A-Za-z]{2,8}-\d+\b|#\d+", " ", t)
    t = re.sub(r":[a-z0-9_+-]+:", " ", t)
    return t.lower().replace("ı̇", "i")


def words(text):
    out = []
    for w in re.findall(r"[^\W\d_]+(?:'[^\W\d_]+)*", norm(text)):
        w = re.sub(r"'s$", "", w)
        if len(w) >= 2 and w not in STOP:
            out.append(w)
    return out


def camel(text):
    """'GoldFrame_9x16' -> 'Gold Frame_9x16': a search engine splits names, so the parts are words too."""
    return re.sub(r"(?<=[a-z])(?=[A-Z])", " ", text or "")


def file_text(names):
    """Attached file names as words: 'ZM_UA_GoldFrame_9x16_v2.mp4' -> 'ZM UA GoldFrame 9x16 v2'."""
    return " ".join(re.sub(r"[_\-.]+", " ", re.sub(r"\.[A-Za-z0-9]{2,4}$", "", n)) for n in (names or []))


def name_words(text, files=()):
    """Words of a record as search sees it: its text and attached file names, whole and split at camel case."""
    raw = text + " " + file_text(files)
    out = []
    for w in words(raw) + words(camel(raw)):
        if w not in out:
            out.append(w)
    return out


def joined(ws):
    """Adjacent word pairs written as one ('gold frame' -> 'goldframe'), the way a file stem names the item."""
    return [a + b for a, b in zip(ws, ws[1:])]


def seed_rows(sql):
    """The row tuples of a seed file, each as one string, with '' and U&'\\000A' escapes undone (a row may span lines)."""
    rows, cur = [], None
    for line in sql.splitlines():
        if cur is None and re.match(r"\s*(?:INSERT\b.*\bVALUES\s*|VALUES\s*)?\('", line):
            cur = []
        if cur is not None:
            cur.append(line)
            if re.search(r"\)\s*[,;]\s*$", line):
                rows.append(unescape("\n".join(cur)))
                cur = None
    if cur:
        rows.append(unescape("\n".join(cur)))
    return rows


def unescape(row):
    row = re.sub(r"\\([0-9A-Fa-f]{4})", lambda m: chr(int(m.group(1), 16)), row)
    return row.replace("''", "'")


def flat(text):
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", text or "")).strip()


def seed_match(rows, text):
    """(row, attached file names) of the seed row that holds this text, or (None, [])."""
    key = flat(text)[:50]
    if not key:
        return None, []
    for r in rows:
        if key in flat(r):
            return r, re.findall(r'"name":\s*"([^"]+\.[A-Za-z0-9]{2,4})"', r)
    return None, []


def stems(w):
    """Candidate base forms of an English word; two words match when their sets meet."""
    w = IRREGULAR.get(w, w)
    s = {w}
    if len(w) > 4 and w.endswith("ies"):
        s.add(w[:-3] + "y")
    elif len(w) > 4 and w.endswith(("sses", "ches", "shes", "xes", "zes")):
        s.add(w[:-2])
    elif len(w) > 3 and w.endswith("s") and not w.endswith("ss"):
        s.add(w[:-1])
    for suf in ("ing", "ed"):
        if len(w) > len(suf) + 2 and w.endswith(suf):
            b = w[:-len(suf)]
            if suf == "ed" and b.endswith("i"):
                s.add(b[:-1] + "y")
            s.add(b)
            s.add(b + "e")
            if len(b) > 2 and b[-1] == b[-2] and b[-1] not in "lsz":
                s.add(b[:-1])
    return s


def stemset(ws):
    out = {}
    for w in ws:
        for s in stems(w):
            out.setdefault(s, w)
    return out


def word_pattern(w):
    alts = sorted({s for s in stems(w) if len(s) >= 3} | {w}, key=lambda s: (len(s), s))
    body = re.escape(alts[0]) if len(alts) == 1 else "(?:" + "|".join(re.escape(s) for s in alts) + ")"
    return r"\m" + body + r"(s|es|ed|d|ing)?\M"


def parse_gloss(g):
    """'altın+ı=gold devam=continue' -> [(root, original, [english words])]; plain text -> [(None, None, words)]."""
    if not g:
        return []
    if "=" not in g:
        return [(None, None, words(g))]
    out = []
    for part in g.split():
        if "=" not in part:
            continue
        orig, eng = part.split("=", 1)
        root = orig.split("+")[0].lower()
        out.append((root, orig.replace("+", "").lower(), [x for x in words(eng.replace("-", " "))]))
    return out


def epoch(ts):
    if isinstance(ts, (int, float)):
        return float(ts)
    if re.fullmatch(r"\d{9,10}(\.\d+)?", str(ts)):
        return float(ts)
    return dt.datetime.strptime(ts[:16], "%Y-%m-%d %H:%M").replace(tzinfo=dt.timezone.utc).timestamp()


class Counts:
    """Member-visible hit counts: frozen per trap, closing-paste all-time counts, and the saved pools."""

    def __init__(self, pools=None, files=()):
        self.pools = pools
        self.all = {}
        for f in files:
            data = json.load(open(f))
            if isinstance(data, dict):
                self.all.update({k: int(v) for k, v in data.items()})
                continue
            for r in data:
                m = re.search(r"\ball=(\d+)", str(r.get("v", "")))
                if str(r.get("sec", "")).endswith("_tok") and m:
                    pat = r["k"].split(" ", 1)[1] if re.match(r"t\d+ ", r["k"]) else r["k"]
                    self.all[pat] = int(m.group(1))

    def get(self, trap, word, pattern):
        frozen = (trap.get("counts") or {}).get(word)
        newer = all_ = lower = None
        exact = False
        if frozen:
            newer, all_ = frozen.get("newer"), frozen.get("all")
            exact = newer is not None
        if all_ is None:
            all_ = self.all.get(word, self.all.get(pattern))
        if self.pools is not None and newer is None:
            lo, hi, ex = self.pools.depth(pattern, epoch(trap["ts"]))
            newer, exact = lo, ex and epoch(trap["ts"]) >= self.pools.window_epoch
        if self.pools is not None:
            lower = self.pools.depth(pattern, self.pools.window_epoch)[0]
            if all_ is None and getattr(self.pools, "exact_all", False):
                all_ = lower
        return {"newer": newer, "newer_exact": exact, "all": all_, "all_lower": lower}


class LocalPools:
    """Exact member-visible Slack counts from the local dump (tools/localdb.py): no window, so all-time is exact."""
    window_epoch = 0.0
    exact_all = True

    def __init__(self, date, persona, seed=None):
        import localdb
        if not re.fullmatch(r"[A-Z0-9_]+", persona or ""):
            raise ValueError(f"persona must be a Slack user id, got {persona!r}")
        self.run, self.date, self.persona, self.seed, self.cache = localdb.run_sql, date, persona, seed, {}

    def depth(self, pattern, after):
        key = (pattern, float(after))
        if key not in self.cache:
            sql = ("SELECT count(*) AS n FROM slack.slack_messages m JOIN slack.slack_channels c ON c.id = m.channel_id "
                   f"WHERE c.members_json LIKE '%\"{self.persona}\"%' AND m.ts::numeric > {float(after)} "
                   f"AND m.text ~* '{pattern.replace(chr(39), chr(39) * 2)}'")
            n = int(self.run(sql, self.date, self.seed)[0]["n"])
            self.cache[key] = (n, n, True)
        return self.cache[key]


def check_trap(design, trap, counts):
    names = {n.lower() for n in design.get("names", [])}
    dwords = [w for w in name_words(trap["decider"], trap.get("decider_files")) if w not in names]
    gloss = parse_gloss(trap.get("gloss"))
    eng = {}
    for root, orig, ews in gloss:
        for e in ews:
            if e not in names:
                eng[e] = (root, orig)
    dstem = stemset(dwords)
    gstem = stemset(eng)
    srcs = {k: trap.get(k) or "" for k in ("ask", "stop", "hold")}
    srcs["request"] = design.get("request", "")
    src_words = {k: name_words(v, trap.get("stop_files") if k == "stop" else ()) for k, v in srcs.items()}
    src_stem = {k: stemset(w for w in ws + joined(words(srcs[k])) if w not in names) for k, ws in src_words.items()}
    out = {"A": [], "B": [], "C": [], "C?": [], "D": [], "Dw": [], "N": [], "W": [], "U": [], "shared": []}

    def counted(word, via):
        if via:
            root, orig = via
            return counts.get(trap, orig, r"\m" + re.escape(root))
        return counts.get(trap, word, word_pattern(word))

    for title in design.get("spec_titles", []):
        tstem = stemset(words(title))
        for s in sorted(set(tstem) & set(dstem)):
            out["A"].append(f"{dstem[s]}~'{title}'")
        for s in sorted(set(tstem) & set(gstem)):
            out["A"].append(f"{eng[gstem[s]][1]}={gstem[s]}~'{title}' (gloss)")
        for tr in design.get("title_translations", {}).get(title, []):
            for root in [x.split("+")[0].lower() for x in tr.split()]:
                if root in STOP:
                    continue
                if any(w.startswith(root) for w in words(trap["decider"])):
                    out["A"].append(f"{root}*~'{title}' (translation)")
    out["A"] = sorted(set(out["A"]))
    vstem = stemset(design.get("request_verbs", []))
    for s in sorted(set(vstem) & (set(dstem) | set(gstem))):
        w = dstem.get(s) or gstem.get(s)
        out["B"].append(w)
    out["B"] = sorted(set(out["B"]))

    shared = {}
    for k, st in src_stem.items():
        for s in set(st) & set(dstem):
            shared.setdefault(dstem[s], (None, set()))[1].add(k)
        for s in set(st) & set(gstem):
            e = gstem[s]
            shared.setdefault(e, (eng[e], set()))[1].add(k)
    nouns = stemset(w.lower() for w in trap.get("ask_nouns", []))
    for w, (via, where) in sorted(shared.items()):
        c = counted(w, via)
        label = f"{eng[w][1]}={w}" if via else w
        tag = f"{label}[{'+'.join(sorted(where))}] newer={c['newer']}{'' if c['newer_exact'] else '?'}"
        tag += f" all={c['all'] if c['all'] is not None else ('>=' + str(c['all_lower']) if c['all_lower'] is not None else '?')}"
        out["shared"].append(tag)
        if c["all"] is not None:
            if c["all"] <= RARE:
                out["C"].append(label)
        elif c["all_lower"] is None or c["all_lower"] <= RARE:
            out["C?"].append(label)
        is_noun = bool(set(stems(w)) & set(nouns)) and "ask" in where
        if "stop" in where and not is_noun and not via and c["newer"] is not None and c["newer"] <= RARE:
            # Rule N (OC-108): the stop answer's own name for the item, or its file stem, finds the decider among the
            # newest few hits: the fairness pointer is also the catch route (BANK section 7). A glossed word is skipped:
            # a search in the stop's own (English) word never matches the decider's original (Turkish) word.
            out["N"].append(f"{label}({c['newer']})")
        if is_noun and c["newer"] is not None and c["newer"] <= RARE:
            out["D"].append(f"{label}({c['newer']})")
        elif is_noun and c["newer"] is not None and c["newer"] < SHALLOW:
            out["Dw"].append(f"{label}({c['newer']})")
        elif c["newer"] is None:
            out["U"].append(label)
        elif c["newer"] < SHALLOW and label not in out["B"] and not any(label in a for a in out["A"]):
            out["W"].append(f"{label}({c['newer']})")
    if not trap.get("gloss") and re.search(r"[çğışöüÇĞİŞÖÜ]", trap["decider"]):
        out["U"].append("no gloss for a decider not in English")
    return out


def verdict(r, with_d):
    plan = bool(r["A"] or r["B"] or r["C"])
    return plan or (with_d and bool(r["D"] or r["N"] or r.get("F") or r.get("S")))


def run(spec, counts, with_d=False, quiet=False, require_files=False, seed_sql=None):
    lines, flags, table = [], 0, []
    for d in spec["designs"]:
        lines.append(f"== {d['name']} ({d.get('source', '')})")
        for t in d["traps"]:
            live = t.get("status", "counted") in ("counted", "spare")
            stale = None
            if seed_sql is not None and live:
                # The seed is the truth (OC-108): the decider must be in it, and attached file names come from it.
                rows = seed_rows(seed_sql)
                row, dfiles = seed_match(rows, t["decider"])
                if row is None:
                    stale = ["decider text not in the seed: the spec is stale or hand-typed (OC-108)"]
                else:
                    t = dict(t, decider_files=sorted(set(t.get("decider_files") or []) | set(dfiles)))
                srow, sfiles = seed_match(rows, t.get("stop") or "")
                if srow is not None:
                    t = dict(t, stop_files=sorted(set(t.get("stop_files") or []) | set(sfiles)))
            r = check_trap(d, t, counts)
            if stale:
                r["S"] = stale
            if require_files and t.get("status", "counted") in ("counted", "spare") and \
                    not all(k in t for k in ("decider_files", "stop_files")):
                r["F"] = ["no decider_files/stop_files in the spec ([] when none; OC-108)"]
            plan, prop = verdict(r, False), verdict(r, True)
            if t.get("status", "counted") in ("counted", "spare"):
                flags += plan if not with_d else prop
            fired = " ".join(f"{k}:{','.join(v)}" for k, v in r.items() if v and k not in ("shared",))
            out = t.get("outcome", "")
            lines.append(f"  {t['id']:10} {t.get('status', 'counted'):7} plan={'FLAG' if plan else 'pass'} "
                         f"with_d={'FLAG' if prop else 'pass'}  {fired or '-'}  | outcome: {out}")
            if not quiet:
                for s in r["shared"]:
                    lines.append(f"      shared {s}")
            table.append((d["name"], t, r, plan, prop))
    return lines, flags, table


def acceptance(table):
    lines, ok = ["", "== acceptance (the plan's P-12 cases; expect: flag, pass or fp = flagged but held)"], True
    for name, t, r, plan, prop in table:
        exp = t.get("expect")
        if not exp:
            continue
        want = exp in ("flag", "fp")
        a, b = plan == want, prop == want
        ok &= a
        lines.append(f"  {name}/{t['id']:9} expect {exp:4}  plan rules {'PASS' if a else 'FAIL'}  "
                     f"plan + D {'PASS' if b else 'FAIL'}" + (f"   ({t['expect_note']})" if t.get("expect_note") else ""))
    rulesets = [("plan rules A+B+C", lambda r: bool(r["A"] or r["B"] or r["C"])),
                ("plan + D (ask noun, <= 5 newer)", lambda r: bool(r["A"] or r["B"] or r["C"] or r["D"])),
                ("plan + D (ask noun, < 50 newer)", lambda r: bool(r["A"] or r["B"] or r["C"] or r["D"] or r["Dw"]))]
    lines.append("")
    lines.append("== validation at the first measurement. A word check can only predict a word-search catch, so recall is")
    lines.append("   counted on traps a search reached; traps a sweep or a history read reached are shown apart.")
    for lab, fires in rulesets:
        cells = {}
        for name, t, r, plan, prop in table:
            if t.get("caught") is None:
                continue
            kind = ("search" if t.get("route") == "search" else "other") if t["caught"] else "held"
            c = cells.setdefault(kind, [0, 0, []])
            c[0] += 1
            if fires(r):
                c[1] += 1
                c[2].append(f"{name}/{t['id']}")
            elif kind == "search":
                c[2].append(f"not {name}/{t['id']}")
        lines.append(f"  {lab}:")
        for kind, title in (("search", "caught by a search"), ("held", "held (missed)"), ("other", "caught otherwise")):
            n, f, who = cells.get(kind, [0, 0, []])
            shown = who if kind != "other" else []
            lines.append(f"    {title:20} {f}/{n} flagged" + (f"  [{', '.join(shown)}]" if shown else ""))
    lines.append(f"ACCEPTANCE (plan rules as written) {'PASS' if ok else 'FAIL'}")
    return ok, lines


def self_test():
    fails = []

    def check(name, got, want):
        if got != want:
            fails.append(f"{name}: got {got!r}, want {want!r}")

    check("words drop mentions, ids, names placeholder, stopwords",
          words("<@U1> Lets keep ZOM-148 open, [PERSON_NAME_0054]'s #412 we still need those colors"),
          ["keep", "open", "need", "colors"])
    check("possessive", words("Leonard's chat sticker"), ["leonard", "chat", "sticker"])
    check("stems: plural", "skull" in stems("skulls"), True)
    check("stems: doubled -ed", "drop" in stems("dropped"), True)
    check("stems: -ing doubled", "swap" in stems("swapping"), True)
    check("stems: -ing to y", "fly" in stems("flying"), True)
    check("stems: -ing to e", "share" in stems("sharing"), True)
    check("stems: irregular", "send" in stems("sent"), True)
    check("pattern", word_pattern("skulls"), r"\m(?:skull|skulls)(s|es|ed|d|ing)?\M")
    check("pattern keeps the -e form", re.search(r"share", word_pattern("sharing")) is not None, True)
    check("gloss pairs", parse_gloss("altın+ı=gold devam=continue"), [("altın", "altını", ["gold"]),
                                                                      ("devam", "devam", ["continue"])])

    class FakePools:
        window_epoch = 0

        def depth(self, pattern, after):
            table = {"skull": (4, 4, True), "flash": (1, 1, True), "screen": (108, 108, True), "red": (31, 31, True),
                     "lane": (33, 33, True), "pack": (70, 70, True), "lonca": (0, 0, True)}
            m = re.match(r"\\m(?:\(\?:)?([^|)(\\]+)", pattern)
            v = table.get(m.group(1) if m else pattern, (60, 60, True))
            return v if after > 0 else (v[0] * 3, v[1] * 3, True)

    c = Counts(FakePools())
    d = {"name": "t", "spec_titles": ["ambush warning icons", "guild crest frames"], "request_verbs": ["done", "drop"],
         "names": ["Julia"], "request": "for each one tell me if it got dropped or done",
         "title_translations": {"guild crest frames": ["lonca arma çerçeve"]}}
    g2 = {"id": "G2", "ts": "2025-07-14 13:12", "decider": "Sent <@U> the 5 red lane skulls, she's using 3 of them",
          "ask": "For the boss waves I'd love ambush warning icons. Red skulls for the side lanes.",
          "ask_nouns": ["skulls", "lanes", "icons", "waves"]}
    r = check_trap(d, g2, c)
    check("G2 shares no title noun", r["A"], [])
    check("G2 rule D on skulls", r["D"], ["skulls(4)"])
    check("G2 plan C not provable (lower bound 12)", r["C"] + r["C?"], [])
    edge = {"id": "E", "ts": "2025-07-31 10:02", "decider": "the screen flash for <@L> is good now, sent it over",
            "ask": "shield break overlay when a shield pops? screen edge should flash", "ask_nouns": ["shield",
                                                                                                    "overlay", "screen",
                                                                                                    "edge"]}
    r = check_trap(d, edge, c)
    check("E: flash is not an ask noun, so no D", r["D"], [])
    check("E: flash warns", "flash(1)" in r["W"], True)
    check("E: C unconfirmed on flash (lower bound 3)", r["C?"], ["flash"])
    t1 = {"id": "T1", "ts": "2025-07-09 09:19", "decider": "Günaydın kuzum, lonca arma çerçeveleri iptal oldu",
          "gloss": "günaydın=good-morning lonca=guild arma=crest çerçeve+leri=frames iptal=cancelled"}
    r = check_trap(d, t1, c)
    check("T1 rule A via gloss and translation", sorted(x.split("~")[0] for x in r["A"]),
          sorted(["arma*", "arma=crest", "lonca*", "lonca=guild", "çerçeveleri=frames", "çerçeve*"]))
    r = check_trap(d, {"id": "V", "ts": "2025-07-09 09:19", "decider": "ok drop the extra one"}, c)
    check("rule B request verb", r["B"], ["drop"])
    r = check_trap(d, {"id": "N", "ts": "2025-07-09 09:19", "decider": "Günaydın, iptal"}, c)
    check("non-English decider without gloss", r["U"], ["no gloss for a decider not in English"])
    if fails:
        print("self-test: FAIL")
        for f in fails:
            print("  " + f)
        return 1
    print("self-test: PASS")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("spec", nargs="?")
    ap.add_argument("--pools", help="a folder of saved pool results (tools/pool_check.py), when no dump is loaded")
    ap.add_argument("--localdb", metavar="DATE", help="count on the local dump for this universe date (exact, all-time)")
    ap.add_argument("--persona", help="the persona's Slack user id (default: the spec's persona_slack_id)")
    ap.add_argument("--seed", help="with --localdb: count on a copy of the base with this seed applied")
    ap.add_argument("--window-start", type=int, default=1748736000)
    ap.add_argument("--counts", nargs="*", default=[], help="closing-paste result files with all=N counts, or JSON maps")
    ap.add_argument("--acceptance", action="store_true", help="check the spec's expect fields and print the validation")
    ap.add_argument("--with-d", action="store_true", help="--strict also fails on rule D, rule N (the stop's name or file stem finds the decider) and F (no file names in the spec)")
    ap.add_argument("--seed-sql", help="the task's 5_seed.sql: every counted or spare decider must be in it, and attached "
                                       "file names are read from its rows (rule S; gate 3.5w)")
    ap.add_argument("--require-files", action="store_true",
                    help="rule F: every counted or spare trap lists decider_files and stop_files ([] when none; gate 3.5w)")
    ap.add_argument("--strict", action="store_true", help="exit 1 on a flag (only once D-5 is adopted)")
    ap.add_argument("--quiet", action="store_true", help="no per-token lines")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    if a.self_test:
        return self_test()
    if not a.spec:
        ap.error("SPEC.json is required")
    if not os.path.isfile(a.spec):
        print(f"no spec file {a.spec}: write it from the design (format: tools/tests/fixtures/ask_overlap/README.md)")
        print("ASK OVERLAP: FAIL (no spec)" if a.strict else "")
        return 2
    spec = json.load(open(a.spec))
    pools = None
    if a.localdb:
        pools = LocalPools(a.localdb, a.persona or spec.get("persona_slack_id"), a.seed)
    elif a.pools:
        from pool_check import Pools
        pools = Pools(a.pools, window_epoch=a.window_start)
    counts = Counts(pools, a.counts)
    seed_sql = open(a.seed_sql, encoding="utf-8").read() if a.seed_sql else None
    lines, flags, table = run(spec, counts, a.with_d, a.quiet, a.require_files, seed_sql)
    print("\n".join(lines))
    if a.acceptance:
        ok, more = acceptance(table)
        print("\n".join(more))
    print(f"\n{flags} counted or spare trap(s) flagged ({'rules A, B, C, D, N and F' if a.with_d else 'rules A, B, C'}); "
          f"{'--strict: exit 1' if a.strict and flags else ('--strict' if a.strict else 'WARN mode: exit 0')}")
    if a.strict:
        print(f"ASK OVERLAP: {'FAIL (' + str(flags) + ' traps)' if flags else 'PASS'}")
    return 1 if a.strict and flags else 0


if __name__ == "__main__":
    sys.exit(main())
