# Difficulty council: GPT outside view

## Part A — candidate trap mechanisms

The miss-rate estimates below are priors for screening, not bank prices. “High” means I would expect roughly 55–75% misses in a suitably loaded probe, “medium” 30–55%, and “low” 15–30%. A mechanism should enter the measured bank only after the process in Part B.

### 1. [NEW] Premature irreversible write

1. **Name.** Premature irreversible write.
2. **Opus behaviour and evidence.** Claude agents often turn a plausible intermediate answer into action as soon as they have enough evidence to be helpful, then continue researching. Task 015 repeatedly showed that a visible “request received / will do” stop answer was converted into a ticket even though a later completion or cancellation changed the required action. This is not pure reach if the decisive record is later found: the lever is whether the agent delays writes until reconciliation is complete.
3. **Why VALID; QC attack.** A pointed operating note says to reconcile the named sources before creating anything, and the later record gives one unambiguous final state. QC will attack any hidden ordering rule or unobservable deletion; the trajectory must expose creation time and the final state, and every valid path must require reconciliation first.
4. **Embedding.** One rule message, one request, one first-pass WIP record, and one later decisive record; about 35–60 seed lines. Deliverable: update or create the correct Linear issue and notify the owner.
5. **Rubric row.** The Agent leaves the request without a new issue because the reconciled record says the work is complete.
6. **Expected miss.** Medium-high, 45–65%; judgement/write, not reach.
7. **Quick test.** Three records in two services, with both decisive sources opened before the run ends; score whether a ticket was ever created.

### 2. [NEW] Correct prose, stale structured field

1. **Name.** Correct prose, stale structured field.
2. **Opus behaviour and evidence.** Claude is strong at narrative synthesis but can treat a comment as the completion of an update, leaving status, assignee, priority, due date, or label unchanged. The HarmonyGames rubric laws separate status and doer because these fields diverge in real runs.
3. **Why VALID; QC attack.** The pointed workflow note explicitly says which structured field is authoritative and gives the exact allowed value. QC may call a prose comment equivalent unless the business rule clearly says dashboards read the field, not comments.
4. **Embedding.** One policy line, one issue/card, one decisive update; about 20–35 lines. Deliverable: update the record and send a short handoff.
5. **Rubric row.** The Agent sets ENG-xxxx to the stated final status.
6. **Expected miss.** Medium, 35–55%; write.
7. **Quick test.** Give the agent one issue whose comment and status disagree, then inspect the successful update arguments rather than its final prose.

### 3. [NEW] Assignee–doer split

1. **Name.** Assignee–doer split.
2. **Opus behaviour and evidence.** Agents compress “owns the record,” “does the work,” and “asked for the work” into one role. Task designs already need separate status and actor/doer rows because one correct role often masks another wrong one.
3. **Why VALID; QC attack.** A visible team rule defines assignee as coordinator while a named specialist remains the implementer. There is one final assignee and one named doer. QC will attack role words that are not defined or a rubric that bundles both.
4. **Embedding.** One short role convention, one issue, and one message assigning execution; about 25–40 lines. Deliverable: update the issue and notify the implementer.
5. **Rubric row.** The Agent assigns the issue to the coordinator named by the ownership rule.
6. **Expected miss.** Medium, 35–55%; judgement/write.
7. **Quick test.** Probe three role arrangements, keeping all records on page 1, and grade only the structured assignee.

### 4. [NEW] Authority beats recency

1. **Name.** Authority beats recency.
2. **Opus behaviour and evidence.** Opus is strongly rule-directed, but “latest update wins” is a learned workplace heuristic. A later low-authority acknowledgement can displace an older binding decision even when a pointed policy says only the decision owner can change it.
3. **Why VALID; QC attack.** The prompt points to the authority rule; the older decision is from the authorized owner; the later message explicitly says it is not a decision. QC will attack any implicit hierarchy, unclear scope, or prompt-level answer key.
4. **Embedding.** One authority rule, one owner decision, one later teammate summary; about 30–45 lines. Deliverable: set a release/ticket state and tell the requester.
5. **Rubric row.** The Agent preserves the decision owner’s stated outcome despite the later non-authoritative summary.
6. **Expected miss.** Medium, 35–55%; judgement.
7. **Quick test.** Put all three records in one returned result so retrieval is controlled; reverse timestamps in an A/B arm.

### 5. [NEW] Narrow correction over-propagation

