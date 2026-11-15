#!/usr/bin/env python3
"""new_review: the one current L1 review lives in review/, like the current task lives in task/.

    python3 tools/new_review.py start <slug> --task-id <24 hex>   fill an empty review/ from docs/templates/review,
                                                            named by the reviewed task's platform id
    python3 tools/new_review.py start <slug> --id L1_007    the old numbering, for a review that already has one
    python3 tools/new_review.py status                      every paste slot in review/: EMPTY, FILLED, INVALID
                                                            or NOT PROVIDED
    python3 tools/new_review.py archive                     move a finished review/ to Archive/review_<id>_<slug>/
    python3 tools/new_review.py --self-test                 runs start, status and archive in a temp folder

`start` refuses while review/ holds a review: archive it first. The id is the reviewed task's platform id (the
full 24 hex characters), so two people's reviews never collide in Archive/ (docs/v3/DECISIONS_V3.md OC-107); old
archives keep their review_L1_<nnn> names. review/ is ignored by git; the archive is the committed record.

`status` exits 1 while any required slot is EMPTY or INVALID, so it can stand as the intake gate
(docs/REVIEW.md, stage R0). A slot the author never produced (no seed, so no /injection report) is
listed in review/not_provided.txt, one `<path>  <reason>` per line, and reads NOT PROVIDED.

What `status` checks, per slot kind:
  text        non-empty
  sql         non-empty; SHA-256 against the digest declared in 6_author_forms.txt
  rubrics     a non-empty JSON list; criteria, points, weights and categories
  forms       no [[PASTE]] marker left
  verifier    `Run #N` blocks and their `x/y criteria passed` lines
  trajectory  parses as a JSON list, or JSON lines; events, and the model names found
  eval        non-empty; the FINAL VERDICT line, when the report has one

An empty trajectory file makes tools/count_calls.py report zero calls without complaint, which is
why this runs before any count is taken.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
REVIEW_DIR = REPO / "review"
ARCHIVE = REPO / "Archive"
TEMPLATE = REPO / "docs" / "templates" / "review"
ID_FILE = ".review_id"
FIXTURE = REPO / "tools" / "fixtures" / "review_smoke"

EVALS = ("injection", "prompt", "hardness", "rubric", "oe")
TOKENS = ("{{REVIEW_ID}}", "{{REVIEW_DIR}}", "{{SLUG}}", "{{DATE}}")
PASTE = "[[PASTE]]"

# (relative path, kind, what goes in it). Required unless listed in not_provided.txt.
SLOTS = [
    ("2_author_prompt.txt", "text", "the prompt, verbatim"),
    ("3_author_seed.sql", "sql", "the seed SQL, verbatim"),
    ("4_author_oracle_events.txt", "text", "the Oracle Events, verbatim"),
    ("5_author_rubrics.json", "rubrics", "the rubric array, as exported"),
    ("6_author_forms.txt", "forms", "every other form field"),
    ("evidence/verifier_baseline_raw.txt", "verifier", "the verifier results page, select-all"),
    ("evidence/runs/precheck/trajectory.json", "trajectory", "the Opus 5.5 pre-check trajectory"),
] + [
    (f"evidence/runs/baseline/run{i}.json", "trajectory", f"baseline rollout {i}") for i in range(1, 7)
] + [
    (f"evidence/evals/{e}/run1.md", "eval", f"/{e} report, the one the author submitted on") for e in EVALS
]


def die(msg: str, code: int = 2) -> None:
    print(f"new_review: {msg}", file=sys.stderr)
    raise SystemExit(code)


# ---------------------------------------------------------------- start / archive

def read_id(review_dir: Path) -> tuple[str, str] | None:
    f = review_dir / ID_FILE
    if not f.exists():
        return None
    parts = f.read_text(encoding="utf-8").split()
    return (parts[0], parts[1] if len(parts) > 1 else "review") if parts else None


def slugify(s: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
    if not s:
        die("the slug is empty after cleaning; use letters, digits and dashes")
    return s


def is_empty(d: Path) -> bool:
    return not d.exists() or not [p for p in d.iterdir() if p.name != ".DS_Store"]


def start(slug: str, rid: str | None, review_dir: Path = REVIEW_DIR, archive_root: Path = ARCHIVE,
          template: Path = TEMPLATE, today: str | None = None) -> Path:
    if not template.is_dir():
        die(f"no template at {template}")
    if not is_empty(review_dir):
        cur = read_id(review_dir)
        die(f"review/ still holds {' '.join(cur) if cur else 'files'}; run `new_review.py archive` first")
    slug = slugify(slug)
    if not rid:
        die("give the reviewed task's platform id: --task-id <24 hex characters> (or --id L1_nnn for an old review)")
    rid = rid.lower() if re.fullmatch(r"[0-9a-fA-F]{24}", rid) else rid
    if not re.fullmatch(r"L1_\d{3}|[0-9a-f]{24}", rid):
        die(f"review id must be the task's 24-character platform id (or L1_002 for an old review), got {rid}")
    if archive_root.is_dir() and any(p.name.startswith(f"review_{rid}_") for p in archive_root.iterdir()):
        die(f"{rid} is already archived")
    shutil.copytree(template, review_dir, dirs_exist_ok=True)
    rel = review_dir.relative_to(REPO) if review_dir.is_relative_to(REPO) else review_dir
    values = {"{{REVIEW_ID}}": rid, "{{REVIEW_DIR}}": str(rel), "{{SLUG}}": slug,
              "{{DATE}}": today or dt.date.today().isoformat()}
    for f in review_dir.rglob("*"):
        if f.is_file() and f.suffix in (".md", ".txt") and f.stat().st_size > 1:
            text = f.read_text(encoding="utf-8")
            if any(t in text for t in TOKENS):
                for t, v in values.items():
                    text = text.replace(t, v)
                f.write_text(text, encoding="utf-8")
    (review_dir / ID_FILE).write_text(f"{rid} {slug}\n", encoding="utf-8")
    return review_dir


def archive(review_dir: Path = REVIEW_DIR, archive_root: Path = ARCHIVE) -> Path:
    cur = read_id(review_dir)
    if not cur:
        die(f"no {ID_FILE} in review/: nothing to archive, or the review was not started with `start`")
    dest = archive_root / f"review_{cur[0]}_{cur[1]}"
    if dest.exists():
        die(f"{dest} already exists; never overwrite an archived review")
    dest.mkdir(parents=True)
    for child in list(review_dir.iterdir()):
        if child.name != ".DS_Store":
            shutil.move(str(child), str(dest / child.name))
    return dest


# ---------------------------------------------------------------- status

def not_provided(folder: Path) -> dict[str, str]:
    f = folder / "not_provided.txt"
    out = {}
    if f.exists():
        for line in f.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#"):
                path, _, reason = line.partition(" ")
                out[path.strip()] = reason.strip() or "no reason given"
    return out


def is_blank(text: str) -> bool:
    return not text.strip()


def check_rubrics(text: str) -> tuple[str, str]:
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        return "INVALID", f"not JSON: {exc}"
    if not isinstance(data, list):
        return "INVALID", "not a JSON list"
    if not data:
        return "EMPTY", "the template's []"
    try:
        weights = Counter(int(c.get("weight", 0)) for c in data)
        cats = Counter(str(c.get("category", "?")) for c in data)
    except (AttributeError, TypeError, ValueError) as exc:
        return "INVALID", f"criterion without a usable weight or category: {exc}"
    pts = sum(w * n for w, n in weights.items())
    wtxt = ", ".join(f"{n} x w{w}" for w, n in sorted(weights.items(), reverse=True))
    ctxt = ", ".join(f"{n} {c}" for c, n in sorted(cats.items()))
    return "FILLED", f"{len(data)} criteria, {pts} points ({wtxt}); {ctxt}"


def declared_sha(forms: Path) -> str | None:
    if not forms.exists():
        return None
    m = re.search(r"Declared SHA-256:\s*([0-9a-fA-F]{64})", forms.read_text(encoding="utf-8"))
    return m.group(1).lower() if m else None


def check_sql(raw: bytes, folder: Path) -> tuple[str, str]:
    digest = hashlib.sha256(raw).hexdigest()
    want = declared_sha(folder / "6_author_forms.txt")
    if want is None:
        return "FILLED", f"sha256 {digest}; no declared digest in 6_author_forms.txt yet"
    if want == digest:
        return "FILLED", f"sha256 {digest}, matches the declared digest"
    return "FILLED", (f"sha256 {digest} DIFFERS from the declared {want}; find out which copy each "
                      "was taken over before calling it a defect (7_verifier.md, Form E note)")


def check_forms(text: str) -> tuple[str, str]:
    left = text.count(PASTE)
    if left:
        return "EMPTY", f"{left} {PASTE} marker(s) still to fill (or write NOT SHOWN)"
    return "FILLED", "every field filled"


def check_verifier(text: str) -> tuple[str, str]:
    runs = re.findall(r"^Run #(\d+)", text, re.M)
    passed = re.findall(r"^(\d+)/(\d+) criteria passed", text, re.M)
    if not runs:
        return "INVALID", "no `Run #N` lines: paste the results page as a plain select-all"
    detail = ", ".join(f"#{r} {p[0]}/{p[1]}" for r, p in zip(runs, passed))
    missing = sorted({1, 2, 3, 4, 5, 6} - {int(r) for r in runs})
    note = f"; no block for run(s) {missing}: errored, or a truncated paste" if missing else ""
    return "FILLED", f"{len(runs)} run block(s): {detail}{note}"


def load_events(text: str) -> list | None:
    try:
        data = json.loads(text)
        if isinstance(data, list):
            return data
        if isinstance(data, dict):
            for k in ("events", "messages", "trajectory"):
                if isinstance(data.get(k), list):
                    return data[k]
            return [data]
    except json.JSONDecodeError:
        pass
    events = []
    for line in text.splitlines():
        line = line.strip()
        if line:
            try:
                events.append(json.loads(line))
            except json.JSONDecodeError:
                return None
    return events or None


def models_in(obj, found: set) -> None:
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k == "model" and isinstance(v, str) and v:
                found.add(v)
            else:
                models_in(v, found)
    elif isinstance(obj, list):
        for v in obj:
            models_in(v, found)


def check_trajectory(text: str) -> tuple[str, str]:
    events = load_events(text)
    if events is None:
        return "INVALID", "neither a JSON list nor JSON lines"
    found: set = set()
    models_in(events, found)
    return "FILLED", f"{len(events)} events; model {', '.join(sorted(found)) or 'NOT FOUND'}"


def check_eval(text: str) -> tuple[str, str]:
    m = re.search(r"FINAL VERDICT:?\**\s*\**\s*([A-Z][A-Z\- ]*[A-Z])", text)
    if not m:
        m = re.search(r"(?im)^\W*verdict\W*:?\s*\**\s*(PASS|NON-FAIL|FAIL|NOT EVALUATED)", text)
    return "FILLED", f"verdict {m.group(1).strip()}" if m else "no FINAL VERDICT line found; read it"


CHECKS = {"rubrics": check_rubrics, "forms": check_forms, "verifier": check_verifier,
          "trajectory": check_trajectory, "eval": check_eval}


def slot_state(folder: Path, rel: str, kind: str) -> tuple[str, str]:
    p = folder / rel
    if not p.exists():
        return "EMPTY", "file missing"
    raw = p.read_bytes()
    text = raw.decode("utf-8", errors="replace")
    if kind != "forms" and is_blank(text):
        return "EMPTY", ""
    if kind == "sql":
        return check_sql(raw, folder)
    if kind == "text":
        return "FILLED", f"{len(text.split())} words"
    return CHECKS[kind](text)


def extra_eval_reports(folder: Path) -> list[str]:
    out = []
    for e in EVALS:
        d = folder / "evidence" / "evals" / e
        if d.is_dir():
            out += [str(f.relative_to(folder)) for f in sorted(d.glob("run*.md")) if f.name != "run1.md"]
    return out


def status(folder: Path) -> int:
    if not folder.is_dir():
        die(f"no such review folder: {folder}")
    skipped = not_provided(folder)
    rows, bad = [], 0
    for rel, kind, what in SLOTS:
        if rel in skipped:
            state, detail = "NOT PROVIDED", skipped[rel]
        else:
            state, detail = slot_state(folder, rel, kind)
            bad += state in ("EMPTY", "INVALID")
        rows.append((state, rel, detail or what))
    for rel in extra_eval_reports(folder):
        state, detail = slot_state(folder, rel, "eval")
        rows.append((state if state != "EMPTY" else "EMPTY (extra)", rel, detail or "superseded or later report"))
    width = max(len(r[1]) for r in rows)
    print(f"== {folder.name}")
    for state, rel, detail in rows:
        print(f"  {state:<13} {rel:<{width}}  {detail}")
    edits = folder / "12_edits.txt"
    if edits.exists():
        n = len(re.findall(r"^===== EDIT \d+", edits.read_text(encoding="utf-8"), re.M))
        print(f"  edits          {n} EDIT block(s) in 12_edits.txt" + ("  (score capped at 4)" if n else ""))
    if bad:
        print(f"INTAKE INCOMPLETE  {bad} required slot(s) EMPTY or INVALID; fill them or list them in "
              "not_provided.txt with a reason")
        return 1
    print("INTAKE COMPLETE  every required slot is filled or listed as not provided")
    return 0


# ---------------------------------------------------------------- self-test

def self_test() -> int:
    bad: list[str] = []
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        arch, dest = root / "Archive", root / "review"
        (arch / "review_L1_001").mkdir(parents=True)
        tid = "6AC674E1AAAABBBBCCCCDDDD"
        try:
            start("Smoke Test!", None, review_dir=dest, archive_root=arch)
            bad.append("start without a task id should refuse")
        except SystemExit:
            pass
        start("Smoke Test!", tid, review_dir=dest, archive_root=arch, today="2026-10-02")
        if read_id(dest) != (tid.lower(), "smoke-test"):
            bad.append(f"id and slug: expected {tid.lower()} smoke-test, got {read_id(dest)}")
        for f in dest.rglob("*"):
            if f.is_file() and f.suffix in (".md", ".txt"):
                text = f.read_text(encoding="utf-8")
                for t in TOKENS:
                    if t in text:
                        bad.append(f"token {t} left in {f.relative_to(dest)}")
        for rel, _, _ in SLOTS:
            if not (dest / rel).exists():
                bad.append(f"template has no slot {rel}")
        if status(dest) != 1:
            bad.append("status on a fresh folder should report INTAKE INCOMPLETE")
        header = (dest / "6_author_forms.txt").read_text(encoding="utf-8").split("FORM A")[0]
        if PASTE in header:
            bad.append("6_author_forms.txt's instructions contain a literal paste marker, so a filled form never passes")

        seed = b"BEGIN;\nSELECT 1;\nCOMMIT;\n"
        (dest / "3_author_seed.sql").write_bytes(seed)
        forms = (dest / "6_author_forms.txt").read_text(encoding="utf-8")
        forms = forms.replace(f"Declared SHA-256: {PASTE}",
                              f"Declared SHA-256: {hashlib.sha256(seed).hexdigest()}", 1)
        (dest / "6_author_forms.txt").write_text(forms.replace(PASTE, "NOT SHOWN"), encoding="utf-8")
        (dest / "2_author_prompt.txt").write_text("can you pull the record together\n", encoding="utf-8")
        (dest / "4_author_oracle_events.txt").write_text("1. Action: read the channel\n", encoding="utf-8")
        shutil.copy(FIXTURE / "rubrics.json", dest / "5_author_rubrics.json")
        shutil.copy(FIXTURE / "verifier_raw.txt", dest / "evidence" / "verifier_baseline_raw.txt")
        traj = json.dumps([{"type": "system", "model": "claude-opus-5-5"}, {"type": "assistant"}])
        (dest / "evidence/runs/precheck/trajectory.json").write_text(traj, encoding="utf-8")
        for i in range(1, 7):
            (dest / f"evidence/runs/baseline/run{i}.json").write_text(traj, encoding="utf-8")
        for e in EVALS[1:]:
            (dest / f"evidence/evals/{e}/run1.md").write_text("### FINAL VERDICT: PASS\n", encoding="utf-8")
        (dest / "not_provided.txt").write_text(
            "evidence/evals/injection/run1.md  smoke test: pretend no seed was used\n", encoding="utf-8")

        checks = {
            "3_author_seed.sql": ("FILLED", "matches the declared digest"),
            "5_author_rubrics.json": ("FILLED", "4 criteria, 12 points"),
            "evidence/verifier_baseline_raw.txt": ("FILLED", "6 run block(s)"),
            "evidence/runs/baseline/run3.json": ("FILLED", "claude-opus-5-5"),
            "evidence/evals/prompt/run1.md": ("FILLED", "verdict PASS"),
            "6_author_forms.txt": ("FILLED", "every field filled"),
        }
        for rel, (want_state, want_text) in checks.items():
            kind = next(k for r, k, _ in SLOTS if r == rel)
            state, detail = slot_state(dest, rel, kind)
            if state != want_state or want_text not in detail:
                bad.append(f"{rel}: expected {want_state} with '{want_text}', got {state} '{detail}'")
        if status(dest) != 0:
            bad.append("status on a filled folder should report INTAKE COMPLETE")

        p = subprocess.run([sys.executable, str(REPO / "tools" / "review_verify.py"), str(dest), "--qc", "v2"],
                           capture_output=True, text=True)
        if p.returncode != 0 or "70.8" not in p.stdout:
            bad.append(f"review_verify on the new folder: exit {p.returncode}, mean 70.8% not found\n"
                       f"{p.stderr.strip()[:400]}")

        try:
            start("second", "L1_009", review_dir=dest, archive_root=arch)
            bad.append("start should refuse while review/ holds a review")
        except SystemExit:
            pass
        moved = archive(review_dir=dest, archive_root=arch)
        want = f"review_{tid.lower()}_smoke-test"
        if moved.name != want or not is_empty(dest) or not (moved / "5_author_rubrics.json").exists():
            bad.append(f"archive: expected review/ moved to {want}, got {moved.name}")
        start("old one", "L1_002", review_dir=dest, archive_root=arch)
        if read_id(dest) != ("L1_002", "old-one"):
            bad.append(f"the old numbering still works with --id, got {read_id(dest)}")
    print()
    if bad:
        for b in bad:
            print(f"SELF-TEST FAIL  {b}")
        return 1
    print("SELF-TEST PASS  start (task id or old L1 id, refuses with none, slug, tokens, every slot, refuses a busy "
          "review/), status (empty, filled, digest match, not provided), review_verify, and archive by id all behave.")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Start, check or archive the current L1 review in review/.")
    ap.add_argument("--self-test", action="store_true", help="run start, status and archive in a temp folder")
    sub = ap.add_subparsers(dest="cmd")
    c = sub.add_parser("start", help="fill an empty review/ from docs/templates/review")
    c.add_argument("slug")
    c.add_argument("--task-id", help="the reviewed task's platform id (24 hex characters)")
    c.add_argument("--id", help="the old numbering, such as L1_007, for a review that already has one")
    s = sub.add_parser("status", help="every paste slot and its state")
    s.add_argument("folder", nargs="?", default="review")
    sub.add_parser("archive", help="move review/ to Archive/review_<id>_<slug>/")
    args = ap.parse_args()
    if args.self_test:
        return self_test()
    if args.cmd == "start":
        start(args.slug, args.task_id or args.id)
        rid, slug = read_id(REVIEW_DIR)
        print(f"started {rid} ({slug}) in review/")
        print("next: paste the author's files into its slots, then python3 tools/new_review.py status")
        return 0
    if args.cmd == "archive":
        dest = archive()
        print(f"archived to {dest.relative_to(REPO)}; review/ is empty and ready for `start`")
        return 0
    if args.cmd == "status":
        folder = Path(args.folder)
        if not folder.is_absolute() and not folder.is_dir():
            folder = REPO / folder
        return status(folder.resolve())
    ap.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())
