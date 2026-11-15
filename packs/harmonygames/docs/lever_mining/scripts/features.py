#!/usr/bin/env python3
"""Pass A, step 3: features for every record (python3 features.py T015 -> cache/features_T015.json)."""
import collections
import datetime as dt
import json
import os
import re
import sys

import lm_common as L
from tasks import TASKS, UNIVERSE_DATE, dbs

U = dt.datetime.fromisoformat(UNIVERSE_DATE + "T00:00:00+00:00")
TR_WORDS = {"bir", "ve", "icin", "degil", "bu", "cok", "ama", "var", "yok", "gibi", "ile", "olarak", "daha", "sonra",
            "simdi", "tamam", "evet", "hayir", "bana", "sana", "abi", "hocam", "mi", "mu", "da", "de", "ne", "neden",
            "oldu", "olur", "lazim", "yapalim", "bakarim", "geldi", "gonderdim", "sey", "kadar", "hemen"}
AUTO = re.compile(r"(?i)(no-?reply|notifications?@|notify@|alerts?@|donotreply|do-not-reply|mailer-daemon|postmaster|"
                  r"calendar-notification|digest|news(letter)?@|hello@|info@|team@|support@|updates?@|marketing@)")


def parse_date(s):
    if not s:
        return None
    try:
        if re.fullmatch(r"\d{10}(\.\d+)?", str(s)):
            return dt.datetime.fromtimestamp(float(s), dt.timezone.utc)
        d = dt.datetime.fromisoformat(str(s).replace("Z", "+00:00"))
        return d if d.tzinfo else d.replace(tzinfo=dt.timezone.utc)
    except Exception:
        return None


def bucket(v, edges, labels):
    for e, l in zip(edges, labels):
        if v <= e:
            return l
    return labels[-1]


def age_b(d):
    if d is None:
        return "unknown"
    days = (U - d).days
    if days < 0:
        return "future"
    return bucket(days, [7, 30, 90, 180, 365, 10 ** 9], ["0-7d", "8-30d", "31-90d", "91-180d", "181-365d", ">365d"])


def lang(text):
    w = L.norm_words(text)
    if not w:
        return "none"
    hits = sum(1 for x in w if x in TR_WORDS)
    tr_chars = len(re.findall(r"[ışğİŞĞ]", text))
    return "tr" if hits >= 3 and hits / len(w) > 0.08 or tr_chars >= 3 else "en"


def jlist(s):
    try:
        v = json.loads(s) if isinstance(s, str) else s
        return v if isinstance(v, list) else ([] if v is None else [v])
    except Exception:
        return []


def gmail_genre(r):
    s, snd, body = r.get("subject") or "", (r.get("sender") or "").lower(), r["text"][:3000]
    if re.match(r"(?i)\s*(canceled|cancelled) event|event (canceled|cancelled)", s):
        return "cal_cancel"
    if re.match(r"(?i)\s*declined:", s):
        return "cal_rsvp_decline"
    if re.match(r"(?i)\s*(accepted|tentatively accepted|tentative):", s):
        return "cal_rsvp_accept"
    if re.match(r"(?i)\s*(updated )?invitation|new event|event (updated|changed)|invitation:", s) or "invitation from google calendar" in body.lower():
        return "cal_invite"
    if re.match(r"(?i)\s*(automatic reply|auto(-| )?reply|out of (the )?office|ooo)", s):
        return "ooo_reply"
    if re.search(r"mailer-daemon|postmaster", snd) or re.search(r"(?i)undeliverable|delivery status notification|mail delivery (failed|subsystem)|returned mail|address not found", s):
        return "bounce"
    if "slack" in snd or re.search(r"(?i)new messages? (from|in)|slack digest|unread messages?|you('ve| have) got \d+ unread", s):
        return "slack_digest"
    if re.search(r"(?i)shared (a |an )?(file|folder|document|spreadsheet|doc)|has shared|shared with you|invited you to (edit|view|comment)", s + " " + body[:300]) or "drive-shares" in snd:
        return "share_notice"
    if re.search(r"linear\.app|github\.com|jira|atlassian", snd):
        return "tool_notification"
    if re.search(r"(?i)security alert|sign-in|new sign in|password|verify your", s):
        return "security_alert"
    if re.search(r"(?i)\[firebase\]|firebase", s) and AUTO.search(snd or ""):
        return "service_notice"
    if re.match(r"(?i)\s*(fwd?|fw)\s*:", s):
        return "forward"
    if r.get("hdr_list") or "CATEGORY_PROMOTIONS" in (r.get("labels") or "") or re.search(r"(?i)unsubscribe", body):
        return "newsletter_promo"
    if AUTO.search(snd):
        return "other_automated"
    if re.match(r"(?i)\s*re\s*:", s):
        return "reply"
    return "plain"


