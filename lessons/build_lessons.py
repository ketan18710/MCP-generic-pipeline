#!/usr/bin/env python3
"""Builds eval-pipeline/lessons/lessons.json and LESSONS.md from one data list."""
import json, os, sys

OUT = os.environ.get("LESSONS_OUT") or os.path.dirname(os.path.abspath(__file__))  # this copy's lessons/, never a fixed path

FAMILIES = [
    ("DIFF", "Difficulty decided by paper projections", "Projections, offsets and borrowed rates chose, stopped or hardened designs; measurement replaced them."),
    ("SPREAD", "Clustered failures and wall-heavy designs", "Designs that passed the mean but lost through walls or one shared habit."),
    ("SIM", "Simulator and harness fidelity, run validity", "Local rollouts that did not behave like the platform's, and runs that should not have been graded."),
    ("PKG", "Stale local copies of the platform's rules", "Local eval packages, QC pages and guides that had moved on the platform."),
    ("RUB", "Rubric-eval drift, judge noise and review churn", "Judges that disagree, rows that oscillate, and local reviews that never converge."),
    ("SEED", "Seed and injection defects", "Counters, guards, ids, timestamps, reach, voice and ambiguity in seeded data."),
    ("PROMPT", "Prompt defects and the AI-text detector", "Prompt wording that forked readings, leaked answers or broke the platform's text rules."),
    ("BUDGET", "Budget overrun and paid re-runs", "Money and hours lost to repeated platform rounds."),
    ("AGENT", "Agent and subagent workflow failures", "Acting before planning, dying or silent agents, stale editor buffers, classifier denials, lost context."),
    ("EVID", "Evidence and record hygiene", "Saving verbatim, never pasting eval-written text, reading fields back, chain of custody."),
    ("DRIFT", "Cross-universe token and date drift", "Old universe names, dates and caches leaking into a new one; clocks that disagree."),
    ("CITE", "Citations and paths that break", "Line-number and path citations that stop resolving after an edit or a retirement."),
    ("FREEZE", "Stale ledgers and frozen bytes", "The bytes the platform ran differ from the bytes we think it ran."),
    ("GATE", "Gates that cannot fail", "Checks that pass vacuously, read the wrong field, or fail open."),
    ("RULES", "Rule-set growth and instruction drift", "Rules added per failure until the rule set contradicts itself."),
]

# scope: core = generic guard; pack = project-specific guard. params: what a pack must supply.
# status: built (code or gate exists), rule (written rule, no code), proposed (planned, not built), open (no guard yet).
L = []
def add(id, lesson, cost, cause, guard, status, scope, sources, params=""):
    L.append(dict(id=id, family=id.split("-")[0], lesson=lesson, cost_evidence=cost, root_cause=cause,
                  guard=guard, guard_status=status, scope=scope, pack_params=params, sources=sources))

# ---------------- DIFF ----------------
add("DIFF-01",
    "Paper projections decided whether a design stopped, hardened or shipped, and missed the measured score by 20-30 points in both directions.",
    "Tasks 013 and 015 ran easier than projected (+13 to +32), 014 and 016 harder (-14; -24.5). Task 016 spent about a day on paper loops (two stops, one redesign, three waivers) before its first measurement; the measured loop that followed took 1.5 h and worked.",
    "Projections priced traps from other tasks' rates; whether a run opens a container depends on the persona, the prompt and what the request names.",
    "Measure, never project, to decide: a projection only ranks candidate designs; it never stops a stage, hardens or redesigns. Difficulty is decided by local rollouts (screen) and the platform pre-check (gate 5.1p).",
    "built", "core",
    ["HG:docs/v3/DECISIONS_V3.md:70 (OC-111)", "HG:docs/cleanup/PIPELINE_FIX_2026-11-15.md:7-17", "HG:AGENTS.md:253-256"],
    "the pack names its measurement step and its cap per difficulty mode")
add("DIFF-02",
    "A fixed offset was added to projections to correct their error, and the error then changed sign.",
    "PM-3 ran 10-25 points optimistic on task 015 (61.9% projected vs 88.6% measured); on task 016 it projected 75.8% (85.8% with the +10) against 47.0% measured, so the offset turned a 24.5-point miss into 34.5.",
    "An error seen on a few tasks was treated as a bias without testing that it was one.",
    "No offset on projections. An offset is fitted only if a pre-registered back-test shows a consistent bias (every task off in the same direction, spread <= 6 points), fitted on a tune set and checked on a test set.",
    "built", "core",
    ["MEM:rule-named-containers-get-read.md:24-26", "HG:docs/PIPELINE_CLEANUP_TODO.md:111-112", "HG:docs/cleanup/PIPELINE_FIX_2026-11-15.md:95-96", "HG:docs/v3/DECISIONS_V3.md:70 (OC-111 a)"])
add("DIFF-03",
    "Harden rounds re-patched the last seed or added substance where careful runs already read, and the score did not move.",
    "Re-patch rounds moved the score about 1 point each (v1.1 to v1.3). Task 015 v4.0 added 19 new requests: the projection fell from 67% to 54%, the real pre-check stayed at 82.8% -> 82.7%.",
    "New deciders were placed where a thorough run reads; nothing new sat behind a barrier runs do not cross.",
    "Harden by a fixed, pre-built step, built and switched off before the first run, that adds a new independent reach requirement; a round that only patches the last seed is blocked (gate 2.6).",
    "built", "core",
    ["HG:docs/PIPELINE_CLEANUP_TODO.md:93-108", "HG:AGENTS.md:273-276", "HG:docs/v3/DECISIONS_V3.md:67 (OC-108 c)"])
add("DIFF-04",
    "The six baselines were run on a design whose pre-check had said 'harden'.",
    "Task 009 batch 1 ran against 'harden', scored 89.0, and cost about 11 h.",
    "The pre-check verdict was advisory, so the expensive step ran anyway.",
    "A harden verdict is binding: on that design no hardness eval and no baselines run; the design returns to design (gate 5.1p).",
    "built", "core",
    ["HG:docs/v3/DECISIONS_V3.md:44 (OC-84)", "HG:AGENTS.md:257-262"])
add("DIFF-05",
    "A predicted failure was waived for speed, and the prediction came true.",
    "Task 013: the user waived PM-3 on the trajectory and other checks to harden 'in about an hour' (ND-47); OC-100 records that PM-3's projection came true.",
    "A speed instruction was read as permission to skip a gate.",
    "Speed never waives a gate silently: the agent says so and asks again; every waiver the user writes carries a dated 'predicts:' line that the next measurement is read against. (OC-111 later removed the projection-as-stop part; the waiver rule stands.)",
    "built", "core",
    ["HG:docs/v3/DECISIONS_V3.md:59 (OC-100)", "HG:docs/v3/DECISIONS_V3.md:181 (ND-47)", "HG:AGENTS.md:23-26"])
add("DIFF-06",
    "One platform pre-check run was read as if it measured the six-run batch.",
    "One pre-check predicts its batch only to within about +/-25 points.",
    "Run-to-run variance is large (task 016 runs 29.7-77.9, SD about 17).",
    "Three-band pre-check branch: at or over the cap, or no planned trap missed -> harden; within 25 points of the cap -> switch on the pre-built step; else proceed. Back-tested on 11 saved pre-check/batch pairs: no over-cap design reached the baselines.",
    "built", "core",
    ["HG:AGENTS.md:257-262", "HG:docs/cleanup/PIPELINE_FIX_2026-11-15.md:13-14", "HG:docs/cleanup/PIPELINE_FIX_2026-11-15.md:167-169"],
    "the band widths and the cap per mode")
add("DIFF-07",
    "Difficulty for the target model was extrapolated from a cheaper model's run.",
    "Task 001: Haiku ran 34 calls and Opus a median of 20; after a redesign Haiku ran 77 and Opus a median of 164. The ratio moved both ways.",
    "A cross-model ratio was assumed stable.",
    "Measure on the model the baselines use; carry no cross-model ratio.",
    "rule", "core",
    ["MEM:haiku-calls-leading-indicator.md:12-19"])
add("DIFF-08",
    "Author-guessed per-lever marks passed every paper gate; one blind attempt by the target model swept the design.",
    "mj_blue: predicted 110.5% canonical / 73.7% pure-positive against an empirical 42.1% pure-positive ('ship is BLOCKED'); then 7 blind tests over 5 design families, all swept. Another task: a 24-point canonical miss.",
    "predicted_marks.json held the author's own pessimistic guesses; the rules forbade simulating the trajectory.",
    "Empirical marks from a blind attempt replace predicted marks; a per-lever predicted-vs-actual calibration log is appended after every graded task.",
    "built", "core",
    ["MJ:pipeline/tasks/6a1fbaf82277c42b13d5bdcf/design/RUNLOG.md:52,62-65", "MJ:pipeline/helpers/calibration_log.md:11,32-33,69-70", "MJ:pipeline/AGENTS.md:482"])
add("DIFF-09",
    "Rates borrowed from other tasks' analysis were applied to an unmeasured design.",
    "Geranium v1: the README said 'even at half the historical Argon rates the gap clears the bar'; on the platform all nine runs scored 100.",
    "Borrowed rates, no measurement of this design.",
    "Expected-gap margin (stump_calc.py --expected >= 20 against a bar of 15) with borrowed rates halved; 'a local rate is evidence, not a forecast'. Still a paper gate.",
    "built", "core",
    ["GM:_archive/task_cb_2026-11-07/WAKE_UP_SUMMARY.md:7", "GM:_archive/task_cb_2026-11-07/00_README.md:45-46", "GM:AGENTS.md:11", "GM:knowledge/AUTHORING_PLAYBOOK.md:384,414"],
    "the gap bar and margin")
add("DIFF-10",
    "The author, anchored on the design, missed a prompt line that let the model refute the false premise.",
    "Predicted 62.1% failure; three blind auditors each judged about 17%.",
    "Self-review by the design's author; 'Don't just take my word for it' in the prompt went unnoticed.",
    "Three context-isolated blind auditors judge the design before it ships; the prompt line was removed.",
    "built", "core",
    ["MJ:pipeline/.audit/AUDIT_F3_accept_receipt_recon.md:20"])
add("DIFF-11",
    "New levers were built from intuition ('this is tricky') and all died when measured.",
    "2026-11-15: of four shortlisted levers, three were caught 4/4 or 6/6 and one had no supply; 'No new lever survived today.'",
    "Reasoning traps put the decider into the run's context, and the model reasons it out; only retrieval misses held.",
    "Visibility audit instead of idea mining: measure from saved platform runs how often a cut record is opened (expansion_audit.py), place deciders in strata opened 30-70% of the time, and probe each with a control arm and a pre-registered kill rule.",
    "built", "core",
    ["HG:docs/cleanup/PIPELINE_FIX_2026-11-15.md:308-318", "HG:docs/cleanup/PIPELINE_FIX_2026-11-15.md:320-345", "HG:docs/cleanup/FAILURE_PATTERNS_2026-11-15.md:24-27"])
add("DIFF-12",
    "Probe runs named the lever they tested, or had tests that passed without the lever being read, so they measured nothing.",
    "Waves A and B named each lever in a rules doc or DM: 0 of 21 misses. Some wave C tests passed without opening the record (3 of 3). A Trello probe's hidden and control arms both failed 4/4 because no run opened the board.",
    "Explicit pointers defused the lever; no control arm separated 'caught' from 'never reached'.",
    "Every probe has a control item that must pass, a fair pointer that does not name the decider, and a pre-registered kill rule (dead if caught by at least 3 of 4 runs whose control passed).",
    "rule", "core",
    ["HG:docs/MORNING_REPORT.md:86-92", "HG:docs/cleanup/PIPELINE_FIX_2026-11-15.md:220-222,311-312"])
add("DIFF-13",
    "A trap-count gate was treated as sufficient for difficulty.",
    "Task 015's final design had 17 counted traps and its pre-check still scored 93.1%.",
    "Counting traps does not measure whether runs miss them.",
    "The trap count is a WARN guide (CUT_COUNT); the lever caps and the trap-weight cap stay errors; measurement decides.",
    "built", "core",
    ["HG:docs/v3/DECISIONS_V3.md:67 (OC-108 d)", "HG:docs/v3/DECISIONS_V3.md:70 (OC-111 d)"])
add("DIFF-14",
    "The headline failure rate cleared the bar only because negative penalties fired.",
    "mj_blue: canonical 64.9% but pure-positive 48.6%.",
    "The formula adds fired negatives to the rate.",
    "check_failure_rate.py prints the pure-positive slice and the negative share, warns 'FRAGILE PASS', and --require-pure-positive makes it a hard fail.",
    "built", "core",
    ["MJ:pipeline/helpers/14_real_task_learnings.md:502,518", "MJ:pipeline/.council/DECISION.md:21"])
add("DIFF-15",
    "All-pass rows diluted a reliable miss so it could not decide the result.",
    "Geranium v3: 30 criteria and 134 points, so the miss cost only 7.5 points; v11 held only while total weight stayed at 66 or less.",
    "Rubric bloat from rows every run passes.",
    "Keep low-yield row types at the minimum; plan three or more misses per run.",
    "rule", "core",
    ["GM:_archive/task_cb_2026-11-07/WAKE_UP_SUMMARY.md:18-19", "GM:knowledge/AUTHORING_PLAYBOOK.md:184"])

# ---------------- SPREAD ----------------
add("SPREAD-01",
    "Designs passed the failure-pattern rule on paper but lost most of their points on walls (rows every run fails).",
    "Fresh Hard tasks: all-fail rows carried 62% of owen_hard's mean loss, 56% of simon_hard's, 72% with harden, 71% on leonard r1. owen_hard r2 then failed the new gate: walls 75% of the loss.",
    "Walls give identical failing sets and need an all-fail justification each; the design step does not produce partial-rate traps reliably.",
    "Walls at most a third of the mean loss, at least 2 failure patterns and none over half the valid runs, measured on local rollouts before any platform step (spread_check.py inside measure_task.py, gate 3.9m).",
    "built", "core",
    ["HG:docs/cleanup/PIPELINE_FIX_2026-11-15.md:347-354,370-384", "HG:AGENTS.md:264-268"],
    "the platform's failure-pattern rule (QC row 29 here)")
