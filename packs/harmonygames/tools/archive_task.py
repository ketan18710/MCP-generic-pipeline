#!/usr/bin/env python3
"""archive_task: copy the finished task/ to an archive folder named by its platform id (AGENTS.md step 0).

    python3 tools/archive_task.py --slug october-art-sprint-plan            copy, verify, print the folder
    python3 tools/archive_task.py --slug october-art-sprint-plan --commit   and commit only that folder
    python3 tools/archive_task.py --name task013_claire_design-pm_x         a fixed name (tasks before the id scheme)
    python3 tools/archive_task.py --self-test

The folder is `Archive/<id>_<persona>_<function>_<slug>/`. `<id>` is the full platform taskId from
`task/1_assignment.md` ("taskId: <24 hex>"), or the attempt id when no taskId was given; never a prefix, because
these ids begin with a timestamp (task 012's and task 013's share their first seven characters). `<persona>` is the
persona's first name and `<function>` the business function, both from the assignment table. With no id the tool
stops: record it in the assignment first.

`task/` and `review/` are local folders, ignored by git; the archive is the only committed record of a task.
When the folder already exists and matches `task/` file for file, nothing is copied; when it differs, the copy goes
to `<folder>_<YYYY-MM-DD>` and is verified there (step 0, item 1). Nothing in `task/` is moved or deleted: step 0
item 2 empties it after this check. `--commit` runs `git add` and `git commit` on the archive folder only, leaving
anything else staged untouched. Files over `--max-mb` (default 20) are left out and listed with their size and sha256
in `ARCHIVE_EXCLUDED.tsv`, so raw query dumps don't go into git.
"""
import argparse
import datetime as dt
import filecmp
import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def die(msg, code=2):
    print(f"archive_task: {msg}", file=sys.stderr)
    raise SystemExit(code)


def slugify(s):
    s = re.sub(r"[^a-z0-9]+", "-", (s or "").lower()).strip("-")
    return s


def cell(text, row):
    m = re.search(r"^\|\s*" + re.escape(row) + r"[^|]*\|\s*([^|]+?)\s*\|", text, re.M | re.I)
    return re.sub(r"[*`]", "", m.group(1)).strip() if m else ""


def ids(text):
    """(taskId, attempt id) from the assignment, each a 24-hex string or None."""
    def find(label):
        m = re.search(label + r"\s*:\s*`?([0-9a-f]{24})\b", text, re.I)
        return m.group(1).lower() if m else None
    return find(r"taskId"), find(r"attempt id")


def folder_name(assignment_text, slug):
    task_id, attempt = ids(assignment_text)
    pid = task_id or attempt
    if not pid:
        die("no taskId or attempt id (24 hex characters) in task/1_assignment.md; record it there first")
    persona = slugify(cell(assignment_text, "Persona").split("(")[0].split()[0] if cell(assignment_text, "Persona") else "")
    function = slugify(cell(assignment_text, "Business function").split("(")[0])
    if not persona or not function:
        die("the assignment table has no Persona or Business function value")
    slug = slugify(slug)
    if not slug:
        die("give --slug: a few words for the task's topic")
    return f"{pid}_{persona}_{function}_{slug}"


def files(root):
    out = set()
    for d, _, fs in os.walk(root):
        for f in fs:
            if f != ".DS_Store":
                out.add(os.path.relpath(os.path.join(d, f), root))
    return out


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


EXCLUDED = "ARCHIVE_EXCLUDED.tsv"


def oversized(root, max_bytes):
    if not max_bytes:
        return set()
    return {x for x in files(root) if os.path.getsize(os.path.join(root, x)) > max_bytes}


def differences(a, b, skip=frozenset()):
    fa, fb = files(a) - set(skip), files(b) - {EXCLUDED}
    out = [f"only in {os.path.basename(a)}: {x}" for x in sorted(fa - fb)]
    out += [f"only in the archive: {x}" for x in sorted(fb - fa)]
    out += [f"differs: {x}" for x in sorted(fa & fb)
            if not filecmp.cmp(os.path.join(a, x), os.path.join(b, x), shallow=False)]
    return out


