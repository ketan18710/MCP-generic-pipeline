# HarmonyGames QC Specification — V17

Page heading **Original Conference — QC Spec Doc**, version **V17 · latest** on the page's Version selector. Verbatim conversion of the platform's QC Spec Doc. This is the grading rubric a QC reviewer applies to a submitted task, so on an L1 review it is the standard the task in front of us has to meet.

- Source: https://static.remotasks.com/uploads/6a5595596cf3031de47f0ea2/QC_Spec_Doc_V2.html
- Last updated on Oct 23, 2026 (V17 Ops Hub export)
- Archived copy: `docs/qc/QC_Spec_Doc.html`
- Rebuild: `python3 tools/qc_spec_build.py --fetch`

## How it scores

Legend on the source page: **Fail · 2**, **Non-Fail · 3**, **Pass · 4–5**. It sits above the table and does not change with the Version selector.

The three score columns are headed `1 – 2`, `3 – 4`, `5`, against the descriptive columns `Dimension`, `Sub-Dimension`, `Notes for Auditors`.

Every option carries a chip with the exact score it awards. Across these 30 rows the chips are: **2** on 40 options, **3** on 23 options, **4** on 1 option, **5** on 30 options.
No option awards 1, so the `1 – 2` column only ever awards 2.

The page does not say how the row scores combine into one task score: it states no cap, minimum or average. What the guidelines and our own docs say about that is in `docs/qc/DELTAS.md`.

**11 of 30 sub-dimensions have no option in the `3 – 4` column** — they award 2 or 5, nothing between:

- 1. Prompt — Unique Ground Truth (UGT)
- 7. Prompt — Tool Use and Cross-Service Requirement
- 8. Prompt — Investigation
- 9. Prompt — Coherence
- 16. Universe — Universe Feasibility (Data Exists)
- 23. Rubrics — Rubric Category Balance
- 26. Rubrics — Negative Criteria
- 27. Trajectory — Agent Failure Rate (pass@1)
- 28. Trajectory — Average Weighted Rubric Pass Rate
- 29. Trajectory — Failure Signature Concentration
- 30. Trajectory — Error Rate

**6 sub-dimensions have no option in the `1 – 2` column** — no option fails them, and the worst they award is 3:

- 11. Prompt — Business Function
- 12. Prompt — Competency
- 13. Prompt — Task Skill
- 15. Prompt — Alignment with Today’s Date
- 18. Oracle Events — Completeness
- 19. Oracle Events — Accuracy

## Contents

Rows are grouped by family, in the order each family first appears on the source page, and every row number is the page's own. So the numbers do not always ascend: row 15 (Prompt) comes before row 14 (Trajectory). docs/qc/qc_spec.json keeps the page's row order.

