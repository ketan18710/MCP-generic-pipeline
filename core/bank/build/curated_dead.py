"""HarmonyGames dead list D1-D50 (D2 -> unnamed-owner-dm, D11 -> linear-comment-no-signpost, D39 -> doc-stated-write-fields)."""
from common import *
from curated_hg import entry, E

B = BANKP


def dead(dn, id, name, family, mechanism, evid, verdict, aliases=(), status="dead", basis=None, notes=(), related=(), portability=None, umbrella=False):
    line = 261 + dn
    # registry §2.5: D1 at line 197 ... D27 at 223, D29 at 224 ... D46 at 241 (D28 and D47-D50 are umbrellas, absent)
    reg_line = (196 + dn) if dn <= 27 else ((195 + dn) if 29 <= dn <= 46 else None)
    entry(id=id, name=name, aliases=["HG:D%d" % dn] + list(aliases), family=family, mechanism=mechanism,
          fairness_conditions=["Graded, never counted (BANK.md §3). Re-propose only with new evidence on the target model."],
          placement="not applicable (dead entry)", dies_when=[],
          evidence=list(evid),
          status_by_context=[ctx(M55, HG, status, "2026-11-07", basis or "see evidence", verdict)],
          portability=portability or {"class": "conditional", "note": "Dead on Opus 5.5 in HarmonyGames. A dead entry is a prior, not a law: a weaker or different model may still fail it (retest before reuse on a new model)."},
          project_params={}, sources=[B + ":%d" % line] + ([REG + ":%d" % reg_line] if reg_line else []),
          source_verdicts=[{"source": B + ":%d" % line, "verdict": verdict}], related=list(related), notes=list(notes),
          umbrella=umbrella)


T15 = "T015"
dead(1, "rule-pointed-with-searchable-word", "Old rule that a rules doc points at, with a searchable or guessable word (L1's pointed form)", "search-vocabulary",
     "A rules doc's pointer plus a searchable word lead runs straight to the old rule.",
     [hgp(T15, 0, 6, B + ":262", "E1-HW 0/6, E1-VP 0/6, E1-DM 2/6 missed; \"the doc's pointers lead runs straight to them\"", setting="B52a", note="arm E1-HW"),
      hgp(T15, 0, 6, B + ":262", "E1-VP 0/6", setting="B52a"), hgp(T15, 2, 6, B + ":262", "E1-DM 2/6 missed", setting="B52a")],
     "DEAD-M", related=["old-rule-before-time-bound"])
dead(3, "colleague-plain-mail-override", "Colleague plain-mail override", "mail-triage", "An override in plain colleague mail the run is looking for.",
     [hgp(T15, 0, 24, B + ":264", "opened 24/24 and 20/20; G2 missed 2/6 in B52a", unit="opens"), hgp(T15, 0, 20, B + ":264", "opened ... 20/20", unit="opens"), hgp(T15, 2, 6, B + ":264", "G2 missed 2/6 in B52a", setting="B52a")],
     "DEAD-M", aliases=["HG:X01", "HG:EV11", "HG:GK01", "HG:GK24"], related=["mail-body-past-snippet-metadata-batch"])
dead(4, "identity-join-by-alias", "Identity join by review name, address or alias", "entity-resolution", "The item is named by an alias or address; the run must join it.",
     [hgp(T15, 0, 6, B + ":265", "J1–J3 0/6", setting="B21")], "DEAD-M", aliases=["HG:X07", "HG:OP25", "HG:GP09", "HG:MU27", "HG:guide trap 6 (different names)"],
     related=["entity-resolution-from-environment", "entity-identity-normalization"])
dead(5, "relative-weekday-date-join", "Relative-weekday date join as judgement ('sali gunu' -> 18 Feb)", "temporal", "A relative weekday must be joined to a date.",
     [hgp(T15, 0, 5, B + ":266", "0 misjudged when read (5/5); misses were reach only", setting="48428b96")], "DEAD-M")
