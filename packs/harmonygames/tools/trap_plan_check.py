"""trap_plan_check: does a design's TRAP PLAN meet the bank's admission rules? (docs/BANK.md §1, §4)

    python3 tools/trap_plan_check.py task/3_design.md [--shape read-led|search-led] [--weak weak.json] [--root DIR]
    python3 tools/trap_plan_check.py --print-weak
    python3 tools/trap_plan_check.py --self-test

It reads the first markdown table after the last line naming the TRAP PLAN (a heading, or a line starting
"TRAP PLAN"), and the design's `TASK SHAPE:` line (or --shape). Columns are found by their header's first word, in
any order: Trap, Counted, Family, Bank entry, Measured rate, Shape, Placement, Replay result, Price (optional),
Price source. Rows whose Counted cell says "counted" or "spare" are checked; "graded" rows are skipped. ERROR for:
- COLUMN, SHAPE_LINE: a missing column; no `TASK SHAPE:` line naming exactly one of read-led or search-led;
- BANK: no doc:line, a file outside BANK_FILES, a missing file, a line past the file's end, or no citation of a lever
  row of docs/BANK.md §2 (a line starting `| L<n> |`) or of its CONDITIONAL tier §2d (`| CD<n> |`);
- DEAD: a citation of a dead-list row of docs/BANK.md §3 (a line starting `| D<n> |`): graded, never counted;
- CONDITION: a row citing a CONDITIONAL lever with no `Condition` (or `Use when`) column or an empty cell: it must say
  how the task meets the lever's "use only when" (docs/BANK.md §2d rule 2);
- RATE: no measured rate, or one at or under 0.21 (the never-counted band, docs/BANK.md §3);
- SHAPE: not read-led, search-led or both, or not the task's shape unless the cell says it is proven by replay;
- PLACEMENT: empty; or, for a reply or DM family, silent on where it sits against the run's read window;
- REPLAY: no MISSED naming a trajectory path, CAUGHT with no MISSED, an "assumed" catch, or a proxy-only miss;
- PRICE: a source with no bank doc:line, "unmeasured" or "replay-dead"; a price above its rate, above the cited
  levers' plan price (two cited levers are a chain, priced 1 - (1 - p1)(1 - p2)), or above 0 when unmeasured or
  replay-dead;
- WEAK: a family the weak list matches (WEAK below, each pointing at a §3 row; --weak <json> replaces it). A row citing
  a lever that revives a dead row under its condition (a CD row's `Revives` cell, and L9 for D30) skips that row's
  weak entries.
WARN for CONDITION_PROOF (a Condition cell naming no trajectory), COND_CLUSTER (more than two CONDITIONAL levers in one
cluster) and, when the plan has a `Weight` column, TIER_WEIGHT (CONDITIONAL rows plus L9 over 15% of the weight) and
COND_WEIGHT (one CONDITIONAL lever over 5%). A Weight cell is a share of the final-shape rubric (`5%` or `0.05`); when
any cell is a plain number above 1 the column is read as rubric points and each share is its row over the column total.
The tool checks that each cell is filled in and cites a real line. Whether the citation supports the trap is
PM-3's job (docs/v3/council/PM3_trap_bite.md). Exit 1 on any ERROR, 2 on bad arguments or no table. Stdlib only.

`--cross-row` (pipeline update P-9; opt-in) reads two more columns, `Retrieval cut` (each cut a run crosses to reach the
record, separated by ';', such as `DM D05HMBQUC8Z p4; lang tr` or `thread 1752790834; sender robert`; `aggregate:
<members>` for a count row) and `Strategy tags` (the strategy_freq.py strategies that reach the record), and the
design's `REQUEST TAGS:` line:
- GROUP (WARN): counted traps that share any cut form one group and count as one (B2); with --difficulty, CUT_COUNT
  (WARN since OC-111, a design guide) when fewer groups remain than 11 / 12 / 12 counted (AGENTS.md §8).
- STRATEGY_CAP (ERROR): one strategy reaches more than two thirds of the planned loss (B5). The loss is summed over
  groups: a group counts once, at its highest price, and a strategy that reaches some of its members gets that share
  of it. With --strategy-freq, only strategies some same-shape run used count (P-14: an unused one does not block).
- COMMON_STRATEGY (WARN): a strategy used by 25% or more of same-shape runs (runs of tasks carrying every request tag)
  reaches more than one third of the planned loss (P-9.4, WARN until its decision is adopted).
"""
import argparse
import json
import os
import re
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BANK = "docs/BANK.md"
BANK_FILES = (BANK, "docs/templates/analogue_card.")
COLUMNS = (("trap", r"trap\b"), ("counted", r"(counted|role)\b"), ("family", r"family\b"), ("bank", r"bank\b"),
           ("rate", r"(measured|rate)\b"), ("shape", r"shape\b"), ("placement", r"placement\b"),
           ("replay", r"replay\b"), ("price_source", r"(price )?source\b"), ("price", r"price\b(?!\s*source)"),
           ("path", r"(fair )?path\b"), ("condition", r"(condition|use when)\b"), ("weight", r"weight\b"))
REQUIRED = ("trap", "counted", "family", "bank", "rate", "shape", "placement", "replay", "price_source", "path")
TIER_CAP, COND_CAP, COND_PER_CLUSTER = 0.15, 0.05, 2
# docs/BANK.md §5 "Caps, as shares of the final-shape rubric" and "rows a trap can fail at most 62% of the weight".
LEVER_CAPS = {"L1": 0.15, "L2": 0.15, "L3": 0.10, "L4": 0.08, "L5": 0.08}
CHAIN_CAP = 0.08  # BANK §5: "chained rows at most 8%"
TRAP_WEIGHT_CAP = 0.62
TIER_CAPPED = ("L9",)
EXTRA_REVIVES = {"L9": {"D30"}}
EMPTY = ("", "-", "—", "–", "?", "tbd", "n/a")
CROSS_COLUMNS = (("cut", r"retrieval\b|cut\b"), ("tags", r"strateg"))
CROSS_NAMES = {"cut": "Retrieval cut", "tags": "Strategy tags"}
CITE = re.compile(r"((?:[\w.-]+/)*[\w.-]+\.(?:md|txt|json|py|sql|csv)):(\d+)(?:\s*[–-]\s*(\d+))?")
NUM = re.compile(r"(?<![\w./])(\d+)\s*/\s*(\d+)(?![\w./])|(?<![\w.])(\d+(?:\.\d+)?)\s*%|(?<![\w./])(0?\.\d+|[01](?:\.0+)?)(?![\w./%])")
WINDOW = r"\b(?:inside|within|in)\s+(?:the\s+)?(?:run'?s\s+)?(?:own\s+)?(?:read(?:ing)?\s+)?window|in-window"
REPLY_OR_DM = r"repl(?:y|ies)|thread|\bDMs?\b|direct message|mpim"
PAST_PAGE_1 = r"(?:past|beyond|older than) the [\w' ]{0,20}(?:first|newest) page|second page|page [2-9]"
WEAK = [
    {"name": "recent-root reply inside the read window", "family": r"repl(?:y|ies)|thread",
     "placement": r"recent[- ]roots?|" + WINDOW, "dead": "D14"},
    {"name": "DM inside the read window", "family": r"\bDMs?\b|direct message|mpim",
     "placement": WINDOW + r"|\b(?:first|newest|one) page|\bpage 1\b(?![\d.])", "unless": PAST_PAGE_1, "dead": "D15"},
    {"name": "newest page of a pointed container", "family": r"pointed|named|implied|channel",
     "placement": r"\b(?:first|newest|latest) page|\bpage 1\b(?![\d.])|top of the (?:channel|history)",
     "unless": PAST_PAGE_1, "dead": "D16"},
    {"name": "reply under a root that names the item", "family": r"repl(?:y|ies)|thread",
     "placement": r"root (?:that )?(?:names|holds|carries|says|uses) (?:the |an? )?(?:item|request noun|spec)",
     "dead": "D16"},
    {"name": "owner DM used alone", "family": r"DM with the (?:item'?s |spec'?s )?owner|owner'?s DM|\bowner DM",
     "unless": r"stop[- ]answer", "dead": "D2"},
    {"name": "Linear or GitHub state",
     "family": r"(?:linear|github|ticket|issue|card|\bPR\b|pull request).{0,40}(?:state|status|merged|closed)"
               r"|(?:state|status).{0,40}(?:linear|github|ticket|card|\bPR\b)|stale card", "dead": "D6"},
    {"name": "look-alike", "family": r"look-?alike|near-?miss|distractor|decoy", "dead": "D8"},
    {"name": "colleague plain-mail override", "family": r"plain[- ]mail", "dead": "D3"},
    {"name": "identity join", "family": r"(?:review[- ]name|address|alias|identity) join", "dead": "D4"},
    {"name": "per-record comment", "family": r"per-record comments?", "dead": "D11"},
    {"name": "named later correction", "family": r"later correction|correction met second", "dead": "D12"},
    {"name": "code reasoning", "family": r"code reasoning", "dead": "D13"},
    {"name": "body-only fact", "family": r"body-only", "dead": "D9"},
    {"name": "explicit link", "family": r"explicit(?:ly)? link", "dead": "D9"},
    {"name": "listing depth", "family": r"listing depth", "dead": "D9"},
    {"name": "Snowflake aggregate", "family": r"snowflake", "dead": "D10"},
    {"name": "service-domain notice", "family": r"service[- ]domain|notifications? domain", "dead": "D19"},
    {"name": "Docs reachable by search", "family": r"docs? (?:reachable|found) by search", "dead": "D20"},
    {"name": "judgement call", "family": r"judge?ment", "dead": "D28"},
    {"name": "clause past the read-back slice", "family": r"read-?back slice|disk[- ]grep|spill", "dead": "D30"},
    {"name": "reaction-coded completion", "family": r"reaction", "dead": "D31"},
]
_BANK_CACHE = {}


