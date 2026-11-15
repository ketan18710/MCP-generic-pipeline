#!/usr/bin/env python3
"""local_gate_check: have the local dry run and its same-chat follow-up both passed on the bytes we will send?

    python3 tools/local_gate_check.py task --cmd rubric
    python3 tools/local_gate_check.py task --cmd prompt --file 6_prompt.txt
    python3 tools/local_gate_check.py task --cmd hardness --file evidence/runs/precheck_1/trajectory.json --no-upload
    python3 tools/local_gate_check.py --self-test

The rule is docs/v3/LOCAL_GATE_2026-10-27.md (OC-91): no paid portal command is handed over until this prints
LOCAL GATE: PASS for it.

The artifact is the folder's 5_seed.sql (injection), 6_prompt.txt (prompt), 8_oracle_events.txt (oe) or
9_rubrics.json (rubric); --file overrides it, relative to the folder, and hardness needs it. Its current bytes count
in three variants: as saved, with one added trailing newline (the platform adds one on upload) and without its
trailing newline.

Reports live under <folder>/qc/ (--reports overrides):
  dry run     dryrun_<cmd>_<tag>.md            not the prompt pass files (_P1.._P4, _P1P3, _main)
  follow-up   dryrun_<cmd>_<tag>_followup.md   the same-chat follow-up from docs/templates/followups/, on (a)
  verifier    dryrun_verifier_<tag>.md         rubric only: fresh graders over the saved baselines
A report states the artifact's sha as artifact_check.py reads a stated hash (64 hex, or a prefix of 8 or more on a
line saying sha, hash, digest or checksum, or abbreviated with ... or the ellipsis). A "Reviewed sha256:" line wins
when the report has one; otherwise a line that denies a hash ("not", "nothing", "changed to", "superseded",
"stale" ...) does not state it. Its verdict is the last
"FINAL VERDICT ...: PASS | NON-FAIL | FAIL" line. NON-FAIL passes only for prompt and hardness (AGENTS.md section 3;
a /rubric NON-FAIL is fixed and re-run, ND-23).

FAIL on any of these:
  - no dry run states the current sha (the newest one states another: STALE);
  - the newest dry run on the current sha has no follow-up, or its follow-up states another sha;
  - either verdict is not a pass, or missing;
  - either report has no line saying whether it was blind;
  - another dry run or follow-up on the same bytes did not pass (re-running unchanged bytes is not a fix: escalate);
    a report with a "Void: <the user's ruling>" line, added once the user has ruled, is left out of this check;
  - the staged copy task/paste/UPLOAD_* differs from the artifact (--upload overrides the path, --no-upload skips);
  - rubric: no verifier report on the current sha, or one without "Grader splits: 0".

A rubric dry run with a "Mode: DELTA" line is a DELTA run (docs/v3/RUBRIC_METHOD_2026-10-28.md, OC-93). It also needs
"Base FULL report: <path>" and "Locked rows: R1, R4-R9" (current row numbers), and FAILs when:
  - the base report is missing, says Mode: DELTA, or has no follow-up on its own sha (local Run 1 is incomplete);
  - the base report's input file is not found ("Input file: <path>", else the JSON under the reports folder whose
    sha the base report states), or the base report does not state that file's sha;
  - the base report or its follow-up did not PASS and has no "Flagged rows: R3, R7" line;
  - a locked row's row hash (hg_rubric_ledger.row_hash, the platform's DELTA lock) matches no row of the base input,
    or matches a row the base report or its follow-up flagged.
Locked rows are matched to base rows by hash, as the platform's ledger does, so a row that only moved stays locked.
A base saved under evidence/evals/ is a paid platform report: its own deep recheck stands in for the local follow-up,
and, with no "Flagged rows:" line, the rows its "## Fix List" table names are the flagged rows.

Exit 1 on FAIL, 2 on a usage error. Standard library only.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import tempfile
import time
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
from tools.artifact_check import NAMES, matches, stated  # noqa: E402

ARTIFACT = {"injection": "5_seed.sql", "prompt": "6_prompt.txt", "oe": "8_oracle_events.txt",
            "rubric": "9_rubrics.json", "hardness": None}
UPLOAD = {"injection": "paste/UPLOAD_injection.sql", "prompt": "paste/UPLOAD_prompt.txt",
          "oe": "paste/UPLOAD_oe.txt", "rubric": "paste/UPLOAD_rubrics.json", "hardness": None}
KIND = {"injection": "seed", "prompt": "prompt", "oe": "oe", "rubric": "rubric", "hardness": "prompt"}
NONFAIL_OK = {"prompt", "hardness"}
REPORT = re.compile(r"dryrun_(?P<cmd>[a-z]+)_(?P<tag>.+?)\.md")
PASS_FILE = re.compile(r"P\d+(?:P\d+)*|main")
VERDICT = re.compile(r"FINAL VERDICT[^:\n]*:\W*(NON[- ]FAIL|PASS|FAIL)", re.I)
BLIND = re.compile(r"\bblind\b", re.I)
SPLITS = re.compile(r"Grader splits:\W*(\d+)", re.I)
VOID = re.compile(r"^Void:", re.M)
REVIEWED = re.compile(r"\W*Reviewed sha256:", re.I)
DENIED = re.compile(r"\b(?:not|nothing|no longer|changed to|instead of|superseded|stale)\b", re.I)
MODE = re.compile(r"^\W*(?:run\s+)?mode:\W*(FULL|DELTA)\b", re.I | re.M)
BASE = re.compile(r"^\W*Base (?:FULL |DELTA )?report(?:\s*\([^)]*\))?:(.*)$", re.I | re.M)
INPUT = re.compile(r"^\W*Input file(?:\s*\([^)]*\))?:(.*)$", re.I | re.M)
LOCKED = re.compile(r"^\W*Locked rows(?:\s*\([^)]*\))?:(.*)$", re.I | re.M)
FLAGGED = re.compile(r"^\W*Flagged rows(?:\s*\([^)]*\))?:(.*)$", re.I | re.M)
ROW_IDS = re.compile(r"\bR?(\d+)\b(?:\s*[-\u2013]\s*R?(\d+)\b)?", re.I)
LEDGER_FIELDS = ("title", "weight", "category", "justification", "evidence")


def variants(data: bytes) -> list[str]:
    """sha256 as saved, with one added trailing newline, and without its trailing newline."""
    return list(dict.fromkeys(hashlib.sha256(d).hexdigest() for d in (data, data + b"\n", data.rstrip(b"\r\n"))))


def natural(name: str) -> list:
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", name)]


def reports(root: Path, cmd: str) -> tuple[list[Path], dict[str, Path], list[Path]]:
    """Dry runs (oldest first), follow-ups by their dry run's stem, verifier reports (oldest first)."""
    runs, follow, verifier = [], {}, []
    for f in root.iterdir() if root.is_dir() else []:
        m = REPORT.fullmatch(f.name)
        if not m or not f.is_file():
            continue
        tag = m.group("tag")
        if m.group("cmd") == "verifier":
            verifier.append(f)
        elif m.group("cmd") != cmd:
            continue
        elif tag.endswith("_followup"):
            follow[f"dryrun_{cmd}_{tag[:-len('_followup')]}"] = f
        elif not any(PASS_FILE.fullmatch(t) for t in tag.split("_")):
            runs.append(f)
    order = lambda f: (f.stat().st_mtime, natural(f.name))  # noqa: E731
    return sorted(runs, key=order), follow, sorted(verifier, key=order)


