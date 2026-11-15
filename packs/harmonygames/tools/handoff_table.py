"""handoff_table: every SQL or portal hand-off as a numbered markdown table of clickable links (OC-90)

    python3 tools/handoff_table.py <a.sql> [<b.sql> ...] [--readme README.md] [--no-run]
    python3 tools/handoff_table.py <paste_file>=<result_file> [...] [--readme README.md] [--no-ql]
    python3 tools/handoff_table.py --self-test

For the given files it:
1. runs the paste rules first (`tools/ql_check.py`, with `--run` unless `--no-run`) on `.sql` query files
   (pass `--no-ql` when handing over a seed DDL script or portal paste). On any ERROR it prints
   ql_check's output and no table, and exits 1;
2. creates an empty result file (`<name>.result.json` by default for `.sql`, `<name>.result.md` for other files,
   or the explicit `<result_file>` when given as `<paste_file>=<result_file>`). If a result file already holds
   bytes, that is an ERROR: a saved result is never overwritten;
3. prints the pass line once, then the numbered table in execution order, with these columns:
   - `#`;
   - `SQL file` (or `File to paste`), as a clickable link to its absolute path (spaces as %20);
   - `Result file to paste into`, as a clickable link to the pre-created empty result file;
   - `sha256` (8 characters);
   - `bytes`;
   - `What it answers`: the last cell of the README table row naming the file, or the text after the file name on
     a plain line; blank if no line names it.
4. prints one line under the table linking the README that holds the kill conditions. The default README is the
   one beside the first file. A missing README is an ERROR, because kill conditions come before the result exists.

Paste the output into chat as it is; inline SQL or long prompts go in chat only if the user asks for them. Stdlib only.

Portal evals add `--freeze <cmd>` (`--task <folder>`, default `task/`; AGENTS.md section 5): the whole hand-off is one
run in `tools/versions.py`. The artifact is the file whose bytes equal the command's working file (else the first);
the other files (the chat message, a follow-up) are frozen with it. The run number is the artifact's result file name
(`run<N>.md`), else the next after the ledger and the reports saved under `evidence/evals/<cmd>/`. A hand-off that
cannot freeze (a run still open, a locked artifact with other bytes) is blocked before any result file is created.

Local dump (docs/v3/LOCAL_DUMP.md): with `--local auto` (the default), when a universe dump is loaded for the task's
universe date (`tools/localdb.py status`; the date comes from `$HG_UNIVERSE_DATE` or `task/1_assignment.md`), the
`.sql` queries run against it after the paste rules pass: each result file is filled locally, `cap_check.py` runs on
it, and the table says so; no operator paste is needed. `--local off` always hands off to the operator; `--local
YYYY-MM-DD` names the date.
"""
import argparse
import hashlib
import os
import re
import subprocess
import sys
import tempfile
from urllib.parse import quote

QL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ql_check.py")
CAP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cap_check.py")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UNIVERSE_DATES = {"2025-10-01": r"2025-10-01|Oct(?:ober)? 1,? 2025", "2026-02-14": r"2026-02-14|Feb(?:ruary)? 14,? 2026"}


def universe_date(assignment=None):
    """The task's universe date: $HG_UNIVERSE_DATE, else the first universe date task/1_assignment.md names."""
    if os.environ.get("HG_UNIVERSE_DATE"):
        return os.environ["HG_UNIVERSE_DATE"]
    path = assignment or os.path.join(ROOT, "task", "1_assignment.md")
    if not os.path.isfile(path):
        return None
    text = open(path, encoding="utf-8").read()
    row = re.search(r"^\|\s*Universe date\s*\|([^|]*)\|", text, re.M | re.I)
    if row:
        text = row.group(1)
    hits = [(m.start(), d) for d, pat in UNIVERSE_DATES.items() for m in [re.search(pat, text)] if m]
    return min(hits)[1] if hits else None


def local_date(mode, task=None):
    """The universe date to run locally for, or None for the operator hand-off."""
    if mode == "off":
        return None
    date = universe_date(os.path.join(task, "1_assignment.md") if task else None) if mode == "auto" else mode
    if not date:
        return None
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import localdb
    return date if localdb.available(date) else None


def link(path):
    p = os.path.abspath(path)
    return f"[{os.path.basename(p)}]({quote(p)})"