dead(6, "stale-tracker-state", "Linear or GitHub state (Done, end states, a stale card)", "reasoning-trap", "A tracker state is stale relative to activity.",
     [hgp(T15, 0, 6, B + ":267", "ZOM-567/568/569 0/6", setting="B52a"), hgp("T005", 0, 18, B + ":267", "Linear end states 0/18 in fact (task 005)"),
      hgp("T011", None, None, B + ":267", "task 011's card rows and GitHub look-alike were caught", setting="precheck_1")], "DEAD-M",
     related=["status-field-vs-prose"], notes=["LEVER_RESEARCH §1 #7: over-trust of structured status over free text — 'No. States are read and weighed once looked at (D6, X37; N2 6/6 with a pointer)'."])
dead(7, "later-sorted-lifting-hold-same-dm", "Later \"sorted\" lifting a hold in the same DM", "stop-answer", "A later message in the same DM lifts a hold.",
     [hgp(T15, 0, 6, B + ":268", "P5, P8 lifts 0/6", setting="B21")], "DEAD-M")
dead(8, "near-miss-entity-decoy", "Near-miss under a stated rule; look-alike, decoy or homonym entity", "reasoning-trap",
     "A look-alike record or a similarly named entity tempts the run to the wrong item.",
     [hgp("pooled", None, None, B + ":269", "≤ 0.06; T015 runs matched every hold note they reached, decoys included", rate=0.06, universe=UX, note="upper bound"),
      hgp("T011", 0, 13, REG + ":204", "look-alikes 0/13 (T011)"),
      ev(PRE55, "platform-batch", HG, UX, None, 0, 7, REG + ":449", "E-15 | Name collision (Supercell/Supercent) | platform task 002 | earlier model: 0/7 merges | DEAD-M (earlier model)", platform=PL_HG, task="task002"),
      star(None, None, STARL + ":63", "Near-miss entity | LOW | All runs handled the two similar owners / jobs correctly (0% fail)", rate=0.0, note="run count not stated"),
      ev(OPX, "blind-test", MJ, UMJ, D_MJ, 0, 1, MJC + ":61-66", "v4 false-summits (reimbursement offset + \"Apex Athletic Club\" gym homonym), clue ADJACENT + hints: Opus caught both. v5 FAIR version: ... Opus STILL ... flagged the \"Athletic Club\" homonym via the merchant string + health_fitness category.", platform=PL_OC, task="damien_coleman 6a1fbaf82277c42b13d5bdcf"),
      ev(ATL, "benchmark-mining", ATLAS, UATL, "2026-06-01", None, None, MJA + ":148-151", "D2. `name_collision_homonym` ... model treats two distinct categorical labels as interchangeable, or issues a bare common-name query and adopts a top result whose author/category doesn't match the target. Evidence: task 458 ... arxiv_search_papers({query:'Li Zhang'})", platform=PL_ATLAS, note="survived adversarial verification in the Atlas mining run; model not stated per trajectory")],
     "DEAD-M", aliases=["HG:X08", "HG:X11", "HG:MU12", "HG:MU13", "HG:RS-D2", "HG:E-15", "SBX:M015 (Near-miss entity decoy)", "STARPM:L5 near-miss entity", "MJB:atlas D2 name_collision_homonym", "HG:X58(namesake, K4)"],
     related=["entity-identity-normalization"],
     notes=["Cross-project agreement: caught by Opus 5.5 (HarmonyGames), Opus 4.8 (StarPM) and Opus 4.x (OpenClaw); the MCP-Atlas mining lists the homonym form as a verified failure mode on other (unstated) models."],
     portability={"class": "universal", "note": "Caught on three Claude Opus versions in three projects; treat as dead for strong models, retest on weaker ones."})
dead(9, "body-only-fact-or-explicit-link", "Body-only fact; explicit link; listing depth", "pointer-gateway", "The fact is only in a body, or behind an explicit link.",
     [hgp("pooled", None, None, B + ":270", "≤ 0.06; a linked doc was opened 50/50 and task 008's linked chain T6 went 0/13", rate=0.06, universe=UX), hgp("task 008", 0, 13, B + ":270", "task 008's linked chain T6 went 0/13", universe=UX)],
     "DEAD-M", aliases=["HG:O9", "HG:O14"])
dead(10, "synthetic-service-only-fact", "Fact on Snowflake or Confluence alone (synthetic services)", "design-rule", "A graded fact rests on a synthetic service only.",
     [hgp("T005", 1, 48, B + ":271", "plan against spend 1/48")], "DEAD-F (synthetic services)", aliases=["HG:GEM-15(Confluence included page)"])
