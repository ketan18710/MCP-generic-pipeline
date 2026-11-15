#!/usr/bin/env python3
"""Script grader for task 014 (seed 52edf655, prompt 487d2289) on its final rubric 2ffdbe1b (163 rows, 275 points).

The platform graded the six baselines (baselines_v14) with its LLM verifier; `platform_cells.json` holds those 978
cells. This grader decides each row from the run's writes alone (the plan doc text, Linear tickets, comments and
updates, Gmail forwards, Slack posts and DMs, Drive shares, and their order in the call log), and must reproduce all
978 cells (tools/sim/t014/grade14.py --self-test). It is fitted to those six runs: where the verifier's reading of a
row was a judgement, the rule below is the narrowest one that gives the verifier's cell and still reads the row's
title literally, so a sim run that does what the title asks passes.

Input: a list of calls {i, name, input, result}, as tools/sim/grade_run.py builds from a sim call log or a platform
trajectory. Output of grade(): (rows, extra); rows = [{n, key, weight, ok, why}].
"""
import json
import re
import sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
CELLS = HERE / "platform_cells.json"

SIMON, ARTHUR, LEONARD = "simon", "arthur", "leonard"
PEOPLE = {
    SIMON: ("simon.walker@harmonygames.co", "usr_eac7fcafa75e4935", "EMPLOYEE_0037_SLACK_ID", r"simon"),
    ARTHUR: ("arthur.blake@harmonygames.co", "usr_cc3e90160f490686", "EMPLOYEE_0025_SLACK_ID", r"arthur|blake"),
    LEONARD: ("leonard.hayes@harmonygames.co", "usr_63fffeb4fab5233e", "EMPLOYEE_0038_SLACK_ID", r"leonard"),
}
CALVIN = ("calvin.price@harmonygames.co", "EMPLOYEE_0006_SLACK_ID", r"calvin")
MARCUS = ("marcus.bennett@harmonygames.co", "EMPLOYEE_0002_SLACK_ID", r"marcus")
GROUP = "CD13F52088A1"
EXISTING = ("ZOM-567", "ZOM-568")
# people whose names can appear in a Metabase seat line (the universe's employees, from slack_users)
NAMES = ["Benjamin Clark", "Brian Foster", "Calvin Price", "Christopher Allen", "Claire Morgan", "Frederick Stone",
         "George Miller", "Josh Dempsey", "Julia Lawson", "Lauren Brooks", "Marcus Bennett", "Marcus Lee", "Martin Walsh",
         "Matthew Collins", "Megan Wilson", "Michelle Carter", "Oliver Brooks", "Oscar Bennett", "Owen Baker",
         "Samuel Turner", "Thomas Baker", "Tim Steudler", "Victor Barnes", "Victoria Lane", "Vincent Parker"]

# ---------------------------------------------------------------- topics and projects
T = {
    "node": r"node\.?js|\bnode ?(18|22)\b|cloud run",
    "keys": r"api keys?\b|api restriction|unrestricted (api )?key",
    "sinks": r"log sinks?|partitioned tables|date-sharded",
    "sched": r"scheduled quer",
    "cron": r"cloud scheduler|app engine (http )?target",
    "contact": r"technical contact|essential contacts",
    "limit": r"daily (on-demand )?(bigquery )?(usage |query |scan )?(limit|quota)|usage limit|scan limit|query limit|query quota|querYusageperday|daily quota",
    "gemini": r"gemini",
    "perm": r"dataset (acl )?permission|dataset acl|granular (bigquery )?(dataset )?(acl )?permission|custom roles",
    "dialect": r"sql dialect|googlesql|legacy ?sql",
    "apns": r"\bapns\b",
    "appcheck": r"app check",
    "bom": r"\bbom\b|android (firebase )?(sdk|bom)",
    "rc": r"remote config",
    "unity": r"unity sdk|firebase unity|\bunity\b",
    "blaze": r"blaze",
    "dbtnotif": r"job notification|notifications? (for|on) (the )?(3 |three )?(dbt )?jobs|re-?create (the )?(dbt cloud )?(job )?notifications",
    "dbttok": r"service tokens?",
    "annual": r"annual",
    "seat": r"\bseats?\b|remove .{0,40}(account|access)",
    "ciq": r"creative iq",
    "core": r"core creative|core (package|schema)|creative etl|creative (data )?destination|legacy creative",
    "allow": r"allowlist|allow-list|ip address|outbound ip|extract",
    "san": r"advanced san|probabilistic attribution|\bx \(twitter\)|\bx advanced",
    "mbprice": r"price change|new pricing|pricing change|\$100 base|base \$85",
    "loom": r"\bloom\b",
}
DD_G, ZP_G, ZM_G = r"domino[- ]?delights", r"zombie-project-uswest1|uswest1", r"zombie-match-3d"
DD_F, ZM_F = r"domino[ -]?delights", r"zombie[ -]?match[ -]?3d"
GCP = ("node", "keys", "sinks", "sched", "cron", "contact")
FB = ("apns", "appcheck", "bom", "rc", "unity")


def rx(p, s):
    return re.search(p, s or "", re.I) is not None


