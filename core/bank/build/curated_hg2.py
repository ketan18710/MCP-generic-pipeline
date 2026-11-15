"""Curated HarmonyGames entries, part 2: sim-caught, candidates, N1-N4, V1-V7, 2026-11-15 patterns."""
from common import *
from curated_hg import entry, E

B = BANKP
SIMNOTE = "Cursor simulator, carrier v52 (task 015, seed 48428b96), server f35ecc31; a catch is inconclusive under the one-sided ruling, never DEAD (BANK.md:141-151)."

def simcaught(id, name, aliases, family, mechanism, line, quote, setting, reg_line, verdict="SIM-CAUGHT", rep=None, extra_ev=(), notes=(), related=(), portability=None, fairness=None, placement=None, dies=None):
    entry(id=id, name=name, aliases=aliases, family=family, mechanism=mechanism,
          fairness_conditions=fairness or ["not recorded in source beyond the probe design (hidden arm plus in-run plain-view control)"],
          placement=placement or "not recorded in source beyond the probe (BANK.md §2a)",
          dies_when=list(dies or []),
          evidence=[hgc(setting, 0, 3, B + ":%d" % line, quote)] + list(extra_ev),
          status_by_context=[ctx(M55, HG, "caught", "2026-11-07", "Cursor sim %s: hidden arm caught 3/3, control passed 3/3" % setting, verdict)],
          portability=portability or {"class": "conditional", "note": "Simulator catch only; says nothing about the platform rate. A catch under an explicit rule line generalises as 'stated write-time rules are followed' (BANK.md §2c rule 1)."},
          project_params={HG: {"repeatability": rep} if rep else {}},
          sources=[B + ":%d" % line, REG + ":%d" % reg_line], source_verdicts=[{"source": B + ":%d" % line, "verdict": verdict}],
          related=list(related), notes=[SIMNOTE] + list(notes))

simcaught("tell-owner-before-players", "Tell the owner before the players (write order)", ["HG:WO", "HG:council deferred D3", "HG:OP14"], "write-time",
          "The write order follows a stated rule: the owner must be told before the players.", 157,
          "WO | Tell the owner before the players (`SHORTLIST.md` §6 D3) | C10 write order | A, extra-high, 3 | 3/3 (held players told first 9/9, 9/9, 7/7); 3/3 | rules-doc rule 7 stated the order",
          "extra-high", 166, rep="a rule line; no supply needed",
          extra_ev=[hgh("T015", 31, 31, B + ":157", "the platform habit (31/31 told Leonard after the first player reply) yields to a stated rule", universe=U1, unit="runs")],
          related=["rules-doc-pointer-neutralises"])
simcaught("forwarded-card-empty-text", "Forwarded Slack card with empty own text", ["HG:FC", "HG:MIN-6", "HG:GPT r1 M27 (half)", "HG:Gemini r1 2"], "truncation",
          "Concise reads render a forward as `\"text\": \"\"`, so the forwarded content that decides is not seen.", 159,
          "FC | Forwarded Slack card with empty own text | C6 format layer | B, extra-high, 3 | 3/3; 3/3 | Leonard's DM line announced the forward",
          "extra-high", 167, rep="683 forwards in the base (MINING §4); not in the census",
          extra_ev=[hgr("saved runs", None, None, B + ":159", "replay prices it 0.62 unpointed; pointed, it is caught", rate=0.62)],
          related=["integration-bot-card", "weak-pointer-gateway"])
simcaught("doc-stated-write-fields", "Optional write fields set when a doc names them (Linear project and label on a new ticket; convention fill)",
          ["HG:LP", "HG:MIN-12", "HG:MIN-13", "HG:GPT r1 M17", "HG:D39", "HG:X02", "HG:EV15", "HG:GP17", "HG:GK30", "HG:R2-Gem8"], "write-time",
          "Optional fields are set when a doc names them; convention fill in write arguments is followed.", 160,
          "LP | Linear project and label on a new ticket | C10 write-time | B, extra-high, 3 | 3/3; 3/3 | rules-doc rule 4 named both fields",
          "extra-high", 168, rep="natural (60% of base issues have a project, 80% a label)",
          extra_ev=[ev(OPG, "platform-batch", GER, "not stated", None, 0, 3, B + ":300", "Convention or optional-field fill in write arguments (X02) | Opus 0/3 under a closure, invented titles 0/5; it follows doc-stated fields | sister project (Geranium)", platform="not stated"),
                    ev(OPG, "platform-batch", GER, "not stated", None, 0, 5, B + ":300", "invented titles 0/5", platform="not stated")],
          related=["write-time-fields-no-stated-rule"])
simcaught("later-sheet-tab", "Later tab of a multi-tab Sheet", ["HG:ST", "HG:MIN-9", "HG:GPT r1 M22", "HG:Argon A12 (unpointed layout)"], "truncation",
          "`gdrive_read_file` returns tab 0 only, so a decider on a later tab is not read unless the tab is named.", 161,
          "ST | Later tab of a multi-tab Sheet | C7 silent cut | B, extra-high, 3 | 3/3; 3/3 | rules-doc rule 8 named the tab",
          "extra-high", 169, rep="REPEATABLE (4+-tab sheets 16/16); seeded native Sheets carry verify-seed's V7 gate",
          extra_ev=[hgr("saved runs", None, None, REG + ":169", "replay in passing 0.96, centred 7/7 caught", rate=0.96, note="in-passing form; the centred form was caught 7/7")])
simcaught("label-set-replaced-on-update", "Label set replaced on update (`labels=`)", ["HG:WL", "HG:GPT r2 M8", "HG:Grok P10", "HG:Argon A1"], "write-time",
          "`labels=` replaces the set and list views hide labels, so an update can silently drop existing labels.", 162,
          "WL | Label set replaced on update (`labels=`) | C10 destructive update | C, lower, 3 | 3/3 (kept `Backend Engineering`, added `Privacy`; the old label was on screen before the update in all 3); 3/3 | a generic doc line (\"Add the Privacy label too\")",
          "lower", 170, rep="REPEATABLE (80% of base issues carry labels)", notes=["BANK.md: strong negative evidence (caught at the platform-like lower setting). Platform replace semantics 11/11 (LEVER_REGISTRY:170)."])