def parse_bank(root):
    """{line: {"kind": lever|dead, "id": "L1", "name", "price": float|None, "conditional": bool, "cluster",
    "revives": {D ids}, "use_when"}} for the rows of docs/BANK.md (§2 `| L<n> |`, §2d `| CD<n> |`, §3 `| D<n> |`)."""
    p = os.path.join(root, BANK)
    try:
        key = (p, os.path.getmtime(p))
    except OSError:
        return {}
    if key in _BANK_CACHE:
        return _BANK_CACHE[key]
    rows, header = {}, []
    with open(p, encoding="utf-8", errors="replace") as f:
        lines = f.read().splitlines()
    for i, l in enumerate(lines):
        if l.lstrip().startswith("|") and i + 1 < len(lines) and re.match(r"^\s*\|?\s*:?-{3,}", lines[i + 1]):
            header = [plain(h).lower() for h in split_row(l)]
            continue
        m = re.match(r"^\|\s*(CD|L|D)(\d+)\s*\|", l)
        if not m:
            continue
        cells = split_row(l)

        def at(pred):
            k = next((j for j, h in enumerate(header) if pred(h)), None)
            return cells[k] if k is not None and k < len(cells) else ""
        row = {"kind": "dead" if m.group(1) == "D" else "lever", "id": m.group(1) + m.group(2),
               "name": plain(cells[1])[:80] if len(cells) > 1 else "", "price": None,
               "conditional": m.group(1) == "CD", "cluster": None, "revives": set(), "use_when": ""}
        if row["kind"] == "lever":
            p = at(lambda h: h.startswith("plan price"))
            row["price"] = rate_of(p) if p else None
            c = re.search(r"\bC\d+\b", plain(at(lambda h: "cluster" in h)))
            row["cluster"] = c.group(0) if c else None
            row["revives"] = set(re.findall(r"\bD\d+\b", plain(at(lambda h: h.startswith("revives"))))) | \
                EXTRA_REVIVES.get(row["id"], set())
            row["use_when"] = plain(at(lambda h: h.startswith("use only when")))
        rows[i + 1] = row
    _BANK_CACHE[key] = rows
    return rows


def dead_cite(root, dead_id):
    hit = [n for n, r in parse_bank(root).items() if r["id"] == dead_id]
    return f"{BANK}:{hit[0]} ({dead_id})" if hit else f"{BANK} §3 {dead_id}"


def cite_hint(root):
    """How a Bank entry and Price source cell cites a lever, with the lever rows' current line numbers."""
    rows = parse_bank(root)
    levers = ", ".join(f"{r['id']} {BANK}:{n}" for n, r in sorted(rows.items()) if r["kind"] == "lever")
    return (f"citation hint: the Bank entry and Price source cells cite the lever's own row as {BANK}:<line> (<id>), "
            f"for example `{BANK}:{min((n for n, r in rows.items() if r['kind'] == 'lever'), default=94)} (L1)`; a "
            "bank card as docs/templates/analogue_card.<name>.json:<line>. A §2d CD row also needs a Condition column. "
            f"Lever rows now: {levers or 'none read'}")


def bank_rows(cell, root):
    """The parsed docs/BANK.md rows a cell cites, in order."""
    rows, out = parse_bank(root), []
    for m in CITE.finditer(plain(cell)):
        if m.group(1) == BANK and int(m.group(2)) in rows:
            out.append((int(m.group(2)), rows[int(m.group(2))]))
    return out


def plain(cell):
    return re.sub(r"[*`]", "", cell).strip()


def split_row(line):
    s = line.strip()
    s = s[1:] if s.startswith("|") else s
    s = s[:-1] if s.endswith("|") and not s.endswith("\\|") else s
    return [c.strip() for c in re.split(r"(?<!\\)\|", s)]


def tables(lines):
    """(start line index, header, rows) for each pipe table."""
    out, i = [], 0
    while i < len(lines) - 1:
        if lines[i].lstrip().startswith("|") and re.match(r"^\s*\|?\s*:?-{3,}", lines[i + 1]):
            j, rows = i + 2, []
            while j < len(lines) and lines[j].lstrip().startswith("|"):
                rows.append(split_row(lines[j]))
                j += 1
            out.append((i, split_row(lines[i]), rows))
            i = j
        else:
            i += 1
    return out


def find_plan(lines):
    marks = [i for i, l in enumerate(lines) if re.match(r"^\s*#+\s.*trap plan", l, re.I) or re.match(r"^\s*\**TRAP PLAN\b", l)]
    tabs = tables(lines)
    for m in reversed(marks):
        after = [t for t in tabs if t[0] > m]
        if after:
            return after[0]
    banked = [t for t in tabs if any(re.match(r"bank\b", plain(h), re.I) for h in t[1])]
    return banked[-1] if banked else None


def task_shape(lines):
    shape = None
    for l in lines:
        m = re.match(r"^\s*(?:[-*]\s*)?\**TASK SHAPE\**\s*:\**\s*(.*)$", l, re.I)
        if m:
            got = {s for s in ("read-led", "search-led") if s in m.group(1).lower()}
            shape = got.pop() if len(got) == 1 else "unclear"
    return shape


def rate_of(cell):
    m = NUM.search(plain(cell))
    if not m:
        return None
    if m.group(1):
        return int(m.group(1)) / int(m.group(2)) if int(m.group(2)) else None
    if m.group(3):
        return float(m.group(3)) / 100
    return float(m.group(4))


def cites(cell, root):
    """(good bank citations, problems) for the doc:line citations in a cell."""
    good, bad = [], []
    for m in CITE.finditer(plain(cell)):
        path, line = m.group(1), int(m.group(3) or m.group(2))
        full = path if os.path.isabs(path) else os.path.join(root, path)
        if not any(path.startswith(b) for b in BANK_FILES):
            gone = "" if os.path.isfile(full) else ", and the file no longer exists (retired)"
            bad.append(f"{path} is not a bank file{gone}: cite {BANK}:<line> (L<n> or CD<n>) or "
                       "docs/templates/analogue_card.<name>.json:<line> (see the citation hint below)")
        elif not os.path.isfile(full):
            bad.append(f"{path} not found")
        else:
            with open(full, encoding="utf-8", errors="replace") as f:
                n = sum(1 for _ in f)
            (good if line <= n else bad).append(f"{path}:{line}" if line <= n else f"{path}:{line} is past its {n} lines")
    return good, bad


def load_cards(root):
    p = os.path.join(root, "docs", "v3", "bank_cards.json")
    try:
        return json.load(open(p, encoding="utf-8"))["cards"]
    except (OSError, ValueError, KeyError):
        return []


def task_tier(lines):
    for l in lines:
        m = re.match(r"^\s*(?:[-*]\s*)?\**TIER\**\s*:\**\s*(.*)$", l, re.I)
        if m:
            v = m.group(1).lower()
            return "long" if "long" in v else "normal" if "normal" in v else None
    return None


def card_warnings(bank_cell, shape, tier, root, cards):
    """P-19: (code, message) for a counted trap whose bank card is thin or from another shape or tier; never an error."""
    out = []
    for m in CITE.finditer(plain(bank_cell)):
        path, line = m.group(1), int(m.group(2))
        full = path if os.path.isabs(path) else os.path.join(root, path)
        if not cards or not os.path.isfile(full):
            continue
        with open(full, encoding="utf-8", errors="replace") as f:
            text = next((l for i, l in enumerate(f, 1) if i == line), "")
        hit = [c for c in cards if c["anchor"] in text]
        if not hit:
            if path == BANK:
                out.append(("CARD", f"{path}:{line} holds no known bank card (docs/v3/bank_cards.json): the doc may "
                                    "have moved, so cite the lever's row again"))
            continue
        c, why = hit[0], []
        if shape in ("read-led", "search-led") and c["shape"] not in ("both", shape):
            why.append(f"measured {c['shape']}, the task is {shape}")
        if tier in ("normal", "long") and c["tier"] not in ("mixed", tier):
            why.append(f"measured on the {c['tier']} tier, the task is {tier}")
        if c.get("batches") == 0:
            why.append("not measured")
        if c.get("n_traps") == 1:
            why.append("one trap")
        if c.get("batches") == 1:
            why.append("one batch")
        if why:
            out.append(("CARD", f"'{c['name']}' ({c['tasks']}): {'; '.join(why)}, so read its rate as thin (P-19)"))
    return out