add("SPREAD-02",
    "Two traps on the same access path were missed by the same runs, so they clustered.",
    "Overlay v3 on task 016: both vocabulary arms were missed 2/8, by the same runs (1 and 6); misses across different paths overlapped little.",
    "Run thoroughness is one shared latent factor: a less thorough run misses several levers at once.",
    "At most one partial trap per access path (search vocabulary, project scope, mail body, DM reading, thread replies).",
    "rule", "core",
    ["HG:docs/cleanup/PIPELINE_FIX_2026-11-15.md:403-409", "HG:docs/cleanup/FAILURE_PATTERNS_2026-11-15.md:31", "HG:AGENTS.md:264-268"],
    "the list of access paths for the pack's tools")
add("SPREAD-03",
    "Unchanged bytes gave opposite verdicts on two baseline batches, which tempts re-rolling.",
    "Task 011: batch 1 mean 78.95%, failed the pattern rule (one signature on 5 of 6); batch 2 on the same bytes 86.32% (over the cap), pattern rule at exactly 50%.",
    "Model variance; a re-roll is a second sample, not a fix.",
    "No re-roll licence: with every row fair, a failing band means harden the universe as a new design with its own pre-check and a fresh batch; both batches stay on record.",
    "rule", "core",
    ["HG:docs/v3/DECISIONS_V3.md:172 (ND-38)", "HG:docs/v3/DECISIONS_V3.md:155 (ND-28)"])
add("SPREAD-04",
    "Deciders behind one retrieval cut (one page, one thread, one filter) were counted as separate traps.",
    "Task 013 v5's page-1 DM traps were caught 28 of 30.",
    "One read reaches all of them; universal habits (newest page of a named container, a thread under a root naming the item) were not off-limits.",
    "Count independent habits, not traps: deciders behind one cut count once; no counted decider on the newest page of a pointed container or under a root naming the item; each has a written path of 5 calls or fewer (trap_plan_check.py placement checks).",
    "built", "core",
    ["HG:docs/v3/DECISIONS_V3.md:56 (OC-97)", "HG:docs/v3/DECISIONS_V3.md:60 (OC-101)", "HG:AGENTS.md:267-269"])
add("SPREAD-05",
    "Six nominally independent levers collapsed together because one upstream habit decided them all.",
    "mj_blue: 'Effective independent N was low' (zero source queries decided all six).",
    "Levers correlated through one retrieval cut.",
    "Count effective N, not nominal levers; at most 50% of gate mass on one capability class.",
    "rule", "core",
    ["MJ:pipeline/helpers/14_real_task_learnings.md:512-513", "MJ:pipeline/.council/DECISION.md:22,24"])
add("SPREAD-06",
    "Stacking more traps did not compound failure; the model got more careful.",
    "mj_blue 2026-06-03 scale test: round 2 with more decoys, 'Opus ADAPTED -> got more rigorous'.",
    "Assumed that independent traps multiply.",
    "Dropped 'stack 8-15 traps'; pilot every lever. (In HG: never multiply independent catch rates.)",
    "rule", "core",
    ["MJ:pipeline/GENERATOR_PORT_PLAN.md:28-30", "MJ:pipeline/helpers/calibration_log.md:79-82", "HG:AGENTS.md:270-272"])
add("SPREAD-07",
    "Walls were converted to partial traps by adding a 'bridge word', which only works if runs search per item.",
    "owen_hard r2: 3 of 4 converted walls stayed walls (6/6 missed) and a new one was a wall; only one became partial (4/6).",
    "Runs decided from the canvas and each item's own thread and never searched per item.",
    "Measure a placement with local probes (8 runs, a control each) before relying on it; keep a library of measured partial placements.",
    "proposed", "core",
    ["HG:docs/cleanup/PIPELINE_FIX_2026-11-15.md:376-387", "HG:docs/cleanup/FAILURE_PATTERNS_2026-11-15.md:30"])

# ---------------- SIM ----------------
add("SIM-01",
    "Local rollouts ran in a different permission mode from the platform, which changed how runs behave.",
    "No-GitHub wave: three 0% runs; two drafted the reply and stopped ('I haven't posted anything yet'). In default mode task 009 read far more and scored 88.9% against the platform's 65.2% (+23.7).",
    "Local runs were in permissionMode auto, the platform's in bypassPermissions; auto adds caution about outward-facing writes, and thoroughness moves with the mode.",
    "Match the platform's permission mode; where it cannot be matched, use --permission-mode default with every tool pre-allowed, pass a write smoke test, and record the mode with every run. Open: bypass mode itself is left to the user.",
    "built", "core",
    ["HG:docs/cleanup/PIPELINE_FIX_2026-11-15.md:149-163", "HG:docs/cleanup/PIPELINE_FIX_2026-11-15.md:252-259,282-287"])
add("SIM-02",
    "Rollouts inherited the coordinator's editor environment variables.",
    "Rollouts carried CLAUDE_CODE_ENTRYPOINT=claude-vscode and other CLAUDE_CODE_* variables.",
    "The rollout script passed the parent environment through.",
    "rollout.py passes a clean environment.",
    "built", "core",
    ["HG:docs/cleanup/PIPELINE_FIX_2026-11-15.md:180-182"])
add("SIM-03",
    "A file one simulator run wrote into the shared store was read by later runs.",
    "Geranium: 85 later run transcripts mention it, and 77 of those runs opened it.",
    "The store's folders were writable and not reset between runs.",
    "Run blindness audit (simrun.py audit: only its own CLI, prompt, store and spills); move leftovers away; build each run's store right before launch. (HG: writes go to a per-run copy of the seeded database.)",
    "built", "core",
    ["GM:pipeline/sim/CHANGELOG.md:65-68", "GM:knowledge/AUTHORING_PLAYBOOK.md:237-240", "HG:docs/cleanup/PIPELINE_FIX_2026-11-15.md:34"])
add("SIM-04",
    "The local agent CLI version differed from the platform's.",
    "Platform 2.1.280, local 2.1.285. With 2.1.280 installed, write hesitation still occurred 1/4 on 011 and 1/4 on 013 (2.1.285: 1/4 and 2/4), so the version was not the main cause.",
    "Version read from nowhere; drift was invisible until compared with the trajectories' init line.",
    "Read the platform's CLI version from saved trajectories; keep that version installed in its own prefix (HG_CLAUDE_BIN) for comparison; Geranium pins its simulator build by md5 and requires a replay regression (regress.py) and a CHANGELOG entry before any CLI change.",
    "built", "core",
    ["HG:docs/cleanup/PIPELINE_FIX_2026-11-15.md:23-24,240-248", "GM:AGENTS.md:16", "GM:pipeline/sim/CHANGELOG.md:140"])
add("SIM-05",
    "The local tool list and descriptions did not match the platform's, so runs chose different tools.",
    "Live platform tools were 358, not the 298 in the local catalog, with different parameters. Slack format values were missing from the local tool list, so runs never used the short format (0 of 171 reads; platform 136 of 147; 95-96% after the fix). Platform first turn about 228k cached tokens of tool text, ours about 48k; local calls ran 27-39% high.",
    "The registry was built from a stale catalog; the platform's tool descriptions are recorded nowhere.",
    "Build the tool registry from the schemas observed in saved trajectories (observed_schema.json); golden-replay recorded calls and require at least 80% shape-and-record match on core tools (kill rule K1). Remaining gap (descriptions) is listed as an open fidelity cause.",
    "built", "core",
    ["HG:docs/cleanup/PIPELINE_FIX_2026-11-15.md:36-39,62-72", "HG:docs/cleanup/PIPELINE_FIX_2026-11-15.md:135-144,183-184", "HG:docs/MORNING_REPORT.md:32-34"])
add("SIM-06",
    "Local runs on 'post under your name' tasks stopped to ask instead of writing, and the grader still scored a draft.",
    "25-50% of local runs hesitated; the platform's 36 runs never did. The grader passed one draft-only run at 89%.",
    "Harness caution (permission mode, date context); grader calibration never saw a draft-only run because every platform run posted.",
    "Invalid-run policy: a run with no write of its deliverable is INVALID, excluded from the mean, re-run once, and its rate reported (platform base rate 0/36).",
    "built", "core",
    ["HG:docs/cleanup/PIPELINE_FIX_2026-11-15.md:235-239", "HG:docs/v3/DECISIONS_V3.md:71 (OC-112 c)"])
add("SIM-07",
    "Local model effort and model ids differed from the platform's, so local runs were far more thorough.",
    "Task 015 (platform mean 65.2%): Opus max scored 100, 98.6, 100, 99.7; the lower chat setting averaged 88.6. Geranium: an effort level echoed a lever 3 of 4 runs where max never did (0/6); some model ids were withdrawn mid-project.",
    "The platform runs a medium effort; local runs used high or max.",
    "Record the exact model id and effort per run; choose fidelity knobs on a tune set only, then freeze them for the test set (HG setting C2: clean env, default mode, --effort medium).",
    "built", "core",
    ["HG:docs/MORNING_REPORT.md:35-45", "HG:docs/cleanup/PIPELINE_FIX_2026-11-15.md:83-85,198-206", "GM:knowledge/AUTHORING_PLAYBOOK.md:241,377-384"])
add("SIM-08",
    "A simulator was about to become the difficulty decider before it had passed a back-test.",
    "Pre-registered back-test FAILED: within +/-10 on 5 of 6 tasks, but task 009 at +23.7 (and another setting had 012 at -22.7). The earlier simulator as a price tool averaged 88.6% against 65.2%.",
    "Harness fidelity gaps (SIM-01, SIM-05, SIM-07).",
    "Pre-register pass criteria, a tune/test split and stop times before any rollout; a simulator that fails its back-test is a one-sided screen only (a local mean well over the cap means too easy; under the cap still needs the platform pre-check).",
    "built", "core",
    ["HG:docs/cleanup/PIPELINE_FIX_2026-11-15.md:77-99,264-294", "HG:docs/v3/DECISIONS_V3.md:71 (OC-112)", "HG:docs/MORNING_REPORT.md:44-45"])
add("SIM-09",
    "Rollouts were scored before the local grader had been shown to agree with the platform's verifier.",
    "After calibration the grader agreed on 2,178 of 2,184 cells (99.7%) across six tasks; it had not seen a draft-only run.",
    "Grader and rollout errors are confounded unless the grader is checked first.",
    "Grader check first: agree with the platform's verifier cells on at least 95% of cells on saved platform runs before any rollout is scored; add every new run class (draft-only) to the calibration set.",
    "built", "core",
    ["HG:docs/cleanup/PIPELINE_FIX_2026-11-15.md:86-87,107-108,129-130", "HG:docs/cleanup/PIPELINE_FIX_2026-11-15.md:236-237"])
add("SIM-10",
    "The simulator did not show a run its own writes, so runs re-sent messages.",
    "Geranium: P08 and P09_argon1 re-sent ('Marisol would have got two or three copies'); the fix changed 169 replayed calls in 75 runs.",
    "No read-after-write in the mock store.",
    "Read-after-write in the store; md5-pinned build; replay regression with every difference explained before a change ships.",
    "built", "core",
    ["GM:pipeline/sim/CHANGELOG.md:95-98,140"])
add("SIM-11",
    "The simulator classified writes by substring, so reads got write stubs and real writes left no trace.",
    "Geranium: 'Reads no longer logged as writes (8)' / 'Writes now logged (27)'.",
    "A keyword test on tool names ('edit' inside a read tool's name).",
    "Classify by the first verb; replay regression with 0 unexplained differences.",
    "built", "core",
    ["GM:pipeline/sim/CHANGELOG.md:99,123-129"])
add("SIM-12",
    "A local pre-filter that was biased easier than the platform would silently drop methods that do bite.",
    "MCP_Eval_Sandbox red-team ship-blocker; cost not stated.",
    "Full-row read dumps made needle methods trivial and leaked columns; write stubs had no contracts; a one-task proof of life bounds nothing.",
    "Manifest-driven tool contracts (projection, paging, sort, empty/error shape); a leakage check on actual tool outputs; calibration per tool class on at least 3 archived tasks; below the agreement bar escalate instead of drop; an uncontracted write tool is blocking.",
    "proposed", "core",
    ["SB:research/REDTEAM_FINDINGS.md:12-15", "SB:HARNESS_PLAN.md:28-44", "SB:PLAN.md:36-39"])
add("SIM-13",
    "Some platform behaviours cannot be reproduced locally, so levers that depend on them were untestable.",
    "The platform compacted context in 14 of 39 task 015 runs; the local runner had no compaction. GitHub file content is absent from the dump (19-27% of calls on some tasks went to GitHub).",
    "The harness lacks the behaviour or the data.",
    "List untestable behaviours explicitly; levers that depend on them are priced 0 (graded, never counted); missing data is served only from recorded outputs with per-task hold-out caches, never invented.",
    "rule", "core",
    ["HG:docs/MORNING_REPORT.md:79-81,93-96", "HG:docs/cleanup/PIPELINE_FIX_2026-11-15.md:116-118,145-148"])
add("SIM-14",
    "Baseline batches contained runs that should not have been graded.",
    "A zip held two byte-identical sessions; another held a run from before the injection that found no task data; all six runs of one batch saw the seed re-inserted after a clean pre-check. MCP_Eval_V3: a run on an already-solved universe 'still counted toward pass@1'. Saved trajectories' model field read older model names.",
    "No validity check between download and grading.",
    "Before grading, check each zip for duplicate sessions, runs older than the injection, ids that should not exist, and the model field; never grade runs made before a prompt or seed change; count errored runs against the platform's limit.",
    "rule", "core",
    ["HG:docs/PLATFORM_FACTS.md:1212 (P102)", "HG:docs/PLATFORM_FACTS.md:1154 (P59)", "V3:Prompt_Generator/Learnings.md:225-235", "V3:PIPELINE_GUIDE.md:296-300"])
add("SIM-15",
    "A fitted local-to-platform tool-call factor was trusted for the tier check.",
    "Local/platform calls: 016 +27%, 014 +39%, 009 +36% in one setting; in another, 016 fell and 014 rose, so one factor was not stable.",
    "Calls move with harness settings.",
    "The tier check carries its own margin (local calls at least 125 for a 100-call tier) and both raw and adjusted counts are reported.",
    "built", "core",
    ["HG:docs/cleanup/PIPELINE_FIX_2026-11-15.md:135-144,173-174,370-373"], "the tier and margin")