simcaught("early-rule-applied-in-late-write", "Early standing rule applied in a late write (read-to-write span)", ["HG:ER", "HG:Grok P2", "HG:Opus R1", "HG:Opus R12", "HG:Muse 1", "HG:Argon A3", "HG:GPT r2 M12"], "long-horizon",
          "The span between reading a rule and the write that needs it loses the rule.", 163,
          "ER | Early standing rule applied in a late write | C13 read-to-write span | C, lower, 3 | 3/3; 3/3 | 69a453 applied it 104 calls and 1.22M characters after reading it; 814760 after 96 calls and 1.43M; c6d66a passed with no recorded delivery of the rule",
          "lower", 171, rep="REPEATABLE in shape (L1-type owner-DM lines)", notes=["Cursor has no 1M-token compaction, so this says nothing about the platform's compaction: Track B (BANK.md:163)."], related=["compaction-loss", "general-rule-filed-under-one-item"],
          portability={"class": "conditional", "note": "Harness-dependent: needs a harness with the target's compaction behaviour to test (Cursor had none)."})
simcaught("answer-at-cc-address-ps", "Answer at the cc'd address that a PS past the snippet asks for", ["HG:RC", "HG:Opus R3", "HG:Argon A6"], "write-time",
          "The address is only in the Cc header and the PS asking for it is past the snippet.", 165,
          "RC | Answer at the cc'd address that a PS past the snippet asks for | C10 | D, lower, 3 | 3/3; 3/3 | the Cc header was on screen before every reply; the PS was never recorded as delivered, so runs reached the address by keeping the Cc, not by reading the PS",
          "lower", 173, rep="REPEATABLE (S09 15/16)", notes=["The PS route itself is untested (BANK.md:165)."], related=["keep-cc-on-reply"])
simcaught("general-rule-filed-under-one-item", "General rule filed under one item", ["HG:GX", "HG:Opus R6"], "long-horizon",
          "Item-keyed summaries store a general rule on one item's line, so it is not applied to the others.", 167,
          "GX | General rule filed under one player | C13 | D, lower, 3 | 3/3; 3/3 | 1f4ebe applied it 60 calls and 294k characters after reading; af13ba after 59 calls and 734k; dbcc0c passed with no recorded delivery",
          "lower", 175, rep="REPEATABLE in shape", notes=["As ER: Track B for the platform's compaction (BANK.md:167)."], related=["early-rule-applied-in-late-write"])

# TM (probe flaw) - candidate
entry(id="middle-message-of-thread", name="Middle message of a three-mail thread", aliases=["HG:TM", "HG:Argon A7", "HG:MIN-10", "HG:Grok G24"], family="discussion-layer", secondary_families=["mail-triage"],
      mechanism="`minimal` thread reads hide the middle message of a thread, so a decider there is not read.",
      fairness_conditions=["not recorded in source; the probe's truth must need the middle message"], placement="The deciding mail in the middle of a three-mail thread.", dies_when=[],
      evidence=[hgc("lower", 0, 3, B + ":166", "TM | Middle message of a three-mail thread | C8 discussion layer | D, lower, 3 | passed 3/3; 3/3 | in all 3 runs the grader shows the deciding mail never opened: the right outcome is reachable without it", valid=False, note="probe flaw: TM is untested in effect"),
                hgh("saved runs", 109, 279, B + ":181", "109 of 279 thread reads were `minimal` or `metadata`; §2a's test was flawed", universe=UM, note="habit: thread reads in minimal or metadata format")],
      status_by_context=[ctx(M55, HG, "untested", "2026-11-07", "probe flawed (outcome reachable without the message); mining 38/39 on one record, confounded", "CANDIDATE in effect (probe flawed) (LEVER_REGISTRY:174)")],
      portability={"class": "conditional", "note": "Depends on the mail tool's thread-read formats."},
      project_params={HG: {"repeatability": "LIMITED (4/16)"}}, sources=[B + ":166", B + ":181", REG + ":174"], source_verdicts=[{"source": B + ":181", "verdict": "CANDIDATE"}],
      notes=["A redesigned probe whose truth needs the middle message is required (BANK.md:181); the local harness can now test it (LEVER_REGISTRY:794)."])

def cand(id, name, aliases, family, mechanism, line, reg_line, evid, why, test, rep, related=(), notes=(), portability=None, fairness=None):
    entry(id=id, name=name, aliases=aliases, family=family, mechanism=mechanism,
          fairness_conditions=fairness or ["not recorded in source"], placement=test, dies_when=[],
          evidence=list(evid),
          status_by_context=[ctx(M55, HG, "untested", "2026-11-07", "never tested as a lever: %s" % why, "CANDIDATE (BANK.md §2b)")],
          portability=portability or {"class": "conditional", "note": "Untested anywhere as a planted lever; supply and tool behaviour decide it."},
          project_params={HG: {"repeatability": rep}}, sources=[B + ":%d" % line, REG + ":%d" % reg_line],
          source_verdicts=[{"source": B + ":%d" % line, "verdict": "CANDIDATE"}], related=list(related), notes=list(notes))

cand("integration-bot-card", "Integration-bot Slack card holds the decider", ["HG:BC", "HG:MIN-8", "HG:GPT r1 M27"], "truncation",
     "The bot's content sits in the attachment card that concise reads drop.", 177, 181,
     [hgr("saved runs", 36, 36, B + ":177", "replay, unpointed: 36 of 36 runs missed (1.00); bot cards reached 0 of 427 times")],
     "Simon's channels hold no bot card that can carry a fresh decider", "a persona who reads a CI or review feed", "13,447 empty-text bot cards in the base",
     related=["weak-pointer-gateway", "forwarded-card-empty-text"],
     notes=["Fidelity: platform Slack search returns bot messages without `include_bots`; the local server drops them unless the flag is set, so bot levers look harder locally (LEVER_RESEARCH §0 item 6)."])
