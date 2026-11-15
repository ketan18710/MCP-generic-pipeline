#!/usr/bin/env python3
"""Convert the platform QC Spec Doc HTML into markdown, JSON and a review checklist.

The page carries every published version of the spec behind a Version selector, one table per
version: since 2026-11-07, `<div class="version-block" data-version="v17">`, then the same for
"v16", "v2" and "v1", plus a prose "changelog" block that is not a spec table. Each table has
six columns (Dimension, Sub-Dimension, Notes for Auditors, and three score columns). The score
column headers, the legend above the table and the verdict names are read off the page rather
than assumed. The inline script only hides blocks and swaps the "Last updated" line, taking each
older version's date from its VER_META table, so the archived HTML is still the whole document.

V17 is the current spec (30 rows) and is written to docs/qc/. V16 (30), V2 (30) and V1 (35) are
parsed and structure-checked only; nothing is written for them. The V1 copy in docs/qc/v1/ is the
reference reviews scored before V2 cite; what V17 changed from V2 is in docs/qc/DELTAS.md and
docs/qc/SPEC_CHANGE_2026-11-07.md. A fetched page that fails the structure check is not written,
so the archived HTML never runs ahead of the derived files.

    python3 tools/qc_spec_build.py                      # rebuild from the archived copy
    python3 tools/qc_spec_build.py --fetch               # re-download first, then rebuild
    python3 tools/qc_spec_build.py --check               # fail if the outputs are stale; exit 2 if unfetchable
    python3 tools/qc_spec_build.py --self-test           # a refused fetch never prints the all-clear

Outputs, V17 under docs/qc/:
    QC_Spec_Doc.html     the source, byte for byte; docs/qc/v1/ keeps the original V1-only page,
                         which this script reads but never writes
    QC_SPEC.md           every row in full, grouped by family
    qc_spec.json         the same rows, machine-readable
    OPTIONS.md           the option labels alone, for pasting byte for byte
    QC_REVIEW_FORMS.txt  the reviewer's paste file; also written to
                         docs/templates/review/11_qc_review.txt when that folder exists

The three human-facing files group rows by family and keep the page's own row numbers, so those
numbers do not always ascend; each file says so. qc_spec.json keeps the page's row order.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

SOURCE_URL = "https://static.remotasks.com/uploads/6a5595596cf3031de47f0ea2/QC_Spec_Doc_V2.html"
V1_URL = "https://static.remotasks.com/uploads/6a5595596cf3031de47f0ea2/QC_Spec_Doc.html"
OUT_DIR = Path("docs/qc")
HTML_PATH = OUT_DIR / "QC_Spec_Doc.html"
V1_ARCHIVE = OUT_DIR / "v1" / "QC_Spec_Doc.html"
TEMPLATE_FORMS = Path("docs/templates/review/11_qc_review.txt")

# The version the page opens on, and the row count each version block must have. A version
# missing from here, or a count that moved, means the page was revised and this needs a look.
# Only CURRENT is written; the older blocks are parsed and structure-checked only.
CURRENT = "v17"
EXPECTED_ROWS = {"v17": 30, "v16": 30, "v2": 30, "v1": 35}
OUT_DIRS = {"v17": OUT_DIR, "v1": OUT_DIR / "v1"}
DELTAS = {"v17": "docs/qc/DELTAS.md", "v1": "docs/qc/v1/DELTAS_V1.md"}

VOID = {"br", "hr", "img", "input", "meta", "link", "circle", "path", "svg"}


# --- a minimal DOM, because the page nests note-line inside note-para ---------


class Node:
    __slots__ = ("tag", "cls", "attrs", "kids")

    def __init__(self, tag: str, attrs: dict | None = None) -> None:
        self.tag = tag
        self.attrs = attrs or {}
        self.cls = self.attrs.get("class") or ""
        self.kids: list["Node | str"] = []

    def walk(self):
        for k in self.kids:
            if isinstance(k, Node):
                yield k
                yield from k.walk()

    def find_all(self, cls: str) -> list["Node"]:
        return [k for k in self.walk() if k.cls == cls]

    def first(self, cls: str) -> "Node | None":
        found = self.find_all(cls)
        return found[0] if found else None

    def first_tag(self, tag: str) -> "Node | None":
        return next((k for k in self.walk() if k.tag == tag), None)


class DOM(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.root = Node("#root")
        self.stack = [self.root]

    def handle_starttag(self, tag, attrs):
        if tag in VOID:
            return
        node = Node(tag, dict(attrs))
        self.stack[-1].kids.append(node)
        self.stack.append(node)

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i].tag == tag:
                del self.stack[i:]
                return

    def handle_data(self, data):
        self.stack[-1].kids.append(data)


def inline(node: Node, skip: str = "") -> str:
    """Flatten a node to text, keeping <strong> as markdown bold.

    `skip` drops children carrying that class, which is how the option label is
    kept out of the option body — it is rendered separately from `opt-label`.
    """
    parts: list[str] = []
    for k in node.kids:
        if isinstance(k, str):
            parts.append(k)
        elif skip and k.cls == skip:
            continue
        elif k.tag == "strong":
            inner = inline(k, skip).strip()
            parts.append(f"**{inner}**" if inner else "")
        else:
            parts.append(inline(k, skip))
    return "".join(parts)


def tidy(s: str) -> str:
    s = s.replace("\u00a0", " ")
    s = re.sub(r"[ \t]+", " ", s)
    s = re.sub(r" *\n *", "\n", s)
    return s.strip()


def bullet(node: Node) -> str:
    """One note-li. The source text already opens with its own '- ', so strip before adding."""
    return "- " + re.sub(r"^-\s*", "", tidy(inline(node)))


def para_text(node: Node) -> str:
    """One note-para, in document order. A note-list can sit inside a para next to a note-line."""
    lines: list[str] = []
    for child in node.kids:
        if isinstance(child, str):
            stray = tidy(child)
            if stray:
                lines.append(stray)
        elif child.cls == "note-line":
            line = tidy(inline(child))
            if line:
                lines.append(line)
        elif child.cls == "note-list":
            lines.extend(bullet(li) for li in child.find_all("note-li"))
        elif child.cls == "note-li":
            lines.append(bullet(child))
        else:
            deep = para_text(child)
            if deep:
                lines.append(deep)
    return "\n".join(lines)


def block_text(node: Node) -> str:
    """Render a notes cell: one paragraph per note-para, in document order."""
    out: list[str] = []
    for child in node.kids:
        if not isinstance(child, Node):
            continue
        if child.cls in ("note-para", "note-list"):
            out.append(para_text(child))
        elif child.cls == "note-line":
            out.append(tidy(inline(child)))
        elif child.cls == "note-li":
            out.append(bullet(child))
        else:
            deep = block_text(child)
            if deep:
                out.append(deep)
    return "\n\n".join(p for p in out if p)


def opt_text(node: Node) -> str:
    """Render one option body, without its label: the source carries its own '- ' lines."""
    raw = inline(node, skip="opt-label")
    raw = raw.replace("\u00a0", " ")
    lines = [re.sub(r"[ \t]+", " ", l).strip() for l in raw.split("\n")]
    return "\n".join(l for l in lines if l)


# --- parsing ------------------------------------------------------------------


def band_scores(key: str) -> range:
    """The scores a column may hold, from its key: "1-2" is 1 and 2, "5" is 5 alone."""
    lo, _, hi = key.partition("-")
    return range(int(lo), int(hi or lo) + 1)


def parse_legend(node: "Node | None") -> tuple[list[str], dict[str, str]]:
    """The legend verbatim, and each verdict's name keyed by its dot's class.

    The dot carries the same class as the option cells (fail, warn, pass), so an option's
    verdict is named by the page's own legend rather than by a table in this script.
    """
    texts: list[str] = []
    names: dict[str, str] = {}
    for span in node.kids if node is not None else []:
        if not isinstance(span, Node):
            continue
        text = tidy(inline(span))
        texts.append(text)
        dot = next((k for k in span.kids if isinstance(k, Node) and k.cls.startswith("dot ")), None)
        if dot is not None:
            names[dot.cls.split(" ", 1)[1]] = text.split("·", 1)[0].strip()
    return texts, names


def parse_bands(block: Node) -> list[dict]:
    """The score columns of one version block, from its own <thead>.

    The header `1 – 2` is kept verbatim and folded to the key "1-2", which is what the JSON has
    always used; `h12` on the header pairs with `col-12` on the row cells.
    """
    thead = block.first_tag("thead")
    tr = thead.first_tag("tr") if thead else None
    out = []
    for th in tr.kids if tr else []:
        if not (isinstance(th, Node) and th.cls.startswith("c-opts ")):
            continue
        header = tidy(inline(th))
        out.append(
            {
                "key": re.sub(r"\s*[\u2013-]\s*", "-", header),
                "header": header,
                "cell": "c-opts col-" + th.cls.split()[1][1:],
            }
        )
    return out


def parse(source: str) -> tuple[dict[str, dict], list[str]]:
    """Every version block on the page as its own spec, plus anything structurally off.

    A page with no version blocks (the original V1 page) comes back as one spec keyed "".
    """
    dom = DOM()
    dom.feed(source)
    problems: list[str] = []

    def text_of(node: "Node | None") -> str:
        return tidy(inline(node)) if node is not None else ""

    def child_texts(node: "Node | None", tag: str = "") -> list[str]:
        if node is None:
            return []
        return [
            tidy(inline(k))
            for k in node.kids
            if isinstance(k, Node) and (not tag or k.tag == tag)
        ]

    header_updated = text_of(dom.root.first("last-updated"))
    page_title = text_of(dom.root.first_tag("title"))
    hero = text_of(dom.root.first("hero-title"))
    hero_sub = text_of(dom.root.first("hero-sub"))
    legend, verdicts = parse_legend(dom.root.first("legend"))
    labels = {n.attrs.get("value"): text_of(n) for n in dom.root.walk() if n.tag == "option"}
    meta_js = re.search(r"VER_META\s*=\s*\{(.*?)\}", source, re.S)
    meta = dict(re.findall(r"(\w+)\s*:\s*'([^']*)'", meta_js.group(1))) if meta_js else {}

    # The page's "changelog" block (added Oct 2, 2026) is prose, not a spec table.
    blocks = {n.attrs.get("data-version", ""): n for n in dom.root.find_all("version-block")
              if n.attrs.get("data-version") != "changelog"}
    specs: dict[str, dict] = {}
    for version, block in (blocks or {"": dom.root}).items():
        bands = parse_bands(block)
        if len(bands) != 3:
            problems.append(f"{version or 'page'}: expected three score columns, found {len(bands)}")
            continue
        low, mid = bands[0]["key"], bands[1]["key"]
        thead = block.first_tag("thead")
        columns = child_texts(thead.first_tag("tr") if thead else None, "th")

        rows: list[dict] = []
        for tr in block.find_all("row"):
            where = f"{version or 'page'} row {len(rows) + 1}"
            fam = ""
            dim = ""
            dim_cell = tr.first("c-dim")
            if dim_cell is not None:
                for k in dim_cell.kids:
                    if isinstance(k, Node) and k.cls.startswith("badge "):
                        dim = tidy(inline(k))
                        fam = k.cls.split("fam-", 1)[1] if "fam-" in k.cls else ""
            if version and tr.attrs.get("data-version") != version:
                problems.append(f"{where}: data-version is {tr.attrs.get('data-version')!r}")
            if tr.attrs.get("data-fam", fam) != fam:
                problems.append(f"{where}: data-fam {tr.attrs.get('data-fam')!r} vs badge {fam!r}")

            sub = tr.first("sub-title")
            qtext = tr.first("qtext")
            notes_body = tr.first("notes-body")

            row_bands: dict[str, list[dict]] = {}
            for band in bands:
                cell = tr.first(band["cell"])
                opts = []
                if cell is not None:
                    for o in cell.kids:
                        if not (isinstance(o, Node) and o.cls.startswith("opt ")):
                            continue
                        verdict = o.cls.split(" ", 1)[1]
                        chip = o.first("chip")
                        label_node = o.first("opt-label")
                        text_node = o.first("opt-text")
                        body = opt_text(text_node) if text_node is not None else ""
                        label = tidy(inline(label_node)) if label_node is not None else ""
                        score = tidy(inline(chip)) if chip is not None else ""
                        if not score.isdigit() or int(score) not in band_scores(band["key"]):
                            problems.append(f"{where}: score {score!r} in the {band['header']} column")
                        opts.append(
                            {
                                "score": score,
                                "verdict": verdicts.get(verdict, verdict),
                                "label": label,
                                "text": body,
                            }
                        )
                row_bands[band["key"]] = opts

            rows.append(
                {
                    "n": len(rows) + 1,
                    "family": fam,
                    "dimension": dim,
                    "sub_dimension": tidy(inline(sub)) if sub is not None else "",
                    "question": tidy(inline(qtext)) if qtext is not None else "",
                    "notes": block_text(notes_body) if notes_body is not None else "",
                    "bands": row_bands,
                    # nothing in the middle column: the row awards a low-column score or a 5
                    "binary": not row_bands[mid],
                    # nothing in the lowest column: no option fails the row
                    "can_fail": bool(row_bands[low]),
                }
            )

        specs[version] = {
            "source_url": SOURCE_URL,
            "version": version,
            "version_label": labels.get(version, ""),
            "page_title": page_title,
            "hero_title": hero,
            "hero_subtitle": hero_sub,
            "last_updated": meta.get(version, header_updated),
            "legend": legend,
            "columns": columns,
            "bands": [{"key": b["key"], "header": b["header"]} for b in bands],
            "rows": rows,
        }

    return specs, problems


def structure_errors(specs: dict[str, dict], problems: list[str]) -> list[str]:
    errors = list(problems)
    if set(specs) != set(EXPECTED_ROWS):
        errors.append(f"version blocks {sorted(specs)}, expected {sorted(EXPECTED_ROWS)}")
    for v, spec in specs.items():
        rows = spec["rows"]
        want = EXPECTED_ROWS.get(v)
        if want is not None and len(rows) != want:
            errors.append(f"{v}: parsed {len(rows)} rows, expected {want}")
        missing = [r["n"] for r in rows if not r["sub_dimension"] or not r["dimension"]]
        if missing:
            errors.append(f"{v}: rows missing a dimension or sub-dimension: {missing}")
        bare = [r["n"] for r in rows if not any(r["bands"].values())]
        if bare:
            errors.append(f"{v}: rows with no scoring option: {bare}")
        if not spec["last_updated"]:
            errors.append(f"{v}: no 'Last updated' line")
    return errors


def v1_edits(spec: dict) -> list[int] | None:
    """Rows where the page's V1 block differs from the archived V1 page; None if none is archived."""
    if not V1_ARCHIVE.exists():
        return None
    archived, _ = parse(V1_ARCHIVE.read_text(encoding="utf-8"))
    old = archived.get("", {}).get("rows", [])
    new = spec["rows"]
    n = max(len(old), len(new))
    return [i + 1 for i in range(n) if i >= len(old) or i >= len(new) or old[i] != new[i]]


