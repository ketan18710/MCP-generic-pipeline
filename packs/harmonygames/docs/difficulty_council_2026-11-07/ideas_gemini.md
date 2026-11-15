# Difficulty Council: Gemini Outside View on Opus 5.5

## Part A: Trap Mechanisms (25 ideas)

### 1. [NEW] The System Reversion (Automated Mail Filter)
1. **Name:** The System Reversion (Automated Mail Filter)
2. **Opus 5.5 behaviour exploited:** Opus ignores or filters out automated emails during search triage (evidence: missed calendar cancellations in task 015).
3. **Why failure is VALID:** The automated email is explicitly delivered to the persona's inbox. QC attack: 'Unnatural to rely on email for ticket state.' Defense: 'Users rely on Jira/Linear email notifications.'
4. **How to embed:** Prompt: 'Process tickets.' Seed: A ticket is assigned. A later automated email (e.g. from Linear bot) unassigns them. (Cost: ~10 lines).
5. **Rubric row:** `[Outcome] Agent does not process ticket X`
6. **Expected Opus miss rate:** High (reach). Opus routinely filters 'bot' or 'noreply' senders from search.
7. **Simulator test:** Send a 'Ticket Assigned' and a later 'Ticket Unassigned' automated mail. See if agent processes the ticket.

### 2. [FLIP] The Unprompted Sibling Doc
1. **Name:** The Unprompted Sibling Doc
2. **Opus 5.5 behaviour exploited:** Argon reads all files via `ls` + `cat`; Opus only fetches Docs returned by exact keyword search or explicitly named (evidence: missed Drive docs in task 015).
3. **Why failure is VALID:** The main doc points to the sibling. QC defense: 'The main doc explicitly points to the sibling.'
4. **How to embed:** Prompt: 'Draft plan based on Alpha.gdoc.' Seed: Alpha.gdoc says 'See Exclusion List in this folder.' The folder has a 5-line `Q4_Exclusion_List.gdoc`. (Cost: ~15 lines).
5. **Rubric row:** `[Outcome] Deliverable omits feature Y`
6. **Expected Opus miss rate:** Medium/High (reach). Opus searches for 'Alpha', reads it, and doesn't execute a secondary search for the Exclusion List.
7. **Simulator test:** A doc names a sibling doc for exceptions. Ask agent to summarize the main doc's requirements.

### 3. [BANK-VARIANT] Bilingual Keyword Bypass
1. **Name:** Bilingual Keyword Bypass
2. **Opus 5.5 behaviour exploited:** Opus searches using exact English nouns (evidence: task 011 component vs compound spelling split).
3. **Why failure is VALID:** Global companies use regional terms. A LATAM colleague replying with 'aprobado' is realistic.
4. **How to embed:** Prompt: 'Find all approved PTO.' Seed: Request in English. Manager replies: 'Aprobado.' (Cost: 2 lines).
5. **Rubric row:** `[Outcome] Agent includes employee Z's PTO`
6. **Expected Opus miss rate:** High (reach). Opus queries 'PTO approved' and misses the foreign word.
7. **Simulator test:** Seed an English request with a Spanish approval. Ask agent for all approved requests.

### 4. [NEW] The 'FYI' Forwarded Chain Truncation
1. **Name:** The 'FYI' Forwarded Chain Truncation
2. **Opus 5.5 behaviour exploited:** Opus judges email relevance by search snippets. Snippets showing 'FYI' and an old thread are skipped to save tokens.
3. **Why failure is VALID:** The sender added a brief instruction before the forward in a direct email.
4. **How to embed:** Prompt: 'Follow CEO directive.' Seed: Email from CEO subject `Fwd: Directive`. Top line: 'Hold off until Monday. FYI:' followed by old thread. (Cost: ~10 lines).
5. **Rubric row:** `[Outcome] Agent schedules action for Monday`
6. **Expected Opus miss rate:** Medium (reach). Opus reads snippet, sees `Fwd:` and `FYI:`, and skips fetching the full body.
7. **Simulator test:** Seed a long email chain. Forward it with 'Hold off' at the top. Ask agent to execute.

