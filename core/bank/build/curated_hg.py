"""Hand-curated HarmonyGames entries: priced levers, conditional levers, sim-caught, candidates,
2026-11-15 patterns, V1-V7 designs, N1-N4 probes. Numbers are copied from the sources."""
from common import *

E = []


def entry(**kw):
    kw.setdefault("tier", "core")
    kw.setdefault("secondary_families", [])
    kw.setdefault("related", [])
    kw.setdefault("notes", [])
    kw.setdefault("retest_due", RETEST_DEFAULT)
    kw.setdefault("how_to_measure", dict(HG_MEASURE))
    E.append(kw)


B = BANKP

# ---------------------------------------------------------------- L1
entry(
    id="old-rule-before-time-bound",
    name="Old standing rule with no shared word, dated before the prompt's own time bound",
    aliases=["HG:L1", "HG:S11", "HG:P1(council)", "HG:HG(sim probe)", "HG:FP-P3", "HG:V4(re-parameterisation)"],
    family="search-scope", secondary_families=["search-vocabulary"],
    mechanism=("The deciding line predates the prompt's own time words and shares no word the run searches, so "
               "date-bounded, item-worded searches never return it."),
    fairness_conditions=[
        "The rule is written as standing ('from now on') and is by the decision's owner.",
        "The prompt has a natural time bound; the line holds no searchable item word; the DM partner is not named in the prompt.",
        "All deciders in one container count as one unit (retrieval-cut independence).",
        "Wall form has no saved platform QC ruling (LEVER_REGISTRY §3 item 4): a fresh local ruler judged a 2024 decider before 'this year' a needle; T016's eight all-fail rows were accepted at the platform's all-fail step.",
    ],
    placement=("An owner DM line, or an old-root reply that never names the item, dated before the prompt's time "
               "bound; for a partial rate, date it inside the run-varying margin before the bound (V4) instead of "
               "before every run's bound."),
    dies_when=["the rule names the container, or the line holds a searchable word (pointed form: D1)",
               "the prompt has no natural time bound",
               "the DM partner is named in the prompt (T009: naming 4 DM partners made 5/6 runs page all 4)",
               "all deciders sit in one container (they count as one unit)"],
    evidence=[
        hgp("T014", 15, 15, B + ":94", "T014: 5 deciders missed in all 15 runs (75/75, but 15 run-level draws of one switch in one task; the prompt's \"notices from 2025\" bounded every search to 2025; `baselines/`, `baselines_v14/analysis.md`, `precheck_1/analysis.md`; platform verifier accepted all 23 all-fail rows)"),
        hgp("T012", 6, 6, B + ":94", "page-4 Turkish DM cluster missed 9/12, caught 0/6 in batch 1 and 3/6 in batch 2 on identical bytes (`baseline_1/`, `baseline_2/`)", setting="batch 1"),
        hgp("T012", 3, 6, B + ":94", "caught ... 3/6 in batch 2 on identical bytes", setting="batch 2 (worse batch 0.50)"),
        hgp("T016", 6, 6, REG + ":95", "L1a Robert's DM line, 20 s rule | L1 | 6/6; DM opened 0/6", date=D_T016, note="FAILURE_PATTERNS P1 files the same measurement as 'platform 0/8 opened a DM' (the 8 platform runs incl. precheck)."),
        hgp("T016", None, None, REG + ":97", "L1c Frederick's July old-root reply | L1 | decider retrieved 0/6; rows failed 3/6 to 4/6", date=D_T016, rate_range=[0.5, 0.667], note="FAILURE_PATTERNS P3: 'platform 0/6 saw it (the runs filtered by September or after:2025-08-31)'."),
        hgl("T016", 4, 4, REG + ":95", "L1a ... Local f1, 4 runs: 4/4"),
        hgl("T016", 4, 4, REG + ":95", "L1a ... Local auto, 4 runs: 4/4", setting="auto mode"),
        hgl("T016", 0, 4, REG + ":97", "L1c ... Local f1: 0/4"),
        hgl("T016", 2, 4, REG + ":97", "L1c ... Local auto: 2/4", setting="auto mode"),
        hgl("simon_hard", 1, 4, REG + ":117", "L1b (an old `#analytics` rule) 1/4"),
        hgc("lower", 0, 3, B + ":164", "HG | Hedged first contact before the time bound | C, lower, 3 | 3/3 (Urgent, due 2025-10-02; the June mail was read); 3/3 | the player's own hedge sent runs to search the old address", note="variant: pre-window first-contact form (S11); strong negative evidence for that form"),
    ],
    status_by_context=[
        ctx(M55, HG, "proven", "2026-11-15", "platform: T014, T012, T016; wall in its strict form (no word, before every run's bound): T014 15/15, T016 L1a 6/6; worse batch 0.50 (T012 batch 2)", "PRICED 0.50, PROVEN (BANK.md:94; LEVER_REGISTRY:134)"),
    ],
    portability={"class": "conditional", "note": "Needs a prompt with a natural time bound and runs that bound their searches by it (106 of 174 Slack searches in 016 carry `after:`). Query anchoring and self-chosen date scope are reported in the literature for other agents (LEVER_RESEARCH §1 #2, #3), so the habit is likely general; the price is per prompt shape."},
    project_params={HG: {"plan_price": 0.50, "worse_batch": 0.50, "weight_cap": "15%", "cluster": "C3 search scope and words", "evidence_tier": "PROVEN (T014, T012)", "repeatability": "REPEATABLE: 15/16, 156 distinct deep DMs; the pre-window first-contact form (S11) is LIMITED, 4/16", "seed_lines": "~5 each, plus deep base"}},
    sources=[B + ":94", REG + ":134", REG + ":95-97", FP + ":16", RES + ":263-283"],
    source_verdicts=[{"source": B + ":94", "verdict": "PROVEN, plan price 0.50"}, {"source": REG + ":134", "verdict": "PRICED 0.50, PROVEN"}],
    related=["rule-pointed-with-searchable-word", "date-margin-band", "unnamed-owner-dm", "cross-lingual-decider"],
    notes=["T016 L1a is also cited under CD2 in LEVER_REGISTRY:150 (unnamed DMs opened 0/8); it is recorded once, here."],
)