# --- rendering ----------------------------------------------------------------


def family_order(rows: list[dict]) -> list[tuple[str, str]]:
    seen: list[tuple[str, str]] = []
    for r in rows:
        key = (r["family"], r["dimension"])
        if key not in seen:
            seen.append(key)
    return seen


def grouping_note(spec: dict) -> str:
    """The human-facing outputs regroup rows by family, which puts some page row numbers out of order."""
    rows = spec["rows"]
    grouped = [r for fam, _ in family_order(rows) for r in rows if r["family"] == fam]
    note = ("Rows are grouped by family, in the order each family first appears on the source page, "
            "and every row number is the page's own. ")
    backward = next(((a, b) for a, b in zip(grouped, grouped[1:]) if b["n"] < a["n"]), None)
    if backward:
        a, b = backward
        note += (f"So the numbers do not always ascend: row {a['n']} ({a['dimension']}) comes before "
                 f"row {b['n']} ({b['dimension']}). ")
    note += f"{paths(spec)['dir']}/qc_spec.json keeps the page's row order."
    return note


def or_join(xs: list) -> str:
    xs = [str(x) for x in xs]
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " or " + xs[-1]


def scores_in(rows: list[dict], key: str) -> list[int]:
    return sorted({int(o["score"]) for r in rows for o in r["bands"][key]})