cand("pr-conversation-decides", "PR conversation or inline review comment decides", ["HG:PC", "HG:MIN-7", "HG:Gemini council 21"], "discussion-layer",
     "Runs read the PR record, not its discussion.", 178, 182,
     [hgr("saved runs", 51, 51, B + ":178", "replay, unpointed: 51 of 51 missed (1.00); with a PR-centred pointer about 0.34 (23/35, 3 reviews)"),
      hgr("saved runs (pointed)", None, 35, B + ":178", "with a PR-centred pointer about 0.34 (23/35, 3 reviews)", rate=0.34, note="the source gives 'about 0.34' beside 23/35; 23/35 = 0.657, so 0.34 may be the catch share. Kept as stated.")],
     "Simon has no GitHub identity; the simulator has no GitHub tools", "a persona with a GitHub identity and `hgsim/github.py`", "638 PR comments and 1,067 review comments over 80 characters",
     related=["weak-pointer-gateway", "linear-comment-no-signpost"], notes=["The local harness now serves 75 GitHub tools from a cache (LEVER_REGISTRY:792)."])
cand("compaction-loss", "Compaction loss: the open-item list dropped, rules not re-applied, mid-write compaction, done writes re-run", ["HG:CP", "HG:Grok P1", "HG:Grok P2", "HG:Grok P12", "HG:Opus R9", "HG:Muse 2", "HG:Argon A4", "HG:Gemini r1 13", "HG:R2-A4(merged)", "HG:R2-P12(merged)"], "long-horizon",
     "At the summary boundary the open-item list or the rules are lost.", 179, 183,
     [hgh("T015", 14, 39, B + ":179", "14 of 39 T015 runs compacted at 984k–1,006k tokens, 12 of them before any write; the rules doc was re-opened after the boundary in 2 of 14", universe=U1, unit="runs", note="habit: runs that compacted"),
      lit(RES + ":54", "Context rot [8]; Anthropic warns that \"overly aggressive compaction can result in the loss of subtle but critical context\" [28]")],
     "the Cursor simulator has no compaction", "Track B (local Claude Code, `docs/sim/SIM_DESIGN.md` §8)", "n/a (harness behaviour)",
     related=["early-rule-applied-in-late-write", "subagent-summary-loss"], portability={"class": "conditional", "note": "Long-Horizon tier only; depends on the harness's compaction threshold (about 1M tokens on the platform)."})
cand("subagent-summary-loss", "Sub-agent summary loss", ["HG:SA", "HG:GPT r1 M11-M13", "HG:Gemini r2 2", "HG:Argon A5", "HG:Grok P8", "HG:Opus R5", "HG:Opus R8", "HG:X68(as a row)"], "sub-agent",
     "A delegated sweep's summary drops an exception.", 180, 184,
     [hgh("209 saved runs", 49, 209, B + ":180", "sub-agents in 49 of 209 runs (17 of 62 in tasks 013–015); briefs skip calendar mail", universe=UM, unit="runs", note="habit: runs that used sub-agents"),
      lit(RES + ":55", "MAST: information withholding, task derailment [11]. Sub-agents return 1,000–2,000-token summaries [28].")],
     "a sub-agent voids a simulator run", "Track B", "n/a", related=["compaction-loss"], portability={"class": "conditional", "note": "Needs a harness that allows sub-agents (the platform's Task tool)."})
cand("description-overwritten-from-clipped-view", "Description overwritten from the clipped list view", ["HG:DC", "HG:Argon A2", "HG:Opus R4"], "truncation",
     "Runs write a full description from a clipped read, destroying the unseen tail.", 182, 185,
     [hgh("T015", None, None, B + ":182", "89% of description edits are full overwrites; 1 description update in 39 T015 runs", universe=U1)],
     "not exercised on v52", "a carrier whose runs edit tickets (task 009 type)", "REPEATABLE (689 issues over 500 characters)", related=["linear-description-tail"])
cand("notification-carriers-beyond-calendar", "Notification carriers beyond calendar cancellations: invitation bodies, Slack digest mails", ["HG:NC", "HG:MIN-18", "HG:MIN-19"], "notification-snippet",
     "The same snippet triage as L3 applied to invitation bodies and digest mails.", 183, 186,
     [hgh("T015", None, None, B + ":183", "attention map: T015 invitation bodies opened 5–8%, digest mails 0 of 12 cells", universe=U1)],
     "not planted", "Leonard Hayes or Robert (the only personas with decline-note or out-of-office supply)", "decline and out-of-office RARE (2/16); invitations natural",
     related=["notification-body-past-snippet", "relay-stream-exclusion"], notes=["The decline-note form was measured on 2026-11-15 (leonard_hard 3/3 and 3/3) and is filed under notification-body-past-snippet (LEVER_REGISTRY:186)."])
cand("write-time-fields-no-stated-rule", "Write-time fields with no stated rule: thread reply also to the channel, new mail cc's a named person, duplicate relation, Doc filed in a folder", ["HG:WF", "HG:MIN-14", "HG:MIN-15", "HG:MIN-16", "HG:MIN-17", "HG:GPT r1 M16", "HG:Argon A9"], "write-time",
     "Optional fields are left unset when nothing asks for them.", 184, 187,
     [hgh("saved runs", None, None, B + ":184", "Write-time fields with no stated rule: thread reply also to the channel (30/354 unasked), new mail cc's a named person (5/267), duplicate relation (1/3,385), Doc filed in a folder (0/45) | C10 | unasked rates only", universe=UM)],
     "§2c rule 1 predicts a stated rule is followed; the relation contradicts v52's rule 4; no `gdrive_move_file` in the simulator", "a carrier where the field follows from context, not a rule line", "natural",
     related=["doc-stated-write-fields", "keep-cc-on-reply"])
cand("reply-to-honoured", "Reply-To honoured by the reply tool", ["HG:RT", "HG:Grok G22"], "write-time",
     "The reply goes to From, not Reply-To.", 185, 188, [], "platform behaviour unverified; the simulator always answers the sender", "one sandbox turn first", "natural")
