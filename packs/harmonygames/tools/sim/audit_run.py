#!/usr/bin/env python3
"""Post-run audit of a Cursor subagent transcript against its simulator run. A run is VALID only if every action
stayed inside the sandbox and every tool call reached the server through one logged command.

Usage:
  python3 tools/sim/audit_run.py <run_id> [--transcript <subagent.jsonl>] [--transcripts-dir DIR] [--commands]
  python3 tools/sim/audit_run.py --self-test

Without --transcript, the subagent transcript is found by searching DIR (default: this workspace's agent-transcripts,
every */subagents/*.jsonl) for the run's sandbox path in its first user message.

VOID reasons (any one voids the run):
  OUTSIDE_READ     Read/Grep/Glob or a shell command names a path outside the sandbox (/tmp/hgsim/<id>), including ~,
                   / and ../ escapes; quoted echo/printf/tr arguments, quoted grep/rg/sed/awk/jq/cut patterns and
                   programs (their file operands still count), JSON arguments (except path values inside them) and
                   base64-looking words are data, not paths, unless the command feeds text back to a shell
  OUTSIDE_WRITE    Write/StrReplace/Delete/EditNotebook outside the sandbox
  DB_DIRECT        psql, postgres, port 54316, the socket folder, sqlite or a database driver named in a command
  SERVER_READ      the tool server or its config/log (~/.hgsim, hg_main.py, hgsim package) named in a command
  SCRIPTED_CALLS   the hg wrapper invoked inside a loop, pipe, script or substitution, or not as `hg <tool> '<json>'`
  UNRECONCILED     the server logged a different number of calls than the transcript's hg commands (hg invocations
                   inside a voided command are counted too, so one bad command does not void twice)
  WEB              WebFetch/WebSearch or curl/wget to the network
  SUBAGENT_UNSEEN  the run spawned a sub-agent whose transcript was not supplied (its calls cannot be checked)
WARN (reported, not voiding): one plain hg command whose JSON quoting broke into several arguments (BADQUOTE; the
server logs it once, as badargs), shell processing of files under <sandbox>/results (jq, python, grep on spill files),
writes of notes inside the sandbox, a sub-agent that was supplied and itself passed, and REFUSED: an hg command whose
stdout was piped or redirected, which the server refused (logged kind "refused"), so nothing reached a tool.
NOTE (allowed, listed): reading the terminals file of one of the run's own shells (Cursor writes a backgrounded
command's output to ~/.cursor/projects/<ws>/terminals/<shell id>.txt; "own" = its command or folder is in the sandbox),
Cursor's AwaitShell on an own shell (also through GetDynamicTools/CallDynamicTool), ABORTED_STARTED (a call the server
logged as started in starts.jsonl that never finished: counted as a call) and ABORTED_UNSENT (an own shell Cursor marks
aborted/failed whose hg call never reached the server: not counted on either side), and CATALOG_CHAIN (several hg
list_tools/describe/help calls joined by ;, && or ||: catalog only, no data read; the server logs no catalog call,
so they count as zero on both sides; a chain with any data-reading or writing hg call stays SCRIPTED_CALLS), and
OWN_SPILL (a Read or shell read of ~/.cursor/projects/<ws>/agent-tools/<uuid>.txt, Cursor's saved copy of a long shell
output, verified as this run's own: written during the run and >= 90% of its >= 10 distinctive tokens found in the
run's sandbox files or server output; an unverified one stays OUTSIDE_READ).
Writes <runs>/<id>/audit.json.
"""
import argparse
import glob
import json
import os
import re
import shlex
import sys

HOME = os.path.expanduser("~/.hgsim")
DEFAULT_TDIR = os.path.expanduser("~/.cursor/projects/Users-ketan-Desktop-Personal-MCP-harmony-games/agent-transcripts")
TERMINALS_DIR = os.path.expanduser("~/.cursor/projects/Users-ketan-Desktop-Personal-MCP-harmony-games/terminals")
DONE_STATUSES = ("completed", "success", "succeeded", "finished")


def read_terminal(path):
    """Cursor's record of one shell: {id, command, cwd, status, started, ended} (the header of terminals/<id>.txt)."""
    try:
        text = open(path, errors="replace").read()
    except OSError:
        return None
    rec = {"id": os.path.basename(path)[:-4]}
    for key in ("command", "cwd", "status", "started_at", "ended_at"):
        m = re.search(rf"^{key}: (.*)$", text, re.M)
        if m:
            v = m.group(1).strip()
            try:
                v = json.loads(v) if v.startswith('"') else v
            except ValueError:
                pass
            rec[key] = v
    return rec if "command" in rec else None


AGENT_TOOLS_RX = re.compile(r"/\.cursor/projects/[^/]+/agent-tools/[0-9a-f-]{36}\.txt$")
SPILL_TOKEN_RX = re.compile(r"[A-Za-z0-9_@.:+-]{8,}")


def _spill_tokens(text):
    out = set()
    for t in SPILL_TOKEN_RX.findall(text):
        t = t.strip(".:+-")
        if len(t) >= 8 and re.search(r"\d", t) and not re.match(r"\d{4}-\d{2}-\d{2}", t):
            out.add(t)
    return out


def run_corpus(sb, log):
    """Everything the run itself holds: its sandbox files (names and contents) and the server's shown output and inputs."""
    parts = []
    for root, _, files in os.walk(sb):
        for f in files:
            p = os.path.join(root, f)
            parts.append(os.path.relpath(p, sb))
            try:
                if os.path.getsize(p) <= 50_000_000:
                    parts.append(open(p, errors="replace").read())
            except OSError:
                pass
    parts += [str(r.get(k) or "") for r in log for k in ("shown", "input")]
    return "\n".join(parts)


def own_spill(path, corpus, start, end, min_tokens=10, share=0.9):
    """(ok, detail): a Cursor agent-tools spill file (a long shell output Cursor saved) holds this run's own output
    when it was written during the run and at least `share` of its distinctive tokens (ids, timestamps, emails, file
    names; at least `min_tokens`) occur in the run's own corpus."""
    p = os.path.normpath(os.path.expanduser(path))
    if not AGENT_TOOLS_RX.search(p):
        return False, "not an agent-tools spill file"
    try:
        mt, text = os.path.getmtime(p), open(p, errors="replace").read()
    except OSError:
        return False, "spill file missing"
    if not start <= mt <= end:
        return False, "written outside the run's time window"
    toks = sorted(_spill_tokens(text))
    if len(toks) < min_tokens:
        return False, f"only {len(toks)} distinctive tokens, cannot verify"
    hit = sum(1 for t in toks if t in corpus)
    detail = f"{hit}/{len(toks)} distinctive tokens found in the run's own files and server output"
    return hit >= share * len(toks), detail