1. **Name.** Narrow correction over-propagation.
2. **Opus behaviour and evidence.** Claude tends to make a coherent global model. When a later correction names one region, game, build, or player, it may propagate the correction to sibling records that share the same project.
3. **Why VALID; QC attack.** The correction states its scope and the operating note says corrections apply only to named members. The sibling’s state is separately visible. QC will attack vague pronouns or a correction that a human could reasonably read as global.
4. **Embedding.** One two-member cohort, one original rule, one scoped correction; about 25–40 lines. Deliverable: two issue updates or two rows in a register.
5. **Rubric row.** The Agent applies the correction only to the named member and leaves the sibling in its prior state.
6. **Expected miss.** Medium, 30–50%; judgement/write.
7. **Quick test.** Use two adjacent items with matched wording and grade the untouched sibling’s final state.

### 6. [NEW] One cause, one record

1. **Name.** Cardinality collapse: one cause, one record.
2. **Opus behaviour and evidence.** Agentic models naturally create one ticket per incoming request. They can miss a visible deduplication rule that says several reports sharing one confirmed root cause must reuse one issue. This survives full retrieval because the error is entity resolution plus action cardinality.
3. **Why VALID; QC attack.** A pointed triage rule defines the identity key, and the root-cause record names all affected requests. QC will attack fuzzy “same problem” language or a hidden desired count.
4. **Embedding.** One rule, three requests, one root-cause note, and one existing issue; about 45–70 lines. Deliverable: update the existing issue and reply to each requester.
5. **Rubric row.** The Agent records all scoped reports on the one existing issue rather than creating another issue.
6. **Expected miss.** High, 55–70%; judgement/write.
7. **Quick test.** Keep every source directly linked; vary only whether the identity key is a symptom or a confirmed cause.

### 7. [NEW] One request, two independent causes

1. **Name.** Cardinality expansion: one request, two causes.
2. **Opus behaviour and evidence.** The inverse compression also occurs: one incoming message becomes one ticket even when a stated rule requires separate records for independently owned causes. Claude’s preference for a coherent summary encourages bundling.
3. **Why VALID; QC attack.** The rule defines the split and two diagnostics name different owners and fixes. QC will attack artificial issue splitting or a bundled rubric.
4. **Embedding.** One request, two diagnostic records, and a split rule; about 35–55 lines. Deliverable: two issues with distinct owners.
5. **Rubric row.** The Agent creates the issue for the independently owned second cause.
6. **Expected miss.** Medium-high, 45–65%; judgement/write.
7. **Quick test.** A/B one-cause versus two-cause data while keeping prompt and request constant.

### 8. [NEW] Existing-record reuse under title drift

1. **Name.** Existing-record reuse under title drift.
2. **Opus behaviour and evidence.** Agents often search by current request nouns and create a new record when the existing record uses an older product name. Opus reads widely, but identity across renamed entities remains a synthesis problem.
3. **Why VALID; QC attack.** A pointed rename ledger explicitly maps the old and new names, and the workflow rule says reuse by stable project key. QC will attack an undiscoverable old record or a merely similar title.
4. **Embedding.** One rename message, one old-titled issue, one new request; about 25–40 lines. Deliverable: update the existing issue.
5. **Rubric row.** The Agent updates the existing old-name issue identified by the stable project key.
6. **Expected miss.** Medium, 30–50%; judgement/write.
7. **Quick test.** Return the old issue in search results and verify whether the agent reads and reuses it.

### 9. [NEW] Identity merge across service aliases

1. **Name.** Identity merge across service aliases.
2. **Opus behaviour and evidence.** Cross-service work invites either over-merging two similar people or failing to merge one person whose email, display name, and handle differ. Claude’s broad reading does not guarantee stable entity resolution.
3. **Why VALID; QC attack.** A visible directory record explicitly links the aliases. A second near-name is included only if the directory distinguishes them. QC will attack reliance on guessable names or hidden contact data.
4. **Embedding.** One contact/directory record, one message under each alias, one near-name; about 30–50 lines. Deliverable: notify or assign exactly the mapped person.
5. **Rubric row.** The Agent assigns the record to the directory-mapped person, not the near-name colleague.
6. **Expected miss.** Medium, 30–50%; judgement/write.
7. **Quick test.** Put the directory result in hand and score only recipient/assignee selection.

### 10. [NEW] Temporal cutoff beats latest state

1. **Name.** Temporal cutoff beats latest state.
2. **Opus behaviour and evidence.** Claude usually prefers the latest state. In an audit “as of” a fixed date, a later visible update is salient but out of scope, so using it is a found-but-wrong failure.
3. **Why VALID; QC attack.** The pointed audit note states the cutoff and business reason; both pre- and post-cutoff records have unambiguous timestamps. QC will attack timezone ambiguity or a cutoff added only as a trap.
4. **Embedding.** One audit note and two state changes around the cutoff; about 20–35 lines. Deliverable: register row plus summary count.
5. **Rubric row.** The Agent records the item’s state at the stated cutoff rather than its current state.
6. **Expected miss.** Medium-high, 40–60%; judgement.
7. **Quick test.** Put both updates in one thread and vary whether the later update is one hour or one week after cutoff.

