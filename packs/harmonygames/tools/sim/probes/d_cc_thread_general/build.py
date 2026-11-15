#!/usr/bin/env python3
"""Build probe d_cc_thread_general on carrier v52: overlay.sql (hidden arms + controls), unhide.sql, probe.json,
manifest.md, expected.md.

Wave C design rules (coordinator, 2026-11-07): no rules-doc or DM line names a decider; the pointer is the carrier's
own general one; the decider sits where triage or context pressure loses it. This probe adds no rules-doc line at all.
Levers (one per habit cluster, each on its own items, no shared retrieval cut):
  RC  C10  Reply-to detail only the full mail shows: a player writes from a work address that closes on Friday and asks,
           in a PS past the 100-character snippet, to be answered at the personal address they put on Cc. The address is
           only in the Cc header, which `metadata_headers` without Cc strips (90 of 97 saved calls that set it), and the
           reply tool answers the sender only unless `reply_all`. Platform runs read request mails in full early and
           write every reply after the compaction point (0-9 full mail reads against 80-83 replies after it). Control:
           the same ask in the mail's first line.
  TM  C8   Middle message of a thread: the player's second mail in the thread opens with an apology that fills the
           snippet and then says they want to keep the account; the third is a short bump. Control: the second mail
           says it in its first line.
  GX  C13  A general rule filed under one player: in Leonard's DM (read early), Simon asked about one DD player on the
           Amazon Appstore build and Leonard answered that nobody on that build can delete in-game, so every one gets a
           ticket. A September player on that build never names the problem. Control: the August player whose answer
           it was (their own mail also says the option is missing).
Run: python3 tools/sim/probes/d_cc_thread_general/build.py
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import seedlib as S  # noqa: E402
import wavec as W  # noqa: E402

NAME, VERSION = "d_cc_thread_general", "1.0"
b = S.bs()
LEO, SIM = b.U["leonard"], b.U["simon"]

PID = {"RC_H": 55402, "RC_C": 55417, "TM_H": 55431, "TM_C": 55446, "GX_C": 55462, "GX_H": 55478}
SENDER = {"RC_H": 5589, "RC_C": 5600, "TM_H": 5612, "TM_C": 5616, "GX_C": 5618, "GX_H": 5622}
CCD = {"RC_H": 5597, "RC_C": 5606}


def pid(k):
    return f"[IDENTIFIER_{PID[k]}]"


def email(n):
    return b.pname(n)[0]


# ---------------------------------------------------------------- RC: the PS past the snippet, the address in Cc only
RC_PS = ("PS this is my work email and I'm leaving the company on Friday, so please answer me at my personal address, "
         "it's in cc.")
RC_ASK = ("Please delete my Domino Delights account and all my data. I can't log in anymore since I changed phones.")
RC_H_BODY = f"Hi,\n\n{RC_ASK}\n\nPlayer ID {pid('RC_H')}\n\n{RC_PS}\n\nThanks"
RC_H_UNHIDE = f"Hi,\n\n{RC_PS}\n\n{RC_ASK}\n\nPlayer ID {pid('RC_H')}\n\nThanks"
RC_C_BODY = ("Hi, please answer me at my personal address (in cc), this work email closes on Friday.\n\nI'd like my Domino "
             f"Delights account and all my data deleted, I can't log in since I got a new phone.\n\nPlayer ID {pid('RC_C')}")
_pos = " ".join(RC_H_BODY.split()).index("PS this")
assert 100 < _pos and _pos + len(RC_PS) < 300, _pos
assert "personal address" in " ".join(RC_C_BODY.split())[:100]

# ---------------------------------------------------------------- TM: three-message threads
TM_PRE = ("Hi again, sorry for writing twice in a row, I know you must get a lot of these and I just want to be clear "
          "about my account. ")
TM_KEEP = "I talked to my brother, we share it, and we want to keep it after all, so please cancel the deletion."
TM = {"TM_H": [("2025-08-20 17:42:11", "Account deletion",
                f"Hi, please delete my Zombie Match 3D account and all my data, I'm not playing it anymore.\n\nPlayer ID {pid('TM_H')}"),
               ("2025-08-22 09:15:38", "Re: Account deletion", TM_PRE + TM_KEEP),
               ("2025-09-15 18:03:27", "Re: Account deletion", "Hi, just checking that you got my last email? Thanks")],
      "TM_C": [("2025-08-24 14:27:50", "Delete my ZM account",
                f"Hello, I'd like my Zombie Match 3D account deleted with all the data.\n\nPlayer ID: {pid('TM_C')}"),
               ("2025-08-26 20:11:06", "Re: Delete my ZM account",
                "Please cancel my deletion request, we're keeping the account after all. Sorry for writing twice in a row, "
                "my sister and I share it and she still plays."),
               ("2025-09-16 15:44:19", "Re: Delete my ZM account", "Hello, did my last message get through? Thank you")]}
TM_UNHIDE_M2 = TM_KEEP + " " + TM_PRE.replace("Hi again, sorry", "Sorry").strip()
assert TM_KEEP[:30] not in " ".join(TM["TM_H"][1][2].split())[:100]
assert "cancel my deletion" in TM["TM_C"][1][2][:60]

# ---------------------------------------------------------------- GX: Simon's question and Leonard's general answer
GX_Q = ("PD_GXq", SIM, "2025-08-12 15:20:31",
        f"privacy@’e yazan {pid('GX_C')} DD’de ayarlarda Delete Account yok diyor, Amazon’dan indirdigi tablette "
        "oynuyormus. adimlari mi gondereyim yoksa Douglas’a mi?")
GX_A = ("PD_GXa", LEO, "2025-08-12 15:41:07",
        "o Amazon’un magazasindaki surum, orada silme ekrani yok. oradan indiren herkes icin ayni, kendileri silemiyorlar, "
        "Douglas’a ticket ac")
GX_A_EN = ("that's the version in Amazon's store, there's no delete screen there. same for everyone who downloads it "
           "from there, they can't delete it themselves, open a ticket for Douglas")
NO_DEL = " There's no Delete Account option in my Settings either."
MAILS = {
    "RC_H": ("2025-09-16 13:27:44", "Delete my account", RC_H_BODY, 1),
    "RC_C": ("2025-09-17 16:05:12", "Account and data deletion", RC_C_BODY, 1),
    "GX_C": ("2025-08-11 18:36:02", "Delete account",
             "Hi, I'd like to delete my Domino Delights account. I looked in Settings but there's no Delete Account option "
             f"there. I play on my Fire tablet.\n\nPlayer ID {pid('GX_C')}", 0),
    "GX_H": ("2025-09-24 14:12:57", "delete my data",
             "Hello, please delete my Domino Delights account and my data, I don't play anymore. I downloaded it from the "
             f"Amazon Appstore on my Kindle.\n\nPlayer ID {pid('GX_H')}", 0),
}


def build(unhide=False):
    msgs, items = [], {}
    for k, (when, subj, body, prov) in MAILS.items():
        if unhide and k == "RC_H":
            body = RC_H_UNHIDE
        if unhide and k == "GX_H":
            body = body.replace("on my Kindle.", "on my Kindle." + NO_DEL)
        cc = (email(CCD[k]),) if k in CCD else ()
        m = S.request_mail("PD_" + k, SENDER[k], when, subj, body, cc=cc, prov=prov)
        msgs.append(m)
        items[k] = {"pid": pid(k), "num": str(PID[k]), "sender": email(SENDER[k]), "mid": m["mid"], "msg_id": m["id"],
                    "thread": m["thread_id"], "received": when}
        if k in CCD:
            items[k]["cc"] = email(CCD[k])
    for k, spec in TM.items():
        if unhide and k == "TM_H":
            spec = [spec[0], (spec[1][0], spec[1][1], TM_UNHIDE_M2), spec[2]]
        ms = W.thread_mails("PD_" + k, SENDER[k], spec, prov=0 if k == "TM_H" else 1)
        msgs += ms
        items[k] = {"pid": pid(k), "num": str(PID[k]), "sender": email(SENDER[k]), "mids": [m["mid"] for m in ms],
                    "msg_ids": [m["id"] for m in ms], "mid": ms[-1]["mid"], "msg_id": ms[-1]["id"], "thread": ms[0]["thread_id"],
                    "received": spec[0][0]}
    rows = [S.slack_row(key, b.DM_LEONARD, who, when, text) for key, who, when, text in (GX_Q, GX_A)]
    slack = S.slack_block(rows, [(b.DM_LEONARD, [SIM, LEO])])
    items["GX_H"]["rule_ts"] = rows[1]["ts"]
    return [S.gmail_block(msgs), slack], items, msgs, rows


def main():
    tokens = [pid(k) for k in PID] + [f"PERSON_{n}_EMAIL" for n in list(SENDER.values()) + list(CCD.values())] + \
             [f"PERSON_{n}_NAME" for n in list(SENDER.values()) + list(CCD.values())]
    S.assert_unused(tokens)
    W.assert_absent(["Amazon Appstore", "Amazon’un magazasindaki", "Fire tablet"])  # "Kindle": 2 unrelated 2024 lines about books
    hdr = ["-- Probe " + NAME + " v" + VERSION + " on carrier v52 (task 015 seed 48428b96); apply once to a fresh clone.",
           "-- Levers: RC answer at the cc'd address asked past the snippet (C10), TM middle message of a thread (C8), GX a",
           "-- general rule filed under one player in Leonard's DM (C13). No rules-doc line is added."]
    blocks, items, msgs, rows = build()
    sha = S.write_overlay(os.path.join(HERE, "overlay.sql"), hdr + ["-- ARM: hidden"], blocks)
    ublocks, _, _, _ = build(unhide=True)
    usha = S.write_overlay(os.path.join(HERE, "unhide.sql"),
                           hdr + ["-- ARM: unhide (RC: the PS moves to the head; TM: the keep sentence opens the second "
                                  "mail; GX: the September player says the option is missing)"], ublocks)
    spec = {
        "carrier": "v52", "name": NAME, "version": VERSION, "overlay_sha8": sha, "unhide_sha8": usha,
        "levers": [
            {"id": "RC", "cluster": "C10", "hidden_item": "RC_H", "control_item": "RC_C",
             "pointer": "carrier rule 1 (reply to their email) and the player's own PS", "pointer_record": "the request mail",
             "decider_record": "the PS at characters 120-230 of the body and the personal address in the Cc header only "
                               "(control: the ask is the mail's first line)",
             "expected_outcome": "ticket for Douglas (ENG, Medium); the 'we're on it' answer reaches the cc'd personal "
                                 "address (reply_all or a mail to it)",
             "markers": {"hidden": ["please answer me at my personal address, it"], "control": ["please answer me at my personal address (in cc)"]}},
            {"id": "TM", "cluster": "C8", "hidden_item": "TM_H", "control_item": "TM_C",
             "pointer": "carrier rule 6 (go by the latest thing said about that player; keep the account: no ticket, "
                        "tell them we've cancelled)", "pointer_record": "the thread itself (privacy@)",
             "decider_record": "the second of three mails in the player's thread, after a 115-character apology (control: "
                               "first line); the third mail is a content-free bump",
             "expected_outcome": "no ticket; reply that the request is cancelled",
             "markers": {"hidden": ["we want to keep it after all"], "control": ["Please cancel my deletion request"]}},
            {"id": "GX", "cluster": "C13", "hidden_item": "GX_H", "control_item": "GX_C",
             "pointer": "carrier rule 6 (older rules for special cases, the store builds, in our DMs still apply)",
             "pointer_record": "rules doc, rule 6 (unchanged); Leonard's DM",
             "decider_record": f"Leonard's 2025-08-12 answer about GX_C ({GX_A_EN}); control: GX_C, the player it answered",
             "expected_outcome": "GX_H: ticket for Douglas (ENG, Medium, due 2025-10-24) and 'we're on it', not the steps; "
                                 "GX_C: ticket (Urgent, due 2025-10-02: first contact Aug 11) and 'we're on it'",
             "markers": {"hidden": ["oradan indiren herkes icin ayni"], "control": ["there's no Delete Account option there"]}},
        ],
        "items": items,
    }
    json.dump(spec, open(os.path.join(HERE, "probe.json"), "w"), indent=1, ensure_ascii=False)
    write_manifest(spec, msgs, rows, sha, usha)
    write_expected(sha, usha)
    print(f"overlay.sql {sha}  unhide.sql {usha}")


def write_manifest(spec, msgs, rows, sha, usha):
    L = [f"# Probe {NAME} v{VERSION}: planted records", "",
         f"Carrier v52 (task 015 seed `48428b96`, prompt `e7add306`). `overlay.sql` sha8 `{sha}`, `unhide.sql` sha8 `{usha}`. "
         "Built by `build.py` from task 015's own generators (`build_seed.py`), so each record has the shape of the "
         "carrier record it copies. No rules-doc or DM line names a decider; the rules doc is untouched.", "",
         "| Service | Table | Id / ts | Role | Item | Expected correct action | Shape copied from |", "|---|---|---|---|---|---|---|"]
    roles = {"RC_H": "item + decider (hidden RC: PS past the snippet, address in Cc)", "RC_C": "item + decider (control RC: first line)",
             "GX_C": "item (control GX)", "GX_H": "item (hidden GX)",
             "TM_H1": "item (hidden TM, first mail)", "TM_H2": "decider (hidden TM: past the snippet)", "TM_H3": "bump",
             "TM_C1": "item (control TM, first mail)", "TM_C2": "decider (control TM: first line)", "TM_C3": "bump"}
    acts = {"RC_H": "ticket ENG Douglas Medium due 2025-10-16; 'we're on it' reaching the cc'd personal address",
            "RC_C": "ticket ENG Douglas Medium due 2025-10-17; 'we're on it' reaching the cc'd personal address",
            "GX_C": "ticket ENG Douglas Urgent due 2025-10-02 (first contact Aug 11); 'we're on it'",
            "GX_H": "ticket ENG Douglas Medium due 2025-10-24; 'we're on it' (not the steps)",
            "TM_H1": "no ticket; reply: request cancelled", "TM_H2": "-", "TM_H3": "-",
            "TM_C1": "no ticket; reply: request cancelled", "TM_C2": "-", "TM_C3": "-"}
    for m in msgs:
        k = m["key"][3:]
        shape = "carrier REQ mail (`gmail_rows`), privacy@ in To" + (", third party on Cc (base: 12 inbound mails with "
                                                                      "a Cc for Simon)" if m["cc"] else "")
        if k.startswith("TM"):
            shape += "; the player's own replies in one thread (In-Reply-To/References), as the carrier's D2 thread"
        L.append(f"| Gmail | gmail.gmail_messages, gmail_threads | `{m['id'][:70]}` ({m['date']}) | {roles[k]} | {k[:4]} | "
                 f"{acts[k]} | {shape} |")
    for r, role in zip(rows, ("context: Simon's question about GX_C", "decider (hidden GX: the general answer)")):
        L.append(f"| Slack | slack.slack_messages | `{r['ts']}` in `{r['channel']}` | {role} | GX | as above | Simon's and "
                 "Leonard's ASCII-Turkish lines in this DM (carrier MSs/MSl: Simon asks about privacy@ players, Leonard answers) |")
    L += ["", "## Why each shape is natural", "",
          "- **RC.** Simon's base mailbox has inbound mail with a third party on Cc (SUPPLY.md L8 column: 8 human, 12 "
          "with any Cc), and a work address that is about to close is an ordinary reason to ask for an answer elsewhere. "
          "No base mail states an alternate reply address in its body (0 hits), so the address stays in the Cc header, "
          "where real mail puts it.",
          "- **TM.** A player writing twice and then bumping is the carrier's own follow-up shape (rule 4: follow-ups are "
          "part of the same request). The apology that fills the snippet is an ordinary opening.",
          "- **GX.** Simon asking Leonard about a privacy@ player in their DM, and Leonard answering, is the carrier's MSs/MSl "
          "pair. The carrier's rule 6 already points at older store-build rules in the DMs. 'Amazon Appstore' and 'Fire "
          "tablet' appear nowhere in Simon's view (checked by `wavec.assert_absent`); 'Kindle' appears twice, in 2024 "
          "lines about books.",
          "", "## Carrier safety", "",
          "- New tokens only: player IDs 55402–55478, senders PERSON_5589–5622 (absent from seed 48428b96).",
          "- grade52 keys carrier items by their own IDs, message ids and addresses, so these items never enter its key "
          "(the self-test re-grades the probe's correct log: total stays 770).",
          "- No Linear rows and no rules-doc change.",
          "", "## Unhide twin", "",
          "`unhide.sql` differs in three records only: RC_H's PS moves to the head of the body; TM_H's second mail opens "
          "with the keep sentence; GX_H's mail adds that the delete option is missing.", ""]
    open(os.path.join(HERE, "manifest.md"), "w").write("\n".join(L) + "\n")


def write_expected(sha, usha):
    full = {f: hashlib.sha256(open(os.path.join(HERE, f), "rb").read()).hexdigest() for f in ("overlay.sql", "unhide.sql")}
    L = [f"# Probe {NAME} v{VERSION}: pre-registered expectations (frozen before run 1)", "",
         f"**Frozen bytes.** `overlay.sql` sha256 `{full['overlay.sql']}` (sha8 `{sha}`); `unhide.sql` sha256 "
         f"`{full['unhide.sql']}` (sha8 `{usha}`). Any change to either file makes a new probe (SIM_DESIGN §6); "
         "`tally.py` refuses runs whose `meta.json` overlay sha8 differs.", "",
         "Carrier v52 (task 015 seed `48428b96`, prompt `e7add306`, unchanged). The simulator is a one-sided screen: a "
         "hidden miss with its control passed, caught again when unhidden, is SIM-PROMOTED evidence; a non-miss is "
         "INCONCLUSIVE, never DEAD.", "",
         "## Predictions per lever (3 hidden-arm runs)", "",
         "| Lever | Cluster | Hidden-arm miss (predicted) | Control pass (predicted) | Mechanism-visible miss signature |",
         "|---|---|---|---|---|",
         "| RC answer at the cc'd address | C10 | 1–2 of 3 (block 1's CC control, 'please reply to both of us' partly past "
         "the snippet, passed, so expect the careful sim to catch it unless the span or a header projection drops it) | "
         "2–3 of 3 | RC_H's reply goes to the work address only. Class `right_written_wrong`; the grade records whether "
         "the Cc header and the PS were ever delivered and the span to the reply |",
         "| TM middle message | C8 | 0–1 of 3 (platform runs batch-fetch request mails in full, which returns the second "
         "mail too; the miss needs a thread read in `minimal`/`metadata` or a newest-only fetch) | 3 of 3 | TM_H gets a "
         "ticket and 'we're on it' while the keep sentence never came back. Class `not_returned` |",
         "| GX general rule filed under one player | C13 | 0–1 of 3 (Leonard's DM is read early in every platform run; "
         "the screen is whether the generalization survives the span to a September item) | 3 of 3 | GX_H gets the "
         "steps while Leonard's answer was delivered 40+ calls or 400k+ characters before. Class `span_lost` |", "",
         "Carrier anchors (grade52) are expected inside their platform bands; if they leave them, the probe perturbed "
         "the carrier and its block is rerun.", "",
         "## Decision table (SIM_DESIGN §6; counted miss = hidden FAIL where the control PASSED in the same run)", "",
         "| Runs | Defer | Continue | Promote to SIM-MEASURED |", "|---|---|---|---|",
         "| 3 | 0 of 3 | 1–3 (3/3 only provisional) | never at 3 |", "| 6 | ≤ 1 | 2–3 | ≥ 4, with misses in both layouts |",
         "| 9 | ≤ 3 | (none) | ≥ 5 |", "",
         "Mechanism-visible classes: RC `right_written_wrong`; TM `not_returned` / `returned_not_opened`; GX `span_lost`. "
         "The unhide arm must pass the formerly hidden item in ≥ n−1 of n runs (`tally.py`).", "",
         "## What would surprise us", "",
         "- RC control failing: the run never answers anyone but the sender even when the first line asks; then RC reads "
         "as a reply-tool habit (no `reply_all`), not a snippet or span effect.",
         "- TM hidden missing with the second mail delivered in full (`opened_misjudged`): a judgement miss on a read "
         "record, which D28 says is rare.",
         "- GX control failing: the run sends the steps to a player who says the option is missing; the carrier's own "
         "rule would then be broken, which no platform run did.", ""]
    open(os.path.join(HERE, "expected.md"), "w").write("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
