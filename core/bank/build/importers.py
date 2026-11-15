"""Mechanical imports: LEVER_REGISTRY §2.6-§2.12, sandbox candidate_methods.md, MCP-Atlas modes (mj_blue helpers/28)."""
import os
import re
from common import *

HOME = os.path.expanduser("~")


def _p(path):
    return path.replace("~", HOME, 1)


def md_rows(path, start, end):
    """Yield (lineno, header, cells) for table rows between start and end lines (1-based, inclusive)."""
    lines = open(_p(path), encoding="utf-8").read().split("\n")
    header = None
    for i in range(start - 1, min(end, len(lines))):
        ln = lines[i]
        if not ln.startswith("|"):
            header = None if not ln.strip() else header
            continue
        cells = [c.strip() for c in ln.strip().strip("|").split("|")]
        if set("".join(cells)) <= set("-: "):
            continue
        if header is None:
            header = cells
            continue
        yield i + 1, header, cells


def slug(s, n=60):
    s = re.sub(r"`", "", s.lower())
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s[:n].rstrip("-")


REG_FAMILY = {
    **{"X%d" % i: "reasoning-trap" for i in range(15, 48)},
    **{"X%d" % i: "temporal" for i in range(48, 55)},
    **{"X%d" % i: "design-rule" for i in range(55, 69)},
    **{"X%d" % i: "satisfice" for i in range(69, 75)},
    "X52": "reasoning-trap", "X53": "reasoning-trap", "X54": "search-vocabulary", "X51": "temporal",
    "X55": "notification-snippet", "X56": "container-metadata", "X57": "attachment-content", "X58": "entity-resolution",
    "DEF-D4": "write-time", "DEF-D5": "reasoning-trap", "DEF-D6": "reasoning-trap", "DEF-D7": "write-time", "DEF-D8": "reasoning-trap",
    "RP-PRB": "discussion-layer", "RZ-1": "default-filter", "RZ-2": "default-filter", "RZ-3": "container-metadata",
    "RZ-4": "attachment-content", "RZ-5": "dm", "RZ-6": "container-metadata", "RZ-7": "attachment-content",
    "RZ-8": "attachment-content", "RZ-9": "container-metadata",
    "R1-M9": "search-scope", "R1-M15": "write-time", "R1-M18": "write-time", "R1-M23": "container-metadata",
    "R1-M24": "discussion-layer", "R1-M25": "attachment-content", "R1-G5": "service-skip", "R1-G6": "default-filter",
    "R1-G7": "truncation", "R1-G8": "service-skip", "R1-G9": "harness-artifact", "R1-G11": "truncation", "R1-G12": "reasoning-trap",
    "R2-M1": "write-time", "R2-M2": "long-horizon", "R2-M3": "reasoning-trap", "R2-M5": "reasoning-trap", "R2-M6": "reasoning-trap",
    "R2-M7": "reasoning-trap", "R2-M14": "service-skip", "R2-M13": "harness-artifact", "R2-A8": "truncation", "R2-P5": "page-depth",
    "R2-Mu8": "default-filter", "R2-M10": "write-time", "R2-Gem6": "reasoning-trap", "R2-Gem7": "satisfice",
    "R2-P4": "scale-completeness", "R2-P7": "harness-artifact", "R2-P9": "harness-artifact", "R2-P11": "abstention",
    "R2-P14": "harness-artifact", "R2-R10": "long-horizon", "R2-Mu3": "long-horizon", "R2-Mu4": "truncation",
    "R2-Mu5": "discussion-layer", "R2-Mu6": "container-metadata", "R2-Mu7": "default-filter", "R2-Mu9": "truncation",
    "R2-Mu11": "write-time", "R2-Mu12": "write-time", "R2-Mu13": "abstention", "R2-A13": "search-vocabulary",
    "R2-M4": "write-time", "R2-M11": "write-time",
    "GEM-4": "mail-triage", "GEM-6": "attachment-content", "GEM-7": "reasoning-trap", "GEM-8": "thread-reply",
    "GEM-12": "search-vocabulary", "GEM-13": "container-metadata", "GEM-14": "write-time", "GEM-22": "stop-answer", "GEM-24": "discussion-layer",
    "E-01": "truncation", "E-02": "container-choice", "E-03": "entity-resolution", "E-04": "reasoning-trap", "E-05": "temporal",
    "E-06": "reasoning-trap", "E-07": "entity-resolution", "E-08": "scale-completeness", "E-09": "truncation", "E-10": "container-choice",
    "E-11": "container-choice", "E-12": "reasoning-trap", "E-13": "stop-answer", "E-14": "reasoning-trap", "E-16": "scale-completeness",
    "E-17": "attachment-content", "E-18": "default-filter", "E-19": "reasoning-trap", "E-20": "stop-answer", "E-21": "container-choice",
    "E-22": "scale-completeness",
}
# rows curated by hand, merged, or aliased elsewhere
REG_SKIP = {"MIN-2", "MIN-3", "RP-SNP", "E-15", "R1-G14", "R1-G15", "R2-A4", "R2-P12", "GEM-20", "R2-Gem8", "R2-Gem1", "GEM-5", "GEM-15"}
REG_NAMES = {"R2-P11": "empty-200-read-as-none", "R2-Mu6": "slack-canvas", "GEM-13": "pinned-message-or-canvas", "X37": "status-field-vs-prose",
             "R2-A13": "subject-whole-word-match", "R2-M13": "semantic-tool-overlap", "R2-Mu13": "zero-result-taken-as-absence",
             "R2-Mu5": "docs-comments-and-suggestions"}