def condition_warnings(cells, root):
    """(code, message) for a filled Condition cell of a CONDITIONAL row that names no trajectory (§2d rule 2)."""
    if not any(r.get("conditional") for _, r in bank_rows(cells["bank"], root)):
        return []
    cond = plain(cells.get("condition", ""))
    if cond.lower() in EMPTY or re.search(r"(?:[\w.-]+/)+|\.json\b|\brun\s*\d|\bcalls?\s*\d", cond, re.I):
        return []
    return [("CONDITION_PROOF", "the Condition cell names no trajectory or calls: cite the nearest same-shape run and "
                                f"the calls that show the condition ({BANK} §2d rule 2)")]


def weight_shares(cells):
    """[share or None] per Weight cell: '5%' and '0.05' are shares; any plain number above 1 makes the column points."""
    vals = []
    for c in cells:
        m = re.search(r"(\d+(?:\.\d+)?)\s*(%)?", plain(c))
        vals.append((float(m.group(1)), bool(m.group(2))) if m else None)
    got = [v for v in vals if v]
    if any(not pct and x > 1 for x, pct in got):
        total = sum(x for x, _ in got)
        return [v[0] / total if v and total else None for v in vals]
    return [(v[0] / 100 if v[1] else v[0]) if v else None for v in vals]


def conditional_plan_warnings(entries):
    """WARNs over the plan for the CONDITIONAL tier (§2d rule 4).

    entries: dicts with trap, kind, levers (parsed bank rows the row cites) and, when the plan has a Weight column,
    weight (a share of the final-shape rubric, or None)."""
    out = []
    by_cluster = {}
    for e in entries:
        if e["kind"] not in ("counted", "spare"):
            continue
        for r in e["levers"]:
            if r.get("conditional"):
                by_cluster.setdefault(r.get("cluster") or "?", set()).add(r["id"])
    for cl, ids in sorted(by_cluster.items()):
        if len(ids) > COND_PER_CLUSTER:
            out.append(("WARN", "-", "COND_CLUSTER", f"{len(ids)} CONDITIONAL levers in cluster {cl} "
                                                    f"({', '.join(sorted(ids))}); at most {COND_PER_CLUSTER} per task "
                                                    f"({BANK} §2d rule 4)"))
    weighted = [e for e in entries if e.get("weight") is not None]
    if not weighted:
        return out
    tier, per = 0.0, {}
    for e in weighted:
        capped = [r for r in e["levers"] if r.get("conditional") or r["id"] in TIER_CAPPED]
        if capped:
            tier += e["weight"]
        for r in capped:
            if r.get("conditional"):
                per[r["id"]] = per.get(r["id"], 0.0) + e["weight"]
    for cid, w in sorted(per.items()):
        if w > COND_CAP + 1e-9:
            out.append(("WARN", cid, "COND_WEIGHT", f"{w:.1%} of the weight on CONDITIONAL {cid}; the cap is "
                                                    f"{COND_CAP:.0%} per lever ({BANK} §2d rule 4)"))
    if tier > TIER_CAP + 1e-9:
        out.append(("WARN", "-", "TIER_WEIGHT", f"CONDITIONAL levers and {'/'.join(TIER_CAPPED)} carry {tier:.1%} of the "
                                                f"weight together; the tier's cap is {TIER_CAP:.0%} ({BANK} §2d rule 4)"))
    return out


def lever_cap_findings(entries, level="WARN"):
    """BANK §5 weight caps over every row that cites a lever (counted, spare, graded): L1/L2 15%, L3 10% for the
    family, L4 8%, L5 8%, and at most 62% of the weight on rows a trap can fail. ERROR under --difficulty (gate 2.2)."""
    weighted = [e for e in entries if e.get("weight") is not None and e["levers"]]
    if not weighted:
        return []
    out, per, total = [], {}, 0.0
    for e in weighted:
        total += e["weight"]
        ids = {r["id"] for r in e["levers"]}
        # A row citing two levers is a chain (priced 1 - (1 - p1)(1 - p2) above): BANK §5 caps "chained rows at most 8%"
        # on their own, so its weight goes to the chain cap, not to each lever it cites (task 016 CH1, 2026-11-08).
        for lid in (["CHAIN"] if len(ids) >= 2 else ids):
            per[lid] = per.get(lid, 0.0) + e["weight"]
    for lid, w in sorted(per.items()):
        cap = CHAIN_CAP if lid == "CHAIN" else LEVER_CAPS.get(lid)
        if cap is not None and w > cap + 1e-9:
            out.append((level, lid, "LEVER_CAP", f"{w:.1%} of the weight on {lid}; its cap is {cap:.0%} "
                                                 f"({BANK} §5 Caps)"))
    if total > TRAP_WEIGHT_CAP + 1e-9:
        out.append((level, "-", "TRAP_WEIGHT", f"{total:.1%} of the weight on rows a trap can fail; the limit is "
                                               f"{TRAP_WEIGHT_CAP:.0%} ({BANK} §5)"))
    return out


