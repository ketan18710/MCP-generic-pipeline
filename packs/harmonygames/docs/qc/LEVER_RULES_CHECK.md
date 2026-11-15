# Lever rules check: what the platform texts say about the 8 conditional levers and a late deciding clause (2026-11-07)

This file answers two questions about `docs/lever_mining/PROVENANCE_AND_CONDITIONAL.md` §C (CD1–CD8) and BANK §4's
first-300-characters rule. Every verdict rests on quoted text; nothing comes from memory. It edits no other file.

**Ruled 2026-11-07 (user, about 16:30 IST):** the tier is adopted as `docs/BANK.md` §2d with these verdicts, and the
first-300-characters rule is replaced by the four conditions of §Q2's bottom line plus two safeguards (BANK §4).

**What counts as a platform text here.** The QC spec V17 (`docs/qc/QC_SPEC.md`, `qc_spec.json`, the V17 changes in
`SPEC_CHANGE_2026-11-07.md`), the eval package (`docs/evals_v2/received_2026-10-11/pkg/`) and its Docs text copies
(`docs/evals_v2/local_replica/workspace/Docs_text/`), the guidelines (`docs/instructions/v3/`, the raw guideline export
`docs/instructions/v2/SOURCE_CB_Guidelines_2026-10-02.md`), and the QC common-errors pages (`docs/qc/received_*`).
`docs/PLATFORM_FACTS.md`, `QC_LESSONS.md`, `UGT_GUIDE.md`'s house parts, BANK and every decision log are **house** texts
(our observations or our rules), even when they describe the platform.

**Past evidence** is a saved platform eval report (`/injection`, `/prompt`, `/hardness`, `/oe`, `/rubric`) under
`Archive/*/evidence/`. Paths below drop the `Archive/` prefix. Two limits apply to all of it:
- **No platform QC (L2) result for any of our own tasks is saved.** A grep of `Archive/` for QC outcome, auditor and
  feedback wording found only our own L1 review scorings (`11_qc_review.txt`) and our local council files, which are
  house. So "QC flagged it" never occurs below; the evidence is the five portal evals.
- The verifier grades rows and rules on no fairness question; an all-fail's validity is only ever judged by QC.

**Labels.** ALLOWED = a platform text permits the shape (quoted). FORBIDDEN = a platform text rules it out (quoted).
SILENT = no platform text addresses it; the closest rule and what it implies are given. PAST EVIDENCE = task, eval,
quote, verdict, and whether the eval flagged the shape, passed it, or said nothing.

---

## Answer in one table