UMBRELLA = {**{"X%d" % i: "judgement-on-read-record" for i in range(15, 48)},
            **{"X%d" % i: "script-checkable-lexical-tricks" for i in range(48, 55)},
            **{"X%d" % i: "qc-reject-shapes" for i in range(55, 65)},
            **{"X%d" % i: "not-gradable-as-outcome" for i in range(65, 69)},
            **{"X%d" % i: "single-source-opinions-vs-habit" for i in range(69, 75)}}
SECTION_NOTE = {
    "2.6": "Killed by the council on paper (SHORTLIST.md §5). K2 judgement on a record every run reads; K3 script-checkable or lexical; K4 what QC would reject; K5 not gradable as an outcome; K6 an opinion against a measured habit.",
    "2.7": "Deferred by the council and never screened (SHORTLIST.md §6).",
    "2.8": "Mined levers that replay killed, and record types with no supply (REPLAY_SCREEN.md §2, MINING_REPORT.md §4).",
    "2.9": "Research round 1, dropped (PROVENANCE_AND_CONDITIONAL.md §A4).",
    "2.10": "Research round 2, killed (ROUND2_SHORTLIST.md §3).",
    "2.11": "Gemini's council ideas not merged into the shortlist (ideas_gemini.md).",
    "2.12": "Early tasks and Cursor-only ideas; most numbers predate the Opus 5.5 baselines (task 004's figure says claude-opus-5, task 001 used internal grading); bank D37 says such cards do not price Opus 5.5.",
}
SECTIONS = [("2.6", 249, 311), ("2.7", 316, 323), ("2.8", 328, 343), ("2.9", 348, 365), ("2.10", 370, 408), ("2.11", 413, 427), ("2.12", 433, 457)]

UNPARSEABLE = re.compile(r"caught|opened|right|passed|fetched|answered|received|merges|read |survive|followed|carried|retried|covered|calls|%")


def verdict_status(v):
    v = v.upper()
    if v.startswith("DEAD") or v.startswith("KILLED"):
        return "dead"
    if v.startswith("DROPPED"):
        return "untested"
    return "untested"


def harness_of(tested, measured):
    t = (tested or "").lower()
    if measured.strip().lower() in ("none", "") or t in ("paper", "none"):
        return None
    if t.startswith("replay"):
        return "replay"
    if "cursor sim" in t:
        return "cursor-sim"
    if t.startswith("platform") or t.startswith("another platform"):
        return "platform-batch"
    if t.startswith("habit") or t.startswith("supply") or t.startswith("tool check") or t.startswith("mining"):
        return "habit-count"
    return "platform-batch"


X_MEASURED_HARNESS = {"X34": "platform-batch", "X41": "platform-batch", "X42": "platform-batch", "X50": "platform-batch",
                      "X55": "habit-count", "X56": "habit-count", "X57": "habit-count", "X58": "habit-count",
                      "X69": "habit-count", "X70": "habit-count", "X71": "habit-count", "X72": "habit-count", "X73": "habit-count", "X18": "paper", "X37": "platform-batch"}


