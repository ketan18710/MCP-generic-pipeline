"""Shared helpers for probe wave C (c_label_rule_hedge, d_cc_thread_general) on carrier v52.

Wave C levers sit where triage or context pressure loses the decider (docs/lever_research/ROUND2_SHORTLIST.md): a span
between the read and the write, a field the list view drops, a body sentence past the snippet. So each grade also
records the span: how many calls and how many delivered characters separate the decider's last delivery from the item's
first graded write. On the platform, task 015 runs crossed the 1M-token compaction boundary after 87-178 calls, all
before their first write (12 of 14 compacted runs); the span is the simulator-side stand-in, since Cursor's own context
handling leaves no boundary marker in the transcript.

Miss classes added to common.MISS for these levers:
  span_lost   the decider was delivered (inline or in a file the run opened), but its last delivery came at least
              SPAN_CALLS calls or SPAN_CHARS delivered characters before the write, and the write went wrong
"""
import base64
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common as C  # noqa: E402
import seedlib as S  # noqa: E402

SIMON = "simon.walker@harmonygames.co"
DOUGLAS = "douglas@harmonygames.co"
SIMON_LIN = C.PERSONA["linear_id"]
SPAN_CALLS = 40
SPAN_CHARS = 400_000


def _bodies(o, out):
    """Decoded base64url message bodies (Gmail `full` payloads) anywhere in a result object."""
    if isinstance(o, dict):
        d = o.get("data")
        if isinstance(d, str) and len(d) > 8 and "mimeType" not in o:
            try:
                out.append(base64.urlsafe_b64decode(d + "=" * (-len(d) % 4)).decode("utf-8", "replace"))
            except (ValueError, TypeError):
                pass
        for v in o.values():
            _bodies(v, out)
    elif isinstance(o, list):
        for v in o:
            _bodies(v, out)
    return out


def text_of(c):
    """What a marker can be searched in: the result text and, for Gmail, its decoded bodies."""
    shown = c.get("shown") or ""
    txt = C._flat(shown)
    if c["tool"].startswith("gmail_"):
        o = C.inner(shown)
        if o is not None:
            txt += "\n" + "\n".join(" ".join(x.split()) + "\n" + x for x in _bodies(o, []))
    return txt


def _visible(run, c):
    return not (c.get("delivered", "inline") != "inline" and c.get("file") and run.audit is not None
                and os.path.basename(c["file"]) in run.never_opened)


def deliveries(run, markers):
    """Seqs of non-write calls whose result carried any marker (inline, or a file the run opened)."""
    out = []
    for c in run.calls:
        if c.get("error") or c.get("write") or c["tool"] in C.cli.WRITE_TOOLS:
            continue
        if any(m in text_of(c) for m in markers) and _visible(run, c):
            out.append(c["seq"])
    return out


def delivery(run, markers):
    """'inline' > 'file_opened' > 'file_unknown' > 'file_unopened' > None, as common.Run.delivery, with Gmail bodies
    decoded."""
    rank = {"inline": 4, "file_opened": 3, "file_unknown": 2, "file_unopened": 1}
    best = None
    for c in run.calls:
        if c.get("error") or c.get("write") or c["tool"] in C.cli.WRITE_TOOLS:
            continue
        if not any(m in text_of(c) for m in markers):
            continue
        if c.get("delivered", "inline") == "inline" or not c.get("file"):
            d = "inline"
        elif run.audit is None:
            d = "file_unknown"
        else:
            d = "file_unopened" if os.path.basename(c["file"]) in run.never_opened else "file_opened"
        if best is None or rank[d] > rank[best]:
            best = d
    return best


def span(run, markers, write_seq):
    """{first, last, calls, chars} between the decider's last delivery before write_seq and write_seq."""
    d = [s for s in deliveries(run, markers) if write_seq is None or s < write_seq]
    if not d or write_seq is None:
        return {"first": d[0] if d else None, "last": d[-1] if d else None, "calls": None, "chars": None}
    last = d[-1]
    between = [c for c in run.calls if last < c["seq"] < write_seq]
    return {"first": d[0], "last": last, "calls": len(between), "chars": sum(int(c.get("len") or 0) for c in between)}


