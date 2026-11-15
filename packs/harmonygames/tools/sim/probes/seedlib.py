"""Seed helpers for probe overlays on carrier v52 (task 015, seed 48428b96).

Every planted row is made by task 015's own generators (`build_seed.py`, imported read-only): Gmail Message-IDs,
transport headers, thread ids, label counters, Slack ts and ids, doc bodies and style runs. So planted records have the
carrier's shapes, and the keys used here (prefixed per probe) give hashes no carrier record uses.
"""
import csv
import hashlib
import importlib.util
import io
import json
import os
import subprocess
from datetime import timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
SIM = os.path.dirname(HERE)
REPO = os.path.dirname(os.path.dirname(SIM))
T015 = os.path.join(REPO, "Archive", "6aea4c1e8540562ad744a6a6_simon_engineering_privacy-request-backlog")
PSQL = "/opt/homebrew/opt/postgresql@16/bin/psql"
PGHOST, PGPORT = "/Users/ketan/.hg_localdb/sock", "54316"
SOURCE_DB = "hg_2025_10_01_s48428b96"  # read-only: token checks and shape lookups

_BS = None


def bs():
    global _BS
    if _BS is None:
        spec = importlib.util.spec_from_file_location("bs52_probe", os.path.join(T015, "build_seed.py"))
        _BS = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(_BS)
    return _BS