def archive(task, archive_root, name, today=None, max_bytes=None):
    """The archive folder holding an exact copy of task/, and whether it was created now.

    Files larger than max_bytes are not copied; each is listed in ARCHIVE_EXCLUDED.tsv (path, bytes, sha256)."""
    if not os.path.isdir(task) or not files(task):
        die(f"{task} is empty: nothing to archive")
    skip = oversized(task, max_bytes)
    dest = os.path.join(archive_root, name)
    if os.path.isdir(dest):
        diff = differences(task, dest, skip)
        if not diff:
            return dest, False
        print(f"{os.path.relpath(dest, ROOT)} exists and differs from task/ ({len(diff)} lines, first: {diff[0]}); "
              "archiving the current task/ beside it")
        dest = f"{dest}_{today or dt.date.today().isoformat()}"
        if os.path.exists(dest):
            die(f"{dest} exists too; resolve by hand")

    def ignore(d, names):
        rel = os.path.relpath(d, task)
        return {n for n in names if n == ".DS_Store" or os.path.normpath(os.path.join(rel, n)) in skip}

    shutil.copytree(task, dest, symlinks=True, ignore=ignore)
    if skip:
        with open(os.path.join(dest, EXCLUDED), "w", encoding="utf-8") as f:
            f.write(f"# files over {max_bytes} bytes left out of the archive (they stay in task/ until it is emptied)\n")
            f.write("path\tbytes\tsha256\n")
            for x in sorted(skip):
                p = os.path.join(task, x)
                f.write(f"{x}\t{os.path.getsize(p)}\t{sha(p)}\n")
    kept = sorted(files(task) - skip)
    bad = [x for x in kept if sha(os.path.join(task, x)) != sha(os.path.join(dest, x))]
    bad += differences(task, dest, skip)
    if bad:
        die(f"the copy in {dest} does not match task/: {bad[:3]}")
    return dest, True


def commit(dest, repo):
    rel = os.path.relpath(dest, repo)
    subprocess.run(["git", "add", "--", rel], cwd=repo, check=True)
    msg = f"Archive {os.path.basename(dest)}"
    r = subprocess.run(["git", "commit", "-q", "-m", msg, "--", rel], cwd=repo, capture_output=True, text=True)
    if r.returncode:
        die(f"git commit failed: {(r.stderr or r.stdout).strip()[:300]}")
    return subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=repo, capture_output=True,
                          text=True).stdout.strip()