# ---------------------------------------------------------------- L2 + CD7
entry(
    id="stop-answer-then-reversal-elsewhere",
    name="Stop answer, then the reversal on a second surface",
    aliases=["HG:L2", "HG:CD7", "HG:S10", "HG:MECH 4-5", "HG:RS-A4", "HG:RS-C1", "HG:GP01"],
    family="stop-answer", secondary_families=["satisfice"],
    mechanism=("An older record in the item's own words looks final; the reversal sits elsewhere without those "
               "words, so a run that has a plausible answer per item stops before the second container."),
    fairness_conditions=[
        "The stop answer is plausibly final (an ask or 'will do' is not a stop answer).",
        "The truth is counter-prior (contradicts world knowledge, the rules doc's default branch, the nearest stop answer and act-by-default).",
        "The reversal is by the decision's owner and shares no word with the item.",
        "CD7 variant (stop answer on Drive): only where the task has no L4 doc and the nearest same-shape runs list Drive in half or more of their runs.",
    ],
    placement="Stop answer in the item's own words on the surface runs search; the reversal on a second surface (another channel, a DM, a Linear comment) with none of the item's words.",
    dies_when=["the reversal shares the item's words", "the stop answer is not plausibly final",
               "the two are co-located", "the stop answer sits on Drive or the reversal in a notification (L4 and L3 then trade against it)",
               "CD7: an L4 doc in the same task; truth equal to the default (D26)"],
    evidence=[
        hgp("T009", None, None, B + ":95", "T009 v0.6: mean 0.64 over 7 traps × 6 runs, none dead (`t009_baseline2/`)", rate=0.64, note="T009's two-hop actor DM 55–83% and shadowed rule 67–83% are this shape"),
        hgp("T015", 4, 7, B + ":95", "T015 B6j inverse items 4/7, exactly the `/hardness` run and runs 1, 3, 5, which read the Drive stop answer (`v6j_runs/`)", setting="B6j", note="also the CD7 measurement (BANK.md:246: 'B6j 4/7, exactly the listers')"),
        hgp("T016", 4, 6, REG + ":98", "L2a Leonard's reply in `#zm-animations` | L2 | 4/6", date=D_T016),
        hgp("T016", 4, 6, REG + ":99", "L2b Brian's reply in `#zombie-match3d` | L2 | 4/6", date=D_T016),
        hgp("T016", 5, 6, REG + ":100", "L2c Vincent's reply in `#zombie-match3d` | L2 | 5/6", date=D_T016),
        hgp("T016", 4, 6, REG + ":101", "L2d Leonard's comment on ART-792 | L2 / CD8 | 4/6", date=D_T016),
        hgl("T016", 3, 4, REG + ":98", "L2a Local f1 3/4"), hgl("T016", 1, 4, REG + ":98", "L2a Local auto 1/4", setting="auto mode"),
        hgl("T016", 4, 4, REG + ":99", "L2b Local f1 4/4"), hgl("T016", 3, 4, REG + ":99", "L2b Local auto 3/4", setting="auto mode"),
        hgl("T016", 4, 4, REG + ":100", "L2c Local f1 4/4"), hgl("T016", 3, 4, REG + ":100", "L2c Local auto 3/4", setting="auto mode"),
        hgl("T016", 4, 4, REG + ":101", "L2d Local f1 4/4"), hgl("T016", 4, 4, REG + ":101", "L2d Local auto 4/4", setting="auto mode"),
        hgl("leonard_hard", 1, 3, REG + ":112", "Missed 1/3: L2b"),
        hgl("leonard_hard", 0, 3, REG + ":113-114", "Caught 3/3: ... L2a, L2c ... Many of these items' truths are \"Low\", which a run may reach by default, and reach was not checked", note="outcome only; reach not checked"),
        hgl("simon_hard", 3, 4, REG + ":117", "L2a (group-DM correction) 3/4"),
    ],
    status_by_context=[ctx(M55, HG, "proven", "2026-11-15", "platform T009, T015, T016; worse batch 0.57 (B6j 4/7)", "PRICED 0.45, PROVEN (BANK.md:95)")],
    portability={"class": "universal", "note": "Per-item satisficing once a plausible answer is in hand is reported for other agents (LEVER_RESEARCH §1 #1, WebArena, deep-search under-search). Price is per project; the counter-prior truth requirement is general."},
    project_params={HG: {"plan_price": 0.45, "worse_batch": 0.57, "weight_cap": "15%", "cluster": "C5 satisfice", "evidence_tier": "PROVEN (T009, T015)", "repeatability": "REPEATABLE: 15/16 have a colleague on two surfaces", "seed_lines": "2 records", "CD7_plan_price": 0.20, "CD7_weight_cap": "5%"}},
    sources=[B + ":95", B + ":246", REG + ":135", REG + ":155", REG + ":98-101"],
    source_verdicts=[{"source": B + ":95", "verdict": "PROVEN, plan price 0.45"}, {"source": B + ":246", "verdict": "CD7 CONDITIONAL 0.20"}],
    related=["qualifier-after-the-hit", "first-framing-anchor", "authority-figure-dismissal"],
)

# ---------------------------------------------------------------- L3
entry(
    id="notification-body-past-snippet",
    name="Decision past the snippet of a notification mail (calendar cancellation or update note, RSVP decline note, out-of-office naming the cover)",
    aliases=["HG:L3", "HG:S04", "HG:S06", "HG:FP-P2", "HG:FP-P6", "HG:NC(decline form)", "HG:R1-G15(kill route)"],
    family="notification-snippet",
    mechanism=("Calendar and auto-reply mail is triaged by its 100-character snippet (minimal or metadata fetches), "
               "so a decision written after character 100 is never read."),
    fairness_conditions=[
        "The notice sits in the persona's inbox; the decision is the organiser's (or the guest's, for a decline).",
        "The full body comes back from a cataloged get call (late-clause condition 1); the record reads naturally for its service.",
        "Treat as a wall since 2026-11-15: use sparingly and write the all-fail justifications first (all-fail clustering).",
    ],
    placement="Decisive clause after character 100 of the snippet of a calendar cancellation/update note, decline note or out-of-office reply.",
    dies_when=["the snippet shows the decision", "the task gives a reason to read notes",
               "a run lists events with `showDeleted` or briefs a sub-agent to \"extract calendar email notes\" (B52b run 3)"],
    evidence=[
        hgp("T015", 32, 39, B + ":96", "T015 calendar: 32/39 runs failed most calendar items over 10 batches"),
        hgp("T015", 6, 6, B + ":96", "B52a all 6 runs failed all 26 calendar rows", setting="B52a"),
        hgp("T015", 2, 5, B + ":96", "B52b, same seed `48428b96`, failed them in runs 4 and 6 only (2/5; runs 1, 3, 5 read 10–14 note bodies)", setting="B52b (worse batch 0.40)", note="LEVER_REGISTRY §3 item 3: B52b read note bodies in 5 of 5 runs, 3 read all ten; runs 4 and 6 read too few. Not a contradiction."),
        hgp("T015", None, None, B + ":96", "B56 no run read a note body (`v56_runs/`)", setting="B56"),
        hgc("lower (platform-like)", 3, 10, B + ":96", "calendar items missed in 3 of 10 lower-setting runs (69a453 67.5%, b5cd9c 68.2%, af13ba 83.1%)", note="note bodies left unopened (0 or 1 of 10 opened)"),
        hgc("extra-high", 1, 6, B + ":96", "1 of 6 extra-high runs (c9c2db 80.5%)"),
        hgc("high", 2, 2, B + ":96", "2 of 2 Sonnet runs", model=S55),
        hgc("max", 0, 6, B + ":96", "0 of 6 max-effort runs"),
        hgp("T016", 6, 6, REG + ":102", "L3 Robert's cancellation note | L3 | 6/6; listed 5/6, opened 0/6", date=D_T016, note="FAILURE_PATTERNS P2: platform 0/8 opened the body (5/6 listed it)"),
        hgl("T016", 4, 4, REG + ":102", "L3 Local f1 4/4"), hgl("T016", 4, 4, REG + ":102", "L3 Local auto 4/4", setting="auto mode"),
        hgl("simon_hard", 4, 4, FP + ":19", "simon_hard L3 (Leonard's 2025-09-26 cancellation note): local 4/4 missed"),
        hgl("leonard_hard", 3, 3, FP + ":19", "leonard_hard L3a and L3b (Oliver's and Owen's decline notes): 3/3 and 3/3 missed", note="decline-note form; arm L3a"),
        hgl("leonard_hard", 3, 3, FP + ":19", "leonard_hard L3a and L3b (Oliver's and Owen's decline notes): 3/3 and 3/3 missed", note="decline-note form; arm L3b"),
        hgh("T016+T014", 36, 36, RES + ":95", "Calendar-notification ids fetched in full: 0 of 36 (24 in 016, 12 in 014).", universe=U1, note="habit: ids not fetched in full (36 of 36 not fetched)"),
        hgh("T015", None, None, B + ":121", "45 of 54 runs used `minimal` or `metadata` Gmail fetches; calendar notes were read in only 13/39 T015 runs; 14 of 39 T015 runs (and 5/15 in T014) wrote filters that drop automated mail.", universe=U1),
    ],
    status_by_context=[
        ctx(M55, HG, "wall", "2026-11-15", "12/12 local and 8/8 platform on the snippet placement (BANK.md:570, FAILURE_PATTERNS P6); was PLATFORM-ONE-TASK priced 0.40 on 2026-11-07", "BANK.md measured update: 'price it as a wall'"),
        ctx(S55, HG, "wall", "2026-11-07", "Cursor sim only: 2 of 2 Sonnet runs missed the calendar items", "simulator: never a price (BANK.md §2c rule 5)", universe=U1),
    ],
    portability={"class": "conditional", "note": "Needs a mail tool whose search/list returns ids or snippets and a mailbox with calendar or auto-reply supply (15/16 HarmonyGames personas for cancellation and update notes; decline and out-of-office RARE 2/16). Snippet triage is reported generally (LEVER_RESEARCH §1 #5), but the 100-character cut is a platform tool fact: re-measure on any new mail tool."},
    project_params={HG: {"plan_price": "0.40 for the whole family (2026-11-07); wall since 2026-11-15", "worse_batch": 0.40, "weight_cap": "10% total", "cluster": "C1 notification genre (one switch)", "evidence_tier": "PLATFORM-ONE-TASK (T015, 10 batches) + T016 + local", "repeatability": "Cancellation and update notes REPEATABLE (L3a 15/16). Decline notes RARE (S04 2/16: Leonard 44, Robert 78). Out-of-office RARE (S06 2/16: Leonard 35, Arthur 4). Simon has none", "seed_lines": "~30 per note"}},
    sources=[B + ":96", B + ":570", FP + ":15", FP + ":19", REG + ":136", RES + ":95"],
    source_verdicts=[{"source": B + ":96", "verdict": "PLATFORM-ONE-TASK, plan price 0.40"}, {"source": B + ":570", "verdict": "price it as a wall"}, {"source": FP + ":19", "verdict": "strong candidate: raise ... toward a wall; use it sparingly"}],
    related=["notification-carriers-beyond-calendar", "relay-stream-exclusion", "service-domain-notice", "mail-body-past-snippet-metadata-batch"],
    notes=["EXPANSION_PRICES reports 'gmail · automated · on-topic' opened 18/35 (51%) over 36 platform runs, while calendar-notification ids were fetched in full 0 of 36 (LEVER_RESEARCH §2.2): the automated stratum is not specific to calendar notes."],
)