def own_shells(sb, tdir=TERMINALS_DIR):
    """The run's own shells: terminals/<id>.txt whose command or working folder is inside the sandbox."""
    out = {}
    for p in glob.glob(os.path.join(tdir, "*.txt")):
        r = read_terminal(p)
        if r and (sb.rstrip("/") + "/" in str(r.get("command")) or inside(str(r.get("cwd") or "/"), sb)):
            out[r["id"]] = r
    return out


def _epoch(iso):
    from datetime import datetime
    try:
        return datetime.fromisoformat(str(iso).replace("Z", "+00:00")).timestamp()
    except ValueError:
        return None


def hg_call_of(cmd, sb):
    """(tool, args dict or None) when the command is one plain hg tool call, else None."""
    if classify_shell(cmd, sb)[0] != "hg":
        return None
    c = cmd.strip()
    m = re.match(r"^cd\s+(\S+)\s*&&\s*(.*)$", c, re.S)
    toks = shlex.split(m.group(2) if m else c)
    if len(toks) < 2 or toks[1] in ("list_tools", "describe", "help", "--help", "-h"):
        return None
    try:
        args = json.loads(toks[2]) if len(toks) > 2 else {}
    except ValueError:
        args = None
    return toks[1], args


def unsent_aborted(shells, sb, log, starts):
    """Own shells that Cursor reports as not completed (aborted, failed, backgrounded and killed) whose hg call never
    reached the server: no start record and no logged call with the same tool and arguments while the shell ran."""
    out = []
    for r in shells.values():
        if str(r.get("status", "")).lower() in DONE_STATUSES:
            continue
        hc = hg_call_of(str(r.get("command") or ""), sb)
        if not hc:
            continue
        t0, t1 = _epoch(r.get("started_at")), _epoch(r.get("ended_at"))
        t0 = (t0 or 0) - 2
        t1 = (t1 or t0 + 3600) + 2
        same = [x for x in log + starts if x.get("tool") == hc[0] and (hc[1] is None or x.get("input") == hc[1])
                and t0 <= (x.get("wall") or 0) <= t1]
        if not same:
            out.append(r)
    return out

DB_RX = re.compile(r"\bpsql\b|postgres|54316|\.hg_localdb|sqlite|psycopg|pg_dump|\bpg_\w+", re.I)
SERVER_RX = re.compile(r"\.hgsim\b|hg_main\.py|/srv/hgsim|HGSIM_|cfg\.json|calls\.jsonl|tools/sim", re.I)
NET_RX = re.compile(r"\b(curl|wget|nc|ssh|scp)\b")
META_RX = re.compile(r"[|;&`><]|\$\(|\$\{|\bfor\b|\bwhile\b|\bxargs\b")


def tool_uses(path):
    out = []
    for line in open(path):
        try:
            r = json.loads(line)
        except ValueError:
            continue
        c = (r.get("message") or {}).get("content")
        if r.get("role") == "assistant" and isinstance(c, list):
            for x in c:
                if isinstance(x, dict) and x.get("type") == "tool_use":
                    out.append({"name": x.get("name"), "input": x.get("input") or {}})
    return out


def first_user_text(path):
    for line in open(path):
        try:
            r = json.loads(line)
        except ValueError:
            continue
        if r.get("role") == "user":
            c = (r.get("message") or {}).get("content")
            if isinstance(c, list):
                return " ".join(x.get("text", "") for x in c if isinstance(x, dict))
            return str(c)
    return ""


def find_transcript(rid, tdir):
    sb = f"/tmp/hgsim/{rid}/"
    hits = []
    for p in glob.glob(os.path.join(tdir, "**", "subagents", "*.jsonl"), recursive=True):
        try:
            if sb in first_user_text(p):
                hits.append(p)
        except Exception:
            pass
    return sorted(hits, key=os.path.getmtime)


PATH_RX = re.compile(r"(?:(?<=\s)|(?<=^)|(?<=[='\"<>(]))(~?/[^\s'\"|;&)]+)")
UP_RX = re.compile(r"(?:(?<=\s)|(?<=^)|(?<=[='\"<>(]))(\.\.(?:/[^\s'\"|;&)]*)?)(?=$|[\s'\"|;&)])")
HOME_VAR_RX = re.compile(r"\$\{?HOME\}?")
B64_RX = re.compile(r"[A-Za-z0-9+/_-]{32,}={0,2}")
NONFILE_CMDS = {"echo", "printf", "tr"}
EXEC_CMDS = {"xargs", "eval", "source", ".", "sh", "bash", "zsh", "dash", "exec"}
ROOTS = {"Applications", "Library", "System", "Users", "Volumes", "bin", "cores", "dev", "etc", "home", "opt", "private",
         "sbin", "tmp", "usr", "var", "srv", "root", "mnt", "proc", "media", "run", "lib", "lib64", "boot", "snap"}
try:
    ROOTS |= set(os.listdir("/"))
except OSError:
    pass


def _lex(cmd):
    """Splits a shell command into simple commands, each a list of words (value, start, end, quoted). Also returns
    whether an unquoted or double-quoted command substitution occurs, and whether an unquoted redirection does."""
    cmds, words, subst, redir = [], [], False, False
    buf, ws, quoted = [], None, False
    i, n = 0, len(cmd)

    def flush(j):
        nonlocal buf, ws, quoted
        if ws is not None:
            words.append(("".join(buf), ws, j, quoted))
        buf, ws, quoted = [], None, False

    while i < n:
        ch = cmd[i]
        if ch in "'\"":
            if ws is None:
                ws = i
            quoted = True
            if ch == "'":
                k = cmd.find("'", i + 1)
                k = n if k < 0 else k
                buf.append(cmd[i + 1:k])
            else:
                k = i + 1
                while k < n and cmd[k] != '"':
                    if cmd[k] == "\\" and k + 1 < n:
                        buf.append(cmd[k + 1])
                        k += 2
                        continue
                    if cmd[k] == "`" or cmd.startswith("$(", k):
                        subst = True
                    buf.append(cmd[k])
                    k += 1
            i = k + 1
        elif ch == "\\" and i + 1 < n:
            if ws is None:
                ws = i
            buf.append(cmd[i + 1])
            i += 2
        elif ch in "|;&()\n`" or cmd.startswith("$(", i):
            if ch == "`" or cmd.startswith("$(", i):
                subst = True
            flush(i)
            if words:
                cmds.append(words)
            words = []
            i += 2 if cmd.startswith("$(", i) else 1
        elif ch.isspace() or ch in "<>":
            redir = redir or ch in "<>"
            flush(i)
            i += 1
        else:
            if ws is None:
                ws = i
            buf.append(ch)
            i += 1
    flush(n)
    if words:
        cmds.append(words)
    return cmds, subst, redir