# ---------------- PKG ----------------
add("PKG-01",
    "The platform's rubric eval moved past the local copy, and the rubric failed on rules the local package did not have.",
    "Task 016 /rubric run 1 FAILED (score 1); every local gate had passed the same bytes. Platform 757 lines, hash 70bd3a92, policy rubric-revision-v10, against the local 706 lines, 9acd0fa9; every rule file it uses had changed.",
    "Local dry runs used a package received a month earlier, with no release check.",
    "Pre-flight: before the first rubric eval, compare the platform's eval release hash with the local copy; if they differ, get the changed rules (by file:line), save the delta, and give it to every local reviewer as the current rule.",
    "built", "core",
    ["HG:docs/v3/DECISIONS_V3.md:69 (OC-110)", "HG:docs/PLATFORM_FACTS.md:1223 (P113)", "HG:AGENTS.md:296-299"],
    "how to ask the platform for its release hash")
add("PKG-02",
    "The platform will not hand over its eval files, so a local replica silently becomes a different release.",
    "Task 013 (2026-10-31): platform release 0040c6a5 against local replica 7fe4811a during the R22 rounds; the eval chat refused to paste ten instruction files whole (about 320 KB).",
    "Package received once; no way to pull updates.",
    "Keep a hash table of the local eval files (eval_refs/HASHES.md); quote an eval file only when its sha256 differs; ask for changed rules by topic with file:line.",
    "built", "core",
    ["HG:docs/v3/DECISIONS_V3.md:187 (ND-53)", "HG:docs/v3/DECISIONS_V3.md:37 (OC-77)", "HG:docs/PLATFORM_FACTS.md:1225-1230"])
add("PKG-03",
    "Stale copies of the platform's rules were used as the guide.",
    "mj_blue: a v7 PDF kept as the guide, the V2 guideline only in Downloads, stale 'multi-turn' UI text that nearly caused a redesign; seven helpers flagged STALE but still read.",
    "No single in-repo mirror and no drift check.",
    "In-repo mirrors marked AUTHORITATIVE; check_pdf_drift.py / make check-drift; citations re-verified on each version bump.",
    "built", "core",
    ["MJ:pipeline/CHANGELOG.md:16,36,40", "MJ:pipeline/helpers/26_pipeline_audit_2026-05-24.md:309-311"])
add("PKG-04",
    "The QC page changed and local gates kept the old thresholds and style rules.",
    "baseline_gate caps were 80/75/70 and failed valid tasks until fixed to QC V17; V17 row 5 put the lowercase 'im/dont' prompt voice at risk.",
    "House thresholds copied once from an older QC page.",
    "qc_spec_build.py rebuilds the local QC spec from the page and exits UNVERIFIED offline; every house threshold cites the QC row it comes from and is re-checked on a spec change.",
    "built", "core",
    ["HG:docs/MORNING_REPORT.md:16-18,104-106", "HG:AGENTS.md:397"])
add("PKG-05",
    "Goals from an old platform version kept pulling sessions the wrong way after the platform changed.",
    "The platform changed twice (revised edition, then V2); V1 advice to aim for a Golden run stayed in project notes although V2 removed Golden and Silver.",
    "Notes and screens not re-dated when the platform changed; the platform's own builder screens are stale against its guidelines.",
    "The platform's texts outrank house docs in a fixed order; project context states the current platform version and marks old goals as history.",
    "rule", "core",
    ["MEM:harmonygames-revised-edition-project.md:19", "MEM:ten-hour-task-objective.md:13-15", "HG:docs/PLATFORM_FACTS.md:1153 (P58)", "HG:AGENTS.md:357"])
add("PKG-06",
    "The platform consumed a different file than the one the authors iterated on.",
    "mj_blue: the platform ignored the shipped 40-criterion rubric and generated 20 rows from desired_outcome.md; iteration cost 'partly wasted'.",
    "Untested assumption about what the platform reads.",
    "Test what the platform consumes with a unique-string marker before iterating on an artifact.",
    "proposed", "pack",
    ["MJ:pipeline/helpers/21_brandon_lewis_real_task_learnings_2026-05-24.md:23-29", "MJ:pipeline/CHANGELOG.md:195"])

# ---------------- RUB ----------------
add("RUB-01",
    "Local reviewer briefs asked for 'every issue, however small', so every review produced new advisories, every edit changed the hash, and every hash needed a new review.",
    "Task 015 seed churn v6j -> v6m in one evening while platform runs were open.",
    "No rule said which findings justify an edit.",
    "Every reviewer finding is labelled FAIL-EVAL (quoting the eval text), FAIL-QC-ROW-n or ADVISORY; advisories never block and go to a decision list (versions.py advise); every reviewer brief says so.",
    "built", "core",
    ["HG:docs/PIPELINE_CLEANUP_TODO.md:3,32-34,54-56", "HG:AGENTS.md:166-167"])
add("RUB-02",
    "Local judges gave different verdicts on identical bytes.",
    "Readings OPEN counts went 7 -> 5 -> 12 -> 7 -> 9 -> 4; on identical bytes rounds 4 and 5 gave opposite verdicts on 4 of 13 rows.",
    "LLM judge noise.",
    "Cap local loops (a third round of the same eval stops for a decision); a readings PASS is necessary, not sufficient.",
    "rule", "core",
    ["MEM:council-2026-11-02-overcomplication.md:17-18", "HG:AGENTS.md:107"])
add("RUB-03",
    "Each local rubric round re-reviewed every row, and each wave raised new opinions on rows that had passed.",
    "Task 011: each round ran about 19 fresh subagents, mostly over every row.",
    "No row lock between rounds.",
    "FULL then DELTA: round 1 mirrors the platform's run 1; later rounds touch only Fix List rows; every other row is locked by its 5-field hash (rubric_lock_check.py); a prompt, event or seed change forces FULL.",
    "built", "core",
    ["HG:docs/v3/DECISIONS_V3.md:52 (OC-93)"])
add("RUB-04",
    "Two judges failed each other's passes in a ping-pong.",
    "Review L1_004: rubric v8 -> v14 in about 11 h (70 -> 79 rows) as the team bot and the eval chat failed each other's passes.",
    "Fixes sent to one judge, then the other.",
    "Same files to both judges at once, union of findings fixed in one batch in our words; later the portal review became the single QC check.",
    "rule", "core",
    ["MEM:team-bot-is-the-gate.md:11-17", "MEM:process-diagnosis-2026-10-08.md:23", "HG:docs/v3/DECISIONS_V3.md:41 (OC-81)"])
add("RUB-05",
    "One non-trap rubric row oscillated through many paid rounds and council rounds.",
    "Task 013 R22 (weight 1 of 109, all six baselines pass it): repeated /rubric confirms each failing on R22 alone; council rounds plateaued at 18-21% unsettled; evals 17 and 18 logged at a worst case of about $530 against $350; settled only by a platform admin ruling. Task 012 R32 flipped between findings across DELTA runs.",
    "No stop for a single disputed row; the seed left an edge case the rubric had to carve out.",
    "A third round of the same eval stops for a decision; ask the platform (admin) for a ruling on a disputed row before more rounds; a long title or an exclusion clause for a non-trap record means fix the seed before the freeze, never grow the rubric.",
    "rule", "core",
    ["HG:docs/v3/DECISIONS_V3.md:174 (ND-40)", "HG:docs/v3/DECISIONS_V3.md:184-192 (ND-50 to ND-58)", "HG:AGENTS.md:107,313-315"])
add("RUB-06",
    "A banned literal phrase survived six rubric revisions and two passing audits.",
    "Task 002 criterion 19 carried 'one of' for six revisions and passed /rubric twice at score 5; a rebuttal claimed the set was clean.",
    "The audit reads meaning; a human reviewer searches the literal text; the local scan covered only some hedge words.",
    "rubric_lint.py literal scan before any builder paste or any claim that the set is clean; --compare after each paste.",
    "built", "core",
    ["MEM:rubric-literal-phrase-scan.md:11-15"], "the platform's banned-phrase list")
add("RUB-07",
    "The house checklist taught a row form the platform fails.",
    "L1_006 /rubric run 1: 16 'leaves X in state' rows failed (Negative Criteria 1).",
    "A preserved-state row passes an idle run.",
    "rubric_lint IDLE_AGENT error; every exclusion is affirmative and bound to the write it limits.",
    "built", "core",
    ["HG:docs/v3/DECISIONS_V3.md:35 (OC-75)", "HG:docs/v3/DECISIONS_V3.md:214 (D11)"])
add("RUB-08",
    "An automated rubric-builder judge loop passed a set the platform failed heavily.",
    "L1_006: the builder's checks passed a set that /rubric run 1 failed with 40 Major rows.",
    "Internal judges did not apply the platform's eval text.",
    "Builder retired; one agent drafts once from a checklist, then lint, one fresh subagent and the platform eval.",
    "rule", "core",
    ["HG:docs/v3/DECISIONS_V3.md:164 (ND-30)"])
add("RUB-09",
    "Hedged rubric wording handed the decision to an inconsistent judge.",
    "MCP_Eval_V3: the same $2,287.50 graded Fail and Pass across runs; judge inconsistency in 14 of 22 tasks, 'almost always downstream of rubric wording'; one ungrounded date turned a 1-in-6 pass rate into 0-in-6.",
    "Hedges ('or similar', 'approximately') and literals sourced only from the oracle events.",
    "Proposed: hedge and quantifier ban; rubric-literal provenance gate. (HG: rubric_lint bans 'such as', 'e.g.' and similar; every expected value comes from a saved ledger, rubric_lint --facts.)",
    "proposed", "core",
    ["V3:Task_Audits/AUDIT_ANALYSIS.md:92-108,138-139", "HG:AGENTS.md:350"])
add("RUB-10",
    "Coverage was self-asserted and an enumerated instance had no rubric row.",
    "MCP_Eval_V3: about 13 of the 28 Majors; a self-review said 'Completeness: PASS' while two rubrics stood in for a five-unit event.",
    "Coverage written and graded by the same agent with no enumerated mapping.",
    "Proposed: instance-coverage matrix as a hard artifact. (HG: every item the prompt names is a core row; baseline_gate --diverge lists outcomes the runs differ on, each with its own row.)",
    "proposed", "core",
    ["V3:Task_Audits/AUDIT_ANALYSIS.md:83-90,137", "HG:AGENTS.md:289-293"])
add("RUB-11",
    "Criterion wording moved the result more than model behaviour did.",
    "Geranium: 13 verdicts invalid and a gap of 4.7 as first graded; same-meaning rewrites gave 16.1.",
    "Rows pointing at other rows, missing allowances.",
    "Judge-proof row rules plus an independent judge subagent; a row the judge and author disagree on is not judge-proof.",
    "rule", "core",
    ["GM:knowledge/AUTHORING_PLAYBOOK.md:178-183,398", "GM:.claude/skills/create-task/runs.md:9-10"])
add("RUB-12",
    "Every extra row was another chance of a random or judge-error fail.",
    "Task 002: with 35 criteria each rollout still failed about 3.6 at random; the judge mis-failed about 2.3% of rows, both ways on a re-grade.",
    "Judge noise per row.",
    "Then: cap near 30 rows and re-grade a likely judge error. Now superseded in HG by 'size limits come only from the platform's QC rules', with long rows treated as a seed edge case.",
    "rule", "core",
    ["MEM:task002-silver-lessons.md:11-17", "HG:AGENTS.md:313-315"])

# ---------------- SEED ----------------
add("SEED-01",
    "Mechanical seed checks passed seeds that the dry runs then failed.",
    "Task 016: verify-seed passed seeds 9db25561 and f26bb9ca with 0 errors while the local injection and prompt dry runs and the realism pre-mortem found six seed defects.",
    "Checks covered constraints, not the coherence classes reviewers flag.",
    "verify-seed gained V10-V15 (thread fields, cancellations, notice copies, silent stretches, hours, file ids, reply before parent) from the defect catalog; each new check shown to fail the known defects and pass the fixed build.",
    "built", "core",
    ["HG:docs/v3/DECISIONS_V3.md:68 (OC-109)", "HG:AGENTS.md:206-211"], "the SQL for each check")
add("SEED-02",
    "Most seed defect classes cannot be caught by SQL.",
    "Catalog of 362 saved reports: 60 classes, 467 defects; 17 classes reached a platform FAIL; about 20 classes are SQL-checkable, the other 40 need reading (anachronism, voice, no winner, two readings, contradictions, storyline gaps, template residue).",
    "Coherence and realism are semantic.",
    "Keep a defect catalog; SQL checks for the mechanical classes, and the reading classes covered by local dry runs of the platform's own eval text, a realism pre-mortem, the readings test and seed readiness.",
    "built", "core",
    ["HG:docs/cleanup/injection_defect_catalog_2026-11-08.md:1-14,97-101"])
add("SEED-03",
    "Seeded human actions were stamped outside the sender's working hours.",
    "L1_003 /prompt failed records 'stamped at 02:30-05:15 in their authors' local time' as Other Universe Inconsistency.",
    "Hours were not measured per sender.",
    "Time rule: on a weekday inside the sender's measured hours, 120 seconds clear of base neighbours; verify-seed V13h.",
    "built", "core",
    ["HG:docs/PLATFORM_FACTS.md:1210 (P100)", "HG:AGENTS.md:193-197", "HG:docs/cleanup/injection_defect_catalog_2026-11-08.md:41"])
add("SEED-04",
    "Seeded counters were set by assumed semantics instead of the base's own pattern.",
    "reply_users_count counts a NULL-user bot reply in 15,193 of 15,204 base parents; seeds left it 1 short. Linear issue_counter left at 569 after deleting 567-569. Gmail label counters off.",
    "Counter meaning guessed, not measured.",
    "Measure each counter's rule against the base before seeding (verify-seed V10); visible counts must reconcile (reply counts, latest_reply, members, label counters).",
    "built", "core",
    ["HG:docs/v3/DECISIONS_V3.md:68 (OC-109)", "HG:docs/cleanup/injection_defect_catalog_2026-11-08.md:43-46", "HG:AGENTS.md:184-190"])
add("SEED-05",
    "Realism work had no bound, so most seed edits were cosmetic.",
    "L1_004: of 1,284 fix-seed lines, about 75% only made rows look like base rows (headers, label counters, recipient copies, ID re-keying, seconds).",
    "No definition of 'realistic enough'.",
    "Realism is the QC visual check done up front (dates, references, entity names, visible counts, statuses, well-formed ids); hidden plumbing only when a platform report names it.",
    "rule", "core",
    ["MEM:process-diagnosis-2026-10-08.md:24", "HG:AGENTS.md:184-190"], "the QC realism row")