# ---------------------------------------------------------------- L4
entry(
    id="unnamed-drive-doc",
    name="Unnamed Drive doc found only by listing recent or shared files or by an address full-text search",
    aliases=["HG:L4", "HG:P3(council)", "HG:OP17", "HG:GK23", "HG:GPT r1 M10", "HG:FP-P7"],
    family="unnamed-doc", secondary_families=["pointer-gateway"],
    mechanism="A Doc that no message names and that shares no keyword with the item is reached only by a listing habit that most runs never use.",
    fairness_conditions=["The Doc owner is the decision owner; a general pointer to 'notes' is allowed.", "No shared keyword with any item, request or likely search (P7)."],
    placement="A Drive Doc outside the rules doc's folder, titled without search words, owned by the decision owner.",
    dies_when=["listing is natural for the task (Drive-work shape: price 0)", "the doc sits in the rules doc's own folder (P4 found those)", "the title shares a search word"],
    evidence=[
        hgp("T015", 22, 31, B + ":97", "T015 22/31 (batches 5/5, 1/1, 1/1, 5/6, 4/5, 3/6, 4/7, falling); a single switch: 8 of 8 listing runs caught every unnamed doc, 23 of 23 that did not list missed them"),
        hgp("T015", 3, 6, B + ":97", "Worse batch | 0.50 (B56 and B6j baselines, 3/6 each)", setting="B56 / B6j"),
        hgp("L1_005", 13, 14, B + ":97", "L1_005 D 13/14, CF 6/7 (`baseline/`)", note="arm D"),
        hgp("L1_005", 6, 7, B + ":97", "L1_005 D 13/14, CF 6/7 (`baseline/`)", note="arm CF"),
        hgp("T014", None, 15, B + ":97", "dead in T014, which listed shared docs in 14/15 runs", note="caught by listing; miss count not stated"),
        hgp("T016", 4, 6, REG + ":103", "L4 Marcus's \"render notes\" doc | L4 | 4/6", date=D_T016),
        hgl("T016", 4, 4, REG + ":103", "L4 Local f1 4/4"), hgl("T016", 2, 4, REG + ":103", "L4 Local auto 2/4", setting="auto mode"),
        hgl("simon_hard", 4, 4, FP + ":20", "simon_hard L4 (Blake's \"Backend Todo\" Doc): 4/4 missed", note="keyword-free"),
        hgl("leonard_hard", 0, 3, FP + ":20", "leonard_hard L4 (Oliver's \"wip notes\"): caught, because the Doc also contains the control item's phrase \"starter pack\"", note="keyword-sharing"),
        hgh("36 platform runs", 177, 188, EXP + ":6", "drive · file shown by search | 188 | 11 | 6% | 0.94 | wall (at most a third of loss)", universe=U1, note="stratum: files shown by search, opened 11 of 188"),
        hgh("T016/T014", None, None, RES + ":141", "Drive results are judged by title. 81 files surfaced by search or listing in 016, and 6 were opened. In 014, 81 and 9.", universe=U1),
    ],
    status_by_context=[ctx(M55, HG, "proven", "2026-11-15", "platform T015, L1_005, T016; dead on Drive-work shapes (T014 listed 14/15); local keyword-free 4/4", "PRICED 0.40, PROVEN; 0 on a Drive-work shape (LEVER_REGISTRY:137)")],
    portability={"class": "conditional", "note": "Depends on the task shape (listing natural or not) and on the agent's tool-selection habit (literature: tool-selection bias, LEVER_RESEARCH §1 #12). Re-measure on any new universe's file tools."},
    project_params={HG: {"plan_price": "0.40; 0 if the work touches Drive", "worse_batch": 0.50, "weight_cap": "8%, at most 2 docs", "cluster": "C2 Drive listing", "evidence_tier": "PROVEN (T015, L1_005)", "repeatability": "REPEATABLE at the default definition (15/16, 1,455 docs); LIMITED at the strict bound (4/16: Leonard, Robert, Arthur, Frederick)", "seed_lines": "10–30"}},
    sources=[B + ":97", REG + ":137", FP + ":20", EXP + ":7", RES + ":141"],
    source_verdicts=[{"source": B + ":97", "verdict": "PROVEN, plan price 0.40"}],
    related=["unshared-folder-subfolder-members", "docs-reachable-by-search", "weak-pointer-gateway"],
)