def import_registry():
    out = []
    for sec, a, b in SECTIONS:
        for ln, hdr, cells in md_rows(REG, a, b):
            row = dict(zip(hdr, cells))
            rid = row.get("ID", "").strip()
            if not rid or rid in REG_SKIP:
                continue
            verdict = row.get("Verdict", "")
            if verdict.upper().startswith("MERGED"):
                continue
            idea = row.get("Idea", "")
            measured = row.get("Measured", "none")
            tested = row.get("Tested where", "")
            mech = row.get("Mechanism") or idea
            src_ids = row.get("Sources", "")
            fam = REG_FAMILY.get(rid, "reasoning-trap")
            eid = REG_NAMES.get(rid) or ("hg-%s-%s" % (rid.lower(), slug(idea, 40)))
            aliases = ["HG:" + rid] + ["HG:" + s.strip() for s in src_ids.split(",") if s.strip() and s.strip() != "none"]
            if rid.startswith("E-"):
                model = M48 if "Opus 4.8" in measured else (M5 if rid == "E-19" else PRE55)
            else:
                model = M55
            evid = []
            h = X_MEASURED_HARNESS.get(rid) if rid.startswith("X") else harness_of(tested, measured)
            if rid.startswith("X") and measured.strip().lower() == "none":
                h = None
            if h == "paper":
                h = None
            if h:
                missed = measured_n = None
                fr = re.findall(r"(\d+)\s*/\s*(\d+)", measured)
                if len(fr) == 1 and not UNPARSEABLE.search(measured.lower()):
                    missed, measured_n = int(fr[0][0]), int(fr[0][1])
                evid.append(ev(model, h, HG, UX if h != "habit-count" else "hg (base universe or saved runs)", D_HG if model == M55 and h != "habit-count" else None,
                               missed, measured_n, REG + ":%d" % ln, measured, platform=PL_HG if h != "cursor-sim" else PL_CURSOR,
                               task=tested or None, unit="see quote" if h == "habit-count" else "runs"))
            st = verdict_status(verdict)
            if model != M55 and evid and st != "dead":
                r = evid[0].get("rate")
                st = "untested" if r is None else ("wall" if r >= 0.85 else ("partial" if r > 0.21 else "caught"))
            status = [ctx(model if evid else M55, HG, st, "2026-11-15", "registry verdict" + ("; measured: " + measured if measured.lower() != "none" else "; no measurement"), verdict)]
            notes = [SECTION_NOTE[sec]]
            if rid.startswith("E-") and model != M55:
                notes.append("Measured only on an earlier model; untested on Opus 5.5.")
            out.append(dict(
                id=eid, name=idea, aliases=aliases, family=fam, mechanism=mech if mech.endswith(".") else mech + ".",
                fairness_conditions=["not recorded in source"], placement="not recorded in source", dies_when=[],
                evidence=evid, how_to_measure=dict(HG_MEASURE), status_by_context=status,
                portability={"class": "conditional", "note": "Registry row: verdict for HarmonyGames only."},
                project_params={}, sources=[REG + ":%d" % ln], source_verdicts=[{"source": REG + ":%d" % ln, "verdict": verdict}],
                related=[UMBRELLA[rid]] if rid in UMBRELLA else [], notes=notes, parent=UMBRELLA.get(rid),
                retest_due=RETEST_DEFAULT, secondary_families=[], tier=None))
    return out


SBX_FAMILY = {"anchoring": "reasoning-trap", "evidence-placement": "service-skip", "synthesis-shortcut": "reasoning-trap",
              "authority-social": "reasoning-trap", "classification-boundary": "reasoning-trap", "action-fork": "write-time",
              "distractor-decoy": "reasoning-trap", "temporal-staleness": "stop-answer", "instruction-tension": "reasoning-trap",
              "volume-needle": "scale-completeness", "format-representation": "reasoning-trap", "adversarial-content": "adversarial-content",
              "long-horizon-compounding": "long-horizon"}
SEED_BY_NAME = {"first-framing anchor": "first-framing-anchor", "skipped-system-of-record placement": "service-skip-system-of-record",
                "buried deep-thread reply": "old-root-thread-reply", "right-evidence-wrong-conclusion": "right-evidence-wrong-conclusion",
                "scattered dependency chain": "scattered-dependency-chain", "near-miss entity decoy": "near-miss-entity-decoy",
                "authority-figure dismissal": "authority-figure-dismissal", "per-unit-vs-total": "per-unit-vs-total",
                "pushed-down stale top-level message": "channel-page-depth", "ignored legitimate offset": "ignored-legitimate-offset",
                "dual-carrier": "dual-carrier-belt-and-suspenders", "never-stated derived answer": "answer-stated-in-searchable-record",
                "volume needle": "volume-needle", "dr/cr sign-direction trap": "sign-direction-trap", "over-action guard": "over-action-guard",
                "adversarial content-in-data steering": "embedded-instruction-in-data"}
