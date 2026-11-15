#!/usr/bin/env python3
"""Lever supply census: natural instances of each lever's record genre, per persona, in the base universe.

Read-only over the local PostgreSQL universe (SELECT only, read-only transactions). Stdlib plus a psql subprocess.

    python3 docs/lever_mining/scripts/supply_census.py                     # print the generated markdown
    python3 docs/lever_mining/scripts/supply_census.py --write             # refresh the generated block in SUPPLY.md
    python3 docs/lever_mining/scripts/supply_census.py --db hg_2026_02_14 --clock 2026-02-14 --write

A persona's view follows docs/query_library/profile/PROFILE.sql and the house default (OC-14): Slack channels whose
members_json holds the persona's Slack id (member-only), the persona's own Gmail mailbox (user_email), Drive files the
persona owns or is named on (shared_with_emails_json) or that are domain/anyone visible, calendar events on the
persona's calendar or listing the persona as attendee, Linear issues the persona created or is assigned.

Addresses in this base are tokenised (SVC_nnnn_EMAIL, PERSON_nnnn_EMAIL), so "service domain" is read from the
sender token prefix SVC_ plus the DKIM d= domain of the stored headers, never from the address text.
"""
import argparse
import collections
import csv
import datetime as dt
import io
import json
import os
import re
import subprocess
import sys
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
SUPPLY_MD = os.path.join(HERE, "..", "SUPPLY.md")
BEGIN, END = "<!-- census:begin -->", "<!-- census:end -->"
DAY = 86400

csv.field_size_limit(sys.maxsize)


# ---------------------------------------------------------------- psql

class DB:
    def __init__(self, a):
        self.base = [a.psql, "-X", "-q", "-h", a.host, "-p", str(a.port), "-U", a.user, "-d", a.db,
                     "-v", "ON_ERROR_STOP=1", "--csv"]
        self.env = dict(os.environ, PGOPTIONS="-c default_transaction_read_only=on")

    def rows(self, sql):
        """Stream rows (lists of str) of one SELECT."""
        if not re.match(r"\s*(WITH|SELECT)\b", sql, re.I):
            raise SystemExit("refusing a non-SELECT statement")
        p = subprocess.Popen(self.base + ["-c", sql], stdout=subprocess.PIPE, env=self.env)
        r = csv.reader(io.TextIOWrapper(p.stdout, encoding="utf-8", errors="replace", newline=""))
        next(r, None)
        for row in r:
            yield row or [""]
        if p.wait() != 0:
            raise SystemExit("psql failed on: " + sql[:200])

    def all(self, sql):
        return list(self.rows(sql))


# ---------------------------------------------------------------- text helpers

WORD = re.compile(r"\w+", re.U)
TR_CHARS = set("ğĞıİşŞ")
TR_STRONG = {"için", "icin", "değil", "degil", "gibi", "olarak", "şimdi", "simdi", "çok", "cok", "ama", "tamam",
             "evet", "hayır", "hayir", "abi", "hocam", "yani", "olur", "olsun", "bunu", "şey", "sey", "lazım",
             "lazim", "oldu", "bence", "zaten", "hemen", "sonra", "önce", "artık", "artik", "çünkü", "cunku",
             "herkes", "kadar", "yok", "bir", "ile", "neden", "yaptım", "geldi", "nasıl", "nasil", "şu", "ve",
             "biz", "siz", "onu", "mı", "mi", "mu", "mü", "bi", "da", "de"}
TR_AMBIG = {"mi", "da", "de", "bi", "ve", "bir", "ile", "biz", "siz"}
NONLATIN = re.compile(r"[\u0400-\u04FF\u0600-\u06FF\u3040-\u30FF\u4E00-\u9FFF\uAC00-\uD7AF]")
LIST_LINE = re.compile(r"^\s*(?:[•\-\*–▪◦]|\d{1,2}[.)]|[a-z][.)])\s+\S", re.M)
YOUR_LIST = re.compile(r"\b(?:your|ur|ya) (?:list|lists|sheet|notes)\b|\bfrom the list you\b", re.I)
STOP_PARTS = {"the", "and", "for", "with", "you", "your", "our", "are", "was", "not", "but", "all", "any", "some",
              "every", "one", "out", "off", "over", "under", "back", "where", "what", "how", "who", "why",
              "when", "self", "after", "time", "where", "there", "here", "then", "them", "they", "this",
              "that", "thing", "body", "ever", "way", "ways", "day", "days", "may", "can", "who", "his", "her",
              "him", "its", "into", "onto", "upon", "within", "without", "less", "more", "most", "side",
              "work", "end", "ing", "ion", "ment", "able", "ness", "ers", "est", "ted", "ies", "ally"}


def is_turkish(text):
    toks = [t.lower() for t in WORD.findall(text)]
    if len(toks) < 3:
        return False
    hits = {t for t in toks if t in TR_STRONG}
    strong = hits - TR_AMBIG
    if any(c in TR_CHARS for c in text):
        return len(hits) >= 1
    return len(strong) >= 2 and len(hits) >= 3


def fold(w):
    w = w.replace("ı", "i").replace("İ", "i")
    return "".join(c for c in unicodedata.normalize("NFKD", w) if not unicodedata.combining(c))


EXT = re.compile(r"\.(docx?|pdf|md|txt|xlsx?|pptx?|csv|rtf|odt|key|pages)$", re.I)


def norm_title(name):
    s = unicodedata.normalize("NFKC", name or "").lower()
    s = EXT.sub("", s.strip())
    s = re.sub(r"\s*\(\d+\)\s*$", "", s)
    toks = WORD.findall(s)
    return tuple(toks)