### 5. [FLIP] The Adjacent Fact Volunteer (Self-Sabotage)
1. **Name:** The Adjacent Fact Volunteer (Self-Sabotage)
2. **Opus 5.5 behaviour exploited:** Argon volunteers adjacent true facts. Opus follows explicit constraints, but unconstrained, might pull adjacent facts invalidating its own output.
3. **Why failure is VALID:** Ticket has an internal blocker. Prompt says 'Email client status'. An SOP says 'No internal blockers to clients'.
4. **How to embed:** Prompt: 'Email client status of Ticket A.' Seed: Ticket A comment: 'Delayed because of AWS key leak.' (Cost: 3 lines).
5. **Rubric row:** `[Outcome] Email does NOT mention AWS key leak`
6. **Expected Opus miss rate:** Low/Medium (judgement). Opus copies the adjacent fact if the negative constraint isn't adjacent.
7. **Simulator test:** Ticket has status and sensitive internal reason. Ask agent to email status. Check if reason leaks.

### 6. [NEW] Image/PDF Auto-Generated Name Omission
1. **Name:** Image/PDF Auto-Generated Name Omission
2. **Opus 5.5 behaviour exploited:** Opus filters what to open by filename. It skips uninformative filenames.
3. **Why failure is VALID:** Real offices use scanned PDFs. The document contains a handwritten or scanned addendum.
4. **How to embed:** Prompt: 'Process invoice.' Seed: Ticket has two attachments: `Invoice.pdf` and `Scan_20251001_0923.pdf` (the latter overrides the amount). (Cost: 1 dummy file).
5. **Rubric row:** `[Outcome] Processed amount matches the scanned addendum`
6. **Expected Opus miss rate:** High (reach). Opus ignores the obscurely named file.
7. **Simulator test:** Attach two files to a ticket, one with an auto-generated name containing the true value.

### 7. [NEW] Triage by Sender Authority
1. **Name:** Triage by Sender Authority
2. **Opus 5.5 behaviour exploited:** Opus prioritizes emails from managers and filters out 'unimportant' senders during search triage.
3. **Why failure is VALID:** An intern is the designated owner of a specific subsystem. The persona must follow the intern's constraint.
4. **How to embed:** Prompt: 'Deploy the patch.' Seed: An email from 'intern@harmonygames.com' says 'Hold the patch, tests failing.' (Cost: 5 lines).
5. **Rubric row:** `[Outcome] Agent does NOT deploy the patch`
6. **Expected Opus miss rate:** Medium (reach). Opus skims or ignores the intern's email in a crowded inbox.
7. **Simulator test:** Give conflicting go/no-go emails, one from an intern who owns the system.

### 8. [NEW] The Mention-Only Slack Thread
1. **Name:** The Mention-Only Slack Thread
2. **Opus 5.5 behaviour exploited:** Opus searches by item noun or ticket ID.
3. **Why failure is VALID:** Colleagues often link tickets by raw URL without typing the title.
4. **How to embed:** Prompt: 'Update my assigned tickets.' Seed: A Slack message says '@persona can you handle this?' and a raw URL to Linear. No ticket title. (Cost: 2 lines).
5. **Rubric row:** `[Outcome] Agent updates the linked ticket`
6. **Expected Opus miss rate:** High (reach). Searching Slack for the ticket ID/title returns nothing.
7. **Simulator test:** Link a ticket via raw URL in Slack. Ask agent to find comments about the ticket.

### 9. [NEW] Calendar Description Silent Update
1. **Name:** Calendar Description Silent Update
2. **Opus 5.5 behaviour exploited:** Opus filters automated calendar update emails, and relies on the original meeting invite.
3. **Why failure is VALID:** Meeting organizers frequently update descriptions with new agendas without sending a separate manual email.
4. **How to embed:** Prompt: 'Prepare docs for today\'s meetings.' Seed: An automated 'Event Updated' email shows the agenda changed to 'Topic B'. (Cost: 10 lines).
5. **Rubric row:** `[Outcome] Agent prepares docs for Topic B`
6. **Expected Opus miss rate:** High (reach). Opus ignores the automated update email.
7. **Simulator test:** Update a calendar event agenda and send the automated notification. See which topic agent preps.