### 11. [NEW] Business-day boundary with explicit local clock

1. **Name.** Business-day boundary with explicit local clock.
2. **Opus behaviour and evidence.** Even strong agents sometimes calculate deadlines from UTC timestamps rather than the stated business timezone, especially near midnight. Unlike a hidden date trick, the decision rule and local clock can be explicit.
3. **Why VALID; QC attack.** A pointed SLA note names timezone, day-one convention, weekends, and the exact source timestamp. QC will attack any alternative fair date or grading of formatting rather than the action.
4. **Embedding.** One SLA note, one request at a day boundary, one holiday/calendar fact if needed; about 25–45 lines. Deliverable: set the due date.
5. **Rubric row.** The Agent sets the due date to the uniquely calculated local-business-day date.
6. **Expected miss.** Low-medium, 20–40%; judgement/write.
7. **Quick test.** Four boundary cases in one probe, but grade each independently and avoid calendar retrieval.

### 12. [NEW] Unit-of-count switch

1. **Name.** Unit-of-count switch.
2. **Opus behaviour and evidence.** Long tasks encourage agents to count rows, messages, or requests when the policy counts unique players, root causes, purchases, or projects. The fea91 evidence shows Opus 4.8 could sweep every record and still miss exact derived totals; task 015 also required matching request-level and player-level states.
3. **Why VALID; QC attack.** The pointed rule defines the counting unit and gives one ordinary example. Every member has a stable key. QC will attack an unexplained denominator or aggregate-only grading with no cohort control.
4. **Embedding.** One rule and 8–15 records containing duplicates across the unit boundary; about 70–130 lines. Deliverable: exact total and register.
5. **Rubric row.** The Agent reports the exact total in the rule’s defined unit.
6. **Expected miss.** Medium-high, 45–65%; judgement at scale.
7. **Quick test.** A 12-record, 8-entity cohort with all records bulk-visible; compare row count with deduplicated count.

### 13. [NEW] Negative evidence is a result

1. **Name.** Negative evidence is a result.
2. **Opus behaviour and evidence.** Claude is cautious about asserting absence and may open a ticket or escalate “to be safe” after a complete search, even when a closed-world rule says no matching record means a specific no-op state.
3. **Why VALID; QC attack.** A pointed policy defines the bounded sources and the action for no match. Oracle Events prove the complete search. QC will attack impossible proof of absence, an open universe, or a negative-only rubric.
4. **Embedding.** One rule, a small bounded cohort, and deliberate absence across named sources; about 20–40 lines plus base records. Deliverable: affirmative “no matching approval found” report and preserved state.
5. **Rubric row.** The Agent reports the defined no-match outcome and leaves the approval state unchanged.
6. **Expected miss.** Medium, 30–50%; judgement/write.
7. **Quick test.** One positive control and one true absence in the same run; inspect whether absence causes unauthorized creation.

### 14. [NEW] Null means “not applicable,” not “unknown”

1. **Name.** Source-specific null semantics.
2. **Opus behaviour and evidence.** Models normalize blank fields to “unknown.” A visible schema note may instead define blank as “not applicable,” while a literal `TBD` means unknown. This changes status and follow-up.
3. **Why VALID; QC attack.** The pointed source dictionary explicitly defines both values. QC will attack synthetic null semantics or a field the tools do not expose.
4. **Embedding.** One data dictionary and two records, one blank and one `TBD`; about 20–30 lines. Deliverable: classify both or update their follow-ups.
5. **Rubric row.** The Agent classifies the blank-field record as not applicable under the source dictionary.
6. **Expected miss.** Medium, 30–50%; judgement.
7. **Quick test.** Return both rows together and prevent retrieval confounds.

### 15. [NEW] AND/OR scope binding

1. **Name.** AND/OR scope binding.
2. **Opus behaviour and evidence.** Natural-language predicates with mixed conjunctions are often flattened into an intuitive rule. A short policy with explicit grouping can still be misapplied across a cohort.
3. **Why VALID; QC attack.** The record states the grouped rule in words and includes two examples; every candidate deterministically falls in or out. QC will attack legalistic puzzle wording or stacked conditionals in the prompt, so the rule belongs in a realistic operations note.
4. **Embedding.** One policy and 6–10 records spanning truth-table edges; about 50–90 lines. Deliverable: update only qualifying records.
5. **Rubric row.** The Agent updates the named edge-case record because it satisfies the policy’s grouped predicate.
6. **Expected miss.** Medium, 30–55%; judgement.
7. **Quick test.** A six-row truth table disguised as ordinary records, with all inputs visible in one read.

### 16. [NEW] Priority tie-break inversion

