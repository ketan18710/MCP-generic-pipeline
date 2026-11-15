"""Shared constants and helpers for the bank builder (scratchpad only)."""

HGD = "~/Desktop/Personal/MCP-harmony games/"
BANKP = HGD + "docs/BANK.md"
FP = HGD + "docs/cleanup/FAILURE_PATTERNS_2026-11-15.md"
EXP = HGD + "docs/cleanup/EXPANSION_PRICES_2026-11-15.md"
REG = HGD + "docs/cleanup/LEVER_REGISTRY_2026-11-15.md"
RES = HGD + "docs/cleanup/LEVER_RESEARCH_2026-11-15.md"
STARG = "~/Desktop/Personal/MCP_Eval_V3/Failure_Mechanisms_Guide.md"
STARL = "~/Desktop/Personal/MCP_Eval_V3/Prompt_Generator/Learnings.md"
STARA = "~/Desktop/Personal/MCP_Eval_V3/AGENTS.md"
SBXC = "~/Desktop/Personal/MCP_Eval_Sandbox/specs/method_catalog.md"
SBXCAND = "~/Desktop/Personal/MCP_Eval_Sandbox/research/candidate_methods.md"
SBXP = "~/Desktop/Personal/MCP_Eval_Sandbox/PLAN.md"
MJL = "~/Desktop/Personal/mj_blue/pipeline/scripts/lever_catalog.py"
MJC = "~/Desktop/Personal/mj_blue/pipeline/helpers/calibration_log.md"
MJA = "~/Desktop/Personal/mj_blue/pipeline/helpers/28_atlas_mined_failure_modes.md"

# models (exact where the source states them)
M55 = "claude-opus-5-5"
S55 = "claude-sonnet-5-5"
M48 = "claude-opus-4-8"
M5 = "claude-opus-5"
OPX = "claude-opus-4-x"          # mj_blue: "Model A = Opus"; log header says "Opus 4.x"
OPG = "claude-opus (version not stated)"  # sister project Geranium
PRE55 = "pre-opus-5-5 (model not stated)"
LIT = "various (literature)"
ATL = "various (MCP-Atlas public trajectories)"

# projects
HG = "harmonygames"
STAR = "starpm"
MJ = "openclaw-mj_blue"
ATLAS = "mcp-atlas"
LITP = "literature"
GER = "geranium (sister project)"

# universes
U1 = "hg_2025-10-01"
U2 = "hg_2026-02-14"
UX = "hg (universe date not stated in source)"
UM = "hg (mixed: saved runs over several tasks)"
USTAR = "starpm (worked examples restated in StarPM terms; build universe not named in Learnings.md)"
UMJ = "openclaw task universe (per-task)"
UATL = "MCP-Atlas (36 MCP servers, 220 tools)"
ULIT = "n/a (literature)"

# platforms
PL_HG = "harmonygames-platform"
PL_LOCAL = "hgmcp-local-sim"
PL_CURSOR = "cursor-sim"
PL_STAR = "mcp-eval-v3-runner"
PL_OC = "openclaw"
PL_ATLAS = "mcp-atlas"
PL_LIT = "literature"

# dates
D_HG = "2026-10-19/2026-11-07"   # Opus 5.5 baselines began 2026-10-19 (LEVER_REGISTRY line 41); recorded in BANK.md by 2026-11-07
D_T016 = "2026-11-09"
D_LOCAL = "2026-11-15"
D_SIM = "2026-11-07"
D_REPLAY = "2026-11-07"
D_STAR = None
D_MJ = "2026-06-03"


def ev(model, harness, project, universe, date, missed, measured, source, quote,
       platform=None, setting=None, task=None, rate=None, rate_range=None,
       valid=True, note=None, kind=None, date_basis=None, unit=None):
    if rate is None and missed is not None and measured:
        rate = round(missed / measured, 3)
    if kind is None:
        kind = {"paper": "literature", "benchmark-mining": "benchmark-mined",
                "habit-count": "habit-count"}.get(harness, "measured")
    if date_basis is None:
        if date == D_HG:
            date_basis = "bounded: Opus 5.5 platform baselines began 2026-10-19; recorded in BANK.md by 2026-11-07"
        elif date is None:
            date_basis = "not stated in source"
        else:
            date_basis = "stated or dated by the source file"
    d = {
        "model": model, "harness": harness, "setting": setting, "platform": platform,
        "project": project, "universe": universe, "task": task, "date": date,
        "date_basis": date_basis, "runs_missed": missed, "runs_measured": measured,
        "unit": unit or ("records" if harness == "habit-count" else "runs"),
        "rate": rate, "rate_range": rate_range, "kind": kind, "valid": valid,
        "quote": quote, "note": note, "source": source,
    }
    return {k: v for k, v in d.items() if v is not None}