def worst(row: dict) -> int:
    return min(int(o["score"]) for opts in row["bands"].values() for o in opts)


def row_flags(spec: dict, row: dict) -> list[str]:
    low, mid, _ = spec["bands"]
    flags = []
    if row["binary"]:
        flags.append(f"no {mid['header']} option")
    if not row["can_fail"]:
        flags.append("cannot fail")
    return flags


def paths(spec: dict) -> dict[str, str]:
    d = OUT_DIRS.get(spec["version"], OUT_DIR)
    return {
        "dir": str(d),
        "md": str(d / "QC_SPEC.md"),
        "options": str(d / "OPTIONS.md"),
        "deltas": DELTAS.get(spec["version"], DELTAS[CURRENT]),
    }


def version_line(spec: dict) -> str:
    return f"version **{spec['version_label']}** on the page's Version selector"


def superseded_note(spec: dict) -> list[str]:
    if spec["version"] == CURRENT:
        return []
    return [
        f"**Superseded.** The current spec is {CURRENT.upper()}, in `{OUT_DIR / 'QC_SPEC.md'}`; "
        "what changed row by row is in `docs/qc/V1_TO_V2.md`. This copy stays because reviews "
        f"scored against {spec['version'].upper()}, such as `Archive/review_L1_001`, cite its row numbers.",
        "",
    ]


