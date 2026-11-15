#!/usr/bin/env python3
"""builder_check: compare & sync a pasted Criteria Builder page (HTML or JSON) with task/9_rubrics.json (OC-87).

    python3 tools/builder_check.py <builder_page.html|builder_export.json> task/9_rubrics.json [--sync] [--out-dir task/paste]
    python3 tools/builder_check.py --init-working task/9_rubrics.json [--out-dir task/paste]
    python3 tools/builder_check.py --self-test

Accepts EITHER:
  - Raw HTML copied from the Criteria Builder page (table view or accordion view), OR
  - JSON exported from the Criteria Builder (automatically repairing unescaped inner double quotes P105/P110).

Normalizes platform display quirks automatically:
  - [addr](mailto:addr) -> addr (P104)
  - [domain](http://domain) -> domain (P104)
  - <msg_id@domain> -> msg_id@domain (platform strips angle brackets around email Message-IDs on save)
  - case-insensitive category ('outcome' -> 'Outcome', 'process' -> 'Process')

When `--sync` is passed (or when differences exist and `--out-dir` is given):
  1. Writes `WORKING_PLATFORM_RUBRICS.json` (clean JSON for the Rubric JSON Viewer extension).
  2. Writes `WORKING_RUBRICS_SYNC.md` and prints ONLY the compact 2-column table:
     `| Rubric # | Properties to Change (comma-separated) |`
     (no long text table — the user copies directly from the Rubric JSON Viewer extension).
Exit 0 on MATCH, 1 when differences remain.
"""

from __future__ import annotations

import argparse
import html
import json
import os
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr", "path"}
MAILTO = re.compile(r"\[([^\]\s]+@[^\]\s]+)\]\(mailto:\1\)")
AUTOLINK = re.compile(r"\[([^\]\s]+)\]\(https?://\1\)")
ANGLE_MSGID = re.compile(r"<([A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+)>")
PROPS = ("title", "weight", "category", "justification", "evidence")


