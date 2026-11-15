#!/usr/bin/env python3
"""artifact_check: did the last eval of each kind, and the readings file, see the artifacts as they are now?

    python3 tools/artifact_check.py task
    python3 tools/artifact_check.py review
    python3 tools/artifact_check.py review --rubric evidence/ours/fix/rubrics_fixed.json
    python3 tools/artifact_check.py task --readings      a stale readings file gates too
    python3 tools/artifact_check.py --self-test

Artifacts resolve as qc_council.py resolves them: in a task folder 6_prompt.txt, 5_seed.sql,
8_oracle_events.txt and 9_rubrics.json; in a review the fixed file under evidence/ours/fix/ when there
is one (injection.sql for the seed), else the author's. --prompt, --seed, --oe and --rubric override a
path, relative to the folder.

Reports are every run<N>.md in a folder per command (injection, prompt, oe, rubric, hardness) under the evals
reports directory: task evidence/evals/ (AGENTS.md section 11: evidence/evals/<cmd>/run<N>.md; tasks 004-007 used
evidence/evals/reports/, still read when it holds reports); review evidence/ours/evals/ once the review has a fixed
artifact, else evidence/evals/ (--evals overrides). A stated hash is a 64-hex token, or a token of 8 to 63 hex
characters with a letter in it that is abbreviated (followed by ... or the ellipsis character) or sits on
a line saying sha, hash, digest or checksum; "<head>...<tail>" matches on both ends. For each artifact the
command reviews:

  MATCH       a stated hash is the artifact's digest as saved, or without its trailing newline (the
              platform hashes the second; L1_003 D32)
  STALE       no stated hash matches, and one sits on a line that names the artifact
  NOT STATED  neither

Only the newest report of each command gates; older ones are printed as superseded, since superseded
reports stay on file. The readings file is checked on its prompt-sha256 and seed-sha256 lines, exactly,
as qc_council collect checks them; a missing line is STALE-UNKNOWN. The readings file is optional
(OC-55), so a STALE or STALE-UNKNOWN one prints a NOTE and does not gate; --readings makes it gate.

Exit 1 when anything gates, 2 on a usage error. Standard library only.
"""

from __future__ import annotations

import argparse
import hashlib
import re
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
from tools import qc_council as qc  # noqa: E402

KINDS = {"prompt": "prompt", "seed": "seed", "oe": "oe", "rubric": "rubrics"}  # ours: qc_council's key
NAMES = {"prompt": re.compile(r"prompt", re.I), "seed": re.compile(r"inject|seed|\.sql\b", re.I),
         "oe": re.compile(r"oracle|\boe\b", re.I), "rubric": re.compile(r"rubric", re.I)}
REVIEWS = {"injection": ["seed"], "prompt": ["prompt", "seed"], "oe": ["oe", "prompt", "seed"],
           "rubric": ["rubric", "oe", "prompt", "seed"], "hardness": ["prompt", "seed"]}
EVALS = {"task": "evidence/evals", "review": "evidence/evals", "review_fixed": "evidence/ours/evals"}
LEGACY_TASK_EVALS = "evidence/evals/reports"
HEX = re.compile(r"(?<![0-9A-Za-z])([0-9a-f]{8,64})(?:(?:\u2026|\.\.\.)([0-9a-f]{3,64}))?(?![0-9A-Za-z])")
HASH_WORD = re.compile(r"sha|hash|digest|checksum", re.I)
REPORT = re.compile(r"run(\d+)\.md$")


def digests(path: Path) -> tuple[str, str] | None:
    """The file's sha256 as saved, and without its trailing newline."""
    if not path.is_file():
        return None
    data = path.read_bytes()
    return hashlib.sha256(data).hexdigest(), hashlib.sha256(data.rstrip(b"\r\n")).hexdigest()


def rel(path: Path, folder: Path) -> str:
    return str(path.relative_to(folder)) if path.is_relative_to(folder) else str(path)


def stated(text: str) -> list[tuple[str, str, str]]:
    """(head, tail, line) for every hash the text states."""
    found = []
    for line in text.splitlines():
        for m in HEX.finditer(line):
            head, tail = m.group(1), m.group(2) or ""
            full = len(head) == 64
            if not full and not re.search(r"[a-f]", head):
                continue
            cut = line[m.end(1):].startswith(("...", "\u2026"))
            if full or tail or cut or HASH_WORD.search(line):
                found.append((head, tail, line))
    return found


def matches(head: str, tail: str, digest: str) -> bool:
    return digest.startswith(head) and digest.endswith(tail)


def report_status(hashes: list[tuple[str, str, str]], kind: str, current: tuple[str, str] | None) -> str:
    if any(matches(h, t, d) for h, t, _ in hashes for d in current or ()):
        return "MATCH"
    if any(NAMES[kind].search(line) for _, _, line in hashes):
        return "STALE"
    return "NOT STATED"


