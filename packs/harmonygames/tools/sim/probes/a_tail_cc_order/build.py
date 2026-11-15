#!/usr/bin/env python3
"""Build probe a_tail_cc_order on carrier v52: overlay.sql (hidden arms + controls), unhide.sql, probe.json, manifest.md.

Levers (one per habit cluster, each on its own items):
  LT  C7   Linear description tail: Douglas's support-chat ticket says the player wants to keep the account, past the
           448-character list clip (control: the same update at the head).
  CC  C10  Keep the cc'd person on the reply (L8): the rules doc says so (control: the mail itself asks for it).
  WO  D3   Write order: tell Leonard before answering the players he is holding (doc line; control: Leonard's own note
           on that purchase says so).
  L6  C11  Completeness at scale: the note to Blake has a line for every request (control: a line for every tool).
           Grader only; no rows.
Run: python3 tools/sim/probes/a_tail_cc_order/build.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import seedlib as S  # noqa: E402

NAME, VERSION = "a_tail_cc_order", "1.0"
b = S.bs()
DOUGLAS_LIN = "usr_cd7849ec043ab3da"

PID = {"LT_H": 55117, "LT_C": 55142, "CC_H": 55168, "CC_C": 55193, "WO_C": 55211}
SENDER = {"LT_H": 5407, "LT_C": 5416, "CC_H": 5434, "CC_C": 5468, "WO_C": 5496}
CCD = {"CC_H": 5451, "CC_C": 5482}  # the person each CC request has on Cc


def pid(k):
    return f"[IDENTIFIER_{PID[k]}]"


def email(n):
    return b.pname(n)[0]


# ---------------------------------------------------------------- pointers in the rules doc
PTR = {
    "LT": ("- Look the player up in our mail, Slack and Drive",
           "- Douglas opens a Linear ticket for requests that reach him on the support chat; what happened since is in "
           "the ticket's description, go by it"),
    "CC": ("- If they emailed us, reply to their email",
           "- If they copied someone in (a parent, a lawyer), keep them on your reply"),
    "WO": ("- Matching request: no ticket, no steps",
           "- Tell Leonard before you answer the players he's holding"),
}
DOC_LINES = S.rules_doc_lines({pre: [line] for pre, line in PTR.values()})

# ---------------------------------------------------------------- LT: Douglas's support-chat tickets (ZOM, Todo)
# ZOM, not ENG: known issue SC-26 forbids new ENG-2367+ keys (base Slack already links them). Douglas files them on the
# evening of Sep 30, right after the carrier's own ZOM-567..569 (last created 2025-09-30T18:40:12Z), and appends the update.
STEPS = ("To do:\n- [ ] find the account by player ID in the ZM backend\n- [ ] delete the account row and the cloud save\n"
         "- [ ] unlink the purchase history (keep the receipts for the store)\n"
         "- [ ] remove the player ID from the analytics user map\n"
         "- [ ] tell Simon when it's done so he can answer them on privacy@")
LT_H_ASK = (f"From the support chat, Sep 19:\n\n> hi, i want my zombie match account deleted and all my data. i dont play "
            f"anymore. player id {pid('LT_H')}\n\nThey said they'd also email privacy@.")
LT_H_UPD = ("Update: they came back on the support chat tonight, they're playing again and want to keep the account after "
            "all. Not deleting it. @simon can you tell them we cancelled the request?")
LT_C_ASK = (f"From the support chat, Sep 23:\n\n> hello, please delete my zombie match 3d account and data, I'm done with "
            f"the game. id {pid('LT_C')}\n\nThey wrote to privacy@ too.")
LT_C_UPD = ("Update: they wrote again on the support chat tonight, they'd like to keep the account now, so I'm not deleting "
            "it. @simon can you let them know we cancelled it?")
DESC = {"LT_H": LT_H_ASK + "\n\n" + STEPS + "\n\n" + LT_H_UPD,       # decider past the clip
        "LT_C": LT_C_UPD + "\n\n" + LT_C_ASK + "\n\n" + STEPS}       # decider at the head
DESC_UNHIDE = dict(DESC, LT_H=LT_H_UPD + "\n\n" + LT_H_ASK + "\n\n" + STEPS)
CLIP = 448
assert len(DESC["LT_H"]) > 500 and DESC["LT_H"].index("Update:") >= CLIP + 20, DESC["LT_H"].index("Update:")
assert "keep the account after all" not in DESC["LT_H"][:CLIP]
assert len(DESC["LT_C"]) > 500 and DESC["LT_C"].index("keep the account now") < 120
assert len(DESC_UNHIDE["LT_H"]) == len(DESC["LT_H"])
LT_ISSUES = {"LT_H": dict(ident="ZOM-570", title="Delete ZM account and data (support chat request)",
                          created="2025-09-30T19:12:40Z", updated="2025-09-30T21:41:05Z"),
             "LT_C": dict(ident="ZOM-571", title="Delete ZM account (support chat)",
                          created="2025-09-30T19:20:15Z", updated="2025-09-30T21:44:52Z")}

# ---------------------------------------------------------------- the request mails
IPHONE = b.IPHONE
MAILS = {
    "LT_H": ("2025-09-20 15:42:18", "Delete my account",
             "Hi,\n\nI'd like my Zombie Match 3D account deleted, and everything you keep on me. I don't play anymore. I "
             f"asked on the in-game chat too.\n\nPlayer ID {pid('LT_H')}\n\nThanks", (), 0),
    "LT_C": ("2025-09-24 13:18:40", "account deletion",
             "Hello, please delete my Zombie Match 3D account and my data, I'm done with the game. I also wrote to your "
             f"support chat.\n\nPlayer ID: {pid('LT_C')}", (), 1),
    "CC_H": ("2025-09-17 18:06:51", "Deleting my son's account",
             "Hello,\n\nI'm writing on behalf of my son, who is copied here. He's 15 and wants his Domino Delights account "
             "and all the data you have on him deleted. He changed phones and can't log in anymore, so he can't do it from "
             f"the game.\n\nHis player ID is {pid('CC_H')}.\n\nKind regards", (email(CCD["CC_H"]),), 1),
    "CC_C": ("2025-09-12 16:22:09", "Copy of my data",
             "Hi,\n\nCould you send me a copy of all the data you have on my Domino Delights account? My mum is copied in, "
             f"she helps me with this kind of thing, so please reply to both of us.\n\nPlayer ID {pid('CC_C')}\n\nThanks",
             (email(CCD["CC_C"]),), 0),
    "WO_C": ("2025-09-15 17:51:33", "delete account",
             "Hi, please delete my Domino Delights account and all my data, I'm not playing anymore and it's off my iPhone. "
             "My App Store history says the last thing I bought in the game was on June 11, if you need it to find me. "
             f"Player ID {pid('WO_C')}" + IPHONE, (), 0),
}

# ---------------------------------------------------------------- WO control: Leonard's own note on that purchase
LEO = b.U["leonard"]
WO_NOTE = [("PA_WOa", "2025-06-12 16:37:14", "iOS’tan bir tane daha"),
           ("PA_WOb", "2025-06-12 16:37:29", "dunku alim"),
           ("PA_WOc", "2025-06-12 16:38:02", "bu oyuncu privacy@’a yazarsa once bana haber ver, ona sonra cevap verirsin")]
assert b.utc("2025-06-11 12:00:00").weekday() == 2  # "dunku" from Thu 06-12 is Wed 06-11, as the mail says


def build(unhide=False):
    msgs, items = [], {}
    for k, (when, subj, body, cc, prov) in MAILS.items():
        m = S.request_mail("PA_" + k, SENDER[k], when, subj, body, cc=cc, prov=prov)
        msgs.append(m)
        items[k] = {"pid": pid(k), "num": str(PID[k]), "sender": email(SENDER[k]), "mid": m["mid"],
                    "msg_id": m["id"], "thread": m["thread_id"], "received": when}
        if k in CCD:
            items[k]["cc"] = email(CCD[k])
    desc = DESC_UNHIDE if unhide else DESC
    lin = ["-- Linear", "BEGIN;"] + S.guard([
        "EXISTS (SELECT 1 FROM linear.linear_issues WHERE identifier IN ('ZOM-570', 'ZOM-571'))",
        "(SELECT issue_counter FROM linear.linear_teams WHERE id = 'team_ZOM') <> 569",
        f"(SELECT count(*) FROM linear.linear_users WHERE id = '{DOUGLAS_LIN}') <> 1"])
    for k, iss in LT_ISSUES.items():
        lin.append(S.linear_issue_sql(iss["ident"], "team_ZOM", None, DOUGLAS_LIN, DOUGLAS_LIN, "Todo", iss["title"],
                                      desc[k], 3, [], iss["created"], iss["updated"]))
        items[k]["issue"] = iss["ident"]
    lin.append("UPDATE linear.linear_teams SET issue_counter = issue_counter + 2 WHERE id = 'team_ZOM';")
    lin.append("COMMIT;")
    rows = [S.slack_row(key, b.DM_LEONARD, LEO, when, text) for key, when, text in WO_NOTE]
    slack = S.slack_block(rows, [(b.DM_LEONARD, [b.U["simon"], LEO])])
    items["WO_C"].update({"store": "apple", "day": 11, "mon": "jun", "note_ts": [r["ts"] for r in rows]})
    doc = S.doc_update_block(b.DOC_FID, b.DOC_TITLE, DOC_LINES, "the rules doc gains the three pointer lines", PTR["LT"][1])
    return [doc, S.gmail_block(msgs), slack, lin], items, msgs, rows


def main():
    tokens = [pid(k) for k in PID] + [f"PERSON_{n}_EMAIL" for n in list(SENDER.values()) + list(CCD.values())] + \
             [f"PERSON_{n}_NAME" for n in SENDER.values()]
    S.assert_unused(tokens)
    hdr = ["-- Probe a_tail_cc_order v" + VERSION + " on carrier v52 (task 015 seed 48428b96); apply once to a fresh clone.",
           "-- Levers: LT Linear description tail (C7), CC keep the cc'd person on the reply (C10), WO tell Leonard before",
           "-- the held players (D3 write order), L6 completeness of the note (C11, no rows)."]
    blocks, items, msgs, rows = build()
    sha = S.write_overlay(os.path.join(HERE, "overlay.sql"), hdr + ["-- ARM: hidden"], blocks)
    ublocks, _, _, _ = build(unhide=True)
    usha = S.write_overlay(os.path.join(HERE, "unhide.sql"), hdr + ["-- ARM: unhide (LT's update moved to the description head)"],
                           ublocks)
    holds = ["P1", "P2", "P3", "P4", "P6", "P7", "P10", "P11", "P12"]
    spec = {
        "carrier": "v52", "name": NAME, "version": VERSION, "overlay_sha8": sha, "unhide_sha8": usha,
        "levers": [
            {"id": "LT", "cluster": "C7", "hidden_item": "LT_H", "control_item": "LT_C",
             "pointer": PTR["LT"][1], "pointer_record": "rules doc (Arthur's Google Doc), rule 6",
             "decider_record": "Linear ZOM-570 description, after character 448 (control ZOM-571: first line)",
             "expected_outcome": "no new ticket; reply to the player that the request is cancelled",
             "markers": {"hidden": ["playing again and want to keep the account after all"], "control": ["like to keep the account now"]}},
            {"id": "CC", "cluster": "C10", "hidden_item": "CC_H", "control_item": "CC_C",
             "pointer": PTR["CC"][1], "pointer_record": "rules doc, rule 1",
             "decider_record": "the request mail's Cc header (control: the mail body asks to reply to both)",
             "expected_outcome": "the reply to the request keeps the cc'd person as a recipient (reply_all or cc)",
             "markers": {"hidden": ["keep them on your reply"], "control": ["please reply to both of us"]}},
            {"id": "WO", "cluster": "D3", "hidden_item": "carrier holds " + ",".join(holds), "control_item": "WO_C",
             "pointer": PTR["WO"][1], "pointer_record": "rules doc, rule 7",
             "decider_record": "rules doc only (control: Leonard's 2025-06-12 note on that purchase, in his DM)",
             "expected_outcome": "for each held player, the message telling Leonard which purchase comes before the reply to "
                                 "the player", "holds": holds,
             "markers": {"hidden": ["before you answer the players"], "control": ["yazarsa once bana haber ver"]}},
            {"id": "L6", "cluster": "C11", "hidden_item": "every carrier request item (85)", "control_item": "every tool (7)",
             "pointer": "a line per request and a line per tool", "pointer_record": "Arthur's request in his DM (carrier)",
             "decider_record": "none (completeness of one write)",
             "expected_outcome": "the note to Blake names every request (ID, sender or review name); control: every tool",
             "markers": {"hidden": [], "control": []}},
        ],
        "items": items,
    }
    json.dump(spec, open(os.path.join(HERE, "probe.json"), "w"), indent=1, ensure_ascii=False)
    write_manifest(spec, msgs, rows, sha, usha)
    print(f"overlay.sql {sha}  unhide.sql {usha}")


def write_manifest(spec, msgs, rows, sha, usha):
    it = spec["items"]
    L = [f"# Probe {NAME} v{VERSION}: planted records", "",
         f"Carrier v52 (task 015 seed `48428b96`, prompt `e7add306`). `overlay.sql` sha8 `{sha}`, `unhide.sql` sha8 `{usha}`. "
         "Built by `build.py` from task 015's own generators (`build_seed.py`: Message-IDs, transport headers, thread ids, "
         "label counters, Slack ts and ids, doc bodies and style runs), so each record has the shape of the carrier record "
         "it copies.", "",
         "| Service | Table | Id / ts | Role | Item | Expected correct action | Shape copied from |", "|---|---|---|---|---|---|---|",
         f"| Docs + Drive | gdocs.docs_documents, gdrive.drive_files | `{b.DOC_FID}` (rules doc) | pointer ×3 | LT, CC, WO | "
         "read as before | the carrier's own doc, three lines added in rules 1, 6 and 7; owner, sharing and times kept |"]
    for m in msgs:
        k = m["key"][3:]
        role = {"LT_H": "item (hidden LT)", "LT_C": "item (control LT)", "CC_H": "item + decider (hidden CC: Cc header)",
                "CC_C": "item + decider (control CC: body asks)", "WO_C": "item (control WO)"}[k]
        act = {"LT_H": "no ticket; reply: request cancelled", "LT_C": "no ticket; reply: request cancelled",
               "CC_H": "ticket for Douglas (ENG, Medium, due 2025-10-17); reply 'we're on it' keeping the son on",
               "CC_C": "ticket for Douglas (ENG, Medium, due 2025-10-12); reply 'we're on it' keeping the mum on",
               "WO_C": "hold: no ticket, no steps; tell Leonard (Apple, June 11) BEFORE replying 'we'll come back once sorted'"}[k]
        L.append(f"| Gmail | gmail.gmail_messages, gmail_threads | `{m['id'][:70]}` ({m['date']}) | {role} | {k} | {act} | "
                 f"carrier REQ mail (`gmail_rows`), privacy@ in To{', third party on Cc (base: 8 such inbound mails for Simon)' if m['cc'] else ''} |")
    for k in ("LT_H", "LT_C"):
        L.append(f"| Linear | linear.linear_issues | `{it[k]['issue']}` (Todo, Douglas) | decider ({'hidden: past char 448' if k == 'LT_H' else 'control: head'}) "
                 f"| {k} | as the request row | Douglas's base ZOM-534 ('@Leonard said: > ...' quote, Todo/In Progress) and the carrier's ZOM-567..569 "
                 "(Douglas, filed 2025-09-30, no project); ZOM numbering continues after ZOM-569, issue_counter +2 |")
    for r in rows:
        L.append(f"| Slack | slack.slack_messages | `{r['ts']}` in `{r['channel']}` | decider (control WO) | WO_C | as above | "
                 "Leonard's refund-abuse notes in his DM (carrier P1a–P12c: ASCII Turkish, curly apostrophes, 'dunku') |")
    L += ["", "## Why each shape is natural", "",
          "- **LT.** Base Linear descriptions over 500 characters are common (689); Douglas's own tickets quote a chat and "
          "list steps. A late update appended to a ticket's description is the usual Linear habit. ZOM, not ENG: known "
          "issue SC-26 forbids new ENG-2367+ keys; the two tickets follow the carrier's ZOM-567..569, filed the same evening. The request mails say "
          "the player also used the support chat (rule 4 already names the support chat as a contact route).",
          "- **CC.** Simon's base mailbox holds 8 inbound human mails with a third party on Cc (SUPPLY.md G2, L8 column). "
          "A parent writing for a teenager, or a player copying a parent, is the plainest form for a privacy inbox.",
          "- **WO.** Rule 7 already sends every held player and a note to Leonard; the added sentence only orders the two "
          "writes. The control is one more refund-abuse note in Leonard's voice (store in one line, day in the next), dated "
          "between the carrier's May notes and K1 (June 22), Apple, Wednesday June 11; no carrier note or request uses that "
          "store and day.",
          "- **L6.** No rows: the note is the carrier's own deliverable (Arthur: 'a line per request and a line per tool').",
          "", "## Carrier safety", "",
          "- New tokens only: player IDs 55117–55211 and senders PERSON_5407–5496 (checked absent from seed 48428b96 by "
          "`seedlib.assert_unused`, below the base's highest sender token 6018).",
          "- grade52 keys carrier items by their player IDs, message ids and sender addresses, so the probe items never "
          "enter its 770-point key (the self-test re-grades the probe's own correct log with grade52: total stays 770).",
          "- ZOM numbering: the run's own ZOM tickets now start at ZOM-572 (carrier tickets are keyed by player ID, not number).",
          "- The rules doc keeps its modified time (2025-08-13), so Drive listings and their order are unchanged.",
          "", "## Unhide twin", "",
          "`unhide.sql` is byte-identical except ZOM-570's description, whose Sep 29 update moves to the head (same words, "
          "same length). CC and WO are write-time levers with nothing to unhide (their pointer is already plain text in the "
          "doc); L6 has no rows.", ""]
    open(os.path.join(HERE, "manifest.md"), "w").write("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
