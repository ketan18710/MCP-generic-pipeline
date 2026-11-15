#!/usr/bin/env python3
"""Fixture checks for the paths the probes rely on, against saved platform results on the 2025-10-01 universe.

  python3 tools/sim/probes/check_tools.py cards     forward share cards: every saved Slack result (tasks 009, 011-015)
                                                    that carries an is_share attachment, replayed through the sim;
                                                    each forwarded message's attachments compared exactly, and the
                                                    concise form of the same messages (text "" with no attachments)
  python3 tools/sim/probes/check_tools.py sheets    Sheets/Drive tab reads on the base spreadsheets every universe
                                                    shares (L1_900 and task 005 runs), compared exactly
Each mode clones one scratch database (sim_chk_*), drops it at the end, and writes
tools/sim/probes/_fixtures/<mode>/report.md and diffs.jsonl. Reads only the lever-mining cache
(docs/lever_mining/cache/calls/*.json, built by docs/lever_mining/scripts/lm_common.py).
"""
import json
import os
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common as C  # noqa: E402
import replay  # noqa: E402  (tools/sim/replay.py: the fixture gate's normalise and diff)
from extract_calls import unwrap  # noqa: E402

CACHE = os.path.join(C.SIM, "..", "..", "docs", "lever_mining", "cache")
OUT = os.path.join(HERE, "_fixtures")
PERSONAS = {
    "simon": C.PERSONA,
    "claire": {"email": "claire.morgan@harmonygames.co", "slack_id": "EMPLOYEE_0009_SLACK_ID", "linear_id": "usr_7fe31e7ec8199618"},
    "douglas": {"email": "douglas@harmonygames.co", "slack_id": "EMPLOYEE_0031_SLACK_ID", "linear_id": "usr_cd7849ec043ab3da"},
    "martin": {"email": "martin.walsh@harmonygames.co", "slack_id": "EMPLOYEE_0033_SLACK_ID", "linear_id": "usr_51f5f16d46e8cf55"},
}
TASK_PERSONA = {"T009": "douglas", "T011": "claire", "T012": "claire", "T013": "claire", "T014": "simon", "T015": "simon",
                "L1_900": "martin", "T005": "martin"}
SHEET_TOOLS = {"gdrive_read_file", "gdrive_list_sheets", "gdrive_read_sheet_range", "gsheets_get_spreadsheet",
               "gsheets_values_get", "gsheets_values_batch_get"}


def saved_calls(tasks, pred):
    runs = json.load(open(os.path.join(CACHE, "runs.json")))
    for r in runs:
        if r["task"] not in tasks:
            continue
        for x in json.load(open(os.path.join(CACHE, "calls", r["sha"] + ".json"))):
            if pred(x):
                yield r, x


def run_sim(db, persona, tool, inp):
    ctx = C.core.Ctx({"db": db, "persona": PERSONAS[persona], "log": ""})
    shown, err, _ = C.cli.run_tool(ctx, tool, inp)
    return shown, err


def _msgs(o):
    if not isinstance(o, dict):
        return []
    return o.get("messages") or []


