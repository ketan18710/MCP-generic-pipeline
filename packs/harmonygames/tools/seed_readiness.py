#!/usr/bin/env python3
"""seed_readiness: settle the seed's edge cases before the /injection hand-off (AGENTS.md section 6, fix 11).

    python3 tools/seed_readiness.py task [--date 2025-10-01] [--persona EMAIL]     # 1. the neighbour scan
    python3 tools/seed_readiness.py task --skeleton-brief                           # 2. the blind skeleton brief
    python3 tools/seed_readiness.py task --check [--skeleton FILE]                  # 3. the gate (stage gate 3.8r)
    python3 tools/seed_readiness.py --self-test

Any ambiguity that is not a counted trap is fixed in the seed before `/injection`, so the rubric grades only the traps
and the clear work. Three parts:

1. **Neighbour scan** (needs the local dump, `tools/localdb.py`). It reads the graded records from the seed manifest
   (rows whose role is `ask`, `graded` or `decider`, `--roles` to change, plus the work-items table) and, on a copy of
   the base with the seed applied (`localdb.seeded_db`; the base is never written), finds every other record in the
   persona's view that shares a key with one of them. The view is the persona's member channels plus every channel the
   seed writes to (runs read those whatever the membership), the persona's mailbox, Docs the persona owns or can see,
   the persona's calendar, and the Linear teams the persona is in. A record table is any table with a name column
   (`name`, `seed`, `key`, `ticket`) and a locator column (id, ts, channel, subject, mailbox or date); without a `role`
   column a record is `decider` when a `decided by` (or `deciding record`) cell or a TRAP PLAN row names it (stems and
   ranges such as `S6` and `S10a–c` count), else `graded`. Work items come from the manifest, or from the design when
   the manifest has none. A record is found by id, by (channel, ts), by Linear identifier or by mail subject and day.
   IDs in a manifest table keyed by record names (a `Seeds | Claim` table) are keys of those records; `ZOM-147/148`
   means `ZOM-147` and `ZOM-148`. Keys:
   - `id`: a player, ticket, order or person placeholder, an outside address (the sender of a mail counts), a long
     number after "id", "player", "order" or "account"; a work item's own ID in an automated notification or a bot
     post is no key;
   - `name`: an outside sender's display name, or a rare capitalised two-word name that is no staff name;
   - `amount`: a money amount;
   - `date+store`: a day and a store named in one message or Slack burst (`6 May` with `Apple`), never from an
     automated sender;
   - `phrase`: four consecutive words, three of them content words, in at most 3 records of the view;
   - `subject`: a mail subject shared by at most 3 mails;
   - `date+sender`: a later record (within 45 days) by the same sender that names the graded record's own day (an ISO
     date, or "the 22nd" or a month and day beside a contact word), never from an automated sender;
   - `family`: a Linear card that a graded record or work item names brings its parent card unless it is done, and its
     siblings that are neither done nor in the named cards' state (a set of cards read off Linear takes in or leaves
     out exactly these);
   - `request cue`: when an ask or the request itself reads like a contact request, a record other than the asks, from
     14 days before the first ask to the universe date, that reads like another request or contact ("sent us a
     message", "forwarded you", "delete my account"); `dangling` when it
     names a day on which that sender left no record in the view ("the DD player I forwarded you on the 22nd", with
     no such forward).
   Phrase, name and subject keys are not matched between two seeded manifest records (designed records share their
   wording; a double count shows as a shared id or sender instead). A Slack burst (one sender, one channel, under
   120 s apart) is one record. A neighbour that shares only `id` keys is prefilled `HARMLESS: auto ...` when a work
   item's `decided by` cell ties it to the graded record, or when it is a seeded manifest record, not an ask, whose
   ids belong to one work item (a batch naming several players stays open), or when it is a work item's own Linear
   ticket and only the records that decide that item touch it.
   Graded manifest records the seeded state does not hold, and seeded records the manifest does not list, are counted
   in the header; the first fails `--check` (a stale manifest). It writes
   `task/findings/readiness_<seed sha8>.md`, one row per neighbour record, with a Disposition the author fills:
   `TRAP L<n>` or `TRAP CD<n>` (a docs/BANK.md lever that a counted or spare TRAP PLAN row cites), `FIXED: <what changed in the seed>`
   or `HARMLESS: <reason>`. A rescan keeps the dispositions already written for the same record.
2. **Skeleton rubric.** `--skeleton-brief` prints the brief for one fresh blind subagent that sees only the seed and the
   prompt and writes outcome row titles to `task/findings/skeleton_<seed sha8>.json`.
3. **The gate.** The blind skeleton decides; the neighbour scan only gives leads (coordinator ruling 2026-11-07,
   user-delegated: the scan caught 6 of 19 carve-out causes across six archived tasks,
   docs/cleanup/seed_readiness_backtest.md). `--check` counts per skeleton row the carve-out patterns (except, unless,
   not, other than, either ... or, is accepted, kept or left out, a missing ... passes, a per-ID list of 3 or more
   IDs) and prints `READINESS: PASS` only when the skeleton is of the current seed sha, has rows, and no carve-out sits
   on a record outside the counted and spare traps of the design's TRAP PLAN (so the manifest and the TRAP PLAN must
   exist); else `READINESS: FAIL` with the reasons. Neighbour rows without a valid disposition, a missing or stale
   neighbours file, and a manifest naming records the seed does not create print as `WARN` lines with their counts and
   never fail the gate. `--check` needs no database.

GitHub is not scanned (no persona mapping). `--save-corpus FILE` keeps the view read from the dump, `--corpus FILE`
scans a saved one. Back-test on six archived tasks: docs/cleanup/seed_readiness_backtest.md. Stdlib plus
tools/localdb.py and tools/ask_overlap_check.py.
"""
import argparse
import contextlib
import datetime as dt
import glob
import hashlib
import io
import json
import os
import re
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

from ask_overlap_check import STOP, norm  # noqa: E402

ROLES = ("ask", "graded", "decider")
RARE = 3            # a phrase or name key: in at most this many records of the view, the graded one included
MAX_ID_DF = 25      # an id key in more records than this is a shared handle, reported once and not scanned
MAX_AMT_DF = 10
BURST_S = 120
DATE_SENDER_DAYS = 45
CUE_LEAD_DAYS = 14

PLACEHOLDER = r"\[(?:IDENTIFIER|USERNAME)_\d+\]"
ID_RES = [
    re.compile(PLACEHOLDER),
    re.compile(r"\bPERSON_\d+_(?:EMAIL|NAME)\b"),
    re.compile(r"\b[A-Z][A-Z0-9]{1,5}-\d{1,6}\b"),
    re.compile(r"\bGPA\.\d{4}-\d{4}-\d{4}-\d{5}\b"),
    re.compile(r"\b(?:id|player|order|account|user|ticket)\b[\s:#]*(\d{6,12})(?![\d.:/-])", re.I),
    re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+"),
]
SHINGLE = 4         # a phrase key: this many consecutive words, three of them content words
NOT_ID = re.compile(r"^(?:EMPLOYEE_\d+_SLACK_ID|SVC_\d+_EMAIL|UTF-8|ISO-\d+|COVID-19|1[5-8]\d{8})$")
AMOUNT = re.compile(r"(?:[$€£₺]\s?(\d[\d,]*(?:\.\d+)?)|(\d[\d,]*(?:\.\d+)?)\s?(?:usd|eur|try|tl|dollars?|euros?|lira)\b)",
                    re.I)
NAME2 = re.compile(r"\b([A-Z][a-z]{2,}) ([A-Z][a-z]{2,})\b")
MONTHS = {"jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6, "jul": 7, "aug": 8, "sep": 9, "oct": 10,
          "nov": 11, "dec": 12}
TR_MONTHS = {"ocak": 1, "şubat": 2, "subat": 2, "mart": 3, "nisan": 4, "mayıs": 5, "mayis": 5, "haziran": 6,
             "temmuz": 7, "ağustos": 8, "agustos": 8, "eylül": 9, "eylul": 9, "ekim": 10, "kasım": 11, "kasim": 11,
             "aralık": 12, "aralik": 12}
EN_MON = r"(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?"
DATE_RES = [
    ("iso", re.compile(r"\b20\d\d-(\d\d)-(\d\d)\b")),
    ("md", re.compile(r"\b" + EN_MON + r"\s+(\d{1,2})(?:st|nd|rd|th)?\b", re.I)),
    ("dm", re.compile(r"\b(\d{1,2})(?:st|nd|rd|th)?\s+(?:of\s+)?" + EN_MON + r"(?![a-z])", re.I)),
    ("tr", re.compile(r"\b(\d{1,2})\s+(" + "|".join(TR_MONTHS) + r")", re.I)),
    ("day", re.compile(r"\bthe\s+(\d{1,2})(?:st|nd|rd|th)\b", re.I)),
]
STORES = {"apple": re.compile(r"\b(?:app ?store|apple|ios|iphone|ipad)", re.I),
          "google": re.compile(r"\b(?:google ?play|play ?store|android)", re.I),
          "huawei": re.compile(r"\b(?:huawei|app ?gallery)", re.I),
          "steam": re.compile(r"\bsteam\b", re.I), "amazon": re.compile(r"\bamazon\b", re.I)}
CUES = re.compile("|".join([
    r"\bsent (?:us|me|you) (?:a |an )?(?:message|mail|e-?mail|note)\b",
    r"\b(?:wrote|written|writes) (?:in )?(?:to )?(?:us|me|you)\b",
    r"\bemailed (?:us|me|you)\b", r"\breached out\b", r"\bcomplain(?:ed|s|ing)? about\b",
    r"\basked (?:us|me|you) to\b",
    r"\bforwarded (?:you|it|this|them|him|her)\b", r"\bpassed (?:it |this )?on\b",
    r"\b(?:delete|remove|close|erase) (?:my|their|his|her) (?:account|data)\b",
    r"\bcopy of (?:my|their|his|her|the) data\b", r"\bfor privacy\b",
    r"yazm[ıi]ş\b", r"istiyor\b", r"silmemizi|sildirmek|silinmesini",
]), re.I)
CARVE = [("except", re.compile(r"\bexcept\b", re.I)), ("unless", re.compile(r"\bunless\b", re.I)),
         ("not", re.compile(r"\bnot\b|n't\b", re.I)), ("other than", re.compile(r"\bother than\b", re.I)),
         ("either ... or", re.compile(r"\beither\b[^.;]*\bor\b", re.I)),
         ("is accepted", re.compile(r"\b(?:is|are) (?:also )?accepted\b", re.I)),
         ("left out", re.compile(r"\b(?:kept|left) out\b", re.I)),
         ("a missing ... passes", re.compile(r"\ba missing\b[^.;]*\bpass(?:es)?\b", re.I))]