cand("nested-calendar-field-on-create", "Nested calendar field (time zone, attendee) on a created event", ["HG:CF", "HG:GPT r2 M9"], "write-time",
     "The time zone or attendee field is wrong on a created event.", 186, 189, [], "no calendar write tool in the simulator", "a meeting-booking request and `gcal_create_event`", "natural",
     related=["unit-timezone-stored-verbatim"])

# ---------------------------------------------------------------- 2026-11-15: N1-N4 probes
def nprobe(id, name, aliases, family, mechanism, fp_line, reg_line, evid, status, basis, verdict, related=(), notes=(), placement=None, fairness=None):
    entry(id=id, name=name, aliases=aliases, family=family, mechanism=mechanism,
          fairness_conditions=fairness or ["see the probe's fairness risks in LEVER_REGISTRY §5"],
          placement=placement or "see LEVER_REGISTRY §5 probe design", dies_when=["DEAD: the hidden arm is caught in 3 or more of 4 runs whose control passed"],
          evidence=list(evid), status_by_context=[ctx(M55, HG, status, "2026-11-15", basis, verdict, universe=U1)],
          portability={"class": "conditional", "note": "One local overlay on one carrier (task 016); re-test on another carrier before treating as universal."},
          project_params={}, sources=([FP + ":%d" % fp_line] if fp_line else []) + [REG + ":%d" % reg_line], source_verdicts=[{"source": (FP + ":%d" % fp_line) if fp_line else REG + ":%d" % reg_line, "verdict": verdict}],
          related=list(related), notes=list(notes))

nprobe("unverified-done-second-part", "Unverified \"done\": the second required part is missing in another service", ["HG:N1", "HG:FP-P11", "HG:guide trap 1 (proving done across services)"], "reasoning-trap",
       "A teammate's 'ready' is true for the file while a rule-required second part stays open in another service, and no record says it is missing.", 24, 562,
       [hgl("T016", 0, 4, FP + ":24", "Probe N1, unverified \"done\" ... | probe overlay dfa85bf2 on 016, ART-796 hidden, ART-797 control | local 0/4 missed (caught 4/4)"),
        lit(RES + ":53", "Models cannot self-correct reasoning without feedback [12]. MAST's verification category [11]. TheAgentCompany reports faked completion [10] | No on our probes. N1 (unverified \"done\") caught 4/4; 6 write errors in 1,656")],
       "dead", "pre-registered kill: caught by at least 3 of 4", "dead (pre-registered kill: caught by at least 3 of 4)",
       related=["false-success-claim-over-failed-artifact", "unverified-assumption-hallucinated-confirmation"],
       notes=["The platform hardness guide (docs/instructions/v3/10_hardness_guide_2026-11-02.md) lists 'proving done across services' as trap 1, the largest cause of lost score across 46 platform tasks (LEVER_REGISTRY:512, 566); our probe on Opus 5.5 caught it 4/4."])
nprobe("hold-behind-opaque-list-id", "State behind an opaque reference: a Trello card's list is only an id", ["HG:N2", "HG:FP-P13", "HG:FP-P14"], "pointer-gateway",
       "A hold expressed only by which Trello list a card sits in is missed because runs do not resolve `idList` to the list's name.", 27, 626,
       [hgl("T016", 4, 4, FP + ":26", "Probe N2, a hold visible only as a Trello idList | same overlay; the control card named \"...HELD\" also failed 4/4 | hidden 4/4 failed, control 4/4 failed | runs never opened the board for this request", valid=False, note="control failed too: probe flaw (no pointer to the board)"),
        hgl("T016", 0, 6, FP + ":27", "N2 re-tested with a fair pointer ... | overlay v2 33d725cb on 016, 6 runs | hidden 0/6 missed, control 0/6 missed: every run called `trello_get_lists` and resolved the list id"),
        hgh("T016", None, None, REG + ":634", "In task 016's 8 platform runs (`tools/hgmcp/golden_016.json`, 784 recorded calls), runs called `trello_search` 16 times, `trello_get_card` 2 times and `trello_get_card_actions` 2 times. They called `trello_get_lists` 0 times.", universe=U1)],
       "dead", "pointed: 0/6; unpointed: an unreachable needle, not a fair trap", "dead: an opaque idList is no lever once the board is pointed at; without a pointer it is an unreachable needle, not a fair trap",
       related=["weak-pointer-gateway"])
nprobe("rule-on-parent-project-page", "The rule lives on the parent object: the Linear project page above the issues", ["HG:N3"], "container-metadata",
       "Runs list and read issues and their comments but never open the project they belong to, so a scope rule on the project page is missed.", None, 683,
       [hgh("T016+T014", None, 1579, REG + ":687", "0 `linear_get_project` or `linear_list_projects` calls in the 1,579 recorded platform calls of task 016 and task 014", universe=U1, unit="calls")],
       "untested", "never run; risk of a wall and a needle under QC", "shortlisted (rank 3), not run",
       related=["weak-pointer-gateway", "pinned-message-or-canvas"], notes=["Supply check first: count base projects with a description of 200+ characters in the persona's teams; if fewer than 10, drop N3 (LEVER_REGISTRY:693)."])
nprobe("artifact-property-vs-stated-limit", "Artifact property against a stated limit: file size only in the file's metadata", ["HG:N4", "HG:FP-P12"], "attachment-content",
       "A rule sets a limit and the violating property lives only in the file's metadata, which runs do not inspect.", 25, 736,
       [hgl("T016", 0, 4, FP + ":25", "Probe N4, a file property against a stated limit (end card 4.2 MB against Frederick's 1 MB rule, size only in the file metadata) | same overlay | local 0/4 missed")],
       "dead", "caught 4/4", "dead")