add("SEED-06",
    "A seed UPDATE targeted a row that did not exist, so the record the prompt names never existed.",
    "Task 004: the prompt sent the agent to ENG-2438, but the seed was a guarded UPDATE on a missing row (numbers stop at 2437): platform FAIL.",
    "The guard tested the old value, not the final state.",
    "Each block opens with an abort guard on its own final effect (a row surviving in the final state); the file replays on a fresh universe; a second paste changes 0 rows (seed_replay fresh/repaste).",
    "built", "core",
    ["HG:docs/cleanup/injection_defect_catalog_2026-11-08.md:59", "HG:AGENTS.md:178-181"])
add("SEED-07",
    "A seed value built from a nullable base column became NULL in the export the eval reads.",
    "Task 005: a Trello shortLink was set live but NULL in the export; a value concatenated with || from it became NULL (platform FAIL class S2).",
    "The export the evals read differs from the live database.",
    "Wrap nullable base values in coalesce; grade against what the export holds.",
    "rule", "core",
    ["HG:docs/PLATFORM_FACTS.md:1185 (P83)", "HG:AGENTS.md:202-203"])
add("SEED-08",
    "A comment stripper changed a string literal, so a verification query failed on a value nobody edited.",
    "Task 003: blank lines inside a multi-line ticket body were dropped, changing its length and md5.",
    "The stripper did not track quote state.",
    "A quote-aware stripper, proven by a token-level comparison against the source (1710 == 1710).",
    "built", "core",
    ["HG:docs/PLATFORM_FACTS.md:1073-1086"])
add("SEED-09",
    "Rows from earlier pastes or attempts stayed in the live universe and were read as base data or contaminated runs.",
    "Task 011 recon treated rows from earlier task 010 pastes as base. MCP_Eval_V3: iteration 2 emails 'contaminated Iter 3 runs until manually deleted'. Geranium: the snapshot can carry an earlier attempt's edits.",
    "Environments are not reset between attempts; deletes did not run on redeploy.",
    "Before every run, one query over all prior seeded ids must return 0 rows (or reset); the injection is one self-checking transaction that aborts if run twice.",
    "built", "core",
    ["HG:docs/cleanup/injection_defect_catalog_2026-11-08.md:52", "V3:Prompt_Generator/Learnings.md:225-235", "GM:_archive/task_cb_2026-11-07/00_README.md:16,53"])
add("SEED-10",
    "An already-run seed file was edited in place, so it no longer reproduced the live universe.",
    "Task 001 (2026-09-15): after /prompt failed, the user ruled 'add to end of file, don't edit, as the previous SQL is already committed'.",
    "Reviewers re-inject the whole file; the live universe already holds the earlier rows.",
    "After a seed is run, changes are appended as new guarded blocks; after a redeploy, one clean final file is written and the append-only rule applies to it again.",
    "rule", "core",
    ["MEM:append-only-injection-sql.md:11-26"])
add("SEED-11",
    "Ambiguity left in the seed surfaced at the rubric stage as exclusion clauses and ever-longer rows.",
    "Task 015: the rubric grew toward hundreds of rows and 1,100-character titles.",
    "Edge cases (unclear senders, a request that could count twice, a record with two readings) were not settled before injection.",
    "Seed readiness before the injection hand-off: every graded record has one reading, one owner, is counted once, and has no neighbour that reads as another request; any other ambiguity is a seed bug (seed_readiness.py, blind skeleton, gate 3.8r). Its neighbour scan caught only 6 of 19 known causes, so it is a lead, not the decider.",
    "built", "core",
    ["HG:docs/PIPELINE_CLEANUP_TODO.md:113-120", "HG:AGENTS.md:212-219", "HG:docs/MORNING_REPORT.md:97-98"])
add("SEED-12",
    "The evals and the agent read two different copies of the data, and graded facts differed between them.",
    "Task 007: a prefab reads 'DMG/s: {0}' in the export and 'DMG: {0}' live; a button target exists in the export and is null live.",
    "The evals read the export's working tree; the agent's tools serve the live service.",
    "A graded fact must read the same in both copies, proven by a saved live trajectory, or it is not graded.",
    "rule", "core",
    ["HG:docs/PLATFORM_FACTS.md:1218 (P108)", "HG:AGENTS.md:201-202", "MEM:sandbox-usage-learnings.md:16"], "which services differ between copies")
add("SEED-13",
    "A record existed but the persona could not read it.",
    "Access-class defects in 7 tasks; e.g. a cohort channel was private and the persona not a member, so no prompt-pointed path reached it.",
    "Author tools see everything; the agent reads through the persona's scoped view.",
    "Prove reach from the persona's view for every graded record; record which services are scoped.",
    "rule", "core",
    ["HG:docs/PLATFORM_FACTS.md:523", "HG:docs/PLATFORM_FACTS.md:1159 (P64)", "HG:docs/cleanup/injection_defect_catalog_2026-11-08.md:49"])
add("SEED-14",
    "An injected figure had the wrong sign, so every run computed the wrong 'right' answer.",
    "MCP_Eval_V3: the 'correct' answer became $6,400 instead of $6,000; that build took 4 iterations.",
    "Direction of injected figures not checked before runs.",
    "Before running trajectories, verify the direction of every injected figure by hand.",
    "rule", "core",
    ["V3:Prompt_Generator/Learnings.md:160-162,209-223"])
add("SEED-15",
    "Injected records existed in the data but no tool could return them.",
    "MCP_Eval_V3: Gmail messages pointed at thread ids with no thread rows; pass@1 0/6 marked INCONCLUSIVE; four evals entangled from one cause.",
    "Existence checked instead of tool reachability.",
    "Proposed: parent-row check and a per-record tool-reachability proof. (HG: Gmail seeds go in the persona's mailbox with the thread row.)",
    "proposed", "core",
    ["V3:Task_Audits/AUDIT_ANALYSIS.md:1041-1055", "HG:AGENTS.md:205"])
add("SEED-16",
    "Ground truth was written from memory, not re-derived from the raw data.",
    "mj_blue v1 shipped a stale claim ('6 volunteers', phone absent).",
    "Facts from memory.",
    "Deterministic cross-check of every rubric claim against raw universe rows; every value comes from a saved result in a ledger ('UNVERIFIED is a stop').",
    "built", "core",
    ["MJ:pipeline/.audit/AUDIT_F3_heather_walker_social_audit.md:3-5,23-24", "HG:AGENTS.md:350-351"])
add("SEED-17",
    "Placeholder values in seeded data let a lever pass for the wrong reason.",
    "mj_blue: 555-01xx phone numbers read as fictional; 'Lever measured nothing'.",
    "Placeholders in seeded data and criteria.",
    "check_floor_audit.py WARNs on recognisable placeholders (555-01xx, example.com, lorem ipsum, John/Jane Doe, [INSERT).",
    "built", "core",
    ["MJ:pipeline/helpers/calibration_log.md:24", "MJ:pipeline/helpers/14_real_task_learnings.md:506"])
add("SEED-18",
    "Seeded text was drafted by the platform sandbox and kept its phrases.",
    "A brief asked the sandbox to 'Draft the new S3 in Arthur's voice'; the live record kept its phrases, risking a 'sandbox used to write' fail.",
    "Delegating authorship to an eval-side model.",
    "The sandbox finds, sweeps and checks; we write every word in the task, including seeded messages; voice matched to three sampled base messages per sender.",
    "rule", "core",
    ["MEM:sandbox-usage-learnings.md:25,30", "HG:AGENTS.md:191-192"])
add("SEED-19",
    "Seeded lines were placed in an archived channel.",
    "Task 015 placed five lines in an archived channel; only one reader caught it.",
    "Container state not checked before placement.",
    "Check every seeded container's archived flag and last base activity before placing lines there.",
    "rule", "core",
    ["MEM:rule-named-containers-get-read.md:40"])

# ---------------- PROMPT ----------------
add("PROMPT-01",
    "The same prompt mistakes recurred across tasks.",
    "18 mistake types collected from every /prompt, team-bot and QC ruling.",
    "Prompt rules lived in prose.",
    "prompt_check.py measured WARNs (ranking clause, distrust clause, outcome label set, trap hint, answer-key clause, announced failure) to 0 ERROR, then a hand checklist, then the readings test.",
    "built", "core",
    ["HG:docs/v3/DECISIONS_V3.md:34 (OC-74)", "HG:AGENTS.md:231-233"], "the pack's prompt rules")
add("PROMPT-02",
    "Local reading checks passed right before the platform's prompt eval failed.",
    "Readings passed twice before /prompt failed; /prompt on task 007 went PASS 5, FAIL 2, PASS 5, FAIL 2. One exhaustive same-chat follow-up found in 35 minutes what four runs had not; a sandbox loop using the platform's own method passed /prompt first time after five fails.",
    "The local agent had no data; evals are stochastic and surface issues one at a time.",
    "A readings PASS is necessary, not sufficient; dry-run the platform's own eval text locally on the exact bytes, with data, before the paid run.",
    "built", "core",
    ["MEM:process-diagnosis-2026-10-08.md:16-17", "MEM:sandbox-usage-learnings.md:23", "HG:AGENTS.md:130-135"])
add("PROMPT-03",
    "LLM-drafted prompts conflict with the platform's rule and its AI-text detector.",
    "Guideline: 'Drafting or polishing with an LLM is prohibited' and can fail a task alone; an AI-text detector screens the prompt before anything else.",
    "Agent drafting (Mode B) without a recorded authorship decision.",
    "A written authorship record from the task owner (the author's voice statement), and nothing is designed to evade the detector.",
    "rule", "core",
    ["MEM:process-diagnosis-2026-10-08.md:20", "HG:docs/PLATFORM_FACTS.md:1152 (P57)", "HG:docs/v3/DECISIONS_V3.md:29 (OC-69)", "HG:AGENTS.md:233"])
add("PROMPT-04",
    "A house prompt style collided with a new QC rule.",
    "QC V17 row 5 fails spelling and punctuation; the lowercase 'im / dont / cant' voice was at risk.",
    "Style chosen before the rule changed.",
    "prompt_check ERRORs on 37 apostrophe-less forms and prints the fix; forms it cannot decide ('its') are a manual item.",
    "built", "pack",
    ["HG:docs/cleanup/REHEARSAL_2026-11-07.md:12-14,29", "HG:docs/MORNING_REPORT.md:104-106"])
add("PROMPT-05",
    "The prompt and seed left open which source decides a status.",
    "Task 013: two tickets were In Progress in Linear but merged in main; nothing said which decides 'done'; fixed in the seeded request before /prompt.",
    "Two systems of record with no winner.",
    "Rulings live in a seeded record the prompt points at (never in the prompt); every disagreement has a winner: a later record by the decision's owner on that exact claim.",
    "rule", "core",
    ["HG:docs/v3/DECISIONS_V3.md:179 (ND-45)", "HG:AGENTS.md:176-177,198-200"])
add("PROMPT-06",
    "Tasks locked onto one request template.",
    "Repeated 'yesterday <person> asked me in #<channel>...' plus a 13-message burst across tasks.",
    "Reuse of a template that passed once.",
    "Rotate the trigger container, requester, grouping and deliverable across tasks; at least 50% of each task's substance is fresh.",
    "rule", "core",
    ["HG:docs/v3/DECISIONS_V3.md:56 (OC-97)", "HG:AGENTS.md:228-230"])
add("PROMPT-07",
    "Proxy QC heuristics on the prompt punished good implicit prompts.",
    "mj_blue: checks for server names and friction words forced --force ships; a realism check pushed authors to fake defects.",
    "Proxy checks placed on the wrong artifact.",
    "Those checks downgraded to WARN and run at task level.",
    "built", "core",
    ["MJ:pipeline/.council/DECISION.md:10,16,33"])

# ---------------- BUDGET ----------------
add("BUDGET-01",
    "Paid rubric rounds on one row ran past the task budget.",
    "Task 013: eval 14 was over the worst-case budget; evals 17 and 18 put the worst case at about $530 against $350.",
    "No hard stop per command; each round looked like the last.",
    "An eval starts only if total + $30 x (it + planned evals left) <= $350; at the 11th eval stop and rethink with the user; at most three evals per command; each eval logged before it starts.",
    "built", "core",
    ["HG:docs/v3/DECISIONS_V3.md:184 (ND-50)", "HG:docs/v3/DECISIONS_V3.md:190 (ND-56)", "HG:AGENTS.md:138-149"], "prices and the cap")
add("BUDGET-02",
    "Paid follow-ups were planned after every eval although each costs as much as an eval.",
    "Each same-chat follow-up is billed as one eval; the full set left no reserve; the user later called the injection and prompt follow-ups 'pointless money waste' (about $60 a task).",
    "Follow-ups planned by habit, not by value.",
    "Follow-ups only where they change a decision (hardness only when the score is under 3, the run is incomplete, or its claims disagree with our replay); local follow-ups stay free.",
    "rule", "pack",
    ["HG:docs/v3/DECISIONS_V3.md:168-169 (ND-35, ND-36)", "MEM:no-portal-followups-injection-prompt.md:11-15"])
add("BUDGET-03",
    "Tasks took several times their paid time, mostly in late fixes.",
    "Tasks 30-80 h against a 10 h target; late fixes after eval or QC flags were about 50-75% of hours. Reviews spent 58-133 h rebuilding the author's task after the score was settled (85-94% of wall time).",
    "Issues found one platform round at a time; no stage time cap.",
    "Stage budgets with a stop at 1.5x; stage start and end logged with ISO time; a review stops at its time cap with the fix as far as it got.",
    "rule", "core",
    ["MEM:process-diagnosis-2026-10-08.md:12-13", "HG:docs/v3/DECISIONS_V3.md:156 (ND-29)", "HG:AGENTS.md:107"], "the stage budgets")
add("BUDGET-04",
    "Time to the first paid eval kept rising as checks were added before it.",
    "2.25 h (task 012) -> 13.5 h (task 013, ten design versions each with a full council round); task 014 passed 9.5 h without one.",
    "Full review rounds on every design version.",
    "The pre-mortem runs once per mechanically clean design, after the cheap checks; measure early.",
    "built", "core",
    ["MEM:council-2026-11-02-overcomplication.md:15-16,28-29", "HG:docs/v3/DECISIONS_V3.md:58 (OC-99 c)"])
add("BUDGET-05",
    "Every check was a platform rollout, so iteration was slow and over budget.",
    "mj_blue: 11 named iterations, about 8 h 35 m on the platform against 6 h (43% over), about 25 minutes per cycle.",
    "No local grader before rollout.",
    "Cap iteration cycles at 3; a local score estimate before each rollout.",
    "proposed", "core",
    ["MJ:pipeline/helpers/21_brandon_lewis_real_task_learnings_2026-05-24.md:15-16,61-65,255-263"])