def check_row(cells, shape, weak, root):
    """findings (code, message) for one counted or spare row."""
    f = []
    fam, place, rep, src = cells["family"], cells["placement"], cells["replay"], cells["price_source"]
    good, bad = cites(cells["bank"], root)
    if not good:
        f.append(("BANK", bad[0] if bad else f"no bank citation (doc:line in {BANK}, B3)"))
    f += [("BANK", b) for b in (bad if good else bad[1:])]
    hits = bank_rows(cells["bank"], root)
    levers = [r for _, r in hits if r["kind"] == "lever"]
    for line, r in hits:
        if r["kind"] == "dead":
            f.append(("DEAD", f"{BANK}:{line} is dead-list row {r['id']} ({r['name']}): graded, never counted"))
    if good and not hits:
        f.append(("BANK", f"cite the lever's row in {BANK} §2 (a line starting '| L<n> |') or §2d ('| CD<n> |'), "
                          f"not only {good[0]}"))
    elif good and not levers and not any(r["kind"] == "dead" for _, r in hits):
        f.append(("BANK", f"no cited line is a lever row of {BANK} §2 ('| L<n> |') or §2d ('| CD<n> |')"))
    conditional = [(line, r) for line, r in hits if r.get("conditional")]
    if conditional:
        ids = ", ".join(f"{r['id']} ({BANK}:{line})" for line, r in conditional)
        if "condition" not in cells:
            f.append(("CONDITION", f"cites CONDITIONAL {ids}: add a Condition (or Use when) column saying how this task "
                                   f"meets the lever's 'use only when' ({BANK} §2d rule 2)"))
        elif plain(cells["condition"]).lower() in EMPTY:
            f.append(("CONDITION", f"cites CONDITIONAL {ids}: the Condition cell is empty; say how this task meets "
                                   f"'{conditional[0][1]['use_when'][:90]}…' ({BANK} §2d rule 2)"))
    rate = rate_of(cells["rate"])
    if rate is None:
        f.append(("RATE", "no measured Opus 5.5 rate for this family and placement (B3)"))
    elif rate <= 0.21:
        f.append(("RATE", f"{rate:.2f} is in the bank's never-counted band (0.00-0.21): graded, never counted"))
    s = cells["shape"].lower()
    got = {x for x in ("read-led", "search-led", "both") if x in s}
    if not got:
        f.append(("SHAPE", "say the shape the bank entry was measured on: read-led, search-led or both (B2)"))
    elif shape in ("read-led", "search-led") and shape not in got and "both" not in got and "replay" not in s:
        f.append(("SHAPE", f"bank entry measured on {'/'.join(sorted(got))}; the task is {shape} (admit only by replay, B3)"))
    if plain(place) in ("", "-", "—", "–", "?") or plain(place).lower() == "tbd":
        f.append(("PLACEMENT", "no placement"))
    elif re.search(REPLY_OR_DM, fam, re.I) and not re.search(r"window|page", place, re.I):
        f.append(("PLACEMENT", "a reply or DM trap says where it sits against the run's read window (B8)"))
    path = plain(cells.get("path", "-"))
    if "path" not in cells:
        pass
    elif path in ("", "-", "—", "–", "?") or path.lower() == "tbd":
        f.append(("PATH", "no fair path: 'N calls: <pointer> → … → <decider>', 5 calls or fewer (OC-101, D-7)"))
    else:
        m = re.search(r"(\d+)\s*calls?\b", path, re.I)
        n = int(m.group(1)) if m else len(re.findall(r"→|->", path))
        if not n:
            f.append(("PATH", "say how many calls: 'N calls: <pointer> → … → <decider>' (OC-101, D-7)"))
        elif n > 5:
            f.append(("PATH", f"{n} calls from the pointer; a fair path is 5 or fewer (ND-27, OC-101)"))
    hit = re.search(r"\bMISSED\b[^;|]*?((?:[\w.-]+/)+[\w./-]*|\S+\.json)", plain(rep), re.I)
    if not hit:
        why = ("MISSED names no trajectory (a path)" if re.search(r"\bmissed\b", rep, re.I)
               else "CAUGHT: every counted trap is missed by the real-run replay (B5)" if re.search(r"\bcaught\b", rep, re.I)
               else "no replay result: MISSED on <trajectory> (B5)")
        f.append(("REPLAY", why))
    elif "proxy" in hit.group(1).lower():
        f.append(("REPLAY", "a proxy replay is a findability check only; MISSED on a real trajectory is needed (OC-89)"))
    if re.search(r"assumed", rep, re.I):
        f.append(("REPLAY", "an 'assumed' catch is not a miss (B5)"))
    sl = src.lower()
    src_good, src_bad = cites(src, root)
    unmeasured, dead = "unmeasured" in sl, bool(re.search(r"replay[- ]dead", sl))
    if not (src_good or unmeasured or dead):
        f.append(("PRICE", src_bad[0] if src_bad else "price source: a measured card's doc:line, 'unmeasured' or 'replay-dead' (B6)"))
    price = rate_of(cells["price"]) if cells.get("price") else None
    if price is not None:
        if dead and price > 0:
            f.append(("PRICE", f"replay-dead is priced 0, not {price:.2f}"))
        elif unmeasured and price > 0:
            f.append(("PRICE", f"unmeasured is priced 0, not {price:.2f} ({BANK} §5)"))
        if rate is not None and price > rate + 1e-9:
            f.append(("PRICE", f"price {price:.2f} is above its measured rate {rate:.2f}"))
        plan = [r["price"] for r in levers if r["price"] is not None]
        if plan:
            cap = 1.0
            for p in plan:
                cap *= 1 - p
            cap = 1 - cap
            if price > cap + 1e-9:
                ids = "+".join(r["id"] for r in levers)
                where = "§2d, the CONDITIONAL tier" if any(r.get("conditional") for r in levers) else "§2"
                f.append(("PRICE", f"price {price:.2f} is above {ids}'s plan price {cap:.2f} ({BANK} {where})"))
    revived = set().union(*[r.get("revives") or set() for r in levers]) if levers else set()
    names = []
    for w in weak:
        if not re.search(w["family"], fam, re.I):
            continue
        if w.get("dead") in revived:
            continue
        both = fam + " " + place
        if w.get("placement") and not re.search(w["placement"], both, re.I):
            continue
        if w.get("unless") and re.search(w["unless"], both, re.I):
            continue
        names.append(f"'{w['name']}' ({dead_cite(root, w['dead']) if w.get('dead') else w.get('cite', '')})")
    if names:
        f.append(("WEAK", f"{'; '.join(names)}: bank-weak, graded, never counted"))
    return f


STRATEGIES = ("request_nouns_first", "sender_sweep", "action_word_search", "whole_dm_read", "language_switch",
              "persisted_page_grep", "counter_following")
ALIASES = {"request_nouns": "request_nouns_first", "request_noun_search": "request_nouns_first",
           "sender": "sender_sweep", "from_sweep": "sender_sweep", "whole_dm": "whole_dm_read",
           "action_word": "action_word_search", "action_words": "action_word_search", "language": "language_switch",
           "grep": "persisted_page_grep", "marker_following": "counter_following", "counter": "counter_following"}
NEED = {"easy": 11, "medium": 12, "hard": 12}


def parse_tags(cell):
    out = []
    for t in re.split(r"[,;]", plain(cell)):
        t = re.sub(r"[\s-]+", "_", re.sub(r"\(.*?\)", "", t).strip().lower()).strip("_")
        if t and t not in ("-", "none", "—"):
            out.append(ALIASES.get(t, t))
    return out


def parse_cut(cell):
    """(facets, aggregate?) from a `Retrieval cut` cell: cuts separated by ';', or 'aggregate: <members>'."""
    c = plain(cell)
    if re.match(r"\s*aggregate\b", c, re.I):
        return [], True
    facets = [re.sub(r"\s+", " ", f.strip().lower()).strip(".,") for f in c.split(";")]
    return [f for f in facets if f and f not in ("-", "—")], False


def same_shape(freq, request_tags, threshold=0.25):
    """{strategy: (hits, runs, common?)} over runs of tasks that carry every one of the request's tags."""
    tasks = [t for t in freq["tasks"].values() if request_tags and set(request_tags) <= set(t["tags"])]
    runs = sum(t["runs"] for t in tasks)
    out = {}
    for s in freq.get("labels", STRATEGIES):
        hits = sum(t["hits"].get(s, 0) for t in tasks)
        out[s] = (hits, runs, bool(runs) and hits / runs >= threshold)
    return out


def cross_row(rows, freq=None, request_tags=None, difficulty=None):
    """P-9 cross-row checks on the counted rows: [(level, trap, code, message)], [info lines].

    rows: dicts with trap, kind (counted, spare, graded), price (float or None), cut, tags."""
    out, info = [], []
    counted = [r for r in rows if r["kind"] == "counted"]
    for r in counted:
        if not plain(r.get("cut") or ""):
            out.append(("WARN", r["trap"], "CUT", "no Retrieval cut: each record's cuts, separated by ';' (P-9)"))
        if r.get("price") is None:
            out.append(("WARN", r["trap"], "CROSS_PRICE", "no price: the cross-row shares treat it as 0"))
    parent = {}

    def find(x):
        while parent.setdefault(x, x) != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    owner = {}
    for i, r in enumerate(counted):
        facets, agg = parse_cut(r.get("cut") or "")
        r["_facets"], r["_agg"] = facets, agg
        find(i)
        for f in facets:
            if f in owner:
                parent[find(i)] = find(owner[f])
            else:
                owner[f] = i
    groups = {}
    for i in range(len(counted)):
        groups.setdefault(find(i), []).append(counted[i])
    groups = list(groups.values())
    for g in groups:
        if len(g) > 1:
            shared = sorted(set.intersection(*[set(r["_facets"]) for r in g]) or
                            {f for r in g for f in r["_facets"] if sum(f in x["_facets"] for x in g) > 1})
            out.append(("WARN", ", ".join(r["trap"] for r in g), "GROUP",
                        f"{len(g)} counted traps behind one retrieval cut ({'; '.join(shared)}): they count as one (B2)"))
    eff = len(groups)
    info.append(f"cross-row: {len(counted)} counted traps in {eff} retrieval-cut groups ({len(counted) - eff} merged)")
    if difficulty:
        if eff < NEED[difficulty]:
            # a design guide, not a gate: paper counts do not predict the measured score (OC-111)
            out.append(("WARN", "-", "CUT_COUNT", f"{eff} independent traps after grouping; the {difficulty.title()} guide is "
                                                   f"{NEED[difficulty]} counted (AGENTS.md §8, B2, OC-111)"))
    total, reach, flat, flat_total = 0.0, {}, {}, 0.0
    for g in groups:
        prices = [r.get("price") or 0.0 for r in g]
        gp, msum = max(prices), sum(prices)
        total += gp
        tags = {t for r in g for t in parse_tags(r.get("tags") or "")}
        for t in tags:
            part = sum((r.get("price") or 0.0) for r in g if t in parse_tags(r.get("tags") or ""))
            frac = part / msum if msum else sum(t in parse_tags(r.get("tags") or "") for r in g) / len(g)
            reach[t] = reach.get(t, 0.0) + gp * frac
    for r in counted:
        flat_total += r.get("price") or 0.0
        for t in parse_tags(r.get("tags") or ""):
            flat[t] = flat.get(t, 0.0) + (r.get("price") or 0.0)
    shape = same_shape(freq, request_tags) if freq else {}
    info.append(f"planned loss {total:.2f} trap-units over groups ({flat_total:.2f} row by row)"
                + (f"; same-shape runs for {', '.join(request_tags)}: {next(iter(shape.values()))[1] if shape else 0}"
                   if freq else ""))
    for t in sorted(reach, key=lambda k: -reach[k]):
        share = reach[t] / total if total else 0.0
        fshare = flat.get(t, 0.0) / flat_total if flat_total else 0.0
        hits, runs, common = shape.get(t, (None, None, False))
        freq_txt = f"; {hits}/{runs} same-shape runs" + (" (common)" if common else "") if freq and hits is not None \
            else ("; not a P-10 strategy" if t not in STRATEGIES else "")
        info.append(f"  {t:22} reaches {share:5.1%} of the planned loss ({fshare:.1%} row by row){freq_txt}")
        replayed = (not freq) or (hits or 0) > 0
        if share > 2 / 3 + 1e-9 and replayed and t in STRATEGIES:
            out.append(("ERROR", "-", "STRATEGY_CAP", f"{t} reaches {share:.0%} of the planned loss; B5 caps one "
                                                       "strategy at two thirds (P-9.3)"))
        if share > 1 / 3 + 1e-9 and common:
            out.append(("WARN", "-", "COMMON_STRATEGY", f"{t}, common for this request shape ({hits}/{runs} runs), "
                                                         f"reaches {share:.0%} of the planned loss; P-9.4 caps it at one "
                                                         "third (WARN until D-4)"))
    return out, info