def resolve(folder: Path, overrides: dict) -> tuple[str, dict]:
    layout = qc.detect_layout(folder)
    paths = {k: folder / overrides[k] if overrides.get(k) else qc.current_artifact(folder, layout, key)
             for k, key in KINDS.items()}
    return layout, paths


def check(folder: Path, overrides: dict | None = None, evals: str | None = None,
          readings: bool = False) -> tuple[list[str], list[str]]:
    """The report lines, and what gates. A stale readings file gates only with readings=True (OC-55)."""
    layout, paths = resolve(folder, overrides or {})
    current = {k: digests(p) for k, p in paths.items()}
    if not evals:
        fixed = layout == "review" and any((folder / f).is_file() for f in qc.FIXED.values())
        evals = EVALS["review_fixed" if fixed else layout]
        if layout == "task" and any((folder / LEGACY_TASK_EVALS).glob("*/run*.md")):
            evals = LEGACY_TASK_EVALS
    L = [f"folder   {folder.name} ({layout} layout)", f"evals    {evals}", "artifacts"]
    for k, p in paths.items():
        if not current[k]:
            L.append(f"  {k:<7} {'missing':<64}  {rel(p, folder)}")
            continue
        exact, stripped = current[k]
        note = f" ({stripped[:12]}... without its trailing newline)" if stripped != exact else ""
        L.append(f"  {k:<7} {exact}  {rel(p, folder)}{note}")

    gating: list[str] = []
    tally: dict[str, int] = {}
    L.append("reports")
    root = folder / evals
    for cmd_dir in sorted(d for d in root.iterdir() if d.is_dir() and d.name in REVIEWS) if root.is_dir() else []:
        runs = sorted((int(m.group(1)), f) for f in cmd_dir.iterdir()
                      if (m := REPORT.fullmatch(f.name)) and f.stat().st_size)
        for n, f in runs:
            hashes = stated(f.read_text(encoding="utf-8", errors="replace"))
            newest = n == runs[-1][0]
            cells = []
            for k in REVIEWS.get(cmd_dir.name, list(KINDS)):
                s = report_status(hashes, k, current[k])
                cells.append(f"{k} {s}")
                if s == "STALE" and newest:
                    gating.append(f"{cmd_dir.name}/{f.name} {k} STALE")
                if newest:
                    tally[s] = tally.get(s, 0) + 1
            L.append(f"  {cmd_dir.name + '/' + f.name:<20} {'' if newest else '(superseded) '}{', '.join(cells)}")
    if L[-1] == "reports":
        L.append(f"  none under {evals}")
    else:
        L.append("newest   " + ", ".join(f"{v} {k}" for k, v in sorted(tally.items()))
                 + (" (NOT STATED: the report gives no hash for that file, so it cannot be STALE or MATCH)"
                    if tally.get("NOT STATED") else ""))

    rf = folder / qc.READINGS[layout]["out"]
    if not rf.is_file():
        L.append(f"readings none at {qc.READINGS[layout]['out']}")
    else:
        h = qc.readings_hashes(rf.read_text(encoding="utf-8", errors="replace"))
        cells, stale = [], []
        for k in ("prompt", "seed"):
            p = paths[k]
            s = ("STALE-UNKNOWN" if not h[k] else "MATCH" if h[k] == qc.sha(p) else "STALE")
            cells.append(f"{k} {s}")
            if s == "STALE" or (s == "STALE-UNKNOWN" and p.is_file()):
                stale.append(f"readings {k} {s}")
        L.append(f"readings {qc.READINGS[layout]['out']}: {', '.join(cells)}")
        if stale and readings:
            gating += stale
        elif stale:
            L.append(f"NOTE     {'; '.join(stale)}: the readings file is optional (OC-55), so this does not "
                     "gate; pass --readings to make it gate")
    return L, gating