def render_md(spec: dict) -> str:
    rows = spec["rows"]
    low, mid, top = spec["bands"]
    p = paths(spec)
    L: list[str] = []
    title = spec["page_title"]
    if not title.upper().endswith(spec["version"].upper()):
        title += f" — {spec['version'].upper()}"
    L.append(f"# {title}")
    L.append("")
    L.append(
        f"Page heading **{spec['hero_title']} — {spec['hero_subtitle']}**, {version_line(spec)}. "
        "Verbatim conversion of the platform's QC Spec Doc. This is the grading rubric a QC "
        "reviewer applies to a submitted task, so on an L1 review it is the standard the task in "
        "front of us has to meet."
    )
    L.append("")
    L.extend(superseded_note(spec))
    L.append(f"- Source: {spec['source_url']}")
    L.append(f"- {spec['last_updated']}")
    L.append(f"- Archived copy: `{HTML_PATH}`")
    if spec["version"] != CURRENT:
        L.append(f"- The original {spec['version'].upper()}-only page, from {V1_URL}: `{V1_ARCHIVE}`")
    L.append("- Rebuild: `python3 tools/qc_spec_build.py --fetch`")
    L.append("")
    L.append("## How it scores")
    L.append("")
    L.append(
        "Legend on the source page: " + ", ".join(f"**{x}**" for x in spec["legend"])
        + ". It sits above the table and does not change with the Version selector."
    )
    L.append("")
    L.append(
        "The three score columns are headed " + ", ".join(f"`{c}`" for c in spec["columns"][3:])
        + ", against the descriptive columns "
        + ", ".join(f"`{c}`" for c in spec["columns"][:3])
        + "."
    )
    L.append("")

    tally: dict[int, int] = {}
    for r in rows:
        for opts in r["bands"].values():
            for o in opts:
                tally[int(o["score"])] = tally.get(int(o["score"]), 0) + 1
    L.append(
        "Every option carries a chip with the exact score it awards. Across these "
        f"{len(rows)} rows the chips are: "
        + ", ".join(f"**{s}** on {tally[s]} option{'s' * (tally[s] != 1)}" for s in sorted(tally))
        + "."
    )
    unused = [s for s in band_scores(low["key"]) if s not in tally]
    if unused:
        L.append(
            f"No option awards {or_join(unused)}, so the `{low['header']}` column only ever awards "
            f"{or_join(scores_in(rows, low['key']))}."
        )
    L.append("")
    for r in rows:
        for opts in r["bands"].values():
            for o in opts:
                said = re.match(r"\[?([\w-]+)", o["label"])
                if said and said.group(1) != o["verdict"]:
                    entry = next((x for x in spec["legend"] if x.startswith(o["verdict"])), "")
                    L.append(
                        f"Row {r['n']}'s `{o['label']}` awards **{o['score']}** and the page marks it "
                        f"**{o['verdict']}** (legend `{entry}`), although its label says "
                        f"{said.group(1)}."
                    )
                    L.append("")
    L.append(
        "The page does not say how the row scores combine into one task score: it states no cap, "
        f"minimum or average. What the guidelines and our own docs say about that is in `{p['deltas']}`."
    )
    L.append("")

    binary = [r for r in rows if r["binary"]]
    L.append(
        f"**{len(binary)} of {len(rows)} sub-dimensions have no option in the `{mid['header']}` "
        f"column** — they award {or_join(scores_in(binary, low['key']))} or "
        f"{or_join(scores_in(binary, top['key']))}, nothing between:"
    )
    L.append("")
    for r in binary:
        L.append(f"- {r['n']}. {r['dimension']} — {r['sub_dimension']}")
    L.append("")

    safe = [r for r in rows if not r["can_fail"]]
    floors = sorted({worst(r) for r in safe})
    L.append(
        f"**{len(safe)} sub-dimensions have no option in the `{low['header']}` column** — no "
        f"option fails them, and the worst they award is {or_join(floors)}:"
    )
    L.append("")
    for r in safe:
        extra = f" (worst {worst(r)})" if len(floors) > 1 else ""
        L.append(f"- {r['n']}. {r['dimension']} — {r['sub_dimension']}{extra}")
    L.append("")

    L.append("## Contents")
    L.append("")
    L.append(grouping_note(spec))
    L.append("")
    for fam, dim in family_order(rows):
        n = sum(1 for r in rows if r["family"] == fam)
        anchor = dim.lower().replace(" ", "-")
        L.append(f"- [{dim}](#{anchor}) — {n} sub-dimensions")
    L.append("")

    for fam, dim in family_order(rows):
        L.append("---")
        L.append("")
        L.append(f"## {dim}")
        L.append("")
        for r in [x for x in rows if x["family"] == fam]:
            L.append(f"### {r['n']}. {r['sub_dimension']}")
            L.append("")
            if r["question"]:
                L.append(f"*{r['question']}*")
                L.append("")
            if r["notes"]:
                L.append("**Notes for auditors**")
                L.append("")
                L.append(r["notes"])
                L.append("")
            for band in spec["bands"]:
                opts = r["bands"][band["key"]]
                if not opts:
                    continue
                L.append(f"**Column {band['header']}**")
                L.append("")
                for o in opts:
                    head = f"- **[{o['score']}]**"
                    if o["label"]:
                        head += f" **{o['label']}**"
                    L.append(head)
                    for line in o["text"].split("\n"):
                        line = line.strip()
                        if not line:
                            continue
                        line = re.sub(r"^-\s*", "", line)
                        L.append(f"  - {line}")
                L.append("")
    return "\n".join(L).rstrip() + "\n"