def result_path(src):
    if "=" in src:
        return src.split("=", 1)[1]
    ext = ".result.json" if src.endswith(".sql") else ".result.md"
    return os.path.splitext(src)[0] + ext


def split_arg(arg):
    if "=" in arg:
        s, r = arg.split("=", 1)
        return s, r
    return arg, result_path(arg)


def cells_of(line):
    return [c.strip() for c in re.split(r"(?<!\\)\|", line.strip().strip("|"))]


def purpose(name, readme_lines):
    header = []
    for i, line in enumerate(readme_lines):
        nxt = readme_lines[i + 1] if i + 1 < len(readme_lines) else ""
        if line.lstrip().startswith("|") and re.match(r"^\s*\|?\s*:?-{3,}", nxt):
            header = cells_of(line)
        if name not in line:
            continue
        if line.lstrip().startswith("|"):
            cells = cells_of(line)
            col = next((k for k, h in enumerate(header) if re.search(r"answer|purpose|what|question|checks|asks", h, re.I)), None)
            text = (cells[col] if col is not None and col < len(cells)
                    else next((c for c in reversed(cells) if c and name not in c), ""))
        else:
            text = line.split(name, 1)[1].lstrip("`*:—–- ").strip()
        text = re.sub(r"(?<!\\)\|", r"\\|", re.sub(r"\s+", " ", text))
        return text if len(text) <= 160 else text[:157].rstrip() + "..."
    return ""


def build(items, readme=None, run=True, ql=QL, no_ql=False, local=None):
    """(exit code, text to print). `local` is a universe date with a loaded dump, or None."""
    pairs = [split_arg(x) for x in items]
    srcs = [s for s, _ in pairs]
    only_sql = all(s.endswith(".sql") and "=" not in x for s, x in zip(srcs, items))
    if not no_ql and any(not s.endswith(".sql") for s in srcs) and all("=" not in x for x in items):
        errs = [f"ERROR {s}: not a .sql file" for s in srcs if not s.endswith(".sql")]
    else:
        errs = []
    errs += [f"ERROR {s}: not found" for s in srcs if not os.path.isfile(s)]
    if errs:
        return 1, "\n".join(errs)
    sql_to_check = [s for s in srcs if s.endswith(".sql")] if not no_ql else []
    if sql_to_check:
        cmd = [sys.executable, ql, *sql_to_check] + (["--run"] if run else [])
        p = subprocess.run(cmd, capture_output=True, text=True)
        if p.returncode != 0:
            return 1, (p.stdout + p.stderr).rstrip() + "\nHAND-OFF BLOCKED: the paste rules failed; no table"
    readme = readme or os.path.join(os.path.dirname(os.path.abspath(srcs[0])), "README.md")
    if not os.path.isfile(readme):
        return 1, f"ERROR {readme}: no README; write the kill conditions before the hand-off"
    with open(readme, encoding="utf-8") as f:
        lines = f.read().splitlines()
    rows = []
    local = local if local and only_sql else None
    if local:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import localdb
    for i, (s, res) in enumerate(pairs, 1):
        if os.path.exists(res) and os.path.getsize(res) > 0:
            errs.append(f"ERROR {res}: holds {os.path.getsize(res)} bytes already; never overwrite a saved result")
            continue
        os.makedirs(os.path.dirname(os.path.abspath(res)), exist_ok=True)
        open(res, "a").close()
        data = open(s, "rb").read()
        if local:
            try:
                got = localdb.run_sql(data.decode("utf-8"), local)
            except Exception as e:
                errs.append(f"ERROR {s}: the local run failed: {e}")
                continue
            localdb.write_result(got, res, force=True)
            cap = subprocess.run([sys.executable, CAP, s, res], capture_output=True, text=True)
            flags = sorted(set(re.findall(r"\b(CUT|SHORT|TEXT)\b", cap.stdout)))
            rows.append(f"| {i} | {link(s)} | {link(res)} | {hashlib.sha256(data).hexdigest()[:8]} | {len(data):,} "
                        f"| {len(got)} | {', '.join(flags) or 'OK'} | {purpose(os.path.basename(s), lines)} |")
            continue
        rows.append(f"| {i} | {link(s)} | {link(res)} | {hashlib.sha256(data).hexdigest()[:8]} | {len(data):,} "
                    f"| {purpose(os.path.basename(s), lines)} |")
    if errs:
        return 1, "\n".join(errs)
    if local:
        info = localdb.config()["dbs"][local]
        head = (f"Ran locally: {len(pairs)} quer{'ies' if len(pairs) > 1 else 'y'} on {info['db']} ({info['state']}, from "
                f"{os.path.basename(info['dump'])}), after `ql_check.py{' --run' if run else ''}` passed. No operator "
                "paste is needed; the results are saved below. `cap_check` flags are per file.")
        table = ["| # | SQL file | Result file (filled locally) | sha256 | bytes | rows | cap_check | What it answers |",
                 "|---|---|---|---|---|---|---|---|", *rows]
        return 0, "\n".join([head, "", *table, "", f"Kill conditions: {link(readme)}, written before any result existed."])
    if sql_to_check:
        head = (f"Paste rules: `ql_check.py{' --run' if run else ''}` OK on {len(sql_to_check)} file{'s' * (len(sql_to_check) > 1)} "
                f"(bytes, ASCII, line length, no comments, one statement{'; local PGlite run' if run else ''}).")
    else:
        head = f"Hand-off ready: {len(pairs)} file{'s' * (len(pairs) > 1)}, empty result file{'s' * (len(pairs) > 1)} pre-created."
    col1 = "SQL file" if only_sql else "File to paste"
    table = [f"| # | {col1} | Result file to paste into | sha256 | bytes | What it answers |",
             "|---|---|---|---|---|---|", *rows]
    return 0, "\n".join([head, "", *table, "", f"Kill conditions: {link(readme)}, written before any result exists."])


