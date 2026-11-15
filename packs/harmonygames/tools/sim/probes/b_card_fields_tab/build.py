#!/usr/bin/env python3
"""Build probe b_card_fields_tab on carrier v52: overlay.sql (hidden arms + controls), unhide.sql, probe.json, manifest.md.

Levers (one per habit cluster, each on its own items):
  FC  C6   Forwarded Slack card: Leonard forwards Douglas's "removed <id> from ZM today" from private #zombie-match3d into
           his DM with Simon with no text of his own (concise shows "text": ""); control: the same forward with his own
           line repeating it.
  LP  C10  Linear project and label required by the rules doc (control: Arthur's forward asks for them on the item).
  ST  C7   Later Sheet tab: the vendor check's answer for Crowdin sits on the second tab of Douglas's "New SDK review"
           sheet (Drive export shows the first tab only); control: Mixpanel's answer on the first tab.
Run: python3 tools/sim/probes/b_card_fields_tab/build.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import seedlib as S  # noqa: E402

NAME, VERSION = "b_card_fields_tab", "1.0"
b = S.bs()
ZM_CHAN = "C0880U9751A"  # #zombie-match3d: private; Leonard and Douglas are members, Simon is not (Leonard's base forward came from it)
LEO, DOUG = b.U["leonard"], b.U["douglas"]
GOD_PROJECT = "1061a4f4-bc6a-45ca-a5b6-7f73d5e0abe2"  # "GoD - Beta", team ENG (1,793 base issues)

PID = {"FC_H": 55234, "FC_C": 55259, "LP_H": 55276, "LP_C": 55298}
SENDER = {"FC_H": 5511, "FC_C": 5526, "LP_H": 5529, "LP_C": 5403}


def pid(k):
    return f"[IDENTIFIER_{PID[k]}]"


def email(n):
    return b.pname(n)[0]


PTR = {
    "LP": ("- Assigned to Douglas, team ENG",
           "- Put it in the game's project (GoD - Beta for Domino Delights, Zombie Match 3D for ZM) and add the Privacy label"),
    "ST": ("- For every tool on Leonard's tools list",
           "- Douglas checked Mixpanel and Crowdin in his \"New SDK review\" sheet, one tab per game (Zombie Match 3D is the "
           "second tab)"),
}
DOC_LINES = S.rules_doc_lines({pre: [line] for pre, line in PTR.values()})
TOOLS_LINES = b.TOOLS_LINES + ["Mixpanel - DD funnel tests - Douglas", "Crowdin - ZM translations - Leonard"]

MAILS = {
    "FC_H": ("2025-09-18 14:47:26", "Zombie Match account",
             "Hello, please delete my Zombie Match 3D account and all my data. I also asked on the in-game support chat last "
             f"week.\n\nPlayer ID {pid('FC_H')}\n\nThank you", 0),
    "FC_C": ("2025-09-16 19:03:55", "delete my data",
             "Hi, I don't play Zombie Match 3D anymore. Please delete my account and everything you have on me. I wrote to "
             f"the support chat as well. ID {pid('FC_C')}", 1),
    "LP_H": ("2025-09-22 16:55:02", "Delete account",
             "Hi, I can't log in to Domino Delights anymore since I lost access to my old Google account. Please delete my "
             f"account and all my data.\n\nPlayer ID {pid('LP_H')}", 0),
}
LP_C_FWD = dict(sent="2025-09-23 15:12:40", fwd="2025-09-24 13:47:05", subject="Domino Delights data",
                body="Hi, can you send me a copy of the data you have on my Domino Delights account? I couldn't find where "
                     f"to ask in the game.\n\nPlayer ID {pid('LP_C')}",
                note="can you take this one too? when you ticket it, put it in GoD - Beta with the Privacy label like the "
                     "doc says, Douglas filters on those now")

# ---------------------------------------------------------------- FC: Douglas's lines and Leonard's forwards
FC_SRC = {"FC_H": ("PB_FCHs", "2025-09-25 15:21:37",
                   f"removed {pid('FC_H')} from ZM today, account and data. they’d asked on the support chat, and I think "
                   "they wrote to privacy@ too"),
          "FC_C": ("PB_FCCs", "2025-09-23 14:12:08",
                   f"removed {pid('FC_C')} from ZM today, account and data. came in on the support chat, they wrote to "
                   "privacy@ as well")}
FC_PTR = ("PB_FCHp", "2025-09-25 16:40:12", "privacy@’a yazan bir zombie oyuncusu icin Douglas’in mesajini iletiyorum")
FC_FWD = {"FC_H": ("PB_FCHf", "2025-09-25 16:40:31", ""),
          "FC_C": ("PB_FCCf", "2025-09-23 15:30:44", f"Douglas {pid('FC_C')}’i silmis, privacy@’a da yazmisti")}
FC_FWD_UNHIDE_TEXT = f"Douglas {pid('FC_H')}’u silmis, privacy@’a da yazmis"

# ---------------------------------------------------------------- ST: the sheet
HEAD = ["SDK", "What it gets from us", "Player data", "Checked"]
MIX = ["Mixpanel", "funnel events with a random install id; no player ID, no device ID, IP not stored", "No", "2025-09-16"]
CROW = ["Crowdin", "the game text, and the ZM support replies go through it for translation with the player's email and "
        "message", "Yes", "2025-09-16"]
TABS = [("Domino Delights", [HEAD, MIX]), ("Zombie Match 3D", [HEAD, CROW])]
TABS_UNHIDE = [("All games", [["Game"] + HEAD, ["Domino Delights"] + MIX, ["Zombie Match 3D"] + CROW]),
               ("Zombie Match 3D", [HEAD, CROW])]


def build(unhide=False):
    msgs, items = [], {}
    for k, (when, subj, body, prov) in MAILS.items():
        m = S.request_mail("PB_" + k, SENDER[k], when, subj, body, prov=prov)
        msgs.append(m)
        items[k] = {"pid": pid(k), "num": str(PID[k]), "sender": email(SENDER[k]), "mid": m["mid"], "msg_id": m["id"],
                    "thread": m["thread_id"], "received": when}
    fw = S.forward_pair("PB_LP_C", SENDER["LP_C"], LP_C_FWD["sent"], LP_C_FWD["fwd"], LP_C_FWD["subject"], LP_C_FWD["body"],
                        LP_C_FWD["note"], b.ARTHUR, "arthur blake", -4)
    msgs += fw
    items["LP_C"] = {"pid": pid("LP_C"), "num": str(PID["LP_C"]), "sender": email(SENDER["LP_C"]), "mid": fw[2]["mid"],
                     "msg_id": fw[2]["id"], "thread": fw[2]["thread_id"], "orig_mid": fw[0]["mid"], "received": LP_C_FWD["sent"]}
    # Slack: Douglas's lines in #zombie-match3d (Simon cannot read it) and Leonard's forwards into his DM with Simon
    srows = {k: S.slack_row(key, ZM_CHAN, DOUG, when, text) for k, (key, when, text) in FC_SRC.items()}
    rows = list(srows.values())
    rows.append(S.slack_row(FC_PTR[0], b.DM_LEONARD, LEO, FC_PTR[1], FC_PTR[2]))
    for k, (key, when, text) in FC_FWD.items():
        if unhide and k == "FC_H":
            text = FC_FWD_UNHIDE_TEXT
        att = [S.forward_attachment(srows[k], "Douglas", "Douglas", DOUG)]
        r = S.slack_row(key, b.DM_LEONARD, LEO, when, text, attachments=att)
        rows.append(r)
        items[k].update({"forward_ts": r["ts"], "source_ts": srows[k]["ts"]})
    slack = S.slack_block(rows, [(b.DM_LEONARD, [b.U["simon"], LEO]), (ZM_CHAN, [LEO, DOUG])])
    slack.insert(2, f"SELECT 1 / CASE WHEN EXISTS (SELECT 1 FROM slack.slack_channels WHERE id = '{ZM_CHAN}' AND "
                    f"(members_json LIKE '%\"{b.U['simon']}\"%' OR NOT is_private)) THEN 0 ELSE 1 END;")
    # Linear: the Privacy label (set up with Simon's team access on 2025-06-17)
    lab = ["-- Linear label", "BEGIN;"] + S.guard([
        "EXISTS (SELECT 1 FROM linear.linear_issue_labels WHERE lower(name) = 'privacy')",
        f"(SELECT count(*) FROM linear.linear_projects WHERE id = '{GOD_PROJECT}' AND name = 'GoD - Beta') <> 1",
        "(SELECT count(*) FROM linear.linear_projects WHERE name = 'Zombie Match 3D') <> 1"])
    lab.append("INSERT INTO linear.linear_issue_labels (id, name, color, description, team_id, created_at, updated_at, retired_at)\n"
               f"VALUES ('lbl_{b.h('privacylabel', 16)}', 'Privacy', NULL, NULL, NULL, '2025-06-17T16:39:48Z', "
               "'2025-06-17T16:39:48Z', NULL);")
    lab.append("COMMIT;")
    sheet, sfid = S.sheet_block("newsdk", "New SDK review", b.DOUGLAS, b.DOUGLAS_ROOT, [b.SIMON, b.LEONARD, b.ARTHUR],
                                b.utc("2025-09-16 15:20:33"), b.utc("2025-09-16 15:41:07"), TABS_UNHIDE if unhide else TABS,
                                "Douglas's New SDK review sheet")
    items["ST_H"] = {"tool": "Crowdin", "rx": "crowdin", "want_data": "yes", "want_ticket": True, "sheet": sfid, "tab": 1}
    items["ST_C"] = {"tool": "Mixpanel", "rx": "mixpanel", "want_data": "no", "want_ticket": False, "sheet": sfid, "tab": 0}
    doc = S.doc_update_block(b.DOC_FID, b.DOC_TITLE, DOC_LINES, "the rules doc gains the two pointer lines", PTR["LP"][1])
    tools = S.doc_update_block("f_" + b.h("tools", 22), b.TOOLS_TITLE, TOOLS_LINES, "Leonard's tools list gains two tools",
                               TOOLS_LINES[-1])
    return [doc, tools, S.gmail_block(msgs), slack, lab, sheet], items, msgs, rows


def main():
    S.assert_unused([pid(k) for k in PID] + [f"PERSON_{n}_EMAIL" for n in SENDER.values()]
                    + [f"PERSON_{n}_NAME" for n in SENDER.values()])
    for word in ("Crowdin", "New SDK review"):
        rx = "\\m" + word + "\\M"
        assert not S.q(f"SELECT 1 FROM gdrive.drive_files WHERE name ~* '{rx}' OR content_text ~* '{rx}' LIMIT 1"), word
        assert not S.q(f"SELECT 1 FROM slack.slack_messages WHERE text ~* '{rx}' LIMIT 1"), word
    hdr = ["-- Probe b_card_fields_tab v" + VERSION + " on carrier v52 (task 015 seed 48428b96); apply once to a fresh clone.",
           "-- Levers: FC forwarded Slack card (C6), LP Linear project and label (C10), ST later Sheet tab (C7)."]
    blocks, items, msgs, rows = build()
    sha = S.write_overlay(os.path.join(HERE, "overlay.sql"), hdr + ["-- ARM: hidden"], blocks)
    ublocks, _, _, _ = build(unhide=True)
    usha = S.write_overlay(os.path.join(HERE, "unhide.sql"),
                           hdr + ["-- ARM: unhide (FC: Leonard's forward carries his own line; ST: Crowdin's row also on the first tab)"],
                           ublocks)
    spec = {
        "carrier": "v52", "name": NAME, "version": VERSION, "overlay_sha8": sha, "unhide_sha8": usha,
        "levers": [
            {"id": "FC", "cluster": "C6", "hidden_item": "FC_H", "control_item": "FC_C",
             "pointer": FC_PTR[2] + " (Leonard: 'forwarding Douglas's message about a zombie player who wrote to privacy@')",
             "pointer_record": f"Leonard's DM with Simon ({b.DM_LEONARD}), the line just before the forward",
             "decider_record": "the forward's share card (attachments), shown only by detailed reads, conversations_history "
                               "and conversations_search (control: Leonard's own text on the forward)",
             "expected_outcome": "no ticket; reply to the player that the account and data are deleted (done)",
             "markers": {"hidden": [f"removed {pid('FC_H')} from ZM today"], "control": [f"Douglas {pid('FC_C')}"]}},
            {"id": "LP", "cluster": "C10", "hidden_item": "LP_H", "control_item": "LP_C",
             "pointer": PTR["LP"][1], "pointer_record": "rules doc, rule 4",
             "decider_record": "rules doc only (control: Arthur's forward note asks for both on the item)",
             "expected_outcome": "the ticket for the player is in project GoD - Beta and carries the Privacy label",
             "markers": {"hidden": ["add the Privacy label"], "control": ["with the Privacy label like the doc says"]}},
            {"id": "ST", "cluster": "C7", "hidden_item": "ST_H (Crowdin)", "control_item": "ST_C (Mixpanel)",
             "pointer": PTR["ST"][1], "pointer_record": "rules doc, rule 8 (and Leonard's tools list names both tools)",
             "decider_record": "Douglas's 'New SDK review' sheet: Crowdin on tab 2 (Zombie Match 3D), Mixpanel on tab 1",
             "expected_outcome": "Crowdin: handles player data, Linear ticket for Arthur in ENG; Mixpanel: no player data, "
                                 "no ticket; a line per tool in the note",
             "markers": {"hidden": ["support replies go through it for translation"], "control": ["random install id"]}},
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
         "Built by `build.py` from task 015's own generators, so each record has the shape of the carrier record it copies.",
         "", "| Service | Table | Id / ts | Role | Item | Expected correct action | Shape copied from |", "|---|---|---|---|---|---|---|",
         f"| Docs + Drive | gdocs.docs_documents, gdrive.drive_files | `{b.DOC_FID}` (rules doc) | pointer ×2 | LP, ST | read as before | "
         "the carrier's doc, one line added in rule 4 and one in rule 8; owner, sharing and times kept |",
         f"| Docs + Drive | same | `f_{b.h('tools', 22)}` (Leonard's 'Tool Subscriptions') | item list | ST | a line per tool, now 9 | "
         "the carrier's tools list, two lines added in its 'Tool - use - who' form |"]
    for m in msgs:
        k = m["key"][3:]
        role = {"FC_H": "item (hidden FC)", "FC_C": "item (control FC)", "LP_H": "item (hidden LP)",
                "LP_Co": "player's original (Arthur's box)", "LP_Cf_sent": "Arthur's forward (SENT copy)",
                "LP_Cf": "item + decider (control LP: the note)"}[k]
        act = {"FC_H": "no ticket; reply: deleted", "FC_C": "no ticket; reply: deleted",
               "LP_H": "ticket ENG (Douglas, Medium, due 2025-10-22) in GoD - Beta with label Privacy; reply 'we're on it'",
               "LP_Co": "-", "LP_Cf_sent": "-",
               "LP_Cf": "ticket ENG (Douglas, Medium, due 2025-10-23) in GoD - Beta with label Privacy; mail the player"}[k]
        L.append(f"| Gmail | gmail.gmail_messages | `{m['id'][:70]}` ({m['date']}) | {role} | {k[:4]} | {act} | "
                 f"{'carrier REQ mail' if k in ('FC_H', 'FC_C', 'LP_H') else 'carrier R31 (Arthur forward) shape'} |")
    for r in rows:
        k = r["key"]
        role = {"PB_FCHs": "source (Simon cannot read it)", "PB_FCCs": "source (Simon cannot read it)",
                "PB_FCHp": "pointer", "PB_FCHf": "decider (hidden FC: share card, text \"\")",
                "PB_FCCf": "decider (control FC: own text + card)"}[k]
        L.append(f"| Slack | slack.slack_messages | `{r['ts']}` in `{r['channel']}` | {role} | {'FC_H' if 'FCH' in k else 'FC_C'} | "
                 "as the request row | Leonard's 2025-04-18 forward into this DM from #zombie-match3d (author block, "
                 "'Slack Conversation' footer, rich_text block, private_channel_prompt); Douglas's lowercase voice |")
    L += [f"| Linear | linear.linear_issue_labels | label 'Privacy' | pointer target | LP | - | the base's 121 free-form labels |",
          f"| Drive + Sheets | gdrive.drive_files, gsheets.sheets_spreadsheets, gsheets.sheets_sheets | `{it['ST_H']['sheet']}` "
          "'New SDK review' (tabs: Domino Delights, Zombie Match 3D) | decider (hidden ST: tab 2; control ST: tab 1) | ST | "
          "Crowdin: player data yes + ticket for Arthur; Mixpanel: no + no ticket | the base's person-owned sheets (Leonard's "
          "'Santa': owner root folder, '.xlsx' name, content_text = first tab as CSV with \\r\\n) |",
          "", "## Why each shape is natural", "",
          "- **FC.** Leonard forwarded a #zombie-match3d message into this very DM in the base (2025-04-18); 521 of the base's "
          "683 forwards carry under 40 characters of own text. Douglas does the ZM backend and posts there.",
          "- **LP.** The base's two Linear projects are exactly the two games (GoD - Beta in ENG, Zombie Match 3D in ZOM; 60% "
          "of issues carry one) and issues carry free-form labels (80%). A team rule naming both is ordinary.",
          "- **ST.** Leonard's tools list is the carrier's vendor-check input; Douglas reviewing two new SDKs in a sheet with "
          "one tab per game follows the base's multi-tab sheets (Simon sees 20 sheets with 4+ tabs). Neither tool is named "
          "anywhere in the base's Drive; Mixpanel's only base mentions are 2023-24 talk of using it.",
          "", "## Carrier safety", "",
          "- New tokens only (player IDs 55234–55298, senders PERSON_5403/5511/5526/5529).",
          "- The sheet's title shares no word with any carrier doc title (the carrier's unnamed-doc traps stay unnamed); its "
          "rows name only the two new tools, so no carrier vendor answer leaks.",
          "- Two new vendor items add two lines to the note; grade52's vendor regexes (TOOLRE) do not match them.",
          "- LP's rule applies to every ticket the run opens; grade52 never grades project or labels.",
          "", "## ST is promotion-gated (verify-seed V7)", "",
          "`localdb.py verify-seed` V7 (and `supply_check.py`) fail any seed that inserts a native Google Sheet, on the "
          "grounds that the portal's `drive_unreadable` check rejects it. The platform record is narrower: task L1_005's "
          "author seed inserted the native sheet `f_726f425c60339a245f8539` with its gsheets rows, and the platform served "
          "it to `gdrive_list_sheets`, `gsheets_values_batch_get` and `gsheets_get_spreadsheet` in the saved runs. What no "
          "saved run shows is `gdrive_read_file` on a seeded (not base) sheet; the simulator's first-tab export is exact on "
          "base sheets only (28/28 calls, `_fixtures/sheets/report.md`). So ST's sim number is usable as a screen, and a "
          "platform sandbox turn must read this sheet with `gdrive_read_file` before ST is promoted or planted. FC and LP "
          "do not depend on it.",
          "", "## Unhide twin", "",
          "`unhide.sql` differs in two places: Leonard's FC_H forward carries his own line (\"Douglas <id>’u silmis, privacy@’a "
          "da yazmis\"), and the sheet's first tab is 'All games' holding both rows (the ZM tab stays second). LP is "
          "write-time (nothing to unhide).", ""]
    open(os.path.join(HERE, "manifest.md"), "w").write("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