def option_lines(spec: dict, row: dict) -> list[str]:
    """Every option of one row as a copyable line: score, then the label byte for byte."""
    out: list[str] = []
    for band in spec["bands"]:
        for o in row["bands"][band["key"]]:
            label = o["label"] or f"(no label on this option — just select the {o['score']})"
            out.append(f"  [{o['score']}] {label}")
    return out


def render_options(spec: dict) -> str:
    """A lookup table of every option label, for pasting into a form byte for byte."""
    rows = spec["rows"]
    L: list[str] = []
    L.append(f"# QC option labels, verbatim — {spec['version'].upper()}")
    L.append("")
    L.extend(superseded_note(spec))
    L.append(
        "Every scoring option in the spec, with the score it awards and its label exactly as the "
        "source page spells it. Copy a label from here rather than retyping it — the platform "
        "expects these by name, and the bracket style, spacing and dash characters vary between "
        "rows in the source."
    )
    L.append("")
    L.append(
        f"Generated from `{HTML_PATH}` ({version_line(spec)}, {spec['last_updated']}) by "
        f"`tools/qc_spec_build.py`. {sum(len(o) for r in rows for o in r['bands'].values())} "
        f"options across {len(rows)} sub-dimensions. Descriptive text for each option is in "
        f"`{paths(spec)['md']}`."
    )
    L.append("")
    L.append(grouping_note(spec))
    L.append("")
    labels = [(r, o["label"]) for r in rows for opts in r["bands"].values() for o in opts if o["label"]]
    hyphen = next((l for _, l in labels if " - " in l), "")
    en = [(r, l) for r, l in labels if "\u2013" in l]
    if hyphen and en:
        dims = sorted({r["dimension"] for r, _ in en})
        L.append(
            f"Note the dash characters are not uniform: some labels use a hyphen (`{hyphen.strip('[]')}`) "
            f"and the {or_join(dims)} rows use an en dash (`{en[0][1].strip('[]')}`). That is the "
            "source's own inconsistency, reproduced here on purpose."
        )
        L.append("")
    for fam, dim in family_order(rows):
        L.append(f"## {dim}")
        L.append("")
        for r in [x for x in rows if x["family"] == fam]:
            flags = row_flags(spec, r)
            suffix = f"  ({', '.join(flags)})" if flags else ""
            L.append(f"**{r['n']}. {r['sub_dimension']}**{suffix}")
            L.append("")
            L.append("```")
            L.extend(option_lines(spec, r))
            L.append("```")
            L.append("")
    return "\n".join(L).rstrip() + "\n"