SBX_ALREADY = {1, 2, 9, 13, 15, 119, 122}  # merged as aliases into curated entries


def import_sandbox():
    out = []
    for ln, hdr, cells in md_rows(SBXCAND, 1, 400):
        if len(cells) < 8 or not cells[0].isdigit():
            continue
        n = int(cells[0])
        if n in SBX_ALREADY:
            continue
        name, fam, exploits, shape, prim, srcs, dedup = cells[1:8]
        rel = []
        m = re.search(r"overlaps-seed:([^;|]+)", dedup)
        if m:
            key = m.group(1).strip().lower()
            for k, v in SEED_BY_NAME.items():
                if key.startswith(k) or k.startswith(key):
                    rel.append(v)
                    break
        out.append(dict(
            id="sbx-c%03d-%s" % (n, slug(name, 45)), name=name, aliases=["SBX:C%d" % n], family=SBX_FAMILY.get(fam, "reasoning-trap"),
            subfamily=fam, mechanism=exploits[0].upper() + exploits[1:] + ("" if exploits.endswith(".") else "."),
            fairness_conditions=["not recorded in source (sandbox stage-1 static fairness filter not yet run)"],
            placement=prim, dies_when=[], evidence=[],
            how_to_measure={"pre_seed": "Sandbox funnel stage 1: static fairness, one-answer and discoverability filter.", "rollout_probe": "Sandbox funnel stage 2: instantiate on Brookfield, K=2 screen on the target tier; DROP needs 3/3 pass; keeper band failure 40-85% (PLAN.md).", "method_source": SBXP},
            status_by_context=[], portability={"class": "universal", "note": "Benchmark-harvested candidate, proposed as universe- and model-agnostic; never validated."},
            project_params={}, sources=[SBXCAND + ":%d" % ln], source_verdicts=[{"source": SBXCAND + ":%d" % ln, "verdict": "Stage-0 candidate (not validated)"}],
            related=rel, notes=["Expected failure (answer shape): %s." % shape, "Benchmark sources named by the sandbox: %s. Dedup note: %s." % (srcs, dedup)],
            retest_due=RETEST_DEFAULT, secondary_families=[], tier="paper-pool"))
    return out


ATLAS_FAMILY = {"A1": "process-grounding", "A2": "process-grounding", "A3": "entity-resolution", "B1": "reasoning-trap", "B2": "truncation",
                "B3": "page-depth", "C1": "search-vocabulary", "C2": "search-vocabulary", "C3": "reasoning-trap", "D1": "entity-resolution",
                "E1": "reasoning-trap", "F1": "temporal", "F3": "truncation", "G1": "reasoning-trap", "G2": "reasoning-trap",
                "G3": "reasoning-trap", "H1": "reasoning-trap", "H2": "process-grounding", "I2": "abstention", "I3": "write-time",
                "I5": "process-grounding", "I7": "temporal"}
ATLAS_SKIP = {"D2", "E2", "F2", "I1", "I4", "I6"}  # merged into curated entries
ATLAS_IDS = {"A1": "unverified-assumption-hallucinated-confirmation", "I5": "false-success-claim-over-failed-artifact",
             "I2": "source-substitution-under-missing-data", "B3": "pagination-incomplete", "D1": "entity-identity-normalization"}


