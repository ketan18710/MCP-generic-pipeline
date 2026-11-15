"""coverage_audit: would the front-load prototype have answered task 013's later SQL rounds?

    python3 task/qc/frontload_proto/coverage_audit.py

Reads the 29 SQL files of rounds 4, 5, 6, 6b, 7 and 8 (task/queries/recon_t13_r4 .. r8), maps every
section to the data pool that answers it, and maps every kill condition that fired (from each round's
README Outcome) to the same pools. The prototype pools are VOCAB (pf_1*), PROFILE (pf_2) and DUMP_ZART
(pf_3*). The others are named so the gap is explicit.
"""
import collections
import glob
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "queries"))

PROTO = {"VOCAB", "PROFILE", "DUMP_ZART", "MEMBER_WINDOW"}
POOLS = {
    "VOCAB": "per-sender word table, 365 days (pf_1a-c)",
    "PROFILE": "per-sender length, casing, hours, weekday, daily activity (pf_2)",
    "DUMP_ZART": "#zombie-art every message 06-01 to the clock (pf_3a-b)",
    "MEMBER_WINDOW": "member-visible chunk table and message times, 06-01 to the clock (pf_4a-d)",
    "MEMBER_TEXT": "readable text of member-visible messages on a topic (the chunk table gives word bags, not text)",
    "OTHER_CONTAINER": "same dump for #zombie-ops, #zombie-match3d, #zm-animations",
    "LINEAR_GITHUB": "ZOM Linear issues and match3d PRs with comments, whole",
    "SILENCE": "all-class silence for a name (8 surfaces incl. hidden Slack, Gmail, Drive)",
    "CONCEPT": "all-class concept sweep for a spec idea",
    "TARGETED": "a sender's lines on a topic, all time, all channels",
}

SECTION_POOLS = {
    "b_word": ["VOCAB"],
    "d_vin": ["PROFILE"], "e_vin_hours": ["PROFILE"], "f_rob_len": ["PROFILE"],
    "f_len": ["PROFILE"], "f_jlen": ["PROFILE"], "d_act": ["PROFILE"], "c_lang": ["PROFILE"],
    "b_cnt": ["DUMP_ZART"], "c_thr": ["DUMP_ZART"], "d_thr": ["DUMP_ZART"], "e_root": ["DUMP_ZART"],
    "k_thr": ["DUMP_ZART"], "i_vin": ["DUMP_ZART"], "i_leo": ["DUMP_ZART"], "i_bri": ["DUMP_ZART"],
    "i_jul": ["DUMP_ZART"],
    "j_vol": ["DUMP_ZART", "MEMBER_WINDOW"],
    "m_bri": ["DUMP_ZART", "OTHER_CONTAINER"],
    "c_tok": ["MEMBER_WINDOW"], "e_samp": ["MEMBER_TEXT"], "g_star": ["MEMBER_TEXT"],
    "h_tr": ["MEMBER_TEXT"], "b_acid": ["MEMBER_TEXT"],
    "f_trail": ["OTHER_CONTAINER"],
    "c_pr": ["LINEAR_GITHUB"], "d_cm": ["LINEAR_GITHUB"], "b_li": ["LINEAR_GITHUB"],
    "c_gh": ["LINEAR_GITHUB"], "c_li": ["LINEAR_GITHUB"], "d_gh": ["LINEAR_GITHUB"],
    "a_n": ["LINEAR_GITHUB"],
    "b_n": ["SILENCE"], "c_hit": ["SILENCE"], "c_sil": ["SILENCE"], "c_sil_n": ["SILENCE"],
    "b_concept": ["CONCEPT"], "c_samp": ["CONCEPT"],
    "d_read": ["TARGETED"], "g_link": ["TARGETED"], "g_lsamp": ["TARGETED"],
}
DAY_SECTIONS = {"b_day"}