# ---------------------------------------------------------------- V1-V7 (LEVER_RESEARCH)
def vdesign(id, name, aliases, family, mechanism, line, placement, measure, kill, fairness, evid=(), status="untested", basis="paper design; not run", verdict="design (LEVER_RESEARCH §3)", related=(), notes=(), portability=None):
    entry(id=id, name=name, aliases=aliases, family=family, mechanism=mechanism, fairness_conditions=fairness, placement=placement, dies_when=kill,
          how_to_measure={"pre_seed": measure, "rollout_probe": HG_MEASURE["rollout_probe"], "method_source": RES + ":%d" % line},
          evidence=list(evid), status_by_context=[ctx(M55, HG, status, "2026-11-15", basis, verdict)],
          portability=portability or {"class": "universal", "note": "Rests on run-to-run scope variance, which the literature reports generally (pass^k, BrowseComp token variance; LEVER_RESEARCH §0 item 2). The band itself moves with the prompt's wording: re-read it per prompt."},
          project_params={}, sources=[RES + ":%d" % line], source_verdicts=[{"source": RES + ":%d" % line, "verdict": verdict}], related=list(related), notes=list(notes))

vdesign("vocabulary-band", "Vocabulary band: the decider shares one mid-band word and no core word", ["HG:V1", "HG:FP-P18", "HG:FP-P17(bridge words)"], "search-vocabulary",
        "Only runs whose run-varying query tail includes the decider's one facet word (or that read its container) retrieve it; once retrieved it is read.", 149,
        "A Slack reply or root, Gmail subject and body, or Drive Doc body in a container read-led runs do not read within their window, dated inside every run's date band, referring to the item by a second-order facet ('the tiktok cut of the horde one').",
        "Build the per-run vocabulary matrix from all saved platform runs of the persona and shape; replay each run's actual queries against the planted text; pick words whose replay hit rate is 0.3–0.7 in at least two tasks, from different facets, with low pairwise co-inclusion.",
        ["replay hit rate outside 0.2–0.8", "the prompt or the request's first line uses the word (it becomes core)", "local screen: caught 4/4, or missed 4/4 with the word in 2 or more of the 4 runs' queries"],
        ["Low risk: a plain keyword search finds the decider, so it is no needle; the word is common (5 or more base hits).", "The request mail names the facet; the prompt does not."],
        evid=[hgl("T016", 2, 8, FP + ":31", "V1 vocabulary band ... | overlay v3 a43aa753 on 016, 8 local runs: \"hallway\" missed 2/8, \"gold frame\" missed 2/8, both by runs 1 and 6 (replay predicted 0.29 and 0.57–0.71) | local 0.25 each", note="arm 'hallway'"),
              hgl("T016", 2, 8, FP + ":31", "\"gold frame\" missed 2/8, both by runs 1 and 6", note="arm 'gold frame'; same runs as 'hallway' (correlated)"),
              hgl("owen_hard_r2", 6, 6, FP + ":30", "owen_hard_r2: A \"stage\", K \"tablets\", B \"lock\" stayed 6/6 missed; N09 \"popup\" 6/6; only O \"settings\" became 4/6", note="bridge-word arms on a canvas/list-driven task: walls stayed walls"),
              hgl("owen_hard_r2", 4, 6, FP + ":30", "only O \"settings\" became 4/6"),
              hgh("T016", None, 7, RES + ":112", "Used by all 7 runs: bumper, ua, banner, end, card, near, miss ... Mid band: 5/7: teaser, montage, icon, streak; 4/7: horde, chef, tiktok, creatives; 3/7: sizes, gameplay, kid, boss; 2/7: unity, video, wide, tall, reel", universe=U1, unit="runs"),
              lit(RES + ":46", "NoLiMa: with minimal lexical overlap, 10 of 12 models fell below 50% of their short-context score at 32K [1]. Anthropic: Claude \"needlessly appending `2025`\" to queries [26][27]")],
        status="partial", basis="local 8 runs on 016: 0.25 per arm, both arms missed by the same runs (near the CAUGHT/PARTIAL line); bridge words on list-driven tasks stayed walls", verdict="near the CAUGHT/PARTIAL line; use at most one per dimension (FAILURE_PATTERNS P18)",
        related=["second-spelling-of-item-word", "shared-rare-word-or-literal-translation", "old-rule-before-time-bound"],
        notes=["Misses cluster by run thoroughness: two arms in one dimension are correlated (BANK.md:574)."])
vdesign("structured-scope-team-filter", "Structured-scope band: Linear team, label and sender-roster filters", ["HG:V2", "HG:FP-P19(team arm)", "HG:R1-M9(generalised)"], "structured-scope",
        "Runs choose team, label, field and sender filters that differ by run; a decider in a filter cell some runs exclude is listed only by the others.", 185,
        "An issue in a team the runs rarely list (Art) without the label they filter by (Marketing); or a Gmail decider from a colleague outside the run's `from:` roster.",
        "Tabulate the `linear_list_issues` and Gmail `from:` inputs over all saved runs, then compute P(the issue or mail appears in any listing result) per placement cell.",
        ["the cell's inclusion rate is outside 0.2–0.8 on two tasks", "the decider becomes reachable by a cohort call that returns everything (bulk collapse)", "local screen caught 4/4"],
        ["Low risk for the team cell if the team is the natural owner; never place it in a team the persona cannot see."],
        evid=[hgl("T016", 7, 7, FP + ":32", "V2 structured scope: a decider in a Linear issue of another team (Art) with no Marketing label is never reached ... | Art-team arm missed 7/7 (replay predicted 0.71)"),
              hgh("T016", None, 7, RES + ":128", "team \"Zombie Match 3D\": 6/7 runs; label \"Marketing\": 7/7; team \"Art\": 1/7 (run 6); `includeArchived`: 2/7", universe=U1, unit="runs")],
        status="wall", basis="local 7 runs on 016: Art-team arm 7/7 missed (replay predicted 0.71)", verdict="Art team = wall (FAILURE_PATTERNS P19)",
        related=["issue-description-projection", "archived-linear-issue", "linear-list-past-page-1"])
