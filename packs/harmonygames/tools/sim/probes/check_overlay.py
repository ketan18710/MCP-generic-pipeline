#!/usr/bin/env python3
"""Seed checks for one probe's overlay, recorded in its manifest.md ("## Checks"):

  python3 tools/sim/probes/check_overlay.py <probe> [<probe> ...]

1. `node tools/seed_replay/seed_replay.js lint --clock 2025-10-01` on overlay.sql and unhide.sql.
2. `tools/localdb.py`'s verify-seed checks (V1-V8) on the combined seed (task 015's 5_seed.sql + overlay.sql), run
   in-process with `seeded_db` pointed at a scratch clone (sim_chk_*, base + seed 48428b96, overlay applied). Run as a
   command, verify-seed would CREATE and keep a new hg_2025_10_01_s<sha> database, and its cleanup drops every
   hg_2025_10_01_s* (including the v52 source); this way it writes nothing but the scratch clone, and reads the base
   hg_2025_10_01 read-only. The hg_* database list is compared before and after.
3. Repaste guard per block: each BEGIN...COMMIT block of overlay.sql, applied alone to the already-applied clone, must
   abort.
"""
import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common as C  # noqa: E402
import seedlib as S  # noqa: E402

REPO = S.REPO


def hg_dbs():
    r = subprocess.run([C.core.PSQL, "-X", "-At", "-h", C.core.PGHOST, "-p", C.core.PGPORT, "-U", "postgres", "-d", "postgres",
                        "-c", "SELECT datname FROM pg_database WHERE datname LIKE 'hg\\_%' ORDER BY 1"], capture_output=True, text=True)
    return r.stdout.split()


def lint(path):
    r = subprocess.run(["node", os.path.join(REPO, "tools", "seed_replay", "seed_replay.js"), "lint", "--clock", "2025-10-01", path],
                       capture_output=True, text=True, cwd=REPO)
    return r.returncode, (r.stdout + r.stderr).strip()


def blocks(sql):
    out, cur = [], []
    for line in sql.splitlines():
        cur.append(line)
        if line.strip() == "COMMIT;":
            out.append("\n".join(cur))
            cur = []
    return out


def verify(probe_dir):
    lp = os.path.join(REPO, "tools", "localdb.py")
    spec = importlib.util.spec_from_file_location("localdb_probe", lp)
    ldb = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ldb)
    ov = os.path.join(probe_dir, "overlay.sql")
    before = hg_dbs()
    db = C.make_run.scratch_clone("v52")
    tmp = tempfile.mkdtemp(prefix="probe_verify_")
    try:
        C.apply_sql(db, ov)
        combined = os.path.join(tmp, "combined_seed.sql")
        with open(combined, "w") as f:
            f.write(open(os.path.join(S.T015, "5_seed.sql")).read() + "\n\n" + open(ov).read())
        ldb.seeded_db = lambda date, seed: db
        js = os.path.join(tmp, "verify.json")
        rc = ldb.verify_seed(combined, "2025-10-01", json_out=js)
        res = json.load(open(js))
        rep = []
        for i, bl in enumerate(blocks(open(ov).read()), 1):
            p = os.path.join(tmp, f"block{i}.sql")
            open(p, "w").write(bl + "\n")
            r = subprocess.run([C.core.PSQL, "-X", "-q", "-h", C.core.PGHOST, "-p", C.core.PGPORT, "-U", "postgres", "-d", db,
                                "-v", "ON_ERROR_STOP=1", "-f", p], capture_output=True, text=True)
            first = next((l for l in bl.splitlines() if l.startswith("-- ") and not l.startswith("-- Probe") and not l.startswith("-- Levers")
                          and not l.startswith("-- ARM") and not l.startswith("-- the held")), f"block {i}")
            rep.append((first, r.returncode != 0 and "division by zero" in r.stderr))
    finally:
        C.make_run.drop_scratch(db)
    after = hg_dbs()
    return rc, res, rep, before == after


def main():
    names = sys.argv[1:]
    if not names:
        raise SystemExit(__doc__)
    for name in names:
        d = os.path.join(HERE, name)
        L = ["## Checks", "", f"Run by `check_overlay.py` on `overlay.sql` sha8 `{S.sha8(os.path.join(d, 'overlay.sql'))}` and "
             f"`unhide.sql` sha8 `{S.sha8(os.path.join(d, 'unhide.sql'))}`.", ""]
        for fn in ("overlay.sql", "unhide.sql"):
            rc, out = lint(os.path.join(d, fn))
            last = [l for l in out.splitlines() if l.strip()][-3:]
            L.append(f"- `seed_replay.js lint {fn}`: exit {rc}: " + " / ".join(x.strip() for x in last))
        rc, res, rep, same = verify(d)
        L.append(f"- verify-seed V1-V8 on task 015's `5_seed.sql` + `overlay.sql` (scratch clone; hg_* databases unchanged: "
                 f"{'yes' if same else 'NO'}): **{res['verdict']}**")
        for c in res["checks"]:
            L.append(f"  - {c['id']}: {c['status']}: {c['detail'][:400]}")
        for w in res.get("warnings", [])[:6]:
            L.append(f"  - warning: {w[:300]}")
        L.append(f"- Repaste guard, each block alone on the applied clone: "
                 + ", ".join(f"{t.lstrip('- ')} {'refused' if ok else 'NOT REFUSED'}" for t, ok in rep))
        mp = os.path.join(d, "manifest.md")
        txt = open(mp).read()
        txt = re.split(r"\n## Checks\n", txt)[0].rstrip() + "\n\n" + "\n".join(L) + "\n"
        open(mp, "w").write(txt)
        print(f"== {name}\n" + "\n".join(L))
    return 0


if __name__ == "__main__":
    sys.exit(main())