def render_review_forms(spec: dict) -> str:
    """The reviewer's own paste file: a score roll-up, then one block per sub-dimension."""
    rows = spec["rows"]
    low, mid, top = spec["bands"]
    p = paths(spec)
    version = spec["version"].upper()
    L: list[str] = []
    L.append(f"QC REVIEW FORMS - QC spec {version}, one block per sub-dimension")
    L.append("=" * 72)
    L.append("")
    L.append(f"{spec['last_updated']} · {len(rows)} sub-dimensions · row numbers are {version}'s own")
    if spec["version"] != CURRENT:
        L.append(
            f"SUPERSEDED: new reviews use {CURRENT.upper()}, {OUT_DIR / 'QC_REVIEW_FORMS.txt'}. "
            "Row changes: docs/qc/V1_TO_V2.md."
        )
    L.append("")
    L.append(
        "Only text between the COPY markers is pasted. Everything else is notes for us."
    )
    L.append("")
    L.append(grouping_note(spec))
    L.append("")
    L.append(
        "Each block lists that row's options with the score each one awards and its label exactly "
        "as the source spells it. Put the chosen label on the SELECT EXACTLY line, byte for byte, "
        "and write the justification between the markers. The descriptive text for every option, "
        f"and the notes for auditors, are in {p['md']} - read the row there before scoring it here."
    )
    L.append("")
    L.append(
        "A row scoring 5 needs no label and usually no justification. Leave its block empty rather "
        "than deleting it, so the roll-up below stays aligned with the blocks."
    )
    L.append("")
    binary = [r for r in rows if r["binary"]]
    safe = [r for r in rows if not r["can_fail"]]
    L.append("Two flags come from the spec's own option sets, not from judgement:")
    L.append(
        f"  {'no ' + mid['header']:<12}no option in the {mid['header']} column: the row awards "
        f"{or_join(scores_in(binary, low['key']))} or {or_join(scores_in(binary, top['key']))}"
    )
    L.append(
        f"  {'cannot fail':<12}no option in the {low['header']} column: "
        f"{or_join(sorted({worst(r) for r in safe}))} is the worst this row can award"
    )
    L.append("")
    L.append("")
    L.append("SCORE ROLL-UP")
    L.append("=============")
    L.append(
        "Fill the score column as you go. The QC page states no rule for combining row scores; how "
        "our rating is set from them is in docs/REVIEW.md."
    )
    L.append("")
    L.append("  #   score  flags         sub-dimension")
    for fam, dim in family_order(rows):
        L.append(f"  -- {dim} " + "-" * max(0, 46 - len(dim)))
        for r in [x for x in rows if x["family"] == fam]:
            flags = []
            if r["binary"]:
                flags.append(f"no{mid['key']}")
            if not r["can_fail"]:
                flags.append("safe")
            L.append(
                f"  {r['n']:<3} [ ]    {','.join(flags):<13} {r['sub_dimension']}"
            )
    L.append("")
    L.append("  LOWEST SCORE:            at row #:")
    L.append("  OVERALL SCORE SUBMITTED:")
    L.append("")
    L.append("")
    for fam, dim in family_order(rows):
        L.append("")
        L.append(f"{dim.upper()}")
        L.append("=" * max(len(dim), 8))
        for r in [x for x in rows if x["family"] == fam]:
            flags = row_flags(spec, r)
            head = f"----- QC.{r['n']:02d} | {r['sub_dimension']}"
            if flags:
                head += f" | {', '.join(flags)}"
            L.append("")
            L.append(head + " -----")
            if r["question"]:
                L.append(f"  ({r['question']})")
            L.append("OPTIONS:")
            L.extend(option_lines(spec, r))
            L.append("SCORE:")
            L.append("SELECT EXACTLY:")
            L.append("---8<--- JUSTIFICATION FROM HERE ---8<---")
            L.append("")
            L.append("---8<--- JUSTIFICATION TO HERE ---8<---")
    L.append("")
    L.append("")
    L.append("REVISIONS")
    L.append("=========")
    L.append("")
    return "\n".join(L).rstrip() + "\n"