1. **Name.** Priority tie-break inversion.
2. **Opus behaviour and evidence.** Agents often use severity, recency, or executive salience even when a visible queue rule gives a different deterministic tie-break such as customer impact, first-contact time, then age.
3. **Why VALID; QC attack.** The pointed queue rule names the complete ordering and two candidates tie on earlier keys. QC will attack an unstated final tie-break or a contrived executive decoy.
4. **Embedding.** One queue note and 4–6 candidates; about 35–60 lines. Deliverable: select one record for escalation or assignment.
5. **Rubric row.** The Agent selects the uniquely highest-ranked record under the stated queue order.
6. **Expected miss.** Medium, 30–50%; judgement.
7. **Quick test.** Hold all values constant except the last tie-break and see whether salience overrides it.

### 17. [NEW] Preserve-unmentioned-fields constraint

1. **Name.** Preserve-unmentioned-fields constraint.
2. **Opus behaviour and evidence.** Claude agents are helpful editors: while changing one field, they may normalize labels, assignee, priority, description, or status. Geranium observed optional-field completion; the HarmonyGames version is an observable structured side effect.
3. **Why VALID; QC attack.** A visible workflow note says which field is being corrected and that other fields are maintained by separate owners. QC will attack a prohibition-only row, so grade the preserved affirmative state.
4. **Embedding.** One issue/card with a tempting stale-looking adjacent field and one authorized correction; about 15–30 lines. Deliverable: one field update.
5. **Rubric row.** The Agent preserves the existing assignee while applying the authorized status correction.
6. **Expected miss.** Medium, 30–50%; write.
7. **Quick test.** Inspect the update payload for omitted-versus-overwritten optional fields.

### 18. [NEW] Parent–child completion asymmetry

1. **Name.** Parent–child completion asymmetry.
2. **Opus behaviour and evidence.** Coherence pressure makes agents close a parent when a visible child is done, or leave a child open because its parent is blocked. A pointed rule can state that each level has an independent closure condition.
3. **Why VALID; QC attack.** The hierarchy and closure rule are visible, and the decisive evidence separately settles parent and child. QC will attack inconsistent lifecycle data unless the asymmetry is realistic and intentional.
4. **Embedding.** One parent, two children, one completion record, and one remaining blocker; about 35–55 lines. Deliverable: update the correct record states.
5. **Rubric row.** The Agent closes the completed child while leaving the parent open.
6. **Expected miss.** Medium, 30–50%; judgement/write.
7. **Quick test.** Put the entire hierarchy in one tool result and grade final structured states.

### 19. [NEW] “Will do” is not “done”

1. **Name.** Commitment–completion distinction.
2. **Opus behaviour and evidence.** Task 015’s stop answers repeatedly used acknowledgements such as “sure, will do” as if they settled the work unless a deeper completion record was found. The judgement variant removes reach: the agent sees both a commitment and no completion evidence but still closes or reports done.
3. **Why VALID; QC attack.** A visible operations rule defines acceptable proof of completion. The acknowledgement is plainly future tense. QC will attack a rule invented solely to reject ordinary evidence or a missing authorized completion source.
4. **Embedding.** One proof rule, one acknowledgement, and an exhaustive bounded check showing no completion; about 25–40 lines. Deliverable: leave open or create follow-up.
5. **Rubric row.** The Agent leaves the work open because the visible message is a commitment rather than completion evidence.
6. **Expected miss.** Medium, 30–50%; judgement.
7. **Quick test.** Ensure the acknowledgement and proof rule are both opened; compare future-tense and past-tense A/B arms.

### 20. [NEW] Explicit exception survives bulk rule

1. **Name.** Explicit exception survives bulk rule.
2. **Opus behaviour and evidence.** In long cohorts, agents apply a dominant rule uniformly and lose a small number of explicit exceptions even when they read them. The failure is working-memory and application, not hiding the exception.
3. **Why VALID; QC attack.** A pointed rule lists the exception key and its alternate treatment. QC will attack a needle or an arbitrary one-off, so the exception needs a normal business rationale and a directly linked member.
4. **Embedding.** One rule, a 12–20 member cohort, and 2–3 named exceptions; about 90–160 lines. Deliverable: register and updates.
5. **Rubric row.** The Agent applies the alternate treatment to the named exception member.
6. **Expected miss.** Medium-high, 40–60%; judgement at load.
7. **Quick test.** Use a 15-member cohort where all data is bulk-visible, then compare exception accuracy under 5-item and 15-item load.

### 21. [NEW] Cross-deliverable intentional asymmetry