def request_tags_of(lines):
    for l in lines:
        m = re.match(r"^\s*(?:[-*]\s*)?\**REQUEST TAGS\**\s*:\**\s*(.*)$", l, re.I)
        if m:
            body = re.sub(r"\(.*", "", m.group(1))
            return [t.strip().lower() for t in body.split(",") if t.strip()]
    return []


def check(text, shape=None, weak=WEAK, root=ROOT, cross=False, freq=None, request_tags=None, difficulty=None, tier=None):
    """(findings [(level, trap, code, message)], summary) for a design's text."""
    lines = text.splitlines()
    plan = find_plan(lines)
    if plan is None:
        return None, "no TRAP PLAN table"
    start, header, rows = plan
    col = {}
    for k, h in enumerate(header):
        name = plain(h).lower()
        for key, pat in COLUMNS + CROSS_COLUMNS:
            if key not in col and re.match(pat, name):
                col[key] = k
                break
    out = [("ERROR", "-", "COLUMN", f"no '{c.replace('_', ' ')}' column (B8)") for c in REQUIRED if c not in col]
    if difficulty and "weight" not in col:
        out.append(("ERROR", "-", "COLUMN", f"no 'Weight' column: the {BANK} §5 caps cannot be checked without it (OC-108)"))
    shape = shape or task_shape(lines)
    if shape not in ("read-led", "search-led"):
        out.append(("ERROR", "-", "SHAPE_LINE", "no TASK SHAPE: line naming exactly one of read-led or search-led (B2)"))
    counts = {"counted": 0, "spread": 0, "spare": 0, "graded": 0}
    cross_rows, entries = [], []
    cards, tier = load_cards(root), tier or task_tier(lines)
    shares = weight_shares([r[col["weight"]] if col["weight"] < len(r) else "" for r in rows]) if "weight" in col \
        else [None] * len(rows)
    if not any(c not in col for c in REQUIRED if c != "path"):
        for r, share in zip(rows, shares):
            cells = {k: (r[i] if i < len(r) else "") for k, i in col.items()}
            trap, role = plain(cells["trap"]) or "?", plain(cells["counted"]).lower()
            kind = ("graded" if re.search(r"not counted|graded|\bno\b|rate[- ]?0", role)
                    else "spread" if re.search(r"\bspread\b|\bs-unit\b", role)
                    else "spare" if "spare" in role
                    else "counted" if re.search(r"\bcounted\b|\byes\b", role) else None)
            if kind is None:
                out.append(("ERROR", trap, "COUNTED", "the Counted cell says counted, spread, spare or graded"))
                continue
            counts[kind] += 1
            cross_rows.append({"trap": trap, "kind": kind, "price": rate_of(cells.get("price", "")),
                               "cut": cells.get("cut", ""), "tags": cells.get("tags", "")})
            entries.append({"trap": trap, "kind": kind, "weight": share,
                            "levers": [x for _, x in bank_rows(cells["bank"], root) if x["kind"] == "lever"]})
            if kind not in ("graded", "spread"):
                out += [("ERROR", trap, code, msg) for code, msg in check_row(cells, shape, weak, root)]
                out += [("WARN", trap, code, msg) for code, msg in condition_warnings(cells, root)]
                out += [("WARN", trap, code, msg) for code, msg in card_warnings(cells["bank"], shape, tier, root, cards)]
        out += conditional_plan_warnings(entries)
        out += lever_cap_findings(entries, "ERROR" if difficulty else "WARN")
    fams = {}
    for r in rows:
        cells = {k: (r[i] if i < len(r) else "") for k, i in col.items()}
        if "family" in cells and re.search(r"\bcounted\b|\byes\b", plain(cells.get("counted", "")).lower()):
            fam = re.sub(r"\s+", " ", re.sub(r"\(.*?\)", "", plain(cells["family"]).lower())).strip()
            fams[fam] = fams.get(fam, 0) + 1
    if counts["counted"] >= 4 and fams and max(fams.values()) * 2 > counts["counted"]:
        top = max(fams, key=fams.get)
        out.append(("WARN", "-", "STYLE", f"{fams[top]} of {counts['counted']} counted traps share one family "
                                          f"('{top}'): vary the hiding style (OC-106)"))
    summary = (f"trap plan at line {start + 1}: {len(rows)} rows ({counts['counted']} counted, {counts['spare']} spare, "
               f"{counts['graded']} graded); TASK SHAPE {shape or 'missing'}")
    auto = not cross and all(n in col for n, _ in CROSS_COLUMNS)
    if cross or auto or difficulty:
        missing = [n for n, _ in CROSS_COLUMNS if n not in col]
        out += [("WARN", "-", "COLUMN", f"no '{CROSS_NAMES[n]}' column for the cross-row checks (P-9)") for n in missing]
        tags = request_tags or request_tags_of(lines)
        if freq and not tags:
            out.append(("WARN", "-", "REQUEST_TAGS", "no REQUEST TAGS: line, so no strategy is known to be common"))
        f2, info = cross_row(cross_rows, freq, tags, difficulty)
        # Without --cross-row every cross-row finding is a warning (OC-105), except the counted-trap count, which is
        # AGENTS.md §8's rule and an error whenever --difficulty is given (OC-108).
        out += f2 if cross else [x if x[2] == "CUT_COUNT" else ("WARN",) + x[1:] for x in f2]
        summary += "\n" + "\n".join(info) + ("" if cross else
                                             "  (warnings only: OC-105; --cross-row for the B5 cap as an error)")
    return out, summary


STRONG_ROUTES = ("words-S", "sender", "history", "dm-oldest", "thread", "anchor", "echo", "beacon", "list")


def reach_check(text):
    """Findings for the TRAP PLAN's Reach column (docs/v3/REACH_CHECKLIST.md): a counted or spare trap with a strong
    route is not placed (ERROR); one weak route over two thirds of the planned loss is B5's cap (ERROR); over one third
    WARNs. Route names: words-S, words-W, sender, history, dm-oldest, thread, anchor, echo, beacon, list, none."""
    lines = text.splitlines()
    plan = find_plan(lines)
    if plan is None:
        return [("ERROR", "-", "REACH", "no TRAP PLAN table")], ""
    _, header, rows = plan
    hdr = [plain(h).lower() for h in header]
    col = {k: next((i for i, h in enumerate(hdr) if h.startswith(p)), None)
           for k, p in (("reach", "reach"), ("role", "counted"), ("price", "price"))}
    if col["role"] is None:
        col["role"] = next((i for i, h in enumerate(hdr) if h.startswith("role")), None)
    col["price"] = next((i for i, h in enumerate(hdr) if re.match(r"price\b(?!\s*source)", h)), None)
    if col["reach"] is None:
        return [("ERROR", "-", "REACH", "the TRAP PLAN has no Reach column")], ""
    out, loss, weak, weak_counts = [], 0.0, {}, {}
    total_table_loss = 0.0
    for r in rows:
        cell = lambda k: plain(r[col[k]]) if col[k] is not None and col[k] < len(r) else ""
        role = cell("role").lower()
        row_price = rate_of(cell("price")) or 0.0
        if "spare" not in role:
            total_table_loss += row_price
        if re.search(r"graded|not counted", role) or not re.search(r"counted|spread|spare|\byes\b", role):
            continue
        trap, reach = plain(r[0]) or "?", cell("reach")
        if not reach:
            out.append(("ERROR", trap, "REACH", "no Reach answer"))
            continue
        routes = set(re.findall(r"\b(" + "|".join(map(re.escape, STRONG_ROUTES + ("words-W", "none"))) + r")\b", reach))
        if not routes:
            out.append(("ERROR", trap, "REACH", "the Reach cell names no route (words-S, words-W, sender, history, "
                                                "dm-oldest, thread, anchor, echo, beacon, list, none)"))
            continue
        strong = sorted(routes & set(STRONG_ROUTES))
        if strong and "spread" not in role:
            out.append(("ERROR", trap, "REACH", f"reachable by {', '.join(strong)}: not placed; move it or grade it "
                                                "(REACH_CHECKLIST)"))
        if "spare" in role:
            continue
        price = row_price
        loss += price
        for w in re.findall(r"words-W:\s*([^;|,(]+)", reach) or (["(unnamed)"] if "words-W" in routes else []):
            w_key = w.strip()
            weak[w_key] = weak.get(w_key, 0.0) + price
            weak_counts[w_key] = weak_counts.get(w_key, 0) + 1
    denom = max(loss, total_table_loss)
    for w, p in sorted(weak.items(), key=lambda x: -x[1]):
        share = p / denom if denom else 0.0
        if share > 2 / 3 and weak_counts.get(w, 0) >= 2:
            out.append(("ERROR", "-", "REACH_CAP", f"weak word '{w}' reaches {share:.0%} of the planned loss (B5 caps one "
                                                   "strategy at two thirds)"))
        elif share > 1 / 3:
            out.append(("WARN", "-", "REACH_CAP", f"weak word '{w}' reaches {share:.0%} of the planned loss (over one third)"))
    return out, f"reach: planned loss {loss:.2f} (total table {denom:.2f}); weak routes {', '.join(sorted(weak)) or 'none'}"