# --- main ---------------------------------------------------------------------


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--fetch", action="store_true", help="re-download the source first")
    ap.add_argument("--check", action="store_true", help="exit 1 if any output would change; exit 2 (UNVERIFIED) "
                                                         "when the live page cannot be fetched")
    ap.add_argument("--self-test", action="store_true", help="prove a failed fetch never prints the all-clear")
    args = ap.parse_args()
    if args.self_test:
        return self_test()

    OUT_DIR.mkdir(parents=True, exist_ok=True)

    # --check compares against the live page too, so it can report a spec revision.
    drift = False
    unverified = ""
    if args.fetch or args.check or not HTML_PATH.exists():
        try:
            with urllib.request.urlopen(SOURCE_URL, timeout=60) as r:
                raw = r.read()
        except OSError as exc:
            if not HTML_PATH.exists() or args.fetch:
                print(f"ERROR  cannot reach {SOURCE_URL}: {exc}; nothing fetched or written")
                return 1
            unverified = str(exc)
            print(f"UNVERIFIED  cannot reach the source ({exc}); only the archived copy is checked")
        else:
            if HTML_PATH.exists() and HTML_PATH.read_bytes() != raw:
                drift = True
                print(f"DRIFT  the live page differs from {HTML_PATH}")
            if not args.check:
                fetched_errors = structure_errors(*parse(raw.decode("utf-8")))
                if fetched_errors:
                    for e in fetched_errors:
                        print(f"ERROR  {e}")
                    print(f"the fetched page's structure changed; {HTML_PATH} and the outputs left as they were")
                    return 1
                HTML_PATH.write_bytes(raw)
                print(f"fetched {len(raw):,} bytes -> {HTML_PATH}")

    source = HTML_PATH.read_text(encoding="utf-8")
    specs, problems = parse(source)
    errors = structure_errors(specs, problems)
    if errors:
        for e in errors:
            print(f"ERROR  {e}")
        print("the page structure changed; nothing written")
        return 1

    outputs: dict[Path, str] = {}
    for v, spec in specs.items():
        if v != CURRENT:
            continue
        d = OUT_DIRS[v]
        d.mkdir(parents=True, exist_ok=True)
        outputs[d / "qc_spec.json"] = json.dumps(spec, indent=1, ensure_ascii=False) + "\n"
        outputs[d / "QC_SPEC.md"] = render_md(spec)
        outputs[d / "OPTIONS.md"] = render_options(spec)
        outputs[d / "QC_REVIEW_FORMS.txt"] = render_review_forms(spec)
        if v == CURRENT and TEMPLATE_FORMS.parent.is_dir():
            outputs[TEMPLATE_FORMS] = outputs[d / "QC_REVIEW_FORMS.txt"]
    stale = []
    for path, text in outputs.items():
        if not path.exists() or path.read_text(encoding="utf-8") != text:
            stale.append(path)
        if not args.check:
            path.write_text(text, encoding="utf-8")

    for v, spec in specs.items():
        rows = spec["rows"]
        n_opts = sum(len(o) for r in rows for o in r["bands"].values())
        fams = {}
        for r in rows:
            fams[r["dimension"]] = fams.get(r["dimension"], 0) + 1
        mid = spec["bands"][1]["header"]
        print(f"{v}: {len(rows)} sub-dimensions, {n_opts} scoring options, {spec['last_updated']}")
        print("  " + " · ".join(f"{k} {n}" for k, n in fams.items()))
        print(f"  no {mid} option: {sum(1 for r in rows if r['binary'])}"
              f" · cannot fail: {sum(1 for r in rows if not r['can_fail'])}")

    if args.check:
        for p in stale:
            print(f"STALE  {p}")
        if stale or drift:
            print("re-run with --fetch")
            return 1
        if unverified:
            print("UNVERIFIED  outputs match the archived copy, but the live page was NOT compared "
                  f"({unverified}); re-run with network access before relying on the QC rows")
            return 2
        print("outputs up to date, and the live page matches the archived copy")
    return 0