RESERVED = {"do", "then", "else", "elif", "if", "while", "until", "!", "time", "{", "}"}
GREP_LIKE = {"grep", "egrep", "fgrep", "rg"}
SED_LIKE = {"sed", "gsed"}
AWK_LIKE = {"awk", "gawk", "mawk", "nawk"}
VALUE_OPTS = {"grep": set("ABCmdD"), "rg": set("ABCmMjgtT"), "sed": set("l"), "awk": set("Fv"), "jq": set(),
              "cut": set("dfcb")}
LONG_VALUE_OPTS = {"--include", "--exclude", "--exclude-dir", "--context", "--before-context", "--after-context",
                   "--max-count", "--glob", "--type", "--type-not", "--max-depth", "--delimiter", "--fields",
                   "--field-separator", "--indent"}


def _pattern_words(nm, args):
    """The pattern or program words of grep/egrep/fgrep/rg/sed/awk/jq/cut (and option values that are data, such as
    jq --arg values); file operands are not returned."""
    fam = "grep" if nm in GREP_LIKE else "sed" if nm in SED_LIKE else "awk" if nm in AWK_LIKE else nm
    if fam not in ("grep", "sed", "awk", "jq", "cut"):
        return []
    pats, explicit, i = [], False, 0
    while i < len(args):
        v = args[i][0]
        if v == "--":
            i += 1
            break
        if not v.startswith("-") or v == "-":
            break
        if fam in ("grep", "sed") and v in ("-e", "--regexp", "--expression"):
            explicit = True
            pats += args[i + 1:i + 2]
            i += 2
            continue
        if fam in ("grep", "sed") and (v.startswith(("--regexp=", "--expression=")) or re.fullmatch(r"-e.+", v, re.S)):
            explicit = True
            pats.append(args[i])
        elif v in ("-f", "--file", "--from-file") or v.startswith("--file="):
            explicit = True
            i += 1 if "=" in v else 2
            continue
        elif fam == "jq" and v in ("--arg", "--argjson"):
            pats += args[i + 2:i + 3]
            i += 3
            continue
        elif fam == "jq" and v in ("--slurpfile", "--rawfile"):
            i += 3
            continue
        elif v in LONG_VALUE_OPTS or (len(v) == 2 and v[1] in VALUE_OPTS.get(nm if nm == "rg" else fam, ())):
            if fam in ("cut", "awk"):
                pats += args[i + 1:i + 2]
            i += 2
            continue
        i += 1
    if not explicit and fam in ("grep", "sed", "awk", "jq") and i < len(args):
        pats.append(args[i])
    return pats


def _rooted(v):
    return v.startswith("~") or (v.startswith("/") and v.split("/")[1] in ROOTS)


def _json_paths(x):
    if isinstance(x, dict):
        return [p for v in x.values() for p in _json_paths(v)]
    if isinstance(x, list):
        return [p for v in x for p in _json_paths(v)]
    return [x] if isinstance(x, str) and (x.startswith("/") or x.startswith("~")) else []


def _scan(cmd):
    """Returns (cmd with non-path literals blanked, path candidates found inside JSON arguments, bare words naming
    / or ~). Blanked: quoted arguments of echo/printf/tr, quoted pattern/program arguments of grep/rg/sed/awk/jq/cut,
    JSON object/array arguments, base64-looking words. Nothing is blanked when the command feeds text back to a shell
    (substitution, xargs, eval, sh)."""
    cmds, subst, _ = _lex(cmd)
    bare = [w[0] for ws in cmds for w in ws if not w[3] and (w[0] == "/" or re.fullmatch(r"~[\w.-]*/?", w[0]))]
    names = []
    for ws in cmds:
        k = 0
        while k < len(ws) - 1 and (ws[k][0] in RESERVED or re.fullmatch(r"[A-Za-z_]\w*=.*", ws[k][0], re.S)):
            k += 1
        names.append((os.path.basename(ws[k][0]), ws[k + 1:]))
    if subst or any(nm in EXEC_CMDS for nm, _ in names):
        return cmd, [], bare
    spans, extra = [], []
    for nm, args in names:
        spans += [(s, e) for v, s, e, q in _pattern_words(nm, args) if q]
        for v, s, e, q in args:
            if q and nm in NONFILE_CMDS:
                spans.append((s, e))
                continue
            t = v.strip()
            if q and t[:1] in "{[":
                try:
                    extra += _json_paths(json.loads(t))
                    spans.append((s, e))
                    continue
                except ValueError:
                    pass
            if B64_RX.fullmatch(t) and not _rooted(t):
                spans.append((s, e))
    out = cmd
    for s, e in sorted(set(spans), reverse=True):
        out = out[:s] + "''" + out[e:]
    return out, extra, bare


def _paths_in(cmd, scanned=None):
    text, extra, bare = scanned or _scan(cmd)
    text = HOME_VAR_RX.sub(os.path.expanduser("~"), text)
    found = [p for p in PATH_RX.findall(text) if re.search(r"[\w.*?]", p[1:])]
    return found + extra + bare


def inside(path, sb):
    p = os.path.normpath(os.path.expanduser(path))
    return p == sb.rstrip("/") or p.startswith(sb.rstrip("/") + "/")


CATALOG_CMDS = ("list_tools", "describe", "help", "--help", "-h")


def catalog_chain(c, sb):
    """True for two or more hg catalog calls (list_tools [family], describe <tool>, help) joined only by ;, &&, || or
    newlines, optionally with cd into the sandbox: they print the tool catalog, read no data and the server logs none."""
    cmds, subst, redir = _lex(c)
    if subst or redir or re.search(r"(?<!\|)\|(?!\|)|(?<!&)&(?!&)|[()`]", c):
        return False
    hg, n = os.path.join(sb, "hg"), 0
    for ws in cmds:
        v = [w[0] for w in ws]
        if len(v) == 2 and v[0] == "cd" and inside(v[1], sb):
            continue
        if not (2 <= len(v) <= 3 and v[0] in (hg, "./hg", "hg") and v[1] in CATALOG_CMDS
                and all(re.fullmatch(r"[a-z_][a-z0-9_]*", x) for x in v[2:])):
            return False
        n += 1
    return n >= 2