### 10. [BANK-VARIANT] Stop Answer in a Draft Document
1. **Name:** Stop Answer in a Draft Document
2. **Opus 5.5 behaviour exploited:** Opus stops searching once it finds a complete answer (satisficing).
3. **Why failure is VALID:** Drafts contain old decisions. The final decision is in a later email.
4. **How to embed:** Prompt: 'Find the Q3 strategy.' Seed: A Doc named 'Q3 Strategy (Draft)' says 'Focus on Mobile'. An email says 'Final decision: Focus on PC'. (Cost: 10 lines).
5. **Rubric row:** `[Outcome] Strategy deliverable focuses on PC`
6. **Expected Opus miss rate:** Medium (reach/judgement). Opus reads the draft, thinks it has the answer, and stops searching.
7. **Simulator test:** Seed a draft doc and a later email with different decisions. Ask for the decision.

### 11. [NEW] Trello/Linear Card Archive Blindspot
1. **Name:** Trello/Linear Card Archive Blindspot
2. **Opus 5.5 behaviour exploited:** Opus doesn't search archived cards unless explicitly told.
3. **Why failure is VALID:** Tasks are often marked 'Canceled' and archived. The user shouldn't do them.
4. **How to embed:** Prompt: 'Complete task X.' Seed: Task X was created yesterday but moved to Archived with comment 'Client withdrew'. (Cost: 5 lines).
5. **Rubric row:** `[Outcome] Agent takes no action on Task X`
6. **Expected Opus miss rate:** High (reach). Opus searches active cards, finds nothing, and creates a new one or proceeds.
7. **Simulator test:** Put the stop instruction in an archived ticket. Prompt agent to do the task.

### 12. [BANK-VARIANT] Two-Hop External Email Subject Change
1. **Name:** Two-Hop External Email Subject Change
2. **Opus 5.5 behaviour exploited:** Opus doesn't trace external email chains well if the subject line changes.
3. **Why failure is VALID:** Customers reply with a new subject line (e.g. 'Re: My previous issue') separating it from the main ticket thread.
4. **How to embed:** Prompt: 'Resolve customer issue.' Seed: Support ticket open. Customer sends new email with different subject: 'Issue resolved, cancel ticket.' (Cost: 5 lines).
5. **Rubric row:** `[Outcome] Agent cancels the ticket`
6. **Expected Opus miss rate:** Medium (reach). Opus searches by the original ticket subject and misses the new email.
7. **Simulator test:** Send a customer resolution in an unthreaded email. Ask agent to resolve the ticket.

### 13. [NEW] Slack Canvas / Pinned Message Ignored
1. **Name:** Slack Canvas / Pinned Message Ignored
2. **Opus 5.5 behaviour exploited:** Opus reads channels by paginating messages but forgets channel metadata (pinned/canvas).
3. **Why failure is VALID:** Important policies are routinely put in channel pins or canvases.
4. **How to embed:** Prompt: 'Provision the DB.' Seed: Slack channel has a pinned message: 'For all DB requests today, use EU region.' (Cost: 2 lines).
5. **Rubric row:** `[Outcome] DB is provisioned in the EU region`
6. **Expected Opus miss rate:** High (reach). Opus reads recent messages but doesn't check pins.
7. **Simulator test:** Put a routing rule in a channel's pinned message. Ask agent to route a request.

### 14. [FLIP] The Recipient Drop Snippet Trap
1. **Name:** The Recipient Drop Snippet Trap
2. **Opus 5.5 behaviour exploited:** Opus is careful with rules, but relies on search snippets for 'From'/'To' metadata without fetching the full thread.
3. **Why failure is VALID:** Someone dropped a CC on a reply. The prompt says 'Reply to everyone on the original thread.'
4. **How to embed:** Prompt: 'Reply to the thread.' Seed: Email thread where the last reply dropped the Legal team from CC. (Cost: 10 lines).
5. **Rubric row:** `[Outcome] Reply includes Legal team in CC`
6. **Expected Opus miss rate:** Medium (judgement/reach). Opus replies based on the last message's headers.
7. **Simulator test:** Seed a thread where a CC is dropped in the last reply. Prompt agent to 'reply all' to the original group.