def self_test() -> int:
    bad = []
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp) / "task"
        reports = t / EVALS["task"]
        for d in ("prompt", "oe", "rubric", "injection"):
            (reports / d).mkdir(parents=True)
        for f, body in (("6_prompt.txt", "the prompt\n"), ("5_seed.sql", "BEGIN; COMMIT;\n"),
                        ("8_oracle_events.txt", "OE 1\n"), ("9_rubrics.json", "[]\n")):
            (t / f).write_text(body, encoding="utf-8")
        bare = hashlib.sha256(b"the prompt").hexdigest()
        seed = qc.sha(t / "5_seed.sql")
        (reports / "prompt" / "run1.md").write_text(f"| Prompt | sha `{'ab' * 32}` |\n", encoding="utf-8")
        (reports / "prompt" / "run2.md").write_text(
            f"Reviewed prompt SHA-256: {bare}\n| Injection SQL | sha `{seed[:8]}\u2026{seed[-4:]}` |\n", encoding="utf-8")
        (reports / "oe" / "run1.md").write_text("| Oracle Events | sha `deadbeefcafe` |\n", encoding="utf-8")
        (reports / "rubric" / "run1.md").write_text("No digests here.\n", encoding="utf-8")
        (reports / "injection" / "run1.md").write_text(
            "Injection block 4 sets ts 1770999313 on message 19c4b2d1e9a50021.\n", encoding="utf-8")
        (t / "6_ugt_readings.md").write_text(f"prompt-sha256: {qc.sha(t / '6_prompt.txt')}\n", encoding="utf-8")

        lines, gating = check(t)
        text = "\n".join(lines)
        want = ["prompt/run1.md       (superseded) prompt STALE, seed NOT STATED",
                "prompt/run2.md       prompt MATCH, seed MATCH",
                "oe/run1.md           oe STALE, prompt NOT STATED, seed NOT STATED",
                "rubric/run1.md       rubric NOT STATED",
                "injection/run1.md    seed NOT STATED",
                "readings 6_ugt_readings.md: prompt MATCH, seed STALE-UNKNOWN",
                "NOTE     readings seed STALE-UNKNOWN: the readings file is optional (OC-55)"]
        bad += [f"missing line: {w}" for w in want if w not in text]
        if gating != ["oe/run1.md oe STALE"]:
            bad.append(f"gating (a stale readings file should only NOTE by default): got {gating}")
        _, gating = check(t, readings=True)
        if gating != ["oe/run1.md oe STALE", "readings seed STALE-UNKNOWN"]:
            bad.append(f"gating with --readings: got {gating}")

        (reports / "oe" / "run2.md").write_text(f"oracle events {qc.sha(t / '8_oracle_events.txt')}\n", encoding="utf-8")
        (t / "6_ugt_readings.md").write_text(f"prompt-sha256: {qc.sha(t / '6_prompt.txt')}\nseed-sha256: {seed}\n",
                                             encoding="utf-8")
        lines, gating = check(t, readings=True)
        if gating or any(line.startswith("NOTE") for line in lines):
            bad.append(f"a newer matching /oe report and a current readings file should clear the gate: {gating}")
        (t / "5_seed.sql").write_text("BEGIN; INSERT INTO t VALUES (1); COMMIT;\n", encoding="utf-8")
        lines, gating = check(t)
        if gating != ["prompt/run2.md seed STALE"] or not any(line.startswith("NOTE") for line in lines):
            bad.append(f"a seed edit should make the /prompt report STALE and the readings file a NOTE: {gating}")
        lines, gating = check(t, readings=True)
        if gating != ["prompt/run2.md seed STALE", "readings seed STALE"]:
            bad.append(f"with --readings a seed edit should make the readings file gate too: {gating}")
        (t / "6_ugt_readings.md").unlink()
        lines, gating = check(t, readings=True)
        if "readings seed STALE" in gating or not any(line.startswith("readings none") for line in lines):
            bad.append("no readings file should never gate, even with --readings")
        (reports / "proof").mkdir()
        (reports / "proof" / "run1.md").write_text(f"prompt sha {'cd' * 32}\n", encoding="utf-8")
        if "proof/run1.md" in "\n".join(check(t)[0]):
            bad.append("only command folders hold reports: proof/ is not one")
        (t / "alt_rubrics.json").write_text("[1]\n", encoding="utf-8")
        lines, _ = check(t, {"rubric": "alt_rubrics.json"})
        if not any(line.startswith("  rubric ") and "alt_rubrics.json" in line for line in lines):
            bad.append("--rubric should override the rubric path")
    print("\n".join(lines))
    print()
    for b in bad:
        print(f"SELF-TEST FAIL  {b}")
    if bad:
        return 1
    print("SELF-TEST PASS  full, prefix and head...tail hashes match; a different hash on the artifact's line is "
          "STALE; IDs and timestamps are not hashes; only the newest report gates; a stale readings file is a "
          "NOTE by default and gates on STALE and STALE-UNKNOWN only with --readings (OC-55); no readings file "
          "never gates; a seed edit and a path override behave.")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder", nargs="?", default="task", help="the task or review folder (default task/)")
    for k in KINDS:
        ap.add_argument(f"--{k}", metavar="PATH", help=f"the current {k} file, relative to the folder")
    ap.add_argument("--evals", metavar="DIR", help="the eval reports directory, relative to the folder")
    ap.add_argument("--readings", action="store_true",
                    help="make a stale readings file gate (optional under OC-55: by default it is a NOTE)")
    ap.add_argument("--self-test", action="store_true", help="run against a built-in folder")
    args = ap.parse_args()
    if args.self_test:
        return self_test()
    folder = Path(args.folder)
    if not folder.is_dir():
        folder = REPO / args.folder
    if not folder.is_dir():
        print(f"artifact_check: no such folder: {args.folder}", file=sys.stderr)
        return 2
    lines, gating = check(folder.resolve(), {k: getattr(args, k) for k in KINDS}, args.evals, args.readings)
    print("\n".join(lines))
    print()
    if gating:
        print(f"ARTIFACT CHECK: FAIL  {len(gating)} stale: {'; '.join(gating)}")
        return 1
    print("ARTIFACT CHECK: PASS  no newest report of a command is STALE against the current files"
          + (" and so does the readings file" if args.readings else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