def self_test():
    ok = True

    def check(label, cond):
        nonlocal ok
        ok &= bool(cond)
        print(("ok    " if cond else "FAIL  ") + label)

    with tempfile.TemporaryDirectory(prefix="at_") as d:
        repo = os.path.join(d, "repo")
        task, arch = os.path.join(repo, "task"), os.path.join(repo, "Archive")
        os.makedirs(os.path.join(task, "evidence"))
        os.makedirs(arch)
        subprocess.run(["git", "init", "-q", repo], check=True)
        subprocess.run(["git", "-C", repo, "config", "user.email", "t@t"], check=True)
        subprocess.run(["git", "-C", repo, "config", "user.name", "t"], check=True)
        open(os.path.join(repo, ".gitignore"), "w").write("task/\n")
        open(os.path.join(repo, "other.txt"), "w").write("staged elsewhere\n")
        subprocess.run(["git", "-C", repo, "add", ".gitignore", "other.txt"], check=True)
        a = ("- attempt id: `6adfee3a4223e83b0394413c`\n- taskId: not given\n\n| Axis | Value |\n|---|---|\n"
             "| Business function | Design | x |\n| Persona | Claire Morgan (`claire@x`) | y |\n")
        open(os.path.join(task, "1_assignment.md"), "w").write(a)
        open(os.path.join(task, "evidence", "run.json"), "w").write("[1]")
        name = folder_name(a, "October Art Sprint!")
        check("attempt id used when no taskId: " + name, name == "6adfee3a4223e83b0394413c_claire_design_october-art-sprint")
        withid = a.replace("taskId: not given", "taskId: 5f00aa11bb22cc33dd44ee55")
        check("taskId wins over the attempt id", folder_name(withid, "x").startswith("5f00aa11bb22cc33dd44ee55_"))
        try:
            folder_name("| Persona | Claire |\n| Business function | Design |\n", "x")
            check("no id refuses", False)
        except SystemExit:
            check("no id refuses", True)
        dest, made = archive(task, arch, name)
        check("copied and verified", made and not differences(task, dest))
        sha_ = commit(dest, repo)
        listed = subprocess.run(["git", "-C", repo, "show", "--name-only", "--format=", "HEAD"], capture_output=True,
                                text=True).stdout.split()
        check("commit holds only the archive folder", sha_ and all(x.startswith("Archive/") for x in listed) and listed)
        staged = subprocess.run(["git", "-C", repo, "diff", "--cached", "--name-only"], capture_output=True,
                                text=True).stdout.split()
        check("other staged files left staged", "other.txt" in staged)
        again, made2 = archive(task, arch, name)
        check("an identical archive is not copied again", again == dest and not made2)
        open(os.path.join(task, "evidence", "run.json"), "w").write("[2]")
        dated, made3 = archive(task, arch, name, today="2026-11-01")
        check("a changed task/ goes to a dated folder", made3 and dated.endswith("_2026-11-01"))
        open(os.path.join(task, "evidence", "dump.txt"), "w").write("x" * 2000)
        capped, made4 = archive(task, arch, "capped", max_bytes=1000)
        listed = open(os.path.join(capped, EXCLUDED)).read()
        check("an oversized file is left out and listed",
              made4 and not os.path.exists(os.path.join(capped, "evidence", "dump.txt"))
              and "evidence/dump.txt\t2000\t" in listed
              and os.path.exists(os.path.join(capped, "evidence", "run.json")))
        again4, made5 = archive(task, arch, "capped", max_bytes=1000)
        check("a capped archive matches task/ on re-run", again4 == capped and not made5)
    print("self-test: " + ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--task", default=os.path.join(ROOT, "task"))
    ap.add_argument("--slug", help="a few words for the task's topic")
    ap.add_argument("--name", help="a fixed folder name instead of the id-based one (tasks before the id scheme)")
    ap.add_argument("--commit", action="store_true", help="git add and commit the archive folder only")
    ap.add_argument("--max-mb", type=float, default=20,
                    help="leave files larger than this out of the archive and list them in ARCHIVE_EXCLUDED.tsv "
                         "(default 20; 0 copies everything)")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    if a.self_test:
        return self_test()
    task = os.path.abspath(a.task)
    if a.name:
        name = a.name
    else:
        assignment = os.path.join(task, "1_assignment.md")
        if not os.path.isfile(assignment):
            die(f"no {assignment}")
        name = folder_name(open(assignment, encoding="utf-8").read(), a.slug)
    dest, made = archive(task, os.path.join(ROOT, "Archive"), name, max_bytes=int(a.max_mb * 1024 * 1024) or None)
    rel = os.path.relpath(dest, ROOT)
    print(f"{'archived to' if made else 'already archived, identical:'} {rel} ({len(files(dest))} files, verified)")
    if os.path.exists(os.path.join(dest, EXCLUDED)):
        n = sum(1 for line in open(os.path.join(dest, EXCLUDED)) if not line.startswith(("#", "path\t")))
        print(f"left out {n} file(s) over {a.max_mb:g} MB; listed in {rel}/{EXCLUDED}")
    if a.commit:
        print(f"committed {commit(dest, ROOT)}: {rel} only")
    print(f"next: diff -rq task {rel}; only files left out may differ; then empty task/ (AGENTS.md step 0)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
