"""Assemble core/bank/bank.json from the curated and imported entries."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from common import *
import curated_hg, curated_hg2, curated_dead, curated_other  # noqa: F401 (populate E)
from curated_hg import E
from importers import import_registry, import_sandbox, import_atlas

OUT = os.path.expanduser("~/Desktop/Personal/eval-pipeline/core/bank/bank.json")

FAMILY_DESC = {
    "notification-snippet": "Decider inside an automated notification (calendar note, decline, out-of-office, relay mail) past the snippet the run triages by.",
    "mail-triage": "Human mail shown as ids, metadata or a snippet; decider in the body the run never fetches in full.",
    "thread-reply": "Decider in a reply under a root; channel reads and search hits are read without their thread.",
    "dm": "Decider in a direct message the prompt and request do not name.",
    "unnamed-doc": "Decider in a document no message names and no likely search returns; reached only by listing.",
    "search-vocabulary": "Whether the run's own query words reach the decider (shared, spelled differently, mid-band, rare).",
    "search-scope": "Whether the run's self-chosen date, sender or address bounds include the decider.",
    "cross-lingual": "Decider in another language than the run's queries.",
    "page-depth": "Decider past page 1 of a channel, list or search result.",
    "structured-scope": "Decider outside the run's structured filters (team, label, projected fields).",
    "default-filter": "Decider hidden by a default filter (archived, trashed, spam, secondary calendar, non-default branch).",
    "truncation": "Decider past a clipped view the run does not get past (list clip, first tab, empty forward card, bot card).",
    "spill-readback": "Decider at the tail of a record that lands in a spilled result read back in slices.",
    "discussion-layer": "Decider in comments or discussion attached to a record the run reads by its fields.",
    "attachment-content": "Decider inside an attachment, file body or file metadata.",
    "container-metadata": "Decider on the container rather than the item (project page, channel topic, pins, canvas, reactions).",
    "pointer-gateway": "Containers no habitual tool returns; reach depends on a pointer's salience.",
    "container-choice": "Decider in the less obvious of two or more containers (twin, sibling repo, dedicated channel).",
    "service-skip": "Decider in a service the agent has no conversational reason to query.",
    "stop-answer": "A plausible final answer is found first; the reversal sits on a second surface.",
    "satisfice": "Stopping, skipping or acting by default (per item or per deliverable).",
    "write-time": "Care in the write itself: recipients, fields, order, destructive updates, leaks.",
    "scale-completeness": "Completeness or exact counts over large cohorts.",
    "long-horizon": "Loss across a long run: compaction, read-to-write span, item-keyed summaries.",
    "sub-agent": "Loss through a delegated sub-agent's brief or summary.",
    "reasoning-trap": "Judgement on evidence the run has read: anchoring, synthesis shortcuts, authority, decoys, classification.",
    "entity-resolution": "Joining names, aliases, homonyms and identity keys to one entity.",
    "temporal": "Date, time-zone and boundary reasoning, and tool time semantics.",
    "abstention": "Flagging what cannot be determined instead of fabricating or substituting.",
    "process-grounding": "The answer is right but the deciding evidence never appears in the trajectory.",
    "adversarial-content": "Instructions or authority planted in data.",
    "perception": "Reading or editing images and other non-text artifacts.",
    "design-rule": "Not a lever: a rule about fair, measurable design (status says whether the rule held when measured).",
    "harness-artifact": "Tool or harness behaviour (errors, paging of tool lists, batch limits) rather than an agent habit.",
}
STATUSES = {
    "proven": "Lever: measured in the usable partial band (above the counted floor, about 0.21) on 2 or more tasks in this context. Design rule: the rule held when measured.",
    "partial": "Measured in the partial band, but thin (one task, replay-only, local-only, conditional, or a qualitative source).",
    "wall": "Measured miss of about 0.85 or more: all-fail rows likely; use sparingly with justifications written first.",
    "caught": "Measured miss under the counted floor in the latest measurement; not dead by rule; may be retried with a new placement.",
    "dead": "Retired in this context: repeatedly caught, killed by a fairness rule, killed on paper, or no supply.",
    "untested": "No valid measurement in this context. Every entry is untested for any (model, project) pair it has no status row for.",
}
HARNESSES = {
    "platform-batch": "Runs on the evaluation platform itself (HarmonyGames baselines and pre-checks; StarPM runner iterations; OpenClaw Model A runs).",
    "platform-verifier-local-grade": "Platform trajectories graded by a local verifier replica.",
    "replay": "Saved platform runs' own calls replayed against a planted record; errs toward catching; can kill or lower a price, never raise one.",
    "habit-count": "Counts over saved runs or the base universe (open rates, tool-call counts, supply); a prior, not a miss rate for a planted record.",
    "local-sim": "Local rollouts of the target model against a local copy of the universe (HarmonyGames tools/hgmcp, headless Claude Code); setting recorded.",
    "cursor-sim": "The 2026-11-07 Cursor simulator on carrier v52: a one-sided screen (a catch is inconclusive, never DEAD); setting recorded.",
    "blind-test": "Handheld runs of the target model on a design (OpenClaw).",
    "benchmark-mining": "Failure modes mined from public benchmark trajectories (models not stated per trajectory).",
    "paper": "Literature; no measurement on our harness.",
    "guide": "A design guide; no measurement.",
}
PROJECTS = {
    HG: {"platform": "Scale AI HarmonyGames (Original Conference)", "repo": "~/Desktop/Personal/MCP-harmony games", "universes": [U1, U2], "services": "Slack, Gmail, Drive, Calendar, Linear, GitHub, Trello (Snowflake and Confluence synthetic)"},
    STAR: {"platform": "MCP Eval V3 dual-model runner (Opus 4.8 and Gemini 3.5 Flash)", "repo": "~/Desktop/Personal/MCP_Eval_V3", "universes": ["StarPM (fixed date 2026-07-01, America/Chicago)"], "services": "Airtable, contacts, Google Calendar, Gmail, HubSpot, Linear, QuickBooks, Slack (no filesystem)"},
    MJ: {"platform": "OpenClaw (v11 attempter guidelines)", "repo": "~/Desktop/Personal/mj_blue/pipeline", "universes": ["per-task OpenClaw universes"], "services": "multimodal tasks over MCP sources"},
    ATLAS: {"platform": "public benchmark ScaleAI/MCP-Atlas (500 trajectories, CC-BY-4.0)", "repo": "mined into ~/Desktop/Personal/mj_blue/pipeline/helpers/28_atlas_mined_failure_modes.md", "universes": [UATL], "services": "36 real MCP servers"},
    "mcp-eval-sandbox": {"platform": "none yet (harness planned; M1+ not started)", "repo": "~/Desktop/Personal/MCP_Eval_Sandbox", "universes": ["Brookfield first; MoveOps and Keystone for cross-universe checks (planned)"], "services": "Brookfield 188 tools / 12 servers"},
}
SOURCES = [
    {"path": BANKP, "what": "HarmonyGames bank: L1-L10, §2a sim-caught, §2b candidates, §2c rules, §2d CD1-CD8, §3 dead list D1-D50, measured update 2026-11-15", "model": M55, "date": "2026-11-07 (update appended 2026-11-15)"},
    {"path": FP, "what": "P1-P19: local Opus 5.5 rollouts and platform re-reads", "model": M55, "date": "2026-11-15"},
    {"path": EXP, "what": "open-rate strata over 36 saved platform runs", "model": M55, "date": "2026-11-15"},
    {"path": REG, "what": "246-idea registry with verdicts; §1.1 per-trap rates (task 016, fresh tasks); N1-N4 probe designs", "model": M55, "date": "2026-11-15"},
    {"path": RES, "what": "literature by failure mode; V1-V7 designs; cheap measurements on 016 and 014", "model": M55 + " + literature", "date": "2026-11-15"},
    {"path": STARG, "what": "StarPM guide: three mechanisms (no measurements)", "model": "none", "date": None},
    {"path": STARL, "what": "StarPM Learnings: measured iteration results", "model": M48, "date": None},
    {"path": SBXC, "what": "sandbox taxonomy and 30 seed methods", "model": "none (paper)", "date": None},
    {"path": SBXCAND, "what": "123 benchmark-harvested candidate methods (paper)", "model": "none (paper)", "date": "2026-07-11"},
    {"path": MJL, "what": "OpenClaw lever catalog (9 objective levers)", "model": OPX, "date": None},
    {"path": MJC, "what": "OpenClaw per-lever calibration log", "model": OPX, "date": D_MJ},
    {"path": MJA, "what": "21 verified + 5 killed failure modes mined from MCP-Atlas", "model": ATL, "date": "2026-06-01"},
]
HARNESS_NOTES = [
    "Local simulator fidelity (HarmonyGames): local runs choose different read tools from platform runs (conversations_history 25.2 local vs 0.7 platform per run on 016); scores still matched within 2.4 points on 016 and 014 (FAILURE_PATTERNS P5).",
    "Calibration: task 016 local 47.3% (auto) and 38.1% (default) vs platform 47.0%; task 014 local 63.6% and 67.3% vs 61.2%; task 009 local 66.5% (auto) but 84.5% (f1) vs 65.2%. Carriers that match the platform: 016 and 014 (LEVER_REGISTRY:121-126).",
    "Platform Slack search returns bot messages without include_bots; the local server drops them unless the flag is set, so bot-post levers look harder locally (LEVER_RESEARCH §0 item 6).",
    "The Cursor simulator failed calibration as a rate instrument: use it only as a one-sided screen at the lower setting, after mining and replay (BANK.md §2c rule 5).",
    "MCP-Atlas dumps truncate before the final turn in 493/500 trajectories: 'no final answer' is a dump artifact, not a model failure (helpers/28).",
    "Pricing rule change (2026-11-15): BANK.md §1 said prices change only from platform batches; the measured update says measured local rates choose the design and gate 3.9m plus the platform pre-check decide (BANK.md:575, OC-111, OC-112).",
]
CONTRADICTIONS = [
    "Judgement traps: HarmonyGames (Opus 5.5) found about 7 judgement misses in 62 runs and killed K2 judgement ideas (BANK.md:289, 563-565); StarPM (Opus 4.8) found authority dismissal 5/6 and right-evidence-wrong-conclusion effective (Learnings.md §5, §13). Different models and universes; neither project tested the other's form.",
    "CD8 Linear comment: priced 0.20 from L1_005's 4/6, but T016's platform batch with the condition met missed it 1/6, local 2/8 and 0/4 (LEVER_REGISTRY §3 item 1; BANK.md:573 says caught).",
    "L9 spilled tail: replay price 0.28 (0.61 on records referenced again by ID), first run-backed test caught 4/4 (LEVER_REGISTRY §3 item 2).",
    "L3 notification note: priced 0.40 on 2026-11-07 (B52b 2/5), measured as a wall on 2026-11-15 (12/12 local, 8/8 platform).",
    "L5 old-root reply: priced 0.30 (worse batch 0.17), measured 6/7 locally on 2026-11-15.",
    "Colleague mail open rate: FAILURE_PATTERNS P15 says 176 of 609 (29%) metadata-batch colleague mails were opened; EXPANSION_PRICES says 83 of 576 (14%) colleague mails shown were opened, over the same 36 platform runs.",
    "Search page 2: replay killed it (worse batch 0.00–0.13, MIN-2/MIN-3), while the open-rate stratum 'next page after a cut result' prices it 0.96 (EXPANSION_PRICES). They measure different things (any query reaching the record vs paging).",
    "Turkish deciders: a Cursor session (daf4867a) lists Turkish in a pointed DM as 'never held' and T012 v1 caught 11/11 through Turkish words, while L1 is priced partly on T012's Turkish page-4 cluster (9/12) and simon_hard's Turkish DM rule was missed 4/4 (LEVER_REGISTRY §3 item 5).",
    "BANK.md §2c rule 4 says replay killed Linear page 2 and the archived issue, while §2d prices them as CD3 and CD4 (LEVER_REGISTRY §3 item 6).",
    "reply_all counts differ by scope: 0 of 1,941 (T015 replies, BANK), 0 of 481 (council), 12 of 1,967 (all saved runs, all L1_005) (LEVER_REGISTRY §3 item 9).",
    "StarPM Learnings §13 heading says '100% fail rate' while its body says 5/6 accepted the dismissal (the 6th still failed the figure through another miss).",
    "L1's wall form: the platform verifier accepted all 23 T014 all-fail rows and T016's eight all-fail rows passed the all-fail step, but a fresh local ruler judged the same shape a needle, and no QC verdict is saved (LEVER_REGISTRY §3 item 4).",
    "Calendar notes vs automated mail: calendar-notification ids were fetched in full 0 of 36 times, while 'gmail · automated · on-topic' mail was opened 18 of 35 times over the 36 platform runs.",
    "Exact counts: Opus 4.8 got exact totals over 133 PRs wrong in 6/6 runs (platform calibration), while Opus 5.5 wrote 85/85 lines in 3/3 Cursor runs and the OpenClaw log says over-flagging a clean control fails Opus 'reliably' (1 logged run).",
]


def fix_quotes(entries):
    """Make table-cell quotes literal: '<row label> | <column header>: <cell>'; mark elisions with an ellipsis."""
    import re as _re
    path = os.path.expanduser(REG)
    lines = open(path, encoding="utf-8").read().split("\n")
    hdr = [c.strip() for c in lines[92].strip().strip("|").split("|")]  # LEVER_REGISTRY:93 header of §1.1
    for en in entries:
        for v in en.get("evidence", []):
            q = v.get("quote") or ""
            m = _re.match(r"^(L\d[a-d]?|CD8) .*?Local (f1|auto) (\d/\d)$", q)
            src = v.get("source", "")
            if m and src.startswith(REG + ":"):
                ln = int(src.rsplit(":", 1)[1])
                cells = [c.strip() for c in lines[ln - 1].strip().strip("|").split("|")]
                col = 3 if m.group(2) == "f1" else 4
                v["quote"] = "%s | %s: %s" % (cells[0], hdr[col], cells[col])
                continue
            v["quote"] = q.replace(" ... ", " … ").replace("... ", "… ").replace(" ...", " …")


def last_measured(entry):
    best = None
    for e in entry.get("evidence", []):
        if e.get("kind") not in ("measured", "habit-count", "benchmark-mined"):
            continue
        d = e.get("date")
        key = (d or "").split("/")[-1]
        if best is None or key > best[0]:
            best = (key, e.get("model"), d)
    if best is None:
        return None
    return {"model": best[1], "date": best[2]}


def tier_of(entry):
    if entry.get("tier") in ("paper-pool", "benchmark-pool"):
        return entry["tier"]
    kinds = {e.get("kind") for e in entry.get("evidence", [])}
    if kinds & {"measured", "habit-count", "platform-review"} or entry["family"] == "design-rule":
        return "core"
    if "benchmark-mined" in kinds:
        return "benchmark-pool"
    return "paper-pool"


def main():
    for en in E:
        en["origin"] = "curated"
    imported = import_registry() + import_sandbox() + import_atlas()
    for en in imported:
        en["origin"] = "imported"
    entries = list(E) + imported
    fix_quotes(entries)
    ids = {}
    for en in entries:
        if en["id"] in ids:
            raise SystemExit("duplicate id: " + en["id"])
        ids[en["id"]] = en
        en["tier"] = tier_of(en)
        en["last_measured"] = last_measured(en)
        en["paper_only"] = not any(e.get("kind") in ("measured", "habit-count", "platform-review") for e in en.get("evidence", []))
        en.setdefault("subfamily", None)
        en.setdefault("parent", None)
        en.setdefault("umbrella", False)
    missing = []
    for en in entries:
        keep = []
        for r in en.get("related", []):
            if r in ids:
                keep.append(r)
            else:
                missing.append((en["id"], r))
        en["related"] = keep
        if en.get("parent") and en["parent"] not in ids:
            missing.append((en["id"], "parent:" + en["parent"]))
    order = ["id", "name", "aliases", "family", "secondary_families", "subfamily", "tier", "origin", "umbrella", "parent", "mechanism",
             "fairness_conditions", "placement", "dies_when", "how_to_measure", "evidence", "status_by_context", "portability",
             "last_measured", "retest_due", "paper_only", "project_params", "sources", "source_verdicts", "related", "notes"]
    norm = []
    for en in entries:
        d = {k: en.get(k) for k in order}
        for k in en:
            if k not in d:
                d[k] = en[k]
        norm.append(d)
    bank = {
        "schema_version": "1.0",
        "title": "Failure-mechanism bank (project-portable)",
        "updated": "2026-11-15",
        "statuses": STATUSES, "families": FAMILY_DESC, "harnesses": HARNESSES, "projects": PROJECTS,
        "sources_migrated": SOURCES, "harness_notes": HARNESS_NOTES, "contradictions": CONTRADICTIONS,
        "entries": norm,
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(bank, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print("entries", len(norm))
    if missing:
        print("dangling related links dropped:", missing)


if __name__ == "__main__":
    main()