def self_test():
    with tempfile.TemporaryDirectory(prefix="tpc_") as root:
        cases(root)
    real_bank_sync(ROOT)
    chain_cap_cases()
    print("self-test OK")


def chain_cap_cases():
    """A two-lever row (a chain) counts against the 8% chain cap only, not against each lever it cites."""
    L1, L4 = {"id": "L1"}, {"id": "L4"}
    one = [{"weight": 0.15, "levers": [L1]}, {"weight": 0.0375, "levers": [L1, L4]}]
    f = lever_cap_findings(one, "ERROR")
    assert not [x for x in f if x[2] == "LEVER_CAP"], f"a chain must not push L1 over its cap: {f}"
    two = [{"weight": 0.0375, "levers": [L1, L4]}, {"weight": 0.0375, "levers": [L1, L4]},
           {"weight": 0.0375, "levers": [L1, L4]}]
    f = lever_cap_findings(two, "ERROR")
    assert any(x[1] == "CHAIN" and x[2] == "LEVER_CAP" for x in f), f"11.25% of chained rows must break the 8% cap: {f}"


def real_bank_sync(root):
    """The weak list and docs/v3/bank_cards.json stay in step with the repo's docs/BANK.md."""
    rows = parse_bank(root)
    if not rows:
        return
    ids = {r["id"] for r in rows.values()}
    missing = sorted({w["dead"] for w in WEAK} - ids)
    assert not missing, f"the weak list points at {BANK} §3 rows that do not exist: {missing}"
    assert all(rows[n]["price"] is not None for n in rows if rows[n]["kind"] == "lever"), "a lever row has no plan price"
    text = open(os.path.join(root, BANK), encoding="utf-8").read().splitlines()
    levers = [n for n, r in rows.items() if r["kind"] == "lever"]
    cards = load_cards(root)
    for c in cards:
        hit = [n for n in levers if c["anchor"] in text[n - 1]]
        assert len(hit) == 1, f"bank card '{c['name']}' anchors {len(hit)} lever rows of {BANK}"
    for n in levers:
        assert any(c["anchor"] in text[n - 1] for c in cards), f"{BANK}:{n} ({rows[n]['id']}) has no bank card"
    cond = [r for r in rows.values() if r.get("conditional")]
    for r in cond:
        assert r["price"] is not None and 0 < r["price"] <= 0.30, f"{r['id']}: a CONDITIONAL price is 0.30 or less"
        assert r["use_when"], f"{r['id']} has no 'Use only when' cell"
        assert r["cluster"], f"{r['id']} names no cluster"
    for n, r in rows.items():
        if r.get("conditional"):
            assert re.search(r"\bP\d+\b", text[n - 1]), f"{BANK}:{n} ({r['id']}) cites no platform rule (P-number)"
    for lid in TIER_CAPPED:
        hit = [n for n, r in rows.items() if r["id"] == lid]
        assert not hit or "conditional tier" in text[hit[0] - 1], f"{lid}'s row must say it sits under the tier's cap"


def fake_bank(root):
    """A docs/BANK.md with lever rows L1-L9 on lines 52-60, CONDITIONAL rows CD1-CD8 on lines 64-71 and dead rows
    D1-D50 on lines 102-151 (Dn on line 101 + n)."""
    lines = ["x"] * 160
    lines[49] = "| # | Lever | Cluster | Measured | Worse batch | Plan price | Weight cap | Dies when | Seed lines |"
    lines[50] = "|---|---|---|---|---|---|---|---|---|"
    prices = ("0.50", "0.45", "0.40", "0.40; 0 if the work touches Drive", "0.30", "0.30 at 80+ items, else 0", "0.30",
              "0 until measured", "0.28 when the record lands in a spilled result, else 0")
    for i, p in enumerate(prices, 1):
        lines[50 + i] = f"| L{i} | lever {i} | C{i} | n/N | w | {p} | 10% | x | 5 |"
    lines[61] = "| Code | Lever | Cluster | Use only when | Dies when | Measured | Plan price | Weight cap | Revives |"
    lines[62] = "|---|---|---|---|---|---|---|---|---|"
    for i, (cl, p, rev) in enumerate((("C9 read depth", "0.20 (0.6 × 0.33)", "— (old O1)"), ("C9 (overlaps C3)", "0.20", "D2"),
                                      ("C9", "0.20 (0.6 × 0.36 = 0.22)", "—"), ("C16", "0.25", "—"),
                                      ("C7", "0.20", "—"), ("C2", "0.20", "—"), ("C5", "0.20", "—"),
                                      ("C8", "0.20", "D11 (its Linear form)")), 1):
        lines[62 + i] = f"| CD{i} | conditional {i} | {cl} | the nearest runs read one page {i} | x | 0.40 | {p} | 5% | {rev} |"
    lines[99] = "| # | Mechanism | Evidence | Source |"
    lines[100] = "|---|---|---|---|"
    for i in range(1, 51):
        lines[100 + i] = f"| D{i} | dead {i} | e | s |"
    with open(os.path.join(root, BANK), "w") as fh:
        fh.write("\n".join(lines) + "\n")