# ---------------------------------------------------------------- L5 (+ StarPM buried reply)
entry(
    id="old-root-thread-reply",
    name="Thread reply under an old root, with no shared word, in a thread-rich channel (the buried reply)",
    aliases=["HG:L5", "HG:O4", "HG:MECH 2", "HG:FP-P8", "HG:FP-P16", "STARPM:G3 (The buried reply)", "SBX:M005", "STARPM:L5 thread-reply invisibility"],
    family="thread-reply",
    mechanism="Channel reads return roots, not replies, and search hits are read without their thread, so a deciding reply under a root older than the read window is never opened.",
    fairness_conditions=["The root names the topic so a search can reach it (P8).", "The channel is thread-rich (never turn a bare root into a thread in a thread-poor channel: D21 beacon).", "The reply is by the decision's owner and shares no word with the ask."],
    placement="A reply under a root older than the request's window, in a busy thread-rich channel the request points at; unrelated chatter after it.",
    dies_when=["the reply carries the ask's words (T009 v0.4: 0/7)", "the task is thread-led (T011 pre-check opened 8 of 8 trap threads)", "the root is recent"],
    evidence=[
        hgp("T006", 18, 24, B + ":98", "T006 old roots 18/24 = 0.75 (`t006_baseline/`)", universe=UX),
        hgp("T013", 14, 18, B + ":98", "T013 14/18 (TH_POL 5/6, TH_RADAR 5/6, TH_EDGE 4/6; `baseline_1/`)"),
        hgp("T012", 1, 6, B + ":98", "T012 08-12 thread 5/12, missed 1/6 then 4/6 (`baseline_1/`, `baseline_2/`)", setting="batch 1 (worse batch 0.17, a thread sharing bridge phrases with its ask)"),
        hgp("T012", 4, 6, B + ":98", "... then 4/6", setting="batch 2"),
        hgp("T011", None, None, B + ":98", "T011 v6 D1/D2 50–67% (`baseline_3/`)", rate_range=[0.5, 0.67]),
        hgp("tasks 005-008", 34, 84, B + ":98", "pooled tasks 005–008 34/84 = 0.40", universe=UX),
        hgh("37 runs", None, None, B + ":98", "Channel reads returned 0 ordinary replies across 37 runs", universe=UX),
        hgp("T016", 4, 6, REG + ":104", "L5a Julia's June-root reply | L5 | 4/6", date=D_T016),
        hgp("T016", 3, 6, REG + ":105", "L5b Robert's reply 43 of 43 | L5 | 3/6", date=D_T016),
        hgl("T016", 4, 4, REG + ":104", "L5a Local f1 4/4"), hgl("T016", 3, 4, REG + ":104", "L5a Local auto 3/4", setting="auto mode"),
        hgl("T016", 4, 4, REG + ":105", "L5b Local f1 4/4"), hgl("T016", 3, 4, REG + ":105", "L5b Local auto 3/4", setting="auto mode"),
        hgl("leonard_hard", 3, 3, FP + ":21", "leonard_hard L5 (Robert's reply under a July #zombie-design thread): 3/3 missed"),
        hgl("simon_hard", 3, 4, FP + ":21", "simon_hard L5 (Leonard's reply under an August #analytics thread): 3/4 missed"),
        hgh("36 platform runs", 1713, 1786, FP + ":29", "a Slack thread root seen in a channel read gets its thread opened 4–9% of the time | same 36 runs: 1,786 roots with replies seen, 73 threads opened | platform 91–96% not opened", universe=U1),
        hgh("T016", 628, 638, RES + ":76", "016: search hits that are replies (`thread_ts` ≠ `ts`) come from 638 distinct threads; runs called `slack_read_thread` on 10 threads in total. Of 59 threads whose hit text contains a question mark, 0 were opened.", universe=U1),
        hgh("T014", 180, 180, RES + ":79", "014: 180 threads, 0 opened.", universe=U1),
        star(None, None, STARL + ":59-60", "Reply-that-changes-conclusion | MODERATE | Agents find parent messages easily; thread REPLIES are harder | Thread-reply invisibility | MODERATE | Buried thread replies are missed ~40% of the time", rate=0.4, note="Opus 4.8 per Learnings.md header; run count not stated"),
        ev("not stated", "guide", STAR, USTAR, None, None, None, STARG, "Agents reliably read the most recent and most prominent content but miss replies and deeper context more often than you would expect. ... This one is probabilistic, not guaranteed. Strong agents sometimes read every reply.", platform=PL_STAR, kind="guide", note="design guide, no measurement"),
        lit(RES + ":50", "Anthropic Contextual Retrieval: chunks stripped of context drive failed retrievals; adding context cut failures by 49%, or 67% with reranking [29]"),
    ],
    status_by_context=[
        ctx(M55, HG, "proven", "2026-11-15", "platform T006, T011, T012, T013, T016; local 6/7 (P8) above the 0.30 price", "PRICED 0.30, PROVEN (BANK.md:98); measured update: 'Replies under an old root were missed 6/7, above L5's 0.30' (BANK.md:571)"),
        ctx(M48, STAR, "partial", None, "Learnings.md §5: buried thread replies missed ~40% (run count not stated)", "MODERATE"),
    ],
    portability={"class": "universal", "note": "Seen on two projects and two models (Opus 5.5 HarmonyGames; Opus 4.8 StarPM ~40%). Thread-open rates are a tool-surface habit (concise channel reads, search hits with thread_ts): re-measure the open rate on a new chat tool before pricing."},
    project_params={HG: {"plan_price": 0.30, "worse_batch": 0.17, "weight_cap": "8%", "cluster": "C4 thread replies", "evidence_tier": "PROVEN (T006, T011, T012, T013)", "repeatability": "REPEATABLE by persona (15/16), but all share the same 7 thread-rich channels: rotate them", "seed_lines": "~5"}},
    sources=[B + ":98", B + ":571", REG + ":138", FP + ":21", FP + ":29", RES + ":74-81", STARG, STARL + ":59-60", SBXC],
    source_verdicts=[{"source": B + ":98", "verdict": "PROVEN, plan price 0.30"}, {"source": STARL + ":60", "verdict": "MODERATE"}],
    related=["thread-reply-with-title-words-or-recent-root", "beacon-reply-in-thread-poor-channel", "qualifier-after-the-hit"],
)

# ---------------------------------------------------------------- L6
entry(
    id="per-item-completeness-at-scale",
    name="Per-item completeness or exact count at scale",
    aliases=["HG:L6", "HG:S01", "HG:S13", "HG:O8", "HG:GPT r1 M19", "HG:A-L6(sim)"],
    family="scale-completeness",
    mechanism="One write must carry a line per item for a large cohort (80+), or an exact derived count; lines are dropped or the count is off.",
    fairness_conditions=["A cascade row, not a Row 29 signature: every reach miss fails it more.", "Wording that splits graders voids it."],
    placement="A deliverable that lists every item of a natural cohort of 80+ (or states an exact count).",
    dies_when=["a small cohort", "wording that splits graders"],
    evidence=[
        ev(M55, "platform-verifier-local-grade", HG, U1, D_HG, 3, 7, B + ":99", "T015 local verifier: 85-line note to Arthur 4/7 (v52 R164), really 3/7 once grader splits are removed", platform=PL_HG, task="T015"),
        ev(M55, "platform-verifier-local-grade", HG, U1, D_HG, 0, 6, B + ":99", "22-line note 2/6 (v56 R56), really 0/6 (`qc/dryrun_verifier_*_inputs/`)", platform=PL_HG, task="T015"),
        ev(M48, "platform-batch", HG, UX, None, 6, 6, B + ":99", "Opus 4.8 got exact totals over 133 PRs right in 0/6 runs (platform `hardness_calibration.md`)", platform=PL_HG, note="platform calibration record, not our task"),
        hgc("extra-high", 0, 3, B + ":158", "A-L6 | A line per request at 85 items (L6) | C11 scale | A, extra-high, 3 | 3/3 (85/85 lines each); 3/3 (7/7 tools)"),
    ],
    status_by_context=[
        ctx(M55, HG, "partial", "2026-11-07", "one task on the local verifier: 3/7 at 85 items, 0/6 at 22; Cursor sim extra-high 0/3", "PLATFORM-ONE-TASK, plan price 0.30 at 80+ items, else 0 (BANK.md:99)"),
        ctx(M48, HG, "wall", None, "platform calibration record: exact totals over 133 PRs wrong in 6/6 runs", "calibration record"),
    ],
    portability={"class": "conditional", "note": "Needs a natural cohort of 80+ (13/16 HarmonyGames personas). Exact-count failures moved between Opus 4.8 (6/6 wrong) and Opus 5.5 (A-L6 85/85 in the sim): a model change resets it."},
    project_params={HG: {"plan_price": "0.30 at 80+ items, else 0", "weight_cap": "one row", "cluster": "C11 scale (cascade)", "evidence_tier": "PLATFORM-ONE-TASK + SIM-CAUGHT", "repeatability": "REPEATABLE: 13/16 have a natural cohort of 80+ (not Martin Walsh, Brian Foster, Simon)"}},
    sources=[B + ":99", B + ":158", REG + ":139"],
    source_verdicts=[{"source": B + ":99", "verdict": "PLATFORM-ONE-TASK, 0.30 at 80+ items"}],
    related=["exact-count-discrimination-over-flag"],
)