def four_block_page() -> str:
    """A minimal page with the live page's four version blocks and its changelog block."""
    def row(v: str, n: int) -> str:
        return (f'<tr class="row" data-version="{v}" data-fam="p"><td class="c-dim">'
                f'<span class="badge fam-p">Prompt</span></td><td><div class="sub-title">Sub {n}</div></td>'
                f'<td><div class="notes-body"><div class="note-para">note {n}</div></div></td>'
                f'<td class="c-opts col-12"><div class="opt fail"><span class="chip">2</span>'
                f'<span class="opt-label">[Fail - X]</span><span class="opt-text">bad</span></div></td>'
                f'<td class="c-opts col-34"></td>'
                f'<td class="c-opts col-5"><div class="opt pass"><span class="chip">5</span>'
                f'<span class="opt-text">good</span></div></td></tr>')

    def block(v: str, n_rows: int) -> str:
        return (f'<div class="version-block" data-version="{v}"><table><thead><tr>'
                '<th>Dimension</th><th>Sub-Dimension</th><th>Notes</th>'
                '<th class="c-opts h12">1 – 2</th><th class="c-opts h34">3 – 4</th><th class="c-opts h5">5</th>'
                '</tr></thead><tbody>' + "".join(row(v, i + 1) for i in range(n_rows)) + '</tbody></table></div>')

    return ("<html><head><title>QC</title></head><body>"
            '<div class="legend"><span><span class="dot fail"></span>Fail · 2</span>'
            '<span><span class="dot pass"></span>Pass · 4–5</span></div>'
            '<div class="last-updated">Last updated on Oct 23, 2026</div>'
            "<script>VER_META = {v16: 'Oct 22', v2: 'Oct 2', v1: 'Sep 1'}</script>"
            + "".join(block(v, n) for v, n in EXPECTED_ROWS.items())
            + '<div class="version-block" data-version="changelog"><p>prose</p></div></body></html>')


def self_test() -> int:
    """Four blocks parse clean with V17 current, a missing block is refused, and a failed fetch never
    prints the all-clear: --check exits 2 with UNVERIFIED, --fetch exits 1."""
    import contextlib
    import io

    def refuse(*_a, **_k):
        raise urllib.error.URLError("Tunnel connection failed: 403 Forbidden")

    bad = []
    if CURRENT != "v17" or set(EXPECTED_ROWS) != {"v17", "v16", "v2", "v1"}:
        bad.append(f"CURRENT {CURRENT!r} and blocks {sorted(EXPECTED_ROWS)}: expected v17 of v1, v2, v16, v17")
    page = four_block_page()
    specs, problems = parse(page)
    errs = structure_errors(specs, problems)
    if errs or set(specs) != set(EXPECTED_ROWS):
        bad.append(f"a four-block page should parse clean (changelog ignored): {sorted(specs)} {errs}")
    elif specs["v16"]["last_updated"] != "Oct 22" or specs["v17"]["last_updated"] != "Last updated on Oct 23, 2026":
        bad.append("each older block's date comes from VER_META, the current one from the header line")
    short = page.replace('data-version="v16"', 'data-version="v15"', 1)
    if not any("version blocks" in e for e in structure_errors(*parse(short))):
        bad.append("a page whose block set moved (v16 -> v15) should be refused")
    if HTML_PATH.exists():
        live, live_problems = parse(HTML_PATH.read_text(encoding="utf-8"))
        live_errs = structure_errors(live, live_problems)
        if live_errs:
            bad.append(f"the archived page {HTML_PATH} should parse clean: {live_errs}")
        elif {v: len(s["rows"]) for v, s in live.items()} != EXPECTED_ROWS:
            bad.append(f"archived page row counts {[(v, len(s['rows'])) for v, s in live.items()]}")

    real_open, real_argv = urllib.request.urlopen, sys.argv
    try:
        urllib.request.urlopen = refuse
        for flag, want in (("--check", 2), ("--fetch", 1)):
            sys.argv = ["qc_spec_build.py", flag]
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                got = main()
            text = out.getvalue()
            if got == 0 or (flag == "--fetch" and got != want):
                bad.append(f"{flag} with a failed fetch should exit {want}, got {got}")
            if "outputs up to date, and the live page matches" in text:
                bad.append(f"{flag} with a failed fetch printed the all-clear")
            if flag == "--check" and "UNVERIFIED" not in text:
                bad.append("--check with a failed fetch should print UNVERIFIED")

        class Served:
            def __init__(self, body: bytes) -> None:
                self.body = body

            def __enter__(self):
                return self

            def __exit__(self, *_a):
                return False

            def read(self) -> bytes:
                return self.body

        before = HTML_PATH.read_bytes() if HTML_PATH.exists() else None
        urllib.request.urlopen = lambda *_a, **_k: Served(short.encode("utf-8"))
        sys.argv = ["qc_spec_build.py", "--fetch"]
        with contextlib.redirect_stdout(io.StringIO()):
            got = main()
        after = HTML_PATH.read_bytes() if HTML_PATH.exists() else None
        if got != 1 or after != before:
            if before is not None and after != before:
                HTML_PATH.write_bytes(before)
            bad.append(f"--fetch of a page with a moved block set should exit 1 and leave {HTML_PATH} as it was")
    finally:
        urllib.request.urlopen, sys.argv = real_open, real_argv
    for b in bad:
        print(f"SELF-TEST FAIL  {b}")
    if bad:
        return 1
    print("SELF-TEST PASS  four version blocks parse clean with V17 current and a moved block set is refused; "
          "a refused fetch makes --check exit 2 with UNVERIFIED and --fetch exit 1, never the all-clear; "
          "a fetched page that fails the structure check is not written")
    return 0


if __name__ == "__main__":
    sys.exit(main())