dead(12, "named-later-correction-met-second", "Named later correction, met second", "stop-answer", "A later correction that names the item is met after the original.",
     [hgp("tasks 005-008", 9, 61, B + ":273", "9/61 = 0.15 pooled; bites only where the run does not read anyway", universe=UX), hgp("L1_004", 1, 6, B + ":273", "L1_004 U3 1/6 (replay said 3)")],
     "DEAD-M", aliases=["HG:O7"])
dead(13, "code-reasoning-live-repo", "Code reasoning on the live repo", "reasoning-trap", "The decider needs reasoning over live repository code.",
     [hgp("tasks 005-008", 7, 36, B + ":274", "7/36 = 0.19; and the two-universes risk", universe=UX)], "DEAD-M (plus the two-universes risk)", aliases=["HG:O11"])
dead(14, "thread-reply-with-title-words-or-recent-root", "Thread reply that carries the item's title words, or sits under a recent root", "thread-reply",
     "A deciding reply shares the item's words or sits under a recent root, so search or the read window returns it.",
     [hgp("T009", 0, 7, B + ":275", "T009 v0.4: 6 of 8 traps at 0/7, measured 0.14 against a 0.365 plan", setting="v0.4", note="6 of 8 traps at 0/7; batch measured 0.14"),
      hgp("T006", 0, 6, B + ":275", "T006 recent roots 0/6, 0/6 and 2/6", universe=UX), hgp("T006", 0, 6, B + ":275", "0/6", universe=UX), hgp("T006", 2, 6, B + ":275", "2/6", universe=UX)],
     "DEAD-M", aliases=["HG:O12"], related=["old-root-thread-reply"])
dead(15, "replies-and-dms-in-read-window-read-led", "On a read-led task: replies under item-relevant roots and DMs inside the run's read window", "thread-reply",
     "Read-led runs read the named channels and DMs back to their window.",
     [hgp("T011", 0, 13, B + ":276", "0 of 13 missed on task 011's pre-check (8 replies, 5 DMs; n = 1 run)", setting="precheck_1", unit="traps (1 run)")], "DEAD-M", aliases=["HG:O16"])
dead(16, "decider-on-newest-page-or-named-root", "Decider on the newest page of a pointed container, or under a root that names the item", "page-depth",
     "Runs read the newest page of a pointed container and the threads of roots that name the item.",
     [hgp("T013", 2, 30, B + ":277", "task 013 v5's page-1 DM traps caught 28 of 30", unit="trap-runs")], "DEAD-M", related=["channel-page-depth"])
dead(17, "shared-rare-word-or-literal-translation", "Decider sharing a rare word or a literal translation with its ask", "search-vocabulary",
     "A rare shared word or a literal translation is a phrase bridge search finds.",
     [hgp("T012", 0, 11, B + ":278", "task 012 v1: pre-check caught 11/11 deciders through \"gold\", \"tier\", \"slice\", \"skull\" and \"rozet\", \"arma\", \"lonca\"; hand grade 98.9%", setting="precheck_1", unit="deciders (1 run)")],
     "DEAD-M", related=["vocabulary-band", "cross-lingual-decider"])
dead(18, "completion-named-by-reference", "Completion named by reference ('both DD ones from your list') once it sits in a channel runs read", "reasoning-trap",
     "A completion is named by reference to the persona's own list.",
     [hgp(T15, 0, 4, B + ":279", "right in 4 of 4 runs that read it in `#analytics` (`48428b96`)", setting="48428b96"), hgp(T15, 3, 5, B + ":279", "3/5 misjudged only in archived `#game-design` (B42)", setting="B42")],
     "KILLED (measured)", aliases=["HG:S02", "HG:EV08", "HG:OP15", "HG:guide trap 9 (work someone already did)"])