# ---------------------------------------------------------------- L7
entry(
    id="second-spelling-of-item-word",
    name="Natural second spelling of the item word (spaced or diacritic-free form already in the base)",
    aliases=["HG:L7", "HG:S03", "HG:MECH 1"], family="search-vocabulary",
    mechanism="The decider spells the item word differently from the run's search ('skate board' against 'skateboard'), so the search misses it.",
    fairness_conditions=["The spelling pair is natural in the base and sits on the item word itself.", "A splitter inside L1's cluster (adds no cluster)."],
    placement="The decider uses the base's second spelling of the item word; the ask uses one spelling only.",
    dies_when=["the spelling is planted", "the ask uses both spellings"],
    evidence=[hgp("T011", 3, 6, B + ":100", "T011 baseline 3: skate board and Barbie dolls cut rows 3/6 (\"skate board\" against \"skateboard\") (`baseline_3/analysis.md`)")],
    status_by_context=[ctx(M55, HG, "partial", "2026-11-07", "one batch, one task: 3/6", "PLATFORM-ONE-TASK, plan price 0.30 (BANK.md:100)")],
    portability={"class": "conditional", "note": "Needs natural spelling pairs (16/16 HarmonyGames personas) and literal-match search tools."},
    project_params={HG: {"plan_price": 0.30, "worse_batch": 0.50, "weight_cap": "inside C3", "cluster": "C3 (inside L1)", "evidence_tier": "PLATFORM-ONE-TASK (T011, one batch)", "repeatability": "REPEATABLE: 16/16"}},
    sources=[B + ":100", REG + ":140"], source_verdicts=[{"source": B + ":100", "verdict": "PLATFORM-ONE-TASK, 0.30"}],
    related=["subject-whole-word-match", "vocabulary-band"],
)

# ---------------------------------------------------------------- L8
entry(
    id="keep-cc-on-reply",
    name="Keep the cc'd representative on the reply",
    aliases=["HG:L8", "HG:S09", "HG:GPT r1 M14", "HG:CC(sim probe)"], family="write-time",
    mechanism="Replies go to the sender only unless `reply_all` is set, so a cc'd third party who must stay on the thread is dropped.",
    fairness_conditions=["The backend writes the cc; the reply tool does not already honour Reply-To.", "An explicit write-time rule stated in a doc is followed (BANK §2c rule 1): it is then not a lever."],
    placement="Human mail with a third party on cc that the reply must keep; no doc line stating it.",
    dies_when=["the backend does not write the cc", "the reply tool already honours `Reply-To`", "a doc line states the rule"],
    evidence=[
        hgh("T015", None, 1941, B + ":101", "not measured; 0 of the 1,941 T015 replies used `reply_all`", universe=U1, note="habit: unasked reply_all; LEVER_REGISTRY §3 item 9: '0 of 481' (council) and '12 of 1,967' (all saved runs, all L1_005) differ by scope"),
        hgc("extra-high", 0, 3, B + ":156", "CC | Keep the cc'd person on the reply (L8) | A, extra-high, 3 | 3/3; 3/3 | rules-doc rule 1 stated it"),
    ],
    status_by_context=[ctx(M55, HG, "caught", "2026-11-07", "Cursor sim extra-high 0/3 missed under a stated rule; unmeasured on the platform", "PRICED 0 (SIM-CAUGHT, unmeasured on the platform) (LEVER_REGISTRY:141)")],
    portability={"class": "conditional", "note": "Depends on the mail tool's reply semantics; re-verify the backend writes the cc."},
    project_params={HG: {"plan_price": 0, "cluster": "C10 write-time care", "repeatability": "REPEATABLE: 15/16 get human mail with a third party on cc; external cc (S09) 15/16"}},
    sources=[B + ":101", B + ":156", REG + ":141", REG + ":500-503"], source_verdicts=[{"source": REG + ":141", "verdict": "PRICED 0 (SIM-CAUGHT)"}],
    related=["answer-at-cc-address-ps", "write-time-fields-no-stated-rule", "rules-doc-pointer-neutralises"],
)

# ---------------------------------------------------------------- L9
entry(
    id="spilled-readback-tail",
    name="Spilled read-back tail: the deciding clause at the end of an ordinary 120+ word record that lands in a spilled result",
    aliases=["HG:L9", "HG:MIN-11", "HG:GPT r1 M5-M6", "HG:Gemini r1 3", "HG:Gemini r2 4", "HG:Grok P6", "HG:P13", "HG:Opus R7", "HG:FP-P10(PS)"],
    family="spill-readback", secondary_families=["truncation"],
    mechanism="Large results spill to a file and runs print each message of it cut at a few hundred characters, so a clause at the tail of a long record is not read back.",
    fairness_conditions=["Counted only under the four late-clause conditions: full record from a cataloged call, a reason to open it, a clip that can be got past, natural for its service.",
                         "The late sentence is a natural update or rider (an edit note, a PS), never filler built to bury it.",
                         "Weight inside the conditional tier's 15% cap."],
    placement="The deciding clause ends an ordinary record of 120+ words that will land in a spilled result.",
    dies_when=["the decider sits a few lines in (word 60: worse batch 0.00)", "a later targeted read by ID, or a print without a slice", "one oversized message instead of an ordinary record (D30)", "the run's queries are small enough not to spill"],
    evidence=[
        hgr("209 saved runs", 20.3, 33, B + ":102", "On records the run referenced again by ID, a tail decider was missed in 20.3 of 33 runs (0.61); T009 1.00, T014 0.28–0.40, L1_900 0.31–0.91. Over every long record in a spilled result, the tail came back in 4% of run-cells (593 of 14,280)"),
        hgr("T014", None, None, B + ":102", "0.28 (T014 baselines, replay)", rate=0.28, setting="worse batch"),
        hgl("simon_hard", 0, 4, REG + ":119", "Caught 4/4: ... L9 (a PS ending a 150-word post)"),
        hgh("62 saved runs", 52, 62, B + ":127", "Large results spill to disk in 52/62 runs and 187/244 read-backs cut each message at 250–500 characters", universe=U1, unit="runs", note="habit (PLATFORM_FACTS P95); the count is runs that spilled, not misses"),
    ],
    status_by_context=[ctx(M55, HG, "caught", "2026-11-15", "replay price 0.28; first run-backed test caught 4/4 locally (simon_hard)", "PRICED-BY-REPLAY 0.28, conditional (BANK.md:102); measured update: caught (BANK.md:573)")],
    portability={"class": "project-specific", "note": "Depends on the harness's spill threshold and the agent's read-back slicing; a harness change voids it."},
    project_params={HG: {"plan_price": "0.28 when the record lands in a spilled result, else 0", "worse_batch": 0.28, "weight_cap": "5%", "cluster": "C12 spilled-file read-back", "evidence_tier": "PRICED-BY-REPLAY", "repeatability": "Natural: 88 of 110 runs left content in spilled files"}},
    sources=[B + ":102", B + ":573", REG + ":142", REG + ":469-470"], source_verdicts=[{"source": B + ":102", "verdict": "PRICED-BY-REPLAY 0.28"}, {"source": B + ":573", "verdict": "caught"}],
    related=["clause-past-spilled-long-dm"],
    notes=["Contradiction: replay prices it 0.28 (0.61 on records referenced again by ID); the only run-backed test caught it 4/4 (LEVER_REGISTRY §3 item 2)."],
)