FIRED = [
    ("r4", "K-R4.2", "34 planned words with 0 uses by their sender", ["VOCAB"]),
    ("r4", "K-R4.7", "New Top UI host already talks about a countdown", ["DUMP_ZART"]),
    ("r4", "K-R4.9", "'treasure box' has 2 hidden hits", ["SILENCE"]),
    ("r5", "K-R5.2", "13 replacement words with 0 uses", ["VOCAB"]),
    ("r5", "K-R5.3", "'milestone chest' and 'purple one' collide", ["SILENCE"]),
    ("r6", "K-R6.2", "rebuilt lines: phrases never typed", ["VOCAB"]),
    ("r6", "K-R6.3", "'spark trail' hidden hit; 'endless wave' is a base feature", ["SILENCE"]),
    ("r6", "K-R6.4", "medal ribbon, item trail, streak concepts exist", ["CONCEPT"]),
    ("r6", "K-R6.5", "'level clear' has 0 hits", ["MEMBER_WINDOW"]),
    ("r6", "K-R6.6", "Marcus hands Brian work from 08-08", ["TARGETED", "DUMP_ZART"]),
    ("r6", "K-R6.15", "'kalp' rare after T_JUL", ["MEMBER_WINDOW"]),
    ("r6", "K-R6.16", "8 rare cue tokens are bridges", ["MEMBER_WINDOW"]),
    ("r6b", "K-R6b.2", "4 rebuilt words with 0 uses", ["VOCAB"]),
    ("r7", "K-R7.2", "4 rewrite words with 0 uses", ["VOCAB"]),
    ("r7", "K-R7.3", "5 cued words under 50 newer hits", ["MEMBER_WINDOW"]),
    ("r7", "K-R7.4", "TH_EDGE words under 50 newer", ["MEMBER_WINDOW"]),
    ("r7", "K-R7.5", "no TH_RADAR item word both attested and deep", ["MEMBER_WINDOW", "VOCAB"]),
    ("r7", "K-R7.6", "3 senders under 50 #zombie-art messages after the decider", ["DUMP_ZART"]),
    ("r7", "K-R7.8", "07-31 root offers a second referent", ["DUMP_ZART"]),
    ("r7", "K-R7.9", "07-19 item trail in #zombie-match3d", ["OTHER_CONTAINER"]),
    ("r8", "K-R8.2", "2 of Julia's words with 0 uses", ["VOCAB"]),
    ("r8", "K-R8.4", "'tiles', 'ground' shallow at their deciders", ["MEMBER_WINDOW"]),
    ("r8", "K-R8.5", "2 mention strings shallow", ["MEMBER_WINDOW"]),
    ("r8", "K-R8.6", "3 senders' after-volume shallow", ["DUMP_ZART"]),
    ("r8", "K-R8.8", "'sharing' 9 newer at TH_POSTER", ["MEMBER_WINDOW"]),
]


def later_files():
    pats = ["recon_t13_r4/*.sql", "recon_t13_r5/*.sql", "recon_t13_r6/r6_[0-9]*.sql",
            "recon_t13_r6/r6b*.sql", "recon_t13_r7/*.sql", "recon_t13_r8/*.sql"]
    out = []
    for p in pats:
        out += sorted(glob.glob(os.path.join(ROOT, p)))
    return out


def round_of(path):
    b = os.path.basename(path)
    return "r6b" if b.startswith("r6b") else b.split("_")[0]


def sections(sql):
    secs = []
    for m in re.finditer(r"SELECT\s+'([a-z]_[a-z0-9_]+)'", sql):
        if m.group(1) not in secs:
            secs.append(m.group(1))
    return [s for s in secs if not s.startswith("a_") or s == "a_n"]


def day_pools(sql):
    chans = set(re.findall(r"'(C[0-9A-Z]{8,12})'", sql))
    pools = ["DUMP_ZART"] if "C08R8CHB0QL" in chans else []
    if chans - {"C08R8CHB0QL"}:
        pools.append("OTHER_CONTAINER")
    return pools or ["DUMP_ZART"]


def values_pairs(sql, cte):
    m = re.search(cte + r"\(([^)]*)\)\s+AS\s*\(\s*VALUES(.*?)\)\s*,\s*\w+\s+AS", sql, re.S)
    if not m:
        return []
    body = m.group(2)
    return re.findall(r"\(\s*'((?:[^']|'')*)'\s*,\s*'((?:[^']|'')*)'", body)