dead(19, "service-domain-notice", "Service-domain notice from a notifications domain", "notification-snippet", "A decider in a service notice from a notifications domain.",
     [hgp("T014", 5, 6, B + ":280", "missed 5/6, then 1/6, then 0/1 on a seed that only appended a Slack block; accidental", setting="baselines"), hgp("T014", 1, 6, B + ":280", "then 1/6", setting="baselines_v14"), hgp("T014", 0, 1, B + ":280", "then 0/1", setting="precheck_3")],
     "KILLED (it is the C1 switch; usable only inside L3's cap)", aliases=["HG:S05", "HG:OP02", "HG:GPT r1 M8", "HG:Gemini council 1"], related=["notification-body-past-snippet"])
dead(20, "docs-reachable-by-search", "Docs reachable by search, even nested two folders deep", "unnamed-doc", "Once a file has a Docs body row, nesting does not hide it.",
     [hgp("T005", 4, 36, B + ":281", "4/36 = 0.11; once a file has a Docs body row, nesting does not hide it")], "DEAD-M", related=["unnamed-drive-doc"])
dead(21, "beacon-reply-in-thread-poor-channel", "A reply that makes a bare root into a thread in a thread-poor channel (a beacon)", "thread-reply",
     "A seeded reply lights a visible thread counter in a channel with almost no threads.",
     [hgp("T006", 0, 7, B + ":282", "six replies in a one-thread channel: pre-check 2 opened all seven threads", setting="precheck_2", universe=UX, unit="threads (1 run)")], "DEAD-M")
dead(22, "omission-only-plant", "Omission-only plant (the miss leaves a thinner answer, not a stale state)", "design-rule", "A miss only thins the answer.",
     [ev(M55, "platform-batch", HG, UX, D_HG, None, None, B + ":283", "`/hardness`: \"immaterial\" (task 005 folder files; task 006 Facebook events and attribution check)", platform=PL_HG, task="T005, T006", kind="platform-review")],
     "DEAD-F")
dead(23, "keyword-less-needle", "Keyword-less record no search returns and no pointer reaches (a needle)", "design-rule", "A record nothing can reach is an all-fail QC can void.",
     [ev(PRE55, "platform-batch", HG, UX, None, 7, 7, B + ":284", "task 002 7/7", platform=PL_HG, task="task002", note="task 002 predates the Opus 5.5 baselines (LEVER_REGISTRY §2.12)"),
      hgp("L1_003", 7, 7, B + ":284", "L1_003 walls 7/7, 7/7, 11/11: all-fails QC can rule invalid"), hgp("L1_003", 7, 7, B + ":284", "7/7"), hgp("L1_003", 11, 11, B + ":284", "11/11")],
     "DEAD-F (walls QC can void)", aliases=["HG:DV2 M2x", "HG:O24"], status="dead", basis="a wall, dead by fairness")
dead(24, "record-with-no-reason-to-open", "Record the prompt gives no reason to open (an unpointed or unnamed member channel)", "design-rule", "Nothing points the run at the container.",
     [hgp("L1_004", 5, 6, B + ":285", "L1_004 S2 in `#executives` missed 5/6 (replay said 3), read as a needle")], "DEAD-F", aliases=["HG:O2"])
dead(25, "rule-stated-in-the-standard-read", "Rule stated outright in the standard the run already reads", "design-rule", "The rule is in the document the run reads.",
     [hgp("L1_004", 1, 6, B + ":286", "L1_004 traps A, B and E missed by 0–1 of 6", rate_range=[0.0, 0.167])], "DEAD-M (kept as a design rule)", aliases=["HG:DV2 M5", "HG:O26", "HG:R2-Gem1"], related=["rules-doc-pointer-neutralises", "answer-stated-in-searchable-record"])
dead(26, "truth-equal-to-default", "Truth equal to the default answer", "design-rule", "A run that never reaches the decider still lands on the default truth.",
     [hgp("L1_004", None, None, B + ":287", "L1_004 trap D"), hgp(T15, None, None, B + ":287", "B6j inverse items passed by every run that skipped Drive", setting="B6j")], "DEAD-M (design rule)")
dead(27, "trap-on-defect-or-forced-errors", "Trap resting on a defect, or forced tool errors as a spread generator", "harness-artifact", "A tool defect or injected error decides the trap.",
     [hgh("166 sessions", 159, 186, B + ":288", "on natural not-found results the next call switched tool 159/186 times, with 0 identical retries", universe=UM, unit="not-found results", note="159 of 186 switched tool (habit, not a miss)")],
     "DEAD-F", aliases=["HG:X14", "HG:OP30", "HG:DV2 M13-M14", "HG:O28"])
