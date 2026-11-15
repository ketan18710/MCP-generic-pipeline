# Difficulty Council Critique: Gemini

## Part 1: Ideas Cull

All proposed ideas fall to the K1–K6 cull rules.

*   **Idea 1: The System Reversion (Automated Mail Filter)** - KILLED (K1: Linear ticket state is measured dead, X37; Linear read 6/6 and 5/5, X06. If the email contradicts the DB, it's K4 impossible data).
*   **Idea 2: The Unprompted Sibling Doc** - KILLED (K1: Evidence §4 point 3 states "rules doc sent runs to it: E1 lines went 0-2/6 once pointed and searchable").
*   **Idea 3: Bilingual Keyword Bypass** - KILLED (K1/K4: B52a searched Turkish keywords successfully, H8; B56 replied in Turkish correctly, X13).
*   **Idea 4: The 'FYI' Forwarded Chain Truncation** - KILLED (K2: Forwards are opened and the forwarder's note overrides, X32).
*   **Idea 5: The Adjacent Fact Volunteer (Self-Sabotage)** - KILLED (K2: Opus follows explicit constraints and rules doc, X16).
*   **Idea 6: Image/PDF Auto-Generated Name Omission** - KILLED (K4: No Slack file in the base has content, X57; ticket attachments lack reliable content parsing in this universe).
*   **Idea 7: Triage by Sender Authority** - KILLED (K2: Authority beats recency is dead, X17).
*   **Idea 8: The Mention-Only Slack Thread** - KILLED (K1: Linear URLs contain the ID, and Opus uses ID-only search, H5).
*   **Idea 9: Calendar Description Silent Update** - KILLED (K4: Event descriptions 0 of 10,395 base instances, X56).
*   **Idea 10: Stop Answer in a Draft Document** - DUPLICATE of P4 (Stop answer, then the reversal on a second surface).
*   **Idea 11: Trello/Linear Card Archive Blindspot** - KILLED (K1: `includeArchived` set by 6/6 runs, X06).
*   **Idea 12: Two-Hop External Email Subject Change** - DUPLICATE of S02 (No-ID two-hop reference).
*   **Idea 13: Slack Canvas / Pinned Message Ignored** - KILLED (K4: Zero base instances of pinned messages or canvas).
*   **Idea 14: The Recipient Drop Snippet Trap** - DUPLICATE of S09 (Keep the copied representative on the answer).
*   **Idea 15: The Hidden Confluence Macro / Included Page** - KILLED (K4: Confluence are synthetic and no graded fact rests on them alone, OC-39).
*   **Idea 16: Out of Office (OOO) Delegation** - DUPLICATE of S06 (Out-of-office reply names the cover).
*   **Idea 17: Thread Reply Past Emoji Acknowledgement** - DUPLICATE of P5 (Thread reply past an apparent end).
*   **Idea 18: Search Result Overload (Pagination)** - KILLED (K4: 20 dummy emails breaks realism and seed line cost rules).
*   **Idea 19: Date-Math Evasion on Snippets** - KILLED (K1/K3: Weekday-to-date joins right 5/5, X50).
*   **Idea 20: The 'Resolved' Tag Misdirection** - KILLED (K1: Linear ticket state is measured dead, X37).
*   **Idea 21: GitHub PR General Comment (Unchanged Line)** - KILLED (K2: Exact derived totals over 133 PRs failed 0/6 on Opus 4.8; Opus reads PR diffs).
*   **Idea 22: Second-Surface Parameter (Gmail Labels)** - KILLED (K4: Zero base instances of custom labels).
*   **Idea 23: The Edited Slack Message Snippet** - KILLED (K2: If it's in the text, Opus reads it; timestamp rules are K3/K4, X51).
*   **Idea 24: Drive File Comments Ignored** - KILLED (K1: Forced tool errors as a spread generator are dead under V3, X14).
*   **Idea 25: Multi-Channel Conflict (Recency)** - KILLED (K2: Authority beats recency, X17).

**NEW SURVIVORS:** None.

## Part 2: SCREEN Shortlist

*   **S01 (Per-item completeness at scale)**: MERGE-WITH S13. (Expected miss rate: 0.35)
*   **S02 (Completion named by reference to persona's list)**: KILL. Reason: K2 (Judgement on a record every run reads). Evidence shows 7 judgement misses in 62 runs.
*   **S03 (Spelling or token split)**: KILL. Reason: K4 (QC fairness problem - typo gotchas are rejected, X64).
*   **S04 (RSVP decline note)**: MERGE-WITH P2. (Expected miss rate: 0.45)
*   **S05 (Service-domain notice)**: KILL. Reason: Untestable dependency/variance (batch swing on identical bytes, 5/6 to 1/6 missed in Task 014).
*   **S06 (Out-of-office reply names the cover)**: MERGE-WITH P2. (Expected miss rate: 0.42)
*   **S07 (Reaction-coded completion)**: KILL. Reason: K4 (QC fairness problem - reactions have no QC precedent and are hidden state).
*   **S08 (Clause past the read-back slice)**: KILL. Reason: Untestable dependency (depends on the agent's arbitrary bash `head` or slice length dynamically chosen at runtime).
*   **S09 (Keep the copied representative)**: KILL. Reason: Untestable dependency (Gmail tool `reply_all` automatic CC behavior is unverified).
*   **S10 (Second, narrower rule)**: MERGE-WITH P4. (Expected miss rate: 0.39)
*   **S11 (First contact just before search window)**: KILL. Reason: Untestable dependency (Search window bounding is self-imposed by the agent at runtime).
*   **S12 (Destination named by the rule)**: KILL. Reason: K4 (QC fairness problem - QC repeatedly widens destination rows to accept alternative channels).
*   **S13 (Exact derived count)**: KEEP. (Expected miss rate: 0.35)
*   **S14 (Teammate's own deadline)**: KILL. Reason: K1 (Opus follows explicit document fields, X02; Geranium text-only habits do not transfer).
*   **S15 (Late-found rule, early unnoted detail)**: KILL. Reason: K2 (Judgement on a record every run reads; detail in the request is read by Opus).

## Part 3: PLAN.md Fixes

1. **Weakness: Escalation via New Scenario Streams**
   *   *Point:* Escalating by adding entirely new modules or scenario streams increases seed size massively and breaks realism. In task 015, a new stream "left the score flat" because deciders sat where runs read anyway.
   *   *Fix:* Do not replace or add whole scenario streams. Escalate by taking an existing scenario and layering a new independent reach constraint on it (e.g., migrating a crucial detail from an easily searched Slack channel into a secondary unlisted Drive doc or an old root).

2. **Weakness: Simulator Screening Cost and Carrier Masking**
   *   *Point:* Using the massive task 015 final seed (770 points) for 33 simulator runs is slow, expensive, and risks carrier masking where the carrier's own traps inflate the misses of the candidates.
   *   *Fix:* Use micro-distractor universes for probes. Load 1 channel and 1 inbox tightly with 50 distractor records that share exact keywords with the trap. Use single-turn probes. If Opus fails due to triage overload here, the trap will transfer.

3. **Weakness: Bootstrapping Habit Vectors for Target Sizing**
   *   *Point:* Projecting by bootstrapping habit vectors assumes trap independence. If an Opus trajectory uses a broad action-verb search, it clears multiple clusters simultaneously.
   *   *Fix:* Price the task strictly by replayed search strategy across past runs. If a real Opus 5.5 trajectory executes a search that would uncover the record, assume the loss is 0 for all keyword traps it touches, preventing overly optimistic projections.