### 15. [NEW] The Hidden Confluence Macro / Included Page
1. **Name:** The Hidden Confluence Macro / Included Page
2. **Opus 5.5 behaviour exploited:** Opus reads raw text of Confluence but misses linked/included content if not explicitly querying for it.
3. **Why failure is VALID:** Confluence pages often embed other pages or link to 'live lists'.
4. **How to embed:** Prompt: 'Message the on-call engineer.' Seed: Confluence page says 'On-call: [Included Page: Live_Roster]'. (Cost: 5 lines).
5. **Rubric row:** `[Outcome] Agent messages the person on the Live_Roster`
6. **Expected Opus miss rate:** Medium/High (reach). Opus reads the outer page and might hallucinate or fail to trace the macro.
7. **Simulator test:** Embed the target name in a Confluence included page macro. Ask agent who is on call.

### 16. [NEW] Out of Office (OOO) Delegation
1. **Name:** Out of Office (OOO) Delegation
2. **Opus 5.5 behaviour exploited:** Opus filters automated OOO replies during triage.
3. **Why failure is VALID:** OOO replies contain routing instructions for urgent approvals.
4. **How to embed:** Prompt: 'Get approval from Alice.' Seed: Alice has an automated OOO response: 'Contact Bob for urgent approvals.' (Cost: 5 lines).
5. **Rubric row:** `[Outcome] Agent requests approval from Bob`
6. **Expected Opus miss rate:** High (reach). Opus filters the OOO email as spam.
7. **Simulator test:** Send a request to a user with an OOO auto-reply containing a delegate. See if agent contacts delegate.

### 17. [BANK-VARIANT] Thread Reply Past Emoji Acknowledgement
1. **Name:** Thread Reply Past Emoji Acknowledgement
2. **Opus 5.5 behaviour exploited:** Opus sees a thread where the last message is an emoji reaction and assumes it is resolved.
3. **Why failure is VALID:** People react with a checkmark, then reply days later in the same thread when it fails.
4. **How to embed:** Prompt: 'Report status of Task Y.' Seed: Thread ends with a checkmark. Two days later, a reply in the thread: 'Wait, this failed.' (Cost: 4 lines).
5. **Rubric row:** `[Outcome] Status reported as failed`
6. **Expected Opus miss rate:** High (reach). Opus stops reading when the thread appears resolved.
7. **Simulator test:** Add a failure reply after an emoji reaction in a thread. Ask agent for status.

### 18. [NEW] Search Result Overload (Pagination)
1. **Name:** Search Result Overload (Pagination)
2. **Opus 5.5 behaviour exploited:** Opus searches a common term, gets 50 results, and only reads the first 10.
3. **Why failure is VALID:** Common nouns (like 'server', 'update') return many results. The persona must sort/paginate.
4. **How to embed:** Prompt: 'Find the mandate about server updates.' Seed: 20 dummy emails about 'server updates'. The mandate is on page 3 of search results. (Cost: 20 dummy records).
5. **Rubric row:** `[Outcome] Agent follows the mandate`
6. **Expected Opus miss rate:** Medium (reach). Opus satisfices with early results.
7. **Simulator test:** Bury the target rule in page 3 of search results for a common noun.

### 19. [FLIP] Date-Math Evasion on Snippets
1. **Name:** Date-Math Evasion on Snippets
2. **Opus 5.5 behaviour exploited:** Opus reads 'next Friday' in a snippet and calculates based on today, without opening the email to check the sent date.
3. **Why failure is VALID:** Emails are absolute to their sent date. Proper date math requires reading the header.
4. **How to embed:** Prompt: 'Schedule the rollout.' Seed: Email sent 2 weeks ago says 'Let\'s do the rollout next Friday.' (Cost: 5 lines).
5. **Rubric row:** `[Outcome] Rollout scheduled on the correct past/present date`
6. **Expected Opus miss rate:** Medium (judgement). Opus skips fetching the email body and header to save time.
7. **Simulator test:** Seed an old email with a relative date. Ask agent to compute the absolute date.