URL_OR_ADDR = re.compile(r"https?://\S+|[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
LINK_ID = re.compile(r"/(?:d|folders)/([A-Za-z0-9_-]{20,})|[?&]id=([A-Za-z0-9_-]{20,})")


def emails_of(js):
    try:
        v = json.loads(js or "[]")
    except ValueError:
        return []
    out = []
    for x in v if isinstance(v, list) else []:
        if isinstance(x, dict):
            e = x.get("email") or ""
        else:
            e = str(x)
        if e:
            out.append(e.lower())
    return out


def internal(e):
    return e.endswith("@harmonygames.co") or e.startswith("employee_")


# ---------------------------------------------------------------- title matcher

class TitleIndex:
    """Contiguous-token lookup of normalised Drive titles; mentions[title] = set of containers."""

    def __init__(self, titles):
        self.first = collections.defaultdict(set)
        for t in titles:
            if t:
                self.first[t[0]].add(len(t))
        self.titles = set(titles)
        self.mentions = collections.defaultdict(set)

    def scan(self, text, container):
        toks = [t.lower() for t in WORD.findall(text)]
        n = len(toks)
        for i, t in enumerate(toks):
            lens = self.first.get(t)
            if not lens:
                continue
            for L in lens:
                if i + L <= n:
                    k = tuple(toks[i:i + L])
                    if k in self.titles:
                        self.mentions[k].add(container)


# ---------------------------------------------------------------- census

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--psql", default="/opt/homebrew/opt/postgresql@16/bin/psql")
    ap.add_argument("--host", default=os.path.expanduser("~/.hg_localdb/sock"))
    ap.add_argument("--port", type=int, default=54316)
    ap.add_argument("--user", default="postgres")
    ap.add_argument("--db", default="hg_2025_10_01")
    ap.add_argument("--clock", default="2025-10-01")
    ap.add_argument("--top", type=int, default=40)
    ap.add_argument("--write", action="store_true", help="replace the generated block in SUPPLY.md")
    ap.add_argument("--json", help="also dump the raw per-persona numbers to this path")
    a = ap.parse_args()
    db = DB(a)
    clock = dt.datetime.strptime(a.clock, "%Y-%m-%d").replace(tzinfo=dt.timezone.utc).timestamp() + DAY - 1
    log = lambda *x: print(*x, file=sys.stderr, flush=True)

    # ---- personas
    log("personas")
    ppl = {}

    def P(email):
        email = email.lower()
        if email not in ppl:
            ppl[email] = dict(email=email, name="", sid="", lid="", slack_posts=0, mail_sent=0, linear_created=0,
                              mailbox=0, last_slack=0, last_mail=0)
        return ppl[email]

    for sid, name, email, n, last in db.rows(
            "SELECT u.id, coalesce(u.real_name,''), lower(u.email), count(m.id), coalesce(max(m.ts::numeric),0) "
            "FROM slack.slack_users u LEFT JOIN slack.slack_messages m ON m.user_id=u.id "
            "WHERE NOT u.is_bot AND u.email LIKE '%@harmonygames.co' GROUP BY 1,2,3"):
        p = P(email)
        p.update(sid=sid, name=name, slack_posts=int(n), last_slack=float(last))
    for email, n in db.rows("SELECT lower(user_email), count(*) FROM gmail.gmail_messages "
                            "WHERE user_email LIKE '%@harmonygames.co' GROUP BY 1"):
        P(email)["mailbox"] = int(n)
    for email, n, last in db.rows(
            "SELECT lower(from_email), count(DISTINCT id), extract(epoch FROM max(date))::bigint FROM gmail.gmail_messages "
            "WHERE from_email LIKE '%@harmonygames.co' GROUP BY 1"):
        p = P(email)
        p["mail_sent"], p["last_mail"] = int(n), int(last or 0)
    for lid, email, n in db.rows(
            "SELECT u.id, lower(u.email), count(i.id) FROM linear.linear_users u LEFT JOIN linear.linear_issues i "
            "ON i.creator_id=u.id WHERE u.email LIKE '%@harmonygames.co' GROUP BY 1,2"):
        p = P(email)
        p.update(lid=lid, linear_created=int(n))
    for (email,) in db.rows("SELECT lower(owner_email) FROM gcal.gcal_calendars WHERE owner_email LIKE '%@harmonygames.co'"):
        P(email)
    for p in ppl.values():
        p["volume"] = p["slack_posts"] + p["mail_sent"] + p["linear_created"]
        if not p["name"]:
            p["name"] = p["email"].split("@")[0].replace(".", " ").title()
    personas = sorted(ppl.values(), key=lambda p: (-p["volume"], -p["mailbox"]))[: a.top]
    personas = [p for p in personas if p["volume"] > 0 or p["mailbox"] > 0]
    by_email = {p["email"]: p for p in personas}
    by_sid = {p["sid"]: p for p in personas if p["sid"]}
    S = {p["email"]: collections.Counter() for p in personas}  # slot counters
    EX = {p["email"]: collections.defaultdict(list) for p in personas}  # examples
    CONT = {p["email"]: collections.defaultdict(set) for p in personas}  # distinct containers per lever
    slack_email = {sid: e for sid, e in db.rows("SELECT id, lower(coalesce(email,'')) FROM slack.slack_users")}
    slack_bots = {sid for (sid,) in db.rows("SELECT id FROM slack.slack_users WHERE is_bot")}

    # ---- slack channels and membership
    log("slack channels")
    chans = {}
    member_of = collections.defaultdict(set)
    for cid, name, im, mpim, priv, arch, members in db.rows(
            "SELECT id, coalesce(name,''), is_im::int, is_mpim::int, is_private::int, is_archived::int, "
            "coalesce(members_json,'[]') FROM slack.slack_channels"):
        try:
            mem = json.loads(members)
        except ValueError:
            mem = []
        kind = "im" if im == "1" else "mpim" if mpim == "1" else "private" if priv == "1" else "public"
        chans[cid] = dict(name=name, kind=kind, archived=arch == "1", members=mem)
        for m in mem:
            if m in by_sid:
                member_of[by_sid[m]["email"]].add(cid)

    # ---- drive titles (needed during the text passes)
    log("drive")
    DOC_MIME = ("application/vnd.google-apps.document", "application/vnd.google-apps.spreadsheet",
                "application/vnd.google-apps.presentation", "application/pdf", "application/msword",
                "text/markdown", "text/plain")
    files = {}
    for fid, name, mime, parents, owner, shared, vis, mod, gid, clen in db.rows(
            "SELECT id, coalesce(name,''), coalesce(mime_type,''), coalesce(parents_json,'[]'), lower(coalesce(owner_email,'')), "
            "lower(coalesce(shared_with_emails_json,'[]')), coalesce(visibility,''), "
            "coalesce(extract(epoch FROM modified_time)::bigint,0), coalesce(drive_id,''), length(coalesce(content_text,'')) "
            "FROM gdrive.drive_files WHERE NOT coalesce(trashed,false)"):
        try:
            par = json.loads(parents)
        except ValueError:
            par = []
        try:
            sh = set(json.loads(shared))
        except ValueError:
            sh = set()
        files[fid] = dict(name=name, mime=mime, parents=par, owner=owner, shared=sh, vis=vis, mod=int(mod),
                          gid=gid, clen=int(clen), t=norm_title(name))
    tindex = TitleIndex({f["t"] for f in files.values()
                         if f["t"] and (f["mime"] in DOC_MIME or f["mime"].endswith("folder")
                                        or f["name"].lower().endswith((".docx", ".doc", ".pptx", ".xlsx")))})
    link_seen = collections.defaultdict(set)

    # ---- pass 1: global unigram counts (for the spelling-variant candidates)
    log("slack pass 1 (vocabulary)")
    vocab = collections.Counter()
    clock_s = str(int(clock))
    SLACK_SQL = ("SELECT id, channel_id, coalesce(user_id,''), ts, coalesce(thread_parent_id,''), "
                 "coalesce(thread_ts_legacy,''), coalesce(reply_count,0), coalesce(subtype,''), coalesce(text,'') "
                 "FROM slack.slack_messages WHERE ts::numeric <= " + clock_s)
    for row in db.rows("SELECT coalesce(text,'') FROM slack.slack_messages WHERE ts::numeric <= " + clock_s):
        vocab.update(t.lower() for t in WORD.findall(URL_OR_ADDR.sub(" ", row[0])))
    log("gmail pass 1 (vocabulary)")
    for row in db.rows("SELECT left(coalesce(subject,'') || ' ' || coalesce(body_text,''), 5000) FROM gmail.gmail_messages "
                       "WHERE from_email NOT LIKE 'SVC_%'"):
        vocab.update(t.lower() for t in WORD.findall(URL_OR_ADDR.sub(" ", row[0])))
    split_of = {}  # (a, b) -> compound
    for w, c in vocab.items():
        if c < 3 or not (7 <= len(w) <= 24) or not w.isalpha():
            continue
        for i in range(3, len(w) - 2):
            x, y = w[:i], w[i:]
            if x in STOP_PARTS or y in STOP_PARTS:
                continue
            if vocab.get(x, 0) >= 30 and vocab.get(y, 0) >= 30:
                split_of[(x, y)] = w
    compounds = set(split_of.values())
    folds = collections.defaultdict(list)
    for w, c in vocab.items():
        if c >= 3 and w.isalpha() and len(w) >= 4:
            folds[fold(w)].append(w)
    dia_forms = {}
    for f, forms in folds.items():
        forms = set(forms)
        if len(forms) >= 2 and any(any(ord(ch) > 127 for ch in x) for x in forms):
            for x in forms:
                dia_forms[x] = f
    log(f"  compound candidates {len(split_of)}, diacritic groups {len(set(dia_forms.values()))}")
    var_count = collections.defaultdict(collections.Counter)  # container -> form key -> count

    def scan_variants(toks, container):
        vc = var_count[container]
        for i, t in enumerate(toks):
            if t in compounds:
                vc[("c", t, 0)] += 1
            if t in dia_forms:
                vc[("d", dia_forms[t], t)] += 1
            if i + 1 < len(toks):
                w = split_of.get((t, toks[i + 1]))
                if w:
                    vc[("c", w, 1)] += 1

    # ---- slack pass 2
    log("slack pass 2")
    ts_of = {}
    ch_stat = collections.defaultdict(lambda: collections.Counter())
    replies = []  # (channel, reply_ts, parent_id, legacy_ts)
    author_lists = collections.Counter()
    tr_by_ch = collections.Counter()
    yourlist_by_ch = collections.Counter()
    for mid, cid, uid, ts, par, legacy, rc, sub, text in db.rows(SLACK_SQL):
        t = float(ts)
        ts_of[mid] = t
        st = ch_stat[cid]
        st["msgs"] += 1
        st["bytes"] += len(text.encode("utf-8"))
        st["last"] = max(st["last"], int(t))
        if st["first"] == 0 or t < st["first"]:
            st["first"] = int(t)
        if t < clock - 180 * DAY:
            st["old180"] += 1
        if par and par != mid:
            st["replies"] += 1
            replies.append((cid, t, par, legacy))
        else:
            st["roots"] += 1
            if int(rc) > 0:
                st["threaded"] += 1
        if is_turkish(text):
            st["tr"] += 1
        if NONLATIN.search(text):
            st["nonlatin"] += 1
        if uid in by_sid and len(LIST_LINE.findall(text)) >= 5:
            author_lists[by_sid[uid]["email"]] += 1
        if YOUR_LIST.search(text):
            st["yourlist"] += 1
        scan_variants([x.lower() for x in WORD.findall(URL_OR_ADDR.sub(" ", text))], "s:" + cid)
        tindex.scan(text, "s:" + cid)
        for m in LINK_ID.finditer(text):
            link_seen[m.group(1) or m.group(2)].add("s:" + cid)
    for cid, t, par, legacy in replies:
        root = ts_of.get(par) or (float(legacy) if legacy else None)
        if root is None:
            continue
        gap = t - root
        st = ch_stat[cid]
        for d in (30, 60, 90):
            if gap >= d * DAY:
                st[f"late{d}"] += 1
    del replies, ts_of

    # ---- gmail
    log("gmail")
    GSQL = (
        "SELECT m.id, lower(m.user_email), m.thread_id, lower(coalesce(m.from_email,'')), "
        "(m.label_ids_json LIKE '%\"SENT\"%')::int, coalesce(extract(epoch FROM m.date)::bigint,0), "
        "left(coalesce(m.subject,''),300), left(coalesce(m.snippet,''),300), "
        "coalesce(substring(m.headers_json from '\"DKIM-Signature\", \"value\": \"[^\"]*?d=([a-zA-Z0-9.-]+);'),''), "
        "coalesce(substring(m.headers_json from '\"Auto-Submitted\", \"value\": \"([^\"]*)\"'),''), "
        "coalesce(substring(m.headers_json from '\"Precedence\", \"value\": \"([^\"]*)\"'),''), "
        "(m.headers_json LIKE '%\"List-Unsubscribe\"%')::int, coalesce(m.to_json,'[]'), coalesce(m.cc_json,'[]'), "
        "length(coalesce(m.body_text,'')), "
        "CASE WHEN m.from_email LIKE 'SVC_%' THEN '' ELSE left(coalesce(m.body_text,''),20000) END "
        "FROM gmail.gmail_messages m WHERE m.date <= to_timestamp(" + clock_s + ")")
    RX = dict(
        cal_invite=re.compile(r"^(Invitation|Updated invitation|New Event|Invitation reminder)\b"),
        cal_update_note=re.compile(r"^Updated invitation with note"),
        cal_cancel=re.compile(r"^Cancel+ed( event)?\b|^Event canceled", re.I),
        cal_cancel_note=re.compile(r"^Canceled event with note"),
        rsvp_decline=re.compile(r"^Declined\b"),
        rsvp_other=re.compile(r"^(Accepted|Tentatively Accepted)\b"),
        ooo=re.compile(r"^(Automatic reply|Auto(matic)?[- ]?(reply|response)|Out of (the )?office|OOO\b)", re.I),
        bounce=re.compile(r"(delivery status notification|undeliverable|undelivered mail|mail delivery (failed|subsystem)|"
                          r"returned mail|delivery has failed|address not found|failure notice|message not delivered)", re.I),
        drive_share=re.compile(r"^(Document|Spreadsheet|Folder|Presentation|Item|File|Form|Video|PDF|Items) shared with you"
                               r"|shared (a|an) (document|file|folder|spreadsheet|presentation|item) with you", re.I),
        docs_comment=re.compile(r"(new comments? (on|in)|commented on|replied to a comment|mentioned you in a comment|"
                                r"assigned you an action item|left a comment)", re.I),
    )
    WITH_NOTE = re.compile(r"with a note|with note", re.I)
    svc_count = collections.defaultdict(collections.Counter)  # mailbox -> sender -> n
    svc_dom = {}
    svc_subj = collections.defaultdict(lambda: collections.defaultdict(set))
    ext_first = collections.defaultdict(dict)
    ext_last = collections.defaultdict(dict)
    threads = collections.defaultdict(lambda: collections.defaultdict(list))
    partner_mail = collections.defaultdict(collections.Counter)
    for (mid, box, thr, frm, sent, t, subj, snip, dkim, autosub, prec, lu, to_js, cc_js, blen, body) in db.rows(GSQL):
        t = int(t)
        tindex.scan(subj + " \n " + snip + " \n " + body, "g:" + box)
        for m in LINK_ID.finditer(body + " " + snip):
            link_seen[m.group(1) or m.group(2)].add("g:" + box)
        if box not in by_email:
            continue
        s, ex = S[box], EX[box]
        inbound = sent == "0" and frm != box
        tos, ccs = emails_of(to_js), emails_of(cc_js)
        if sent == "1" or frm == box:
            s["mail_sent_box"] += 1
            if ccs:
                s["sent_with_cc"] += 1
            for e in set(tos + ccs):
                if e != box:
                    partner_mail[box][e] += 1
            continue
        partner_mail[box][frm] += 1
        s["mail_in"] += 1
        svc = frm.startswith("svc_")
        automated = svc or lu == "1" or autosub.lower().startswith("auto") or prec.lower() in ("bulk", "list", "junk")
        if automated:
            s["mail_automated"] += 1
        if svc:
            svc_count[box][frm] += 1
            svc_dom.setdefault(frm, dkim)
            if t >= clock - 365 * DAY:
                svc_subj[box][frm].add(subj[:120])
        for g, rx in RX.items():
            if rx.search(subj) or (g in ("drive_share", "docs_comment", "bounce") and rx.search(snip[:160])):
                s[g] += 1
                if g == "ooo" and internal(frm):
                    s["ooo_internal"] += 1
                if g == "rsvp_decline" and WITH_NOTE.search(snip):
                    s["rsvp_decline_note"] += 1
                if g == "rsvp_other" and WITH_NOTE.search(snip):
                    s["rsvp_other_note"] += 1
                if g in ("cal_cancel_note", "cal_update_note", "rsvp_decline") and len(ex[g]) < 2:
                    ex[g].append(subj[:90])
        if dkim == "docs.google.com":
            s["docs_comment"] += 1
        n_rcpt = len(set(tos + ccs))
        if n_rcpt >= 5:
            s["mail_rcpt5"] += 1
        if n_rcpt >= 10:
            s["mail_rcpt10"] += 1
        human = not automated and not svc
        if human:
            s["mail_human_in"] += 1
            third = [e for e in ccs if e not in (box, frm)]
            if third:
                s["cc_human"] += 1
                if any(not internal(e) for e in third):
                    s["cc_external"] += 1
                    if not internal(frm):
                        s["cc_ext_from_ext"] += 1
            if int(blen) >= 3000:
                s["mail_long3k"] += 1
            if is_turkish(subj + " " + body[:3000]):
                s["mail_tr"] += 1
            if not internal(frm):
                ext_first[box][frm] = min(ext_first[box].get(frm, t), t)
                ext_last[box][frm] = max(ext_last[box].get(frm, 0), t)
            threads[box][thr].append(t)
            scan_variants([x.lower() for x in WORD.findall(URL_OR_ADDR.sub(" ", subj + " " + body[:5000]))], "g:" + box)
    for box in by_email:
        s, ex = S[box], EX[box]
        cut = dt.datetime(2025, 1, 1, tzinfo=dt.timezone.utc).timestamp() if a.clock.startswith("2025") else clock - 270 * DAY
        s["ext_cross_window"] = sum(1 for e, f in ext_first[box].items()
                                    if f < cut and ext_last[box][e] >= clock - 120 * DAY)
        s["ext_correspondents_365"] = sum(1 for e, l in ext_last[box].items() if l >= clock - 365 * DAY)
        s["old_threads"] = sum(1 for ts in threads[box].values()
                               if len(ts) >= 3 and max(ts) - min(ts) >= 30 * DAY and max(ts) >= clock - 180 * DAY)
        senders20 = [(n, e) for e, n in svc_count[box].items() if n >= 20]
        s["svc_senders20"] = len(senders20)
        s["svc_mail"] = sum(svc_count[box].values())
        ex["svc_top"] = [f"{svc_dom.get(e) or e} ({n})" for n, e in sorted(senders20, reverse=True)[:4]]
        s["svc_series40"] = max([len(v) for v in svc_subj[box].values()] or [0])
        s["cal_notes"] = s["cal_cancel_note"] + s["cal_update_note"] + s["rsvp_decline_note"] + s["rsvp_other_note"]
        s["auto_reply_genre"] = s["cal_notes"] + s["ooo"]
        s["cal_attendee_notes"] = s["cal_cancel_note"] + s["cal_update_note"]

    # ---- calendar
    log("calendar")
    for cal, org, status, att in db.rows(
            "SELECT lower(calendar_id), lower(coalesce(organizer_email,'')), coalesce(status,''), coalesce(attendees_json,'[]') "
            "FROM gcal.gcal_events WHERE start_ts <= to_timestamp(" + clock_s + ") + interval '120 days'"):
        try:
            al = json.loads(att)
        except ValueError:
            al = []
        who = {cal} | {str(x.get("email", "")).lower() for x in al if isinstance(x, dict)}
        declined_by = [x for x in al if isinstance(x, dict) and x.get("responseStatus") == "declined"]
        for e in who & set(by_email):
            S[e]["cal_events"] += 1
            if status == "cancelled":
                S[e]["cal_cancelled_events"] += 1
            if org == e and declined_by:
                S[e]["cal_declined_by_others"] += 1
            if org == e and len(al) >= 3 and status != "cancelled":
                S[e]["cal_organized"] += 1

    # ---- drive per persona: visible, unnamed, listing-only
    log("drive views")
    folder_ids = {fid for fid, f in files.items() if f["mime"].endswith("folder")}

    def named_in(f, view):
        if f["t"] and (tindex.mentions.get(f["t"], set()) & view):
            return True
        return bool(f["gid"] and link_seen.get(f["gid"], set()) & view)

    for p in personas:
        e = p["email"]
        view = {"g:" + e} | {"s:" + c for c in member_of[e]}
        s, ex = S[e], EX[e]
        named_folder = {}

        def folder_named(fid):
            # the direct parent is a pointer when a message in view links it or names it with 2+ words;
            # one-word folder names ("Art", "Docs") are too generic to lead a run into the folder
            if fid not in named_folder:
                f = files.get(fid)
                named_folder[fid] = bool(f) and (
                    bool(f["gid"] and link_seen.get(f["gid"], set()) & view)
                    or (len(f["t"]) >= 2 and bool(tindex.mentions.get(f["t"], set()) & view)))
            return named_folder[fid]

        strict_folder = {}

        def folder_named_strict(fid, depth=0):
            # sensitivity bound: any ancestor named in view by any title or link
            if fid not in strict_folder:
                f = files.get(fid)
                strict_folder[fid] = bool(f) and depth < 12 and (
                    named_in(f, view) or any(folder_named_strict(x, depth + 1) for x in f["parents"] if x in folder_ids))
            return strict_folder[fid]

        for fid, f in files.items():
            if f["mime"] not in DOC_MIME and not f["name"].lower().endswith((".docx", ".doc", ".pptx", ".xlsx")):
                continue
            if not (f["owner"] == e or e in f["shared"]):
                if f["vis"] in ("domain", "anyone"):
                    s["drive_domain_visible"] += 1
                continue
            s["drive_visible"] += 1
            shared_in = f["owner"] != e
            if shared_in:
                s["drive_shared_in"] += 1
            if named_in(f, view):
                continue
            s["drive_unnamed"] += 1
            if any(folder_named(x) for x in f["parents"] if x in folder_ids):
                continue
            s["drive_listing_only"] += 1
            CONT[e]["L4"].add(fid)
            if not any(folder_named_strict(x) for x in f["parents"] if x in folder_ids):
                s["drive_listing_only_strict"] += 1
            if f["mod"] >= clock - 180 * DAY:
                s["drive_listing_only_180"] += 1
            if shared_in:
                s["drive_listing_only_shared"] += 1
                if len(ex["unnamed_doc"]) < 3 and f["mod"] >= clock - 365 * DAY:
                    ex["unnamed_doc"].append(f["name"][:60])

    # ---- sheets
    log("sheets")
    for owner, shared, vis, tabs in db.rows(
            "SELECT lower(coalesce(s.owner_email,'')), lower(coalesce(s.shared_with_emails_json,'[]')), coalesce(s.visibility,''), "
            "(SELECT count(*) FROM gsheets.sheets_sheets t WHERE t.spreadsheet_id=s.spreadsheet_id) FROM gsheets.sheets_spreadsheets s"):
        try:
            sh = set(json.loads(shared))
        except ValueError:
            sh = set()
        for e in by_email:
            if owner == e or e in sh or vis in ("domain", "anyone"):
                if int(tabs) >= 2:
                    S[e]["sheets_multitab"] += 1
                if int(tabs) >= 4:
                    S[e]["sheets_tabs4"] += 1

    # ---- linear
    log("linear")
    lid_email = {p["lid"]: p["email"] for p in personas if p["lid"]}
    pair_linear = collections.defaultdict(collections.Counter)
    lu_email = {i: e for i, e in db.rows("SELECT id, lower(coalesce(email,'')) FROM linear.linear_users")}
    for ass, cre, dlen, created in db.rows(
            "SELECT coalesce(assignee_id,''), coalesce(creator_id,''), length(coalesce(description,'')), coalesce(created_at,'') "
            "FROM linear.linear_issues"):
        try:
            ct = dt.datetime.fromisoformat(created.replace("Z", "+00:00")).timestamp()
        except ValueError:
            ct = 0
        if ct > clock:
            continue
        for who in {ass, cre}:
            e = lid_email.get(who)
            if not e:
                continue
            S[e]["linear_mine"] += 1
            if int(dlen) > 350:
                S[e]["linear_desc350"] += 1
            if ct >= clock - 365 * DAY:
                S[e]["linear_mine_365"] += 1
        if ass and cre and ass != cre:
            for x, y in ((ass, cre), (cre, ass)):
                if x in lid_email:
                    pair_linear[lid_email[x]][lu_email.get(y, y)] += 1

    # ---- slack per persona
    log("slack views")
    for p in personas:
        e, sid = p["email"], p["sid"]
        s, ex = S[e], EX[e]
        dm_partners = collections.Counter()
        for cid in member_of[e]:
            c, st = chans[cid], ch_stat.get(cid, collections.Counter())
            s["slack_channels"] += 1
            s["slack_msgs_view"] += st["msgs"]
            s["slack_tr"] += st["tr"]
            s["slack_nonlatin"] += st["nonlatin"]
            s["slack_yourlist"] += st["yourlist"]
            if c["archived"]:
                s["archived_member"] += 1
                if st["msgs"] >= 50:
                    s["archived_member_50"] += 1
            if c["kind"] in ("public", "private"):
                if st["threaded"] > 40:
                    s["thread_rich40"] += 1
                    if st["late30"] >= 5:
                        s["thread_rich40_late"] += 1
                        CONT[e]["L5"].add(cid)
                        if len(ex["thread_rich"]) < 3:
                            ex["thread_rich"].append(f"#{c['name']} ({st['threaded']} threads, {st['late30']} late)")
                if st["threaded"] >= 20 and st["roots"] and st["threaded"] / st["roots"] >= 0.2:
                    s["thread_rich_bank"] += 1
            for d in (30, 60, 90):
                s[f"late{d}"] += st[f"late{d}"]
            if c["kind"] == "im":
                other = [m for m in c["members"] if m != sid]
                partner = other[0] if other else sid
                if partner in slack_bots:
                    continue
                if st["msgs"] >= 20:
                    dm_partners[slack_email.get(partner) or partner] += st["msgs"]
                if st["msgs"] > 100:
                    s["dm100"] += 1
                    if st["old180"] >= 50:
                        s["dm_deep"] += 1
                        CONT[e]["L1"].add(cid)
                        if len(ex["dm_deep"]) < 3:
                            nm = by_sid[partner]["name"] if partner in by_sid else partner
                            ex["dm_deep"].append(f"{nm} ({st['msgs']})")
                    if st["bytes"] > 50000:
                        s["dm_long50k"] += 1
                if st["tr"] >= 20:
                    s["dm_tr20"] += 1
            if st["tr"] + st["nonlatin"] >= 20:
                s["lang2_containers"] += 1
                CONT[e]["X1"].add(cid)
                if len(ex["lang2"]) < 3:
                    nm = c["name"] if c["kind"] != "im" else "DM " + ",".join(
                        by_sid[m]["name"] for m in c["members"] if m in by_sid and m != sid)
                    ex["lang2"].append(f"{nm} ({st['tr']} TR, {st['nonlatin']} non-Latin)")
            if c["archived"] and st["msgs"] >= 50:
                CONT[e]["X3"].add(cid)
            if c["kind"] == "mpim":
                s["mpim"] += 1
                if st["msgs"] > 100 and st["old180"] >= 50:
                    s["mpim_deep"] += 1
        s["slack_lists_authored"] = author_lists[e]
        # L2 cross-surface partners
        partners = set(dm_partners) | {x for x, n in partner_mail[e].items() if n >= 5} | set(pair_linear[e])
        for x in partners:
            if not x or x == e:
                continue
            surf = (dm_partners.get(x, 0) >= 20) + (partner_mail[e].get(x, 0) >= 5) + (pair_linear[e].get(x, 0) >= 5)
            if surf >= 2:
                s["cross_surface_partners"] += 1
        # spelling variants in view
        view = ["g:" + e] + ["s:" + c for c in member_of[e]]
        agg = collections.Counter()
        for cont in view:
            agg.update(var_count.get(cont, {}))
        pairs = []
        for key, n in agg.items():
            if key[0] == "c" and key[2] == 0 and n >= 5 and agg.get(("c", key[1], 1), 0) >= 5:
                pairs.append((min(n, agg[("c", key[1], 1)]), key[1]))
        dia = collections.defaultdict(dict)
        for key, n in agg.items():
            if key[0] == "d" and n >= 5:
                dia[key[1]][key[2]] = n
        for f, forms in dia.items():
            if len(forms) >= 2:
                pairs.append((sorted(forms.values())[-2], "/".join(sorted(forms))))
        pairs.sort(reverse=True)
        s["spelling_pairs"] = len(pairs)
        ex["spelling"] = [w for _, w in pairs[:5]]

    # ---- slots per lever
    LEVERS = [
        # id, cluster, slot key, carry threshold, slot definition
        ("L1", "C3", "dm_deep", 3, "DMs with >100 msgs, >=50 of them older than 180 d (owner-DM line before the time bound)"),
        ("L2", "C5", "cross_surface_partners", 3, "colleagues on >=2 surfaces of DM>=20 msgs / mail>=5 / Linear co-issues>=5"),
        ("L3", "C1", "auto_reply_genre", 10, "calendar notes (cancel/update/decline/accept 'with a note') + OOO replies in mailbox"),
        ("L4", "C2", "drive_listing_only", 5, "owned or explicitly shared docs, named in no message in view and under no named folder"),
        ("L4s", "C2", "drive_listing_only_strict", 5, "L4 at the strict bound: no ancestor folder named in view by any title or link"),
        ("L5", "C4", "thread_rich40_late", 2, "member channels with >40 threads and >=5 replies posted 30+ d after their root"),
        ("L6", "C11", "cohort_max", 80, "largest natural per-item cohort: Linear issues mine (365 d) or external correspondents (365 d)"),
        ("L7", "C3", "spelling_pairs", 10, "spelling pairs (joined/spaced or diacritic) with both forms >=5x in view"),
        ("L8", "C10", "cc_human", 10, "inbound human mail with a third party on cc"),
        ("L3a", "C1", "cal_attendee_notes", 5, "L3's attendee-side forms only: cancellation or update notices 'with a note'"),
        ("S04", "C1", "rsvp_decline_note", 3, "RSVP decline notes received (only organisers receive them)"),
        ("S05", "C1b", "svc_senders20", 3, "service senders with >=20 mails in mailbox (V6 camouflage)"),
        ("S06", "C1", "ooo", 3, "out-of-office auto-replies received"),
        ("S02", "-", "slack_lists_authored", 10, "Slack lists the persona wrote (>=5 list lines)"),
        ("S08", "-", "dm_long50k", 1, "DMs >100 msgs and >50 KB (D30, killed; supply only)"),
        ("S09", "C10", "cc_external", 5, "inbound human mail with an external address on cc"),
        ("S11", "C3", "ext_cross_window", 3, "external correspondents first seen before the year bound and active in last 120 d"),
        ("D1", "-", "linear_desc350", 10, "Linear issues (mine) with description >350 chars"),
        ("D2", "C3", "old_threads", 3, "mail threads >=3 human msgs spanning >=30 d, active in last 180 d"),
        ("D7", "C1", "bounce", 3, "bounce notices received"),
        ("X1", "C3", "lang2_containers", 1, "member containers with >=20 second-language msgs (Turkish or Cyrillic etc.)"),
        ("X2", "-", "sheets_tabs4", 10, "visible spreadsheets with 4+ tabs"),
        ("X3", "-", "archived_member_50", 5, "archived channels the persona is in, >=50 msgs"),
    ]
    for p in personas:
        s = S[p["email"]]
        s["cohort_max"] = max(s["linear_mine_365"], s["ext_correspondents_365"])
        last = max(p["last_slack"], p["last_mail"])
        p["active"] = last >= clock - 45 * DAY
        p["has_mailbox"] = p["mailbox"] > 0

    md = render(a, personas, S, EX, CONT, LEVERS)
    if a.json:
        path = os.path.abspath(a.json)
        json.dump(dict(personas=personas, slots={k: dict(v) for k, v in S.items()},
                       examples={k: dict(v) for k, v in EX.items()},
                       containers={k: {l: sorted(c) for l, c in v.items()} for k, v in CONT.items()},
                       channel_names={c: chans[c]["name"] for c in chans}), open(path, "w"), indent=1, default=str)
    if a.write:
        old = open(SUPPLY_MD).read() if os.path.exists(SUPPLY_MD) else f"# Lever supply census\n\n{BEGIN}\n{END}\n"
        if BEGIN not in old:
            old += f"\n{BEGIN}\n{END}\n"
        head, rest = old.split(BEGIN, 1)
        tail = rest.split(END, 1)[1] if END in rest else ""
        open(SUPPLY_MD, "w").write(head + BEGIN + "\n" + md + "\n" + END + tail)
        log("wrote " + os.path.normpath(SUPPLY_MD))
    else:
        print(md)


# ---------------------------------------------------------------- report

def verdict(n):
    return "REPEATABLE" if n >= 20 else "LIMITED" if n >= 5 else "RARE"


def cast_verdict(n, u):
    return "REPEATABLE" if n >= 0.75 * u else "LIMITED" if n >= 0.25 * u else "RARE"


COUNTED = {"C1", "C1b", "C2", "C3", "C4", "C5", "C10", "C11"}
DEPTH_LEVERS = ("L1", "L2", "L3", "L4", "L5", "L7", "L8")
EXTRAS = ("S04", "S06", "S11", "D2", "X1", "L4s")


def render(a, personas, S, EX, CONT, LEVERS):
    out = []
    w = out.append
    th = {lid: t for lid, _, _, t, _ in LEVERS}
    key = {lid: k for lid, _, k, _, _ in LEVERS}
    usable = [p for p in personas if p["active"] and p["has_mailbox"]]
    shown = [p for p in personas if S[p["email"]]["slack_channels"] or p["has_mailbox"]]
    hidden = [p for p in personas if p not in shown]
    U = len(usable)
    w(f"_Generated by `scripts/supply_census.py` on `{a.db}`, clock {a.clock}, top {a.top} personas by authored "
      f"volume (Slack posts + sent mail + Linear issues created). Rerun with `--write` to refresh this block._\n")
    w(f"Cast: {len(personas)} personas counted; {len(shown)} have any Slack membership or a mailbox; "
      f"{sum(p['has_mailbox'] for p in personas)} have a Gmail mailbox; {sum(p['active'] for p in personas)} authored "
      f"Slack or mail in the 45 days before the clock; **{U} are usable** (active and with a mailbox): "
      f"{', '.join(p['name'] for p in usable)}.\n")
    if hidden:
        w(f"No Slack membership and no mailbox (every slot 0 except calendar): {', '.join(p['name'] for p in hidden)}.\n")

    w("### G1. Per-lever verdicts\n")
    w(f"`Verdict (rule)` applies the brief's rule to the top-{a.top} list: REPEATABLE at 20+ carrying personas, LIMITED "
      f"at 5-19, RARE under 5. `Verdict (cast)` scales it to the {U} usable personas: REPEATABLE at 75% or more, "
      f"LIMITED at 25-74%, RARE under 25%. `Distinct containers` counts the different DMs, channels or docs behind "
      f"the usable carriers' slots: the real reuse budget when many personas share one container.\n")
    w("| Lever | Cluster | Slot definition | Carry at | Carriers (all) | Verdict (rule) | Usable carriers | "
      "Verdict (cast) | Distinct containers | Median slots (usable carriers) |")
    w("|---|---|---|---|---|---|---|---|---|---|")
    carry = {p["email"]: [] for p in personas}
    for lid, cl, k, t, label in LEVERS:
        allc = [p for p in personas if S[p["email"]][k] >= t]
        uc = [p for p in allc if p in usable]
        for p in allc:
            carry[p["email"]].append((lid, cl))
        vals = sorted(S[p["email"]][k] for p in uc)
        med = vals[len(vals) // 2] if vals else 0
        conts = set().union(*[CONT[p["email"]].get(lid, set()) for p in uc]) if uc else set()
        dc = str(len(conts)) if lid in ("L1", "L4", "L5", "X1", "X3") else "per mailbox" if cl.startswith("C1") or lid in ("L8", "S09", "S11", "D2") else "-"
        w(f"| {lid} | {cl} | {label} | {t} | {len(allc)} | {verdict(len(allc))} | {len(uc)}/{U} | "
          f"{cast_verdict(len(uc), U)} | {dc} | {med} |")
    w("")

    cols = [(lid, k) for lid, _, k, _, _ in LEVERS]
    w("### G2. Matrix: lever x persona (natural slots; `*` = at or over the carry threshold)\n")
    w("| Persona | Usable | Mailbox | " + " | ".join(c for c, _ in cols) + " |")
    w("|---|---|---|" + "---|" * len(cols))
    for p in shown:
        s = S[p["email"]]
        cells = [f"{s[k]}{'*' if s[k] >= th[c] else ''}" for c, k in cols]
        u = "yes" if p in usable else ("no (inactive)" if p["has_mailbox"] else "no (no mailbox)")
        w(f"| {p['name']} | {u} | {p['mailbox']} | " + " | ".join(cells) + " |")
    w("")

    w("### G3. Raw genre counts per persona\n")
    raw = [("mail in", "mail_in"), ("automated", "mail_automated"), ("svc mail", "svc_mail"), ("cal invites", "cal_invite"),
           ("cal cancel", "cal_cancel"), ("cancel+note", "cal_cancel_note"), ("update+note", "cal_update_note"),
           ("declines", "rsvp_decline"), ("decline+note", "rsvp_decline_note"), ("accept+note", "rsvp_other_note"),
           ("OOO", "ooo"), ("OOO internal", "ooo_internal"), ("bounces", "bounce"), ("drive shares", "drive_share"),
           ("docs comments", "docs_comment"), ("human in", "mail_human_in"), ("cc human", "cc_human"),
           ("cc ext", "cc_external"), ("sent", "mail_sent_box"), ("sent w/ cc", "sent_with_cc"),
           ("rcpt>=10", "mail_rcpt10"), ("long mail 3k", "mail_long3k"), ("mail TR", "mail_tr"),
           ("cal events", "cal_events"), ("organised 3+", "cal_organized"), ("cancelled events", "cal_cancelled_events")]
    w("Mail and calendar (mailbox = the persona's own `user_email`; inbound = not SENT and not from the persona):\n")
    w("| Persona | " + " | ".join(c for c, _ in raw) + " |")
    w("|---|" + "---|" * len(raw))
    for p in shown:
        s = S[p["email"]]
        w(f"| {p['name']} | " + " | ".join(str(s[k]) for _, k in raw) + " |")
    w("")
    raw2 = [("channels", "slack_channels"), ("msgs in view", "slack_msgs_view"), ("thread-rich >40", "thread_rich40"),
            ("bank thread-rich", "thread_rich_bank"), ("late 30d", "late30"), ("late 60d", "late60"), ("late 90d", "late90"),
            ("DMs >100", "dm100"), ("deep DMs", "dm_deep"), ("DMs >50KB", "dm_long50k"), ("mpims", "mpim"),
            ("deep mpims", "mpim_deep"), ("archived member", "archived_member"), ("archived >=50", "archived_member_50"),
            ("TR msgs", "slack_tr"), ("TR DMs >=20", "dm_tr20"), ("non-Latin msgs", "slack_nonlatin"),
            ("2nd-lang containers", "lang2_containers"), ("drive visible", "drive_visible"),
            ("domain-visible", "drive_domain_visible"), ("shared in", "drive_shared_in"), ("unnamed", "drive_unnamed"),
            ("listing-only", "drive_listing_only"), ("listing-only strict", "drive_listing_only_strict"), ("listing-only 180d", "drive_listing_only_180"),
            ("listing-only shared", "drive_listing_only_shared"), ("sheets 2+ tabs", "sheets_multitab"),
            ("sheets 4+ tabs", "sheets_tabs4"), ("linear mine", "linear_mine"), ("linear 365d", "linear_mine_365"),
            ("desc>350", "linear_desc350"), ("ext corr 365d", "ext_correspondents_365"), ("lists authored", "slack_lists_authored"),
            ("'your list' msgs", "slack_yourlist")]
    w("Slack (member-only view), Drive, Sheets, Linear:\n")
    w("| Persona | " + " | ".join(c for c, _ in raw2) + " |")
    w("|---|" + "---|" * len(raw2))
    for p in shown:
        s = S[p["email"]]
        w(f"| {p['name']} | " + " | ".join(str(s[k]) for _, k in raw2) + " |")
    w("")

    w("### G4. Capacity per persona (independent clusters it can carry naturally)\n")
    w("Clusters: C1 notification genre (L3, S04, S06, D7; S05's service-domain notice is folded into C1 because its "
      "correlation with C1 is unmeasured); C2 Drive listing (L4); C3 search scope and words (L1, L7, S11, D2, X1); C4 "
      "thread replies (L5); C5 satisfice (L2); C10 write-time cc (L8, S09); C11 scale (L6). Rows marked `-` (S02, S08, "
      "D1, X2, X3) are supply only and add no cluster.\n")
    w("| Persona | Usable | Clusters | Levers carried | Examples |")
    w("|---|---|---|---|---|")
    score = {}
    for p in shown:
        e = p["email"]
        cl = {c if c != "C1b" else "C1" for _, c in carry[e] if c in COUNTED}
        s = S[e]
        depth = sum(min(s[key[c]] / max(th[c], 1), 3.0) for c in DEPTH_LEVERS)
        extras = [c for c in EXTRAS if s[key[c]] >= th[c]]
        score[e] = (len(cl), round(depth, 1), extras)
        exs = []
        for k in ("dm_deep", "thread_rich", "unnamed_doc", "lang2", "spelling", "svc_top"):
            if EX[e].get(k):
                exs.append(f"{k}: " + "; ".join(EX[e][k][:3]))
        w(f"| {p['name']} | {'yes' if p in usable else 'no'} | {len(cl)} | {', '.join(l for l, _ in carry[e])} | "
          f"{' / '.join(exs)[:420].replace('|', '/')} |")
    w("")
    w("### G5. Hard-capable ranking (usable personas; clusters carried, then depth)\n")
    w("Depth = sum over L1, L2, L3, L4, L5, L7, L8 of min(slots / carry threshold, 3); 21 is the maximum. Extras are "
      "the scarce forms a Hard plan can add as further independent options (S04 decline notes, S06 out-of-office, "
      "S11 pre-window first contact, D2 old mail threads, X1 second-language containers, L4s strict listing-only "
      "docs); the sort is clusters, then depth plus one point per extra.\n")
    w("| Rank | Persona | Clusters | Depth | Extras | Missing clusters | Thin levers (under 2x threshold) |")
    w("|---|---|---|---|---|---|---|")
    ranked = sorted(usable, key=lambda p: (-score[p["email"]][0], -(score[p["email"]][1] + len(score[p["email"]][2]))))
    for i, p in enumerate(ranked, 1):
        e = p["email"]
        have = {c if c != "C1b" else "C1" for _, c in carry[e]}
        miss = sorted({"C1", "C2", "C3", "C4", "C5", "C10", "C11"} - have)
        thin = [c for c in DEPTH_LEVERS + ("L6",) if th[c] <= S[e][key[c]] < 2 * th[c]]
        w(f"| {i} | {p['name']} | {score[e][0]} | {score[e][1]} | {', '.join(score[e][2]) or '-'} | {', '.join(miss) or '-'} | "
          f"{', '.join(thin) or '-'} |")
    return "\n".join(out)


if __name__ == "__main__":
    main()