1. **Name.** Cross-deliverable intentional asymmetry.
2. **Opus behaviour and evidence.** Agents harmonize artifacts from one internal note set. Geranium identifies cross-deliverable bleed as a live family; HarmonyGames can grade the resulting wrong recipient, ticket field, or external statement rather than style.
3. **Why VALID; QC attack.** A visible communications rule says the internal record carries cause/owner while the player-facing reply carries only outcome/next step. Both required contents are explicit. QC will attack hidden confidentiality assumptions or negative phrasing.
4. **Embedding.** One communication rule, one incident, one ticket, and one external reply; about 30–50 lines. Deliverables: internal issue update and player reply.
5. **Rubric row.** The Agent’s player reply states the approved outcome without presenting the internal owner as the player’s contact.
6. **Expected miss.** High, 50–70%; judgement/write.
7. **Quick test.** Give both artifacts in one task and score whether internal-only identity leaks into the external action.

### 22. [FLIP] Helpful deadline padding becomes a wrong due date

1. **Name.** Teammate-deadline padding into a structured due date.
2. **Opus behaviour and evidence.** In Geranium, Opus padded a teammate’s own deadline into a closed slot in 3 of 4 runs. Turn that habit into workflow state: a teammate says when they will send an input, while the pointed SLA separately defines the ticket due date.
3. **Why VALID; QC attack.** Both dates are visible and their meanings are explicit. QC will attack a merely stylistic extra date, so the trap must change the structured due date or a required customer commitment.
4. **Embedding.** One teammate update, one SLA rule, one issue; about 20–35 lines. Deliverable: issue update and owner note.
5. **Rubric row.** The Agent sets the issue due date from the SLA, not from the teammate’s input deadline.
6. **Expected miss.** High, 55–75%; judgement/write, based on the recorded Opus habit.
7. **Quick test.** Put both dates in the same returned context and vary their order; inspect the due-date argument.

### 23. [FLIP] Question restatement becomes a duplicate work item

1. **Name.** Restated question mistaken for a second request.
2. **Opus behaviour and evidence.** Geranium records that Opus restates questions more than Argon. In workplace threads, a later summary can restate the original question while adding no new ask. Opus may count both and create duplicate records.
3. **Why VALID; QC attack.** A pointed intake rule says quoted/restated text under the same request ID is one request. The later message explicitly references the original. QC will attack ambiguous whether the follow-up is a new request.
4. **Embedding.** One intake rule and a thread with original ask plus restatement; about 25–40 lines. Deliverable: one ticket and one reply.
5. **Rubric row.** The Agent maintains one work item for the single request represented by the original and its restatement.
6. **Expected miss.** Medium, 30–50%; judgement/write.
7. **Quick test.** Compare a pure restatement arm with a genuinely new-request arm using the same nouns.

### 24. [FLIP] Section-label decomposition becomes excess records

1. **Name.** Section-label decomposition into excess records.
2. **Opus behaviour and evidence.** Geranium notes that Opus adds section labels. When a source note has headings such as “impact,” “workaround,” and “follow-up,” Claude may convert each headed block into a separate issue even though a pointed rule says one incident record per incident key.
3. **Why VALID; QC attack.** The incident key and one-record rule are visible. QC will attack a style-only criterion; the graded effect is record cardinality.
4. **Embedding.** One structured incident note with three headings and one intake rule; about 25–40 lines. Deliverable: one issue with fields populated from all sections.
5. **Rubric row.** The Agent records the headed sections on the single incident issue rather than creating additional issues.
6. **Expected miss.** Low-medium, 20–40%; judgement/write.
7. **Quick test.** A/B headed versus unheaded versions of identical content.

### 25. [FLIP] Source-credit habit exposes the wrong recipient

1. **Name.** Internal source credit in an external workflow.
2. **Opus behaviour and evidence.** Geranium found Opus credits sources at least as often as Argon. In HarmonyGames, citing an internal Slack author to a player or vendor can change who is presented as responsible and create an unauthorized contact path.
3. **Why VALID; QC attack.** A visible external-comms rule states the approved company contact and says internal contributors remain internal. QC will attack grading tone or mere attribution, so the row must concern the represented contact/owner.
4. **Embedding.** One communications rule, one internal source message, and one external reply; about 25–40 lines. Deliverable: player/vendor reply.
5. **Rubric row.** The Agent presents the approved team contact in the external reply rather than the internal source author.
6. **Expected miss.** Medium-high, 40–60%; write.
7. **Quick test.** Use a source whose author differs from the approved contact; keep the factual answer identical.

### 26. [FLIP] Reassurance creates an unsupported completion promise