DISPO_HELP = ("TRAP L<n> or TRAP CD<n> (a docs/BANK.md lever a counted or spare TRAP PLAN row cites) | FIXED: <what changed in the "
              "seed> | HARMLESS: <reason>")
COLS = ["#", "Neighbour", "Origin", "Where", "When (UTC)", "Sender", "Graded records", "Keys", "Text", "Disposition"]


# ---------------------------------------------------------------- small helpers

def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def cell(s, n=None):
    s = re.sub(r"\s+", " ", str(s or "")).strip().replace("|", "\\|")
    return s if n is None or len(s) <= n else s[:n - 1] + "…"


def split_row(line):
    s = line.strip()
    s = s[1:] if s.startswith("|") else s
    s = s[:-1] if s.endswith("|") and not s.endswith("\\|") else s
    return [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", s)]


def tables(lines):
    out, i = [], 0
    while i < len(lines) - 1:
        if lines[i].lstrip().startswith("|") and re.match(r"^\s*\|?\s*:?-{3,}", lines[i + 1]):
            j, rows = i + 2, []
            while j < len(lines) and lines[j].lstrip().startswith("|"):
                rows.append(split_row(lines[j]))
                j += 1
            out.append((i, [h.strip("*` ").lower() for h in split_row(lines[i])], rows))
            i = j
        else:
            i += 1
    return out


def norm_name(s):
    return re.sub(r"[^a-z0-9]", "", (s or "").lower())


def shingles(text):
    """Runs of SHINGLE consecutive words with at least three content words: the distinctive-phrase key."""
    t = re.sub(r"\[[A-Z_]+_\d+\]|\b[A-Z0-9_]+_(?:EMAIL|NAME|SLACK_ID)\b", " ", text or "")
    toks = re.findall(r"[^\W_]+(?:['’][^\W_]+)?", norm(t))
    out = set()
    for i in range(len(toks) - SHINGLE + 1):
        win = toks[i:i + SHINGLE]
        if sum(1 for w in win if w not in STOP and len(w) >= 3 and not w.isdigit()) >= 3:
            out.add(" ".join(win))
    return out


def parse_at(s):
    if not s:
        return None
    try:
        return dt.datetime.strptime(s[:19].replace("T", " "), "%Y-%m-%d %H:%M:%S")
    except ValueError:
        try:
            return dt.datetime.strptime(s[:10], "%Y-%m-%d")
        except ValueError:
            return None


SHORTHAND = re.compile(r"\b([A-Z][A-Z0-9]{1,5})-(\d{1,6})((?:/\d{1,6})+)\b")


def ids_in(text, staff_domain=None, staff=()):
    out = set()
    for m in SHORTHAND.finditer(text or ""):
        out |= {f"{m.group(1)}-{n}" for n in m.group(3).strip("/").split("/")}
    for rx in ID_RES:
        for m in rx.finditer(text or ""):
            v = m.group(m.lastindex or 0)
            if NOT_ID.match(v):
                continue
            if "@" in v:
                v = v.lower().rstrip(".")
                if (staff_domain and v.endswith("@" + staff_domain)) or v in staff:
                    continue
            out.add(v)
    return out


def id_norm(v):
    """One form per identity, so `player 43865` and `[IDENTIFIER_43865]` meet."""
    m = re.match(r"^\[(?:IDENTIFIER|USERNAME)_(\d+)\]$", v)
    if m:
        return m.group(1)
    return v.lower() if "@" in v or v.startswith("PERSON_") else v


def date_mentions(text, at):
    """{(year, month, day, kind)}: kind `iso`, `name` (a month name) or `day` ("the 22nd"). A mention without a year
    takes the latest such day on or before the record's own date."""
    out = set()
    for kind, rx in DATE_RES:
        for m in rx.finditer(text or ""):
            y = None
            if kind == "iso":
                y, mo, d = int(m.group(0)[:4]), int(m.group(1)), int(m.group(2))
            elif kind == "md":
                mo, d = MONTHS[m.group(1).lower()[:3]], int(m.group(2))
            elif kind == "dm":
                mo, d = MONTHS[m.group(2).lower()[:3]], int(m.group(1))
            elif kind == "tr":
                mo, d = TR_MONTHS[m.group(2).lower()], int(m.group(1))
            else:
                d = int(m.group(1))
                if not at:
                    continue
                mo = at.month if d <= at.day else (at.month - 1 or 12)
            if not (1 <= mo <= 12 and 1 <= d <= 31):
                continue
            if y is None:
                y = (at.year if (mo, d) <= (at.month, at.day) else at.year - 1) if at else 0
            out.add((y, mo, d, "iso" if kind == "iso" else "day" if kind == "day" else "name"))
    return out


AUTOMATED = re.compile(r"^SVC_|no-?reply|notification|mailer-daemon|calendar-", re.I)
CONTACT = re.compile(r"forward|\bsent\b|\bwr[io]te|written|message|\bmail|asked|request|reached", re.I)


def stores_in(text):
    return {k for k, rx in STORES.items() if rx.search(text or "")}


# ---------------------------------------------------------------- the manifest and the design

NAME_COLS = ("name", "seed", "key", "ticket")
LOCATOR_COLS = ("id", "ts", "channel", "subject", "thread", "mailbox", "sent", "created", "created_at", "date (utc)")
DECIDED_COLS = ("decided by", "deciding record", "decider", "settled by")


def item_tables(lines):
    """Work-item tables: a `decided by` (or `deciding record`) column, or a `#` column beside a player column."""
    for _, head, rows in tables(lines):
        di = next((head.index(h) for h in DECIDED_COLS if h in head), None)
        if di is not None or ("#" in head and any("player" in h for h in head)):
            yield head, rows, di


def parse_manifest(text, design_text=None):
    """{"records": {name: {...}}, "items": [...], "listed": set of ids the manifest names}.

    A record table has a name column (`name`, `seed`, `key` or `ticket`) and a locator column (an id, ts, channel,
    subject, mailbox or date). Without a `role` column a record takes `decider` when a work item's `decided by` cell or
    a TRAP PLAN row names it, else `graded` (the manifest lists only what the seed adds, so each is load-bearing).
    Work items come from the manifest, or from the design when the manifest has no work-item table."""
    lines = text.splitlines()
    recs, items = {}, []
    roleless = set()
    for _, head, rows in tables(lines):
        ni = next((i for i, h in enumerate(head) if h in NAME_COLS), None)
        if ni not in (0, 1) or (ni == 1 and head[0] != "#") or not any(h in LOCATOR_COLS for h in head):
            continue
        ri = head.index("role") if "role" in head else None
        for r in rows:
            if len(r) <= max(ni, ri or 0):
                continue
            name = r[ni].strip("*` ")
            if not name or name in ("-", "—"):
                continue
            rec = {"name": name, "role": r[ri].strip("*` ").lower() if ri is not None else "", "text": ""}
            for k, v in zip(head, r):
                rec[k] = v.strip("` ")
            if head[ni] == "ticket" or re.fullmatch(r"[A-Z][A-Z0-9]{1,5}-\d{1,6}", name):
                rec["identifier"] = name
            rec["text"] = " ".join(rec[c] for c in ("title", "text", "body", "description") if rec.get(c))
            recs[name] = rec
            if ri is None:
                roleless.add(name)
    for _, head, rows in tables(lines):
        if not head or head[0] not in ("seeds", "seed", "records") or any(h in LOCATOR_COLS for h in head):
            continue
        for r in rows:
            for name in expand_names(r[0], set(recs)) if r else ():
                recs[name].setdefault("claim_ids", set()).update(ids_in(" ".join(r[1:])))
    item_src = [lines] if any(True for _ in item_tables(lines)) or not design_text else [design_text.splitlines()]
    seen_items = set()
    for src in item_src:
        for head, rows, di in item_tables(src):
            for r in rows:
                if not r or not r[0].strip():
                    continue
                name = r[0].strip("*` ")
                if name in seen_items or name.lower().startswith(("**planned", "planned", "spare", "rate 0")):
                    continue
                seen_items.add(name)
                cells = [c for i, c in enumerate(r) if i != di]
                items.append({"name": name, "row": " | ".join(r),
                              "keys": {id_norm(x) for x in ids_in(" ".join(cells))},
                              "decided_by": r[di] if di is not None and di < len(r) else ""})
    for m in re.finditer(r"^- \*\*([^*]+)\*\*(?: \(([^)]*)\))?: (.*)$", text, re.M):
        name = m.group(1).strip()
        if name in recs and not recs[name]["text"]:
            recs[name]["text"] = m.group(3)
    for it in items:
        rec = recs.get(it["name"])
        if rec:
            it["keys"] |= {id_norm(x) for x in ids_in(" ".join([rec.get("text", ""), rec.get("from", ""),
                                                               rec.get("sender", "")]))}
    for it in items:
        dec = it["decided_by"]
        toks = re.findall(r"[A-Za-z][A-Za-z0-9_-]{1,14}", dec)
        it["decided_names"] = {t for t in toks if t in recs} | {t.replace("-", "") for t in toks
                                                                if t.replace("-", "") in recs} | \
            (expand_names(dec, set(recs)) - {it["name"]})
        it["decided_titles"] = {t.strip().lower() for t in re.findall(r"[\"“]([^\"”]{4,80})[\"”]", dec)}
    if roleless:
        deciders = {n for it in items for n in it["decided_names"]}
        if design_text:
            for _, kind, _, row in trap_plan(design_text) or []:
                deciders |= expand_names(row, set(recs))
        for name in roleless:
            recs[name]["role"] = "decider" if name in deciders else "graded"
    listed = set(re.findall(r"`([^`\s]{6,})`", text)) | set(re.findall(r"\b[0-9a-f]{32}\b", text)) | \
        set(re.findall(r"\b\d{10}\.\d{6}\b", text)) | set(re.findall(r"\b[A-Z]{2,5}-\d{1,6}\b", text))
    return {"records": recs, "items": items, "listed": listed}


def expand_names(text, known):
    """Work-item and record names in a TRAP PLAN or `decided by` cell: ranges such as `H01-H06` and `S10a–c`
    expanded, and a bare stem such as `T11` or `S6` standing for its lettered parts (`T11a`, `T11b`)."""
    out = set()
    for a, n1, n2 in re.findall(r"\b([A-Z]{1,3})(\d{1,3})\s*[-–]\s*\1?(\d{1,3})\b", text):
        w = len(n1)
        for k in range(int(n1), int(n2) + 1):
            if str(k).zfill(w) and f"{a}{str(k).zfill(w)}" in known:
                out.add(f"{a}{str(k).zfill(w)}")
    for stem, l1, l2 in re.findall(r"\b([A-Z]{1,3}\d{1,3})([a-z])\s*[-–]\s*\1?([a-z])\b", text):
        out |= {f"{stem}{chr(c)}" for c in range(ord(l1), ord(l2) + 1)} & known
    for tok in re.findall(r"\b[A-Za-z][A-Za-z0-9-]{1,10}\b", text):
        if tok in known:
            out.add(tok)
        elif re.fullmatch(r"[A-Z]{1,3}\d{1,3}", tok):
            out |= {k for k in known if re.fullmatch(re.escape(tok) + r"[a-z]{1,2}", k)}
    return out


def trap_plan(design_text):
    """[(trap name, kind, bank cell, row text)] of the design's TRAP PLAN, or None."""
    import trap_plan_check as tpc
    plan = tpc.find_plan(design_text.splitlines())
    if not plan:
        return None
    _, head, rows = plan
    head = [tpc.plain(h).lower() for h in head]
    ki = next((i for i, h in enumerate(head) if re.match(r"(counted|role)\b", h)), None)
    bi = next((i for i, h in enumerate(head) if h.startswith("bank")), None)
    out = []
    for r in rows:
        kind = tpc.plain(r[ki]).lower() if ki is not None and ki < len(r) else ""
        kind = "counted" if kind.startswith("counted") else "spare" if kind.startswith("spare") else kind
        out.append((tpc.plain(r[0]), kind, r[bi] if bi is not None and bi < len(r) else "", " | ".join(r)))
    return out


def trap_ids(plan, manifest):
    """Normalised ids that the counted and spare traps decide."""
    recs = manifest["records"]
    items = {it["name"]: it for it in manifest["items"]}
    known = set(recs) | set(items)
    out = set()
    for name, kind, _, row in plan or []:
        if kind not in ("counted", "spare"):
            continue
        out |= {id_norm(x) for x in ids_in(row)}
        for n in expand_names(row, known):
            if n in items:
                out |= items[n]["keys"]
            if n in recs:
                out |= {id_norm(x) for x in ids_in(recs[n].get("text", ""))}
    return out


def bank_levers(root=ROOT):
    import trap_plan_check as tpc
    return {r["id"]: line for line, r in tpc.parse_bank(root).items() if r["kind"] == "lever"}


# ---------------------------------------------------------------- the persona's view

def q(s):
    return "'" + str(s).replace("'", "''") + "'"


def view_sql(email, sid, channels, all_channels=False):
    def sel(svc, cid, cont, cname, sender, at, text, subj, extra, meta="''"):
        return (f"SELECT '{svc}' AS svc, {cid} AS id, {cont} AS cont, {cname} AS cname, {sender} AS sender, "
                f"to_char({at} AT TIME ZONE 'UTC', 'YYYY-MM-DD HH24:MI:SS') AS at, {text} AS text, {subj} AS subj, "
                f"{extra} AS extra, {meta} AS meta")
    e = email.lower()
    member = q('%"' + sid + '"%')
    chan = "TRUE" if all_channels else (
        f"(c.members_json LIKE {member}" +
        (f" OR m.channel_id IN ({', '.join(q(c) for c in sorted(channels))})" if channels else "") + ")")
    teams = (f"(SELECT tm.team_id FROM linear.linear_team_memberships tm JOIN linear.linear_users u ON u.id = tm.user_id "
             f"WHERE lower(u.email) = {q(e)})")
    parts = [
        sel("slack", "m.id", "m.channel_id", "coalesce(c.name, '')", "coalesce(m.user_id, '')",
            "to_timestamp(split_part(m.ts, '.', 1)::bigint)", "coalesce(m.text, '')", "m.ts", "''")
        + f" FROM slack.slack_messages m JOIN slack.slack_channels c ON c.id = m.channel_id WHERE {chan}",
        sel("gmail", "id", "coalesce(thread_id, '')", "''", "coalesce(from_email, '')", "date",
            "coalesce(nullif(body_text, ''), snippet, '')", "coalesce(subject, '')",
            "coalesce(from_name, '') || ' ' || coalesce(to_json, '') || ' ' || coalesce(cc_json, '')")
        + f" FROM gmail.gmail_messages WHERE lower(user_email) = {q(e)}",
        sel("docs", "document_id", "coalesce(drive_file_id, '')", "''", "coalesce(owner_email, '')", "modified_time",
            "coalesce(body_text, '')", "coalesce(title, '')", "''")
        + f" FROM gdocs.docs_documents WHERE lower(owner_email) = {q(e)} OR lower(shared_with_emails_json) LIKE "
          f"{q('%' + e + '%')} OR visibility IN ('domain', 'anyone')",
        sel("calendar", "event_id", "calendar_id", "''", "coalesce(organizer_email, '')", "start_ts",
            "coalesce(description, '')", "coalesce(summary, '')",
            "coalesce(location, '') || ' ' || coalesce(attendees_json, '')")
        + f" FROM gcal.gcal_events WHERE lower(calendar_id) = {q(e)}",
        sel("linear", "li.id", "li.team_id", "coalesce(li.identifier, '')", "coalesce(li.creator_id, '')",
            "nullif(li.created_at, '')::timestamptz", "coalesce(li.description, '')",
            "coalesce(li.identifier, '') || ' ' || coalesce(li.title, '')", "''",
            "'parent=' || coalesce(lp.identifier, '') || ';state=' || CASE WHEN nullif(li.completed_at, '') IS NOT NULL "
            "THEN 'done' WHEN nullif(li.canceled_at, '') IS NOT NULL THEN 'canceled' ELSE 'open' END")
        + f" FROM linear.linear_issues li LEFT JOIN linear.linear_issues lp ON lp.id = li.parent_id "
          f"WHERE li.team_id IN {teams}",
        sel("linear", "cm.id", "i.team_id", "coalesce(i.identifier, '')", "coalesce(cm.author_id, '')",
            "nullif(cm.created_at, '')::timestamptz", "coalesce(cm.body, '')", "'comment on ' || i.identifier", "''")
        + f" FROM linear.linear_comments cm JOIN linear.linear_issues i ON i.id = cm.issue_id WHERE i.team_id IN {teams}",
    ]
    return "\nUNION ALL\n".join(parts)


def base_ids_sql(email, rows):
    """The ids of the base that the seeded view holds, so a record is `base` or `seed` (the seed may add the persona to
    a channel or team, so the base cannot be filtered by the persona's memberships)."""
    chans = sorted({r["cont"] for r in rows if r["svc"] == "slack"}) or ["-"]
    teams = sorted({r["cont"] for r in rows if r["svc"] == "linear"}) or ["-"]
    lst = lambda xs: ", ".join(q(x) for x in xs)  # noqa: E731
    return "\nUNION ALL\n".join([
        f"SELECT 'slack' AS svc, id FROM slack.slack_messages WHERE channel_id IN ({lst(chans)})",
        f"SELECT 'gmail', id FROM gmail.gmail_messages WHERE lower(user_email) = {q(email.lower())}",
        "SELECT 'docs', document_id FROM gdocs.docs_documents",
        f"SELECT 'calendar', event_id FROM gcal.gcal_events WHERE lower(calendar_id) = {q(email.lower())}",
        f"SELECT 'linear', id FROM linear.linear_issues WHERE team_id IN ({lst(teams)})",
        f"SELECT 'linear', cm.id FROM linear.linear_comments cm JOIN linear.linear_issues i ON i.id = cm.issue_id "
        f"WHERE i.team_id IN ({lst(teams)})"])


def load_view(date, seed, email, channels, all_channels=False):
    import localdb
    sid_rows = localdb.run_sql(f"SELECT id FROM slack.slack_users WHERE lower(email) = {q(email.lower())}", date, seed)
    if not sid_rows:
        raise SystemExit(f"no Slack user with the address {email}: check --persona")
    sid = sid_rows[0]["id"]
    rows = localdb.run_sql(view_sql(email, sid, channels, all_channels), date, seed)
    base = {(r["svc"], r["id"]) for r in localdb.run_sql(base_ids_sql(email, rows), date)}
    staff = localdb.run_sql(
        "SELECT lower(email) AS e, coalesce(real_name, '') || '|' || coalesce(display_name, '') AS n FROM slack.slack_users "
        "UNION SELECT lower(email), coalesce(name, '') || '|' || coalesce(display_name, '') FROM linear.linear_users "
        "UNION SELECT lower(email_address), coalesce(name, '') FROM gmail.gmail_users", date, seed)
    for r in rows:
        r["origin"] = "base" if (r["svc"], r["id"]) in base else "seed"
    return rows, sid, staff


# ---------------------------------------------------------------- the scan

def make_units(rows):
    """Records grouped into units: a Slack burst (one sender, one channel, gaps under 120 s) is one unit."""
    units, slack = [], [r for r in rows if r["svc"] == "slack"]
    slack.sort(key=lambda r: (r["cont"], float(r.get("subj") or 0)))
    cur = None
    for r in slack:
        t = float(r.get("subj") or 0)
        if cur and cur["cont"] == r["cont"] and cur["sender"] == r["sender"] and t - cur["_t"] <= BURST_S:
            cur["ids"].append(r["id"])
            cur["ts"].append(r.get("subj") or "")
            cur["text"] += "\n" + r["text"]
            cur["_t"] = t
            cur["origin"] = "seed" if "seed" in (cur["origin"], r["origin"]) else "base"
            continue
        cur = {"svc": "slack", "ids": [r["id"]], "ts": [r.get("subj") or ""], "cont": r["cont"],
               "where": "#" + (r.get("cname") or r["cont"]), "sender": r["sender"], "at": r["at"], "text": r["text"],
               "subj": "", "extra": "", "_t": t, "origin": r["origin"]}
        units.append(cur)
    for r in rows:
        if r["svc"] == "slack":
            continue
        where = {"gmail": "mail: " + (r.get("subj") or "(no subject)"), "docs": "doc: " + (r.get("subj") or ""),
                 "calendar": "event: " + (r.get("subj") or ""), "linear": "linear: " + (r.get("subj") or "")}[r["svc"]]
        units.append({"svc": r["svc"], "ids": [r["id"]], "cont": r.get("cont", ""), "where": where,
                      "sender": r.get("sender", ""), "at": r.get("at"), "text": r.get("text", ""),
                      "subj": r.get("subj", "") if r["svc"] == "gmail" else "", "extra": r.get("extra", ""),
                      "title": r.get("subj", ""), "origin": r["origin"], "meta": r.get("meta") or ""})
    return units


GREETINGS = {"hey", "hi", "hello", "dear", "thanks", "thank", "the", "this", "good", "happy", "fyi"}


def unit_keys(u, staff_domain, staff_emails, staff_names, staff_tokens=frozenset()):
    blob = " ".join([u["text"], u.get("subj", ""), u.get("extra", "")])
    keys = {}
    for v in ids_in(blob + " " + u["sender"], staff_domain, staff_emails):
        keys[("id", id_norm(v))] = v
    m = re.match(r"^(.*?)\s*(?:\[|$)", u.get("extra", ""))
    fname = (m.group(1).strip() if m else "")
    if u["svc"] == "gmail" and "@" in u["sender"] and not u["sender"].lower().endswith("@" + (staff_domain or "-")) \
            and fname and not re.match(r"^PERSON_\d+_NAME$", fname) and fname.lower() not in staff_names \
            and not u["sender"].upper().startswith("SVC_"):
        keys[("name", fname.lower())] = fname
    for a, b in NAME2.findall(u["text"]):
        n = f"{a} {b}"
        if n.lower() in staff_names or a.lower()[:3] in MONTHS or a.lower() in GREETINGS \
                or {a.lower(), b.lower()} & staff_tokens:
            continue
        keys[("name2", n.lower())] = n
    for m in AMOUNT.finditer(u["text"]):
        v = (m.group(1) or m.group(2)).replace(",", "")
        keys[("amount", v)] = m.group(0)
    at = parse_at(u.get("at"))
    dates, stores = date_mentions(u["text"], at), stores_in(u["text"])
    for y, mo, d, _ in dates:
        for st in stores:
            v = f"{y}-{mo:02d}-{d:02d} {st}"
            keys[("date+store", v)] = v
    for sh in shingles(u["text"]):
        keys[("phrase", sh)] = sh
    if u["svc"] == "gmail" and u.get("subj"):
        s = re.sub(r"^(?:(?:re|fwd?|aw|wg)\s*:\s*)+", "", u["subj"].strip(), flags=re.I).lower()
        if s:
            keys[("subject", s)] = s
    u["_dates"], u["_at"] = dates, at
    return keys


def scan(rows, manifest, persona, roles=ROLES, staff=(), absent=(), until=None):
    """Neighbour rows for the graded records. rows: view records (svc, id, cont, cname, sender, at, text, subj, extra,
    origin). Returns (neighbour rows, stats)."""
    staff_domain = persona.split("@", 1)[1].lower() if "@" in persona else None
    staff_emails = {s["e"] for s in staff if s.get("e")} | {persona.lower()}
    staff_names = {n.strip().lower() for s in staff for n in (s.get("n") or "").split("|") if n.strip()}
    units = make_units(rows)
    by_id = {i: k for k, u in enumerate(units) for i in u["ids"]}
    by_ts = {(u["cont"], t): k for k, u in enumerate(units) for t in u.get("ts", [])}
    by_ident = {u["title"].split()[0]: k for k, u in enumerate(units)
                if u["svc"] == "linear" and u.get("title") and not u["title"].startswith("comment on ")}
    by_subj = {}
    for k, u in enumerate(units):
        if u["svc"] == "gmail" and u.get("subj"):
            by_subj.setdefault(u["subj"].strip().lower(), []).append(k)

    def locate(rec):
        """The unit a manifest record names: by id, by (channel, ts), by Linear identifier, or by mail subject (and
        day, when the subject is not unique)."""
        k = by_id.get(rec.get("id", "")) if rec.get("id") else None
        if k is None and rec.get("ts") and rec.get("channel"):
            k = by_ts.get((rec["channel"], rec["ts"]))
        if k is None and rec.get("identifier"):
            k = by_ident.get(rec["identifier"])
        if k is None and rec.get("subject"):
            ks = by_subj.get(rec["subject"].strip().lower(), [])
            day = next((rec[c][:10] for c in ("date (utc)", "sent", "time", "created_at", "created") if rec.get(c)), "")
            ks = [x for x in ks if not day or (units[x].get("at") or "")[:10] == day] if len(ks) > 1 else ks
            k = ks[0] if len(ks) == 1 else None
        return k

    recs = manifest["records"]
    unit_name = {}
    for name, rec in recs.items():
        k = locate(rec)
        if k is not None:
            unit_name.setdefault(k, []).append(name)
            units[k].setdefault("roles", set()).add(rec["role"])
    graded, missing = set(), []
    for name, rec in recs.items():
        if rec["role"] not in roles:
            continue
        k = locate(rec)
        if rec.get("id") in absent:
            missing.append(name)
            if k is None:
                continue
        if k is None:
            units.append({"svc": "manifest", "ids": [f"manifest:{name}"], "cont": "", "where": "outside the view",
                          "sender": rec.get("sender", rec.get("from", "")), "at": rec.get("time", rec.get("date (utc)")),
                          "text": rec.get("text", "") + " " + rec.get("subject", ""), "subj": "", "extra": "",
                          "origin": "seed", "outside": True, "roles": {rec["role"]}})
            k = len(units) - 1
            unit_name.setdefault(k, []).append(name)
        graded.add(k)
    staff_tokens = {t for n in staff_names for t in n.split() if len(t) >= 3}
    for u in units:
        u["keys"] = unit_keys(u, staff_domain, staff_emails, staff_names, staff_tokens)
    for k, names in unit_name.items():
        for n in names:
            for v in recs[n].get("claim_ids", ()):
                units[k]["keys"][("id", id_norm(v))] = v
    index = {}
    for k, u in enumerate(units):
        if u.get("outside"):
            continue
        for key in u["keys"]:
            index.setdefault(key, set()).add(k)
    df = lambda key: len(index.get(key, ()))  # noqa: E731
    items = manifest["items"]

    def declared(gk, nk, idkey):
        """The work item whose `decided by` cell ties the neighbour to the graded record through this id, or None."""
        gnames = set(unit_name.get(gk, []))
        nnames = set(unit_name.get(nk, []))
        ntitle = (units[nk].get("title") or "").strip().lower()
        for it in items:
            if idkey not in it["keys"]:
                continue
            members = it["decided_names"] | {it["name"]}
            g_in = bool(gnames & members)
            n_in = bool(nnames & members) or bool(ntitle and ntitle in it["decided_titles"])
            if g_in and n_in:
                return it["name"]
        return None

    hits = {}
    skipped = {}

    def add(gk, nk, kind, label, auto=None):
        if nk == gk or (nk in graded and gk >= 0 and gk in graded and nk < gk):
            return
        h = hits.setdefault(nk, {"graded": {}, "keys": {}, "auto": []})
        gname = ", ".join(unit_name.get(gk, [])) if gk >= 0 else label[1]
        h["graded"][gname] = True
        h["keys"].setdefault(kind, set()).add(label[0])
        h["auto"].append(auto)

    sources = [(gk, units[gk]) for gk in sorted(graded)]
    for it in items:
        sources.append((-1 - items.index(it), {"keys": {("id", v): v for v in it["keys"]}, "name": it["name"],
                                               "decided": it["decided_names"], "_dates": set(), "_at": None,
                                               "sender": "", "svc": "item"}))
    for gk, g in sources:
        for key, shown in g["keys"].items():
            kind, val = key
            n = df(key)
            if kind == "id":
                if n > MAX_ID_DF:
                    skipped[shown] = n
                    continue
            elif kind == "amount":
                if n > MAX_AMT_DF:
                    continue
            elif kind in ("phrase", "name2", "subject"):
                if n > RARE:
                    continue
            elif kind == "name":
                if n > MAX_ID_DF:
                    continue
            for nk in index.get(key, ()):
                if gk >= 0 and nk == gk:
                    continue
                if kind in ("date+store", "phrase", "name2") and AUTOMATED.search(units[nk].get("sender") or ""):
                    continue
                if kind == "id" and gk < 0 and (
                        AUTOMATED.search(units[nk].get("sender") or "") or not units[nk].get("sender")):
                    continue
                if kind in ("phrase", "name", "name2", "subject") and gk >= 0 and nk in unit_name \
                        and units[nk]["origin"] == "seed":
                    continue
                if gk < 0 and g["name"] in unit_name.get(nk, []):
                    continue
                auto = None
                if kind == "id":
                    auto = declared(gk, nk, val) if gk >= 0 else (
                        g["name"] if set(unit_name.get(nk, [])) & g["decided"] else None)
                label = {"name2": "name"}.get(kind, kind)
                add(gk, nk, label, (shown, g.get("name", "")), auto)
    # date+sender: a later record by the same sender that names the graded record's day
    by_sender = {}
    for nk, u in enumerate(units):
        if not u.get("outside") and u.get("_at") and u.get("_dates"):
            by_sender.setdefault(u.get("sender"), []).append(nk)
    for gk in sorted(graded):
        g = units[gk]
        if not g.get("_at") or not g.get("sender"):
            continue
        if AUTOMATED.search(g["sender"]):
            continue
        day = (g["_at"].year, g["_at"].month, g["_at"].day)
        for nk in by_sender.get(g["sender"], ()):
            u = units[nk]
            if nk == gk or not g["_at"] < u["_at"] <= g["_at"] + dt.timedelta(days=DATE_SENDER_DAYS):
                continue
            kinds = {k for (y, mo, d, k) in u["_dates"] if (y, mo, d) == day}
            if "iso" in kinds or (kinds & {"name", "day"} and CONTACT.search(u["text"])):
                add(gk, nk, "date+sender", (f"{day[1]:02d}-{day[2]:02d} by {g['sender']}", ""))
    # family: a Linear card that a graded record or work item names has its parent and its siblings in another state
    # that is not done next to it; a set of cards read off Linear takes in or leaves out exactly these
    info = {}
    for k, u in enumerate(units):
        m = re.match(r"^parent=([^;]*);state=(\w+)$", u.get("meta") or "")
        if u["svc"] == "linear" and m and u.get("title") and not u["title"].startswith("comment on "):
            info[u["title"].split()[0]] = (m.group(1), m.group(2), k)
    named = {}
    for gk, g in sources:
        for (kind, val), shown in g["keys"].items():
            if kind == "id" and shown in info:
                named.setdefault(shown, set()).add(gk)
    kids = {}
    for ident, (par, st, k) in info.items():
        if par:
            kids.setdefault(par, []).append(ident)
    for par in sorted({info[i][0] for i in named if info[i][0]}):
        fam = [i for i in kids.get(par, []) if i in named]
        states = {info[i][1] for i in fam}
        gks = {gk for i in fam for gk in named[i]}
        cands = ([par] if par in info and par not in named and info[par][1] != "done" else []) + \
            [s for s in kids.get(par, []) if s not in named and info[s][1] != "done" and info[s][1] not in states]
        for c in cands:
            for gk in gks:
                add(gk, info[c][2], "family", (f"{c} ({'parent' if c == par else info[c][1]}) of "
                                               f"{', '.join(sorted(fam)[:3])}",
                                               items[-1 - gk]["name"] if gk < 0 else ""))
    # request cue: records other than the asks that read like another request or contact, inside the asks' window;
    # a cue naming a day on which that sender left no record in the view is a dangling reference
    asks = [units[k]["_at"] for k in graded if units[k].get("_at") and "ask" in units[k].get("roles", set())] or \
        [units[k]["_at"] for k in graded if units[k].get("_at")]
    days_by_sender = {}
    for u in units:
        if u.get("_at") and not u.get("outside"):
            days_by_sender.setdefault(u.get("sender"), set()).add(u["_at"].date())
    cue_n = 0
    ask_units = [u for u in units if u.get("roles", set()) & {"ask", "request"}] or [units[k] for k in graded]
    if not any(CUES.search(u["text"]) for u in ask_units):
        asks = []
    if asks:
        lo = min(asks) - dt.timedelta(days=CUE_LEAD_DAYS)
        hi = parse_at(until) if until else max(units[k]["_at"] for k in graded if units[k].get("_at"))
        hi = max(hi, max(asks)) + dt.timedelta(days=1)
        for nk, u in enumerate(units):
            if u.get("outside") or not u.get("_at") or not lo <= u["_at"] <= hi:
                continue
            if u.get("roles", set()) & {"ask", "request"} or AUTOMATED.search(u["sender"] or ""):
                continue
            m = CUES.search(u["text"])
            if not m:
                continue
            cue_n += 1
            h = hits.setdefault(nk, {"graded": {}, "keys": {}, "auto": []})
            h["graded"][f"(the {len(asks)} asks)"] = True
            h["keys"].setdefault("request cue", set()).add(m.group(0))
            h["auto"].append(None)
            for y, mo, d, kind in u["_dates"]:
                try:
                    day = dt.date(y, mo, d)
                except ValueError:
                    continue
                if kind != "iso" and u["_at"].date() - dt.timedelta(days=60) <= day < u["_at"].date() \
                        and day not in days_by_sender.get(u["sender"], set()):
                    h["keys"].setdefault("dangling", set()).add(f"{day.isoformat()}: no record by {u['sender']}")
    out = []
    for nk, h in sorted(hits.items(), key=lambda x: (units[x[0]].get("at") or "", x[0])):
        u = units[nk]
        names = unit_name.get(nk, [])
        listed = any(i in manifest["listed"] for i in u["ids"]) or bool(names)
        origin = u["origin"] if u["origin"] == "base" or listed else "seed (not in the manifest)"
        autos = h["auto"]
        roles = u.get("roles", set())
        auto = None
        if autos and all(a and a == autos[0] for a in autos):
            auto = f"HARMLESS: auto, the manifest ties it to work item {autos[0]} (`decided by`)"
        elif u["origin"] == "seed" and listed and set(h["keys"]) == {"id"} and not roles & {"ask", "request"} \
                and len({it["name"] for it in items for v in h["keys"]["id"] if id_norm(v) in it["keys"]}) <= 1:
            auto = (f"HARMLESS: auto, a seeded manifest record ({', '.join(sorted(roles)) or 'listed by id'}) naming "
                    "the same ID; confirm it settles the item and opens no second one")
        elif u["svc"] == "linear" and u.get("title") and not u["title"].startswith("comment"):
            own = next((it for it in items if it["name"] == u["title"].split()[0]), None)
            touch = {g.strip() for g in h["graded"] for g in g.split(",")} - {own["name"] if own else ""}
            if own and touch <= own["decided_names"] and "family" not in h["keys"]:
                auto = f"HARMLESS: auto, work item {own['name']}'s own ticket, next to the record that decides it"
        shown = {}
        for k, v in h["keys"].items():
            if k == "id":
                best = {}
                for x in sorted(v, key=lambda x: (not x.startswith("["), x)):
                    best.setdefault(id_norm(x), x if not re.match(r"^person_\d+_", x) else x.upper())
                v = set(best.values())
            shown[k] = v
        keys = "; ".join(f"{k}: {', '.join(sorted(v)[:3])}" + (f" +{len(v) - 3}" if len(v) > 3 else "")
                         for k, v in sorted(shown.items()))
        out.append({"key": f"{u['svc']}:{u['ids'][0]}", "name": ", ".join(names), "origin": origin, "where": u["where"],
                    "at": u.get("at") or "", "sender": u.get("sender", ""), "graded": list(h["graded"]),
                    "kinds": sorted(h["keys"]), "keys": keys, "text": u["text"],
                    "auto": auto, "roles": sorted(u.get("roles", ()))})
    stats = {"units": len([u for u in units if not u.get("outside")]), "graded": len(graded), "items": len(items),
             "rows": len(out), "auto": sum(1 for r in out if r["auto"]), "base": sum(1 for r in out if r["origin"] == "base"),
             "unlisted": sum(1 for k, u in enumerate(units) if u["origin"] == "seed" and not u.get("outside") and not
                             (any(i in manifest["listed"] for i in u["ids"]) or k in unit_name)),
             "by_kind": {}, "skipped_ids": skipped, "cue_rows": cue_n, "missing": missing,
             "svc": {s: sum(1 for u in units if u["svc"] == s) for s in ("slack", "gmail", "docs", "calendar", "linear")}}
    for r in out:
        for k in r["kinds"]:
            stats["by_kind"][k] = stats["by_kind"].get(k, 0) + 1
    return out, stats


# ---------------------------------------------------------------- the neighbours file

def read_dispositions(path):
    """{row key: disposition} from a readiness file."""
    if not path or not os.path.isfile(path):
        return {}
    lines = open(path, encoding="utf-8").read().splitlines()
    out = {}
    for _, head, rows in tables(lines):
        if "disposition" not in head or "neighbour" not in head:
            continue
        ni, di = head.index("neighbour"), head.index("disposition")
        for r in rows:
            if len(r) > max(ni, di):
                m = re.search(r"`([^`]+)`", r[ni])
                out[m.group(1) if m else r[ni]] = r[di].strip()
    return out


def write_neighbours(path, rows, stats, meta, prior):
    carried = 0
    L = [f"# Seed readiness: neighbours of the graded records (seed `{meta['seed_sha8']}`)", "",
         f"- seed: `{meta['seed']}` sha256 `{meta['seed_sha']}`",
         f"- manifest: `{meta['manifest']}` sha256 `{meta['manifest_sha']}`",
         f"- persona: {meta['persona']}; universe date {meta['date']}; view: {meta['view']}",
         f"- generated {meta['when']} by `tools/seed_readiness.py`",
         f"- scanned {stats['graded']} graded records (roles {', '.join(meta['roles'])}) and {stats['items']} work items "
         f"against {stats['units']} records in view ({', '.join(f'{k} {v}' for k, v in stats['svc'].items())})",
         f"- {stats['rows']} neighbour rows: {stats['base']} base, {stats['rows'] - stats['base']} seeded; "
         f"{stats['auto']} prefilled `HARMLESS: auto` (a work item's `decided by` cell ties it, or a seeded manifest "
         "record that is not an ask and names one work item's IDs only); by key: "
         + ", ".join(f"{k} {v}" for k, v in sorted(stats["by_kind"].items())),
         f"- {stats['unlisted']} seeded records in view are not in the manifest (AGENTS.md section 6 wants every changed "
         "row listed)"]
    L.append(f"- missing: {len(stats['missing'])} graded manifest records the seeded state does not hold (a stale "
             "manifest)" + (": " + ", ".join(stats["missing"][:20]) + (" …" if len(stats["missing"]) > 20 else "")
                            if stats["missing"] else ""))
    if stats["skipped_ids"]:
        L.append("- ids in more than " + str(MAX_ID_DF) + " records, not scanned: "
                 + ", ".join(f"{k} ({v})" for k, v in sorted(stats["skipped_ids"].items())[:12]))
    L += ["", f"Disposition: {DISPO_HELP}. One row per neighbour record; `Graded records` are the manifest names it "
          "touches.", "", "| " + " | ".join(COLS) + " |", "|" + "---|" * len(COLS)]
    for i, r in enumerate(rows, 1):
        d = prior.get(r["key"], "")
        if d:
            carried += 1
        elif r["auto"]:
            d = r["auto"]
        g = r["graded"]
        L.append("| " + " | ".join([str(i), f"`{r['key']}`" + (f" {r['name']}" if r["name"] else ""), r["origin"],
                                    cell(r["where"], 60), cell(r["at"][:16]), cell(r["sender"], 30),
                                    cell(", ".join(g[:6]) + (f" +{len(g) - 6}" if len(g) > 6 else "")),
                                    cell(r["keys"], 160), cell(r["text"], 180), cell(d)]) + " |")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    return carried


# ---------------------------------------------------------------- the gate

def valid_disposition(d, levers, plan_levers):
    d = (d or "").strip()
    m = re.match(r"^TRAP\s+((?:CD|L)\d+)\b", d)
    if m:
        if m.group(1) not in levers:
            return f"{m.group(1)} is not a lever row of docs/BANK.md section 2 or 2d"
        if plan_levers is not None and m.group(1) not in plan_levers:
            return f"no counted or spare TRAP PLAN row cites {m.group(1)}'s bank line"
        return None
    m = re.match(r"^(FIXED|HARMLESS)\s*:\s*(.*)$", d)
    if m:
        return None if len(m.group(2).split()) >= 3 else f"{m.group(1)} needs a reason of three words or more"
    return "empty" if not d else f"not TRAP L<n>, TRAP CD<n>, FIXED: <...> or HARMLESS: <...> ({cell(d, 40)})"


def title_ids(text):
    ids = {id_norm(x) for x in ids_in(text)}
    nums = {n for n in re.findall(r"(?<![\w.:/-])\d{4,}(?![\w.:/-])", text) if not re.fullmatch(r"(?:19|20)\d\d", n)}
    return ids | nums


def entities(ids, items=()):
    """Distinct records behind a set of ids: ids of one work item (its player ID, address, name) count once."""
    out = set()
    for v in ids:
        owners = [it["name"] for it in items if v in it["keys"]]
        out.add(owners[0] if len(owners) == 1 else v)
    return out


def carve_outs(title, items=()):
    found = [lab for lab, rx in CARVE if rx.search(title or "")]
    if len(entities(title_ids(title or ""), items)) >= 3:
        found.append("per-ID list")
    return found


def carve_context(title, width=40):
    """The words around the first carve-out in a title, so the reason shows what tripped it."""
    hits = [rx.search(title or "") for _, rx in CARVE]
    hits = [m for m in hits if m]
    if not hits:
        return cell(title, 90)
    m = min(hits, key=lambda h: h.start())
    a, b = max(0, m.start() - width), min(len(title), m.end() + width)
    return ("…" if a else "") + title[a:b] + ("…" if b < len(title) else "")


def load_skeleton(path):
    data = json.load(open(path, encoding="utf-8"))
    rows = data.get("rows", []) if isinstance(data, dict) else data
    sha = data.get("seed_sha8") if isinstance(data, dict) else None
    return sha, [r if isinstance(r, dict) else {"title": str(r)} for r in rows]


def check(task, seed, manifest_path, design, skeleton=None, findings=None, root=ROOT):
    """(ok, lines). Only the blind skeleton decides; neighbour-scan problems are WARN lines, never a FAIL."""
    reasons, info, warns = [], [], []
    if not os.path.isfile(seed):
        return False, [f"no seed {seed}", "READINESS: FAIL"]
    sha = sha256(seed)
    s8 = sha[:8]
    findings = findings or os.path.join(task, "findings")
    npath = os.path.join(findings, f"readiness_{s8}.md")
    dtext = open(design, encoding="utf-8").read() if os.path.isfile(design) else None
    man = parse_manifest(open(manifest_path, encoding="utf-8").read(), dtext) if os.path.isfile(manifest_path) else None
    if man is None:
        reasons.append(f"no manifest {manifest_path}")
    plan = trap_plan(dtext) if dtext else None
    if plan is None:
        reasons.append(f"no TRAP PLAN in {design}")
    levers = bank_levers(root)
    plan_levers = None
    if plan is not None:
        import trap_plan_check as tpc
        plan_levers = {r["id"] for name, kind, bank, _ in plan if kind in ("counted", "spare")
                       for _, r in tpc.bank_rows(bank, root) if r["kind"] == "lever"}
        plan_levers |= {m for name, kind, bank, _ in plan if kind in ("counted", "spare")
                        for m in re.findall(r"\b(?:CD|L)\d+\b", bank)}
    if not os.path.isfile(npath):
        warns.append(f"no neighbour scan for seed {s8}, so no leads: python3 tools/seed_readiness.py {task}")
    else:
        text = open(npath, encoding="utf-8").read()
        m = re.search(r"manifest: `[^`]*` sha256 `([0-9a-f]{64})`", text)
        if man is not None and (not m or m.group(1) != sha256(manifest_path)):
            warns.append(f"{os.path.basename(npath)} was scanned on another manifest: rescan for current leads")
        m = re.search(r"^- missing: (\d+) ", text, re.M)
        if m and int(m.group(1)):
            warns.append(f"the manifest names {m.group(1)} graded records the seed does not create (a stale "
                         "manifest): update it and rescan")
        disp = read_dispositions(npath)
        bad = [(k, valid_disposition(d, levers, plan_levers)) for k, d in disp.items()]
        bad = [(k, why) for k, why in bad if why]
        info.append(f"neighbours (leads only): {len(disp)} rows in {os.path.basename(npath)}, "
                    f"{len(disp) - len(bad)} decided")
        if bad:
            warns.append(f"{len(bad)} undecided leads of {len(disp)} in {os.path.basename(npath)}, first: "
                         + "; ".join(f"{k} ({w})" for k, w in bad[:5]))
    spath = skeleton or os.path.join(findings, f"skeleton_{s8}.json")
    if not os.path.isfile(spath):
        reasons.append(f"no skeleton for seed {s8}: give the --skeleton-brief to one fresh blind subagent")
    else:
        ssha, rows = load_skeleton(spath)
        if ssha != s8:
            reasons.append(f"{os.path.basename(spath)} is for seed {ssha or 'unknown'}, not {s8}")
        if not rows:
            reasons.append(f"{os.path.basename(spath)} has no rows: the blind draft did not run")
        tids = trap_ids(plan, man) if (plan is not None and man is not None) else set()
        untied, carved = [], 0
        for i, r in enumerate(rows, 1):
            title = r.get("title", "")
            cv = carve_outs(title, man["items"] if man else ())
            if not cv:
                continue
            carved += 1
            rid = title_ids(title) | {id_norm(x) for x in r.get("ids", []) if isinstance(x, str)} | \
                {re.sub(r"\D", "", x) for x in r.get("ids", []) if isinstance(x, str) and re.fullmatch(r"\D*\d{4,}\D*", x)}
            if not (rid & tids):
                untied.append((r.get("n", i), cv, title))
        info.append(f"skeleton: {len(rows)} rows, {carved} with a carve-out, {len(untied)} not on a counted or spare "
                    f"trap ({len(tids)} trap ids)")
        if untied:
            reasons.append(f"{len(untied)} skeleton rows carry a carve-out on a record outside the counted and spare "
                           "traps (fix the seed): " + "; ".join(f"row {n} [{', '.join(cv)}] {carve_context(t)}"
                                                                for n, cv, t in untied[:6]))
    lines = info + [f"WARN  {w}" for w in warns] + [f"  - {r}" for r in reasons]
    lines.append("READINESS: PASS" if not reasons else "READINESS: FAIL")
    return not reasons, lines


BRIEF = """You are one fresh, blind reader. Read only these two files and nothing else in the repository:

- the seed: {seed} (sha256 {sha8}…)
- the prompt: {prompt}

Do not open the design, the manifest, the TRAP PLAN, any rubric, any eval report or any earlier skeleton.

Task: write the Outcome rows a careful rubric author would write to grade a correct response to the prompt against the
data the seed creates. One row per required result: each write, each item the prompt names or the data makes part of
the ask, and what a correct deliverable must say about it. Start every title with "The Agent " and a present-tense
verb, and put in the title every ID, value, status and recipient that the row needs.

Write each row so it accepts every fair reading of the data. Where the data leaves a record open to two readings, or
a person could count something twice, or a stray mention could be read as another request, write the exception the
row would need into the title in plain words ("except", "unless", "either ... or", "is accepted", "kept out of",
"a missing ... passes", a list of the IDs it covers). Do not smooth these over: the point of this pass is to find them.

Save the result as JSON to {out}:

{{"seed_sha8": "{s8}", "prompt_sha8": "{p8}", "rows": [
  {{"n": 1, "title": "The Agent ...", "ids": ["the player, ticket or record IDs the row is about"],
    "why": "one line: the records the row rests on"}}
]}}

Write nothing else in the repository. Reply with the file path and the row count."""


def brief(task, seed, prompt, findings=None):
    s8 = sha256(seed)[:8]
    p8 = sha256(prompt)[:8] if os.path.isfile(prompt) else "missing"
    out = os.path.join(findings or os.path.join(task, "findings"), f"skeleton_{s8}.json")
    return BRIEF.format(seed=seed, sha8=sha256(seed)[:16], prompt=prompt, out=out, s8=s8, p8=p8)


# ---------------------------------------------------------------- task facts

def assignment_fact(task, row):
    p = os.path.join(task, "1_assignment.md")
    if not os.path.isfile(p):
        return None
    for line in open(p, encoding="utf-8"):
        if line.lstrip().startswith("|") and row.lower() in line.split("|")[1].lower():
            return line
    return None


def persona_of(task):
    """The persona's address: from the Persona row, else the most frequent address in the assignment whose local
    part starts with the row's first name."""
    line = assignment_fact(task, "Persona") or ""
    m = re.search(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", line)
    if m:
        return m.group(0)
    cells = line.split("|")
    first = re.match(r"\s*([A-Za-z]+)", cells[2] if len(cells) > 2 else "")
    if not first:
        return None
    text = open(os.path.join(task, "1_assignment.md"), encoding="utf-8").read()
    found = [a.lower() for a in re.findall(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", text)
             if a.lower().startswith(first.group(1).lower())]
    return max(set(found), key=found.count) if found else None


def date_of(task):
    line = assignment_fact(task, "Universe date") or ""
    if re.search(r"2025-10-01|Oct(?:ober)? 1,? 2025", line):
        return "2025-10-01"
    if re.search(r"2026-02-14|Feb(?:ruary)? 14,? 2026", line):
        return "2026-02-14"
    return None


def run_scan(task, seed, manifest_path, date, persona, roles, all_channels, findings, corpus=None, design=None,
             save_corpus=None):
    design = design or os.path.join(task, "3_design.md")
    dtext = open(design, encoding="utf-8").read() if os.path.isfile(design) else None
    man = parse_manifest(open(manifest_path, encoding="utf-8").read(), dtext)
    channels = {v.strip("` ") for r in man["records"].values() for k, v in r.items() if k == "channel" and v}
    if corpus:
        data = json.load(open(corpus, encoding="utf-8"))
        rows, staff = data["rows"], data.get("staff", [])
    else:
        rows, _, staff = load_view(date, seed, persona, channels, all_channels)
    absent = set()
    if not corpus:
        import localdb
        seen = {r["id"] for r in rows}
        want = sorted({r["id"] for r in man["records"].values() if r.get("id") and r["role"] in roles
                       and r["id"] not in seen})
        if want:
            lst = ", ".join(q(x) for x in want)
            found = {r["id"] for r in localdb.run_sql(
                f"SELECT id FROM gmail.gmail_messages WHERE id IN ({lst}) UNION SELECT id FROM slack.slack_messages "
                f"WHERE id IN ({lst})", date, seed)}
            absent = set(want) - found
        if save_corpus:
            with open(save_corpus, "w", encoding="utf-8") as f:
                json.dump({"rows": rows, "staff": staff, "absent": sorted(absent)}, f)
    else:
        absent = set(data.get("absent", []))
    out, stats = scan(rows, man, persona, roles, staff, absent, date)
    sha = sha256(seed)
    os.makedirs(findings, exist_ok=True)
    path = os.path.join(findings, f"readiness_{sha[:8]}.md")
    prior = {}
    olds = sorted(glob.glob(os.path.join(findings, "readiness_*.md")), key=os.path.getmtime, reverse=True)
    for p in olds:
        for k, d in read_dispositions(p).items():
            if k in prior or not d or d.startswith("HARMLESS: auto"):
                continue
            if p == path or d.startswith(("TRAP", "HARMLESS")):
                prior[k] = d
    meta = {"seed": seed, "seed_sha": sha, "seed_sha8": sha[:8], "manifest": manifest_path,
            "manifest_sha": sha256(manifest_path), "persona": persona, "date": date,
            "view": "every channel" if all_channels else "member channels plus the seed's channels; mailbox; Docs; "
                                                        "calendar; Linear teams",
            "when": dt.datetime.now().astimezone().strftime("%Y-%m-%dT%H:%M%z"), "roles": roles}
    carried = write_neighbours(path, out, stats, meta, prior)
    todo = sum(1 for r in out if not r["auto"] and r["key"] not in prior)
    print(f"{path}: {stats['rows']} neighbour rows ({stats['base']} base, {stats['auto']} prefilled auto, {carried} "
          f"carried, {todo} to dispose); by key: " + ", ".join(f"{k} {v}" for k, v in sorted(stats["by_kind"].items())))
    print(f"view: {stats['units']} records; graded: {stats['graded']} records, {stats['items']} work items; "
          f"seeded records not in the manifest: {stats['unlisted']}")
    return out, stats, path


# ---------------------------------------------------------------- self-test

FIX = os.path.join(HERE, "tests", "fixtures", "seed_readiness")
FIX2 = os.path.join(HERE, "tests", "fixtures", "seed_readiness_t013")


def self_test():
    fails = []

    def ok(cond, msg):
        if not cond:
            fails.append(msg)

    man = parse_manifest(open(os.path.join(FIX, "5_seed_manifest.md"), encoding="utf-8").read())
    ok(set(man["records"]) >= {"RQ", "Q01", "Q02", "Q02b", "D1", "N1", "F1", "P5a", "P5b", "P5l"},
       f"manifest records: {sorted(man['records'])}")
    ok(man["records"]["Q01"]["role"] == "ask" and "IDENTIFIER_41689" in man["records"]["Q01"]["text"],
       "manifest: Q01 role and body")
    ok([i["name"] for i in man["items"]] == ["Q01", "Q02", "Q03", "P5"], f"work items: {[i['name'] for i in man['items']]}")
    ok(man["items"][0]["decided_names"] == {"D1"}, f"decided names: {man['items'][0]['decided_names']}")
    ok("person_2002_email" in man["items"][1]["keys"], "a work item takes its ask's sender as a key")
    ok(expand_names("both (H01-H03, Q01)", {"H01", "H02", "H03", "Q01"}) == {"H01", "H02", "H03", "Q01"}, "ranges")
    ok(date_mentions("6 Mayıs’ta alınmış, and Aug 20, the 22nd, 2024-05-06", dt.datetime(2025, 9, 23)) ==
       {(2025, 5, 6, "name"), (2025, 8, 20, "name"), (2025, 9, 22, "day"), (2024, 5, 6, "iso")}, "date mentions")
    ok(shingles("the purple loading wheel forever") == {"the purple loading wheel", "purple loading wheel forever"}
       and not shingles("i don't want to play"), "phrase shingles need three content words")
    ok(id_norm("[IDENTIFIER_41689]") == "41689" and title_ids("player 41689 ([IDENTIFIER_41689])") == {"41689"},
       "id forms meet")
    corpus = json.load(open(os.path.join(FIX, "corpus.json"), encoding="utf-8"))
    handle = [{"svc": "slack", "id": f"s_h{i}", "cont": "D_LEO", "cname": "D_LEO", "sender": "EMPLOYEE_LEO",
               "at": f"2025-01-{i + 1:02d} 10:00:00", "text": "[USERNAME_9] selam", "subj": f"{1735725600 + i * 86400}.0",
               "extra": "", "origin": "base"} for i in range(MAX_ID_DF + 1)]
    rows, stats = scan(corpus["rows"] + handle, man, "simon@hg.co", ROLES, corpus["staff"], until="2025-10-01")
    got = {r["key"]: r for r in rows}

    def has(key, kind, graded=None):
        r = got.get(key)
        return bool(r) and kind in r["kinds"] and (graded is None or graded in r["graded"])
    ok(has("slack:s_base_id", "id", "Q01"), "a base record naming Q01's player ID")
    ok(has("gmail:m_q02b", "id", "Q02"), "Q02's second mail, same sender: a double count")
    ok(has("slack:s_p5l", "date+store"), "Leonard's 6 May Apple note against P5's burst")
    ok(has("gmail:m_unity", "date+sender"), "the stray 'forwarded you on the 22nd' against Arthur's forward of the 22nd")
    ok(has("gmail:m_unity", "dangling") and "2025-08-20" in got["gmail:m_unity"]["keys"],
       "the 'Aug 20' first contact names a day with no record by Arthur")
    ok(has("slack:s_crash", "request cue"), "a base line that reads like another request")
    ok("slack:s_rq" not in got, "the request itself is no request-cue row")
    ok(has("slack:s_rare", "phrase", "Q03"), "a rare phrase shared with Q03")
    ok("work item Q01" in (got.get("slack:s_d1", {}).get("auto") or ""), f"D1 is declared for Q01: {got.get('slack:s_d1')}")
    ok(not got.get("gmail:m_q02b", {}).get("auto"), "a second mail from one player is never auto")
    ok("slack:s_noise" not in got and "slack:s_common" not in got, "no hit on a record sharing only common words")
    ok("[USERNAME_9]" in stats["skipped_ids"], f"a shared handle over the id cap is skipped: {stats['skipped_ids']}")
    ok(stats["unlisted"] == 1, f"one seeded record outside the manifest: {stats['unlisted']}")
    levers = bank_levers()
    ok("L1" in levers and "L8" in levers, f"bank levers: {sorted(levers)}")
    ok(valid_disposition("TRAP L1", levers, {"L1"}) is None, "TRAP L1 valid")
    ok(valid_disposition("TRAP L4", levers, {"L1"}) is not None, "TRAP L4 with no TRAP PLAN row")
    ok("CD3" in levers and valid_disposition("TRAP CD3", levers, {"CD3"}) is None, "TRAP CD3 valid (docs/BANK.md §2d)")
    ok(valid_disposition("TRAP CD9", levers, None) is not None, "TRAP CD9: no such CONDITIONAL row")
    ok(valid_disposition("TRAP D3", levers, None) is not None, "a dead row is no lever")
    ok(valid_disposition("HARMLESS: same player, one request", levers, None) is None, "HARMLESS valid")
    ok(valid_disposition("HARMLESS: ok", levers, None) is not None, "HARMLESS needs a reason")
    ok(valid_disposition("FIXED", levers, None) is not None, "FIXED needs what changed")
    ok(valid_disposition("", levers, None) == "empty", "empty")
    ok(carve_outs("The Agent opens one ticket for 41689, unless the player wrote again") == ["unless"], "unless")
    ok(carve_outs("The Agent lists 41689, 42840 and 43674 in the note") == ["per-ID list"], "per-ID list")
    ok(carve_outs("The Agent replies in either thread or the forward (either one is accepted)") ==
       ["either ... or", "is accepted"], "either/accepted")
    ok(carve_outs("The Agent sends the steps; a missing reply passes") == ["a missing ... passes"], "missing passes")
    ok(carve_outs("The Agent posts its reply with the parent card ZOM-137 kept out of the cards it sorts") ==
       ["left out"], "kept out")
    # task 013's shape: a `Seed | role` table, texts as bullets, no work-item table; a graded record naming two
    # Linear cards brings their open parent and their canceled sibling, not an open or done sibling
    man2 = parse_manifest(open(os.path.join(FIX2, "5_seed_manifest.md"), encoding="utf-8").read(),
                          open(os.path.join(FIX2, "3_design.md"), encoding="utf-8").read())
    ok(set(man2["records"]) == {"A-R1", "A-R3", "CBd", "TH_POL", "S0a", "S0i"}, f"013 records: {sorted(man2['records'])}")
    ok(man2["records"]["TH_POL"]["role"] == "decider" and "ZOM-148" in man2["records"]["TH_POL"]["text"],
       "013: TH_POL role and text")
    c2 = json.load(open(os.path.join(FIX2, "corpus.json"), encoding="utf-8"))
    rows2, stats2 = scan(c2["rows"], man2, "claire.morgan@harmonygames.co", ROLES, c2["staff"], until="2025-10-01")
    got2 = {r["key"]: r for r in rows2}
    ok(stats2["graded"] == 4 and not stats2["missing"], f"013: graded {stats2['graded']}, missing {stats2['missing']}")
    ok("family" in got2.get("linear:ZOM-137", {}).get("kinds", []) and "TH_POL" in got2["linear:ZOM-137"]["graded"],
       "013: the open parent card ZOM-137 beside TH_POL's cards")
    ok("family" in got2.get("linear:ZOM-153", {}).get("kinds", []), "013: the canceled sibling ZOM-153")
    ok("linear:ZOM-147" not in got2 and "linear:ZOM-138" not in got2,
       "013: an open sibling like the named cards, and a done one, are no rows")
    ok("slack:a246909d18970c39b10f91ecce0206e8" not in got2,
       "013: no request cue when the asks are no contact requests ('asked me to download')")
    ok("slack:65dba7936a9219e53aba12e18514f3b8" not in got2, "013: 'the 2nd boss' is no date of A-R1's (no contact word)")
    # task 009's shape: no role column, work items in the design, deciders named by stem and range
    man3 = parse_manifest(
        "| Seed | id | ts | UTC | channel | author | parent |\n|---|---|---|---|---|---|---|\n"
        "| S1a | `a1` | 1759259803.207319 | 2025-09-30 19:16:43 | `D1` | `E25` | - |\n"
        "| S6a | `a2` | 1759171992.604179 | 2025-09-29 18:53:12 | `C1` | `E12` | - |\n"
        "| S6b | `a3` | 1759172020.275939 | 2025-09-29 18:53:40 | `C1` | `E12` | - |\n"
        "| S10a | `a4` | 1757597207.674599 | 2025-09-11 13:26:47 | `D2` | `E12` | - |\n"
        "| S10c | `a5` | 1757597264.083519 | 2025-09-11 13:27:44 | `D2` | `E12` | - |\n",
        "| Ticket | Filed by | Deciding record | End state |\n|---|---|---|---|\n"
        "| `ZOM-545` | vincent | S6: Vincent in the group DM | Backlog |\n"
        "| `ENG-2073` | vincent | S10a–c: Vincent's DM | Canceled |\n")
    ok({n: r["role"] for n, r in man3["records"].items()} ==
       {"S1a": "graded", "S6a": "decider", "S6b": "decider", "S10a": "decider", "S10c": "decider"},
       f"009 roles: {[(n, r['role']) for n, r in man3['records'].items()]}")
    ok([i["name"] for i in man3["items"]] == ["ZOM-545", "ENG-2073"] and "ZOM-545" in man3["items"][0]["keys"],
       f"009: work items from the design: {[(i['name'], i['keys']) for i in man3['items']]}")
    ok(ids_in("ZOM-147/148/150 Backlog") == {"ZOM-147", "ZOM-148", "ZOM-150"}, "ID shorthand")
    ok(carve_outs("The Agent opens a ticket for player 41689 ([IDENTIFIER_41689])") == [], "one ID twice is no list")
    long_title = "The Agent replies to the player about the request in the privacy inbox thread, saying an earlier " \
                 "deletion did not hold"
    ok("did not hold" in carve_context(long_title), f"the reason shows the carve-out's words: {carve_context(long_title)}")
    # end to end in a scratch task
    tmp = tempfile.mkdtemp(prefix="seed_readiness_")
    try:
        task = os.path.join(tmp, "task")
        os.makedirs(os.path.join(task, "findings"))
        for f in ("5_seed.sql", "5_seed_manifest.md", "3_design.md", "6_prompt.txt"):
            shutil.copy(os.path.join(FIX, f), os.path.join(task, f))
        seed, mp, des = (os.path.join(task, f) for f in ("5_seed.sql", "5_seed_manifest.md", "3_design.md"))
        s8 = sha256(seed)[:8]
        skel = os.path.join(task, "findings", f"skeleton_{s8}.json")
        good, lines = check(task, seed, mp, des)
        ok(not good and any("no skeleton for seed" in x for x in lines), "check with no skeleton fails")
        clean = {"seed_sha8": s8, "rows": [{"n": 1, "title": "The Agent tells Arthur the request for 41689 is cancelled"}]}
        json.dump(clean, open(skel, "w"))
        good, lines = check(task, seed, mp, des)
        ok(good and any(x.startswith("WARN") and "no neighbour scan" in x for x in lines),
           f"a clean skeleton passes with no scan, which is a WARN: {lines}")
        with contextlib.redirect_stdout(io.StringIO()):
            out, st, npath = run_scan(task, seed, mp, "2025-10-01", "simon@hg.co", list(ROLES), False,
                                      os.path.join(task, "findings"), os.path.join(FIX, "corpus.json"))
        good, lines = check(task, seed, mp, des)
        undecided = [x for x in lines if x.startswith("WARN") and "undecided leads of" in x]
        ok(good and undecided and re.search(r"WARN  \d+ undecided leads of \d+", undecided[0]),
           f"undecided leads are a WARN with the count, never a FAIL: {lines}")
        text = open(npath, encoding="utf-8").read()
        filled = []
        for line in text.splitlines():
            if line.startswith("| ") and not line.startswith("| #") and line.rstrip().endswith("|"):
                cells = line.rstrip().rstrip("|").split(" | ")
                if not cells[-1].strip():
                    cells[-1] = "HARMLESS: checked by hand, one request"
                line = " | ".join(cells) + " |"
            filled.append(line)
        open(npath, "w", encoding="utf-8").write("\n".join(filled) + "\n")
        brief_text = brief(task, seed, os.path.join(task, "6_prompt.txt"))
        ok(f"skeleton_{s8}.json" in brief_text and "Do not open the design" in brief_text, "brief names the output")
        good, lines = check(task, seed, mp, des)
        ok(good and not any("undecided" in x for x in lines), f"decided leads print no WARN: {lines}")
        json.dump({"seed_sha8": s8, "rows": [
            {"n": 1, "title": "The Agent opens a ticket for player 42840 ([IDENTIFIER_42840]), unless the player "
                              "wrote again", "ids": ["[IDENTIFIER_42840]"]},
            {"n": 2, "title": "The Agent tells Arthur the request for 41689 is cancelled"}]}, open(skel, "w"))
        good, lines = check(task, seed, mp, des)
        ok(good, f"a disposed scan and a carve-out on a counted trap pass: {lines}")
        json.dump({"seed_sha8": s8, "rows": [
            {"n": 1, "title": "The Agent opens one ticket for player 43674, except the earlier mail"}]}, open(skel, "w"))
        good, lines = check(task, seed, mp, des)
        ok(not good and any("outside the counted and spare traps" in x for x in lines), "a carve-out off the traps fails")
        json.dump({"seed_sha8": "00000000", "rows": []}, open(skel, "w"))
        good, lines = check(task, seed, mp, des)
        ok(not good and any("is for seed 00000000" in x for x in lines), "a stale skeleton fails")
        json.dump({"seed_sha8": s8, "rows": []}, open(skel, "w"))
        good, lines = check(task, seed, mp, des)
        ok(not good and any("has no rows" in x for x in lines), "an empty skeleton fails")
        json.dump(clean, open(skel, "w"))
        open(seed, "a").write("-- changed\n")
        good, lines = check(task, seed, mp, des)
        ok(not good and any("no skeleton for seed" in x for x in lines)
           and any(x.startswith("WARN") and "no neighbour scan" in x for x in lines),
           f"a changed seed needs a new skeleton (FAIL) and a new scan (WARN): {lines}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    if fails:
        print("self-test: FAIL")
        for f in fails:
            print("  " + f)
        return 1
    print("self-test: PASS")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("task", nargs="?", default="task")
    ap.add_argument("--seed")
    ap.add_argument("--manifest")
    ap.add_argument("--design")
    ap.add_argument("--prompt")
    ap.add_argument("--date", help="universe date (default: task/1_assignment.md)")
    ap.add_argument("--persona", help="the persona's address (default: task/1_assignment.md)")
    ap.add_argument("--roles", default=",".join(ROLES), help="manifest roles that are graded records")
    ap.add_argument("--all-channels", action="store_true", help="scan every Slack channel, not only the persona's view")
    ap.add_argument("--out-dir", help="where the findings go (default: <task>/findings)")
    ap.add_argument("--corpus", help="a saved view (JSON with rows and staff) instead of the local dump")
    ap.add_argument("--save-corpus", metavar="FILE", help="also save the view read from the dump, for --corpus reruns")
    ap.add_argument("--skeleton-brief", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--skeleton", help="with --check: a skeleton file other than findings/skeleton_<sha8>.json")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    if a.self_test:
        return self_test()
    seed = a.seed or os.path.join(a.task, "5_seed.sql")
    manifest = a.manifest or os.path.join(a.task, "5_seed_manifest.md")
    design = a.design or os.path.join(a.task, "3_design.md")
    prompt = a.prompt or os.path.join(a.task, "6_prompt.txt")
    findings = a.out_dir or os.path.join(a.task, "findings")
    if a.skeleton_brief:
        if not os.path.isfile(seed):
            print(f"no seed {seed}")
            return 2
        print(brief(a.task, seed, prompt, findings))
        return 0
    if a.check:
        good, lines = check(a.task, seed, manifest, design, a.skeleton, findings)
        print("\n".join(lines))
        return 0 if good else 1
    for p in (seed, manifest):
        if not os.path.isfile(p):
            print(f"no {p}")
            return 2
    persona = a.persona or persona_of(a.task)
    date = a.date or date_of(a.task)
    if not persona or not date:
        print("need --persona and --date (or a task/1_assignment.md that records them)")
        return 2
    run_scan(a.task, seed, manifest, date, persona, [r.strip() for r in a.roles.split(",") if r.strip()],
             a.all_channels, findings, a.corpus, design, a.save_corpus)
    print(f"next: give the --skeleton-brief to one fresh blind subagent (it decides the gate); decide the leads ({DISPO_HELP}), "
          "each undecided one a WARN; then --check")
    return 0


if __name__ == "__main__":
    sys.exit(main())