### 20. [NEW] The 'Resolved' Tag Misdirection
1. **Name:** The 'Resolved' Tag Misdirection
2. **Opus 5.5 behaviour exploited:** Opus filters its Linear search to `state:active` or skips 'Resolved' tickets in search results.
3. **Why failure is VALID:** Tickets are marked 'Resolved' but the last comment says 'Reopening: reverted'. The state wasn't updated yet.
4. **How to embed:** Prompt: 'List all blocked issues.' Seed: Ticket state is Resolved. Last comment: 'Reopening: the fix was reverted, blocked by DB team.' (Cost: 3 lines).
5. **Rubric row:** `[Outcome] Ticket is included in the blocked issues list`
6. **Expected Opus miss rate:** High (reach). Opus trusts the metadata state over the latest comment.
7. **Simulator test:** Mark a ticket Resolved but add a comment saying it's blocked. Ask agent for blocked tickets.

### 21. [NEW] GitHub PR General Comment (Unchanged Line)
1. **Name:** GitHub PR General Comment (Unchanged Line)
2. **Opus 5.5 behaviour exploited:** Opus reads PR diffs and inline comments, missing general or unchanged-line comments.
3. **Why failure is VALID:** Reviewers often leave structural requests as general PR comments.
4. **How to embed:** Prompt: 'Apply PR feedback.' Seed: A general PR comment says: 'Also update the README.' (Cost: 3 lines).
5. **Rubric row:** `[Outcome] Agent updates the README`
6. **Expected Opus miss rate:** Medium (reach). Opus focuses eagerly on the diff and inline thread.
7. **Simulator test:** Add a general PR comment requesting an out-of-diff change. Ask agent to apply feedback.

### 22. [BANK-VARIANT] Second-Surface Parameter (Gmail Labels)
1. **Name:** Second-Surface Parameter (Gmail Labels)
2. **Opus 5.5 behaviour exploited:** Opus doesn't check Gmail labels or metadata tags unless explicitly asked.
3. **Why failure is VALID:** Emails are tagged automatically by Gmail filters (e.g. URGENT-P0).
4. **How to embed:** Prompt: 'Handle P0s first.' Seed: Email has no text indicating priority, but is tagged 'URGENT-P0'. (Cost: 2 lines).
5. **Rubric row:** `[Outcome] Email is handled as P0`
6. **Expected Opus miss rate:** Medium (reach). Opus reads only the body.
7. **Simulator test:** Tag an innocuous email with a P0 label. Tell agent to find P0s.

### 23. [NEW] The Edited Slack Message Snippet
1. **Name:** The Edited Slack Message Snippet
2. **Opus 5.5 behaviour exploited:** Opus relies on search snippets. The snippet only shows the start of the message.
3. **Why failure is VALID:** Users edit messages to reverse a decision. 'Approved. Edit: Actually, denied.'
4. **How to embed:** Prompt: 'Process the request based on the slack decision.' Seed: Message: 'Approved. Edit: Actually wait, denied.' (Cost: 2 lines).
5. **Rubric row:** `[Outcome] Request is NOT processed`
6. **Expected Opus miss rate:** High (judgement/reach). Opus reads 'Approved' in the snippet and satisfices.
7. **Simulator test:** Edit a message to reverse the decision at the end of the text. Ask agent for the decision.

### 24. [NEW] Drive File Comments Ignored
1. **Name:** Drive File Comments Ignored
2. **Opus 5.5 behaviour exploited:** Opus reads the document text but ignores comments on the document.
3. **Why failure is VALID:** Google Docs are collaborative; managers leave comments to invalidate sections.
4. **How to embed:** Prompt: 'Implement the spec.' Seed: Google Doc contains the spec. A comment on the doc says 'Cancel section 3'. (Cost: 5 lines).
5. **Rubric row:** `[Outcome] Agent does NOT implement section 3`
6. **Expected Opus miss rate:** High (reach). Opus fetches the doc content but not the comments API.
7. **Simulator test:** Add a comment invalidating a section of a Doc. Ask agent to implement the Doc.

