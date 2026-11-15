#!/usr/bin/env python3
"""stage_gate: every check a stage needs, run in order, so none is dropped midway (docs/v3/STAGE_GATES.json).

    python3 tools/stage_gate.py task [--stage N] [--no-save]   # run stages 0..N (default: all), save the result
    python3 tools/stage_gate.py task --next                     # the next action and who acts (AGENT or USER)
    python3 tools/stage_gate.py task --hook cursor|claude       # for a stop hook: reads the saved result only
    python3 tools/stage_gate.py --self-test

Stages and checks come from `docs/v3/STAGE_GATES.json` (AGENTS.md §3's gates, stages 0-4: assignment to `/injection`
and `/prompt`). A stage passes when every check passes, in order; the first failing check is the next action, with who
acts: AGENT (fix it) or USER (a platform action: the sandbox turn, a portal eval). A check is skipped only by a line the
user writes in `task/WAIVERS.md` (`WAIVE <id>: <reason> (<user>, <YYYY-MM-DD>)`); the agent never writes that file, and
a waived check prints as WAIVED, never PASS. The result is saved to `task/qc/stage_gate.json` with a fingerprint of the
task's artifacts. Once a task has that file, the stop hooks (`.cursor/hooks.json`, `.claude/settings.json`) stop the
agent from finishing, once, when the artifacts changed after the last run or an AGENT check of the current stage still
fails; before the first run they stay silent. Exit 0 when the asked stages pass (waivers included), 1 otherwise.
"""
import argparse
import glob
import hashlib
import json
import os
import re
import shlex
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MANIFEST = os.path.join(ROOT, "docs", "v3", "STAGE_GATES.json")
ARTIFACTS = ["1_assignment.md", "3_design.md", "5_seed.sql", "5_seed_manifest.md", "6_prompt.txt",
             "8_oracle_events.txt", "9_rubrics.json", "BUDGET.md", "WAIVERS.md"]
CAPS = {"easy": 90.0, "medium": 85.0, "hard": 70.0}  # AGENTS.md section 8, the end gate (QC V17 row 28)