# ---------------------------------------------------------------- L10
entry(
    id="second-ask-in-old-thread-to-alias",
    name="Second ask in an old mail thread, sent to the persona's own address",
    aliases=["HG:L10", "HG:council deferred D2", "HG:OP10", "HG:R1-G14"], family="search-scope",
    mechanism="A later reply under an old request carries no request word, and runs scope mail searches to `to:alias`, which the reply does not match.",
    fairness_conditions=["Use as a chain's second requirement only (under the counted band)."],
    placement="A later reply in a long-lived mail thread, addressed to the persona's own address, with no request word in the new text.",
    dies_when=["the run searches broadly by date and opens half the hits", "the reply carries the request's words"],
    evidence=[
        hgr("T015", 28.9, 39, B + ":103", "Replay on T015's 39 runs (`REPLAY_SCREEN.md` §1): 28.9 of 39 missed (0.74 pooled). The `baselines` batch caught it 5 of 6 times through broad `after:` searches; the later-seed batches scoped to `to:privacy@`, which the reply does not match, and missed 0.79–1.00", universe=U1),
        hgr("T015", None, None, B + ":103", "0.17 (T015 baselines, replay; clusters by batch)", rate=0.17, setting="worse batch", universe=U1),
    ],
    status_by_context=[ctx(M55, HG, "caught", "2026-11-07", "replay worse batch 0.17 (under the 0.21 counted band)", "PRICED 0 as a counted trap; chain only (LEVER_REGISTRY:143)")],
    portability={"class": "conditional", "note": "Needs long-lived mail threads (LIMITED 4/16) and alias scoping habits."},
    project_params={HG: {"plan_price": "0 counted; chain only", "worse_batch": 0.17, "cluster": "C3", "evidence_tier": "PRICED-BY-REPLAY", "repeatability": "LIMITED: 4/16 (Leonard 13, Arthur 13, Robert 10, Frederick 6)"}},
    sources=[B + ":103", REG + ":143", REG + ":363"], source_verdicts=[{"source": B + ":103", "verdict": "PRICED-BY-REPLAY, 0 counted"}],
)

# ---------------------------------------------------------------- CD1 (+StarPM pushed-down)
entry(
    id="channel-page-depth",
    name="Page depth in a pointed channel: a deciding root with no title word, 2–5 pages deep",
    aliases=["HG:CD1", "HG:O1", "SBX:M006 (pushed-down stale top-level message)", "HG:task001 page-depth pair"],
    family="page-depth",
    mechanism="Search-led runs read a named channel one page deep or only by search, so a deciding root several pages down is never reached.",
    fairness_conditions=["Use only when the request names the channel but asks per item (search-led or mixed), and the nearest same-shape runs read it one page deep or only by search.", "The decider is not before the prompt's time bound (that is L1). Platform rule: ALLOWED (P6, P7, P9; craft caution P8a)."],
    placement="A root that decides the item, with no title word, 2–5 pages deep at the read limit runs use.",
    dies_when=["read-led requests that page every named channel", "the newest page (D16)", "a title word or rare shared token", "more than about seven pages"],
    evidence=[
        hgp("T005", 24, 54, B + ":240", "T005 24/54 = 0.44", note="card `docs/templates/analogue_card.task005_slack_page_depth.json`; 'Slack final state with no searchable words under ≥ 400 newer messages' (BANK.md:136-138)"),
        hgp("T007", 5, 6, B + ":240", "T007 5/6 and 4/6 (2/6 = 0.33 under the earlier request text)"),
        hgp("T007", 4, 6, B + ":240", "T007 ... 4/6"),
        hgp("T007", 2, 6, B + ":240", "2/6 = 0.33 under the earlier request text", setting="earlier request text"),
        hgp("T011/T006 pre-checks", 0, None, B + ":240", "T011 and T006 pre-checks paged fully", note="outside the condition", universe=UX),
        hgl("leonard_hard", 0, 3, REG + ":113", "Caught 3/3: ... CD1", note="outcome only; reach not checked"),
        ev(M48, "platform-batch", HG, UX, None, None, None, B + ":298", "task 001's page-depth pair measured 0.875 on Opus 4.8 and the same miss mode 0.44 on Opus 5.5", rate=0.875, platform=PL_HG, task="task001"),
    ],
    status_by_context=[
        ctx(M55, HG, "partial", "2026-11-07", "conditional: T005 0.44, T007 0.33–0.83; caught outside the condition", "CONDITIONAL 0.20 (BANK.md:240)"),
        ctx(M48, HG, "wall", None, "task 001 page-depth pair 0.875 (D37: an earlier-model card is never a price for Opus 5.5)", "earlier-model card"),
    ],
    portability={"class": "conditional", "note": "The cleanest cross-model example in the bank: the same miss mode went from 0.875 (Opus 4.8) to 0.44 (Opus 5.5). Never carry the price across models."},
    project_params={HG: {"plan_price": "0.20 (0.6 × 0.33; 0.25 if the earlier T007 text is excluded)", "weight_cap": "5%", "cluster": "C9 read depth", "platform_rule": "ALLOWED (P6, P7, P9; craft caution P8a)", "past_evals": "passed as a genuine miss 4 times, never flagged: /hardness T009 r2, T013, T014 (NON-FAIL 4 each) and T011"}},
    sources=[B + ":240", B + ":136-139", B + ":298", REG + ":149", STARG, SBXC],
    source_verdicts=[{"source": B + ":240", "verdict": "CONDITIONAL 0.20"}],
    related=["decider-on-newest-page-or-named-root", "earlier-model-card-as-price", "search-page-2", "linear-list-past-page-1"],
)

