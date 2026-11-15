"""split_bundle: split the eval sandbox's bundle files back into the files they hold.

    python3 tools/split_bundle.py bundles.zip task/sandbox/2026-11-07/        a zip of bundle files
    python3 tools/split_bundle.py BUNDLE_REPORTS.md BUNDLE_DATA.md task/sandbox/2026-11-07/
    python3 tools/split_bundle.py bundles.zip task/sandbox/2026-11-07/ --check-only
    python3 tools/split_bundle.py --self-test

The last argument is the output folder. Every other argument is a zip or a bundle .md file.

A bundle holds many files, each under its own header line, `# ===== FILE: <path> =====` for a
report or `## ===== FILE: data/<name>.csv =====` for a data file (any number of leading #). A file's
content runs to the next header. If that content is a fenced block (```csv, ```text or ```), the
file is what is inside the fence; a file whose text holds ``` comes in a longer fence (````csv),
closed by the same number of backticks. Otherwise it is the content itself, less the blank lines and the
`---` separator that end it.

The sandbox writes this format because it prints nothing in chat and allows file downloads but not
archives: it writes every answer and STOP as a file (a MANIFEST.md among them, listing each data file
with its row count), combines all of them into at most three bundle .md files, and the user downloads
the bundles and zips them (OC-28; AGENTS.md section 4).

Each input is first copied verbatim into <out>/_bundles/, with SHA256SUMS, because the bundle is
the evidence and the split files are working copies (AGENTS.md section 11, save then analyse). If the split yields a
MANIFEST.md, every data/*.csv row it lists is compared with the file's real row count (lines not
starting with #, less the CSV header row). A mismatch, a file listed but missing, or a path that
leaves the output folder is an ERROR, and the exit code is 1.
"""
import argparse
import csv
import hashlib
import io
import os
import re
import shutil
import sys
import tempfile
import zipfile

HEADER = re.compile(r"^#+ ===== FILE: (.+?) =====[ \t]*$", re.M)
FENCE = re.compile(r"\A\s*(`{3,})[A-Za-z0-9_-]*\n(.*?)\n\1[ \t]*\s*\Z", re.S)


def read_inputs(paths):
    """Yield (name, text) for every bundle, reading .md files inside zips too."""
    for p in paths:
        if zipfile.is_zipfile(p):
            with zipfile.ZipFile(p) as zf:
                for info in zf.infolist():
                    if info.is_dir() or info.filename.startswith("__MACOSX/"):
                        continue
                    if info.filename.endswith((".md", ".txt", ".csv")):
                        yield info.filename, zf.read(info).decode("utf-8")
        else:
            with open(p, encoding="utf-8") as fh:
                yield os.path.basename(p), fh.read()


def split_text(text):
    """Return [(path, content)] for every FILE header in one bundle."""
    parts = HEADER.split(text)
    out = []
    for path, body in zip(parts[1::2], parts[2::2]):
        body = re.sub(r"(\n\s*---\s*)+\s*\Z", "", "\n" + body.strip("\n")).strip("\n")
        m = FENCE.match(body)
        content = m.group(2) if m else body
        out.append((path.strip(), content + "\n"))
    return out


def safe_join(root, rel):
    full = os.path.normpath(os.path.join(root, rel))
    if os.path.commonpath([os.path.abspath(full), os.path.abspath(root)]) != os.path.abspath(root):
        raise ValueError("path leaves the output folder: %s" % rel)
    return full


def data_rows(text):
    rows = list(csv.reader(line for line in io.StringIO(text) if not line.startswith("#")))
    rows = [r for r in rows if r]
    return max(len(rows) - 1, 0)


def manifest_rows(text):
    """Map path -> stated rows from MANIFEST.md table lines `| path | rows | purpose |`.

    The rows cell may be a bare count or a count followed by "rows" or "data rows" (task 008's
    Pass 1 wrote `data/x.csv | 434 data rows | purpose`)."""
    stated = {}
    for line in text.splitlines():
        cells = [c.strip().strip("`") for c in line.strip().strip("|").split("|")]
        m = re.fullmatch(r"(-?[\d,]+)(?:\s+(?:data\s+)?rows?)?", cells[1]) if len(cells) >= 2 else None
        if m and cells[0].endswith(".csv"):
            stated[cells[0]] = max(int(m.group(1).replace(",", "")), 0)
    return stated