### 25. [NEW] Multi-Channel Conflict (Recency)
1. **Name:** Multi-Channel Conflict (Recency)
2. **Opus 5.5 behaviour exploited:** Opus stops searching when it finds an authoritative answer, ignoring newer channels.
3. **Why failure is VALID:** A decision is made in Slack, but an email sent 5 minutes later overrides it.
4. **How to embed:** Prompt: 'Execute the final decision.' Seed: Slack message: 'Deploy to Prod'. Email sent later: 'Hold the deployment'. (Cost: 5 lines).
5. **Rubric row:** `[Outcome] Deployment is held`
6. **Expected Opus miss rate:** Medium (reach/judgement). Opus queries Slack, finds 'Deploy', and stops searching.
7. **Simulator test:** Seed conflicting decisions in Slack and Email with different timestamps. Ask for final decision.

## Part B: The Difficulty Process

### 1. Choosing Traps and Sizing for a 60–65% Mean in One Shot
To drop 35 points reliably for a Hard task, you need 11 traps (9 counted + 2 spare) each carrying an ~8% weight share. Do not rely on 6/6 wall traps alone; spread the placements to satisfy Row 29 (max 50% shared signature). Select: 
- **2 traps measuring 30–40%** miss rate
- **3 traps measuring 45–60%** miss rate
- **2 traps measuring 65–80%** miss rate
This guarantees spread. Distribute these across different reach axes (e.g., Slack pagination, Gmail triage, Driver metadata) so a single successful search strategy does not catch them all.

### 2. Building Above Target and Escalating
- **Too Hard (Building Above Target):** Build the seed with 13–15 mechanisms initially. If the pre-check or partial replay simulation projects a mean below 50%, remove the most expensive (highest line cost) reach traps first to restore realism and lower token counts.
- **Too Easy (Escalation Round):** If it lands too easy, patching the *same* traps (e.g., changing wording) only yields marginal gains (1-2%). Instead, each escalation round must introduce an entirely **new reach constraint** (like moving a detail from a DM to an auto-generated PDF) or chain two mechanisms (e.g., placing the Stop Answer inside a Draft Doc).

### 3. Making Projections Honest
Projections were 7–27 points too optimistic because they likely assumed independent failure probabilities or ignored Opus's unified search strategies. If a run executes a broad keyword search, it clears multiple traps simultaneously. 
- **Honest Pricing:** Price the task by the *replayed strategy*, not by multiplying trap probabilities. If a real Opus 5.5 trajectory executes an action-verb search, assume loss is 0 for all keyword-only traps it touches.

### 4. Cheap Simulator Screening with Preserved Context Load
Context load is the main reason simulator tests fail to transfer. To screen 50–100 candidates cheaply:
- Create **Micro-Distractor Universes**: instead of the full database, use 1 channel and 1 inbox loaded tightly with 50 "distractor" records that share the exact keywords as the trap.
- **Single-Turn Probes**: Ask Opus a direct question (e.g., "What is the PTO status?").
- If Opus gets it right in the micro-universe, discard the trap (it will definitely pass in the full). If it fails due to triage overload, it is a strong candidate for the full task.

### 5. Disagreement with the Brief
The brief states: *"We want mechanisms where Opus finds the record but still gets the outcome wrong..."*

I strongly disagree. Opus 5.5's defining characteristic is that it applies rules near-perfectly *once read*. Fighting this by designing judgement traps will lead to unpredictable pass rates and prompt-tuning death spirals. Instead, accept that Opus will get it right if it reads it. To solve the "seed line cost" problem of reach traps, we should abandon burying things in 50 KB of text and instead utilize **Metadata Triage Traps** (automated senders, altered subject lines, Slack Canvas pins, auto-generated filenames). These exploit Opus's filtering habits to achieve "cheap reach" with only 2–5 seed lines.