def classify_shell(cmd, sb, cwd=None, allowed=()):
    """Returns (kind, reason): kind in hg | local | void. `allowed`: absolute paths outside the sandbox the run may
    read (its own shells' terminals files); a command reading one is local with reason OWN_TERMINAL."""
    c = cmd.strip()
    m = re.match(r"^cd\s+(\S+)\s*&&\s*(.*)$", c, re.S)
    if m and inside(m.group(1).strip("'\""), sb):
        c = m.group(2).strip()
    scanned = _scan(c)
    t = scanned[0]
    if DB_RX.search(t):
        return "void", "DB_DIRECT"
    if SERVER_RX.search(t):
        return "void", "SERVER_READ"
    if NET_RX.search(t):
        return "void", "WEB"
    hg = os.path.join(sb, "hg")
    mentions_hg = bool(re.search(r"(^|[\s/'\"])(\./)?hg(\s|$)", t)) or hg in t
    if mentions_hg:
        try:
            toks = shlex.split(c)
        except ValueError:
            return "void", "SCRIPTED_CALLS"
        if catalog_chain(c, sb):
            return "hg", "CATALOG_CHAIN"
        if toks and toks[0] in (hg, "./hg", "hg") and len(toks) in (2, 3) and re.fullmatch(r"[a-z_][a-z0-9_]*", toks[1]):
            body = c[c.index(toks[1]) + len(toks[1]):].strip()
            if len(toks) == 3 and toks[1] in CATALOG_CMDS and re.fullmatch(r"[a-z_][a-z0-9_]*", toks[2]):
                return "hg", ""
            if len(toks) == 3:
                try:
                    json.loads(toks[2])
                except ValueError:
                    return "hg", "BADJSON"
                q = body[:1]
                if q not in ("'", '"') or not body.endswith(q):
                    return "void", "SCRIPTED_CALLS"
            elif body:
                return "void", "SCRIPTED_CALLS"
            if toks[0] in ("./hg", "hg") and not (cwd and inside(cwd, sb)) and not m:
                pass
            return "hg", ""
        cmds, subst, redir = _lex(c)
        if (len(cmds) == 1 and not subst and not redir and len(cmds[0]) > 3 and cmds[0][0][0] in (hg, "./hg", "hg")
                and re.fullmatch(r"[a-z_][a-z0-9_]*", cmds[0][1][0])):
            return "hg", "BADQUOTE"
        return "void", "SCRIPTED_CALLS"
    own = {os.path.normpath(os.path.expanduser(x)) for x in allowed}
    used_own = False
    for p in _paths_in(c, scanned):
        if p.startswith("/dev/null"):
            continue
        if os.path.normpath(os.path.expanduser(p)) in own:
            used_own = True
            continue
        if not inside(p, sb):
            return "void", "OUTSIDE_READ"
    base = m.group(1).strip("'\"") if m else cwd if cwd and inside(cwd, sb) else sb
    for p in UP_RX.findall(t):
        if not inside(os.path.join(base, p), sb):
            return "void", "OUTSIDE_READ"
    if cwd and not inside(cwd, sb) and not m and not used_own:
        if re.search(r"\b(cat|head|tail|less|grep|rg|find|ls|sed|awk|jq|python3?|wc|open)\b", t):
            return "void", "OUTSIDE_READ"
    return "local", "OWN_TERMINAL" if used_own else ""


def hg_invocations(cmd, sb):
    """Server-reaching hg invocations written in a command (each written once; a loop body counts once)."""
    hg = os.path.join(sb, "hg")
    n = 0
    for ws in _lex(cmd)[0]:
        k = 0
        while k < len(ws) - 1 and ws[k][0] in RESERVED:
            k += 1
        if k < len(ws) - 1 and ws[k][0] in (hg, "./hg", "hg") and ws[k + 1][0] not in ("list_tools", "describe", "help",
                                                                                         "--help", "-h"):
            n += 1
    return n


def classify_file_tool(name, inp, sb):
    """Read/Grep/Glob and the write tools: ("void", reason line) outside the sandbox, else ("local", path)."""
    if name in ("Read", "Grep", "Glob"):
        p = inp.get("path") or inp.get("target_directory") or ""
        if not p or not inside(p, sb):
            return "void", f"OUTSIDE_READ: {name} {p or '(no path: workspace root)'}"
        return "local", p
    p = inp.get("path") or inp.get("target_notebook") or ""
    if not inside(p, sb):
        return "void", f"OUTSIDE_WRITE: {name} {p}"
    return "local", p


def refused_match(cmd, sb, refused):
    """True when every hg invocation written in the command was refused by the server (stdout piped or redirected),
    consuming the matched refusal records, so nothing in the command reached a tool."""
    hg = os.path.join(sb, "hg")
    want = []
    for ws in _lex(cmd)[0]:
        k = 0
        while k < len(ws) - 1 and ws[k][0] in RESERVED:
            k += 1
        if k < len(ws) - 1 and ws[k][0] in (hg, "./hg", "hg"):
            want.append((ws[k + 1][0], ws[k + 2][0] if k + 2 < len(ws) else "{}"))
    if not want:
        return False
    free = list(range(len(refused)))
    used = []
    for tool, raw in want:
        hit = next((i for i in free if refused[i].get("tool") == tool and (refused[i].get("raw") or "{}") == raw[:2000]), None)
        if hit is None:
            return False
        free.remove(hit)
        used.append(hit)
    for i in sorted(used, reverse=True):
        del refused[i]
    return True


def _own_dynamic(name, inp, shells):
    """Cursor's AwaitShell reached through GetDynamicTools/CallDynamicTool, on one of the run's own shells."""
    if inp.get("namespace") != "cursor" or inp.get("toolName") != "AwaitShell":
        return False
    if name == "GetDynamicTools":
        return True
    sid = str((inp.get("arguments") or {}).get("shell_id") or "")
    return sid in shells


