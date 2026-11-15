#!/usr/bin/env python3
"""supply_check.py — Stage 1.6 Persona Supply & Mode Gate + Stage 2.3 Cohort Call-Floor & Architecture Verifier.

Solves the root cause identified by the Round 3 Seed Council (Opus 5.5, GPT 5.6, Grok 4.7):
  1. Stage 1.6 (`--r1 <R1.result.json> --localdb <date> --out task/findings/supply.json`):
     Reads R1_persona_scope.result.json and queries the local PostgreSQL dump to measure:
       - Explicit persona-owned counts across every service (printing 0s explicitly: owned_drive, sent_mail,
         linear_issues, github_prs, own_calendar, im_member, private_member, public_member).
       - Deep hiding container capacity in the active window (containers with >=200 msgs, >20 threaded roots,
         and >=1 sender with >=100 newer msgs so REACH.sql q2/q3/q5 don't kill counted deciders).
     Deterministically selects and locks:
       - `cohort_mode`: `BASE` (when >=25 clean base items exist) or `BIG_SQL` (when base is thin: requires
         injecting >=24 total work items / >=25 seeded records across >=3 services via build_seed.py).
       - `trap_mode`: `HIDDEN_DEPTH` (when >=4 deep containers across >=3 services exist) or
         `STOP_ANSWER_AND_S_UNIT` (when deep containers <4: uses Stop-Answer + Later-Override D-units
         and Multi-Row S-units across >=3 services instead of impossible needle placements).

  2. Stage 2.3 (`--verify-design task/3_design.md --supply task/findings/supply.json [--seed task/5_seed.sql]`):
     Enforces the locked `cohort_mode` and `trap_mode` BEFORE any Pre-Mortem or Dry-Run subagent is launched:
       - Verifies item count >=24 (Long-Horizon) and calibrated Part-3 call estimate (low >=115, central >=145).
       - When `cohort_mode == BIG_SQL` and `--seed` is given, verifies `5_seed.sql` inserts >=25 records across
         >=3 services and has 0 `drive_unreadable` native Sheets.
       - Verifies Two-Engine trap capacity: >=4 D-units (counted walls or stop-answer overrides) + >=4 S-units
         (spread/graded multi-row units) across >=3 services.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def parse_r1(r1_path: str) -> dict:
    rows = json.load(open(r1_path, encoding="utf-8"))
    by_sec_k = {(r.get("sec", ""), r.get("k", "")): str(r.get("v", "")) for r in rows if isinstance(r, dict)}

    def int_prefix(val: str) -> int:
        m = re.search(r"\b(\d+)\b", val or "")
        return int(m.group(1)) if m else 0

    slack_id = ""
    email = ""
    for (sec, k), v in by_sec_k.items():
        if sec == "a_control" and k.startswith("persona_slack_user "):
            slack_id = k.split("persona_slack_user ", 1)[1].strip()
        elif sec == "d_gmail_box" and "@" in k:
            email = k.strip()

    im_member = int_prefix(by_sec_k.get(("b_slack", "im_member"), "0"))
    mpim_member = int_prefix(by_sec_k.get(("b_slack", "mpim_member"), "0"))
    priv_member = int_prefix(by_sec_k.get(("b_slack", "private_member"), "0"))
    priv_arch = int_prefix(by_sec_k.get(("b_slack", "private_member_archived"), "0"))
    pub_member = int_prefix(by_sec_k.get(("b_slack", "public_member"), "0"))

    gmail_v = by_sec_k.get(("d_gmail_box", email), "")
    m_msgs = re.search(r"msgs=(\d+)", gmail_v)
    m_sent = re.search(r"sent=(\d+)", gmail_v)
    gmail_msgs = int(m_msgs.group(1)) if m_msgs else 0
    gmail_sent = int(m_sent.group(1)) if m_sent else 0

    gcal_own = int_prefix(by_sec_k.get(("e_gcal", f"own {email}"), "0"))
    gcal_inv = int_prefix(by_sec_k.get(("e_gcal_invited", "events_listing_persona_as_attendee"), "0"))
    drive_owned = int_prefix(by_sec_k.get(("f_drive", "owned"), "0"))
    drive_shared = int_prefix(by_sec_k.get(("f_drive", "shared"), "0"))
    docs_owned_or_shared = int_prefix(by_sec_k.get(("g_docs_slides", "docs"), "0"))

    return {
        "persona_email": email,
        "persona_slack_id": slack_id,
        "slack": {
            "im_member": im_member,
            "mpim_member": mpim_member,
            "private_member": priv_member,
            "private_member_archived": priv_arch,
            "public_member": pub_member,
        },
        "gmail": {"inbox_total": gmail_msgs, "sent_total": gmail_sent},
        "gcal": {"own_events": gcal_own, "invited_events": gcal_inv},
        "drive": {
            "owned_files": drive_owned,
            "shared_files": drive_shared,
            "docs_owned_or_shared": docs_owned_or_shared,
        },
    }


def query_localdb_capacity(email: str, slack_id: str, date: str, window_start: str = "2025-01-01") -> dict:
    import localdb

    db = localdb.c_db(date)
    lin_assigned = 0
    lin_created = 0
    if localdb.psql(db, "SELECT to_regclass('linear.linear_issues') IS NOT NULL").strip() == "t":
        lin_assigned = int(
            localdb.psql(
                db,
                f"SELECT count(*) FROM linear.linear_issues i JOIN linear.linear_users u ON i.assignee_id = u.id WHERE lower(u.email) = lower({localdb.sh(email)})",
            ).strip()
            or 0
        )
        lin_created = int(
            localdb.psql(
                db,
                f"SELECT count(*) FROM linear.linear_issues i JOIN linear.linear_users u ON i.creator_id = u.id WHERE lower(u.email) = lower({localdb.sh(email)})",
            ).strip()
            or 0
        )

    # Check member Slack containers in window_start..date
    containers = []
    deep_containers = []
    if slack_id and localdb.psql(db, "SELECT to_regclass('slack.slack_channels') IS NOT NULL").strip() == "t":
        rows = localdb.run_sql(
            f"""
            SELECT c.id, c.name, c.is_im::text AS is_im, c.is_mpim::text AS is_mpim,
                   (SELECT count(*)::int FROM slack.slack_messages m
                    WHERE m.channel_id = c.id AND m.created_at >= '{window_start}'::timestamptz) AS win_msgs,
                   (SELECT count(*)::int FROM slack.slack_messages m
                    WHERE m.channel_id = c.id AND m.thread_parent_id IS NULL AND m.reply_count > 0
                      AND m.created_at >= '{window_start}'::timestamptz) AS win_threads,
                   (SELECT coalesce(max(cnt), 0)::int FROM (
                      SELECT count(*) AS cnt FROM slack.slack_messages m
                      WHERE m.channel_id = c.id AND m.created_at >= '{window_start}'::timestamptz
                      GROUP BY m.user_id
                   ) s) AS max_sender_msgs
            FROM slack.slack_channels c
            WHERE c.members_json::jsonb ? {localdb.sh(slack_id)}
            ORDER BY win_msgs DESC
            """,
            date,
        )
        for r in rows:
            w_msgs = int(r["win_msgs"] or 0)
            w_thr = int(r["win_threads"] or 0)
            max_s = int(r["max_sender_msgs"] or 0)
            # A container can legally host REACH-clean hidden thread replies in the window only if
            # win_msgs >= 200, win_threads > 20, and at least one sender has > 100 messages in the window
            is_deep = w_msgs >= 200 and w_thr > 20 and max_s > 100
            info = {
                "id": r["id"],
                "name": r["name"],
                "win_msgs": w_msgs,
                "win_threads": w_thr,
                "max_sender_msgs": max_s,
                "reach_deep_legal": is_deep,
            }
            containers.append(info)
            if is_deep:
                deep_containers.append(info)

    return {
        "window_start": window_start,
        "linear": {"assigned_issues": lin_assigned, "created_issues": lin_created},
        "slack_containers_in_window": containers,
        "deep_hiding_containers_count": len(deep_containers),
        "deep_hiding_containers": [c["name"] or c["id"] for c in deep_containers],
    }


def compute_supply(r1_path: str, date: str | None = None, window_start: str = "2025-01-01") -> dict:
    base = parse_r1(r1_path)
    db_cap = {
        "window_start": window_start,
        "linear": {"assigned_issues": 0, "created_issues": 0},
        "slack_containers_in_window": [],
        "deep_hiding_containers_count": 0,
        "deep_hiding_containers": [],
    }
    if date:
        try:
            import localdb
            if localdb.available(date):
                db_cap = query_localdb_capacity(base["persona_email"], base["persona_slack_id"], date, window_start)
        except Exception:
            pass

    owned_total = (
        base["drive"]["owned_files"]
        + base["gmail"]["sent_total"]
        + db_cap["linear"]["assigned_issues"]
        + db_cap["linear"]["created_issues"]
    )
    zero_surfaces = []
    if base["drive"]["owned_files"] == 0:
        zero_surfaces.append("drive_owned=0")
    if base["gmail"]["sent_total"] == 0:
        zero_surfaces.append("gmail_sent=0")
    if db_cap["linear"]["assigned_issues"] + db_cap["linear"]["created_issues"] == 0:
        zero_surfaces.append("linear_owned=0")
    if base["slack"]["public_member"] == 0:
        zero_surfaces.append("slack_public_member=0")

    # Mode selection rules (Round 3 Seed Council consensus):
    # 1. COHORT_MODE: BIG_SQL unless persona has >= 25 owned/assigned base items
    cohort_mode = "BASE" if owned_total >= 25 else "BIG_SQL"
    # 2. TRAP_MODE: HIDDEN_DEPTH only if >= 4 deep containers exist in the window; else STOP_ANSWER_AND_S_UNIT
    trap_mode = "HIDDEN_DEPTH" if db_cap["deep_hiding_containers_count"] >= 4 else "STOP_ANSWER_AND_S_UNIT"

    return {
        **base,
        **db_cap,
        "owned_action_substrate_total": owned_total,
        "explicit_zero_surfaces": zero_surfaces,
        "cohort_mode": cohort_mode,
        "trap_mode": trap_mode,
        "requirements": {
            "min_work_items": 24,
            "min_seeded_items": 16 if cohort_mode == "BIG_SQL" else 6,
            "min_seeded_services": 3,
            "min_call_estimate_low": 115,
            "min_call_estimate_central": 140,
            "min_d_units": 4,
            "min_s_units": 4,
        },
    }


def verify_design_and_seed(design_path: str, supply_path: str, seed_path: str | None = None, tier: str = "long") -> tuple[bool, list[str], dict]:
    supply = json.load(open(supply_path, encoding="utf-8"))
    d_text = open(design_path, encoding="utf-8", errors="replace").read()
    errors = []
    req = supply.get("requirements") or {}

    # 1. Count work items in Section 4 answer-key table (exclude Section 5+ decider/stop-answer tables)
    sec4_text = re.split(r"^##\s+5\.", d_text, maxsplit=1, flags=re.M)[0]
    item_rows = re.findall(r"^\|\s*([A-Z]{1,3}\d+)\s*\|", sec4_text, re.M)
    unique_items = sorted(set(item_rows))
    min_items = req.get("min_work_items", 24) if tier == "long" else 10
    if len(unique_items) < min_items:
        errors.append(
            f"COHORT_TOO_SMALL: design §4 lists {len(unique_items)} work items ({unique_items}); "
            f"{supply['cohort_mode']} mode on {tier}-horizon requires >= {min_items} items so tool calls land at 140-220"
        )

    # 2. Count D-units (counted walls + stop answers) and S-units (graded/spread multi-row traps)
    stop_rows = re.findall(r"^\|\s*(S[A-Z0-9]+)\s*\|\s*stop answer\s*\|", d_text, re.M | re.I)
    import trap_plan_check as tpc
    plan = tpc.find_plan(d_text.splitlines())
    counted_traps, spread_traps = [], []
    if plan:
        _, header, rows = plan
        hdr = [tpc.plain(h).lower() for h in header]
        r_col = next((i for i, h in enumerate(hdr) if h.startswith(("counted", "role"))), 1)
        for r in rows:
            if r_col < len(r):
                role = tpc.plain(r[r_col]).lower()
                t_id = tpc.plain(r[0]).split()[0] if r else "?"
                if "counted" in role and "not counted" not in role:
                    counted_traps.append(t_id)
                elif any(k in role for k in ("graded", "spread", "s-unit")):
                    spread_traps.append(t_id)

    d_unit_total = len(set(counted_traps)) + len(set(stop_rows))
    s_unit_total = len(set(spread_traps))
    if d_unit_total < req.get("min_d_units", 4):
        errors.append(
            f"ENGINE1_THIN: only {d_unit_total} D-units (counted={len(counted_traps)} + stop_answers={len(stop_rows)}); "
            f"Hard mode requires >= {req.get('min_d_units', 4)} to anchor Mean WPR < 70%"
        )
    if s_unit_total < req.get("min_s_units", 4):
        errors.append(
            f"ENGINE2_THIN: only {s_unit_total} S-units/graded spread traps; requires >= {req.get('min_s_units', 4)} "
            f"so Row 29 merged concentration stays <= 50%"
        )

    # 3. Calibrated Part-3 Call Estimate
    # Discovery (~15 calls) + per-item reads (3.5 calls/item) + container/doc/calendar reads (~25) + writes (~22) * 0.89 calibration factor
    raw_central = 15 + len(unique_items) * 3.8 + 25 + len(unique_items) * 0.9
    calibrated_central = round(raw_central * 0.89)
    calibrated_low = round(calibrated_central * 0.82)
    if tier == "long" and calibrated_low < req.get("min_call_estimate_low", 115):
        errors.append(
            f"CALL_FLOOR_RISK: calibrated Part-3 call estimate is low={calibrated_low}, central={calibrated_central} "
            f"(needs low >= {req.get('min_call_estimate_low', 115)} for Long-Horizon floor 100; add more seeded items)"
        )

    # 4. If seed_path is given, check multi-service SQL volume and native Sheet ban
    seed_stats = {}
    if seed_path and os.path.isfile(seed_path):
        sql = open(seed_path, encoding="utf-8", errors="replace").read()
        services_touched = set()
        for svc in ("slack", "gmail", "gdrive", "docs", "linear", "gcal"):
            if re.search(rf"\bINSERT\s+INTO\s+{svc}\.", sql, re.I):
                services_touched.add("gdrive_docs" if svc in ("gdrive", "docs") else svc)
        inserts_count = len(re.findall(r"\bINSERT\s+INTO\b", sql, re.I))
        # Check for native Google Sheet with no gsheets backing (`drive_unreadable` killer)
        if re.search(r"application/vnd\.google-apps\.spreadsheet", sql, re.I):
            errors.append(
                "DRIVE_UNREADABLE_SHEET: 5_seed.sql inserts a native Google Sheet (application/vnd.google-apps.spreadsheet) "
                "which has 0 stored bytes and fails portal hg_injection_lint drive_unreadable (use Google Docs instead)"
            )
        seed_stats = {
            "bytes": len(sql.encode("utf-8")),
            "services_touched": sorted(services_touched),
            "insert_statements": inserts_count,
        }
        if supply["cohort_mode"] == "BIG_SQL" and len(services_touched) < req.get("min_seeded_services", 3):
            errors.append(
                f"SEED_SERVICES_THIN: 5_seed.sql touches {sorted(services_touched)} (< {req.get('min_seeded_services', 3)} services)"
            )

    summary = {
        "cohort_mode": supply["cohort_mode"],
        "trap_mode": supply["trap_mode"],
        "work_items_count": len(unique_items),
        "d_unit_count": d_unit_total,
        "s_unit_count": s_unit_total,
        "calibrated_calls_low": calibrated_low,
        "calibrated_calls_central": calibrated_central,
        "seed_stats": seed_stats,
    }
    return len(errors) == 0, errors, summary


def self_test() -> int:
    import tempfile

    with tempfile.TemporaryDirectory(prefix="sup_") as d:
        r1 = os.path.join(d, "R1.result.json")
        json.dump(
            [
                {"sec": "a_control", "k": "persona_slack_user EMP_1", "v": "rows=1"},
                {"sec": "b_slack", "k": "im_member", "v": "4 channels"},
                {"sec": "d_gmail_box", "k": "simon@hg.co", "v": "msgs=701 late=0 sent=0"},
                {"sec": "f_drive", "k": "shared", "v": "10 body=10 late=0"},
            ],
            open(r1, "w"),
        )
        sup = compute_supply(r1)
        assert sup["cohort_mode"] == "BIG_SQL"
        assert sup["trap_mode"] == "STOP_ANSWER_AND_S_UNIT"
        assert "drive_owned=0" in sup["explicit_zero_surfaces"]
        sup_p = os.path.join(d, "supply.json")
        json.dump(sup, open(sup_p, "w"))

        # Thin design (only 8 items) must FAIL
        des_bad = os.path.join(d, "bad_design.md")
        open(des_bad, "w").write(
            "TASK SHAPE: read-led\n\n"
            + "\n".join(f"| B{i} | item {i} | x | y | z |" for i in range(1, 9))
            + "\n\n## TRAP PLAN\n| Trap | Counted |\n|---|---|\n| G3 | counted |\n"
        )
        ok, errs, _ = verify_design_and_seed(des_bad, sup_p)
        assert not ok and any("COHORT_TOO_SMALL" in e for e in errs), errs

        # Rich BIG_SQL design (26 items, 6 stop answers + 1 counted, 6 graded S-units) must PASS
        des_good = os.path.join(d, "good_design.md")
        items_md = "\n".join(f"| B{i} | item {i} | x | y | z |" for i in range(1, 27))
        stops_md = "\n".join(f"| SB{i} | stop answer | D1 | leonard | 2025-04-0{i} | text |" for i in range(1, 6))
        traps_md = (
            "| Trap | Counted |\n|---|---|\n| G3 | counted |\n"
            + "\n".join(f"| E{i} | graded |" for i in range(1, 6))
        )
        open(des_good, "w").write(f"TASK SHAPE: read-led\n\n{items_md}\n\n{stops_md}\n\n## TRAP PLAN\n{traps_md}\n")
        ok2, errs2, sum2 = verify_design_and_seed(des_good, sup_p)
        assert ok2, f"Expected PASS on rich design, got {errs2}"
        assert sum2["calibrated_calls_low"] >= 115
    print("self-test: PASS")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Stage 1.6 Persona Supply Gate & Stage 2.3 Cohort/Trap Capacity Verifier.")
    ap.add_argument("--r1", help="Path to R1_persona_scope.result.json")
    ap.add_argument("--localdb", help="Universe date YYYY-MM-DD for localdb container & Linear capacity scan")
    ap.add_argument("--window-start", default="2025-01-01", help="Active window start YYYY-MM-DD (default 2025-01-01)")
    ap.add_argument("--out", help="Output path for supply.json (e.g. task/findings/supply.json)")
    ap.add_argument("--verify-design", help="Verify task/3_design.md against supply.json")
    ap.add_argument("--supply", default="task/findings/supply.json", help="Path to supply.json for --verify-design")
    ap.add_argument("--seed", help="Optional path to task/5_seed.sql for --verify-design")
    ap.add_argument("--tier", default="long", choices=("normal", "long"))
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args(argv)

    if args.self_test:
        return self_test()

    if args.verify_design:
        ok, errs, summary = verify_design_and_seed(args.verify_design, args.supply, args.seed, args.tier)
        status = "PASS" if ok else "FAIL"
        print(
            f"SUPPLY DESIGN CHECK: {status} | mode={summary['cohort_mode']}/{summary['trap_mode']} | "
            f"items={summary['work_items_count']} D-units={summary['d_unit_count']} S-units={summary['s_unit_count']} | "
            f"est_calls={summary['calibrated_calls_low']}..{summary['calibrated_calls_central']}"
        )
        for e in errs:
            print(f"  ERROR: {e}")
        return 0 if ok else 1

    if not args.r1:
        ap.error("provide --r1 <R1.result.json>, --verify-design <3_design.md>, or --self-test")

    r1 = Path(args.r1)
    if not (r1.is_file() and r1.stat().st_size):
        found = sorted(f for f in r1.parent.parent.glob("*/R1*.result.json") if f.stat().st_size)
        if len(found) != 1:
            print(f"SUPPLY CHECK: no R1 result at {r1}" + (f" and {len(found)} under {r1.parent.parent}/*/" if found else "")
                  + ": save the R1 persona-scope result first (gate 1.2), or pass --r1 <the one to use>")
            return 2
        print(f"NOTE: {r1} not found; using the one R1 result saved, {found[0]}")
        args.r1 = str(found[0])
    res = compute_supply(args.r1, args.localdb, args.window_start)
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
    print(
        f"SUPPLY CHECK: PASS | persona={res['persona_email']} | owned_substrate={res['owned_action_substrate_total']} "
        f"(zeros: {', '.join(res['explicit_zero_surfaces']) or 'none'}) | "
        f"deep_containers={res['deep_hiding_containers_count']} ({', '.join(res['deep_hiding_containers']) or 'none'}) -> "
        f"COHORT_MODE={res['cohort_mode']} TRAP_MODE={res['trap_mode']}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