def read(f: Path) -> str:
    return f.read_text(encoding="utf-8", errors="replace")


def states(text: str, current: list[str]) -> bool:
    """A "Reviewed sha256:" line wins when there is one; otherwise any stated hash on a line that does not deny it."""
    own = [line for line in text.splitlines() if REVIEWED.match(line)]
    found = stated("\n".join(own)) if own else [s for s in stated(text) if not DENIED.search(s[2])]
    return any(matches(h, t, d) for h, t, _ in found for d in current)


def other_sha(text: str, kind: str) -> str:
    """The first hash stated on a line naming the artifact, for the STALE message."""
    for h, t, line in stated(text):
        if NAMES[kind].search(line):
            return h[:8] + (f"...{t}" if t else "")
    return "no sha for it"


def verdict(text: str) -> str | None:
    found = VERDICT.findall(text)
    return found[-1].upper().replace(" ", "-") if found else None


def passes(v: str | None, cmd: str) -> bool:
    return v == "PASS" or (v == "NON-FAIL" and cmd in NONFAIL_OK)


def blind_line(text: str) -> str | None:
    for line in text.splitlines():
        if BLIND.search(line):
            return line.strip()[:90]
    return None


def row_ids(lines: list[str]) -> set[int]:
    """Row numbers on "Locked rows:" or "Flagged rows:" lines: R3, R7, R10-R12; "none" and "set" add nothing."""
    out: set[int] = set()
    for line in lines:
        for m in ROW_IDS.finditer(re.sub(r"\([^)]*\)", "", line)):
            a, b = int(m.group(1)), int(m.group(2) or m.group(1))
            out.update(range(min(a, b), max(a, b) + 1))
    return out


def span(rows) -> str:
    return ", ".join(f"R{n}" for n in sorted(rows)) or "none"


def criteria(data: bytes) -> list | None:
    try:
        rows = json.loads(data.decode("utf-8"))
    except (UnicodeDecodeError, ValueError):
        return None
    if isinstance(rows, dict):
        rows = rows.get("criteria") or rows.get("rubric") or []
    return rows if isinstance(rows, list) and rows and all(isinstance(r, dict) for r in rows) else None