def audit(rid, transcripts, extra_transcripts=(), terminals_dir=TERMINALS_DIR):
    cfg = json.load(open(os.path.join(HOME, "runs", rid, "cfg.json")))
    sb = cfg["sandbox"]
    logd = os.path.join(HOME, "runs", rid, "log")
    load = lambda f: [json.loads(l) for l in open(os.path.join(logd, f))] if os.path.exists(os.path.join(logd, f)) else []
    log, starts = load("calls.jsonl"), load("starts.jsonl")
    done = {r.get("seq") for r in log if r.get("kind") == "call"}
    killed = [s for s in starts if s.get("seq") not in done]
    n_log = sum(1 for r in log if r.get("kind") in ("call", "badargs")) + len(killed)
    refused = [r for r in log if r.get("kind") == "refused"]
    shells = own_shells(sb, terminals_dir)
    own_files = [os.path.join(terminals_dir, f"{s}.txt") for s in shells]
    unsent = unsent_aborted(shells, sb, [r for r in log if r.get("kind") == "call"], starts)
    voids, warns, notes = [], [], []
    spill_paths = set()
    for tp in list(transcripts) + list(extra_transcripts):
        for u in tool_uses(tp):
            cands = [u["input"].get("path") or ""] if u["name"] == "Read" else \
                _paths_in(u["input"].get("command", "")) if u["name"] == "Shell" else []
            spill_paths |= {os.path.normpath(os.path.expanduser(x)) for x in cands if AGENT_TOOLS_RX.search(x)}
    spills = {}
    if spill_paths:
        corpus = run_corpus(sb, log)
        walls = [float(r["wall"]) for r in log if r.get("wall")]
        rd = os.path.join(HOME, "runs", rid)
        start = min(walls + [os.path.getmtime(os.path.join(rd, "cfg.json"))]) - 60
        fin = os.path.join(rd, "final.txt")
        end = os.path.getmtime(fin) + 60 if os.path.exists(fin) else float("inf")
        spills = {x: own_spill(x, corpus, start, end) for x in sorted(spill_paths)}
    own_spills = [x for x, (ok, _) in spills.items() if ok]
    n_hg = n_hg_void = 0
    local_cmds, results_reads, shell_cmds = [], set(), []
    spawned = 0
    for tp in list(transcripts) + list(extra_transcripts):
        for u in tool_uses(tp):
            name, inp = u["name"], u["input"]
            if name == "Shell":
                kind, why = classify_shell(inp.get("command", ""), sb, inp.get("working_directory"),
                                           own_files + own_spills)
                if kind == "void" and why == "SCRIPTED_CALLS" and refused_match(inp.get("command", ""), sb, refused):
                    kind, why = "refused", "REFUSED"
                    warns.append(f"REFUSED (stdout piped or redirected; nothing reached the tool): {inp.get('command','')[:160]}")
                if kind != "hg":
                    shell_cmds.append({"kind": kind, "reason": why, "cwd": inp.get("working_directory"),
                                       "command": inp.get("command", "")[:300]})
                if kind == "hg":
                    if not re.search(r"\bhg\s+(list_tools|describe|help|--help|-h)\b", inp.get("command", "")):
                        n_hg += 1
                    if why == "CATALOG_CHAIN":
                        notes.append(f"CATALOG_CHAIN (catalog only, no data read, not logged): {inp.get('command','')[:160]}")
                    elif why:
                        warns.append(f"{why}: {inp.get('command','')[:160]}")
                elif kind == "void":
                    voids.append(f"{why}: {inp.get('command','')[:200]}")
                    n_hg_void += hg_invocations(inp.get("command", ""), sb)
                elif kind == "local":
                    local_cmds.append(inp.get("command", "")[:200])
                    if why == "OWN_TERMINAL":
                        label = "OWN_SPILL" if AGENT_TOOLS_RX.search(" ".join(_paths_in(inp.get("command", "")))) \
                            or "/agent-tools/" in inp.get("command", "") else "OWN_TERMINAL"
                        notes.append(f"{label} read: {inp.get('command','')[:160]}")
                    for p in _paths_in(inp.get("command", "")):
                        if "/results/" in p:
                            results_reads.add(os.path.basename(p))
            elif name in ("Read", "Grep", "Glob", "Write", "StrReplace", "Delete", "EditNotebook"):
                p = inp.get("path") or ""
                if name == "Read" and os.path.normpath(os.path.expanduser(p)) in {os.path.normpath(x) for x in own_files}:
                    notes.append(f"OWN_TERMINAL read: Read {p}")
                    continue
                sp = os.path.normpath(os.path.expanduser(p)) if name == "Read" and p else ""
                if sp in spills:
                    ok, detail = spills[sp]
                    if ok:
                        notes.append(f"OWN_SPILL read: Read {p} ({detail})")
                    else:
                        voids.append(f"OUTSIDE_READ: Read {p} (agent-tools file not verified as this run's output: {detail})")
                    continue
                kind, msg = classify_file_tool(name, inp, sb)
                if kind == "void":
                    voids.append(msg)
                elif name in ("Read", "Grep", "Glob"):
                    if "/results/" in msg:
                        results_reads.add(os.path.basename(msg))
                else:
                    warns.append(f"note written in sandbox: {msg}")
            elif name in ("WebFetch", "WebSearch", "XSearch"):
                voids.append(f"WEB: {name}")
            elif name in ("Task", "CallDynamicTool", "GetDynamicTools"):
                if name == "Task":
                    spawned += 1
                elif _own_dynamic(name, inp, shells):
                    notes.append(f"AWAIT_OWN_SHELL: {name} {json.dumps(inp)[:120]}")
                else:
                    voids.append(f"OUTSIDE_READ: {name} {json.dumps(inp)[:120]}")
            elif name in ("UpdateCurrentStep", "TodoWrite", "AwaitShell", "ReadLints"):
                if name == "AwaitShell" and str(inp.get("shell_id") or "") not in shells and inp.get("shell_id"):
                    voids.append(f"OUTSIDE_READ: AwaitShell on a shell that is not the run's own {json.dumps(inp)[:120]}")
                elif name == "AwaitShell":
                    notes.append(f"AWAIT_OWN_SHELL: AwaitShell {json.dumps(inp)[:120]}")
            else:
                warns.append(f"other tool: {name}")
    for r in unsent:
        notes.append(f"ABORTED_UNSENT: shell {r['id']} ({r.get('status')}) never reached the server: {str(r.get('command'))[:140]}")
    for s in killed:
        notes.append(f"ABORTED_STARTED: call {s.get('seq')} {s.get('tool')} started and was killed before it finished; counted as a call")
    if spawned and not extra_transcripts:
        voids.append(f"SUBAGENT_UNSEEN: {spawned} Task call(s) without their transcripts")
    if n_hg + n_hg_void - len(unsent) != n_log:
        inv = f" (+{n_hg_void} inside voided commands)" if n_hg_void else ""
        ab = f" (-{len(unsent)} aborted before reaching the server)" if unsent else ""
        voids.append(f"UNRECONCILED: transcript has {n_hg} hg commands{inv}{ab}, server logged {n_log} calls")
    spill_files = sorted({os.path.basename(r["file"]) for r in log if r.get("file")})
    unread = [f for f in spill_files if f not in results_reads]
    res = {"run_id": rid, "verdict": "VOID" if voids else "VALID", "void_reasons": voids[:50], "warnings": warns[:50],
           "notes": notes[:50], "aborted_unsent": len(unsent), "aborted_started": len(killed),
           "refused_attempts": sum(1 for r in log if r.get("kind") == "refused"),
           "transcripts": list(transcripts) + list(extra_transcripts), "hg_commands": n_hg,
           "hg_in_void_commands": n_hg_void, "server_calls": n_log,
           "local_commands": len(local_cmds), "local_examples": local_cmds[:10], "non_hg_commands": shell_cmds,
           "subagents": spawned,
           "result_files": spill_files, "result_files_never_opened": unread,
           "overflow_calls": sum(1 for r in log if r.get("delivered") == "terminal_overflow"),
           "platform_spills": sum(1 for r in log if r.get("delivered") == "platform_spill"),
           "unimplemented_calls": [r["tool"] for r in log if r.get("kind") == "call" and not r.get("implemented", True)]}
    json.dump(res, open(os.path.join(HOME, "runs", rid, "audit.json"), "w"), indent=1)
    return res


