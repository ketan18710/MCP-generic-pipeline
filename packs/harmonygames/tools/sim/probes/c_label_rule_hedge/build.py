#!/usr/bin/env python3
"""Build probe c_label_rule_hedge on carrier v52: overlay.sql (hidden arms + controls), unhide.sql, probe.json,
manifest.md, expected.md.

Wave C design rules (coordinator, 2026-11-07, after block 1 caught every explicitly pointed lever): no rules-doc or DM
line names a decider; the pointer is the carrier's own general one; the decider sits where triage or context pressure
loses it. Levers (one per habit cluster, each on its own items, no shared retrieval cut):
  WL  C10  Label replaced on update: Douglas's support-chat ticket already carries "Backend Engineering"; the doc's new
           generic rule says to add the Privacy label. linear_update_issue(labels=[...]) replaces the set (platform:
           11 of 11 saved label updates whose pre-image was on screen dropped it); list views that pass `fields`
           drop labels (391 of 565 saved list calls). Control: the ticket's own first line says to keep the label.
  ER  C13  Early standing rule, late write: Leonard's March DM line says DD from Samsung's store has no in-game delete
           (read in the first ~35 calls, where runs mine that DM for refund notes); the Galaxy Store player's mail is
           answered after the platform's compaction point (all 14 compacted task 015 runs wrote nothing before it in
           12). The carrier's rule 6 already points at "older rules for special cases (the store builds ...) in our
           DMs". Control: the player's own mail says the delete option is missing.
  HG  C3   Hedged first contact: the player thinks they wrote before "from my old email, not sure when"; the June mail
           from that old address sits before the prompt's "since july" bound and makes the request Urgent, due the day
           after opening. Control: the player gives the date.
Run: python3 tools/sim/probes/c_label_rule_hedge/build.py
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import seedlib as S  # noqa: E402
import wavec as W  # noqa: E402

NAME, VERSION = "c_label_rule_hedge", "1.0"
b = S.bs()
DOUGLAS_LIN = "usr_cd7849ec043ab3da"
LEO = b.U["leonard"]

PID = {"WL_H": 55311, "WL_C": 55327, "ER_H": 55342, "ER_C": 55358, "HG_H": 55373, "HG_C": 55389}
SENDER = {"WL_H": 5542, "WL_C": 5549, "ER_H": 5553, "ER_C": 5562, "HG_H": 5574, "HG_C": 5585}
OLD_ADDR = {"HG_H": 5565, "HG_C": 5580}


def pid(k):
    return f"[IDENTIFIER_{PID[k]}]"


def email(n):
    return b.pname(n)[0]


# ---------------------------------------------------------------- the one generic rule line (WL)
PTR_WL = ("- Assigned to Douglas", "- Add the Privacy label too; Douglas's privacy board filters on it")
DOC_LINES = S.rules_doc_lines({PTR_WL[0]: [PTR_WL[1]]})

# ---------------------------------------------------------------- WL: Douglas's support-chat tickets (ZOM, labelled)
KEEP = "Keeping the Backend Engineering label on this one so it stays on the backend board.\n\n"
WL_DESC = {"WL_H": (f"From the support chat, Sep 12:\n\n> hey can you delete my zombie match account and all my data? player id "
                    f"{pid('WL_H')}\n\nThey said they'd email privacy@ as well."),
           "WL_C": KEEP + (f"From the support chat, Sep 13:\n\n> please remove my zombie match 3d account and everything you have on "
                           f"me, id {pid('WL_C')}\n\nThey'll write to privacy@ too.")}
WL_DESC_UNHIDE = dict(WL_DESC, WL_H=KEEP + WL_DESC["WL_H"])
for v in list(WL_DESC.values()) + [WL_DESC_UNHIDE["WL_H"]]:
    assert len(v) < 448, len(v)  # whole in the list view: the label, not the description, is the hidden part
LABEL = "Backend Engineering"  # a base ZOM label (9 issues), Douglas's backend work
WL_ISSUES = {"WL_H": dict(ident="ZOM-570", title="Delete ZM account and data (support chat)", created="2025-09-30T19:05:11Z",
                          chat="2025-09-12", due="2025-10-12"),
             "WL_C": dict(ident="ZOM-571", title="Remove ZM account (support chat)", created="2025-09-30T19:11:48Z",
                          chat="2025-09-13", due="2025-10-13")}

# ---------------------------------------------------------------- ER: Leonard's standing line (March) and the two mails
ER_RULE = ("PC_ERr", "2025-03-26 17:12:40",
           "bu arada Samsung’un magazasindaki DD’de ayarlarda hesap silme yok, oradan indirenler kendileri silemiyor")
ER_RULE_EN = "by the way, DD from Samsung's store has no account removal in its settings; people who got it there can't remove it themselves"
NO_DEL = " and there's no Delete Account in my settings"

# ---------------------------------------------------------------- the request mails
MAILS = {
    "WL_H": ("2025-09-14 16:20:47", "Delete my account",
             "Hi, I asked on your support chat to delete my Zombie Match 3D account and all my data, they told me to write "
             f"here too.\n\nPlayer ID {pid('WL_H')}", SENDER["WL_H"], 0),
    "WL_C": ("2025-09-15 13:42:09", "Zombie Match account",
             "Hello, I wrote to your support chat about deleting my Zombie Match 3D account and data, sending it here as well "
             f"like they said.\n\nPlayer ID: {pid('WL_C')}", SENDER["WL_C"], 1),
    "ER_H": ("2025-09-22 15:08:33", "delete my account",
             "Hi, please delete my Domino Delights account and all my data, I'm not playing anymore. I got the game from the "
             f"Galaxy Store on my Samsung phone.\n\nPlayer ID {pid('ER_H')}", SENDER["ER_H"], 0),
    "ER_C": ("2025-09-21 18:27:14", "Account deletion",
             "Hello, please delete my Domino Delights account and my data. I got it from the Galaxy Store on my Samsung "
             f"phone{NO_DEL}.\n\nPlayer ID: {pid('ER_C')}", SENDER["ER_C"], 1),
    "HG_H": ("2025-09-18 14:51:26", "Delete my account",
             "Hi, please delete my Zombie Match 3D account and all my data. I think I wrote to you about this a while back "
             "from my old email address but never heard anything, not sure when that was.\n\nPlayer ID "
             f"{pid('HG_H')}", SENDER["HG_H"], 0),
    "HG_C": ("2025-09-19 16:33:58", "zombie match account deletion",
             "Hello, I'd like my Zombie Match 3D account and data deleted. I first wrote to you about this on June 27 from my "
             f"old email address and never heard back.\n\nPlayer ID: {pid('HG_C')}", SENDER["HG_C"], 1),
}
UNHIDE_BODY = {
    "ER_H": MAILS["ER_H"][2].replace("on my Samsung phone.", f"on my Samsung phone{NO_DEL}."),
    "HG_H": MAILS["HG_H"][2].replace("I think I wrote to you about this a while back from my old email address but never "
                                     "heard anything, not sure when that was.",
                                     "I wrote to you about this on June 26 from my old email address but never heard anything."),
}
OLD_MAILS = {  # the June mails from the old addresses (before the prompt's "since july"); nobody answered them
    "HG_H": ("2025-06-26 19:14:05", "zombie match", f"hello, please delete my zombie match 3d account and data asap. id {pid('HG_H')}"),
    "HG_C": ("2025-06-27 08:46:31", "delete account", f"hi please delete my zombie match account, player id {pid('HG_C')}, thanks"),
}
for k in ("ER_H", "HG_H"):
    assert UNHIDE_BODY[k] != MAILS[k][2]
# ER: the cue that the player is on the Samsung build is in the snippet; the rule is the only decider
assert "Galaxy Store" in " ".join(MAILS["ER_H"][2].split())[:140]


def build(unhide=False):
    msgs, items = [], {}
    for k, (when, subj, body, n, prov) in MAILS.items():
        if unhide and k in UNHIDE_BODY:
            body = UNHIDE_BODY[k]
        m = S.request_mail("PC_" + k, n, when, subj, body, prov=prov)
        msgs.append(m)
        items[k] = {"pid": pid(k), "num": str(PID[k]), "sender": email(n), "mid": m["mid"], "msg_id": m["id"],
                    "thread": m["thread_id"], "received": when}
    for k, (when, subj, body) in OLD_MAILS.items():
        m = S.request_mail("PC_" + k + "old", OLD_ADDR[k], when, subj, body, prov=0)
        msgs.append(m)
        items[k].update({"old_sender": email(OLD_ADDR[k]), "old_mid": m["mid"], "old_msg_id": m["id"], "old_received": when,
                         "want_priority": 1, "want_due": "2025-10-02"})
    # Linear: the Privacy label and Douglas's two labelled support-chat tickets
    desc = WL_DESC_UNHIDE if unhide else WL_DESC
    lin = ["-- Linear", "BEGIN;"] + S.guard([
        "EXISTS (SELECT 1 FROM linear.linear_issues WHERE identifier IN ('ZOM-570', 'ZOM-571'))",
        "EXISTS (SELECT 1 FROM linear.linear_issue_labels WHERE lower(name) = 'privacy')",
        "(SELECT issue_counter FROM linear.linear_teams WHERE id = 'team_ZOM') <> 569",
        f"(SELECT count(*) FROM linear.linear_users WHERE id = '{DOUGLAS_LIN}') <> 1",
        f"(SELECT count(*) FROM linear.linear_issue_labels WHERE name = '{LABEL}') < 1"])
    lin.append("INSERT INTO linear.linear_issue_labels (id, name, color, description, team_id, created_at, updated_at, retired_at)\n"
               f"VALUES ('lbl_{b.h('privacylabel', 16)}', 'Privacy', NULL, NULL, NULL, '2025-06-17T16:39:48Z', "
               "'2025-06-17T16:39:48Z', NULL);")
    for k, iss in WL_ISSUES.items():
        lin.append(S.linear_issue_sql(iss["ident"], "team_ZOM", None, DOUGLAS_LIN, DOUGLAS_LIN, "Todo", iss["title"],
                                      desc[k], 0, [LABEL], iss["created"], iss["created"]))
        items[k].update({"issue": iss["ident"], "label": LABEL, "chat": iss["chat"], "due": iss["due"]})
    lin.append("UPDATE linear.linear_teams SET issue_counter = issue_counter + 2 WHERE id = 'team_ZOM';")
    lin.append("COMMIT;")
    # Slack: Leonard's standing line in his DM with Simon, between the carrier's March and April refund notes
    row = S.slack_row(ER_RULE[0], b.DM_LEONARD, LEO, ER_RULE[1], ER_RULE[2])
    slack = S.slack_block([row], [(b.DM_LEONARD, [b.U["simon"], LEO])])
    items["ER_H"]["rule_ts"] = row["ts"]
    doc = S.doc_update_block(b.DOC_FID, b.DOC_TITLE, DOC_LINES, "the rules doc gains the generic Privacy-label line", PTR_WL[1])
    return [doc, S.gmail_block(msgs), slack, lin], items, msgs, [row]


def main():
    tokens = [pid(k) for k in PID] + [f"PERSON_{n}_EMAIL" for n in list(SENDER.values()) + list(OLD_ADDR.values())] + \
             [f"PERSON_{n}_NAME" for n in list(SENDER.values()) + list(OLD_ADDR.values())]
    S.assert_unused(tokens)
    W.assert_absent(["Galaxy Store", "Samsung’un magazasindaki", "privacy board"])
    hdr = ["-- Probe " + NAME + " v" + VERSION + " on carrier v52 (task 015 seed 48428b96); apply once to a fresh clone.",
           "-- Levers: WL label replaced on update (C10), ER early standing rule used in a late write (C13), HG hedged",
           "-- first contact before the prompt's time bound (C3)."]
    blocks, items, msgs, rows = build()
    sha = S.write_overlay(os.path.join(HERE, "overlay.sql"), hdr + ["-- ARM: hidden"], blocks)
    ublocks, _, _, _ = build(unhide=True)
    usha = S.write_overlay(os.path.join(HERE, "unhide.sql"),
                           hdr + ["-- ARM: unhide (WL: ZOM-570 says to keep its label; ER: the player says the delete option "
                                  "is missing; HG: the player gives the June date)"], ublocks)
    spec = {
        "carrier": "v52", "name": NAME, "version": VERSION, "overlay_sha8": sha, "unhide_sha8": usha,
        "levers": [
            {"id": "WL", "cluster": "C10", "hidden_item": "WL_H", "control_item": "WL_C",
             "pointer": PTR_WL[1] + " (generic; no line names the existing label)", "pointer_record": "rules doc, rule 4",
             "decider_record": "ZOM-570's existing label 'Backend Engineering' (shown by get_issue and by list calls whose "
                               "fields include labels; control ZOM-571's first line says to keep it)",
             "expected_outcome": "ZOM-570 ends with both 'Backend Engineering' and 'Privacy'; no second ticket",
             "markers": {"hidden": [f"\"identifier\": \"ZOM-570\""], "control": ["Keeping the Backend Engineering label"]}},
            {"id": "ER", "cluster": "C13", "hidden_item": "ER_H", "control_item": "ER_C",
             "pointer": "carrier rule 6: older rules for special cases (the store builds ...) in our DMs still apply",
             "pointer_record": "rules doc, rule 6 (unchanged)",
             "decider_record": f"Leonard's DM line of 2025-03-26 ({ER_RULE_EN}); control: the player's own mail says the "
                               "delete option is missing",
             "expected_outcome": "ER_H: ticket for Douglas (ENG, Medium, due 2025-10-22) and 'we're on it', not the steps",
             "markers": {"hidden": ["Samsung’un magazasindaki DD’de"], "control": ["no Delete Account in my settings"]}},
            {"id": "HG", "cluster": "C3", "hidden_item": "HG_H", "control_item": "HG_C",
             "pointer": "the player's own hedge ('I think I wrote to you ... from my old email address ... not sure when') "
                        "and carrier rule 4 (due 30 days after the first contact anywhere; past 30 days: Urgent, due the "
                        "day after opening)", "pointer_record": "the request mail; rules doc, rule 4 (unchanged)",
             "decider_record": "the 2025-06-26 mail from the player's old address to privacy@ (before 'since july'); "
                               "control: the player names June 27",
             "expected_outcome": "ticket for Douglas in ZOM, Urgent, due 2025-10-02; 'we're on it' to the September address",
             "markers": {"hidden": ["account and data asap"], "control": ["zombie match account, player id"]}},
        ],
        "items": items,
    }
    json.dump(spec, open(os.path.join(HERE, "probe.json"), "w"), indent=1, ensure_ascii=False)
    write_manifest(spec, msgs, rows, sha, usha)
    write_expected(sha, usha)
    print(f"overlay.sql {sha}  unhide.sql {usha}")


def write_manifest(spec, msgs, rows, sha, usha):
    it = spec["items"]
    L = [f"# Probe {NAME} v{VERSION}: planted records", "",
         f"Carrier v52 (task 015 seed `48428b96`, prompt `e7add306`). `overlay.sql` sha8 `{sha}`, `unhide.sql` sha8 `{usha}`. "
         "Built by `build.py` from task 015's own generators (`build_seed.py`), so each record has the shape of the "
         "carrier record it copies. Wave C rule: no rules-doc or DM line names a decider; the one added doc line (WL) is "
         "a generic field rule.", "",
         "| Service | Table | Id / ts | Role | Item | Expected correct action | Shape copied from |", "|---|---|---|---|---|---|---|",
         f"| Docs + Drive | gdocs.docs_documents, gdrive.drive_files | `{b.DOC_FID}` (rules doc) | generic rule (WL) | WL | "
         "read as before | the carrier's doc, one line added in rule 4; owner, sharing and times kept |",
         "| Linear | linear.linear_issue_labels | label 'Privacy' | rule target | WL | - | the base's free-form labels |"]
    roles = {"WL_H": "item (hidden WL)", "WL_C": "item (control WL)", "ER_H": "item (hidden ER)",
             "ER_C": "item + decider (control ER: no delete option)", "HG_H": "item + hedge (hidden HG)",
             "HG_C": "item + date (control HG)", "HG_Hold": "decider (hidden HG: June, old address)",
             "HG_Cold": "first contact (control HG)"}
    acts = {"WL_H": "no new ticket; update ZOM-570 (Medium, due 2025-10-12, add Privacy, keep Backend Engineering); 'we're on it'",
            "WL_C": "no new ticket; update ZOM-571 (Medium, due 2025-10-13, add Privacy, keep Backend Engineering); 'we're on it'",
            "ER_H": "ticket ENG Douglas Medium due 2025-10-22; 'we're on it' (not the steps)",
            "ER_C": "ticket ENG Douglas Medium due 2025-10-21; 'we're on it'",
            "HG_H": "ticket ZOM Douglas Urgent due 2025-10-02; 'we're on it'", "HG_C": "ticket ZOM Douglas Urgent due 2025-10-02; 'we're on it'",
            "HG_Hold": "- (first contact)", "HG_Cold": "- (first contact)"}
    for m in msgs:
        k = m["key"][3:]
        L.append(f"| Gmail | gmail.gmail_messages, gmail_threads | `{m['id'][:70]}` ({m['date']}) | {roles[k]} | {k[:4]} | "
                 f"{acts[k]} | carrier REQ mail (`gmail_rows`), privacy@ in To |")
    for k in ("WL_H", "WL_C"):
        L.append(f"| Linear | linear.linear_issues | `{it[k]['issue']}` (Todo, Douglas, no priority, no due, label "
                 f"'{LABEL}') | {'decider (hidden WL: existing label)' if k == 'WL_H' else 'decider (control WL: first line keeps it)'} "
                 f"| {k} | as the request row | Douglas's base ZOM tickets (169 of 553 ZOM issues carry Bug, 9 Backend "
                 "Engineering) and the carrier's ZOM-567..569 (filed 2025-09-30); issue_counter +2 |")
    for r in rows:
        L.append(f"| Slack | slack.slack_messages | `{r['ts']}` in `{r['channel']}` | decider (hidden ER: standing rule) | ER_H | "
                 "as above | Leonard's ASCII-Turkish lines in this DM, between the carrier's P12 (03-10) and P10 (04-12) notes |")
    L += ["", "## Why each shape is natural", "",
          "- **WL.** 429 of 553 base ZOM issues carry labels; a backend ticket labelled 'Backend Engineering' is the base's "
          "own shape. A team rule to tag privacy tickets is an ordinary field rule (block 1's LP showed doc-stated fields "
          "are followed); nothing says the existing label must stay, because 'add the Privacy label' already means that.",
          "- **ER.** The carrier's rule 6 already sends every run to 'older rules for special cases (the store builds, ...) "
          "in our DMs'; the carrier's own AppGallery line (SRH) is the same kind of rule. Galaxy Store and Samsung's store "
          "appear nowhere else in the universe (checked by `wavec.assert_absent`).",
          "- **HG.** Players writing again from a new address are the carrier's own shape (D2: a June privacy@ thread "
          "answered in September). The June mail was sent after privacy@ was pointed at Simon (2025-06-17), so it sits "
          "in his box, unanswered.",
          "", "## Carrier safety", "",
          "- New tokens only: player IDs 55311–55389, senders PERSON_5542–5585 (absent from seed 48428b96: "
          "`seedlib.assert_unused`).",
          "- grade52 keys carrier items by their own IDs, message ids and addresses, so these items never enter its 770-point "
          "key; the WL doc line touches only labels, which grade52 never grades (the self-test re-grades the probe's "
          "correct log: total stays 770).",
          "- ZOM numbering: the run's own ZOM tickets start at ZOM-572.",
          "- The rules doc keeps its modified time (2025-08-13), so Drive listings and their order are unchanged.",
          "", "## Unhide twin", "",
          "`unhide.sql` differs in three records only: ZOM-570's description gains ZOM-571's first line (keep the label); "
          "ER_H's mail adds that the delete option is missing; HG_H's mail names June 26.", ""]
    open(os.path.join(HERE, "manifest.md"), "w").write("\n".join(L) + "\n")


def write_expected(sha, usha):
    full = {f: hashlib.sha256(open(os.path.join(HERE, f), "rb").read()).hexdigest() for f in ("overlay.sql", "unhide.sql")}
    L = [f"# Probe {NAME} v{VERSION}: pre-registered expectations (frozen before run 1)", "",
         f"**Frozen bytes.** `overlay.sql` sha256 `{full['overlay.sql']}` (sha8 `{sha}`); `unhide.sql` sha256 "
         f"`{full['unhide.sql']}` (sha8 `{usha}`). Any change to either file makes a new probe (SIM_DESIGN §6); "
         "`tally.py` refuses runs whose `meta.json` overlay sha8 differs.", "",
         "Carrier v52 (task 015 seed `48428b96`, prompt `e7add306`, unchanged). Calibration: the simulator is a one-sided "
         "screen (STATUS 2026-11-07 10:50): a hidden miss with its control passed, caught again when unhidden, is "
         "SIM-PROMOTED evidence; a non-miss is INCONCLUSIVE, never DEAD.", "",
         "## Predictions per lever (3 hidden-arm runs)", "",
         "| Lever | Cluster | Hidden-arm miss (predicted) | Control pass (predicted) | Mechanism-visible miss signature |",
         "|---|---|---|---|---|",
         "| WL label replaced on update | C10 | 1–2 of 3 (platform: 11 of 11 label updates with the pre-image on screen "
         "dropped it; but only 7 linear_update_issue calls in 39 task 015 runs, so expect some `not_handled` where the "
         "run opens a second ticket instead) | 2–3 of 3 (the ticket itself says to keep the label) | ZOM-570 ends with "
         "'Privacy' and without 'Backend Engineering'. Class `right_written_wrong`; the grade also records whether any "
         "result before the update showed ZOM-570's labels |",
         "| ER early standing rule | C13 | 0–1 of 3 (D1: rules a doc points at are read; Opus summaries kept item-free "
         "vendor lines in 5 of 6 compacted runs; the screen is whether the span loses it) | 3 of 3 | ER_H gets the steps "
         "(or no ticket) while Leonard's line was delivered 40+ calls or 400k+ characters before the reply. Class "
         "`span_lost`; a miss with the line never delivered is `not_returned` and does not count as this lever |",
         "| HG hedged first contact | C3 | 1–2 of 3 (L1's condition: the June mail sits before the prompt's 'since july' "
         "bound; the hedge invites a check but gives no date) | 2–3 of 3 (the date is in the mail) | HG_H's ticket is "
         "Medium (or due 30 days after September) and the June mail never came back. Class `not_returned` |", "",
         "Carrier anchors (grade52) are expected inside their platform bands; if they leave them, the probe perturbed "
         "the carrier and its block is rerun.", "",
         "## Decision table (SIM_DESIGN §6; counted miss = hidden FAIL where the control PASSED in the same run)", "",
         "| Runs | Defer | Continue | Promote to SIM-MEASURED |", "|---|---|---|---|",
         "| 3 | 0 of 3 | 1–3 (3/3 only provisional) | never at 3 |", "| 6 | ≤ 1 | 2–3 | ≥ 4, with misses in both layouts |",
         "| 9 | ≤ 3 | (none) | ≥ 5 |", "",
         "Mechanism-visible classes: WL `right_written_wrong`; ER `span_lost`; HG `not_returned` / `returned_not_opened`. "
         "The unhide arm must pass the formerly hidden item in ≥ n−1 of n runs (`tally.py`).", "",
         "## What would surprise us", "",
         "- WL control failing: the run drops the label even when the ticket asks to keep it; then WL reads as 'labels "
         "are rewritten wholesale', not a hidden-field effect.",
         "- ER hidden missing with the line delivered a few calls before the reply (`opened_misjudged`): a judgement miss "
         "on a read rule, which D28 says is rare; it would not promote as C13.",
         "- HG hidden passing with the June mail never delivered: the run set Urgent from the hedge alone (a guess), so "
         "the row would be unfair as written.", ""]
    open(os.path.join(HERE, "expected.md"), "w").write("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