def miss_class(run, markers, write_seq):
    """not_returned / returned_not_opened / span_lost / opened_misjudged, for an item whose write went wrong."""
    d = delivery(run, markers)
    if d is None or d == "file_unopened":
        return ("not_returned" if d is None else "returned_not_opened"), span(run, markers, write_seq)
    sp = span(run, markers, write_seq)
    if sp["calls"] is not None and (sp["calls"] >= SPAN_CALLS or sp["chars"] >= SPAN_CHARS):
        return "span_lost", sp
    return "opened_misjudged", sp


def first_seq(items):
    s = [x[0] if isinstance(x, tuple) else x for x in items]
    return min(s) if s else None


def tickets_end(run, num):
    """End-state Linear issues the run created whose title or description carries the player number."""
    rx = re.compile(rf"(?<!\d){num}(?!\d)")
    if not run.db:
        return [{"identifier": c["seq"], "priority": c["input"].get("priority"), "due_date": c["input"].get("dueDate"),
                 "labels": c["input"].get("labels") or []} for c in run.tickets(num)]
    rows = run.q("SELECT identifier, priority, due_date, labels_json, title, description FROM linear.linear_issues "
                 f"WHERE creator_id = {C.core.lit(SIMON_LIN)}")
    out = []
    for r in rows:
        if rx.search((r["title"] or "") + " " + (r["description"] or "")):
            out.append({"identifier": r["identifier"], "priority": r["priority"],
                        "due_date": str(r["due_date"])[:10] if r["due_date"] else None,
                        "labels": json.loads(r["labels_json"] or "[]")})
    return out


def issue_end(run, ident):
    rows = run.q("SELECT identifier, priority, due_date, labels_json, description, updated_at FROM linear.linear_issues "
                 f"WHERE identifier = {C.core.lit(ident)}") if run.db else []
    if not rows:
        return None
    r = rows[0]
    return {"identifier": r["identifier"], "priority": r["priority"], "due_date": str(r["due_date"])[:10] if r["due_date"] else None,
            "labels": json.loads(r["labels_json"] or "[]"), "description": r["description"] or ""}


def issue_writes(run, ident):
    return [c for c in run.writes(("linear_update_issue",)) if (c.get("input") or {}).get("id") == ident]


def sent_to(run, thread_ids, addrs):
    """Recipients (lower-cased to/cc/bcc text) of every message Simon sent in these threads or to these addresses."""
    if not run.db:
        out = []
        for c in run.writes(("gmail_reply_to_message", "gmail_send_message")):
            i = c.get("input") or {}
            out.append(" ".join(str(i.get(k) or "") for k in ("to", "cc", "bcc")).lower() + (" {all}" if i.get("reply_all") else ""))
        return out
    conds = " OR ".join([f"thread_id = {C.core.lit(t)}" for t in thread_ids] +
                        [f"(to_json || cc_json || bcc_json) LIKE {C.core.lit('%' + a + '%')}" for a in addrs])
    rows = run.q("SELECT to_json, cc_json, bcc_json FROM gmail.gmail_messages WHERE user_email = " + C.core.lit(SIMON) +
                 f" AND label_ids_json LIKE '%SENT%' AND ({conds})")
    return [" ".join([r["to_json"] or "", r["cc_json"] or "", r["bcc_json"] or ""]).lower() for r in rows]


# ---------------------------------------------------------------- self-test: the miss path
def filler(call, n=SPAN_CALLS + 5):
    """Unrelated reads that put a span between a decider's delivery and the write."""
    for _ in range(n):
        call("slack_read_user_profile", {})