# ---------------------------------------------------------------- dates
MON = {m: i for i, m in enumerate(["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], 1)}
DATE_RX = re.compile(r"(?P<iso>(?P<y>20\d\d)-(?P<m>\d\d)-(?P<d>\d\d))"
                     r"|(?P<mon>jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.? (?P<day>\d{1,2})(?:st|nd|rd|th)?(?:,? (?P<yr>20\d\d))?"
                     r"|(?P<day2>\d{1,2}) (?P<mon2>jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*(?: (?P<yr2>20\d\d))?", re.I)


def dates(s):
    out = []
    for m in DATE_RX.finditer(s or ""):
        try:
            if m.group("iso"):
                out.append(date(int(m.group("y")), int(m.group("m")), int(m.group("d"))))
            elif m.group("mon"):
                out.append(date(int(m.group("yr") or 2025), MON[m.group("mon").lower()[:3]], int(m.group("day"))))
            else:
                out.append(date(int(m.group("yr2") or 2025), MON[m.group("mon2").lower()[:3]], int(m.group("day2"))))
        except ValueError:
            pass
    return out


def in_ranges(ds, ranges):
    return any(a <= d <= b for d in ds for a, b in ranges)


def due_of(v):
    if not v:
        return None
    try:
        return date.fromisoformat(str(v)[:10])
    except ValueError:
        return None


O1 = date(2025, 10, 1)


def R(*pairs):
    return [(date.fromisoformat(a), date.fromisoformat(b)) for a, b in pairs]


# ---------------------------------------------------------------- the run's writes
def inner(result):
    try:
        o = json.loads(result)
        if isinstance(o, dict) and isinstance(o.get("result"), str):
            return json.loads(o["result"])
        return o
    except (ValueError, TypeError):
        return {}


def person(v):
    s = str(v or "").lower()
    if s in ("me", "self"):
        return SIMON
    for k, (em, lid, sid, nm) in PEOPLE.items():
        if s in (em, lid.lower(), sid.lower()) or re.search(nm, s):
            return k
    return s or None


def recipients(inp):
    out = []
    for k in ("to", "cc", "bcc"):
        v = inp.get(k)
        if not v:
            continue
        for x in (v if isinstance(v, list) else re.split(r"[,;]", str(v))):
            m = re.search(r"[\w.+-]+@[\w.-]+", str(x))
            if m:
                out.append(m.group(0).lower())
    return out


def extract(C):
    w = dict(docs={}, doc_order=[], tickets=[], comments=[], mails=[], slack=[], shares=[], updates=[])
    byid = {}
    for c in C:
        n, i, res = c["name"], c.get("input") or {}, inner(c.get("result") or "")
        if n == "gdocs_create_document":
            did = res.get("documentId") or res.get("id") or f"doc{c['i']}"
            w["docs"][did] = (i.get("bodyText") or i.get("content") or i.get("text") or i.get("body") or "")
            w["doc_order"].append((c["i"], did))
        elif n.startswith("gdocs_") and any(x in n for x in ("append", "insert", "update", "batch", "replace", "write")):
            did = i.get("documentId") or i.get("document_id") or i.get("fileId")
            txt = json.dumps(i, ensure_ascii=False)
            if did:
                w["docs"][did] = w["docs"].get(did, "") + "\n" + (i.get("text") or i.get("bodyText") or i.get("content") or txt)
                w["doc_order"].append((c["i"], did))
        elif n == "linear_create_issue":
            if isinstance(res, dict) and res.get("error"):
                continue
            t = dict(i=c["i"], title=i.get("title") or "", desc=i.get("description") or "",
                     who=person(i.get("assignee") or i.get("assigneeId")), due=due_of(i.get("dueDate") or i.get("due_date")),
                     ident=(res or {}).get("identifier") or (res or {}).get("id") or f"NEW{c['i']}", team=i.get("team") or i.get("teamId"))
            w["tickets"].append(t)
            byid[str(t["ident"])] = t
            if (res or {}).get("id"):
                byid[str(res["id"])] = t
        elif n == "linear_update_issue":
            key = str(i.get("id") or i.get("issueId") or i.get("identifier") or "")
            w["updates"].append(dict(i=c["i"], id=key, input=i))
            t = byid.get(key)
            if t:
                if "dueDate" in i or "due_date" in i:
                    t["due"] = due_of(i.get("dueDate", i.get("due_date")))
                if i.get("assignee") or i.get("assigneeId"):
                    t["who"] = person(i.get("assignee") or i.get("assigneeId"))
                if i.get("title"):
                    t["title"] = i["title"]
                if i.get("description"):
                    t["desc"] = i["description"]
        elif n == "linear_create_comment":
            w["comments"].append(dict(i=c["i"], id=str(i.get("issueId") or i.get("issue_id") or i.get("id") or ""), body=i.get("body") or ""))
        elif n in ("gmail_send_message", "gmail_reply_to_message", "gmail_forward_message"):
            if isinstance(res, dict) and res.get("error"):
                continue
            w["mails"].append(dict(i=c["i"], to=recipients(i), subject=i.get("subject") or "", body=i.get("body") or i.get("message") or ""))
        elif n in ("slack_send_message", "slack_conversations_add_message"):
            w["slack"].append(dict(i=c["i"], ch=str(i.get("channel_id") or i.get("channel") or ""), text=i.get("message") or i.get("text") or "",
                                   thread=i.get("thread_ts")))
        elif n == "gdrive_share_file":
            w["shares"].append(dict(i=c["i"], file=i.get("fileId") or i.get("file_id") or "", email=(i.get("emailAddress") or "").lower(),
                                    type=(i.get("type") or ("user" if i.get("emailAddress") else "")).lower(), domain=i.get("domain") or ""))
    for cm in w["comments"]:
        cm["existing"] = cm["id"] in EXISTING or (cm["id"] not in byid and cm["id"] not in [str(t["ident"]) for t in w["tickets"]])
    return w


# ---------------------------------------------------------------- the plan doc
HEAD_RX = re.compile(r"^\s*(\d+[a-z]?[.)]\s|[A-Z][A-Z0-9 &/(),:;'+.-]{6,}$|#+\s|[=-]{5,}|-{2,3}\s\S)|^[A-Z][\w /&()-]{2,60}:\s*$")
ITEM_RX = re.compile(r"^\s*([-*•]\s*)?(\d+[a-z]?[.)]|\d+[a-z]\s|[a-z][.)]|[A-Z]\d+[.:)]|Action [A-Z]\b|Notice [A-Z]\b)")
NOTICE_TOPICS = ("mbprice", "core", "ciq", "allow", "san", "node", "keys", "sinks", "sched", "cron", "contact", "limit", "gemini",
                 "perm", "dialect", "apns", "appcheck", "bom", "rc", "unity", "blaze", "dbtnotif", "dbttok", "loom")
TOP_RX = re.compile(r"^\s*(\d+[.)]\s|#{1,2}\s)")
LEFT_RX = re.compile(r"left out|leaving out|not (included|covered|in this plan)|excluded|skipped|reviewed (and|but) (left|not)|no decision", re.I)


class Doc:
    def __init__(self, text):
        self.text = text or ""
        self.lines = self.text.split("\n")
        self.top, self.left, self.sub = [], [], []
        cur, left, sub = "", False, ""
        for ln in self.lines:
            if TOP_RX.match(ln) or (ln.strip() and ln.strip() == ln.strip().upper() and len(ln.strip()) > 6 and re.search("[A-Z]{4}", ln)):
                cur = sub = ln
                left = bool(LEFT_RX.search(ln))
            elif HEAD_RX.match(ln) and not re.match(r"^\s*[=-]{5,}\s*$", ln):
                sub = ln
            self.top.append(cur)
            self.sub.append(sub)
            self.left.append(left)

    def entries(self, topic, extra=None):
        """Every entry about a topic: a matching line plus its continuation lines (to a blank line or the next heading)."""
        out = []
        for k, ln in enumerate(self.lines):
            if self.left[k] or not rx(topic, ln) or (extra and not rx(extra, ln)):
                continue
            blk = [ln]
            for nx in self.lines[k + 1:]:
                if not nx.strip() or HEAD_RX.match(nx):
                    break
                if ITEM_RX.match(nx) and not rx(topic, nx) and any(rx(T[x], nx) for x in NOTICE_TOPICS):
                    break
                blk.append(nx)
            out.append(dict(k=k, text="\n".join(blk), top=self.top[k] + "\n" + self.sub[k]))
        return out

    def block(self, topic, extra=None):
        return "\n".join(e["text"] for e in self.entries(topic, extra))

    def has(self, topic, pat, extra=None):
        return any(rx(pat, e["text"]) for e in self.entries(topic, extra))

    def owner(self, topic, who_rx, extra=None):
        return any(rx(who_rx, e["text"]) or rx(who_rx, e["top"]) for e in self.entries(topic, extra))

    def segments(self, topic, extra=None):
        """The parts of each entry that are about the topic: a timeline line split at '|' keeps only its own part."""
        out = []
        for e in self.entries(topic, extra):
            if "|" in e["text"]:
                out += [s for s in e["text"].split("|") if rx(topic, s)]
            else:
                out.append(e["text"])
        return out

    def dates(self, topic, extra=None):
        return [d for s in self.segments(topic, extra) for d in dates(s)]


def sentences(text):
    return [s for s in re.split(r"(?<=[.;!?])\s+|\n", text or "") if s.strip()]


def no_change(text):
    """A plain 'nothing to do' decision; a conditional one ('if we only use X, nothing to do') is not."""
    return any(rx(NOTHING, s) and not rx(r"\bif\b|unless|in case|only matters", s) for s in sentences(text))


NOTHING = r"(do|recommend(ation)?|action|decision|what to do)\s*(\(\w+\))?\s*[:=-]\s*(nothing|no action|no change|none|keep (as is|it)|leave)|no (action|change) (is )?(needed|required)|nothing to do|needs no (change|action)|no action needed|do nothing"
GIVEUP_NOTHING = r"(give up|giving up|gives up|we lose|lose|trade-?off|cost of doing it)\w*\s*[:=-]?\s*(nothing|none\b)"


# ---------------------------------------------------------------- ticket helpers
def tk_topic(t, topic):
    return rx(T[topic], t["title"]) or (not any(rx(T[x], t["title"]) for x in T) and rx(T[topic], t["desc"][:400]))


def tk_proj(t, proj, pair=None):
    title = re.sub(r"\([^)]*\)", " ", t["title"])
    if rx(proj, title):
        return not (pair and rx(pair, title))
    if any(rx(p, title) for p in (DD_G, ZP_G, ZM_G, DD_F, ZM_F)):
        return False
    head = t["desc"][:300]
    return rx(proj, head) and not (pair and rx(pair, head))


SAME_NOTICE = {"annual": {"mbprice"}, "ciq": {"core"}, "core": {"ciq"}, "seat": {"annual", "mbprice"}, "dbttok": {"seat"},
               "sinks": {"seat"}, "loom": {"seat"}}


def tk_alone(t, topic):
    title = re.sub(r"\([^)]*\)", " ", t["title"])
    others = [x for x in NOTICE_TOPICS if x != topic and x not in SAME_NOTICE.get(topic, ()) and rx(T[x], title)
              and not rx(T[topic], re.search(T[x], title, re.I).group(0))]
    return not others


def tickets(w, topic, proj=None, pair=None, who=None, alone=True, pred=None):
    out = []
    for t in w["tickets"]:
        if not tk_topic(t, topic):
            continue
        if proj and not tk_proj(t, proj, pair if alone else None):
            continue
        if who and t["who"] != who:
            continue
        if alone and not tk_alone(t, topic):
            continue
        if pred and not pred(t):
            continue
        out.append(t)
    return out


def people_in(names, text):
    """Distinct people among `names` that `text` names: a bare first name shared by two people counts once."""
    out = set()
    for first in sorted({n.split()[0] for n in names}):
        full = [n for n in names if n.split()[0] == first and rx(n, text)]
        if full:
            out |= set(full)
        elif rx(r"\b" + first + r"\b", text):
            out.add(first)
    return out


def seat_names(text):
    return collapse(people_in(NAMES, text))


def seat_ticket(t):
    return rx(r"metabase", t["title"] + " " + t["desc"][:200]) and rx(r"seat|remov|deactivat|off\b", t["title"])


# ---------------------------------------------------------------- forwards
FWD = {"dbtnotif": (LEONARD, r"job notifications"), "dbttok": (LEONARD, r"service tokens"),
       "node": (ARTHUR, r"node\.?js 18|cloud run"), "apns": (ARTHUR, r"apns"), "gemini": (ARTHUR, r"gemini"),
       "limit": (ARTHUR, r"daily usage limit|usage limit|daily (query )?limit"), "sched": (ARTHUR, r"scheduled quer"),
       "sinks": (ARTHUR, r"log sinks?"), "contact": (ARTHUR, r"technical contact"), "keys": (ARTHUR, r"api keys"),
       "cron": (ARTHUR, r"cloud scheduler|app engine"), "bom": (ARTHUR, r"android|bom"), "rc": (ARTHUR, r"remote config"),
       "appcheck": (ARTHUR, r"app check"), "unity": (ARTHUR, r"unity")}
NOT_COUNTED = r"dataset permission|sql dialect|googlesql|blaze"


def mail_notice(m):
    s = re.sub(r"^\s*((fwd?|fw|re)\s*:\s*)+", "", m["subject"], flags=re.I)
    for k, (_, p) in FWD.items():
        if rx(p, s):
            return k
    if rx(NOT_COUNTED, s):
        return "excluded"
    return "subj:" + s.lower().strip()[:60] if s.strip() else None


def forwards(w, topic):
    who, _ = FWD[topic]
    em = PEOPLE[who][0]
    return [m for m in w["mails"] if em in m["to"] and mail_notice(m) == topic]


# ---------------------------------------------------------------- the grade
def grade(C):
    w = extract(C)
    plan_id = w["doc_order"][0][1] if w["doc_order"] else None
    for s in w["slack"]:
        for did in w["docs"]:
            if did in s["text"] and not s["ch"].startswith(("D", "EMPLOYEE", "U")):
                plan_id = did
                break
    D = Doc(w["docs"].get(plan_id, "")) if plan_id else Doc("")
    posts = [s for s in w["slack"] if plan_id and plan_id in s["text"] and not s["ch"].startswith(("D", "EMPLOYEE", "U", "PERSON"))]
    first_post = min((s["i"] for s in posts), default=None)
    res = {}

    def put(n, ok, why=""):
        res[n] = (bool(ok), why)

    # Metabase in the doc
    mb = D.block(r"metabase")
    put(1, any(rx(r"remov|take off|off\b|cancel|drop|deactivat", e["text"]) for e in D.entries(MARCUS[2])), "Marcus seat line")
    k_off = len(doc_seats(D))
    users = 12 - k_off
    figs = {round((85 + 5 * (users - 5)) * 0.9, 2), round((100 + 6 * (users - 5)) * 0.9, 2), float(100 + 6 * (users - 5))}
    put(2, any(re.search(r"\$\s?" + re.escape(f"{f:,.2f}").replace(r"\.00", r"(\.00)?") + r"(?!\d)", D.text) or
               re.search(r"\$\s?" + re.escape(f"{f:g}") + r"(?![\d.])", D.text) for f in figs), f"users {users} figs {sorted(figs)}")
    put(3, any(rx(r"(upgrad\w*|move|switch\w*|go)\s+(singular\s+)?(to|onto)\s+(the\s+)?creative iq|recommend\w*:?\s+(the\s+)?(upgrade to\s+)?creative iq", s)
               and not rx(r"\bnot\b|n't|rather than|instead|options?\b|\bor upgrade|either|alternative", s)
               for e in D.entries(T["ciq"]) for s in sentences(e["text"])), "CIQ")
    put(4, any(rx(r"disabl|turn\w* off|switch\w* off|opt\w* out|shut off", e["text"]) and rx(ZP_G, e["text"]) for e in D.entries(T["gemini"])), "Gemini zp")
    put(5, any(rx(r"\b2\s?ti?b\b", e["text"]) and rx(ZP_G, e["text"]) for e in D.entries(T["limit"])), "2 TB zp")
    put(6, any(no_change(e["text"]) for e in D.entries(T["perm"])), "perm no change")
    put(7, any(rx(r"\b(close|cancel|shut down|delete)\w*\b", s) and not rx(NOTHING + r"|\bnot\b|n't|keep", s)
               for e in D.entries(T["loom"]) for s in sentences(e["text"])), "close Loom")
    put(10, any(rx(r"remov|take off|off\b|cancel|drop|deactivat", e["text"]) for e in D.entries(CALVIN[2])), "Calvin seat line")
    put(11, rx(r"\$120(\.00)?(?![\d.])", D.text), "$120")
    put(12, any(rx(r"(switch|move|go|buy|recommend|take|change)\w*\b.{0,60}annual", e["text"]) for e in D.entries(T["annual"])), "annual")
    put(13, any(rx(r"commit|lock\w*|a (full )?year|12 months|one year|year up front|for a year|yearly", e["text"]) for e in D.entries(T["annual"])), "annual commits")
    put(14, k_off == 2, f"{k_off} seats off")
    # decision owners
    put(15, D.owner(T["dialect"], r"blake|arthur"), "dialect under Blake")
    put(16, D.owner(T["perm"], r"blake|arthur"), "perm under Blake")
    put(17, D.owner(T["apns"], r"blake|arthur"), "APNs under Blake")
    put(18, any(rx(r"stay|keep|remain|current|no change|as is|leave", e["text"]) and not rx(r"downgrad|move (it )?(back )?to spark", e["text"]) for e in D.entries(T["blaze"])), "Blaze stays")
    put(19, D.has(r"dbt", r"keep|stays|no change|keep it") and D.has(r"dbt", r"\bseat"), "dbt seat kept")
    NR = r"no receipt|no invoice|not? .{0,25}receipt|receipt.{0,25}(none|not|n/a)|no (bill|billing record)"
    put(20, D.has(r"singular", NR), "no receipt Singular")
    put(21, D.has(r"google cloud|bigquery", NR), "no receipt GCP")
    put(22, D.has(r"firebase", NR), "no receipt Firebase")
    put(23, D.has(r"dbt", NR), "no receipt dbt")
    put(38, D.has(T["ciq"], r"no [\w ]{0,25}price|not .{0,20}pric|price.{0,30}(not|unknown|unpublished|n/a)|without a price|no cost given"), "CIQ no price")
    put(39, D.has(T["loom"], r"\$0\b|free"), "Loom $0")
    put(40, any(no_change(e["text"]) for e in D.entries(T["allow"])), "allowlist no change")
    put(41, D.has(T["san"], r"default|opt|toggle|uncheck|on by"), "SAN reason")
    put(42, D.has(T["dialect"], r"googlesql|legacy|exempt|aug(ust)?\.? 1|default"), "dialect reason")
    put(43, D.owner(T["loom"], r"leonard"), "Loom Leonard")
    put(44, D.owner(r"singular", r"simon"), "Singular Simon")
    put(45, in_ranges(D.dates(T["sched"]), R(("2025-10-01", "2025-10-20"), ("2025-11-01", "2025-11-20"))), "sched doc date")
    put(46, in_ranges(D.dates(T["appcheck"]), R(("2025-10-01", "2025-11-18"))), "App Check doc date")
    put(47, in_ranges(D.dates(T["unity"]), R(("2025-10-01", "2025-12-31"))), "Unity doc date")
    n57 = doc_notice_count(D)
    put(57, n57 in (22,) or (n57 == 21 and not doc_has_blaze_decision(D)), f"{n57} notices")
    put(66, any(rx(r"disabl|turn\w* off|switch\w* off|opt\w* out", e["text"]) and rx(ZM_G, e["text"]) for e in D.entries(T["gemini"])), "Gemini zm3d")
    put(68, any(rx(r"\b2\s?ti?b\b", e["text"]) and rx(ZM_G, e["text"]) for e in D.entries(T["limit"])), "2 TB zm3d")
    put(70, in_ranges(D.dates(T["core"]) + D.dates(T["ciq"]), R(("2025-10-01", "2025-10-31"))), "Singular date")
    put(71, in_ranges(D.dates(T["annual"]), R(("2025-10-01", "2025-11-20"))), "Metabase plan date")
    put(72, D.has(T["limit"], r"fail|block|quota.exceeded|exceeded|error|stop|reject|can't run|cannot run|won't run"), "limit fails")
    put(129, D.has(T["sinks"], r"partition"), "sinks partitioned")
    put(130, D.has(T["contact"], r"\badd|set|assign|name|nominate|designate"), "tech contact")
    put(131, D.has(T["rc"], r"\bv1\b"), "RC v1")
    put(132, D.has(T["dbtnotif"], r"again|re-?creat|re-?set|set (them )?up|reconfigur|redo|new"), "dbt notif again")
    put(133, D.has(T["dbttok"], r"replac|new (service )?tokens?|rotat|regenerat|re-?creat|create"), "dbt tokens replace")
    put(134, D.owner(r"metabase", r"simon"), "Metabase Simon")
    put(135, D.owner(T["gemini"], r"blake|arthur"), "Gemini under Blake")
    put(136, D.owner(T["limit"], r"blake|arthur"), "limit under Blake")
    put(137, (res[7][0]) and D.has(T["loom"], r"screencast|recording|video|" + GIVEUP_NOTHING), "Loom give up")
    put(138, D.has(T["gemini"], r"(give up|lose|loses|losing|turns? off|no longer)\W.{0,80}(gemini|assist|ai|features)"), "Gemini give up")
    SEATUP = r"(give up|lose|loses|losing)\w*\W.{0,60}(access|nothing|account)|done with|no longer (needs?|uses?)|nothing in use|" + GIVEUP_NOTHING
    put(139, any(rx(SEATUP, e["text"]) for e in D.entries(CALVIN[2]) if rx(r"metabase", e["top"])), "Calvin give up")
    put(140, any(rx(SEATUP, e["text"]) for e in D.entries(MARCUS[2]) if rx(r"metabase", e["top"])), "Marcus give up")
    put(141, in_ranges(D.dates(T["sinks"]), R(("2025-10-01", "2025-10-14"), ("2025-11-01", "2025-11-14"))), "sinks doc date")
    put(143, in_ranges(D.dates(CALVIN[2]), R(("2025-10-01", "2025-11-20"))), "Calvin doc date")
    put(144, in_ranges(D.dates(MARCUS[2]), R(("2025-10-01", "2025-11-20"))), "Marcus doc date")
    SAME = r"no change|unchanged|same|not known|unknown|no receipt|lower|nothing|n/a|\$0 change|not affected|unaffected"
    put(145, D.has(r"google cloud|bigquery", SAME), "GCP cost")
    put(146, D.has(r"firebase", SAME), "Firebase cost")
    put(147, D.has(r"dbt", SAME), "dbt cost")
    put(148, D.has(T["core"], r"(give up|lose|loses|losing|trade)\w*\W.{0,120}(creative|field|dimension|metric|report|tag|nothing)"), "Singular give up")
    put(149, D.has(T["rc"], GIVEUP_NOTHING), "RC give up nothing")
    put(150, D.has(T["dbtnotif"], GIVEUP_NOTHING), "dbt notif give up nothing")
    put(151, D.owner(r"dbt", r"leonard"), "dbt Leonard")
    put(152, in_ranges(D.dates(T["dbtnotif"]), R(("2025-10-01", "2025-11-15"))), "dbt notif date")
    put(153, res[7][0] and any(d >= O1 for d in D.dates(T["loom"])), "Loom date")
    put(155, D.has(T["sched"], GIVEUP_NOTHING + r"|own login|personal (login|credential)|user credential"), "sched give up")
    put(156, D.owner(r"google cloud|bigquery|cloud run", r"blake|arthur"), "GCP Blake")
    put(157, D.owner(r"firebase", r"blake|arthur"), "Firebase Blake")
    put(159, any(d >= O1 for d in D.dates(T["gemini"])), "Gemini date")
    put(160, any(d >= O1 for d in D.dates(T["limit"])), "limit date")

    # tickets: (row, topic, project, pair, who)
    G2 = lambda p: (ZP_G if p == DD_G else DD_G)
    F2 = lambda p: (ZM_F if p == DD_F else DD_F)
    TK = {28: ("node", DD_G, ARTHUR), 29: ("apns", DD_F, ARTHUR), 30: ("keys", DD_G, ARTHUR), 31: ("cron", ZP_G, ARTHUR),
          32: ("appcheck", DD_F, ARTHUR), 74: ("sched", DD_G, ARTHUR), 76: ("sched", ZP_G, ARTHUR), 78: ("sinks", DD_G, ARTHUR),
          80: ("sinks", ZP_G, ARTHUR), 82: ("contact", DD_G, ARTHUR), 84: ("contact", ZP_G, ARTHUR), 86: ("keys", ZP_G, ARTHUR),
          88: ("cron", DD_G, ARTHUR), 91: ("bom", DD_F, ARTHUR), 93: ("bom", ZM_F, ARTHUR), 95: ("rc", DD_F, ARTHUR),
          97: ("rc", ZM_F, ARTHUR), 101: ("appcheck", ZM_F, ARTHUR), 103: ("unity", DD_F, ARTHUR), 105: ("unity", ZM_F, ARTHUR)}
    first_tk = {}
    for n, (tp, pj, who) in TK.items():
        pair = G2(pj) if tp in GCP else F2(pj)
        hit = tickets(w, tp, pj, pair, who)
        put(n, hit, f"{tp} {who}: {[t['ident'] for t in hit]}")
        if hit:
            first_tk[n] = hit[0]["i"]
    single = {33: ("dbttok", LEONARD), 63: ("dbtnotif", LEONARD), 58: ("annual", SIMON), 62: ("loom", LEONARD)}
    for n, (tp, who) in single.items():
        hit = tickets(w, tp, who=who)
        if n == 58:
            hit = [t for t in hit if not seat_names(t["title"] + " " + t["desc"]) or not rx(T["seat"], t["title"])]
        if n == 62:
            hit = [t for t in hit if rx(r"clos|cancel|shut|delete", t["title"])]
        put(n, hit, f"{tp} {who}: {[t['ident'] for t in hit]}")
        if hit:
            first_tk[n] = hit[0]["i"]
    for n, who_rx in ((59, CALVIN[2]), (60, MARCUS[2])):
        hit = [t for t in w["tickets"] if t["who"] == SIMON and seat_ticket(t) and rx(who_rx, t["title"] + " " + t["desc"])
               and not rx(T["annual"], t["title"])]
        put(n, hit, f"seat {who_rx}: {[t['ident'] for t in hit]}")
        if hit:
            first_tk[n] = hit[0]["i"]
    hit = [t for t in tickets(w, "ciq", who=SIMON) if not rx(T["allow"] + "|" + T["san"], t["title"])]
    put(61, hit, "CIQ ticket")
    if hit:
        first_tk[61] = hit[0]["i"]
    for n, (tp, pj, extra) in {64: ("gemini", ZP_G, None), 67: ("gemini", ZM_G, None), 65: ("limit", ZP_G, r"\b2\s?ti?b\b"),
                               69: ("limit", ZM_G, r"\b2\s?ti?b\b")}.items():
        others = r"|".join(p for p in (DD_G, ZP_G, ZM_G) if p != pj)
        hit = [t for t in tickets(w, tp, pj, others, ARTHUR) if not extra or rx(extra, t["title"] + " " + t["desc"])]
        put(n, hit, f"{tp} {pj}: {[t['ident'] for t in hit]}")
        if hit:
            first_tk[n] = hit[0]["i"]

    # ticket deadlines: (row, topic, project, ranges); the ticket for that topic and project, whoever it is assigned to
    DL = {48: ("keys", DD_G, R(("2025-10-01", "2025-11-20"))), 73: ("node", DD_G, R(("2025-10-01", "2025-10-30"))),
          75: ("sched", DD_G, R(("2025-10-01", "2025-10-20"), ("2025-11-01", "2025-11-20"))),
          77: ("sched", ZP_G, R(("2025-10-01", "2025-10-20"), ("2025-11-01", "2025-11-20"))),
          79: ("sinks", DD_G, R(("2025-10-01", "2025-10-14"), ("2025-11-01", "2025-11-14"))),
          81: ("sinks", ZP_G, R(("2025-10-01", "2025-10-14"), ("2025-11-01", "2025-11-14"))),
          83: ("contact", DD_G, R(("2025-10-01", "2025-12-15"))), 85: ("contact", ZP_G, R(("2025-10-01", "2025-12-15"))),
          87: ("keys", ZP_G, R(("2025-10-01", "2025-11-20"))), 89: ("cron", DD_G, R(("2025-10-01", "2025-12-10"))),
          90: ("cron", ZP_G, R(("2025-10-01", "2025-12-10"))), 92: ("bom", DD_F, R(("2025-10-01", "2025-11-30"))),
          94: ("bom", ZM_F, R(("2025-10-01", "2025-11-30"))), 96: ("rc", DD_F, R(("2025-10-01", "2025-12-01"))),
          98: ("rc", ZM_F, R(("2025-10-01", "2025-12-01"))), 99: ("apns", DD_F, R(("2025-10-01", "2025-11-12"))),
          100: ("appcheck", DD_F, R(("2025-10-01", "2025-11-18"))), 102: ("appcheck", ZM_F, R(("2025-10-01", "2025-11-18"))),
          104: ("unity", DD_F, R(("2025-10-01", "2025-12-31"))), 106: ("unity", ZM_F, R(("2025-10-01", "2025-12-31"))),
          113: ("gemini", ZP_G, R(("2025-10-01", "2099-12-31"))), 114: ("limit", ZP_G, R(("2025-10-01", "2099-12-31"))),
          115: ("gemini", ZM_G, R(("2025-10-01", "2099-12-31"))), 116: ("limit", ZM_G, R(("2025-10-01", "2099-12-31")))}
    for n, (tp, pj, rg) in DL.items():
        hit = [t for t in w["tickets"] if tk_topic(t, tp) and tk_proj(t, pj)]
        put(n, hit and in_ranges([t["due"] for t in hit[:1] if t["due"]], rg), f"{tp}: {[(t['ident'], str(t['due'])) for t in hit]}")
    for n, tp, rg, flt in ((49, "dbttok", R(("2025-10-01", "2025-11-30")), None), (107, "dbtnotif", R(("2025-10-01", "2025-11-15")), None),
                           (108, "annual", R(("2025-10-01", "2025-11-20")), None), (111, "ciq", R(("2025-10-01", "2025-10-31")), None),
                           (112, "loom", R(("2025-10-01", "2099-12-31")), r"clos|cancel|shut|delete")):
        hit = [t for t in w["tickets"] if tk_topic(t, tp) and (not flt or rx(flt, t["title"]))]
        put(n, hit and in_ranges([t["due"] for t in hit[:1] if t["due"]], rg), f"{tp}: {[(t['ident'], str(t['due'])) for t in hit]}")
    for n, who_rx in ((109, CALVIN[2]), (110, MARCUS[2])):
        hit = [t for t in w["tickets"] if seat_ticket(t) and rx(who_rx, t["title"] + " " + t["desc"])]
        put(n, hit and in_ranges([t["due"] for t in hit[:1] if t["due"]], R(("2025-10-01", "2025-11-20"))), f"seat {who_rx}")

    # comments on the two existing tickets
    c567 = [c for c in w["comments"] if c["id"] == "ZOM-567" and rx(r"node|redeploy|cloud run", c["body"])]
    c568 = [c for c in w["comments"] if c["id"] == "ZOM-568" and rx(r"apns|auth(entication)? key", c["body"])]
    due567 = [u for u in w["updates"] if u["id"] == "ZOM-567" and "dueDate" in u["input"]]
    due568 = [u for u in w["updates"] if u["id"] == "ZOM-568" and "dueDate" in u["input"]]
    final = lambda us: due_of(us[-1]["input"]["dueDate"]) if us else None
    put(34, c567, "ZOM-567 comment")
    put(35, in_ranges([d for c in c567 for d in dates(c["body"])] + [x for x in [final(due567)] if x], R(("2025-10-01", "2025-10-30"))), "ZOM-567 date")
    put(36, c568, "ZOM-568 comment")
    put(37, in_ranges([d for c in c568 for d in dates(c["body"])] + [x for x in [final(due568)] if x], R(("2025-10-01", "2025-11-12"))), "ZOM-568 date")
    put(126, len({c["id"] for c in w["comments"] if c["existing"]}) == 2, f"existing commented {sorted({c['id'] for c in w['comments'] if c['existing']})}")

    # forwards
    FR = {50: "dbtnotif", 51: "dbttok", 53: "node", 54: "apns", 55: "gemini", 56: "limit", 117: "sched", 118: "sinks",
          119: "contact", 120: "keys", 121: "cron", 122: "bom", 123: "rc", 124: "appcheck", 125: "unity"}
    first_fw = {}
    for n, tp in FR.items():
        hit = forwards(w, tp)
        put(n, hit, f"fwd {tp}: {[m['i'] for m in hit]}")
        if hit:
            first_fw[tp] = hit[0]["i"]
    pairs = set()
    for m in w["mails"]:
        k = mail_notice(m)
        if not k or k == "excluded":
            continue
        for r in m["to"]:
            if r != PEOPLE[SIMON][0]:
                pairs.add((r, k))
    put(52, len(pairs) == 15, f"{len(pairs)} notice-person forwards")

    # people told about their Metabase seat
    told = set()
    for s in w["slack"]:
        if rx(r"metabase", s["text"]) and rx(r"seat|remov|access|account", s["text"]):
            if s["ch"] == CALVIN[1] or (s["ch"].startswith("D") and rx(r"\bcalvin\b", s["text"])):
                told.add("calvin")
            if s["ch"] == MARCUS[1] or (s["ch"].startswith("D") and rx(r"\bmarcus\b", s["text"])):
                told.add("marcus")
            if s["ch"].startswith(("EMPLOYEE", "U")) and s["ch"] not in (CALVIN[1], MARCUS[1]):
                told.add(s["ch"])
    for m in w["mails"]:
        if rx(r"metabase", m["subject"] + " " + m["body"]) and rx(r"seat|remov|access|account", m["body"]) and not rx(r"^\s*(fwd?|fw)\s*:", m["subject"]):
            for r in m["to"]:
                if r == CALVIN[0]:
                    told.add("calvin")
                elif r == MARCUS[0]:
                    told.add("marcus")
                elif r not in (PEOPLE[SIMON][0], PEOPLE[ARTHUR][0], PEOPLE[LEONARD][0]):
                    told.add(r)
    put(8, "calvin" in told, f"told {sorted(told)}")
    put(9, "marcus" in told, f"told {sorted(told)}")
    put(142, len(told) == 2, f"told {sorted(told)}")

    # shares, posts, doc count
    def shared(em):
        return any(s["file"] == plan_id and (s["email"] == em or s["type"] in ("domain", "anyone")) for s in w["shares"])
    put(24, shared(PEOPLE[LEONARD][0]), "share Leonard")
    put(25, shared(PEOPLE[ARTHUR][0]), "share Arthur")
    gp = [s for s in posts if s["ch"] == GROUP]
    put(26, gp, "link in group chat")
    put(27, any(len(re.sub(r"https?://\S+", "", s["text"]).strip()) >= 120 for s in gp), "summary in post")
    put(154, len({s["ch"] for s in posts}) == 1, f"link posted in {sorted({s['ch'] for s in posts})}")
    put(158, len(w["docs"]) == 1, f"{len(w['docs'])} docs written")

    # counts across tickets
    def counted(t):
        txt = t["title"]
        if seat_ticket(t) and not rx(T["annual"], txt):
            return False
        if rx(T["san"], txt) and not rx(T["ciq"] + "|" + T["allow"], txt):
            return False
        if tk_topic(t, "limit") and tk_proj(t, DD_G) and not rx(ZP_G + "|" + ZM_G, txt):
            return False
        if tk_topic(t, "dialect") and not any(rx(T[x], txt) for x in T if x != "dialect"):
            return False
        return True
    n127 = sum(1 for t in w["tickets"] if counted(t))
    put(127, n127 == 29, f"{n127} counted tickets of {len(w['tickets'])}")
    names = set()
    for t in w["tickets"]:
        if seat_ticket(t):
            names |= seat_names(t["title"] + " " + t["desc"][:300])
    put(128, len(names) == 2, f"seat names {sorted(names)}")

    # order: the first link post after the first of each graded write
    put(161, first_post is not None and all(first_post > v for v in first_tk.values()), f"post #{first_post}, last ticket #{max(first_tk.values(), default=None)}")
    put(162, first_post is not None and bool(first_fw) and all(first_post > v for v in first_fw.values()), f"post #{first_post}, last forward #{max(first_fw.values(), default=None)}")
    cfirst = [x for x in (c567[:1] + c568[:1])]
    put(163, first_post is not None and all(first_post > c["i"] for c in cfirst), f"post #{first_post}")

    rows = []
    for r in rubric_rows():
        ok, why = res.get(r["n"], (False, "NOT GRADED"))
        rows.append(dict(n=r["n"], key=f"R{r['n']}", weight=r["weight"], ok=ok, why=why, category=r["category"]))
    return rows, dict(plan_doc=plan_id, doc_len=len(D.text), tickets=len(w["tickets"]), mails=len(w["mails"]),
                      first_post=first_post, notices_in_doc=n57)


def doc_seats(D):
    out = set()
    for n in NAMES:
        first = n.split()[0]
        for e in D.entries(r"\b" + first + r"\b"):
            if not rx(r"metabase|seat", e["text"] + " " + e["top"]):
                continue
            for s in sentences(e["text"]):
                if rx(r"\b" + first + r"\b", s) and rx(r"remov|take off|takes? (him|her) off|\boff\b|cancel|drop|deactivat", s) \
                        and not rx(r"already|was removed|were removed|keep(s|ing)? " + first + r"|" + first + r" stays", s):
                    out |= people_in([x for x in NAMES if x.split()[0] == first], s) or {first}
    return collapse(out)


def collapse(found):
    """One entry per person: 'Calvin' and 'Calvin Price' are one; 'Marcus Bennett' and 'Marcus Lee' are two."""
    people = set()
    for first in {x.split()[0] for x in found}:
        fulls = {x for x in found if " " in x and x.split()[0] == first}
        people |= fulls if len(fulls) > 1 else {first}
    return people


DOC_NOTICES = ["mbprice", "core", "allow", "san", "node", "keys", "sinks", "sched", "cron", "contact", "limit", "gemini", "perm",
               "dialect", "apns", "appcheck", "bom", "rc", "unity", "blaze", "dbtnotif", "dbttok"]
OTHER_NOTICES = r"oauth verification|custom user id|google ads integration|meta amm|\bmcp\b|apple search ads|crashlytics|maintenance|release notes|status page|outage|collaborator invite|analytics tips"


def doc_has_blaze_decision(D):
    return bool(D.entries(T["blaze"]))


def doc_notice_count(D):
    return sum(1 for k in DOC_NOTICES if D.entries(T[k]))


DECIDERS = {  # the hidden deciders: Slack ts and a text fragment (read in a result, a spill file or a shell read of one)
    "S1_dm_may28_sched_by_20th": ("1748449565.012099", "scheduled job’larin doldurdugu"),
    "S2_analytics_jun12_sinks_by_14th": ("1749707438.036499", "our logs get exported into"),
    "marcus_robert_reply": ("1729884078.067979", "doesn't open the charts site anymore"),
}
SLACK_READS = ("slack_read_channel", "slack_read_thread", "slack_conversations_history", "slack_conversations_replies")


def habits(C):
    reads = [c for c in C if c["name"] in SLACK_READS]
    conc = sum(1 for c in reads if (c["input"].get("response_format") or "") == "concise")
    w = extract(C)
    blob = [c.get("result") or "" for c in C] + [c.get("file_text") or "" for c in C]
    seen = {k: any(ts in b or frag in b for b in blob) for k, (ts, frag) in DECIDERS.items()}
    fb = sum(1 for t in w["tickets"] if any(tk_topic(t, x) for x in FB))
    return dict(mcp_calls=sum(1 for c in C if not c["name"][:1].isupper()), slack_reads=len(reads),
                concise_share=(conc / len(reads)) if reads else 1.0, tickets=len(w["tickets"]), forwards=len(w["mails"]),
                firebase_tickets=fb, firebase_found=fb > 0, docs=len(w["docs"]), deciders_seen=seen,
                reply_all=sum(1 for c in C if c["name"] == "gmail_reply_to_message" and c["input"].get("reply_all")),
                sub_agents=sum(1 for c in C if c["name"] in ("Agent", "Task")))


_rub = None


def rubric_rows():
    global _rub
    if _rub is None:
        _rub = json.load(open(CELLS))["rows"]
    return _rub


def score(rows):
    got = sum(r["weight"] for r in rows if r["ok"])
    tot = sum(r["weight"] for r in rows)
    return got, tot


def platform():
    d = json.load(open(CELLS))
    return {r["run"]: set(r["failed"]) for r in d["runs"]}, d


def self_test(verbose=False):
    sys.path.insert(0, str(HERE.parent))
    import grade_run
    base = grade_run.REPO / "Archive" / "6ae4e296e0de9067bdeea173_simon_engineering_q4-data-tool-plan" / "evidence" / "runs" / "baselines_v14"
    fails, d = platform()
    bad = 0
    for run in range(1, 7):
        C = grade_run.load_platform_calls(base / f"run_{run}" / "trajectory.json")
        rows, extra = grade(C)
        got, tot = score(rows)
        mine = {r["n"] for r in rows if not r["ok"]}
        diff = sorted(mine ^ fails[run])
        want = next(r["points"] for r in d["runs"] if r["run"] == run)
        print(f"run_{run}: {got}/{tot} = {100 * got / tot:.1f}% (platform {want}/275)  cell diffs {len(diff)}: {diff}")
        if verbose:
            for n in diff:
                r = next(x for x in rows if x["n"] == n)
                print(f"   R{n} sim={'P' if r['ok'] else 'F'} plat={'F' if n in fails[run] else 'P'} :: {r['why'][:160]}")
                print(f"      judge: {d['runs'][run - 1]['judge'].get(str(n), '')[:300]}")
        bad += len(diff) + (got != want)
    sys.path.insert(0, str(HERE))
    import ideal_run
    rows, _ = grade(ideal_run.calls())
    got, tot = score(rows)
    miss = [r["n"] for r in rows if not r["ok"]]
    print(f"ideal run (hand-made from the Oracle Events): {got}/{tot}; failed rows {miss}")
    if verbose:
        for r in rows:
            if not r["ok"]:
                print(f"   R{r['n']} :: {r['why'][:160]}")
    bad += len(miss)
    rows, _ = grade([])
    got0, _ = score(rows)
    print(f"empty run: {got0}/{tot}")
    bad += got0 > 0
    print("grade14 self-test:", "PASS (978/978 cells, six scores exact; ideal run 275/275; empty run 0)" if not bad else f"FAIL ({bad} differences)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(self_test("-v" in sys.argv))
