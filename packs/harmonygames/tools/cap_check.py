"""cap_check: is any section of an Explorer result cut by its own cap? (OC-85)

    python3 tools/cap_check.py <query.sql> <query.result.json>
    python3 tools/cap_check.py --self-test

For the house query shape (UNION ALL branches, each a 'label' AS sec with its own LIMIT, results as
[{"sec", "k", "v"}]), it reports:
- CUT: a section returned as many rows as its LIMIT (task 009: h7_20 at 150 of 150, h7_32 at 80 of 83);
- SHORT: a count section (a "d_count"-style row whose k lists labels joined by '|') says more rows exist than came
  back;
- TEXT: values at least as long as a left()/substr() character cap in the SQL, which may be cut mid-text.
Exit 1 when anything is CUT or SHORT, so the result is not read as complete. A CUT on a deliberate sample (a
one-row control, a "top 15") is expected; say so in the round's README. Every other CUT is re-read narrower or asked
of the sandbox (RECON_V3 §0a).
"""
import json
import re
import sys
from collections import Counter


def cte_limits(sql):
    starts = [(m.group(1), m.end()) for m in re.finditer(r"(?:\bWITH\s+|,\s*)(\w+)\s+AS\s*\(", sql, flags=re.I)]
    out = {}
    for i, (name, pos) in enumerate(starts):
        end = starts[i + 1][1] if i + 1 < len(starts) else len(sql)
        lims = re.findall(r"\bLIMIT\s+(\d+)", sql[pos:end], flags=re.I)
        if lims:
            out[name.lower()] = int(lims[-1])
    return out


def sections(sql):
    """label -> (row LIMIT or None, character cap or None), for both house shapes."""
    ctes = cte_limits(sql)
    body = sql
    m = re.search(r"\)\s*(\(?\s*SELECT\s+'[a-z]\w*')", sql, flags=re.I | re.S)
    if ctes and m:
        body = sql[m.start(1):]
    out = {}
    for chunk in re.split(r"\bUNION\s+ALL\b", body, flags=re.I):
        lab = re.search(r"'([a-z]\w*)'\s*(?:AS\s+sec\b|,)", chunk)
        if not lab:
            continue
        lim = re.search(r"\bLIMIT\s+(\d+)", chunk, re.I)
        n = int(lim.group(1)) if lim else None
        if n is None:
            src = re.search(r"\bFROM\s+(\w+)", chunk, re.I)
            if src and src.group(1).lower() in ctes:
                n = ctes[src.group(1).lower()]
        cap = re.search(r"\bleft\([^;]*?,\s*(\d+)\)", chunk, re.I) or re.search(r"\bsubstr\([^;]*?,\s*\d+\s*,\s*(\d+)\)", chunk, re.I)
        out[lab.group(1)] = (n, int(cap.group(1)) if cap else None)
    return out


def check(sql, rows):
    findings = []
    n = Counter(r.get("sec") for r in rows)
    secs = sections(sql)
    for sec, (lim, cap) in secs.items():
        if lim is not None and n.get(sec, 0) >= lim:
            findings.append(f"CUT   {sec}: {n.get(sec, 0)} rows at LIMIT {lim}")
        if cap:
            hit = sum(1 for r in rows if r.get("sec") == sec and len(str(r.get("v", ""))) >= cap)
            if hit:
                findings.append(f"TEXT  {sec}: {hit} values at or over its {cap}-character cap; read those whole before relying on them")
    for r in rows:
        k, v = str(r.get("k", "")), str(r.get("v", ""))
        if "|" in k and re.fullmatch(r"[\d|]+", v or "x"):
            for lab, cnt in zip(k.split("|"), v.split("|")):
                got = sum(c for s, c in n.items() if s and (s == lab or s.endswith("_" + lab)))
                if got < int(cnt):
                    findings.append(f"SHORT {lab}: {got} returned, count says {cnt}")
    return findings


def self_test():
    sql = ("(SELECT 'a_li' AS sec, k, v FROM m ORDER BY 1 LIMIT 3)\nUNION ALL\n"
           "(SELECT 'b_gb', k, left(t, 20) AS v FROM m ORDER BY 1 LIMIT 2)\nUNION ALL\n"
           "SELECT 'd_count', 'li|gb', '2|5'")
    rows = [{"sec": "a_li", "k": "1", "v": "x"}, {"sec": "a_li", "k": "2", "v": "y"},
            {"sec": "b_gb", "k": "1", "v": "a" * 20}, {"sec": "b_gb", "k": "2", "v": "b"},
            {"sec": "d_count", "k": "li|gb", "v": "2|5"}]
    f = check(sql, rows)
    assert any(x.startswith("CUT   b_gb") for x in f), f
    assert any(x.startswith("SHORT gb") for x in f), f
    assert not any("a_li" in x and x.startswith("CUT") for x in f), f
    assert any(x.startswith("TEXT  b_gb") for x in f), f
    cte_sql = ("WITH m0 AS (SELECT 1), a AS (SELECT * FROM m0 ORDER BY 1 LIMIT 2), b AS (SELECT * FROM m0 LIMIT 9)\n"
               "SELECT 'a_lives' AS sec, k, left(x, 300) AS v FROM a\nUNION ALL\nSELECT 'b_build', k, v FROM b")
    rows2 = [{"sec": "a_lives", "k": "1", "v": "x"}, {"sec": "a_lives", "k": "2", "v": "y"},
             {"sec": "b_build", "k": "1", "v": "z"}]
    f2 = check(cte_sql, rows2)
    assert any(x.startswith("CUT   a_lives") for x in f2), f2
    assert not any(x.startswith("CUT   b_build") for x in f2), f2
    print("self-test OK")


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        self_test()
        sys.exit(0)
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(2)
    sql = open(sys.argv[1]).read()
    rows = json.load(open(sys.argv[2]))
    f = check(sql, rows)
    print("\n".join(f) if f else "no section at its cap")
    sys.exit(1 if any(x.startswith(("CUT", "SHORT")) for x in f) else 0)