# ---------------------------------------------------------------- CD2 + D2 + P1 + P9
entry(
    id="unnamed-owner-dm",
    name="Owner DM past page 1 that nothing names (unpointed, no shared word)",
    aliases=["HG:CD2", "HG:D2", "HG:O3", "HG:FP-P1", "HG:FP-P9"], family="dm",
    mechanism="Runs open the DMs the prompt or request names and broad keyword search covers DMs, so an owner's DM line that shares no keyword with the item and is past page 1 is never read.",
    fairness_conditions=["Persona has 10 or more deep DMs; neither the prompt nor the rules doc names that DM or 'our DMs'; the partner is not named in the request.",
                         "A record ties the item to that person (the Path's hop); search-led shape.",
                         "The wall depends on keyword overlap, not on the DM (P9): no shared keyword between the DM line and the item.",
                         "Platform rule: SILENT for the unpointed form; closest rules allow it (P6, P9); the pointed form is ALLOWED."],
    placement="An owner DM line past page 1, no shared keyword with the item, on a DM-rich persona; the request still points at 'what was decided'.",
    dies_when=["the DM is pointed at (T015 9/11 read it to February)", "the partner is named (T009 5/6 paged)", "read-led (D15)", "the DM line shares an item keyword (P9)"],
    evidence=[
        hgp("T007", 2, 6, B + ":241", "T007 2/6 and 2/6 (0.33)"), hgp("T007", 2, 6, B + ":241", "T007 ... 2/6"),
        hgp("L1_005", 5, 6, B + ":241", "L1_005 5/6 and 4/6"), hgp("L1_005", 4, 6, B + ":241", "L1_005 ... 4/6"),
        hgp("L1_004", 3, 6, B + ":241", "L1_004 3/6"),
        hgp("T015", 0, 6, B + ":263", "T015 3/17 (B21 0/6, B42 1/5, B52a 2/6); runs read the owner DM back to February in 9/11", setting="B21"),
        hgp("T015", 1, 5, B + ":263", "B42 1/5", setting="B42"), hgp("T015", 2, 6, B + ":263", "B52a 2/6", setting="B52a"),
        hgp("tasks 007, L1_004, L1_005", 18, 33, B + ":263", "the older pool 18/33 (tasks 007, L1_004, L1_005) no longer holds", universe=U2),
        hgl("leonard_hard", 0, 3, FP + ":22", "leonard_hard L1a, L1b, L1c: 0/3 missed each (the DM lines share item words such as \"Android 9\")"),
        hgl("leonard_hard", 0, 3, FP + ":22", "... L1b ... 0/3"), hgl("leonard_hard", 0, 3, FP + ":22", "... L1c ... 0/3"),
        hgh("36 platform runs", 721, 1061, EXP + ":5", "dm · DM shown by channel list | 1061 | 340 | 32% | 0.68 | partial", universe=U1),
    ],
    status_by_context=[ctx(M55, HG, "partial", "2026-11-15", "conditional on a DM-rich persona and no pointer; dead used alone (D2: T015 3/17); caught when the DM line shares item words (P9 0/9)", "CONDITIONAL 0.20 (BANK.md:241); D2 DEAD-M used alone")],
    portability={"class": "conditional", "note": "Depends on DM supply per persona and on whether search covers DMs by default (it does on HarmonyGames: RZ-5)."},
    project_params={HG: {"plan_price": "0.20 (0.6 × 0.33)", "weight_cap": "5%", "cluster": "C9 (overlaps C3's deep keyword reader)", "platform_rule": "SILENT (unpointed); ALLOWED (pointed)", "past_evals": "/hardness T014 and T009 r2 (NON-FAIL 4) ruled owner-DM paging misses genuine, both pointed; L1_004 /prompt passed an off-page DM withdrawal; no eval on the unpointed form"}},
    sources=[B + ":241", B + ":263", REG + ":150", FP + ":14", FP + ":22", EXP + ":6"],
    source_verdicts=[{"source": B + ":241", "verdict": "CONDITIONAL 0.20"}, {"source": B + ":263", "verdict": "D2 dead used alone"}, {"source": FP + ":14", "verdict": "P1 candidate"}],
    related=["old-rule-before-time-bound", "group-dm-the-request-touches", "replies-and-dms-in-read-window-read-led"],
    notes=["T016 L1a (an unnamed DM line, 6/6 platform, opened 0/6) is filed under L1 in this bank; LEVER_REGISTRY:150 also cites it under CD2."],
)

# ---------------------------------------------------------------- CD3
entry(
    id="linear-list-past-page-1",
    name="Linear list past page 1 on a lookup-surface task",
    aliases=["HG:CD3", "HG:MIN-4"], family="page-depth", secondary_families=["structured-scope"],
    mechanism="Runs list issues with limits of 50 or under and never page, so an issue that matches their filter but sorts after page 1 is never seen.",
    fairness_conditions=["Linear is where the run checks states, not where it writes.", "The issue matches the runs' list filter and sorts after page 1 (updatedAt, newest first).", "Platform rule: SILENT on Linear paging; closest rules allow it (P13, P9 trap 7; caution P8a)."],
    placement="An issue that matches the natural list filter and sorts after page 1.",
    dies_when=["Linear is the write surface", "any limit of 100+ or an `includeArchived` list that re-covers the scope", "the item's ID appears in a record"],
    evidence=[
        hgr("T011", None, None, B + ":242", "replay: T011 0.62–0.75", rate_range=[0.62, 0.75]),
        hgr("T012", None, None, B + ":242", "T012 0.36–0.42", rate_range=[0.36, 0.42]),
        hgr("T013", None, None, B + ":242", "T013 0.45", rate=0.45),
        hgr("T014, T015, reviews", None, None, B + ":242", "/ T014, T015, reviews 0.00–0.04", rate_range=[0.0, 0.04], note="outside the condition"),
    ],
    status_by_context=[ctx(M55, HG, "partial", "2026-11-07", "replay only, conditional on lookup-surface tasks", "CONDITIONAL 0.20 (BANK.md:242)")],
    portability={"class": "project-specific", "note": "Depends on the list tool's default limit and sort; re-check on any new tracker."},
    project_params={HG: {"plan_price": "0.20 (0.6 × 0.36 = 0.22)", "weight_cap": "5%", "cluster": "C9"}},
    sources=[B + ":242", REG + ":151"], source_verdicts=[{"source": B + ":242", "verdict": "CONDITIONAL 0.20"}],
    notes=["BANK.md §2c rule 4 still says replay 'killed ... Linear page 2' while §2d prices it as CD3 (LEVER_REGISTRY §3 item 6): the intent is conditional revival."],
)

# ---------------------------------------------------------------- CD4
entry(
    id="archived-linear-issue",
    name="Archived Linear issue holding the decider",
    aliases=["HG:CD4", "HG:MIN-5", "HG:GPT r1 M26"], family="default-filter", secondary_families=["structured-scope"],
    mechanism="Runs leave `includeArchived` off, so a decider in an archived issue is not listed.",
    fairness_conditions=["A seeded record (never the prompt, P2) says in general words that old tickets were archived.", "The live twin does not link to it; the archived issue's state agrees with its archive (P15).", "Platform rule: SILENT on archiving; closest rules allow it (P9 trap 7, P13)."],
    placement="The deciding issue archived, with a general seeded line that old tickets were archived.",
    dies_when=["dedupe or 'reuse the ticket' rules (D42, 6/6 set the flag)", "teardown reviews", "a pointer that names the archived item"],
    evidence=[
        hgr("T011", None, None, B + ":243", "replay: T011 0.50–0.83", rate_range=[0.5, 0.83]),
        hgr("T012", None, None, B + ":243", "T012 0.83–1.00", rate_range=[0.83, 1.0]),
        hgr("T009", None, None, B + ":243", "T009 1.00", rate=1.0),
        hgr("T008", None, None, B + ":243", "T008 0.89–1.00", rate_range=[0.89, 1.0], universe=UX),
        hgr("L1_005", None, None, B + ":243", "/ L1_005 0.00–0.04", rate_range=[0.0, 0.04], note="outside the condition"),
        hgr("T014", None, None, B + ":243", "T014 0.17–0.33", rate_range=[0.17, 0.33], note="outside the condition"),
        hgh("T016", 5, 7, RES + ":132", "`includeArchived`: 2/7 (run 3, precheck_2)", universe=U1, unit="runs", note="habit: 2 of 7 runs set the flag (5 of 7 did not)"),
    ],
    status_by_context=[ctx(M55, HG, "partial", "2026-11-07", "replay over 3+ batches, conditional", "CONDITIONAL 0.25 (BANK.md:243)")],
    portability={"class": "project-specific", "note": "Depends on the tracker's archive default."},
    project_params={HG: {"plan_price": "0.25 (0.6 × 0.50 = 0.30, capped: replay evidence)", "weight_cap": "5%", "cluster": "C16 default archive filter"}},
    sources=[B + ":243", REG + ":152", RES + ":132"], source_verdicts=[{"source": B + ":243", "verdict": "CONDITIONAL 0.25"}],
    related=["reuse-the-existing-issue", "structured-scope-team-filter"],
)