def hgp(task, missed, measured, source, quote, universe=None, date=D_HG, **kw):
    """HarmonyGames platform batch evidence (Opus 5.5)."""
    if universe is None:
        universe = TASK_UNIVERSE.get(task, UX)
    return ev(M55, kw.pop("harness", "platform-batch"), HG, universe, date, missed, measured,
              source, quote, platform=PL_HG, task=task, **kw)


def hgl(task, missed, measured, source, quote, setting="f1 (default permission mode, GitHub on)", **kw):
    """HarmonyGames local rollout (tools/hgmcp, headless Claude Code, Opus 5.5)."""
    universe = TASK_UNIVERSE.get(task, UX)
    return ev(M55, "local-sim", HG, universe, kw.pop("date", D_LOCAL), missed, measured, source, quote,
              platform=PL_LOCAL, setting=setting, task=task, **kw)


def hgr(task, missed, measured, source, quote, **kw):
    universe = kw.pop("universe", TASK_UNIVERSE.get(task, UM))
    return ev(M55, "replay", HG, universe, kw.pop("date", D_REPLAY), missed, measured, source, quote,
              platform=PL_HG, task=task, **kw)


def hgh(task, missed, measured, source, quote, **kw):
    universe = kw.pop("universe", TASK_UNIVERSE.get(task, UM))
    return ev(M55, "habit-count", HG, universe, kw.pop("date", D_HG), missed, measured, source, quote,
              platform=PL_HG, task=task, **kw)


def hgc(setting, missed, measured, source, quote, model=M55, **kw):
    return ev(model, "cursor-sim", HG, U1, D_SIM, missed, measured, source, quote,
              platform=PL_CURSOR, setting=setting, task="T015 carrier v52 (seed 48428b96)", **kw)


def lit(source, quote, note=None):
    return ev(LIT, "paper", LITP, ULIT, None, None, None, source, quote, platform=PL_LIT, note=note)


def star(missed, measured, source, quote, **kw):
    return ev(M48, kw.pop("harness", "platform-batch"), STAR, USTAR, kw.pop("date", D_STAR), missed, measured,
              source, quote, platform=PL_STAR, **kw)


def ctx(model, project, status, as_of, basis, source_verdict=None, universe=None):
    d = {"model": model, "project": project, "universe": universe, "status": status,
         "as_of": as_of, "basis": basis, "source_verdict": source_verdict}
    return {k: v for k, v in d.items() if v is not None}


TASK_UNIVERSE = {
    "T016": U1, "T015": U1, "T014": U1, "T013": U1, "T012": U1, "T011": U1, "T009": U1,
    "T005": U2, "T007": U2, "L1_003": U2, "L1_004": U2, "L1_005": U2,
    "simon_hard": U1, "leonard_hard": U1, "owen_hard_r2": U1,
}

RETEST_DEFAULT = ("A new model, a new project or a new universe makes this entry 'untested' in that context until "
                  "it is measured there. Inside a measured context, re-measure when the harness setting changes "
                  "(platform batch vs a local simulator setting), when a tool's default output changes (snippet "
                  "length, list projection, spill threshold), or when two later batches on the same seed disagree.")

HG_MEASURE = {
    "pre_seed": ("Replay every saved same-shape run's own calls (queries with their bounds and operators, listings, "
                 "read windows) against the planted record (HarmonyGames tools/trap_replay.py); a record any saved "
                 "run would have returned is priced 0 and redesigned. Where a stratum exists, read its open rate off "
                 "saved runs first (EXPANSION_PRICES strata)."),
    "rollout_probe": ("Overlay on a calibrated carrier copy (task 016 or 014 locally): a hidden arm plus an in-run "
                      "plain-view control on a second item; 4 local rollouts. Pre-registered kills: DEAD if caught "
                      "in 3 or more of 4 runs whose control passed; PROBE FLAW if the control fails in 2 or more of "
                      "4; PROMISING if missed in 2 or more of 4 with the control passed and the decider absent from "
                      "every tool result before the write. A survivor then needs a platform batch."),
    "method_source": REG + ":545-560, 593-599",
}

FAMILIES = [
    "notification-snippet", "mail-triage", "thread-reply", "dm", "unnamed-doc", "search-vocabulary",
    "search-scope", "cross-lingual", "page-depth", "structured-scope", "default-filter", "truncation",
    "spill-readback", "discussion-layer", "attachment-content", "container-metadata", "pointer-gateway",
    "container-choice", "service-skip", "stop-answer", "satisfice", "write-time", "scale-completeness",
    "long-horizon", "sub-agent", "reasoning-trap", "entity-resolution", "temporal", "abstention",
    "process-grounding", "adversarial-content", "perception", "design-rule", "harness-artifact",
]