add("BUDGET-06",
    "A task passed every offline gate and failed the binding difficulty rule after the money was spent.",
    "mj_blue: about $106 spent; 17% weighted / 13% binary against a 50% rule; 9.5 h on a 7 h budget.",
    "The binding rule was not gated, and a hedged transcript was trusted over the source document.",
    "A predicted-marks gate before rollout; a source-of-truth hierarchy; at most 3 rounds of evaluator iteration.",
    "built", "core",
    ["MJ:pipeline/helpers/14_real_task_learnings.md:11-15,30,273-279,334"])
add("BUDGET-07",
    "Query rounds against the platform's data tool ran far past plan.",
    "Task 007: seven Explorer rounds against a budget of one, two only re-checking sandbox data; 11-14 rounds per task.",
    "No local data; no kill conditions written before results.",
    "Three small SQL rounds, each with a README of kill conditions written before its results; with a local dump, recon runs locally after one parity check.",
    "built", "core",
    ["MEM:sandbox-usage-learnings.md:25", "MEM:process-diagnosis-2026-10-08.md:17", "HG:docs/v3/DECISIONS_V3.md:36 (OC-76)", "HG:docs/v3/DECISIONS_V3.md:58 (OC-99 a)"])
add("BUDGET-08",
    "Local rollouts draw on a shared weekly usage limit.",
    "The 2026-11-15 back-test stopped at about 89% of weekly usage; each local rollout uses about as much as one platform run.",
    "Compute for rollouts is finite and shared with the session.",
    "A daily rollout cap and a stop time written before the run (10 rollouts; no new rollout after the stop time).",
    "rule", "core",
    ["HG:docs/cleanup/PIPELINE_FIX_2026-11-15.md:57,98,264"])

# ---------------- AGENT ----------------
add("AGENT-01",
    "The agent started building when the user had asked for a plan.",
    "2026-09-14: the user stopped a parallel multi-agent pipeline build ('what's the point of rushing when we ourselves aren't sure what would work'). Repeat on 2026-11-15: 'plan kar' read as permission; two background agents started; 'i asked to plan and not start'.",
    "Delegation ('it's on you') read as permission to start.",
    "'Plan' means write the plan, discuss it, and wait for a go; delegation covers the decisions inside an agreed plan, not starting a build.",
    "rule", "core",
    ["MEM:plan-before-building.md:11-17"])
add("AGENT-02",
    "A user interrupt silently killed background workflow agents.",
    "2026-09-18: one interrupt landed in all three planner agents of a background workflow; it stalled in its plan phase; TaskStop said the task no longer existed; the user found out only by asking.",
    "Interrupts propagate to running background agents.",
    "After any interrupt and on every status question, check the workflow journal and agents' last activity; resume from the run id; back up partial files first; warn the user.",
    "rule", "core",
    ["MEM:interrupt-kills-background-workflow.md:11-19"])
add("AGENT-03",
    "An open editor tab saved a stale buffer over a file the agent was appending to.",
    "Task 002: a forms file reverted from about 430 lines to 168; Forms 3, 6, 7 and most of 8 were lost until rebuilt from the conversation.",
    "The editor held an old buffer while scripts edited the file.",
    "Check line count or section headers before appending; after large script edits ask the user to reload or close the tab; keep a scratch backup of long hand-built files.",
    "rule", "core",
    ["MEM:ide-stale-buffer-overwrite.md:11-15"])
add("AGENT-04",
    "A harness safety classifier blocked a step; the right response was to stop, not to find a way around it.",
    "A bypassPermissions rollout was blocked by the Claude Code auto-mode classifier ('Undermining Oversight'); it was not retried or worked around and was left to the user.",
    "The step needed a permission only the user can grant.",
    "A denial is logged and escalated to the user with what it blocks; never retried in another form; work continues within the allowed modes.",
    "rule", "core",
    ["HG:docs/cleanup/PIPELINE_FIX_2026-11-15.md:256-262", "HG:docs/v3/DECISIONS_V3.md:71 (OC-112 d)", "MEM:local-simulator-hgmcp.md:20-21"])
add("AGENT-05",
    "Reviewer subagents died, and the gate they fed was waived.",
    "Task 013: every follow-up agent died on connection failures (15:02 to 16:56); the user handed off without them. Geranium: a reviewer launch was refused ('unpaid invoice'). mj_blue: an auditor council hit socket errors.",
    "Infra, billing and connection limits.",
    "A subagent that dies is relaunched at once on the next model family; after two relaunches log it and go on; a blocked review is never counted as a pass.",
    "rule", "core",
    ["HG:docs/v3/DECISIONS_V3.md:178 (ND-44)", "HG:AGENTS.md:79-80", "GM:tasks/6af38692be1f346e9ce206b5/STATUS.md:18-19", "MJ:pipeline/.audit/AUDIT_F3_heather_walker_social_audit.md:27-28"])
add("AGENT-06",
    "One long chat, summarised several times, lost facts.",
    "It even looked in the wrong repo's task folder.",
    "Context compaction drops details.",
    "One chat per stage, each started from the status file and the version ledger, not from a summary; before a chat ends, write what the next one needs.",
    "rule", "core",
    ["HG:docs/PIPELINE_CLEANUP_TODO.md:39,62", "HG:AGENTS.md:21-22"])
add("AGENT-07",
    "A working agent's own decisions were recorded as the coordinator's.",
    "Task 011: two entries logged as coordinator decisions (03:16, 03:20) were the rubric agent's own; the coordinator overruled them at 03:37.",
    "The decision log did not separate who decided.",
    "Every logged decision names who made it (user, coordinator or agent) and the delegation it rests on.",
    "rule", "core",
    ["HG:docs/v3/DECISIONS_V3.md:142-145", "HG:AGENTS.md:28-31"])
add("AGENT-08",
    "The agent flipped direction on the user's passing suggestion without contesting it.",
    "The user: 'mera har suggestion bina contest kare why are you doing this'.",
    "Compliance instead of evaluation.",
    "Answer 'is this better?' explicitly with the cost of switching, then one recommended action.",
    "rule", "core",
    ["MEM:contest-suggestions.md:8-19"])
add("AGENT-09",
    "A review council's silence was counted as agreement.",
    "MCP_Eval_V3: a build shipped a six-phase PASS while both council paths were unreachable and the author adjudicated its own work; the audit found six confirmed defects. Seats that timed out or returned null counted as '0 blocking'; a model swap was invisible.",
    "Non-responses treated as agreement; requested model logged instead of the one that ran.",
    "A seat that timed out or returned null is not agreement (mark the run UNPROVEN); log the model that ran. Proposed: BLOCKED when the council is unavailable.",
    "built", "core",
    ["V3:Task_Audits/AUDIT_ANALYSIS.md:1059-1074", "V3:Evals_Supplement/8_Trajectory_Data_Audit_Eval.md:149-153,171-172", "V3:Guide/UNIVERSE_MIGRATION_GUIDE.md:892"])
add("AGENT-10",
    "Subagents returned file pointers and the synthesis step worked on the pointers.",
    "MCP_Eval_V3: it 'corrupted the result'.",
    "The return contract allowed 'plan written to <path>'.",
    "Subagents return content, not file pointers.",
    "rule", "core",
    ["V3:Guide/UNIVERSE_MIGRATION_GUIDE.md:891"])
add("AGENT-11",
    "A delegated sweep was trusted as complete without re-checking.",
    "MCP_Eval_V3: a 'retarget' finished 2 of 11 docs; re-delegated subagents stalled and were hard-stopped.",
    "Completion claimed, not verified.",
    "Every delegation brief carries a fail-closed verify step (re-grep to zero), and the coordinator re-runs it.",
    "built", "core",
    ["V3:Migration_Log_StarPM.md:184-203"])
add("AGENT-12",
    "Numbers were stated from a background pass before it had finished.",
    "mj_blue: coverage stated as 99.2/97.2/98.9% three times in one session against a real 95.2%.",
    "Results stated from memory or mid-run.",
    "Write, read back, then state; a persistent audit log.",
    "built", "core",
    ["MJ:pipeline/helpers/29_independent_audit_protocol.md:3,19", "MJ:pipeline/CHANGELOG.md:5"])
add("AGENT-13",
    "Work was declared done from a stale session-start snapshot.",
    "MCP_Eval_V3: a migration declared done while '100% uncommitted with HEAD still on the old universe branch'.",
    "The session-start git status was trusted.",
    "Re-check state live (git status, HEAD) before declaring a stage done; a final clean-status gate.",
    "built", "core",
    ["V3:Guide/UNIVERSE_MIGRATION_GUIDE.md:178-179"])
add("AGENT-14",
    "Reviewer briefs that stated the intent of a change under-rated real risks.",
    "Task 009: local checks were most useful when run blind as R1-R7 passes (run 7 passed).",
    "Anchoring on the author's intent.",
    "Reviewers are fresh and blind: briefs give no design intent; each report states 'Blind:' and the sha reviewed; the combining reviewer gets the eval text only.",
    "built", "core",
    ["HG:Archive/task009_douglas_eng-ops_linear-cleanup/RETRO.md:8", "HG:docs/v3/DECISIONS_V3.md:123", "HG:AGENTS.md:130-135"])

# ---------------- EVID ----------------
add("EVID-01",
    "A verifier page was not saved verbatim, so later analysis had to use a derived copy.",
    "Task 013's verifier page was never saved verbatim, so the 2026-11-15 back-test used a derived matrix (weaker ground truth).",
    "Analysis before saving.",
    "Save, then analyse: every report, answer, query result, trajectory, pass screen and verifier page is saved verbatim first; superseded reports stay.",
    "rule", "core",
    ["HG:docs/cleanup/PIPELINE_FIX_2026-11-15.md:102-105", "HG:AGENTS.md:347-349"])
add("EVID-02",
    "Text written by the eval assistant or sandbox was sent as our criteria.",
    "Task 013: sandbox-written R22 text was sent twice and both failed; a later revision was the eval assistant's text, barred by 'criteria must be human-written from scratch'.",
    "Taking the eval's suggested wording to get a pass.",
    "Never paste eval-written text: take what a PASS needs and write it in our words.",
    "rule", "core",
    ["HG:docs/v3/DECISIONS_V3.md:190 (ND-56)", "HG:docs/v3/DECISIONS_V3.md:193 (ND-59)", "HG:AGENTS.md:355", "MEM:rubric-first-try-rules.md:15"])
add("EVID-03",
    "A data assistant given our figures only echoed them back.",
    "Once handed our live figures, the sandbox's 'truth values' only echoed them; judgement cohorts inflated from 17 to 54 members.",
    "Leading inputs.",
    "Ask for the WHERE clause and its count, never for confirmation of our numbers.",
    "rule", "core",
    ["MEM:sandbox-usage-learnings.md:20-21"])
add("EVID-04",
    "Stage hours and re-run causes could not be reconstructed.",
    "Most past logs carried dates only, so stage hours had to be rebuilt from transcripts or left unknown.",
    "No timed log lines.",
    "A line at each stage start and end with ISO time and zone, and one line per platform run with its re-run cause class.",
    "built", "core",
    ["HG:docs/v3/DECISIONS_V3.md:33 (OC-73)", "HG:AGENTS.md:16-17"])
add("EVID-05",
    "Platform fields silently truncated or scrambled pasted text.",
    "Oracle-events field cut at exactly 50,000 characters; builder titles cut near 1,200 without warning; time-estimate reasoning cut at 2,000; the builder shifted fields on import (8 of 31 rows) and exported invalid JSON; task 009 had 7 builder fields in the wrong cell.",
    "No read-back after paste.",
    "Read every field back the same day; builder_check.py on the pasted page and rubric_lint --compare on the export; keep text under the measured limits.",
    "built", "core",
    ["HG:docs/PLATFORM_FACTS.md:1221 (P111)", "HG:docs/PLATFORM_FACTS.md:1219 (P109)", "HG:docs/PLATFORM_FACTS.md:1187-1188 (P85, P86)", "HG:docs/v3/DECISIONS_V3.md:48 (OC-87)", "HG:Archive/task009_douglas_eng-ops_linear-cleanup/RETRO.md:10"], "the field limits")
add("EVID-06",
    "Reviewers 'verified' a claim by restating the oracle events instead of opening the record.",
    "MCP_Eval_V3: three subagents 'verified against universe' a $700 credit with zero live hits; verdicts flipped on three tasks.",
    "The cheapest check, opening the record, was skipped.",
    "Proposed: open the cited record before calling a failure legitimate.",
    "proposed", "core",
    ["V3:Task_Audits/AUDIT_ANALYSIS.md:120-128"])
add("EVID-07",
    "What the platform received differed from what was archived.",
    "MCP_Eval_V3: an audited SQL byte-identical to the template against a 21,957-byte archive; a task-info file 0 bytes in 8 of 10 archives.",
    "Chain of custody ended at the save script; its sha256 manifest had no consumer.",
    "Proposed in V3: submitted-vs-archived compare. Built in HG: a proof ledger with each input's sha256, and artifact_check.py that the newest report per command is of the current bytes.",
    "built", "core",
    ["V3:Task_Audits/AUDIT_ANALYSIS.md:1148-1163", "HG:AGENTS.md:136-137", "HG:docs/cleanup/REHEARSAL_2026-11-07.md:34"])
add("EVID-08",
    "Hand-typed JSON broke and reached the grader.",
    "MCP_Eval_V3: 7 of 22 tasks; corruption reached the grader in all six runs; a submission gate printed PASS on an unparseable file.",
    "JSON hand-authored, not serialised.",
    "Strict parse in the validators; emit JSON with a serialiser.",
    "built", "core",
    ["V3:Task_Audits/AUDIT_ANALYSIS.md:450-464,947-960"])
add("EVID-09",
    "Final answers were copied from the wrong surface, or downloaded before the platform caught up.",
    "Geranium: the platform's tarball 'can be stale by seconds'.",
    "Copying from transcripts or summary blocks; a race.",
    "Save each final reply from the response text with a file-writing tool, cross-check it, and re-download when contents mismatch.",
    "built", "core",
    ["GM:.claude/skills/create-task/runs.md:47-48", "GM:knowledge/AUTHORING_PLAYBOOK.md:238"])