def sha8_file(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()[:8] if nonempty(p) else ""


def variables(task):
    sys.path.insert(0, HERE)
    import handoff_table
    assign_p = os.path.join(task, "1_assignment.md")
    date = handoff_table.universe_date(assign_p) or ""
    diff = "hard"
    if nonempty(assign_p):
        m_diff = re.search(r"Difficulty mode\s*\|\s*(Easy|Medium|Hard)", open(assign_p, encoding="utf-8", errors="replace").read(), re.I)
        if m_diff:
            diff = m_diff.group(1).lower()
    bases = sorted(glob.glob(os.path.join(task, "seed_replay", "base*.sql")), key=os.path.getmtime)
    bl_dirs = sorted(
        [d for d in glob.glob(os.path.join(task, "evidence", "runs", "baselines*")) if os.path.isdir(d)],
        key=os.path.getmtime,
    )
    stub_dirs = sorted(
        [
            d for d in glob.glob(os.path.join(task, "evidence", "review_stub*"))
            if os.path.isdir(d) and nonempty(os.path.join(d, "evidence", "verifier_baseline_raw.txt"))
        ],
        key=os.path.getmtime,
    )
    b_files = sorted(
        [
            f for f in glob.glob(os.path.join(task, "evidence", "builder", "*"))
            if nonempty(f) and f.endswith((".html", ".json")) and not f.endswith("_parsed.json") and "entry_map" not in f and "platform_rows" not in f
        ],
        key=os.path.getmtime,
    )
    local = ""
    try:
        import localdb
        local = f"--localdb {date}" if date and localdb.available(date) else ""
    except Exception:
        pass
    return {"task": os.path.relpath(task, ROOT) if task.startswith(ROOT) else task, "py": sys.executable,
            "date": date, "difficulty": diff, "difficulty_up": diff.upper(),
            "base": bases[-1] if bases else os.path.join(task, "seed_replay", "base.sql"),
            "baselines_dir": bl_dirs[-1] if bl_dirs else os.path.join(task, "evidence", "runs", "baselines"),
            "verifier_stub": stub_dirs[-1] if stub_dirs else os.path.join(task, "evidence", "review_stub"),
            "builder_latest": b_files[-1] if b_files else os.path.join(task, "evidence", "builder", "builder_export.json"),
            "localdb_arg": local, "localdb": bool(local),
            "seed8": sha8_file(os.path.join(task, "5_seed.sql")) or "no-seed"}


def fill(s, v, quote=False):
    for k, x in v.items():
        x = str(x)
        if quote and k in ("task", "base", "baselines_dir", "verifier_stub", "builder_latest", "py") and x:
            x = shlex.quote(x)
        s = s.replace("{" + k + "}", x)
    return s


def globs(pattern, v):
    out = []
    for p in fill(pattern, v).split("|"):
        out += glob.glob(p if os.path.isabs(p) else os.path.join(ROOT, p))
    return sorted(set(out))


def shown(p):
    a = os.path.abspath(p)
    return os.path.relpath(a, ROOT) if a.startswith(ROOT + os.sep) else a


def nonempty(p):
    return os.path.isfile(p) and os.path.getsize(p) > 0


def is_older_than_dep(res_files, dep_file):
    """True if dep_file has a newer mtime than all res_files AND no res_file carries dep_file's current sha8."""
    if not nonempty(dep_file):
        return False
    dep_sha = sha8_file(dep_file)
    if dep_sha:
        for rf in res_files:
            if dep_sha in os.path.basename(rf):
                return False
            try:
                if dep_sha in open(rf, encoding="utf-8", errors="replace").read(32768):
                    return False
            except OSError:
                pass
    newest = max((os.path.getmtime(x) for x in res_files if nonempty(x)), default=0)
    return os.path.getmtime(dep_file) > newest


REASON = re.compile(r"\b(?:ERROR|FAIL|PROBLEM|STALE|UNVERIFIED|Traceback)\b|(?i:\bno such file\b)|\brestore it\b|^\s+- ")


def fail_detail(out):
    """The verdict line, plus the first line that says why when the verdict line does not."""
    lines = [l.strip() for l in out.strip().splitlines() if l.strip()]
    if not lines:
        return ""
    last = lines[-1]
    why = next((l for l in lines[:-1] if REASON.search(l)), None)
    if why is None and len(lines) > 1:
        why = lines[-2]
    if "Traceback" in (why or ""):
        why = next((l for l in reversed(lines) if re.match(r"\w+(?:Error|Exception)\b", l)), why)
    return last[:160] + (f" | {why[:200]}" if why and why not in last else "")


def run_check(c, v):
    """(status PASS/FAIL/SKIP, detail)."""
    k = c["kind"]
    if c.get("when") == "localdb" and not v["localdb"]:
        return "SKIP", "no local dump loaded for this universe date"
    if k == "file":
        missing = [p for p in c["paths"] if not any(nonempty(x) for x in globs(p, v))]
        if missing:
            return "FAIL", "missing or empty: " + ", ".join(fill(m, v) for m in missing)
        if c.get("newer_than"):
            res_files = [x for p in c["paths"] for x in globs(p, v) if nonempty(x)]
            older = [fill(n, v) for n in c["newer_than"] if any(is_older_than_dep(res_files, x) for x in globs(n, v))]
            if older:
                return "FAIL", "older than " + ", ".join(older) + " (rerun it on the current bytes)"
        return "PASS", ""
    if k in ("grep", "grep_all", "rows"):
        files = [f for f in globs(c["path"], v) if nonempty(f) and not (c.get("exclude") and
                                                                         re.search(c["exclude"], os.path.basename(f)))]
        if not files:
            return "FAIL", f"no file {fill(c['path'], v)}"
        if c.get("newest"):
            files = [max(files, key=os.path.getmtime)]
        text = "\n".join(open(f, encoding="utf-8", errors="replace").read() for f in files)
        if k == "rows":
            miss = [r for r in c["rows"] if not re.search(r"^\|\s*" + re.escape(r) + r"[^|]*\|\s*[^|\s][^|]*\|", text, re.M)]
            return ("FAIL", "no value for: " + ", ".join(miss)) if miss else ("PASS", "")
        pats = [fill(x, v) for x in (c.get("regexes") or [c["regex"]])]
        miss = [p for p in pats if not re.search(p, text, re.M)]
        where = shown(files[0]) if len(files) == 1 else f"{len(files)} files"
        return ("FAIL", f"{where}: no match for " + ", ".join(map(repr, miss))) if miss else ("PASS", where)
    if k == "cmd":
        if "{date}" in c["cmd"] and not v.get("date"):
            return "FAIL", "no universe date in task/1_assignment.md's Universe date row (gate 0.1), so this cannot run"
        cmd = fill(c["cmd"], v, quote=True)
        try:
            r = subprocess.run(cmd, shell=True, cwd=ROOT, capture_output=True, text=True, timeout=c.get("timeout", 900))
        except subprocess.TimeoutExpired:
            return "FAIL", f"timed out: {cmd}"
        out = r.stdout + r.stderr
        last = next((l for l in reversed(out.strip().splitlines()) if l.strip()), "")[:160]
        if c.get("fail") and re.search(c["fail"], out):
            hits = [l for l in out.splitlines() if re.search(c["fail"], l)]
            hit = next((l for l in hits if re.match(r"\s*(?:" + c["fail"] + ")", l)), hits[0])
            return "FAIL", hit.strip()[:240]
        if c.get("pass"):
            return ("PASS", last) if re.search(c["pass"], out) else ("FAIL", f"exit {r.returncode}: {fail_detail(out)}")
        if r.returncode != 0:
            return "FAIL", f"exit {r.returncode}: {fail_detail(out)}"
        return "PASS", last
    if k == "clock":
        import datetime as _dt
        files = [f for f in globs(c["path"], v) if nonempty(f)]
        if not files:
            return "PASS", "no status file yet"
        now = _dt.datetime.now(_dt.timezone.utc)
        ahead = []
        for m in re.finditer(r"\b(20\d\d-\d\d-\d\dT\d\d:\d\d)(?::\d\d)?([+-]\d\d:?\d\d|Z)",
                             open(files[0], encoding="utf-8", errors="replace").read()):
            z = m.group(2).replace("Z", "+00:00")
            z = z if ":" in z else z[:3] + ":" + z[3:]
            t = _dt.datetime.fromisoformat(m.group(1) + z)
            if t > now + _dt.timedelta(minutes=10):
                ahead.append(m.group(0))
        return ("FAIL", "dated after the clock (read the time from `date`): " + ", ".join(ahead[:4])) if ahead \
            else ("PASS", "")
    if k == "precheck":
        files = sorted((x for p in c["paths"] for x in globs(p, v) if nonempty(x)), key=os.path.getmtime)
        if not files:
            return "FAIL", ("no hand grade saved: " + ", ".join(fill(p, v) for p in c["paths"]) +
                            ' as {"score_pct": <the pre-check on the draft rubric>, "planned_traps_missed": <n>}')
        try:
            with open(files[-1], encoding="utf-8") as fh:
                d = json.load(fh)
            score, missed = float(d["score_pct"]), int(d["planned_traps_missed"])
        except (OSError, ValueError, KeyError, TypeError) as e:
            return "FAIL", f"{shown(files[-1])}: needs score_pct and planned_traps_missed ({type(e).__name__})"
        cap = CAPS.get(v["difficulty"], CAPS["hard"])
        if score >= cap:
            return "FAIL", (f"HARDEN: the pre-check scored {score:.1f}%, at or over the {v['difficulty'].title()} cap "
                            f"of {cap:.0f}% (AGENTS.md section 8: harden is binding)")
        if missed <= 0:
            return "FAIL", "HARDEN: the pre-check missed none of the planned traps (AGENTS.md section 8)"
        # One pre-check predicts its six-run batch only to within about 25 points (docs/BANK.md; 11 saved pairs,
        # docs/cleanup/PIPELINE_FIX_2026-11-15.md), so a score within 25 of the cap switches on the pre-built step.
        if score >= cap - 25 and not d.get("harden_step_on"):
            return "FAIL", (f"STEP: the pre-check scored {score:.1f}%, within 25 points of the {cap:.0f}% cap; switch on the "
                            f"pre-built harden step, then set \"harden_step_on\": true in {shown(files[-1])} (AGENTS.md section 8)")
        return "PASS", f"pre-check {score:.1f}% under the {cap:.0f}% cap; {missed} planned traps missed" + \
            (" (pre-built step on)" if d.get("harden_step_on") else "")
    if k == "readmes":
        bad = []
        for d in sorted(glob.glob(os.path.join(globs(c["path"], v)[0] if globs(c["path"], v) else "", "*/"))):
            res = [f for f in glob.glob(d + "*.result.json") if nonempty(f)]
            readme = os.path.join(d, "README.md")
            if res and not nonempty(readme):
                bad.append(os.path.basename(d.rstrip("/")))
        return ("FAIL", "no README: " + ", ".join(bad)) if bad else ("PASS", "")
    if k == "caps":
        bad = []
        base = globs(c["path"], v)
        for q in sorted(glob.glob(os.path.join(base[0], "*", "*.sql"))) if base else []:
            r = q[:-4] + ".result.json"
            if not nonempty(r):
                continue
            p = subprocess.run([sys.executable, os.path.join(HERE, "cap_check.py"), q, r], capture_output=True, text=True)
            if p.returncode:
                readme = os.path.join(os.path.dirname(q), "README.md")
                ruled = nonempty(readme) and "cap_check" in open(readme, encoding="utf-8", errors="replace").read()
                if not ruled:
                    bad.append(os.path.relpath(r, base[0]))
        return ("FAIL", "CUT or SHORT, not ruled in the README: " + ", ".join(bad[:6]) +
                (f" (+{len(bad) - 6})" if len(bad) > 6 else "")) if bad else ("PASS", "")
    if k == "reach":
        import trap_plan_check as tpc
        design = globs(c["design"], v)
        if not design or not nonempty(design[0]):
            return "FAIL", "no design"
        plan = tpc.find_plan(open(design[0], encoding="utf-8").read().splitlines())
        if not plan:
            return "FAIL", "no TRAP PLAN table"
        _, header, rows = plan
        hdr = [tpc.plain(h).lower() for h in header]
        col = next((i for i, h in enumerate(hdr) if h.startswith("reach")), None)
        role = next((i for i, h in enumerate(hdr) if h.startswith(("counted", "role"))), None)
        if col is None:
            return "FAIL", "the TRAP PLAN has no Reach column (docs/v3/REACH_CHECKLIST.md)"
        empty = [tpc.plain(r[0]) for r in rows if role is not None and role < len(r)
                 and re.search(r"\bcounted\b|\bspare\b", tpc.plain(r[role]).lower())
                 and not re.search(r"graded|not counted", tpc.plain(r[role]).lower())
                 and (col >= len(r) or not tpc.plain(r[col]))]
        if empty:
            return "FAIL", "no Reach answer for: " + ", ".join(empty)
        res = [x for p in c["paths"] for x in globs(p, v) if nonempty(x)]
        if not res:
            return "FAIL", "no reach result saved (" + ", ".join(fill(p, v) for p in c["paths"]) + ")"
        if any(is_older_than_dep(res, x) for n in c.get("newer_than", []) for x in globs(n, v)):
            return "FAIL", "the reach result is older than the seed: rerun it"
        return "PASS", ""
    if k == "any":
        got = [run_check(dict(s, who=c["who"]), v) for s in c["any"]]
        hit = next((d for s, d in got if s == "PASS"), None)
        return ("PASS", hit or "") if hit is not None else ("FAIL", " / ".join(d for _, d in got))
    return "FAIL", f"unknown check kind {k}"


def waivers(task):
    """{check id: text} for valid waivers, and {check id: why} for lines that are not (OC-100: a dated prediction, optional @sha8 binding)."""
    p = os.path.join(task, "WAIVERS.md")
    out, bad = {}, {}
    if nonempty(p):
        for line in open(p, encoding="utf-8"):
            m = re.match(
                r"\s*WAIVE\s+(\d+(?:\.\d+)?[a-z]?)(?:@([0-9a-f]{8}))?\s*:\s*(.+?)\s*\(([^,()]+),\s*(\d{4}-\d{2}-\d{2})\)\s*$",
                line,
            )
            if not m:
                continue
            cid, w_sha, body, user, w_date = m.group(1), m.group(2), m.group(3), m.group(4), m.group(5)
            if not re.search(r"\bpredicts?\s*:", body, re.I):
                bad[cid] = "its waiver has no 'predicts: <what the next measurement will show>' (OC-100)"
                continue
            if w_sha:
                # Check if w_sha matches at least one current artifact in task/
                cur_shas = {sha8_file(os.path.join(task, a)) for a in ARTIFACTS if nonempty(os.path.join(task, a))}
                if w_sha not in cur_shas:
                    bad[cid] = f"its waiver @{w_sha} is stale (does not match current artifact sha8)"
                    continue
            out[cid] = f"{body} ({user}, {w_date})" + (f" @{w_sha}" if w_sha else "")
    return out, bad


def waivers_of(text, d):
    t = os.path.join(d, "w_tmp")
    os.makedirs(t, exist_ok=True)
    open(os.path.join(t, "WAIVERS.md"), "w").write(text)
    return waivers(t)[0]


def fingerprint(task):
    h = hashlib.sha256()
    for a in ARTIFACTS:
        p = os.path.join(task, a)
        h.update(a.encode() + (open(p, "rb").read() if os.path.isfile(p) else b"-"))
    return h.hexdigest()[:16]


def gate(task, upto=None, manifest=MANIFEST, every=False):
    m = json.load(open(manifest))
    v = variables(task)
    w, wbad = waivers(task)
    rows, current, nxt = [], None, None
    for st in m["stages"]:
        if upto is not None and st["stage"] > upto:
            break
        ok = True
        for c in st["checks"]:
            status, detail = run_check(c, v)
            if status == "FAIL" and c["id"] in w:
                status, detail = "WAIVED", w[c["id"]]
            elif status == "FAIL" and c["id"] in wbad:
                detail = f"{detail}; {wbad[c['id']]}"
            rows.append({"stage": st["stage"], "id": c["id"], "what": c["what"], "who": c["who"], "status": status,
                         "detail": detail})
            if status == "FAIL":
                ok = False
                if nxt is None:
                    nxt = rows[-1]
        if ok and nxt is None:
            current = st["stage"]
        if not ok and not every:
            break
    return rows, current, nxt, v


def report(rows, current, nxt):
    lines = []
    stage = None
    for r in rows:
        if r["stage"] != stage:
            stage = r["stage"]
            lines.append(f"stage {stage}")
        lines.append(f"  {r['status']:6} {r['id']:4} {r['who']:5} {r['what']}" + (f"  [{r['detail']}]" if r["detail"]
                                                                                 and r["status"] != "PASS" else ""))
    waived = [r["id"] for r in rows if r["status"] == "WAIVED"]
    head = f"stages passed: 0..{current}" if current is not None else "stage 0 not passed"
    lines.append(f"STAGE GATE: {head}" + (f" (waived by the user: {', '.join(waived)})" if waived else "") +
                 (f"; next: {nxt['id']} {nxt['who']}: {nxt['what']}" if nxt else "; every listed stage passes"))
    return lines


def caller_conversation_id(info=None):
    """Extract the active Cursor/Claude conversation UUID from hook stdin JSON or environment."""
    info = info or {}
    for k in ("conversation_id", "session_id", "conversationId", "sessionId"):
        if info.get(k):
            return str(info[k]).strip()
    for path_str in (
        info.get("transcript_path"),
        os.environ.get("CURSOR_CONVERSATION_ID"),
        os.environ.get("CLAUDE_SESSION_ID"),
        os.environ.get("CURSOR_AGENT_STORE_FILES_DIR"),
    ):
        if path_str:
            m = re.search(r"([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})", str(path_str), re.I)
            if m:
                return m.group(1).lower()
            if len(str(path_str).strip()) >= 8 and "/" not in str(path_str):
                return str(path_str).strip()
    return ""


def save(task, rows, current, nxt, claim=False):
    os.makedirs(os.path.join(task, "qc"), exist_ok=True)
    p = os.path.join(task, "qc", "stage_gate.json")
    prev = {}
    if os.path.isfile(p):
        try:
            prev = json.load(open(p))
        except Exception:
            prev = {}
    env_cid = caller_conversation_id()
    cid = env_cid if (claim or not prev.get("conversation_id")) else prev.get("conversation_id")
    payload = {
        "at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "conversation_id": cid or "",
        "fingerprint": fingerprint(task),
        "passed_through": current,
        "next": nxt,
        "rows": rows,
    }
    for k in ("notified", "notified_sent", "warned"):
        if k in prev:
            payload[k] = prev[k]
    json.dump(payload, open(p, "w"), indent=1)


def default_ping(text):
    if os.environ.get("HG_NOTIFY", "").lower() in ("off", "0", "no"):
        return False
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    try:
        from notify import notify
    except ImportError:
        return False
    return notify(text)


def ping_once(task, p, s, ping):
    """One ping per user action (or per finished gate) on the saved fingerprint; the key goes back into the file."""
    n = s.get("next")
    key = f"{n['id'] if n else 'done'}@{s.get('fingerprint')}"
    if s.get("notified") == key:
        return
    where = os.path.basename(os.path.dirname(task)) or task
    text = (f"HarmonyGames ({where}): needs you at {n['id']}: {n['what']}" if n else
            f"HarmonyGames ({where}): every stage gate passes, through stage {s.get('passed_through')}")
    s["notified"], s["notified_sent"] = key, bool(ping(text))
    json.dump(s, open(p, "w"), indent=1)


def hook(task, kind, ping=default_ping, info=None):
    """A stop-hook message, or None: reads the saved result only, so it is fast. Pings when the user is next."""
    if not os.path.isfile(os.path.join(task, "1_assignment.md")):
        return None
    p = os.path.join(task, "qc", "stage_gate.json")
    if not os.path.isfile(p):
        return None
    s = json.load(open(p))
    owner_cid = (s.get("conversation_id") or "").strip().lower()
    caller_cid = caller_conversation_id(info).lower()
    if owner_cid and caller_cid and owner_cid != caller_cid:
        return None
    cur_fp = fingerprint(task)
    if s.get("fingerprint") != cur_fp:
        wkey = f"changed@{cur_fp}"
        if s.get("warned") == wkey:
            return None
        s["warned"] = wkey
        json.dump(s, open(p, "w"), indent=1)
        return ("Task artifacts changed after the last stage gate run: run `python3 tools/stage_gate.py task` and act on "
                "its next line before finishing.")
    n = s.get("next")
    if n and n.get("who") == "AGENT":
        wkey = f"{n['id']}@{cur_fp}"
        if s.get("warned") == wkey:
            return None
        s["warned"] = wkey
        json.dump(s, open(p, "w"), indent=1)
        return (f"Stage gate check {n['id']} still fails and is yours ({n['what']}: {n.get('detail', '')}). Fix it and "
                "rerun the gate, or tell the user exactly why you stopped.")
    ping_once(task, p, s, ping)
    return None


def self_test():
    d1 = fail_detail("injection: LOCKED on aa but 5_seed.sql is now bb: restore it from x\nVERSIONS: FAIL\n")
    assert d1.startswith("VERSIONS: FAIL | injection: LOCKED"), d1
    d2 = fail_detail("Traceback (most recent call last):\n  File x\nFileNotFoundError: no such file y\n")
    assert "FileNotFoundError" in d2, d2
    st, det = run_check({"kind": "cmd", "cmd": "echo {date}", "pass": "x", "who": "AGENT"}, {"date": ""})
    assert st == "FAIL" and "no universe date" in det, det
    d3 = fail_detail("seed_replay: no such file: t/5_seed.sql\nusage:\n  node x\noptions: --ignore\n")
    assert "no such file" in d3, d3
    st, det = run_check({"kind": "cmd", "cmd": "printf 'S1 [ERROR] a sentence\\n  ERROR  write dont -> do not\\n'",
                         "fail": r"\bERROR\b", "who": "AGENT"}, {"py": sys.executable})
    assert st == "FAIL" and det.startswith("ERROR  write"), (st, det)
    with tempfile.TemporaryDirectory(prefix="sg_") as d:
        open(os.path.join(d, "5_seed.sql"), "w").write("BEGIN; COMMIT;\n")
        open(os.path.join(d, "README.md"), "w").write("design gate: PASS 2026-11-07 00000000\n")
        vv = {"task": d, "seed8": sha8_file(os.path.join(d, "5_seed.sql"))}
        gc = {"kind": "grep", "path": d + "/README.md", "regex": "design gate: PASS\\b.*\\b{seed8}", "who": "AGENT"}
        assert run_check(gc, vv)[0] == "FAIL", "a design gate PASS on another seed is not on the current seed"
        open(os.path.join(d, "README.md"), "a").write(f"design gate: PASS 2026-11-07 {vv['seed8']}\n")
        assert run_check(gc, vv)[0] == "PASS", run_check(gc, vv)
    with tempfile.TemporaryDirectory(prefix="sg_") as d:
        task = os.path.join(d, "task")
        os.makedirs(os.path.join(task, "queries", "r1"))
        man = os.path.join(d, "m.json")
        json.dump({"stages": [
            {"stage": 0, "name": "a", "checks": [
                {"id": "0.1", "what": "axes", "kind": "rows", "path": task + "/1_assignment.md", "rows": ["Persona", "Universe date"], "who": "AGENT"},
                {"id": "0.2", "what": "budget", "kind": "file", "paths": [task + "/BUDGET.md"], "who": "AGENT"}]},
            {"stage": 1, "name": "b", "checks": [
                {"id": "1.1", "what": "readme", "kind": "readmes", "path": task + "/queries", "who": "AGENT"},
                {"id": "1.2", "what": "echo", "kind": "cmd", "cmd": "echo READY", "pass": "READY", "who": "AGENT"},
                {"id": "1.3", "what": "report", "kind": "grep", "path": task + "/r/run*.md", "newest": True,
                 "exclude": "followup", "regex": "FINAL VERDICT: PASS", "who": "USER"}]}]}, open(man, "w"))
        open(os.path.join(task, "1_assignment.md"), "w").write("| Persona | Claire |\n| Universe date | |\n")
        rows, cur, nxt, _ = gate(task, manifest=man)
        assert cur is None and nxt["id"] == "0.1" and "Universe date" in nxt["detail"], (cur, nxt)
        open(os.path.join(task, "1_assignment.md"), "w").write("| Persona | Claire |\n| Universe date | Oct 1, 2025 |\n")
        open(os.path.join(task, "BUDGET.md"), "w").write("x")
        open(os.path.join(task, "queries", "r1", "q.result.json"), "w").write("[1]")
        rows, cur, nxt, _ = gate(task, manifest=man)
        assert cur == 0 and nxt["id"] == "1.1", (cur, nxt)
        open(os.path.join(task, "queries", "r1", "README.md"), "w").write("K-1")
        os.makedirs(os.path.join(task, "r"))
        open(os.path.join(task, "r", "run1.md"), "w").write("### FINAL VERDICT: FAIL")
        open(os.path.join(task, "r", "run1_followup.md"), "w").write("### FINAL VERDICT: PASS")
        rows, cur, nxt, _ = gate(task, manifest=man)
        assert cur == 0 and nxt["id"] == "1.3" and nxt["who"] == "USER", (cur, nxt)
        open(os.path.join(task, "WAIVERS.md"), "w").write("WAIVE 1.3: portal down, run tomorrow (Ketan, 2026-11-01)\n")
        rows, cur, nxt, _ = gate(task, manifest=man)
        assert nxt["id"] == "1.3" and "OC-100" in nxt["detail"], "a waiver without a prediction does not count"
        open(os.path.join(task, "WAIVERS.md"), "w").write(
            "WAIVE 1.3: portal down; predicts: the report passes tomorrow (Ketan, 2026-11-01)\n")
        assert waivers(task)[0] and "3.5r" in waivers_of("WAIVE 3.5r: x; predicts: y (K, 2026-11-01)\n", d)
        rows, cur, nxt, _ = gate(task, manifest=man)
        assert cur == 1 and nxt is None and [r["status"] for r in rows][-1] == "WAIVED", rows
        assert "waived by the user: 1.3" in report(rows, cur, nxt)[-1]
        sent = []
        stub = lambda t: sent.append(t) or True
        assert hook(task, "cursor", stub) is None and not sent, "silent before the task's first gate run"
        save(task, rows, cur, nxt)
        assert hook(task, "cursor", stub) is None and len(sent) == 1 and "every stage gate passes" in sent[0], sent
        hook(task, "cursor", stub)
        assert len(sent) == 1, "one ping per state"
        os.remove(os.path.join(task, "WAIVERS.md"))
        rows, cur, nxt, _ = gate(task, manifest=man)
        save(task, rows, cur, nxt)
        assert hook(task, "claude", stub) is None and len(sent) == 2 and "needs you at 1.3" in sent[1], sent
        hook(task, "claude", stub)
        assert len(sent) == 2, "the same user action pings once"
        open(os.path.join(task, "BUDGET.md"), "w").write("changed")
        assert "changed after the last stage gate run" in hook(task, "cursor", stub) and len(sent) == 2
    print("self-test: PASS")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("task", nargs="?", default="task")
    ap.add_argument("--stage", type=int)
    ap.add_argument("--next", action="store_true")
    ap.add_argument("--no-save", action="store_true")
    ap.add_argument("--claim", action="store_true", help="bind task/qc/stage_gate.json to the current chat conversation_id")
    ap.add_argument("--all", action="store_true", help="diagnostic: run every stage's checks even after a failing stage")
    ap.add_argument("--hook", choices=("cursor", "claude"))
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    if a.self_test:
        return self_test()
    task = os.path.abspath(a.task if os.path.isabs(a.task) else os.path.join(ROOT, a.task))
    if a.hook:
        stdin = sys.stdin.read() if not sys.stdin.isatty() else ""
        try:
            info = json.loads(stdin) if stdin.strip() else {}
        except ValueError:
            info = {}
        msg = None if (info.get("stop_hook_active") or info.get("loop_count", 0) >= 1) else hook(task, a.hook, info=info)
        if a.hook == "cursor":
            print(json.dumps({"followup_message": msg} if msg else {}))
        elif msg:
            print(json.dumps({"decision": "block", "reason": msg}))
        return 0
    rows, cur, nxt, _ = gate(task, a.stage, every=a.all)
    if not a.no_save and not a.all:
        save(task, rows, cur, nxt, claim=a.claim)
    if a.next:
        print(f"next: {nxt['id']} {nxt['who']}: {nxt['what']}" + (f" [{nxt['detail']}]" if nxt.get("detail") else "")
              if nxt else "next: every listed stage passes")
    else:
        print("\n".join(report(rows, cur, nxt)))
    want = a.stage if a.stage is not None else max(s["stage"] for s in json.load(open(MANIFEST))["stages"])
    return 0 if cur is not None and cur >= want else 1


if __name__ == "__main__":
    sys.exit(main())