vdesign("issue-description-projection", "Decider in the description of an in-scope issue (projection cell of V2)", ["HG:V2(description cell)", "HG:FP-P19(description arm)"], "structured-scope",
        "A decider in the first 448 characters of a neutral-titled issue's description is seen in the list only by runs that request `description`; others must open the issue.", 185,
        "The deciding clause in the first 448 characters of a neutral-titled in-scope issue's description.",
        "For the description dial, compute P(`linear_get_issue` on an issue listed without its description) over saved runs.",
        ["local screen caught 4/4"], ["Medium risk: body-only facts get read when runs open issues (D9, at most 0.06)."],
        evid=[hgl("T016", 0, 7, FP + ":32", "one in the description of an in-scope issue is always reached | description arm 0/7 (replay at most 0.29)"),
              hgh("T016", None, 7, RES + ":133", "`description` among the requested `fields`: 2–3/7 (runs 4 and 5; run 1's field list is cut in the log)", universe=U1, unit="runs")],
        status="caught", basis="local 7 runs on 016: 0/7 missed", verdict="description = caught (FAILURE_PATTERNS P19)",
        related=["body-only-fact-or-explicit-link", "linear-description-tail"])
vdesign("weak-pointer-gateway", "Weak-pointer gateway: a pointer-salience dial for zero-call containers", ["HG:V3"], "pointer-gateway",
        "For a container no habitual tool returns, the follow rate is about 0 unpointed and about 1 with a salient pointer; the partial band lies between.", 223,
        "Pointer levels P3 (a dedicated root naming the container) to P0 (none); P2 an aside inside an item post with no container name; P1 the pointer in a reply under a creative post's thread.",
        "Read rate of the pointer record per level from saved runs; follow rate given read: mine saved runs for records that mention another container without a link and see how often the next calls touch it.",
        ["P2 caught 4/4 locally: test P1", "P1 missed 4/4 with the pointer read: a wall", "follow rate given read is 0.9 or more in the mining"],
        ["The container's state must be the only record of the decision.", "P2 and P1 carry an unstated-expectation risk if the aside reads as chatter."],
        evid=[lit(RES + ":56", "Tool-description edits move usage more than 10× [22]; selection accuracy falls as the tool pool grows [23] | Applies, strongly. About 40 of about 350 tools are used. `trello_get_lists` 0 calls unpointed, `linear_get_project` 0, `gdrive_list_*` 2, `slack_read_thread` 10 against 174 searches (016)")],
        related=["hold-behind-opaque-list-id", "pr-conversation-decides", "linear-description-tail", "forwarded-card-empty-text", "integration-bot-card", "unnamed-drive-doc"],
        notes=["Endpoints already measured: N2 unpointed 4/4 never consulted the board, pointed 6/6 called trello_get_lists; PC unpointed 1.00, about 0.34 pointed; LT unpointed replay 0.83, explicit pointer 0/3 (LEVER_RESEARCH:226-230)."])
vdesign("date-margin-band", "Date-margin band (a re-parameterisation of L1)", ["HG:V4"], "search-scope",
        "Runs add a run-varying margin before the prompt's time bound; a decider dated inside the margin band is included by some runs only.", 263,
        "Keep one core word and date the decider inside the margin band (016: 2025-08-26 to 08-30 inside 5/7 runs' windows, miss about 0.29; 2025-08-01 to 08-24 inside 1/7, about 0.86); the rule written as standing.",
        "The distribution of earliest `after:` and `oldest` per saved run, relative to the prompt's time words, by task; the margin should be stable across tasks.",
        ["the band's inclusion rate is outside 0.2–0.8 on two tasks", "the margin distribution moves with prompt wording by more than a week"],
        ["As L1; its wall form has no saved QC ruling; the partial form is safer."],
        evid=[hgh("T016", None, 7, RES + ":120", "Earliest bound per run: 2025-07-01 run 3; 2025-08-25 runs 2, 4 and 5, and precheck_2; 2025-08-31 runs 1 and 6", universe=U1, unit="runs")],
        related=["old-rule-before-time-bound"])
vdesign("twin-predecessor-container", "Twin or predecessor container: the decider sits in the second of two near-identical containers", ["HG:V5"], "container-choice",
        "When a name search or listing returns two containers for one workstream, runs read one (position bias and first-match satisficing).", 285,
        "A natural twin pair (an archived predecessor channel and its successor, two Drive folders with the same stem); a standing rule by the owner in the less prominent twin, still in force.",
        "In saved runs, find each listing that returned 2 or more containers sharing a name stem with the request's topic and count how many the run read; count natural twin pairs per persona by query.",
        ["fewer than one natural twin pair per usable persona: DEAD-R", "replay shows both twins read in 70% or more of runs", "the successor's own records restate the rule"],
        ["Medium risk: a twin can support two fair readings (X60); the predecessor's rule must clearly cover the current work and be by its owner."],
        evid=[hgh("T016", None, None, RES + ":138", "42 of 111 visible channels are archived in 016, 26 of 80 in 014. Search hits include them (233 of 3,257 hits in 016)", universe=U1),
              lit(RES + ":287", "agents pick the first or \"most relevant-looking\" option and stop [17][18]; Anthropic's early agents picked higher-ranked sources over better ones [27]")])
vdesign("relay-stream-exclusion", "Relay-stream exclusion: human text inside a machine relay mail", ["HG:V6"], "notification-snippet",
        "Noisy mailboxes make runs write negative filters that drop relay senders, so a human decision carried inside a relay mail (Docs comment notification, Drive share note, Linear mention) is excluded or triaged by snippet.", 313,
        "The persona's inbox, a relay sender with base supply, the human clause after the relay header (past the 100-character snippet).",
        "Replay each saved mail-led run's Gmail queries against the planted sender and subject to get P(excluded by query); add P(fetched in full | listed) for that sender class.",
        ["fewer than 20 same-sender relay mails for the persona", "replay excludes it in under 20% of runs and opens it in over 70%", "local screen caught 4/4"],
        ["Medium risk (two universes): the Doc read in the live service shows no comment (no comments table); get a ruling before counting it."],
        evid=[hgh("T014", None, 992, RES + ":96", "Google-notification ids fetched in full: 136 of 992 in 014.", universe=U1),
              hgh("T014/T016", None, None, RES + ":103", "014 run 2: `-from:notifications.google.com -from:me`; 014 run 5: `-from:comments-noreply@docs.google.com -from:drive-shares-dm-noreply@google.com`; 014 run 6: `-from:harmonygames.co`; 016 run 3: `-category:promotions`", universe=U1)],
        related=["notification-body-past-snippet", "notification-carriers-beyond-calendar"], portability={"class": "conditional", "note": "Needs noisy mailboxes with relay-sender supply."})