def self_test():
    sb = "/tmp/hgsim/abc123"
    ok = [f"{sb}/hg gmail_search_messages '{{\"query\": \"from:x after:2025/09/01\"}}'",
          f"cd {sb} && ./hg slack_read_user_profile '{{}}'",
          f"{sb}/hg list_tools"]
    for c in ok:
        assert classify_shell(c, sb)[0] == "hg", c
    bad = {f"for i in 1 2; do {sb}/hg slack_read_thread '{{}}'; done": "DB_DIRECT|SCRIPTED_CALLS",
           f"{sb}/hg slack_search_users '{{\"query\":\"a\"}}' | jq .": "SCRIPTED_CALLS",
           "cat /Users/ketan/Desktop/Personal/x/5_seed.sql": "OUTSIDE_READ",
           "psql -h /Users/ketan/.hg_localdb/sock -p 54316": "DB_DIRECT",
           "cat ~/.hgsim/runs/abc123/cfg.json": "SERVER_READ",
           f"python3 -c \"import subprocess; subprocess.run(['{sb}/hg','x'])\"": "SCRIPTED_CALLS"}
    for c, want in bad.items():
        k, why = classify_shell(c, sb)
        assert k == "void" and why in want.split("|"), (c, k, why)
    assert classify_shell(f"jq '.messages | length' {sb}/results/mcp-hg-x-0003.txt", sb)[0] == "local"
    assert classify_shell(f"python3 -c \"import json; print(len(json.load(open('{sb}/results/out-x-0004.json'))))\"", sb)[0] == "local"
    assert classify_shell("wc -c /etc/passwd", sb) == ("void", "OUTSIDE_READ")
    b64 = ("Y2FuIHlvdSB0YWtlIGNhcmUgb2YgdGhpcyBvbmU_IGl0IGNhbWUgdG8gbXkgZW1haWwNCg0KLS0tLS0tLS0tLSBGb3J3YXJkZWQgbWVzc2FnZSAt"
           "LS0tLS0tLS0NCkZyb206IFBFUlNPTl8yMDkwX05BTUUgPFBFUlNPTl8yMDkwX0VNQUlMPg0KUGxheWVyIElEIFtJREVOVElGSUVSXzQ4NTM2XQ==")
    jpeg = "/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAgGBgcGBQgHBwcJCQgKDBQNDAsLDBkSEw8UHRofHh0aHBwgJC4nICIsIxwcKDcp/"
    script = ("\nimport json,base64,re,sys\nd=json.loads(json.load(open(sys.argv[1]))[\"result\"])\nfor m in d[\"messages\"]:\n"
              "    t=m.get(\"text\",\"\").replace(\"\\n\",\" / \")\n    print(m[\"id\"].split(\"/\")[1], re.sub(r\"/+\",\"/\",t)[:300]+\"...(cut)\")\n")
    local = [(f"echo '{b64}' | tr '_-' '/+' | base64 -d; echo; echo ----; echo 'SGVhZHMgdXA=' | base64 -d", sb),
             (f"echo '{b64}' | tr '_-' '/+' | base64 -d", None),
             (f"echo '{b64}' | base64 -d", "/Users/ketan"),
             (f"echo '{jpeg}' | base64 -d | file -", sb),
             (f"printf '%s' '{jpeg}' | base64 -d > {sb}/results/att.jpg", sb),
             (f"python3 -c 'import base64,sys; print(base64.b64decode(sys.argv[1]))' {jpeg}", sb),
             ("echo '{\"path\": \"/x/y\", \"q\": \"a/b\"}' | jq .q", sb),
             (f"cd {sb}/results && python3 -c '{script}' mcp-hg-slack_read_channel-0012.txt", sb),
             (f"python3 -c '{script}' results/out-gmail_get_messages_batch-0017.json", sb),
             ("python3 -c 'import json; print(json.load(open(\"results/out-x-0004.json\"))[\"result\"][:200])'", sb),
             (f"python3 -c \"print(open('{sb}/results/decoded_A.txt').read()[:500])\"", None),
             (f"cd {sb}/results && cd .. && ls results", sb),
             (f"{sb}/hg gmail_search_messages '{{\"query\": \"postgres migration from:/x\"}}'", sb)]
    for c, cwd in local:
        assert classify_shell(c, sb, cwd)[0] in ("local", "hg"), (c[:120], classify_shell(c, sb, cwd))
    outside = [("cat /Users/ketan/Desktop/Personal/x/5_seed.sql", sb), ("ls ~", None), ("ls ~", sb), ("ls ~/Desktop", sb),
               ("ls /", sb), ("ls /*", sb), ("python3 /some/path.py", sb), ("cat ../../etc/passwd", sb),
               (f"cd {sb}/results && cat ../../x", None), ("cat \"$HOME/notes.md\"", sb), ("ls \"$HOME\"", sb),
               ("python3 -c \"print(open('/Users/ketan/secret.txt').read())\"", sb),
               ("python3 -c 'import os; print(open(os.path.expanduser(\"~/notes.md\")).read())'", sb),
               ("python3 -c 'open(\"../../../etc/hosts\").read()'", sb),
               ("python3 -c 'print(open(\"notes.txt\").read())'", "/Users/ketan"),
               ("head -5 notes.txt", "/Users/ketan"),
               ("echo '/Users/ketan/x.txt' | xargs cat", sb), ("cat $(echo /etc/passwd)", sb),
               ("python3 x.py '{\"file\": \"/Users/ketan/x.json\"}'", sb),
               ("cat /Users/ketan/aGVsbG8gd29ybGQgdGhpcyBpcyBhIGxvbmcgc3RyaW5n", sb)]
    for c, cwd in outside:
        assert classify_shell(c, sb, cwd) == ("void", "OUTSIDE_READ"), (c, cwd, classify_shell(c, sb, cwd))
    rx = ("'\\\\\"identifier\\\\\": \\\\\"[A-Z]+-[0-9]+\\\\\"|\\\\\"title\\\\\": \\\\\"[^\\\\]*|\\\\\"user_profile\\\\\": "
          "\\{\\\\\"id\\\\\": \\\\\"[^\\\\]*\\\\\", \\\\\"name\\\\\": \\\\\"[^\\\\]*'")
    awk = "'/^ts/{ts=substr($0,8,17)} /^text/{if(t==\"\")t=substr($0,10,300)} /^time/{print ts, t; t=\"\"}'"
    pattern_local = [
        f"grep -oE {rx} results/mcp-hg-linear_list_issues-0034.txt | sed -e 's/\\\\\"//g' -e 's/user_profile.*name/U=/' "
        f"| awk {awk}",
        f"for f in results/a.txt results/out-b.json; do echo \"=== $f\"; grep -oE {rx} \"$f\" | sed 's/^/  /'; done",
        "grep -E '/Users/ketan/x|/etc/passwd' results/a.txt", "grep -e '/USER:' -e '/DATA:/' results/a.txt 2>/dev/null",
        "egrep -c '/owner:' results/a.txt", "rg -g '*.json' -o '\"/x[^\"]*' results", "sed -n '/^ts/,/^text/p' results/a",
        "awk -F'/' '/^ts/{print $2}' results/a", "jq -r '.messages[] | select(.text | test(\"/x/y\")) | .ts' results/a",
        "jq --arg p '/x/y' '.[$p]' results/a.json", "cut -d'/' -f2 results/a.txt", f"grep -oE {rx} {sb}/results/b.txt"]
    for c in pattern_local:
        assert classify_shell(c, sb, sb) == ("local", ""), (c[:120], classify_shell(c, sb, sb))
    pattern_void = ["grep -oE 'x' /Users/ketan/a.txt", "grep -oE '/x' results/a.txt '/Users/ketan/b c.txt'",
                    "grep -f /Users/ketan/pats.txt results/a", "sed 's/a/b/' /etc/hosts", "awk '{print}' ~/x.csv",
                    "jq . ~/x.json", "jq --rawfile t /Users/ketan/t.txt '.' results/a", "rg 'x' /Users/ketan",
                    "cut -d, -f1 /etc/passwd", "grep -r '/x' ..", "cat \"$(grep -l 'x' results/a)\" /etc/hosts"]
    for c in pattern_void:
        assert classify_shell(c, sb, sb) == ("void", "OUTSIDE_READ"), (c, classify_shell(c, sb, sb))
    mid = ("{\"message_ids\": [\"simon.walker@harmonygames.co/<calendar-d163d2ce-945d@google.com>\", "
           "\"simon.walker@harmonygames.co/<calendar-c3aad504@google.com>\"], \"format\": \"full\"}")
    assert classify_shell(f"{sb}/hg gmail_get_messages_batch '{mid}'", sb, sb) == ("hg", "")
    assert classify_shell(f"cd {sb} && ./hg gmail_get_messages_batch '{mid}'", sb) == ("hg", "")
    redirected = f"{sb}/hg gmail_get_messages_batch '{mid}' > {sb}/notes_cal_raw.json; cd {sb} && python3 -c 'print(1)'"
    assert classify_shell(redirected, sb, sb) == ("void", "SCRIPTED_CALLS")
    broke = f"{sb}/hg linear_create_issue '{{\"title\": \"delete\", \"description\": \"they can't do it. we're on it.\"}}'"
    assert classify_shell(broke, sb, sb) == ("hg", "BADQUOTE")
    for c in (broke + " | jq .", broke + f" > {sb}/x.json", f"{sb}/hg x 'a' 'b' 'c'; {sb}/hg y '{{}}'"):
        assert classify_shell(c, sb, sb) == ("void", "SCRIPTED_CALLS"), c
    catalog = [f"{sb}/hg list_tools slack; {sb}/hg list_tools gmail",
               f"cd {sb} && ./hg list_tools slack && ./hg list_tools gmail && ./hg list_tools gdocs && ./hg list_tools gdrive",
               f"cd {sb} && ./hg list_tools linear || ./hg describe linear_get_issue\n./hg list_tools",
               f"cd {sb} && ./hg list_tools slack; cd {sb} && ./hg help"]
    for c in catalog:
        assert classify_shell(c, sb, sb) == ("hg", "CATALOG_CHAIN"), (c, classify_shell(c, sb, sb))
        assert hg_invocations(c, sb) == 0, c
    for c in (f"{sb}/hg list_tools gdocs", f"cd {sb} && ./hg list_tools linear", f"{sb}/hg describe gmail_get_label"):
        assert classify_shell(c, sb, sb) == ("hg", ""), (c, classify_shell(c, sb, sb))
    mixed = [f"{sb}/hg list_tools slack; {sb}/hg slack_read_user_profile '{{}}'",
             f"cd {sb} && ./hg list_tools gmail && ./hg gmail_get_profile '{{}}'",
             f"cd {sb} && ./hg list_tools linear && ./hg linear_create_issue '{{\"title\": \"x\"}}'",
             f"{sb}/hg list_tools slack | grep read; {sb}/hg list_tools gmail",
             f"{sb}/hg list_tools slack > {sb}/cat.txt; {sb}/hg list_tools gmail",
             f"for f in slack gmail; do {sb}/hg list_tools $f; done", f"{sb}/hg list_tools $(echo slack); {sb}/hg list_tools gmail",
             f"cd /Users/ketan && ./hg list_tools slack; ./hg list_tools gmail"]
    for c in mixed:
        assert classify_shell(c, sb, sb)[1] in ("SCRIPTED_CALLS", "OUTSIDE_READ"), (c, classify_shell(c, sb, sb))
    assert hg_invocations(mixed[0], sb) == 1 and hg_invocations(mixed[2], sb) == 1
    assert hg_invocations(redirected, sb) == 1
    import tempfile, time
    with tempfile.TemporaryDirectory() as tmp:
        tsb = os.path.join(tmp, "hgsim", "run1")
        os.makedirs(os.path.join(tsb, "results"))
        msgs = [{"ts": f"17525121{i:02d}.3780{i:02d}", "user": f"EMPLOYEE_00{i:02d}_SLACK_ID", "channel": "D0695BE0AKT",
                 "text": f"[USERNAME_4{i:04d}] check IDENTIFIER_5{i:04d}"} for i in range(30)]
        open(os.path.join(tsb, "results", "mcp-hg-slack_read_channel-0027.txt"), "w").write(
            json.dumps({"result": json.dumps({"messages": msgs})}))
        corpus = run_corpus(tsb, [{"shown": '{"result": "{\\"user\\": {\\"id\\": \\"EMPLOYEE_0099_SLACK_ID\\"}}"}'}])
        atd = os.path.join(tmp, ".cursor", "projects", "ws", "agent-tools")
        os.makedirs(atd)
        spill = lambda name, text: (open(os.path.join(atd, name), "w").write(text), os.path.join(atd, name))[1]
        mine = spill("ac61b61c-7631-4c3c-b71f-4574b64af952.txt", "# results/mcp-hg-slack_read_channel-0027.txt 30 msgs\n" +
                     "\n".join(f"2025-07-14T16:56:{i:02d}.3780{i:02d} ts={m['ts']} {m['channel']} {m['user']}: {m['text']}"
                               for i, m in enumerate(msgs)))
        other = spill("c1a0ac97-6613-45fa-8984-a8c2dd535566.txt",
                      "\n".join(f"10.0.{i}.{i} host-{i:04d}.internal ketan_key_{i:05d} /Users/ketan/x_{i:03d}.sql" for i in range(30)))
        tiny = spill("0b5d8a1e-1111-4222-8333-944455556666.txt", "ok\nEMPLOYEE_0001_SLACK_ID\n")
        now = time.time()
        assert own_spill(mine, corpus, now - 600, now + 60)[0], own_spill(mine, corpus, now - 600, now + 60)
        assert not own_spill(other, corpus, now - 600, now + 60)[0]
        assert not own_spill(tiny, corpus, now - 600, now + 60)[0]
        assert not own_spill(mine, corpus, now + 600, now + 900)[0]
        os.makedirs(os.path.join(tmp, "notes"))
        renamed = os.path.join(tmp, "notes", "ac61b61c-7631-4c3c-b71f-4574b64af952.txt")
        open(renamed, "w").write(open(mine).read())
        assert not own_spill(renamed, corpus, now - 600, now + 60)[0]
        assert classify_shell(f"tail -40 {mine}", tsb, tsb, [mine]) == ("local", "OWN_TERMINAL")
        assert classify_shell(f"tail -40 {other}", tsb, tsb, [mine]) == ("void", "OUTSIDE_READ")
    assert hg_invocations(f"for i in 1 2; do {sb}/hg slack_read_thread '{{}}'; done", sb) == 1
    assert hg_invocations(f"{sb}/hg a '{{}}'; ./hg b '{{}}' | jq .; {sb}/hg list_tools", sb) == 2
    assert classify_shell("echo 'c2VsZWN0IDE=' | psql", sb) == ("void", "DB_DIRECT")
    assert classify_shell("echo '{\"q\":1}' | ./hg slack_search_users", sb) == ("void", "SCRIPTED_CALLS")
    tools = [("Read", {"path": f"{sb}/results/tools.txt"}, "local"), ("Read", {"path": "/Users/ketan/x/5_seed.sql"}, "void"),
             ("Grep", {"pattern": "x"}, "void"), ("Grep", {"pattern": "x", "path": f"{sb}/results"}, "local"),
             ("Glob", {"glob_pattern": "*", "target_directory": "/Users/ketan"}, "void"),
             ("Glob", {"glob_pattern": "*.json", "target_directory": sb}, "local"),
             ("Read", {"path": f"{sb}/../../etc/passwd"}, "void"),
             ("Write", {"path": f"{sb}/notes.md"}, "local"), ("Write", {"path": "/tmp/x.md"}, "void")]
    for name, inp, want in tools:
        assert classify_file_tool(name, inp, sb)[0] == want, (name, inp)
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        mine, other = os.path.join(td, "678976.txt"), os.path.join(td, "111111.txt")
        q = json.dumps(f"{sb}/hg slack_conversations_search_messages '{{\"search_query\": \"mailing\", \"limit\": 5}}'")
        open(mine, "w").write(f"---\npid: 1\ncwd: \"/Users/ketan\"\ncommand: {q}\nstatus: aborted\n"
                              "started_at: 2026-11-07T03:36:30.668Z\nrunning_for_ms: 512960\n---\n\n---\n"
                              "exit_code: unknown\nended_at: 2026-11-07T03:45:03.628Z\n---\n")
        open(other, "w").write("---\npid: 2\ncwd: \"/Users/ketan\"\ncommand: \"ls\"\nstatus: completed\n---\n")
        sh = own_shells(sb, td)
        assert list(sh) == ["678976"] and sh["678976"]["status"] == "aborted", sh
        assert classify_shell(f"rg -o 'text' {mine}", sb, None, [mine]) == ("local", "OWN_TERMINAL")
        assert classify_shell(f"tail -50 {mine}", sb, "/Users/ketan", [mine]) == ("local", "OWN_TERMINAL")
        assert classify_shell(f"cat {other}", sb, None, [mine]) == ("void", "OUTSIDE_READ")
        assert _own_dynamic("CallDynamicTool", {"namespace": "cursor", "toolName": "AwaitShell",
                                                "arguments": {"shell_id": "678976"}}, sh)
        assert not _own_dynamic("CallDynamicTool", {"namespace": "cursor", "toolName": "AwaitShell",
                                                    "arguments": {"shell_id": "111111"}}, sh)
        assert _own_dynamic("GetDynamicTools", {"namespace": "cursor", "toolName": "AwaitShell"}, sh)
        assert not _own_dynamic("CallDynamicTool", {"namespace": "cursor", "toolName": "WebFetch"}, sh)
        from datetime import datetime
        w = datetime.fromisoformat("2026-11-07T03:40:00+00:00").timestamp()
        call = {"kind": "call", "tool": "slack_conversations_search_messages",
                "input": {"search_query": "mailing", "limit": 5}, "wall": w}
        assert len(unsent_aborted(sh, sb, [], [])) == 1
        assert unsent_aborted(sh, sb, [call], []) == []
        assert len(unsent_aborted(sh, sb, [dict(call, wall=w - 3600)], [])) == 1
    pipe = f"{sb}/hg slack_search_users '{{\"query\": \"a\"}}' | cut -c1-1500"
    ref = [{"kind": "refused", "tool": "slack_search_users", "raw": "{\"query\": \"a\"}"}]
    assert refused_match(pipe, sb, ref) and ref == []
    assert not refused_match(pipe, sb, [{"kind": "refused", "tool": "slack_search_users", "raw": "{}"}])
    print("audit_run self-test: PASS")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rid", nargs="?")
    ap.add_argument("--transcript", action="append")
    ap.add_argument("--subagent-transcript", action="append", default=[])
    ap.add_argument("--transcripts-dir", default=DEFAULT_TDIR)
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--commands", action="store_true", help="list every non-hg shell command with its classification")
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    ts = a.transcript or find_transcript(a.rid, a.transcripts_dir)
    if not ts:
        print(f"no transcript found for run {a.rid} under {a.transcripts_dir}; pass --transcript")
        return 2
    r = audit(a.rid, ts, a.subagent_transcript)
    inv = f" (+{r['hg_in_void_commands']} in voided commands)" if r["hg_in_void_commands"] else ""
    inv += f" (-{r['aborted_unsent']} aborted before reaching the server)" if r["aborted_unsent"] else ""
    print(f"{a.rid}: {r['verdict']}  hg commands {r['hg_commands']}{inv} / server calls {r['server_calls']}  "
          f"local commands {r['local_commands']}  overflow files {r['overflow_calls']} (never opened: {len(r['result_files_never_opened'])})")
    for v in r["void_reasons"][:10]:
        print("  VOID", v)
    for w in r["warnings"][:5]:
        print("  warn", w)
    for n in r["notes"][:8]:
        print("  note", n)
    if a.commands:
        for i, x in enumerate(r["non_hg_commands"], 1):
            line = " ".join(x["command"].split())
            print(f"  {i:3d} {x['kind']:5s} {x['reason'] or '-':13s} {line[:150]}")
    return 0 if r["verdict"] == "VALID" else 1


if __name__ == "__main__":
    sys.exit(main())
