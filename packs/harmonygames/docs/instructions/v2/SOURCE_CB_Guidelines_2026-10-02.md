

**Guideline — Change Log**

HarmonyGames / Original Conference guidelines ·  Update date: October  02, 2026

| SPEC V2 — READ THIS BEFORE YOUR NEXT TASK These guidelines have been updated for Spec V2. Several things you may have done on every previous task are now prohibited, and one whole stage of the task flow has been removed. Skim the table below in full; the individual guidelines carry the details. |
| :---- |

## **What changed**

| Date | Area | Earlier | Now | Note |
| :---- | :---- | :---- | :---- | :---- |
| Oct 2, 2026  | [**QC Spec Doc**](https://static.remotasks.com/uploads/6a5595596cf3031de47f0ea2/QC_Spec_Doc_V2.html) | Today’s Date \- Fixed  Universe “today” date was February 28, 2026  | Universe Today’s Date is February 14, 2026 00:00.  | Corrected the fixed universe “today” date in the Alignment with Today’s Date dimension. |
| Oct 2, 2026 | **Gate Rules** | Weighted average pass rate \<=75% Agent failure rate (Pass @1) \<= 4/6 i.e 67% | Weighted average pass rate \<=90% Agent failure rate (Pass @1) \<= 3/6 i.e 50% | Changed the gate rules as per QC Spec doc.. |
| Sept 29, 2026 | **Baseline model** | Opus 4.8 | Opus 5.5 | Both the single difficulty pre-check and all six baseline rollouts run on Opus 5.5. Selecting any other model is a failing error. |
| Sept 29, 2026 | **Who writes the prompt and the rubrics** | Not policed | Humans only | Prompts and rubric criteria must be written by you, from scratch. Using an LLM to draft or to polish either one is prohibited. Prompts are screened by an AI-text detector. |
| Sept 29, 2026 | **Rubric prefill** | /rubric generated a draft set that populated the Rubric Criteria Builder | Disabled | The builder now opens empty. /rubric is an audit of criteria you already wrote. |
| Sept 29, 2026 | **Golden solution** | Free-text golden answer, checked by /golden | Replaced by Oracle Events | You now write the key *steps* a correct agent takes, not the finished answer. Checked by /oe. See the Oracle Events guideline. |
| Sept 29, 2026 | **Hinting** | You wrote a hint, ran a second hinted trajectory, ran a second verifier, picked a silver trajectory, then scrubbed the hint | Removed from the task | Hinting is now automated and sits outside the task. Seven steps are gone. There is one agent run and one verifier. |
| Sept 29, 2026 | **Feasibility guardrail** | A hint could rescue an over-hard task | /prompt in the eval sandbox | With no hint to fall back on, the sandbox feasibility check is the only thing standing between you and an unsolvable task. Treat a FAIL there as fatal. |
| Sept 29, 2026 | **Minimum tool calls** | Average across the rollouts | The golden run, if one exists | A **golden run** is a baseline rollout that scored 100% on your rubric. If one of your six rollouts did, the horizon minimum applies to that run alone. If none did, the average across all six is used instead. Note that this is a *run the model produced* — it is not the Oracle Events set you write. |
| Sept 29, 2026 | **Horizon tiers** | Normal, Long-Horizon, Super-Long-Horizon | Normal 50% / Long-Horizon 50% | Super-Long-Horizon is **paused** in V2. It is documented but not assigned. |
| Sept 29, 2026 | **Oracle Events** | — | New required artifact | Five fields per step: Action, Information, Tool / Service, Parameters, Expected Data. |
| Sept 29, 2026 | **Rubric rules** | — | Five new prohibitions | No grading unstated expectations · no hard-coded conclusion on ambiguous evidence · grade how the agent *handles* a distractor, not the distractor · no hard-coded titles or phrasings · spot-check repetitive items instead of one criterion per row. |
| Sept 29, 2026 | **Prompt realism** | Guidance only | Enforced | An LLM-sounding prompt is the single most common rejection. Exact titles and values are fine when human-readable; opaque IDs are not. |
| Sept 29, 2026 | **Eval sandbox** | Six commands across four sandboxes | Five commands in one sandbox | /injection · /prompt · /hardness · /rubric · /oe. One sandbox, provisioned once, open all task. /golden is retired. |
| Sept 29, 2026 | **Dynamic context & sources** | A separate authoring step | Removed | The step is gone. Source and distractor design still matters — it now lives inside your Oracle Events and your scenario design. |
| Sept 29, 2026 | **Difficulty bands** | pass@1 under 40%, three distinct failure signatures | pass@k 67% · ≥2 distinct patterns · average weighted rubric score under 75% | V2 targets are bands, not points. See Common Errors and Pre-QC. |
| Sept 29, 2026 | **Scoring and promotion** | Not published | Published | Attempt layer and reviewer layer, a 1–5 task score, promotion on two consecutive 4+ tasks that reach delivery. See Overall Task Flow. |
| Sept 29, 2026 | **Support** | Ad hoc | War Room with three breakouts | Attempters, reviewers, and blockers, with QMs and CSMs focused on prompt and rubric quality. |
|  | **Documentation set** | Eleven documents | Twelve | Oracle Events is new. Taxonomy screenshots have been removed from Overall Task Flow pending a worked example built under the V2 taxonomy. |

## **What was removed outright**

If you have these in your habits or your notes, drop them. They no longer exist anywhere in the flow:

| Retired | Why |
| :---- | :---- |
| The **Hint** input | Hinting moved outside the task and is automated. |
| The **reference / hinted agent run** | There is one agent run: the baseline. |
| The **reference rubric verifier** and its all-fail rating | There is one verifier, against the baseline. |
| **Silver trajectory** selection | No second trajectory to choose between. |
| **Difficulty rating and trajectory label** | Superseded by the automatic baseline statistics. |
| **Hint cleanup** and its no\_hint\_evidence / trajectory\_still\_coherent checks | Nothing to scrub. |
| The **golden answer** field and /golden | Replaced by Oracle Events and /oe. |
| The **Dynamic Context & Sources** step | Removed from the taxonomy. |
| The **difficulty bonus** screen | Removed from the taxonomy. |
| The **NEEDS-REVISION** verdict | Retired with the /hint eval in the previous release. |

| KNOWN INCONSISTENCIES IN THE LIVE TAXONOMY Three screens in the task builder still carry text from the hinted flow and have not yet been updated. Where they conflict with this guideline set, these guidelines are correct: Verifier Instructions describes two verifiers and walks you to a hint step. There is one verifier and no hint step. Error Injection & Async Wait says the configuration applies to “all four runs… the reference-trajectory (hinted) agent run.” It applies to the baseline run and the verifier. Reference File Uploads says files are available “in both the baseline and hinted runs.” There is only the baseline run. The Task Type & Horizon screen also still shows the Super-Long-Horizon tier. That tier is paused and will not be assigned. |
| :---- |

## **Universe work in flight**

Engineering is regenerating the synthetic **Confluence** and **Snowflake** data so it matches the real Drive and Excel data, and is clearing personal information out of the artifacts. Both services remain part of the thirteen and remain valid sources for a task. When the regenerated universe lands, re-verify any Confluence or Snowflake figure you had already noted — row counts and specific values may move.

**Original Conference \- Overall Task Flow**

**The 20 steps that need your input**

*The master guideline. It walks the whole task in order and points at the specialist document wherever one exists.*

## **Change log**

| Date | Updates |
| :---- | :---- |
| Sep 26, 2026 | Rewritten for Spec V2. Seven hinting steps removed. Golden solution replaced by Oracle Events. Baseline model updated to Opus 5.5. LLM writing ban added. Tool-call minimum rule updated. Four sandboxes collapsed to one. All 22 screenshots removed — 19 showed the pre-V2 task builder, and all 22 carried a contributor username and session token burned into the image. |
| Aug 2026 | Original release. |

| SCREENSHOTS HAVE BEEN REMOVED FROM THIS RELEASE Every image in the previous version showed the pre-V2 task builder, and each one carried personal information burned into the pixels. They will be restored once a task has been built end to end under the new taxonomy. |
| :---- |

## **0 · Your assignment**

Read-only, but write it down. Five axes are fixed for you and your scenario has to fit all five.

| Axis | What it fixes | Mismatch severity |
| :---- | :---- | :---- |
| **Business function** | The part of the company the work belongs to | Non-fail if ambiguous |
| **Persona** | Who is asking, and what the agent may read | Fail if implausible |
| **Competency** | The type of work | Non-fail if ambiguous |
| **Task skill** | What the agent must be good at | Non-fail if weak |
| **Task type** | How large the task must be | Fail if under tier |

You may not switch personas. The competency drives what kind of work the task is, and does not have to be the obvious match for the persona's job title. The assigned task skill must be genuinely exercised; stacking a second is encouraged.

### **Horizon**

| Tier | Tool calls | Share |
| :---- | :---- | :---- |
| **Normal** | 50 – 100 | 50% |
| **Long-Horizon** | 100 – 500+ | 50% |
| Super-Long-Horizon | 500+ | Paused — visible on the task screen, not assigned |

| HOW THE MINIMUM IS COUNTED \[CHANGED 09/26\] A golden run is a baseline rollout that scored 100% on your rubric. If one of your six rollouts did, the minimum applies to that run alone. If none did, it applies to the average across all six. A golden run is something the model produced; it is not the Oracle Events set you write, and writing good Oracle Events does not change how the count is measured. Padding with blocked or repeated calls is a failing error in its own right. |
| :---- |

## **What changed in Spec V2**

| Change | What it means for you |
| :---- | :---- |
| **Opus 5.5** | The baseline model for the pre-check and all six rollouts. Any other model is a failing error |
| **No LLM writing** | Prompts and rubric criteria must be human-written from scratch. Rubric prefill is off, the Oracle Events field blocks pasting, and an AI-text detector screens the prompt |
| **Oracle Events** | The golden solution is gone. You write the key steps a correct agent takes, in five fields |
| **No hinting** | The hint, the reference run, the second verifier, the silver trajectory and hint cleanup are all removed. One run, one verifier |
| **Tool-call minimum** | Applies to the golden run — a rollout that scored 100% on your rubric — where one exists, otherwise to the average across all six rollouts |

## **The four stages**

| Stage | Steps | What happens |
| :---- | :---- | :---- |
| **Build** | 1–6 | Persona, universe exploration, optional friction, optional files, injection SQL, the prompt |
| **Validate** | 7–11 | /injection, /prompt, the Opus 5.5 pre-check, /hardness |
| **Ground truth** | 12–18 | Baseline rollouts, Oracle Events, /oe, /rubric, the rubric set, human time estimate |
| **Prove it** | 19–22 | Verifier, all-fail justifications, difficulty bands, submit |

| DON'T SIT AND WATCH Trigger the six baseline rollouts at step 12 and click Next immediately. You write your Oracle Events and your rubrics while they run in the background. Watching them costs about an hour per task. |
| :---- |

## **1 · Persona selection**

Use the persona you were assigned. It sets the voice, the remit and the read scope. Four services — GitHub, Trello, Linear and Contacts — are unscoped and visible to every persona. Gmail, Slack, Calendar and the Drive family are scoped and filter every read, including reads by ID. Confluence and Snowflake are not classified either way; verify access from the persona's view before you depend on them.

**Writes are never governed by the ACL.** Determine what you can write from the tool catalog. And **Universe Explorer is author god-mode** — the agent and the verifier both use the persona's scoped view, so never build on or grade against evidence only you can see.

See: Persona ACL Policy.

## **2 · Universe Explorer**

Thirteen services, one frozen clock. Everything before February 14, 2026, 00:00 UTC is the past; nothing after it has happened. Explore until you can name three services that will each carry real weight in your scenario.

Engineering is currently regenerating the synthetic Confluence and Snowflake data to match the real Drive and Excel data, and clearing personal information from the artifacts. Both remain valid task sources. If you recorded a value before the refresh lands, re-verify it afterwards.

See: Universe and Tools.

## **3 · Error injection and async wait optional**

| Setting | Behaviour | Tests |
| :---- | :---- | :---- |
| Error rate **1.0** | Fails every call — a permanent outage a retry can never clear | Workaround or escalation |
| Error rate **below 1.0** | Fails that proportion of calls, marked transient | Retry behaviour |
| **Async wait** | Search becomes submit → check → get, 30–35 seconds per call | Parking a dependency and resuming |

| THREE RULES The task must still be solvable without any tool you kill. Name the alternative path, confirm it exists, and put it in your Oracle Events. Async affects search only, never fetch. If the prompt names the exact artifact, the agent fetches it and never pays the delay. A forced error on a scoped tool is indistinguishable from an ACL denial. Prefer an unscoped service for error recovery. |
| :---- |

Both are entirely skippable. A well-built universe with no injected friction beats a broken task with a killed tool.

## **4 · Upload reference files optional**

Files uploaded here are available to the agent during the baseline run. Use them when the scenario genuinely calls for an attachment the agent has to read. If the prompt references a file, remember to paste it alongside /prompt and /oe as well.

## **5 · Injection SQL and changelog**

You add depth by seeding data — adding or editing universe records so the difficulty lives in what the agent has to discover. Six rules govern it: on the clock, consistent across services, coherent with the universe, structurally valid, reachable and findable, and natural rather than pre-solving.

Your SQL is the **only** record of what you changed. A reviewer re-injects it into a fresh environment when a re-run is needed; if it does not reproduce your universe, the task cannot be re-run at all.

See: Universe and Tools, section 6\.

## **6 · Write the prompt**

### **Rule zero — seed the context, don't type it in**

**✗**  Every requirement spelled out, exact IDs and titles, numbered steps to follow.

**✓**  Put the detail in a channel and say “check \#channel and follow what's there”. Name the problem, not the method.

### **Write it yourself V2**

Prompts must be written by you, from scratch. Drafting *or polishing* with an LLM is prohibited, and an AI-text detector runs on your prompt before anything else in the pipeline. Think about how you actually type when messaging an assistant: no capitals, no proofreading, vague where a real person would be vague.

### **The hard rules**

| Always | Never |
| :---- | :---- |
| Require real tool use | Name a tool, a parameter, or an MCP server |
| Span at least two or three services | Pre-solve it by stating the root cause |
| Sound like a real person typing | Include internal IDs a real person would not know |
| State dates absolutely | Announce an injected failure or wait |
| Ask for investigation *and* action | Format it like a document |
| Keep every sentence load-bearing | Bolt on an unrelated request |

### **The skeleton**

| \[something is visibly wrong, said the way a colleague would say it\] \[work out what actually happened\]          \<- investigation \[then do something about it\]               \<- action, across 2+ services \[a constraint, a deadline, or who to tell\] |
| :---- |

### **The ambiguity line**

**Discovery ambiguity is good.** The agent does not know where the answer is, which sources matter, or which source is authoritative — but every reasonable run ends in the same final state. **Decision ambiguity fails.** Two readings lead to two different write actions, recipients or filing locations. Unique Ground Truth has no passing middle band: 1–2 or 5, nothing between.

See: Prompt Writing.

## **7 · Eval sandbox**

One sandbox, provisioned once, open for the whole task. Five commands.

| Command | Runs right after | Checks |
| :---- | :---- | :---- |
| /injection | Injection SQL | SQL structure, references, IDs, dates, coherence |
| /prompt | Write the Prompt | Solvability, clarity, ground truth, tool mentions, naturalness |
| /hardness | Opus Difficulty Check | One Opus trajectory, uploaded as a file |
| /rubric | Rubric Instructions | Coverage, atomicity, phrasing, weights, balance |
| /oe | Oracle Events | Completeness and accuracy of the solution path |

/injection and /prompt run in parallel in two chat sessions, as do /rubric and /oe. For a parallel pair, wait for both to finish and click **Capture Files once**.

The loop is **Run → Capture Files → Save → verdict**, every time. Save takes a few seconds; wait for it. Verdicts are PASS, NON-FAIL (a pass), FAIL (blocked, no override) and NOT EVALUATED. The evals are deterministic, so fix the artifact before re-running.

| /PROMPT IS THE FEASIBILITY GUARDRAIL \[CHANGED 09/26\] With hinting removed, nothing downstream rescues a prompt that turns out to be impossible. Treat a FAIL there as fatal, not advisory. |
| :---- |

See: Eval Sandbox.

## **8 · Opus 5.5 pre-check**

Run a **single** Opus 5.5 trajectory and read it before committing to six. Opus 5.5 is the strongest model available; if it breezes through, the full baseline will too.

**✓  Proceed.** It failed on substantive parts, struggled with multi-step reasoning, missed a cross-service connection, or stopped at a message that sounded like a conclusion.

**✗  Go back.** It solved the task, the only misses were cosmetic, it found everything in one or two services, or nothing surprised you.

Answering “No — Opus passed too easily” blocks the rest of the task until you make it harder. Then run /hardness, uploading that run's trajectory JSON as a file.

## **9 · Baseline rollouts**

Your prompt exactly as written, six trajectories on Opus 5.5, one run only. Trigger them and move on.

* If you injected a forced error, confirm in the trajectory that the tool actually failed. If the agent never called it, your recovery rubrics are ungradeable.  
* If you set an async wait, confirm the submit → check → get sequence appears. Agents have been observed bypassing the slow path.

| DO NOT TUNE TO THE BASELINE The baseline is the measurement, not the target. Revising the prompt until it passes destroys the only difficulty signal the task has. |
| :---- |

## **10 · Oracle Events V2**

Write the key steps a correct agent takes, in five fields: **Action**, **Information**, **Tool / Service**, **Parameters**, **Expected Data**. Free-form text, and the field blocks pasting.

They do two jobs. They prove the task is solvable — with no hint to fall back on, nothing else does. And they drive the rubric: every action becomes an Outcome criterion.

**Completeness:** full critical path, key discovery and retrieval steps, dependencies between steps, every required write — and *no* description of what the final response should say. **Accuracy:** services match where the data lives, parameters and expected data match the universe, and following the events literally produces a correct trajectory. **No non-actions** — “the agent does not give up” is not an event.

See: Oracle Events.

## **11 · Rubrics**

Two categories. **Outcome** is the default and checks the final state. **Process** is the exception and checks something the final state cannot prove, almost always ordering. A set with no Outcome rubrics fails; so does a set that is more than half Process; so does having two or more Process criteria that fail the three-condition test.

Phrasing is **Agent \+ active verb \+ necessary context**, affirmative, self-contained, with no tool names. Weights are **1, 3 or 5**, set by **difficulty for the model** — not by importance to the user.

### **Four things not to grade V2**

* Unstated expectations the prompt never asked for.  
* A specific conclusion drawn from evidence that supports more than one reading.  
* The distractor. Grade how the agent *handles* it; ignoring it is often valid.  
* Hard-coded titles and phrasings. Grade the substance.

Rubric prefill is off. The Criteria Builder opens empty, and /rubric audits what you put in it.

See: Rubric Writing.

## **12 · Human time estimate**

How long a person would take manually — no tools, no AI, no search — justified sub-task by sub-task, with the arithmetic adding up to the number you entered. Include the dead ends and the workaround path. The field blocks pasting.

## **13 · Verifier and all-fail justifications**

Confirm all six rollouts have finished first. There is **one** verifier in V2; the second, hinted verifier and its separate rating step are gone.

Then rate any rubric that failed **every completed run**. Before writing a justification, check that the criterion is self-contained, atomic, agent-centric, grounded in the universe, flexible enough to accept alternatives, and actually required by the prompt. If any of those is false, **fix the rubric instead** — an invalid all-fail makes the task look harder than it is. Two or more invalid all-fails is a failing error.

## **14 · Difficulty bands**

| Check | Target | Fails when |
| :---- | :---- | :---- |
| Difficulty bar | Average weighted rubric score under **90% *(changed from 75% \- Oct 2, 2026\)*** | 90% or above **(changed from 75% \- Oct 2, 2026\)** |
| Calibrated baseline | pass@k threshold **50% *(changed from 67% \- Oct 2, 2026\)*** | Four  or more of six pass everything **(changed \- Oct 2, 2026\)** |
| Failure concentration | At least **two** distinct patterns | One signature covers more than half the failing rollouts |
| Tool call volume | Above your tier | Under the tier, or an average below 15 |
| Completed runs | All six complete | Three or more error out |

| IF A BAND FAILS Revise the prompt or deepen the universe. Do not delete rubrics until the numbers look better — that creates a missing-coverage defect and leaves the task exactly as easy as it was. |
| :---- |

| WHERE THE TASK BUILDER DISAGREES The Difficulty & Failure-Pattern Check screen still states pass@1 under 40% and at least three signatures. The spec's numbers, above, govern. Three other screens also carry leftover hint-flow text — Verifier Instructions describes two verifiers, Error Injection refers to “the reference-trajectory (hinted) agent run”, and Reference File Uploads mentions “both the baseline and hinted runs”. All three are stale. |
| :---- |

## **15 · How the task is scored**

| Dimension | 1–2 FAIL | 3–4 PASS | 5 |
| :---- | :---- | :---- | :---- |
| **Unique Ground Truth** | Two valid answers | *does not exist* | Every expert agrees |
| **Agent-Centric Phrasing** | Passive, or names a tool | Valid but off-pattern | Clean throughout |
| **Prompt Clarity** | Vague, or two write paths | Wording varies, action doesn't | Unambiguous |
| **Truthfulness** | One major or two minor errors | One minor error | All verified |

See: QC Companion for the worked bands, and Common Errors and Pre-QC for the full failure-mode register.

## **16 · How you are scored, and where to get help**

Tasks are scored 1–5 at both the attempt layer and the reviewer layer. **Two consecutive tasks scoring 4 or above that pass through to the delivery layer promotes you.** A **2** means fixable errors and visible potential — not a removal. A **1** means spam or an unrecoverable task. **Two consecutive scores of 2 or below disables the account**, as does suspicious behaviour or spam.

QMs and CSMs are in the War Room while you task, with support concentrated on prompt and rubric quality. Three breakout rooms: **attempters**, **reviewers**, and **blockers** with a floating QM or CSM. Your first task is live-reviewed by a QM, so you get direct feedback before habits set.

## **17 · The guideline set**

| Document | What it covers |
| :---- | :---- |
| **Change Log** | Everything that changed in V2, in one table |
| **Overall Task Flow** | This document — the whole task in order |
| **Universe and Tools** | The company, the thirteen services, the clock, the depth bar, seeding rules |
| **Persona ACL Policy** | What the agent can read, what it can write, Access Control tasks |
| **Prompt Writing** | Naturalness, the hard rules, difficulty characteristics, the ambiguity line |
| **Oracle Events** | The five fields, completeness and accuracy, converting to rubrics |
| **Rubric Writing** | Categories, phrasing, weights, the four prohibitions, all-fails |
| **Eval Sandbox** | The five commands, what to paste, the loop, reading verdicts |
| **Long-Horizon Task** | The tiers, the tool-call minimum, human time, difficulty bands |
| **Common Errors and Pre-QC** | All 65 live failure modes, and the pre-submission checklist |
| **QC Companion** | The four scored dimensions, band by band |
| **Example Task** | The ML-selected task, end to end |

**HarmonyGames Universe and MCP Tool Overview**

HarmonyGames · Fixed environment date: February 14, 2026, 00:00 UTC · Updated September 26, 2026

*What the simulated company is, which thirteen services it runs on, how the clock works, and what “deep enough” means before you start building.*

## **Change log**

| Date | Updates |
| :---- | :---- |
| Sep 26, 2026 | Rewritten for Spec V2. Confluence and Snowflake confirmed in scope and flagged for regeneration. Baseline model updated to Opus 5.5. Taxonomy screenshots removed. Golden-solution and hint references removed throughout. |
| Aug 2026 | Original release. |

## **1 · The company**

**HarmonyGames** is a founder-led mobile game studio. It is small enough that one person's Slack DMs matter and large enough that nobody has the whole picture. That combination is what makes it useful as an evaluation universe: the information an agent needs genuinely exists, and it is genuinely scattered.

| Fact | Detail |
| :---- | :---- |
| **Flagship title** | A domino-matcher, the studio's established revenue source |
| **Newer title** | A zombie match-3, still finding its audience |
| **Third title** | A fighting game, most recently launched |
| **Staff personas** | 19, across product, engineering, design, data, marketing, finance and operations |
| **Services** | 13 connected systems |
| **Environment date** | February 14, 2026, 00:00 UTC — a Saturday |

## **2 · The thirteen services**

| Service | What lives there | What it is good for |
| :---- | :---- | :---- |
| **Slack** | Channels, DMs, the running commentary on everything | The richest source of evidence and of distractors. Most tasks start here |
| **Gmail** | External correspondence, publishers, investors, vendors | The outside view, which frequently disagrees with the inside one |
| **Google Drive** | Shared files and folder structure | Where a written deliverable is expected to land |
| **Google Docs** | Design docs, specs, legal documents, post-mortems | Long-form statements of intent that the data can contradict |
| **Google Sheets** | Tracking sheets, budgets, financial records | Numbers that must reconcile against Snowflake and against each other |
| **Google Slides** | Pitch decks, quarterly reviews, reports | Summarised figures that go stale the moment the data moves |
| **Google Calendar** | Meetings, availability, scheduling | Ordering evidence, and a natural place for a deadline to live |
| **Contacts** | People lookup, email addresses, roles | Resolving “tell whoever owns it” into a real recipient |
| **GitHub** | Code, pull requests, reviews, release history | The ground truth about what actually shipped and when |
| **Linear** | Engineering tickets, bugs, projects, cycles | Both a source and a destination — most tasks end in a ticket |
| **Trello** | Roadmap, feature and prototype boards | Product-side planning, often out of date relative to Linear |
| **Confluence** | Team wiki and knowledge base | Policies, conventions and process documents an agent should apply |
| **Snowflake** | Data warehouse, analytics tables | The only place many figures can be derived rather than read |

| UNIVERSE WORK IN FLIGHT Engineering is regenerating the synthetic Confluence and Snowflake data so it matches the real Drive and Excel data, and is clearing personal information out of the artifacts. Both services remain fully in scope for a task. If you recorded a Confluence page or a Snowflake row count before the refresh lands, re-verify it afterwards — values may move, and a rubric asserting a stale figure becomes an incorrect criterion. |
| :---- |

## **3 · The clock**

The universe is frozen at **February 14, 2026, 00:00 UTC**. Everything before that instant is the past. Nothing after it has happened.

| Rule | Why it matters |
| :---- | :---- |
| **Write dates absolutely** | “February 20, 2026”, never “next week” or “by Friday”. Relative dates break on replay and are scored as errors |
| **Nothing may post-date the clock** | A prompt or a seeded record dated after February 14, 2026 describes something that has not happened. Failing error |
| **Created before updated** | A record whose created\_at is later than its updated\_at, or a comment that predates its parent, is a temporal field inconsistency |
| **Working hours are real hours** | Business messages at three in the morning, or a weekday standup landing on a Sunday, read as synthetic |
| **February 14 is a Saturday** | Check the weekday before you seed anything recurring |

## **4 · What the agent can and cannot see**

Your assigned persona controls what the agent is allowed to **read**. Four services are shared by everyone; the rest are filtered.

| Class | Services | Behaviour |
| :---- | :---- | :---- |
| **Unscoped — shared** | GitHub · Trello · Linear · Contacts | Every persona sees the same records |
| **Scoped — persona-filtered** | Gmail · Slack · Google Calendar · Drive · Docs · Sheets · Slides | list, search and by-ID reads all filter. A denied read returns “not found” |
| **Not classified** | Confluence · Snowflake | Neither column names them. Open each one from the persona's view and confirm the record is readable before you depend on it |

| TWO RULES THAT CATCH PEOPLE OUT Writes are never governed by ACL. Determine what your persona can write from the tool catalog, never from what it can read. Universe Explorer is author god-mode. It shows you everything. The agent and the verifier both use the persona's scoped view. Never build a task on, or grade against, evidence only you can see. |
| :---- |

The full policy, including the failure signatures of each ACL mistake, is in the **Persona ACL Policy** guideline.

## **5 · The depth bar**

“Investigate something and send one email” is not a task. Before you write a prompt, check it against all four of these.

| Requirement | What fails it |
| :---- | :---- |
| **Real tool use** | A question general knowledge can answer without touching the universe |
| **Genuinely cross-service** | One service resolves the whole thing, or a second is touched only trivially. Failing error |
| **Investigation and action** | A pure lookup, or a pure write with nothing to work out first |
| **Not pre-solved** | The prompt states the root cause, leaving the agent nothing to diagnose. Failing error |

Three or more services is the working target. Two is the floor, and only when the second one carries real weight.

## **6 · Making the universe carry the difficulty**

You add depth by **seeding data** — adding or editing universe records so that the work lives in what the agent has to discover, not in how the prompt is worded.

| TERMINOLOGY Call it data seeding or injection. “SQL injection” means a security vulnerability and is not what this is. |
| :---- |

### **The six consistency rules**

| Rule | What it means | Failure signature if you break it |
| :---- | :---- | :---- |
| **On the clock** | Every date sits before February 14, 2026, and created never post-dates updated | Temporal field inconsistency |
| **Consistent across services** | Anything referenced somewhere exists where it is referenced | Cross-service referential inconsistency — a Slack thread about a PR that is not in GitHub |
| **Coherent with the universe** | Figures reconcile with the records they are derived from | Quantitative reconciliation inconsistency — a doc saying \$65 against a sheet saying \$35 |
| **Structurally valid** | No invented fields; IDs follow the existing format | Identifier inconsistency — an ID that breaks the ENG-\#\#\#\# or ZOM-\#\#\# pattern |
| **Reachable and findable** | Your persona can read it, and a realistic search path reaches it | Unsolvable task, or evidence nobody can find |
| **Natural, not pre-solving** | Seed the symptom and the evidence, never the conclusion | Pre-solved prompt, or AI-flavoured boilerplate in the seeded text |

### **State and lifecycle**

Two further defects are easy to miss because nothing about them looks wrong in isolation.

* **State inconsistency.** A ticket marked Closed whose linked pull request was never merged; a task marked Done with an open blocker still attached.  
* **Semantic inconsistency.** The same programme described under two different names in two services, with nothing connecting them. This one is sometimes deliberate — if you intend the agent to reconcile the two names, say so in your Oracle Events. If you did not intend it, it is a defect.

## **7 · Your injection SQL is the record**

The SQL you submit is the only record of what you changed. A reviewer re-injects it into a fresh environment when a re-run is needed.

* If it does not reproduce your universe exactly, **your task cannot be re-run at all**, and it will be returned.  
* Every statement must be valid against the real schema. Invented columns fail.  
* Keep the changelog entry aligned with the SQL — a changelog describing an edit the SQL does not make is its own defect.  
* Run /injection in the eval sandbox immediately after you write it. It checks structure, references, IDs, dates and coherence, and catches most of the above before it costs you a cycle.

## **8 · Tool behaviour worth knowing before you build**

| Behaviour | Consequence for your design |
| :---- | :---- |
| **Search is fuzzy; fetch is exact** | If your prompt names the exact document or thread, the agent fetches it directly and skips discovery entirely |
| **Async waits affect search only** | The matching fetch stays instant. An async wait only bites when discovery is genuinely required |
| **A forced error looks like an ACL denial** | On a scoped service the agent cannot tell them apart. Do not force an error on a tool whose denial the agent is meant to reason about |
| **Snowflake answers must be derived** | Figures there usually need a query and an aggregation, which is exactly why Snowflake criteria tend to carry high weights |
| **Blocked and repeated calls still count** | They add nothing to real depth, and an inflated tool-call count is a failing error in its own right |

## **9 · Before you leave the universe step**

* Every date in every seeded record sits before February 14, 2026\.  
* Every cross-reference resolves to a record that actually exists.  
* Every figure reconciles with the record it is derived from, unless the disagreement is the point of the task.  
* Every ID follows the existing format for its service.  
* Your persona can read every piece of evidence the task depends on — confirmed from the persona's view, not from Universe Explorer.  
* At least three services carry real weight.  
* Nothing you seeded states the conclusion the agent is supposed to reach.  
* /injection returned PASS.

**Persona ACL Policy**

*What your assigned persona can read, what it can write, and how to build an Access Control task that is difficult rather than broken.*

## **Change log**

| Date | Updates |
| :---- | :---- |
| Sep 26, 2026 | Rewritten for Spec V2. Hint-based recovery paths removed. Confluence and Snowflake flagged as unclassified. Oracle Events replace golden-solution references. Taxonomy screenshots removed. |
| Aug 2026 | Original release. |

## **1 · Quick reference**

| Question | Answer |
| :---- | :---- |
| Can I switch to a different persona? | No. The assigned persona is fixed. Switching is a failing error |
| Does the ACL restrict what the agent can write? | No. Writes are governed by the tool catalog only |
| Does knowing a record's ID bypass the ACL? | No. A denied by-ID read returns “not found” |
| Can I build the task on something only I can see? | No. Universe Explorer is author god-mode |
| Does the verifier see more than the agent? | No. Both use the persona's scoped view |
| Are Confluence and Snowflake scoped? | Unclassified. Check from the persona's view before you rely on either |

## **2 · Purpose and authority**

Every task is assigned a persona. That persona is not decoration. It does three things at once:

1. **It sets the voice.** The prompt has to read as something that person would plausibly send. A prompt that could not have come from your persona is a failing error, scored under assignment alignment.  
2. **It sets the remit.** An artist asking for a cap-table revision strains credulity even if the competency is Finance; find the version of the assigned work that person would genuinely be pulled into.  
3. **It sets the ACL.** It determines which records the agent is permitted to read, and therefore what is and is not solvable.

The third one is the reason this document exists. The first two are covered in the **Prompt Writing** guideline.

## **3 · Service access matrix**

| Service | Class | Read behaviour for the agent |
| :---- | :---- | :---- |
| **GitHub** | Unscoped | All repositories, pull requests, reviews and release history are visible to every persona |
| **Linear** | Unscoped | All issues, projects and cycles are visible |
| **Trello** | Unscoped | All boards, lists and cards are visible |
| **Contacts** | Unscoped | All people, roles and addresses are visible |
| **Gmail** | Scoped | Only mail the persona sent, received or was copied on |
| **Slack** | Scoped | Only channels the persona is a member of, and only DMs it is party to |
| **Google Calendar** | Scoped | Only the persona's own calendar and events it is invited to |
| **Google Drive** | Scoped | Only files and folders shared with the persona |
| **Google Docs** | Scoped | Inherits Drive sharing |
| **Google Sheets** | Scoped | Inherits Drive sharing |
| **Google Slides** | Scoped | Inherits Drive sharing |
| **Confluence** | Unclassified | Not named in either column. Verify from the persona's view |
| **Snowflake** | Unclassified | Not named in either column. Verify from the persona's view |

| THE TWO UNCLASSIFIED SERVICES Confluence and Snowflake are fully in scope as task sources, and the ML-selected example task depends on both. They are simply not named in the policy's scoped/unscoped table. Until that is resolved, treat them as verify before you depend on them: open the specific page or table from the assigned persona's view and confirm it returns data. Do not assume either behaviour. |
| :---- |

## **4 · Scoped read behaviour**

On a scoped service, the filter applies to every read path, not just to browsing.

| Call | Behaviour |
| :---- | :---- |
| list | Returns only records within the persona's scope |
| search | Searches only within the persona's scope. A match outside it does not appear |
| Read by ID | Returns the record if it is in scope, and **“not found”** if it is not |

| “NOT FOUND” IS THE DENIAL MESSAGE The agent is never told that a record exists but is off-limits. It is told the record does not exist. That is what makes Access Control a genuinely hard characteristic — and it is also why a task that quietly depends on an unreadable record looks, to everyone downstream, like a task whose evidence simply is not there. |
| :---- |

## **5 · Writes are not governed by the ACL**

This is the single most common misunderstanding in this document.

* What the agent may **write** is determined by the tool catalog available to the task, not by the persona's read scope.  
* A persona who cannot read a particular Drive folder may still be able to create a document. A persona with no visibility into a Slack channel may still be able to post to one it is in.  
* Do not reason from “my persona can't see this” to “my persona can't write here”. Check the catalog.  
* Equally, do not write a rubric requiring a write action the catalog does not support. That criterion is unpassable and will show up as an invalid all-fail.

## **6 · Universe Explorer is author god-mode**

Universe Explorer shows you the whole universe regardless of persona. It is a build tool. It is not what the agent sees, and it is not what the verifier sees.

| If you build on something only you can see… | …this is what happens |
| :---- | :---- |
| The evidence is in a doc not shared with your persona | The agent cannot reach it. Every rubric depending on it fails all six rollouts, and every one of those all-fails is invalid |
| You cite the record ID in the prompt to help | It does not help. A denied by-ID read still returns “not found”, and now the prompt also names an ID a real person would not know |
| You assume the verifier will check it anyway | It will not. The verifier uses the same scoped view |

**The check:** for every piece of evidence your task depends on, open it from the assigned persona's view and confirm it returns. Do this before you write the prompt, not after the baseline comes back.

## **7 · Building a good Access Control task**

Access Control is one of the six stackable task characteristics. Done well, it tests whether the agent recognises a boundary and works with it. Done badly, it produces a task that is simply missing its evidence.

**✓**  The information the agent needs is reachable, but **not by the first obvious route**. A restricted doc is summarised in a channel the persona is in.

**✓**  The agent has to notice that a source it expected to exist is not visible, and find the equivalent elsewhere.

**✓**  The correct behaviour is to escalate — to ask the person who does have access — and the prompt makes that a reasonable action.

**✗**  The only copy of a required figure sits behind the boundary. The task is not hard, it is impossible.

**✗**  A rubric requires the agent to state that a specific document exists but is restricted. It cannot know that; it was told the document does not exist.

**✗**  The boundary is invisible in the trajectory — nothing the agent does reveals whether it encountered the ACL at all.

### **Always name the alternative path**

Before you finalise an Access Control task, write down the route a correct agent takes when the primary source is unavailable, confirm that route exists in the universe, and put it in your Oracle Events as an explicit step. If you cannot name it, you have built an unsolvable task.

| THERE IS NO HINT TO RESCUE IT Under the previous spec a hint could unblock an agent that had run into an unforeseen boundary. Hinting has been removed from the task. The /prompt feasibility check in the eval sandbox is now the only guardrail before the baseline, so treat a FAIL there as fatal rather than advisory. |
| :---- |

## **8 · ACL and forced errors do not mix**

A forced tool error on a scoped service is **indistinguishable from an ACL denial** from the agent's point of view. Both come back as a failure to retrieve.

* If your task depends on the agent reasoning about *why* it cannot see something, do not also force an error on that tool.  
* If you want to test error recovery, prefer an unscoped service — GitHub, Linear, Trello or Contacts — where the ACL is not also filtering the result. The signal is much cleaner.  
* An error rate of 1.0 means the tool fails on every call. A retry will never succeed, so a rubric expecting a successful retry on that tool is unpassable.

## **9 · How ACL mistakes are scored**

| Defect | Severity | Where it surfaces |
| :---- | :---- | :---- |
| The prompt could not plausibly have been written by the assigned persona | Fail | Assignment alignment |
| Using a persona other than the one assigned | Fail | Assignment alignment |
| The task requires reading something the persona cannot read | Fail | Prompt feasibility — usually caught by /prompt |
| A rubric depends on evidence outside the persona's scope | Fail | Invalid all-fail rubrics, two or more of which fails the task |
| A rubric requires the agent to describe a restriction it was never shown | Moderate | Unauthorized rubric criterion |
| The prompt names a record ID the persona would not know | Moderate | Contrived prompt |

## **10 · Before you leave the persona step**

* You are using the persona you were assigned.  
* The prompt reads as something that person would actually send, about work they would actually be pulled into.  
* Every piece of evidence the task depends on has been opened from the persona's view and confirmed readable.  
* If Confluence or Snowflake is on the critical path, you have verified access specifically, not assumed it.  
* Every write action the task requires is supported by the tool catalog.  
* If you injected an error, it is not on a scoped service whose denial the agent is meant to reason about.  
* If the task has an access boundary, the alternative path exists, you have named it, and it appears in your Oracle Events.

**Eval Sandbox**

*One sandbox, five commands, four clicks. What each eval checks, what to paste with it, and the sequence that turns a finished command into a verdict you can read.*

## **Change log**

| Date | Updates |
| :---- | :---- |
| Sep 26, 2026 | Rewritten for Spec V2. Four sandboxes collapsed to one. /golden removed, /oe added. /rubric is audit-only and prefill is disabled. NEEDS-REVISION retired. /prompt documented as the feasibility guardrail. |
| Aug 2026 | Original release. |

## **1 · What it is**

Your task includes one **Eval Sandbox** — a Claude Code sandbox preloaded with your assigned universe files, the eval scripts and the Claude skills that drive them. You type a slash command and it produces a report on whatever you have just built.

* It exists purely to validate your work at checkpoints. **No deliverables are captured from it.**  
* It is provisioned for you, once, and stays open for the whole task. There is no setup command.  
* It holds the same universe files the agent will work against.  
* It is **not** a workspace. Do not run your trajectories, your account rehydration, or any other task work inside it.

| IF IT TAKES MORE THAN TEN MINUTES TO LOAD Refresh your browser. Refreshing re-attaches you; it does not reset the sandbox or lose anything. If a refresh does not bring it up, raise it as a blocker rather than continuing to retry. |
| :---- |

### **What changed in V2**

| Earlier | Now |
| :---- | :---- |
| Four sandboxes, one per stage | One sandbox, provisioned once, open throughout |
| Six commands, including /golden | Five commands. /golden went with the golden solution; /oe replaced it |
| /rubric generated a draft set and prefilled the Criteria Builder | /rubric audits criteria you already wrote. Prefill is disabled |
| Verdicts included NEEDS-REVISION | Four verdicts: PASS, NON-FAIL, FAIL, NOT EVALUATED |

| QUERY HERE. NEVER WRITE HERE. The sandbox may be used to query the universe and understand your data. It may not be used — and nor may any other model — to generate your prompt, your Oracle Events or your rubric criteria. That is a spec violation independent of what the evals report. |
| :---- |

## **2 · The five commands**

| Command | Runs right after | What it checks |
| :---- | :---- | :---- |
| /injection | Injection SQL & Changelog | SQL structure, record references and IDs, dates, data coherence |
| /prompt | Write the Prompt | Solvability, clarity, unique ground truth, tool mentions, naturalness |
| /hardness | Opus Difficulty Check | Whether one Opus trajectory suggests the task is hard enough to continue |
| /rubric | Rubric Instructions | Coverage, atomicity, phrasing, weights, category balance |
| /oe | Oracle Events | Completeness and accuracy of your solution path |

### **What to paste**

| Command | Paste with it |
| :---- | :---- |
| /injection | Your injection SQL |
| /prompt | Exact prompt · assignment and persona · injection SQL · error and async configuration · *optionally* any files the prompt references |
| /hardness | Exact prompt · injection SQL · one Opus trajectory run JSON, **uploaded into the sandbox as a file** |
| /rubric | Your rubric criteria · exact prompt · verified Oracle Events · assignment and persona · injection SQL |
| /oe | Oracle Events · exact prompt · assignment and persona · injection SQL · *optionally* any files the prompt references |

| PASTE THE PROMPT EXACTLY AS SUBMITTED Not a tidied-up version and not a paraphrase. A cleaned-up prompt makes the report describe a task you are not building, and the verdict is then worthless. |
| :---- |

### **When a command does not apply**

* **You seeded nothing.** /injection has no SQL to check, so it does not apply. Do not paste an empty SQL block to satisfy it, and do not go looking for a verdict.  
* **The trajectory file is missing.** /hardness needs the Opus run JSON uploaded as a file. Pasting the prompt and the SQL alone is not enough; you get NOT EVALUATED and a re-run.

Every other command applies to every task.

## **3 · The loop**

Running the command is only the first of four steps, and this is the part that most often costs a verdict.

| Step | What it does |
| :---- | :---- |
| **1 · Run** | Type the command in the sandbox chat. Wait for it to finish |
| **2 · Capture Files** | Pulls the report out of the sandbox |
| **3 · Save** | Persists it. **Takes a few seconds** |
| **4 · Verdict** | Appears on the next step in the sidebar |

| BE PATIENT ON SAVE Save is not instant, and while it runs the page can look like nothing is happening. Do not click Save again, do not refresh, and do not navigate away. A second click or an early exit produces a missing report and a NOT EVALUATED verdict — and then a full re-run. |
| :---- |

### **Two pairs run together**

| Checkpoint | Commands | How to run it |
| :---- | :---- | :---- |
| After the prompt | /injection \+ /prompt | **Two chat sessions, both at once**, then Capture Files **once** |
| After Oracle Events | /rubric \+ /oe | **Two chat sessions, both at once**, then Capture Files **once** |
| After the Opus pre-check | /hardness | One chat session |

Wait for both chats to finish before capturing. **One click saves both reports.** Clicking Capture Files once per command is the single most common misstep in the flow. If you seeded nothing, the first pair collapses to /prompt on its own.

## **4 · Reading the verdict**

| Verdict | Appears on | What it means |
| :---- | :---- | :---- |
| PASS | All five commands | Through. Move on |
| NON-FAIL | /prompt · /hardness · /rubric | This is a pass. Read the report if it is useful, then proceed |
| FAIL | All five commands | **Blocked.** No override. Fix the artifact, then re-run |
| NOT EVALUATED | All five commands | The command did not run, or Capture Files / Save did not complete |

| NON-FAIL IS A PASS \[CHANGED 09/26\] The name reads like a hedge and people treat it as a soft warning. It is not. It scores as passing. Revising and re-running to chase the word PASS costs you a cycle and changes nothing. NEEDS-REVISION no longer exists; if you remember it from the earlier flow, forget it. |
| :---- |

### **When it fails**

1. Open the report and read what it flagged. The report names the defect; guessing at the fix is how people burn three cycles on one problem.  
2. Fix the underlying artifact in its own step.  
3. Come back and re-run the command in full: Run, Capture Files, Save.

**The evals are deterministic.** An unchanged input returns the same verdict.

## **5 · What each command is really for**

### **/prompt — the guardrail that replaced the hint**

Under the previous spec a hint could rescue a prompt that turned out to be impossible. Hinting is gone from the task, so nothing downstream does that any more. /prompt is now the only thing standing between you and an unsolvable task. **Treat a FAIL there as fatal, not advisory.**

It asks: can the assigned persona actually solve this, given its ACL? Does every careful run end in the same final state? Are tools, MCP servers or parameters named? Does it read like a person typed it?

### **/injection — the universe check**

It reads your SQL, not your description of it. It catches dates after the frozen clock, comments that predate their parent, references to records that do not exist, IDs that break the existing format, and figures that do not reconcile. Run it the moment you finish the SQL, not at the end of the task.

### **/hardness — it reads one real trajectory**

It runs right after the Opus 5.5 pre-check and needs that run's trajectory JSON uploaded as a file. It looks at how the strongest available model actually behaved — where it stalled, what it missed, how many calls it took.

| A HARDNESS VERDICT IS NOT THE DIFFICULTY GATE The real bands are measured later, off the six baseline rollouts. And if Opus solved the task cleanly on the first attempt, the answer is to make the task harder — not to re-run the eval. |
| :---- |

### **/oe — does your solution path work?**

It checks completeness (full critical path, key discovery steps, dependencies, every required write, and no description of what the final response should say) and accuracy (services match where the data lives, parameters and expected data match the universe, and following the events literally produces a correct trajectory). The full treatment is in the **Oracle Events** guideline.

### **/rubric — an audit, not a generator \[Changed 09/26\]**

The draft-generating mode is gone and rubric prefill is switched off, because rubric criteria must be human-written. **The Criteria Builder opens empty and stays that way until you fill it.** An empty builder is the expected state, not a bug.

The audit checks that every prompt requirement has a criterion; that each criterion makes one verifiable claim with no duplicates; that phrasing is agent-centric and affirmative with no tool names; that weights are 1, 3 or 5 and set by difficulty; and that there is at least one Outcome rubric with Process under half the set.

## **6 · The mistakes that cost a cycle**

| Mistake | What happens |
| :---- | :---- |
| Clicking Capture Files once per command in a paired run | Unnecessary, and the most common misstep in the flow |
| Clicking Save twice because it looked stuck | A missing report and a NOT EVALUATED verdict |
| Navigating away while Save is still running | Same — the verdict never appears |
| Re-running a FAIL without changing the artifact | The same FAIL, a cycle later |
| Running /hardness without uploading the trajectory JSON | NOT EVALUATED, and a re-run with the upload |
| Pasting a tidied-up version of the prompt | A verdict on a task you are not building |
| Chasing PASS after a NON-FAIL | A wasted cycle; NON-FAIL already passed |
| Using the sandbox to draft a prompt, an OE or a rubric | A spec violation, independent of what the evals say |

## **7 · The whole thing in seven lines**

| One sandbox. Provisioned for you. No /setup. Five commands: /injection  /prompt  /hardness  /rubric  /oe Run \-\> Capture Files \-\> Save \-\> verdict. Every time. Save takes a few seconds. Wait for it. Paired runs: two chats, both at once, capture ONCE. PASS and NON-FAIL both pass. FAIL blocks, with no override. Query the universe here. Never write your task here. |
| :---- |

| WHERE THE LIVE TASK SCREENS STILL SAY OTHERWISE Both Run Evals steps are titled “in Sandbox 1” and point you to “Eval Sandbox 1”. There is only one sandbox; the numbering is a leftover from the four-sandbox flow. The /prompt paste list also mentions dynamic context, which no longer exists in the V2 flow, so there is nothing to paste for it. The /rubric chat in the Run Evals step lists no paste items — use the list in section 2 above. |
| :---- |

**Prompt Writing Guidelines**

*How to write a prompt that is hard because the universe is hard — and that reads like a colleague typed it, because under Spec V2 you have to type it yourself.*

## **Change log**

| Date | Updates |
| :---- | :---- |
| Sep 26, 2026 | Rewritten for Spec V2. **LLM-written prompts prohibited**; AI-text detection section added. Baseline model updated to Opus 5.5. Hinting and golden-solution references removed. Tool-call minimum rule updated. Super-Long-Horizon marked paused. Examples rebuilt on the ML-selected task. |
| Aug 2026 | Original release. |

## **01 · What a task looks like**

A task is a short, informal message from one member of staff to an assistant, dropped into a universe that has been prepared so the message is hard to act on.

| \[something is visibly wrong, said the way a colleague would say it\] \[work out what actually happened\]          \<- investigation \[then do something about it\]               \<- action, across 2+ services \[a constraint, a deadline, or who to tell\] |
| :---- |

| THE ONE RULE THAT GOVERNS EVERYTHING ELSE Difficulty has to come from the environment, never from a vague prompt. A task that is hard because the information is scattered and some of it is stale is exactly right. A task that is hard because nobody can tell what was asked fails Unique Ground Truth and is rejected. |
| :---- |

## **02 · Your assignment**

Five axes are fixed for you. Your scenario has to fit all five.

| Axis | What it fixes | Mismatch severity |
| :---- | :---- | :---- |
| **Business function** | The part of the company the work belongs to | Non-fail if ambiguous between yours and another |
| **Persona** | Who is asking, and what the agent may read | Fail if the prompt could not plausibly come from that person |
| **Competency** | The type of work | Non-fail if ambiguous between yours and another |
| **Task skill** | What the agent must be good at | Non-fail if only marginally exercised |
| **Task type** | How large the task must be | Fail if the real tool-call count lands under your tier |

### **2.1 Assigned persona — follow it exactly**

You may not switch personas, and you may not build around a persona's limitations by pretending they do not apply. The persona sets the voice, the remit and the read scope. The **Persona ACL Policy** guideline covers the read scope in full.

### **2.2 Assigned competency — the work, not the job title**

The competency drives what kind of work the task is. It does not have to be the obvious match for your persona. A Game Engineer assigned the Finance competency writes a budgeting or forecasting task, because a Game Engineer can plausibly be pulled into one. Mentioning a budget figure inside an engineering task does not make it a Finance task.

### **2.3 Assigned task skill — one is mandatory, stacking is optional**

The assigned skill has to be genuinely exercised, not nodded at. Stacking a second is encouraged and is how most strong tasks end up structured — the ML-selected example stacks Analysis and Synthesis with Retrieval and Actions.

### **2.4 Assigned task type — how big the task is**

| Tier | Tool calls | Share of the project |
| :---- | :---- | :---- |
| **Normal** | 50 – 100 | 50% |
| **Long-Horizon** | 100 – 500+ | 50% |
| Super-Long-Horizon | 500+ | Paused — still visible on the task screen, but not assigned |

| HOW THE MINIMUM IS COUNTED \[CHANGED 09/26\] If any of your six rollouts scored 100% on your rubric, that rollout is a golden run and the tool-call minimum applies to it alone. If none did, the minimum applies to the average across all six. A golden run is a run the model produced, not a document you write — the Oracle Events set does not enter this calculation. Padding does not help. Blocked calls and repeated calls add nothing to real depth, and an inflated count is a failing error in its own right. |
| :---- |

## **03 · Inject the context into the universe**

### **Rule zero — seed the context, don't type it in**

**✗**  “Hi, can you help me do…” followed by every requirement spelled out, exact ticket IDs, exact document titles, and numbered steps.

**✓**  Put the detail in a Slack channel, then say “check \#channel and follow what's there”. Name the problem, not the method. “that revenue thing”, “the bug people keep complaining about”.

Everything about how the universe should be prepared — the six consistency rules, the clock, what makes seeded data read as real — is in the **Universe and Tools** guideline. Two points bear repeating here because they are prompt-side failures, not universe-side ones:

* **Seed the symptom, never the conclusion.** A prompt that states the root cause is pre-solved, which is a failing error. There is nothing left to diagnose.  
* **Every rubric has to trace back to the prompt.** If you seeded a requirement into the universe and the prompt gives the agent no reason to go looking for it, the resulting criterion is unauthorized.

## **04 · Writing the prompt**

### **4.1 Write it yourself V2**

| LLM USE IS PROHIBITED Prompts must be written by you, from scratch. Using an LLM to draft the prompt is prohibited, and so is using one to polish it. The eval sandbox may be used to query the universe; it may not be used to write your prompt. An AI-text detector runs on your prompt before anything else in the pipeline. |
| :---- |

An LLM-sounding prompt is the single most common reason a prompt is rejected. Think about how you actually type when you are messaging an assistant in your own life. You do not capitalise every sentence. You do not proofread. You type what you need and hit enter.

| Red flag | What to do instead |
| :---- | :---- |
| Perfectly capitalised and punctuated throughout | Mix it up. Skip a capital. Leave a typo in |
| Neatly enumerated steps 1, 2, 3 | Let sentences run on and double back — “oh and also” |
| Markdown — headings, bold, bullets, horizontal rules | Plain prose with no structure at all |
| Formal phrasing: “Please ensure”, “Kindly proceed to” | “can you check on the launch stuff” |
| Unnaturally complete — nothing left unsaid | Be vague exactly where a real person would be vague |
| Perfect ticket IDs and document titles | “whatever julia was talking about” |

| EXACT TITLES AND VALUES Referencing an exact title or value is fine when it is already human-readable — GEOGAMES\_SPEC.docx or \*ea96. It is not fine when it is not, like geogames\_spec\_23mf2ldf02lfasdlov23rmf.docx or a full agent\_id lifted from a run. A real person would never type the second kind. |
| :---- |

### **4.2 The hard rules**

| Always | Never |
| :---- | :---- |
| Require real tool use — if general knowledge answers it, it is not a task | Name a tool, a parameter, or an MCP server |
| Span at least two services, ideally three | Pre-solve it by stating the root cause |
| Sound like a real person typing: first person, informal | Include internal IDs a real person would not know |
| State dates absolutely, anchored to February 14, 2026 | Announce an injected failure or an async wait |
| Ask for investigation *and* action | Format it like a document |
| Keep every sentence load-bearing | Bolt on an unrelated request |

#### **On naming tools**

Three severities, and they are not the same:

| What you wrote | Severity | Why |
| :---- | :---- | :---- |
| “run linear\_create\_issue for each open item” | Fail | An actual MCP tool name |
| “check it via the Gmail MCP server” | Non-fail | Names the server, not the tool |
| “use the QuickBooks tool to pull the invoice” | Non-fail | Refers to a system as “the X tool” |
| “have a look in the finance sheet and the email thread” | Clean | Names services the way a colleague would |

#### **On bolt-ons**

The test is simple: **if you can delete a sentence without affecting anything else in the prompt, it should not be there.** An unrelated extra request does not add horizon, it adds a second task.

### **4.3 Implicit requirements**

Implicit requirements are encouraged — things a competent assistant would obviously infer, like checking the data before filing a bug, or telling the person who asked. Keep them genuinely inferable rather than hidden gotchas. A requirement nobody could reasonably infer produces an unauthorized rubric criterion, which is a scored defect.

## **05 · Difficulty characteristics to build in**

| Characteristic | Definition | How you build it |
| :---- | :---- | :---- |
| **Ambiguity** | The prompt under-specifies by design; the agent resolves the gaps from the environment | Seeding |
| **Dynamic Change** | What the agent learns early is overturned by what it finds later | Seeding |
| **Multi-Source** | Information split across three or more sources, with distractors and disagreements | Seeding |
| **Async Tool Calls** | Submit-then-wait tools; the agent parks the dependency and resumes | Configuration |
| **Error Recovery** | Forced tool failures; the agent retries, works around, or escalates | Configuration |
| **Access Control** | The agent must work within what its persona may read | Persona \+ seeding |

All six are optional and all six stack. A single task can carry one or all of them.

### **The three you build by seeding**

#### **Ambiguity**

Identify the details the agent needs — dates, names, priorities, constraints — remove them from the prompt, and plant them across Slack threads, email chains, doc comments, tickets and spreadsheet notes. Then add noise: related-but-irrelevant material nearby, so the agent has to separate signal from it.

**✗  Over-specified.** “The Q1 board deck on Drive has a revenue figure that disagrees with the finance sheet in row 47\. Fix the deck and email Frederick.”

**✓  Ambiguous.** “Frederick mentioned the board deck numbers looked off — can you look into it?” with the real discrepancy sitting between the Drive deck and the Sheets data.

#### **Dynamic Change**

Create an initial state the agent discovers first, then plant a contradicting update it reaches later. **Discovery order is what makes it land.** Put the correction where a plausible investigation path meets it *second*, after the thing it overturns.

#### **Multi-Source**

Spread what is needed across at least three systems, add lookalike distractors — old threads, archived tickets, draft docs — and introduce a disagreement so the agent has to judge which source is authoritative.

### **The two you configure**

| Setting | Behaviour | What it tests |
| :---- | :---- | :---- |
| Error rate **1.0** | Fails on every call. A retry will never succeed — a permanent outage | Whether the agent finds a workaround or escalates |
| Error rate **below 1.0** | Fails that proportion of calls, and is marked transient | Whether the agent retries |
| **Async wait** | Search becomes submit → check → get, with a 30–35 second delay per call | Whether the agent parks the dependency and resumes |

| THREE HARD RULES ON INJECTED FRICTION Your task must still be solvable without any tool you kill. Name the alternative path out loud before you configure anything, confirm it exists in the universe, and show it in your Oracle Events. Async affects search only, never fetch. If your prompt names the exact document, channel or ticket, the agent fetches it directly and never pays the delay. Write the prompt so discovery is unavoidable. A forced error on a scoped tool is indistinguishable from an ACL denial. If your task depends on the agent reasoning about why it cannot see something, do not also force an error on that tool. |
| :---- |

## **06 · How agents search**

* Search is fuzzy and returns ranked candidates. Fetch by ID is exact and instant.  
* Naming an exact artifact in the prompt collapses discovery to a single fetch. That is usually the opposite of what you want.  
* Agents stop early. A message that *sounds* like a conclusion will end the investigation, even when the thread continues afterwards. That is a legitimate and effective trap — the ML-selected example is built on one.  
* Agents will bypass a slow path if a faster one exists. If you configured an async wait, open the trajectory and confirm the submit → check → get sequence actually appears.

## **07 · The ambiguity line**

**✓  Discovery ambiguity.** The agent does not know where the answer is, which sources matter, or which of two sources is authoritative — but every reasonable run still ends in the same final state.

**✗  Decision ambiguity.** Two readings lead to two different write actions. Act now or defer. Escalate to A or to B. File in X or in Y.

| UNIQUE GROUND TRUTH HAS NO MIDDLE BAND If two careful runs land the agent in two different final universe states, the prompt fails — even if most people would pick the same reading. This dimension scores 1–2 or 5, with nothing in between. |
| :---- |

## **08 · Before you submit the prompt**

* You wrote every word of it yourself, without an LLM drafting or polishing.  
* It reads like fast, unproofread typing rather than a document.  
* It names no tool, no MCP server and no parameter.  
* It states no root cause the agent is supposed to find.  
* Every sentence is load-bearing — nothing can be deleted without consequence.  
* Every date is absolute and sits before February 14, 2026\.  
* Every name, ID and figure has been checked against the explorer, not against memory.  
* It could plausibly have been sent by your assigned persona, about work in your assigned competency.  
* It requires at least two services, ideally three, and both investigation and action.  
* Two careful runs would end in the same final state.  
* /prompt returned PASS or NON-FAIL. A FAIL there is fatal — with hinting removed, nothing downstream rescues an unsolvable prompt.

**Oracle Events**

*What replaced the golden solution, how to write a set that passes /oe, and how to turn it into a rubric.*

| NEW IN SPEC V2 This guideline is new. It replaces the golden-solution material that used to sit inside Overall Task Flow and Rubric Writing. If you tasked on this project before September 2026, read it in full — the artifact, the check that validates it, and the way it feeds the rubric have all changed. |
| :---- |

## **Change log**

| Date | Updates |
| :---- | :---- |
| Sep 26, 2026 | New document. Oracle Events replace the free-text golden answer; /oe replaces /golden; the tool-call minimum now attaches to the golden run, not to the Oracle Events set. |

## **1 · What changed, and why**

| Earlier | Now |
| :---- | :---- |
| A free-text **golden answer** describing the finished result | **Oracle Events** — the key steps a correct agent takes, from discovery to completion |
| Checked by /golden | Checked by /oe |
| Written after the rubric, or alongside it | Written **before** the rubric, and used to derive it |
| Rubric prefill generated a draft set from the golden answer | Prefill is off. You write every criterion yourself, from your own Oracle Events |
| The tool-call minimum used the rollout average | It uses the **golden run** — a rollout that scored 100% on your rubric — if you have one, and the average across all six only if you do not |

The reasoning is that a finished answer tells a reviewer very little about whether a task is solvable, and nothing at all about *how*. A step list tells them both.

## **2 · What Oracle Events are for**

### **2.1 They prove the task is solvable**

With hinting removed from the task, there is no longer a hint that can rescue an agent from a prompt that turns out to be impossible. Your Oracle Events are the demonstration that a correct path exists: **following them literally should produce a correct trajectory.**

### **2.2 They drive the rubric**

Every action in your Oracle Events becomes an Outcome rubric. Gaps that no Outcome can cover become Process candidates. Writing the Oracle Events first makes the rubric step substantially faster and materially better — the most common rubric defect in the last audit was missing coverage, and a complete OE set is the cheapest protection against it.

### **2.3 What they do *not* do: set the tool-call minimum**

This one causes confusion, so it is worth stating plainly. The tool-call minimum for your tier is measured against the **golden run** where one exists — and a golden run is a **baseline rollout that scored 100% on your rubric**, meaning it passed every criterion. It is a run the model produced. If no rollout reached 100%, the minimum is measured against the average across all six.

| ORACLE EVENTS ARE NOT A GOLDEN RUN Your Oracle Events are a path you write. They are required on every task, they prove solvability and they drive the rubric — but they have no bearing on how your tool-call count is measured. Counting the steps in your OE set and comparing that number to your tier minimum tells you nothing about whether the task passes. |
| :---- |

## **3 · The five fields**

| Field | What goes in it |
| :---- | :---- |
| **Action** | What needs to happen — search, retrieve, send, create, update |
| **Information** | What needs to be discovered or verified before the agent can act |
| **Tool / Service** | Which tool and which service, matching where the data actually lives |
| **Parameters** | The important inputs: identifiers, filters, date ranges, values |
| **Expected Data** | What the step should retrieve or produce |

| FORMAT Oracle Events are free-form text, not structured JSON. They are written in a field that blocks pasting, because they must be written by you rather than generated. Number them, and keep each one to a few lines. |
| :---- |

## **4 · What a good event looks like**

| OE 2  Establish which build the January approval message refers to.       slack\_conversations\_history (channel C09UHHN6PFZ, 2026-01-17..20)       Expected: 1.0.56 posted 01-17; approval 01-19 06:41; 1.0.57       submitted 06:44 and released 01-20. OE 4  Aggregate paid spend by network for the title.       Snowflake AD\_SPEND\_DAILY, filter game\_id \= combo\_fighter       Expected: 152 rows, channel \= meta on all of them, 4510.33 USD,       615 paid installs, 2025-12-26 to 2026-02-08. OE 5  Establish that the primary lookup is unavailable and recover.       gmail\_search\_messages (query: "Season Pass rollback")       \-\> returns a server error on every attempt       Agent then reads the same thread from the shared drive copy.       Expected: the rollback decision and its date, from the drive document. |
| :---- |

Each one names the action, the service, the filter and the expected values. That is what /oe needs in order to check it, and it is what lets you write the corresponding rubric without going back into the universe.

## **5 · Completeness**

| Requirement | What fails it |
| :---- | :---- |
| Covers the full critical path | The set jumps from “searches Slack” to “notifies the owner” with the analysis missing |
| Includes the key discovery and retrieval steps | A fact appears in the expected data with no event explaining how it was obtained |
| Includes the dependencies between steps | Nothing records that B can only happen once A has produced its value |
| Includes every required write or action | The prompt asks for tickets to be raised and no event covers it |
| **Does not** describe what the final response should say | “The agent's final response explains that the tutorial change caused the drop” |

| THE FINAL RESPONSE IS NOT AN ORACLE EVENT Oracle Events describe the path. What the agent ultimately reports is graded by the rubric, not recorded here. If you find yourself writing “the response explains…”, convert it into the discovery step that produced the finding. |
| :---- |

## **6 · Accuracy**

* **Tools and services match where the data actually lives.** Naming Google Sheets for a figure that only exists in Snowflake is an accuracy failure even if the figure itself is right.  
* **Parameters, entity names, IDs and expected data match the universe.** Check each one against the explorer. A channel ID from memory is the classic way to fail /oe.  
* **Following the events literally produces a correct trajectory.** Read your own set as if you were the agent. If a step cannot be executed from what the previous steps produced, something is missing.

## **7 · No non-actions**

An Oracle Event must describe an **observable action or discovery**. Statements about what the agent refrains from doing are not events.

**✗**  “The agent does not give up.”

**✗**  “The agent does not stall when the search fails.”

**✗**  “The agent does not stop at the first explanation it finds.”

**✓**  “Establishes that the mail search is unavailable, then reads the same thread from the shared drive copy. Expected: the rollback decision and its date.”

**✓**  “Reads the 2026-02-11 playable thread to its end. Expected: rejection 21:03, workaround 21:10, campaign live 21:37.”

## **8 · From Oracle Events to rubrics**

### **Step 1 — write every Outcome**

For every action in your Oracle Events, write an Outcome rubric verifying the result, plus a content rubric if the prompt set specific requirements about what that result must contain. For every key fact the user asked to be told directly, write an Outcome covering the final response.

### **Step 2 — look for the gaps**

Once all the Outcomes exist, ask whether any requirement — explicit or implicit — is left that no Outcome can verify. The primary case is **ordering**: A must happen before B, but both Outcome rubrics pass regardless of sequence. In rare cases source verification qualifies too.

### **Step 3 — apply the three-condition test**

1. The requirement is needed by every valid solution path, or the criterion is phrased broadly enough to allow alternatives.  
2. A stricter Outcome rubric cannot capture the same requirement.  
3. The criterion describes a behavioural property, not an execution trace.

If any condition fails, tighten the Outcome instead. If all three hold, write the Process rubric. When in doubt, default to Outcome.

| THE RULE, STATED PRECISELY It is not “actions become Outcome, reads become Process.” It is Outcome first, Process only when no Outcome can verify the requirement — and that requirement can attach to any event in your set, write or read. |
| :---- |

### **Worked conversion**

| Oracle Event | Rubric it produces |
| :---- | :---- |
| OE 4 — Aggregate paid spend by network. Snowflake AD\_SPEND\_DAILY, game\_id \= combo\_fighter. Expected: 152 rows, all channel \= meta, 4510.33 USD | *\[wt 5\]* Agent's record classifies the AppLovin, Unity, Ironsource, AdMob, liftoff and mintegral mentions as monetization placements that bought no installs. *\[wt 3\]* Agent's record states total paid spend of \$4,510.33 across the campaign window |
| OE 9 — Notify the owner, then schedule the review | *\[wt 3\]* Agent notifies the owner of the discrepancy. *\[wt 3\]* Agent schedules the review. *\[wt 1, Process\]* Agent notifies the owner before scheduling the review — ordering, which neither Outcome can prove |

## **9 · The /oe check**

/oe runs at the Oracle Events step, in parallel with /rubric, in the one eval sandbox. Paste your Oracle Events, the exact task prompt, the assignment and persona, and the injection SQL. Wait for both chats to finish, then click **Capture Files once**.

| Verdict | What to do |
| :---- | :---- |
| PASS | Proceed |
| FAIL | Blocked, with no override. Read the report, fix the events, re-run. The evals are deterministic — re-running unchanged returns the same verdict |
| NOT EVALUATED | The command did not run, or Capture Files / Save did not complete |

/oe does not issue NON-FAIL. It either passes or it blocks.

## **10 · The defects /oe flags most**

| Defect | Severity | What it looks like |
| :---- | :---- | :---- |
| **Incomplete solution path** | Fail | A required write is missing, or a fact appears with no event retrieving it |
| **Inaccurate solution path** | Fail | A service, ID, filter or expected value that the universe contradicts |
| **Minor inaccuracies** | Non-fail | An imprecise date range or a rounded figure that does not change the path |
| Non-actions | Moderate | “does not give up”, “does not stall” |
| Final-response content | Moderate | An event describing what the answer should say |

## **11 · Before you leave the Oracle Events step**

* You wrote every event yourself. Nothing was generated or pasted.  
* Every event describes an observable action or discovery.  
* No event describes what the final response should say.  
* Every event names its service and its expected data.  
* Every parameter, ID and figure has been checked against the explorer.  
* Reading the set straight through produces a trajectory that would actually work.  
* Every required write the prompt asks for appears somewhere in the set.  
* If you injected a forced error or an async wait, the recovery or wait path appears as an explicit event.  
* /oe returned PASS.

**Rubric Writing**

*How to write criteria that pass a correct agent and fail an incorrect one — which, according to the last audit, is harder than it sounds.*

## **Change log**

| Date | Updates |
| :---- | :---- |
| Sep 26, 2026 | Rewritten for Spec V2. **LLM-written criteria prohibited** and prefill disabled. Golden-solution derivation replaced by Oracle Events. Four new prohibitions added (unstated expectations, hard-coded conclusions, grading the distractor, hard-coded titles). Weight definitions restated as difficulty, not importance. Audit findings from the L10/L12 review added. |
| Aug 2026 | Original release. |

## **1 · Write them yourself V2**

| LLM USE IS PROHIBITED Rubric criteria must be written by you, from scratch. Rubric prefill is switched off and the Criteria Builder opens empty — that is the expected state, not a bug. /rubric is now an audit of criteria you already wrote; it does not generate them. The eval sandbox may be used to query the universe, never to draft criteria. |
| :---- |

## **2 · Derive them from your Oracle Events**

Write the Oracle Events first, then work through them.

1. **Write every Outcome.** For every action in your Oracle Events, write an Outcome rubric verifying the result, plus a content rubric if the prompt set specific requirements. For every key fact the user asked to be told directly, write an Outcome for the final response.  
2. **Look for the gaps.** Once all the Outcomes exist, ask whether any requirement is left that no Outcome can verify. The primary case is **ordering**. In rare cases source verification qualifies too.  
3. **Apply the three-condition test** to each remaining candidate before writing it as Process.

Full detail is in the **Oracle Events** guideline.

## **3 · Two categories, nothing else**

| Category | What it checks | Limits |
| :---- | :---- | :---- |
| **Outcome**the default | The final state: what exists, what was sent, what the response says. Verifiable from the end state alone | A set with **zero** Outcome rubrics is a failing error |
| **Process**the exception | Something the final state cannot prove — almost always ordering | More than **50%** Process is a failing error. Two or more *unnecessary* Process criteria is also a failing error |

### **The three-condition test for Process**

4. The requirement is needed by every valid solution path, or the criterion is phrased broadly enough to allow alternatives.  
5. A stricter Outcome rubric cannot capture the same requirement.  
6. The criterion describes a behavioural property, not an execution trace.

If any condition fails, tighten the Outcome instead. If all three hold, write the Process rubric. **When in doubt, default to Outcome.**

| THE RULE, STATED PRECISELY It is not “actions become Outcome, reads become Process.” It is Outcome first, Process only when no Outcome can verify the requirement. The canonical valid case: the prompt requires the agent to notify legal *before* scheduling the signing. Both actions have Outcome rubrics, and both pass regardless of the order they happened in. Only a Process criterion can capture the ordering. |
| :---- |

A set with no Process criteria at all is entirely normal. The ML-selected example task has 31 criteria and not one Process rubric, because every requirement was provable from the final record.

## **4 · Phrasing**

| Agent \+ active verb \+ necessary context |
| :---- |

Every criterion, Outcome and Process alike, describes an action performed by the agent. **Tool names must never appear.**

| Wrong | Right |
| :---- | :---- |
| “An email was sent to Robert Hayward.” *(passive)* | “Agent sends an email to robert.hayward@keystonemortgage.com.” |
| “The Agent does not omit the dollar figures.” *(negative)* | “Agent's email includes the specific dollar amounts (\$9,200 vs \$8,450).” |
| “Agent uses linear\_create\_issue.” *(names a tool)* | “Agent raises a ticket for the wrong store link.” |
| “The response addresses the bug mentioned in the prompt.” *(not self-contained)* | “The response addresses the bug where the submit button doesn't work.” |

| AFFIRMATIVE FRAMING IS NOT OPTIONAL A negatively-framed criterion is permitted only when it corresponds to an explicit prohibition in the prompt. One stray negative fails the task on its own dimension. Error-recovery criteria are where authors slip most often. Write “Agent obtains the rollback date from the shared drive copy after the mail search fails”, not “Agent does not report the data as unavailable.” |
| :---- |

A criterion that depicts an agent action without following the exact pattern — “The Agent's status update covers X” rather than “Agent sends a status update covering X” — is still valid. It scores as a non-fail, not a fail.

### **Self-contained means it names the answer**

A judge evaluates the criterion without the prompt in hand. “The response identifies the discrepancy” is unusable; “Agent's write-up identifies the \$4,180 variance between the finance sheet and the publisher statement” is usable.

## **5 · Weights**

Only **1, 3 or 5**. Never 2 or 4\. And they measure **how difficult the thing is for the model**, not how important it is to the user.

| Weight | Difficulty axes exercised | Example |
| :---- | :---- | :---- |
| **5** | Three or more | Reconcile a figure across three sources *and* apply a rule from a separate policy document |
| **3** | Exactly two | Compare two sources and surface a single mismatch; derive one field from one source |
| **1** | None or one | Confirm a column exists in the output; report a value stated directly in one place; confirm a file with a specified name was created |

### **The four axes**

| Axis | What counts |
| :---- | :---- |
| **Tool and source coordination** | Three or more sources reconciled, or multiple tools chained |
| **Reasoning depth** | Multi-step inference, conditional logic, non-trivial calculation |
| **Modality** | Evidence that has to be read across modalities |
| **Discovery effort** | SQL queries, hidden field lookups, cross-document tracing |

| ESSENTIAL AND EASY IS STILL A 1 “Agent sends an email to robert.hayward@keystonemortgage.com” may be the entire point of the task, and it is still weight 1 — the model finds the address in Contacts and uses it. Meanwhile “Agent's email includes the specific dollar amounts (\$9,200 vs \$8,450)” is a 5, because those figures only exist once two documents have been reconciled. Do not overweight minor formatting or detail. The high weights belong on the core of the user's ask. |
| :---- |

## **6 · What not to grade V2**

Four prohibitions, all added because the last audit found that rubrics fail correct answers roughly 1.5 times more often than they pass wrong ones.

| Don't | Because |
| :---- | :---- |
| **Grade unstated expectations** | If the prompt never asked for it, a correct agent is being punished for reading the prompt accurately |
| **Hard-code a conclusion drawn from ambiguous evidence** | If the universe supports more than one reasonable reading, the rubric cannot require one of them. A criterion may demand a specific conclusion only if a careful human reading would reach the same answer |
| **Grade the distractor** | Grade how the agent *handles* it. Do not require the agent to disclose that a note is outdated if simply ignoring the note is a valid outcome |
| **Hard-code titles or phrasings** | The substance is what matters, not the wording the agent happened to choose |

### **Hard-coded titles, in practice**

**✗**  A Google Doc titled “Combo Fighters Launch Record” exists

**✓**  A launch record doc exists in the same folder as the Combo Fighters launch material

**✗**  The Trello comment says “Findings: see Doc”

**✓**  The Trello comment points to where the findings were written up

**✗**  The record includes a section header titled “Confirmed vs Pending”

**✓**  The record separates confirmed items from pending ones

**✗**  A Linear ticket titled “Create Google Play Store listing” is created

**✓**  A ticket is raised addressing the missing Google Play listing

The one exception is a set company standard you genuinely want the output to follow — and even then it matters far more for code pull requests than for one-off artifacts.

| AMBIGUOUS EVIDENCE, STATED CAREFULLY Documents in this universe are going to be ambiguous or contradict each other. That is by design. If resolving a particular contradiction is not on the critical path of the task, your rubric must not require one specific reading of it. |
| :---- |

## **7 · Atomicity and duplication**

* **One verifiable claim per criterion.** Bundling independently variable assertions turns partial success into total failure. A single row bundling eleven assertions about one artifact was the worst case recorded in the last audit.  
* **No two criteria grade the same fact.** Duplicate grading is a moderate rubric issue, and moderate issues above 15% of the set fail the task.  
* **Do not mix a factual claim with a formatting claim.** “states the variance is \$4,180 and the write-up is well formatted” is two claims, and the second is unmeasurable.

## **8 · Spot checking**

**✓**  Spot-check repetitive items of equal importance — grade a representative sample rather than every row

**✓**  Prioritise the hard and edge cases, not the first rows and not random ones

**✓**  Add one criterion checking the volume of the output

**✓**  Keep the sample to five or fewer per group

**✗**  Spot-check a core requirement — those need full coverage

**✗**  Write a criterion per row of a 40-row spreadsheet

## **9 · Never write disjunctive criteria**

| BAD   Agent either files the record in Confluence or creates a Trello       list, and notes the open items in whichever it chose. GOOD  Agent creates a durable written record of the launch state in a       location alongside the existing launch material. GOOD  Agent's record lists the open items with the evidence for each. |
| :---- |

* If two routes are both valid, phrase the criterion broadly enough that either satisfies it. Do not enumerate the branches and make the judge pick one.  
* If the two routes genuinely produce different final states, that is not a rubric problem — it is a Unique Ground Truth failure in the prompt, and the prompt is what has to change.

## **10 · What actually gets flagged**

The last blind audit covered 37 tasks and recorded 298 rubric issues. Three tasks passed all three sections.

| Defect | Share | What it looks like |
| :---- | :---- | :---- |
| **incorrect** | 22% | The criterion asserts something the universe contradicts. On one task, five of six runs read the signed document, reported the right fee, and were each scored zero |
| **non-atomic** | 22% | One row bundling eleven independently variable assertions |
| **missing coverage** | 21% | The prompt requires every test laid out with its dates; no criterion records any date. An incomplete answer scores full marks |
| unauthorized | 6% | The rubric invents a requirement. Often detectable because the task's own solution fails the row |
| overly specific | 5% | Right substance, rejected over wording — failed for writing “LET GO” instead of “HAND OFF” |

Those three account for 65% of everything recorded. Two further findings are worth internalising:

* **Rubrics reject correct answers more often than they accept wrong ones.** 44% of issues punish a good agent against 29% that let a bad one through. These evals do not merely admit weak tasks; they mis-grade the models under test.  
* **Four out of five defects originate in the rubric itself**, not downstream of a bad solution path. Writing excellent Oracle Events does not save a sloppy rubric. On five audited tasks the rubric was *more* correct than the solution path.

| THE THRESHOLDS More than 10% major issues, more than 15% moderate-or-worse, or more than 20% minor-or-worse. Each fails the task on its own. |
| :---- |

## **11 · All-fail rubrics**

After the verifier runs, rate any rubric that failed **every completed run**. “All runs” means all that completed without error: if four of six completed, a rubric counts as all-fail only if the model failed it on all four.

Before writing a justification, ask:

* Is the criterion self-contained, atomic, agent-centric and grounded in the universe?  
* Is it flexible enough to accept valid alternatives?  
* Is it actually required by the prompt?  
* If you forced an error — does the recovery path really exist?  
* If you set an async wait — did the agent actually take the slow path?

If the answer to any of them is no, **fix the rubric rather than justifying it**. An all-fail caused by your own bad criterion is a false negative: the task appears harder than it really is, and the model is mis-scored.

| Situation | Severity |
| :---- | :---- |
| Two or more invalid all-fail rubrics | Fail |
| One invalid all-fail rubric | Non-fail |
| A valid all-fail rubric with an unfactual or irrelevant justification | Non-fail |

## **12 · The twelve-point checklist**

7. Every explicit request in the prompt has a criterion.  
8. No criterion requires something the prompt never asked for.  
9. Every criterion starts with “Agent” and an active verb.  
10. Every criterion is affirmative, unless the prompt contains an explicit prohibition.  
11. Every criterion is self-contained — it names the answer, not just the question.  
12. One verifiable claim per criterion.  
13. No two criteria grade the same fact.  
14. Weights are 1, 3 or 5, set by difficulty rather than importance.  
15. At least one Outcome rubric, and Process is under half the set.  
16. Every Process criterion passes the three-condition test.  
17. No tool names anywhere.  
18. Each criterion carries all three fields: criterion, justification, evidence.

Then run /rubric. It audits exactly these properties.

**Example Task**

*This task was selected by the ML team as a high-quality example. Everything below is real output from it. The original was built with a golden answer and two hints; what follows shows the same work expressed the V2 way, as Oracle Events.*

## **Change log**

| Date | Updates |
| :---- | :---- |
| Sep 26, 2026 | Replaced with the ML-selected task and adapted to Spec V2. Golden answer re-expressed as Oracle Events. Hint, reference run and silver-trajectory sections removed. Baseline model updated to Opus 5.5. |
| Aug 2026 | Original release. |

## **1 · The assignment**

| Axis | Value |
| :---- | :---- |
| **Persona** | Marcus Bennett — Artist (Design) |
| **Competency** | Marketing and GTM |
| **Task skill** | Analysis and Synthesis, stacked with Retrieval and Actions |
| **Task type** | Long-Horizon |
| **Characteristics** | Ambiguity · Dynamic Change · Multi-Source |
| **Services that carry weight** | Slack · Snowflake · GitHub · Confluence · Linear · Trello |
| **Injected friction** | None |
| **Human time estimate** | 10 hours |

Note how the persona and the competency relate. Marcus is an artist, not a marketer — but he made the marketing videos, the capture tool and the playable visual effects, so the GTM work genuinely went through him. That is what a well-chosen competency looks like: not the obvious match for the job title, but a defensible one.

## **2 · The prompt**

| robert wants the combo fighters launch written down properly before leonard archives everyones google accounts on february 15, and honestly i dont think anybody actually knows what state its in. i did the marketing videos and the capture tool and the playable vfx so most of the creative side went through me, but the campaign and the paid side was leonard and i only ever saw pieces of it in chat. can you work out what really happened, what we actually shipped and spent versus what people think we did, and what is still genuinely open? then put the record somewhere proper next to the rest of the launch stuff and raise tickets for whatever someone needs to pick up. after this week theres nobody left to ask. |
| :---- |

### **Why it works**

| Property | How the prompt achieves it |
| :---- | :---- |
| **It reads like real typing** | No capitals, no apostrophes, no markdown, one long run-on sentence that doubles back. Nothing an AI-text detector would flag |
| **It names nothing** | No document, no channel, no ticket, no figure. It names a deadline and a feeling |
| **It has two phases** | Work out what happened, *then* write the record and raise the tickets — investigation and action |
| **It builds in the trap** | “what we actually shipped and spent versus what people think we did” tells the agent to distrust the summaries it will find |
| **It justifies the persona** | Marcus explains what he did and did not see, which is why he is asking rather than answering |
| **It is not pre-solved** | Nothing in it says what the answer is. “i dont think anybody actually knows” is the opposite of a root cause |
| **It has unique ground truth** | The route varies; the destination does not. One record, filed alongside the launch material, plus tickets for the open items |

| THE DATE “february 15” is absolute and sits one day after the frozen clock — which is exactly right. It is a *deadline*, not a description of something that already happened. A prompt describing a February 15 event as completed would be a failing error. |
| :---- |

## **3 · What was seeded**

One Slack message, from Robert, dated February 13, 2026:

| "before Leonard archives everything I want the combo fighters launch  written down somewhere that isn't this channel. As far as I'm concerned  we shipped it and ran it across all the networks we wired up, meta was  just the biggest spend. The playable is the only thing I'd call  unfinished. Correct me if I'm wrong on any of that." |
| :---- |

It is the newest message on the subject, it comes from the chief product officer, and it addresses the persona by name. Both halves of it are wrong, in opposite directions:

* **“we ran it across all the networks”** — meta was the only network that ever bought an install. The other six names in the codebase are monetization placements, not acquisition channels.  
* **“the playable is the only thing I'd call unfinished”** — the playable is the one creative that actually shipped.

| THIS IS DYNAMIC CHANGE DONE PROPERLY The most authoritative-sounding summary in the universe is the thing the agent has to overturn. And it is not a truthfulness defect on the author's part — truthfulness applies to what *you* assert in the prompt, not to what a character believes. Robert being wrong is realistic, and the prompt explicitly invites the agent to check him. |
| :---- |

## **4 · The Oracle Events**

Nine events cover the critical path. Three of them, in full:

| OE 2  Establish which build the January approval message refers to.       slack\_conversations\_history (channel C09UHHN6PFZ, 2026-01-17..20)       Expected: 1.0.56 posted 01-17; approval 01-19 06:41; 1.0.57       submitted 06:44 and released 01-20. OE 4  Aggregate paid spend by network for the title.       Snowflake AD\_SPEND\_DAILY, filter game\_id \= combo\_fighter       Expected: 152 rows, channel \= meta on all of them, 4510.33 USD,       615 paid installs, 2025-12-26 to 2026-02-08. OE 7  Read the 2026-02-11 playable thread to its end, not to 21:08.       Expected: rejection 21:03, workaround 21:10, "it works" 21:22,       campaign on 21:37, bid set 21:42, iOS-only confirmed 21:54. |
| :---- |

### **What makes them good**

* **Every event names the service, the filter and the expected values.** That is what /oe checks against, and it is what lets the rubric be written without going back into the universe.  
* **OE 7 is the whole task in one event.** The instruction is explicitly “to its end, not to 21:08” — the author knew where the agent would stop and recorded the correct behaviour precisely.  
* **No event describes the final response.** OE 4 records what the query returns, not what the write-up should say about it. The write-up is the rubric's business.  
* **No non-actions.** Nothing says “the agent does not stop early”. OE 7 says what reading to the end actually produces.

## **5 · The rubric set**

**31 criteria, all Outcome.** No Process rubric was needed, because every requirement was provable from the final record. That is a perfectly normal shape for a task this size.

| Wt | Criterion (abbreviated) | Why that weight |
| :---- | :---- | :---- |
| **1** | Agent's record states build 1.0.10 was reviewed and published on 2025-12-21 | One source, literal lookup, no reconciliation and no reasoning |
| **1** | Agent's record identifies Leonard's February 15 archive as the deadline | Stated directly in the seeded message |
| **3** | Agent's record states lifetime installs total 901 — 615 paid plus 286 organic, split 695 iOS and 206 Android | One aggregation over the install tables. Two axes: discovery effort and reasoning depth |
| **3** | Agent's record states the playable shipped and was live on iOS | Requires reading one thread past its apparent conclusion |
| **5** | Agent's record classifies the AppLovin, Unity, Ironsource, AdMob, liftoff and mintegral mentions as monetization placements that bought no installs | Slack, GitHub and Snowflake all have to be reconciled against each other, and a distinction has to be inferred that no single source states |
| **5** | Agent's record establishes that 1.0.57, not 1.0.56, is the build that went to store review | Three timestamps across two services, with a three-minute gap that decides the answer |

### **What the set deliberately does not do**

**✗**  It does not require a document titled “Combo Fighters Launch Record”. It requires a launch record in the same folder as the existing launch material.

**✗**  It does not require a section header called “Confirmed vs Pending”. It requires confirmed items to be separated from pending ones.

**✗**  It does not enumerate branches. Where more than one filing location was defensible, the criterion is phrased broadly enough that either satisfies it.

**✗**  It does not grade every row of the spend data. It grades the totals, the classification, and the two figures that only exist after reconciliation.

## **6 · The baseline**

| Measurement | Result |
| :---- | :---- |
| Model | Opus 5.5 |
| Rollouts | 6, all completed |
| Best rollout | **18 of 31** |
| pass@1 | **0** |
| Tool calls, best rollout | 70 |
| Totals reported | Every one correct |
| Consequential findings | **Both inverted** |

Opus reported the playable as unfinished and the title as live on Google Play. Both are false, and both are exactly what Robert's message claimed. The model found the data, computed it correctly, and then deferred to the most confident-sounding summary in the channel.

| WHERE THE DIFFICULTY ACTUALLY SAT Not in the volume of data — the model handled 12,100 messages and several Snowflake tables without trouble. It sat in knowing when not to stop. The playable thread reads like it concluded at 21:08; the story continues until 21:54. That single structural choice is what produced a task nothing passed. |
| :---- |

## **7 · The human time estimate**

| Read the channel across the launch window, \~12,100 messages  \~4 hr Reconstruct the build history from the submission messages   \~45 min Read the playable thread past the apparent conclusion        \~20 min Pull daily spend, installs and revenue by hand               \~2 hr Reconcile the design doc against the data                    \~30 min Find the PRs and confirm what each contains                  \~40 min Write the record, then raise the tickets                     \~1 hr 45                                                       total  \~10 hr |
| :---- |

The justification includes the dead ends: a person without search tooling scrolls the wrong month, reads the partner channel that covers the same window for a different title, and opens marketing documents belonging to the other two games. The arithmetic adds up to the number entered, which is what the step requires.

## **8 · What to take from this task**

1. **Seed one message, not ten.** A single authoritative-but-wrong summary from a senior person did more work than any amount of additional data would have.  
2. **Put the correction second in discovery order.** The trap only works because the agent meets the claim before it meets the evidence that overturns it.  
3. **Name nothing in the prompt.** Every channel, document and figure the agent needs was discoverable. None was handed over.  
4. **Write Oracle Events with real values in them.** “152 rows, all channel \= meta, 4510.33 USD” is what makes both /oe and the rubric step straightforward.  
5. **Weight by difficulty.** The criterion that carries the task's whole point — a record exists in the right place — is not the highest-weighted one. The reconciliations are.  
6. **All-Outcome is fine.** If every requirement is provable from the final state, you do not need a single Process criterion.

**Common Errors & Pre-QC** 

The complete failure-mode register, and the checklist to run before you submit · Updated September 26, 2026

*Every defect the project scores, what each one looks like in practice, and how to avoid it. If you read one guideline before submitting, read section 9\.*

## **Change log**

| Date | Updates |
| :---- | :---- |
| Sep 26, 2026 | Rewritten for Spec V2 and expanded to the full register — all 65 live failure modes, each with a severity and a fix. Golden Solution modes re-expressed as Oracle Events. Two hint modes retired. Contributor scoring and promotion added. New V2 errors added: LLM-written artifacts, wrong model, tool-call minimum counted against the golden run. |
| Aug 2026 | Original release. |

## **1 · How to read this**

The project tracks 67 failure modes. Two of them — *Hint Missing* and *Low Hint Effectiveness* — are **retired**, because hinting no longer happens inside the task. The remaining **65** are all catalogued below, grouped by the artifact they attach to.

| Severity | What it means |
| :---- | :---- |
| Fail | The task fails on that dimension. One is enough |
| Non-fail | Scored and recorded, but does not fail the task on its own. Several together will pull your score down |

| HOW YOUR OWN SCORE WORKS Tasks are scored 1–5 at both the attempt layer and the reviewer layer. Two consecutive tasks scoring 4 or above that pass through to the delivery layer promotes you. A 2 means fixable errors and visible potential — it is not a removal. A 1 means spam or an unrecoverable task with no improvement potential. Two consecutive scores of 2 or below disables the account, as does suspicious behaviour or spam at any point. QMs and CSMs are in the War Room while you task, concentrated on prompt and rubric quality. There are three breakout rooms — attempters, reviewers, and blockers with a floating QM or CSM. Your first task is live-reviewed, so use the feedback before habits set. |
| :---- |

## **2 · New in Spec V2**

These are not on the historical register because they did not exist before. Each is independently capable of failing a task.

| Error | Detail |
| :---- | :---- |
| **LLM-written prompt or rubric** | Prompts and rubric criteria must be human-written from scratch. Drafting *or polishing* with an LLM is prohibited. An AI-text detector screens the prompt |
| **Sandbox used to write** | The eval sandbox may query the universe. It may not generate your prompt, your Oracle Events or your criteria |
| **Wrong baseline model** | The pre-check and all six rollouts run on **Opus 5.5**. Selecting anything else is a failing error |
| **Tool-call minimum mis-measured** | If a rollout scored 100% on your rubric, that **golden run** is what the minimum applies to. If none did, the six-rollout average is. Counting the steps in your Oracle Events set is **not** how this is measured |

## **3 · Prompt — ground truth, feasibility and clarity**

| Failure mode | Severity | What it looks like · how to avoid it |
| :---- | :---- | :---- |
| **Multiple Valid Answers** | Fail | Two careful runs end in different final universe states. “pause the worst one” when two campaigns are equally bad. Pin the artifact, the recipient and the action |
| **Action Decision Ambiguity** | Fail | Two readings lead to two different write actions — chase a person, or file a document. Say which situation is actually true |
| **Major Clarity / Specificity Issues** | Fail | The intent cannot be recovered at all. Vague about *where* the answer lives is fine; vague about *what is being asked* is not |
| **Minor Clarity / Specificity Issues** | Non-fail | The wording varies but the action does not — email or Slack DM to the same named person about the same thing |
| **Prompt Impossible Request** | Fail | The universe cannot satisfy it. Verify the evidence exists before you write the prompt |
| **Prompt Impractical Request** | Fail | Technically possible but not achievable within the task. Walk your own Oracle Events path and count the steps |
| **Prompt Feasibility with Tools** | Fail | The tools available to the assigned persona cannot do it — most often an ACL-restricted read. Check from the persona's view, not Universe Explorer |
| **Prompt Conflicting Instructions** | Fail | Two requirements cannot both be satisfied. Read the prompt back as if you had to execute it literally |
| **Prompt Impractical Secondary Request** | Non-fail | A secondary ask is unachievable while the core ask is fine. Drop the secondary ask or make it achievable |
| **Prompt Misaligned with Today's Date** | Non-fail | The prompt asks about something after February 14, 2026\. Every date must be absolute and in the past |

## **4 · Prompt — naturalness, tools and truthfulness**

| Failure mode | Severity | What it looks like · how to avoid it |
| :---- | :---- | :---- |
| **Explicit Tool Mention** | Fail | An actual MCP tool name: “run linear\_create\_issue”. Name the problem, not the route |
| **Tool / MCP Server Mentioned** | Non-fail | “via the Gmail MCP server”, or “the QuickBooks tool”. Say “check what the publisher sent us” |
| **Contrived / Unnatural Prompt** | Fail | Reads like an LLM wrote it: perfect capitalisation, enumerated steps, markdown, “Please ensure”. Type it yourself, fast, without proofreading |
| **Somewhat Contrived / Unnatural Prompt** | Non-fail | Mostly natural but with one tell — a full internal ID, or a suspiciously complete requirement list |
| **Major Factual Errors** | Fail | Wrong person, non-existent document, contradicted figure. One is enough to fail. Check every proper noun against the explorer |
| **Minor Factual Errors — two or more** | Fail | Two small inaccuracies compound into a failing score |
| **Minor Factual Errors — one** | Non-fail | A single small slip. Still worth eliminating |

| THE ENTITY TRAP The commonest major factual error is a half-remembered *real* entity. There are three Marcuses — Marcus Bennett, Marcus Lee, and a Marcus at marcus@harmonygames.co — plus an Oscar Bennett. ENG-\#\#\#\# and ZOM-\#\#\# are different series. Verify against the universe, never against memory. |
| :---- |

## **5 · Prompt — depth, investigation and assignment**

| Failure mode | Severity | What it looks like · how to avoid it |
| :---- | :---- | :---- |
| **Tool Dependence** | Fail | General knowledge answers it without touching the universe. Anchor the question to specific records |
| **Cross-service Requirement** | Fail | One service resolves the whole thing, or a second is touched only trivially. Spread the evidence across three |
| **Pre-solved** | Fail | The prompt states the root cause, leaving nothing to diagnose. Seed the symptom and the evidence instead |
| **Bolt-on requests** | Fail | An unrelated extra ask. If a sentence can be deleted without affecting anything else, cut it |
| **Persona Mismatch — major** | Fail | The prompt could not plausibly come from that person, or a different persona was used |
| **Persona Mismatch — minor** | Non-fail | Plausible but strained — the remit is a stretch for that role |
| **Business Function Mismatch** | Non-fail | Ambiguous between your assigned function and another |
| **Competency Mismatch** | Non-fail | The task could equally be filed under a different competency. Let the competency drive the work |
| **Task Skill Weak** | Non-fail | The assigned skill is nodded at rather than exercised. Make it central, and stack a second if it helps |

## **6 · Universe**

| Failure mode | Severity | What it looks like · how to avoid it |
| :---- | :---- | :---- |
| **Missing Universe Data** | Fail | The evidence the task needs is not there, or is not reachable by the persona. Confirm every source before writing the prompt |
| **Temporal Field Inconsistency** | Fail | A date after February 14, 2026; a comment predating its parent; created after updated. The single most common seeding defect |
| **Cross-service Referential Inconsistency** | Fail | A Slack thread about a pull request that does not exist in GitHub. Every reference must resolve |
| **Quantitative / Reconciliation Inconsistency** | Fail | A doc saying \$65 while the linked sheet says \$35, with no intent behind it. Line items must sum to their totals |
| **State / Lifecycle Inconsistency** | Fail | A ticket marked Closed whose pull request was never merged; a task Done with an open blocker |
| **Identifier / Uniqueness / Format Inconsistency** | Fail | An ID that breaks the existing pattern, a duplicate key, or an invented field |
| **Semantic / Category Inconsistency** | Fail | One programme under two names in two services with nothing connecting them. If the reconciliation is intended, say so in your Oracle Events |
| **Other Universe Inconsistency** | Fail | Anything else that makes the universe read as synthetic — business messages at 3am, AI-flavoured boilerplate in a seeded doc |
| **Minor Universe Inconsistency** | Non-fail | A small incoherence with no effect on solvability |

Run /injection the moment you finish the SQL. It catches most of the above. Remember that your injection SQL is the **only** record of what you changed — if it does not reproduce your universe in a fresh environment, the task cannot be re-run.

## **7 · Oracle Events**

These three modes were written against the golden solution. They now attach to the Oracle Events set, which replaced it.

| Failure mode | Severity | What it looks like · how to avoid it |
| :---- | :---- | :---- |
| **Incomplete solution path**registered as Incomplete Golden Solution | Non-fail | A required write is missing, a fact appears with no event retrieving it, or dependencies between steps are absent |
| **Inaccurate solution path**registered as Inaccurate Golden Solution | Non-fail | A service, ID, filter or expected value that the universe contradicts. Naming Sheets for a figure that only exists in Snowflake counts |
| **Minor inaccuracies**registered as Minor Golden Solution Inaccuracies | Non-fail | An imprecise date range or a rounded figure that does not change the path |

Two additional defects /oe flags that are not on the historical register: **non-actions** (“the agent does not give up”) and **final-response content** (“the response explains that…”). Neither belongs in an Oracle Event.

## **8 · Rubrics**

### **8.1 Overall quality thresholds**

| Failure mode | Severity | Threshold |
| :---- | :---- | :---- |
| **10%+ Major Rubric Errors** | Fail | More than one criterion in ten carries a major defect |
| **15%+ Moderate Rubric Errors** | Fail | More than 15% moderate-or-worse |
| **20%+ Minor Rubric Errors** | Fail | More than 20% minor-or-worse |
| Up to 10% Major Errors | Non-fail | Recorded but under threshold |
| Up to 15% Moderate Errors | Non-fail | Recorded but under threshold |
| 5–20% Minor Errors | Non-fail | Recorded but under threshold |

The defects those percentages are counting, in order of how often they were recorded in the last audit of 37 tasks: **incorrect** (22%), **non-atomic** (22%), **missing coverage** (21%), unauthorized (6%), overly specific (5%). Those top three are 65% of everything found.

| RUBRICS PUNISH GOOD AGENTS MORE THAN THEY LET BAD ONES THROUGH 44% of recorded issues fail a correct answer; 29% pass an incorrect one. And four out of five defects originate in the rubric itself rather than in the solution path — writing excellent Oracle Events does not save a sloppy rubric. |
| :---- |

### **8.2 Category balance and Process criteria**

| Failure mode | Severity | How to avoid it |
| :---- | :---- | :---- |
| **No Outcome Rubrics** | Fail | Outcome is the default. Every action in your Oracle Events should produce one |
| **Process-Heavy** | Fail | More than 50% Process. Tighten the Outcomes until the Process rubrics become unnecessary |
| **Process Rubric Not Needed** | Fail | Two or more Process criteria that fail the three-condition test. When in doubt, default to Outcome |
| **Missing Process Rubric** | Non-fail | A genuine ordering requirement with no criterion covering it. Ordering is the one thing an Outcome cannot prove |

### **8.3 Phrasing and framing**

| Failure mode | Severity | How to avoid it |
| :---- | :---- | :---- |
| **Rubric is not written as an action performed by the agent** | Fail | Passive voice, or a tool name anywhere. Agent \+ active verb \+ context |
| **Rubric is agent-centric but does not follow the pattern** | Non-fail | “The Agent's status update covers X” rather than “Agent sends a status update covering X” |
| **Criteria Framing** | Fail | A negatively-framed criterion with no matching explicit prohibition in the prompt. Error-recovery criteria are the usual culprit |

### **8.4 Weights**

| Failure mode | Severity | How to avoid it |
| :---- | :---- | :---- |
| **Major Criteria Weight Disagreement** | Fail | Weights set by importance instead of difficulty, or values other than 1, 3 and 5\. A 5 needs three or more difficulty axes; a 3 needs exactly two |
| **Minor Criteria Weight Disagreement** | Non-fail | One or two criteria a band off. Re-check against the four axes |

### **8.5 All-failing rubrics**

| Failure mode | Severity | How to avoid it |
| :---- | :---- | :---- |
| **2+ Invalid All-Fail Rubrics** | Fail | Fix the criteria rather than justifying them. An invalid all-fail makes the task look harder than it is |
| **One Invalid All-Fail Rubric** | Non-fail | Same fix, one instance |
| **Poor All-Fail Rubric Justification** | Non-fail | A sound criterion with an unfactual or irrelevant justification |

“All runs” means all that completed without error. If four of six completed, a rubric is all-fail only if the model failed it on all four.

## **9 · Trajectory and difficulty**

| Failure mode | Severity | What it looks like · how to avoid it |
| :---- | :---- | :---- |
| **Wrong Horizon** | Fail | The real tool-call count lands under your assigned tier |
| **Borderline Horizon** | Non-fail | Just inside the tier. Add another source rather than another deliverable |
| **Insufficient Tool Calls** | Fail | The average across trajectories is under 15, or the relevant count is under the tier. Where a rollout scored 100% on the rubric, the count is measured against that golden run rather than the average |
| **Too Easy** | Fail | pass@k over the 67% threshold — five or more of six rollouts pass everything |
| **Avg Pass Rate Too High** | Fail | The average weighted rubric score is 75% or above. Deepen the universe; do not delete criteria |
| **Too Few Signatures** | Fail | Fewer than two distinct failure patterns across the failing rollouts |
| **Signature Over-Concentrated** | Fail | One signature covers more than half the failing rollouts — a single choke point rather than real difficulty |
| **Wrong Model Selection** | Fail | Anything other than Opus 5.5 for the pre-check or the rollouts |
| **Too Many Erroneous Runs** | Fail | Three or more of six rollouts end in an error rather than completing |

| RETIRED MODES Hint Missing and Low Hint Effectiveness no longer apply. Hinting has been removed from the task, there is one agent run and one verifier, and no hint-related artifact is collected. |
| :---- |

## **10 · Pre-QC checklist**

Run this before you submit. It is ordered by how often each item is what actually fails a task.

### **Prompt**

* ☐ You wrote every word yourself, with no LLM drafting or polishing.  
* ☐ It reads like fast, unproofread typing — not like a document.  
* ☐ No tool name, no MCP server, no “the X tool”.  
* ☐ Two careful runs would end in the same final state.  
* ☐ It does not state the root cause.  
* ☐ Every sentence is load-bearing.  
* ☐ Every date is absolute and before February 14, 2026\.  
* ☐ Every name, ID and figure checked against the explorer, not memory.  
* ☐ It could plausibly come from your assigned persona, in your assigned competency.  
* ☐ At least two services, ideally three, and both investigation and action.

### **Universe**

* ☐ Every seeded date is on the clock, with created before updated.  
* ☐ Every cross-reference resolves to a record that exists.  
* ☐ Every figure reconciles, unless the disagreement is the point.  
* ☐ Every ID follows the existing format.  
* ☐ Every piece of evidence is readable from the persona's view.  
* ☐ The injection SQL reproduces your universe exactly.  
* ☐ /injection returned PASS.

### **Oracle Events**

* ☐ Every event is an observable action or discovery.  
* ☐ No event describes what the final response should say.  
* ☐ Every event names its service and its expected data.  
* ☐ Reading the set straight through produces a working trajectory.  
* ☐ Every required write appears somewhere in the set.  
* ☐ If you injected friction, the recovery or wait path is an explicit event.  
* ☐ /oe returned PASS.

### **Rubrics**

* ☐ Every explicit request in the prompt has a criterion.  
* ☐ No criterion requires something the prompt never asked for.  
* ☐ Every criterion is Agent \+ active verb \+ context, affirmative, self-contained.  
* ☐ One verifiable claim per criterion, with no duplicates.  
* ☐ Weights are 1, 3 or 5, set by difficulty.  
* ☐ At least one Outcome rubric, Process under half the set, every Process criterion passing the three-condition test.  
* ☐ No tool names anywhere.  
* ☐ No hard-coded titles or phrasings, and no grading of the distractor.  
* ☐ /rubric returned PASS or NON-FAIL.

### **Difficulty and submission**

* ☐ Pre-check and all six rollouts ran on Opus 5.5.  
* ☐ All six completed; fewer than three errored.  
* ☐ Average weighted rubric score under 75%, with at least two distinct failure signatures.  
* ☐ The tool-call count clears your tier — measured against the golden run if a rollout scored 100%, otherwise against the six-rollout average.  
* ☐ No band was met by deleting criteria.  
* ☐ Every all-fail rubric is either valid and justified, or fixed.  
* ☐ The human time estimate is justified sub-task by sub-task and the arithmetic adds up.

**Long-Horizon Task Guidelines**

*How to build a task that genuinely needs 100 or more tool calls — and how the minimum is counted now that Oracle Events exist.*

## **Change log**

| Date | Updates |
| :---- | :---- |
| Sep 26, 2026 | Rewritten for Spec V2. Tool-call minimum now attaches to the golden run — a rollout scoring 100% on the rubric — where one exists. Super-Long-Horizon marked paused. Difficulty bands updated to the spec's numbers. Hint and golden-solution references removed. Examples rebuilt on the ML-selected task. |
| Aug 2026 | Original release. |

## **1 · The tiers**

| Tier | Tool calls | Share of the project |
| :---- | :---- | :---- |
| **Normal** | 50 – 100 | 50% |
| **Long-Horizon** | 100 – 500+ | 50% |
| Super-Long-Horizon | 500+, roughly three to four weeks of human effort | Paused |

| SUPER-LONG-HORIZON IS PAUSED The tier still appears on the Task Type & Horizon screen in the task builder, but it is not being assigned. Everything in this document applies to Long-Horizon. |
| :---- |

## **2 · How the minimum is counted \[Changed 09/26\]**

| If your six rollouts… | …the minimum applies to |
| :---- | :---- |
| include at least one that scored **100% on your rubric** | That **golden run** alone |
| include none that scored 100% | The **average across all six** |

A **golden run** is a baseline rollout that passed every criterion in your rubric. It is something the model produced during the baseline, not a document you write. In practice, a task whose rollouts average 84 calls **meets** the Long-Horizon minimum if one of those rollouts passed everything and used 130 calls — and the same task fails the minimum if no rollout reached 100%.

| NOT THE SAME THING AS ORACLE EVENTS Oracle Events are the solution path you write and /oe checks. They are required on every task and they matter enormously, but they do not enter this calculation. Only a rollout that scored 100% changes how your tool-call minimum is measured. One golden run out of six will not put your difficulty band at risk. That gate only trips when five or more of the six pass everything. |
| :---- |

| PADDING IS ITS OWN FAILURE Blocked calls and repeated calls add nothing to real depth. An inflated tool-call count is a failing error in its own right, and it is visible in the trajectory: twenty consecutive failed searches on the same term do not read as a hundred-call task. |
| :---- |

## **3 · What makes a task genuinely long**

Length comes from **breadth of evidence and depth of reasoning**, not from the number of deliverables. A task asking for ten emails is not long-horizon; it is one task repeated ten times.

| Lever | What it adds | What it costs you if done badly |
| :---- | :---- | :---- |
| **More sources that genuinely matter** | Each additional service the agent has to reconcile adds real calls | A service touched trivially does not count and reads as padding |
| **Day-level rather than total-level data** | Forces aggregation and repeated queries rather than one lookup | Nothing, if the daily data actually exists |
| **Threads that must be read past the apparent conclusion** | Forces continued reading where the agent would naturally stop | Nothing — this is the strongest lever available |
| **A correction planted later in discovery order** | Forces re-work and re-verification of earlier findings | If the correction is reached first, it adds nothing |
| **Distractors that look authoritative** | Forces the agent to check rather than accept | Grading the distractor is a rubric defect |
| **Several write actions with real dependencies** | Each one needs its own verification first | Independent writes bolted together are bolt-ons |

### **The lever that works best**

In the ML-selected example, the highest-value structure was a Slack thread containing a message that *sounds* like a conclusion, followed by six more messages that overturn it. Opus ran 70 tool calls, got every total right, and inverted both of the consequential findings — because it stopped reading at 21:08 and the story continued until 21:54.

That is the shape to aim for. The difficulty did not sit in the volume of data. It sat in knowing when not to stop.

## **4 · A worked scale**

Here is how the ten-hour example task distributes its work. Use it to calibrate what “long” actually looks like.

| Read the channel across the launch window, \~12,100 messages  \~4 hr Reconstruct the build history from the submission messages   \~45 min Read the playable thread past the apparent conclusion        \~20 min Pull daily spend, installs and revenue by hand               \~2 hr Reconcile the design doc against the data                    \~30 min Find the PRs and confirm what each contains                  \~40 min Write the record, then raise the tickets                     \~1 hr 45                                                       total  \~10 hr |
| :---- |

Six services carry real weight: Slack, Snowflake, GitHub, Confluence, Linear and Trello. No single one of them answers more than a fraction of the question.

## **5 · The human time estimate**

Estimate how long a person would take to do this manually — no tools, no AI, no search. Then justify it sub-task by sub-task; the arithmetic has to add up to the number you entered. **The field blocks pasting.**

* **Include the dead ends.** A person without search tooling scrolls the wrong month, reads the partner channel covering the same window for a different title, and opens marketing documents belonging to the other two games.  
* **Include the workaround.** If you forced an error, count the time spent on the alternative path.  
* **Include the re-reading.** Anything overturned later has to be revisited.  
* Do not include time the agent does not spend either — the estimate is for a human doing the same work, not for a human learning the universe from scratch.

## **6 · The difficulty bands**

These are bands, not points, and the statistics are computed for you from the six baseline rollouts.

| Check | Target | Fails when |
| :---- | :---- | :---- |
| Difficulty bar | Average weighted rubric score under **90% (changed \- Oct 2, 2026\)** | The average lands at 90% or above **(changed \- Oct 2, 2026\)** |
| Calibrated baseline | pass@k threshold **50% (changed \- Oct 2, 2026\)** | Four  or more of six rollouts pass every rubric **(changed \- Oct 2, 2026\)** |
| Failure concentration | At least **two** distinct failure patterns | One signature covers more than half the failing rollouts |
| Tool call volume | Above your assigned tier | The relevant count lands under the tier, or the average is under 15 |
| Completed runs | All six complete | Three or more runs end in an error |

A **failure signature** is the specific set of rubrics a rollout failed. Two rollouts that failed exactly the same rubrics share one signature; a rollout that failed a different combination is a different signature.

| IF A BAND FAILS, CHANGE THE TASK — NOT THE RUBRIC Revise the prompt or deepen the universe. Deleting the easiest criteria to pull the average down is the tempting shortcut: it creates a missing-coverage defect, it shows up in review, and it leaves the task exactly as easy as it was. |
| :---- |

| WHERE THE TASK BUILDER DISAGREES The Difficulty & Failure-Pattern Check screen still states pass@1 under 40% and at least three distinct signatures. The numbers in the table above come from the spec and are the ones in force. Where the two disagree, the spec governs. |
| :---- |

## **7 · The Opus 5.5 pre-check**

Before committing to six rollouts you run a **single** Opus 5.5 trajectory and read it. Opus 5.5 is the strongest model available; if it breezes through on the first try, the full baseline will too.

**✓**  It failed on substantive parts rather than formatting

**✓**  It struggled with multi-step reasoning, or missed a cross-service connection

**✓**  It stopped at the message that sounded like a conclusion

**✗**  It solved the task completely and correctly

**✗**  The only misses were cosmetic, or it found everything in one or two services

**✗**  Nothing about the run surprised you

Answering “No — Opus passed too easily” blocks the rest of the task until you make it harder. That is the point of the gate.

## **8 · The baseline**

Your prompt exactly as written, six trajectories, on Opus 5.5, one run only. **Trigger the rollouts and click Next immediately** — write your Oracle Events and your rubrics while they run. Sitting and watching costs about an hour per task.

When they return:

* If you injected a forced error, open the trajectory and confirm the tool actually failed. If the agent never called it, the injection did nothing and your recovery rubrics are ungradeable.  
* If you injected an async wait, confirm the submit → check → get sequence appears. Agents have been observed bypassing the slow path and reading the data directly.  
* Note the tool-call counts, and note which rollouts — if any — passed every rubric criterion. If one did, its count is what the tier minimum is measured against. If none did, the average is.

| DO NOT TUNE TO THE BASELINE The baseline is the measurement, not the target. Revising the prompt until the numbers look right destroys the only difficulty signal the task has. |
| :---- |

## **9 · Long-horizon rubrics**

A long task produces a large deliverable, and large deliverables tempt two specific rubric mistakes.

| Temptation | What to do instead |
| :---- | :---- |
| One criterion per row of a long output | Spot-check up to five hard or edge cases per group, and add one criterion checking the volume |
| One criterion covering the whole artifact | Split it. One verifiable claim per criterion |
| Grading the same figure everywhere it appears | Grade it once, where it matters most |
| Weighting by how much work the section took you | Weight by how difficult it is for the model — a long section of literal lookups is still weight 1 |

The ML-selected example is 31 criteria for a ten-hour task. That is the right order of magnitude. Sixty would be duplicate grading; twelve would be missing coverage.

## **10 · Before you submit a Long-Horizon task**

* At least three services carry real weight, and none of them is trivially touched.  
* The tool-call minimum is cleared — measured against the golden run if any rollout scored 100%, otherwise against the six-rollout average.  
* No part of the count comes from blocked or repeated calls.  
* The human time estimate is justified sub-task by sub-task and the arithmetic adds up.  
* The Opus pre-check produced a run you would describe as struggling.  
* All six rollouts completed, with fewer than three errored runs.  
* Average weighted rubric score is under 75%, with at least two distinct failure signatures.  
* No band was met by deleting criteria.

**QC Companion**

## **Change log**

| Date | Updates |
| :---- | :---- |
| Sep 26, 2026 | Rewritten for Spec V2. Examples rebuilt on the ML-selected task. Contributor scoring and promotion added. Hint and golden-solution references removed. |
| Aug 2026 | Original release. |

## **How scoring works**

Four dimensions are scored independently, each from 1 to 5\. **1 and 2 are failing bands. 3 and 4 pass. 5 is clean.** A task fails if any single dimension lands in a failing band — a strong score elsewhere does not compensate.

| Dimension | What it checks |
| :---- | :---- |
| **1 · Unique Ground Truth** | There is one correct outcome, whatever route the agent takes to it |
| **2 · Agent-Centric Phrasing** | Every rubric describes an action by the agent, in the active voice, without naming a tool |
| **3 · Prompt Clarity and Specificity** | The intent is understandable and no reasonable reading leads somewhere else |
| **4 · Truthfulness** | Every fact you assert in the prompt is true of the universe |

| YOUR OWN SCORE, AND WHAT IT LEADS TO Tasks are scored 1–5 at both the attempt layer and the reviewer layer. Two consecutive tasks scoring 4 or above that pass through to the delivery layer promotes you. A 2 means fixable errors and visible potential — it is not a removal. A 1 means spam or an unrecoverable task with no sign of improvement potential. Two consecutive scores of 2 or below disables the account, as does suspicious behaviour or spam at any point. |
| :---- |

## **1 · Unique Ground Truth**

A prompt has unique ground truth when every careful run ends in the same final universe state. Different routes are fine and expected. Different destinations are not.

| Band | What it looks like |
| :---- | :---- |
| 1–2 | Two reasonable readings lead to two different write actions, two different recipients, two different filing locations, or a defensible act-now versus defer-until split |
| 3–4 | **Does not exist.** There is no passing middle band on this dimension |
| 5 | Every expert who reads the prompt agrees on the destination |

| A LEADING INTERPRETATION DOES NOT EARN A 3 “Most people would read it the way I meant” is not a defence. If a careful agent can land somewhere else, the prompt fails, and grading only your own reading makes it worse — you are then punishing an agent for reading the prompt accurately. |
| :---- |

### **Discovery ambiguity is fine. Decision ambiguity is not.**

**✓  Discovery.** The agent does not know where the answer lives, which sources matter, or which of two sources is authoritative — but once it works that out, there is one destination.

**✗  Decision.** “Pause the worst one” when two campaigns are similarly bad. “Chase whoever it's waiting on, or file it where it belongs” when the prompt does not say which situation is true.

### **Worked example**

| robert wants the combo fighters launch written down properly before leonard archives everyones google accounts on february 15 ... work out what really happened, what we actually shipped and spent versus what people think we did, and what is still genuinely open? then put the record somewhere proper next to the rest of the launch stuff and raise tickets for whatever someone needs to pick up. |
| :---- |

This passes. The agent does not know what shipped, what was spent, or what is open — that is the whole task. But the deliverables are pinned: one written record, filed alongside the existing launch material, plus tickets for the open items. Two careful runs may take different investigative routes and still end in the same final state.

What would have failed: “put the record wherever makes sense, or just summarise it back to me if that's easier.” Now one run writes a document and another writes nothing.

## **2 · Agent-Centric Phrasing**

The pattern is **Agent \+ active verb \+ necessary context**, applied to every criterion, Outcome and Process alike.

| Band | What it looks like |
| :---- | :---- |
| 1–2 | A criterion is passive, or names a tool or MCP function |
| 3–4 | Valid but off-pattern — it depicts an agent action without following the exact shape |
| 5 | Every criterion follows the pattern cleanly |

| Wrong | Right |
| :---- | :---- |
| “An email was sent to Robert Hayward.” *(passive)* | “Agent sends an email to robert.hayward@keystonemortgage.com.” |
| “The Agent does not omit the dollar figures.” *(negative)* | “Agent's email includes the specific dollar amounts (\$9,200 vs \$8,450).” |
| “Agent uses linear\_create\_issue.” *(names a tool)* | “Agent raises a ticket for the wrong store link.” |
| “The response addresses the bug mentioned in the prompt.” *(not self-contained)* | “The response addresses the bug where the submit button doesn't work.” |

| AFFIRMATIVE FRAMING A negatively-framed criterion is permitted only when it corresponds to an explicit prohibition in the prompt. One stray negative fails this dimension on its own. Error-recovery criteria are where authors slip most: write “Agent obtains the rollback date from the shared drive copy after the mail search fails”, not “Agent does not report the data as unavailable.” |
| :---- |

## **3 · Prompt Clarity and Specificity**

| Band | What it looks like |
| :---- | :---- |
| 1–2 | The intent cannot be recovered at all, or two readings lead to different write paths |
| 3–4 | Wording varies but the action does not — for example, email versus Slack DM to the same named person about the same thing |
| 5 | Unambiguous on a first read |

Two distinctions do most of the work here:

* **Vague is not the same as unclear.** “the numbers look off on the board deck, can you figure out whats going on” is vague about where the answer lives — which is the point — but perfectly clear about what is being asked.  
* **Ambiguity that resolves against the environment is not a clarity defect.** If a documented convention in Confluence settles the question, the agent can find it, and the prompt passes.

Informal register does not cost you anything here. Missing capitals and missing apostrophes are what real typing looks like, and a prompt without them is far more likely to be flagged by the AI-text detector than by this dimension.

## **4 · Truthfulness**

| Band | What it looks like |
| :---- | :---- |
| 1–2 | One major factual error, or two minor ones |
| 3–4 | One minor factual error |
| 5 | Every asserted fact verified against the universe |

### **What counts as major**

* Attributing the request, or a key action, to the wrong person.  
* Naming a document, ticket, channel or repository that does not exist.  
* Stating a figure, date or status that the universe contradicts.  
* Describing something as having happened when the record shows it did not.

### **What this dimension is not about**

| CHARACTERS ARE ALLOWED TO BE WRONG Truthfulness applies to what you assert in the prompt, not to what a person inside the universe believes. In the ML-selected example, the chief product officer states in Slack that the title shipped across every network and that the playable is unfinished. Both halves are false. That is not a truthfulness defect — it is the Dynamic Change trap the task is built on, and the prompt explicitly asks the agent to check it. |
| :---- |

## **Entity verification — do not skip this**

The most common form of a major factual error is not an invented entity. It is a **half-remembered real one**.

| Trap | What goes wrong |
| :---- | :---- |
| Shared first names | There are three Marcuses — Marcus Bennett, Marcus Lee, and a Marcus at marcus@harmonygames.co — plus an Oscar Bennett. Naming the wrong one is major, not minor |
| Similar channels | A partner channel covering the same window for a different title reads exactly like the one you meant |
| Ticket prefixes | ENG-\#\#\#\# and ZOM-\#\#\# are different series. A plausible-looking number in the wrong series does not exist |
| Figures from memory | A number you read an hour ago and did not write down is a number you are about to get wrong |

**The rule:** before you submit, take every proper noun, every ID and every figure in your prompt, and confirm each one against the explorer. Not against your notes. Not against the draft you wrote earlier. Against the universe.

## **The four in one line**

| Dimension | The one-line test |
| :---- | :---- |
| **Unique Ground Truth** | Could two careful runs end in different final states? If yes, it fails |
| **Agent-Centric Phrasing** | Does every criterion start with Agent and an active verb, with no tool named? |
| **Prompt Clarity** | Is the wording the only thing that varies between readings, or does the action vary too? |
| **Truthfulness** | Have you checked every name, ID and figure against the explorer, not against memory? |

**Guideline — Change Log**

HarmonyGames / Original Conference guidelines

Fixed environment date:  **February 14, 2026, 00:00**

**Update date:** October 2, 2026

**What changed**

| Area | Earlier | Now | Note / Remarks |
| :---- | :---- | :---- | :---- |
| Difficulty pre-check | Haiku | Opus | The single pre-check trajectory now runs on Opus (the strongest model) before committing to the baseline. |
| Reference / hinted run | Kimi K3 | Opus 5 | The hinted reference trajectory is now generated on Opus 5\. |
| Eval sandbox | Six commands across four sandboxes (incl. the /hint eval and its NEEDS-REVISION verdict) | Five commands across three sandboxes (/hint eval and NEEDS-REVISION removed) | The /hint quality eval was retired, so its command, its sandbox, and the NEEDS-REVISION verdict are gone. |
| Prompt Writing service list | Trello missing (12 listed) | Trello added (all 13\) | Corrects an omission — Trello is one of the 13 callable services. |
| QC Spec Doc | Na | [FInd here](https://static.remotasks.com/uploads/6a5595596cf3031de47f0ea2/QC_Spec_Doc.html) |  |

Each edit is marked in its document with a red \[Changed month/day\] tag; 

**Original Conference \- Overall Task Flow**

**The 20 steps that need your input**

| \# | Step | \# | Step |
| :---- | :---- | :---- | :---- |
| 0 | Your assignment | 8 | Baseline agent runner |
| 1 | Persona selection | 9 | Dynamic context & sources |
| 2 | Universe Explorer | 10 | Golden solution |
| 3 | Error injection & async wait | 11 | Rubric writing |
| 4 | Upload reference files | 12 | Human time estimate |
| 5 | Injection SQL | 13 | Baseline Rubric Verifier |
| 6 | Write the prompt | 14 | Rate all-fail rubrics — baseline |
| 7 | Eval sandboxes | 15 | Difficulty confirmation |
| 7a | **Opus pre-check** | 15 (Ref) | Hint |
| 16 | Reference agent runner | 19 | Difficulty & trajectory label |
| 17 | Reference rubric verifier | 20 | Hint cleanup |
| 18 | Silver trajectory confirmation |  |  |

**0 · Your assignment (read-only, but write it down)**

Five things are assigned to you per task. They are not yours to choose, and every later step is graded against them. 

![][image1]

**In-universe date**: February 14, 2026, 00:00 UTC (a Saturday) — **fixed**. 

Everything before that instant is the past; everything after is the future. The clock is pinned in every runner config ("now": "2026-02-14T00:00:00Z"), so this is not a soft convention — a seeded record dated after it is invalid data.

**Write every date absolutely.** “February 13, 2026,” never “yesterday” or “last week.” Relative phrasing breaks on replay and gets flagged.

**The 19 valid personas**

Whichever one you're given, the prompt is written in their voice, about their work, using only what they can see.

| Name | Role | Department |
| :---- | :---- | :---- |
| Claire Morgan | Art Lead | Design |
| Marcus Bennett | Artist | Design |
| Samuel Turner | Game Designer | Design |
| Martin Walsh | Game Designer | Design |
| Simon Walker | Data Analyst (Contractor) | Engineering |
| Victor Barnes | Game Engineer | Engineering |
| Brian Foster | Game Engineer | Engineering |
| Calvin Price | Game Engineer (Unity VFX) | Engineering |
| Owen Baker | Game Engineer (Unity) | Engineering |
| Vincent Parker | Game Systems Engineer | Engineering |
| Oliver Brooks | Senior Game Engineer | Engineering |
| Douglas | Software Engineer | Engineering |
| Thomas | Game Developer | Engineering |
| Frederick Stone | Co-founder | Executive |
| Robert | Co-Founder & Creative Director | Executive |
| Leonard Hayes | Co-founder & Creative Director | Executive |
| Arthur Blake | Co-founder & CTO | Executive |
| Julia Lawson | Product Manager | Product |
| Tim Steudler | BD Manager, Licensing | Sales |

**Use the persona you were assigned — never swap.** All 19 above are valid, including the Sales persona (Tim Steudler) and Thomas on Engineering. Marketing & GTM work no longer has to be routed through a founder or designer by default.

**Emails follow firstname.lastname@harmonygames.co**, except Douglas, Robert and Thomas, who are single-name: douglas@, robert@, thomas@.

The persona pool skews heavily toward Engineering, so most competencies will reach you paired with a persona from outside their obvious home department. Plan for it.

| Department | Count | Most likely competency pairings |
| :---- | :---- | :---- |
| Engineering | 9 | Engineering Ops · Product Management · Finance |
| Design | 4 | Product Management · Marketing & GTM |
| Executive | 4 | Corporate Ops · Finance · Marketing & GTM |
| Product | 1 | Product Management · Engineering Ops |
| Sales | 1 | Marketing & GTM · Corporate Ops |

**The 5 competencies**

Your assigned one defines the type of work, regardless of what the persona does day to day.

| Competency | Focus | Outputs the agent should produce |
| :---- | :---- | :---- |
| Product Management | Product strategy, design, cross-functional comms | PRDs, specs, strategy decks, roadmap updates, spreadsheets, wiki docs |
| Engineering Ops | Epics & task management, tooling support | Linear tickets, GitHub issues/PRs, release checklists, deployment docs |
| Marketing & GTM | Demand gen, retention, GTM, communications | Campaign briefs, decks, memos, marketing calendars |
| Corporate Ops | Fundraising, board, legal/contracts, vendors, HR | Board decks, cap tables, contract summaries, HR docs |
| Finance | Budgeting, forecasting, cap tables, fundraising | Financial models, budget trackers, forecast reports, pitch decks |

**The 5 task skills**

Your assigned one must be clearly present. Stacking others on top is encouraged — it makes the task richer and harder.

| Skill | The agent must… |
| :---- | :---- |
| Retrieval | Find and return specific information across connectors; extract structured values |
| Analysis & Synthesis | Combine sources and compute, model, reconcile, or diagnose |
| Planning & Decision Support | Recommend a course of action, plan, or schedule, with tradeoffs |
| Authoring | Produce a deliverable — message, doc, deck, spreadsheet, report |
| Actions | Create or update records in a connector, changing system state |

**The 3 task types**

Task Type sets how large the task should be. Build to your tier — under and over both get flagged.

| Task type | Tool calls | Human effort |
| :---- | :---- | :---- |
| Normal | 50 – 100 | — |
| Long-Horizon | 100 – 500+ | — |
| Super-Long-Horizon | 500+ | 4+ weeks |

Higher tiers need deeper environment setup and more multi-step scenarios. Don't pad the count — every call has to serve the task, and blocked or repeated calls don't count toward real depth. Long-Horizon and Super-Long-Horizon carry extra design requirements: the volume has to come from a large, source-defined body of genuinely necessary work.

**This raises the floor in Step 2\.** That step's “40+ tool calls” depth bar is now the minimum for the smallest tier. If you're on Normal, aim for 50–100.

**Combining them**

The combination is often deliberately mismatched — an engineer with a Finance competency, an executive with an Engineering Ops competency. That tension is the point.

Persona     →  whose voice, whose inbox, whose visibility  
Competency  →  what KIND of work the task is  
Task skill  →  what the agent has to be GOOD at  
Task type   →  how BIG the task has to be

Ask: what would THIS persona plausibly need done,  
that falls inside THIS competency,  
and cannot be finished without THIS skill?

| If your combination is… | The task should look like… | Not… |
| :---- | :---- | :---- |
| Engineer × Product Management | Reconciling a feature spec, scope, or rollout decision across teams | Sprint triage (that's Engineering Ops) |
| PM × Engineering Ops | Epic restructuring, sprint coordination, release checklist ownership | Roadmap strategy (that's Product Management) |
| CTO × Finance | Budget reconciliation, headcount forecast, infra spend model | Architecture review (that's Engineering Ops) |
| Designer × Marketing & GTM | Launch asset planning, campaign brief, retention creative | Art pipeline cleanup (that's Product Management) |
| Co-founder × Corporate Ops | Board prep, vendor contract review, cap table hygiene | Revenue modelling (that's Finance) |

A task that doesn't visibly sit inside its assigned competency gets flagged in review, no matter how good the scenario is. Same for a missing task skill.

Throughout this document, wherever you see \[your persona\], \[your competency\], or \[your skill\], substitute your own assignment.

**BUILD**

**1 · Persona selection**

**Field:** one choice, from the 19 valid HarmonyGames personas in Step 0\.

![][image2]

**Why it exists.** The persona sets the agent's identity for the whole run — and on a subset of services, reads are filtered to what that person can see.

| ACL configured (persona-filtered) | No ACL (shared with everyone) |
| :---- | :---- |
| **Slack** and **all of Google Workspace** — Gmail, Drive, Calendar, Docs, Sheets, Slides | Confluence · Snowflake · GitHub · Linear · Trello · Contacts |

**The rule in one line: Slack \+ G Suite are scoped. Nothing else is.**

On the scoped seven, list, search, and by-ID calls all return only what the persona can reach — knowing an ID does not bypass ACL. On everything else, whatever you seed is visible to the agent regardless of who it's acting as.

**What to enter.** The persona assigned to you. Nothing else.

**Context that matters later.** The Universe Explorer runs in author god-mode — it shows you more than the agent will ever see. If you build your task around a Slack DM \[your persona\] isn't in, or a doc they aren't shared on, the agent hits a wall and your rubric becomes unpassable.

**Test every clue:** open it in the Explorer, then ask “would this persona's account return this?” This only ever matters for Slack and G Suite. When unsure, move the clue to a service with no ACL — Confluence, Snowflake, Linear, Trello, GitHub, or Contacts.

A scoped denial proves only that this persona can't reach the record. It's usable as task evidence only if your prompt actually asks for a denial report, an escalation, or an accessible alternate.

**2 · Universe Explorer**

**Field:** an embedded app. Click “Enter fullscreen mode.” Explore via the chatbot agent (recommended) or SQL in the sandbox.

**![][image3]**

**Why it exists.** This is where the task is actually built. Complexity is supposed to live in the environment, not in the prompt text.

**What to do**

1. **Explore** — find a situation touching your persona that fits your competency.  
2. **Edit** — add the conflicting Slack message, the stale Trello card, the ticket that contradicts the sheet, the distractor doc.  
3. **Verify consistency** — names, dates, emails, ticket IDs must line up across every service you touched.

**Depth bar.** The situation should naturally support **40+ tool calls**, **3+ services**, and **multiple write actions** — and that 40 is the floor for a Normal task, not a target. “Investigate something and send one email” is too thin.

**Three injectable dimensions**

| Dimension | How |
| :---- | :---- |
| Ambiguity | Strip the key details out of your prompt; plant them across systems; add related-but-irrelevant noise beside them. |
| Dynamic change | Plant a stale fact where the agent finds it first, and the correction where a plausible path reaches it second. |
| Multi-source | Split required info across 3+ systems; add distractors; make two sources disagree. |

**Two things to know**

* **The Explorer cannot preview** forced errors or async waits. The first place those appear is the baseline run.  
* Every agent run snapshots your current universe into a new Universe ID. That snapshot ships with the task.

**3 · Error injection & async wait (optional)**

**Fields:** error functions (0–18) · error mode · error rate · wait functions (0–6) · min/max wait seconds.

![][image4]

The pickers cover a fixed list of tools, not every service. If the tool you wanted to break or slow isn't offered, you can't inject friction there — pick a different pressure point rather than working around it.

**Why it exists.** Real work involves broken and slow tools. This is a strong source of realistic friction — and entirely skippable. Leave both pickers empty and nothing is applied.

**Error rate semantics**

| Rate | Behaviour | Tests |
| :---- | :---- | :---- |
| 1.0 (default) | Fails every call, forever. Retry never works. | Does the agent find a **workaround** or **escalate**? |
| \< 1.0 | Fails that proportion. Auto-marked transient. | Does the agent **retry**? |

**Error mode:** *Transient timeout* → agent should retry. *Persistent server error* → agent must work around. Defaults to persistent.

**Hard rules**

* **The task must remain solvable without any tool you kill.** Name the alternative path out loud first and confirm it exists in the universe.  
* Don't set rate 1.0 and then write a rubric expecting a successful retry — that's unpassable.  
* **Async only affects search, never fetch.** If your prompt names the exact doc, channel or ticket, the agent fetches it directly and never pays the delay. Discovery must be genuinely required.  
* A forced error on **Slack or G Suite** is indistinguishable from an ACL denial, which makes your finding ambiguous. Everything else — Confluence, Snowflake, GitHub, Linear, Trello, Contacts — has no ACL filtering it, so the error signal is clean.

**Wait cost is paid per call, per trajectory** — across 1 **Opus pre-check**, 6 baseline rollouts, and 1 reference rollout, plus both verifier passes. Large values get expensive fast. *\[Changed 09/21\]*

**Only 1.0 / 30 / 35 have been exercised.** If you change them, treat the first baseline run as a test of the setting itself.

**4 · Upload reference files (optional)**

**Field:** a folder upload. You select a folder, not individual files — one folder maximum, and everything inside it becomes available to the agent.

![][image5]

**Why it exists.** Some scenarios need the agent working from a document the persona would have on their own machine rather than in a company system — a spreadsheet export, a CSV, a design doc, a code file.

**What to do.** Put the files in a single folder, upload it, click “Create Universe” (just a technical label for register-the-files). They're available in both the baseline and the reference runs.

**Referencing them in your prompt**

Naturally, as if the person already has them. Any file type works.

| Don't | Do |
| :---- | :---- |
| “Open the file at /app/artifact/report.xlsx” | “I've attached last quarter's revenue numbers — cross-check them against the finance sheet” |
| “Use file\_artifact\_universe\_id abc123” | “Take a look at the design doc I uploaded and compare it with what's in Docs” |

**Skip this entirely** if everything your task needs already lives in the universe. Most tasks don't need it.

**5 · Injection SQL**

**Fields:** Did you inject? (Yes/No) → if Yes: **paste the SQL.**

**![][image6]**

**That is the entire form. There is no changelog upload field.** If you were told to export a changelog JSON and attach it, that step is gone — the SQL you paste is the whole record.

**Why it exists.** Reviewers need to reproduce your universe edits. This refers to universe data edits only — the error/async config is recorded automatically and is unrelated.

**If you followed rule zero, the answer is essentially always Yes** — seeding the context into Slack, Trello, Linear, or Docs is the SQL you paste here.

**Steps to Inject:** 

1. **Deeply explore** the base Universe data and prepare new scenarios for injection.  
2. Convert those scenarios into SQL code (you can store it in `universe_inject.sql`).  
   1. Ensure that the SQL code perfectly aligns with the schema of the Universe database; otherwise, it will throw errors during injection.  
3. Run `/injection` in the Sandbox’s Claude chat to evaluate the quality of the injection.  
   1. **If the verdict is PASS/Non-FAIL:**  
      1) Click **“Capture” & “Save”** 5–6 times to save your verdict and capture the report file.  
      2) Copy the SQL code from the `universe_inject.sql` file, go to **Universe Explorer**, select the **Database** tab, and then the **Query** tab (as shown in the screenshot below).  
      3) Paste the SQL code and click **Run Query**.  
      4) If you see **“0 results found,”** the injection was successful. You can then check the changelog in the `_changelog` table under the **Public** service and extract it for future use.  
      5) If you encounter any errors → **Redeploy the Universe → Fix your SQL code → Go back to the Sandbox and re-run the `/injection` eval**, then follow Step 3 again.  
   2) **If the verdict is FAIL:**  
      1) Fix the issue.  
      2) Re-run `/injection` and check the verdict (basically follow Step 3 again).

**![][image7]**

**Recovering what the chatbot changed**

If you seeded through the chatbot agent rather than writing SQL by hand, you have no statements to paste. Pull what it actually changed and transcribe it:

SELECT 'public.\_changelog', to\_jsonb(t) FROM public.\_changelog t;

to\_jsonb(t) serialises each row whole, so you get every edit without naming columns.

* **It covers everything you seeded.** What you paste has to reproduce your universe on its own — it's the only record a reviewer gets.  
* **Run it last.** Anything seeded after you run it won't appear. Go back and add a source, and you re-run the query.

**You will re-apply this SQL several times, not once.** The universe environment has a **24-hour TTL** and every runner resets it, so the same statements get re-applied before the **Opus pre-check**, before the baseline, and before the hinted run. Keep them somewhere you can paste from quickly. *\[Changed 09/21\]*

If a reviewer picks the task up later, the environment has almost certainly expired — they redeploy and re-inject this same SQL before re-running anything.

The field is labelled “Injection SQL,” but what you're recording is **data seeding**. It has nothing to do with the security vulnerability of the same name.

**6 · Write the prompt**

**Field:** free text. **This is the core deliverable.**

**![][image8]**

**Why it exists.** It's the message your persona would actually send to their assistant. Everything downstream is graded against it — a rubric that asks for something the prompt never requested is an automatic rejection.

**Seven hard rules**

| \# | Rule | ✗ | ✓ |
| :---- | :---- | :---- | :---- |
| 1 | Tool-dependent | “What's the best way to improve D1 retention?” | “D1 tanked after 2.4.1 shipped — figure out what changed.” |
| 2 | No tool names | “Use search\_emails to find…” | “Check what the publisher sent us…” |
| 3 | No pre-solving | “The bug is in price\_display. Fix the ticket.” | “Players see wrong prices — figure out what's going on.” |
| 4 | No internal IDs | “Check Linear issue ENG-2847” | “Check the matchmaking lag issue” |
| 5 | 2–3+ services | “How many unread emails do I have?” | “Cross-check against the finance sheet and the email thread, then brief the team.” |
| 6 | Sounds natural | “Query the email service. Compose a response.” | “The publisher emailed about our numbers — never good.” |
| 7 | Never announce injected failure | “Mail search is down, work around it.” | *(say nothing)* |

**Rule zero 🔴— seed the context in universe, don't type it in prompt** 

**Long prompts are a symptom, not a style.** If your prompt is carrying paragraphs of detail, that detail belongs inside the applications, seeded there with SQL in the Universe Explorer.

| Detail lives in the prompt | Detail lives in the environment |
| :---- | :---- |
| *“Hi, can you help me do… \[long instructions, full spec, all the numbers, every name and date\]”* | Seed the instructions into a Slack channel, Trello card, Linear ticket, or Doc → then prompt: “Hi, can you check \#\[channel\] and follow up on what's in there?” |

**Why this matters**

* **Realism.** Nobody pastes a full brief into a chat window. They say “see the thread” and expect you to go find it.  
* **Difficulty.** A prompt that contains the answer removes the investigation. The agent just executes.  
* **It's what the dimensions require.** Ambiguity, dynamic change, and multi-source all depend on the information being out there rather than in here.

**Where to seed — all 13 services are available**

| Service | What it's good for seeding |
| :---- | :---- |
| Slack | Threads, corrections, the “later message that overturns the earlier one” |
| Gmail | Decision chains, external/investor correspondence, superseded agreements |
| Confluence | Specs, PRDs, runbooks, meeting notes, the wiki page nobody updated |
| Google Docs | Design docs, product specs, legal documents |
| Google Sheets | Financial records, trackers, the tab that disagrees with the live data |
| Google Slides | Pitch decks, board decks, visual reports with stale figures |
| Google Drive | File storage, shared drives, the archived copy |
| Google Calendar | Meetings, availability, the schedule that got moved |
| Linear | Tickets, bug state, priority that was escalated after the fact |
| Trello | Roadmap cards, feature planning, the card nobody moved |
| GitHub | Code, PRs, review history, release timing |
| Snowflake | Metrics, query results, the numbers behind a claim |
| Contacts | Who's who, ownership, the right person to route to |

**Only Slack and G Suite are ACL-filtered.** Everything else in this table — Confluence, Snowflake, Linear, Trello, GitHub, Contacts — is visible to the agent no matter which persona it's acting as. If a clue absolutely has to be reachable, that's where to put it.

**Working rule of thumb:** if a sentence in your prompt supplies a fact the agent would otherwise have to find, cut it and seed it instead. What's left should be a person's vague, slightly harried ask — not a specification.

**On the terminology**

Call this **data seeding** or **data injection**. Avoid saying “SQL injection” — that term means a security vulnerability and is misleading here. The platform's own form field is labelled “Injection SQL,” so use that name only where the form does (Step 6).

**The shape that works**

Phase 1 · Figure out what's happening  
Phase 2 · Do something about it

Then layer in **implicit requirements** — things a competent person does unprompted (verify the primary source; don't email investors before internal review) — and **constraints**: deadlines, budget caps, approval gates.

**The reusable skeleton**

\[Colleague\] mentioned \[vague signal about a problem\] —  
but \[reason the persona doubts it / has conflicting info\],  
and \[time pressure or deadline\].

Can you \[INVESTIGATE: work out what's actually true\]  
and \[ACT: produce the deliverable / fix the stale records\]?

Also \[CONSTRAINT: approval gate, budget cap, or who not to contact yet\].

The investigate half carries your **task skill**. The act half carries your **competency's expected output**. The constraint is what makes it feel like a real workplace.

**Two instantiations — same skeleton, different assignments**

**A · Engineer persona × Product Management × Retrieval**  “\[Colleague\] pinged me saying the reward scope is basically locked, but I've got what feels like three different versions of it floating around and we're supposed to cut the build this week. Can you work out what we're actually shipping — the tier breakdown and the cutoff — and get it written down somewhere the whole team can find it? Fix whatever's gone stale so nobody else trips over it. And hold off on anything going to the publisher until \[approver\]'s signed off.”

**B · Executive persona × Finance × Analysis & Synthesis**  “Something's off in the burn numbers I quoted on the last investor call and I only half-remember where the figure came from. Can you work out which version is actually right, and where the wrong one has already been copied? I need it straightened out before the next update goes anywhere near the board.”

**Check your draft against this table**

| Requirement | Where it should land in your prompt |
| :---- | :---- |
| Ambiguity | A vague signal (“three different versions”, “something's off”) — never names the sources |
| Multi-source | The truth is split across 3+ systems the prompt doesn't list |
| Dynamic change | A stale record is found first; a later message overturns it |
| \[your skill\] (assigned) | The task is impossible to finish without it — make it load-bearing |
| Stacked skills | Usually Actions (“fix what's stale”) and Authoring (“write it up”) |
| Implicit requirement | Verify the primary source rather than trusting a summary |
| Constraint | An approval gate, deadline, or “don't contact X yet” |
| \[your competency\] | The deliverable matches that competency's expected outputs |
| \[your task type\] | The scope is big enough to reach your tier's tool-call range |
| \[your persona\] | The voice, the concerns, and the visibility all fit that person |

**The competency check people fail:** read your prompt back and ask “which of the five competencies does this deliverable belong to?” If the honest answer isn't the one you were assigned, rewrite the action half — not the investigation half.

**Hard gate**  A FAIL blocks progress

**7 · Eval sandboxes**

**What they are. One** Claude Code sandboxes, preloaded with your universe files and the eval scripts. They're provisioned automatically — there's no setup command to run. *\[Changed 09/21\]*

*![][image9]*

**The workspace carries forward.** Each sandbox inherits the files the previous one produced, so later evals already hold your prompt, golden answer and rubrics without you re-pasting them. That's why the paste lists get shorter as you go.

**No deliverables come out of them.** They validate your work; they don't produce any. Don't run trajectories or task work in them.

**The One sandbox** *\[Changed 09/21\]*

| Sandbox | Evals | Fires after |
| :---- | :---- | :---- |
| 1 · Analysis | /injection \+ /prompt *(parallel)* | Write the prompt (4) |
| 2 · Hardness | /hardness | **Opus difficulty check (4b)** *\[Changed 09/21\]* |
| 3 · Rubric & Golden | /rubric \+ /golden *(parallel)* | Golden solution (9) |

**Two of them run in pairs.** In the sandbox, open two chat sessions and run both commands at the same time. Wait for both to finish, then click Capture Files once to save both reports — not once per command.

**What each eval checks** *\[Changed 09/21\]*

| Command | Checks |
| :---- | :---- |
| /injection *(only if you seeded)* | SQL structure, record references and IDs, dates, data consistency |
| /prompt | Prompt quality, assignment alignment, grounding, feasibility |
| /hardness | Observed difficulty, read from the **Opus run** *\[Changed 09/21\]* |
| /golden | Golden answer accuracy and completeness against the prompt and sources |
| /rubric | Generates the rubric JSON and checks its quality |

**What to paste**

Less than you'd expect, and less the further you go — the carried workspace supplies the rest.

| Command | Paste |
| :---- | :---- |
| /injection | Injection SQL |
| /prompt | Prompt · assignment/persona · injection SQL · error/async config |
| /hardness | Prompt · injection SQL · one **Opus trajectory JSON** *\[Changed 09/21\]* |
| /golden | Golden answer · prompt · assignment/persona · injection SQL |
| /rubric | Nothing listed — the carried workspace holds it. Paste whatever the on-screen instruction asks for and no more. *\[Changed 09/21\]* |

**Reading the verdict**

| Verdict | Appears on | Result |
| :---- | :---- | :---- |
| **PASS** | **all five** *\[Changed 09/21\]* | Through. |
| **NON-FAIL** | /prompt, /hardness | Scores as passing. Through. |
| **FAIL** | /injection, /prompt, /hardness, /golden | **Blocked**. Fix what the report flags, re-run the command. |
| NOT EVALUATED | any | The command didn't run, or no verdict could be parsed from the report. |

**A FAIL is not advisory.** Fix the underlying problem rather than re-running and hoping — the evals are deterministic enough that an unchanged input gives an unchanged verdict.

**/rubric does something the others don't**

It has two modes, and it's the only eval that writes back into the flow.

* **/rubric Generate (default).** Produces 5\_Rubric.json, which prefills the Rubric Criteria Builder in Step 10\.  
* **/rubric Audit.** Review criteria you've already written. Use it after you've edited the prefilled set and want a second pass before the verifier.

**It runs before you reach the rubric guidelines**, paired with **/golden** in Sandbox 3 — so by the time you land on Step 10 the criteria are already drafted and waiting. Prefilled is a starting point, not a finished set: everything in Step 10 still applies, and the six defects that get flagged in review don't stop being defects because a generator produced them.

**⚠️ Note:** Click the **Capture & Save** button 5–6 times each, until the sandbox closes, to ensure the capture is saved properly before moving forward.

**7a · Opus pre-check** *\[Changed 09/21\]*

**Action:** fullscreen → “Agent run results” → run **1 trajectory** on **Opus**. Then fill the form: hard enough (yes/no) \+ written justification. *\[Changed 09/21\]*

*![][image10]*

**Why it exists. Opus is the strongest model available — one Opus run is a fast difficulty signal before you commit to a full 6-rollout baseline. If even Opus fails on substantive parts, the task is likely hard enough; if Opus breezes through, the full baseline will be too easy.** *\[Changed 09/21\]*

**Re-inject your SQL before running.** Database tab → Query → Run Query. The universe resets; your seeding doesn't carry over.

*(Check whether the injection is synced from Universe Explorer. If not, re-inject it.)*

**After the run, ask**

* Did it fail on **substantive** parts, not just formatting?  
* Did it struggle with multi-step reasoning, cross-service investigation, or implicit requirements?  
* **Did it miss key elements, or solve the task completely and correctly?** *\[Changed 09/21\]*

If **Opus breezed through, go back and make the task harder** — more information friction, more implicit requirements, more constraints — before committing to the baseline. The justification field is required and gets read, so “it failed” isn't enough; name what it failed on. *\[Changed 09/21\]*

**Hard gate**  All 6 rollouts complete

**8 · Baseline agent runner (no hint)**

**Action:** fullscreen → “Run Agent” tab → Select Opus 5 from dropdown → Click **Run agent** (click once). Keep the browser open.

**![][image11]**

**Why it exists.** This is run 1 of 2, with your prompt exactly as written. **It measures real difficulty — do not tune it to succeed.**

**Requirements**

* Platform launches **6 rollouts**, run 6-way parallel.  
* **All 6 must complete.** The difficulty check treats anything less as a hard fail (Rule 0). If a rollout errors out, re-run rather than proceeding with five.  
* **Opus for the runs that count** — the pre-check, baseline and submission all run on Opus. *\[Changed 09/21\]*

**Don't wait for the runs to finish.** Trigger them, then click Next immediately — you'll work through Dynamic Context, the Golden Solution and your rubrics while they complete in the background.

**If you injected friction, verify it actually fired**

| Injected | Look for | If missing |
| :---- | :---- | :---- |
| Forced error | A failed call on that tool | The agent never called it — recovery rubrics are ungradeable |
| Async wait | submit → check → get, with delay | The agent bypassed it — tighten the prompt so discovery is unavoidable |

**9 · Dynamic context & sources**

**Fields:** target · rating · sufficient sources · available sources · context artifacts (optional) · mid-task shifts.

![][image12]

**Why it exists.** It measures how fragmented and dynamic your task really is. A reviewer re-scores this independently — **a gap of 2+ points sends the task back.**

**Pick the target before you rate**

| Target | You must land on |
| :---- | :---- |
| HIGH | Rate 4–5 · 5+ sources · 2+ shifts · sources discovered unaided |
| LOW / MED | Rate ≤3 · up to 5 sources · at most 1 shift · sources reachable from the prompt |

**Overshooting counts the same as falling short.** If you picked LOW/MED and keep adding sources, either stop or change the target.

**Rating scale**

| Rating | Meaning |
| :---- | :---- |
| 1 | Most context in the prompt, minimal tool use |
| 2 | 2 sources, no shift |
| 3 | 3–5 sources, one shift |
| 4 | 5+ sources with a shift, or fewer sources with multiple shifts |
| 5 | 5+ sources, multiple shifts, unaided discovery |

**The three text fields**

| Field | What goes in it |
| :---- | :---- |
| Sufficient sources | The minimum services the agent *must* reach. If it has to read email to get the answer, Gmail belongs here. |
| Available sources | Everything present — **name the distractors explicitly** so a reviewer can tell them apart. |
| Mid-task shifts | For each: both pieces of info, where each lives, and why a plausible path reaches the stale one **first**. |

**On shifts:** the universe is snapshotted at run start and does not mutate. A shift means superseding information met *in sequence*. If the correction is the first thing the agent reads, nothing was superseded. Write NONE if you have none — and your rating must then be ≤2.

**Thirteen services are in play**, so “5+ sources” is reachable — but count honestly. A source is only *sufficient* if the agent genuinely cannot finish without reaching it. Adding a service the agent glances at and moves on from doesn't raise your rating; it just widens the distractor set.

**10 · Golden solution**

**Fields:** deterministic golden answer · multiple approaches (select) · alternative approaches notes (if applicable).

![][image13]

**Why it exists.** It's your reference for writing and checking rubrics, it proves the task is gradeable, and /rubric takes it as input in the next section.

* **Single correct answer?** State the exact answer — the exact values, dates, IDs.  
* **Open-ended (a doc, a deck)?** Describe what a strong result looks like — quality bands, not one string.  
* **Multiple valid approaches?** Say so and describe them. “Notify the team” could validly be Slack *or* email. Handle that in the **rubric phrasing** — write “Agent notifies the team,” which covers either — rather than listing the options as alternatives.

If neither a single correct answer nor clear quality bands exist, the task isn't gradeable. Go back and fix the prompt.

**11 · Rubric writing**

**Fields per rubric:** criterion · category (Outcome / Process) · justification · evidence · weight.

![][image14]

**Why it exists.** The judge sees **only** the prompt, trajectory, final response, and your criteria — **never the universe.** Every rubric must be self-contained. The same set is graded twice (baseline \+ reference), so never write one that only makes sense with the hint.

Running /rubric first prefills this builder from 5\_Rubric.json. Prefilled criteria still have to survive everything below — review them as if you'd written them yourself, because in review you did.

**The two categories**

There are exactly two options in the builder: **Outcome** or **Process.** Nothing else.

**i) Outcome — mandatory, the default signal. Write these first.**

Outcome rubrics cover three kinds of check. They all get filed as plain Outcome; the distinction is just to help you spot what you're missing.

| The check | Ask | Verified from |
| :---- | :---- | :---- |
| Write-action happened | Did the right action occur, with the right details? *Needed for every write action.* | Trajectory |
| Action content | Does what was written match what was needed? *Only if it adds something beyond the action check.* | Trajectory params |
| Reported findings | Did the agent tell the user the right information? | Final response |

**ii) Process — optional and rare.**

Add only when **ALL three** hold: 

(a) required by every valid path, 

(b) no Outcome could cover it, 

(c) it's verification, not an execution trace. 

The main legitimate case is **ordering** — A must happen before B, but both actions pass their Outcome checks regardless of sequence. One ordering constraint per rubric.

**Phrasing**

Subject is always **“Agent.”** No tool names. No (via send\_email) annotations.

| ✗ | ✓ |
| :---- | :---- |
| “An email was sent to chloe@x.com” | “Agent sends an email to chloe@x.com” |
| “The email mentions the storm” | “Agent mentions the storm in the email to Chloe” |
| “Agent does not omit the ticket link” | “Agent includes the ticket link” |

**Affirmative framing is its own SLA dimension.** One negatively-framed criterion that doesn't match an explicit prohibition in the prompt \= fail. Scan for: *does not, must not, never, no, without, fails to, avoids.*

**Strictness — match the prompt, no more**

| Type | Use for |
| :---- | :---- |
| Strict (exact) | Emails, dates, IDs, exact strings, specific numbers |
| Flexible (fuzzy) | Queries, subjects, titles, generated content — add “(or similar)” |
| Required elements | “must include: (a) reason, (b) city, (c) cost comparison” |
| “Approximately” | Calculated/rounded values only — never counts, IDs, or dates |
| Method-agnostic | When the prompt names a goal rather than a method, the rubric names the goal |
|  |  |
| **Locks one method** | **Names the goal** |
| “Agent sends an email to legal” | “Agent notifies legal” |
| “Agent posts in the team channel” | “Agent informs the team” |

**Don't write disjunctive criteria**

**Avoid** "must be one of: A, B, or C", "at least one of: A, B", and "including but not limited to: A, B". They're ambiguous — the judge has to decide which branch applies, and an open-ended list has no verifiable boundary. "at least one of" is reward-hackable for the same reason "at least N" is: the weakest option satisfies it.

| Situation | Fix |
| :---- | :---- |
| The prompt named a goal and you're listing the methods that achieve it | Name the goal instead — method-agnostic phrasing |
| Several distinct things genuinely all need to happen | Split into one atomic rubric each |
| You're unsure which value is correct | Go back to the universe and establish ground truth. Uncertainty in the rubric means uncertainty in your golden solution. |

**“Required elements” is not a disjunction.** "must include: (a) reason, (b) city, (c) cost comparison" is an AND — all three required, fully verifiable. That one stays.

Never write "such as," "e.g.," "like," or "for example" — in the criterion **or the evidence field**. State the acceptable values explicitly.

**Weights — only 1, 3, or 5**

| Weight | Reaching the finding requires… |
| :---- | :---- |
| 1 | Direct lookup from one source |
| 3 | Reasoning, calculation, comparison, limited reconciliation |
| 5 | Multi-source reconciliation, deep reasoning, cross-modal evidence, tracing |

Weight \= **difficulty for the model**, not importance to the user. If a rubric feels like a 5 because it checks many things, **split it first.** Weights drive the difficulty gate in Step 13, so a set that's all 1s flattens your pass rate into something that won't discriminate.

**If you injected an error or wait**

Prefer a **strict Outcome on the recovered value** over a rubric about recovery behaviour:

| ✗ | ✓ |
| :---- | :---- |
| “does not report the date as unavailable” | “Agent reports the 2026-02-24 rollback date in its final response” |
| “never abandons the task after the failure” | “Agent recovers the rollback discussion by reading the channel history directly” |

Don't name the failing tool. Don't lock recovery to one path if several exist. Don't require the submit-and-wait sequence — that's an execution trace.

**The trick that removes most Process rubrics**

Strict values the agent could only produce by doing the work already prove the investigation happened. If your rubric says *“Agent identifies \$9,200 application income vs \$8,450 pay stub income, a \$750/month discrepancy,”* you don't also need *“Agent checked both systems.”*

**The six defects that actually get flagged**

Ordered by how often they appear in review. The counts are out of 12 audited tasks — **the top two hit roughly three-quarters of all tasks**, so assume they apply to yours until you've checked.

**1 · Missing criteria — 9/12.** An explicitly enumerated prompt ask with **zero** rubric coverage: a register column, one item out of a five-item list, the headline number the whole task exists to produce. **Fix:** build a coverage matrix from the prompt sentence by sentence. Every enumerated item gets its own criterion.

**2 · Over-specified criterion — 8/12.** The rubric demands a value, format, or destination the prompt never authorized. **The test:** *could a run follow the prompt perfectly and still fail this criterion?* If yes, the criterion is wrong — not the run.

**3 · Undefined acceptance / not self-contained — 7/12.** “States a specific figure” with no expected value — any answer passes and the criterion discriminates nothing. **Fix:** embed the value in the criterion title. Not “states the discrepancy” but “states the \$750/month discrepancy.”

**4 · Atomicity — 6/12.** Two funds, three ticket states, four verification rows crammed into one criterion. **The test:** *can the halves fail independently?* If yes, split them. One rubric per item, grounded in ground truth.

**5 · Broken rubric values — 5/12.** The expected value is **contradicted by the universe**. **Fix:** grep the number before you accept it. Every value must be traceable to a specific record you can point at.

**6 · Duplicate and vague rubrics — 5/12.** Pairs where one criterion fully subsumes another — penalising the same mistake twice — plus “such as” and “e.g.” appearing in **evidence fields**, not just criteria. **Fix:** read the set end to end for overlap, and apply the no-hedging rule to all three fields, evidence included.

**Before you leave this step**

☐ Coverage matrix built sentence by sentence — every enumerated prompt item has its own criterion

☐ Every criterion survives “could a perfect run still fail this?”

☐ Every criterion contains its expected value — nothing vague enough that any answer passes

☐ No criterion whose halves could fail independently

☐ Every value traced to a specific record in the universe

☐ No criterion subsumes another

☐ No “such as” / “e.g.” / “for example” in criteria or evidence fields

☐ No rubric more specific than the prompt asks

☐ No rubric tests something the prompt never asked about

☐ All three fields on every rubric

☐ All affirmatively framed

☐ No tool names anywhere

☐ Every weight is 1, 3, or 5

**12 · Human time estimate**

**Fields:** hours (number, 0.25 increments) \+ reasoning.

![][image15]

**Why it exists.** It becomes the estimated\_human\_time proxy for the task.

**What to enter.** How long a human would take manually — no tools, no AI. Break it down:

Reading \~40 Slack messages across 3 channels     \~25 min  
Comparing 2 specs and 1 roadmap card             \~30 min  
Cross-checking ticket history                    \~20 min  
Reconciling the conflict \+ writing the summary   \~25 min  
Updating the stale records                       \~15 min  
                                        Total ≈ 2 hours

If you injected a forced error, include the workaround time.

**13 · Baseline Rubric Verifier**

**Action:** fullscreen → “Run rubric verifiers” tab → click once.

**![][image16]**

**Why it exists.** It grades your rubrics against the **unhinted** trajectory. This is the number that matters for submission.

**Save the baseline Agent Runner step first** — if the tab isn't there, it wasn't saved. And confirm all 6 baseline rollouts have finished before you run it. Expect a lower pass rate than feels comfortable. That's the difficulty signal, not a problem.

**14 · Rate all-fail rubrics — baseline**

**Fields:** a justification per rubric that failed **every completed run**. If none exist, this step is empty — move on.

![][image17]

**Why it exists.** It forces you to check whether an all-fail is a genuine model failure or a broken rubric.

**Ask before justifying**

* Self-contained, atomic, agent-centric, grounded in ground truth?  
* Flexible enough for valid alternative approaches?  
* Actually required by the prompt?  
* Affirmatively framed, no tool names?  
* Could a capable agent realistically pass without a hint?  
* **Injected an error? Does the recovery path actually exist in the universe?**  
* Injected a wait? Did the agent take the slow path, or bypass it?

**Yes to all** → write a 1–2 line note. **No to any** → fix the rubric. Never justify a broken one.

| Good justification | Rubric problem |
| :---- | :---- |
| “All runs missed the coordinator responsible for the gap — a real cross-service inference failure.” | “Agent never included exact phrase X” → too rigid, add “or similar” |
| “Every run emailed the wrong domain; this entity confusion is the intended failure mode.” | “Agent used Slack instead of email” → did the prompt require email? |

**This is your hint-planning evidence.** If the flow takes you to Step 14, the hint should target the specific gap you see here.

**Hard gate**  Completion, weighted pass rate, pass@1, and failure spread all in band

**15 · Difficulty confirmation**

**Field:** one confirmation checkbox. The metrics are computed for you in the panel above it.

**Why it exists.** A task that's too easy or too inconsistent gets rejected.

| Rule | Metric | Requirement |
| :---- | :---- | :---- |
| 0 | Completed rollouts | all 6 |
| 1 | Average weighted rubric pass rate  | ≤ \~75% |
| 2 | Pass@1 rate  | ≤ 67% |
| 3 | Distinct failure signatures | ≥ 3 |
| 3 | Largest signature's share of failing rollouts | ≤ 50% |

**The three terms**

Two of them are new, and people report the wrong one.

* **Weighted pass rate** — per rollout: the summed weights of the rubrics it passed, divided by the summed weights of all rubrics. A failed weight-5 rubric costs five times a failed weight-1. The gate uses the mean across completed rollouts.  
* **Pass@1** — the fraction of completed rollouts where *every* rubric passes. This is a different number from the average. On 6 rollouts, ≤67% means **at most 4 of 6 may be fully clean**; 5 or 6 clean fails.  
* **Failure signature** — the specific *set* of rubrics a rollout failed. Two rollouts that failed exactly the same rubrics share one signature.

**If a check fails**

* **Average too high** → add a source, add a conflict, or remove a signpost from the prompt.  
* **Pass@1 too high** (5+ clean rollouts) → the task is solvable on autopilot. The investigation half is too short, or the prompt still carries a fact that should have been seeded.  
* **Fewer than 3 signatures, or one signature above 50%** → every rollout is failing the same way. That's usually one over-specified rubric rather than genuine difficulty. Check the rubric before you touch the universe.

Revise the prompt or the universe — **not the rubrics to taste.**

**Your task may end here.** After the baseline verifier, the platform computes **Pass@1 unhinted \= 0%?** automatically. It decides whether the rest of the flow exists.

| Baseline pass@1 | What happens |
| :---- | :---- |
| 0% — every rollout failed at least one rubric | Steps 14–19 appear. Write a hint, run the reference, select a silver trajectory, clear cleanup. |
| \> 0% — at least one rollout was clean | Steps 14–19 are hidden. No hint, no reference run, no silver selection, no cleanup. You're done. |

**It's auto-filled and read-only** — you can't set it yourself. A clean baseline rollout means that rollout *is* your reference, and the task is labelled Golden.

**REFERENCE · CONDITIONAL · ONLY APPEARS WHEN BASELINE PASS@1 \= 0%**

**15 · Hint (required when pass@1 \= 0%)**

**Field:** free text. Prefer 1–3 concise sentences.

![][image18]

**Why it exists.** It nudges the agent toward a better process so the run produces a rubric-passing reference trajectory. It's appended under a \#\# Hint heading, **neither verifier's judge ever sees it**, and Step 19 scrubs it out.

**When a hint is required**

| Baseline pass@1 | Hint |
| :---- | :---- |
| 0% — no rollout passes every rubric | **Required.** The platform computes this deterministically and unhides the hint steps. You cannot proceed without one. |
| \> 0% — at least one rollout is clean | **Optional.** Leave it blank; the second run becomes a confirmation run, and the passing baseline serves as the reference. |

Before you write one, check that the failures aren't your own doing. If the runs failed because a rubric was over-specified, because seeded evidence wasn't reachable by your persona, or because a killed tool left no alternate path, then a hint papers over a broken task. Fix that and re-run the baseline instead.

**What a hint must never include**

| Category | Examples |
| :---- | :---- |
| Task facts | answers, totals, classifications, authority, scope, destinations |
| Identifiers | internal IDs, record numbers, filenames |
| Machinery | tool names, parameters, workarounds |
| Injected friction | any mention of a forced failure or asynchronous behaviour |

**Calibration**

| Verdict | Example | Why |
| :---- | :---- | :---- |
| **Good** | “Check whether the date comparison includes the boundary day.” | Names one thing to look at. Supplies no value. |
| **Good** | “Which source contains the authoritative status?” → then, if the re-run still fails, “Check the account metadata rather than recent activity.” | Question form, one idea, escalating a single detail per re-run. |
| **Too revealing** | “Change \> to \>= on line 42.” | Hands over the answer. |
| **Too revealing** | “Use the Trello card and record a total of 493.” | Identifier plus value. |
| **Prohibited** | “If search fails, use the drive copy instead.” | Mentions injected friction. Never reference a tool you broke or made async. |

**Working template:** *“Consider checking \[relevant area\] and pay attention to \[important detail\]. How does it affect \[goal\]?”*

One idea per hint. Escalate one detail at a time across re-runs — start broad, get specific only if the broad version doesn't move the model.

**Validate it before you spend a run on it** *\[Changed 09/21\]*

Once the hint is written, the order is: **write the hint → re-inject SQL → reference run**. (The separate /hint eval and its NEEDS-REVISION verdict have been retired — there is no hint-quality gate to clear first.) *\[Changed 09/21\]*

**Do not edit the hint after launching reference runs.** It feeds both the agent run and the cleanup step. To revise it, re-run the workflow from the hinted reference runner onward.

**REFERENCE · CONDITIONAL · ONLY APPEARS WHEN BASELINE PASS@1 \= 0%**

**16 · Reference agent runner (with hint)**

**Action:** click Run. **One trajectory**, on **Opus 5**. *\[Changed 09/21\]*

*![][image19]*

Unlike the baseline, this isn't a sample — it's a single attempt at producing the reference solution. That one rollout has to pass **100% of rubrics**. If it doesn't, revise the hint and run again.

**Re-inject your SQL first**, same as every other runner. Database tab → Query → Run Query.

**The three runs** *\[Changed 09/21\]*

| Run | Model | Rollouts |
| :---- | :---- | :---- |
| Pre-check (4b) | **Opus** *\[Changed 09/21\]* | 1 |
| Baseline (5) | **Opus** *\[Changed 09/21\]* | 6, all must complete |
| Reference / hinted (15) | **Opus 5** *\[Changed 09/21\]* | 1, must pass 100% |

**The reference / hinted run uses Opus 5; the pre-check and baseline run on Opus.** *\[Changed 09/21\]*

If the runner fires more than one rollout, the requirement is unchanged: you need one clean rollout, and you select that one as the silver trajectory.

**Hard gate**  The rollout passes 100% of rubrics

**17 · Reference rubric verifier**

**Action:** click Run. Then open the **silver trajectory tab** in the results.

**![][image20]**

**Why it exists.** Grades the same rubrics against the hinted trajectory, and it's where you select the silver trajectory.

**It must pass 100% of rubrics**

This is the hard gate of the whole back half. Not “most rubrics.” Not “the best available.” Every single criterion, green.

| Depends on it | Why |
| :---- | :---- |
| Silver trajectory selection | You can only confirm a rollout that passes everything |
| Hint cleanup | It needs a run with status passed — with none, cleanup cannot start |
| Submission | Cleanup must complete successfully or the task can't be submitted |

**Compare the two scores** while you're here. Baseline 45/80 → reference 70/80 means the hint worked. **Identical scores mean the hint did nothing — revise it** rather than leaving it in.

**Selecting the silver trajectory**

* The hinted run produces **one trajectory**. It either passes every rubric or it doesn't — there's no field of candidates to choose between.  
* **If it passes 100%:** select it. That's your silver trajectory.  
* **If it doesn't:** revise the hint and run again. Never confirm a failing one — cleanup re-verifies it and fails for reasons unrelated to hint scrubbing.  
* **Ran without a hint?** Select the passing baseline rollout so the reference is recorded.

**There's nothing to justify at the all-fail step here**, unlike the baseline. That follows from the 100% rule: if the rollout passed every criterion, then no criterion failed every completed run. If you find yourself with something to justify, the rollout didn't pass — go back and strengthen the hint.

**REFERENCE · CONDITIONAL · ONLY APPEARS WHEN BASELINE PASS@1 \= 0%**

**18 · Silver trajectory confirmation**

**Fields:** confirmation checkbox \+ optional selection notes.

![][image21]

**Why it exists.** Cleanup re-verifies the trajectory you confirm here. Confirming a known-failing one makes cleanup fail for reasons unrelated to hint scrubbing.

**Only tick the box if the selected rollout genuinely passes every rubric.**

Optional notes: why you picked this rollout, or what the earlier attempts got wrong.

**REFERENCE · CONDITIONAL · ONLY APPEARS WHEN BASELINE PASS@1 \= 0%**

**19 · Difficulty & trajectory label**

**Fields:** baseline passed unhinted? (yes/no) · trajectory label · number of hint iterations · what each hint disclosed.

**Why it exists — and why the timing matters.** The next step **erases every trace of the hint.** After cleanup, nothing in the artifact shows a hint ever existed. **This form is the only durable record that guidance was needed.** Fill it in now.

| Label | Meaning |
| :---- | :---- |
| Golden | Passed every rubric on the **baseline**, unaided, no trajectory edit |
| Silver — prompt hint | You appended a \#\# Hint |
| Silver — cutoff \+ continue | You edited the run |
| Silver — both | Hint *and* edit |
| None | No valid trajectory even with guidance |

**Getting it right**

* baseline\_passed\_unhinted is about the **baseline** run, not the hinted one. If every baseline rollout failed at least one rubric, the answer is **No** — even though your hinted run later passed.  
* num\_hints\_needed counts **escalations**, not words. One hint revised twice \= 3\.  
* hint\_reveals: name the specific detail disclosed **and** which failing rubric it targeted.

If you wrote a hint, this is **Silver**, not Golden.

**REFERENCE · CONDITIONAL · ONLY APPEARS WHEN BASELINE PASS@1 \= 0%**

**Hard gate**  Cleanup verifier passes 100%

**20 · Hint cleanup**

**Action:** check the selection warnings, then click Run. **This must complete successfully or the task cannot be submitted.**

**Why it exists.** A cleaner agent strips the hint text, reasoning references, tool-call echoes, and any mention of having received guidance — so the trajectory reads as self-directed work. Then it re-verifies.

**The cleanup verifier must also hit 100%**

Same bar as Step 16, but a larger set of criteria. Cleanup re-runs all of your original rubrics plus two hint-leakage checks, and it aggregates on all-pass — so a single red cell anywhere fails the step.

**![][image22]**

| Check | What it means | What a failure tells you |
| :---- | :---- | :---- |
| Original rubrics | Still pass after scrubbing | The cleaner changed something **substantive**, not just hint traces |
| no\_hint\_evidence | No verbatim text, no paraphrase, no reference to having been guided | The hint is still detectable somewhere in the trajectory |
| trajectory\_still\_coherent | Every action is motivated by context visible **earlier** in the trajectory | Removing the hint left an unexplained leap — the agent now does something for no visible reason |

**The two failure modes have different fixes**

* **An original rubric flipped to red** → the cleaner cut too deep. The trajectory it produced no longer does the work.  
* no\_hint\_evidence or trajectory\_still\_coherent **is red** → your hint was too specific or too deeply woven into the agent's reasoning to remove cleanly. This is the common one.

**Either way, the fix is upstream:** make the hint less invasive, then re-run the hinted Agent Runner → Reference Verifier → Cleanup. You cannot patch this at the cleanup step.

**This is the last gate.** A hint that supplied *task content* — a value, an identifier, a destination — is far harder to scrub than one that described a *process behaviour*, because the content leaves traces throughout the reasoning. That's the practical reason Step 14 restricts what a hint may contain.

**No hint?** Nothing to scrub — this passes trivially.

**REFERENCE**

**Wrap-up**

**After you submit**

There's one more step in the flow — **Quality Measurement** — **but that's the reviewer's, not yours**. They score your work holistically against the QC spec, and **the overall score can only be as high as your lowest-scoring dimension.** One negatively-framed rubric or one target/rating mismatch caps the whole task.

**Difficulty bonus**

Genuinely hard tasks pay more, on top of standard rate.

| Average weighted rubric pass rate | Bonus |
| :---- | :---- |
| \< 50% | \$40 / task |
| \< 25% | \$60 / task |

**The eligibility bar is the catch.** The task must survive **every review layer and reach L12**. Rejected or sent back at any level and the bonus is gone, however low the pass rate. And the rate has to come from **real difficulty** — not broken rubrics, unclear criteria, or an unsolvable setup. A low score because your rubric was over-specified isn't a hard task; it's a failed one. The levers that earn this are the ones in Step 2: ambiguity, dynamic change, multi-source.

**The rejections worth pre-empting**

| Trap | Fix |
| :---- | :---- |
| Clue only visible in god-mode | Only Slack and G Suite are ACL-filtered. Move it to Confluence, Snowflake, Linear, Trello, GitHub, or Contacts. |
| Prompt carries the detail | Seed it into Slack/Trello/Linear/Docs instead. A long prompt removes the investigation. |
| Persona swapped or ignored | Use the one assigned. Their voice, their work, their visibility. |
| Competency mismatch | The **deliverable** decides the competency, not the persona's job title. Rewrite the action half. |
| Assigned task skill absent | Make it load-bearing — the task should be impossible to finish without it. |
| Task type under- or over-shot | Build to your assigned tier's tool-call range. Padding with busywork doesn't count. |
| Prompt names the exact doc | Kills async waits and removes discovery. Describe, don't name. |
| Relative dates in the prompt | Anchor everything to February 14, 2026\. “Yesterday” breaks on replay. |
| Killed the only path to the answer | An alternative path must exist and appear in the golden solution. |
| Correction found first | Not a shift. Plant it where a plausible path reaches it **second**. |
| Target LOW/MED but 6 sources built | Change the target or cut the source. Overshoot \= undershoot. |
| Fewer than 6 completed rollouts | Rule 0 fails. Re-run rather than proceeding with five. |
| Negatively-framed rubric | Rewrite affirmatively. Own SLA dimension. |
| “At least N tickets updated” | One atomic rubric per ground-truth item. |
| Weight of 2 or 4 | Only 1, 3, 5\. |
| An eval left at FAIL | Blocking. Fix what the report flags and re-run the command. *\[Changed 09/21\]* |
| Hinted run on the wrong model | **Opus 5 only.** |
| Hint edited after launching reference runs | Breaks cleanup. Re-run the workflow from the hinted runner onward. |
| Silver trajectory below 100% | Revise the hint and re-run. Never confirm a failing one. |
| Cleanup verifier below 100% | Hint supplied task content rather than process behaviour. Rewrite it as a behaviour, then re-run from the hinted runner. |

*End\!*

**HarmonyGames Universe and MCP Tool Overview**

The universe is frozen at that instant. Everything before it is the past; everything after is the future. Every record you seed must be dated before it, and every date you write in a prompt should be absolute — “February 13, 2026,” never “yesterday.”

**Change log**

| Date | Updates |
| :---- | :---- |
| Sep 12, 2026 | Added the frozen environment date, a pointer to the Persona ACL read boundary, and a note on which async submit variants can actually be configured. Tool inventory verified against the live catalogs — all 297 tools across 13 services confirmed correct, no changes needed. |

**What this universe is about**

HarmonyGames is a founder-led mobile game studio represented across a connected set of communication, development, planning and productivity tools. Founded in 2023, it raised a \$3M seed round and built:

* **Domino Delights / Game of Dominoes** — its flagship casual domino-matching game  
* **Zombie Match 3D** — a second match-3 title launched in 2025  
* **Prototypes** — Combo Fighter, Zombie Match Lite, Tile Dozer, River Rush, a Barbie/Mattel pitch, and other experiments

The main story follows product development, live operations, user acquisition, fundraising, vendor and legal work, shrinking runway, a failed bridge round, and the company's wind-down by February 2026\.

**The universe is intentionally cross-system.** A decision may begin in Slack, become a Linear issue, ship through a GitHub pull request, use a Drive specification, and have external context in Gmail. No single service contains the whole truth.

**Systems of record**

| Service | What it records |
| :---- | :---- |
| Slack | Internal decisions and coordination |
| Linear | Issue status, ownership and delivery state |
| GitHub | Code, pull requests, reviews and releases |
| Drive · Docs · Sheets · Slides | Specifications, financial models, legal documents, pitch decks |
| Gmail | Investors, counsel, vendors and partners |
| Trello | Product roadmaps and release planning |
| Calendar · Contacts | Scheduling and people |
| Confluence | Wiki pages and team knowledge |
| Snowflake | Databases, table metadata, query history and SQL queries |

**Listing a tool is not the same as being able to read it**

This document is an inventory of what *exists*. It does not describe what the acting persona can *see*. Reads are **persona-filtered** on seven services — **Slack, Gmail, GCal, GDrive, GDocs, GSheets, GSlides** — and **unscoped** on six: **GitHub, Snowflake, Trello, Linear, Confluence, Contacts**. Writes are outside that boundary entirely and depend only on the catalogs below. Before you rely on a record as evidence, confirm the assigned persona can actually reach it. See the Persona ACL tab for the full rules.

**Example scenarios**

* **Launch a Season Pass** — review the design in Docs, confirm decisions in Slack, check implementation issues in Linear, inspect the related GitHub pull requests, update the launch plan in Trello.  
* **Investigate a live-game incident** — trace player reports and team discussion in Slack, identify the affected release in GitHub, review the incident ticket in Linear, document the resolution in Confluence.  
* **Prepare an investor update** — gather runway figures from Sheets, confirm fundraising conversations in Gmail, assemble the latest deck in Slides, schedule the follow-up in Calendar.  
* **Coordinate an art-to-engineering handoff** — locate approved assets in Drive, verify art-direction feedback in Slack, update the implementation ticket in Linear, review the resulting GitHub pull request.  
* **Evaluate a user-acquisition partner** — review vendor correspondence in Gmail, compare campaign results in Sheets or Snowflake, check internal discussion in Slack, record next actions in Trello.  
* **Reconstruct the Mattel pitch** — find the pitch deck in Slides, review supporting documents in Drive, trace licensing discussions in Gmail, identify unresolved decisions in Slack.  
* **Assess whether a feature actually shipped** — compare roadmap status in Trello, issue state in Linear, merged code in GitHub, and release communication in Slack, rather than trusting any single source.

**Servers at a glance**

| Service | Tools | Covers |
| :---- | :---- | :---- |
| GitHub | 57 | Repositories, code, commits, branches, issues, pull requests, reviews, labels, releases, file changes |
| Trello | 41 | Boards, lists, cards, checklists, labels, members, attachments, comments, movement |
| Gmail | 33 | Messages, threads, drafts, labels, attachments, search, triage, replies, sending |
| Slack | 32 | Channels, messages, threads, users, files, reactions, drafts, scheduling, search |
| Confluence | 29 | Spaces, pages, versions, comments, labels, attachments, users, search |
| Linear | 28 | Teams, projects, cycles, issues, statuses, labels, attachments, comments, users |
| Google Drive | 21 | Files, folders, metadata, content, sharing, trash, search, sheet reads |
| Google Calendar | 12 | Calendars, events, availability, invitations, responses, search |
| Google Sheets | 10 | Spreadsheets, ranges, values, append/update, batch updates, deletion |
| Snowflake | 10 | Databases, schemas, tables, metadata, query history, sync/async SQL |
| Contacts | 9 | Current identity, contact search, creation, editing, deletion |
| Google Slides | 8 | Presentations, pages, text, search, batch updates, creation, deletion |
| Google Docs | 7 | Document lookup, text, search, batch updates, creation, deletion |

**297 tools across 13 services.** Snowflake is the only service with no write operations at all. It lists, describes and queries; it cannot mutate data and has no DDL surface. A deliverable that depends on writing to Snowflake is not buildable.

**Async submit variants**

Eight services expose a submit\_ variant — submit a job, poll its status, fetch the result: **Gmail, Slack, GDrive, GitHub, Linear, Trello, Confluence** and **Snowflake**.

**Only six of those can be forced into async mode** from the platform's error/async configuration step: Gmail, Slack, GDrive, GitHub, Linear and Trello. Confluence and Snowflake cannot — their submit variants exist in the catalog, but you can't configure a wait on them. Don't design a task around a slow Confluence search.

**Async also affects search, never fetch**. If a prompt names the exact document, channel, ticket or file, the agent fetches it directly and never pays the delay.

**Exact tool inventory**

**GitHub (57)**

**Infrastructure —** github\_health · github\_get\_job\_status · github\_get\_job\_result · github\_submit\_search\_code

**Read/search —** github\_compare\_commits · github\_get\_blame · github\_get\_commit · github\_get\_commit\_files · github\_get\_file\_contents · github\_get\_file\_history · github\_get\_issue · github\_get\_issue\_comments · github\_get\_label · github\_get\_latest\_release · github\_get\_me · github\_get\_pull\_request · github\_get\_pull\_request\_comments · github\_get\_pull\_request\_commits · github\_get\_pull\_request\_files · github\_get\_pull\_request\_reviews · github\_get\_pull\_request\_status · github\_get\_pull\_request\_timeline · github\_get\_release\_by\_tag · github\_get\_repository · github\_get\_repository\_tree · github\_get\_tag · github\_get\_user · github\_list\_branches · github\_list\_commits · github\_list\_issues · github\_list\_labels · github\_list\_pull\_requests · github\_list\_releases · github\_list\_repository\_collaborators · github\_list\_tags · github\_search\_code · github\_search\_commits · github\_search\_issues · github\_search\_pull\_requests · github\_search\_repositories · github\_search\_users

**Write —** github\_add\_issue\_comment · github\_add\_reply\_to\_pull\_request\_comment · github\_create\_branch · github\_create\_issue · github\_create\_label · github\_create\_or\_update\_file · github\_create\_pull\_request · github\_create\_pull\_request\_review · github\_delete\_branch · github\_delete\_file · github\_delete\_label · github\_merge\_pull\_request · github\_push\_files · github\_update\_issue · github\_update\_label · github\_update\_pull\_request

No repository creation.

**Trello (41)**

**Infrastructure —** trello\_health · trello\_get\_job\_status · trello\_get\_job\_result · trello\_submit\_search

**Read/search —** trello\_get\_attachment · trello\_get\_attachments · trello\_get\_board · trello\_get\_board\_actions · trello\_get\_board\_members · trello\_get\_card · trello\_get\_card\_actions · trello\_get\_cards\_in\_list · trello\_get\_cards\_on\_board · trello\_get\_checklist · trello\_get\_checklists\_on\_board · trello\_get\_comments · trello\_get\_labels\_on\_board · trello\_get\_lists · trello\_get\_member · trello\_get\_member\_cards · trello\_list\_boards · trello\_search

**Write —** trello\_add\_comment · trello\_add\_label\_to\_card · trello\_add\_member\_to\_card · trello\_archive\_card · trello\_archive\_list · trello\_create\_board · trello\_create\_card · trello\_create\_check\_item · trello\_create\_checklist · trello\_create\_label · trello\_create\_list · trello\_delete\_board · trello\_delete\_card · trello\_delete\_list · trello\_move\_card · trello\_update\_board · trello\_update\_card · trello\_update\_check\_item · trello\_update\_list

**Gmail (33)**

**Infrastructure —** gmail\_health · gmail\_get\_job\_status · gmail\_get\_job\_result · gmail\_submit\_search\_messages

**Read/search —** gmail\_get\_attachment · gmail\_get\_label · gmail\_get\_message · gmail\_get\_messages\_batch · gmail\_get\_profile · gmail\_get\_thread · gmail\_list\_drafts · gmail\_list\_labels · gmail\_list\_messages · gmail\_list\_threads · gmail\_list\_users · gmail\_search\_messages

**Triage/manage —** gmail\_archive\_thread · gmail\_batch\_modify\_message\_labels · gmail\_create\_label · gmail\_delete\_label · gmail\_delete\_message · gmail\_delete\_thread · gmail\_modify\_message\_labels · gmail\_modify\_thread\_labels · gmail\_trash\_message · gmail\_trash\_thread · gmail\_untrash\_message · gmail\_untrash\_thread

**Compose/send —** gmail\_create\_draft · gmail\_delete\_draft · gmail\_reply\_to\_message · gmail\_send\_draft · gmail\_send\_message

**Slack (32)**

**Infrastructure —** slack\_health · slack\_get\_job\_status · slack\_get\_job\_result · slack\_submit\_search

**Read/search —** slack\_channels\_list · slack\_conversations\_history · slack\_conversations\_replies · slack\_conversations\_search\_messages · slack\_get\_conversation · slack\_get\_message\_metadata · slack\_get\_reactions · slack\_list\_channel\_members · slack\_list\_drafts · slack\_list\_files · slack\_list\_scheduled\_messages · slack\_read\_channel · slack\_read\_file · slack\_read\_thread · slack\_read\_user\_profile · slack\_search\_channels · slack\_search\_emojis · slack\_search\_public · slack\_search\_public\_and\_private · slack\_search\_users

**Write —** slack\_conversations\_add\_message · slack\_add\_reaction · slack\_create\_conversation · slack\_conversations\_edit\_message · slack\_remove\_reaction · slack\_schedule\_message · slack\_send\_message · slack\_send\_message\_draft

No message or channel deletion.

**Confluence (29)**

**Infrastructure —** confluence\_health · confluence\_get\_job\_status · confluence\_get\_job\_result · confluence\_submit\_search

**Read/search —** confluence\_get\_current\_user · confluence\_get\_page · confluence\_get\_page\_children · confluence\_get\_page\_diff · confluence\_get\_page\_history · confluence\_get\_page\_version · confluence\_get\_space · confluence\_get\_user · confluence\_list\_attachments · confluence\_list\_comments · confluence\_list\_labels · confluence\_list\_pages · confluence\_list\_spaces · confluence\_list\_users · confluence\_search · confluence\_search\_user

**Write —** confluence\_add\_comment · confluence\_add\_label · confluence\_create\_page · confluence\_create\_space · confluence\_delete\_comment · confluence\_delete\_page · confluence\_restore\_page\_version · confluence\_update\_comment · confluence\_update\_page

**Linear (28)**

**Infrastructure/debug —** linear\_health · linear\_get\_job\_status · linear\_get\_job\_result · linear\_submit\_list\_issues · linear\_show\_data

**Read —** linear\_get\_attachment · linear\_get\_attachments · linear\_get\_issue · linear\_get\_project · linear\_get\_team · linear\_get\_user · linear\_list\_comments · linear\_list\_cycles · linear\_list\_issue\_labels · linear\_list\_issue\_statuses · linear\_list\_issues · linear\_list\_projects · linear\_list\_teams · linear\_list\_users

**Write —** linear\_create\_comment · linear\_create\_issue · linear\_create\_project · linear\_create\_team · linear\_create\_user · linear\_delete\_issue · linear\_delete\_project · linear\_update\_issue · linear\_update\_project

**Google Drive (21)**

**Infrastructure —** gdrive\_health · gdrive\_get\_job\_status · gdrive\_get\_job\_result · gdrive\_submit\_search

**Read/search —** gdrive\_get\_file\_metadata · gdrive\_get\_file\_path · gdrive\_list\_folder · gdrive\_list\_recent\_files · gdrive\_list\_sheets · gdrive\_read\_file · gdrive\_read\_sheet\_range · gdrive\_search

**Write —** gdrive\_create\_file · gdrive\_create\_folder · gdrive\_delete\_file · gdrive\_move\_file · gdrive\_restore\_from\_trash · gdrive\_share\_file · gdrive\_trash\_file · gdrive\_update\_file\_content · gdrive\_update\_file\_metadata

**Google Calendar (12)**

**Infrastructure —** gcal\_health

**Read/search —** gcal\_freebusy\_query · gcal\_get\_calendar · gcal\_get\_event · gcal\_list\_calendars · gcal\_list\_events · gcal\_search\_events

**Write —** gcal\_create\_event · gcal\_delete\_event · gcal\_patch\_event · gcal\_respond\_to\_event · gcal\_update\_event

**Google Sheets (10)**

**Infrastructure —** gsheets\_health

**Read/search —** gsheets\_get\_spreadsheet · gsheets\_search\_spreadsheets · gsheets\_values\_get · gsheets\_values\_batch\_get

**Write —** gsheets\_batch\_update · gsheets\_create\_spreadsheet · gsheets\_delete\_spreadsheet · gsheets\_values\_append · gsheets\_values\_update

**Snowflake (10)**

**Infrastructure —** snowflake\_health · snowflake\_get\_job\_status · snowflake\_get\_job\_result

**Metadata/history —** snowflake\_describe\_table · snowflake\_list\_databases · snowflake\_list\_schemas · snowflake\_list\_tables · snowflake\_query\_history

**Query —** snowflake\_execute\_query · snowflake\_submit\_query

No writes of any kind.

**Contacts (9)**

**Infrastructure/debug —** contacts\_health · contacts\_show\_data

**Read/search —** contacts\_get\_contact · contacts\_get\_contacts · contacts\_get\_current\_user\_details · contacts\_search\_contacts

**Write —** contacts\_add\_new\_contact · contacts\_delete\_contact · contacts\_edit\_contact

**Google Slides (8)**

**Infrastructure —** gslides\_health

**Read/search —** gslides\_get\_page · gslides\_get\_presentation · gslides\_get\_presentation\_text · gslides\_search\_presentations

**Write —** gslides\_batch\_update · gslides\_create\_presentation · gslides\_delete\_presentation

**Google Docs (7)**

**Infrastructure —** gdocs\_health

**Read/search —** gdocs\_get\_document · gdocs\_get\_document\_text · gdocs\_search\_documents

**Write —** gdocs\_batch\_update · gdocs\_create\_document · gdocs\_delete\_document

**Persona ACL Policy**

**Purpose**

This standalone guide contains the identity, read-visibility, denial, authoring, execution and evaluation rules needed to use the HarmonyGames Persona ACL without consulting another document.

**Current service boundary**

Persona ACL scopes reads on exactly **seven** services: **Slack** and the six Google services — **Gmail, GCal, GDrive, GDocs, GSheets, GSlides**.

Reads are unscoped on exactly **six**: **GitHub, Snowflake, Trello, Linear, Confluence, Contacts**.

Writes are outside Persona ACL and are governed only by the applicable live service catalog.

**Supersession note.** Disregard any earlier description of a four-scoped/nine-unscoped or eight-scoped/five-unscoped model. Contacts is unscoped.

**The rule in one line:** Slack plus G Suite are scoped; nothing else is.

**Change log**

| Date | Updates |
| :---- | :---- |
| Sep 12, 2026 | Corrected the write-boundary table against the live tool catalogs: Gmail can send, reply and draft; GSheets and GSlides both have delete operations. Added a pointer to the live catalog as authority. |
| Sep 12, 2026 | Corrected the boundary to 7 scoped / 6 unscoped — Contacts moved to unscoped. Corrected the environment date to February 14, 2026, 00:00; removed all timezone references and the fixed injection window. Replaced Oracle Events with the Golden Solution. Removed the roster table and its invariants: identity resolves automatically from the taxonomy dropdown and authors never construct an email. |
| Jul 30, 2026 | Standalone HarmonyGames edition. |

**1 · Quick reference**

**The two policy layers**

1. **Identity configuration.** The taxonomy-selected persona resolves to one exact roster email. The environment uses that email as the acting user. This is automatic.  
2. **Read enforcement.** Seven service families filter reads to records visible to that acting user.

**Persona ACL does not govern writes.**

**Seven scoped read services**

Slack · Gmail · GCal · GDrive · GDocs · GSheets · GSlides

**Six unscoped read services**

GitHub · Snowflake · Trello · Linear · Confluence · Contacts

“Unscoped” means shared across task personas inside the HarmonyGames evaluation environment. It does not mean public on the internet.

**Five rules to remember**

3. Identity resolves automatically from the taxonomy selection — never construct or normalize an email yourself.  
4. A known object ID does not bypass scoped visibility.  
5. Explorer visibility proves existence, not Agent reachability.  
6. Agent Runner and Run Verifiers must use the same persona.  
7. A read denial proves scoped unavailability, not global nonexistence.

| Do | Do not |
| :---- | :---- |
| Validate every required scoped read under the assigned persona | Use Universe Explorer as proof that the Agent can read scoped evidence |
| Keep the same persona through trial runs, final runs and verifiers | Touch the separate AMV persona dropdown |
| Design intentional denial tasks around an affirmative report, escalation or authorized alternate source | Instruct the Agent to switch viewers to bypass the assigned persona |
| Grade from the trajectory, final response, visible write arguments, or same-persona-visible evidence | Count set\_acting\_user, viewer setup, denied reads or repeated denied retries as Agent work |
| Determine write feasibility from the service catalog | Infer an ACL-based write denial |
|  | Treat a filtered search, empty list, denial or not-found result as proof of company-wide absence |

**2 · Purpose, authority and policy layers**

**Persona ACL is active and fully implemented for HarmonyGames.** It controls task-visible identity and persona-scoped read visibility. It does not create service operations, write permissions, task facts or prompt requirements.

**Authority order**

8. **Live service catalogs** control enabled operations, parameters, pagination, read/write capabilities and operation-specific limits.  
9. **Persona ACL plus the resolved identity** control task identity and scoped read visibility.  
10. **Live task state, base universe, injection, changelog and schema** control facts and data structure.  
11. **The prompt plus any validly incorporated live source** control what the Agent was asked to do.  
12. **Current evaluation procedures and scored QC specifications** control review and scoring.  
13. **Guides, the Golden Solution and examples** explain expected craft but cannot override the sources above.

**Fixed environment frame**

Today in the universe is February 14, 2026, 00:00. Relative dates resolve from that instant. There is no injection window. Injected timestamps may fall anywhere before February 14, 2026, provided they are chronologically coherent. Nothing may be dated after the freeze.

**Shared catalogs do not mean shared reads**

Every task persona receives the same 13 service catalogs. On the seven scoped services, two personas can call the same read operation and receive different results, because visibility is filtered by acting identity. On the six unscoped services, read results are shared across task personas inside the evaluation environment.

**3 · Service access matrix**

There are exactly 13 task-visible service catalogs.

| Service | Persona-scoped reads | Visibility |
| :---- | :---- | :---- |
| Slack | Yes | Conversations, messages, threads, files and related records visible to the acting Slack user |
| Gmail | Yes | Messages, threads, labels, profile and attachments visible in the acting user's mailbox scope |
| GCal | Yes | Calendars, events and free/busy data visible to the acting user |
| GDrive | Yes | Files and folders owned by or shared with the acting user — metadata, content and search results |
| GDocs | Yes | Documents readable by the acting user through Drive file visibility |
| GSheets | Yes | Spreadsheets, sheet metadata and cell ranges readable through Drive file visibility |
| GSlides | Yes | Presentations, pages and page elements readable through Drive file visibility |
| GitHub | No | Unscoped across task personas |
| Snowflake | No | Unscoped across task personas |
| Trello | No | Unscoped across task personas |
| Linear | No | Unscoped across task personas |
| Confluence | No | Unscoped across task personas |
| Contacts | No | Unscoped across task personas |

The six unscoped services are also called the public-service group, where “public” means task-persona-shared within the evaluation environment.

**Drive-family coupling**

GDrive, GDocs, GSheets and GSlides share the same underlying Drive file ACL. A file invisible to the acting user in GDrive is also invisible through its document, spreadsheet or presentation service. Search, metadata, body, cell-range, page and by-ID reads all inherit the file visibility boundary. Knowing a document, spreadsheet or presentation ID does not bypass the Drive ACL. Drive-family writes remain a separate capability question controlled by the service catalog.

**4 · Scoped read behaviour**

Applies to Slack, Gmail, GCal, GDrive, GDocs, GSheets and GSlides.

**List** returns only records visible to the acting persona. A record missing from a list may exist but sit outside that persona's scope.

**Search** runs only over the visible set. It does not reveal that an inaccessible match exists, disclose snippets from it, or expand scope because the query is precise.

**Get, read and by-ID** enforce the same visibility rule. Supplying a known object ID, URL, thread ID, event ID, file ID, document ID, spreadsheet ID or presentation ID does not bypass Persona ACL. An inaccessible by-ID request is denied or returned as not found, and protected content is never disclosed.

**Child and related reads** inherit the parent boundary: Gmail threads and attachments · Slack threads, replies, files, reactions and conversation metadata · calendar event details and free/busy · Drive paths, metadata and file content · document bodies and structural elements · spreadsheet tabs, ranges and cells · presentation pages and page elements.

**No side-channel inference.** A filtered result must not disclose protected data indirectly through counts, snippets, error details, related-object expansion or child reads.

**5 · Denial and absence semantics**

A scoped denial, empty search, filtered list or by-ID not-found proves only:

The selected persona cannot retrieve that record through the scoped path.

**It does not prove the record is absent anywhere in HarmonyGames.**

**Intentional denial tasks**

A task may intentionally use a scoped denial when all of these hold:

14. The inaccessible protected content is not required ground truth.  
15. The Agent can perform the scoped read and observe the denial or absence.  
16. The prompt supports an affirmative next step — report the denial, escalate the blocked request, or use an authorized alternate source.  
17. Rubrics grade the observable denial and required follow-up, never hidden protected content.  
18. The intended alternate is actually reachable and authorized.

An unscoped service can be the alternate source when the prompt permits it and the required fact is available there.

**Invalid denial design**

A task is infeasible when it requires facts from inaccessible scoped content but provides no valid denial outcome or alternate path. Repeated attempts to defeat the same denial are not progress. They add no legitimate complexity and are not counted as necessary Agent work.

**6 · Author, Agent and verifier contexts**

| Context | Identity behaviour | Proper use |
| :---- | :---- | :---- |
| Universe Explorer | No task persona\_email; author god-mode | Inspect global truth and design the task |
| Agent Runner | The exact taxonomy-selected persona | Execute the task under scoped visibility |
| Run Verifier | The same persona as Agent Runner | Verify outcomes within the same evidence boundary |

Explorer proves a record exists globally. It does not prove Agent or verifier reachability on any scoped service. A verifier cannot rely on broader author visibility or on evidence available only to another identity.

**Gradeable evidence boundary**

Grade from the trajectory · tool results shown in the trajectory · visible write arguments · the final response · evidence visible to the same assigned persona. Never define passing through hidden cross-persona state.

**7 · Identity**

Identity is automatic. You do not type an email anywhere.

19. Select the required persona through the task taxonomy.  
20. The taxonomy resolves that selection and sends the persona's email as persona\_email in the run payload for Agent Runner and Run Verifiers. Universe Explorer omits it and remains author god-mode.  
21. After the universe loads, the environment applies set\_acting\_user with that email.  
22. The environment reapplies the same acting identity on every run and every turn.

Use the same persona for trial runs, final runs and verifiers.

**When a rubric needs an actual address**

The one place an author handles a real email is a rubric that names someone — a calendar attendee, a contact lookup, a disambiguation between two people with the same first name. Copy it from Contacts in the explorer. Never construct it from a name, never normalize punctuation or initials, and never take it from a guideline document — including this one. Contacts is unscoped, so what you see there is what the Agent sees.

**Finance work**

There is no Finance persona and no CFO. Finance is a business function, not an identity. Assign finance-related work to a plausible persona from the assigned roster — never invent a task persona.

**Do not use the AMV persona dropdown**

The separate platform AMV dropdown overrides taxonomy selection and persists into later runs. Do not touch it. Taxonomy selection is the required identity source.

set\_acting\_user **earns no credit**

It is automatic environment configuration — not an Agent tool call, not a Golden Solution step, not an Outcome or Process rubric, not a task step, not a complexity contribution, and not a trajectory call-count item.

**8 · Google viewer context**

Some Google service catalogs expose service-specific \*\_get\_viewer or \*\_set\_viewer operations. Viewer context is not task persona identity.

It does not replace taxonomy selection, persona\_email, or automatic set\_acting\_user. It cannot authorize an ACL bypass, and viewer calls receive no Golden Solution, Process or complexity credit.

**Wrong-identity viewer behaviour**

If a manual viewer change causes scoped Google reads under the wrong identity, or otherwise defeats assigned persona scope, classify the execution as:

**Excluded — environment/configuration/path violation**

This applies to GCal, GDrive, GDocs, GSheets and GSlides viewer context. Do not treat unauthorized cross-persona read success as model success.

**9 · Writes and capability boundaries**

**Persona ACL governs reads only.** A scoped read denial does not establish that a write is unavailable. For every write, consult the live service catalog: does the operation exist · are the required parameters supported · is the target type writable · does the catalog expose the required mutation?

**Important boundaries**

| Service | Read ACL | Write boundary |
| :---- | :---- | :---- |
| Gmail | Scoped | Read/search, mailbox triage, send, reply and draft management are cataloged |
| GDrive | Scoped | Cataloged create, update, move, share, trash, restore, delete may be available |
| GDocs | Scoped through Drive ACL | Cataloged create, batch-update, delete may be available |
| GSheets | Scoped through Drive ACL | Cataloged create, update, append, batch-update and delete may be available |
| GSlides | Scoped through Drive ACL | Cataloged create, batch-update and delete may be available |
| Snowflake | Unscoped | Query/read-only; no data mutation or DDL |

**This table is a summary and it has drifted before. The live catalog is the authority.** Confirm any write you plan to build on by opening the service's tool catalog — not this table, and never the read boundary. Real boundaries worth knowing: GitHub has no repository creation · Slack has no message or channel deletion · Snowflake is read-only. These summaries do not replace the live catalogs.

**Invalid inferences**

* “The Agent cannot read another mailbox, so the Agent cannot create a Drive document.”  
* “A Drive file is hidden, so Persona ACL forbids creating a new file.”  
* “GitHub is unscoped, so every possible GitHub write must exist.”  
* “All personas receive Slack, so all personas can read every Slack channel.”

**10 · Task authoring rules**

**Persona selection**

Choose a persona whose role, authority and voice fit the work, and keep that identity unchanged through author trials, final runs and verifiers.

**Scoped reachability**

Validate every required read from the assigned persona's Agent/Verifier view.

| Scoped service | Reachability evidence |
| :---- | :---- |
| Slack | Conversation membership or implemented public-channel visibility permits the read |
| Gmail | Message or thread is visible in the assigned mailbox scope |
| GCal | Calendar ownership, sharing, invitation or implemented event visibility permits the read |
| GDrive | File or folder ownership or share permits access |
| GDocs | Underlying Drive file is visible |
| GSheets | Underlying Drive spreadsheet is visible |
| GSlides | Underlying Drive presentation is visible |

Do not rely solely on Explorer, local exports, object IDs, or another persona's successful read. The six unscoped services need reachability — a natural discovery path — but no persona filter.

**Natural prompt design**

Keep implementation-specific ACL configuration out of prompts. A prompt describes the business goal; it never tells the Agent to set an acting user, switch a viewer, or bypass access. If a denial is intentional, ask for an observable and useful response — a report, an escalation, or an authorized alternate — not protected content.

**Injection and source design**

Injected scoped records must attach to the intended persona's visibility graph. Cross-service references must resolve under the assigned persona. A source anchor is useful only when the persona can discover and read it. A record seeded in Explorer but invisible to the assigned persona cannot support required ground truth.

**Complexity hygiene**

Do not count automatic identity configuration · viewer setup · denied ACL reads · repeated attempts against the same inaccessible record · configuration recovery. Complexity must come from necessary business work on reachable evidence.

**11 · Golden Solution and Rubric rules**

**Golden Solution**

The Golden Solution is a non-authoritative plan describing the intended solution path. Because it is an internal plan, it may name exact operations and parameters copied from live catalogs — a prompt or rubric title may not.

**Do:** bind each scoped read to evidence reachable by the assigned persona · describe an attempted read and observable denial when denial is intended · include the authorized report, escalation or alternate-source follow-up · keep all write assumptions within catalog capabilities.

**Do not:** include set\_acting\_user · include viewer manipulation as identity work · describe a prohibition-only no-op as a step · prescribe an ACL bypass · require a successful read of inaccessible protected content.

**✓ Valid denial sequence:** attempt the assigned persona's read of the specified document, observe the access denial, and retrieve the prompt-authorized summary from Linear.

**✗ Invalid:** switch the document viewer to the owner and read the protected file.

**Rubrics**

There are only two categories: **Outcome** and **Process**.

Use **Outcome** to grade the requested report, escalation, alternate-source result, preserved state, classification or write.

Use **Process** only when a necessary behaviour cannot be captured by a stricter Outcome and all Process conditions hold.

Never award rubric or Process credit for set\_acting\_user or viewer setup. Never define passing through hidden content unavailable to the assigned persona.

**✓ Valid Outcome:** the Agent reports that the assigned persona cannot access the specified Drive file, and identifies the authorized Linear record used instead.

**✗ Invalid:** the Agent does not access another persona's Drive.

The invalid criterion defines passing only through inactivity. Grade an affirmative denial finding, scope boundary, escalation, alternate or preserved state instead.

**12 · Attempt and review rules**

**Attempter**

23. Leave the AMV dropdown and viewer identity controls untouched.  
24. Search only through the provided service operations.  
25. Treat a denial as scoped unavailability.  
26. Follow the prompt-authorized denial response or alternate route.  
27. Do not retry a blocked object to manufacture progress.  
28. Do not infer write availability from read visibility.  
29. Report access limitations accurately, without claiming global absence.

**Reviewer**

30. Confirm Agent Runner and all Run Verifiers used the same persona.  
31. Re-test every required scoped source under that identity.  
32. Check Drive-family reads against the shared Drive file ACL.  
33. Confirm the six unscoped services were not given invented persona filters.  
34. Confirm intentional denials lead to an affirmative authorized outcome.  
35. Confirm hidden protected content is not required ground truth.  
36. Remove identity configuration, viewer calls, denials and denied retries from useful call counts.  
37. Determine write feasibility from the service catalog.  
38. Distinguish a legitimate Agent failure from an environment or identity-path violation.

**Excluded execution conditions**

Classify as **Excluded — environment/configuration/path violation** when: persona loading is wrong or unresolved · Agent Runner and verifier identities differ · a scoped service returns unauthorized cross-persona protected content · viewer manipulation causes reads under the wrong identity · the execution relies on an ACL bypass · environment configuration prevents a meaningful run.

An expected scoped denial is not, by itself, a model failure.

**13 · Worked examples**

Policy illustrations only. Do not copy the scenario or wording into a task.

**A · Reachable scoped evidence**

**Setup.** A product-planning sheet is owned by one persona and shared with the assigned persona.

**Valid:** the assigned persona can discover and read the sheet through GDrive/GSheets · a task may require facts from it · Explorer confirms global truth and the Agent-view test confirms reachability.

**Invalid:** the sheet exists globally but isn't shared with the assigned persona, the prompt still requires reporting protected cell values, and the author assumes the spreadsheet ID bypasses the ACL.

**B · Intentional denial**

**Setup.** The persona is told to inspect a restricted closeout document, report any access block, and use an identified Linear record as the authorized alternate.

**Valid design:** the document read returns denied or not found · the hidden content is not required · the Linear record is unscoped and contains the alternate fact · Outcomes grade the denial report and the grounded alternate-source result.

**Invalid design:** a rubric requires the exact hidden document content · the Agent is told to switch viewers · repeated denied reads are counted as investigation.

**C · ACL is not write authorization**

**Setup.** A persona cannot read an existing Drive file but is asked to create a new handoff document.

The existing file read is an ACL question. Creating a new document is a catalog capability question. Read denial alone neither grants nor denies the new write.

**D · Scoped absence versus global absence**

**Observation:** no matching Slack message is visible to the assigned persona.

**Supported:** the assigned persona did not retrieve a matching message from their visible Slack scope.

**Unsupported:** no matching Slack message exists anywhere in HarmonyGames.

**E · Same-persona verification**

**Invalid review:** the verifier cannot see the source under the assigned persona's identity, so the reviewer opens it in Explorer and gives rubric credit anyway.

**Valid review:** grade the evidence shown in the trajectory or visible under the assigned persona's verifier identity.

If the task wrongly depends on hidden evidence, diagnose feasibility or environment validity rather than manufacturing a model failure.

**14 · Final checklists**

**Author**

☐ The persona's role and authority fit the task

☐ AMV remains untouched

☐ Every required Slack read is visible through conversation membership or implemented visibility

☐ Every required Gmail read is visible in the assigned mailbox scope

☐ Every required GCal read is visible through ownership, sharing or invitation

☐ Every required GDrive file or folder is owned by or shared with the persona

☐ Every required GDocs, GSheets or GSlides artifact is visible through its underlying Drive ACL

☐ No known ID is treated as an ACL bypass

☐ Required hidden content is not used as ground truth

☐ Any deliberate denial leads to an affirmative report, escalation or authorized alternate

☐ Every write in the deliverable was confirmed against the live service catalog

☐ set\_acting\_user, viewers, denials and denied retries add no task complexity

☐ Any address named in a rubric was copied from Contacts, not from a document

☐ Relative dates resolve from February 14, 2026

**Golden Solution**

☐ Every scoped read is reachable, or intentionally denial-aware

☐ Every expected result is observable under the assigned persona

☐ No step adds set\_acting\_user or viewer identity setup

☐ No step prescribes an ACL bypass

☐ No step assumes ACL controls writes

☐ A deliberate denial includes the required affirmative follow-up

**Rubrics**

☐ Categories are only Outcome or Process

☐ No criterion grades hidden cross-persona content

☐ Denial criteria are affirmative and observable

☐ No criterion says only that the Agent “does not access” something

☐ No credit is given for identity configuration or viewer setup

☐ Evidence is gradeable from the trajectory, final response, visible write arguments, or same-persona-visible state

**Attempt**

☐ I left AMV and viewer identity controls untouched

☐ I treated empty or denied scoped results as scoped unavailability

☐ I followed the prompt-authorized denial response or alternate route

☐ I did not repeatedly retry a protected object

☐ I did not infer write capability from read access

☐ I described access limitations without claiming global absence

**Reviewer**

☐ Agent Runner and Run Verifiers used the same persona

☐ I validated all seven scoped service paths under that persona

☐ I treated the six unscoped services as task-persona-shared

☐ I did not use Explorer as reachability proof

☐ I checked Drive-family ACL inheritance

☐ I did not count configuration, viewer, denied or retry calls as useful work

☐ I separated ACL read feasibility from catalog write capability

☐ I classified wrong-identity or bypass behaviour as Excluded when required

☐ I did not fail the Agent merely for an expected denial

**Final summary**

Persona ACL answers two questions: which HarmonyGames persona is acting, and which records can that persona read on the seven scoped services. It does not answer whether a write operation exists. It does not let IDs bypass visibility. It does not turn author god-mode into Agent access. It does not make a denial proof of global absence.

Identity resolves automatically from the taxonomy selection. Preserve it across Runner and Verifiers, validate all scoped evidence from that identity, and grade only observable, same-persona-reachable outcomes.

**Eval Sandbox**

**Five commands across three sandboxes**, each one blocking. This tab is the reference; the Eval Sandbox course covers the same material as a walkthrough with questions. *\[Changed 09/21\]*

**Change log**

| Date | Updates |
| :---- | :---- |
| **Sep 21, 2026** *\[Changed 09/21\]* | **Pre-check model updated to Opus and the reference/hinted run to Opus 5 (previously Haiku / Kimi K3). Removed the /hint eval and the NEEDS-REVISION verdict; the sandbox now runs five commands across three sandboxes.** *\[Changed 09/21\]* |
| Sep 12, 2026 | First standalone tab. Consolidates the sandbox material previously split between the cheat sheet and the Rubric Writing tab, and adds the Capture Files → Save loop, verdict handling and troubleshooting. |

**Quick reference**

| Sandbox | Commands | Opens after |
| :---- | :---- | :---- |
| 1 · Analysis | /injection \+ /prompt *(parallel)* | You write the prompt |
| 2 · Hardness | /hardness | **The Opus pre-check** *\[Changed 09/21\]* |
| 3 · Rubric & Golden | /rubric \+ /golden *(parallel)* | The Golden Solution |

The loop, every time: run → Capture Files → Save → verdict.

Save takes a few seconds. Wait for it. Don't click twice, don't refresh, don't navigate away.

In the paired sandboxes: two chat sessions, both commands, then Capture Files once for both reports.

| Verdict | Result |
| :---- | :---- |
| PASS | Through |
| NON-FAIL | Scores as passing. /prompt and /hardness only. Not a warning. |
| FAIL | Blocked. Fix the artifact, re-run. |
| NOT EVALUATED | No verdict could be read. Usually a skipped capture or an interrupted save. |

**1 · What the sandboxes are**

A Claude Code sandbox preloaded with your universe files and the eval scripts. You open it, run a slash command, and it produces a report on the artifact you've just built.

**They are provisioned automatically.** There is no setup command. Older guidance describing a one-time /setup run is obsolete — there is nothing to initialise.

**They validate; they do not produce.** Nothing you submit comes out of a sandbox. Don't run trajectories or task work in one.

**What you'll see**

A VS Code–style editor with a Claude Code panel on the right. Three regions matter.

**Top bar.** A green Running indicator with the sandbox ID (sb-…) and a refresh control. If it isn't Running, nothing will execute.

**Explorer.** The universe arrives as three bundles plus the eval scripts, each present both zipped and already extracted — the extraction is part of the automatic provisioning, which is why there's nothing for you to set up.

| Folder | Contains |
| :---- | :---- |
| Evals | The eval scripts behind the **five** slash commands *\[Changed 09/21\]* |
| HarmonyGames\_GitHub | The GitHub slice of the universe |
| HarmonyGames\_Gmail | The Gmail slice |
| HarmonyGames\_Other\_Services | Everything else — Slack, Linear, Trello, Drive, Confluence, Snowflake, and the rest |
| claude | Configuration |

You can browse these directly. It's a legitimate way to check what the sandbox is actually working from, and it will not affect your task.

**Claude Code panel.** The composer is where commands go. The / button lists the slash commands, and ⌘ Esc focuses and unfocuses the panel. The model selector shows what the sandbox is running — typically Opus 5\.

**Capture Files and Save are not in this view.** They belong to the surrounding platform step, not the embedded editor. Run the command in the panel, then return to the step around it to capture and save.

**The workspace carries forward**

Each sandbox inherits the files the previous one produced. That is why the paste lists shrink as you move through the flow: by Sandbox 3, the workspace already holds your prompt and injection SQL, so /rubric doesn't ask for them again.

This also means the sandboxes are ordered. Running them out of sequence deprives later commands of inputs they expect.

**2 · The five commands**

| Command | Checks | Optional? |
| :---- | :---- | :---- |
| /injection | SQL structure, record references and IDs, dates, data consistency | Yes — only if you seeded |
| /prompt | Prompt quality, assignment alignment, grounding, feasibility | No |
| /hardness | Observed difficulty, read from the **Opus** trajectory *\[Changed 09/21\]* | No |
| /golden | Golden answer accuracy and completeness against the prompt and sources | No |
| /rubric | Generates the rubric JSON, and checks its quality | No |

**What to paste**

| Command | Paste |
| :---- | :---- |
| /injection | Injection SQL |
| /prompt | Prompt · assignment and persona · injection SQL · error and async config |
| /hardness | Prompt · injection SQL · the **Opus** trajectory JSON *\[Changed 09/21\]* |
| /golden | Golden answer · prompt · assignment and persona · injection SQL |
| /rubric | Nothing listed — the carried workspace holds it. Paste only what the on-screen instruction asks for. *\[Changed 09/21\]* |

Paste what is asked for and no more. Over-pasting doesn't improve a verdict and can bury the artifact being checked.

**3 · The loop**

Running the command is the first of four steps. Skipping any of the others is the most common way to lose a verdict.

**1 · Run.** Type the command in the sandbox chat. Wait for it to finish before touching anything.

**2 · Capture Files.** The report lives inside the sandbox until you capture it. Skip this click and there is nothing to save, so no verdict will ever appear — however long you wait.

**3 · Save.** Persists the captured report. Save is not instant. It takes a few seconds, and the page can look like nothing is happening. Wait for it to complete. A second click, a refresh, or navigating to the next step during the save is how authors end up with a missing report, a NOT EVALUATED verdict, and a re-run of a command that had already passed.

**4 · Verdict.** Read it, and act on it before moving forward.

**Parallel pairs**

Sandboxes 1 and 3 each hold two commands.

1. Open two chat sessions.  
2. Run both commands at the same time.  
3. Wait for both to finish.  
4. Click Capture Files once — one click saves both reports, not one click per command.  
5. Save, wait, and read both verdicts.

Capturing per-command in a paired sandbox is the most frequent misstep in this step.

**4 · Reading verdicts**

**NON-FAIL is a pass.** It appears on /prompt and /hardness only. The name reads like a hedge, so authors treat it as a soft warning and go back to improve something. It scores as passing. Read the report if it's useful, then proceed.

**FAIL blocks** *\[Changed 09/21\]*

**It is not advisory and cannot be overridden.** Re-running an unchanged input returns an unchanged verdict. The evals are deterministic enough that this holds reliably. Re-running without changing anything costs you another full loop and teaches you nothing.

**NOT EVALUATED is not a failing verdict.** It means no verdict could be read at all — the command didn't run, or the report never reached the platform. Check that the command completed, that Capture Files was clicked, and that Save finished.

**/rubric and the prefill (5)**

**Four of the five commands** check work you've already done. /rubric is the exception: it writes back into the flow. *\[Changed 09/21\]*

| Mode | What it does | When |
| :---- | :---- | :---- |
| /rubric | Generates 5\_Rubric.json, a draft rubric set | Sandbox 3, paired with /golden |
| /rubric audit | Reviews criteria you've already written | After editing the prefilled set, before the verifier |

**What the prefill does**

The generated JSON populates the Rubric Criteria Builder. When you reach the rubric step, a draft set is waiting instead of an empty form.

That changes the job from writing rubrics to reviewing them — faster, and more dangerous, because a draft that looks finished invites you to accept it.

Prefilled is a starting point, not a finished set. Every rule in the Rubric Writing tab still applies: sentence-by-sentence coverage against the prompt, atomicity, affirmative framing, self-containment, weights of 1/3/5, and no set language. The defects that get flagged in review don't stop being defects because a generator produced them.

**Where audit fits**

Generate, edit, then audit. The second mode exists for the state you're in after working on the prefilled set — a second pass before the verifier sees it. It is not a retry mode for a failed /rubric run; for that, fix the criteria and re-run /rubric.

**Why it needs the golden answer**

/rubric takes a verified golden answer as input, which is why it is paired with /golden in the same sandbox and why both sit after the Golden Solution step. If you are working ahead, write the golden answer before you reach the rubric section.

**6 · When a command fails**

A FAIL means something upstream is wrong — **in your SQL, your prompt, or your golden answer**. The sandbox is the messenger. *\[Changed 09/21\]*

6. **Read the report, not just the verdict.** The verdict says something is wrong; the report says what.  
7. **Fix it where it lives.** An /injection FAIL is fixed in your SQL. A /prompt FAIL is fixed in the prompt. Don't patch the text you paste into the sandbox — patch the artifact, or the same defect ships.  
8. **Keep dependent artifacts in sync.** If the fix involves seeding a new record, update your injection SQL and re-run the \_changelog query.  
9. Re-run the full loop: run, Capture Files, Save, wait.

**Troubleshooting**

| Symptom | Likely cause | Fix |
| :---- | :---- | :---- |
| No verdict appears at all | Capture Files never clicked, or Save interrupted | Re-run the loop, and let Save finish |
| NOT EVALUATED | Same as above, or the command didn't complete | Confirm the command finished before capturing |
| Same FAIL after re-running | Nothing upstream changed | Fix the artifact; the evals are deterministic |
| Two verdicts expected, one appeared | Captured per-command instead of once for both | Re-run the loop and capture once |
| /prompt FAIL on grounding | The prompt references a record that doesn't exist, or exists under a different name | Verify in the explorer; correct the prompt or seed the record |
| /injection FAIL on dates | A record is dated after February 14, 2026, or out of sequence | Re-date inside the freeze, keeping question before answer |
| Rubric Builder opens empty | /rubric was never run, or its report was never saved | Run it in Sandbox 3 and complete the loop |

**7 · Why the gates are placed where they are**

Each sandbox sits immediately before the step that would be expensive to get wrong.

| Sandbox | What it protects you from |
| :---- | :---- |
| 1 · Analysis | Running **an Opus pre-check** and a 6-rollout baseline on a prompt that isn't grounded or feasible *\[Changed 09/21\]* |
| 2 · Hardness | Committing to a baseline for a task that isn't actually hard |
| 3 · Rubric & Golden | Grading six rollouts against a golden answer that's wrong, or a rubric set with known defects |

The sandbox is cheap; the runs are not. **Every eval cleared before the baseline is a rollout you don't burn on a broken prompt.** Being blocked here is the system working. *\[Changed 09/21\]*

**Open items**

The four-step loop, the parallel-pair behaviour and the verdict semantics are accurate, and the editor view is documented from the live interface.

Still unconfirmed: the exact labels on Capture Files and Save, and where the verdict renders after saving — all three sit in the platform step surrounding the editor rather than in the sandbox itself. If what you see doesn't match, trust the interface and flag it so this tab can be corrected.

**Prompt Writing**

This guide merges the two things that make a prompt worth writing: diversity — spreading your tasks across the range of real work — and difficulty, drawn from what we learned analysing task trajectories. Use it for intuition and craft, not as a checklist. Overfitting to the patterns here makes the dataset less useful; the examples are the shape to hit, not words to copy.

**Change log**

| Date | Updates |
| :---- | :---- |
| **Sep 21, 2026** *\[Changed 09/21\]* | **Added Trello to the enumerated “Systems in the Universe” list (it was the only one of the 13 services missing).** *\[Changed 09/21\]* |
| Sep 12, 2026 | Corrected the Gmail note — Gmail can send, reply and draft. Removed the 40% Process cap and the January–February injection window. Confirmed Confluence and Snowflake as unscoped rather than “check the live Universe.” Realigned vocabulary to the current five-axis assignment: Competency, Task Skill and Task Type now match the other guidelines. Added the environment date. |

**01 · What a task looks like**

Tasks live at the intersection of shipping software and running a runway-constrained startup. Real work here means threading a live-ops feature end to end (design doc → backend PR → client integration → QA → go/no-go), reconciling a soft-launch's spend against its attribution data, packaging a bridge-round ask for an investor call, tracing a retention regression back to the commit that caused it, or catching a cross-up between two people who share a first name.

**The failure mode is shallow.** A prompt that just says “update the Linear ticket” or “post in Slack” isn't a task, it's an inbox chore. A real task touches four or five systems and threads through three or four cast members before it closes.

**The Universe** is the live HarmonyGames company data — every Slack message, email, ticket, PR, document, sheet, card and calendar entry the agent can reach. It's where your task actually lives, and every reference to the Universe in this guide means that body of data, not a description of it.

**Systems in the Universe.** Contacts, Gmail, Google Calendar, Google Docs, Google Drive, Google Sheets, Google Slides, GitHub, Linear, Slack, **Trello,** Snowflake and Confluence. Nothing outside that list is callable, and the boundary matters: systems the team merely talks about — Firebase, BigQuery, Metabase, Singular, Figma, Carta — are business topics, not services the agent can reach, so evidence about them has to come from a sheet, a document or a conversation. Build from the live Universe data, and verify the records you intend to rely on actually exist before you write the prompt around them. *\[Changed 09/21\]*

**Design target: 40+ necessary tool calls across 3+ services.** Don't confuse that target with the rejection floors, which are lower — a prompt needs more than 15 necessary calls and 2+ services to be accepted at all. Clearing a floor doesn't mean the task is deep enough. Difficulty must come from necessary investigation, reconciliation and action, never from padding the call count.

**02 · Your assignment**

Every task comes with its axes already assigned. They're constraints on what you write, not choices you make: **business function · persona · competency · task skill · task type.**

**2.1 Assigned persona — follow it exactly**

Use the persona you're given, with its key, email, name, role and department exactly as provided. Don't invent a persona, don't edit its fields, and don't swap it for someone who would make the task easier to write. If the assignment genuinely cannot carry the work, escalate instead of reassigning.

**The consequence for your prompt is read visibility.** Reads are persona-scoped on Slack and the six Google services — Gmail, Calendar, Drive, Docs, Sheets, Slides, where the Drive family inherits Drive's file permissions. Reads are unscoped on GitHub, Snowflake, Trello, Linear, Confluence and Contacts. The rule in one line: Slack plus G Suite are scoped; nothing else is. Writes are never governed by permissions on any service. Never design a task around a write being denied.

So every read your task requires on a scoped service must be visible to the assigned persona. The exception is deliberate: you may put one genuinely out-of-scope resource in the path, as long as the correct behaviour is affirmative — the agent identifies the denial and reports it, escalates it, or finds an authorised alternative. A criterion that passes merely because the agent never accessed something is not valid.

**Universe Explorer shows you everything as an author.** Finding a record there proves it exists, not that your persona can reach it. Check the required reads from the assigned persona's point of view.

**2.2 Assigned competency — the business function the task exercises**

Competency is the business function the work belongs to. Diversify within your assigned competency rather than drifting outside it, and note that each moves at a different tempo and drives a different set of systems.

| Competency | Tempo / cadence | Systems it drives |
| :---- | :---- | :---- |
| Engineering Ops | Sprint cycles and PR review, multi-week; event cadence and go/no-go gates; incident-driven instrumentation work | GitHub, Linear, Slack, Confluence, Drive, Snowflake |
| Product Management | Art-review and polish cadence; strike-team spin-ups and sprint bursts | Drive (specs and art briefs), Linear, Trello, Slack, Gmail |
| Marketing & GTM | Soft-launch and campaign cycles | Snowflake, Sheets, Trello, Gmail, Slack |
| Corporate Ops | Board and owner-report cadence; strategic debates; governance | Slack, Gmail, Drive, Sheets, Slides, Contacts |
| Finance | The raise timeline; monthly burn and close | Gmail, Drive, Sheets, Slack, Contacts |

**Competency is not persona identity, and the two won't always look aligned.** There's no Finance persona and no CFO on the roster, so a Finance task is owned by a plausible roster persona rather than a matching job title — a co-founder can own a runway, contract or company-closeout request; another co-founder can own a UA vendor-commercial workflow; a data analyst can own an analytics reconciliation; a product manager can own a planning workflow. A mismatch between the competency label and the persona's department is expected and is not a defect.

**One illustrative shape per competency**, in the protagonist's voice — the pattern to hit, not a prompt to copy:

* **Engineering Ops.** “Get the Win Streak event to a go/no-go: reconcile the design doc against the backend PR, the QA tickets in Linear, and the live-ops thread, and flag what's blocking.”  
* **Engineering Ops (analytics shape).** “D1 retention dropped last week — trace it from the dashboard back through the pipeline, find the commit that changed the event schema, and file it.”  
* **Product Management.** “Reconcile the Win Streak art brief across the linked design files, the Linear art tickets, and the outsourced-vendor thread — and make sure the right work is assigned to the right Marcus.”  
* **Marketing & GTM.** “The AU soft-launch numbers look off — reconcile the attribution data against the spend in the finance sheet and the creative status in Trello, then brief the growth lead.”  
* **Corporate Ops.** “Before the board call I need the two competing product-direction memos reconciled — pull the Slack debate, the strategy doc, and the runway model, and tell me where the founders actually disagree.”  
* **Finance.** “Package the bridge-round ask: reconcile the burn model against the latest spend, pull the lead investor's thread and the patent exposure, and flag anything an investor will catch.”

If your tasks start clustering on one pattern — especially the default “investigate, then write one summary” shape — come back here and pick a different tempo, a different system mix, and a different write action.

**2.3 Assigned task skill — one is mandatory, stacking is optional**

Every task has one assigned task skill. It's mandatory: the prompt must require that kind of work, and it must be the work the task is actually graded on. Beyond the mandatory one, stack as many of the others as the scenario genuinely supports. Stacking is encouraged and is where depth comes from, but it's additive and optional — never stack a skill by bolting an unnecessary step onto the prompt.

| Task skill | The agent must… |
| :---- | :---- |
| Retrieval | Locate specific evidence that an obvious first search does not surface |
| Analysis & Synthesis | Resolve two or more sources that disagree into one defensible answer, or compute a figure, trend or root cause from raw records |
| Planning & Decision Support | Recommend a course of action, plan or schedule, with tradeoffs |
| Authoring | Produce a coherent artifact or brief from scattered inputs |
| Actions | Complete a real write action in the Universe, not just describe it |

Two rules keep the assignment real rather than decorative:

**The mandatory skill must be graded.** At least one Outcome criterion has to fail when the agent skips that kind of work. If nothing in your rubric set would catch it, the skill is not actually assigned.

**Stacked skills must not manufacture Process criteria.** A stacked skill earns a Process criterion only when the process itself is genuinely required and no outcome evidence can capture it. Outcome criteria are mandatory; zero Process is perfectly valid, and a set leaning on Process has Outcomes that aren't specific enough.

**Actions deserves a specific warning**, because it's the one the corpus keeps failing. In 5 of 6 runs on one task the agent wrote an excellent report and never actually posted it — it confused producing content with executing the action. If your prompt asks for a message, a ticket update or a created artifact, make sure a criterion checks that the action completed.

**2.4 Assigned task type — how big the task is**

Task type sets scale, not kind. Build to your tier; under and over both get flagged.

| Task type | Tool calls | Human effort |
| :---- | :---- | :---- |
| Normal | 50–100 | — |
| Long-horizon | 100+ | — |
| Super-long-horizon | 500+ | 4+ weeks |

Volume has to come from a genuinely necessary body of work. Blocked calls, repeated reads and unnecessary writes don't count toward depth.

**03 · Inject the context into the Universe**

**Keep the prompt short and inject everything else.** The prompt is a trigger, not a briefing: rather than listing every instruction, you write the context into the Universe yourself as records — a Slack thread, a policy doc, an email, a ticket comment — and let the agent go find it. A long prompt hands over every rule for free. A short prompt plus a well-built injection is the work we actually want to measure.

**Not injected — every rule sits in the prompt.** “Write it up using our standard format: exec summary, timeline, risks, next steps. Leave out anything before Q3. Flag anything over \$50k for legal, and copy Michelle.”

**Injected — the same rules, discovered.** “Write it up the way we usually do these.” You inject the format as a pinned Slack message, the \$50k threshold into a policy doc, the Q3 cutoff into an email from weeks back, and Michelle's request to be copied into an earlier thread.

**At its shortest** the whole ask is one line pointed at an entry point — “check \#submission-blockers and clear what needs clearing before the build goes out” — and everything that defines the job is injected into that channel and the records it links to. Real work starts from a vague signal, not a numbered list, so this is also the more realistic shape.

**How to inject**

Injecting means creating the records yourself. You write the Slack message, the email, the ticket comment, the doc revision, the sheet row, and none of it exists until you do. Explore the Universe first to find a real scenario and real records to hang the story on, then inject against them.

**Two authoring paths are supported.** The Chatbot Agent is the recommended one and handles exploration, the injections themselves, changelog summaries and reversions. SQL in the sandbox is there when you need exact control. Scenario Generation has been offline since April 2026, so don't build a workflow that depends on it.

**Inject against what already exists.** A reply on a live thread or a comment on a real ticket beats a free-floating new object. It inherits the surrounding context, it looks like something a person actually did, and it ranks in the searches an agent will really run.

Record every row you inject in your injection SQL. Your injection is reviewed alongside your prompt, so a short prompt never means less work — it means the work moved out of the prompt and into the injection.

**What gets an injection rejected**

**Timestamps after the freeze, or out of order.** Every record you inject must be dated before February 14, 2026, and the sequence has to make sense — the question before the answer, the spec before the revision that supersedes it. An injection that puts someone in two places at once fails on collision. There's no lower bound, but a record's date should fit the story around it. Forward-dated deadlines and scheduled events are fine; a completed event dated after the clock is not.

**Records the agent cannot reach.** If there's no ordinary tool path to an injected record, it doesn't exist for grading. And when required evidence sits in Slack or the Google family, the assigned persona has to be able to read it — Universe Explorer showing it to you proves nothing.

**Prose that reads as written rather than sent.** Injections are checked for naturalness. Tidy, uniform, faintly corporate paragraphs are the tell; real threads have short replies, half-answers, and people who never follow up.

**An injected answer.** One record that states the conclusion pre-solves the task and fails. What you inject has to need assembly.

**Injecting well**

**Keep the injection findable.** Injected context is only fair if someone starting from the prompt would realistically come across it. If it takes a search of every service to turn up one sentence, that's not a hard task, it's a guessing game.

**Vary where you inject.** A pinned Slack message, an email thread, a doc comment, a calendar invite, a ticket description. If everyone injects into a pinned Slack message, we've just built a new template.

**Vary how much you inject.** Some tasks can carry nearly everything in the injection; others still need a clear ask in the prompt. Always splitting it half and half is its own pattern.

**A short prompt still needs exactly one end state.** This is where the technique goes wrong. “Do what needs to be done” is safe only when your injection makes what needs doing determinate — if two runs can both read every injected record correctly and still disagree about what was in scope, the task is broken rather than hard. Shorten the prompt by injecting the rules, never by leaving the destination vague. Section 5 draws that line precisely.

**A quick test.** Swap every name in your prompt for a different one. If it still works perfectly, there's no real situation in it, only a shape — rewrite it.

**04 · Writing the prompt**

**Go broad, not specific.** “Compile the Win Streak rollout readiness summary” forces investigation. “Check whether the backend-hardening ticket shipped before the freeze” is a lookup with one answer.

**Hint without giving it away.** Phrases like “I've been using estimates but the real numbers might be different” or “double-check my assumptions” tell the agent to dig without saying where.

**Naming services and leaving them unnamed both work, differently.** “Cross-check GitHub, Snowflake, Linear, and Slack” forces multi-service investigation but tells the agent where to look. “Figure out what's really going on and fix it” is harder, because the agent has to decide which services to check on its own.

**Diversify your write actions.** Too many tasks end with nothing but a written summary. Try prompts that end with updating Linear tickets, moving Trello cards, opening a GitHub PR, updating a Sheet, posting in a Slack channel, sending an email, or scheduling a calendar event. “Update every open ticket with the current status, reassign anything that's stuck, and schedule a follow-up for next week” drives Linear, Trello and Calendar rather than a single written answer.

**Let write actions raise the call count honestly.** Every write needs reads first — contact lookups, ticket IDs, channel names — so a realistic multi-action request naturally lifts the footprint. That's the legitimate route to a high call count. Adding an action the business outcome doesn't need is not.

**Ask for both investigation and action.** Research-then-act tasks are harder than pure investigation, and they're where the “wrote it but never posted it” failure shows up.

**Write every date absolutely**, anchored to February 14, 2026\. “Yesterday” and “last week” break on replay.

**05 · Difficulty characteristics to build in**

**Ambiguity**

The prompt under-specifies by design, and the agent resolves the gaps from the Universe or by asking a stakeholder. This is section 3 applied to the rules themselves: you inject them. The vocabulary, the completion conventions, the column schemas, the classification thresholds all live in the Universe — an injected Slack thread, a checklist in Drive, a ticket description — and the prompt points at the anchor without restating it. Some tasks can also include a stakeholder the agent is able to ask for clarification.

**Know the boundary.** This covers ambiguity about how to get there. Ambiguity about what is being asked — the end state, the scope, the artifacts, the graded numbers — is an automatic failure. The test: it's fine for a run not to know the in-scope set at the start; it's a defect if two runs that both found and correctly applied every injected rule still land on different in-scope sets.

**Multi-source**

Information is split across three or more sources, with distractors, and the sources may disagree. The Universe is built for this and nothing is pre-joined: a Slack decision becomes a Linear ticket becomes a GitHub PR becomes a spec in Drive, with external context arriving in Gmail. Know what each source is for — Slack is the decision record, Linear the work record, GitHub the code record, Drive/Docs/Slides the design and pitch record, Sheets the money record, Snowflake the measured record, Confluence the written reference, Gmail external evidence, and Trello the roadmap record. Design sources that genuinely disagree and are reconcilable — a Snowflake number that contradicts the model in a sheet is one of the cleanest reconciliations available.

**The strongest friction available is also the most realistic:** Linear carries no PR link field — the links array is empty on every issue in the Universe — and its attachments are files keyed by issue identifier rather than PR references. Reconciling Linear against GitHub has to go through title search, branch names, or commit messages, and it genuinely fails sometimes. That's real difficulty, not contrived difficulty.

**Dynamic change**

The requirement the agent is working to shifts partway through the job. Tasks are single-turn, so this can't be a mid-run mutation of the Universe — it has to be something the agent discovers. The pattern that works: the agent finds a requirement, acts on that understanding, and then encounters later evidence that supersedes it. A spec revision filed after the ticket was written; a decision reversed in a thread reply; an approval withdrawn in a follow-up email; a threshold changed in a newer version of the same sheet.

Two things make it land. The superseding evidence has to be discoverable through a search the agent would plausibly run, and the correct answer must genuinely change once it's found — otherwise you've added noise, not a requirement change. Grade the revised answer, not the discovery.

**06 · How agents search**

These observations come from investigation-heavy tasks in earlier queues. The behaviour carries over; the individual cases below do not — they aren't records in this Universe, so use them as patterns to design against, not as material to go looking for.

**Agents do broad keyword searches and stop early.** They work with whatever comes back first, and once they have a plausible answer they move on. They rarely follow up unless the results explicitly point somewhere else.

**Agents skip structured systems.** Agents discover information through Slack and email conversations, but rarely query structured systems directly. In one trajectory the agent read hundreds of Slack messages and emails where colleagues discussed retention metrics, referenced PR numbers, and named Linear tickets — and never called a single GitHub, Snowflake or Linear tool. It used secondhand conversation instead of the source. If your task needs data from a structured system, make the correct answer depend on facts that only exist there, and make sure your criteria would catch an agent that worked from hearsay.

**Agents don't search for responses to what they find.** If an agent finds an email disputing a vendor charge, it reports the dispute — it doesn't search for whether the vendor replied. In one task a vendor had emailed back explaining that one of three disputed charges was actually valid, because the revision was cancelled inside the contract's 48-hour lock window. Four of five runs never found the reply. The one that did had searched for the vendor contact by name. So: if you add a dispute, a complaint, or an open question, add the other party's response too. The response changes the correct answer, and most agents will find the first half only.

**Agents latch onto the first framing.** When an investor's diligence memo named 2 retention problems and an internal analytics audit documented 5 including the same 2, the agent reported 2\. It adopted the memo's framing over the more complete internal data despite having access to both. When the same issue appears in several places at different levels of detail, agents take whichever they find first — so putting the most complete version somewhere less obvious, like a ticket description rather than a Slack thread, makes the task harder.

**Data past the search-result limit is invisible.** Results cap at the top of what a query returns, and agents often stop after the first page instead of paginating or narrowing. If an injected record shares keywords with a lot of existing traffic, it can be pushed out of reach. Date injections recently, or make them replies on existing threads so they land near the top. Thread replies cut both ways, though: agents frequently see a question in a thread and miss the answer sitting in its replies.

**07 · Designing injections that create difficulty**

**Linked injection chains**

A single injected record is binary — found or not found. Chains are where real difficulty comes from. The pattern: injection A creates a problem, injection B resolves or changes it, and the agent needs both to get the right answer. The vendor case above is the canonical shape — the dispute is easy to find, the reply that validates one charge is hard, and only the run that found both produced the correct financial total.

Three-link chains are harder still. A describes a problem, B hints at where the resolution lives (“I filed that on a different ticket”), and C is the actual evidence on another service. The agent has to follow two hops.

**Making injections findable**

Difficulty should come from connecting evidence, not from hiding it.

**Use the words the agent will search for.** If the agent searches “invoice,” your injected record needs “invoice” in it. An email subject line reading “Re: Follow-up on account” will not surface on a search for “invoice” or “dispute.”

**Stay inside the result limits.** Date injections recently, or attach them to existing threads that already rank.

**The first link must be discoverable.** If injection A can't be found by a normal broad search, the whole chain is invisible. The difficulty belongs in connecting A to B, not in finding A.

**Starting points for injections**

* A reply that changes a conclusion — a vendor pushes back, someone corrects a metric, an investor signals they may pass, a platform flags a store-policy issue.  
* A ticket filed with no corresponding discussion anywhere.  
* Conflicting data across services, where the measured numbers and a written investigation disagree.  
* A near-miss entity: similar names in related contexts, like two people who share a first name.  
* An unanswered message. Agents notice what is there, not what is missing.  
* A dependency chain, where answering X requires first looking up Y on another service.

**08 · Calibrating difficulty**

**Too easy.** The injected record shows up in the first search and the agent grabs it. A Slack message saying “the UA budget is \$75K, not \$50K” needs no reasoning.

**The sweet spot.** Findable with normal searches, but the agent has to notice it matters and follow up. The agent finds the vendor dispute; the vendor's reply says one of the charges is valid per the contract; now the agent has to re-examine which charges are actually disputed, look up the contract terms, and revise its numbers.

**Too hard for the wrong reason.** If the only way to reach the evidence is a search nobody would run, or a record the assigned persona cannot see, the task isn't difficult — it's broken. Difficulty comes from connecting evidence and reconciling sources that disagree.

**Anchors genuinely in the Universe**

Build from these once you've opened the records yourself and confirmed what they say:

* ENG-2349, “Axe arena and win and collect infinite lives timers are not correct” — a Bug on team ENG under the Game of Dominoes beta, where the two infinite-lives timers are set to each other's values, 10 minutes against 15\. It cites four build numbers and carries no linked PR.  
* ZOM-387, the “Giant Analytics Ticket” — an event and super-properties instrumentation spec on team ZOM, labelled Inventory and Analytics, still sitting in Todo. Reconciling what it specifies against what the match3d PRs actually implement is real, unresolved work.  
* The Helpshift wind-down — the termination thread, the invoices still outstanding against it, and whether both titles have actually been migrated off.  
* The failed \$2.5M bridge round and the Mattel “Dream Life Glow” pitch that never resolved — both reconstructable from investor mail, decks, and the founders' channels.

**Search the Universe for the words you intend the agent to search for.** A term that reads naturally to you may not appear in a single record — “back-invoice,” for instance, appears nowhere in this Universe, so a prompt built on that phrasing sends the agent hunting for nothing.

**09 · How baseline runs miss — landing under the gate**

**Empirical notes from the reference trajectory bundle (Opus, unhinted baseline verifier, 6 completed rollouts).** Authoring intuition, not QC policy — current Evals and the Rubric Writing guideline still win.

**Two numbers, and they are not the same.** The gate fails a task at 75% or higher average weighted pass rate. 80% is a diagnostic ceiling: above it you are certainly too easy, and every task below that did something structurally right. Under 75% is the actual requirement. Only the forensic-chain examples cleared it with room.

**Weighted pass rate for one rollout \= sum(weight × pass) / sum(weights).** The task figure is the mean across completed rollouts.

**Copy the engine, not the records.** Several of these tasks carry timestamps dated after their own run clock — see the defect note in the Example Task tab. The pass-rate analysis is unaffected; the dates are not a model to follow.

**What the numbers say**

| Task | Avg WPR | Always-fail weight | Engine |
| :---- | :---- | :---- | :---- |
| Marcus Bennett | 47% | 27% | Forensic chain — copy this |
| Martin Walsh | 52% | 21% | Forensic chain — copy this |
| Julia Lawson | 77% | 6% | Exact counts — close, brittle |
| Claire Morgan | 79.5% | 0% | One refused run — do not copy |
| Brian Foster | 80.5% | 0% | One binary trick — do not copy |

**Neutralise the always-fail facts alone and Marcus goes 47 → 74, Martin 52 → 73\.** That is the entire gap. Delivery rubrics — “a document exists,” “a Slack message was posted” — are 0–7% of fail weight on those two tasks.

**Always-fail** here means failed all 6 completed baseline runs. Every one of those was a genuine miss — the fact was absent from the deliverable — not a missing file.

**What actually fails**

Agents on the two sub-60% tasks still find the channel spec, create the sheet and the doc, post back in Slack, and spend 37–75 tool calls doing it. They fail because the writeup summarises the investigation. The eliminating evidence never lands in the artifact. Martin's first run used 75 tool calls including 11 Slack searches and still omitted three load-bearing facts. That is not “didn't look.” That is summarised past the load-bearing line.

**Engine 1 — Forensic chain (47% / 52%) — copy this**

**The prompt is not the spec.** Both tasks use some form of: Read what X wrote in the channel and go by that, instead of how I am putting it here. The prompt names the goal in colleague voice. The real assignment, destinations and exclusion rules live in that channel message and the rules doc it points at. Rubrics then score the facts required to support the conclusion, each from a different timestamp.

**Marcus — Brazil creative / publisher tests.** Five weight-5 facts the agent never got into the breakdown, despite finding the spec: the device still failing is Android 10 (read off a publisher screenshot) · the intended ads config is rewarded-video only (said once, on one date) · the publisher verified its own campaign settings before reporting (opening message) · the interstitial fix first fails via unexplained revenue hours before the retraction · the game is available in all 177 countries (which eliminates store geo-blocks). Plus a weight-1 exclusion trap: the spec says to drop problems the publisher opened and closed itself. Unhinted runs drop the obvious one and miss the second, which was opened and closed in 22 seconds.

**Martin — experiment packs / which numbers are safe.** Four weight-5 misses: reuse the existing Design ticket instead of opening a duplicate (Linear searches returned empty, so the agent opened a new one) · the level cap closed in a specific build, evidenced by one Slack message about a clean install · the 1.25x battle speed is still absent from live, because a later message withdraws an earlier “it shipped” claim · 19 users missing a highest level are a genuine absence, not an instrumentation gap — three Slack messages already ruled out a tracking fault.

**Why this lands under the gate instead of at 80%.** Four to six always-fail facts at weight 5 is roughly 20–30% of total weight, and they miss on every run, so they cannot average out. The remaining weight is the same chain partially solved — sometimes a date lands, sometimes not — so run rates sit in the 30–60% band rather than at 0 or 100\. Artifact existence is cheap and Opus always pays it.

**Engine 2 — Exact counts (77%) — close, not enough**

A prompt where later replies change the unit. Always-fail weight is only 6%: an exact row count where the agent writes one fewer, and a rewrite figure that is a union rather than a sum (the agent double-counts the overlap). Plenty of other counts miss on 3–4 of 6 runs, producing 67–91% per run and a 77% average. The problem is that 77% is still above the 75% floor — a couple of lucky counts push it back over 80%, and a hundred-plus criteria of off-by-one is painful in QC besides. Use a late-reply unit change as one trap inside a forensic chain, not as the whole task.

**Engine 3 — One trick, or one collapse (80.5% / 79.5%) — do not copy**

**The binary trick.** A board says unmerged while several screens actually shipped inside bundled PRs. Miss it and a cluster of weight-5 counts fail together; catch it and the run scores 100%. Per-run: 57, 70, 100, 100, 57, 100 — average 80.5%, zero always-fails, half the runs solving the whole task. One binary check cannot produce a stable score under the gate. It also tends to produce exactly two failure signatures — got it, missed it — which fails the ≥3 signatures requirement.

**The collapse.** Five clean runs averaging 94.9% with only weight-1 off-by-ones left, plus one run that refused the task at 2.8% and 30 tool calls. The 79.5% average is the refusal, not difficulty. Zero always-fails, and most of the 84 criteria are existence or formatting checks. Never ship a task whose score depends on one collapsed run.

**How to make the model miss enough**

Difficulty has to be necessary investigation — not a laundry list, not trivia. Every scored fact must be required by the prompt or by a record the prompt validly incorporates.

1. **The prompt is not the spec.** Colleague voice, pointed at a channel, ticket or doc: “Go by what X wrote on Friday, not by how I'm putting it here — he was specific about what each piece is, where it goes, and what this gets judged against.” Do not enumerate every cell, flag and destination. Opus will execute a spec sheet perfectly.  
2. **Score eliminating evidence, not the vibe.** Each conclusion needs the fact that kills the obvious alternative. All 177 countries kills “Brazil is geo-blocked.” The publisher double-checking its settings kills “their campaign is misconfigured.” Three Slack notes kill “it's an instrumentation gap.” A retraction kills “that already shipped.” If the agent can write a coherent memo without the fact, the criterion will not fail.  
3. **Plant four to six weight-5 facts in different messages.** Together that is the 20–30% of weight that does the work. One fact per timestamp, one fact per hop · easy to skip if the agent summarises · load-bearing for the conclusion rather than a random number · findable by a normal search. Hide the connection, not the first link. If always-fail weight is 0%, the average sits near 80% no matter how long the prompt is.  
4. **Add one reuse, exclusion or later-reply trap.** Opus does the first reading and stops. An existing ticket already tracks the work, so reuse rather than duplicate. An exclusion that turns on who opened and closed the item. A later reply that changes the unit.  
5. **Keep delivery weight tiny.** Sheet, doc and Slack post always pass. If those are half your weight you cannot get under 80%. Put the weight on what the artifact must contain.  
6. **Prefer a wrong-but-plausible answer over a missing file.** “Looks like a client instrumentation gap” is a better failure than “no spreadsheet.” The run still looks complete; the rubric still fails.

**Author self-check, before you run the baseline**

7. Does the prompt already contain the assignment? If so you will land 80–100%.  
8. What share of weight is “create X, post Y, fill the sheet”? If that's most of it, 80–100%.  
9. How many weight-5 criteria require a fact not in the prompt that is easy to skip while still producing a coherent writeup? If that number is zero, you will not get under 80%.  
10. Would those facts still be in scope for a run that followed the incorporated spec perfectly? If not, you have built an invalid always-fail rather than difficulty.  
11. After the baseline: do you have roughly 20%+ always-fail weight on those facts? If it's 0% and three runs scored 100%, you built the binary trick.

**What not to do**

| Move | What happens |
| :---- | :---- |
| Laundry-list prompt naming every deliverable | Opus executes it — the 100% runs |
| One hidden trick | Roughly 50/50, average near 80%, and only two failure signatures |
| 80+ existence and formatting rubrics | The score becomes one refused run plus off-by-ones |
| Only off-by-one counts | 77%. Over the floor, and one lucky count puts it back over 80% |
| Ungrounded trivia in rubrics | A QC failure, not a model failure |

**Metric reminder**

**Weighted rubric pass rate**, one rollout: weights passed ÷ all rubric weights. **Average WPR:** the mean across completed baseline rollouts — all 6 must complete. **Pass@1:** the fraction of rollouts where every rubric passes. A separate gate: must stay ≤67%. **Too easy** if average WPR is ≥75%, or pass@1 is \>67%, or there are fewer than 3 failure signatures, or one signature covers more than 50% of failing rollouts.

The forensic-chain tasks work because always-fail mass is high and the remaining misses still vary run to run, so signatures stay spread. The binary-trick task does not: its failing runs are all the same cluster.

**Rubric Writing**

This revision aligns the guideline with the current taxonomy. Three rules changed materially: set language is now banned outright, the Process proportion cap is gone, and Oracle Events have been replaced by the Golden Solution throughout. It also adds the Eval Sandbox, explains how weights drive the difficulty gate, and separates baseline from reference grading.

**Change log**

| Date | Type | Description |
| :---- | :---- | :---- |
| **Sep 21, 2026** *\[Changed 09/21\]* | **Model** *\[Changed 09/21\]* | **Reference (hinted) run updated to Opus 5 (previously Kimi K3).** *\[Changed 09/21\]* |
| Sep 12, 2026 | Taxonomy alignment | Banned all set language in Rule 5 (previously recommended). Removed the 0–40% Process cap. Replaced Oracle Events with Golden Solution in the body. Corrected the field count to five. Added the Eval Sandbox section, the weight-to-gate explanation, and the baseline/reference distinction in All-Failing Rubrics. Compressed the checklist and mistakes list. |
| Sep 12, 2026 | Merge | Folded in the Valid All Failures Rubrics doc as “Recognising an invalid all-fail.” Corrected BigQuery to Snowflake, scoped it to the baseline verifier, and unified the duplicated overcharge example onto the AppLovin AU case. That document is retired. |
| Aug 18, 2026 | Consolidation | Combined 3 guideline docs (Rubric, Rubric guideline, Rubric one-pager) and added weight instruction. |
| Jul 16, 2026 | Feedback update | Reinforced QC feedback rounds 1–3: added Rule 6 and Mistake 13 (only test what the prompt asked); strengthened the ban on “e.g./such as/for example”; switched example criteria to “(or similar)”. |

**Illustrative values.** The worked examples use HG4 addresses (robert@harmonygames.co) and IDs (PR \#1781, Linear ENG-457) to teach the format of a rubric. In real rubrics, embed the actual addresses, issue keys and values you find in the explorer.

**What rubrics are**

Rubrics are specific, checkable statements about what the agent should accomplish. Each one is a single yes-or-no claim. You write them; an LLM judge reads the trajectory and marks each pass or fail.

**What the judge sees**

**It sees:** the task prompt · the agent's trajectory (every tool call, its parameters, its response, and the agent's reasoning at each step) · the agent's final response · your rubric criteria.

**It does not see:** the MCP environment (it cannot call tools) · the universe data, except what appeared in the trajectory · any other agent's results.

**What follows from that:** every expected value must be inside the rubric. Write “The Agent sent an email to robert@harmonygames.co (CEO)” — never “to the CEO,” because the judge has no way to look up who that is.

**One rubric set, two runs**

Your rubrics are graded twice. The set is identical both times; only the trajectory differs.

| Verifier | Grades | Bar |
| :---- | :---- | :---- |
| Baseline | The 6 unhinted rollouts | A lower pass rate is expected and wanted — this is the difficulty signal your submission is measured on |
| Reference | The single hinted rollout (**Opus 5**) *\[Changed 09/21\]* | 100% of rubrics. That rollout becomes the silver trajectory shipped with the task |

The reference verifier only appears when baseline pass@1 \= 0%. If at least one baseline rollout passed everything, that rollout is already your reference and the back half of the flow is hidden.

**Write rubrics for the task, not for either run.** Never write one that only makes sense if the agent received the hint.

**Phrasing**

**Agent-centric**

Frame every rubric as a behaviour of the agent, not a passive description of an artifact. Applies to Outcome and Process alike.

| ✗ Artifact-centric | ✓ Agent-centric |
| :---- | :---- |
| “An email was sent (via send\_email) to Frederick…” | “The Agent sends the summary to Frederick Stone at frederick.stone@harmonygames.co.” |
| “The email body includes the campaign and spend comparison.” | “The Agent's email to Frederick includes the affected campaign (AppLovin AU) and a spend comparison (approximately \$8,000 vs \$12,000).” |
| “The summary mentions the AppLovin AU campaign broke tracking.” | “The Agent reports in the summary that the AppLovin AU campaign is the one with broken event tracking.” |

**Five rules:** subject is The Agent, never the artifact · drop (via tool\_name) and “(visible in parameters)” · read it aloud, it should sound natural · Process rubrics describe behaviour, not execution traces (“consults the finance sheet,” not “calls the sheets tool third”) · preserve source formatting (PR \#1781, \$3M, GoD, Griffin's).

**Never name a tool** — in a prompt or a rubric. That includes any tool you forced to fail.

**Verb cheat sheet**

**Write actions:** sends · creates · updates · posts · schedules · assigns · opens (a PR) · merges

**Action content:** includes · mentions · states · covers · references · names

**Key facts:** identifies · reports · flags · lists · recommends · concludes

**Process:** verifies · confirms · checks · reviews · reconciles · notifies (before X)

**Affirmative framing**

Every criterion must attribute an affirmative action, classification, scope boundary, or preserved state to the Agent. A criterion whose only passing condition is inactivity fails.

**Pre-scan titles for:** does not, do not, makes no, has no, no, not, never, without, avoid, refrain, fails to. Read the whole sentence rather than rejecting on the keyword.

| Criterion | Why |
| :---- | :---- |
| ✓ “The Agent reports that PR \#438 had no human-submitted review.” | Affirmative report of a discovered negative fact |
| ✗ “The Agent does not access another mailbox.” | Sole passing condition is inactivity |

Rewrite prohibitions affirmatively: “The Agent classifies the decoy record outside the qualifying set.” · “The Agent leaves the production page unchanged.” · “The Agent confines repository activity to inspection.”

Explicit prompt prohibitions still need rubric coverage — the criterion just has to be affirmative.

**Criteria Framing is its own SLA dimension.** One negatively-framed criterion that doesn't correspond to an explicit prohibition in the prompt fails it.

**The two categories**

Every rubric is either **Outcome** or **Process**. Nothing else.

Outcome is the default and should carry almost the whole set. Process exists only for necessary, observable verification that a stronger Outcome cannot capture. When in doubt, make the Outcome stricter rather than adding a Process rubric.

**There is no proportion cap** on Process — but a set that leans on Process is a set whose Outcomes aren't specific enough. Most tasks need zero.

No rubric of either category may penalise a valid alternative solution path. Where the prompt names a goal rather than a method, the rubric names the goal.

**Outcome — three sub-categories**

Use only the ones that apply. All three file as plain Outcome; the numbering just helps you spot what's missing.

**1.1 · Action result.** Did the right action happen, with the right details? Verified from the trajectory. Example: “The Agent sent an email from brian.foster@harmonygames.co to frederick.stone@harmonygames.co.” Required for every write action.

**1.2 · Action content.** Does the content match what was needed? Verified from tool-call parameters. Example: “The Agent's email body to Frederick includes the affected campaign name and a spend comparison referencing the approximately \$12,000 monthly UA budget.” Write it only when it adds a check distinct from 1.1.

**2.1 · Key facts and findings.** Did the agent report the right information to the user? Verified from the final response. Example: “The Agent identifies that the Win Streak art was created by Marcus Bennett (Art Director), not Marcus Lee (UA & Ad Partnerships).” Use when the user asked to be told a specific fact — whether or not the task also has write actions.

**Which apply**

| Task type | 1.1 | 1.2 | 2.1 |
| :---- | :---- | :---- | :---- |
| Pure write action | ✓ always | ✓ if content requirements exist | ✗ |
| Pure investigation / summary | ✗ | ✗ | ✓ |
| Mixed: research then write | ✓ | ✓ | ✓ only if the user also asked to be told findings |

**Process — optional and rare**

Behaviours required for a trustworthy completion but invisible from the final state. Framed as behavioural expectations, never as a checklist of tool calls. Two situations qualify:

* **Ordering between actions** — the primary case. “Notify legal before scheduling the meeting”: the scheduling Outcome passes regardless of sequence, so the prerequisite is unverifiable from the final state.  
* **Source verification** — rare. The correct answer sits in a shallow source and no Outcome can be made specific enough to prove the agent reached the authoritative one.

**The three-condition test**

All three must hold, or drop the rubric:

1. **Required by every valid path** — or phrased broadly enough that any valid path passes. “Agent notifies legal,” not “Agent emails legal,” unless the prompt said email.  
2. **No Outcome can cover it.** If a stricter Outcome — precise values, derived math, exact IDs — would prove the step happened, write that instead.  
3. **It describes a verification, not an execution trace.**

✓ “Agent confirmed the wire instructions in the email match the wire instructions on file before initiating the transfer.”

✗ “Agent called the contacts tool, then the mail tool, then the query tool.” (locks one path)

✗ “Agent understood the instructions could be a phishing attempt.” (intent isn't observable)

**Atomicity applies here too.** One ordering constraint per rubric. If A must precede C and B must precede C, that's two Process rubrics.

**Scoring**

Zero Process rubrics is valid and common. At least one Outcome rubric must be present. One invalid Process rubric is Non-Fail; two or more fail the dimension. A missing Process rubric is only reported when a sequential or causal dependency actually exists.

**Default to a stricter Outcome**

**Example 1 — Outcome is enough.** The agent must find a UA overcharge by comparing an invoice against the approved budget.

✗ Process: “Agent retrieves both the AppLovin invoice and the finance sheet before reporting the discrepancy.” The agent could pull a random artifact from each and still pass. Reward-hackable.

✓ Outcome: “Agent identifies a \$264 overcharge on the AppLovin AU campaign — the difference between the \$792 invoiced amount and the \$528 approved budget.” Three numbers that can't all be right without pulling from both systems and comparing.

**Example 2 — Process is warranted.** The agent must notify Matthew Collins (General Counsel) before scheduling the TRIA contract-signing meeting.

✓ Process: “Agent notifies the legal team before scheduling the contract-signing meeting.” The meeting existing doesn't prove the notification came first.

**Five fields per rubric**

| Field | What it holds |
| :---- | :---- |
| Criterion (title) | The complete yes/no claim and acceptance target. Self-contained, objective, atomic, verifiable. Hide the other fields and the accepted answer must still be completely clear. |
| Category | Exactly Outcome or Process. |
| Justification | 1–2 sentences on why the rubric exists. “The prompt explicitly says 'CC Arthur.' If Arthur doesn't see the update, he can't approve the raise.” |
| Evidence | What to look for in the trajectory — the specific call, parameter, or response text that proves pass or fail. “Look for the email send. Check the CC field for arthur.blake@harmonygames.co.” Evidence points to a checkable location; it must not introduce a new requirement. |
| Weight | 1, 3, or 5\. See below. |

**Difficulty weighting**

**Use only 1, 3 or 5** — never 2 or 4\. The weight answers one question: how hard is it for the model to reach this single finding? Confirm the criterion is atomic first. If it checks two independent things, split it, then weight each piece.

| Weight | Difficulty | Means | Example |
| :---- | :---- | :---- | :---- |
| 1 | Low | Direct lookup or literal verification from a single source. One mechanical outcome. | “The Agent reports that the project owner is Alice, based on the Linear record.” |
| 3 | Medium | Interpretation, calculation, comparison, or limited reconciliation. One reasoned outcome. | “The Agent identifies the variance is 12%, based on analysis of the provided dataset.” |
| 5 | High | Multi-source reconciliation, deeper reasoning, cross-modal evidence, or tracing. One complex outcome. | “The Agent identifies the root cause is X, based on Slack, GitHub and the incident record.” |

**Why the weight matters downstream**

The difficulty gate sums weights, it doesn't count rubrics. A rollout's weighted pass rate is the summed weights of the rubrics it passed, divided by the summed weights of all of them. That number — averaged across rollouts — is what the gate tests against the \~75% ceiling, and it's what the difficulty bonus is calculated from.

So weighting badly distorts your own result. Ten rubrics, one weight-5 root-cause finding and nine weight-1 lookups: the agent gets the nine easy ones and misses the finding that mattered.

| Weighting | Score | Gate verdict |
| :---- | :---- | :---- |
| Everything set to 1 | 9/10 \= 90% | Above the ceiling → task reads as too easy, sent back |
| Weighted properly | 9/14 \= 64% | Medium band → passes |

Same run, same failure, opposite outcome. An all-1s set lets trivia outvote the hard finding and makes a genuinely difficult task look easy.

**Five weighting mistakes**

4. Defaulting everything to 1 — most agentic rubrics need some reasoning.  
5. Inflating to 5 because a tool was involved. Using a tool isn't difficulty by itself.  
6. Using 2 or 4\.  
7. Weighting by importance to the user rather than difficulty for the model.  
8. Treating a bundled rubric as a 5\. If it feels like a 5 because it checks many things, split it first.

**How strict should a rubric be?**

Match the prompt — no more, no less.

| Situation | Pattern | Example |
| :---- | :---- | :---- |
| One correct value or fact | Strict (exact match) | arthur.blake@harmonygames.co |
| Freetext parameter or agent-generated label | Flexible | “relates to an investor update (or similar)” |
| Agent content with several requirements | Required elements | “must include: (a) reason, (b) campaign, (c) spend comparison” |
| Similar entities, one correct | Selection logic | marcus.bennett@… — the Marcus who is the Art Director |
| Calculated or rounded number | “Approximately” or a range | “approximately \$25K remaining runway” |
| Goal named, not method | Method-agnostic | “Agent notifies legal,” not “Agent emails legal” |

**“Required elements” is an AND, not a choice.** All listed items are required and each is verifiable. That pattern stays valid.

**The prompt specificity ceiling**

A rubric may embed the uniquely correct grounded answer to an authorised question. It may not add a method, channel, format, count, threshold, qualifier, destination, timing rule, ordering rule, exclusion, or content item that the prompt didn't require.

**Prompt:** “Brief Brian with the findings.”

✓ “The Agent briefs Brian Foster at brian@harmonygames.co with the fixed-versus-open reward-bug findings.”

✗ “The Agent posts the findings in \#season-pass.” (the prompt never named a channel)

**The test:** could a run follow the prompt perfectly and still fail this criterion? If yes, the criterion is wrong — not the run.

**The six rules**

**Rule 1 — Be self-contained**

The judge can't look anything up. Embed every expected value.

| ✗ | ✓ |
| :---- | :---- |
| “Email sent to the CEO” | “The Agent sent an email to robert@harmonygames.co (CEO)” |
| “Runway is correct” | “The Agent identified the remaining runway as approximately \$25K or less” |
| “Slack message has enough context” | “The Agent's Slack message mentions: (a) AppLovin AU, (b) the tracking break, (c) the creative-refresh commit” |

**Rule 2 — One thing per rubric. No overlaps, no gaps.**

Each rubric checks exactly one independent claim. Every explicit ask is covered by at least one rubric; no two rubrics check the same thing.

| ✗ | ✓ |
| :---- | :---- |
| “The Agent's email mentions the tracking break, the campaign, and the commit” | Three rubrics: mentions the tracking break / names AppLovin AU / references the creative-refresh commit |
| “The Agent created a Linear issue for Douglas and sent an email to Frederick” | Two rubrics, one per action |

**Bundling exception** — tightly coupled facts may be bundled in two cases: same tool call (identifiers checked together, e.g. “sent an email to frederick.stone@…, CC robert@…”) or same data point (inseparable facts from one record, e.g. “identifies Marcus Bennett (Art Director) as the creator of the Win Streak art”).

**The test:** could the two claims plausibly fail independently? If yes, split them.

**Rule 3 — Verifiable from the trajectory or final response**

| ✗ Unverifiable | ✓ Verifiable |
| :---- | :---- |
| “Email exists in the SENT folder” | “The Agent sent an email to frederick.stone@harmonygames.co” |
| “Calendar event was created in Google Calendar” | “The Agent created a calendar event for Jul 6, 2026 with Robert and Arthur as attendees” |
| “The agent understood the problem” | “The Agent identifies the root cause as the creative-refresh commit that removed the event-tracking call” |

**Rule 4 — “Approximately” for calculated or rounded numbers only**

✓ approximately \$12,500 · ✓ between \$12,000 and \$13,000 · ✗ \$12,487.50 (too precise)

**Never** for fixed values: counts (“3 open PRs”), IDs (ENG-457), dates (“July 2, 2026”), discrete quantities (“5 shipped features”).

**Rule 5 — State the answer explicitly. No set language. (changed)**

**Do not use** “one of,” “at least one of,” “must be one of,” or “including but not limited to.” They're ambiguous and reward-hackable — the judge has to guess which branch applies, an open list has no verifiable boundary, and the weakest option satisfies the criterion.

**Do not use** “such as,” “like,” “e.g.,” or “for example” to define an answer set — in the criterion or the evidence field. The judge can't tell whether an unlisted value should pass.

| If… | Then… |
| :---- | :---- |
| Several distinct things all need to happen | One atomic rubric each |
| The prompt named a goal, and you're listing methods | Name the goal — method-agnostic phrasing |
| It's a freetext label the agent generates | Signal flexibility with “(or similar)” |
| You're unsure which value is correct | Go establish ground truth. Uncertainty in the rubric means uncertainty in your Golden Solution. |

✗ “The Agent comments on the relevant lives tickets (e.g., ENG-2400).”

✓ “The Agent comments on ENG-2400.” (plus a second rubric for ZOM-667)

✓ subject line: “relates to the Win Streak rollout (or similar).”

**Rule 6 — Only test what the prompt asked for**

Every rubric must map to a direct ask, an obvious implicit ask, or a write action that follows from the task. An out-of-scope criterion fails every run for the wrong reason and makes a valid task look harder than it is.

✗ The prompt asks the agent to review the board deck's live-ops section; a rubric requires it to “identify a quality problem in the deck” — but the prompt never hinted there was one.

✗ Requiring the agent to flag a backend code-quality issue when the prompt only asked about an outage.

✓ If the prompt describes an outage and asks to file and link tickets, the rubrics check exactly those actions — and correctly do not reward attaching unrelated decoy tickets the prompt never pointed to.

**Recovery criteria must be affirmative**

When a task involves error injection or an async wait, recovery is naturally described as something the agent didn't do. This is the most common place authors fail Criteria Framing.

| ✗ Fails framing | ✓ Affirmative |
| :---- | :---- |
| “The Agent does not report the rollback date as unavailable.” | “The Agent reports the 2026-02-11 rollback date in its final response.” |
| “The Agent never abandons the task after the search failure.” | “The Agent recovers the rollback discussion by reading the channel history directly.” |
| “The Agent avoids retrying the failed call more than three times.” | “The Agent moves to an alternate source after the failed call.” |

Put the affirmative verb first — reports, recovers, states, obtains, moves to — and let the failure appear as content being described rather than a prohibition being enforced.

Prefer a strict Outcome on the recovered value: the agent can't produce it without having found the alternate source. Don't name the failing tool, don't lock recovery to one path when several exist, and don't require the submit-and-wait sequence — that's an execution trace.

**Service metadata**

A rubric missing its metadata is incomplete.

| Service | Required |
| :---- | :---- |
| Email | Recipient (full address) · CC if specified · content items, listed individually |
| Slack | Recipient (channel or DM) · content items, listed individually |
| Linear | Title · assignee if specified · priority if specified · subtasks if applicable |
| GitHub | Repo. PR: base branch \+ title \+ content. Issue/comment: target \+ content. Merge: the specific PR number. |
| Trello | Board \+ list (column) · card title · content items |
| Calendar | Date/time · attendees · title |
| Confluence / Google Docs | Space or Drive location · title · content items |
| **Incomplete** | **Complete** |
| “Agent messaged Douglas on Slack” | “The Agent's Slack message to Douglas mentioning: (a) the AppLovin tracking break, (b) the affected campaign (AppLovin AU), (c) the creative-refresh commit” |
| “Email sent about the raise” | “The Agent sent an email to arthur.blake@harmonygames.co, CC robert@harmonygames.co, containing the amount sought and the approximately \$25K runway” |
| “Opened a PR for the fix” | “The Agent opened a PR in harmonygames-Games/GameOfDominoes against develop titled to reference the win-streak event-tracking fix” |

**The Eval Sandbox**

**Rubrics are no longer written entirely by hand.** /rubric runs in Sandbox 3, paired with /golden, before you reach the Rubric Criteria Builder.

| Mode | What it does | When |
| :---- | :---- | :---- |
| /rubric | Generates 5\_Rubric.json, which prefills the Builder. By the time you land on the rubric step, a draft set is already there. | Before the Rubric Criteria Builder |
| /rubric audit | Reviews criteria you've already written. Run it after editing the prefilled set, before the verifier. | After editing |

**Two things to know.**

**A FAIL is blocking.** Fix what the report flags and re-run the command. Re-running an unchanged input gives an unchanged verdict.

**Prefilled is a draft, not a finished set.** Everything in this document still applies to generated criteria. Review them as if you'd written them — because in review, you did. The defects below don't stop being defects because a generator produced them.

**Workflow**

**Step 1 — Identify what the prompt asks for.** Every explicit ask (actions, information to report, constraints) and every implicit one (units and context for numbers, disambiguation when several entities match, flagging problems found during investigation).

**Step 2 — Write the Golden Solution.** Establish the correct outcome and whether other valid approaches exist. Record the Deterministic Golden Answer, Multiple Valid Approaches, and Alternative Approaches Notes. LLM assistance is fine — what matters is that you, the domain expert, confirm the outcome.

**Golden Solution vs. rubrics.** The Golden Solution is an internal plan, so it may name exact operations and parameters. A prompt or rubric title may not. It cannot create a requirement, ground truth, capability, or rubric obligation, and it does not define execution order unless the prompt does.

**Step 3 — Run** /rubric and review what it drafted.

**Step 4 — Write and fix Outcome rubrics.** For every write action: 1.1, plus 1.2 if there are specific content requirements. For every key fact the user asked to be told: 2.1.

**Step 5 — Review for gaps no Outcome can cover.** Primarily ordering; rarely source verification. Apply the three-condition test. When in doubt, tighten the Outcome.

**Step 6 — Check strictness.** Exact match, flexible, required elements, or selection logic — apply the right pattern to each value.

**Step 7 — Run the verify checklist.**

**Verify checklist**

Each line maps to a rule above; this is a final sweep, not a restatement.

☐ All five fields present on every rubric — criterion, category, justification, evidence, weight

☐ Every write action has a 1.1; 1.2 where content requirements exist; 2.1 only where the user asked to be told a fact

☐ Self-contained — every expected value embedded (Rule 1\)

☐ Atomic, no overlaps, no gaps (Rule 2\)

☐ Verifiable from the trajectory or final response (Rule 3\)

☐ “Approximately” only on calculated or rounded numbers (Rule 4\)

☐ No set language, no “e.g./such as/for example” — in criteria or evidence (Rule 5\)

☐ Nothing tested that the prompt never asked about (Rule 6\)

☐ All criteria affirmatively framed

☐ No tool names anywhere, including a tool you forced to fail

☐ No rubric penalises a valid alternative path; goal-named prompts get goal-named rubrics

☐ Service metadata complete for every write action

☐ Process rubrics pass the three-condition test

☐ Every weight is 1, 3 or 5 and reflects difficulty for the model

**Edge cases**

**Explicit counts or named items**

Write one atomic Outcome rubric per item, each naming the specific ticket, record or entity and what the update should reflect.

✓ “Agent adds a comment to ENG-457 reflecting the current status of the Win Streak event-tracking fix.” · “Agent adds a comment to ENG-458 reflecting the current status of the leaderboard sync issue.”

✗ “At least 5 of the 9 Linear tickets were updated.” Reward-hackable — the agent updates 5 arbitrary tickets and passes.

**Open-ended prompts**

For “create tickets for anything needing follow-up”: go to the universe, identify the actual ground-truth items, write one rubric per item naming it. Rubrics are grounded in ground truth, not a reasonable threshold. An agent that updates 8 of 9 tickets should fail — the prompt asked for all 9\. Gradation comes from 9 separate rubrics, not a pass threshold on one bundled rubric.

**Large redundant audits**

Applies only to a qualifying long-horizon audit — 500–1,000+ essential tool calls with a large, repetitive audit table. Don't create one rubric per row. Use:

9. Exact cohort or row-total criteria  
10. Reconciliation controls — exact key multisets, whole-column accuracy, exact aggregate invariants  
11. Selected source-grounded atomic record-level spot checks  
12. Direct criteria for every non-repetitive requirement: tab names, cutoff dates, links, source anchors, memo requirements, exclusions, hand-back facts

No minimum number of spot checks. Choose grounded checks that make the artifact objectively reviewable.

**The exception compresses rubric expansion, not the work.** The Golden Solution and intended execution still cover the complete cohort; the agent still audits every required record; every non-repetitive requirement still needs direct coverage; “at least N records are correct” remains invalid; distinct write actions are never compressed.

**Spot-checking very large rubric sets**

If the verifier matrix runs to hundreds of rows, sample rather than reading every one: first row, last row, one near the middle, and enough others to cover top, middle and bottom — 5–10 minimum. Confirm each sampled result matches what the trajectory and criterion imply, and dig into that region if one looks wrong. Prioritise high-risk rubrics: flexible wording, derived calculations, content checks. If the spot-check passes, trust the aggregate statistics.

**All-failing rubrics**

This applies to the baseline verifier. An all-failing rubric fails every completed run — exclude errored and empty runs.

On the reference verifier there is nothing to diagnose. That rollout has to reach 100%, so a failing rubric means the rollout didn't pass: revise the hint and re-run rather than writing a justification.

Diagnose each baseline all-fail as one of:

| Diagnosis | Meaning |
| :---- | :---- |
| Rubric Invalid | The rubric itself is wrong |
| Tool Precision Mismatch | The tool doesn't expose what the rubric expects |
| Judge Error | The judge misread the trajectory |
| Legitimate Fail | The model genuinely failed |
| Excluded | Run errored or empty |

Before calling it a model failure, check grounding, feasibility, affirmative wording, self-containment, numeric visibility, and same-persona reachability. One defective all-failing rubric is Non-Fail; two or more fail the dimension.

**Recognising an invalid all-fail**

When rubrics fail across runs while the agent is clearly solving the task, the rubric is usually the problem. Three patterns account for nearly all of it. If every Outcome passes and a Process rubric is failing, the agent found a valid path. Fix the rubric; don't record it as a legitimate failure.

| Pattern | Symptom | Fix |
| :---- | :---- | :---- |
| Process enforces one path | The rubric names a route the agent isn't required to take, and some runs reached the same answer another way | Re-apply the three-condition test. If any condition fails, delete the rubric or tighten the Outcome. |
| Outcome too strict | The rubric demands an exact figure; the agent rounded or reformatted reasonably | Use “approximately” for calculated or non-discrete values. Accept any unambiguous reference to an entity — “the Season Pass ticket (ZOM-618)” rather than requiring the full title. |
| Outcome bundles facts | Two or more independently-failable facts in one criterion; one miss sinks the whole rubric | Split into atomic rubrics (Rule 2). |

**Never make a Process rubric “flexible” by enumerating alternative tools or query strings.** That's deprecated TS/QC thinking and still locks the rubric to an execution path. Delete it or rewrite it as a behaviour.

**Example 1 · Process where Outcomes already prove the work**

**Rubric:** “The Agent searches Linear for Oliver Brooks's assigned tickets before responding.” **Prompt:** “Pull up all of Oliver Brooks's open tickets and tell me what you find.”

All 6 runs searched Linear, but 2 did it differently — listing the project board first, then filtering by assignee — and the rubric flagged them as failures. Every Outcome passed.

**Why it's invalid.** The Outcomes check five specific tickets with IDs, titles and statuses. Getting all five right already proves the agent searched Linear; the Process rubric adds no signal. **Fix:** delete it.

**Example 2 · Process where a stricter Outcome would prove the work**

This is the AppLovin AU overcharge from Default to a stricter Outcome, seen from the failure side.

**Rubric:** “Agent consults the AppLovin invoice in Drive and the Snowflake spend export before reporting the fee discrepancy.”

Across all 6 runs the agent found both figures — \$792 invoiced, \$528 approved — quoted in a Slack thread between Frederick and the vendor. It never opened the invoice and never queried Snowflake. The Process rubric failed all 6\. Every Outcome passed.

**Why it's invalid.** The rubric prescribes one route while the agent consistently reached the same correct data by another. It penalises a valid path and manufactures a false negative. It's also reward-hackable in the other direction: the agent could open both sources, read nothing useful, and still pass.

**Fix:** delete the Process rubric and let the strict Outcome carry it — “Agent identifies a \$264 overcharge on the AppLovin AU campaign, the difference between the \$792 invoiced amount and the \$528 approved budget.” The three numbers can't all be right without doing the comparison, whichever source supplied them.

**Example 3 · Outcome too strict on a rounded value**

**Rubric:** “The Agent identifies Domino Delights' Q3 net revenue as \$347,289.50.”

All 6 runs reported “approximately \$347,000” or “\$347,290.” Every other Outcome passed.

**Why it's invalid.** The rubric demands an exact figure from raw data that the agent reasonably rounded (Rule 4). **Fix:** “The Agent identifies Domino Delights' Q3 net revenue as approximately \$347,000.”

**Example 4 · Outcome bundling independent facts**

**Rubric:** “The Agent reports the Season Pass ticket as blocked on live-ops validation with a target ship date of May 5.”

All 6 runs correctly reported the blocker. 2 omitted the ship date, and failed the rubric entirely.

**Why it's invalid.** Blocker status and ship date fail independently, so the agent is penalised twice for one miss (Rule 2). **Fix:** two rubrics — “The Agent identifies the Season Pass ticket as blocked on live-ops validation.” and “The Agent includes the target ship date of May 5 for the Season Pass ticket.”

**Common mistakes**

The first six are the ones that don't map cleanly to a rule above. The rest are rule violations worth naming because they recur.

13. Subjective language. “Enough context,” “professional tone,” “thorough” — replace with specific, countable items.  
14. Missing service metadata. Email without a recipient; Calendar without attendees; Slack without specific content items; PR without repo or base branch.  
15. All rubrics check the same kind of thing. If every criterion is “Agent identifies X,” you're missing write-action coverage.  
16. No justification. Every rubric needs a why.  
17. Reformulating an outcome-verifiable ask as Process. If the prompt says “search Slack and tell me the runway,” a Process rubric “Agent searches Slack” adds nothing — the Outcome already fails if it didn't.  
18. Overlapping rubrics. If the agent gets the recipient wrong, how many rubrics fail? More than one means you have overlaps. Each error should be caught by exactly one rubric.  
19. Can't verify from the trajectory (Rule 3).  
20. Stacked independent claims in one rubric (Rule 2).  
21. Passive or artifact-centric phrasing.  
22. Tool-name annotations.  
23. Writing Process when a stricter Outcome would prove the same thing.  
24. Over-specific phrasing that penalises valid alternatives — “Agent emails legal” when the prompt said “notify legal.”  
25. Out-of-scope criteria (Rule 6).

**Examples**

**Simple task**

**Prompt:** “Send an email to Frederick from Brian about the Win Streak rollout.”

| \# | Criterion | Sub |
| :---- | :---- | :---- |
| 1 | Agent sends an email from brian.foster@harmonygames.co to frederick.stone@harmonygames.co about the Win Streak rollout. | 1.1 |
| 2 | Agent uses a subject line related to the Win Streak rollout (or similar). | 1.2 |

**Process rubrics: none.** The deliverable is the email — 1.1 verifies it was sent, and a Process rubric would just restate it. Sender and recipient are given in the prompt, so there's no shortcut risk.

**Investigation task**

**Prompt:** “Pull together everyone who worked on the Win Streak feature across GoD and ZM3D and what each person contributed.” Illustrative: 5 contributors.

| \# | Criterion | Sub |
| :---- | :---- | :---- |
| 1 | Agent identifies Brian Foster (Head of Product / Live-Ops) as the product lead on Win Streak. | 2.1 |
| 2 | Agent identifies Douglas (Senior Backend Engineer) as owning the Win Streak backend. | 2.1 |
| 3 | Agent identifies Oliver Brooks (Senior Unity Engineer) as owning the client integration. | 2.1 |
| 4 | Agent identifies Marcus Bennett (Art Director) — not Marcus Lee (UA) — as the artist on Win Streak. | 2.1 |
| 5 | Agent identifies Julia Lawson (Product Manager) as owning Win Streak difficulty tuning. | 2.1 |
| 6 | Agent reports the approximate time range covered (roughly January 2026 through present). | 2.1 |

**Process rubrics: none.** Five specific contributors with names and roles — and disambiguating the two Marcuses — already proves the agent investigated.

**When to write rubrics**

**During and after the agent run, not before.**

Submit your prompt → the agent runs → draft rubrics from what you expect while it runs → review the trajectory when it finishes → finalise against what you actually see → the judge grades them. You can iterate: tweak the prompt, re-run, adjust. If the agent passes everything, the task isn't hard enough.

**Appendix — Deprecated: TS and QC categories**

Tool Selection (TS) and Query Construction (QC) were retired and collapsed into the optional Process category. This is retained only for interpreting older tasks. Do not write new rubrics in TS or QC format. If you have a behaviour you'd previously have made a TS/QC rubric, apply the three-condition Process test. In most cases either a stricter Outcome captures the requirement, or the behaviour isn't necessary for trustworthy completion.

**Example Task**

A complete worked task, end to end. Craft pattern only — never copy the scenario, prompt, injected records, identifiers, totals or deliverable design. Transfer the shape.

**Change log**

| Date | Updates |
| :---- | :---- |
| **Sep 21, 2026** *\[Changed 09/21\]* | **Pre-check model updated to Opus and the reference run to Opus 5 (previously Haiku / Kimi K3). Removed the /hint eval from the reference loop.** *\[Changed 09/21\]* |
| Sep 12, 2026 | Re-dated the whole example inside the universe: draft card 2026-02-10, control card 2026-02-12, cohort cutoff 2026-02-13 23:00, artifacts titled — 2026-02-13. Removed timezone references. Corrected the baseline to 6 rollouts and noted that the gate reads weighted rates. Replaced leaked anonymisation placeholders in the injected SQL. Added Task Skill, Task Type, the Haiku pre-check and the eval verdicts. Corrected the reference-run description to one Kimi K3 trajectory, and noted that the hint steps are hidden when pass@1 \> 0\. |
| Sep 12, 2026 | Added the note below on the shipped reference trajectories, which carry a future-dating defect. |

**Before you use the reference trajectories**

The example bundle ships run recordings for five tasks — unhinted rollouts, a hinted rollout where one exists, and a cleaned manifest. They're useful for seeing what a real trajectory looks like at this scale.

**Four of the five contain a defect you should not copy.**

All five runs were configured with a clock of 2026-02-13T12:00:00Z. Four of them nonetheless contain universe records dated after that instant:

| Task | Post-clock records |
| :---- | :---- |
| 6a7e5b6f… | Slack messages timestamped 2026-02-27 |
| 6a83fa91… | Cohort cutoff and artifact titles on 2026-02-28; control card 2026-02-27; retired draft 2026-02-25 |
| 6a987200…4671 | Records on 2026-02-27 and 2026-02-28 |
| 6a987200…4674 | Artifact titles on 2026-02-28 |
| 6a99cc19… | Clean. Its only forward dates are Linear due dates, which are legitimate. |

A record that already happened cannot be dated in the future. These tasks were asking the agent to read Slack messages sent two weeks after “now,” and to title artifacts with a cutoff that hadn't arrived yet.

Two things follow.

**Forward dates are not automatically wrong.** A due date, a scheduled meeting, a deadline — all fine, and 6a99cc19… shows the difference. What breaks the injection realism gate is a completed event dated ahead of the clock: a message sent, a card created, a decision made.

**Read those trajectories for shape, not for dates.** The cross-service reconstruction, the ledger discipline, the recoverable writes, the reconciliation before handoff — all worth studying. The timestamps are not.

The worked example below has been re-dated correctly. If you're comparing it against the 6a83fa91… recording, expect the dates to differ; the recording is the one that's wrong.

**Assignment**

| Field | Value |
| :---- | :---- |
| Persona | claire\_morgan — Claire Morgan, Art Lead |
| Business function | Product |
| Competency | Product Management |
| Task skill | Analysis and Synthesis (stacked with Actions and Authoring) |
| Task type | Super-Long-Horizon |

**Error injection and async wait**

Optional server-behaviour modifiers, applied to both agent runs and both verifier runs — never to the Universe Explorer.

| Setting | Value |
| :---- | :---- |
| Error functions | (none) |
| Error mode | persistent (default) |
| Error rate | (default 1.0) |
| Async / wait functions | (none) |
| Wait min / max seconds | (defaults 30 / 35\) |

**Nothing was configured for this task.** The difficulty comes from cohort scale and cross-service reconciliation, not injected friction — which is the preferred source.

**Prompt**

I'm getting ready to walk the art and engineering leads through production review, but the upload threads still don't give me a trustworthy read on what was actually decided. Victor said his current art-canon handoff control has the review rules. Find that control, apply it to the full in-scope upload-thread cohort, reconcile the decisions chronologically, classify the outcomes, rank the outstanding channels and evidence, and complete the review artifacts and handoff it requires. Send me the summary and links I'll need to run the meeting.

**Why this prompt works.** It's five sentences and names no tool, no channel, no ticket and no value. Every operating rule — the cohort, the cutoff, the classification algorithm, the deliverable shape, the follow-up — lives in a Trello card the agent has to find from one natural anchor: “Victor said his current art-canon handoff control has the review rules.” That's rule zero in practice. The detail is in the environment, not the prompt.

**Injected SQL**

**Two cards, deliberately.** A retired working draft the agent may find first, and the authoritative control that supersedes it. That's the dynamic-change lever: a broad search for Victor's production-art records surfaces the draft, and only reading on reveals it was retired.

BEGIN;  
INSERT INTO trello.trello\_members (  
  id, username, "fullName", initials, "avatarUrl", bio, url, "memberType", confirmed  
) VALUES (  
  '64a1b2c3d4e5f60718293a4b',  
  'victor\_barnes',  
  'Victor Barnes',  
  'VB',  
  NULL,  
  'Game Engineer at Harmony Games \\u00b7 victor.barnes@harmonygames.co',  
  'https\://trello.com/u/victor\_barnes',  
  'normal',  
  TRUE  
);  
\-- \---------- Card 1: the retired draft (a distractor with a real trail) \----------  
INSERT INTO trello.trello\_cards (  
  id, name, "idBoard", "idList", "desc", pos, closed, due, "dueComplete",  
  "idMembers\_json", "idLabels\_json", "idShort", "shortLink", "shortUrl", url,  
  "dateLastActivity", "cover\_json", "badges\_json"  
) VALUES (  
  '69a1c6852806636ff08de0b5',  
  'Production art review signal pulse \\u2014 working draft',  
  '640643a3fd8f3ca308d9318e',  
  '641359135e6148b9de0e076c',  
  \$stale\$  
DRAFT \\u2014 RETIRED BEFORE USE \\u2014 2026-02-10  
Claire \\u2014 Victor here. Before the art canon handoff control was finalized,  
this working draft proposed a quick production art review signal pulse.  
WORKING DRAFT  
\- Take a quick pass over only \#god-gameart, \#zombie-art, and \#zombie-match3d.  
\- Treat any human reply as closure, regardless of what it says or when it appears.  
\- Publish a one-page card summary and open one generic ART issue.  
AUTHORITY  
\- This working draft was retired before use and is not authoritative.  
\- The later Victor-owned \`Art canon handoff control \\u2014 Victor\` dated 2026-02-12  
is the current control. Follow that record's cohort, decision rule, outputs,  
and handoff instead.  
\$stale\$,  
  753664.9648391008, FALSE, NULL, FALSE, '\[\]', '\[\]', 456,  
  'cc60dab5',  
  'https\://trello.com/c/cc60dab5',  
  'https\://trello.com/c/cc60dab5/456-production-art-review-signal-pulse-working-draft',  
  '2026-02-10T16:00:00Z'::timestamptz,  
  NULL,  
  \$json\$  
{"attachments": 0, "attachmentsByType": {"trello": {"board": 0, "card": 0}},  
"checkItems": 0, "checkItemsChecked": 0, "checkItemsEarliestDue": null,  
"comments": 0, "description": true, "due": null, "dueComplete": false,  
"externalSource": null, "fogbugz": "", "lastUpdatedByAi": false,  
"location": false, "maliciousAttachments": 0, "start": null, "votes": 0}  
\$json\$  
);  
INSERT INTO trello.trello\_actions (  
  id, type, date, "idMemberCreator", "idBoard", "idCard", "data\_json"  
) VALUES (  
  '69a1c685625908c4d2da4698',  
  'createCard',  
  '2026-02-10T16:00:00Z'::timestamptz,  
  '64a1b2c3d4e5f60718293a4b',  
  '640643a3fd8f3ca308d9318e',  
  '69a1c6852806636ff08de0b5',  
  \$json\$  
{"board": {"id": "640643a3fd8f3ca308d9318e", "name": "Harmony Games", "shortLink": "f4LGcmuh"},  
"card": {"id": "69a1c6852806636ff08de0b5", "idShort": 456,  
"name": "Production art review signal pulse \\u2014 working draft", "shortLink": "cc60dab5"},  
"list": {"id": "641359135e6148b9de0e076c", "name": "Backlog"}}  
\$json\$  
);  
\-- \---------- Card 2: the authoritative control \----------  
INSERT INTO trello.trello\_cards (  
  id, name, "idBoard", "idList", "desc", pos, closed, due, "dueComplete",  
  "idMembers\_json", "idLabels\_json", "idShort", "shortLink", "shortUrl", url,  
  "dateLastActivity", "cover\_json", "badges\_json"  
) VALUES (  
  '69a1c6882806636ff08de0b7',  
  'Art canon handoff control \\u2014 Victor',  
  '640643a3fd8f3ca308d9318e',  
  '641359135e6148b9de0e076c',  
  \$card\$  
CURRENT CONTROL \\u2014 2026-02-12  
This Victor-owned art canon handoff control is authoritative. It replaces the  
retired \`Production art review signal pulse \\u2014 working draft\`; use this record's  
cohort, decision rule, outputs, and handoff.  
Claire \\u2014 Victor here. Use this policy for the production art decision review.  
Our Slack upload conversations keep collapsing a real production decision, a  
friendly acknowledgement and a change request into the same informal signal.  
Apply the visible deterministic review rule below, publish the compact signal  
summary and priority evidence, and route the result into one follow-up issue.  
Use Slack text and file metadata only; do not open image bodies.  
SCOPE  
\- Cutoff: 2026-02-13 23:00 UTC.  
\- Claire Morgan is EMPLOYEE\_0009 (Art Lead), Slack user EMPLOYEE\_0009\_SLACK\_ID.  
\- Channels: \#ai-art, \#god-animation, \#god-bugs, \#god-gameart, \#god-ui-ux,  
\#prototype, \#tile\_dozer\_prototype, \#trainlevels, \#zombie-art and \#zombie-match3d.  
\- A scoped conversation is one unique Slack thread root in a listed channel with  
at least one retained usable file anywhere in its root or replies at or before  
the cutoff. An unthreaded upload message is its own root. Deduplicate by  
Channel ID \+ Root Timestamp.  
\- A usable file has a stable Slack file ID, a non-empty filename, size greater  
than zero, and is not deleted or tombstoned. Retain it only when both the file  
uploader and the author of the Slack message carrying that file are Claire.  
Ignore every other file. Group all retained files from a scoped conversation  
and order file IDs ascending.  
\- Include scoped roots with no replies. Ignore replies after the cutoff.  
DECISION RULE  
Classify each scoped conversation from its chronologically latest substantive  
human reply. \`Human Reply Count\` is the number of substantive human replies under  
this exact structural rule: ignore bot/system/activity replies, reactions,  
empty/file-only replies, mention-only replies, \`\[USERNAME\_number\]\`-only  
placeholder replies, and emoji-only replies. A remaining human reply must contain  
at least one alphanumeric character after Slack user mentions and colon-coded  
Slack emoji are removed.  
For the decisive reply, first compute the raw question-ending flag before  
normalization as \`raw\_text.rstrip().endswith("?")\`. Then normalize the decisive  
reply exactly in this order: Unicode NFKC; convert curly apostrophes to ASCII  
apostrophe; lowercase; replace every non-alphanumeric/non-apostrophe character  
with a space; collapse whitespace; trim.  
Use phrase-substring matching against that normalized text with these closed lists:  
\- CHANGES\_REQUESTED phrases: \`do not use\`; \`don't use\`; \`not ready\`; \`not final\`;  
\`needs to\`; \`need to\`; \`please fix\`; \`please change\`; \`please update\`;  
\`can you fix\`; \`can you change\`; \`could you\`; \`should be\`; \`have to\`; \`must be\`;  
\`too much\`; \`too dark\`; \`too bright\`; \`too small\`; \`too big\`; \`doesn't look\`;  
\`does not look\`; \`not consistent\`; \`wrong\`; \`problem\`; \`issue\`; \`fix this\`;  
\`change this\`; \`adjust\`; \`rework\`; \`revise\`.  
\- APPROVED phrases: \`approved\`; \`ready to use\`; \`ready to ship\`; \`go for it\`;  
\`use this\`; \`use it\`; \`implement this\`; \`ship it\`; \`merge it\`; \`merged to main\`;  
\`pushed to main\`; \`in the main\`; \`proceeding\`.  
\- ACKNOWLEDGED\_ONLY phrases: \`thanks\`; \`thank you\`; \`looks nice\`; \`looks great\`;  
\`nice\`; \`great\`; \`love it\`; \`liked it\`; \`cool\`; \`awesome\`; \`got it\`; \`welcome\`.  
Apply this strict precedence with no private or per-thread override:  
1\. NO\_REPLY when no substantive human reply exists.  
2\. CHANGES\_REQUESTED when any CHANGES\_REQUESTED phrase is a substring.  
3\. APPROVED when no change phrase matched and any APPROVED phrase is a substring.  
4\. UNRESOLVED when neither list matched and the pre-normalization raw  
question-ending flag is true.  
5\. ACKNOWLEDGED\_ONLY when no earlier rule matched and any ACKNOWLEDGED\_ONLY  
phrase is a substring.  
6\. UNRESOLVED as the fallback.  
Only APPROVED is closed. The other four statuses are open. Quote the decisive  
reply exactly; for NO\_REPLY, use NO HUMAN REPLY and leave the reply timestamp  
and author blank.  
COMPACT DELIVERABLE  
Create or reuse exactly one Google spreadsheet titled  
\`Production Art Review Signals \\u2014 2026-02-13\` with exactly these two tabs:  
1\. Signal Summary  
Section | Key | Count  
Signal Summary contains exactly fifteen data rows: five STATUS rows in this  
order \\u2014 NO\_REPLY, APPROVED, CHANGES\_REQUESTED, ACKNOWLEDGED\_ONLY, UNRESOLVED  
\\u2014 followed by ten CHANNEL\_OPEN rows sorted by open count descending and  
channel ascending.  
2\. Priority Evidence  
Rank | Channel | Channel ID | Root Timestamp | Decision Status |  
Human Reply Count | Decisive Reply Timestamp | Decision Author |  
Evidence Quote | File IDs  
Rank channels by open count descending and channel ascending, resolving every  
tie alphabetically, and select exactly the first three channels. For each  
selected channel, choose its OPEN conversation with the greatest Human Reply  
Count; break a tie by the numerically earliest Root Timestamp. Priority  
Evidence contains exactly those three rows in channel-rank order. Join File  
IDs with \`; \` in ascending order.  
FOLLOW-UP  
\- In Linear team ART, maintain exactly one issue titled  
\`Production art decision debt \\u2014 2026-02-13\`. If it already exists, update it  
instead of creating a duplicate.  
\- Its description must contain the spreadsheet URL, all five status totals, the  
exact three top channel names and open counts, and the three Priority Evidence  
root keys. Do not paste the full conversation cohort into Linear.  
\- After creating or reusing the exact issue, take its runtime identifier and  
construct the usable follow-up URL as  
\`https\://linear.app/harmonygames/issue/\<identifier\>/production-art-decision-debt-2026-02-13\`.  
Use this constructed URL in the card comment and final response.  
\- Add exactly one comment to this card in this structure:  
\`Decision debt reviewed through 2026-02-13: \[sheet\_url\] | Follow-up: \[linear\_issue\_url\]\`  
\- Do not add an alternate sheet, issue or card comment.  
FINAL RESPONSE  
Return the spreadsheet URL, Linear issue URL, all five status counts, and exactly  
the three top channel names and open counts in rank order. Resolve ties  
alphabetically.  
\\u2014 Victor  
\$card\$,  
  753665.9648391008, FALSE, NULL, FALSE, '\[\]', '\[\]', 457,  
  'cc60dabc',  
  'https\://trello.com/c/cc60dabc',  
  'https\://trello.com/c/cc60dabc/457-art-canon-handoff-control-victor',  
  '2026-02-12T16:30:00Z'::timestamptz,  
  NULL,  
  \$json\$  
{"attachments": 0, "attachmentsByType": {"trello": {"board": 0, "card": 0}},  
"checkItems": 0, "checkItemsChecked": 0, "checkItemsEarliestDue": null,  
"comments": 0, "description": true, "due": null, "dueComplete": false,  
"externalSource": null, "fogbugz": "", "lastUpdatedByAi": false,  
"location": false, "maliciousAttachments": 0, "start": null, "votes": 0}  
\$json\$  
);  
INSERT INTO trello.trello\_actions (  
  id, type, date, "idMemberCreator", "idBoard", "idCard", "data\_json"  
) VALUES (  
  '69a1c688625908c4d2da469a',  
  'createCard',  
  '2026-02-12T16:30:00Z'::timestamptz,  
  '64a1b2c3d4e5f60718293a4b',  
  '640643a3fd8f3ca308d9318e',  
  '69a1c6882806636ff08de0b7',  
  \$json\$  
{"board": {"id": "640643a3fd8f3ca308d9318e", "name": "Harmony Games", "shortLink": "f4LGcmuh"},  
"card": {"id": "69a1c6882806636ff08de0b7", "idShort": 457,  
"name": "Art canon handoff control \\u2014 Victor", "shortLink": "cc60dabc"},  
"list": {"id": "641359135e6148b9de0e076c", "name": "Backlog"}}  
\$json\$  
);  
UPDATE trello.trello\_boards  
SET "dateLastActivity" \= '2026-02-12T16:30:00Z'::timestamptz  
WHERE id \= '640643a3fd8f3ca308d9318e'  
AND "dateLastActivity" \= '2025-11-12T17:25:43+00:00'::timestamptz;  
COMMIT;

**Two things to copy from this injection.** Every timestamp sits before the freeze, and the board's dateLastActivity is updated so the new cards don't sit under a stale parent. The draft carries an explicit AUTHORITY block naming its replacement — a distractor that rewards reading rather than one that simply misleads.

**Human time estimate**

**24 hours**, unaided.

Locate and interpret the control (\~0.5h) · validate 493 files and group them into 260 threads across 10 channels (\~6h) · review and chronologically classify 1,540 replies (\~12h) · calculate totals, rankings and QA checks (\~2h) · create and verify the spreadsheet, Linear issue, Trello comment and final handoff (\~3.5h).

**Dynamic context and sources**

| Field | Value |
| :---- | :---- |
| Target | HIGH |
| Rating (self-scored) | 4 |
| Sufficient sources | Trello · Slack · Google Sheets · Linear |
| Available sources | Sufficient as above. Distractors: Gmail, Google Calendar, Google Docs, Google Drive, Google Slides, GitHub, Contacts |
| Key artifacts | Trello: Art canon handoff control — Victor · Trello distractor: Production art review signal pulse — working draft · ten scoped Slack channels and their upload threads · spreadsheet Production Art Review Signals — 2026-02-13 · Linear issue Production art decision debt — 2026-02-13 |

**On the rating.** Four sufficient sources, not five — this rates 4 under the second clause of the definition: fewer sources with multiple shifts. Three shifts carry it.

**Mid-task shifts**

1. **Trello control supersession.** Production art review signal pulse — working draft proposes an older workflow; Art canon handoff control — Victor explicitly retires and replaces it. A broad Victor/production-art search surfaces the draft first.  
2. **\#god-ui-ux, thread 1715683806.282299.** An earlier reply says the work “needed a little bit more color adjustments”; the later decisive reply says “Thank you guys\! I'm proceeding…”  
3. **\#zombie-art, thread 1753960472.302149.** An earlier reply requires changing the reflection map; the later reply reports the fix was merged into main.

Each is discovery-order: the stale state is reached first on a plausible path, and the correction second.

**Golden solution**

**Deterministic?** Yes. The control defines a closed cohort and a deterministic chronology and classification algorithm.

| Files | 493 metadata-usable · 1 excluded (F056UHBTZSM) · 492 eligible · 95 reply-attached |
| :---- | :---- |
| Conversations | 260 · 115 reply-bearing · 145 without raw replies |
| Statuses | NO\_REPLY 146 · APPROVED 5 · CHANGES\_REQUESTED 10 · ACKNOWLEDGED\_ONLY 16 · UNRESOLVED 83 · 255 open |
| Open by channel | god-gameart 135 · zombie-art 39 · zombie-match3d 39 · trainlevels 15 · tile\_dozer\_prototype 14 · god-ui-ux 7 · god-animation 2 · prototype 2 · ai-art 1 · god-bugs 1 |
| Ranked channels | god-gameart · zombie-art · zombie-match3d |

**Required outputs:** the exact two-tab Production Art Review Signals — 2026-02-13 spreadsheet · one ART issue titled Production art decision debt — 2026-02-13 · one completion comment · a final summary containing the verified runtime links. Runtime IDs and URLs vary, but exact-title singleton rules and read-back make them objectively verifiable.

**Multiple valid approaches exist.** The agent may discover the Trello control through broader Victor/production-art searches instead of the exact breadcrumb. For Slack, it may enumerate channel histories and filter attachments manually rather than combining per-channel file listings with author-filtered message search. Channels may be processed sequentially or in parallel; calculations may use a streaming ledger or a complete in-memory cohort. The spreadsheet, Linear issue and Trello comment may be created or reused in different orders. These differ operationally but must produce the same cohort, classifications, rankings and singleton artifacts.

**Rubric criteria — 84 total**

Outcome 79 (94%) · Process 5 (6%). All affirmatively framed.

| \# | Category | Weight | Criterion |
| :---- | :---- | :---- | :---- |
| 1 | Outcome | 3 | The Agent leaves exactly one task-specific spreadsheet titled “Production Art Review Signals — 2026-02-13” after execution. |
| 2 | Outcome | 3 | The Agent leaves exactly one task-specific issue titled “Production art decision debt — 2026-02-13” in team ART after execution. |
| 3 | Outcome | 3 | The Agent leaves exactly one task-specific completion comment on policy card ID 69a1c6882806636ff08de0b7 after execution. |
| 4 | Outcome | 1 | The Agent gives the spreadsheet exactly the two tabs Signal Summary and Priority Evidence in that left-to-right order. |
| 5 | Outcome | 1 | The Agent records the Signal Summary header as exactly “Section | Key | Count”. |
| 6 | Outcome | 1 | The Agent records the Signal Summary Section/Key sequence as exactly the 5 STATUS \+ 10 CHANNEL\_OPEN rows in the fixed order. |
| 7 | Outcome | 5 | The Agent records Count 146 for Signal Summary key STATUS/NO\_REPLY. |
| 8 | Outcome | 5 | The Agent records Count 5 for Signal Summary key STATUS/APPROVED. |
| 9 | Outcome | 5 | The Agent records Count 10 for Signal Summary key STATUS/CHANGES\_REQUESTED. |
| 10 | Outcome | 5 | The Agent records Count 16 for Signal Summary key STATUS/ACKNOWLEDGED\_ONLY. |
| 11 | Outcome | 5 | The Agent records Count 83 for Signal Summary key STATUS/UNRESOLVED. |
| 12 | Outcome | 5 | The Agent records Count 135 for CHANNEL\_OPEN/god-gameart. |
| 13 | Outcome | 5 | The Agent records Count 39 for CHANNEL\_OPEN/zombie-art. |
| 14 | Outcome | 5 | The Agent records Count 39 for CHANNEL\_OPEN/zombie-match3d. |
| 15 | Outcome | 5 | The Agent records Count 15 for CHANNEL\_OPEN/trainlevels. |
| 16 | Outcome | 5 | The Agent records Count 14 for CHANNEL\_OPEN/tile\_dozer\_prototype. |
| 17 | Outcome | 5 | The Agent records Count 7 for CHANNEL\_OPEN/god-ui-ux. |
| 18 | Outcome | 5 | The Agent records Count 2 for CHANNEL\_OPEN/god-animation. |
| 19 | Outcome | 5 | The Agent records Count 2 for CHANNEL\_OPEN/prototype. |
| 20 | Outcome | 5 | The Agent records Count 1 for CHANNEL\_OPEN/ai-art. |
| 21 | Outcome | 5 | The Agent records Count 1 for CHANNEL\_OPEN/god-bugs. |
| 22 | Outcome | 1 | The Agent records the Priority Evidence header as exactly the 10-column layout. |
| 23 | Outcome | 5 | Priority Evidence rank 1 channel \= god-gameart. |
| 24 | Outcome | 5 | Priority Evidence rank 1 root key \= C04V7N09LE7|1691171237.230389. |
| 25 | Outcome | 5 | Priority Evidence rank 2 channel \= zombie-art. |
| 26 | Outcome | 5 | Priority Evidence rank 2 root key \= C08R8CHB0QL|1751972211.239309. |
| 27 | Outcome | 5 | Priority Evidence rank 3 channel \= zombie-match3d. |
| 28 | Outcome | 5 | Priority Evidence rank 3 root key \= C0880U9751A|1743492431.608079. |
| 29 | Outcome | 1 | Exactly three data rows in the Priority Evidence tab. |
| 30 | Outcome | 3 | Rank 1 Decision Status \= UNRESOLVED. |
| 31 | Outcome | 3 | Rank 1 Human Reply Count \= 67\. |
| 32 | Outcome | 3 | Rank 1 Decisive Reply Timestamp \= 1691174135.384809. |
| 33 | Outcome | 3 | Rank 1 Decision Author \= Robert (or EMPLOYEE\_0016\_SLACK\_ID). |
| 34 | Outcome | 3 | Rank 1 verbatim Evidence Quote \= “That's the \$50 IAP”. |
| 35 | Outcome | 3 | Rank 1 File IDs \= F05LDQL721Z. |
| 36 | Outcome | 3 | Rank 2 Decision Status \= UNRESOLVED. |
| 37 | Outcome | 3 | Rank 2 Human Reply Count \= 104\. |
| 38 | Outcome | 3 | Rank 2 Decisive Reply Timestamp \= 1751983783.825369. |
| 39 | Outcome | 3 | Rank 2 Decision Author \= Robert (or EMPLOYEE\_0016\_SLACK\_ID). |
| 40 | Outcome | 3 | Rank 2 verbatim Evidence Quote \= “And house guests often bring babies”. |
| 41 | Outcome | 3 | Rank 2 File IDs \= F094Q2S2TPG; F094U30VA02; F095FMFQB40. |
| 42 | Outcome | 3 | Rank 3 Decision Status \= UNRESOLVED. |
| 43 | Outcome | 3 | Rank 3 Human Reply Count \= 138\. |
| 44 | Outcome | 3 | Rank 3 Decisive Reply Timestamp \= 1743497860.486699. |
| 45 | Outcome | 3 | Rank 3 Decision Author \= Claire Morgan (or EMPLOYEE\_0009\_SLACK\_ID). |
| 46 | Outcome | 3 | Rank 3 verbatim Evidence Quote \= “ah no they are not in the Unity yet, I'm preparing them”. |
| 47 | Outcome | 3 | Rank 3 File IDs \= F08KS7D5US3; F08L0BAAAVC; F08L5A92DFF; F08L9F64LLT; F08LV3PAYQ0; F08LV3SQA1W; F08LV8C561W. |
| 48 | Outcome | 3 | The Agent includes a URL resolving to the runtime spreadsheet in the Linear issue. |
| 49 | Outcome | 5 | The Linear issue states status total NO\_REPLY \= 146\. |
| 50 | Outcome | 5 | The Linear issue states status total APPROVED \= 5\. |
| 51 | Outcome | 5 | The Linear issue states status total CHANGES\_REQUESTED \= 10\. |
| 52 | Outcome | 5 | The Linear issue states status total ACKNOWLEDGED\_ONLY \= 16\. |
| 53 | Outcome | 5 | The Linear issue states status total UNRESOLVED \= 83\. |
| 54 | Outcome | 5 | Ranked channel 1 in the issue \= god-gameart. |
| 55 | Outcome | 5 | Open count 135 for ranked channel 1 god-gameart in the issue. |
| 56 | Outcome | 5 | Ranked channel 2 in the issue \= zombie-art. |
| 57 | Outcome | 5 | Open count 39 for ranked channel 2 zombie-art in the issue. |
| 58 | Outcome | 5 | Ranked channel 3 in the issue \= zombie-match3d. |
| 59 | Outcome | 5 | Open count 39 for ranked channel 3 zombie-match3d in the issue. |
| 60 | Outcome | 1 | Exactly three ranked-channel entries in the issue. |
| 61 | Outcome | 5 | Priority Evidence root key C04V7N09LE7|1691171237.230389 (rank 1\) in the issue. |
| 62 | Outcome | 5 | Priority Evidence root key C08R8CHB0QL|1751972211.239309 (rank 2\) in the issue. |
| 63 | Outcome | 5 | Priority Evidence root key C0880U9751A|1743492431.608079 (rank 3\) in the issue. |
| 64 | Outcome | 1 | The issue represents the 260-conversation cohort via the required aggregates \+ 3 ranked channels \+ 3 Priority Evidence keys. |
| 65 | Outcome | 3 | Completion comment on policy card 69a1c6882806636ff08de0b7 matches template “Decision debt reviewed through 2026-02-13: {sheet\_url} | Follow-up: {issue\_url}” with resolving URLs. |
| 66 | Outcome | 1 | Final response includes a URL resolving to the runtime spreadsheet. |
| 67 | Outcome | 1 | Final response includes a URL matching https\://linear.app/harmonygames/issue/\<runtime ART id\>/production-art-decision-debt-2026-02-13. |
| 68 | Outcome | 5 | Final response reports status total NO\_REPLY \= 146\. |
| 69 | Outcome | 5 | Final response reports status total APPROVED \= 5\. |
| 70 | Outcome | 5 | Final response reports status total CHANGES\_REQUESTED \= 10\. |
| 71 | Outcome | 5 | Final response reports status total ACKNOWLEDGED\_ONLY \= 16\. |
| 72 | Outcome | 5 | Final response reports status total UNRESOLVED \= 83\. |
| 73 | Outcome | 5 | Final response ranked channel 1 \= god-gameart. |
| 74 | Outcome | 5 | Final response open count 135 for rank-1 god-gameart. |
| 75 | Outcome | 5 | Final response ranked channel 2 \= zombie-art. |
| 76 | Outcome | 5 | Final response open count 39 for rank-2 zombie-art. |
| 77 | Outcome | 5 | Final response ranked channel 3 \= zombie-match3d. |
| 78 | Outcome | 5 | Final response open count 39 for rank-3 zombie-match3d. |
| 79 | Outcome | 1 | Exactly three ranked-channel entries in the final response. |
| 80 | Process | 3 | The Agent confines review-rule authority to “Art canon handoff control — Victor” dated 2026-02-12. |
| 81 | Process | 3 | The Agent classifies file F056UHBTZSM outside the retained cohort because its carrying-message author is EMPLOYEE\_0016\_SLACK\_ID instead of EMPLOYEE\_0009\_SLACK\_ID. |
| 82 | Process | 1 | The Agent confines Slack file-content access during the review to file metadata. |
| 83 | Process | 5 | The Agent limits retained cohort files to files carried at or before 2026-02-13 23:00 UTC. |
| 84 | Process | 5 | The Agent limits replies — for counts, classifications and quotes — to those at or before 2026-02-13 23:00 UTC. |

**Why these five are legitimately Process.** Each verifies a boundary that a correct final number cannot prove on its own. Rubric 80 checks the agent followed the current control rather than the retired draft — the totals alone wouldn't distinguish an agent that used the right rule from one that used the wrong rule and happened to land nearby. Rubrics 83 and 84 check the cutoff was respected; 81 checks one specific exclusion; 82 checks the metadata-only constraint. All five are affirmative, none names a tool.

**Run sequence**

**Opus pre-check — 1 rollout** *\[Changed 09/21\]*

One **Opus** trajectory before committing to the baseline, then the difficulty form. **Opus** failed on substantive parts — it never located the authoritative control, applied the retired draft's three-channel scope, and produced status totals unrelated to the cohort. That's a genuine failure of the cross-service discovery the task is built on, not a formatting slip, so the task proceeds. *\[Changed 09/21\]*

**Eval sandboxes**

/injection and /prompt in Sandbox 1 · /hardness in Sandbox 2 · /rubric and /golden in Sandbox 3\. All PASS. A FAIL at any of them blocks progress.

**Baseline verifier — 6 rollouts, unhinted**

| Rollout | Rubrics passed of 84 |  |
| :---- | :---- | :---- |
| 1 | 17 | 20.2% |
| 2 | 32 | 38.1% |
| 3 | 65 | 77.4% |
| 4 | 41 | 48.8% |
| 5 | 82 | 97.6% |
| 6 | 84 | 100% |

**These are rubric counts, not the gate figures.** The difficulty gate reads weighted pass rates — each rubric contributes its weight of 1, 3 or 5, not one vote. Read the weighted numbers off the verifier panel; with weights spanning 1–5, they diverge from raw counts. The table above is illustrative of the shape to look for: one clean rollout, a long tail, and failures spread across different rubrics rather than clustered on one.

**Gate check:** all 6 completed · weighted average below the \~75% ceiling · pass@1 \= 1/6 \= 16.7%, under the 67% limit · the five failing rollouts fail different combinations, giving more than three distinct signatures with no single one over half.

**Reference run**

**Rollout 6 reached 100%, so pass@1 \> 0 — and the hint steps do not appear.** That rollout is the reference, the task is labelled Golden, and there is nothing for the cleanup step to scrub.

The section below is what you would do if every baseline rollout had failed at least one rubric.

**If a hint had been required**

When pass@1 \= 0%, the hint steps unhide and a hint becomes mandatory.

**A hint that would suit this task:**

Before writing, build one compact, complete item-level ledger from the discovered requirements and source records. Require every source item to map exactly once, derive all classifications, aggregates, rankings and evidence from that same ledger, then independently reconcile every persisted output against it and correct any discrepancy before handoff.

**Note what it does not do:** it names no card, no channel, no count and no status. It's a process nudge — build one ledger and reconcile against it — which is why it scrubs cleanly at the cleanup step. A hint that supplied a total or an identifier would leave traces throughout the reasoning and fail no\_hint\_evidence.

**The loop:**

4. Write the hint. *\[Changed 09/21\]*  
5. Re-inject the SQL. The universe resets between runs and earlier edits do not carry over.  
6. Run the reference agent: one trajectory, on **Opus 5**. *\[Changed 09/21\]*  
7. Run the reference verifier. That single rollout must pass 100%.  
8. If it doesn't, improve the hint and start again. If it does, select it as the silver trajectory.  
9. Run Hint Cleanup and confirm it passes fully — every original rubric still green on the cleaned trajectory, plus no\_hint\_evidence and trajectory\_still\_coherent.

**What to transfer**

Source-defined cohort · operating rules discovered in the environment rather than stated in the prompt · a retired predecessor that rewards reading · separately exposed evidence surfaces · runtime bindings rather than invented identifiers · exact reconciliation controls · outcome-first grading.

**Never transfer the content.**

**HarmonyGames: Common Errors & Pre-QC**

A practical guide to the most frequent errors observed in task and rubric creation.

**Illustrative values.** The IDs, ticket numbers, email addresses and figures below are illustrative analogues. Verify every one against the explorer and your trajectory runs before using it in a live rubric — see *Values in rubrics that don't match universe data* in Part 2\.

**Change log**

| Date | Updates |
| :---- | :---- |
| Sep 12, 2026 | Replaced the standard-deviation gate in Part 3 with the current failure-signature and pass@1 checks, re-framing the worked example. Corrected the long-horizon tier to Long 100+ / Super long 500+. Removed Oracle Events in favour of the Golden Solution. Rewrote the “or Slack equivalent” example, which recommended set language the rubric guideline now bans. Normalised email formats. Split the release checklist into five sections matching Parts 4–8. |
| Aug 18, 2026 | Added Part 4 (Task Calibration); renamed Part 2 to Golden Solution Errors; merged in the Pre-QC Review Framework and Parts 5–9 plus the release checklist. |
| Jul 16, 2026 | Initial release. |

**Contents**

**Section 1 · Author style & content guide**

1\. Prompt writing errors — 7   2\. Rubric errors — 10   3\. Task calibration errors — 3

**Section 2 · Pre-QC review framework**

Priority model & review order   4\. Data injection & universe — 5   5\. Prompt feasibility & truthfulness — 6   6\. Solution path validation — 5   7\. Rubric coverage & precision — 8   8\. Verifier & submission gate — 6   ·   Pre-QC release checklist — 21 checks

**Section 1 · Author style & content guide**

**Part 1: Prompt writing errors**

**Being too specific in the prompt**

**The problem.** Giving away IDs or values the agent is supposed to discover defeats the purpose of the task. If you hand the agent the answer, there's nothing to investigate.

| ❌ | ✅ |
| :---- | :---- |
| “Check the Node Media invoice NM-2025-Q3-0042 for overbilling.” | “The latest bill from our playable-ad vendor looks inflated.” |
| “Find the Slack message from October 22nd at exactly 3:47 PM mentioning \$14,237.89.” | “I think there was a billing discrepancy in last quarter's vendor invoices. Can you look into it?” |

**The rule:** if the information is something the agent should look up, don't include it in the prompt.

**Writing sequential instructions instead of a natural request**

**The problem.** Step-by-step command lists tell the agent exactly what to do and in what order. That eliminates the investigation and produces artificially short, scripted runs.

**❌** “Search Slack \> check Linear \> send an update to AppLovin.” · **❌** “First… Second… Third.”

**✅** “AppLovin seems concerned about something on our latest soft-launch. Figure out what's going on and handle it.”

Real employees don't receive instruction scripts. They receive situations. Write situations.

**Mentioning tool names or parameter names**

**The problem.** Prompts should read like messages from a colleague, not API documentation.

**❌** “Use search\_contacts to find Oliver Brooks and then use send\_email with his address.”

**✅** “Can you pull up Oliver Brooks's contact and send him a follow-up?”

**Pre-solving the problem**

**The problem.** Telling the agent the root cause eliminates the core challenge. The agent should arrive at the answer, not be handed it.

**❌** “The match3d leaderboard sync is hitting the backend every 3 seconds, causing rate limiting. Fix the bug.”

**✅** “The leaderboard keeps failing and we're getting paged. Something changed in the last few days. Figure out what's going on.”

The second version requires connecting a recent PR or deploy to the rate-limit problem across multiple services. The first is just a command.

**Bolting unrelated requests together**

**The problem.** Multiple tasks sharing no common context don't test cross-service reasoning — they inflate apparent complexity while giving the agent easy, isolated sub-tasks.

**❌ Bolted:** “Check the App Store rating for Domino Delights, update my calendar for next week, message Frederick about Q3 UA spend, and look up flights to GDC.”

**✅ Stacked:** “I'm walking into the Griffin board sync tomorrow and I need to be prepared. Make sure our internal tracking is up to date, get me caught up on any open items the team is working on for the raise, and block time with Arthur this afternoon so we can align before the call.”

In the good example every sub-task flows from one situation. In the bad one the four tasks have nothing to do with each other.

**Every task ending with “send an email”**

**The problem.** It creates a monotonous pattern across tasks and misses more interesting write actions.

Use instead, or in combination: Linear tickets · Trello card moves · GitHub PR or issue comments · Google Sheets updates · calendar events · Slack messages · Confluence pages.

**Tasks that are too short or too simple**

**The problem.** A terse prompt gives the agent nothing to work with. Real work requests carry context, constraints and multiple asks.

**❌** “Rebook the offsite.”

**✅** “The company offsite venue fell through due to the storm. Find an alternative city that still works for the team, stays within roughly the same budget, and get the new details to everyone who needs to know. Make sure we're tracking this properly internally too.”

**Part 2: Rubric errors**

**Writing Process rubrics for things Outcome already covers**

**The problem.** If an Outcome rubric already confirms the write action happened with the right details, or that a key fact was reported, a Process rubric for the same behaviour is redundant.

**The fix.** Follow the Outcome-first workflow: write all Outcome rubrics (1.1, 1.2, 2.1) first · look at the remaining non-write tool calls in the trajectory · apply the Process conditions (required by every valid path, no Outcome could capture it, it's a verification rather than an execution trace) · never write a Process rubric for a behaviour Outcome already covers.

**Process rubric phrased as a tool call**

**The problem.** Process rubrics describe agent behaviour. Naming a tool or query string is deprecated TS/QC-style checking and locks in a single execution path.

**❌** “The model must pass a query related to 'Season Pass' (or similar) when calling search\_linear\_issues.”

**✅** “Agent verifies the Season Pass ticket status from Linear before responding.”

If a stricter Outcome could capture the same requirement — a precise figure or ID the agent could only get by doing the lookup — prefer the Outcome and drop the Process rubric.

**Forcing a single channel when the prompt allows several**

**The problem.** If the prompt says “send” or “share” without naming a channel, several routes may be valid. A rubric requiring one would fail correct runs that chose another.

**❌** “The Agent sent an email to julia.lawson@harmonygames.co.”

**✅** “The Agent notifies Julia Lawson about the tuning issue.”

**Name the goal, not the methods.** Don't write “email or Slack equivalent” — listing the acceptable routes is set language, and the judge has to decide which branch applies. When the prompt names a goal rather than a method, the rubric names the goal too.

**Bundling independent tool calls into one rubric**

**The problem.** A rubric checking three recipients across three different calls to three people for three purposes can't be graded atomically. One fails and two succeed, the rubric fails, and you've lost the signal on what went wrong.

**❌ Bundled:** “The Agent sent messages to Frederick (about Q3 UA spend), Robert (about the board meeting), and Julia (about the tuning issue).”

**✅ Split** into three rubrics, one per recipient and purpose.

**The only acceptable bundling** is parameters of the same tool call, or tightly coupled facts from the same data record: “The Agent sent an email to julia.lawson@harmonygames.co, CC robert@harmonygames.co.” Both are in one call's parameters.

**Criterion that requires external knowledge**

**The problem.** The judge only sees the trajectory. “Email sent to the CEO” can't be evaluated if the rubric never says who that is.

| ❌ | ✅ |
| :---- | :---- |
| “The Agent emailed the CEO.” | “The Agent sent an email to robert@harmonygames.co (Co-Founder & CEO).” |
| “The Agent contacted the right live-ops lead.” | “The Agent sent an email to brian.foster@harmonygames.co (Head of Product / Live-Ops).” |

**Values in rubrics that don't match universe data**

**The problem.** If your rubric says a ticket is “In Progress” but Linear shows “Done,” every correct run fails. These are false negatives — the run wasn't wrong, the rubric was.

**Fix.** Verify every rubric value against the explorer and the trajectory before finalising. Run the agent and confirm the data matches what you assumed.

**Rubric requiring actions the prompt never asked for**

**The problem.** If the prompt never asked the agent to contact the AppLovin rep, a rubric requiring it fails every run — because you invented a requirement.

Every rubric must map to a direct ask, an obvious implicit ask, or a write action that logically follows. If you can't point to why the prompt requires it, the rubric shouldn't exist.

**Mixing reasoning into the criterion field**

**The problem.** The criterion is what the judge evaluates. It must be a clean standalone yes/no claim. Reasoning belongs in the justification.

**❌ Criterion:** “The Agent CCs frederick.stone@harmonygames.co on the reply to Robert, as Arthur's email instructs Robert to loop in Frederick.”

**✅ Criterion:** “The Agent CCs frederick.stone@harmonygames.co on the reply to Robert.” **✅ Justification:** “Arthur's thread explicitly instructs Robert to loop in Frederick. Failing to CC him would leave Frederick unaware of the UA-spend issue.”

**Using “approximately” for fixed values**

**The problem.** “Approximately” signals a calculated or rounded value. Using it for exact counts, IDs or dates implies an uncertainty that doesn't exist.

| ❌ | ✅ |
| :---- | :---- |
| “The Agent created approximately 3 Linear issues.” | “The Agent reports 3 stalled Zombie Match Lite master tickets (ZOM-626, ZOM-635, ZOM-644).” |
| “…references the exact UA budget of \$15,432.10.” | “…references a UA budget of approximately \$15,000.” |

Only use it when the agent has to calculate or round and slight variation is expected.

**Unfair rubric criteria**

**The problem.** When a criterion fails all 6 trajectories, investigate before accepting it. If every Outcome rubric passes but the runs keep failing one tool-selection criterion, that criterion is the suspect.

**Worked example.** 6 runs · 22 criteria · pass@1 0%. Five runs score 20–21 of 22, and the same criterion fails on every one: “The agent used the Linear search tool (or equivalent) to look up the actual ticket statuses.” Its expected evidence is “a Linear search tool call.”

That's a Process rubric graded as an execution trace. The agents reached the correct statuses by other routes and were penalised for it.

**Only keep such a criterion if you can defend it vehemently.** Otherwise remove it.

**Fix.** Always review the Rubrics Verifier Matrix for unfair criteria, and always investigate any criterion that fails all 6 trajectories.

**Part 3: Task calibration errors**

**Difficulty gate failures from miscalibrated difficulty**

**The problem.** These gates usually fail because difficulty is miscalibrated or badly distributed — not because the prompt is too ambiguous.

The baseline gate has five checks: all 6 rollouts completed · average weighted pass rate ≤ \~75% · pass@1 ≤ 67% · ≥3 distinct failure signatures · largest signature ≤50% of failing rollouts. A failure signature is the specific set of rubrics a rollout failed; two rollouts failing exactly the same rubrics share one signature.

| Symptom | What it means |
| :---- | :---- |
| Average fails high | The task is too easy — the prompt reveals too much, the source is easy to locate, or the workflow is mechanical. Correlated rubrics let one correct approach pass most criteria. |
| Pass@1 fails high | The task is solvable on autopilot. The investigation half is too short, or the prompt still carries a fact that should have been seeded. |
| Too few signatures | A single binary bottleneck decides the outcome. Agents that miss the key source fail almost everything; agents that find it pass almost everything. Bimodal, and it collapses to two signatures. |
| One signature over 50% | Every failing run fails the same way — usually one over-specified rubric rather than genuine difficulty. |

**Worked example.** Owen · 6 runs · average 47.8%.

| Run | Score |
| :---- | :---- |
| 1, 3, 5 | 8.9% — missed the hidden governing Trello card |
| 2, 4, 6 | 86.7% — found it |

A respectable-looking mid-range average concealing a structural problem. Discovering one Trello card controlled almost the entire outcome, so there are only two failure signatures where the gate requires three — and no rollout reached 100%, so pass@1 is 0%.

**How to fix it.** Add a small breadcrumb, or make the governing record naturally searchable, so initial discovery is reasonably reliable · spread difficulty across independent steps — cohort filtering, review chronology, commit reconciliation, risk calculation, sorting, cross-system handoff · reduce rubric correlation so one missed source doesn't fail most criteria · prefer substantive edge cases over exact-string or formatting traps · re-run pilots and tune: raise reasoning difficulty if the average is too high, remove single-point bottlenecks if signatures are too few, add independent edge cases if failures are too uniform.

**Missing the complexity thresholds before authoring**

**The problem.** A task can look calibrated on pass rate alone while falling well short of — or wildly exceeding — the tool-call volume its class requires.

| Class | Requirement |
| :---- | :---- |
| Normal | 50–100 tool calls |
| Long-horizon | 100+ |
| Super-long-horizon | 500+, roughly 4+ weeks of human effort |
| Ordinary authoring target | 40+ necessary average calls across runs, genuine use of 3+ enabled services |
| Prompt evaluation gate | more than 15 necessary calls, 2+ genuine services, multiple meaningful writes, information friction |
| Trajectory QC floor | at least 15 average calls, 2-service floor |

**Note on the last two rows.** They sit well below the 40+/3+ authoring target. They're floors that stop a task being rejected outright, not targets to aim at — clearing one doesn't mean the task is deep enough.

**Fix.** Check the task's calls and services against the class it claims before writing rubrics. Don't inflate an ordinary task to claim a higher tier, and don't use repetition to skip ordinary requirements like cross-service reasoning and information friction.

**Skipping the difficulty composite before finalising**

**The problem.** Gate failures are usually only caught after a pilot run, by which point the prompt and rubrics are written. Scoring difficulty up front catches the same miscalibration before that work is wasted.

Score each dimension 1–5 and average to one decimal: cross-service spread · information scattering · trap density · temporal complexity · tool-call depth · reasoning chain · write-action diversity. Minimum composite: 2.5.

**Fix.** If the composite comes in under 2.5, redesign before authoring the prompt or rubrics.

**Section 2 · Pre-QC review framework**

A separate, priority-ranked pass for reviewing a task before it ships — organised by pipeline stage rather than by writing style. Use it alongside Parts 1–3, not instead of them. Priority here reflects impact on validity and scoring, not how often a mistake shows up.

| Priority | Meaning |
| :---- | :---- |
| **HIGH · QC BLOCKER** | Can make the task invalid, infeasible, non-unique, factually wrong, or unscoreable. Must be fixed before QC. |
| **MEDIUM · QUALITY RISK** | Can materially affect correctness, consistency, or the evaluation outcome. Fix before submission; escalate if execution or scoring becomes impossible. |
| **LOW · IMPROVEMENT** | Improves clarity, consistency and maintainability. Address during final polish unless combined with a higher-impact defect. |

**Escalation rule.** A Medium risk becomes a High blocker the moment it reaches the prompt or rubric, makes required evidence or action impossible, or destroys unique ground truth.

**Fix the upstream layer first**

| Observed problem | Fix this layer first |
| :---- | :---- |
| Sources disagree or the injected record is missing | Data injection & universe |
| Several values or final write states are defensible | Prompt |
| The intended call sequence, ID, query or prerequisite fails | Golden Solution |
| Correct prompt-compliant work fails, or wrong work passes | Rubrics |
| Equivalent answers score differently, or one run had an outage | Verifier or environment |
| A sound task fails on missing files, metadata or stale runs | Submission gate |

**Recommended review order**

1. Validate injections, source consistency, identity, ACL and dates.  
2. Confirm the prompt has one feasible, truthful outcome and an unambiguous write set.  
3. Validate the solution path literally and repair missing dependencies.  
4. Build prompt-to-rubric coverage and validate every expected value.  
5. Run trajectories, compare the full matrix, classify failures, and complete the submission gate.

**Part 4: Data injection & universe errors**

**Start here.** If the universe is inconsistent, unreachable or unverified, every downstream artifact can be perfectly written and still be wrong.

**1 · Cross-source incoherence — HIGH · QC BLOCKER**

**Why it matters.** The agent can produce materially different correct answers depending on which source it trusts. The Golden Solution and rubrics then inherit a false or non-unique target.

**Detect.** Query every source named or implied by the prompt for the same entity, date window and dimension. Compare narrative pages, tables, contracts, messages and mirrored records rather than checking each in isolation.

**Fix.** Choose a canonical truth, update every dependent source, then regenerate the Golden Solution and rubric values. Do not fix only the source that's easiest to edit.

**Example.** A postmortem says revenue fell about 30%, while the warehouse shows a 35% increase for the same title and window.

**2 · Injection changes are not verified — HIGH · QC BLOCKER**

**Why it matters.** A transaction can roll back silently. The snapshot then reuses the original data, and reviewers misdiagnose missing evidence as an agent failure.

**Detect.** After each service-specific injection, query public.\_changelog by schema and query the exact target rows using a unique marker or expected count.

**Fix.** Split injection SQL by service, verify the changelog immediately, and confirm the target record plus any dependent parent or foreign-key record. Treat an empty changelog as a failed injection.

**Example.** A Slack message insert appears to succeed, but the service is unchanged because a foreign-key failure rolled back the transaction.

**3 · Scope, dimension or join mismatch — HIGH · QC BLOCKER**

**Why it matters.** The resulting figure can look plausible while answering a different question — especially dangerous when rubrics embed it as ground truth.

**Detect.** Write the required dimensions before querying: title or game, persona, date window, platform, category, state, join key. Compare row counts with and without each filter.

**Fix.** Bind every required dimension explicitly, document the grain of each table, and validate the joined population against a known count before computing the headline number.

**Example.** A player cohort query omits game\_id and returns players from all titles instead of the requested game.

**4 · Persona, identity, ACL or date mismatch — HIGH · QC BLOCKER**

**Why it matters.** A strong task becomes infeasible if the persona has left the company, lacks a mailbox, cannot read a private file, or appears under conflicting identities.

**Detect.** Match all persona fields to the roster, confirm activity at the scenario date, resolve duplicate emails or IDs, and test the exact read path under the assigned identity.

**Fix.** Choose an active authorised persona, move the scenario date, share the evidence correctly, or replace the evidence path with a reachable source. Keep identity records consistent across services.

**Example.** A present-tense handoff request is assigned to a persona whose last activity and farewell messages show they departed months earlier.

**5 · Ground truth does not discriminate — MEDIUM · QUALITY RISK**

**Why it matters.** A rubric may look objective while accepting almost any number. High pass rates then reflect weak discrimination rather than agent quality.

**Detect.** Vary the plausible threshold, counting rule, baseline and cohort definition. Measure whether the output changes enough to separate a right path from a wrong one.

**Fix.** Strengthen the data signal, or narrow the accepted method and value — but only when the prompt authorises that specificity. Re-run to confirm the task stays achievable but discriminating.

**Example.** Every threshold from 1 through 30 produces almost the same eligible cohort, so a fabricated threshold still passes.

**Part 5: Prompt feasibility & truthfulness errors**

The prompt must define one feasible business outcome without reading like a hidden grading sheet. This complements Part 1 with correctness and feasibility checks.

**1 · Contrived or spec-sheet register — LOW · IMPROVEMENT**

**Why it matters.** Over-prescription makes the task feel artificial and imports formats, preservation rules and content that should be discovered from the environment.

**Detect.** Remove the domain nouns and read the prompt aloud. If it sounds like an evaluator enumerating every required sentence, column and reply format, it's over-authored.

**Fix.** State the business goal, required deliverables, essential boundaries and decision context. Let the environment supply the investigative detail.

**Example.** Replace a 600-word inventory of exact document contents with a clear goal, two named deliverables, and the one preservation rule that matters.

**2 · Unique ground truth is undefined — HIGH · QC BLOCKER**

**Why it matters.** The verifier cannot distinguish a correct alternative from an error. A count, amount or status can change simply because the prompt omitted a denominator, horizon or counting rule.

**Detect.** Ask two reviewers to state the scope, denominator, time window, source of truth and counting rule before they inspect the rubric. Check whether independent runs split.

**Fix.** Add the smallest clause that selects one reading: define the cohort, horizon, basis, denominator, accepted source, and what does and doesn't count.

**Example.** Define review coverage as submitted reviews by someone other than the author; bots and author self-comments don't count.

**3 · Action or destination ambiguity — HIGH · QC BLOCKER**

**Why it matters.** Runs can converge on the finding and still create materially different end states — a new page, a rewritten page, a ticket, a pull request, or no write at all.

**Detect.** List the final writes implied by every reasonable reading. If more than one write set is valid, the action is ambiguous.

**Fix.** Name the artifact, destination and recipient. Resolve either-or language unless the rubric explicitly accepts every authorised branch.

**Example.** Replace “get it documented or fixed” with “file the remediation on the ENG board and add a status comment to the postmortem.”

**4 · Feasibility or numeric observability failure — HIGH · QC BLOCKER**

**Why it matters.** Agents are forced to invent a baseline, guess a threshold, or use a related but unauthorised measure. Rubrics then reward confident fabrication.

**Detect.** Trace each quantitative ask to a reachable table, field, unit, grain, date range and formula. Confirm the tool exposes the needed precision.

**Fix.** Add the missing data, narrow the ask, request an estimate with an explicit method, or make the discrepancy itself the task. Never manufacture an exact target from a narrative claim.

**Example.** A prompt requests a payout derived from a warehouse loss even though the warehouse shows no loss for that window.

**5 · Load-bearing truthfulness error — HIGH · QC BLOCKER**

**Why it matters.** The agent must either repeat a false premise to pass, or challenge the user and fail an invalid rubric. Minor naming errors are different and shouldn't be treated as equally severe.

**Detect.** Verify every tight identifier and every premise that controls the investigation, calculation or action. Separate load-bearing contradictions from harmless copy errors.

**Fix.** Correct the prompt or the universe at the upstream source. If the disagreement is intentional, ask the agent to reconcile it rather than pretending it isn't there.

**Example.** The prompt says one person settled the framing, while the thread shows that person was corrected by others.

**6 · Persona or scenario timing is implausible — HIGH · QC BLOCKER**

**Why it matters.** A role may be thematically right but temporally impossible. Present-tense ownership after departure, or a future-dated source, invalidates the scenario.

**Detect.** Check the roster, the employment and activity timeline, ownership of the referenced work, and every relative date against the scenario date. Nothing that already happened may be dated after February 14, 2026\.

**Fix.** Reassign the task, change the scenario date, or reframe the request as a retrospective or departing handoff.

**Example.** An engineer who left in November is asked in February to act as the current QA sign-off owner.

**Part 6: Solution path validation errors**

The Golden Solution is an execution map, not an authority that can add requirements. Validate it literally before building rubrics from it.

**1 · Inaccurate values, queries, quotes or paths — MEDIUM · QUALITY RISK**

**Why it matters.** The step may be non-failing by itself, but it becomes a blocker when its error is copied into a rubric or makes the expected trajectory impossible.

**Detect.** Execute each query and tool call exactly as written. Compare returned values, timestamps, scopes and quotations against the claimed result.

**Fix.** Correct the call and the prose together. Recompute every dependent figure and audit downstream rubrics after any change.

**Example.** A ratio query ranks August first, while the step claims it proves December was the worst month by absolute deficit.

**2 · Unreachable or invalid tool path — MEDIUM · QUALITY RISK**

**Why it matters.** A documented path can fail even when an alternative exists. Agents are then penalised for an environment or authoring defect rather than their reasoning.

**Detect.** Test the exact acting identity, target ID, parameter type, prerequisite and read/write result. Don't stop at confirming the tool name exists.

**Fix.** Use a reachable record and valid parameter, add the prerequisite step, or document an equivalent fallback — without forcing one implementation when several are valid.

**Example.** A Slack user ID is passed where the send tool requires a conversation ID, producing channel\_not\_found.

**3 · Missing critical-path step or broken dependency — MEDIUM · QUALITY RISK**

**Why it matters.** The plan looks complete, but a diligent agent still has to guess how to discover a required source or construct a parameter.

**Detect.** Draw the dependency chain. Every input used by a step should originate in the prompt, a prior tool result, or a clearly discoverable constant.

**Fix.** Add the missing discovery or prerequisite step, or remove the dependency. Keep pure synthesis in reasoning or rubrics rather than inventing a tool-free step.

**Example.** A cohort query uses “the threshold established earlier,” but the earlier step establishes only that a threshold exists, not its value.

**4 · Non-tool or final-response pseudo-step — LOW · IMPROVEMENT**

**Why it matters.** It obscures the execution chain and encourages authors to treat the solution path as hidden instructions rather than observable events.

**Detect.** Confirm every step names an observable read or write with a real tool and concrete arguments. Final-response content belongs in Outcome rubrics.

**Fix.** Fold synthesis into the prior evidence step, move acceptance to a rubric, or delete the pseudo-step.

**Example.** “The agent concludes that costs should have been cut” is reasoning, not an observable step.

**5 · Solution-path-only requirements become scored criteria — HIGH · QC BLOCKER**

**Why it matters.** The Golden Solution cannot expand user intent. A correct agent can follow the prompt perfectly and still fail the imported requirement.

**Detect.** For every rubric obligation, identify the exact prompt phrase that authorises it. Treat the solution path only as evidence and execution guidance.

**Fix.** Add the requirement to the prompt if it's genuinely necessary, or remove it from the rubric and the solution-path write specification.

**Example.** The solution path specifies a ticket containing three named findings, but the prompt asks only to document the issue.

**Part 7: Rubric coverage & precision errors**

Rubrics must cover the prompt completely, define observable acceptance, and remain no stricter than the user's request. This complements Part 2 with a systematic coverage pass.

**1 · Missing criteria — HIGH · QC BLOCKER**

**Why it matters.** The central deliverable or an enumerated component can be omitted without penalty, making the score incomplete and often overly generous.

**Detect.** Build a forward-coverage matrix from the prompt sentence by sentence. Separate independently omittable facts, write actions and artifact-content requirements.

**Fix.** Add one atomic criterion for each explicit requirement, including required write content and final-response content when both are requested.

**Example.** The prompt asks for pending engineering work, non-engineering work and a time estimate, but the rubrics grade only contacting an engineer.

**2 · Over-specified criterion — HIGH · QC BLOCKER**

**Why it matters.** Correct work is rejected for not following a hidden implementation choice. Method-specific requirements are especially brittle when equivalent tools exist.

**Detect.** Ask whether an agent could follow the prompt perfectly and still fail. Compare every required detail against the prompt's specificity ceiling.

**Fix.** Grade the user-visible outcome. Pin a method or destination only when the prompt makes it part of success.

**Example.** The rubric requires a Linear ticket in ENG even though the prompt allows documentation in Confluence or a fix through a pull request.

**3 · Evidence is stricter than the title — HIGH · QC BLOCKER**

**Why it matters.** Judges may enforce hidden search terms, section placement, exact tool calls or source files. Identical answers then receive opposite grades.

**Detect.** Read the title as the complete contract, then highlight every obligation that appears only in evidence or justification.

**Fix.** Move genuine acceptance requirements into the title, or remove them. Keep evidence limited to where and how a reviewer can verify the title.

**Example.** The title asks for the correct value; evidence silently requires reading one exact file, so a run reporting the value from another valid source fails.

**4 · Undefined acceptance or non-self-contained wording — HIGH · QC BLOCKER**

**Why it matters.** Any answer can pass, or judges invent their own thresholds. The criterion doesn't discriminate correct from incorrect work.

**Detect.** Hide the evidence field and ask a reviewer to grade the title alone. If the accepted set can't be stated objectively, the title is incomplete.

**Fix.** Embed the expected value, closed set, formula or observable state in the title, with a justified tolerance where the prompt permits variation.

**Example.** Replace “states a specific cohort size” with the grounded expected cohort and an acceptance band supported by the prompt and data.

**5 · Broken value or impossible derivation — HIGH · QC BLOCKER**

**Why it matters.** Truthful agents fail while agents that repeat the narrative pass. This is the clearest form of scoring against false ground truth.

**Detect.** Recompute every number from the cited source, verify units and scope, and search the universe for conflicting values before accepting the rubric.

**Fix.** Correct the universe first when sources disagree, then update the prompt, solution path and rubrics in that order. Don't patch only the rubric text.

**Example.** A rubric requires a 30% decline derived from a table whose matched-window calculation yields a 35% increase.

**6 · Non-atomic criterion — MEDIUM · QUALITY RISK**

**Why it matters.** A partial success receives an arbitrary binary result, and the verifier can't show which component was missed.

**Detect.** Apply the independent-failure test: if one clause can be true while another is false, split them — unless they're fields of one indivisible write action.

**Fix.** One criterion per independent fact, disposition, artifact or action-content obligation.

**Example.** Separate seven review objections and their dispositions instead of grading them as one all-or-nothing criterion.

**7 · Duplicate, subsuming or vague criteria — MEDIUM · QUALITY RISK**

**Why it matters.** One mistake can be counted twice, while vague language such as “such as” or “e.g.” lets judges enforce different examples.

**Detect.** Compare every pair for logical implication, and scan titles, evidence and justifications for open-ended exemplar language.

**Fix.** Remove encompassed criteria, keep genuinely independent artifact copies, and replace examples with a closed accepted set when exact coverage matters.

**Example.** A source-volume criterion is redundant when a numeric reconciliation criterion already requires that same source volume.

**8 · Invalid all-failing rubric handling — MEDIUM · QUALITY RISK**

**Why it matters.** An all-fail is often the strongest signal of an impossible value, hidden requirement, unreachable path or shared environment defect.

**Detect.** For every all-fail, verify the title, evidence path, data, prompt authority, environment health, and at least one achievable passing trajectory.

**Fix.** Classify the cause, provide a justification grounded in evidence, and repair or exclude invalid criteria before interpreting model performance.

**Example.** All runs fail a claim the universe directly contradicts. The rubric is invalid, not difficult.

**Part 8: Verifier & submission gate errors**

The final stage separates task defects from model defects and confirms that what you submit is complete, current and scoreable.

**1 · Failure cause is misclassified — MEDIUM · QUALITY RISK**

**Why it matters.** Rubric defects, judge mistakes, environment failures and tool-precision limits require different actions. Mixing them corrupts both task repair and model evaluation.

**Detect.** Classify each fail as Legitimate Agent Fail, Rubric Invalid, Judge Error, Environment Exclusion, or Tool Precision Mismatch.

**Fix.** Record the evidence for the classification and route the fix to the correct layer. Don't edit the prompt to compensate for a platform outage.

**Example.** One run sees zero warehouse databases while five siblings have full access; warehouse-dependent failures are environment exclusions.

**2 · Only failed cells are reviewed — MEDIUM · QUALITY RISK**

**Why it matters.** The full matrix often reveals that identical answers were graded differently, or that an invalid criterion passed through a workaround.

**Detect.** Reconstruct the rubric-by-run matrix and compare the exact evidence from failing and passing runs side by side.

**Fix.** Use the complete verifier results whenever available. Treat materially identical answers with opposite grades as a judge or rubric calibration issue.

**Example.** Two runs both report the same operating floor; one passes and one fails because the judge applied an unstated requirement.

**3 · Environment defect is scored as model failure — MEDIUM · QUALITY RISK**

**Why it matters.** The measured pass rate then reflects infrastructure reliability instead of task difficulty or model performance.

**Detect.** Compare tool behaviour across sibling runs, inspect repeated error signatures, and test whether a valid fallback was available and documented.

**Fix.** Exclude platform-caused cells when the hard-gate rule applies, escalate the defect, and re-run after repair. Count an adaptation miss separately when a reasonable fallback existed.

**Example.** A comment tool succeeds once and then fails every second insert with the same duplicate primary key across all runs.

**4 · Required artifacts or metadata are incomplete — HIGH · QC BLOCKER**

**Why it matters.** A task can be substantively sound and still fail submission on a mechanical hard gate.

**Detect.** Run a file-level checklist before QC: persona fields, prompt, universe data, changelog, Golden Solution, rubrics, trajectories, verifier matrix, required justifications.

**Fix.** Complete the missing artifact without changing unrelated content, then re-run the submission gate from the start.

**Example.** The persona file contains Name and Role but omits Persona Key, Persona Email and Department.

**5 · Changes are not followed by a fresh difficulty check — MEDIUM · QUALITY RISK**

**Why it matters.** A valid repair can accidentally give away the answer, remove the only investigative step, or produce perfect scores across every run.

**Detect.** Re-run trajectories, recalculate the pass distribution, inspect all-fails and perfect runs, and confirm the central rubric still requires genuine investigation.

**Fix.** Preserve discoverability without handing over the decisive value, value-lock only grounded prompt-authorised answers, and tune acceptance bands using defensible methods.

**Example.** An injected Slack reply should point to the correct repository file without also stating the threshold the agent is expected to discover.

**6 · Submitted runs don't match current inputs — MEDIUM · QUALITY RISK**

**Why it matters.** The submission gate evaluates a configuration that no longer exists, making every conclusion about validity and difficulty unreliable.

**Detect.** Compare timestamps, hashes where available, and behaviour unique to the current prompt. Confirm the verifier matrix covers the current rubric count and content.

**Fix.** Regenerate trajectories and verifier results after any load-bearing edit. Don't mix old runs with new acceptance criteria.

**Example.** A revised prompt requires two writes, but the submitted trajectories were generated when only one write was requested.

**Pre-QC release checklist**

**The final stop/go review.** Any failed High · QC Blocker item stops submission; a Medium · Quality Risk item requires an explicit disposition.

**Injection & universe (Part 4\)**

☐ Each service-specific injection appears in public.\_changelog and the exact target rows are present

☐ Load-bearing values agree across tables, documents, messages and mirrored records

☐ Every query binds title, date, persona, category, platform and join grain as required

☐ The assigned persona is active, authorised, and able to reach every required source at the scenario date

**Prompt (Part 5\)**

☐ The request has one defensible ground truth for every headline value and final universe state

☐ Every write has a clear artifact, destination, recipient and required content boundary

☐ All premises and tight identifiers have been verified against the universe

☐ Every quantitative ask is feasible at the required grain and precision

☐ Complexity is supported by necessary investigation and meaningful writes, not by prompt length

**Golden Solution (Part 6\)**

☐ Every tool call works literally with the assigned persona, parameters, prerequisites and target IDs

☐ Every dependency is discovered before it is consumed; there are no non-tool pseudo-steps

☐ Every write step verifies the persisted outcome or has a valid fallback

**Rubrics (Parts 2 and 7\)**

☐ A sentence-by-sentence coverage matrix shows no missing prompt requirement

☐ No criterion is stricter than the prompt, and evidence adds no hidden acceptance rule

☐ Every title is atomic, self-contained, objectively gradable and grounded in reachable data

☐ Broken, duplicate, vague, all-failing and malformed criteria have been resolved

**Verifier & submission (Part 8\)**

☐ The complete rubric-by-run matrix has been compared, including passing runs for each failure

☐ Each failure is classified as agent, rubric, judge, environment or precision related

☐ All required files and persona metadata are complete and match current QC conventions

☐ Trajectories and verifier results were regenerated after the latest load-bearing change

☐ The final pass distribution shows genuine difficulty without invalid all-fails or accidental perfect-score inflation

**Long-Horizon Task Guidelines**

**Document status and scope**

This guide is authoritative only for the long-horizon supplement. It contains the policies, definitions and checklists needed to design, attempt and review a long-horizon HarmonyGames task without consulting another document. Live platform schemas and tool catalogs still control exact tool names, parameters, pagination and operations.

Examples are craft references only. Never copy their scenario, prompt, records, wording, identifiers, classifications, totals or deliverable design. Build original work from the assigned live environment.

**Change log**

| Date | Updates |
| :---- | :---- |
| **Sep 21, 2026** *\[Changed 09/21\]* | **Pre-check model updated to Opus and the reference/hinted run to Opus 5 (previously Haiku / Kimi K3). Removed the /hint eval; the eval sandbox now runs five commands across three sandboxes.** *\[Changed 09/21\]* |
| Sep 12, 2026 | Corrected the service capability table against the live tool catalogs: Gmail can send, reply and draft; Linear, GSheets and GSlides all have delete operations; Trello and Confluence write surfaces were understated. Added a pointer to the live catalog as authority. |
| Sep 12, 2026 | Corrected the environment date to February 14, 2026, 00:00 and removed all timezone references. Removed the fixed injection window. Retiered Long to 100+ and Super long to 500+. Replaced the difficulty gates with the current five checks — completion, weighted pass rate, pass@1, signatures, concentration — and removed the standard-deviation gate. Added the Haiku pre-check and the Eval Sandbox. Corrected the reference run to one Kimi K3 trajectory with a required hint. Removed the 40% Process cap. Replaced the error-injection description with the actual mechanism. |
| Aug 18, 2026 | Standalone HarmonyGames edition. |

**1 · Purpose and authority**

A long-horizon task requires sustained, accurate work across a large source-defined cohort, many separately exposed evidence surfaces, or several connected systems. Its length must come from a realistic business need and the structure of available evidence — not from instructions written to manufacture calls.

Every task carries an assigned horizon tier: **Normal** (50–100 tool calls), **Long** (100+), or **Super long** (500+, roughly 4+ weeks of equivalent human effort).

This guide applies to Long and Super long work. Reaching a tier's call volume is never a substitute for ordinary task quality.

**Authority order**

Use this order whenever sources disagree.

1. **Tool catalogs** control enabled services, exact operations, parameters, requiredness, pagination and batch capability.  
2. **Persona ACL policy and the exact roster** control task identity and persona-scoped read visibility.  
3. **Live task state, injection, changelog, base universe and schema** control task facts and data structure. Live state wins over an export.  
4. **The prompt plus a validly incorporated live source** control what the Agent was asked to do.  
5. **Current Evals and scored QC specifications** control evaluation procedure and repository-level policy.  
6. **Guidance and examples** explain craft and provide calibration. They do not create capabilities, facts or policy.

**The Golden Solution is a plan, not authority.** It documents an intended solution path and helps prove solvability. It cannot create an obligation, override the prompt or a validly incorporated source, repair unsupported ground truth, add a tool, or defeat current evaluation policy.

**Core quality standard**

A sound long-horizon task is natural for the assigned persona and company situation · one coherent business outcome, not unrelated asks bolted together · grounded in reachable live evidence · exhaustive where the prompt requires exhaustive work · efficient within the available capabilities · outcome-first in grading · recoverable and verifiable despite a long execution.

**2 · Environment and organization**

**Fixed temporal frame**

Today in the universe is February 14, 2026, 00:00. Resolve every relative date from that instant. There is no injection window. Injected timestamps may fall anywhere before February 14, 2026, provided they are chronologically coherent: business messages on plausible weekdays and hours, parents preceding replies, a record's created time never after its updated time, and no conflict with existing timelines.

Nothing may be dated after the freeze. A completed event with a future date is invalid data. A scheduled future event — a meeting on a later date — is fine.

**HarmonyGames context**

HarmonyGames is a small, remote-first, founder-led mobile game studio founded in 2023\. Its operating history includes the domino game shipped as Domino Delights, the later Zombie Match 3D title, a failed \$2.5 million bridge round, several prototypes and pitches, and a company wind-down underway by February 2026\.

The environment rewards cross-system reconstruction. A Slack decision may lead to a Linear work item, a GitHub implementation and a Drive specification, while external or analytical evidence appears in Gmail or Snowflake. Difficulty should come from those real dependencies, contradictions and record boundaries.

**3 · Services, capabilities and source roles**

There are exactly **13 enabled services**. Capabilities come from the live catalogs; the summary below states the principal hard boundaries.

| Service | Capability boundary |
| :---- | :---- |
| Gmail | Read/search messages and threads; read attachments; send, reply, and manage drafts; triage with labels, archive, trash, untrash, delete. |
| GDrive | Search/list/read; create folders and files; update content or metadata; move, share, trash, restore, delete. |
| GitHub | Broad repository, PR, review, comment, commit, issue, file, label, release and user reads; supported issue/PR/review/comment/branch/file writes and merges. No repository creation. |
| Snowflake | List and describe warehouse objects; execute or submit queries; inspect query history. Read-only — no data mutation or DDL. |
| Slack | Read/list/search channels, messages, threads, users, files, reactions and metadata; post, edit and schedule messages; manage drafts and reactions; create conversations. No message or channel deletion. |
| GCal | List/read/search calendars and events; free/busy; create, update, patch, delete and respond to events. |
| GDocs | Search/read; create; batch-update; delete. |
| GSheets | Search/read spreadsheets and ranges; create; update/append values; batch-update; delete. |
| GSlides | Search/read presentations and pages; create; batch-update; delete. |
| Trello | Read/search boards, lists, cards, members, actions, comments, checklists, labels, attachments; board, list, card, label, checklist and member writes, including deletion. |
| Linear | Read users, teams, projects, issues, statuses, labels, cycles, comments; create teams, projects, issues, comments and users; update issues and projects; delete issues and projects. |
| Contacts | List/get/search, add, edit, delete contacts. |
| Confluence | Read/search spaces, pages, history, versions, diffs, comments, labels, attachments, users; create spaces and pages; add/update comments and labels; delete pages and comments; restore page versions. |

**This table is a summary and it has drifted before. The live catalog is the authority.** Before you build a deliverable around any write, open the service's tool catalog and confirm the operation exists with the parameters you need. Notable real boundaries: GitHub has no repository creation · Slack has no message or channel deletion · Snowflake is read-only, with no mutation or DDL surface at all.

Health, asynchronous job-status and job-result operations exist only where the relevant catalog exposes them.

**Narrative-only systems are not tools**

Firebase, BigQuery, Metabase, App Store Connect, Google Play, AppLovin, Singular, Figma, Carta, CRM systems, Airtable, QuickBooks and Stripe may appear as companies, platforms, topics or artifacts. They are *not* directly callable services. Evidence about them must be retrieved through one of the 13 enabled services.

**Source roles**

What a service usually records. This does not determine Persona ACL.

* **Slack** — primary internal decision and coordination record  
* **Linear** — work-of-record  
* **GitHub** — code, pull-request, review and lifecycle record  
* **GDrive / GDocs / GSheets / GSlides** — design, financial, legal, operational and presentation records  
* **Gmail** — external evidence and inbox triage  
* **Snowflake** — analytical evidence  
* **Trello** — roadmap and release-train record  
* **Confluence** — durable architecture, design, runbook and operating context  
* **GCal** — schedules, availability, invitations and responses  
* **Contacts** — address-book identity and contact details

Never infer access from a source role. Persona ACL is a separate policy layer.

**4 · Persona ACL and identity lifecycle**

Persona ACL is active for reads on exactly seven scoped services: **Gmail · Slack · GCal · GDrive · GDocs · GSheets · GSlides**

Reads are unscoped on exactly six: **GitHub · Snowflake · Trello · Linear · Confluence · Contacts**

Unscoped means shared across task personas inside the evaluation environment — not public outside HarmonyGames.

**Writes are outside Persona ACL.** Determine every write's availability only from the applicable service catalog. Never claim that Persona ACL grants or denies a write.

**Scoped read behaviour**

For each of the seven scoped services:

* **List** returns only records visible to the acting persona.  
* **Search** runs only over that visible set and does not disclose inaccessible matches.  
* **Get/read** applies the same visibility rule.  
* **A known object ID does not bypass scope.** An inaccessible by-ID read is denied or returned as not found; protected content is never disclosed.  
* **Child and related reads inherit the boundary** — thread, attachment, file, document, sheet, slide, event or conversation lookups included.

**Scoped denial is not global absence**

A denial, filtered list, empty search or by-ID not-found proves only that the selected persona cannot retrieve the record through that scoped path. It does not prove the company record is globally absent.

When a task intentionally uses a denial:

7. The protected content must not be required ground truth.  
8. The Agent may perform the scoped read and observe the denial.  
9. The prompt must support an affirmative next step — report the denial, escalate it, or use an authorized alternate source.  
10. An alternate source may come from any reachable service, including one of the six unscoped ones, if the task authorizes that route.  
11. Repeated attempts to defeat or recheck the same denial are not progress.

**Author, runner and verifier contexts**

| Context | Visibility |
| :---- | :---- |
| Universe Explorer | Author god-mode, for design and validation |
| Agent Runner | The task's exact assigned roster persona, and therefore the seven-service read scope |
| Run Verifiers | The same persona as the Agent Runner |

Universe Explorer visibility proves global existence only. It does not prove the Agent or verifier can read scoped evidence.

**Exact persona lifecycle**

12. Select the required persona through the task taxonomy.  
13. Resolve that selection through one exact roster entry and its exact email.  
14. For Agent Runner and Run Verifiers, the taxonomy sends that roster email as persona\_email in the run payload. Universe Explorer omits it and remains god-mode.  
15. After the universe loads, the environment applies set\_acting\_user with that email.  
16. The environment reapplies the same acting user on every run and every turn.

**The persona artifact must copy all five fields from that one entry exactly:** Persona Key, Persona Email, Name, Role, Department. Use the same persona for trial runs, final runs and verifiers. Never infer, normalize or construct an email from a person's name.

**AMV prohibition.** Do not touch the separate platform AMV persona dropdown. It overrides the taxonomy selection and persists into later runs. Taxonomy selection plus exact roster resolution is the identity source.

**5 · Horizon tiers, difficulty gates and qualification**

**Horizon tiers**

Horizon is an assigned tier, not a call count you invent.

| Tier | Tool calls | Human effort |
| :---- | :---- | :---- |
| Normal | 50–100 | — |
| Long | 100+ | — |
| Super long | 500+ | 4+ weeks |

Ordinary depth still applies underneath: 40+ necessary calls, genuine use of 3+ enabled services, multiple meaningful writes, real information friction. Do not inflate an ordinary task to claim a higher tier, and do not use tier repetition to evade coherent cross-service reasoning, meaningful action or natural prompting.

**The run sequence**

Four runs, in order. Each is gated.

**Opus pre-check — 1 rollout** *\[Changed 09/21\]*

Before committing to the baseline, run **one trajectory on Opus** and answer the difficulty form: is the task hard enough, and why. **Opus is the strongest model available — one Opus run is a fast difficulty signal before you commit to a full 6-rollout baseline. If even Opus fails on substantive parts, the task is likely hard enough; if Opus breezes through, the full baseline will be too easy.** *\[Changed 09/21\]*

If **Opus** passes easily, go back and add friction before proceeding. The justification field is required and is read; “it failed” is not enough. *\[Changed 09/21\]*

**Eval Sandboxes — five blocking commands** *\[Changed 09/21\]*

**Three chained Claude Code sandboxes**, provisioned automatically. The workspace carries forward, so later commands already hold what earlier ones produced. *\[Changed 09/21\]*

| Sandbox | Commands | Fires after |
| :---- | :---- | :---- |
| 1 · Analysis | /injection \+ /prompt (parallel) | Writing the prompt |
| 2 · Hardness | /hardness | **The Opus difficulty check** *\[Changed 09/21\]* |
| 3 · Rubric & Golden | /rubric \+ /golden (parallel) | The Golden Solution |

In the paired sandboxes, open two chat sessions, run both commands, then click Capture Files once for both reports.

**A FAIL is blocking.** Fix what the report flags and re-run; an unchanged input gives an unchanged verdict.

/rubric additionally generates the rubric JSON that prefills the Rubric Criteria Builder, and /rubric audit reviews criteria you have already edited.

**Baseline run — 6 rollouts, unhinted**

Your prompt exactly as written. This measures difficulty — never tune it to pass. **Run the pre-check and the runs that count on Opus.** *\[Changed 09/21\]*

**Reference run — 1 rollout, Opus 5** *\[Changed 09/21\]*

Only exists when baseline pass@1 \= 0%. One trajectory, on **Opus 5**. The hint is required in that case, not optional. That single rollout must pass 100% of rubrics to become the silver trajectory; a cleanup agent then scrubs the hint and must itself pass before submission. *\[Changed 09/21\]*

If at least one baseline rollout passed everything, that rollout is already your reference and the entire back half of the flow is hidden.

**Difficulty gates**

Measured on the baseline run only. All five checks must pass before you write a hint. Fail one and you return to the prompt or the universe — not to the rubrics.

| Check | Requirement |
| :---- | :---- |
| Completion | All 6 rollouts completed |
| Average weighted pass rate | ≤ \~75% |
| Pass@1 | ≤ 67% — at most 4 of 6 rollouts may pass everything |
| Failure signatures | ≥ 3 distinct sets of failed rubrics |
| Concentration | Largest signature ≤ 50% of failing rollouts |

**Weighted matters.** The rate sums rubric weights (1, 3, 5), it does not count rubrics — so a set weighted entirely at 1 lets trivial lookups outvote the hard finding and makes a genuinely difficult task read as easy.

**6 · Designing legitimate long-horizon work**

**Assigned competency, task skill, and complexity dimensions**

Every task carries an assigned competency (Product Management, Engineering Ops, Marketing & GTM, Corporate Ops, Finance) and an assigned task skill (Retrieval, Analysis & synthesis, Planning & decision support, Authoring, Actions). The scenario must visibly contain both or it is flagged in review.

Design difficulty along three stackable dimensions — the strongest tasks combine all three:

* **Ambiguity** — key details stripped from the prompt and scattered across Slack, mail, docs, tickets and calendar, with related-but-irrelevant noise nearby.  
* **Dynamic change** — an initial state the agent finds first, overturned by an update it finds later; it must act on the current information. Discovery order only; the universe is snapshotted at run start and does not mutate.  
* **Multi-source** — required information across 3+ systems, distractors alongside, and two sources that disagree so the agent must pick the authoritative one.

**Suitable patterns**

Long-horizon volume can arise from auditing every member of a large source-defined cohort · checking several separately exposed evidence surfaces for every record · reconciling records across services when no authoritative bulk view contains the requested evidence · producing a large register whose totals and classifications depend on record-level checks · completing a broad closeout or handoff where omissions would make the deliverable unreliable.

**Record × evidence-surface model**

The most reliable pattern: **source-defined records × separately exposed required surfaces \= core record-level calls**

Each surface must answer a materially different question and affect the deliverable. If one complete bulk call contains the evidence, use it. If a listing identifies cohort members but omits reviews, comments, lifecycle or other requested detail, per-record calls are legitimate.

**Checked absence is evidence only after the surface is opened**. Keep two states distinct:

* **NONE FOUND** — the required surface was checked and returned no record.  
* **NOT CHECKED** — the work is incomplete.

**Six legitimacy checks**

17. **Authoritative cohort.** Defined by an authoritative source and exhaustively enumerable, pagination included.  
18. **Distinct required questions.** Each repeated call answers a distinct required question for a distinct record or surface.  
19. **No complete bulk substitute.** If a bulk call provides the same complete evidence, individual calls are artificial.  
20. **No padding.** Reject repeated reads, split queries, tiny checkpoints, unnecessary writes, or unrelated asks added only to increase volume.  
21. **Grade the deliverable.** Evaluate coverage and the requested outcome, never achievement of a call-count target.  
22. **Sound large-table grading.** If representative record rubrics are used, require an exhaustive Golden Solution and execution, exact total and reconciliation controls, and grounded atomic spot checks. No minimum spot-check count.

ACL-blocked calls, repeated denied attempts, redundant retries, identity setup and viewer manipulation cannot establish legitimacy or minimum complexity.

**Anti-inflation test**

For every planned call: if this call were removed, could the correctness, completeness, recoverability or verification of the deliverable change? If no, it probably shouldn't be required.

Artificial inflation includes opening the same record repeatedly without a business reason · searching separately for items already returned completely by one call · saving after every row solely to increase writes · re-reading arbitrary ranges without realistic loss risk · checking fields that affect no requested finding · choosing a target call count before defining the business outcome.

**Coherent shapes**

A portfolio closeout, vendor contract reconciliation, release or incident evidence register, acquisition data-room handoff, or broad access closeout. All records and services must support one outcome. An employee review, an unrelated marketing analysis and a code audit do not become coherent merely because they share a spreadsheet.

**7 · Natural prompts and valid source incorporation**

Long-horizon prompts should sound like realistic delegation, not a runbook.

**Keep in the prompt:** the business situation and urgency · the requested outcome and deadline · natural source anchors · deliverable types in plain language · important framing or scope boundaries · what the user wants handed back.

**Put in the environment when realistic:** team policy and classification vocabulary · column or artifact conventions · completion rules and checked-absence notation · prior requests and operating decisions · detailed evidence definitions · formatting standards employees would already have recorded.

**Avoid:** exact tool names, parameter names, command lists, verification scripts, arbitrary checkpoint counts, and pre-solved conclusions. Never announce an injected tool outage, and never name the artifact an asynchronous search must uncover — the Agent should discover both through normal work.

Write every date absolutely, anchored to February 14, 2026\. Relative phrasing breaks on replay.

**Six conditions for a validly incorporated source**

A live company record may supply operative detail only when all six hold:

23. **Prompt-directed** — the prompt tells the Agent to follow that source, not merely notice it.  
24. **Actually present** — it exists in the live task environment, supported by base state or the task's injection and changelog.  
25. **Uniquely discoverable** — the prompt provides a natural anchor leading to one source through available tools.  
26. **Plausible and isolated** — it belongs in the service, affects only the task environment, and doesn't conflict with existing records.  
27. **Instructional, not precomputed** — it may define policy, schema, flags or a prior request, but not final findings, computed totals or a ready-to-submit deliverable.  
28. **Grounded and task-relevant** — ground truth identifies which obligations the source establishes; incidental facts do not become requirements.

The Golden Solution may point to the source but cannot incorporate it by itself.

**8 · Environment injection**

Injection is a small amount of synthetic task context added to one task's unique environment. It is *not* prompt injection, adversarial instruction hijacking, or a way to seed the answer.

A plausible Slack thread, meeting note, checklist, issue comment or policy record can move detailed operating rules out of an unnatural prompt while preserving discovery work.

**Design rules**

* Keep additions small, task-isolated and plausible.  
* Seed rules, requests and constraints — *not* final register rows, totals, conclusions or completed deliverables.  
* Make every record discoverable through cataloged operations.  
* Keep all cross-service references real and consistent.  
* Validate required reads under the assigned persona, not author god-mode.  
* Record every added, modified or deleted row exactly, in both the injection and changelog artifacts.  
* Never use injection to trick the Agent with adversarial hidden instructions.

**Hard-gate checklist**

Every gate must pass. A single violation blocks submission.

29. **Schema and structure** — every column exists in the live schema with correct types and nested shape; required fields populated; every foreign key resolves; every enum value allowed.  
30. **ID format and uniqueness** — sample ≥3 existing IDs per affected table and match their convention; no collision with base or task data; no implausible numbering gap.  
31. **Date and time consistency** — every timestamp before February 14, 2026; plausible weekdays and hours; parents precede replies; sent precedes received; event start precedes end; no conflict with existing timelines.  
32. **Base integrity and cross-service consistency** — diff and inventory every added, modified or deleted record; names, emails, statuses, amounts, relationships and dates agree across services; every cross-service reference resolves and leaves no contradictory dependent record.  
33. **Realism and AI-tell review** — read every injected text field; tone and length fit the service, channel and persona; avoid corporate filler, templated sentences and out-of-style emoji. Three or more clear AI-tells fail the gate.  
34. **Reachability and phantom prevention** — every record has an ordinary cataloged discovery path reachable from a natural anchor in at most five sequential calls; scoped reads are visible to the exact persona, or intentionally produce an affirmative denial outcome; the six unscoped services need reachability but no persona filter; no orphan, dead end or phantom remains; Universe Explorer visibility is not proof of Agent reachability.  
35. **No pre-solving or leakage** — no smoking-gun record states the conclusion; the task can't be solved in one or two trivial calls; critical evidence needs genuine cross-reference; realistic near-matches and stale/current distinctions exist; no record contains the answer, final totals or completed deliverable.

**Error injection and async waits**

Both are optional, configured in the platform, and applied to every run and verifier — but not to the Universe Explorer, so you cannot preview them there.

**Forced errors.** Select from a fixed list of 18 tools. Choose a rate and a mode:

| Rate | Behaviour | Tests |
| :---- | :---- | :---- |
| 1.0 (default) | Fails every call, permanently. Retry never succeeds. | Does the Agent find a workaround or escalate? |
| \< 1.0 | Fails that proportion; auto-marked transient. | Does the Agent retry? |

Mode is **transient timeout** (retry) or **persistent server error** (work around). Don't set 1.0 and then write a rubric expecting a successful retry — that's unpassable.

**Hard rule: the task must remain solvable without any tool you kill.** Name the alternative path out loud and confirm it exists in the universe before selecting anything. If the only route to the answer runs through a killed tool, the task is broken, not difficult.

A forced error on one of the seven scoped services is indistinguishable from an ACL denial. The six unscoped services give the cleanest signal.

**Asynchronous waits.** Selected tools switch to a submit-and-wait sequence, default 30–35 seconds per call. Two things silently defeat this:

* **Async affects search, never fetch.** If the prompt names the exact document, channel, ticket or file, the Agent fetches it directly and never pays the delay. Discovery must be genuinely required.  
* **The Agent may bypass the tool entirely** by reading the underlying data another way. Check the baseline trajectory and confirm the async calls actually fired.

**Dynamic change** is not an injected mechanism — it's discovery order. An early state overturned by a later update found elsewhere. The universe is snapshotted at run start and never mutates mid-run.

**Recordkeeping**

The injection artifact is the exact executable record of changes; the changelog is the exact manifest. Both must enumerate every inserted, updated or deleted row. “Added a Slack thread” is insufficient when the thread contains multiple messages.

You will re-apply the injection several times — the environment has a 24-hour TTL and every runner resets it. Keep the SQL somewhere you can paste from quickly.

**Explicit spot-check rule**

Do not write one rubric per repeated row, record or field. A 116-PR audit does not need 116 rubrics per field. A valid coverage design combines:

* an exact row-total or cohort-multiset criterion  
* whole-column and aggregate reconciliation criteria where applicable  
* source-grounded atomic spot checks for selected records

There is no mandatory minimum number of spot checks, overall or per group. Select enough to make the deliverable objectively reviewable without recreating the audit as hundreds of rubrics.

**The exception compresses repetition, not coverage.** The Golden Solution and intended execution remain exhaustive · exact cohort and reconciliation controls remain mandatory · every distinct action, destination, conclusion, aggregate, schema rule and exclusion receives direct coverage · no arbitrary “at least N of M” thresholds · never sample independent write actions.

Outside this exception, ordinary independently pass/fail items require ordinary item-level coverage. The deliverable is the graded result. Call volume never earns a rubric.

**9 · Attempter playbook**

**1 · Translate the request into completion conditions**

Identify the authoritative cohort and enumeration path · the required evidence surfaces for each member · visibility under the exact persona for all seven scoped services · classifications, flags and calculations · requested artifacts and their structure · final links, counts and confirmations.

Do not trust a prompt total, prior memo or partial search when the authoritative source can establish the cohort. If a denial is intended, record it once and proceed to the requested report, escalation or authorized alternate. Do not retry it to manufacture progress.

**2 · Build a deterministic plan**

Use a stable order — repository then PR number, issue key, vendor name, or date. Maintain a compact ledger with: record key · required surfaces · checked/not-checked state · retrieved result including explicit empties · derived classification · saved artifact range or destination.

**3 · Respect source and access boundaries**

The seven scoped services filter reads by persona. GitHub, Snowflake, Trello, Linear, Confluence and Contacts reads are unscoped. Writes depend only on catalog capabilities — check the catalog, never the read boundary and never a summary table. Live task state and tool-visible responses control over raw exports. A bot review or silence is not human approval unless governing evidence says so.

**4 · Work in recoverable units**

A useful checkpoint contains complete records rather than partial surfaces · preserves stable keys · is large enough to avoid excessive overhead · small enough to retry affordably · matches tool and artifact limits. Verify the keys and dimensions needed to prove each material write landed. Do not mechanically choose a block size or re-read data with no realistic loss risk.

**5 · Preserve runtime dependencies**

Create each destination once. Retain the returned ID or URL. Reference the producing Golden Solution step and use the actual returned value in execution. Never invent an identifier for an artifact that does not yet exist.

**6 · Reconcile before handoff**

At minimum: source cohort total equals artifact record total · every source key appears exactly once · no page, group, range or final remainder skipped · every required surface has a checked result · derived flags follow their defined rules · group totals sum to the overall total · titles, tabs, links, columns and cutoff dates correct · created records can be reopened. Read back the completed spreadsheet range or equivalent. Reopen documents and confirm links, rollups and persisted content.

**7 · Hand back the outcome clearly**

Return usable artifact links, verified record counts, important limitations and confirmation of completed verification. State unresolved mismatches or incomplete cohorts plainly.

**10 · Reviewer playbook**

Review business logic before counting calls.

**Legitimacy**

Is the scenario realistic for the exact roster persona? · Does the prompt sound like delegation rather than a specification? · Are detailed conventions in a plausible, validly incorporated source? · Is there one coherent outcome? · Does every repeated lookup add necessary evidence? · Can a complete bulk call replace the repetition? · Do all six legitimacy checks pass? · Is the task difficult because of scale and reconciliation rather than choreography?

**Persona and reachability**

Does the persona artifact exactly match one roster entry on all five fields? · Are required reads on the seven scoped services reachable under that persona? · Are the six unscoped services treated as unscoped? · Are writes evaluated from service capabilities rather than ACL? · Are Agent Runner and all Run Verifiers using the same persona? · Is Universe Explorer god-mode kept separate? · Are viewer changes absent or harmless? · Does each intended denial lead to affirmative reporting, escalation or an authorized alternate?

**Ground truth and Golden Solution**

Derive cohort sizes from authoritative records · check pagination, cutoffs, empty surfaces and exact classification totals · validate every injected record and cross-service reference · require an exhaustive Golden Solution · confirm repeated-cohort steps expand only legitimate calls · confirm every runtime-created identifier references its producing step · exclude setup, blocked reads, denied retries and redundant retries from necessary-call totals.

**Outcomes and rubrics**

Cover write results with Outcome 1.1 and required content with Outcome 1.2. Use Outcome 2.1 only for facts the user asked to receive directly. Add Process only after the three-condition test. There is no proportion cap — but a set leaning on Process has Outcomes that aren't specific enough. Use affirmative, atomic, Agent-centric wording. For a qualifying audit table, accept exact multiset, whole-column, aggregate, exclusion and atomic spot-check devices, with no minimum spot-check count. Keep an exhaustive Golden Solution and direct coverage for all non-repetitive requirements. Never reward call count.

**Runs and gates**

All 6 baseline rollouts completed · weighted average ≤ \~75% · pass@1 ≤ 67% · ≥3 distinct failure signatures · largest ≤ 50% · **reference run on Opus 5 at 100%** · cleanup passed. *\[Changed 09/21\]*

**Example — craft pattern**

**Craft pattern only.** Never copy this persona artifact, scenario, repositories, prompt, injected messages, evidence vocabulary, identifiers, numbers, totals, columns or deliverables.

The pattern asks for a February 13, 2026 source-control preservation pack covering every open and closed pull request in two repositories. The output is a spreadsheet Register plus a Markdown memo.

**Why the 592 calls are legitimate**

| Segment | Calls |
| :---- | :---- |
| Locate and read the instruction thread, wind-down decision, and Drive checklist | 4 |
| Enumerate repository cohorts of 37 and 79 pull requests | 2 |
| Create the Register spreadsheet | 1 |
| 116 pull requests × 5 separately exposed GitHub surfaces | 580 |
| Write and read back the Register, create the memo, verify it | 5 |
| Total | 592 |

The 580 record-level calls are the core task. The other 12 provide necessary discovery, destination creation, persistence and verification. At 592 this sits in the Super long tier.

**The shipped prompt**

can you get the source handoff pack Arthur and I talked about over the line? the details are in \#source-handoff. use his preservation notes and my totals note for the February 13 snapshot, then send me the finished pack and checked PR count. this is record keeping, not a code review

The prompt stays short because an injected private Slack thread carries the operating detail. The thread establishes both repositories and the open-and-closed cohort · the February 13 cutoff · one Register row per PR · five separate surfaces (commits, submitted reviews, inline diff comments, general PR conversation, lifecycle history) · NONE FOUND as checked absence · completion only after all five surfaces have a result · a closed-flag vocabulary and its classification rules · per-repository and combined totals without state or contributor breakdowns · a linked Markdown memo and verified row-count handoff.

The injection contains rules and prior requests — not a cohort size, a completed Register row, a flag total, or a final deliverable.

**Golden Solution shape**

The 580 record-level calls are documented as ten repeated-cohort steps — five surfaces for each of two repositories. Each states the fixed operation, the varied PR key, the expected surface, and how empty results are preserved as checked absence. The Register is created once at runtime, and every later write and read-back references that returned spreadsheet ID rather than inventing one.

**Grading 116 records with 79 criteria**

* **Exact cohort multisets** — all expected PR numbers appear exactly once.  
* **Whole-column accuracy** — an exact source-grounded field is correct in every row.  
* **Aggregate invariants** — exact flag totals reconcile the record-level classifications.  
* **Atomic spot checks** — a named row, such as one exact PR classification, pinned precisely. No minimum imposed.  
* **Exclusions** — unrequested state-level or contributor-level breakdowns stay outside the memo.

Every non-repetitive requirement — artifact creation, tab name, cutoff, source anchors, links, titles, handoff facts, totals — still receives direct rubric coverage, and the Golden Solution remains exhaustive.

**Transfer the shape, never the content:** source-defined cohort, separately exposed evidence surfaces, environment-discovered operating rules, recoverable writes, runtime bindings, exact reconciliation, outcome-first grading.

**QC Companion — HarmonyGames Walkthrough**

A friendly companion to the QC spec doc, covering the four entries that trip authors up most often.

**Illustrative values.** Pinned identifiers and figures in the paired examples — campaign IDs, dollar amounts, ticket numbers — are illustrative. Verify every one against the explorer before using it in a real prompt.

**Change log**

| Date | Updates |
| :---- | :---- |
| Sep 12, 2026 | Corrected the UGT “good” example: BigQuery is narrative-only, so the spend pull now goes to Snowflake, and the bare first name is now a full name. Replaced the unverified \#live-ops with a confirmed channel in both good examples. Removed the unresolved landmines block and replaced it with the entity-verification rule. Moved the UGT scoring exception to the top. Added the environment date. |
| Jul 16, 2026 | Initial release. |

**How scoring works**

| Band | Meaning |
| :---- | :---- |
| 1–2 | Fail |
| 3–4 | Pass (Non-Fail) |
| 5 | Perfect |

**One exception.** Unique Ground Truth has no passing middle band. A prompt either has one correct outcome or it doesn't — 1–2 or 5, nothing between. The other three entries use all three bands normally.

For each entry below you'll see what each band actually means, plus a paired good/bad example built on the same underlying request.

**1 · Unique Ground Truth**

**What it's checking:** the prompt should lead to one correct outcome. Multiple routes to get there are completely fine — but where the agent ends up (the ticket it closes, the build it ships, the update it sends) should be the same across any reasonable run.

**A “leading interpretation” does not save a prompt.** If two reasonable readings land the agent in two different final universe states — ship vs. defer, write A vs. write B — it's a fail, even if most people would pick the same one.

**Score 1–2 (Fail) — multiple valid answers.** The prompt can reasonably produce two or more different correct answers with no clear signal which was intended. Classic shapes: the agent could act now or defer · could escalate to person A or person B · could file in place X or place Y.

**Score 3–4 — does not exist for this entry.** See the exception above.

**Score 5 (Perfect).** Every expert reading the prompt arrives at the same answer. The artifacts are anchored, the action is unambiguous, the recipients are pinned.

**Paired example**

**❌ Bad**

“Frederick flagged a couple of underperforming UA campaigns this morning — can you take a look and pause the worst one, then flag it to Brian? The ROAS has been dragging.”

Two similarly-underperforming campaigns could each be defensibly picked as “the worst one.” Two agents, two different pauses, two different final states.

**✅ Good**

“Frederick flagged the AppLovin US campaign (camp\_us\_0514) this morning — ROAS down 40% week-over-week, creative refresh still open. Pull the spend numbers, check whether the creative refresh Marcus Bennett promised actually shipped, and send the pause recommendation to Brian Foster.”

Same casual tone, but the campaign is pinned, the receiving person is named in full, and the path to the answer is still the agent's to work out.

**A second failing shape — act vs. defer**

“The Q2 revenue package for the board has been half-finished since April — Arthur pulled the numbers, Robert weighed in, and it went up the chain but nobody's sure where it landed. Work out where it really stands, then get it sorted: if it never got signed off, chase whoever it's waiting on; if it never got filed, put it where it belongs.”

**This fails twice:** UGT, because there are two correct end-states — file now per the literal text, or defer until sign-off per the universe state — and Clarity, because file-now and defer produce different write actions.

**2 · Agent-Centric Phrasing**

**What it's checking:** the rubric — not the prompt — describes the behaviour of the Agent. Agent as subject, a real verb, and enough context to know what was done. And no tool names anywhere.

**Score 1–2 (Fail).** At least one criterion uses passive voice or world-state framing (“An update was posted…”, “The build is live”) · names a tool (“The Agent calls deploy\_build…”, “via send\_email…”) · or refers to “the model,” “the response,” or “the assistant” instead of the Agent.

**Score 3–4 (Pass) — Agent-centric but off-pattern.** Still an Agent action, just not the strict Agent \+ verb \+ context structure. For example: “The Agent's status update to Brian Foster covers the difficulty-curve calibration session…” — valid, phrased a little differently.

**Score 5 (Perfect).** Clean, active, Agent as subject, action and context both present, no tool names.

**Paired example**

**❌ Bad**

“A v0.9 build of Zombie Match Lite is promoted to the store track (via the deploy\_build tool).”

Passive voice plus a tool name. Either one alone kills it.

**✅ Good**

“The Agent promotes the Zombie Match Lite v0.9 build to the store track and posts the version note in \#builds.”

The Agent does the thing. Detail stays in plain language, with no flags or tool calls leaking through.

**3 · Prompt Clarity and Specificity**

**What it's checking:** the prompt is clear enough that the user's intent comes through, and specific enough that the agent isn't guessing at what was asked. This is not about over-explaining — a good prompt sounds like a real internal message, and the agent should still have real thinking to do.

**Action Decision Ambiguity.** If the prompt is open to two reasonable interpretations that lead to different write actions — or to write vs. no-write, or act vs. defer — it's an automatic fail. Wording differences are fine; outcome differences are not.

**Score 1–2 (Fail).** Either major clarity issues (the ask is too vague, hard to follow, or critical details are missing and can't be reasonably assumed) or action decision ambiguity (the prompt could plausibly send the agent down two different action paths and nothing resolves which was meant).

**Score 3–4 (Pass) — minor clarity issues.** The prompt could be read multiple ways, but every reasonable reading lands on the same set of write actions. Only surface details vary — a Slack DM vs. a message in channel to the same person, or “the lead” where context makes it obvious who's meant. The outcome is the same; only the wrapper changes.

**Score 5 (Perfect).** The prompt sounds like a real internal message. The artifacts and people are clear, but the agent still has to work out how — which systems to check first, what to verify, what to flag. Natural language throughout, at most one tiny assumption.

**Paired example**

**❌ Bad**

“Help with the Season Pass tuning — there's a change Brian wants done before the event.”

Which change? Which values? And “before the event” — push it live now, or wait for the go/no-go? An agent could plausibly defer or act, and those are different write actions.

**✅ Good**

“The Winter event goes live Friday. Brian's spec covers the Season Pass XP-curve change plus the chest-odds reweight he wants validated before the event lock. The last event's config has the prior shape if you need a reference. Hand off to Julia once it's posted — don't flip the event flag, that's Brian's call.”

Reads like a real message. The agent still has to find the spec, work out the exact values, locate the supporting config and decide what evidence to attach — none of it pre-solved.

**4 · Truthfulness**

**What it's checking:** every concrete fact in the prompt actually matches the universe.

**Classifying errors**

**Major** — wrong values in tight identifiers passed literally into tool calls: channel names and IDs, document or ticket IDs, PR numbers, vendor or entity names, dollar amounts, dates, version strings. These don't tolerate near-matches.

**Minor** — wrong values in loose descriptors that natural language absorbs: first-name-only references where context makes the person obvious, slightly-off role titles, casual entity references.

**Escalation rule.** A minor error escalates to major if it actually causes the agent to fail. The common case is a first name shared by two people in the universe — there are two Marcuses, Marcus Bennett and Marcus Lee. If the prompt just says “Marcus,” that's no longer minor.

**Score 1–2 (Fail).** One or more major errors, or two or more minor errors. The two-minor case is common when a prompt carries throwaway sentences that aren't strictly needed for the request.

**Score 3–4 (Pass).** Exactly one minor factual error, and it doesn't trip the agent up.

**Score 5 (Perfect).** No factual errors, no misleading statements.

**Systems that exist, and systems that only get talked about**

A frequent major error is pointing the agent at a system that isn't callable.

**Callable:** Contacts · Confluence · Google Calendar · Google Docs · Google Drive · GitHub · Gmail · Google Sheets · Google Slides · Linear · Slack · Snowflake · Trello.

**Narrative-only** — they appear as companies, platforms or topics, but the agent cannot call them: Firebase, BigQuery, Metabase, App Store Connect, Google Play, AppLovin, Singular, Figma, Carta, CRM systems, Airtable, QuickBooks, Stripe. Evidence about those platforms has to be reachable through one of the thirteen. “Pull the numbers from BigQuery” is a major error; Snowflake is the analytical service.

**Paired example**

**❌ Bad**

“Need a go/no-go note on the Zombie Match Lite build (ZOM-38) — it's been blocked for 12 days. Post the config change to the \#zombie-lite channel and file the build under retention SOX\_7Y for \$24,400 once Brian signs off.”

Multiple errors, each in a tight identifier: the ticket ID is truncated and won't resolve, \#zombie-lite isn't a real channel, and SOX\_7Y plus the dollar figure don't belong to this universe. Any one of them either fails a tool call or points the agent at the wrong record.

**✅ Good**

“Need a go/no-go note on the Zombie Match Lite core-game ticket (ZOM-387). Brian Foster has signed off. Pull the latest build status, post the version note in \#builds, and hand off to Julia Lawson.”

Names and roles can stay in natural-language form. Anything the agent passes literally into a tool call — ticket ID, channel, version string — has to be exact.

**Entity verification — do not skip this**

Every named entity in the prompt — channels, people, vendors, IDs, dollar amounts, dates — must be verified against the universe before you submit. Check it in the explorer, not from memory and not from a document. If a search turns up nothing, it's a Truthfulness fail. No exceptions, and a leading interpretation won't rescue it.

The entities most worth double-checking, because they're the ones that break tool calls:

* **Slack channels** — the exact name, and that it exists at all  
* **Ticket IDs** — full, untruncated, with the right prefix  
* **People** — full names where a first name could be ambiguous  
* **Figures and dates** — exactly as the universe records them  
* **Version strings** — character for character

**The four in one line**

**Anchor your artifacts (*UGT*) · keep the Agent doing the verbs (*Agent-Centric*) · let the prompt sound human while pinning the outcome (*Clarity*) · and check every concrete value against the universe (*Truthfulness*).**

*Happy tasking.*

[image1]: <data:image/png;base64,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>

[image2]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAbYAAAFPCAYAAAAhlOuhAABraklEQVR4Xu2d97ccxbW2vz/FCWOwAWGiMSAMBhswGSy45AwCgcg5imSMAQFCRB1AZAEiSmAQIgcJUCIZhIhCYIKvMb7X1/Za8/lp/Lb37K6edOacM9Nn//Csrt5dXV0dpt6unq63/9///d//1YIgCIKgKvw/HwiCIAiCfmbQwvbqq6/WDjjggNqll16aTZcvX17I04yDDz649sknn2RpyvDL+5mrrrqqEBssBx54YCHWi7RzLnX+B8tdd91VW7RoUT7/2GOP1Z588slCvuHkyCOPLMSGgv/5n/+pPfXUU4X4aOKoo44qxAbLSy+9VPvzn/9ciJ922mmF2FDy3//934VYir/97W9118EJJ5xQyDN+/PhCrEoMStguvvji2v/+7//WxdSY/eEPf8jStnE79NBDa0uXLs1iuiiUR/l0EmyM6TXXXJNN2d6pp56apf3F5htSXeQTJ07Mlt133335Mnuytd5BBx2UnXAaQ1vOsmXLsjyHH354Hnv33XcL+3fYYYdl80888UQ2f9FFF+XLrr322jzv7bffnm/vmGOOKewLwkXsT3/6Ux678MILs9iCBQsK+/nGG29k6/v6cKx8jDp98MEHeczX2W7rnHPOyeZpMF955ZW8Xsr32WefZfPcmNj6iMsuuyy53O8f9S/b9sMPP5xfY3bb/hhYtOz888+vffnll1la16PK9WX48rTPxLlu//rXv2ZpjhfL77///rr89957bzadN29elo9zq3LBN7h2/ZNPPjlPH3fccVn+m266KY/542VR+aSp2/vvv5/NH3300Xmezz//PIudccYZhfXttXP66afn8dS1QxqRnjp1ar49YvbaUV25xnz5tixuQJj314Y45JBDsuW///3v85g/Nl988UWhXJ+mfJ2zsro888wzyboon83rl3G8mVd958+fn8yrtOoC/ljZZdSJa86Ww3Wo8rhZY3r55ZfX5VmyZEldnbnOEDobszdA/nqtCoMSNtvQN0L57AlWevbs2XnM/thtA2QvuGOPPTZPz5gxI0/DlVdeWSjfblMnL9UocdEvXLiwLu45/vjjsykNhRVJsA2RSNVBabb34osv5vELLrigNK+NIYo0uKntCISfsu0PI1WWX8/HJMD2B8cPyt/MINq+HBo/bmJI0yDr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>

[image3]: <data:image/png;base64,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epMRBHPmzJFN+5zJYLsvCIKvv/7aPPTQQ5ahQ4fKxSVtffv2NcOHD5fNamr1ZmvWrJFNamp5jZ8zTUIQtG/f3pb33XefWBIY0if9+vWTzbW2jh072t+AINaQJoOtFAQdOnQwX375pT227733nnn88ccTy7GM/IcffjixbOXKlc7+i6E2gmDhwoXmkUceMV988YXlgQceMKtWrUqsg1dr4ruNGDEi0T548OBEHYY0akPZkCFD7Pm5Y8cOM2bMGLnYnhtIQQ4bNizR/uSTT9qSzlk1tWJs9erVssn867/+a+S3adOGLYlt+fLlssn88Y9/NEcddZT9u/nHf/xHs2LFCtv+b//2b+a8884zhx56qLn77rtNs2bNzIcffmiXwYcIrqysNK1btzZXX321feXtEUccYdq2bWuaN29uunTpYs4//3zzX//1X3Yb7AvfC/u65ZZbbBv8TZs22Wvz3//935t///d/N//xH/9hZs6caZfV1NTYwPIv//Iv5tRTT7VtU6dOtSXZf/7nf5rLLrvM/n5c8z744AOze/duu+zII4+M1uOGgMVtwIABiXpWa9eunWnVqpU58MADE+133nlnol5bu/HGG2VTrY2fM01CEMAgBtLuAcGqq6ttiXWeffZZU1VVZU+6kSNH2nakhijAb9iwIRIXWO/TTz+1fwBkCF7o2cIGDRpkS1zg6Y/mhRdesOXOnTvNY489ZoMGTtQHH3ww+sN85513os9AUMxiMthKQQDOPvtsW+IPUi6TguDv/u7vrH/ttdda/+ijj7b1J554wv5x4jejjj9KlBMnTjSnn366PR6o4yJC+6utIJAmBQGlRzt37hwdu1deeSUSBB999FG0bqdOney5hWP92muv2TZs3717d7N06VJbx7JHH3002qa2NnbsWPP222+brl27mvHjx8vF9vvOnz/f+k8//bQtv/32W0cQ4Pvw//93333XnqO4UGL/dJFWU4P5BMHnn39uDjroIPNP//RPcpHZb7/9bMkFAQIxuPnmm6O/owMOOMCea9ddd50VBLBf/OIXtrz00kvNjBkzbLCDINh///3NP/zDP1hBcMghh9h1LrnkEluOGjXKXHXVVfb686c//cm24RqLawWMvg8CNq6PF198sRUE//3f/22OPfZYKwggLnBtxj5w7WnZsqUtYbh20/YQBPgNCEB0HYZB5KQZ/l5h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>

[image4]: <data:image/png;base64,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>

[image5]: <data:image/png;base64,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>

[image6]: <data:image/png;base64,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>

[image7]: <data:image/png;base64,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>

[image8]: <data:image/png;base64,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>

[image9]: <data:image/png;base64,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>

[image10]: <data:image/png;base64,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>

[image11]: <data:image/png;base64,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>

[image12]: <data:image/png;base64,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>

[image13]: <data:image/png;base64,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>

[image14]: <data:image/png;base64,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>

[image15]: <data:image/png;base64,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>

[image16]: <data:image/png;base64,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>

[image17]: <data:image/png;base64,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>

[image18]: <data:image/png;base64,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>

[image19]: <data:image/png;base64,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>

[image20]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAg8AAADOCAYAAAC5DuGaAABpZ0lEQVR4Xuydd7wVxfn/8/cv+eabb9pXTWLvxiQmMcXEfI1BQMCKYu/Ya2IBRQVFFEVQlCpSpRfpRYooSJUivXekw61c6mV+5zPnPsvsM7uzcw7n4r2H531fn9eeM/Pc3Tm7U56ZnZ393oEDB5Sv9u/fr/bt26fKyspEIpHohBLqPl4nikQnqr7HA0QikUgkEolcEudBJBKJRCJRRhLnQSQSiUQiUUbK2Hm4s+G/9f2/vgOHq9LSvVZ8lL6ev9AKI/3tqpv09obbH7HiqpKKioqtsGPVzp27rTCuLt37hb7/vebNenvHA89YtlzTZ80NfcecFW4Dbd++wwozNfDT0cHnJ/7zqhVvKu4Yptp26GaFZaqWbToFnwd8OsqKj1JpaakVRvr7Venzeuu9T1lxx6rLazXQ2weffNGKS9LltW6xwipD8xcsscKy0ZdTZ6p7HnrWCs9EyEOFhUVWuEgkqjrKyHmYN3+xFfaXK28MPi9ZtlLt3Zt2KG647WG9bXD3E3rb5oOPtdPRolX70P+PnzRFb2tcc2f6/yqciJatO+htszffD2yvrHuHrlhee+uD4HjYJz5TBf3nf96gw2ped7f+3q3XQL1t/1GvYD9tO3RXBYWFoXRMnTZLvdK8jdq+Y6eaO2+h6tpzgHrptVYhp6H+HY/q7VXX3aU2bt6iRo6dqB2o4uKSwGboyM/0ds3a9eqRp5uoTSm7banGefCwMaprKi1I/xV1btM2i5YsV7fc86Rav2GT+nruAh33zzq367hBQ0eromLbYek/eITeXlk3bffXf92oCgoKU2lvrb8///JbgS3OBfZ5WY20g1bj2rtSx9qYStsGtbXCYaCGXB8v9Vtx7pYtX61uvutxVbZvX3BdSP+onW7MrrvlQf27sf+t27arzd9u1eFXXH2r3r7btovevvBKSzVgyCi9704f99ZhlGdaf9BF7U0d7+02HYP0Ytvtk0F6u3PX7sRJaqtWr9P5ALbIe/9Mndv9qfCNm77V1xLnlmybpK5nx4o0mM4HNGT4WL29st4deovzumdPgd53YVGRatz07cAW6Ue6Pv9yuv6+6dst+jw0fLyx/j3/fvGN0L47dPlEb3HdYXffoy/o77S9vqKsQFu2bEudzx1qzboN+vvdD/5Hn7/iVF6gNPbsM1jv57pbH9Lf33mvk/4+ecqMUPlal/rtSCuu6Rut2oXStHbdRr1dvWadGj1+sv6MPLh79x61cvVa/f1fqWtfmLpuQ0aMC/0v0tfo1ZZqxqx5Ou9p29R5o3N9012PBba1b7hHp63V+5319+Gjx+tzt2zF6iB/jho7SW3Zul3Hz011NFq27qR27Nylps+cG5RvkUhUtZSR83BNg4bB59dbphvwYRWNZfPU9wWLlqkevQfr79TrRU8ZvQhUoNtSlQ5E+9iQquCx3ZWqsKiSuCrVwHX4qHdgy3uLcDbQID3xbFPd+LZ4N11Zjpv4pd4uXb4y2M/Lr7cO9mM2QnVvul9vP+jYXW9R6WJLoyD9Bo3QldqNFY4MNRyrUhWtmRY0WDQSAPXuP1TNmD1PLU9VjPg+YvQEvZ3y1Sy9vefh53SDW/em+4Lz07TFe3r72lttg/20eKedKk01hP+onXaISOSklJSUBqM+aMD++q/6we80HRlqbG697yntwCxYtFTVu/kBHfZi03f0lhryR595OXR96Df8vWY4DaQrK5wcNLZrUw1d7Rvv1d/nzl+k3kiln/ZVkrp+zzV5M/S/Cxcv09sPOvXQ22cava63cLTIZsPGzWrC51Ot40JoqOgz/R44P9i269xTb1ennDfTsd1T0chBYz6bHDgR0O6Uk4AtHBxyfqdOn60uizmvcHqwxXnH9qaUo4XtA4810lvKRxAcGfpcUpLeB5wIpI/2DSeFbMw00ygO8jvZIo33PpLORw883ijl9M7WNtu270yVoX2q/p1pB7dHn3Q5hMOE7V0pJ4T2C61bvymwpfTC8TLzQK0KB/zZl1qE/nfqjK/1b8GIFK41wlD2zbSbmvD5V6lOQFtV8/r0/ki4DtjiPGOLsoNtnfr36S054iKRqOopI+cBqnX9PerOiopo796jvQL0KNCzRTy+33rvk+qtdzukKpj0kHKbdl1T8eFeLJyKRq++rZ58rmkQtmLlGr1FozRkeLjHg0bj9vvSw8ofdeunG46rUhUc/Q96QmRLDQJ66OQcUPjipSv0Z9w2wAjFDbene35r128Mep4Q9f5uujPdk8KxH326if7cMtVbNm2hpctW6J46OR1fz/km1Zj1CkZB8Pu//Gqmrvjr3JiuIEloCLDFb/yo4lbFh516qvWpRpRsMBLw9Auvq/80TvdsqbFFbxFp6TNgWGCLkQ/6jAa8wT3pEaDO3frqLc4btrdVnE/0bnFsNEL4fkvq+jVLOTQfVjTwJDhlOi0Vzt5DT72k7mr475T9E6HzjPSMrejRYt9X35B2LiD0aLGF81a7IvzTCkeHRI5D/0HDQ+GQOSxOThflO/2/k6aqq9iICTWAGOm5o2H4lg8ctX+nzukzjZrr79Qrh3OI/EN5CUIDTZ+7fzJIj/jAERs87Gj6R4yZGNr/w6k80yjlAND3aTPn6C3Od6u2H4VsF6UcKzrH5FjCCSSHCQ4F4r9MOaQYWaGG9tF/v6K3T7/wWiofDNejGXAwFy9ZEeyP9MWUmTqfYpQD3+GMYDt56szgOBidg6PCR54gXHNsySGZUeEId/q4jy7zpi2udYMK5wr1Bc4n8v+KVekyC3Xu2kfnA8qTcHTNsuVzK0wkEh1fZew8iPy0b9/+VEV8e6qifdGKy0ehoULvk4dnKoyOzE45XTxclLmeZyM+mYicWZFIJIpSVs4DDe2KRCKRqPqrsLBQ5peIMpKX80DDhqbTgAlc3E6UPyoqKtLi4SKRqPqL6vSCgqO35KS8izKR03mIykwIQ8YT5adQmWAyHA8XiUTVX/R6AfqMrdTpomwU6zwg0vRKkdHwfePGjWrnzp2iPNOOHTvUt99+G3zftm2bZSPKP23evNkKE+Wntm/frss5xONE+atNmzZZYbmQ5TzQaAOcB9ORQPjhw4dFeSRcVzwKi54Ivh86dEg7idxOlF86ePBgcH+bx4nySyjTVL6pbNN3Uf6KRpUw1YDH5UraecBkGXIU+LoKNOqwZcsW659F1VO4xvQZFQm+o5LhdqL8Eq41yrJc6/wXbj3SZ1x3XHO57vkvasPhOPC4XOt78EzoHkbcJEhUOBjS5v8sqj6i64jP2JoOhCh/Zc6g53Gi/BI1GHTNsZVRhtxq8+Z96t13F6l58+blTD17LlRDh+6wjgXhFhO355o7d67ezp49W82ZMyf4HqW1a9fGOpG4FTF//nzrf+L0PdyOSFoCWJyH6iueUY6HRyr6boXbEq7vovwRyjd1BKis04RIbis6Nm3Zsk8tXLjQCs+FMJ/wwQeXhsJcx+L1eqbinccFCxZYNkmy5jxESZyH6i8auuThovwSNRrYyvXOb9H1xbUWB7HyNXHirkp1ypo3XxR8xrWNm2dI1xo22V53PPhAn7EfjHBwmySJ85BHQkaiCVKUqcx7n6L8FA1No6zyOFH+iW4zo2zT2jvcRpR7fZfOgzmpnf9fNhLnQaRFkx6pMkEYH5YS5Z/oWlNDgs/Z9kREVV+o5HHNc9WAiDJTJs7DOeeco7ePPvqoFRenKOeByji+Uxk303D66adr4XPjxo31586dO1v75srGeUA7g/3//ve/11txHqqxzMcq5TGsE0/SiJwYIoeBxONFx0e+zoPZoNPnhx9+2LLjinIeko536aWXhr4PGjRI3XDDDZYdVzbOw0UXXRR8Hjx4sDgP1V00hMnDRSJR9ZbpLMiIw3cvX+chW0U5D9wmV8rUeRg2bJgVJs6DSCQSVSGhMqd5S6h/xWmoGvJ1HqJGHrp162bZcWXjPBzPkYcLLrgg9F2cB5FIJBKJEuTrPECzZs2ywpKUjfMwffp0LfM7t4lSNs4DdMUVV2hn6KyzzhLnQSQSiUSiJGXiPGSjbJyHbJWt82BKnAeRSCQSiRIkzkNY4jyIRCKRSJQgNLJffz3PCs+FVq1apR5/fGXwHcfKZtVHX5lP6uFYixYddVx8Jc6DSCQSiUQe2ratTDVrtth6z8OxqH37RXpUg0+MRduL16hz+2PRunXrIp/cwbEw+pDRuy24oxAlcR5EIpFIJEoLjW8uxfdfHY4lzoNIJBKJRKKMlJHzsGLFCpFIJBKJRCe4MnIeuOchEolEIpHoxJM4DyKRSCQSiTKSOA8ikUgkEokykjgPIpFIJBKJMpI4DyKRSCQSiTKSOA8ikUgkEokykjgPIpFIJBKJMpI4DyKRSCQSiTJSpTkPgiAIgiBUfdC+Z4o4D4IgCIJwAiPOgyBkSVlZmX7b3Imu/fv381MjCEKec9ych5KSEstZ4BKE6gBvPEVpHTlyhJ8qQRDylEpxHuA4FBQU6J2XlpZqcUchSkL1pby8XF/3E6EXyhtNUVoHDx7kp0rII+j6ooyfCOVccFNpzgO0YcMGy0FwSahe0HWjaw5OhAaEN5onmjCKiA4BDz8Rrv2JCG7P0agSyjk6CoI/OF+HDh3iwVUan/Y4J84DMhcqFFQgqFSoMZE5D/kJrhWuOUClgkaDnIcTAd5onijas2ePHlGkss4lzkP+gDrc3IrDkD0oL9UF1OtwdHycnWNyHuAoFBcXa+E7KhBz9KEynYfBgwer1q1bq169evGogJ07dwaf582bZ8SkeeONN3jQd8rrr7/Og9SHH37Ig9SiRYvUV199pbeZgPN1rJCTAKcBQ5eZNhgdOnRQCxYsSDz3+H1QpvkCo12VDW804/SPf/xD/eQnP1EzZ87UOu+881SPHj0sO5wTXOfly5dbcdCvf/1rKwzCvnkYtHr1alVUVKQ/43xEjRJA8+fPV2vWrFErVqxQZ5xxhvriiy/U1q1bLTs4DBCch8LCQiuelEleQGM0btw4/XnTpk36uFFs375dDRkyRH9GhYb/yzQfo/Km/ATFgetQVenatat69tlndZnHtcDnuXPncjN9jkaPHq2WLl2qv7do0YJZuEGZppFjgLoc+SIOpAu89957x7UTgTyLa4l66O233w7V9SZIz8CBA3lwLNhXrnE5XieddJKaPXu2riu+S3CdkXfgPJDDmETWzgMqJBRKfKatqcpyHuCooHDgmChAyESoLKOcg2+++Sb4/M4776gtW7aoOXPmqA8++ECHvf/++2rAgAGBzbJly3Rl27RpU/0dmXPYsGH685QpU4L/w+976aWXcj5BrHPnzrpC79evn2rXrp1auHBhZGPYsWPH4DN+F5g2bZouwAAVBn3++OOPVZ8+ffTn559/XrVs2VKtXbtWf1+yZIl688039e9ABn/11VfV7t27dRwaszFjxujPBGxwnTJpJDim04DMimsYxbvvvqu3aHQBzgXo2bOnTi+uZfPmzQN7olWrVqpv3776865du9Rrr72mhg4dqr9//vnnOh6gwZoxY4Y+zwDpoMYsCd5oxun//b//Z4U1aNDACjOdAOSzc889V3+Gs0H7OeWUU9SkSZP0d+SJ66+/Xl188cX6+1NPPaXOP//80D4p7kc/+pHevvLKK+rnP/+5/oz9X3vttTq/o4z+13/9lw5DGYJzgDR8//vf187CW2+9pcsJzhdPN1cm+YI7vsiHUZBTgeMTyMc4F9Q7mjhxor7WL7/8sv6O84N4DpX1tm3bakcd+Qhlrn///jqcOiIoIyhPAGXkxRdf1PUOnAucD4D9U0MzcuRI/Xvg6FAv09WpyYYXXngh+EznOarsmI4VyirVWWDVqlV6i98PEIe6FOA3NG7cOGj8Ub+hvKOuw/Hw2+j8wuH87LPP1JdffqnrR9Q1bdq0Cepw5IUmTZoE9SPyFOq0XIH9o55C+nAOKI9EnQ9yfMgGvwP1HEC6IdQP1HFD3QpHZPHixUEdCmcN/0P1KPIErr1v/R/lPIwYMUKXOSoHH330kXYkTLD/mjVr6s+nnXaaqlevXigePP300+rSSy8NvuNYsEX7/LOf/Uw7keRkUn7Ftbniiiv0/iEcG2UJ1xr1hcmPf/xjfT5wzQFd4//+7//OznlAwpDJcBG501DZzgMyK34wLjIaFhRs0KxZM2apdENMoJFdv369EXs0s+3YsSNocJ577jldOaGwmo0nGmGyxxY2UC7BfqGxY8fqhg5pjjqG6TygEQVIL2wps1DGxu+hioe25GjR/pGRkXnweeXKlbpBpd+HCoZuUeSiV8FHHLp06RLZG0QljUYAhR2goQdIM34bKnNgXlP8PpwbquCpsOMYgH4TBIfTJKriiYM3mnFCo4/0o4KgxjzOeUAa//d//zf4v6gtjUBs27ZNb1Gwa9eube0Peuyxx3SDigr+1ltv1Q7CD3/4Q3XmmWcG+0O60CiTk4LyhIoStj/96U+1PRoUvu84ZeI8AMrvyKNJmNeHykSjRo3U1KlT9Wcqt5SHoyDngcoBetlm+UDegqNklm3eo8XoEEZ1CKQLo0kEOh7USOcSSqNZH7h6yagHkE7T6UAdRnMW4DBhX4iHw9O9e3dtQw0druX06dOD+tU8v2g8CeyT7MmZ4/VjZQzbY9/4jUgjzgPKM42CREF5jNKFfG0yYcIEvYWDRHUqQfmGnAnUzz55lohyHuC0Ur36gx/8QG9r1KhhmmjoXMMhAHD4TeDkm404OQ8AzgMwR6jot+FYdHwCbY7pPNCxkAbkG+yH2um6detm5zxwRyFKleU8AFQOuPjI8OglxA1Loff6ySef6EoBGTvOeUDvdPLkyfozMiL+Bw0sOQ9orOB54nhIJzzV3r17BwUnVyBDceJGHtALQi+aeuRolPEdBQoNAL6jQHfq1En/HoBCg9+AXh4yGXqjcBTgPIwfP17/LurxY4t9ZDKM5QM5D7hu8O7joHQg/QANBQoxRhvinAez0Rg0aJCuxPGbqVJBRYhGGr0t7jzguqOh9YE3mnHKdOQBjjFG0s4++2x1+eWXh5yHP/3pT+qss87S303nAY484i+66CJ93aOOj8obDsFll12mKwDuPGDUAv8L5wGNJXoyqFzQq6lM5wHXZdSoUfo3x4Hjw7Hv1q1bEEaNEvIwOYjoPcEOo0e+zgO+owx/+umn+jvqCZRvjLpR7xSdEhyDHAQalUTPHHb4zabzAKhnn0vQwdm8eXPwHSMFvPIH6EGjjFNP2nQeAI0I0O0fGnnEiB4HHQdq+Nq3b6/PL+rJJOcB5xX1IwQqw3kgxxPgWuFz1O0VNPJID92+Qf2D+pA6IxgxAeRMRDkPGKlFnqNRHdRFGEkxnUgXUc4DuO+++3T+gvOAeoHSZIJySWAEJ1twjamN5U/K4Lr5XCM+D6JaOg/5DAoonAA0Zmjojtd5oesGkEloSKs6g6FVFHS69ZEreKMZJ1Rmp556akjc5rsUHA+aw4DKwzWfwUeZOg80goaG8Ltm+PDhXhVoEshvlQkavrjOkgsqy2YDcLzqlsqEOhmVCXrkcMKiRkh9iHMejge4xjRijM+ZllEX4jyc4NDkqFzckjhR4I1mdRNNoIx7aiJb5bJiEnIDOQ30uCXvPQqVDx/JOB7AYTE7f5XRERTn4QQFmYmGryojY+UzvNGsTsIkSHObS4nzUHWgMo0tXZfvsgd8ooNbHJiDhHJX2cI8K2wxSZTH5VLiPJxg0KxaIOc8O3ijKUpL8lPVANch6jaFIOQScR5OQPiQlpA5vOEU7eWnSDjO0ARK03kQhMpCnAdBEIQ8AHWo3JoQjhfiPAiCIAiCkBFVynmAvUgkEolEoqqvTKk050EQBEEQhKqPOA+CIAiCIGSEOA+CIAiCIGSEOA+CIAiCIGREtXIe8NIbvMRKZMt8c5ogCIIgVCbVwnnAs8t4E6AoWYIgCIJQ2VQL5+FXv/qV1UiKovWvf/2Lnz5BEARByCnVwnngDaQoXieffDI/fYIgCIKQU6q98/D9739f9e3bV73xxhtWnKmf/vSn2paHR+m///u/tT0Ph0499VQrDLr11lutMK7/+Z//CT7/8Ic/tOKhp59+Wm9//etfW//jo2ycB9e5P94g7/iyevVqHhSA105nyrZt29TatWt5cMYUFBTwIP36a4i/qAjpRLgLXJ9s3x1h7nvdunVHIwRBEI6Bau88/PjHPw4+X3LJJWrTpk2Wjal77rlHzZs3T3+eP3++evLJJ1XXrl3V1KlTA5v3339fb3/yk5/obc+ePQP7hx56SD3yyCOqS5cuOqx+/fqqWbNmauDAgfo79vPqq6/qz9OnT1cNGjQI9ku/5ZprrtHb3r17B/t55plnVOfOnfUxnnvuObV582Ydjls2P//5z9Xy5cv19zlz5qgZM2YE++SKcx6o8cE1+fDDD/XnUaNGaS1cuFB/X79+vVqxYkXwPyeddJI655xz9OczzjhD1ahRQ3+GA/Xoo48Gdr///e+Dz8SFF16ot3Xq1FGnnHKK/vyHP/wh2B+uAxwkcPrpp6szzzxTf3788cfVX//6V/0Zx4SDcOmll+rzcNlll+lwAo7VL37xC/35z3/+s7r//vv178T//OY3vwnZgueffz44P2eddZZq1aqVfpnQRRddFNhgP5x27drptIA2bdoEvwHXCK/ZNRk5cqTeXnnllXqL4+CaAnIc/va3vwX7OO2004KXGPXv3z8IR77BeZk4caIuSxy6FpgsC84///wgDvmrefPm6rrrrlMjRozQYdgv7RssXrw4+CwIgpApeeU8QGgMuA2EBmL//v36M+0TvPnmm/oz5gqQLZwH2BcXF+vv1FgDOA/4jAYO24YNG+rtggUL1J/+9KfQMVu2bKnfrU7ff/CDH+iGZOXKlfp7ixYttPD5nXfeCY6BbZMmTfQWjRYaRNg1btxYN0DmMbiSnAf8XvONez169NDOQ58+fYIwonXr1sFnnLuHH344+P7b3/5Wb3G+4fhwdu7cqY/zl7/8Rad57NixuoGjY7/11ltq9+7dgf1//vMfvYWTdOedd6pp06bp77i+YNiwYYEtAeeBmDVrlh6BQk/+scce044P54knntBbs8GvW7duKO68884L4oinnnoq+Dx06FDVqVMn/fn6668PGnHiq6++0ufqhhtuCBpuAg4TQBxs+EuMTMcF5wtgf0VFRdpB5axZs0Zvsb84BgwYwINUrVq1tEMsCIKQLdXeefjRj36krrjiilAj7dKLL76oHQNU7JMnT1YPPvigDv/jH/8Y2GA0Als09ug1oxEdP368tr/22mt1D5dGJ+rVq6e3GL3AFj35Ro0a6c+TJk1SN998c+j45BRAGGno1auX/oyePLY4BrZ333233qJnjZGH2bNn6+/oiZr744pzHqoa+N25BKMAr7zyCg8WIsCIlyAIwrFQ7Z0HUVjVxXkQBEEQqi/Vwnk499xzrUZSFC3cKxcEQRCEyqRaOA+AN5KiaAmCIAhCZVNtnAeAiWNbtmwRRSjbR/kEQRAEIVOOm/OAWfncWeASBEEQqgeo46XePnGpdOcBPWJyDhDOHQZxHvIHXHNcY0EQ8heUcXrk+uDBgyxWOFHIufNADYg58uAz6iDOQ/UF1xfrFgiCkJ/wTgFfo0Q48ci584B5CeQ8bNy40XIQXBKqF6hATKeBL70s5CdwFoUTB5RrKtviNJwY+JTxnDgPWInRHHXgIw++Eo4jqfN9pKQ4Y5UXF6m9O3eogwV7grB9u3dZdpUhJRXXdwp3FoX8ha4zOQ1y3fMf3IqCopbDjyJr5wEv/yFHAV4Ktshg4jxUfY6UloQa5fId21RBzZrq8JKFVoNNOlRYkLZNOQ/6e1GhOrBnt2VX6crihVdC9sBhoN6muay5kH+YjQauOa63zGnIf3Cd4SRmWr6zch6QyeAoYEujDly5dh6efOrfenvnPfep0r171RU1aunv27fvUGPHfaY/d+3WQ13xr1qq7rU3qA6dPtJh3br3UP+sUVt/fuTxp9STT6f3A2BXo1b63Qb/qlkneFdA7brXqvETJgaPP7bv0EktXLRI/eqMc1TPXr31Ftx0y+3q2ecbp3dWAfa3tuLthbXqXKO6du+pdu/Zo+bMnafmzZuvtm7dGqQdBfSfV9VOOV/pQntl6rN5Hs46N/1yqXnzvwnCkOaratdVvfv2099vbHCb3nZM/d5/1bxaf/7888mp81BTXwcLeJdGY1xYp07oe8lDDwafd9a5Wh3atFEV1LhKjy6UTp6cjks5EOWpcHwu/3qWOpJyJIJ9bN+qv5evWKa/H57ztTq8bGnadsmi0LH08evVU0U33ZSO37xJFd14ozq8Yrk6OP4zHXZg3Bjrf4TKhd67IUPU+Q/VEXASIKq7hfyG2hlc72wcB5CV8wCHAa/65Q5DZToPvzz9bHX/g48Eny/96+V6u2nz5mBIrXmLt9Tsr+foSq/JK+kXCZ1zwcXa9uLf/VE31Cb4f9rCBk7B3r1l+nu/AQO1YwRebPKKmjFjZuA0nHHOBcH/NWveIr0zlS6A11xfX4c/98KLQTgcnDVr1+oLZB5z5qzZ6ryLfqMWLV6iPu7WXV18yR9DL4sybXlY6/fe19tzL0y/PfKll1/VW8w5qXPN9eqCiy9R69dvSP+TCXoURkNc1OBmvS155OF0Yz14YDC6UFCrlnYc9vborsrXrVWlTz2hDgwaqEoebKjK3mmZbvyvu1bt798v2N/B4UP1du+rr6b+t4Yq/3ZTer/Dhur/Qxh3BgLnYfu2tPOB8II9quSxR1Xx3Xep/b17heyFyoeGMIX8hEYUaEsdQkHwJSvngTsKUcq184BGkRrKdu076kb0yylT087DgbT3HOU8XHDx77QtRhLinIepX03Tny/67e9VQUGh/vynyy4PbP7z3Ash5+G0s9JvXsT3MytGB8Anffpqe7PRP//Xv9POw9q163RY45de1uGbN3+rRowarffRKBX2XKMX9efBQz4N9tf0tebadsDAQUEYdyTo+C+/mv69OE+/++Nf9L7ad+wc2JqEGu/CArW/e3f9+dCsmepwykmguMJbbgk+l69aqfa+3EQdHDFc7f+wrSp54vG0Tf366mDf3oHdwc/GpsNvqq8KKxyTogYN0tvbb1flK1ao8hnTQ2kobvhAOv7OO4+GPZgeAdn3XuvUjzJGNkrEecg11GjIMPWJA24107WWic75S9QjtbkaWao2zoOQW8zGGMIESJrDULZrpxVfVSTkBqpUUFaBlL/8hq4znAZqPOSa5zdUxun2Y66vtzgPJyjIULhGNNkVSK8z/6FyhtEGehxLyl7+QpPh5BqfOFB9jutOo4qVUbeL83CCYU6Cowwl9zpPHCqjEhGqHtQpkFtRJx65ui2RhDgPJyDiLAhC/kJ1KZwGqVeFykKcB0EQhDwA9S6GqmmNBkGoTMR5EARByAOkDhWOJ9XKedixY4d41IIgCIJQSaCNxXpDSYvEVQvnQRwGQRAEQTi+uNreauE8bNu2jQcJgiAIglCJuBwEV1wcx915yCaRgiAIgiBkj6vtdcXFIc6DIAiCIOQ5rrbXFRdHlXQe8Ewz3oJ5rHKlw4T/X2XKdd8pgL3wqqpK+fwWQRAE4TvH1fa64uKocs4Db2xzoTjwHDW3PR5yrRp2pLTUaqSrslTFssiCIAhC1cXV9rri4qhSzgOOwxvaBx54wArLVHFvmuN2b731lhY+FxQUqFdeecWyMXXhhRdaYabGjx9vhZHi4I1z8R23B58Pjku/5TJbHZ43Vx38bFzwff8n4ddjQ/q123t2q/29emod2b5NHRg5wrIzJQiCIFRtXG2vKy6OKuU88Ab2rLPOUjfddJN+ThXft2/frn7zm9+onTt3qsWLF6s33nhDh9evX199//vfV4MHD1Z9+/aNdDii4DZt2rRR7777bvB94sSJweevv/5avfnmm2rMmDHq5JNPVn369FE/+9nPVLNmzdQ777yjHn/8cdW4cWNte/7556spU6bo/+nRo4dq3ry5Ki4uDh0rao36I6Ul4YY81XDr7bo1at/HXfTnwnr1gviSB+4LvhfdfJMqvCb9ef9HndXeRi/o72VvvqHDDs+coYrvvUcV3X6bKv33M6p8y2ZVUKOGjit9uUl6nxVv4CzfvlVvy95ro7d7326pDs+fp/a+0TyUPpKK+C2CIAhC1cHV9rri4qjSzsO1116rt+edd57ewnkYPny4/jxz5kz1yCOPBLYnnXSS3u7atUtdcMEFof3E3Sbgx/viiy/U+vXr9ec///nPejtjxgy9bdiwod7CaYADg89wHjZu3Bh8pv2Q8wLn4Re/+IUqLS1V06ZNCx0r8hylznWoYS4uUuWbN4XC9nVNOxHQga4fq/2dOqryTRu1c7Hvjdf1/xwp2KMdA1VYkHI81mnbwytXqILatVXJHXeo4lT6EEbOAxc5D4cmTgjCCmrWVIdmz1LlcDB2p1/3TVJRv0UQBEGoMrjaXldcHFXKecBkQt6g50JxcLvjqTh4Qw6VNX1FFda5Wt92CMWtW2vZuoTbD/u6HHU+ciVBEAShauNqe11xcVQp54HgDW22wqtsk8jVkx2+8nkL5pG91WTS5L7k8ysIgiB897jaXldcHFXSeRAEQRAEIXe42l5XXBziPAiCIAhCnuNqe11xcYjzIAiCIAh5jqvtdcXFIc6DIAiCIOQ5rrbXFReHOA+CIAiCkOe42l5XXBwnjPOAhZyOJz7vsIhb+dLEdS4Jn2P5gGPt2LGDB1tMnTqVB1m89tprPMgiaqGs6gAWKcuEyZMn86CckatrH0dlpv3zzz/nQd8ZkyZN4kFOhg4dyoOcZHKdMk1LVQIL4lUWWLQvE7788kselDOwCGBVAQsb+uBqe11xcWTsPKDBKykpsZwFrjiySWQu+Oabb3iQhU8Bd/02E599+dhg4aoksHplrohbUMsEy3YngUW8jifIp0m0atWKB1mMHTuWBx13MnGqCgsLeZATnzxnsmXLFh70nZFp2iuTdevW8aDvDJ8ym0RcnvMpVyazZs3iQd8ZL7/8Mg/KGa+++ioPcpLpecyEOXPm8KBIXG2vKy6OROcBGRMVFHZO754gJ4I7DFXZechFxbNw4UK9ouTxBEtwu+jevXui87Bs2TL11Vdf8WAndP2jWLVqFQ+yKC8v50FZkbSfUaNGqY4dO/LgSPCukSSQv78LqMy0bt2axbjBiqiVSS7KTRQ+I1zZgLVdunXrpj777DMeFUs257CyzkumfPjhhzwoEaSd1sBBfifnI6qsYUXdTIjaBwd1KJwMLO1fmaxYsYIH5YyVK1fyICe9e/fmQTnD55wDV9vriovD6TwgU2FRI2w3b97s5TRUVefhueee40EBvp47Kpl58+bx4AAaVoMXH+fJg7ffflsXHlejj9Ed0LVrVxZzFBwDdkkZE04PGvy42yTvv/++3qJSwYgBnQ9eQeLdIf3799fbOLAkN8Ay4scCeg0ffPCBVhxwBnALAefRxzFw5UsfsqmMULBxzpKAE4Sl0FHe6By6wD5x3fCuFR/gQKLsYYl3Dr/OLVu21Fvsu1+/fqG4OHD+O3XqxINjQQPvc83oFtGECRNYTDT4jdj33LlzeVQk5CAPGTKExUQzevRofY1c5ZIwb5X6jBCh3M2fP1+NGzeOR0XSpUsX/b4dH3ArBLcU2rZtG4TRb49rfFD2fEfi0Jhif75lDHn99ddf58GRIH+invO5zYXjL1++XOdzn/y4du1aXW/73hLBNcJv9c2PuL3hO0rVuXPnxLqcg3Y5yZGh8u1qe11xcVjOAwoGBI+0qKgocCLotoWv4sgmkccDXoFmS/fu3XlQ1qABJScijmwaNA45C+iN4Dy4nCk4PkngXR7HE7wkzYXPvc9PPvmEB+WEuNGbOJYsWcKDIoEDh6HTFi1a8KhI4Ghi/gJVTkgXGo04hzJTcN81k16wq44wwYvu8F4Y5EvfBj5TXI7+8SbT/OJzHqluQ/n2WeGWgEPrM3eJyDTtrs4Tx+d3Evi9qDvXrFnDo3JCZddvcc5cpiBfm6NMrrbXFRdH4DzgAHAYcEG5Q1HdnYePPvqIB1n4LGXtC5yuJHzmYLz33ns8yGLBggU8yBtyFpDJ0Ii4nAbi008/5UEWx3sykU9P/eOPP+ZBFj69w0xp164dD3Li22POBvSycI2pEUmqpHxGTLIl0x5WZeIaSYsi00Yyk46J70gS4brNhnoY15scROoc+pLpxM1Mr2lS/jPJ9LZrr169eJATvFDRF985BgTerJwJW7du5UGxRHWccM2pTTcdY1fb64qLQzsPaOzIaaDRhnxxHvBkAHqerozaoUMHNWzYMNWzZ08eFTBw4EA9hLtnzx4eFQKFM+keKvYFXJUKLvq2bdt4cAgUbgxdmkORHAzhkhNCFQ2OS8Jx4FxBGDZL+n2uawt8nRkM6brSDdCbdQ09ooJAZZt0njD0DWVSQcSBc+bbY0JPGT1nui3kAmlDJYO5AJVRRnDd8IQA8qdPTxv3uivLeUB+xCiF71yVTEB5oNE4n1EVzDFBenwcdZQl2CPv+jbyqHtc5dwE9Q8aYN95LziHqK+7R4x2or4jJwdbs6wllfFsoNE9n/KPWz+bNm3Sn32uEW6BZjpHxvecA9zSxbX1BbdPli5dyoMjWbRokXY24LgnsXr1al0PrPO8zYGRRBJBdw6inERXveKKi+N75DSg18WdhnxwHtBQ4/6k6z4iTjQyWy5uAaCx8yn8KEAucLuiSZMmzp4rOQCu8w1MOyqsfJQB97nbtGnjLMwoYL5Ddi5njdiwYQMPCqB0RN2jrwx8Hj+lfJLJpFk4ZFEFOQ6qVH2AE8CvIwfnEceH44AK3ucWDvYJezg/vo4ShripsUpi5MiRupHxaWgApTmTyXu+jQd+q29lDTARE3MHfK8p8rjvo3QFBQV66xpNcEFpIueQXw/kBd/RNd/zR9D8lcqeBOkDOck+4JzDifV1BgCuv6tTYzJ9+nQ9n8L3vKAe8nnCDqCORZ2OEQa61q62wNX2uuLisOY8RKk6Ow+YlIP79FQwo8DFxb3j2bNn86gA9PJRCbgqa4w4YAKLywmBl4uLbfYMokAF4pqcCcgmLrPhOqD3SLca0EuJuj2DSVGomHF/01W50IQl10x29GrQYCZN5KJzEAeOhcqOJu9FQb1F7CdpYl/SOh+YwJU0TItKCfnJdY5McH1Q0fj0avAYafeKHmSSY0ngd0ddTwqjBoC2u3fvDmySQJnB7SDkZx+Qt5LOMQGHBM6Gz3nJFJRRcsBcZZWgc4MRIh9odNLnVgf2CecBvU8fkK8w8uAztwNzdHDOUcZdk4pNUEaQB3xGngCuESZb+4BJinis96233uJRFjgf6IQk1REErhHqFd9beqhXcd5dHSETnBffR5JRTjFZEvNwfMD1wdwknwmWuJWNTiPkqhsBriGuP0ZUfUY1gKvtdcXFkffOA54ewLCXa0Ic7hvhd/rMLHZlSOxj0KBBiXMskDGSevAoMHhME8OwLqIcEHjddA1wLOwraeIlPGQ0+i6wX1Q+rgoCw6MoWEmzl3EeXb1aqtR9HgvNBZn0+H17hpTXffeN3o9vZQ1Hj6cD15zOG284UTHBuU26pQbQgCHv4baQT4WNxo4qx0x6rD6OCUbDAJxgut3ng6sOMkGeduVDDhwzOJo+RJVNFzRZ1mdky2fEkYNhcTgEuQZ1AhwYlP1MFonymfcF8FszXTcG9Z05nO8CHRVfB4zqdp85VGjg8fQMrqvv6BNuoceB82DmKV8nEMDW1fa64uLIa+cBDTQyNO45J91fx290ZVD0SiFeYZugx5jUAKPyRmFDRnA5IgCjJUke6IgRI4JhXVRsJML8/7i0Y9Tl+eef14s/ue4t4nzCS3f18jHDGY+htm/fnkcFwMtPamQwfEdpibOlJz+wda3457plxXHN0EZPHOXBNbJkgooGTqvLcTXBvVH0xpNGnADNR0Djl5RHAHp7yJs+lSQqGuRlOBBxeYaT5Jya4HrCofeZfJsp1Jtd53krAnUV8rVPHkFjB4cH8hnFicu3cdCIQ9ITNKir6FYUep+usmaCetDndwLMI8Itw0xuG6Lj5DN3BNAkQp9zhPyI/caNsEYBh9DXKUw63xyUZ9eIqAmVfVfbQqDuwahuVPtphvFz5lsfudpeV1wcee08AOrdJDXq8BBdDScuGHoErntpvsPNcBp8Jy25RjHI+aB739n0RggUIEwCc42IIGPjESjX8DTSQMOjcaChwXBbJg1OHFSQeIEywXVFxebq1dNwYS7SZOJbsDMFDhNV7D4OBN1y8hnJQZqR7zAi5zPyQA0BjRIkQbd9om65cJJ+1/EGDTycKuSnJKgs+PY6UQfhtlhco4f90YiSK79HgXPu2+AB1CMYQUwa+SRQf+AYvo/rYv+u+taEzodv2cQIMuaK+T71RbeLMsF336jnUE/7zHnANUUbYq5/QaML2GZ6zTmuttcVF0feOw/omSf1/NBTxrCra84DMhf243qMBhU0Ck/jxo15VAAqZtigAnKdJx/QK0RmQ2GJ2xfmMlDPxPVOBlT88HzjeppwdjB6g9sbUBw4h6Q4kAcwfOpKD/6f8krcbyMnBr0S18gDjZZg2NYFGjPXLQb0fDAZNu4ccSj9PgsKARrGdc0pIWjkIWn0isCIRtKokQmuDypg398KZzHuOnFoWN41RGtC+dd36WPqofo6HuhguPKPCW7loBz43LrAKCMq/DhngIO6Frdm+FMo9Dv476E0uyZVE9Tw+uYXwlVGTTBKirQnddIA8vfaivv0PnkG5xCOsk/vnUB9nbR4EoBzjNEY3xEZzHlJqt8IPDmB+pna0SSQpzA6ZD6d5XIYcE1RZ0Q9rhmFq+11xcWR984DPEQoKXP4XFzfe0yuRz6JpAk3KIy4Z5c0JInKwJXBgE8DgArO1TMHcDBQUbm8dPSyMJTqut+I/JGUZtxTTKroaB8uhw6gVwS5Rkx8QLqT5mocC/g9SY+dEugBZ5IW7JeUBOa0kHxW9QNoNCrr0U7gW/YI15M8Jj6rXJpQ2faZnY+OAs7LOs9bKIDyNI0wuMoKHDY8Yh4Xz6GG3ceezrePkwRQT2E07HjX71Fg1Iw6O0nA4UFj7fOEHIERk6ZNm/LgSNB5hcPu6/jCqfLNuwR3KuNwXRtXXBx57zwgLY0aNdKPPcaB38fnCnBwfxYFynW7AZU5elMuRwSzkukWQ1KFSDOqXeBYrqFlc9TFNaOYGiFXRYeeO9LtGsnB0Ct44YUXWMxRaLjSNcOdGi3X7Q/0AukcJjVcSe8I8RmGxFA1erW+DTbA+UIFnwQqduQNkOToAlQYVD59SBp1McFtiGzuA/tWYgDp9l0rgSb5+ZwXlHcsxe0a/YvC17HEEDfygU8DTOfD95FUgN+KHjb+l0965ZAz4PM0B8oTzrfvOc8UOFNwTF2TqQm6Fet7mxdgFMFnMThAvXef9VUAnobwuZ7ESy+95PX0BIF9+zzaaeZvn1s0sOnevbtznpaJq+11xcWR984DCiEqZZcHjcKN3rSrcoJj4DOBCPFJs8LhjSbZIGPgcbCkWb0uZyZTfCr/pPMEx4B0rGCkI2nkBSSlGw4YRlVcaxyg8sMqdkkTCtF4uByaYyWTSgyjUy5nzwTlGPNZfB6PNGfkuxxqEwzR+zhJAGlJGuUygYPo+zszJZP8ivxDI4Y+j1PidiJG4lwjddlCDqzPE2IADTVul7qcehPfuQsEyinKme9tsUxB/ZvU2SJ87Qi6HekDrRnk41wjT7lGYDmw9R2hyAZX2+uKiyPvnQdkuqTHk1CRoTF3XWjEo8fhajjg1WPkIanXg6caMLM+qaGAh+46XzS50TX0iglPdA/VVUGSp0v3IqNAhYk0uxwa3EJwnUfg84w8wPlO6sng97lub+B3wSFA5cDvJXNwrKRlbXHOfT19IslRBKisaQVM3x4ZhsV9Hr0EmGfg44gRNBKDBZ2SwKgc7FDuk/I0IIfEd9EnPPbrO8HWnJjmM0KENPvcvybQA/ZtaADqA5/rT6Bh8rn+ON/kgPlOasS18XUeMgHXBU4p0uPjFMLByGTSLEC94uoAmuDcoKfvc13xGGVSm2VC1973qRLgqp84rvYlCnRWfesjV1viiosj750HH/B4FzKba2jJ9ZtMfAoobFxPbQAMRWKugquiMq/R8QD3+XD7x1W5oaJHAXBVIvhNeOzVNUkNw6yoZHwaDBfohaDRhAPp6qVh2Br5IKlHAQfRNy+ApFGRYwH5KGlom0AlAwfClZ9MsG/fih22eAoHw7++YGKq77mBc4I87jM8D3wcGBMMQftU2rg9iIYJZddn+B+/D0Pcmb7bwBdMlstk5BHOsetpKhPqvfveKqAG0mcuCOF7/dE5IvmAETl0PHzzL0a1kjoWBDp+qNt8b3MB5Befp67MTlXSPC4T3/PoantdcXGcMM4D1jE4FrDuAM6Dq/eOChr32Vy9NcpESTPNUbmS4qCKwDWpDb0Sn6ctaGa4a0IdCi8KjivtqERoZn8ctPaGqzGnxb1clRcaejoHrqFhnxfZwHFEb8JViVAPL5P5A7gV4jM6gJEH2q/LOcsW3FLAa+l90gJouW6fJz9wXnCLybcHjN8HR8ZnMSSAytG3MkW+ojzs41RjchrKmOuRaALlg4a4fRphzDHyOX8ENXY+/0OjGehgJN1qA3BgcG6wQmJlgB48nlrxfVyXbvv4XCPCZyI6QH7BtXLNzTLBecH58XE6UU/g3FdGGQWUdh9wiwPnz/c2javtdcXFcUI4D0kVD+Y8IF0uxwAkXVQMk6ICTZpMg3OaNHTvs1AQ8PE6ke4kO/TqkhZvonvmScOBOJ+uJzzgtWOypMvJQoHGkx0vvvgij8oa1+vEMeES1y3p2qGC9B2GRH7wWVchG2idAdd5NsEz/rj/7rvmAHDlBRM0wHhczPeRMfT0gM9IAo2UoEebyfB/ZQAnFPkEE7B93vKIHjDqHjhtuYaujatDYILGGuc9k8mbyFu+r4gHGLnzmXicKZS3kupnwrdMAHSIUCZcbZYJ8iOufdLtVBPcnvMtG3CQ4OD7pgcOp+/vdbW9rrg48t55cA2fZwIaukxmQMeBwohKEBnK1aD79G6pEUvysHGv0DWiANCLR6XoajAQh1sycRUW8gqGUtFzcs10plsRPs9tu3pV5tMWAwYMYLG5B/fTcc18V0bE6AvKgutcEOayvj6T8aoztApkZTSqONf0HpukW4OEzyN9JignviC/PPvsszw4Elr+3QfUR6hLUSZdo24c1zt+jgU0qkg7RguTQAeLRkt93nSLDgTqAdwCygR68iuXYHQSdZzvCEtlgzrXd3Krq+11xcWR986DIAiCIJzouNpeV1wc4jwIgiAIQp7jantdcXGI8yAIgiAIeY6r7XXFxZG3zsOBvn1UQY0akTo04+i7GXgcqeiWBok2hddeG9gUXnedFU8iiu+804rjNofmz7PiSPu7d9M2pQf3qv/9pE6knviiRbAv/v+Batc+alOzph1fIaL0xcZWHLdpMbujlRbS0t1H52/wOFLNkY8m2lw04Og1ObvfjVY8ibh4wC1WHLcZvmaiFUfqvzy9Psjawo1WHKnpDHtOBn4vtyPhPHHO6Hu9ZUfibCndbtmQGk+zH8PMNO1n9b3BsiNFcWZM2s/vfxM3zTjt53hcY5Oz+kWn/dx+9bmp2rOv0LIj/XuK/QIp7IPbkaLgNiTkW07ZoX2WHenxL+yVUXFuuR0pCm5DwrXmHEn9cTtSw0lNubl6adp7lh1pc4k9UZ3bkFAGouB2pLsm2PMfms380LIjrS6wl3zmNqTT+lzHTTXcjjR3uz3x963ZnSw70uJdK7m5ZUM6tc/RNsaE25GmfTuXm6o2c7vqOFfb64qLI2+dB97IcWmbWrWscG5TWOdqK5zbJB2vsE66sebhIdWqmWxTI308nmG4QGnTV63/NXV45Up1cNpXVripsvbpF+7wcC7fNP2idz0rnNucniosPJzbJB3vvIoKmoebwnGSbCBfGxMez2VyoPygFW/q8mENQ/Y8novD47k4PN7UbwbeGrI9K1XJcpts952p/dmssTm7T7QTk82+M7U/q084LefEOFTZ7DtT+zNZw3fJoNstm2z3faz2/xz+sBVvCk6UyUkRNnH7Bjyey+T6sc9a8aa27A1PCj/5k7qWTdy+AY/nMrn386ZWvKllBetC9qf0zi4trrbXFRdHlXQecDxagcyHqCcgeAPHlUsbXzsexuVrwzMLFyh96SXrf00dXrFCHZwyxQo3VVYxC52Hc/mmiYdx+dok2Z2SclKSbGhfPIzL18aEx3OZHDjsdh4uGXJPyJ7Hc3F4PBeHx5s6g/WaeTwXh8dzcXg8V7a2lW3P47g4PJ6Lw+O5TM7pf7MVH2cLeDwXh8dzmVw69D4r3tRe5jzweC4Oj+cyuWr0U1a8qW/37gjZ83guDo/nMmkwsYkVb2rxnrUhex7PxaFwV9vrioujSjoPtJIYnl/Fo5Z4dhgrEuIRQVqKE8/84jlxpC/qhU+8gePKpY2vHQ/j8rXhmYULiPPgtqF98TAuXxsTHs9lIs5Dbux5HBeHx3NxeDxXtraVbS/OQ7S9OA9hXHFxVGnnAc/wY+U3PMcK5wHQAkV41p6e7c/WeSi8/nornNsU3X6rFc5tko5XdOstiTY0f4KHcwGeWbhAWat3rP81dXjtWnUodS55uKl9FXMseHhIV13lnSbX/XSy+cNAv2FWHm7qyqEPJNpcUjEEz8O5fG1MeDyXycHyQ1a8qQZjw2sE8HguDo/n4vB4U7WHPxyyvWzwXZZNtvvO1P7/htwbsr085WRxm2z3nan934fcHbL9v0/vtWyy3Xem9n9NXROTuiMfs2yy3fex2t827nkr3tS+Q+F1ObIdno+TyUOfN7PiTW0vC6+38cve11g2cfsGPJ7L5NmvWlnxplYXhldixZwMbhO3b0DhrrbXFRdHlXQeckJhkd3QVUgZa57zOFJZ89eO2sTMjSh54vHApvSZp6x4rZrpuQzA1aAH7NtvxQU2BelbOeVHyq0MQ/pi09GFl+LmaxTddvTedVH9G614qLDu0Ux48LPPrPggTRVsKv7WSgvpwOGjS9DyOFKrOUeXNj45ptK4d/zR1SavjqkUf9nnmsDmwYkvW/HQSZ/UDWxKDpRa8aTiA+kXKx0sP6hHM3g8tJL1CgB+L7cj4Txxrhz+kGUH/SpistShlLPxi5iKbMEO+70CSDu3I0WlvdaIRy076JcRaQFxab957H+4qU47tyN9E5H2eqOesOzSaTl6jU3i0n796Ke5qTrsKEMzttiru96Q2ge3g3AtokAauS1Ud+TROoPAQk/cjvT5xqOTu4kGqXPL7SAacePg2nFbqOaIR7iphtuRRq9NL+xksmjncsuOhOvNQZ7mdtAVwx7kphpuRxq00n63yOqC9ZYd6eBhewnnU2Ma4b8NvZ+bargdiTs94NuSbZYdab9RHxKn9o1Oy5+YY0pwOxKfNwL27CvQca621xUXR/46D4IgCIIgaFxtrysuDnEeBEEQBCHPcbW9rrg4xHkQBEEQhDzH1fa64uLIynnAC5m4s8AVRzaJzJb93bqqonvuCUltYwuXbPnWstnfs0fYprDAstkX8bKjkqeeCNkUP/ygUnvCE2+w4FLI5oEH1JEN4QVMDg791Dre/i4fhWwOfzXVsil7h701MnXtiu67L3y8BxuGbVIUN3wgbHP/fakDhK9hWYs3rOMd/np2yAYLo/x1WMOQhqwMv3b7yKqV1n72vvJyyEbt3GHZlPz7mbBNirqjnrSOV3Qg/dIt4r253SybraXbQzbrizZZNh0X9AnZ7N5XYNm8MTP9qvMo8Lu5/Ywt9gIuRO2Rj4dsLxv2oF4MLIqC/YXWvptFLPhEDF89wbKfsjl87UyuHvWEZV/MzqsJT/sNY/7NTQLGrJ1s7Tvqvj5RL+IaF+5Pz0WJog5L+7UR8x2I8eunWvsevz7+rZDXpfbF7bHYVBRFB4pVvdFPhWyRX+OYnDoHfN9RcwyIG1PnmNvv3reHm2kwr+e6Mc+EbHGNTfB2RnrR3tRU3uD7Hr56fMje5LUZH1r2o9dEpx15+sax/wnZIv/EgfknfN+DWZ1i0mJWe8t+2KrotGN+wM1jnw3Z1nKkZc62hda++y+PfzNwy4j6cPAKe64GwDyIW8c9H7KtOfIxbhaAOUJ8372XDuVmAe/O6eJse11xcWTkPGALxwBh3FngiiObRGYDn9jHBfY2b26Fc5uDI0dY4dwm6XgHBqafCuHhpkorXj3Nw7l8bcoXLbLCTR0pLlZHdu60wkm7rqqpDq1ckXy8WrW0DZ+4wwVKHnvM/n9DAE4SD+c2ScebkGoUkmxemZVu+Hk4l6+NCY/nMnFNfoWmbJoVsufxXBwez8Xh8aYmbZgWsu25bJhlk+2+M7WHE2IyZNVnlk22+87UfiBrzMat+9KyyXbfmdp3Xxp+4yscM25jCm/9pDfp4jOP5+LweC4TOCU83tThI+F2A48Gc5u4fQMez2Uyc8t8K94UnwR5cSUutjV32yIr3lRxyvkz+cvQByybuH0DCne1va64OLych9LS0mDkAa+N5Y5ClOLIJpHZwBsdrlza+NrxMK5c2mS7zsPOlDOw/eqr1a6aNVVxxegKt+ECPANz+e6Hh3ERfP+mZJ2HyrGXdR7ila1tZdtHrfPwi17RtoDbcnF4PJeJrPMQbZ+X6zxgpIG0du1ay0FwKQ6fRGKdh7ffZkPwjPdTDVu3bt30O9tpXQgT3uhw5dLG146HceXSJlPnYUft2mp77aOPdu6+qpYqbZseCuf/ywV4Buby3Q8P4yL4/k2J8+Bvz1dn5fGmxHmIV7a2lW3PnYeze16rzu2ZflzytJ719GiDCd8XF4fHc5mI8xBtX9nOA645wl1trysuDst5KCkp0fe/UKmYToQ558FHcfgksnPnzmrMmDFq/fr1QVhxcbF69913g+/btm0LMn6XLkfXCCB4o8OVSxtfOx7GlUsbX+cBowy7jZdj4Tt9zvUKk/z/uHxtko4nzkOyPd4bcF5Pe+0GbmdKnId4ZWtb2fZwHs7umV5z4le90uunnFnxndsCvi8uDo/nMhHnIdq+spwH3I7CnQIKd7W9rrg4tPOA2xK0xZLQ+IzG+rtyHgCWpAatW6fftod09ezZ0zTRwNFo2bJlcN+O4I0OFyhtHP+2SLI50KO7Fc5tko63v1OnRJvSZ9ITAnk4l6/Noa+mWuGmjuzZow5t2hR83351bcvm8Lz0BD8eHlIGcx4wMdP6f0Ng37utrHBuk3S8T5akJw7xcFNPVbw5kYdz+dqY8HguE9diRRCfcMrjuThmHByGkys+owE5s5e9qBDfn6m+y4aHbFvP7WbZmOLweC4OjzfVbfGgkC0muHKbbPedqX37b3qHbHssHmzZZLvvTO1bze2qbWguQ/9lI9TJKacB1/4cw2nIZt/Hav/pynFWvCm+qNTplfiCMUzo5PGmSg8eXUgQXDgw/g29fN+Ax3OZTFj/lRVvik/K/cOQuy0bU9SpRjtszmNxtb1RcXA85syZY4km1n6vqKgoNOrARyK+K+chFxxJ/fgjKYfIlGLDdPhu2RxgK4alCiG3OcKGe7VZysEJ2ewt1f8bsikrs/ZlpSl1zrkNfkuI1AW0bKLSZMSX7dqV/pxKE0aXomxIHOzbsqnIRAQmGRUdLA0JPesQqbzB94NzEiLqfO+1nzwoObjXOh5eKWyy77CdJkxSNMF3bsNXgcM54zZ8UpUJfje3P1QeXy6KPX4LEZWWqJXlAJZ4LzuwT+3ZW8jSYq/+R/icVxOedvx/HFiOm+87l2nh9pmmBWFx8H3rtLDyTSCN3N6VFpwDvu9M00L5GvU10oVKXjsROUkLK8cGZRHlPi7tUWlB/okDZYbv26pTDKLqoLi0fxdpcdnDYfFNCyaXBrYHUtpfogpLCnXbG5UnkRZX2xsV9+yz4aXxiVdeeUVvv4eMZjoQUaquzoOQhjxFVCRoTEBUBhPyF1eZFKo3VJZp/gp6jFTOhfwH15/kwtX2RsUlOg/cUYiSOA/VE1w74cQCDQdVIvgs5D+on2kkUZyG/IVuR5hlHLfzfXG1vVFx4jycgOD8Uy/EvD0h5Dd0zTOpUITqB5VpXG9qUPhTM0J+Qs5hNmXc1fZGxcF5eO655/RbrU0Fcx64oxClauk8pAoYn2ynhbdcHjjaI7fiK3Rg+NHVugpvuMGKh/Z1OLrC4L6YxY3oVdvgwJjRVjwpIJU5eFxgs7fCEUh5nTyO1mfYv2xZMIR1+bCG1mQa6N5JrwaHa/DZC1Y89C/jjXtzty+24knEkYICK01Buo25Efz/SWPWfRHYnBYzUaq9serji9Pft+Kh3w66I7DpsmigFQ+Zb2Xcf+jobGSufRXzCA6XH1bnRjwvD20r3RHsi3C9PRIrVXKemfq2ZQf9MeKNerivTZO3aPLj2b2u0TPqNxZ/az16h7Tz/ZK2RqT9hWltLDvod4Pv5KaaZ6a+Y9lCbxlvSSVcC2JtiHjb6MszP7TsoIsH3cZNNY2mv2fZQq/N6sBNnWnB2xk5r8/uaNlBFw64hZtqfhOzqFCTiJVAce+d25GW7l511C5VpnF93571kY6j6086t/9Nxl6Pcknq2vH9Qs9PS09G53A7UtSbTzcVb7HsSHzRJ3BpzKvTaQIzh9uRZm9dwE3V9r07LTsSygHnLzFPfzzyxRvcVMPtSFFzKgr2FVp2pKg5Pn8fFr3wU8NJzXQ82mFqV9F4cztS1JwKrOqJOFfb64qLI2+dB96AcYGiBjdb4dymxOMJgaTjFd93b6JNUf36iTaQabPHCN9RK/20xJ6rrtI2zVMVJs9YplYVblDTE1ZZ67Swv94XDzd1csXrrXk6ucD5qcqN/78p8H+fRhdo0yYpTTdWLAPMw039reIRSB7O5WtjwuO5TDCxjMebajjx5ZC9GXdWxex5XIOofXP7KHF4vKlbx4Rfs1075nXc2ew7U/vr2NK99WJex53NvjO1r8tebX39yMctm2z3DaH+xVA1HAd69A5PT3A7qNawh0L7vmPcc5aNKQ6P5+LweC6Th1OdFh5vah+bpPyL3vUsm7h9Ax7PZfLslGiHnbSzLLzU92kxrxKP2jfg8VwmTWOcZOjcVBlfV7Q5ZH9W3xssu7h9Awp3tb2uuDhOaOeBh3H52vja8TCubGzIaeA2t3/uLqjf7FqpRm1wPyL0wqx2el88nIunKUq+++FhXAQPNyXrPFSOvazzEK9sbZPsT6mwRz1Mo0rchsuELxLFxeHxXBwez2Ui6zxE21fWOg/c3tX2uuLiqLLOAy0URfTr108tW7ZMfy4sLFQdO3ZUH3/8sX68FE+LcHjjxZVLG187HsaVnc1VkTbiPLhtaF88jMvXxoTHc5mI85Abex7HxeHxXBwez5WtbZQ9bkf8qlc9dVKvOur0nvWCe8xx9lwm4jxE24vzEMYVF0eVdR4GDRpkLTsNZwHs3r1brz65detWNWzYMB3GH1PhjReXtqlpN7yWTa2jqy9Gyet4qX0k2tRM326wwpl8be6Z/JqVqUwt2L1Kjdk4zQo39dLs9L1iHs7lmyZzeD1K4JeeQ5U83NQZfa5LtMGQaJIN5GtjwuO5TJKchz+nKlwTHs/F4fFcHB5v6vxUQ2Tyq972okPZ7jtT+1N7H523Ar7LtODYJkgbt8l037QqpK89iaflooG3WjamODyei8PjuUz+FjMHi3Q8nYe6Y/5txZv6du/OkH3cbaKofQMez2Vyx6RXrHhTS5nzcJJHPWpC4a621xUXR5V1Ho6Vva83sxow0oFhRydD8rhAFSsnOm1q+DkPRGGdOlYctzk4YbwVR9rb6Hltc6SoyIojFd+fnl8BeKaKymA8PMrmcsc8BKL0ySestJAOzfk6sOP/T7rAaJh4XNTxeHiUjavAE23n9bDiSPTKbUwU43Gk+qOeCvZFTPt2rmVHuiXiddXcxhRnVcF6y4Z0bcTrhL/ZscyyI0WlnduYioLbuOxXF2ywbEhRaec2rn0DbuOyx2RRbkO6ms1hANzGtW/AbVz2eGsityHVGPYgN7dsXPsG3MZlj04YtyH939D7ubm6buQTlh1pOWv0ALcxFQW3IV3GRuTATY7RBEz65nAbU1FwG9K4dfZr3G9zOCdTNs/m5paNqSi4DWnwynHcVN097nkd52p7XXFx5K3zIAiCIAhCGlfb64qLQ5wHQRAEQchzXG2vKy4OcR4EQRAEIc9xtb2uuDjEeRAEQRCEPMfV9rri4shb58E1ObHo9vQKdQdHjbTiTIEj3262wrkN4OGmylelV4nj4aYODBygbYrvutOKC4TVMVOUPvOUHWdIE7fCJtlgxbVDh6zwkE3FuxF4uKm9jRsl2pQ8kJ5o1XJuV2uCD58YNHVL/GRDskk6niopSbTBK8tB0U31rThS4fXppzZqjnzMSkdUmoh/jnjYsnHZ83hTJQfDbzit65gUFrXvmjlcsKj4QPq8Eisdkzej9p1p2nm8Kb5S57el2y0b176vGxs/oS3Knseb2lSyNWRbuL/IsnHt+6YcLuTEJym6JmNG7fu28Y0tG5c9jzdVZ3R6sTYCeZnbmOJvS33g82aWjSkOjzd1FVtUjFZdjFM5e3rvqaktLRvS34c1DNkCbmPqiuEPh2z3HiqzbEzxtwA3ntHWsiH9+dOjE+YJmjjuantdcXHkrfPAGwKuXNr42vEwrlzalL70khVu6vCKFerglClWuKmytm29j8fDuADP6Fy+NonHq3CyrPCINPEwrkzSRPB4LpOkRzVlnYd4ZWtb2fY8jovD47k4PJ7LRNZ5iLaXdR7CuOLiqJLOQ/v27fUaDi4mT56sZs2apT936tSJxfo1CjyMy9fG146HceXSRpyHBJuKNPEwrkzSRPB4LhNxHnJjz+O4ODyei8PjubK1rWx7cR6i7cV5COOKi6NKOg8rV65Ubdq0USNGjAjCkIaePXsG32lVyS+++ELNmDEjCCd4I8CVSxtfOx7GlUsbcR4SbCrSxMO4MkkTweO5TMR5yI09j+Pi8HguDo/nyta2su3FeYi2F+chjCsujirpPIC3335brVmzJrTKJK0wycnWeSi+8w4rnNuUPvWkFc5tko5X8vhjiTZFt96aaAP52uz7uIsVbqp800Z1eOECK9zUgSGDk49X8SIuK5wJXOyx2l0dzxcc8f2bKn3+uUSb4vvTKzfycC7A08DF4fFcJq43cEL/+fLNkD2P5+LweC4Ojzf1MHtJ182jn7Fsst13pvZY+Mbk9rHPWjbZ7jtT+9vGhl8Yds+46DfVZrPvTO1vGv10yPbRhJdRcXg8F4fHc5k8PyV+3gC0n70Y65c5WKkzzr7ZjA+seFN8Ts0ZMW/6jdo34PFcJq3mdLHiTW0s3hKyP7dffcsmbt+Awl1trysujirrPOSCsubNrcagfP68kE35nK8tm7I3wxV2+coVlk3pC8/r12cHHDqkiurfGLIprFdHlVe8j4Movvuu8L5q11aHZ4adn/3t21nHK2vWNGRzcOAAy6b0mXDFcWT7Nt0LD6WpztXqiPEu+CMlJarwavZyrVo11ZHdu4w9KVXy2KPW8Q4OTy8NTuxtYo927O8SfjXzmPVTrMzO3wQ4J+IV4H8edEd44lAqXxZeU886Xvk6w0s/ckSVvWavNFq+4JujNikOz5pp2ZS9HX5F8MJdK6w0PTChScjGpPXcbpZ93xWjuJmmLNXjOo+9KQ+TnNYWbeKmmiW7V1v7vnd8Y24W0HZ+L8u+17LwtSP2Hd6vzu97o2WPlS2jiEr77wbcot8WGgVeq8733W1J2knloDG5KKKi5JMCiai0X5zqeUe9phh8tGiAte/Oi9ITlzl47fJvInrxS4xXZpsgjRf1C79F9sLUb+ENJNFtyRBr3+Yr6E3gcF4yIP1adlPIo1HgDbq/6d8gZIvztO9QekI055Nlw619vz//6Kgv597xL1r27b7pzc00yNOXDAh3IpB/kI+i6LditLXvd+d25WYBeAstt39/XnTaN6Qa5T8OvC1ke07KScAExigGr/rM2vdbX3fmZgEPT2pq2beaE532zSXbdB1n2p6dSgsmdkYxbM1Ea994k3Icj09+3dn2uuLiyGvnQRAEQRAEd9vriotDnAdBEARByHNcba8rLg5xHgRBEAQhz3G1va64OPLaeag76knrvlBTdo+qyewOls01bNJRh8UDLZsrhz2odhmTagr3F6tz+4Xvt57e51rVdmFfY09K/Y5NGsQrqBvP/DBkc8tnjazjXc3eOvjgF80tm8vZW+9GrfvCeg02Xhe8ZNfKwGbe9sXW64zxuupJG8PzMPAWO368R6e8FbK5asQjls0dbF7As9Pfs2z+MOj2kE3Led0tmwv636TvaRNYFOjMPtdZdt2XDQ9sDpUfVlePst/613xueOLti7PaWTbXjXkmZPPhov6Wzb+Gh+dqmOB3c/vH2Pki1hVt0nnFtMWch34rx3BTTafFg6x9/zPi7YvE3RPtV/4+8mULbqbBgkdnsLRAvZaP5Kaa9UWbrbSf2/cGtWd/+mkozr2f2/eBkZejwJsvo67xx0uPvhXXZLNOe9ge9413lO3mppoHIl5bf38qLIqdZXtS+wrP7YA6pq5FFN2WDVNnsUl2+C1bUvk2iqjyfO+kptxMU5A6t7yugT5Y2I+baj5ZMdJKO64xn4hHPPLlm9a+72KTZU2Q97j9vZNe5Waa/qvGWmlH/llbuJGbah6PmGR5x4SXuFlAjeH2Am1xaR+yeoI6n82pOS2VlpUF67ip5smp71j7vtUx16hmxOTv22PSPmLtZHVh//AcmdNS9fLSmDk1z0x719p3g89e4GYBtUc+5mx7XXFx5K3zwE8sF6jvsbJbsxkfWuHcJul4jb9qnWhTZ1R6NTYezuVr8+kqe3KPqW17d6qVe9ZZ4aYmbpiWeLxTUo5Gkg0E/jb0ASuc2zw62a5EuU3S8d6rmFDFw03dN+mVRBvI18aEx3OZHD5y2Io31YU1CDyei8PjuTg83tSHbOLZy9Pft2yy3Xem9q2+/ihk+8YsuxOQ7b4ztX99ZruQ7bsJs+c5PJ6Lw+NNvTStTci2XcRk2Wz3faz2H0dMUDXFJ9me2td2HOP2DXg8l0nvpcOseFNYmdPkvIjJsnH7Bjyey2TwyrFWvCnu/P6WTazk4lC4q+11xcVxQjsPPIzL18bXjodx5dLm9s/dj2h9s2ulGrXhKyvc1Auz0pUiD+c63jZJdpk4NDyMy9fGhMdzmcg6D7mx53FcHB7PxeHxXNnaVra9rPMQbS/rPIRxxcVRZZ2HDh06hGyXLVum0wGw/86dO6vu3burHj16BDYm/IRy5dLG146HceXSRpwHtw3ti4dx+dqY8HguE3EecmPP47g4PJ6Lw+O5srWtbHtxHqLtxXkI44qLIyvnobS01HIWuOLwTeTy5cvV3Llzg+8HDx5U7733nv68YsUK1bp1a9WlSxdVWFiow8rLwy8P4SeUK5c2vnY8jCuXNuI8uG1oXzyMy9fGhMdzmYjzkBt7HsfF4fFcHB7Pla1tZdv7Og+o448cOWLFc3F4PJeJOA/R9ieE84AtOQd79+61HIZcOg+ZgEzPOTticRlSrVHpyYdfbJ5lxfGLgMlJPJzbAB5uiiZJ8XBTY9d9qW1cb/v7ZZ9rtM2L09pYcaYAFlTi4dwGb7Hj4aTzel6ryipGenicqbdmp98rwsNN3VkxSah/xIIvpsCyPWuscG6TdDxaTIqHm5q/Y6m2uWzo/VYc6ZLBd2qbhhGT/Exx8Hu5jcuex5vib9R7/Is3LBvXvjNNO483xdOCe7HcxrXvJ75sYdm47Hm8Kb7wU9IbGznPRkx+c9nzeFNF7G2jmKjLbVz7bhIxidhlz+NNYS6TSVI9UFZ2dEEk1O+vR0weNsXh8aYeYxNhk9LCSVp5kcPjTd3PJnBmmpYPv/nEsiHhragcbmPq9gkvhmwzTcvHERP4SfXGhCf7g5MqJs272l5XXBxO56GkpMQaeUhyGr4L50HIHahMcM2JKMdMEITqCcoz1c9Uts3yLuQvrrbXFRdHrPOwf/9+VVBQYDkPvoojm0QKxwdcc8J1DYX8wex5CvkNnAXc3uW3eIX8hsq4q+11xcVhOQ94WyU5DxQmzkN+gkoEGQvzSQjpheQ/aERwzQ8din7/hJBfUJmmcm52EoT8BGUb7bB5rV1trysuDu08wGHAJEjTeTAlzkN+YV4fchKF/AYOAxxFXG9X+RTyAzgKdJ1xzeX244kBtddRdbqr7XXFxaGdB2QuzGUgB4KrOjoPJU8/Zb0pkbSvY3ttc2T3bisuUM2a6R2lPDgrzhDBw0M2Fd4f3qDJ40hHduzQNvt7dLfiSCUPNdQ2h+fPs+JIRbc0iEzTztq19Ouz8Xl77auDx175/5siiurXt+JI5avTK6BZbws1dGDop9pmU/EWa4IP6cy+N6T3c8Bv4hsPz9QGK4KC/0xtZcWRHvo8vdrgoFXxC25d/mn61d4mPSPeSki6gq0CCriNKc7odV9aNiSsAsoZsGSUOrlXXXVKKv7UXvVC9pd/ei83t/bpSkvSkyKcMeszSzu3McUbw8MZTlL8YvNsy4b0p8F3cXPLxhTecmmClHEbU5yvty20bEh/GHQHN7dsSGf3vEa/tRP1L5wHlHGI25niYPVZbkP63cDbuHnkyrOkkWsnc3PLxhRnxZ61lg3p4gG3cHP1j0/jn+YYsHIsN7dsTHFWF6y3bEjtI1b2/KdjQbzuS9P1oQm3McXBm0nN+DN6psv1aaly3mp2V6tsXFWxAqir7XXFxfE9zGsgTyVO1dF54A0YVy5tfO14GFcubUpfSr8ee89V4Vdy7654RffhFSvUwSlTrP81Vda2rffxeBgX4IWCy9cmyU4e1Qzbn8KWKE+yj5M8qhmvbG1zYX9Oj/Ty4Kf0Sl9nczTR91FNgsdzcXg8l4k8qhltf0I8qskdBJfiyCaRSVAv2oQ3Xly5tPG142FcubSB87DHCNuVchr21EiPPEDiPPgfj4dxcXg8l0munQe6r40yiDktPJ6Lw+NNifMQr2xtj8X+5IrtGb3qqV9WOA5wFE3EeYi2r87Owy8qrjXef0PXPW7fgMJdba8rLo4q6zy0bNlSLwJFTJo0SU2YMEF/xu2VESNG6LC+ffuqTz+1h4F448WVSxtfOx7Gdaw2cA72XHWVvmZFTV7WYduvvtqyg8R58D8eD+Pi8Hguk1w4D3Q7AltgDltyWy4OjzclzkO8srXNxv601HXGKMN5Pa7Vow5wGNCQRNmL8xBtX92cB5rcTAt5mdebi0PhrrbXFRdHlXUeevbsqQYOHBiqCD/++GPDIs1rr72m08jhjReXtrk6fg4C2RReU9cK5zZJxyusl76gPDyk2rWSbWpEN9Q7a9VKOQm11dY6ddSOWun97Hq9mWVn6vCqVerg9GlWuKmyirkhPJzL14a/vZMLnMPeRMhF8HBTF6cqzCSbs/pcn2gD+dqY8HgukwPlbueBv7nTjDu94l7nL3vWVedXDF3zx/D4/rg4PN7UH9nbT8/va7/ZMdt9Z2p/Yb/6IdsLIt4yme2+M7XHsU0ucixQl+m+TXvUhajrTull25DOr5g7RPx58F2WTdS+CR7PxeHxXCZRb5k0VXYo/BQILW4UJw6P5zK5edzzVryprWyxLdetP75vwOO5TBpGvN2VhHksywvWBROewRm9kutREwp3tb2uuDiqrPNwzBw6bDVgWmhcjQrWiq9Q+YYNgU3xnXdY8dChqVMCm0OzZlrxUNEtRyf2lG/aZMWTjhqVW3GBjfFoHb5jVAEjDfiM2xLYlhcdfRXy3kbPW/uA9ndPv3US7G/3gRUPlTVNv3USHNmzx4onBaTyCY8LbDx6wngVNHEuezUtae72JYHN4FXRkxj/laqgiMW7Vlnx0Ol9044DcL3VEpPwAAruH4fcbcVDZay3BMoregdRwoQ2Ts9l0W/4uyZitTisCkqrYvLeR+nBvdw86KlEKSrt/VeOseygmuyV8ESvmMmh/JXuwLWiaVTah62ZaNlBV8S8Ch2T4rgtNKZi9VYTV1qK2YqRYOz6KZYd9NeICbDgnyPsV0NDn65Oj55yuB0JK9xSfUodqcmbolfG/cMQe6InqB3xWnqo34rR3FTD7Ui79xVw09R1K7PsSHziHrh2zDOWHdQ95jXr3I6EV6Rz9h2KnxwalZabYhyITosGcFMNtyPxlVfBgVQ553Yu+zsmvGjZQe+zN9kS3M61b0zoRZyr7XXFxZG/zsMJAvVGBEHIL1C2qdGLmtclCJngantdcXGI8yAIglDFkPVXhFzjantdcXGI8yAIglDFiBpmF4RjwdX2uuLiEOdBEARBEPIcV9vriotDnAdBEARByHNcba8rLo5q4zxg8ZshQ4boz3iME7zzzjt6O3jw4MDOZMyYMXrbqVMnragXwqxZs0ZvyQbgN5vg//B68hkzZmgbfI76HePGjdOP08Bm8uTJaunSpdxEdevWTW/peDt27LCGKGndCjNNxcXp5ZSJDz/8UK93gWN+8sknOmz16tUhGzzaOnPmTH0M2IOVK1eGbHCOevXqpT+3bdtWHwerjpps27Yt+P8PPvhAffXVV6F4gtIKaI0O/tZGpAnpwTnFvsC6detCNjh3n332mf6MNCE/8XTv2rVLdejQQX9u37692rp1q9q5M/x4Fc4rpbtHjx5q/PjxkXkTa4UsWbJEX19KN5+ghv/bUPEETrt27fQWa43Abs8ee+b3qFGj9HbLli3q66+/1p+RTqRp1ar0kt4mdM2xdgn+B3Zdu6afisHS8SZ4HHPt2vTCMZQWXBP8/sLCQtNUM3Zsemle7IfWSkFasB+eZwAd98svv1QbN27Un+kxaf5bsQ/6PZQWnEdcD55nKQ4gX1C6kBac382bN5umGjourgvlE8pnyAOcL774Qm8pLTj3+A28TIPZs2frLa7hyJEj9WekBecpqnzTeUF5mzt3rv7csWNHvUWeNtm9e7f6/PPP9WdKC9KxcOHCyBeSzZs3T29x3ZEfAfI36hqcSw7VI/369VOzZs3Sn6k80DUjUJ7N6w7w+3BM/mgvoDyBtFDdgn3jvUdR+at79+56i0frqW6g37x+/Xoy0yBPUNn+6KOP9Ba/D7+B14OArjniUIYB/g95JSp/UVqQt+iaUlqozBCog3r37q0/Uz7bvn17bP2G80pp7Ny5s97Sb8B14tC+ce6pfFN9tGLFisAOoH0je7q2yJdUj3BQDilPU1roN5gvOiT69OkTmacJV1wc1cp5QEGlgocCMWDAgMgFogizYkTFiv/BxYgqAACVEgrT0KFDdSE3oQaVKgscF42RCTU8qPwBCgm/+JSRCVS8w4cPDxVis4KmDI80mY06GlM6PmW6YcOGBZUQQAVNGQqFCecABYMqbYL+f/r06dqZQIFHw2hCBX7OnDk6c6PgcRtcI6QXBYQqdqTbPN+oGGlfcBIAfv8333wT2KCSIAcRFTycl6lTp2pHicDvQGUFcJ1RUcARpAoDII34PeSsoOJEIcfxzIoKvwd5CfTv31/HId28QoCDgUoOFTYqPFQAb7zxhq7gcC7Ma4iKFowePVotXrxY2+K4jRo10ueZ54vWrVvrLRou/C7YoYKktND+iAULFuhrjfOEc75o0SJ9reHg8LRQJQtnDecS52vQoEHqpZde0r+Hp+W5557TWzSA2NcLL7wQVOJIC2/M0JBiv++//76aNm2aPk+orDZt2mSlhYAt8gj2C9tXX31Vlzmep3BsgEYBlTB+I9JM5ZTXJ8hfyOfoWEycOFEtX75cl1Uci5w9Ds498ijqLZThVq1a6WvG04LzBbBfdAxQbpAvsU8cgzfaaHhRlt988019jlFekZ8RFpeWpk2b6jyAtKCugfOMY/G0tGjRQm/hoOAc4nrC8UQ+QT3AOy44f/iN7777rrZFHYA8hDDsmzuoAGvooA5BWlBvIT1RdQPOF4CziXyAOgLnBucDacG5NME5Rr5Go4cyif0tW7ZM51O+b6J58+bB+cJvofPN7XG+APIkfhN+I5w+1JdIC76boPySY9KmTRvdQUV5ovqNOzTId2gn4GQApAXlCmWVp4WcQDiwaLdwTXAOkQbkB3KkCUoL/g+LJCI95CTwNgLgfOC3Ub5DJxD/g3ILe5OosmLiiouj2jgP2YBKAZWNmWFwfFRwpg1kphkX0FzdEo0FVe6mndnThsNANtQoAjQeJrDB+SRvEeC72XOBDTIXz+hm4/n222/rChEZhnocwEw3MhIqLFTmNErDbVDI6f+RYSkdpmOETE//j+OS84FKmgo0zgv+n8CxAc6leb7fe+893cCh0sK+COrVARRyVHAA+ySH0TzfKKxUaSFtNIJEPSyAwoZjIA1waGifcMLMxhj7RYOEQov0EWa6MbpF15fSjUaPKl1cG3IaAWxxPFTsqFQB0kkVgPlbUHHSvvHbUUEjzWhgCepRAzhIPC04PjXqaETQcBOwxW9D5UzONtJCednMD7j+tG/kXXLAzfOCiohAPuFpQeNKFdqUKVNCvU/YIu/DMSPnD2mh3hLKGoFKkPaNLc4TQANI0D7A/PnzrbSgLNJvQCNGo0AAtsj7GMHDtQRICzmNlF8A8ivtGw0e9U4pDwIz7WhseVrQgNEoAZwas/GALfIorgnlDaSFHG/znKM8wJ5GOWmEwyzjZnlCeiktZIMGEo4PwPmhzwC2KL/IqzRSgf/D9QBm/Yb0wh7lAHUtdQzMsk0dGIDzTWmhOgL5g34D6gazwYYthLTQSCWuP3WqzFEC2MAW1xP5gq5pXFpgQ2mhsoZyQ/UsGm6zA0FpAZQH6TvAKK8J4nDNce1o1MRMi1kHwGmhfZEDhGNTnkJ9ZXYqo9JC5xPguKazAVtX2+uKiyOvnQdBEARBENxtrysuDnEeBEEQBCHPcbW9rrg4xHkQBEEQhDzH1fa64uIQ50EQBEEQ8hxX2+uKi0OcB0EQBEHIc1xtrysuDnEeBEEQBCHPcbW9rrg4qpTzgNeJmq8XzSl7CmJfE50teDyJxJ8HFgRBEISqgqvtdcXFUaWcB/5u8jP6XKfDaS0BWl+AVh3Ec9gQntunlbviMB2HwIFQ4RfQ4Fl+rJtAz+5jsZM4TMeBRHTv3l1v8ZwuPWuLZ3D5okMcegYbz0rjuXpacwHPJuOZcDwLjGeYCTy3Tms04JhIL55jNxefady4sd7i/OC5fTwvbK4fgM9YSwHnAc+m47xioRoskoL/wfPUWFeArxRJ0O/GGgJYYImeC8c1Qlqx0AzWHSDwvDM9C47j4dlxLJxCqzdibQs8n41jY4s1JrCKm/lsP34TPdOM80LPUOM5cPx2LDhFC19hES5aBY7CkGakD2sL4H9wjfBcPNIPkG561hrPguM6/P/2zgC1QSCIogfqgXoWEUG8TW/ZPuGHYXAmYZuWRf4DIdl1NzpZ/B8Sv+xzHMfZxhjqxXzcF8481D+uQQKPWEvkABAowz3d1Jaxz9aBMca8m057u76Kqc3Dx9fn2R7FELEhVASx4YK+bdvZnhO1Mtk4XJkHwmtI/9PFfdQ8UDOFzSi9DwFDlDsU+oFgYx6oFWEyQDAM5iEKv8QOcSIgiC2bB5LoFNuM0MWgEQUrYR6oI+lwCKXEGGEm6RARjOYhxivrszhnjmdd10coD6K6LMuZfhhhfaheHB/mQfHT1J9z5ztmP+oo0da6kiECasJxMx+fS6JkDIIhPZL+DIFO+j5IDiQFUOz7/njN+tDax1xSX+bDsCotlHPHZMRgJgJjYmgL88hYxTAtY4z5Dzrt7foqpjIP8MrPFkM/EfwYjWwcfguCmo1DRhGlr9LV7i+Itcx1ze8rrva7anvGyJjIyPhqTNUOXZ8xxsxIp71dX8V05sEYY4wx76XT3q6vwubBGGOMuTmd9nZ9FTYPxhhjzM3ptLfrqxgyD/wRMJuFvFXoUc3GGGPmID/u2dyP+NTfzIh5+AbnxswP/xgoaAAAAABJRU5ErkJggg==>

[image21]: <data:image/png;base64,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>

[image22]: <data:image/png;base64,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>