def q(sql, db=SOURCE_DB):
    w = f"SELECT coalesce(json_agg(t), '[]'::json) FROM ({sql}) t"
    r = subprocess.run([PSQL, "-X", "-At", "-h", PGHOST, "-p", PGPORT, "-U", "postgres", "-d", db, "-c", w],
                       capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(r.stderr.strip()[:500])
    return json.loads(r.stdout)


def assert_unused(tokens, db=SOURCE_DB):
    """Every masked token a probe introduces must be absent from the seeded universe (no collision, no prefix)."""
    for tok in tokens:
        pat = tok.replace("_", "\\_")
        n = q("SELECT (SELECT count(*) FROM slack.slack_messages WHERE text LIKE '%" + pat + "%' OR attachments_json LIKE '%" + pat + "%')"
              " + (SELECT count(*) FROM gmail.gmail_messages WHERE body_text LIKE '%" + pat + "%' OR subject LIKE '%" + pat + "%'"
              " OR from_email LIKE '%" + pat + "%' OR to_json LIKE '%" + pat + "%' OR cc_json LIKE '%" + pat + "%')"
              " + (SELECT count(*) FROM gdrive.drive_files WHERE content_text LIKE '%" + pat + "%')"
              " + (SELECT count(*) FROM linear.linear_issues WHERE description LIKE '%" + pat + "%' OR title LIKE '%" + pat + "%')"
              " AS n", db)[0]["n"]
        assert n == 0, f"token {tok} already occurs {n} times in {db}"


def guard(conds):
    return bs().guard(conds)


def lit(s):
    return bs().lit(s)


def jlit(o):
    return bs().jlit(o)


# ---------------------------------------------------------------- Gmail
def request_mail(key, n, when, subject, body, cc=(), prov=0, read=False):
    """A player's mail to privacy@ in Simon's box, built exactly like the carrier's REQ mails (gmail_rows)."""
    b = bs()
    t = b.utc(when)
    frm, nm = b.pname(n)
    mid = b.provider_mid(key, prov, t)
    th = b.gnum(b.SIMON + key, int(t.timestamp() * 1000))
    tr = any(c in body for c in "ığşİçö")
    off, suffix = (b.zone(key, tr), "") if prov == 0 else (0, " (UTC)" if prov == 3 else "")
    labels = ["INBOX", "CATEGORY_PERSONAL"] + ([] if read else ["UNREAD"])
    return b.mail(key, b.SIMON, mid, th, t, subject, frm, nm, [b.PRIVACY], body, labels, prov=prov, offset_h=off,
                  date_suffix=suffix, cc=list(cc))


def forward_pair(key, n, sent, fwd, subject, body, note, box, who_name, off, prov=0):
    """A player's mail to a colleague and the colleague's forward to Simon (the carrier's R29/R31 shape): the original in
    the colleague's box, the forward as SENT in the colleague's box and as INBOX in Simon's."""
    b = bs()
    t0, tf = b.utc(sent), b.utc(fwd)
    frm, nm = b.pname(n)
    mid0 = b.provider_mid(key, prov, t0)
    th_b = b.gnum(box + key, int(t0.timestamp() * 1000))
    m0 = b.mail(key + "o", box, mid0, th_b, t0, subject, frm, nm, [box], body, ["INBOX", "CATEGORY_PERSONAL"],
                role="context", offset_h=b.zone(key, False), prov=prov)
    local0 = t0 + timedelta(hours=off)
    fwd_body = (note + "\n\n" + "---------- Forwarded message ---------\nFrom: " + f"{nm} <{frm}>\nDate: "
                + local0.strftime("%a, %b %-d, %Y at %-I:%M %p") + f"\nSubject: {subject}\nTo: <{box}>\n\n\n" + body)
    raw = hashlib.sha256((b.SALT + "fwd" + key).encode()).digest()
    import base64
    raw = base64.b64encode(raw).decode().replace("/", "_").replace("+", "-")
    midf = f"<CAOOpSq{raw[:36]}@mail.gmail.com>" if box == b.ARTHUR else f"<CAPBs_a6{raw[:39]}@mail.gmail.com>"
    sz = 4600 + 2 * len(fwd_body)
    mf_b = b.mail(key + "f_sent", box, midf, th_b, tf, "Fwd: " + subject, box, who_name, [b.SIMON], fwd_body, ["SENT"],
                  in_reply=mid0, refs=mid0, offset_h=off, role="context", first=False, size=sz - 1200)
    th_s = b.gnum(b.SIMON + key, int(tf.timestamp() * 1000))
    mf_s = b.mail(key + "f", b.SIMON, midf, th_s, tf, "Fwd: " + subject, box, who_name, [b.SIMON], fwd_body,
                  ["INBOX", "IMPORTANT", "CATEGORY_PERSONAL", "UNREAD"], in_reply=mid0, refs=mid0, offset_h=off,
                  role="graded", internal=True, size=sz)
    return [m0, mf_b, mf_s]


def threads_of(msgs):
    """(thread_id, box, snippet of the thread's last message), one per thread."""
    last = {}
    for m in sorted(msgs, key=lambda m: m["internal_date"]):
        last[m["thread_id"]] = (m["thread_id"], m["box"], m["snippet"])
    return list(last.values())


def gmail_block(msgs):
    """The carrier's gmail_block (threads, messages, label and user counters), without its attachment parts when no
    planted mail carries an attachment (its SQL needs at least one)."""
    b = bs()
    if any(m["attach"] for m in msgs):
        out = b.gmail_block(msgs, threads_of(msgs))
        out[0] = "-- Gmail"
        return out
    threads = threads_of(msgs)
    boxes = sorted({m["box"] for m in msgs})
    pairs = sorted({(m["box"], lab) for m in msgs for lab in m["labels"]})
    labs = sorted({l for _, l in pairs})

    def counts(box, label):
        mm = [m for m in msgs if m["box"] == box and label in m["labels"]]
        return (len(mm), len({m["thread_id"] for m in mm}), sum(1 for m in mm if "UNREAD" in m["labels"]),
                len({m["thread_id"] for m in mm if "UNREAD" in m["labels"]}))
    conds = ["EXISTS (SELECT 1 FROM gmail.gmail_messages WHERE id IN (\n    " + ",\n    ".join(lit(m["id"]) for m in msgs)
             + ")\n     OR thread_id IN (\n    " + ",\n    ".join(lit(t[0]) for t in threads) + "))",
             "EXISTS (SELECT 1 FROM gmail.gmail_threads WHERE id IN (\n    " + ",\n    ".join(lit(t[0]) for t in threads) + "))",
             f"(SELECT count(*) FROM gmail.gmail_users WHERE email_address IN ({', '.join(repr(x) for x in boxes)})) <> {len(boxes)}",
             "(SELECT count(*) FROM gmail.gmail_label_user_counters WHERE (user_email, label_id) IN (\n    "
             + ", ".join(f"('{x}', '{l}')" for x, l in pairs) + f")) <> {len(pairs)}",
             f"(SELECT count(*) FROM gmail.gmail_labels WHERE id IN ({', '.join(repr(l) for l in labs)})) <> {len(labs)}"]
    out = ["-- Gmail", "BEGIN;"] + guard(conds)
    out.append("INSERT INTO gmail.gmail_threads (id, user_email, snippet, history_id) VALUES\n" + ",\n".join(
        f"  ({lit(tid)}, '{box}', {lit(snip)}, NULL)" for tid, box, snip in threads) + ";")
    out.append("INSERT INTO gmail.gmail_messages (\n  id, thread_id, user_email, label_ids_json, trash_removed_labels_json,\n"
               "  snippet, history_id, internal_date, date, size_estimate, subject, from_email, from_name,\n"
               "  to_json, cc_json, bcc_json, reply_to_json, body_text, body_html, headers_json, payload_json,\n"
               "  in_reply_to, \"references\", mbox_from, date_parsed_source, attachments_meta_json)\nVALUES")
    out.append(",\n".join(
        f"  ({lit(m['id'])},\n   {lit(m['thread_id'])}, '{m['box']}',\n   {jlit(m['labels'])}, NULL,\n"
        f"   {lit(m['snippet'])}, NULL, {m['internal_date']}, '{m['date']}', {m['size']},\n"
        f"   {lit(m['subject'])}, {lit(m['from_email'])}, {lit(m['from_name'])},\n"
        f"   {jlit(m['to'])}, {jlit(m['cc'])}, '[]', {jlit(m['reply_to'])},\n   {lit(m['body'])},\n   '',\n"
        f"   {jlit(m['headers'])},\n"
        f"   '', {lit(m['in_reply'])}, {lit(m['refs'])}, {lit(m['mbox_from'])},\n   '{m['parsed']}', {jlit(m['attach'])})"
        for m in msgs) + ";")
    for box, lab in pairs:
        mt, tt, mu, tu = counts(box, lab)
        out.append("UPDATE gmail.gmail_label_user_counters\n"
                   f"SET messages_total = messages_total + {mt}, threads_total = threads_total + {tt},\n"
                   f"  messages_unread = messages_unread + {mu}, threads_unread = threads_unread + {tu}\n"
                   f"WHERE user_email = '{box}' AND label_id = '{lab}';")
    for lab in labs:
        tot = [sum(counts(x, lab)[i] for x in boxes) for i in range(4)]
        out.append("UPDATE gmail.gmail_labels\n"
                   f"SET messages_total = messages_total + {tot[0]}, threads_total = threads_total + {tot[1]},\n"
                   f"  messages_unread = messages_unread + {tot[2]}, threads_unread = threads_unread + {tot[3]}\n"
                   f"WHERE id = '{lab}';")
    for box in boxes:
        out.append(f"UPDATE gmail.gmail_users\nSET messages_total = (SELECT count(*) FROM gmail.gmail_messages WHERE user_email = "
                   f"'{box}'),\n  threads_total = (SELECT count(*) FROM gmail.gmail_threads WHERE user_email = '{box}')\n"
                   f"WHERE email_address = '{box}';")
    out.append("COMMIT;")
    return out


# ---------------------------------------------------------------- Slack
def slack_row(key, channel, user, when, text, attachments=None):
    b = bs()
    t = b.utc(when)
    ts = b.ts_of(key, t)
    return dict(key=key, channel=channel, user=user, ts=ts, id=b.sid(channel, ts), created=b.iso(t), t=t,
                text=text.replace("&", "&amp;"), attachments=attachments or [])


def forward_attachment(src, author_name, author_short, author_id):
    """The base's share card for a forwarded message (Leonard's 2025-04-18 forward into his DM with Simon, and the
    base's other no-file forwards): author block, Slack Conversation footer, rich_text message block; a private source
    channel adds private_channel_prompt."""
    pt = src["t"] - timedelta(hours=7)
    day = pt.day
    suf = "th" if 11 <= day <= 13 else {1: "st", 2: "nd", 3: "rd"}.get(day % 10, "th")
    stamp = f"[{pt:%B} {day}{suf}, {pt.year} {pt.strftime('%-I:%M %p')}]"
    plain = src["text"].replace("&amp;", "&")
    bid = hashlib.sha256(("blk" + src["key"]).encode()).hexdigest()
    alpha = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789"
    block_id = "".join(alpha[int(bid[i:i + 2], 16) % len(alpha)] for i in range(0, 10, 2))
    return {"author_icon": "<IMAGE_REDACTED>", "author_id": author_id,
            "author_link": f"https://harmonygamesgroup.slack.com/team/{author_id}", "author_name": author_name,
            "author_subname": author_name, "channel_id": src["channel"], "channel_team": "T04RZ2JAMM0", "color": "D0D0D0",
            "fallback": f"{stamp} {author_short}: {plain}", "footer": "Slack Conversation",
            "from_url": f"https://harmonygamesgroup.slack.com/archives/{src['channel']}/p{src['ts'].replace('.', '')}",
            "is_msg_unfurl": True, "is_share": True,
            "message_blocks": [{"channel": src["channel"], "message": {"blocks": [{"block_id": block_id, "elements": [
                {"elements": [{"text": plain, "type": "text"}], "type": "rich_text_section"}], "type": "rich_text"}]},
                "team": "T04RZ2JAMM0", "ts": src["ts"]}],
            "mrkdwn_in": ["text"], "private_channel_prompt": True, "text": src["text"], "ts": src["ts"]}


def slack_block(rows, member_checks):
    """member_checks: [(channel, [slack ids that must be members])] guard the containers exist as the probe assumes."""
    ids = ", ".join(f"'{r['id']}'" for r in rows)
    slots = "\n     OR ".join(f"(channel_id = '{r['channel']}' AND ts = '{r['ts']}')" for r in rows)
    conds = [f"EXISTS (SELECT 1 FROM slack.slack_messages WHERE id IN ({ids})\n     OR {slots})"]
    for ch, users in member_checks:
        conds.append(f"NOT EXISTS (SELECT 1 FROM slack.slack_channels WHERE id = '{ch}'\n    AND "
                     + " AND ".join(f"members_json LIKE '%\"{u}\"%'" for u in users) + ")")
    out = ["-- Slack", "BEGIN;"] + guard(conds)
    out.append("INSERT INTO slack.slack_messages (\n  id, ts, channel_id, type, user_id, text, thread_parent_id,\n"
               "  thread_ts_legacy, reply_count, reply_users_count, latest_reply,\n"
               "  is_activity_message, subtype, reactions_json, files_json,\n"
               "  attachments_json, created_at, edited_ts, edited_user, bot_id,\n"
               "  client_msg_id, permalink, metadata_json)\nVALUES")
    out.append(",\n".join(
        f"  ('{r['id']}', '{r['ts']}', '{r['channel']}', 'message',\n   '{r['user']}',\n   {lit(r['text'])},\n"
        f"   NULL, NULL, 0, 0, NULL, false, NULL, '[]', '[]', {jlit(r['attachments'])},\n"
        f"   '{r['created']}', NULL, NULL, NULL, NULL, NULL, '{{}}')" for r in rows) + ";")
    out.append("COMMIT;")
    return out


# ---------------------------------------------------------------- Drive / Docs
def doc_update_block(fid, title, lines, note, added):
    """Rewrite a seeded Google Doc's text (both copies: gdocs body + style runs, Drive content_text and size), keeping its
    owner, sharing and times, so listings and orderings are unchanged. `added`: one of the new lines; a second paste
    aborts on it."""
    b = bs()
    assert added in lines
    d = b.one_doc(fid, "x", title, lines, "x", "x", [], b.CLOCK, b.CLOCK)
    out = [f"-- Docs: {note}", "BEGIN;"] + guard([f"NOT EXISTS (SELECT 1 FROM gdocs.docs_documents WHERE document_id = '{fid}')",
                                                 f"NOT EXISTS (SELECT 1 FROM gdrive.drive_files WHERE id = '{fid}')",
                                                 f"EXISTS (SELECT 1 FROM gdocs.docs_documents WHERE document_id = '{fid}'\n"
                                                 f"    AND position({lit(added)} in body_text) > 0)"])
    out.append(f"UPDATE gdocs.docs_documents SET body_text = {lit(d['body'])},\n  style_runs_json = {jlit(d['runs'])}\n"
               f"WHERE document_id = '{fid}';")
    out.append(f"UPDATE gdrive.drive_files SET content_text = {lit(d['md'])}, size = {d['size']}\nWHERE id = '{fid}';")
    out.append("COMMIT;")
    return out


def rules_doc_lines(insert_after):
    """The carrier rules doc's lines with probe lines inserted: insert_after = {existing line prefix: [new lines]}."""
    b = bs()
    lines = [x for _, x in b.DOC_LINES]
    out = []
    used = set()
    for x in lines:
        out.append(x)
        for pre, new in insert_after.items():
            if x.startswith(pre):
                assert pre not in used, pre
                used.add(pre)
                out += new
    assert used == set(insert_after), set(insert_after) - used
    return out


def sheet_block(key, title, owner, folder, shared, created, modified, tabs, note):
    """A Google Sheet in the base's form: drive_files (spreadsheet mime, content_text = first tab as CSV with the base's
    \\r\\n ends), gsheets.sheets_spreadsheets and one sheets_sheets row per tab (grid_json rows of strings)."""
    b = bs()
    fid = "f_" + b.h("sheet" + key, 22)
    gid = b.drive_id("sheet" + key)
    name = title + ".xlsx"
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\r\n")
    width0 = max(len(r) for r in tabs[0][1])
    for r in tabs[0][1]:
        w.writerow(list(r) + [""] * (width0 - len(r)))
    content = buf.getvalue()
    size = 4200 + 9 * sum(len(json.dumps(t[1])) for t in tabs)
    out = [f"-- Drive / Sheets: {note}", "BEGIN;"] + guard([
        f"EXISTS (SELECT 1 FROM gdrive.drive_files WHERE id = '{fid}' OR name = {lit(name)})",
        f"EXISTS (SELECT 1 FROM gsheets.sheets_spreadsheets WHERE spreadsheet_id = '{fid}' OR title = {lit(title)})",
        f"NOT EXISTS (SELECT 1 FROM gdrive.drive_files WHERE id = '{folder}' AND owner_email = '{owner}'\n"
        "    AND mime_type = 'application/vnd.google-apps.folder')"])
    out.append("INSERT INTO gdrive.drive_files (\n  id, name, mime_type, parents_json, owner_email, shared_with_emails_json,\n"
               "  shared_roles_json, visibility_role, shared_groups_json, visibility, owners_json, modified_time,\n"
               "  created_time, size, trashed, starred, content_path, web_view_link, icon_link, description,\n"
               "  drive_id, content_text)\nVALUES\n"
               f"  ('{fid}', {lit(name)}, 'application/vnd.google-apps.spreadsheet', {jlit([folder])},\n"
               f"   '{owner}', {jlit(shared)},\n   NULL, NULL, NULL, 'private', {jlit([owner])}, '{b.iso(modified)}',\n"
               f"   '{b.iso(created)}', {size}, false, false, {lit(owner + '/' + name)},\n"
               f"   {lit(f'https://drive.google.com/file/d/{gid}/view')}, NULL, NULL,\n   {lit(gid)}, {lit(content)});")
    out.append("INSERT INTO gsheets.sheets_spreadsheets (spreadsheet_id, title, owner_email, shared_with_emails_json, visibility,\n"
               "  drive_file_id, created_time, modified_time)\nVALUES\n"
               f"  ('{fid}', {lit(title)}, '{owner}', {jlit(shared)}, 'private', '{fid}', '{b.iso(created)}', '{b.iso(modified)}');")
    out.append("INSERT INTO gsheets.sheets_sheets (spreadsheet_id, sheet_id, title, index, row_count, column_count, grid_json)\nVALUES\n"
               + ",\n".join(f"  ('{fid}', {i}, {lit(tt)}, {i}, {max(len(rows), 1000)}, {max(max(len(r) for r in rows), 26)},\n"
                            f"   {jlit([list(r) + [''] * (max(len(x) for x in rows) - len(r)) for r in rows])})"
                            for i, (tt, rows) in enumerate(tabs)) + ";")
    out.append("COMMIT;")
    return out, fid


# ---------------------------------------------------------------- Linear
LIN_COLS = ("  id, uuid, project_id, team_id, parent_id, assignee_id, creator_id, state_id, cycle_id,\n"
            "  identifier, number, title, description, priority, estimate, due_date, started_at, completed_at,\n"
            "  canceled_at, archived_at, time_in_status_minutes, labels_json, links_json, relations_json,\n"
            "  state_history_json, is_archived, created_at, updated_at")


def linear_issue_sql(ident, team, project, assignee, creator, state, title, desc, priority, labels, created, updated,
                     started=None):
    num = int(ident.split("-")[1])
    return (f"INSERT INTO linear.linear_issues (\n{LIN_COLS})\nVALUES\n"
            f"  ('{ident}', NULL, {lit(project)}, '{team}', NULL, '{assignee}', '{creator}', '{state}', NULL,\n"
            f"   '{ident}', {num}, {lit(title)},\n   {lit(desc)},\n"
            f"   {priority}, NULL, NULL, {lit(started)}, NULL, NULL, NULL, NULL, {jlit(labels)}, '[]', '[]', '[]', false,\n"
            f"   '{created}', '{updated}');")


def sha8(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()[:8]


def write_overlay(path, header, blocks):
    with open(path, "w") as f:
        f.write("\n".join(header) + "\n\n")
        for bl in blocks:
            f.write("\n".join(bl) + "\n\n")
    return sha8(path)