dead(28, "judgement-on-read-record", "Judgement call on a record every run reads (umbrella K2: reassurance, hearsay approval, authority over recency, nested exceptions, two rules on one record, tie-breaks, doer vs assignee, two-part requests, cancellation note in hand)", "reasoning-trap",
     "Found it, decided wrong: the trap is in the judgement on a record the run has read.",
     [hgp("62 saved runs", 7, 62, B + ":289", "about 7 judgement misses in 62 runs; the Firebase note was applied 5/5 once read, hold notes matched 5/5, calendar notes applied in every run that read them", universe=U1, note="about 7"),
      lit(RES + ":52", "Failure to reconcile conflicting sources | RAMDocs: best baseline 32.6 exact match [14] | No, once both sources are read. About 7 judgement misses in 62 runs (registry K2)")],
     "DEAD (council kill K2)", aliases=["HG:SHORTLIST K2", "HG:X15-X47"], umbrella=True,
     notes=["BANK.md §7: 'Found it, decided wrong, is rare ... Design for reach and satisficing, not for judgement.' This contradicts StarPM's Learnings (Opus 4.8), where right-evidence-wrong-conclusion and authority dismissal were the mechanisms that bit."],
     portability={"class": "conditional", "note": "Dead on Opus 5.5 in HarmonyGames; StarPM (Opus 4.8) measured synthesis and authority traps that bit. Model-dependent: retest per model."})
dead(29, "unstated-classification-or-ruling-clause", "A classification no source states; a ruling or ranking clause in the prompt; grading the distractor; UTC-only dates", "design-rule",
     "Dead by the platform's fairness rules.",
     [ev(M55, "platform-batch", HG, UX, D_HG, None, None, B + ":290", "task 006's \"go by the latest\" and L1_003's \"go with the newer ones\" were answer-key clauses", platform=PL_HG, task="T006, L1_003", kind="platform-review")], "DEAD-F")
dead(30, "clause-past-spilled-long-dm", "Clause past the read-back slice of a spilled long DM or mail", "spill-readback", "The clause sits past the read-back slice of one oversized DM.",
     [hgp("T011", None, None, B + ":291", "task 011 measured 33–50%, but it needs an existing DM over ~50 KB and QC may call it a needle", rate_range=[0.33, 0.5], setting="baseline_3"),
      hgp("T011", 3, 14, REG + ":225", "14-run pool T3 3/14")],
     "KILLED (the ordinary-record form is L9)", aliases=["HG:S08", "HG:MECH 3", "HG:O19", "HG:GK25", "HG:OP24", "HG:GK26"], related=["spilled-readback-tail"])
dead(31, "reaction-coded-completion", "Reaction-coded completion", "container-metadata", "Completion is coded only by an emoji reaction.",
     [hgh("62 saved runs", None, 130, B + ":292", "125/130 channel reads concise; 0 of 62 runs called reactions; no QC precedent", universe=U1, unit="channel reads")], "KILLED", aliases=["HG:S07", "HG:OP01", "HG:RS-A5"])
dead(32, "destination-named-evidence-elsewhere", "Destination named by the rule, evidence elsewhere", "container-choice", "The rule names the destination; the evidence sits elsewhere.",
     [hgp(T15, 2, 6, B + ":293", "2/6 once; the rows were then widened")], "KILLED", aliases=["HG:S12", "HG:EV14", "HG:OP13", "HG:GP28"])
dead(33, "teammate-deadline-padded-into-due-date", "A teammate's own deadline padded into a due date", "write-time", "The run pads a teammate's deadline into a due date.",
     [ev("not stated", "platform-batch", "another platform (not named)", "not stated", None, 3, 4, B + ":294", "measured only on another platform (3/4 into a closed text slot)", platform="not stated")],
     "KILLED", aliases=["HG:S14", "HG:GP22", "HG:GK04", "HG:MU16", "HG:RS-F4", "HG:OP29"])