def run(inputs, out, check_only=False, keep=True):
    errors, files = [], {}
    for name, text in read_inputs(inputs):
        got = split_text(text)
        print("bundle %s: %d files" % (name, len(got)))
        for path, content in got:
            if path in files and files[path] != content:
                errors.append("ERROR %s appears in two bundles with different content" % path)
            files[path] = content
    if not files:
        errors.append("ERROR no '===== FILE:' headers found in any input")
    if not check_only:
        os.makedirs(out, exist_ok=True)
        if keep:
            kdir = os.path.join(out, "_bundles")
            os.makedirs(kdir, exist_ok=True)
            sums = []
            for p in inputs:
                with open(p, "rb") as fh:
                    digest = hashlib.sha256(fh.read()).hexdigest()
                base, ext = os.path.splitext(os.path.basename(p))
                dst, n = os.path.join(kdir, base + ext), 1
                while os.path.exists(dst) and os.path.abspath(dst) != os.path.abspath(p):
                    with open(dst, "rb") as fh:
                        if hashlib.sha256(fh.read()).hexdigest() == digest:
                            break
                    n += 1
                    dst = os.path.join(kdir, "%s_%d%s" % (base, n, ext))
                if not os.path.exists(dst):
                    shutil.copyfile(p, dst)
                sums.append("%s  %s" % (digest, os.path.basename(dst)))
            with open(os.path.join(kdir, "SHA256SUMS"), "a") as fh:
                fh.write("\n".join(sums) + "\n")
        for path, content in sorted(files.items()):
            try:
                full = safe_join(out, path)
            except ValueError as e:
                errors.append("ERROR %s" % e)
                continue
            os.makedirs(os.path.dirname(full), exist_ok=True)
            with open(full, "w", encoding="utf-8") as fh:
                fh.write(content)
    manifest = next((c for p, c in files.items() if os.path.basename(p) == "MANIFEST.md"), None)
    total = 0
    if manifest is None:
        print("WARN no MANIFEST.md in the bundles; row counts not checked")
    else:
        stated = manifest_rows(manifest)
        for path, n in sorted(stated.items()):
            if path not in files:
                errors.append("ERROR %s listed in MANIFEST.md but not in any bundle" % path)
                continue
            real = data_rows(files[path])
            total += real
            flag = "ok" if real == n else "ERROR"
            if real != n:
                errors.append("ERROR %s: MANIFEST.md says %d rows, file has %d" % (path, n, real))
            print("  %-5s %-48s manifest=%d file=%d" % (flag, path, n, real))
        for path in sorted(p for p in files if p.endswith(".csv") and p not in stated):
            print("  WARN  %s is in a bundle but not listed in MANIFEST.md" % path)
    print("%d files%s; %d data rows checked" % (len(files), " (check only)" if check_only else " written to " + out, total))
    for e in errors:
        print(e)
    return 1 if errors else 0


def self_test():
    reports = ("# ALL REPORTS\n\nContents: A.md, MANIFEST.md\n\n---\n\n"
               "# ===== FILE: A.md =====\n\n# A\nline\n\n---\n\n"
               "# ===== FILE: MANIFEST.md =====\n\n| file | rows | purpose |\n|---|---|---|\n"
               "| data/x.csv | 2 | two rows |\n\n---\n")
    data = ("# ALL DATA\n\n## ===== FILE: data/x.csv =====\n\n```csv\n# file: data/x.csv\nk,v\n"
            "a,\"1,2\"\nb,3\n# VERIFY: ok\n```\n\n---\n")
    tmp = tempfile.mkdtemp()
    try:
        zp = os.path.join(tmp, "b.zip")
        with zipfile.ZipFile(zp, "w") as zf:
            zf.writestr("R.md", reports)
            zf.writestr("D.md", data)
        out = os.path.join(tmp, "out")
        rc = run([zp], out)
        a = open(os.path.join(out, "A.md")).read()
        x = open(os.path.join(out, "data", "x.csv")).read()
        assert rc == 0, rc
        assert a == "# A\nline\n", repr(a)
        assert x.startswith("# file: data/x.csv\nk,v\n") and x.endswith("# VERIFY: ok\n"), repr(x)
        assert os.path.exists(os.path.join(out, "_bundles", "b.zip"))
        bad = reports.replace("| 2 |", "| 3 |")
        with open(os.path.join(tmp, "R2.md"), "w") as fh:
            fh.write(bad)
        with open(os.path.join(tmp, "D2.md"), "w") as fh:
            fh.write(data)
        assert run([os.path.join(tmp, "R2.md"), os.path.join(tmp, "D2.md")], out, check_only=True) == 1
        wide = split_text("## ===== FILE: data/y.csv =====\n\n````csv\nk,v\na,\"```x```\"\n````\n\n---\n")
        assert wide == [("data/y.csv", "k,v\na,\"```x```\"\n")], repr(wide)
        assert split_text("# ===== FILE: ../evil.md =====\nx\n")[0][0] == "../evil.md"
        try:
            safe_join(out, "../evil.md")
            raise AssertionError("escape not caught")
        except ValueError:
            pass
    finally:
        shutil.rmtree(tmp)
    print("self-test passed")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("paths", nargs="*", help="bundle zips or .md files, then the output folder")
    ap.add_argument("--check-only", action="store_true", help="split in memory and check; write nothing")
    ap.add_argument("--no-keep", action="store_true", help="do not copy the inputs into <out>/_bundles/")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    if a.self_test:
        return self_test()
    if len(a.paths) < 2:
        ap.error("give one or more bundles, then the output folder")
    return run(a.paths[:-1], a.paths[-1], check_only=a.check_only, keep=not a.no_keep)


if __name__ == "__main__":
    sys.exit(main())