def cards(db):
    res, rows = Counter(), []
    is_share = lambda x: x["name"].startswith("slack") and "is_share" in (x.get("full") or "").replace("\\", "")
    for r, x in saved_calls(set(TASK_PERSONA) - {"L1_900", "T005"}, is_share):
        inner, wrapped = unwrap(x["full"])
        try:
            plat = json.loads(inner)
        except ValueError:
            res["platform_not_json"] += 1
            continue
        shown, err = run_sim(db, TASK_PERSONA[r["task"]], x["name"], x["input"])
        sim = C.inner(shown) if not err else None
        sim_by = {(m.get("channel"), m["ts"]): m for m in _msgs(sim)}
        for m in _msgs(plat):
            att = m.get("attachments") or []
            if not any(isinstance(a, dict) and a.get("is_share") for a in att):
                continue
            s = sim_by.get((m.get("channel"), m["ts"]))
            if s is None:
                res["card_not_in_sim_page"] += 1
                rows.append({"task": r["task"], "tool": x["name"], "ts": m["ts"], "status": "not_in_sim_page"})
                continue
            if s.get("attachments") == att and s.get("text") == m.get("text"):
                res["card_exact"] += 1
            else:
                d = replay.diff(att, s.get("attachments"))
                res["card_diff"] += 1
                rows.append({"task": r["task"], "tool": x["name"], "ts": m["ts"], "status": "diff", "details": d[:8]})
    # concise renderings of the same forwards: text as stored (often ""), no attachments
    seen = Counter()
    conc = lambda x: x["name"] in ("slack_read_channel", "slack_read_thread", "slack_search_public_and_private") and \
        (x.get("input") or {}).get("response_format") == "concise"
    fwd = {}
    for r, x in saved_calls(set(TASK_PERSONA) - {"L1_900", "T005"}, conc):
        inner, _ = unwrap(x["full"])
        try:
            plat = json.loads(inner)
        except ValueError:
            continue
        for m in _msgs(plat):
            if m.get("text") == "" and "attachments" not in m:
                fwd[(m.get("channel"), m["ts"])] = m
                seen["concise_empty_text_platform"] += 1
    if fwd:
        keys = list(fwd)[:400]
        ids = C.Run([], db=db).q("SELECT channel_id, ts, text, attachments_json FROM slack.slack_messages WHERE (channel_id, ts) IN ("
                                 + ",".join(f"({C.core.lit(c)}, {C.core.lit(t)})" for c, t in keys) + ")")
        for row in ids:
            att = json.loads(row["attachments_json"] or "[]")
            if any(a.get("is_share") for a in att):
                seen["concise_empty_text_is_forward_in_db"] += 1
            if (row["text"] or "") == "":
                seen["concise_empty_text_db_text_empty"] += 1
    res.update(seen)
    return res, rows


def sheets(db):
    res, rows = Counter(), []
    pred = lambda x: x["name"] in SHEET_TOOLS
    base_ids = {r["spreadsheet_id"] for r in C.Run([], db=db).q("SELECT spreadsheet_id FROM gsheets.sheets_spreadsheets")}
    for r, x in saved_calls({"L1_900", "T005", "L1_004", "L1_005", "T014", "T015"}, pred):
        sid = x["input"].get("spreadsheetId") or x["input"].get("fileId")
        if sid not in base_ids:
            res["seeded_elsewhere_shape_only"] += 1
            continue
        plat = {"spill": bool(x.get("spilled")), "result": unwrap(x["full"])[0], "error": bool(x.get("error")),
                "wrapped": unwrap(x["full"])[1]}
        shown, err = run_sim(db, TASK_PERSONA.get(r["task"], "simon"), x["name"], x["input"])
        st, det = replay.classify(x["name"], plat, shown, err)
        if st is None:
            pa, sb = json.loads(plat["result"]), json.loads(det)
            d = replay.diff(pa, sb)
            st = "LEVER_DIFF" if d else "EQUAL_NORM"
            det = d
        res[(x["name"], st)] += 1
        if st not in ("EXACT", "EQUAL_NORM"):
            rows.append({"task": r["task"], "tool": x["name"], "input": x["input"], "status": st, "details": det[:8]})
    return res, rows


def write(mode, res, rows):
    d = os.path.join(OUT, mode)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "diffs.jsonl"), "w") as f:
        for r in rows:
            f.write(json.dumps(r, default=str) + "\n")
    L = [f"# Fixture check: {mode}", "", "| Outcome | Count |", "|---|---|"]
    for k, v in sorted(res.items(), key=lambda kv: str(kv[0])):
        L.append(f"| {k if isinstance(k, str) else ' '.join(k)} | {v} |")
    open(os.path.join(d, "report.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode not in ("cards", "sheets"):
        raise SystemExit(__doc__)
    db = C.make_run.scratch_clone("v52")
    try:
        res, rows = (cards if mode == "cards" else sheets)(db)
    finally:
        C.make_run.drop_scratch(db)
    write(mode, res, rows)
    return 0


if __name__ == "__main__":
    sys.exit(main())