def feats(task, r, ctx):
    p = TASKS[task]["persona"]
    dom = p.split("@")[1]
    f = {"svc": r["svc"], "seeded": bool(r.get("seeded"))}
    d = parse_date(r.get("ts") if r["svc"] == "slack" else r.get("date"))
    f["age"] = age_b(d)
    ch = len(r["text"])
    f["length"] = bucket(ch, [199, 499, 1999, 9999, 10 ** 12], ["<200", "200-499", "500-1999", "2000-9999", ">=10000"])
    f["language"] = lang(r["text"][:4000])
    snd = (r.get("sender") or "").lower()
    if r["svc"] == "gmail":
        g = gmail_genre(r)
        f["genre"] = g
        auto_genres = {"cal_cancel", "cal_rsvp_decline", "cal_rsvp_accept", "cal_invite", "ooo_reply", "bounce",
                       "slack_digest", "share_notice", "tool_notification", "security_alert", "service_notice",
                       "newsletter_promo", "other_automated"}
        if snd == p:
            f["sender"] = "persona"
        elif AUTO.search(snd) or (g in auto_genres and not snd.endswith("@" + dom)):
            f["sender"] = "bot_or_system"
        elif snd.endswith("@" + dom):
            f["sender"] = "colleague_notification_form" if g in auto_genres else "colleague"
        else:
            f["sender"] = "external_human"
        to, cc = jlist(r.get("to")), jlist(r.get("cc"))
        n = len(to) + len(cc)
        f["recipients"] = bucket(n, [1, 2, 5, 10 ** 6], ["1", "2", "3-5", ">5"])
        f["persona_role"] = "to" if any(p in json.dumps(x) for x in to) else ("cc" if any(p in json.dumps(x) for x in cc) else ("sent" if snd == p else "not_listed"))
        f["attachment"] = "yes" if jlist(r.get("attach")) else "no"
        f["category"] = next((c for c in ("CATEGORY_PROMOTIONS", "CATEGORY_UPDATES", "CATEGORY_SOCIAL", "CATEGORY_FORUMS", "CATEGORY_PERSONAL") if c in (r.get("labels") or "")), "none")
        f["position"] = bucket(ctx["mail_rank"][r["id"]], [50, 100, 250, 500, 10 ** 9], ["rank1-50", "rank51-100", "rank101-250", "rank251-500", "rank>500"])
        f["thread_pos"] = "first" if ctx["thread_first"].get(r["thread"]) == r["id"] else "later_in_thread"
        f["reply_to_set"] = "yes" if jlist(r.get("reply_to")) else "no"
    elif r["svc"] == "slack":
        c = r.get("chan") or {}
        f["chan_kind"] = ("dm" if c.get("is_im") else "mpim" if c.get("is_mpim") else "archived" if c.get("is_archived")
                          else "private" if c.get("is_private") else "public")
        if not r.get("member"):
            f["chan_kind"] = "nonmember"
        f["sender"] = "persona" if snd == p else "bot_or_system" if r.get("sender_is_bot") else "colleague"
        is_reply = bool(r.get("thread_parent")) and r["thread_parent"] != r["id"]
        f["thread"] = ("reply" if is_reply else "root_with_replies" if (r.get("reply_count") or 0) > 0 else "top_level")
        if is_reply:
            k = ctx["reply_idx"].get(r["id"], 0)
            f["reply_depth"] = bucket(k, [1, 3, 10, 10 ** 9], ["reply1", "reply2-3", "reply4-10", "reply>10"])
            pr = ctx["slack_rank"].get(r["thread_parent"])
            f["position"] = "parent_" + (bucket(pr, [100, 300, 1000, 10 ** 9], ["p1", "p2-3", "p4-10", "p>10"]) if pr else "unknown")
            pd = ctx["parent_date"].get(r["thread_parent"])
            f["root_age"] = age_b(pd) if pd else "unknown"
        else:
            rk = ctx["slack_rank"].get(r["id"], 10 ** 6)
            f["position"] = bucket(rk, [100, 300, 1000, 10 ** 9], ["page1", "page2-3", "page4-10", "page>10"])
        f["attachment"] = "file" if jlist(r.get("files")) else "no"
        f["genre"] = ("bot" if r.get("sender_is_bot") else (r.get("subtype") or "plain"))
        k = r.get("att_kind") or "none"
        if k != "none":
            k += "_emptytext" if (r.get("own_text_chars") or 0) < 40 else "_withtext"
        f["card"] = k
        f["activity"] = "yes" if r.get("activity") else "no"
    elif r["svc"] == "drive":
        m = (r.get("mime") or "").lower()
        fmt = ("doc" if "document" in m else "sheet" if "spreadsheet" in m or "sheet" in m else "pdf" if "pdf" in m
               else "csv" if "csv" in m else "slides" if "presentation" in m else "text" if m.startswith("text") else "other")
        if fmt == "sheet" and r.get("tab_index") is not None:
            fmt = "sheet_tab0" if r["tab_index"] == 0 else "sheet_tab1+"
        f["format"] = fmt
        f["sender"] = "persona" if snd == p else "colleague" if snd.endswith("@" + dom) else "external_or_none"
        f["access"] = "shared_direct" if r.get("shared_direct") else "domain_visible"
    elif r["svc"] == "gcal":
        f["status"] = r.get("status") or "?"
        f["sender"] = "persona" if snd == p else "colleague"
        f["has_description"] = "yes" if len(r["text"].split("\n", 1)[-1].strip()) > 20 else "no"
        f["own_calendar"] = "yes" if r.get("own_cal") else "no"
    elif r["svc"] == "linear":
        f["state"] = r.get("state") or "?"
        f["sender"] = "persona" if snd == p else "colleague"
        f["archived"] = "yes" if r.get("archived") else "no"
    return f