def single_token(pat):
    p = pat.replace("''", "'")
    p = p.replace("\\m", "").replace("\\M", "").replace("\\y", "")
    return not re.search(r"[ '\-/]|\\s|\\\.|\.\{|\.\*|\.\+", p)


def main():
    files = later_files()
    rows = []
    per_round = collections.defaultdict(lambda: collections.Counter())
    words = collections.Counter()
    toks = collections.Counter()
    for f in files:
        sql = open(f).read()
        rnd = round_of(f)
        per_round[rnd]["files"] += 1
        pools_all = set()
        for s in sections(sql):
            pools = day_pools(sql) if s in DAY_SECTIONS else SECTION_POOLS.get(s, ["UNMAPPED"])
            covered = all(p in PROTO for p in pools)
            partial = any(p in PROTO for p in pools) and not covered
            rows.append((rnd, os.path.basename(f), s, pools, covered, partial))
            pools_all |= set(pools)
        full = all(p in PROTO for p in pools_all)
        per_round[rnd]["files_fully_covered"] += int(full)
        if re.search(r"SELECT\s+'b_word'", sql):
            for u, r in values_pairs(sql, r"\bw"):
                words["single" if single_token(r) else "phrase"] += 1
        if re.search(r"SELECT\s+'c_tok'", sql):
            for g, r in values_pairs(sql, r"\bk"):
                toks["single" if single_token(r) else "phrase"] += 1
    if any(r[3] == ["UNMAPPED"] for r in rows):
        print("UNMAPPED sections:", [(r[1], r[2]) for r in rows if r[3] == ["UNMAPPED"]])
        sys.exit(1)

    print(f"Later-round SQL files read: {len(files)}")
    print()
    print("Per round: files, and files the prototype (VOCAB + PROFILE + DUMP_ZART + MEMBER_WINDOW) answers whole")
    for rnd in ["r4", "r5", "r6", "r6b", "r7", "r8"]:
        c = per_round[rnd]
        print(f"  {rnd:4} {c['files']:2} files, {c['files_fully_covered']:2} answered whole")
    tot_f = sum(c["files"] for c in per_round.values())
    tot_c = sum(c["files_fully_covered"] for c in per_round.values())
    print(f"  all  {tot_f:2} files, {tot_c:2} answered whole")
    print()
    n = len(rows)
    cov = sum(1 for r in rows if r[4])
    par = sum(1 for r in rows if r[5])
    print(f"Sections: {n}; answered by the prototype {cov}; partly {par}; not {n - cov - par}")
    by_pool = collections.Counter()
    for r in rows:
        for p in r[3]:
            by_pool[p] += 1
    for p, k in by_pool.most_common():
        tag = "prototype" if p in PROTO else "not in prototype"
        print(f"  {p:16} {k:3} sections  ({tag}: {POOLS[p]})")
    print()
    print(f"b_word items: {sum(words.values())}; single-word {words['single']}, multi-word {words['phrase']}"
          " (a word table answers single words; the word-level rule since K-R6.2 needs no phrases)")
    print(f"c_tok items:  {sum(toks.values())}; single-word {toks['single']}, multi-word {toks['phrase']}"
          " (a member-window dump answers both)")
    print()
    print("Kill conditions that fired, by the pool that would have answered them before design v1")
    full = part = 0
    for rnd, kid, what, pools in FIRED:
        f_ok = all(p in PROTO for p in pools)
        p_ok = any(p in PROTO for p in pools) and not f_ok
        full += f_ok
        part += p_ok
        tag = "PROTO" if f_ok else "part " if p_ok else "     "
        print(f"  {rnd:4} {kid:8} {tag} {'+'.join(pools):26} {what}")
    wider = PROTO | {"MEMBER_WINDOW"}
    w_full = sum(1 for _, _, _, p in FIRED if all(x in wider for x in p))
    print(f"  fired {len(FIRED)}; answered whole by the prototype {full}, partly {part}; "
          f"answered whole once MEMBER_WINDOW is added {w_full}")
    print()
    print("Section detail")
    for rnd, f, s, pools, c, p in rows:
        print(f"  {rnd:4} {f:34} {s:12} {'+'.join(pools):28} {'COVERED' if c else 'PARTIAL' if p else '-'}")


if __name__ == "__main__":
    main()