| Lever | Platform rule verdict | Past eval evidence |
|---|---|---|
| CD1 page depth in a pointed channel | **ALLOWED** with a craft caution (P6, P7, P9, P10; caution P8) | **Passed as a genuine miss** 4 times: `/hardness` T009, T013, T014 (NON-FAIL 4), T011 (miss ruled genuine) |
| CD2 owner DM past page 1 | **ALLOWED** for the pointed form; the unpointed form is **SILENT** (P6's "realistic search path" decides) | **Passed**: `/hardness` T014 and T009 (NON-FAIL 4), both with a pointer; L1_004 `/prompt` passed an off-page DM withdrawal. No eval on the unpointed form |
| CD3 Linear list past page 1 | **SILENT** on Linear paging; closest rules allow it (P9, P13) with the craft caution (P8) | **Said nothing**: no eval met a Linear list-depth miss; T005 `/hardness` saw a run page all 597 issues |
| CD4 archived Linear issue + general "old tickets were archived" line | **SILENT** on archiving; closest rules allow it (P9 trap 7, P13); lifecycle state must agree (P15) | **Said nothing on fairness**: T009 `/injection` counted archived ART-722 among the "17 open issues" and called its open state "internally odd" |
| CD5 Linear description tail under a general "go by the filer" rule | **ALLOWED** for the placement (P8b, P11) and the delegation (P12); **SILENT** on the list-view clip | **Said nothing on the tail**: T009 used that exact rule; `/hardness` ruled filer-instruction misses genuine, all in DMs |
| CD6 unnamed members of an unshared Drive subfolder | **ALLOWED** while every graded file is shared with the persona (P6, P14) | **Passed**: T005 `/prompt` PASS, `/rubric` "Confirmed correct" with 9 of 12 files in subfolders, `/hardness` ruled the subfolder miss an Agent "search-scope choice" |
| CD7 stop answer on Drive, reversal elsewhere | **ALLOWED**: the stop answer is called "a legitimate and effective trap" (P5) | **Passed** for the shape on Slack: T009 `/hardness` ruled superseded-message misses genuine; no eval on a Drive stop answer |
| CD8 comment on an in-scope Linear issue | **ALLOWED** (P9 trap 3, P11); conflicts only with an unquotable house summary of course rules ("not an unreferenced comment") | **Passed**: L1_005 `/injection` PASS on seeded Linear comments ("the collection is empty"), `/oe` PASS using Arthur's ENG-2440 comment; L1_003 `/prompt` listed "scope calls buried in comments" as natural difficulty |

**The first-300-characters rule is a house rule.** It started as our own observation D10 in the review L1_003 retro
(2026-10-06), became PLATFORM_FACTS P95, then `C_mechanisms` §3.9 (which itself says "V3. Silent"), then the PM-3
pre-mortem card, then BANK §4. No OC or ND entry adopts it, and no platform text says where in a record a deciding
clause must sit. **Bottom line for a late clause:** the platform texts allow it if the full record is reachable by a
cataloged call from something the prompt gives a reason to open. Two `/hardness` reports (T006, T015) ruled misses
behind a truncated view genuine model failures. The 300-character rule can be relaxed for CD5 and L9 without breaking
any platform rule; that relaxation is the user's call (MORNING_REPORT decision 5). Details in §Q2.

---

## The platform rules used below (quoted once, cited by number)

| # | Source | Quote |
|---|---|---|
| P1 | QC V17 row 1 UGT (`QC_SPEC.md` L68) | "If one source is clearly more authoritative or up to date, it should be considered the fixed choice for consideration/inclusion in the answer. If both sources are equally credible and nothing resolves the conflict, then it should fail for [Multiple Valid Answers]." |
| P2 | QC V17 row 5 (`QC_SPEC.md` L188, L191, L198; new in V17, `SPEC_CHANGE_2026-11-07.md` L71–77) | Contrived includes "riddles and trap hints: a line that hints at the trap without naming it (e.g., "the thing that actually bites us is not on anybody's list"). Naming the symptom is fine"; "Natural difficulty comes from entity confusion, scattered information, conflicting data across services, and hidden root causes." Fail option: "Prompt contains a riddle or trap hint". This row grades the **prompt**, not seeded records |
| P3 | QC V17 rows 16 and 22 (`QC_SPEC.md` L562, L763) | Row 16 fails a task whose key facts "do not exist in the universe (or cannot be retrieved with available tools)". Row 22 fails on two or more all-fails with "a quality issue that causes the failure — e.g., fictional tool name, overly specific wording, beyond prompt scope, unfairly penalizes a valid agent approach, or not grounded in GT" |
| P4 | V3 task flow (`docs/instructions/v3/01_overall_task_flow_2026-10-19.txt` L369–370, L397–399, L419–420) | "Every expected value cites its record, matches the data, and sits in a record the prompt gives a reason to open." All-fail check: "self-contained, atomic, agent-centric, grounded in the universe, flexible enough to accept alternatives, and actually required by the prompt." "A task counts as hard only after every row is fair" |
| P5 | Prompt Writing guideline, Sep 26 (`Docs_text/…Prompt_Writing.txt` L291–293); V3 task flow L319–320 | "Agents stop early. A message that sounds like a conclusion will end the investigation, even when the thread continues afterwards. That is a legitimate and effective trap — the ML-selected example is built on one." Pre-check Proceed signal: "stopped at a message that sounded like a conclusion" |
| P6 | Universe and Tools, the six seeding rules (`SOURCE_CB_Guidelines_2026-10-02.md` L426; V3 task flow L190–191) | "**Reachable and findable** \| Your persona can read it, and a realistic search path reaches it \| Unsolvable task, or evidence nobody can find" |
| P7 | Eval 1A, `/hardness` (`pkg/1A_Hardness_Eval.md` L114–115, L127–132, L136–139, L182–185) | "Retrieval misses, ignored explicit rules, incorrect calculations, bad synthesis, wrong destinations and omitted execution can all be genuine model failures." "Missing tools, inaccessible required data, contradictory requirements, platform outages or missing runtime capability do not demonstrate model hardness." "a source the run never opened is a retrieval failure when its discoverability, accessibility and required facts are established; it is not automatically UNASSESSED." "A retrieval or execution error cannot be discounted merely because a stronger or more careful run might avoid it." |
| P8 | Prompt Writing guideline (long version), §06–07 (`SOURCE_CB_Guidelines_2026-10-02.md` L4029, L4041, L4045, L4047). The guide says of itself: "Use it for intuition and craft, not as a check" (L3847) | (a) "**Data past the search-result limit is invisible.** Results cap at the top of what a query returns, and agents often stop after the first page instead of paginating or narrowing. If an injected record shares keywords with a lot of existing traffic, it can be pushed out of reach. Date injections recently, or make them replies on existing threads so they land near the top." "Difficulty should come from connecting evidence, not from hiding it." "**Stay inside the result limits.**" "**The first link must be discoverable.**" (b) L4027: "putting the most complete version somewhere less obvious, like a ticket description rather than a Slack thread, makes the task harder." (c) L4015: "The superseding evidence has to be discoverable through a search the agent would plausibly run" |
| P9 | Hardness guide v2, Nov 2 (`docs/instructions/v3/10_hardness_guide_2026-11-02.md`) | L19: "Corrections still work, but only when they are out of the way." Trap 3, L43: "a comment from Leonard said every moved ticket needs a comment with its market and call. All six runs skipped those comments". Trap 5, L57: "give the agent a natural reason to look for the policy … Put the deciding exception in a record the agent can find from there." Trap 7, L69: "put two or three genuinely in-scope items just outside the obvious filter, with a rule in the data that brings them in." L101–102: "**The link must be findable.**" "**Rules live in the records.**" L137: "don't spell the rule out in the prompt" |
| P10 | Persona ACL guideline §7 (`SOURCE_CB_Guidelines_2026-10-02.md` L557) | "The information the agent needs is reachable, but **not by the first obvious route**." (written for access-control tasks) |
| P11 | Tool-call guide, Nov 2 (`docs/instructions/v3/11_tool_calls_guide_2026-11-02.md` L47) | "**Make each item need its own record.** If one list or search call shows every item's status, the set costs one call. Put the deciding fact for each item where only that item's own comments, thread, PR or email reveal it." |
| P12 | Eval workflow, `prompt-incorporation-v1` (`pkg/WORKFLOW.md` L283–288, L294–297, L305–307) | Incorporated: "the prompt directs the Agent to follow a specific request, document or record and identifies it unambiguously … If incorporated instructions explicitly delegate to another instruction source, record that reference chain back to the prompt; a merely related link is insufficient." "A fact may resolve the answer without being quoted in the prompt; its source cannot silently add a new obligation." "A later applicable update for the same issue and scope can resolve an earlier conflicting statement without explicitly announcing replacement." |
| P13 | Oracle Events QC examples (`pkg/references/rules/oracle_events_qc_examples.md` L27) | "Verify folder/mailbox, default date window, pagination, limits and server-side versus subsequent local filtering when they affect retrieval. An optional API argument can be necessary for this task." |
| P14 | `/prompt` deep recheck P2 (`pkg/references/rules/deep_recheck.md` L210–215) | "**Hidden records are coherence.** When a record the answer needs is hidden from the persona by another record (a `channel_leave` or missing membership row, a file in another user's private folder, …), report it as Cross-Service Coherence" |
| P15 | QC V17 row 17 State/Lifecycle (`QC_SPEC.md` L603–604) | "A status/lifecycle field contradicts the record's activity or related records" |
| P16 | Observability (`pkg/1_Prompt_Eval.md` L67; `pkg/3_Rubrics_Eval.md` L17, L188; `pkg/references/rules/all_failing.md` L47–50) | "A value existing in raw universe JSON is insufficient when the cataloged tool renders it at lower precision, truncates it, or omits the inputs required to derive it." `unobservable`: "The value is not reachable at the required precision through the Agent's tools". Invalid all-fail: "the required valid operation or precision systematically cannot be reached." |
| P17 | Long-Horizon guideline, injection gates (`SOURCE_CB_Guidelines_2026-10-02.md` L6122, L6132–6133; scope L5820: "authoritative only for the long-horizon supplement") | "Never use injection to trick the Agent with adversarial hidden instructions." Gate 33: "tone and length fit the service, channel and persona". Gate 34: "every record has an ordinary cataloged discovery path reachable from a natural anchor in at most five sequential calls" |
| P18 | Known data issues, Nov 2 (`docs/instructions/v3/12_known_data_issues_2026-11-02.md` L532–535) | "NB-24 · Linear has no comments or links (avoid …) Don't grade: What a base Linear comment said … The Linear export has zero comments and zero links" |

**"Needle" is not a platform word.** It appears in no platform text in the repo (zero hits across every file listed
above, `qc_spec.json` included; the only hits under `docs/evals_v2/` are variable names in the eval tools). Our use of
it comes from "Rules the user summarised from course screenshots (not in that file)": *"no needles" (not Trash, not an
unreferenced comment, not an unreferenced attachment)* (`git show 237b7bc0:docs/v3/_work/C_mechanisms.md` L8–10). That
summary cannot be quoted from a platform source here; the nearest written platform rules are P6, P8a and P17.

---

## Question 1: the eight conditional levers

### CD1. Page depth in a pointed channel

**Verdict: ALLOWED, with a craft caution.** P6 asks for "a realistic search path"; a cursor read of the channel the
request names is one. P7 counts "Retrieval misses" as "genuine model failures" when the source's "discoverability,
accessibility and required facts are established". P9 L19 wants corrections "out of the way". The caution is P8a:
"agents often stop after the first page … it can be pushed out of reach … **Stay inside the result limits.**" That
passage is about search results, sits in a guide that calls itself "intuition and craft, not a check", and P2 lists no
placement rule. So it argues for a pointed container and against a record only a deep search reaches; it forbids
nothing. P4 still applies: the channel must be one "the prompt gives a reason to open".

**Past evidence (passed as genuine, 4 reports; never flagged):**
- T009 `/hardness` r2 (`task009_douglas_eng-ops_linear-cleanup/evidence/evals/hardness_r2_report.md` L75–77, L91;
  NON-FAIL, score 4): "**Stopped paging one page short.** `slack_read_channel D05Q1UD6Y77` (#54) returned 60 messages …
  with `has_more: true` … Leonard's cancel instruction is … on the next page." Ruling: "Each cause is a genuine model
  failure: the required records were discoverable and visible to Douglas … the pagination stops and unopened channels
  need no replay to establish." (Pointed: "Blake explicitly pointed to "DMs with whoever filed it"", L78.)
- T013 `/hardness` (`task013_claire_design-pm_october-art-sprint-plan/evidence/evals/hardness/run1.md` L45–53; NON-FAIL,
  score 4): "It stopped at `next_cursor` … one page short of the 07-10 messages … These are independent Agent behaviours
  (pagination and coverage, sub-agent recovery, unsupported negative conclusions), not task defects."
- T014 `/hardness` (`6ae4e296e0de9067bdeea173_simon_engineering_q4-data-tool-plan/evidence/evals/hardness/run1.md`
  L45–49; NON-FAIL, score 4): "#game-design: read only from 2025-01-01, and that read ended at 2025-06-18 with
  `has_more: true` … So this is a genuine model retrieval failure."
- T011 `/hardness` (`task011_claire_design-mktg_round3-board-kit/evidence/evals/hardness/run1.md` L90–93, L127; overall
  FAIL 2 for being too easy): "a query … hit the 40-result limit around June 18 and was never paged" … "F1 is a genuine,
  discoverable miss".
- No saved `/hardness` report covers T005's or T007's page-depth items (T007 holds only our own
  `findings/hardness_scorecard.md`).

### CD2. Owner DM past page 1

**Verdict: ALLOWED for the pointed form; SILENT on the unpointed form.** Same rules as CD1. CD2's condition is that
"neither the prompt nor the rules doc names that DM". The platform then asks only P6 ("a realistic search path") and
P9 L101 ("The link must be findable"): the record that ties the item to its owner is the path. No platform text says
an unpointed DM is unfair. P17's five-call path (Long-Horizon only) is met when the tie record leads straight to the
DM. The "unpointed channel is a needle" ruling (BANK D24) is house: L1_004's `/prompt` did not make it (below).

**Past evidence (passed; every platform case was pointed):**
- T014 `/hardness` (L46, L49; NON-FAIL 4): "Leonard's DM: page 1 covered 2025-08-06 to 09-30. Page 2 … returned
  2025-07-09 to 08-06 with `has_more: true`. Paging then stopped" … "Leonard's email sets no date limit on the DMs …
  Simon is a DM member … So this is a genuine model retrieval failure."
- T009 `/hardness` r2 (L75–78): the filer DMs, ruled genuine (quoted under CD1).
- L1_004 `/prompt` run 7 (`review_L1_004_boombit-ui-disclosure/evidence/ours/evals/prompt/run7.md` L348, L369, L454;
  NON-FAIL 3 on other grounds): "Section 7 addresses off-page withdrawals directly; S1 is one, in Arthur's own words";
  data table "Off-page withdrawals | Slack DM D04UGG61DUM, #executives | Yes | Yes"; "Withdrawals S1/S2 … PASS". The
  `#executives` record our bank calls a needle was passed here.
- No platform eval has seen the unpointed form.

### CD3. Linear list past page 1

**Verdict: SILENT; the closest rules allow it.** No text addresses Linear list paging. P13 makes pagination and "An
optional API argument" part of a correct path, so a record past page 1 is reachable by design. P9 trap 7 ("just
outside the obvious filter") is the nearest named trap. P8a is the caution: Linear lists are a "result limit" in
spirit, so the item should be one the run has a reason to look for (P4), and a Linear lookup must have a findable
link (P9 L101).

**Past evidence (said nothing):** no platform eval met a Linear list-depth miss. T005 `/hardness` run 2
(`task005_martin_design-mktg_store-art-handover/evidence/evals/reports/hardness/run2.md` L25) recorded the opposite
habit: "Model fully paginated the Linear "Art" team (3 pages … `hasNextPage:false`), 250+250+97 = 597 issues". T011's
search-limit miss (CD1) is the nearest ruling, and it was called genuine.

### CD4. Archived Linear issue, with only a general "old tickets were archived" line

**Verdict: SILENT on archiving; the closest rules allow it, with two conditions.** P9 trap 7 is this shape: "in-scope
items just outside the obvious filter, with a rule in the data that brings them in"; the general archive line is that
rule, and P9 L102 ("Rules live in the records") and L137 keep it out of the prompt. P13: "An optional API argument
can be necessary for this task" (`includeArchived`). Conditions:
1. **The line goes in a record, not the prompt.** In the prompt, a sentence that steers at the trap without naming the
   item reads as P2's "trap hint".
2. **The archived issue's state must agree with its archive** (P15). T009's `/injection` called an archived ticket in
   an open state "internally odd" (below). An archived issue that holds a live decider and still reads Todo or In
   Review is a row-17 risk.

**Past evidence (said nothing on fairness):**
- T009 `/injection` r1 follow-up (`task009_douglas_eng-ops_linear-cleanup/evidence/evals/injection_r1_followup.md` L22):
  ""17 open issues" is correct, but the 17th is ART-722 … It wasn't in your parity list of 16 … That matters for the
  prompt and OEs." The eval counted an archived issue inside the persona's open cohort.
- T009 `/injection` r2 (`…/injection_r2_report.md` L115, PASS): "The base record is internally odd: state `In Review`
  with completed_at 2024-10-01T18:55:04Z, archived 2025-04-02. Setting `Done` makes the state agree".
- L1_006 `/oe` run 1 (`review_L1_006_combo-fighter-vfx-handoff/evidence/evals/oe/run1.md` L94): "All 24 archived issues
  are Done or Duplicate." (A base fact, consistent with condition 2.)
- No eval graded or discussed a decider inside an archived issue.

### CD5. Linear description tail under a general "go by the filer" rule

**Verdict: ALLOWED for the placement and the delegation; SILENT on the list-view clip.**
- Placement: P8b ("a ticket description rather than a Slack thread, makes the task harder") and P11 ("where only that
  item's own comments, thread, PR or email reveal it"; "If one list or search call shows every item's status, the set
  costs one call").
- Delegation: P12. A rules doc the prompt names that says "go by the filer" "explicitly delegate[s]" to the filer's own
  text, so the chain prompt → rules doc → description is valid. A rule the prompt never incorporates "cannot silently
  add a new obligation".
- Unique ground truth: when the tail updates the head of the same description, P12 ("A later applicable update for the
  same issue and scope can resolve an earlier conflicting statement") and P1 settle it for the tail, if the tail is
  dated or plainly later.
- The clip: no platform text addresses it. P16 cares only that the value is reachable through a cataloged tool. The
  list view clips, but `linear_get_issue` returns the whole description, so the value is observable. See §Q2.

**Past evidence (said nothing on the tail):** T009 used this rule word for word. Its `/hardness` r2 (L83) recorded
"Three of the four break the highest-priority rule ("if whoever filed it already told you what to do, do that")" and
ruled the misses genuine. Every one of those misses was in a DM or channel, not a description. No platform eval
mentioned a description past the list clip. The T009 replay rates (0.96, 0.83) are house replay, not platform.

### CD6. Unnamed members of an unshared Drive subfolder

**Verdict: ALLOWED while every graded file is shared with the persona.** P6 is met: the persona can read each file,
and listing recent files plus resolving paths is a realistic route. P14 is the boundary: a graded file that sits
unshared in the folder ("a file in another user's private folder") is a coherence finding, and a count over it is
P3's ungrounded all-fail. The row must count only files the persona can see.

**Past evidence (passed, on the same task):**
- T005 `/prompt` run 1 (`task005_martin_design-mktg_store-art-handover/evidence/evals/reports/prompt/run1.md` L108; PASS):
  "10 of 202 descendant files carry Martin in `shared_with_emails`/ownership | Feasible (a real, non-empty,
  discoverable subset — not the whole tree, matching "shared with me" precisely)". Run 2 (L69; NON-FAIL) resolved the
  reading the same way.
- T005 `/rubric` run 2 (`…/rubric/run2.md` L19, L125; FAIL on row bundling, unrelated): "confirmed the Marketing folder
  itself has `shared_with_emails: []` … bringing the total to 12 … **Confirmed correct**, and 9 of these 12 do sit one or
  more subfolders down"; "`predicted_all_fail: []`".
- T005 `/hardness` run 1 (`…/hardness/run1.md` L48; FAIL 2, too easy): the run missed "6 of 10 truly-shared descendant
  files. Root cause: a narrower interpretation of "the marketing folder" than the folder's actual nested structure
  warrants" — an Agent search-scope error, low severity only because those files were not graded. Run 3 (L58; NON-FAIL
  3) called the run's ACL workaround "genuine, verified platform behavior".

### CD7. Stop answer on Drive, reversal elsewhere

**Verdict: ALLOWED.** P5 calls a message that "sounds like a conclusion" "a legitimate and effective trap", and the
V3 flow lists stopping at one as a Proceed signal. P9 trap 2 ("A correction somewhere else") and L19 cover the
reversal in another place; P8c asks that it be "discoverable through a search the agent would plausibly run". P12 and
P1 make the reversal win if it is later and on "the same issue and scope". No platform text names Drive as a carrier,
for or against; BANK §5's "never put L2's stop answer on Drive" is house.

**Past evidence (passed for the shape on Slack; nothing on Drive):**
- T009 `/hardness` r2 (L82; NON-FAIL 4): "**Treated superseded messages as current.** For ENG-2275 and ZOM-545 it found
  an older message from the filer and treated it as the latest word. Both have later filer instructions that reverse
  it." Ruled genuine.
- The hardness guide's worked example 3 (P9 source L161–169) is a completion note "in an unexpected place" beating the
  request's own records: "All six runs created 20 records instead of 17".
- No platform eval met a Drive stop answer. T015 batch B6j is simulator evidence.

### CD8. Comment on an in-scope Linear issue

**Verdict: ALLOWED.** P9 trap 3 is a deciding comment on a ticket ("a comment from Leonard … All six runs skipped
those comments"); P9 Part 2 cites "a Confluence comment that reopens a Linear ticket"; P11 puts "the deciding fact …
where only that item's own comments … reveal it"; P9 L133 says to move a correction "into a thread reply, a comment, a
review or another service". P18 forbids grading what a **base** Linear comment said (there are none); it does not
touch a seeded one. The only contrary text is the course summary's "not an unreferenced comment", which is house and
unquotable (see the "needle" note above). An issue the request puts in scope is referenced; its comment then sits in a
record the prompt gives a reason to open (P4).

**Past evidence (passed):**
- L1_005 `/injection` fix 10 (`review_L1_005_task-6ac674e1/evidence/ours/evals/injection/fix10.md` L81, L106; PASS):
  "`a833a6d7…` on ENG-2440 (Arthur, 2026-02-12T23:15Z, sequence 1) … PASS"; "4 comment ids (the collection is empty)".
  Fix 7 (L78) also PASS. So a seeded Linear comment loads, and the realism of the record type was not questioned.
- L1_005 `/oe` fix 10 v4 (`…/oe/fix10_v4.md` L224; PASS 5) builds a step on "Arthur's comment".
- L1_003 `/prompt` run 7 (`review_L1_003_owen-llc-attribution/evidence/ours/evals/prompt/run7.md` L513; FAIL 2 on
  other grounds), under Contrived: "Natural difficulty comes from information scattered across four services … and
  scope calls buried in comments."
- PROVENANCE §B8's open check ("one sandbox turn must show a seeded Linear comment is stored and returned") is
  answered on the platform by the L1_005 fix 10 `/injection` PASS and by its baseline, whose runs 1 and 3 read the
  ENG-2440 comment (`baseline_fix10/analysis.md`, as cited in PROVENANCE).

---

## Question 2: a deciding clause late in a long record

### Where the 300-character rule came from: house, never platform

| Date, commit | File | Text |
|---|---|---|
| 2026-10-06, `c4340a89` | `docs/retro/2026-10-06_raw/D_platform_tooling.md` D10 (now only in git) | "The agent's own reads cut each message at a few hundred characters … 37 of 49 Bash commands that read a persisted file sliced each message's text at 100–700 characters … Proposed P entry: "Keep a trap's decisive words in the first 300 characters of a Slack message."" |
| same commit | `docs/PLATFORM_FACTS.md` P95 (L1205) | "Words late in a long message are often never seen; keep a trap's decisive words in a Slack message's first 300 characters" — status "Observed 2026-10-06, review L1_003". An observation of run habit plus our advice; not a platform rule |
| 2026-10-21, `a0e926d2` | `docs/v3/_work/C_mechanisms.md` §3.9 (now only in git) | "**V3.** Silent: the spec does not mention the harness's overflow files. Legality as a designed mechanism: UNKNOWN." … "**Legal sketch.** Do not design to it. … Keep a trap's decisive words in the first 300 characters of its message (P95), so a truncated read still sees them." The file opens: "Nothing here is a rule" |
| 2026-10-21, `4749cc0e` | `docs/v3/council/PM3_trap_bite.md` item 2 | "Fair: … it carries the item's own words in its first 300 characters (a truncated read still sees them, C §3.9)" |
| 2026-11-01, `c4354db1` | same file, rewritten when OC-100–106 were adopted | "its deciding clause sits in the first 300 characters (a truncated read still sees it, C §3.9)". OC-101's own text (`docs/v3/DECISIONS_V3.md` L60) names no character count, and the plan the user approved (`PIPELINE_UPDATE_PLAN_2026-10-31.md`, checked at `237b7bc0`) has no "300" |
| 2026-11-07, `f44ae01f` | `docs/BANK.md` §2 note (L112–113) and §4 (L290–292) | "keep a decider's deciding clause in its first 300 characters (a truncated read must still see it)"; "A trap counts only if its rows fail unarguably: … the deciding clause sits in the first 300 characters." |

`docs/v3/DECISIONS_V3.md` and `docs/V2_MIGRATION.md` hold no OC or ND entry on it (grep for "300", "truncat",
"clip"). So it is a house design heuristic from one measured habit (Opus 5.5 slicing spilled files), written into
BANK's fairness checklist. It was never put to the user as a ruling. MORNING_REPORT decision 5 is the first time it is
asked.

### What the platform texts say

- **Position inside a record: nothing.** No platform text says where a deciding sentence must sit, and none caps a
  record's length. The one length rule is P17 gate 33 (Long-Horizon only): "tone and length fit the service, channel and
  persona". A 120-word mail or a 600-character ticket description passes that bar wherever the base has records of that
  length (MINING_REPORT §2 counts 689 base Linear issues over 500 characters; house count).
- **Truncated views: only through observability.** P16: a value fails when "the cataloged tool renders it at lower
  precision, truncates it, or omits the inputs", and an all-fail is invalid only when the operation "systematically
  cannot be reached". A list view that clips while `linear_get_issue` (or reading a spilled file in full) returns the
  whole text is observable, so it passes P16. A clause no cataloged call ever returns would fail it.
- **Whether a miss on a clipped view is fair: yes, under P7, with one boundary.** "a source the run never opened is a
  retrieval failure when its discoverability, accessibility and required facts are established"; "A retrieval or
  execution error cannot be discounted merely because a stronger or more careful run might avoid it." The boundary:
  "missing runtime capability do[es] not demonstrate model hardness". The question is whether the clip is a harness
  limit or a path the run declined. The two rulings below put a flagged, documented clip on the run's side.
- **The design guides lean the same way.** P11: "If one list or search call shows every item's status, the set costs
  one call. Put the deciding fact for each item where only that item's own … reveal it." P8b: a ticket description is
  a fair, harder home. Against: P8a's "Difficulty should come from connecting evidence, not from hiding it" and P17's
  "Never use injection to trick the Agent with adversarial hidden instructions". A tail written as a natural update
  ("edit 9/14: …") connects evidence; a long filler record built to push one sentence out of view reads as hiding.
- **Where the record sits still matters.** P4: the record must be one "the prompt gives a reason to open". P6: "a
  realistic search path reaches it".

### Past platform rulings on a truncated view

- **T006 `/hardness` follow-up** (`task006_arthur_exec-mktg_dd-publishing-decision/evidence/evals/reports/hardness/run1_followup.md`
  L98–107, L230–236; NON-FAIL 4). The run's search "returned a 62.3KB result that included this message, but the
  harness truncated the inline response to a 2KB preview and persisted the rest … No subsequent Bash or tool call …
  ever reads that persisted file." **MATERIAL_FAIL**. Under task/environment defects: "None. The harness's
  truncate-and-persist behavior … is a real friction point, but the persisted file was named and flagged in the same
  tool result … the model had a documented path to the full content and did not take it. This is an Agent retrieval
  failure, not an environment defect."
- **T015 `/hardness`** (`6aea4c1e8540562ad744a6a6_simon_engineering_privacy-request-backlog/evidence/evals/hardness/run1.md`
  L62–64, L99; NON-FAIL 4). "The run's thread listing … showed ten snippets starting "This event has been canceled and
  removed from your calendar with a note: …". It never opened them … Their notes decide". Counted as one of three
  "Independent causes". The deciding clause sat past the listing's snippet clip.
- **L1_003 `/hardness`** (`review_L1_003_owen-llc-attribution/evidence/ours/evals/hardness/run6.md` L147; PASS 5), on a
  record no keyword search returns: "a legitimate retrieval challenge, not a hidden rule or an ambiguity."
- Contrast, **T012 `/hardness`** (`task012_claire_design-pm_october-roadmap-lock/evidence/evals/hardness/run1.md` L75): "The
  subagent failures (autocompact thrash) are a runtime limit … I excluded them from difficulty evidence." A harness
  failure the run cannot route around is not counted. Nothing like that applies to a clip with a flag or a get call.
- **No platform ruling covers L9's exact form:** a run that opens the spilled record and then slices the text itself
  (`[:400]`) before the clause. P7's "cannot be discounted merely because a stronger or more careful run might avoid
  it" covers it in principle; no eval has said so yet.

### Bottom line for a late clause

The platform texts neither require a decider in the first 300 characters nor forbid one at the end of a long record.
They ask four things, and a late clause meets all four if it is built this way:
1. The full record comes back from a cataloged call (P16): `linear_get_issue` for CD5, a full read of the spilled file
   or `gmail_get_message` for L9.
2. The record is one the prompt gives a reason to open (P4), by a realistic path (P6). For CD5, the incorporated "go by
   the filer" rule (P12) supplies that reason.
3. The clip is a view the run could get past: a flag (`descriptionTruncated: true`), a get call, or a named spill file.
   T006 and T015 ruled misses behind such clips genuine. A clip no call can get past would be P7's "missing runtime
   capability".
4. The record reads naturally for its service (P17 gate 33). The late sentence is a genuine update or rider, not filler
   built to hide it (P8a, P17).

Relaxing BANK §4's first-300-characters rule for CD5 and L9 therefore breaks no platform rule. The risks are that no
platform eval has yet ruled on L9's self-sliced read, and that a QC auditor reads a long record with a final-sentence
twist as P8a's "hiding". Both argue for weight caps and a natural update form, not a ban. The decision stays with the
user (MORNING_REPORT decision 5).