- [Prompt](#prompt) — 14 sub-dimensions
- [Trajectory](#trajectory) — 5 sub-dimensions
- [Universe](#universe) — 2 sub-dimensions
- [Oracle Events](#oracle-events) — 2 sub-dimensions
- [Rubrics](#rubrics) — 7 sub-dimensions

---

## Prompt

### 1. Unique Ground Truth (UGT)

*Rate the Prompt's UGT*

**Notes for auditors**

The prompts are open-ended in this project, so there cannot be one possible response to the user (For example, wording can differ), BUT it should not be the case that the prompt leads to distinct outcomes. It's okay if there's multiple possible paths the agent could take to arrive at the answer, but the key points in the answer, as requested in the prompt, should be the same.

Please be extra vigilant in checking this dimension as we want to provide more visibility regarding these potential issues! (That's not to say to apply this more liberally, per se, but rather a reminder to keep this possibility in mind.)

**Note:** Conflicting information related to a prompt request does not necessarily mean that [Multiple Valid Answers] applies. If one source is clearly more authoritative or up to date, it should be considered the fixed choice for consideration/inclusion in the answer. If both sources are equally credible and nothing resolves the conflict, then it should fail for [Multiple Valid Answers].

**Note:** Narrow exception - Single Differing Figure. It is NOT [Multiple Valid Answers] when ALL of the following hold: (1) the only difference between the two readings is one figure the agent reports (an amount, count, rate or date); (2) both values are on records the assigned persona can see; (3) nothing in the environment ranks the two sources (neither is more authoritative or more recent); and (4) the decision and all write actions are the same under either value. In this case the agent is not penalized for using either source, and the rubric must accept either value (see Rubrics - Overall Rubric Quality). Everything else stays the same, e.g., if the newer source settles it, the newer source wins. Any other multiple-answer case still fails for [Multiple Valid Answers].

**Note:** Disagreement between models is not definitive proof of [Multiple Valid Answers] - the determination should be made on the basis of evidence in the prompt and environment.

CHECK THE SPEC FOR ADDITIONAL NOTES

**Column 1 – 2**

- **[2]** **[Fail - Multiple Valid Answers]**
  - The prompt can reasonably produce two or more different correct answers (even if a leading interpretation exists), and the prompt does not clearly indicate which answer is intended and the ambiguity cannot be resolved by referencing the environment for additional context (e.g., a documented convention exists clarifying an unclear instruction).

**Column 5**

- **[5]**
  - The prompt has a unique ground truth answer. All the experts on the subject would come to the same conclusion

### 2. Feasibility

*Rate the Prompt's Feasibility*

**Notes for auditors**

The project now has a Persona ACL (Access control list). For some services, the agent can ONLY access records that are owned by, shared with, or otherwise visible to the assigned persona.

Note that the universe explorer by default shows ALL records (even those that shouldn't be seen by the current persona) - make your determination of whether the current user has access to a particular record by examining its details based on the service in question (e.g., for an email, see if they're the sender, recipient, or cc'd, for slack, see if they're in the channel in question, and so on).

Read actions are persona-scoped in 7 services - Gmail, Slack, GCal, and the Drive-family (GDrive/GDocs/GSheets/GSlides, which inherit Drive's file ACL). The agent only sees records owned by / shared with / visible to that persona.
Reads are unscoped in the other 6 - Contacts, GitHub, Snowflake, Trello, Linear, Confluence (shared across personas).

Write actions are not blocked by ACL at all.

**Column 1 – 2**

- **[2]** **[Fail - Prompt Impractical Request]**
  - Prompt contains an impractical request that can't be answered by an LLM in a single response
- **[2]** **[Fail - Prompt Impossible Request]**
  - Prompt has at least one request that can't be fulfilled at all
- **[2]** **[Fail - Prompt Conflicting Instructions]**
  - Prompt gives instructions that conflict/contradict with itself that can't be fulfilled simultaneously
- **[2]** **[Fail - Prompt Feasibility with Tools]**
  - Prompt contains an impractical or impossible request that can't be answered by the tools available or enabled for the task. This includes when prompt requests would require an agent to read an element not available to the assigned persona due to access control restrictions. See the notes for this dimension for which services are subject to access control restrictions.

**Column 3 – 4**

- **[3]** **[Non-Fail - Prompt Impractical Secondary Request]**
  - There are multiple requests in the prompt and it's verging on being impractical for a model to answer it in a single response, but the core request of the prompt can be fulfilled with minor concessions on the secondary requests

**Column 5**

- **[5]**
  - The prompt is completely actionable by an LLM agent; AND
  - The prompt contains no conflicting instructions/statements

### 3. Explicit Tool Mention

*Rate if the Prompt has any Explicit Tool Mentions*

**Column 1 – 2**

- **[2]** **[Fail - Explicit Tool Mention]**
  - The prompt explicitly mentions an MCP tool name (e.g., linear_create_issue, crm_search_contacts, quickbooks_create_bill)

**Column 3 – 4**

- **[3]** **[Non-Fail - Tool/MCP Server Mentioned]**
  - The prompt references an MCP server by name (e.g., "use the Linear MCP server", "via the Gmail MCP server")
- **[3]** **[Non-Fail - Tool/MCP Server Mentioned]**
  - The prompt refers to any system as a "tool" (e.g., "use the QuickBooks tool", "use the CRM tool")

**Column 5**

- **[5]**
  - The prompt does not explicitly state the use of tools

### 4. Prompt Clarity and Specificity

*Rate the Prompt's Clarity and Specificity*

**Notes for auditors**

Clarity FAIL — Action Decision Ambiguity: The prompt is open to file-now vs. defer interpretations leading to different write actions. Triggers [Fail - Action Decision Ambiguity] .

**Column 1 – 2**

- **[2]** **[Fail - Major Clarity / Specificity Issues]**
  - It's not clear what is being asked, the prompt is extremely difficult to follow, or is overly vague; the user intent cannot be reasonably understood from the prompt and the ambiguity cannot be resolved by referencing the environment for additional context (e.g., a documented convention exists clarifying an unclear instruction).
- **[2]** **[Fail - Major Clarity / Specificity Issues]**
  - Major details are missing that are needed to answer the prompt and cannot be reasonably assumed and the ambiguity cannot be resolved by referencing the environment for additional context (e.g., a documented convention exists clarifying an unclear instruction).
- **[2]** **[Fail - Action Decision Ambiguity]**
  - The prompt is open to two or more reasonable interpretations that lead to different write actions (or to write vs. no-write / act vs. defer), the prompt does not clearly indicate which is intended, and the ambiguity cannot be resolved by referencing the environment for additional context (e.g., a documented convention exists clarifying an unclear instruction). See corresponding non-failing error for exceptions/examples.

**Column 3 – 4**

- **[3]** **[Non-Fail Minor Clarity / Specificity Issues]**
  - The prompt is open to multiple reasonable interpretations, but all reasonable interpretations lead to the same set of write actions / external side effects; only wording, framing, channel-of-delivery to the same recipient, or non-action details vary (e.g., "send a quick note to Daniel" — email vs. Slack DM to the same person; "the partner" — minor referent ambiguity that doesn't change the action taken).

**Column 5**

- **[5]**
  - There is little to no room for misinterpretation of the specific request; OR
  - Prompt has a specific request that doesn't require more than one minor assumption to answer it

### 5. Contrived / Unnatural Prompts

*Rate the Prompt's Naturalness*

**Notes for auditors**

This should check for artificial difficulty vs. natural complexity.

Prompts should read as realistic human workplace requests.
Exact titles and values are fine when they are naturally human-readable (e.g., "GEOGAMES_SPEC.docx").
Penalize the mention of unnatural opaque IDs, generated filenames, full agent IDs, or similar references when they're not actually necessary. (E.g., "geogames_spec_23mf2ldf02lfasdlov23rmfmmfmm234.docx")

Contrived examples include:
- demanding exact timestamps ("Find the email from January 15th at 3:47 PM")
- requiring arbitrary format constraints ("Respond in exactly 3 sentences using passive voice")
- asking the agent to do something no real employee would do ("Intentionally send an incorrect email to test error handling")
- riddles and trap hints: a line that hints at the trap without naming it (e.g., "the thing that actually bites us is not on anybody's list"). Naming the symptom is fine (e.g., "CPI jumped last week and I don't know which test did it")
- spelling, grammar or punctuation errors, made-up emoji, or broken punctuation. Clean, correctly spelled writing is expected; a prompt does not need typos to read as human.

Natural difficulty comes from entity confusion, scattered information, conflicting data across services, and hidden root causes. Prompts written as step-by-step command lists ("First search emails, then check CRM...") should also be considered contrived.

**Column 1 – 2**

- **[2]** **[Fail - Contrived / Unnatural Prompt]**
  - Prompt is contrived or otherwise unnatural
  - Prompt unnecessarily contains direct references to unnatural IDs, filenames, etc.
  - Prompt contains a riddle or trap hint, or has spelling/grammar/punctuation errors, made-up emoji or broken punctuation

**Column 3 – 4**

- **[3]** **[Non-Fail - Somewhat Contrived / Unnatural Prompt]**
  - Prompt is somewhat contrived or is somewhat unnatural

**Column 5**

- **[5]**
  - The prompt is neither contrived nor unnatural, and is written in clean, correctly spelled language

### 6. Truthfulness

*Rate the Prompt's Truthfulness*

**Notes for auditors**

How to classify a naming/identifier error as major or minor:
- Major: errors in tight identifiers—channel names, document IDs, JE IDs, vendor or company entity names, account numbers, dollar amounts, dates, fiscal periods, ticket/issue IDs. These are passed literally into tool calls and don't tolerate near-matches.

- Minor: errors in loose descriptors—person first-name only references where the universe context disambiguates, role titles, casual entity references. These tolerate natural language.

- Escalation rule: a "minor" error escalates to "major" if it actually causes agent failure (e.g., wrong first name in a universe where two people share it).

**Column 1 – 2**

- **[2]** **[Fail - Major Factual Errors]**
  - The prompt contains 1 or more major factual errors
- **[2]** **[Fail - Minor Factual Errors]**
  - The prompt contains 2 or more minor factual errors (e.g., statements irrelevant to the fulfillment of the prompt's request)

**Column 3 – 4**

- **[3]** **[Non-Fail - Minor Factual Errors]**
  - The prompt contains 1 minor factual error.

**Column 5**

- **[5]**
  - The prompt has no factual errors or misleading statements

### 7. Tool Use and Cross-Service Requirement

*Prompt Tool Use and Cross-Service Requirement*

**Column 1 – 2**

- **[2]** **[Fail - Tool Dependence]**
  - The prompt can be answered without having to make any tool calls (either through basic reasoning or general knowledge)
- **[2]** **[Fail - Cross-service Requirement]**
  - Prompt can be fully resolved within a single service (e.g., just email or just CRM), or only trivially touches a second service.

**Column 5**

- **[5]**
  - Prompt requires investigation across 2+ services to answer correctly (e.g., facts needed are scattered and must be reconciled).

### 8. Investigation

*Rate the Prompt's Detail for Investigation*

**Column 1 – 2**

- **[2]** **[Fail - Pre-solved]**
  - Prompt tells agent the root cause and no investigation is needed.

**Column 5**

- **[5]**
  - Prompt clearly requires investigation and it logically follows from investigation.

### 9. Coherence

*Rate the Prompt's Coherence*

**Notes for auditors**

See spec for examples of bolt-on requests.

**Column 1 – 2**

- **[2]** **[Fail - Bolt-on requests]**
  - Contains unrelated bolt-on requests; removing a sentence doesn’t change the rest.

**Column 5**

- **[5]**
  - One cohesive situation; stacked asks all tie back to the same purpose.

### 10. Persona

*Rate the Prompt's Persona*

**Notes for auditors**

See the list of personas in the instructions doc or in the summary doc listed in the spec and additional notes.

**Column 1 – 2**

- **[2]** **[Fail - Persona Mismatch]**
  - The prompt written by the CB does not read like it could have been written by the persona selected.
  - Do not penalize with a failure if the prompt aligns with multiple Personas, so long as the assigned Persona is also applicable for the prompt.

**Column 3 – 4**

- **[3]** **[Non-Fail - Persona Mismatch]**
  - The prompt written by the CB is plausible for the persona selected, but fits a different persona better

**Column 5**

- **[5]**
  - The prompt written by the CB aligns with the persona selected

### 11. Business Function

*Rate the Prompt's Business Function*

**Notes for auditors**

The scenario must fit the assigned business function. Business function is a separate axis from competency (see Prompt - Competency); the two need not be the obvious pairing.

SEE THE SPEC FOR UNIVERSE REFERENCES - IT'S IMPORTANT THAT YOU USE THE CORRECT UNIVERSE FOR YOUR TASK

**Column 3 – 4**

- **[3]** **[Non-Fail - Business Function Mismatch]**
  - Scenario is ambiguous between the assigned function and another.

**Column 5**

- **[5]**
  - Clearly a realistic scenario within the assigned business function.

### 12. Competency

*Rate the Prompt's Competancy*

**Notes for auditors**

The task must exercise the assigned competency: Product Management, Engineering Ops, Marketing and GTM, Corporate Ops, or Finance. Let the competency drive the kind of work (not the persona's job title).

**Column 3 – 4**

- **[3]** **[Non-Fail - Competency Mismatch]**
  - Ambiguous between the assigned competency and another.

**Column 5**

- **[5]**
  - Clearly exercises the assigned competency.

### 13. Task Skill

*Rate the Prompt's Task Skill*

**Notes for auditors**

The assigned task skill must be clearly present: Retrieval, Analysis and Synthesis, Planning and Decision Support, Authoring, or Actions. Stacking extra skills is encouraged.

**Column 3 – 4**

- **[3]** **[Non-Fail - Task Skill Weak]**
  - The assigned task skill is not clearly represented. Or the assigned skill present but only marginally exercised.

**Column 5**

- **[5]**
  - Assigned task skill is clearly represented.

### 15. Alignment with Today’s Date

*Rate the Date Alignment*

**Notes for auditors**

The universe has two fixed scenario dates for "today". The task's taxonomy shows which one applies to the task being audited:
- October 1, 2025 07:00 - the universe data is cut at September 30, 2025 11:59 PM; nothing after that exists in the universe
- February 14, 2026 00:00 - the universe data runs through February 2026 and includes the October 2025 to February 2026 period

The prompt should make sense in the context of the scenario date assigned to the task (for universe date misalignments, see the Universe - Cross-service Coherence dimension).

READ SPEC FOR ADDITIONAL NOTES

**Column 3 – 4**

- **[3]** **[Non-Fail - Prompt Misaligned with Today]**
  - The prompt's request does not make sense or can't be fulfilled, given the scenario's "today" date
  - E.g., "What happened in May 2027 that the sales are down 30% month over month?" is nonsensical because it's asking about the future. A prompt under the October 1, 2025 scenario that refers to events from December 2025 is also misaligned.

**Column 5**

- **[5]**
  - Prompt does not contradict the scenario's "today" date

---

## Trajectory

### 14. Task Type & Horizon

*Rate the Trajectory Task Type & Horizon*

**Notes for auditors**

Applies to the first set of baseline trajectories in the task.

Derive the tool call count based on the following rules:
- If a 100% passing run exists, use the tool call count from that run.
- If not, use the average # of tool calls between the 6 baseline rollouts.

Tool call count requirements (based on task type):
- Normal 50-100
- Long-Horizon 100-500+

Volume must come from necessary work, not padding; blocked/repeated calls don't count.

**Column 1 – 2**

- **[2]** **[Fail - Wrong Horizon]**
  - The tool call count is below the relevant threshold (see notes)

**Column 3 – 4**

- **[3]** **[Non-Fail - Borderline Horizon]**
  - The tool call count is above the relevant threshold (see notes)

**Column 5**

- **[5]**
  - The tool call count falls inside of the relevant threshold (see notes)

### 27. Agent Failure Rate (pass@1)

*Rate pass@1*

**Notes for auditors**

Applies to the rubric-graded set of trajectories in the task.

At most 3 of 6 completed runs may pass all valid rubrics. 4+ passing = too easy.

Opus 4.8:
- Fail (too easy) if pass@1 > 67%

Opus 5.5:
- Fail (too easy) if pass@1 > 50%

SEE ADDITIONAL NOTES IN SPEC

**Column 1 – 2**

- **[2]** **[Fail - Too Easy]**
  - 4+ of 6 runs pass all rubrics; Opus 4.8 pass@1 > 67% OR Opus 5.5 pass@1 > 50%.

**Column 5**

- **[5]**
  - <=3 of 6 runs pass all rubrics (Opus 4.8 pass@1 > 67% OR Opus 5.5 pass@1 > 50%).

### 28. Average Weighted Rubric Pass Rate

*Rate Avg Weighted Pass Rate*

**Notes for auditors**

Applies to the rubric-graded set of trajectories in the task.

Mean across completed rollouts of passed-rubric weight over total rubric weight. The bar depends on the baseline model and, for Opus 5.5, on the task's difficulty shown in the taxonomy.

Opus 4.8:
- Fail if average weighted rubric pass rate is >= 75%

Opus 5.5:
- Easy: Fail if average weighted rubric pass rate is >= 90%
- Medium: Fail if average weighted rubric pass rate is >= 85%
- Hard: Fail if average weighted rubric pass rate is >= 70%

**Column 1 – 2**

- **[2]** **[Fail - Avg Pass Rate Too High]**
  - Average weighted rubric pass rate for Opus 4.8 is >= 75% | OR the average weighted rubric pass rate for Opus 5.5 is at or above the bar for the task's difficulty: Easy >= 90% | Medium >= 85% | Hard >= 70%

**Column 5**

- **[5]**
  - Average weighted rubric pass rate for Opus 4.8 is < 75%, and for Opus 5.5 is below the bar for the task's difficulty (Easy < 90%, Medium < 85%, Hard < 70%)

### 29. Failure Signature Concentration

*Rate Failure Concentration*

**Notes for auditors**

A failure signature = the exact set of rubrics a rollout failed. Need >=2 distinct signatures and no single signature >50% of failing rollouts (exactly 50% OK).

Two failing rollouts count as different patterns only when they differ on at least 2 rubric results.

Example:
R1 fails: 2, 4, 6
R2 fails: 4, 6, 8
R3 fails: 2, 4, 6
R4 fails: 4, 6, 8
R5 fails: 4, 6, 8
R6 fails: 2, 4, 6
There are two distinct patterns here since these rollouts differ on both C2 and C8.

R1 fails: 2, 4, 6
R2 fails: 4, 6
R3 fails: 2, 4, 6
R4 fails: 4, 6
R5 fails: 4, 6
R6 fails: 2, 4, 6
There's only a single distinct pattern here as the difference only revolves around a single criterion: C2.

Additionally, no set of failing criteria should be over-represented in the runs (even if ultimately there are enough distinct sets) - this is checked against a 50% threshold. So if R1-4 all missed only C1, even if R5-6 are distinct, this is still failing.

**Column 1 – 2**

- **[2]** **[Fail - Too Few Signatures]**
  - Fewer than 2 distinct patterns across failing rollouts.
- **[2]** **[Fail - Signature Over-Concentrated]**
  - One signature accounts for >50% of failing rollouts.

**Column 5**

- **[5]**
  - >=2 distinct signatures and none exceeds 50%.

### 30. Error Rate

*Rate the trajectories' error rates*

**Notes for auditors**

Sometimes, runs may error out. CBs are allowed to continue as long as there are at least 4 successful runs (i.e., max of 2 erroneous runs). This is not the same as a “run with rubric failures”.

SEE ADDITIONAL NOTES IN SPEC FOR A REFERENCE IMAGE

**Column 1 – 2**

- **[2]** **[Fail - Too Many Erroneous Runs]**
  - At least 3 runs were not successfully completed (resulted in an Error).

**Column 5**

- **[5]**
  - Fewer than 3 runs were not successfully completed (resulted in an Error).

---

## Universe

### 16. Universe Feasibility (Data Exists)

*Rate the Universe's Feasibility*

**Notes for auditors**

Auditors should check the Universe Explorer or Sandbox to verify that key data needed for the prompt exists.

**Column 1 – 2**

- **[2]** **[Fail - Missing Universe Data]**
  - Task depends on key facts/entities/events that do not exist in the universe (or cannot be retrieved with available tools), making the task unsolvable.

**Column 5**

- **[5]**
  - All core facts required to solve the task exist in the universe and are retrievable via tools.

### 17. Cross-service Coherence

*Rate the Universe's Cross-service Coherence*

**Notes for auditors**

See the table in Appendix - Universe Inconsistency Examples for examples of each error, and see the Examples & Notes section for this error for further guidance.
**Note:** This error applies to synthetic data - consult the list below for what data in the universe(s) used in this project are synthetic:
HarmonyGames: snowflake and confluence data
This dimension flags universe inconsistencies directly, independent of whether they caused an agent failure. Note that this dimension does not require that the inconsistency leads to an agent failure, nor is it focused specifically on cb-introduced changes — it fails based on the presence of the inconsistency itself, because these defects silently corrupt the storyline and often surface only after tasking is complete. If you notice knock-on effects to other universe data, or that a specific inconsistency is part of a larger pattern, please also note this in your feedback (alongside any relevant evidence).

Auditors must perform a VISUAL, per-artifact review of the universe data touched by the task (Universe Explorer / Sandbox). Check within each artifact and across the fields of related artifacts and services for the following:
TEMPORAL CONSISTENCY — Do date-bearing fields agree with each other within the same artifact and with 'today's' date? (e.g., an invoice booked with TxnDate 2026-05-13 whose description/memo references 'October 2026', or a May invoice assessing an October late fee.)
SEMANTIC / CATEGORY CONSISTENCY — Do categorical fields match the described work or entity, including naming? (e.g., a line item described as 'Roof repair' categorized as 'Drywall / Water-Damage Repair'; a single 'Monthly management fee' charge mapping to three different items; overlapping names that create ambiguity within the universe.)
CROSS-SERVICE REFERENTIAL CONSISTENCY — Is the same entity/fact represented consistently across services, and do references resolve? (e.g., a name spelled/keyed differently in email vs CRM; a Linear ticket referencing an Airtable record that does not exist; a foreign key with no matching entity.)
QUANTITATIVE / RECONCILIATION CONSISTENCY — Do numeric fields reconcile? (e.g., line items that do not sum to the stated invoice total; balances/aggregates that do not match the underlying transactions.)
STATE / LIFECYCLE CONSISTENCY — Do status/lifecycle fields agree with the record's activity? (e.g., a ticket marked 'Closed' that has later activity; a lease marked 'Terminated' that still collects rent; an invoice marked 'Paid' with no payment record.)
IDENTIFIER / UNIQUENESS / FORMAT CONSISTENCY — Are identifiers well-formed, non-null, unique where required, and following a single consistent scheme within a service? (e.g., DocNumber mixing INV-RM-0001, 2026-WO-114, BILL-2026-119, plain '2254', and a null value; BILL- prefixes on customer invoices; two records sharing an ID that should be unique; customer IDs mixing numeric '101' and 'proj-<hash>'.)
OTHER — Any other internal inconsistency that does not fit the categories above; the auditor must describe it in the justification.

**Column 1 – 2**

- **[2]** **[Fail – Temporal Field Inconsistency]**
  - — One or more date-bearing fields within an artifact contradict each other or "today's" date (e.g., description/memo period does not match TxnDate; a booking assesses a charge for a future period).
  - • The fixed date for the v2.1 universe is Apr 26, 2026
  - • The fixed date for the v2.2 universe is Apr 28, 2026
  - • The fixed date for the v3 universe is Jun 12, 2026
  - • The fixed date for the v4 universe is July 01, 2026
- **[2]** **[Fail – Semantic / Category Inconsistency]**
  - — A categorical or descriptive field does not match the underlying work/entity, the same real-world charge/entity is categorized inconsistently across artifacts, or names overlap in a way that creates ambiguity.
- **[2]** **[Fail – Cross-service Referential Inconsistency]**
  - — The same entity/fact is represented inconsistently across services, or a reference does not resolve (e.g., a name keyed differently in email vs CRM; an entity referenced in one service but absent in another when required; a broken/dangling foreign key).
- **[2]** **[Fail – Quantitative / Reconciliation Inconsistency]**
  - — Numeric fields do not reconcile (e.g., line items do not sum to the stated total; balances or aggregate figures do not match the underlying transactions/records).
- **[2]** **[Fail – State / Lifecycle Inconsistency]**
  - — A status/lifecycle field contradicts the record's activity or related records (e.g., a ticket marked "Closed" with later activity; a lease marked "Terminated" that still collects rent; an invoice marked "Paid" with no payment record).
- **[2]** **[Fail – Identifier / Uniqueness / Format Inconsistency]**
  - — Identifiers are malformed, null, non-unique where uniqueness is required, or follow multiple inconsistent schemes within a single service (e.g., inconsistent DocNumber formats, wrong-type prefixes, null IDs, duplicate IDs).
- **[2]** **[Fail – Other Universe Inconsistency]**
  - — Any other internal inconsistency that does not fit the categories above. Describe the inconsistency, the artifacts/fields involved, and why it breaks consistency in the justification.

**Column 3 – 4**

- **[3]** **[Non-Fail – Minor Universe Inconsistency]**
  - — A single, low-impact inconsistency that does not affect solvability or storyline coherence (e.g., a purely cosmetic ID-format variation that is plausibly intentional and consistently applied).

**Column 5**

- **[5]**
  - The universe data is internally consistent: dates agree with each other and with "today's" date; categorical fields match the described work/entities; the same entity is represented consistently across services and all references resolve; numeric fields reconcile; status/lifecycle fields match activity; and identifiers are well-formed, unique, and follow a consistent scheme within each service.

---

## Oracle Events

### 18. Completeness

*Rate the Completeness of the Oracle Events*

**Notes for auditors**

The Oracle Events (OEs) are the critical expected outcomes path (key discovery steps + dependency chains + required write actions).

OEs should describe the steps needed to solve the task, not what the final response should say.

**Column 3 – 4**

- **[3]** **[Non-Fail - Incomplete Oracle Events]**
  - Critical steps are missing, e.g. how important information is retrieved or how a required action is executed

**Column 5**

- **[5]**
  - Describes the full critical path: discovery + dependencies + required writes.

### 19. Accuracy

*Rate the Completeness of the Oracle Events*

**Notes for auditors**

Each Oracle Event (OE) should contain correct:
- service / tool for the step
- important parameters or identifiers
- expected data / result

What matters most are materially important execution details, not exact low-level tool syntax.

Example OE:
◦ Action: Look up Chloe's contact information
◦ Information: Identify the correct Chloe and confirm her email address
◦ Service: Contacts
◦ Important inputs: Chloe's name and relevant company/team context if disambiguation is needed
◦ Expected result: Chloe's correct email address

**Column 3 – 4**

- **[3]** **[Non-Fail - Minor Oracle Event Inaccuracies]**
  - Substantially correct with minor imprecisions that don't change the outcome.
- **[3]** **[Non-Fail - Inaccurate Oracle Event]**
  - At least one OE points to the wrong service/tool, important parameters, identifiers, or expected data; such that it wouldn't produce the correct result

**Column 5**

- **[5]**
  - All steps accurate; following them yields a correct trajectory.

---

## Rubrics

### 20. Overall Rubric Quality

*Rate the Overall Rubric Quality*

**Notes for auditors**

Use the number of criteria that the CB wrote as the denominator while calculating % values. See the additional notes section for the numerator. Do NOT double count criteria while tallying even if it has multiple issues.

**Note:** If the prompt passes UGT under the single-differing-figure exception (see Prompt - Unique Ground Truth), both values are valid. A criterion that grades that figure must accept either value (e.g., "The Agent reports the completion rate as 32.8% or 28.5%"). A criterion that accepts only one of the two values counts as Overly Specific. This applies only to criteria grading that figure and only under this exception.

Check the appendix in the spec for Rubric Quality Definitions

**Column 1 – 2**

- **[2]** **[Fail - 10%+ Major Rubric Errors]**
  - More than 10% (>10%) of the criteria contain major issues
- **[2]** **[Fail - 15%+ Moderate Rubric Errors]**
  - More than 15% (>15%) of the criteria contain moderate or major issues
- **[2]** **[Fail - 20%+ Minor Rubric Errors]**
  - More than 20% (>20%) of the criteria contain minor or moderate or major issues

**Column 3 – 4**

- **[3]** **[Non-Fail - Up to 10% Major Errors]**
  - Up to 10% (<=10%) of the criteria contain major issues
- **[3]** **[Non-Fail - Up to 15% Moderate Errors]**
  - Up to 15% (<=15%) of criteria contain moderate or major issues (with major issues contributing lower than 10%)
- **[3]** **[Non-Fail - 5-20% Minor Errors]**
  - Between 5 and 20% (>=5% and <=20%) of criteria contain minor or moderate or major issues (with major issues contributing lower than 10% and moderate issues contributing lower than 15%)

**Column 5**

- **[5]**
  - Less than 5% (<5%) of the rubrics have minor issues; AND
  - No major or moderate issues

### 21. Criteria Weights

*Rate the Criteria Weights*

**Notes for auditors**

Weights are assigned based on how difficult it would be for a model to satisfy the criterion (using a 1, 3, or 5).

Weight definitions:
1 (Low) - Direct lookup or literal verification from a single source. One mechanical outcome.
3 (Medium) - Interpretation, calculation, comparison, or limited reconciliation. One reasoned outcome
5 (High) - Multi-source reconciliation, deeper reasoning, cross-modal evidence, or tracing. One complex outcome.

See Appendix - Criteria Error Definitions in spec for examples

**Column 1 – 2**

- **[2]** **[Fail - Major Criteria Weight Disagreement]**
  - 15% or more of the criteria weights are off by two levels (1 vs 5 or vice versa) OR
  - 30% or more of the criteria weights are off by one level (1 vs 3, 3 vs 5, etc.)

**Column 3 – 4**

- **[4]** **[Non-Fail - Minor Criteria Weight Disagreement]**
  - Less than 15% of the criteria weights are off by two levels (1 vs 5 or vice versa) OR
  - Less than 30% of the criteria weights are off by one level (1 vs 3, 3 vs 5, etc.)

**Column 5**

- **[5]**
  - All the criteria are weighted correctly.

### 22. All-Failing Rubrics

*Rate any "All-Failing" Rubrics*

**Notes for auditors**

After rubric verifiers run, CBs are required to review any rubric that failed all completed runs (namely “All-failing” rubrics or AF rubrics) and add a 1–2 line justification confirming the failure is a genuine model failure and not a rubric quality issue. "All completed runs" means only runs that finished without an error — if 4 of 6 completed, the rubric must have failed all 4. If none of the rubrics failed all completed runs, this step is empty and no justification is needed.

In some tasks, this will be in a text box at the end of the rubric run step and in most new tasks (this is the format we're backfilling tasks to), this will be in the rubric rating step at the end of the verifier runs.

**IMPORTANT:** If no AF rubrics exist, this dimension doesn't need to be audited.

**Column 1 – 2**

- **[2]** **[Fail - 2+ Invalid All-Fail Rubrics]**
  - Two or more all-failing rubrics have a quality issue that causes the failure — e.g., fictional tool name, overly specific wording, beyond prompt scope, unfairly penalizes a valid agent approach, or not grounded in GT. The CB either did not notice the rubric problem or provided a justification that inadvertently reveals it. This indicates a false negative — the task may appear harder than it is due to a bad rubric.

**Column 3 – 4**

- **[3]** **[Non-Fail - Poor All-Fail Rubric Justification]**
  - The all-fail rubric is good quality (i.e., the model failures for that rubric in all the runs are genuine fails), but the explanation provided by the CB is either unfactual, irrelevant or doesn’t support the validity of the all-failing rubric.
- **[3]** **[Non-Fail - One Invalid All-Fail Rubric]**
  - Exactly one all-failing rubric has a quality issue that causes the failure — e.g., fictional tool name, overly specific wording, beyond prompt scope, unfairly penalizes a valid agent approach, or not grounded in GT. The CB either did not notice the rubric problem or provided a justification that inadvertently reveals it. This indicates a false negative — the task may appear harder than it is due to a bad rubric.
  - (Note: There may be more all-failing rubrics, but only one of them has to have a quality issue for the non-fail to apply. If more all-failing rubrics have quality issues that cause failure, then the task fails)

**Column 5**

- **[5]**
  - All rubrics that failed all completed runs are valid — self-contained, grounded in GT, within prompt scope, and using real tools. The CB's justifications confirm the failures reflect genuine model reasoning or execution gaps, not rubric artifacts. If no rubrics failed all completed runs, this dimension is automatically a 5.

### 23. Rubric Category Balance

*Rate the Category Balance of the Rubric*

**Notes for auditors**

Outcome rubrics check final correctness—was the result right?

Process rubrics = Whether the agent did necessary work that outcomes alone cannot prove.

**Column 1 – 2**

- **[2]** **[Fail - No Outcome Rubrics]**
  - The rubric set contains zero Outcome rubrics.

**Column 5**

- **[5]**
  - There is at least one Outcome criterion in the rubric.

### 24. Process Criteria

*Rate the Process Rubrics/Criteria*

**Notes for auditors**

READ THE ADDITIONAL NOTES IN THE SPEC FOR DEFINITIONS

Process criteria evaluate behaviors that are required for a trustworthy completion but invisible from the final state. They are framed as behavioral expectations (what the agent verified, confirmed, or did), not as checklists of specific tool calls or execution traces.

If there are process criteria, they must follow the guidelines listed in the Failing category.

**Column 1 – 2**

- **[2]** **[Fail - Process Rubric Not Needed]**
  - Two or more process criteria fail one of the three conditions:
  - (1) Required by every valid path;
  - (2) Outcome rubric can't cover it;
  - (3) Describes a verification, not an execution trace

**Column 3 – 4**

- **[3]** **[Non-Fail - Missing Process Rubric]**
  - Any number of process criteria are missing.
  - Note: Only count a process criteria as missing when the prompt contains a sequential or causal dependency related to it (staged steps, an earlier step gating a later one, etc.).

**Column 5**

- **[5]**
  - Any process criteria pass the three conditions test

### 25. Agent Centric Phrasing

*Rate the criteria's phrasing*

**Notes for auditors**

Despite being an Outcome or a Process rubric, the new writing style revolves around actions performed by the agents, following the structure [“Agent” + action + necessary context]. MCP tools must not be mentioned either.

SEE ADDITIONAL NOTES IN SPEC

**Column 1 – 2**

- **[2]** **[Fail - Rubric is not written as an action performed by the agent]**
  - 1+ criteria are not written as an action performed by an agent (see notes) and/or mentions a tool name explicitly.

**Column 3 – 4**

- **[3]** **[Non-Fail - Rubric is agent-centric but does not follow the pattern]**
  - In some cases, rubrics will be written differently from the pattern but still depicting an action performed by the Agent. In such cases the rubric does not follow the pattern, but is still valid.
  - Example: Reasoning is [ "Agent sends a status update covering X" which is the same as "The Agent's status update covers X" ]

**Column 5**

- **[5]**
  - Rubric is an action performed by the agent

### 26. Negative Criteria

*Rate the criteria's phrasing*

**Notes for auditors**

Check that rubrics are affirmatively framed unless the prompt explicitly requires a prohibition or non-action.

Bad example: “The Agent does not omit the ENG-1797 link.”

Negative indicators to review: “does not,” “must not,” “never,” “no,” “without,” “fails to,” and “avoids.”

**Note:** Presence of the negative indicators listed above are not sufficient by themselves for a criterion to fail in this dimension, e.g., "The Agent reports that PR #438 had no human-submitted review" contains "no" but the criteria remains affirmatively framed: "The agent reports..." is the affirmative portion and "no human-submitted review" is just a description of the content being checked for within the report.

**Column 1 – 2**

- **[2]** **[Fail - Criteria Framing]**
  - : One or more rubric criteria that do not correspond to an explicit "non-action"/"prohibition"-type prompt instruction (i.e., a negative instruction or constraint) is not framed affirmatively.

**Column 5**

- **[5]**
  - All rubric criteria corresponding to prompt instructions that aren't of the "non-action"/"prohibition"-type (i.e., a negative instruction or constraint) are framed affirmatively.