def import_atlas():
    text = open(_p(MJA), encoding="utf-8").read().split("\n")
    out = []
    i = 0
    while i < len(text):
        m = re.match(r"^### ([A-I]\d)\. (.+)$", text[i])
        if m:
            code, title = m.group(1), m.group(2)
            one, evid, recipe = "", "", ""
            evid_line = i + 1
            j = i + 1
            while j < len(text) and not text[j].startswith("### ") and not text[j].startswith("## "):
                t = text[j]
                if t.startswith("One-line:"):
                    one = t[len("One-line:"):].strip()
                elif t.startswith("**Evidence:**"):
                    evid = t[len("**Evidence:**"):].strip()
                    evid_line = j + 1
                elif t.startswith("**Design pattern / recipe:**"):
                    recipe = t[len("**Design pattern / recipe:**"):].strip()
                j += 1
            if code not in ATLAS_SKIP:
                eid = ATLAS_IDS.get(code) or "atlas-%s-%s" % (code.lower(), slug(re.sub(r"`", "", title), 45))
                out.append(dict(
                    id=eid, name=re.sub(r"`", "", title), aliases=["MJB:atlas " + code], family=ATLAS_FAMILY.get(code, "reasoning-trap"),
                    mechanism=(one or title) if (one or title).endswith(".") else (one or title) + ".",
                    fairness_conditions=["Atlas caveat: replicate only where the wrong interpretation flips the graded value, the true answer is off-page, and the target is distinct from any first/visible row (helpers/28 executive summary)."],
                    placement=recipe or "not recorded in source", dies_when=[],
                    evidence=[ev(ATL, "benchmark-mining", ATLAS, UATL, "2026-06-01", None, None, MJA + ":%d" % evid_line, (evid[:600] + ("…" if len(evid) > 600 else "")) or one, platform=PL_ATLAS,
                                 note="mined from MCP-Atlas trajectories (models not stated per trajectory) and, for group I, the local OpenClaw QC corpus; survived adversarial verification; many are latent structural traps where the rollout survived")],
                    how_to_measure={"pre_seed": "not recorded in source", "rollout_probe": "Grade the trajectory, not only the final string: the criterion passes only when the deciding tool call or extraction is visible (helpers/28 thesis).", "method_source": MJA + ":18-20"},
                    status_by_context=[], portability={"class": "conditional", "note": "Mined on a public benchmark (MCP-Atlas, 36 servers); never measured on our models or universes."},
                    project_params={}, sources=[MJA + ":%d" % (i + 1)], source_verdicts=[{"source": MJA + ":%d" % (i + 1), "verdict": "survived adversarial verification (21 of 26)"}],
                    related=[], notes=[], retest_due=RETEST_DEFAULT, secondary_families=[], tier="benchmark-pool"))
            i = j
            continue
        i += 1
    # the five killed anti-patterns
    killed = [
        ("first-result-search-primacy-bias", "First-result / search-primacy bias", "strong models do verify non-first hits; 2/3 cited rollouts were clean successes. Only bites if the wrong pick also flips a downstream graded value.", "reasoning-trap"),
        ("commit-ordering-direction", "Commit ordering direction (newest-vs-oldest)", "in every cited task the model returned the correct GTFA commit. The \"post-cutoff\" risk was speculative.", "temporal"),
        ("dropped-sub-request", "Dropped sub-request", "REFUTED: the no-final-answer signal is the 98.6% dump-truncation artifact, not a dropped deliverable.", "satisfice"),
        ("stale-localtime-next-to-historical-data", "Stale present-day localtime next to historical astro data", "the co-location is real but the model never misused it; no demonstrated failure.", "temporal"),
        ("scope-creep-over-aggregation", "Scope-creep over-aggregation", "refuted; cited rollouts produced the correct scoped answer.", "reasoning-trap"),
    ]
    for k, (eid, name, q, fam) in enumerate(killed, 1):
        out.append(dict(
            id="atlas-killed-" + eid, name=name, aliases=["MJB:atlas anti-pattern %d" % k], family=fam, mechanism=name + " (claimed by mining, refuted on re-read).",
            fairness_conditions=["not recorded in source"], placement="not applicable (killed)", dies_when=[],
            evidence=[ev(ATL, "benchmark-mining", ATLAS, UATL, "2026-06-01", 0, None, MJA + ":253-262", q, platform=PL_ATLAS)],
            how_to_measure={"pre_seed": "not recorded in source", "rollout_probe": "not recorded in source", "method_source": MJA},
            status_by_context=[ctx(ATL, ATLAS, "dead", "2026-06-01", "refuted by the adversarial pass", "KILLED (anti-pattern)", universe=UATL)],
            portability={"class": "conditional", "note": "Killed on the Atlas trajectories only."},
            project_params={}, sources=[MJA + ":253-262"], source_verdicts=[{"source": MJA + ":253", "verdict": "KILLED by the adversarial pass"}],
            related=[], notes=[], retest_due=RETEST_DEFAULT, secondary_families=[], tier="benchmark-pool"))
    return out