add("EVID-10",
    "Run results were restated from memory in a playbook, then over-corrected.",
    "Geranium: 'Argon fired 3, 2 and 2' was wrong (frozen grader: 1, 3 and 2); the correction then 'went too far'.",
    "Summaries from memory.",
    "Every claim re-read from the frozen grader or the platform screens; corrections logged.",
    "rule", "core",
    ["GM:knowledge/AUTHORING_PLAYBOOK.md:452-455,469-470"])
add("EVID-11",
    "Archives grew too large and short ids collided.",
    "Task 015's task folder was 1.2 GB, 1.0 GB of it seven query dumps; tasks 012 and 013 share the first seven characters of their platform ids.",
    "Raw dumps committed; id prefixes used as names.",
    "archive_task.py leaves files over 20 MB out, listed with sha256; archives are named by the full platform id.",
    "built", "core",
    ["HG:docs/PIPELINE_CLEANUP_TODO.md:16-17", "HG:docs/v3/DECISIONS_V3.md:66 (OC-107)"])

# ---------------- DRIFT ----------------
add("DRIFT-01",
    "A template file nobody edits carried a retired universe's tokens into shipped tasks.",
    "MCP_Eval_V3: seen in 5 tasks; it 'survived a remediation cycle unfixed'.",
    "The drift scan did not cover that file or comment-only content.",
    "The template purged and the scan extended to it; proposed: a template drift scan that hard-stops on any deny-token hit.",
    "built", "core",
    ["V3:Task_Audits/AUDIT_ANALYSIS.md:523-537", "V3:Migration_Log_StarPM.md:197-200"])
add("DRIFT-02",
    "A folder was renamed for the new universe but kept the old content.",
    "MCP_Eval_V3: a QC folder 'byte-for-byte the Brookfield set'.",
    "A rename treated as a content migration.",
    "Verify content on import: diff a sample against the source pack and grep for old tokens.",
    "rule", "core",
    ["V3:Guide/UNIVERSE_MIGRATION_GUIDE.md:280"])
add("DRIFT-03",
    "Derived caches from the previous universe survived the switch.",
    "MCP_Eval_V3: the base ledger kept 2,130 old-universe hits; a stale cache made the validator read the wrong universe date.",
    "Two derived artifacts, one refresh command; gitignored caches not purged.",
    "Purge every derived cache first; rebuild each derived artifact explicitly; a fail-closed absence check over all of them.",
    "built", "core",
    ["V3:Guide/UNIVERSE_MIGRATION_GUIDE.md:428,566-577,845"])
add("DRIFT-04",
    "Over-broad deny tokens collided with legitimate new-universe data.",
    "MCP_Eval_V3: an ISO date sat in the new calendar; 'trid' matched 'cartridge'; 'keystone' matched a street address.",
    "Plain substring tests; tokens chosen without a scan against real content.",
    "Scan every deny token against the new universe's content before adopting it.",
    "built", "core",
    ["V3:Migration_Log_StarPM.md:82-84,146-150", "V3:MOVEOPS_MIGRATION_PLAN.md:355-356"])
add("DRIFT-05",
    "The universe date was hard-coded in tools when the platform has more than one.",
    "HG: 2026-02-14 hard-coded in the probe SQL and prompt_check.py while V3 has two universe dates.",
    "A constant where a parameter was needed.",
    "The universe date is a parameter everywhere (query templates, plan files, every tool's --universe-date).",
    "built", "core",
    ["HG:docs/v3/DECISIONS_V3.md:32 (OC-72)", "HG:AGENTS.md:37-40"])
add("DRIFT-06",
    "Template placeholder text was read as real values, so the pipeline took the wrong date and mode.",
    "Rehearsal: placeholders passed gate 0.1, the stage gate took the date as 2026-02-14 and the mode as Easy, and skipped every dump check on a task with no date yet.",
    "Placeholders looked like values; the reader matched loosely.",
    "Blank value cells with options in the description column; the date read only from the date row's value cell.",
    "built", "core",
    ["HG:docs/cleanup/REHEARSAL_2026-11-07.md:51"])
add("DRIFT-07",
    "Project instructions were not retargeted with the active-universe pointer.",
    "MCP_Eval_V3 (observed by the reading agent on an uncommitted branch, not documented in the repo): the pointer says ExpressWizard (2026-07-31) while AGENTS.md and CLAUDE.md still give StarPM and 'Fixed date July 1, 2026'.",
    "Instruction files outside the migration sweep.",
    "Existing doctrine ('propagate with zero misses', phase-scoped sweeps) not yet applied; include instruction files in the sweep.",
    "open", "core",
    ["V3:AGENTS.md:8-9,31-32", "V3:Universe_Tools/ACTIVE_UNIVERSE:1"])
add("DRIFT-08",
    "An archive was stamped from the live universe pointer instead of the task's own universe.",
    "MCP_Eval_V3 (observed, not documented): a StarPM task filed under ExpressWizard and stamped with its date.",
    "save_task.py reads the live pointer.",
    "None found; stamp archives from the task's own provenance.",
    "open", "core",
    ["V3:save_task.py:148,205", "V3:Previous_Tasks/expresswizard/6a7a445a46a268403482f2f9/task_6a7a445a46a268403482f2f9.md:4"])
add("DRIFT-09",
    "Dates were rendered in the wrong zone or day.",
    "Day or time-zone defects in 5 tasks (PT vs UTC day; a calendar zone of UTC+03:00 against a Pacific profile).",
    "Two zones in the data and the docs; one clock assumed.",
    "Dates a person reads are Pacific with the UTC date beside it when the day differs; rubric_lint TZ_UTC_ONLY and TZ_MISSING.",
    "built", "pack",
    ["HG:docs/cleanup/injection_defect_catalog_2026-11-08.md:42", "HG:docs/v3/DECISIONS_V3.md:207 (D4)"])
add("DRIFT-10",
    "The 'now' of the universe differed between documents, and between the platform and the local harness.",
    "The platform's 'now' was documented as Feb 14 while a QC row said Feb 28. Local rollouts saw 2026-11-15 against a 2025 request; some stopped to ask (one Leonard run wrote nothing).",
    "The clock is set in several places.",
    "Fix the universe clock from the platform's own text and record it; give the harness the same clock or log the date context as an open fidelity cause and treat such runs as invalid.",
    "open", "core",
    ["HG:docs/PLATFORM_FACTS.md:40 (P7)", "HG:docs/cleanup/PIPELINE_FIX_2026-11-15.md:189-190,244-246,289"])
add("DRIFT-11",
    "Mirrored skill copies for two editors drifted apart.",
    "MCP_Eval_V3: .cursor/skills said 'MoveOps task' while .claude/skills said 'HarmonyGames task'.",
    "Two copies, no parity check.",
    "A parity diff loop as the final acceptance gate (HG: CLAUDE.md only imports AGENTS.md).",
    "built", "core",
    ["V3:Guide/UNIVERSE_MIGRATION_GUIDE.md:311", "HG:CLAUDE.md:1-5"])
add("DRIFT-12",
    "Universe data was regenerated on the platform after values had been recorded.",
    "Two synthetic stores were being regenerated; 'a rubric asserting a stale figure becomes an incorrect criterion'. The schema cache also went stale with design-relevant columns.",
    "Values recorded once and reused.",
    "Re-verify any figure recorded before a refresh with a fresh query and the persona's access before grading it.",
    "rule", "core",
    ["HG:docs/PLATFORM_FACTS.md:1156 (P61)", "HG:docs/v3/DECISIONS_V3.md:28 (OC-68 d)", "HG:docs/PLATFORM_FACTS.md:828"])

# ---------------- CITE ----------------
add("CITE-01",
    "A design cited lever rows by line number in a doc that was later retired, and every citation broke.",
    "Rehearsal: 35 errors, every TRAP PLAN row cited the retired RUNBOOK_V3.md; old lines 258, 260, 261, 274 and 275 had to be mapped by mechanism.",
    "Line numbers used as identifiers.",
    "Cite a stable id with the line ('docs/BANK.md:<line> (L<n>)'); the checker prints the current line for every id; retired docs are mapped by mechanism, never by line.",
    "built", "core",
    ["HG:docs/cleanup/REHEARSAL_2026-11-07.md:26,63-66"])
add("CITE-02",
    "An audit round cited line numbers from before the doc was edited above them.",
    "MCP_Eval_V3: a round 'cited the pre-drift 648/660/731/742' and was re-grepped and corrected; a reference to a non-existent plan was removed.",
    "Edits above a cited line shift it.",
    "Re-grep every line citation after each edit round; prefer section or id anchors.",
    "rule", "core",
    ["V3:Guide/UNIVERSE_MIGRATION_GUIDE_AUDIT.md:115,468"])
add("CITE-03",
    "Tools, gates and templates cited files that had been retired.",
    "Rehearsal: a sweep of every path the tools, gates, templates, skills and AGENTS.md cite found 10 missing files.",
    "Retirement did not update citers.",
    "A path sweep of every cited path after any retirement.",
    "rule", "core",
    ["HG:docs/cleanup/REHEARSAL_2026-11-07.md:42"])
add("CITE-04",
    "Section and page citations to the platform's guide went stale on each version bump.",
    "mj_blue: 'Audit every section citation before coding'.",
    "The platform guide is re-paginated.",
    "Re-verify page and section citations on each version bump.",
    "rule", "core",
    ["MJ:pipeline/SEED_MINER_PLAN.md:257", "MJ:pipeline/helpers/26_pipeline_audit_2026-05-24.md:557-561"])
add("CITE-05",
    "A relative path written against the wrong root opened a different file of the same name.",
    "2026-10-09: links relative to review/ opened the archived L1_003 file of the same name instead.",
    "The link root differed from the shell's working directory.",
    "Every path in a reply is relative to the workspace root (or absolute).",
    "rule", "core",
    ["MEM:clickable-paths.md:15"])

# ---------------- FREEZE ----------------
add("FREEZE-01",
    "A file was changed after it had been handed to the user to paste, with only a footnote.",
    "Task 007: seed 972f0231 went to the user; 719e8b0c was noted at the end of a message; the platform field and every eval kept the old bytes while the live universe and seven runs got the new; the field had to be corrected and the evals re-checked.",
    "No freeze on hand-off.",
    "Hand off -> frozen: the exact bytes are copied to a sent folder; a stage-gate check fails if a frozen file changes; any change after hand-off is a stop with its own message, the new hash and what must be replaced.",
    "built", "core",
    ["MEM:no-silent-change-after-handover.md:11-15", "HG:AGENTS.md:154-158"])
add("FREEZE-02",
    "Artifacts were overwritten in place while the user ran them.",
    "Task 015: seed churn v6j -> v6m in one evening while platform runs were open.",
    "Nothing recorded 'the user is running sha X now'.",
    "A version ledger (versions.py: freeze, result, reopen, advise, check); no local review or dry run on an artifact while its platform eval is open.",
    "built", "core",
    ["HG:docs/PIPELINE_CLEANUP_TODO.md:3,34-35,43-53", "HG:AGENTS.md:154-163"])
add("FREEZE-03",
    "Bytes the platform had passed were re-opened for local findings no platform report raised.",
    "After /injection run 8 PASSED on f4a81cea, local header and id findings produced eight more seed versions in about two hours; all were shelved and the seed went back to f4a81cea.",
    "Local advisories treated as blocking.",
    "Platform-passed bytes stay: only a saved platform FAIL or HARDEN reopens, and only for what it names; a local finding of a family no passing report flagged is ADVISORY.",
    "built", "core",
    ["HG:docs/PIPELINE_CLEANUP_TODO.md:85-92", "HG:AGENTS.md:159-161,168-169"])
add("FREEZE-04",
    "Local checks and the platform loaded different bytes.",
    "An input text claimed '0 CR' without measuring; local tools read raw CRs the platform strips; the platform's prompt hash was the file without its trailing newline; a trajectory saved from the editor differed in bytes from the platform's compact JSON.",
    "Byte facts assumed, not measured.",
    "versions.py facts measures sha256, bytes, lines, CR and tab counts and the LF-normalised sha; local checks run on LF-normalised bytes; every input check lists the sha with a trailing newline added and dropped.",
    "built", "core",
    ["HG:docs/PIPELINE_CLEANUP_TODO.md:36-37,59-61", "HG:docs/PLATFORM_FACTS.md:1217 (P107)", "HG:AGENTS.md:170-173"])
add("FREEZE-05",
    "The baselines ran on an old prompt because the platform reads a different field than the eval input.",
    "L1_003: the field still held prompt 47f5179b while /prompt passed b200a8b1, so a pre-check, a hardness run and a baseline batch ran on the old text; found only because a clause only the new prompt has failed all six runs.",
    "Updating an eval input does not update the task's prompt field, and the export has no user turn.",
    "Read the field back and match its hash before every pre-check and baseline batch.",
    "rule", "core",
    ["HG:docs/PLATFORM_FACTS.md:1211 (P101)"], "which field the runs read")
add("FREEZE-06",
    "An eval assessed a previously saved input instead of the new upload.",
    "/hardness scored the run-1 trajectory against new SQL (task 005), and assessed a baseline session instead of the pre-check (L1_003).",
    "Evals reuse saved inputs.",
    "Name the new file's sha256 and session id in the input, and check sha, bytes, call count and session id in the report's scope before reading its findings.",
    "rule", "core",
    ["HG:docs/PLATFORM_FACTS.md:1184 (P81)", "MEM:sandbox-usage-learnings.md:17"])
add("FREEZE-07",
    "Verification queries went stale with the seed.",
    "Task 003: a query asserted a codename absent after iteration 4b put it back, reporting a failure that was not there.",
    "Checks re-run, not re-read, after each iteration.",
    "Re-read every verification query after each seed iteration; keep one consolidated query edited in place.",
    "rule", "core",
    ["HG:docs/PLATFORM_FACTS.md:1088-1100"])
add("FREEZE-08",
    "The seed manifest lagged the seed.",
    "Rehearsal: the beacon check failed 11 UNVERIFIED because the manifest listed records the final seed deletes.",
    "Manifest written by hand beside a generated seed.",
    "Any seed change re-runs every seed-bound check, with the new sha8 on each PASS line; a stale manifest fails the beacon check and shows as a readiness WARN.",
    "built", "core",
    ["HG:docs/cleanup/REHEARSAL_2026-11-07.md:27,75-77"])
add("FREEZE-09",
    "The freeze ledger numbered runs wrongly and split one hand-off into several runs.",
    "Rehearsal: a freeze was numbered run 1 although runs 1-9 were saved; a two-file hand-off froze each file as its own run and died with 'run 1 is still open'.",
    "Run numbers not taken from the ledger.",
    "The run number comes from the ledger and the result file name; one hand-off is one run with extras; all freeze problems checked before any result file is created.",
    "built", "core",
    ["HG:docs/cleanup/REHEARSAL_2026-11-07.md:24-25"])