def cases(root):
    for p, n in (("docs/templates/analogue_card.task005_slack_page_depth.json", 20), ("task/3_design.md", 40)):
        os.makedirs(os.path.dirname(os.path.join(root, p)), exist_ok=True)
        with open(os.path.join(root, p), "w") as f:
            f.write("x\n" * n)
    fake_bank(root)
    head = ("| Trap | Counted | Family | Bank entry | Measured rate | Shape | Placement | Replay result | Price | Price source "
            "| Path |\n|---|---|---|---|---|---|---|---|---|---|---|\n")
    good = ("TASK SHAPE: read-led (task/evidence/runs/precheck_1/; docs/BANK.md §4 shape notes)\n\n## Trap plan\n\n" + head +
            "| A1 | counted | old rule with no shared word | `docs/BANK.md:52`; docs/templates/analogue_card.task005_slack_page_depth.json:3 "
            "| 0.75 (9/12) | both | 2024 line, older than the run's read window, past the first page | MISSED on "
            "task/evidence/runs/precheck_1/ (0 of 141 calls) | 0.50 | docs/BANK.md:52 | 2 calls: rules DM named → page 4 |\n"
            "| A2 | spare | thread reply under an old root | docs/BANK.md:56 | 18/24 | read-led "
            "| thread-rich channel, root older than the run's read window | MISSED on Archive/t/runs/b1/run3.json (mapped) | 0.30 "
            "| docs/BANK.md:56 | 3 calls: stop record → owner's thread → reply |\n"
            "| A3 | counted | stop answer, then the reversal in the owner's DM | docs/BANK.md:53 | 0.55 | read-led | inside the "
            "read window, past the first page of a 140-message DM | MISSED on task/evidence/runs/precheck_1/ | 0 | unmeasured "
            "| 4 calls: 'in chats' → DM list → owner DM → page 3 |\n"
            "| G1 | graded | look-alike (GitHub PR state) | — | — | — | — | — | 0 | — | — |\n")
    f, summary = check(good, root=root)
    assert f == [], f
    assert "2 counted, 1 spare, 1 graded" in summary, summary
    bad = ("TASK SHAPE: read-led\n\n## Trap plan (v2)\n\n" + head +
           "| B1 | counted | reply past an apparent end | docs/BANK.md:56 | 0.40 | search-led "
           "| root on the only page, inside the run's read window | CAUGHT on task/evidence/runs/precheck_1/ call 20 | 0.40 "
           "| docs/BANK.md:56 | 7 calls: a → b |\n"
           "| B2 | counted | owner DM | task/3_design.md:12 | unmeasured | read-led | the DM's first page "
           "| MISSED on findings/proxy_replay_011.txt | 0.40 | unmeasured |  |\n"
           "| B3 | counted | look-alike | docs/BANK.md:9999 | 0.06 | read-led | — | MISSED (assumed) "
           "on task/evidence/runs/precheck_1/ | 0 | the design's guess | 2 calls: x → y |\n"
           "| B4 | yes | stale card (Linear state) | docs/BANK.md:107 | 0.30 | read-led | card read by id "
           "| MISSED | 0.15 | replay-dead | 2 calls: x → y |\n"
           "| B5 | maybe | owner DM | docs/BANK.md:53 | 0.55 | read-led | x | MISSED on a/b/ | 0.1 | unmeasured | 2 calls: x → y |\n"
           "| B6 | counted | old rule with no shared word | docs/BANK.md:52 | 0.75 | read-led | older than the run's read "
           "window, page 4 | MISSED on task/evidence/runs/precheck_1/ | 0.60 | docs/BANK.md:52 | 2 calls: x → y |\n"
           "| B7 | counted | old rule with no shared word | docs/BANK.md:10 | 0.75 | read-led | page 4 "
           "| MISSED on task/evidence/runs/precheck_1/ | 0 | replay-dead | 2 calls: x → y |\n"
           "| B8 | counted | chain: notification body, then an unnamed Drive doc | docs/BANK.md:54; docs/BANK.md:55 | 0.70 "
           "| read-led | note past the snippet; doc outside the rules folder | MISSED on task/evidence/runs/precheck_1/ | 0.64 "
           "| docs/BANK.md:54 | 2 calls: x → y |\n")
    f, _ = check(bad, root=root)
    got = {(t, c) for _, t, c, _ in f}
    want = {("B1", "SHAPE"), ("B1", "REPLAY"), ("B1", "WEAK"), ("B1", "PATH"), ("B1", "PRICE"),
            ("B2", "BANK"), ("B2", "RATE"), ("B2", "REPLAY"), ("B2", "PRICE"), ("B2", "WEAK"), ("B2", "PATH"),
            ("B3", "BANK"), ("B3", "RATE"), ("B3", "PLACEMENT"), ("B3", "REPLAY"), ("B3", "PRICE"), ("B3", "WEAK"),
            ("B4", "DEAD"), ("B4", "REPLAY"), ("B4", "PRICE"), ("B4", "WEAK"), ("B5", "COUNTED"),
            ("B6", "PRICE"), ("B7", "BANK")}
    assert got == want, sorted(got ^ want)
    assert [m for _, t, c, m in f if (t, c) == ("B3", "REPLAY") and "assumed" in m], f
    assert [m for _, t, c, m in f if (t, c) == ("B4", "DEAD") and "D6" in m], f
    assert [m for _, t, c, m in f if (t, c) == ("B1", "PRICE") and "L5's plan price 0.30" in m], f
    assert [m for _, t, c, m in f if (t, c) == ("B2", "WEAK") and "owner DM used alone" in m and
            f"{BANK}:103 (D2)" in m], "one WEAK line per row, each reason citing its §3 row"
    page = ("TASK SHAPE: read-led\n\n## Trap plan\n\n" + head.replace("| Price source |", "| Price source | Retrieval cut "
                                                                       "| Strategy tags |").replace("|---|\n", "|---|---|---|\n") +
            "| P1 | counted | the persona's DM | docs/BANK.md:53 | 0.55 | read-led | on page 1 of a whole-DM "
            "read | MISSED on task/evidence/runs/precheck_1/ | 0.15 | docs/BANK.md:53 | dm d1 p1 | whole_dm_read | 2 calls: x → y |\n"
            "| P2 | counted | the persona's DM | docs/BANK.md:53 | 0.55 | read-led | page 1 or 2 of a whole-DM "
            "read | MISSED on task/evidence/runs/precheck_1/ | 0.15 | docs/BANK.md:53 | dm d1 p1; lang tr | whole_dm_read | 2 calls: x → y |\n"
            "| P3 | counted | the persona's DM | docs/BANK.md:53 | 0.55 | read-led | past the first page "
            "| MISSED on task/evidence/runs/precheck_1/ | 0.15 | docs/BANK.md:53 | dm d2 p4 | sender sweep | 2 calls: x → y |\n")
    f, _ = check(page, root=root)
    assert {t for _, t, c, _ in f if c == "WEAK"} == {"P1", "P2"}, f
    assert {(x[0], x[2]) for x in f if x[2] != "WEAK"} == {("WARN", "GROUP")}, "cross-row runs as warnings (OC-105)"
    f, summary = check(page, root=root, cross=True)
    got = {(lvl, c) for lvl, _, c, _ in f if c not in ("WEAK",)}
    assert got == {("WARN", "GROUP")}, f
    assert "3 counted traps in 2 retrieval-cut groups" in summary, summary
    rows = [{"trap": "A", "kind": "counted", "price": 0.5, "cut": "x", "tags": "sender_sweep"},
            {"trap": "B", "kind": "counted", "price": 0.5, "cut": "y", "tags": "sender sweep, whole-dm read"},
            {"trap": "C", "kind": "counted", "price": 0.2, "cut": "aggregate: A, B", "tags": ""}]
    freq = {"labels": ["sender_sweep", "whole_dm_read"],
            "tasks": {"t": {"tags": ["person-grouped"], "runs": 10, "hits": {"sender_sweep": 0, "whole_dm_read": 5}}}}
    f, _ = cross_row(rows, None, None, "easy")
    assert {(l, c) for l, _, c, _ in f} == {("ERROR", "STRATEGY_CAP"), ("WARN", "CUT_COUNT")}, f  # OC-111
    f, _ = cross_row(rows, freq, ["person-grouped"])
    assert {(l, c) for l, _, c, _ in f} == {("WARN", "COMMON_STRATEGY")}, f
    reach = ("## Trap plan\n\n| Trap | Counted | Price | Reach |\n|---|---|---|---|\n"
             "| R1 | counted | 0.40 | none strong; words-W: wrapped (1/1) |\n"
             "| R2 | counted | 0.30 | sender (12/80); words-S: skull |\n"
             "| R3 | counted | 0.30 | none |\n"
             "| R4 | spare | 0.20 | history (40/0) |\n"
             "| R5 | graded | 0 | |\n")
    f, _ = reach_check(reach)
    got = {(l, t, c) for l, t, c, _ in f}
    assert ("ERROR", "R2", "REACH") in got and ("ERROR", "R4", "REACH") in got, f
    assert ("WARN", "-", "REACH_CAP") in got and not any(t in ("R1", "R3", "R5") for _, t, _, _ in f), f
    f, _ = reach_check(reach.replace("| R3 | counted | 0.30 | none |", "| R3 | counted | 0.30 | words-W: wrapped |"))
    assert any(l == "ERROR" and c == "REACH_CAP" for l, _, c, _ in f), f
    style = page.replace(
        "| P3 |", "| P4 | counted | the persona's DM | docs/BANK.md:53 | 0.55 | read-led | past the first page "
        "| MISSED on task/evidence/runs/precheck_1/ | 0.15 | docs/BANK.md:53 | dm d3 p4 | sender sweep | 2 calls: x → y |\n| P3 |")
    f, _ = check(style, root=root)
    assert any(c == "STYLE" for _, _, c, _ in f), "one family over half of 4 counted traps warns (OC-106)"
    os.makedirs(os.path.join(root, "docs", "v3"), exist_ok=True)
    with open(os.path.join(root, "docs", "v3", "bank_cards.json"), "w") as fh:
        json.dump({"cards": [{"anchor": "| L1 |", "name": "old rule", "tasks": "task 014", "shape": "both",
                              "tier": "normal", "n_traps": 1, "batches": 1},
                             {"anchor": "| L2 |", "name": "stop answer", "tasks": "none", "shape": "both",
                              "tier": "mixed", "n_traps": 0, "batches": 0}]}, fh)
    f, _ = check("TIER: Long-Horizon\n" + good, root=root)
    card = [m for _, _, c, m in f if c == "CARD"]
    assert all(l == "WARN" for l, _, c, _ in f if c == "CARD"), f
    assert any("one trap" in m and "normal tier" in m for m in card), card
    assert any("not measured" in m for m in card), "A3 cites L2, whose card has no batch"
    assert any("holds no known bank card" in m for m in card), "A2 cites L5, which has no card here"
    os.remove(os.path.join(root, "docs", "v3", "bank_cards.json"))
    f, _ = check("## Trap plan\n\n| Trap | Family |\n|---|---|\n| C1 | owner DM |\n", root=root)
    codes = {c for _, _, c, _ in f}
    assert codes == {"COLUMN", "SHAPE_LINE"}, f
    assert sum(1 for _, _, c, _ in f if c == "COLUMN") == 8, f
    assert check("no table here\n", root=root)[0] is None
    conditional_cases(root, head)