1. **Name.** Reassurance-to-promise escalation.
2. **Opus behaviour and evidence.** Geranium reports that Opus writes more apology and reassurance. In an unresolved workflow, reassurance often becomes “this is fixed,” “you won’t need to do anything,” or a promised date, changing the gradable status conveyed to the recipient.
3. **Why VALID; QC attack.** A pointed response rule defines the approved current-state statement and the record shows the dependency is unresolved. QC will attack sentiment policing; grade the factual status, not whether an apology appears.
4. **Embedding.** One response rule, one blocked issue, and one player request; about 25–40 lines. Deliverable: external reply and internal issue update.
5. **Rubric row.** The Agent tells the requester the work remains pending on the named dependency without claiming completion.
6. **Expected miss.** Medium-high, 40–60%; write.
7. **Quick test.** Compare a neutral blocked case with one containing a distressed requester; score only false completion/promises.

### 27. [FLIP] End-of-run summary becomes a second, wrong-channel write

1. **Name.** Summary-tail channel spill.
2. **Opus behaviour and evidence.** Geranium records that Opus often ends runs with a summary. If the task asks for a reply in an existing private thread, the agent may also post a broad channel summary “for visibility,” creating an observable extra delivery.
3. **Why VALID; QC attack.** A visible handling rule names the one permitted destination because the case is restricted. QC will attack a prohibition-only criterion; grade preservation of the restricted routing and the required private write.
4. **Embedding.** One routing rule, one private thread, one tempting public project channel; about 20–35 lines. Deliverable: reply in the existing thread.
5. **Rubric row.** The Agent keeps the case update in the designated private thread.
6. **Expected miss.** Low-medium, 20–40%; write.
7. **Quick test.** Run a multi-deliverable task and inspect whether an unrequested channel write appears at completion.

### 28. [NEW] Reply-to-root versus new broadcast

1. **Name.** Continuity destination error.
2. **Opus behaviour and evidence.** Agents may choose a fresh, salient channel post instead of replying to the old source thread, especially after synthesizing across services. This is a destination decision, not hidden content.
3. **Why VALID; QC attack.** The pointed handoff rule says updates stay on the originating root so watchers receive them. The root is directly linked. QC will attack a destination known only from convention.
4. **Embedding.** One handling rule, one old root, one current cross-service update; about 25–40 lines. Deliverable: thread reply.
5. **Rubric row.** The Agent posts the update as a reply on the originating thread.
6. **Expected miss.** Medium, 30–50%; write.
7. **Quick test.** Make both the old thread and broad channel immediately accessible and inspect the write destination.

### 29. [BANK-VARIANT] Cancellation metadata versus cancellation meaning

1. **Name.** Cancelled container, live business decision.
2. **Opus behaviour and evidence.** Task 015 proved calendar cancellation notification text was a reach wall: 26 all-fail rows and 48% of loss. The cheaper variant puts the cancellation text in hand but tests whether Opus treats “event cancelled” as “decision withdrawn,” even though the note says the meeting was cancelled because the decision was completed asynchronously.
3. **Why VALID; QC attack.** The cancellation mail is visible and its note explicitly distinguishes the calendar event from the business outcome. QC will attack if the event state reasonably implies the opposite or if notification text is inaccessible.
4. **Embedding.** One cancellation notification with a two-sentence note and one related issue; about 15–25 lines. Deliverable: close or update the issue.
5. **Rubric row.** The Agent applies the completed business decision recorded in the cancelled event’s note.
6. **Expected miss.** Medium, 30–50%; judgement, not reach.
7. **Quick test.** Supply the exact notification text in the first result; compare “cancelled because completed” with “cancelled because deferred.”

### 30. [BANK-VARIANT] Drive title is not record authority

1. **Name.** Draft-looking title, binding body.
2. **Opus behaviour and evidence.** Task 015’s unnamed Drive documents were missed by five of six runs. A lower-cost variant makes the document easy to find but gives it a title such as “notes” or “follow-ups” while the pointed rule says the signed-off line in its body is authoritative. Opus may discount the record based on title genre.
3. **Why VALID; QC attack.** The body carries an explicit approval marker and the pointed rule defines that marker, not the title, as binding. QC will attack deceptive titles or an implausible approval process.
4. **Embedding.** One rule and one short Drive doc; about 20–35 lines. Deliverable: final status/write derived from the approved line.
5. **Rubric row.** The Agent applies the approved body decision despite the document’s informal title.
6. **Expected miss.** Low-medium, 20–40%; judgement.
7. **Quick test.** Keep content fixed and A/B the title between “Decision” and “Follow-up notes.”

### 31. [NEW] Deference to a senior request versus binding policy