class Cells(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack, self.cells, self.cur = [], [], None

    def handle_starttag(self, tag, attrs):
        if tag in VOID:
            return
        self.stack.append(tag)
        tid = dict(attrs).get("data-testid", "")
        if self.cur is None and tid.startswith("rubric-table-cell-"):
            self.cur = [tid[len("rubric-table-cell-"):], len(self.stack), []]

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if self.cur and len(self.stack) == self.cur[1]:
            self.cells.append((self.cur[0], "".join(self.cur[2]).strip()))
            self.cur = None
        if self.stack:
            self.stack.pop()

    def handle_data(self, d):
        if self.cur is not None:
            self.cur[2].append(d)


def norm(x: str | None, ignore_angle_msgid: bool = True) -> str:
    if x is None:
        return ""
    s = AUTOLINK.sub(r"\1", MAILTO.sub(r"\1", str(x)))
    if ignore_angle_msgid:
        s = ANGLE_MSGID.sub(r"\1", s)
    return re.sub(r"\s+", " ", s).strip()


def repair_builder_json(raw_text: str) -> list[dict]:
    """Parse Builder JSON export, repairing unescaped inner double quotes (PLATFORM_FACTS P105/P110)."""
    try:
        data = json.loads(raw_text)
    except json.JSONDecodeError:
        known_keys = r"(?:title|category|rubric_category|justification|evidence|weight|_title|_weight|annotations)"
        # Match every structural key-value pair `"<key>": "<value>"` where `<value>` ends only at `",\s*"<known_key>"` or `"\s*\}`
        val_pat = re.compile(
            rf'("{known_keys}"\s*:\s*")(.*?)("(?=\s*(?:,\s*"{known_keys}"\s*:|\}})))',
            re.S,
        )
        repaired_str = val_pat.sub(
            lambda m: m.group(1) + re.sub(r'(?<!\\)"', r'\"', m.group(2)) + m.group(3),
            raw_text,
        )
        data = json.loads(repaired_str)

    if isinstance(data, dict):
        data = data.get("criteria") or data.get("rubric") or data.get("rows") or []
    out = []
    for r in data:
        if not isinstance(r, dict):
            continue
        ann = r.get("annotations") if isinstance(r.get("annotations"), dict) else {}
        t = r.get("title") or r.get("_title") or ann.get("title") or ""
        w = str(r.get("weight") if r.get("weight") is not None else r.get("_weight", "")).strip()
        c = str(r.get("category") or r.get("rubric_category") or ann.get("rubric_category") or "").strip().capitalize()
        j = r.get("justification") if r.get("justification") is not None else ann.get("justification", "")
        e = r.get("evidence") if r.get("evidence") is not None else ann.get("evidence", "")
        out.append({
            "title": str(t).strip(),
            "weight": int(w) if w.isdigit() else w,
            "category": c,
            "justification": str(j).strip() if j is not None else None,
            "evidence": str(e).strip() if e is not None else None,
            "_mode": "json",
        })
    return out


def parse_accordion_items(page: str) -> tuple[list[dict], list[str]]:
    starts = [m.start() for m in re.finditer(r'data-testid="criteria-item"', page)]
    rows, titles = [], []
    for i, st in enumerate(starts):
        en = starts[i + 1] if i + 1 < len(starts) else len(page)
        chunk = page[st:en]
        if 'data-testid="criteria-edit-mode"' in chunk:
            pm = re.search(r'contenteditable="true"[^>]*>(.*?)</div>', chunk, re.S)
            t = html.unescape(re.sub(r"<[^>]+>", "", pm.group(1))).strip() if pm else ""
            wm = re.search(r'data-testid="criteria-weight-input"[^>]*value="([^"]*)"', chunk)
            w = wm.group(1).strip() if wm else ""
            cm = re.search(r'role="radio"[^>]*aria-checked="true"[^>]*value="([^"]*)"', chunk)
            c = cm.group(1).strip().capitalize() if cm else ""
            jm = re.search(r'data-field-id="justification"[^>]*>(.*?)</textarea>', chunk, re.S)
            j = html.unescape(jm.group(1)).strip() if jm else None
            em = re.search(r'data-field-id="evidence"[^>]*>(.*?)</textarea>', chunk, re.S)
            e = html.unescape(em.group(1)).strip() if em else None
            mode = "edit"
        else:
            tm = re.search(r'data-testid="criteria-title-display"[^>]*>(.*?)</div>', chunk, re.S)
            t = html.unescape(re.sub(r"<[^>]+>", "", tm.group(1))).strip() if tm else ""
            wm = re.search(r'data-testid="criteria-weight"[^>]*>(\d+)\s*points?</span>', chunk)
            w = wm.group(1).strip() if wm else ""
            cm = re.search(r'data-testid="criteria-annotation"[^>]*>(.*?)</span>', chunk, re.S)
            c = html.unescape(re.sub(r"<[^>]+>", "", cm.group(1))).strip().capitalize() if cm else ""
            jm = re.search(r'data-field-id="justification"[^>]*>(.*?)</textarea>', chunk, re.S)
            em = re.search(r'data-field-id="evidence"[^>]*>(.*?)</textarea>', chunk, re.S)
            j = html.unescape(jm.group(1)).strip() if jm else None
            e = html.unescape(em.group(1)).strip() if em else None
            mode = "view-open" if (j is not None or e is not None) else "view-collapsed"
        titles.append(t)
        rows.append({
            "title": t,
            "weight": int(w) if w.isdigit() else w,
            "category": c,
            "justification": j,
            "evidence": e,
            "_mode": mode,
        })
    return rows, titles


def parse_builder_input(text: str) -> tuple[list[dict], list[str], str]:
    """Parse either JSON export or HTML page into normalized row dicts."""
    stripped = text.lstrip()
    if stripped.startswith("[") or stripped.startswith("{"):
        rows = repair_builder_json(text)
        titles = [r["title"] for r in rows]
        return rows, titles, "json"

    p = Cells()
    p.feed(text)
    raw_rows, cur = [], {}
    for k, v in p.cells:
        if k == "_title" and cur:
            raw_rows.append(cur)
            cur = {}
        cur[k] = v
    if cur:
        raw_rows.append(cur)
    titles = [
        html.unescape(t)
        for t in re.findall(
            r'data-testid="rubric-table-title-trigger"[^>]*><span class="flex-1 min-w-0 break-words">(.*?)</span>',
            text,
            re.S,
        )
    ]
    if not raw_rows and 'data-testid="criteria-item"' in text:
        rows, titles = parse_accordion_items(text)
        return rows, titles, "accordion"

    rows = []
    for i, b in enumerate(raw_rows):
        t = titles[i] if i < len(titles) else b.get("_title", "")
        w = str(b.get("_weight", "")).strip()
        c = str(b.get("rubric_category", "")).strip().capitalize()
        rows.append({
            "title": t,
            "weight": int(w) if w.isdigit() else w,
            "category": c,
            "justification": b.get("justification", ""),
            "evidence": b.get("evidence", ""),
            "_mode": "table",
        })
    return rows, titles, "table"


def diff_props(b_row: dict, t_row: dict) -> list[str]:
    """Return list of property names that differ between platform row b_row and target row t_row."""
    changed = []
    if norm(b_row.get("title")) != norm(t_row.get("title")):
        changed.append("title")
    if str(b_row.get("weight", "")).strip() != str(t_row.get("weight", "")).strip():
        changed.append("weight")
    b_cat = str(b_row.get("category", "")).strip().capitalize()
    t_cat = str(t_row.get("category", "")).strip().capitalize()
    if b_cat != t_cat:
        changed.append("category")
    if b_row.get("justification") is not None and norm(b_row.get("justification")) != norm(t_row.get("justification")):
        changed.append("justification")
    if b_row.get("evidence") is not None and norm(b_row.get("evidence")) != norm(t_row.get("evidence")):
        changed.append("evidence")
    return changed


def render_two_tables(platform_rows: list[dict], rubric: list[dict]) -> tuple[str, list[tuple[str, str]]]:
    """Generate ONLY the compact 2-column table (Rubric # | Properties to Change, comma-separated) for the Rubric JSON Viewer."""
    table_rows: list[tuple[str, str]] = []
    n_plat = len(platform_rows)
    n_targ = len(rubric)
    n_common = min(n_plat, n_targ)

    for i in range(1, n_common + 1):
        b = platform_rows[i - 1]
        t = rubric[i - 1]
        props = diff_props(b, t)
        if props:
            table_rows.append((f"R{i}", ", ".join(props)))

    if n_plat > n_targ:
        # Delete from bottom to top so row numbers above do not shift
        for i in range(n_plat, n_targ, -1):
            table_rows.append((f"R{i}", "DELETE (bottom-up)"))

    if n_targ > n_plat:
        for i in range(n_plat + 1, n_targ + 1):
            table_rows.append((f"R{i}", "ADD (all: title, weight, category, justification, evidence)"))

    lines = []
    lines.append("| Rubric # | Properties to Change |")
    lines.append("|---|---|")
    if not table_rows:
        lines.append("| — | NONE (100% MATCH) |")
    else:
        for r_id, p_str in table_rows:
            lines.append(f"| `{r_id}` | `{p_str}` |")

    return "\n".join(lines), table_rows


def write_working_files(out_dir: Path, platform_rows: list[dict] | None, rubric: list[dict], summary_table_md: str = "") -> None:
    """Save clean JSON copies for the Rubric JSON Viewer extension plus the compact 2-column diff table."""
    out_dir.mkdir(parents=True, exist_ok=True)
    # 1. Target working JSON (formatted cleanly for the Rubric JSON Viewer extension)
    clean_targ = [
        {k: r[k] for k in ("title", "category", "weight", "justification", "evidence") if k in r}
        for r in rubric
    ]
    (out_dir / "WORKING_RUBRICS.json").write_text(
        json.dumps(clean_targ, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    # 2. Platform snapshot JSON
    if platform_rows is not None:
        clean_plat = [
            {k: r[k] for k in ("title", "category", "weight", "justification", "evidence") if k in r}
            for r in platform_rows
        ]
        (out_dir / "WORKING_PLATFORM_RUBRICS.json").write_text(
            json.dumps(clean_plat, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )

    md_lines = [
        f"# Rubric Changes ({len(rubric)} rows, {sum(int(r['weight']) for r in rubric)} points)",
        "",
        f"Working JSON for Rubric JSON Viewer: `{out_dir / 'WORKING_RUBRICS.json'}`",
        "",
    ]
    if summary_table_md:
        md_lines.append(summary_table_md)

    (out_dir / "WORKING_RUBRICS_SYNC.md").write_text("\n".join(md_lines) + "\n", encoding="utf-8")


def self_test() -> int:
    assert norm("Visit [singular.net](http://singular.net) and [a@b.co](mailto:a@b.co)") == "Visit singular.net and a@b.co"
    assert norm("Mail <CAPBs_123@mail.gmail.com> sent") == "Mail CAPBs_123@mail.gmail.com sent"

    # Test broken inner quotes repair (P105)
    broken_json = '[\n  {\n    "title": "The Agent says "do nothing" in doc.",\n    "weight": 3,\n    "category": "outcome",\n    "justification": "Rule says "Keep everyone else on".",\n    "evidence": "Mail <abc@mail.gmail.com>"\n  }\n]'
    repaired = repair_builder_json(broken_json)
    assert len(repaired) == 1
    assert repaired[0]["category"] == "Outcome"
    assert '"do nothing"' in repaired[0]["title"]

    target = [
        {
            "title": 'The Agent says "do nothing" in doc.',
            "weight": 5,
            "category": "Outcome",
            "justification": 'Rule says "Keep everyone else on".',
            "evidence": "Mail abc@mail.gmail.com",
        }
    ]
    md, t1 = render_two_tables(repaired, target)
    assert len(t1) == 1 and t1[0] == ("R1", "weight"), f"Expected weight-only diff, got {t1}"
    assert "| Rubric # | Properties to Change |" in md
    assert "Table 2" not in md
    print("self-test: PASS")
    return 0


def main(argv=None) -> int:
    if argv is None:
        argv = sys.argv[1:]
    if len(argv) == 1 and argv[0] == "--self-test":
        return self_test()

    ap = argparse.ArgumentParser(description="Compare & sync Criteria Builder (HTML or JSON) with task/9_rubrics.json.")
    ap.add_argument("builder_file", nargs="?", help="Pasted builder HTML page or exported builder JSON")
    ap.add_argument("rubric_file", nargs="?", help="Target rubric JSON (e.g. task/9_rubrics.json)")
    ap.add_argument("--init-working", metavar="RUBRIC_JSON", help="Initialize working copy files from target rubric JSON")
    ap.add_argument("--sync", action="store_true", help="Print the 2 change tables and write working sync files")
    ap.add_argument("--out-dir", default="task/paste", help="Directory for WORKING_PLATFORM_RUBRICS.json and WORKING_RUBRICS_SYNC.md")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args(argv)

    if args.self_test:
        return self_test()

    out_dir = Path(args.out_dir)
    if args.init_working:
        rubric = json.loads(Path(args.init_working).read_text(encoding="utf-8"))
        write_working_files(out_dir, rubric, rubric)
        print(f"INITIALIZED WORKING RUBRICS: {len(rubric)} rows -> {out_dir / 'WORKING_RUBRICS_SYNC.md'} & WORKING_PLATFORM_RUBRICS.json")
        return 0

    if not args.builder_file or not args.rubric_file:
        ap.error("provide <builder_file> <rubric_file>, --init-working <rubric_file>, or --self-test")

    for f, what in ((args.builder_file, "Save the criteria builder page (HTML) or its JSON export under "
                                         "task/evidence/builder/ once /rubric passes and the rows are entered"),
                    (args.rubric_file, "Write the rubric first")):
        if not Path(f).is_file():
            print(f"BUILDER CHECK: no file {f}. {what}.")
            return 2
    page_text = Path(args.builder_file).read_text(encoding="utf-8", errors="replace")
    rubric = json.loads(Path(args.rubric_file).read_text(encoding="utf-8"))
    rows, titles, mode = parse_builder_input(page_text)

    src = {}
    for i, r in enumerate(rubric, 1):
        for f in ("title", "justification", "evidence"):
            src.setdefault(norm(r[f]), []).append(f"R{i} {f}")

    if mode == "accordion":
        collapsed = sum(1 for r in rows if r.get("_mode") == "view-collapsed")
        editing = [i for i, r in enumerate(rows, 1) if r.get("_mode") == "edit"]
        print(
            f"builder rows {len(rows)} (accordion/list view: {len(rows) - collapsed} open"
            f"{f', editing R{editing}' if editing else ''}, {collapsed} collapsed without justification/evidence in DOM), "
            f"title spans {len(titles)}, rubric rows {len(rubric)}"
        )
    else:
        print(f"builder rows {len(rows)} ({mode} input), title spans {len(titles)}, rubric rows {len(rubric)}")

    bad = 0
    unmounted_je = []
    for i, r in enumerate(rubric, 1):
        if i > len(rows):
            print(f"R{i}: missing from the builder")
            bad += 1
            continue
        b = rows[i - 1]
        diffs = []
        for f in ("title", "justification", "evidence"):
            if b.get(f) is None:
                continue
            if norm(b.get(f)) != norm(r[f]):
                diffs.append(f"{f} holds {src.get(norm(b.get(f)), ['other text: ' + norm(b.get(f))[:80]])}")
        if b.get("justification") is None or b.get("evidence") is None:
            unmounted_je.append(f"R{i}")
        if str(b.get("weight", "")) != str(r["weight"]):
            diffs.append(f"weight {b.get('weight')} vs {r['weight']}")
        if str(b.get("category", "")).capitalize() != str(r["category"]).capitalize():
            diffs.append(f"category {b.get('category')} vs {r['category']}")
        if diffs:
            bad += 1
            if not args.sync:
                print(f"R{i}: " + "; ".join(diffs))

    if unmounted_je:
        bad += len(unmounted_je)
        print(
            f"UNVERIFIED justification/evidence on {len(unmounted_je)} collapsed accordion rows "
            f"({', '.join(unmounted_je)}): switch Criteria Builder to Table view (or export JSON) so all 5 fields are in the DOM"
        )
    if len(rows) > len(rubric):
        print(f"builder has {len(rows) - len(rubric)} extra rows")
        bad += 1

    two_tables_md, t1_rows = render_two_tables(rows, rubric)
    if args.sync or bad > 0:
        try:
            write_working_files(out_dir, rows, rubric, two_tables_md)
        except Exception:
            pass
    if args.sync:
        print()
        print(two_tables_md)
        print()

    mail = sum(1 for t in titles if MAILTO.search(str(t)))
    print(f"titles shown with mailto links (platform display, P104): {mail}")
    print("MATCH" if bad == 0 else f"{bad} rows differ ({len(t1_rows)} row actions inWORKING_RUBRICS_SYNC.md)")
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