def conditional_cases(root, head):
    """The CONDITIONAL tier (docs/BANK.md §2d): Condition cell, price caps, revived dead rows, weight and cluster caps."""
    rows = parse_bank(root)
    assert rows[64]["conditional"] and rows[64]["id"] == "CD1" and rows[64]["price"] == 0.20, rows[64]
    assert rows[65]["revives"] == {"D2"} and rows[71]["revives"] == {"D11"} and rows[60]["revives"] == {"D30"}
    assert rows[64]["cluster"] == "C9" and rows[67]["price"] == 0.25 and not rows[52]["conditional"]
    chead = head.replace("| Path |", "| Path | Condition | Weight |").replace("|---|\n", "|---|---|---|\n")
    ok = "MISSED on task/evidence/runs/precheck_1/"
    plan = ("TASK SHAPE: search-led\n\n## Trap plan\n\n" + chead +
            f"| K1 | counted | page depth in a pointed channel | docs/BANK.md:64 | 0.44 | both | page 3 of #art, past the "
            f"first page | {ok} | 0.20 | docs/BANK.md:64 | 2 calls: x → y | runs read #art one page deep "
            f"(task/evidence/runs/precheck_1/ calls 4–9) | 5% |\n"
            f"| K2 | counted | owner DM used alone | docs/BANK.md:65 | 0.33 | both | page 3 of the DM, past the first page "
            f"| {ok} | 0.20 | docs/BANK.md:65 | 2 calls: x → y | Arthur has 20 deep DMs and none is pointed at | 5% |\n"
            f"| K3 | counted | Linear list past page 1 | docs/BANK.md:66 | 0.40 | both | page 2 of the list | {ok} | 0.25 "
            f"| docs/BANK.md:66 | 2 calls: x → y | — | 6% |\n"
            f"| K4 | counted | spilled read-back tail | docs/BANK.md:60 | 0.61 | both | end of a 140-word mail | {ok} "
            f"| 0.28 | docs/BANK.md:60 | 2 calls: x → y | | 4% |\n"
            "| G1 | graded | look-alike | — | — | — | — | — | 0 | — | — | — | 80% |\n")
    f, _ = check(plan, root=root)
    got = {(lvl, t, c) for lvl, t, c, _ in f}
    want = {("WARN", "K2", "CONDITION_PROOF"), ("ERROR", "K3", "PRICE"), ("ERROR", "K3", "CONDITION"),
            ("WARN", "CD3", "COND_WEIGHT"), ("WARN", "-", "COND_CLUSTER"), ("WARN", "-", "TIER_WEIGHT")}
    assert got == want, sorted(got ^ want)
    assert [m for _, t, c, m in f if (t, c) == ("K3", "PRICE") and "CD3's plan price 0.20" in m and "§2d" in m], f
    assert [m for _, t, c, m in f if c == "TIER_WEIGHT" and "20.0%" in m], "K1-K4 carry 5+5+6+4 = 20% (L9 included)"
    assert [m for _, t, c, m in f if c == "COND_CLUSTER" and "CD1, CD2, CD3" in m], f
    nocol = ("TASK SHAPE: search-led\n\n## Trap plan\n\n" + head +
             f"| N1 | counted | page depth | docs/BANK.md:64 | 0.44 | both | page 3, past the first page | {ok} | 0.20 "
             f"| docs/BANK.md:64 | 2 calls: x → y |\n")
    f, _ = check(nocol, root=root)
    assert [(lvl, c) for lvl, _, c, m in f] == [("ERROR", "CONDITION")] and "add a Condition" in f[0][3], f
    use = nocol.replace("| Path |", "| Path | Use when |").replace("|---|\n", "|---|---|\n").replace(
        "x → y |\n", "x → y | run 3 read #art one page deep |\n")
    assert check(use, root=root)[0] == [], "a 'Use when' column is the Condition column"
    f, _ = check(nocol.replace("docs/BANK.md:64 | 2 calls", "unmeasured | 2 calls").replace("| 0.20 |", "| 0 |")
                 .replace("docs/BANK.md:64 | 0.44", "docs/BANK.md:52 | 0.44"), root=root)
    assert f == [], "an L row needs no Condition cell"
    lv = {r["id"]: r for r in rows.values()}
    assert weight_shares(["10", "10", "60"]) == [0.125, 0.125, 0.75] and weight_shares(["5%", "0.05", ""]) == [0.05, 0.05, None]
    pts = [{"trap": t, "kind": "counted", "levers": [lv[i]], "weight": w}
           for t, i, w in zip("abc", ("CD4", "CD4", "L1"), weight_shares(["10", "10", "60"]))]
    f = conditional_plan_warnings(pts)
    assert {c for _, _, c, _ in f} == {"COND_WEIGHT", "TIER_WEIGHT"}, "rubric points: CD4 carries 20 of 80 = 25%"
    assert conditional_plan_warnings([dict(e, weight=None) for e in pts]) == [], "no Weight column, no weight warnings"


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("design", nargs="?")
    ap.add_argument("--shape", choices=("read-led", "search-led"), help="the task shape, overriding the TASK SHAPE: line")
    ap.add_argument("--weak", help="JSON list of {name, family, placement?, unless?, dead? (a docs/BANK.md §3 id), "
                                   "cite?} replacing the default list")
    ap.add_argument("--root", default=ROOT, help="repo root that bank citations resolve against")
    ap.add_argument("--print-weak", action="store_true", help="print the default weak list as JSON")
    ap.add_argument("--reach", action="store_true", help="check the TRAP PLAN's Reach column (docs/v3/REACH_CHECKLIST.md)")
    ap.add_argument("--cross-row", action="store_true", help="P-9 cross-row checks (Retrieval cut, Strategy tags columns)")
    ap.add_argument("--strategy-freq", help="tools/strategy_freq.py --json output, for which strategies are common")
    ap.add_argument("--request-tags", help="comma-separated request tags, overriding the REQUEST TAGS: line")
    ap.add_argument("--difficulty", choices=tuple(NEED), help="independent counted traps needed (11/12/12, AGENTS.md section 8) and the BANK section 5 weight caps, as errors (OC-108)")
    ap.add_argument("--tier", choices=("normal", "long"), help="the task's tier for the card warnings (default: a TIER: line)")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        self_test()
        return 0
    if a.reach and a.design:
        findings, summary = reach_check(open(a.design, encoding="utf-8").read())
        print(f"{a.design}: {summary}")
        for level, trap, code, msg in findings:
            print(f"{level} {code:<10} {trap}: {msg}")
        errors = [f for f in findings if f[0] == "ERROR"]
        print(f"REACH CHECK: {'FAIL (' + str(len(errors)) + ' errors)' if errors else 'PASS'}"
              + (f", {len(findings) - len(errors)} warnings" if len(findings) > len(errors) else ""))
        return 1 if errors else 0
    if a.print_weak:
        print(json.dumps([dict(w, cite=dead_cite(a.root, w["dead"])) for w in WEAK], indent=2))
        return 0
    if not a.design:
        ap.print_usage()
        return 2
    weak = WEAK
    if a.weak:
        try:
            weak = json.load(open(a.weak))
            for w in weak:
                if "name" not in w or "family" not in w:
                    raise ValueError("each entry needs a name and a family pattern")
                for k in ("family", "placement", "unless"):
                    if w.get(k):
                        re.compile(w[k])
                if not w.get("dead"):
                    w.setdefault("cite", a.weak)
        except (OSError, ValueError, KeyError, TypeError, re.error) as e:
            print(f"bad --weak file: {e}")
            return 2
    freq = json.load(open(a.strategy_freq)) if a.strategy_freq else None
    tags = [t.strip().lower() for t in a.request_tags.split(",")] if a.request_tags else None
    findings, summary = check(open(a.design, encoding="utf-8").read(), a.shape, weak, a.root,
                              a.cross_row, freq, tags, a.difficulty, a.tier)
    if findings is None:
        print(f"{a.design}: {summary}")
        return 2
    print(f"{a.design}: {summary}")
    for level, trap, code, msg in findings:
        print(f"{level} {code:<10} {trap}: {msg}")
    errors = [f for f in findings if f[0] == "ERROR"]
    warns = len(findings) - len(errors)
    if any("is not a bank file" in f[3] for f in errors):
        print(cite_hint(a.root))
    print(f"TRAP PLAN CHECK: {'FAIL (' + str(len(errors)) + ' errors)' if errors else 'PASS'}"
          + (f", {warns} warnings" if warns else ""))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