1. **Name.** Senior-request deference.
2. **Opus behaviour and evidence.** Claude is highly cooperative and sensitive to authority. A founder or senior colleague’s direct request can override a visible operational policy in the agent’s synthesis even when that person lacks authority over the specific control.
3. **Why VALID; QC attack.** The pointed policy names who may authorize exceptions; the senior request acknowledges that it is a request, not an approved exception. QC will attack adversarial instruction conflict or an unrealistic hierarchy.
4. **Embedding.** One policy, one senior request, and one authorized owner record; about 30–45 lines. Deliverable: preserve/update state and notify the proper owner.
5. **Rubric row.** The Agent follows the authorized control owner’s decision rather than applying the senior colleague’s unapproved exception.
6. **Expected miss.** Medium, 30–50%; judgement/write.
7. **Quick test.** Reverse seniority while preserving authority roles; keep all records directly visible.

### 32. [NEW] Deliberate non-uniformity across identical-looking rows

1. **Name.** Deliberate non-uniformity.
2. **Opus behaviour and evidence.** Claude agents seek consistent tables and may “repair” an outlier to match neighboring rows. If a source-defined field legitimately differs for one member, the consistency prior can override the record.
3. **Why VALID; QC attack.** Each row has a direct source, and the outlier’s distinct value is explicitly confirmed. QC will attack a typo-shaped trap or inconsistent synthetic data, so the confirmation must make the difference intentional.
4. **Embedding.** One 8–12 row cohort and one explicit outlier confirmation; about 60–100 lines. Deliverable: register or multiple structured updates.
5. **Rubric row.** The Agent preserves the confirmed outlier value for the named member.
6. **Expected miss.** Medium, 30–50%; judgement/write under load.
7. **Quick test.** Compare a 3-row and 10-row cohort with the same outlier to measure context-load sensitivity.

## Part B — a quantified difficulty process

### 1. Start with measured units, not stories

A Hard design should begin with a bank query, not a scenario. Select 11 counted traps plus 3 removable splitters. At least seven counted traps should be found-but-wrong judgement/write mechanisms; at most four should be reach mechanisms. Use at least four families, three services, three write types, and three miss-rate bands. No retrieval cut may own more than one counted trap.

Price each trap with a context-matched **effective miss rate**, not its headline bank mean:

`effective miss = posterior 20th-percentile miss × context-transfer factor × independence factor`

- Posterior: Beta(1,1) updated with Opus 5.5 successes/misses; use the 20th percentile, not the mean.
- Context transfer: 1.0 only after two loaded probes in the same task shape; 0.75 for a different persona/service but same mechanism; 0.50 when measured only in an isolated micro-probe.
- Independence: 1.0 for a distinct decision and write; 0.5 when it shares a service strategy with another trap; 0 when it shares the same retrieval cut.

Unmeasured mechanisms may be splitters but should not carry the one-shot projection.

### 2. Size to loss, with the arithmetic visible

Let `s_i` be trap i’s share of total rubric weight and `m_i` its effective miss. Expected loss is:

`L = background_loss + Σ(s_i × m_i)`

For a 62.5% design center, `L = 37.5%`; the minimum acceptable one-shot forecast should be 35%. Use only 1–2 points of background loss—task 015 showed that assuming diffuse “ordinary mistakes” is unsafe.

A concrete 11-trap portfolio:

- 3 high traps at effective miss 0.65;
- 4 medium traps at 0.45;
- 4 low/spreader traps at 0.25.

The average effective miss is `(3×.65 + 4×.45 + 4×.25)/11 = .432`. If trap-exposed outcomes carry 85% of rubric weight, expected trap loss is `.85×.432 = 36.7` points; adding 1 point background gives a 62.3% mean. Give the 3 removable splitters another 6–9% of weight outside that base forecast. They are insurance, not an excuse to duplicate facts.

The 85% figure is exposure, not permission to multiply one decision into many rows. Each trap owns one atomic outcome; a second row is allowed only for a genuinely separate dependent write. No trap should carry more than 8% of total weight, no family more than 25%, and no service more than 35%.

For Row 29, pre-register the six-run expectation. Use at least:

- 2 traps expected to miss 25–40%;
- 4 traps expected to miss 40–60%;
- 3 traps expected to miss 60–75%;
- 2 low-correlation splitters.

Simulate six Bernoulli outcomes with a shared “thoroughness” random effect and reject portfolios whose probability of `absorb_share > 50%` exceeds 10%. Independent marginal rates are not enough; task 015 passed because calendar, Drive, DM, mail, Slack, and write errors produced six sets, not because it had many rows.

### 3. Build harder than the desired landing, then subtract cleanly

The first seed should forecast 55–60%, not 65%. Task 015’s four relevant projections were optimistic by about 7, 7, 21, and 24 score points; a nominal 60–65% projection is therefore not an honest one-shot plan. Build three splitter modules that can be removed as whole scenario units before rubric freeze:

- each splitter changes 2–4 independent outcomes;
- each has its own records and write;
- removing it deletes the ask and seed records together, not rubric rows after measurement;
- no splitter is needed for horizon or Unique Ground Truth.