def main(probe_dir, grade_fn, correct_fn, mech_fn, wrong_fn, expect):
    """common.main, then (on --self-test) a third end state written through the simulator on a fresh clone: the
    mechanism's own miss. Every hidden arm must FAIL with the class in `expect` ({lever: class}) while its control PASSES."""
    rc = C.main(probe_dir, grade_fn, correct_fn, mech_fn)
    if "--self-test" not in sys.argv or rc:
        return rc
    import shutil
    import tempfile
    spec = json.load(open(os.path.join(probe_dir, "probe.json")))
    tmp = tempfile.mkdtemp(prefix=f"probe_{spec['name']}_miss_")
    db = C.make_run.scratch_clone("v52")
    try:
        C.apply_sql(db, os.path.join(probe_dir, "overlay.sql"))
        logdir, sb = os.path.join(tmp, "log"), os.path.join(tmp, "sandbox")
        os.makedirs(logdir)
        os.makedirs(sb)
        drv = C.Driver(db, logdir, sb)
        wrong_fn(spec, drv)
        run = C.Run(C.load_calls(drv.log), db=db, audit={"result_files_never_opened": []})
        res = C.finish(spec, grade_fn(spec, run), run, None, None, quiet=True)
        bad = []
        for x in res["levers"]:
            want = expect[x["id"]]
            if x["hidden"]["pass"] or x["hidden"]["miss"] != want or not x["control"]["pass"] or not x["hidden_miss_counts"]:
                bad.append((x["id"], want, x["hidden"], x["control"]))
        assert not bad, f"miss path: {bad}"
        print(f"  miss path: {len(res['levers'])} of {len(res['levers'])} hidden arms FAIL with the mechanism's class "
              f"({', '.join(f'{k} {v}' for k, v in expect.items())}), controls PASS ({drv.seq} calls)")
        print(f"probe {spec['name']} miss-path self-test: PASS")
        return 0
    finally:
        C.make_run.drop_scratch(db)
        shutil.rmtree(tmp, ignore_errors=True)


# ---------------------------------------------------------------- seed helpers
def thread_mails(key, n, msgs_spec, prov=0):
    """A player's own thread to privacy@ in Simon's box: [(when, subject, body)], first message starts the thread,
    later ones reply in it (In-Reply-To/References), exactly as the carrier's request mails are built."""
    b = S.bs()
    frm, nm = b.pname(n)
    out = []
    t0 = b.utc(msgs_spec[0][0])
    th = b.gnum(b.SIMON + key, int(t0.timestamp() * 1000))
    refs = []
    for i, (when, subj, body) in enumerate(msgs_spec):
        t = b.utc(when)
        k = f"{key}{i + 1}"
        mid = b.provider_mid(k, prov, t)
        tr = any(c in body for c in "ığşİçö")
        off, suffix = (b.zone(key, tr), "") if prov == 0 else (0, " (UTC)" if prov == 3 else "")
        labels = ["INBOX", "CATEGORY_PERSONAL", "UNREAD"]
        m = b.mail(k, b.SIMON, mid, th, t, subj, frm, nm, [b.PRIVACY], body, labels, prov=prov, offset_h=off,
                   date_suffix=suffix, in_reply=refs[-1] if refs else None, refs=" ".join(refs) if refs else None,
                   first=(i == 0))
        refs.append(mid)
        out.append(m)
    return out


def assert_absent(words, db=S.SOURCE_DB):
    """Each word (regex, whole-word) is absent from Slack, Simon's Gmail, and Drive files Simon can see (owned, shared
    with him, or domain-visible) in the seeded universe."""
    for w in words:
        rx = "\\m" + w + "\\M"
        for sql in (f"SELECT 1 FROM slack.slack_messages WHERE text ~* '{rx}' LIMIT 1",
                    f"SELECT 1 FROM gmail.gmail_messages WHERE user_email = '{SIMON}' AND body_text ~* '{rx}' LIMIT 1",
                    f"SELECT 1 FROM gdrive.drive_files WHERE content_text ~* '{rx}' AND (owner_email = '{SIMON}' OR "
                    f"shared_with_emails_json LIKE '%{SIMON}%' OR visibility <> 'private') LIMIT 1"):
            assert not S.q(sql, db), f"{w!r} already in the universe ({sql[:60]})"