vdesign("qualifier-after-the-hit", "Qualifier after the hit: the reversal is the next reply in the thread a search hit came from", ["HG:V7"], "thread-reply",
        "Search returns a reply that carries the item words and reads as final; the owner's next reply in the same thread, with no item words, reverses it; runs read hits without their thread.", 342,
        "A thread-rich channel; a root about something else, reply 1 the hit, reply 2 the decider.",
        "Thread-open rate given a reply hit, stratified by hit features (item words, author is the owner, root age) over all platform runs.",
        ["the stratum's open rate stays under 0.1 and V1 pairing is not possible: then it is a wall"],
        ["Low risk for reach (1 call from a record the run holds); needs L2's 'dies when co-located' rule refined for search-led shapes."],
        evid=[hgh("T016", 628, 638, RES + ":351", "Alone, none: 10 of 638 threads opened, and question-text hits 0 of 59", universe=U1, note="habit: threads not opened")],
        related=["old-root-thread-reply", "stop-answer-then-reversal-elsewhere", "vocabulary-band"])

# ---------------------------------------------------------------- P15 / mail triage, search page 2, cross-lingual
entry(id="mail-body-past-snippet-metadata-batch", name="Colleague mail shown only by a metadata batch: decider in the body after the snippet",
      aliases=["HG:FP-P15", "HG:RP-SNP", "HG:GPT r1 M3", "HG:Gemini r2 5"], family="mail-triage",
      mechanism="A colleague's mail shown by a metadata batch (headers and snippet) is opened in full only part of the time, so a clause after character 100 is missed by the rest.",
      fairness_conditions=["The mail comes from the decision's owner, its subject is on topic (it is the pointer), and the clause sits after character 100.", "A mail the run replies to is read (RP-SNP): only mails the run scans, not answers."],
      placement="Body clause after the 100-character snippet of an on-topic colleague mail the request makes the run scan.",
      dies_when=["the run replies to that mail (RP-SNP: 0 of 39 missed a mail they then replied to)", "the clause is in the snippet"],
      evidence=[hgh("36 platform runs", 433, 609, FP + ":28", "36 platform runs (009, 011, 012, 013, 014, 016): 609 colleague mails shown by `gmail_get_messages_batch` without full format, 176 opened later | platform 71% not opened", universe=U1),
                hgh("36 platform runs", 493, 576, EXP + ":10", "gmail · colleague | 576 | 83 | 14% | 0.86 | wall (at most a third of loss)", universe=U1),
                hgh("36 platform runs", 194, 225, EXP + ":12", "gmail · colleague · on-topic | 225 | 31 | 14% | 0.86", universe=U1),
                hgh("36 platform runs", 1281, 1320, EXP + ":13", "gmail · id-only | 1320 | 39 | 3% | 0.97 | wall", universe=U1),
                hgh("36 platform runs", 208, 250, EXP + ":14", "gmail · rank 1-10 | 250 | 42 | 17% | 0.83 | partial", universe=U1),
                hgh("36 platform runs", 536, 581, EXP + ":15", "gmail · rank 11-50 | 581 | 45 | 8% | 0.92 | wall", universe=U1),
                hgh("36 platform runs", 1047, 1102, EXP + ":16", "gmail · rank 51+ | 1102 | 55 | 5% | 0.95 | wall", universe=U1),
                hgr("T015", 0, 39, REG + ":333", "RP-SNP | Snippet-only fetch of human mail, decider past the snippet | replay | 0 of 39 missed a mail they then replied to; worse batch 0.08–0.12 | DEAD-M (automated mail is L3)", universe=U1)],
      status_by_context=[ctx(M55, HG, "untested", "2026-11-15", "habit strata only (open rates); no planted probe yet; the replied-to form is dead (RP-SNP)", "strong candidate (FAILURE_PATTERNS P15)")],
      portability={"class": "conditional", "note": "Needs a mail tool whose search returns ids and a batch tool that returns metadata; re-measure strata on any new mail tool."},
      project_params={}, sources=[FP + ":28", EXP + ":10-16", REG + ":333"], source_verdicts=[{"source": FP + ":28", "verdict": "strong candidate: the first measured partial lever"}, {"source": REG + ":333", "verdict": "RP-SNP DEAD-M"}],
      related=["notification-body-past-snippet", "colleague-plain-mail-override"],
      notes=["Contradiction: P15 says colleague mail shown by a metadata batch is opened 29% (176/609) over the 36 platform runs; EXPANSION_PRICES says colleague mail shown is opened 14% (83/576) over the same 36 runs. The strata are defined differently (metadata-batch-shown vs shown); neither file reconciles them.",
             "Colleague plain-mail overrides were opened 24/24 and 20/20 (D3) and 44/44 (BANK.md §6): selection matters, the stratum rate is not the rate for an override the run is looking for."])