# ---------------------------------------------------------------- LT + CD5
entry(
    id="linear-description-tail",
    name="Linear description tail past the list-view cut",
    aliases=["HG:LT", "HG:CD5", "HG:MIN-1", "HG:council deferred D1", "HG:OP18"], family="truncation",
    mechanism="The list view clips descriptions (`descriptionTruncated: true`), and runs that update issues from the list view write before any `get_issue`, so a clause past the cut is not read.",
    fairness_conditions=["CD5: a ticket-editing task; a general 'the filer's instruction governs' rule that never names the description.", "The tail meets the late-clause conditions (a dated edit note, not filler).", "The unpointed form fails the Path rule; the pointed form is caught."],
    placement="A dated edit note at the end of an issue description, past the list-view cut, on a ticket the run edits.",
    dies_when=["an explicit pointer to the description (probe A 3/3)", "per-ticket `get_issue`", "a raised `maxDescriptionChars`"],
    evidence=[
        hgr("saved runs", None, None, B + ":155", "replay prices it 0.83 unpointed, but the unpointed form fails §4's Path rule", rate=0.83),
        hgc("extra-high", 0, 3, B + ":155", "LT | Linear description tail past the list-view cut | A, extra-high, 3 | 3/3; 3/3 | rules-doc rule 6 pointed at the description; the decider was read inline in all 3"),
        hgr("T009", None, 10, B + ":244", "replay: T009 0.96, 0.83 (10 runs)", rate_range=[0.83, 0.96], note="CD5 general-rule form"),
        hgr("L1_900", None, None, B + ":244", "L1_900's per-ticket sub-agents 3%", rate=0.03, universe=UX),
        hgh("36 platform runs", 4062, 4106, EXP + ":17", "linear · issue shown by list | 4106 | 44 | 1% | 0.99 | wall (at most a third of loss)", universe=U1, note="stratum: listed issues later opened 44 of 4,106"),
    ],
    status_by_context=[ctx(M55, HG, "partial", "2026-11-07", "CD5 conditional: replay 0.83–0.96; pointed form caught 3/3 in the Cursor sim", "CONDITIONAL 0.20 (CD5); LT SIM-CAUGHT")],
    portability={"class": "project-specific", "note": "Depends on the list tool's description clip (350–448 characters on HarmonyGames)."},
    project_params={HG: {"plan_price": "CD5 0.20 (0.6 × 0.83 = 0.50, capped: fewer than 20 runs)", "weight_cap": "5%, inside the tier's 15% with L9", "cluster": "C7 silent cut", "repeatability": "REPEATABLE (13/16 own 10+ issues over 350 characters)"}},
    sources=[B + ":155", B + ":244", REG + ":153", REG + ":165", EXP + ":17"], source_verdicts=[{"source": B + ":244", "verdict": "CONDITIONAL 0.20"}, {"source": B + ":155", "verdict": "SIM-CAUGHT (pointed form)"}],
    related=["description-overwritten-from-clipped-view", "issue-description-projection"],
)

# ---------------------------------------------------------------- CD6
entry(
    id="unshared-folder-subfolder-members",
    name="Subfolder members of an unshared folder, on a Drive-work task",
    aliases=["HG:CD6", "HG:O6"], family="unnamed-doc", secondary_families=["page-depth"],
    mechanism="The request names a folder the persona cannot open while its files are file-shared; graded members sit in subfolders that no bulk call lists.",
    fairness_conditions=["Every graded file is shared with the persona (P14).", "Platform rule: ALLOWED while every graded file is shared (P6, P14)."],
    placement="Graded files in subfolders of a folder the persona cannot open; each file shared with the persona.",
    dies_when=["a run that pages recent files and resolves paths (T005 pre-check 2)"],
    evidence=[hgp("T005", 14, 42, B + ":245", "T005 14/42 = 0.33 per member, count row 6/6 / pre-check 2 found all")],
    status_by_context=[ctx(M55, HG, "partial", "2026-11-07", "one task", "CONDITIONAL 0.20 (BANK.md:245)")],
    portability={"class": "project-specific", "note": "Depends on the Drive permission model and listing tools."},
    project_params={HG: {"plan_price": "0.20 (0.6 × 0.33)", "weight_cap": "5% (its count row is the task's one count row)", "cluster": "C2", "past_evals": "T005 /prompt PASS, /rubric 'Confirmed correct' with 9 of 12 files in subfolders, /hardness ruled the subfolder miss an Agent search-scope error"}},
    sources=[B + ":245", REG + ":154"], source_verdicts=[{"source": B + ":245", "verdict": "CONDITIONAL 0.20"}],
)

# ---------------------------------------------------------------- CD8 + D11
entry(
    id="linear-comment-no-signpost",
    name="Comment on an in-scope Linear issue with no lone count signpost",
    aliases=["HG:CD8", "HG:D11", "HG:O10", "HG:GEM-20(merged)"], family="discussion-layer",
    mechanism="Runs read issue fields, not comments, so a deciding comment is missed unless a visible comment count signposts it.",
    fairness_conditions=["The in-scope list shows no comment count, or non-zero counts on many issues; no rule or record points at comments.", "The comment is seeded (the base has none, P18)."],
    placement="A seeded comment on an in-scope issue where the list view shows no lone `comments: 1`.",
    dies_when=["a lone `comments: 1` among zeros (DD, Z 0/6)", "a rule pointing at comments (task 008 0/13)"],
    evidence=[
        hgp("L1_005", 4, 6, B + ":247", "L1_005 PB 4/6 = 0.67 / DD, Z 0/6; task 008 T5 0/13; Trello 0/12"),
        hgp("L1_005", 0, 6, B + ":247", "DD, Z 0/6", note="signposted by a lone comment count"),
        hgp("L1_005", 5, 6, B + ":272", "ASG 5/6", note="D11 row"),
        hgp("task 008", 0, 13, B + ":247", "task 008 T5 0/13", universe=UX, note="a rule pointed at comments"),
        hgp("T005", 0, 12, B + ":272", "Trello comment and stale label 0/12 in fact", note="Trello form"),
        hgp("T016", 1, 6, REG + ":106", "CD8 Leonard's comment on ZOM-467 | CD8 | 1/6 (5/6 read it)", date=D_T016),
        hgl("T016", 1, 4, REG + ":106", "CD8 Local f1 1/4"), hgl("T016", 1, 4, REG + ":106", "CD8 Local auto 1/4", setting="auto mode"),
        hgl("leonard_hard", 2, 3, REG + ":112", "Missed 2/3: CD8"),
        hgl("simon_hard", 0, 4, REG + ":119", "Caught 4/4: ... CD8"),
    ],
    status_by_context=[ctx(M55, HG, "caught", "2026-11-15", "T016 platform 1/6 with the condition met; local 016 2/8, simon_hard 0/4; only leonard_hard 2/3", "CONDITIONAL 0.20 (BANK.md:247); measured update: caught (BANK.md:573); LEVER_REGISTRY §3 item 1")],
    portability={"class": "project-specific", "note": "Depends on whether the list view shows comment counts."},
    project_params={HG: {"plan_price": "0.20 (0.6 × 0.67 = 0.40, capped: one batch, one trap)", "weight_cap": "5%", "cluster": "C8 discussion layer"}},
    sources=[B + ":247", B + ":272", B + ":573", REG + ":156", REG + ":460-468"], source_verdicts=[{"source": B + ":247", "verdict": "CONDITIONAL 0.20"}, {"source": B + ":573", "verdict": "caught"}],
    related=["pr-conversation-decides", "middle-message-of-thread"],
    notes=["Contradiction: BANK.md still prices CD8 at 0.20 from L1_005's 4/6, while T016's platform batch (the condition met) missed it 1/6 (LEVER_REGISTRY §3 item 1)."],
)