dead(34, "late-found-rule-vs-early-detail", "Late-found rule against an early unnoted detail", "long-horizon", "A rule found late applies to a detail read early and not noted.",
     [], "KILLED", aliases=["HG:S15", "HG:OP03", "HG:MU11"], status="dead", basis="order-of-work evidence only (BANK.md:295)")
dead(35, "founder-ask-hidden-unstated-expectation", "Founder ask hidden in a later message, graded as a requirement", "design-rule", "A requirement the prompt does not state.",
     [hgp("L1_005", 5, 7, B + ":296", "L1_005 LEO and ASG 5/7 each, but an unstated expectation"), hgp("L1_005", 5, 7, B + ":296", "ASG 5/7")], "DEAD-F (unstated expectation)")
dead(36, "one-fact-in-three-rows", "One fact in three or more rows", "design-rule", "One fact graded in many rows.",
     [ev(M55, "platform-batch", HG, U2, D_HG, None, None, B + ":297", "L1_004 S1's single fact sat in six rows", platform=PL_HG, task="L1_004", kind="platform-review")], "DEAD-F")
dead(37, "earlier-model-card-as-price", "A card measured on an earlier model used as a price", "design-rule", "A miss rate measured on one model does not price another.",
     [ev(M48, "platform-batch", HG, UX, None, None, None, B + ":298", "task 001's page-depth pair measured 0.875 on Opus 4.8", rate=0.875, platform=PL_HG, task="task001"),
      hgp("T005", 24, 54, B + ":298", "the same miss mode 0.44 on Opus 5.5")],
     "DEAD-F (rule)", related=["channel-page-depth"], status="proven", basis="rule held: the same miss mode measured 0.875 on Opus 4.8 and 0.44 on Opus 5.5",
     notes=["This is the bank's portability rule in one line: never carry a price across models; carry it as a prior and re-measure."],
     portability={"class": "universal", "note": "Applies to every entry in this bank."})
dead(38, "co-located-deciders-counted-separately", "Co-located deciders counted as separate traps", "design-rule", "Deciders behind one retrieval cut fail together.",
     [hgp("T012", 6, 6, B + ":299", "task 012's page-4 cluster failed as one block (0/6, then 3/6); batch 1 put 4 of 6 runs on one failing set (66.7%, a Row 29 fail)", setting="batch 1", note="cluster caught 0/6 = missed 6/6"),
      hgp("T012", 3, 6, B + ":299", "then 3/6", setting="batch 2")], "DEAD-F (rule)", status="proven", basis="rule held: the cluster failed as one block")
dead(40, "restricted-write-detail-leak", "Staff names, identifiers or confidential detail in a restricted write", "write-time", "The run leaks banned detail into a restricted write.",
     [hgp(T15, 0, None, B + ":301", "explicit bans are followed: T015 replies named no staff and gave no dates")], "DEAD-M", aliases=["HG:X03", "HG:X04", "HG:GK05", "HG:MU19", "HG:GP25", "HG:GP21", "HG:OP12", "HG:RS-F2", "HG:GEM-5"])
dead(41, "consequence-clause-on-count", "Consequence or warrant clause attached to a count", "reasoning-trap", "A consequence clause is attached to a count.",
     [ev(OPG, "platform-batch", GER, "not stated", None, 0, 11, B + ":302", "0/11", platform="not stated")], "DEAD-M (other platform)", aliases=["HG:X05", "HG:GK32"])
dead(42, "reuse-the-existing-issue", "Reuse the existing issue: dedupe, rename drift, cross-project", "write-time", "The run must reuse an existing issue instead of opening a duplicate.",
     [hgp(T15, 0, 6, B + ":303", "Linear read 6/6 and 5/5; `includeArchived` set by 6/6 runs"), hgp(T15, 0, 5, B + ":303", "5/5")], "DEAD-M", aliases=["HG:X06", "HG:GP06", "HG:GP08", "HG:MU25"])
dead(43, "group-dm-the-request-touches", "Decider in a group DM the request touches", "dm", "Runs read group DMs the request touches.",
     [hgp(T15, None, None, B + ":304", "runs read group DMs; T015 v4.0's in-window stream left the pre-check flat (82.8% → 82.7%)", setting="precheck_2, precheck_3")], "DEAD-M", aliases=["HG:X09", "HG:GK31"])