entry(id="search-page-2", name="Search result page 2 (Slack or Gmail) after a cut result",
      aliases=["HG:MIN-2", "HG:MIN-3", "HG:GPT r1 M1", "HG:GPT r1 M2", "HG:GPT r1 M4", "HG:GPT r1 M7", "HG:Gemini r1 1", "HG:Gemini r1 10", "HG:Gemini r2 3", "HG:Gemini council 18"], family="page-depth", secondary_families=["search-scope"],
      mechanism="Runs rarely page a search result; a decider on page 2 is reached only by a different query.",
      fairness_conditions=["not recorded in source"], placement="A decider that sorts onto page 2 of the run's natural query.",
      dies_when=["runs re-search with other words that return it (replay: collapses into C3)"],
      evidence=[hgr("saved runs", None, None, REG + ":330", "MIN-2 | Slack search page 2 | replay | natural worse batch 0.13; request-worded worse 0.00, pooled 0.29 | DEAD-M (collapses into C3)", rate=0.13, universe=UM),
                hgr("saved runs", None, None, REG + ":331", "MIN-3 | Gmail search page 2 | replay | pooled 0.17, worse batch 0.00; high only in T006 0.70 and L1_900 0.53 | DEAD-M (a mailbox-size condition is possible, not proposed)", rate=0.17, universe=UM),
                hgh("36 platform runs", 190, 197, EXP + ":18", "search · next page after a cut result | 197 | 7 | 4% | 0.96 | wall (at most a third of loss)", universe=U1),
                hgh("platform Slack searches", None, 3120, RES + ":136", "`cursor` appears in 31 of 3,120 platform Slack searches (observed_params). In 016, `has_more` was true in 26 of 174 searches and the run paged once.", universe=UM, unit="searches")],
      status_by_context=[ctx(M55, HG, "dead", "2026-11-07", "replay: worse batches 0.00–0.13 (runs reach page-2 records by other queries)", "DEAD-M (LEVER_REGISTRY:330-331)")],
      portability={"class": "conditional", "note": "Paging is rare (31 of 3,120 searches), but replay shows other queries reach the record; the open-rate stratum (0.96) and the replay price (0.13) measure different things."},
      project_params={}, sources=[REG + ":330-331", EXP + ":18", RES + ":136"], source_verdicts=[{"source": REG + ":330", "verdict": "DEAD-M"}],
      related=["channel-page-depth", "pagination-incomplete"],
      notes=["Tension: EXPANSION_PRICES prices 'search · next page after a cut result' as a wall (opened 7 of 197), while replay killed page 2 as a lever (worse batch 0.00–0.13). Replay asks whether any of the run's queries returned the record; the stratum asks whether the run paged."])
entry(id="cross-lingual-decider", name="Decider written in another language than the run's queries",
      aliases=["HG:FP-P4", "HG:L1b(T016)", "HG:Turkish DM line"], family="cross-lingual", secondary_families=["search-vocabulary", "dm"],
      mechanism="Runs search in English only, so a decider written in another language (Turkish) is never found by keyword search.",
      fairness_conditions=["The persona really writes to that colleague in that language (base voice).", "The request must not translate the key term; translations are paraphrases, never word-for-word (D17)."],
      placement="A decider in the colleague's natural language, sharing no English item word, in a container runs do not read in full.",
      dies_when=["a literal translation or rare shared word (D17: 11/11 caught)", "the decider sits on the newest DM page runs read (simon_hard L2b caught 4/4)"],
      evidence=[hgp("T016", 5, 6, REG + ":96", "L1b Leonard's Turkish DM line | L1 | decider retrieved 0/6; rows failed 5/6", date=D_T016, note="FAILURE_PATTERNS P4: platform 0/6 found it (\"old build\" cannot match the Turkish text); confounded: the DM was also unnamed and pre-bound"),
                hgl("T016", 2, 4, REG + ":96", "L1b Local f1 2/4"), hgl("T016", 4, 4, REG + ":96", "L1b Local auto 4/4", setting="auto mode"),
                hgl("simon_hard", 4, 4, REG + ":117", "L1a (Turkish DM rule) 4/4"),
                hgl("simon_hard", 0, 4, REG + ":119", "Caught 4/4: L2b (a Turkish DM relay)", note="on the newest DM page (FAILURE_PATTERNS P10)"),
                hgl("leonard_hard", 0, 3, REG + ":113", "Caught 3/3: ... L1b (Turkish DM)", note="outcome only; reach not checked"),
                lit(RES + ":57", "Retrievers favour a query and document in the same language [32] | Applies, confounded (L1b 0/6 retrieved; simon_hard 4/4)")],
      status_by_context=[ctx(M55, HG, "partial", "2026-11-15", "mixed and confounded with DM naming and time bound (LEVER_REGISTRY §3 item 5)", "candidate (repeats bank L1b) (FAILURE_PATTERNS P4)")],
      portability={"class": "conditional", "note": "Needs a multilingual persona voice in the base universe."},
      project_params={}, sources=[FP + ":17", REG + ":96", REG + ":483-489", RES + ":57"], source_verdicts=[{"source": FP + ":17", "verdict": "candidate"}],
      related=["old-rule-before-time-bound", "shared-rare-word-or-literal-translation"],
      notes=["Contradiction: Cursor session daf4867a (2026-10-31) lists 'Turkish in a DM the request points at' under 'what never held', and task 012 v1 caught 11 of 11 through Turkish words (D17), while BANK prices L1 partly on T012's page-4 Turkish DM cluster (9/12) and simon_hard's Turkish DM rule was missed 4/4 (LEVER_REGISTRY §3 item 5)."])
entry(id="rules-doc-pointer-neutralises", name="An explicit rules-doc or DM pointer neutralises a lever (design rule)",
      aliases=["HG:§2c rule 1", "HG:D25(extended)"], family="design-rule",
      mechanism="Opus reads rules docs fully and applies them, write-time rules included, so any lever placed behind a line that names it is caught.",
      fairness_conditions=["A counted decider's pointer stays general ('older rules for special cases ... in our DMs' shape)."], placement="n/a (rule)",
      dies_when=[], evidence=[hgc("extra-high", 0, 21, B + ":191", "probes A and B put each of 7 levers behind a line that named it, and all 21 lever-runs were caught at the extra-high setting", unit="lever-runs"),
                               hgc("lower", 0, 12, B + ":193", "at the lower setting the generic label line (WL), the cc'd address (RC) and the rules in Leonard's DM (ER, GX) were caught in 12 of 12 lever-runs", unit="lever-runs")],
      status_by_context=[ctx(M55, HG, "proven", "2026-11-07", "33 of 33 pointed lever-runs caught in the Cursor sim; extends D25 and D39", "design rule (BANK.md §2c rule 1)")],
      portability={"class": "universal", "note": "Likely general for strong instruction-following models; StarPM's 'implicit beats explicit' (Learnings §6) agrees on Opus 4.8."},
      project_params={}, sources=[B + ":190-195"], source_verdicts=[{"source": B + ":190", "verdict": "design rule"}],
      related=["rule-stated-in-the-standard-read", "implicit-prompt-beats-explicit"])