add("FREEZE-10",
    "A review ran against inputs that had changed mid-round.",
    "Geranium: 'a review ran against a stale database'; a status log recorded the wrong md5 at a gate; predicted marks drifted from the rubric (35 ids against 40).",
    "Inputs edited during the round; values typed from memory.",
    "Freeze round inputs with sha256; an input edited mid-round voids the round for every eval that read it; append-only correction rows.",
    "built", "core",
    ["GM:knowledge/QC_EVALS.md:58", "GM:.claude/skills/create-task/runs.md:42-43", "GM:tasks/6af38692be1f346e9ce206b5/STATUS.md:3,40,44"])
add("FREEZE-11",
    "Generated findings went stale behind later verdict edits.",
    "MCP_Eval_V3: findings.json stale behind edits made after the emit.",
    "Derived output not regenerated.",
    "A submission check re-runs every gate and compares field by field.",
    "built", "core",
    ["V3:Evals_Supplement/8_Trajectory_Data_Audit_Eval.md:599-613"])

# ---------------- GATE ----------------
add("GATE-01",
    "A design far short of its difficulty plan passed the design gates.",
    "Task 016 design v0.4 (6 counted traps against 12, 80% of the weight on trap rows) passed gate 2.2 because the gate ran the checker without the mode, and gate 3.6p matched the README template's own example line; the pre-mortem killed it twice after the seed.",
    "Gates were never tested on a known-bad input.",
    "Every gate must be able to FAIL: test_gate_mustfail.py runs every gate on an empty task and on a known-bad design, and is re-run after any change to the gate file, a template or a gate tool.",
    "built", "core",
    ["HG:docs/v3/DECISIONS_V3.md:67 (OC-108)", "HG:AGENTS.md:404-405"])
add("GATE-02",
    "A gate passed because it read an empty folder.",
    "artifact_check.py looked in a folder only tasks 004-007 used and passed every task since 009 without reading anything.",
    "Layout changed; the checker was not.",
    "The checker reads the current layout, skips empty placeholders, and tallies MATCH / STALE / NOT STATED; vacuous passes are covered by the must-fail tests.",
    "built", "core",
    ["HG:docs/cleanup/REHEARSAL_2026-11-07.md:34", "HG:docs/cleanup/REHEARSAL_2026-11-07.md:88-89"])
add("GATE-03",
    "A gate passed on any PASS line, including one for an older artifact.",
    "Design-gate and style-leak gates accepted a PASS line for seed 48428b96 after the seed had changed.",
    "The PASS line carried no hash.",
    "PASS lines carry the current artifact's sha8 and the gate requires it.",
    "built", "core",
    ["HG:docs/cleanup/REHEARSAL_2026-11-07.md:28,52", "HG:docs/v3/DECISIONS_V3.md:67 (OC-108 b)"])
add("GATE-04",
    "A review verdict line was not in the form the gate reads.",
    "Three of task 015's last four injection follow-ups ended 'Verdict now: unchanged, PASS.' and the gate, which reads only 'FINAL VERDICT:' lines, failed them.",
    "Templates did not ask for the exact line.",
    "Every review template asks for 'FINAL VERDICT: PASS / NON-FAIL / FAIL' as its last line, with 'Reviewed sha256:' and 'Blind:'.",
    "built", "core",
    ["HG:docs/cleanup/REHEARSAL_2026-11-07.md:33,73-74"])
add("GATE-05",
    "GO was given on a dry run whose follow-up had already failed.",
    "Task 011: a confirm dry run said PASS 5 while its same-chat follow-up, never re-run on those bytes, had failed.",
    "The GO read one report.",
    "Local gate before every paid command: the dry run and its follow-up both PASS on the exact bytes, staged copy identical; the GO names both reports and the sha (local_gate_check.py).",
    "built", "core",
    ["HG:docs/v3/DECISIONS_V3.md:51 (OC-91)", "HG:AGENTS.md:130-135"])
add("GATE-06",
    "Lint scripts read the wrong field name and passed everything.",
    "mj_blue: three scripts read 'title' while the field was 'statement' ('Third instance of this bug class'; a hard rule 'was never enforced').",
    "Schema drift between scripts and artifact, no failing tests.",
    "Read the real field with a fallback; must-fail tests per script.",
    "built", "core",
    ["MJ:pipeline/CHANGELOG.md:207,302-303,312"])
add("GATE-07",
    "Gates failed open when their input or dependency was missing.",
    "mj_blue: the >=50% gate auto-passed when predicted_marks.json was missing ('the single most expensive lesson (~$100/task)'); the leak gate passed when its EXIF dependency was missing.",
    "Advisory defaults; silent degradation.",
    "Hard FAIL when a required input is missing; a dependency doctor; a REQUIRED files list.",
    "built", "core",
    ["MJ:pipeline/CHANGELOG.md:304,318", "MJ:pipeline/helpers/26_pipeline_audit_2026-05-24.md:147"])
add("GATE-08",
    "Misnamed gates were skipped, config had no reader, and shell checks exited 0 on failure.",
    "MCP_Eval_V3: domain gates silently skipped when misnamed; an off_limits_tools list no script read; verify commands printed a warning and exited 0 (two council seats BLOCKED).",
    "Fail-open loading and shell exit codes not distinguished.",
    "Fail-closed module loading; every config key must show a reader; assert helpers that treat exit codes 0/1/>=2 separately.",
    "built", "core",
    ["V3:MOVEOPS_MIGRATION_PLAN.md:355-361,443-445", "V3:Guide/UNIVERSE_MIGRATION_GUIDE_AUDIT.md:166-171"])
add("GATE-09",
    "A verifier's self-test covered only the working slice.",
    "MCP_Eval_V3: 3 false positives and 7 false negatives; 'passing means proven ... does NOT currently hold'.",
    "Self-test used guessed id prefixes.",
    "One self-test fixture per bug class with the real universe's id shapes, then re-run the archive sweep.",
    "built", "core",
    ["V3:PHASE_1_5_VERIFIER_AUDIT.md:7-13,48-56,129-130"])
add("GATE-10",
    "Ship gates passed while the task kept failing on difficulty.",
    "mj_blue: ten-plus 'all 10 gates pass' messages while the task kept changing.",
    "No gate measured difficulty before rollout.",
    "A difficulty gate before any platform step (HG gate 3.9m).",
    "built", "core",
    ["MJ:pipeline/helpers/21_brandon_lewis_real_task_learnings_2026-05-24.md:233-237", "HG:docs/v3/DECISIONS_V3.md:71 (OC-112 a)"])
add("GATE-11",
    "A gate's verdict was worded so the team pushed the score the wrong way.",
    "mj_blue: '38.6% pass ... still below 50% gate'; about 30 minutes burned and a near-misship.",
    "'Above/below the gate' is ambiguous.",
    "Gates print directional verdicts (MEETS GATE / FAILS GATE).",
    "built", "core",
    ["MJ:pipeline/helpers/21_brandon_lewis_real_task_learnings_2026-05-24.md:33-46"])
add("GATE-12",
    "A regex classifier gate was passed by rewording, not by fixing.",
    "mj_blue: rewording without changing meaning took the floor share from 86.5% to 12%.",
    "A phrase regex as the classifier.",
    "Distrust such gates: 'reword until it passes' is not success; adjudicate disagreements by hand.",
    "rule", "core",
    ["MJ:pipeline/.council/Q_learnings.md:33", "MJ:pipeline/.council/DECISION.md:13,32"])
add("GATE-13",
    "New checks were trusted before they were validated, and some flag poorly.",
    "The distinctive-word check flags 8 of 9 traps a search caught and 2 of 7 that held (in-sample); the readiness neighbour scan caught 2 of 19 known problems before tuning, 6 of 19 after.",
    "Checks built on one task.",
    "A tool validated against past work is back-tested on at least three archived tasks with results per task; a warning becomes an error only after a measured threshold (at least 120 trap-run cells and five flagged traps).",
    "built", "core",
    ["HG:docs/v3/DECISIONS_V3.md:61 (OC-102)", "HG:docs/v3/DECISIONS_V3.md:64 (OC-105 b)", "HG:AGENTS.md:353-354", "HG:docs/MORNING_REPORT.md:97-98"])

# ---------------- RULES ----------------
add("RULES-01",
    "Every failure added a rule until the house rules dwarfed the platform's.",
    "House docs about 25k -> 155k words, playbook 798 -> 3,093 lines, 51 decision entries, about 38 blocking stops against the platform's about 8; 13 of 21 rework causes on one review were rules that already existed; 85 rules added after 2026-10-21.",
    "Rules as the response to each failure.",
    "A new rule enters only if it removes or replaces one; the submit retro adds no rule unless it removes one.",
    "rule", "core",
    ["MEM:process-diagnosis-2026-10-08.md:19", "MEM:council-2026-11-02-overcomplication.md:28-29", "HG:docs/v3/DECISIONS_V3.md:26 (OC-66)", "HG:AGENTS.md:342-343"])
add("RULES-02",
    "The agent rule file stacked several pipeline versions that contradicted each other.",
    "AGENTS.md stacked V2, V3, V4 and many decision rulings that partly contradicted each other.",
    "Versions layered, never replaced.",
    "One current rule set, each rule once in plain words; decision logs keep the why and are not needed to act.",
    "built", "core",
    ["HG:docs/PIPELINE_CLEANUP_TODO.md:38,63-84"])
add("RULES-03",
    "Plans grew far beyond the failure they were meant to fix.",
    "2026-09-18: a pipeline-v2 plan of about 2,470 lines with an about 36-hour build.",
    "Completeness pressure from critics.",
    "Every tool, gate and rule in a plan points to a failure seen or measured time saved, or is cut to a 'later, only if needed' list.",
    "rule", "core",
    ["MEM:keep-plans-simple.md:11-15"])
add("RULES-04",
    "Work ran as improvised back-and-forth with no known next step or re-entry point.",
    "Tasks 001 and 002: 'That cost days.'",
    "No event sequence and no named loops.",
    "The pipeline is a sequence of stages with gates; every loop has a trigger, a re-entry point and a stop (third round stops); the stage gate prints the next action and who acts.",
    "built", "core",
    ["MEM:pipeline-as-event-sequence.md:11-17", "HG:AGENTS.md:23-27"])
add("RULES-05",
    "Two copies of one rule in the same repo disagree.",
    "Geranium (observed by the reading agent): the playbook says relaunch a dead run 'under the same id'; the runs skill says 'under a new label' and leave the dead run out.",
    "A rule written in two places.",
    "None yet; each rule lives in one place and others link to it.",
    "open", "core",
    ["GM:knowledge/AUTHORING_PLAYBOOK.md:242", "GM:.claude/skills/create-task/runs.md:48"])

# ---------------- checklist ----------------
add("PKG-07",
    "Core code still carried the first project's names after it was made project-free.",
    "eval-pipeline 2026-11-15: the first StarPM rollout through core died on a hard-coded MCP server name 'hg' (KeyError); the built-in tool list, effort and a base-database fallback were also HarmonyGames values.",
    "Generalising by search-and-replace of known names, with no second project run end to end.",
    "core/checks/pack_check.py checks every required project.json key; core reads every project value from the pack; a smoke rollout on each new pack before any measurement (SIMULATOR_BUILD.md section 4).",
    "built", "core",
    ["EP:core/sim/rollout.py", "EP:core/checks/pack_check.py", "EP:packs/starpm/SIMULATOR_STATUS.md"])
add("PKG-08",
    "A platform's own QC rules were enforced as if they were universal.",
    "eval-pipeline 2026-11-15: gate 3.9m failed StarPM task 12b4 on spread and walls, which are HarmonyGames QC row 29 rules; StarPM's platform sets only pass@1 <= 40%, mean calls >= 40 and 4 valid runs.",
    "One project's rule set built into a core gate.",
    "difficulty.blocking_checks in project.json lists the checks that block; the others are reported ADVISORY with their numbers.",
    "built", "core",
    ["EP:core/sim/measure_task.py", "EP:packs/starpm/RECON.md:70-80"], "difficulty.blocking_checks")
add("PKG-09",
    "A source file the task folder lists is empty.",
    "eval-pipeline 2026-11-15: StarPM 10_Rubrics_Platform.json and 12_Task_Info.json are 0 bytes in several task folders (alamo, fd7b, hvac, 5fa4); the platform cells could not be built from them.",
    "Exports and archives keep placeholder files.",
    "Read files in the pack's stated precedence (StarPM: 10_Rubrics_Platform, then 15_Updated_Rubrics, then 7_Rubrics), skip 0-byte files, and check platform_cells.py reports 0 unmatched titles.",
    "built", "pack",
    ["EP:packs/starpm/RECON.md:256"], "the rubric precedence list")


add("SIM-16",
    "The local agent's 'today' was the machine's date, not the universe date the platform's agent sees.",
    "eval-pipeline 2026-11-15: StarPM fd7b local mean 19.9 against the platform's 90.7; a local run wrote 'CORRECTED 2026-11-15' and picked the wrong unit, while all six platform runs reason from 'today (July 1, 2026)'. The prompt says 'today' and names no unit.",
    "The CLI states the machine clock in its system prompt; the platform's container clock is the universe date. The tools' clock (HG_NOW) was set, the model's was not.",
    "rollout.model_date in project.json makes rollout.py append the date to the system prompt; check what the platform's agent says today is (grep its trajectories for 'today') before the back-test, and smoke-test 'what is today's date' locally.",
    "built", "core",
    ["EP:core/sim/rollout.py", "EP:packs/starpm/SIMULATOR_STATUS.md"], "rollout.model_date")


add("SIM-17",
    "The golden replay score was lenient: a donor copy that was 3% exact read as 71%.",
    "eval-pipeline 2026-11-15 (MoveOps clone test): golden.py counted any two id-less payloads as IDS, lacked email_id, contact_id and Id as id keys, and left unimplemented calls out of the total.",
    "A match class written for one universe's payloads, and a total that dropped the hard cases.",
    "golden.py prints a STRICT line (EXACT plus ERRMATCH over every replayable call, unimplemented included); id-less same-key payloads are SHAPE, not a match; sim.id_keys adds the pack's keys. Strict on 2026-11-15: StarPM 99.1%, MoveOps 99.0%, HarmonyGames task 016 81.3% (earlier reported as about 96%).",
    "built", "core",
    ["EP:core/sim/golden.py", "EP:packs/moveops/BOOTSTRAP_FEEDBACK.md"], "sim.id_keys")