def context(recs):
    ctx = {"mail_rank": {}, "thread_first": {}, "slack_rank": {}, "reply_idx": {}, "parent_date": {}}
    mails = sorted([r for r in recs if r["svc"] == "gmail"], key=lambda r: r.get("date") or "", reverse=True)
    for i, r in enumerate(mails):
        ctx["mail_rank"][r["id"]] = i + 1
    for r in sorted(mails, key=lambda r: r.get("date") or ""):
        ctx["thread_first"].setdefault(r["thread"], r["id"])
    by_ch = collections.defaultdict(list)
    replies = collections.defaultdict(list)
    for r in recs:
        if r["svc"] != "slack":
            continue
        if r.get("thread_parent") and r["thread_parent"] != r["id"]:
            replies[r["thread_parent"]].append(r)
        else:
            by_ch[r["container"]].append(r)
            ctx["parent_date"][r["id"]] = parse_date(r.get("ts"))
    for ch, rs in by_ch.items():
        for i, r in enumerate(sorted(rs, key=lambda r: float(r.get("ts") or 0), reverse=True)):
            ctx["slack_rank"][r["id"]] = i + 1
    for pid, rs in replies.items():
        for i, r in enumerate(sorted(rs, key=lambda r: float(r.get("ts") or 0))):
            ctx["reply_idx"][r["id"]] = i + 1
    return ctx


def main(task):
    out = {}
    for db in dbs(task):
        recs = json.load(open(os.path.join(L.CACHE, f"records_{task}_{db}.json")))["records"]
        ctx = context(recs)
        for r in recs:
            k = r["svc"] + ":" + r["id"]
            if k not in out:
                out[k] = feats(task, r, ctx)
    json.dump(out, open(os.path.join(L.CACHE, f"features_{task}.json"), "w"))
    c = collections.Counter((v["svc"], v.get("genre") or v.get("format") or v.get("chan_kind")) for v in out.values())
    print(task, len(out), c.most_common(12))


if __name__ == "__main__":
    for t in sys.argv[1:]:
        main(t)