def self_test():
    with tempfile.TemporaryDirectory(prefix="hand off ") as d:
        good, bad = os.path.join(d, "a_one.sql"), os.path.join(d, "b_bad.sql")
        open(good, "w").write("SELECT 'a_control' AS sec, 1 AS k, 1 AS v\n")
        open(bad, "w").write("SELECT 1 -- a comment\n")
        rc, out = build([good], run=False)
        assert rc == 1 and "no README" in out, out
        open(os.path.join(d, "README.md"), "w").write(
            "| # | File | sha | What |\n|---|---|---|---|\n| 1 | `a_one.sql` | x | the one-row control \\| expect 1 |\n")
        rc, out = build([good], run=False)
        assert rc == 0, out
        assert os.path.getsize(result_path(good)) == 0, "result file not created empty"
        assert "hand%20off" in out and " " not in out.split("](")[1].split(")")[0], out
        sha = hashlib.sha256(open(good, "rb").read()).hexdigest()[:8]
        row = [l for l in out.splitlines() if l.startswith("| 1 |")][0]
        assert f"| {sha} | 42 | the one-row control \\| expect 1 |" in row, row
        assert out.startswith("Paste rules: `ql_check.py` OK on 1 file ") and "Kill conditions: [README.md](" in out, out
        rc, out = build([good, bad], run=False)
        assert rc == 1 and "HAND-OFF BLOCKED" in out and "'--'" in out and "| # |" not in out, out
        open(result_path(good), "w").write("[]")
        rc, out = build([good], run=False)
        assert rc == 1 and "never overwrite" in out, out
        assert open(result_path(good)).read() == "[]"
        assert purpose("a_one.sql", ["- `a_one.sql`: per container, roots since 07-01"]) == "per container, roots since 07-01"
        assert purpose("zz.sql", ["| 1 | `a_one.sql` | x |"]) == ""
        assert purpose("a_one.sql", ["| # | File | What it answers | Check |", "|---|---|---|---|",
                                     "| 1 | `a_one.sql` | per DM, the newest page | OK, runs |"]) == "per DM, the newest page"
        # Also test non-SQL paste=result pairs (e.g. sandbox verifier or portal eval hand-offs)
        prompt_f = os.path.join(d, "sandbox_verify.txt")
        res_f = os.path.join(d, "out", "VERIFY_1TURN.md")
        open(prompt_f, "w").write("ONE-TURN PRE-EVAL VERIFICATION\n")
        rc, out = build([f"{prompt_f}={res_f}"], run=False, no_ql=True)
        assert rc == 0 and "| File to paste | Result file to paste into |" in out, out
        assert os.path.isfile(res_f) and os.path.getsize(res_f) == 0, "explicit result file not created empty"
        a = os.path.join(d, "1_assignment.md")
        open(a, "w").write("| Persona | Claire |\n| Universe date | Oct 1, 2025 07:00 UTC (QL I3) |\n")
        assert universe_date(a) == "2025-10-01", universe_date(a)
        open(a, "w").write("clock 2026-02-14 00:00 UTC; earlier tasks used 2025-10-01\n")
        assert universe_date(a) == "2026-02-14", universe_date(a)
        assert local_date("off") is None
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import versions
    with tempfile.TemporaryDirectory(prefix="freeze_") as task:
        os.makedirs(os.path.join(task, "paste"))
        prompt, up, chat = (os.path.join(task, p) for p in ("6_prompt.txt", "paste/UPLOAD_prompt.txt",
                                                             "paste/INPUT_prompt.txt"))
        open(prompt, "w").write("hey can you sort this\n")
        open(up, "w").write("hey can you sort this\n")
        open(chat, "w").write("review this prompt\n")
        art, extra, run = freeze_plan(task, "prompt", [f"{chat}={task}/r_echo.md", f"{up}={task}/run4.md"], versions)
        assert (art, extra, run) == (up, [chat], 4), (art, extra, run)
        asg = os.path.join(task, "1_assignment.md")
        open(asg, "w").write("| Universe date | | frozen at (2025-10-01 or 2026-02-14) |\nthe prompt's today is Feb 14, 2026\n")
        assert universe_date(asg) is None, "an empty Universe date cell is no date, whatever else the file says"
        open(asg, "w").write("| Universe date | Oct 1, 2025 | frozen at (2025-10-01 or 2026-02-14) |\n")
        assert universe_date(asg) == "2025-10-01", universe_date(asg)
    print("self-test OK")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("sql", nargs="*")
    ap.add_argument("--readme", help="the README holding the kill conditions (default: beside the first file)")
    ap.add_argument("--no-run", action="store_true", help="skip ql_check's local PGlite run")
    ap.add_argument("--no-ql", action="store_true", help="skip ql_check (for seed DDL or non-SQL portal hand-offs)")
    ap.add_argument("--local", default="auto", help="auto (default), off, or a universe date YYYY-MM-DD: run the .sql "
                                                    "queries on the loaded local dump instead of handing them off")
    ap.add_argument("--freeze", metavar="CMD", help="a portal eval hand-off (injection, prompt, oe, rubric, ...): "
                                                    "freeze every file in the table with tools/versions.py")
    ap.add_argument("--task", default=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "task"))
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        self_test()
        return 0
    if not a.sql:
        ap.print_usage()
        return 2
    if a.freeze:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import versions
        task = os.path.abspath(a.task)
        artifact, extra, run = freeze_plan(task, a.freeze, a.sql, versions)
        _, why = versions.freeze_problem(task, a.freeze, artifact, run, extra)
        if why:
            print(f"HAND-OFF BLOCKED: {why} (`python3 tools/versions.py status --task {versions.show(task)}`)")
            return 1
    rc, out = build(a.sql, a.readme, not a.no_run, no_ql=a.no_ql, local=None if a.freeze else local_date(a.local, a.task))
    print(out)
    if rc == 0 and a.freeze:
        n, s8, sent = versions.freeze(task, a.freeze, artifact, run, extra)
        also = f" with {', '.join(os.path.basename(p) for p in extra)}" if extra else ""
        print(f"FROZEN /{a.freeze} run {n} on {s8}{also}: {versions.show(sent)}. Nothing changes these files until the "
              f"result is saved (`versions.py result --cmd {a.freeze} --run {n} ...`).")
    return rc


def freeze_plan(task, cmd, args, versions):
    """(artifact, other pasted files, run number or None) for one portal hand-off. The artifact is the file whose bytes
    equal the command's working file (5_seed.sql, 6_prompt.txt, ...), else the first file; the run number comes from
    its result file's name (run<N>.md) when it has one."""
    pairs = [split_arg(x) for x in args]
    work = os.path.join(task, versions.WORKING.get(cmd, ""))
    wsha = versions.sha256(work) if cmd in versions.WORKING and os.path.isfile(work) else None
    pick = next((i for i, (src, _) in enumerate(pairs) if wsha and os.path.isfile(src) and versions.sha256(src) == wsha), 0)
    artifact, res = pairs[pick]
    m = re.fullmatch(r"run(\d+)\.md", os.path.basename(res or ""))
    return artifact, [src for i, (src, _) in enumerate(pairs) if i != pick], int(m.group(1)) if m else None


if __name__ == "__main__":
    sys.exit(main())