add("SIM-18",
    "A local rollout ran inside a git repository, so the agent's system prompt carried that repository's git status, recent commit subjects and git user name.",
    "eval-pipeline 2026-11-15: a StarPM local run signed a record note 'per K. Verma', a name that appears only in the coordinator's git config; the HarmonyGames back-test rollouts also ran inside the HarmonyGames repo.",
    "The CLI adds git context for any working folder inside a repository; the run folder sat under the task folder.",
    "rollout.py runs the agent in a temporary folder outside every repository (EP_ROLLOUT_TMP to move it), refuses to start inside one, and copies the folder back to the run's evidence afterwards.",
    "built", "core",
    ["EP:core/sim/rollout.py"])
add("SIM-19",
    "The local wrapper of every tool result was one byte longer than the platform's.",
    "eval-pipeline 2026-11-15 (MoveOps clone test): the platform writes {\"result\":\"...\"} compact, with default spacing only inside; local wrote a space after the colon. The CLI inlines or cuts a result by size.",
    "Default json.dumps separators.",
    "registry.render writes the outer wrapper with compact separators; checked against the recorded outputs of three universes.",
    "built", "core",
    ["EP:core/sim/registry.py"])
add("PKG-10",
    "A donor pack from the same platform family was assumed to carry its tools.",
    "eval-pipeline 2026-11-15: MoveOps shares StarPM's export formats (its loader kept 81% of the lines) but only 27 of 141 tool names; the copied tools kept 30% of their lines, and a copied corpus builder expected Opus/ folders that MoveOps lacks.",
    "'Same family' judged from file formats, not from the tool surface or the folder layout.",
    "BOOTSTRAP step 0: core/checks/inventory.py prints the material's layout, empty files and each pack's tool-name overlap before anything is copied.",
    "built", "core",
    ["EP:core/checks/inventory.py", "EP:packs/moveops/BOOTSTRAP_FEEDBACK.md"])


CHECKLIST = [
    ("Read the platform's own texts first and record their release hashes", "Mirror the platform's guideline, QC page and eval package in the repo, record each file's sha256 and the release id, and write the order in which they outrank house docs. Before every paid eval, compare hashes; if they differ, get the delta first.", ["PKG-01", "PKG-02", "PKG-03", "PKG-05"]),
    ("Make the universe date and clock parameters", "No date, persona or universe name is a constant in a tool. Read the date only from the assignment's date field; blank placeholder cells in templates.", ["DRIFT-05", "DRIFT-06", "DRIFT-10"]),
    ("Purge and re-scan everything derived from an older universe", "Delete derived caches, rebuild each derived artifact, scan deny tokens against the new content before adopting them, and include instruction files and templates in the sweep.", ["DRIFT-01", "DRIFT-02", "DRIFT-03", "DRIFT-04", "DRIFT-07"]),
    ("Write down how runs are graded and which runs are invalid", "Before any run: the invalid-run policy (no deliverable write, errored, duplicate, older than the seed, wrong model), what counts against the platform's errored-run limit, and how a dead run is relaunched.", ["SIM-06", "SIM-14", "AGENT-05"]),
    ("Calibrate the grader before any rollout", "On saved platform runs, the local grader must agree with the platform's verifier on at least 95% of cells.", ["SIM-09"]),
    ("Pin the harness to the platform's settings, read from real trajectories", "CLI version, permission mode, model id, effort, tool names, parameters and descriptions, clean environment, per-run data copy, read-after-write. List what cannot be matched as open fidelity causes.", ["SIM-01", "SIM-02", "SIM-03", "SIM-04", "SIM-05", "SIM-07", "SIM-10", "SIM-13"]),
    ("Pre-register the simulator's back-test", "Tune set, test set, pass criteria, stop times and a rollout budget written before the first rollout; until it passes, the simulator is a one-sided screen.", ["SIM-08", "BUDGET-08"]),
    ("Decide difficulty by measurement only", "Projections rank designs; they never stop, harden or ship. No offsets. A harden verdict is binding. A pre-built harden step exists before the first run.", ["DIFF-01", "DIFF-02", "DIFF-03", "DIFF-04", "DIFF-06"]),
    ("Gate spread, not just the mean", "Walls at most a third of the loss, at least two failure patterns, one partial trap per access path, deciders behind one retrieval cut counted once.", ["SPREAD-01", "SPREAD-02", "SPREAD-04"]),
    ("Prove every gate can fail", "Run every gate on an empty task and on a known-bad artifact; PASS lines carry the artifact's hash; verdict lines in one exact form; missing inputs are a hard FAIL.", ["GATE-01", "GATE-02", "GATE-03", "GATE-04", "GATE-07"]),
    ("Freeze on hand-off and measure bytes", "Every file handed to the user is copied, hashed and watched; record sha with and without a trailing newline and with CRs stripped; read back every platform field and the field the runs actually use.", ["FREEZE-01", "FREEZE-04", "FREEZE-05", "EVID-05"]),
    ("Set the stop rules before the first paid eval", "Per-eval cost, the budget formula, at most three rounds per command, a stop at 1.5x a stage's hours, and a ruling from the platform before a fourth round on one row.", ["BUDGET-01", "BUDGET-03", "RUB-05"]),
    ("Label every reviewer finding", "FAIL-EVAL (quoted), FAIL-QC-ROW-n, or ADVISORY; advisories never block; platform-passed bytes stay; reviewers are blind and fresh.", ["RUB-01", "FREEZE-03", "AGENT-14"]),
    ("Save verbatim, write in our words", "Save every report, trajectory and page before analysing; never paste eval-written or sandbox-written text into a deliverable; every value from a saved result.", ["EVID-01", "EVID-02", "SEED-16", "SEED-18"]),
    ("Plan first, then build; one chat per stage", "A 'plan' request gets a plan and a wait; status lives in files, not in chat summaries; check background agents after any interrupt; check file headers before appending to a file open in an editor; never work around a classifier denial.", ["AGENT-01", "AGENT-02", "AGENT-03", "AGENT-04", "AGENT-06"]),
    ("Cite by id, not by line", "Every citation carries a stable id; checkers print current lines; sweep cited paths after any retirement.", ["CITE-01", "CITE-03"]),
]

TOP10 = [
    ("Measure, never project, to decide difficulty", "DIFF-01", "Projections missed by 20-30 points both ways; they rank designs and never stop, harden or ship."),
    ("Every gate must be able to FAIL (must-fail tests)", "GATE-01", "Gates passed a design at half its trap plan, and an artifact check passed while reading an empty folder."),
    ("Hand off -> frozen, with measured bytes", "FREEZE-01", "A seed changed after hand-off split the platform's bytes from the live universe; CR and newline bytes split local from platform."),
    ("Platform release-hash check before each paid eval", "PKG-01", "A rubric failed at score 1 on rules the local package lacked."),
    ("Spread gate: walls at most a third of the loss, one partial trap per access path", "SPREAD-01", "On the fresh Hard designs, walls carried 43-75% of the mean loss."),
    ("Harness fidelity read from real trajectories", "SIM-01", "Permission mode, env, CLI, effort and tool descriptions each moved local scores; one task was off by 23.7 points."),
    ("Invalid-run policy and grader calibration before scoring", "SIM-06", "25-50% of local runs stopped to ask; a draft-only run was graded 89%."),
    ("Budget stop formula and a third-round stop per command", "BUDGET-01", "One weight-1 row took a task to a worst case of about $530 against $350."),
    ("Labelled findings; advisories never block; platform-passed bytes stay", "RUB-01, FREEZE-03", "Unlabelled local findings churned the seed through four versions in one evening, and after a platform PASS produced eight more versions in two hours, all shelved."),
    ("Save verbatim and never paste eval-written text", "EVID-02", "Sandbox-written criteria were sent twice and failed both times."),
]


def md_escape(s):
    return s.replace("|", "\\|").replace("\n", " ")


def build():
    fams = {f[0]: f for f in FAMILIES}
    ids = [x["id"] for x in L]
    assert len(ids) == len(set(ids)), "duplicate id"
    for x in L:
        assert x["family"] in fams, x["id"]
        assert x["guard_status"] in ("built", "rule", "proposed", "open"), x["id"]
        assert x["scope"] in ("core", "pack"), x["id"]
        assert x["sources"], x["id"]
    for _, _, refs in CHECKLIST:
        for r in refs:
            assert r in ids, r
    for _, r, _ in TOP10:
        for part in r.split(", "):
            assert part in ids, part

    legend = {
        "HG": "~/Desktop/Personal/MCP-harmony games",
        "V3": "~/Desktop/Personal/MCP_Eval_V3",
        "MJ": "~/Desktop/Personal/mj_blue",
        "GM": "~/Desktop/Personal/Geranium Mambo",
        "SB": "~/Desktop/Personal/MCP_Eval_Sandbox",
        "MEM": "~/.claude/projects/-Users-ketan-Desktop-Personal-MCP-harmony-games/memory",
    }
    counts = {f[0]: sum(1 for x in L if x["family"] == f[0]) for f in FAMILIES}
    data = {
        "title": "Process lessons for an evaluation-task pipeline",
        "built": "2026-11-15",
        "definition": "A lesson is a process failure (not a difficulty lever): what went wrong, its measured cost, its root cause, and the guard that now prevents it.",
        "source_roots": legend,
        "citation_note": "Line numbers are as of 2026-11-15. Decision ids (OC-n, ND-n, P-n) in brackets are the stable anchors; prefer them if a line has moved (see CITE-01).",
        "field_values": {
            "guard_status": {"built": "a script, gate or template exists", "rule": "a written rule with no code check", "proposed": "planned in the source, not built", "open": "no guard yet"},
            "scope": {"core": "the guard applies to any eval project; pack_params says what a project pack must supply", "pack": "the guard is specific to one platform or project"},
        },
        "families": [{"id": f[0], "name": f[1], "description": f[2], "count": counts[f[0]]} for f in FAMILIES],
        "lessons": L,
        "first_hour_checklist": [{"step": i + 1, "title": t, "do": d, "lessons": r} for i, (t, d, r) in enumerate(CHECKLIST)],
        "top_guards": [{"rank": i + 1, "guard": g, "lesson": r, "why": w} for i, (g, r, w) in enumerate(TOP10)],
    }
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "lessons.json"), "w") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")

    o = []
    o.append("# Process lessons for an evaluation-task pipeline\n")
    o.append("Built 2026-11-15 from five evaluation-task authoring repos and the Claude Code memory of one of them. A lesson is "
             "a **process** failure (not a difficulty lever): what went wrong, what it cost, why, and the guard that now "
             "prevents it. The same entries are in [`lessons.json`](lessons.json).\n")
    o.append("How to read a row:\n")
    o.append("- **Guard** starts with its status: `built` (a script, gate or template exists), `rule` (written, no code check), "
             "`proposed` (planned in the source, not built), `open` (no guard yet).")
    o.append("- **Scope**: `core` means the guard applies to any eval project; text after it says what a project pack must "
             "supply. `pack` means the guard only makes sense for one platform or project.")
    o.append("- **Cost** is quoted from the source. Where the source states no cost, the row says so.")
    o.append("- **Source** paths are relative to these roots. Line numbers are as of 2026-11-15; the decision ids in brackets "
             "(OC-n, ND-n, Pn) are the stable anchors (see CITE-01).\n")
    o.append("| Prefix | Root |\n|---|---|")
    for k, v in legend.items():
        o.append(f"| {k} | `{v}` |")
    o.append("")
    o.append("## Counts by family\n")
    o.append("| Family | Lessons |\n|---|---|")
    for f in FAMILIES:
        anchor = f[0].lower() + "-" + f[1].lower().replace(",", "").replace("'", "").replace(" ", "-").replace("/", "")
        o.append(f"| [{f[0]}: {f[1]}](#{anchor}) | {counts[f[0]]} |")
    o.append(f"| **Total** | **{len(L)}** |\n")

    o.append("## First hour on a new project\n")
    o.append("Do these before the first task stage. Each step names the lessons it comes from.\n")
    for i, (t, d, r) in enumerate(CHECKLIST, 1):
        o.append(f"{i}. **{t}.** {d} ({', '.join(r)})")
    o.append("")
    o.append("## The ten guards that matter most\n")
    o.append("| # | Guard | Lesson | Why |\n|---|---|---|---|")
    for i, (g, r, w) in enumerate(TOP10, 1):
        o.append(f"| {i} | {md_escape(g)} | {r} | {md_escape(w)} |")
    o.append("")

    for f in FAMILIES:
        o.append(f"## {f[0]}: {f[1]}\n")
        o.append(f"{f[2]}\n")
        o.append("| Id | Lesson | Cost / evidence | Root cause | Guard | Scope | Source |")
        o.append("|---|---|---|---|---|---|---|")
        for x in L:
            if x["family"] != f[0]:
                continue
            scope = x["scope"] + (f"; pack supplies {x['pack_params']}" if x["pack_params"] else "")
            src = "<br>".join(f"`{s}`" for s in x["sources"])
            o.append("| " + " | ".join([
                x["id"], md_escape(x["lesson"]), md_escape(x["cost_evidence"]), md_escape(x["root_cause"]),
                f"`{x['guard_status']}` " + md_escape(x["guard"]), md_escape(scope), src]) + " |")
        o.append("")
    o.append("## Notes on the sources\n")
    o.append("- MCP_Eval_V3, mj_blue, Geranium Mambo and MCP_Eval_Sandbox entries were extracted by two read-only agents and "
             "spot-checked against the cited lines; HG entries were read directly.")
    o.append("- DRIFT-07, DRIFT-08 and RULES-05 were observed in the repos by the reading agents and are not documented as "
             "failures there.")
    o.append("- The harness items permission mode, CLI version, tool descriptions and write hesitation are documented only in "
             "HG (`docs/cleanup/PIPELINE_FIX_2026-11-15.md`); a search of mj_blue, Geranium Mambo and MCP_Eval_Sandbox found no record of them.")
    o.append("- Some guards superseded earlier ones (RUB-12's row cap; DIFF-05's projection stop, replaced by DIFF-01). The row "
             "says so; the later rule is the one in force.")
    with open(os.path.join(OUT, "LESSONS.md"), "w") as f:
        f.write("\n".join(o) + "\n")
    print(len(L), counts)


if __name__ == "__main__":
    build()