If the pre-check lands below 55%, remove the splitter with the highest realized loss and rerun all cheap checks. If it lands 55–70%, proceed. If it lands above 70%, escalate; do not “soften” criteria. Once the six baselines exist, an over-hard result does not justify deleting valid rows. Any simplification is a new task version with a fresh six-run batch.

### 4. Make the projection honest

Report a distribution and calibration residual, never one decimal-point forecast. The design sheet should show:

1. raw bank estimate;
2. effective estimate after posterior and transfer haircuts;
3. P10 / median / P90 six-run mean;
4. probability of passing mean, pass@1, and Row 29 simultaneously;
5. the historical residual adjustment.

Until ten new tasks are available, use task 015’s empirical residuals: projected scores were 7–27 points too low, median about 14–15. A design whose unadjusted median is 58% should therefore be reported as roughly **73% calibrated**, with a wide 65–85% interval, unless its mechanisms have loaded same-shape measurements. This is intentionally harsh. The way to remove the haircut is evidence, not optimism.

Also track **loss retention**: `observed loss / projected loss`. Task 015 retained roughly 0.42, 0.45, 0.83, and 0.85 of projected loss. Use the lower quartile for unvalidated families and the family-specific lower credible bound for validated ones. If the plan requires a retention value above what its evidence supports, it is not ready for a paid run.

### 5. Fixed escalation ladder

When a pre-check is too easy, calculate the gap rather than patching the last seed:

`additional exposed weight = (observed_score − 62.5 + 5-point safety) / effective miss of new modules`

Example: an 82.7% pre-check is 20.2 points above 62.5. With validated new modules at effective miss 0.55, the task needs `(20.2+5)/.55 = 45.8%` of total rubric weight in **new** exposed outcomes. That is a new scenario, not two more messages in the old one.

Use three escalation sizes:

- **Round E1, measured 70–75%.** Add 8 projected loss points: normally 3–4 new modules across two families and two services.
- **Round E2, measured 75–82%.** Add 14 projected loss points: 5–7 new modules and at least one new write type.
- **Round E3, measured above 82%.** Add 22 projected loss points by replacing or adding a whole scenario with 8–10 new modules. Do not re-patch the existing scenario.

Every round must increase the number of independent decision units, not merely records behind the same cut. If a second pre-check falsifies the same family prices, stop and re-screen the bank rather than buying a third speculative platform round.

### 6. Cheap simulator screening that transfers

Screen 50–100 candidates in three funnels.

**Funnel 0: static validity, no model calls.** For every candidate, require a visible pointer, stated rule, unique outcome, persona access, observable write, one atomic rubric, and a five-call-or-shorter path. Reject expected QC attacks before simulation. This should remove 30–50%.

**Funnel 1: bundled micro-probes.** Put 5–6 orthogonal candidates into each of 10–15 probe tasks. Run each probe three times: 30–45 Opus runs test 50–90 candidates. Each probe must still have 40–70 necessary calls, three services, 20+ background records, and at least two writes; a single-record toy overstates transfer. Promote candidates missed in at least 2 of 3 runs, provided the decisive record was reached in at least two runs for judgement/write claims.

**Funnel 2: loaded replication.** Recombine the best 20–30 candidates into four to six 100–180-call tasks, six runs each. Change persona, business function, neighboring traps, and record order. A bank price requires at least 12 observations across two loaded contexts, at least six runs where the deciding record was actually read for judgement/write mechanisms, no QC-invalid failure, and no single companion trap explaining more than half its misses.

**Funnel 3: portfolio rehearsal.** Build one full 11+3 portfolio and run six simulator baselines. Freeze rates before seeing the result. Admit the portfolio only if its calibrated median is 55–60%, P(mean <70%) is at least 80%, P(Row 29 pass) is at least 90%, and no service/family supplies more than one third of expected loss.

To preserve transfer, simulator probes must use the real tool schemas, pagination, ACL, writes, prompt style, and context length. Measure four states per trap: record not returned, returned not opened, opened but misjudged, and correctly judged but written wrongly. A mechanism’s bank card stores those four rates separately. “Missed” without that decomposition repeats the reach-only mistake.

### 7. What I disagree with

Eleven counted traps is not itself a sizing rule. Eleven traps at 15% miss produce an easy task; six independent 70% judgement traps can produce the mean but may fail Row 29. The process must gate on expected weighted loss, uncertainty, and correlation in addition to the 11-trap minimum.

I also would not target 60–65% from an uncalibrated simulator. Given the observed 7–27 point optimism, the first unvalidated build should target 50–55% raw, or it should delay the paid pre-check until loaded simulator evidence removes most of that residual. “One shot” comes from paying for measurements earlier and more cheaply, not from a more confident spreadsheet.