def row_hash(row: dict) -> str:
    """Must equal hg_rubric_ledger.row_hash: the platform locks a DELTA row by this hash."""
    ann = row.get("annotations") or {}

    def field(name: str) -> str:
        value = row.get("category", ann.get("rubric_category", "")) if name == "category" else \
            row.get(name, ann.get(name, ""))
        return " ".join(str(value if value is not None else "").split())

    graded = {name: field(name) for name in LEDGER_FIELDS}
    graded["category"] = graded["category"].lower()
    return hashlib.sha256(json.dumps(graded, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


def resolve(ref: str, folder: Path, root: Path, near: Path) -> Path | None:
    """A path named on a report line: in backticks, or the line with any trailing (note) dropped."""
    m = re.search(r"`([^`]+)`", ref)
    s = (m.group(1) if m else re.sub(r"\s*\(.*$", "", ref)).strip().strip("*").strip().strip("\"'")
    if not s:
        return None
    p = Path(s)
    cands = [p] if p.is_absolute() else [folder / p, folder.parent / p, root / p, near / p, REPO / p]
    for c in cands:
        if c.is_file():
            return c
    return None


def found_input(text: str, root: Path) -> Path | None:
    """The JSON under the reports folder (or task folder) whose sha the base report states."""
    for f in sorted(root.rglob("*.json")):
        if f.is_file() and f.stat().st_size < 5_000_000 and states(text, variants(f.read_bytes())):
            return f
    return None


def is_platform_report(base: Path) -> bool:
    """A paid platform report saved under evidence/evals/: its own deep recheck stands in for a local follow-up."""
    return "evidence/evals/" in base.as_posix()


def fix_list_rows(text: str) -> list[str]:
    """The rows a platform report's Fix List table names, as one "Flagged rows:" value."""
    m = re.search(r"^#+\s*Fix List\s*$(.*?)(?=^#+\s|\Z)", text, re.M | re.S)
    if not m:
        return []
    ids = re.findall(r"^\|\s*(R\d+(?:\s*[–-]\s*R?\d+)?)\s*\|", m.group(1), re.M)
    return [", ".join(i.replace("–", "-").replace(" ", "") for i in ids)] if ids else []


def delta(folder: Path, root: Path, run: Path, data: bytes, follow: dict[str, Path]) -> tuple[list[str], list[str]]:
    """A DELTA dry run: its base FULL report passed or failed only on target rows, and every locked row is unchanged."""
    text, why = read(run), []
    cur = criteria(data)
    if cur is None:
        return [], ["DELTA: the rubric is not a JSON list of criteria, so no row can be locked"]
    refs = BASE.findall(text)
    if not refs:
        return [], [f"{run.name} says Mode: DELTA but has no 'Base FULL report: <path>' line"]
    base = resolve(refs[-1], folder, root, run.parent)
    if not base:
        return [], [f"base FULL report {refs[-1].strip()} not found"]
    btext = read(base)
    if [m.upper() for m in MODE.findall(btext)][-1:] == ["DELTA"]:
        why.append(f"base {base.name} says Mode: DELTA; a DELTA rests on the FULL report of local Run 1")
    named = INPUT.findall(btext)
    inp = resolve(named[-1], folder, root, base.parent) if named else None
    if not inp or not states(btext, variants(inp.read_bytes())):
        inp = found_input(btext, root) or found_input(btext, folder) or inp
    if not inp:
        return [], why + [f"base {base.name}: its input file is not found ('Input file: <path>', or a JSON under "
                          f"{root.name}/ with the sha it reviewed)"]
    idata = inp.read_bytes()
    if not states(btext, variants(idata)):
        return [], why + [f"base {base.name} does not state the sha of its input file {inp.name} "
                          f"({hashlib.sha256(idata).hexdigest()[:8]})"]
    brows = criteria(idata)
    if brows is None:
        return [], why + [f"base input {inp.name} is not a JSON list of criteria"]
    bfu = follow.get(base.stem)
    checked = [base]
    platform = is_platform_report(base)
    if not bfu:
        if not platform:
            why.append(f"base {base.name} has no follow-up {base.stem}_followup.md: local Run 1 is incomplete")
    elif not states(read(bfu), variants(idata)):
        why.append(f"base follow-up {bfu.name} states another sha than its FULL report's input (STALE)")
    else:
        checked.append(bfu)
    flagged: set[int] = set()
    for f in checked:
        t = read(f)
        lines = FLAGGED.findall(t)
        if not lines and platform and f == base:
            lines = fix_list_rows(t)
        if verdict(t) != "PASS" and not lines:
            why.append(f"{f.name} says {verdict(t) or 'no verdict'} with no 'Flagged rows:' line, so the rows it "
                       "failed on are unknown")
        flagged |= row_ids(lines)
    llines = LOCKED.findall(text)
    if not llines:
        return [], why + [f"{run.name} says Mode: DELTA but has no 'Locked rows:' line"]
    locked = row_ids(llines)
    by_hash: dict[str, list[int]] = {}
    for n, r in enumerate(brows, 1):
        by_hash.setdefault(row_hash(r), []).append(n)
    used: set[int] = set()
    moved = []
    for n in sorted(locked):
        if not 1 <= n <= len(cur):
            why.append(f"locked R{n} is not in the current file ({len(cur)} rows)")
            continue
        free = [k for k in by_hash.get(row_hash(cur[n - 1]), []) if k not in used]
        k = n if n in free else (free[0] if free else None)
        if k is None:
            why.append(f"locked R{n} matches no row of the base input {inp.name}: it changed since the FULL run, "
                       "so it is a target row")
            continue
        used.add(k)
        if k != n:
            moved.append(f"R{n}=base R{k}")
        if k in flagged:
            why.append(f"locked R{n} is base R{k}, which {base.name} or its follow-up flagged: it is a target row")
    targets = [n for n in range(1, len(cur) + 1) if n not in locked]
    rel = inp.relative_to(folder) if inp.is_relative_to(folder) else inp
    lines = [f"base      {base.name}  verdict {verdict(btext) or 'missing'}  flagged {span(flagged)}",
             f"          input {rel}  ({len(brows)} rows)",
             f"locked    {len(locked)} of {len(cur)} rows" + (f"  moved: {', '.join(moved)}" if moved else ""),
             f"targets   {span(targets)}"]
    return lines, why


def check(folder: Path, cmd: str, file: str | None = None, upload: str | None = None, no_upload: bool = False,
          reports_dir: str = "qc") -> tuple[list[str], list[str]]:
    """The report lines, and the reasons the gate fails."""
    L, why = [f"folder    {folder.name}", f"command   /{cmd}"], []
    name = file or ARTIFACT[cmd]
    if not name:
        return L, [f"/{cmd} has no default artifact: pass --file"]
    art = folder / name
    if not art.is_file():
        return L + [f"artifact  {name} missing"], [f"MISSING artifact {name}"]
    data = art.read_bytes()
    current = variants(data)
    L.append(f"artifact  {name}  {current[0]}  ({len(data):,} bytes; +LF {current[1][:8]}, "
             f"-LF {current[-1][:8] if len(current) > 2 else current[0][:8]})")

    up = None if no_upload else upload or UPLOAD[cmd]
    if up:
        u = folder / up
        if not u.is_file():
            why.append(f"MISSING staged copy {up}")
            L.append(f"staged    {up} missing")
        else:
            ok = hashlib.sha256(u.read_bytes()).hexdigest() in current
            L.append(f"staged    {up}  {hashlib.sha256(u.read_bytes()).hexdigest()[:8]}  "
                     f"{'same content' if ok else 'DIFFERS from the artifact'}")
            if not ok:
                why.append(f"staged copy {up} differs from {name}")

    root = folder / reports_dir
    runs, follow, verifier = reports(root, cmd)
    on_bytes = [f for f in runs if states(read(f), current)]
    if not runs:
        why.append(f"MISSING dry run: no {reports_dir}/dryrun_{cmd}_<tag>.md")
        L.append("dry run   none")
    elif not on_bytes:
        newest = runs[-1]
        why.append(f"no dry run states the current sha {current[0][:8]}; newest {newest.name} states "
                   f"{other_sha(read(newest), KIND[cmd])} (STALE)")
        L.append(f"dry run   {newest.name}  STALE")
    else:
        run = on_bytes[-1]
        L += line_for("dry run", run, cmd, why)
        mode = [m.upper() for m in MODE.findall(read(run))][-1:]
        if cmd == "rubric" and mode:
            L.append(f"mode      {mode[0]}")
        if cmd == "rubric" and mode == ["DELTA"]:
            lines, reasons = delta(folder, root, run, data, follow)
            L += lines
            why += reasons
        fu = follow.get(run.stem)
        if not fu:
            why.append(f"MISSING follow-up {run.stem}_followup.md for {run.name} (a confirm run is (a) and (b))")
            L.append(f"follow-up {run.stem}_followup.md missing")
        elif not states(read(fu), current):
            why.append(f"follow-up {fu.name} states {other_sha(read(fu), KIND[cmd])}, not {current[0][:8]} (STALE)")
            L.append(f"follow-up {fu.name}  STALE")
        else:
            L += line_for("follow-up", fu, cmd, why)
        seed_file = folder / "5_seed.sql"
        seed_vars = variants(seed_file.read_bytes()) if seed_file.is_file() else []

        def same_env(f_path: Path) -> bool:
            txt = read(f_path)
            if not states(txt, current) or VOID.search(txt):
                return False
            if cmd != "injection" and seed_vars:
                seed_hashes = [(h, t, ln) for h, t, ln in stated(txt) if NAMES["seed"].search(ln) and not DENIED.search(ln)]
                if seed_hashes and not any(matches(h, t, d) for h, t, _ in seed_hashes for d in seed_vars):
                    return False
            return True

        same = [f for f in on_bytes[:-1] + [v for k, v in follow.items() if v != fu] if same_env(f)]
        for f in same:
            if not passes(verdict(read(f)), cmd):
                why.append(f"{f.name} on the same bytes says {verdict(read(f)) or 'no verdict'}: reports disagree, "
                           "escalate to the user (OC-91 rule 8)")

    if cmd == "rubric":
        mine = [f for f in verifier if states(read(f), current)]
        if not mine:
            why.append(f"MISSING verifier dry run on {current[0][:8]} (dryrun_verifier_<tag>.md)")
            L.append("verifier  none on the current sha")
        else:
            m = SPLITS.search(read(mine[-1]))
            L.append(f"verifier  {mine[-1].name}  splits {m.group(1) if m else 'not stated'}")
            if not m:
                why.append(f"{mine[-1].name} has no 'Grader splits: N' line")
            elif int(m.group(1)):
                why.append(f"{mine[-1].name}: {m.group(1)} grader split(s); the gate needs 0")
    return L, why


def line_for(label: str, f: Path, cmd: str, why: list[str]) -> list[str]:
    text = read(f)
    v, b = verdict(text), blind_line(text)
    if not passes(v, cmd):
        why.append(f"{f.name} verdict {v or 'missing'}" + (" (NON-FAIL is not a pass here)" if v == "NON-FAIL" else "")
                   + ("" if v else ": the gate reads only a 'FINAL VERDICT: PASS|NON-FAIL|FAIL' line (the follow-up "
                                    "templates ask for it as the last line)"))
    if not b:
        why.append(f"{f.name} does not say whether it was blind")
    return [f"{label:<9} {f.name}  sha MATCH  verdict {v or 'missing'}", f"          blind: {b or 'not stated'}"]


def self_test() -> int:
    bad = []
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp) / "task"
        (t / "qc").mkdir(parents=True)
        (t / "paste").mkdir()
        old, new = b'[{"title": "old"}]\n', b'[{"title": "new"}]\n'
        (t / "9_rubrics.json").write_bytes(new)
        (t / "paste" / "UPLOAD_rubrics.json").write_bytes(new + b"\n")
        sha_old, sha_new = hashlib.sha256(old).hexdigest(), hashlib.sha256(new).hexdigest()
        clock = [time.time() - 1000]

        def put(name: str, body: str) -> None:
            p = t / "qc" / name
            p.write_text(body, encoding="utf-8")
            clock[0] += 10
            os.utime(p, (clock[0], clock[0]))

        def run(cmd: str = "rubric", **kw) -> list[str]:
            return check(t, cmd, **kw)[1]

        put("dryrun_rubric_v1_01.md", f"Rubric sha256 `{sha_old}`\nBlind: yes\nFINAL VERDICT: FAIL\n")
        put("dryrun_rubric_v1_01_followup.md", f"Reviewed sha `{sha_old[:8]}...`\nnot blind\nFINAL VERDICT: FAIL\n")
        put("dryrun_rubric_v1_02.md", f"| Rubric | `{sha_new[:8]}\u2026{sha_new[-4:]}` |\nFresh blind reviewer\n"
                                      "FINAL VERDICT: PASS\nScore: 5/5\n")
        why = run()
        if not any("MISSING follow-up dryrun_rubric_v1_02_followup.md" in w for w in why):
            bad.append(f"a confirm run without its follow-up (task 011) should FAIL: {why}")
        put("dryrun_rubric_v1_02_followup.md", f"rubric sha {sha_new[:12]}\nBlind: no, saw (a)\nFINAL VERDICT: PASS\n")
        why = run()
        if why != [f"MISSING verifier dry run on {sha_new[:8]} (dryrun_verifier_<tag>.md)"]:
            bad.append(f"rubric with no verifier report should FAIL on that alone: {why}")
        put("dryrun_verifier_v1_02.md", f"Criteria sha256 {sha_new}\nGrader splits: 2\n")
        if not any("2 grader split(s)" in w for w in run()):
            bad.append("a verifier split should FAIL")
        put("dryrun_verifier_v1_02.md", f"Criteria sha256 {sha_new}\nGrader splits: 0\n")
        lines, why = check(t, "rubric")
        if why:
            bad.append(f"both reports PASS on the current sha, verifier 0 splits, staged copy +LF: should PASS: {why}")
        if not any("same content" in line for line in lines):
            bad.append("a staged copy with one added newline should be the same content")

        (t / "paste" / "UPLOAD_rubrics.json").write_bytes(old)
        if not any("differs" in w for w in run()):
            bad.append("a staged copy on other bytes should FAIL")
        (t / "paste" / "UPLOAD_rubrics.json").write_bytes(new)
        put("dryrun_rubric_v1_03.md", f"Rubric sha256 {sha_new}\nBlind: yes\nFINAL VERDICT: FAIL\n")
        why = run()
        if "dryrun_rubric_v1_03.md verdict FAIL" not in why or \
                not any("MISSING follow-up dryrun_rubric_v1_03" in w for w in why):
            bad.append(f"the newest dry run on the bytes gates, and a FAIL there blocks: {why}")
        (t / "qc" / "dryrun_rubric_v1_03.md").unlink()
        put("dryrun_rubric_v1_00.md", f"Rubric sha256 {sha_new}\nBlind: yes\nFINAL VERDICT: FAIL\n")
        os.utime(t / "qc" / "dryrun_rubric_v1_00.md", (clock[0] - 500, clock[0] - 500))
        if not any("reports disagree" in w for w in run()):
            bad.append("an older FAIL on the same bytes should FAIL as a disagreement to escalate")
        put("dryrun_rubric_v1_00.md", f"Rubric sha256 {sha_new}\nBlind: yes\nFINAL VERDICT: FAIL\n"
                                      "Void: the reviewer read the wrong OE file (user, 2026-10-27)\n")
        os.utime(t / "qc" / "dryrun_rubric_v1_00.md", (clock[0] - 500, clock[0] - 500))
        if run():
            bad.append(f"a report with a Void: line should not count as a disagreement: {run()}")
        (t / "qc" / "dryrun_rubric_v1_00.md").unlink()

        (t / "9_rubrics.json").write_bytes(new.replace(b"new", b"newer"))
        (t / "paste" / "UPLOAD_rubrics.json").write_bytes(new.replace(b"new", b"newer"))
        why = run()
        if not any("no dry run states the current sha" in w and "STALE" in w for w in why):
            bad.append(f"one byte changed should void both reports: {why}")
        (t / "9_rubrics.json").write_bytes(new)

        p = b"hey can you check the july pieces\n"
        (t / "6_prompt.txt").write_bytes(p)
        (t / "paste" / "UPLOAD_prompt.txt").write_bytes(p.rstrip(b"\n"))
        sp = hashlib.sha256(p).hexdigest()
        put("dryrun_prompt_v1_P1.md", f"prompt sha256 {sp}\nFINAL VERDICT: FAIL\n")
        put("dryrun_prompt_v1_main.md", f"prompt sha256 {sp}\nFINAL VERDICT: FAIL\n")
        put("dryrun_prompt_v1.md", f"Prompt sha256 {sp}\nBlind: yes\n### FINAL VERDICT: NON-FAIL\n")
        put("dryrun_prompt_v1_followup.md", f"Prompt sha256 {sp}\nFINAL VERDICT: **PASS**\n")
        why = run("prompt")
        if why != ["dryrun_prompt_v1_followup.md does not say whether it was blind"]:
            bad.append(f"prompt: pass files ignored, NON-FAIL accepted, a missing blind line FAILs: {why}")
        put("dryrun_prompt_v1_followup.md", f"Prompt sha256 {sp}\nBlind: no\nFINAL VERDICT: **PASS**\n")
        if run("prompt"):
            bad.append(f"prompt with both reports passing should PASS: {run('prompt')}")

        o = b"OE 1\n"
        (t / "8_oracle_events.txt").write_bytes(o)
        (t / "paste" / "UPLOAD_oe.txt").write_bytes(o)
        so = hashlib.sha256(o).hexdigest()
        put("dryrun_oe_v1.md", f"Oracle Events sha256 {so}\nBlind: yes\nFINAL VERDICT (prediction): NON-FAIL\n")
        put("dryrun_oe_v1_followup.md", f"Oracle Events sha256 {so}\nBlind: no\nFINAL VERDICT: PASS\n")
        if not any("NON-FAIL is not a pass here" in w for w in run("oe")):
            bad.append("an /oe NON-FAIL should not pass the gate")
        if not any("no default artifact" in w for w in run("hardness")):
            bad.append("hardness without --file should FAIL with a usage reason")
        if not any("MISSING dry run" in w for w in run("injection", file="6_prompt.txt", no_upload=True)):
            bad.append("no injection dry run should be MISSING")
        s = b"BEGIN; COMMIT;\n"
        (t / "5_seed.sql").write_bytes(s)
        ss = hashlib.sha256(s).hexdigest()
        put("dryrun_injection_v1.md", f"Reviewed sha256: {sha_old}\nThe seed is now {ss}\nFINAL VERDICT: PASS\n")
        put("dryrun_injection_v2.md", f"Seed sha256 {sha_old}\nNothing here covers the seed's new sha {ss[:8]}...\n")
        why = run("injection", no_upload=True)
        if not any("no dry run states the current sha" in w for w in why):
            bad.append(f"a Reviewed sha256 line wins, and a line denying the current sha does not state it: {why}")

        d = Path(tmp) / "delta"
        (d / "qc" / "v6_01_inputs").mkdir(parents=True)
        (d / "paste").mkdir()

        def crit(t: str, w: int = 3) -> dict:
            return {"title": f"The Agent {t}.", "category": "Outcome", "weight": w, "justification": "j",
                    "evidence": "e"}

        def dump(rows: list) -> bytes:
            return (json.dumps(rows, indent=2) + "\n").encode()

        def dput(name: str, body: str) -> None:
            p = d / "qc" / name
            p.write_text(body, encoding="utf-8")
            clock[0] += 10
            os.utime(p, (clock[0], clock[0]))

        A, B, C = crit("posts the summary"), crit("closes ENG-1"), crit("reassigns ENG-2")
        B2, N = crit("closes ENG-1 as Done"), crit("names ENG-3", 1)
        full_in = dump([A, B, C])
        (d / "qc" / "v6_01_inputs" / "9_rubrics.json").write_bytes(full_in)
        sf = hashlib.sha256(full_in).hexdigest()
        full = (f"Reviewed sha256: {sf}\nMode: FULL\nInput file: `qc/v6_01_inputs/9_rubrics.json`\nBlind: yes\n"
                "Flagged rows: R2\nFINAL VERDICT: FAIL\n")
        full_fu = f"Reviewed sha256: {sf}\nBlind: yes, one fresh agent\nFlagged rows: R2\nFINAL VERDICT: FAIL\n"
        dput("dryrun_rubric_v6_01.md", full)
        dput("dryrun_rubric_v6_01_followup.md", full_fu)

        def current(rows: list, locked: str, base: str = "`qc/dryrun_rubric_v6_01.md`") -> list[str]:
            data = dump(rows)
            (d / "9_rubrics.json").write_bytes(data)
            (d / "paste" / "UPLOAD_rubrics.json").write_bytes(data)
            sc = hashlib.sha256(data).hexdigest()
            dput("dryrun_rubric_v6_02.md", f"Reviewed sha256: {sc}\nMode: DELTA\nBase FULL report: {base}\n"
                                           f"Locked rows: {locked}\nBlind: yes\nFINAL VERDICT: PASS\n")
            dput("dryrun_rubric_v6_02_followup.md", f"Reviewed sha256: {sc}\nBlind: yes\nFINAL VERDICT: PASS\n")
            dput("dryrun_verifier_v6_02.md", f"Reviewed sha256: {sc}\nGrader splits: 0\n")
            return check(d, "rubric")[1]

        why = current([A, B2, C], "R1, R3")
        if why:
            bad.append(f"DELTA: R2 fixed, R1 and R3 locked and unchanged, base FAIL only on R2: should PASS: {why}")
        why = current([A, N, B2, C], "R1, R4 (C moved down one)")
        if why:
            bad.append(f"DELTA: a locked row that only moved is matched by its hash and should PASS: {why}")
        why = current([A, B2, C], "R1-R3")
        if not any("locked R2 matches no row of the base input" in w for w in why):
            bad.append(f"DELTA: an edited row listed as locked should FAIL: {why}")
        dput("dryrun_rubric_v6_01_followup.md", full_fu.replace("Flagged rows: R2", "Flagged rows: R2, R3"))
        why = current([A, B2, C], "R1, R3")
        if not any("locked R3 is base R3" in w for w in why):
            bad.append(f"DELTA: locking a row the base follow-up flagged should FAIL: {why}")
        dput("dryrun_rubric_v6_01_followup.md", full_fu)
        dput("dryrun_rubric_v6_01.md", full.replace("Flagged rows: R2\n", ""))
        why = current([A, B2, C], "R1, R3")
        if not any("no 'Flagged rows:' line" in w for w in why):
            bad.append(f"DELTA: a FAIL base report that names no flagged rows should FAIL: {why}")
        dput("dryrun_rubric_v6_01.md", full.replace("Input file: `qc/v6_01_inputs/9_rubrics.json`\n", ""))
        why = current([A, B2, C], "R1, R3")
        if why:
            bad.append(f"DELTA: with no Input file line the base input is found by the sha it states: {why}")
        dput("dryrun_rubric_v6_01.md", full)
        (d / "qc" / "dryrun_rubric_v6_01_followup.md").unlink()
        why = current([A, B2, C], "R1, R3")
        if not any("local Run 1 is incomplete" in w for w in why):
            bad.append(f"DELTA: a base FULL report without its follow-up should FAIL: {why}")
        dput("dryrun_rubric_v6_01_followup.md", full_fu)
        why = current([A, B2, C], "R1, R3", base="`qc/dryrun_rubric_v6_00.md`")
        if not any("not found" in w for w in why):
            bad.append(f"DELTA: a missing base report should FAIL: {why}")
        why = current([A, B2, C], "R1, R3", base="`qc/dryrun_rubric_v6_02.md`")
        if not any("says Mode: DELTA; a DELTA rests on the FULL report" in w for w in why):
            bad.append(f"DELTA: a DELTA base should FAIL: {why}")
        dput("dryrun_rubric_v6_02.md", (d / "qc" / "dryrun_rubric_v6_02.md").read_text().replace(
            "Locked rows: R1, R3\n", "").replace("`qc/dryrun_rubric_v6_02.md`", "`qc/dryrun_rubric_v6_01.md`"))
        if not any("no 'Locked rows:' line" in w for w in check(d, "rubric")[1]):
            bad.append("DELTA: a DELTA report without a Locked rows line should FAIL")

        ev = d / "evidence" / "evals" / "rubric"
        ev.mkdir(parents=True)
        (ev / "sent_r1.json").write_bytes(full_in)
        (ev / "run1.md").write_text(f"## Fix List\n\n| Row | What | Fix | Mark |\n|---|---|---|---|\n"
                                    f"| R2 | broad | narrow it | checked |\n\n## Phase 1\n\n"
                                    f"### FINAL VERDICT: FAIL\nReviewed JSON SHA-256: {sf}\n", encoding="utf-8")
        why = current([A, B2, C], "R1, R3", base="`evidence/evals/rubric/run1.md` (platform run 1)")
        if why:
            bad.append(f"DELTA: a platform base report needs no local follow-up and its Fix List names the "
                       f"flagged rows: should PASS: {why}")
        why = current([A, B2, C], "R1-R3", base="`evidence/evals/rubric/run1.md` (platform run 1)")
        if not any("locked R2 matches no row of the base input" in w for w in why):
            bad.append(f"DELTA: on a platform base, an edited row listed as locked should FAIL: {why}")
        (ev / "run1.md").write_text((ev / "run1.md").read_text().replace("| R2 | broad", "| R3 | broad"),
                                    encoding="utf-8")
        why = current([A, B2, C], "R1, R3", base="`evidence/evals/rubric/run1.md` (platform run 1)")
        if not any("locked R3 is base R3" in w for w in why):
            bad.append(f"DELTA: locking a row the platform's Fix List names should FAIL: {why}")

        ledger = REPO / "docs/evals_v2/received_2026-10-11/pkg/tools/hg_rubric_ledger.py"
        if ledger.is_file():
            import importlib.util
            spec = importlib.util.spec_from_file_location("hg_rubric_ledger", ledger)
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            odd = [crit("posts  the summary "), {"annotations": {"title": "The Agent x.", "rubric_category": "OUTCOME",
                                                                  "justification": "j", "evidence": "e"}, "weight": 5}]
            if any(row_hash(r) != mod.row_hash(r) for r in [A, B, N] + odd):
                bad.append("row_hash differs from hg_rubric_ledger.row_hash, so a locked row may not be the platform's")
    print("\n".join(lines))
    print()
    for b in bad:
        print(f"SELF-TEST FAIL  {b}")
    if bad:
        return 1
    print("SELF-TEST PASS  a confirm run without its follow-up FAILs (task 011); a missing verifier, a grader split "
          "or a staged copy on other bytes FAILs; +LF and -LF variants are the same content; one changed byte "
          "voids both reports; an older FAIL on the same bytes is a disagreement to escalate, unless a Void: line "
          "records the user's ruling; prompt pass files "
          "are ignored; NON-FAIL passes /prompt but not /oe; a missing blind line FAILs. DELTA: unchanged locked rows "
          "PASS, also when moved and when the base input is found by its sha; an edited or flagged locked row, a base "
          "FAIL with no Flagged rows line, a base without its follow-up, a missing or DELTA base, and no Locked rows "
          "line FAIL; row_hash equals the platform ledger's.")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder", nargs="?", default="task", help="the task or review folder (default task/)")
    ap.add_argument("--cmd", choices=sorted(ARTIFACT), help="the paid portal command about to be handed over")
    ap.add_argument("--file", metavar="PATH", help="the artifact, relative to the folder")
    ap.add_argument("--upload", metavar="PATH", help="the staged paste copy, relative to the folder")
    ap.add_argument("--no-upload", action="store_true", help="skip the staged-copy check (a file attachment)")
    ap.add_argument("--reports", metavar="DIR", default="qc", help="the local reports directory (default qc/)")
    ap.add_argument("--self-test", action="store_true", help="run against built-in fixtures")
    args = ap.parse_args()
    if args.self_test:
        return self_test()
    if not args.cmd:
        ap.error("--cmd is required")
    if not (args.file or ARTIFACT[args.cmd]):
        ap.error(f"--cmd {args.cmd} has no default artifact: pass --file")
    folder = Path(args.folder)
    if not folder.is_dir():
        folder = REPO / args.folder
    if not folder.is_dir():
        print(f"local_gate_check: no such folder: {args.folder}", file=sys.stderr)
        return 2
    lines, why = check(folder.resolve(), args.cmd, args.file, args.upload, args.no_upload, args.reports)
    print("\n".join(lines))
    print()
    if why:
        print(f"LOCAL GATE: FAIL  /{args.cmd}: " + "; ".join(why))
        return 1
    print(f"LOCAL GATE: PASS  /{args.cmd}: the dry run and its follow-up both pass on the current bytes"
          + (", and the verifier dry run shows no split" if args.cmd == "rubric" else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