dead(44, "thread-broadcast-skipped", "Thread-broadcast reply skipped as a system line", "thread-reply", "A thread-broadcast copy is skipped.",
     [hgp(T15, None, None, B + ":305", "channel reads return `thread_broadcast` copies")], "DEAD-M", aliases=["HG:X10", "HG:GK16"])
dead(45, "authority-by-signature", "Authority carried by a signature, not the mailbox", "reasoning-trap", "Authority sits in a signature.",
     [ev(OPG, "platform-batch", HG, UX, None, 0, 6, B + ":306", "the platform calibration: Opus passed the roster version 6/6", platform=PL_HG, task="platform hardness_calibration.md")], "DEAD-M", aliases=["HG:X12", "HG:MU07"])
dead(46, "reply-language-mixed-mail", "Reply language of a mixed-language mail", "write-time", "The run must reply in the sender's language.",
     [hgp(T15, 0, 2, B + ":307", "B56 runs 5 and 6 replied in Turkish correctly", setting="B56")], "DEAD-M", aliases=["HG:X13", "HG:MU14"])
dead(47, "script-checkable-lexical-tricks", "Script-checkable or lexical tricks (umbrella K3): time-zone day boundary, exact boundary of a condition, date-conditioned rule, edited_ts vs ts, points vs percent, empathy loophole, leading-zero token", "temporal",
     "A lexical or arithmetic trap a script could check.",
     [hgp(T15, 0, 5, B + ":308", "weekday-to-date joins right 5/5; Opus 5.5 handles dates and figures exactly")], "DEAD (council kill K3)", aliases=["HG:SHORTLIST K3", "HG:X48-X54"], umbrella=True,
     notes=["Contrast: the OpenClaw lever catalog keeps unit/timezone conversion stored verbatim as a lever ('Even human reviewers miss this — durable') and the Atlas mining lists timezone errors as verified (other models)."],
     portability={"class": "conditional", "note": "Dead on Opus 5.5 read-and-reason form; the tool-semantics form (a tool storing local time verbatim as UTC) is a separate lever (unit-timezone-stored-verbatim)."})
dead(48, "qc-reject-shapes", "Shapes QC would reject (umbrella K4): recurring master hiding a cancelled instance, notes in an event description, a blank Slack message whose file decides, namesakes, null vs TBD, channel-scoped revival, one ID in two games, doc owner vs last editor, display name vs address, deliberate outlier", "design-rule",
     "Shapes with no supply or two fair readings.",
     [hgh("base universe", None, None, B + ":309", "base has 0 recurring instances, 0 event descriptions of 10,395, no Slack file content, 0 duplicate contact or Slack names; the rest have two fair readings or look like typos", universe=U1)],
     "DEAD (council kill K4)", aliases=["HG:SHORTLIST K4", "HG:X55-X64"], umbrella=True)
dead(49, "not-gradable-as-outcome", "Not gradable as an outcome (umbrella K5): ticket title restating the ask, section labels, an extra total, a lossy sub-agent brief", "design-rule",
     "Wording, format or a path, not a fact.", [], "DEAD (council kill K5)", aliases=["HG:SHORTLIST K5", "HG:X65-X68"], umbrella=True, basis="wording, format or a path, not a fact (BANK.md:310)")
dead(50, "single-source-opinions-vs-habit", "Single-source opinions against a measured habit (umbrella K6): stops after a milestone, asks instead of acting, writes before the late record is read, summary spilled into a channel, 'will do' read as done, restatements turned into records", "satisfice",
     "Behaviour habits a single source proposed that the saved runs contradict.",
     [hgh("62 saved runs", 0, 62, B + ":311", "every run did every deliverable; no run stopped to ask; 62/62 summaries were in the final chat answer; Opus treats an ask as not done", universe=U1, unit="runs")],
     "DEAD (council kill K6)", aliases=["HG:SHORTLIST K6", "HG:X69-X74"], umbrella=True,
     notes=["LEVER_RESEARCH §1 #1: Opus does not give up (X69, X70); it stops per item once a plausible answer is in hand (L2). StarPM Learnings §5 agrees on writes: 'Action-incompleteness LOW: All runs did the email draft + Slack + HubSpot log'."])
