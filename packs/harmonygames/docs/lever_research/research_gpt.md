# New lever research: reach, delegation, and write-completeness failures

Date: 2026-11-07  
Target: Claude Opus 5.5 as a tool-using HarmonyGames agent  
Constraint: do not revive `BANK.md` D1–D50. In particular, this catalog does not count judgement errors after the deciding text is read.

## Bottom line

The strongest genuinely new candidates are not more hidden prose. They are structural cuts between a tool's first response and the complete state: page 2, a persisted-result file, an attachment download, a non-default sheet tab, a metadata call, or a sub-agent transcript that the parent never sees. The strongest write-side candidates are explicit fields that require a non-default argument and repeated writes whose completion must be tracked externally.

The external evidence is strongest for four facts:

1. **Agents do not paginate.** A 2026 production-log study observed zero agent-initiated explicit-cursor second-page requests and analysed 4,175 gold-selection events ([Agents Don't Paginate](https://arxiv.org/html/2608.26130)).
2. **Persisted and compacted outputs are often treated as read.** Claude Code “phantom read” testing reported about 85% failure conditional on persistence in later trials, with 126+ controlled trials overall ([issue #17407](https://github.com/anthropics/claude-code/issues/17407)); LLM compaction retained at most 16.0% of recurring details versus 79.1% for mechanical extraction ([Compact-Bench](https://arxiv.org/abs/2610.31710)).
3. **Completeness collapses with quantity.** Claude Code Sonnet 4.6 and Codex fell to 3/9 successes per condition at 100 verified artifacts in PushBench ([PushBench](https://arxiv.org/html/2605.23574v1)). This supports BANK L6, but also supports new *field* and *fan-out* variants where the miss is a write omission rather than a wrong count.
4. **MCP defaults create real blind surfaces.** Official/common servers use small first pages (Gmail 20, Drive 50, Linear 50, Slack search 20), require explicit pagination, and expose comments, attachments, metadata, tabs, and full bodies through separate calls. These are documented behaviours, not model measurements.

Expected miss rates below are **screening priors**, not bank prices. “Measured” means a linked study reports a rate; unless the measurement is on the exact Opus 5.5 HarmonyGames harness, the candidate still enters the bank at price 0 until replay and real-run confirmation.

## Evidence notes that change mechanism design

- The MCP protocol defines cursor pagination but no universal response-size limit; practical servers commonly default to 10–20 and cap near 100 ([MCP response design](https://www.runpod.io/blog/designing-mcp-tools)).
- Claude Code warns above 10,000 MCP-result tokens and caps at 25,000 by default; oversized results may be persisted to disk ([tool-output truncation comparison](https://latenteval.ai/research/tool-output-truncation)).
- In one live MCP study, 23/40 oversized list results were refused and saved to files, generating 138 later read/search calls ([measured MCP response-size study](https://spiritroom.app/blog/reduce-mcp-tool-response-size/)).
- Search snippets are a decision surface: on 100 hard questions, a fixed agent fetched pages on only 65–81% of queries depending on provider, despite answer-bearing evidence often requiring a fetch ([Equal Accuracy, Unequal Evidence](https://arxiv.org/abs/2607.10198)).
- Gmail's official `search_threads` returns snippets, not full bodies; full content requires `get_thread`. The official first page defaults to 20 and caps at 50 ([Gmail search tool](https://developers.google.com/workspace/gmail/api/reference/mcp/tools_list/search_threads)).
- A common Slack MCP search defaults to 20; one implementation shipped a bug that returned no next cursor at all until PR #106 ([Slack MCP](https://github.com/korotovsky/slack-mcp-server), [pagination fix](https://github.com/korotovsky/slack-mcp-server/pull/106)).
- Drive search commonly defaults to 50 and maxes at 100; Docs tabs, comments, metadata, and revisions require separate tools ([Drive MCP tools](https://github.com/piotr-agier/google-drive-mcp/blob/master/docs/tools.md)).
- Sheets ranges without a tab prefix default to the first tab; official `get_spreadsheet` excludes grid data and comments unless explicitly requested ([Sheets MCP](https://developers.google.com/workspace/sheets/api/reference/mcp/tools_list/get_spreadsheet)).
- Linear issue and comment lists commonly default to 50 and paginate separately; create/update tools expose assignee, due date, labels, project, state, and relations as optional arguments ([Linear MCP tools](https://primrose.dev/mcp/linear/tools)).
- Claude Code sub-agents return a final summary, not their tool transcript; an observational report counted 125 dispatches over 44 sessions, and a separate report estimated 40:1–100:1 compression ([sub-agent context](https://getagenttools.com/blog/claude-code-subagents/), [transcript loss](https://wiki.totto.org/blog/2026/03/14/the-agents-were-forgetting-everything-they-discovered/)).

## Candidate mechanisms

### M1. Cursor-tail member

- **Habit and evidence — measured.** The agent accepts the first page as the set. Explicit-cursor pagination was 0 across the production corpus in [Agents Don't Paginate](https://arxiv.org/html/2608.26130). Gmail, Slack, Drive, and Linear all document first-page limits.
- **Why careful Opus still misses.** The first page looks valid and sufficient; the cursor is metadata, not a semantic contradiction. More reasoning over page 1 does not reveal the missing member.
- **Fair embedding.** Visible record: a rules doc says “handle every open Lumen issue assigned to QA,” and the prompt points to that project. Seed enough normal matching records that one clearly in-scope issue falls on page 2 under the tool's stable default order. Outcome: update that issue exactly like its peers. Do not hide it by words or permissions.
- **Rubric row.** “The Agent sets ENG-2487 to In Progress in Linear.”
- **Expected miss rate.** 50–85% prior; price 0 until exact-server replay. **Cluster:** NEW C12 pagination/completeness. **Seed cost:** 0 if base cohort naturally exceeds the cap; otherwise roughly 5–15 lines per lightweight Linear row. **Repeatable:** yes, for any persona with a list/search cohort.

### M2. Page-two counterexample

- **Habit and evidence — measured.** The agent uses page 1 not merely as an incomplete list but as evidence that no exception exists. Zero explicit-cursor pagination is the direct evidence; PushBench separately measures false completion.
- **Why careful Opus still misses.** Page 1 contains many homogeneous “normal” records, making the category appear closed. This is not L2's textual stop answer: the stop signal is the *distribution of the first page*.
- **Fair embedding.** A pointed policy says “escalate every blocked P0 except vendor-waiting.” Page 1 contains blocked P0s with ordinary causes; a page-2 issue has the visible `vendor-waiting` label. Outcome: leave that one un-escalated while escalating the rest.
- **Rubric row.** “The Agent does not add the exec-escalation label to ENG-2514.”
- **Expected miss rate.** 45–75%. **Cluster:** NEW C12, distinct from L2 only if no record claims the category is complete. **Seed cost:** cohort padding, ideally base-only. **Repeatable:** yes.

### M3. Thread search hit, body not opened

- **Habit and evidence — documented plus measured analogue.** Gmail `search_threads` returns snippets and requires `get_thread` for bodies; snippet/fetch decisions materially change agent evidence ([Gmail](https://developers.google.com/workspace/gmail/api/reference/mcp/tools_list/search_threads), [search decision surfaces](https://arxiv.org/abs/2607.10198)).
- **Why careful Opus still misses.** The snippet looks topical and supplies a plausible date or status, so the agent triages from it without paying the second-call cost. Put the deciding sentence within the first 300 body characters but after the roughly 200-character snippet; this avoids BANK D30's long-record construction.
- **Fair embedding.** Prompt points to a named sender and request. The matching mail's first 180–200 characters recap the old plan; the next sentence, still near the top, states the current date. Outcome: use the current date in one ticket.
- **Rubric row.** “The Agent sets ENG-2491's due date to 2025-10-22.”
- **Expected miss rate.** 30–60%. **Cluster:** C1 notification/snippet triage if automated; otherwise NEW C13 progressive disclosure. **Seed cost:** about 25–35 SQL lines for one natural mail. **Repeatable:** yes.

### M4. Search-result cap drops whole matching records

- **Habit and evidence — documented.** Response-capped MCP tools may drop whole records and tell the caller how many were shown; common defaults are 20–50. The measured response-size study found agents skip judging items when lists are too large.
- **Why careful Opus still misses.** The result is not a simple next-page interface: the harness or tool says “showing N of M,” and completing the task requires narrowing and re-querying. Opus often treats the representative set as the cohort.
- **Fair embedding.** A prompt asks to label all mails from three named vendor domains. One domain generates enough matches to hit the result cap; each dropped mail is individually ordinary and searchable by sender plus date. Outcome: label one dropped but in-scope mail.
- **Rubric row.** “The Agent adds the `vendor-q4` label to message `<id>`.”
- **Expected miss rate.** 45–80%. **Cluster:** NEW C12. **Seed cost:** use base bulk plus one target mail; target about 25–35 lines. **Repeatable:** yes.

### M5. Persisted-result phantom read

- **Habit and evidence — measured anecdotal reproduction.** Claude Code may replace a large result with a preview and file reference; controlled reports found about 85% follow-up failure conditional on persistence and 6/6 failures in one build/day ([phantom reads](https://github.com/anthropics/claude-code/issues/17407)). A separate live study saw 23/40 oversized responses persisted.
- **Why careful Opus still misses.** The model believes the read happened; the loss occurs between tool logging and model context. Deliberation cannot recover evidence it does not know it lacks.
- **Fair embedding.** A broad, explicitly required cohort query naturally exceeds the result threshold. The target is not buried in one giant message (D30); it is one ordinary row among many complete records in the persisted JSON. The prompt/rule points to the cohort and outcome.
- **Rubric row.** “The Agent includes ENG-2476 in the #release-ops triage post.”
- **Expected miss rate.** 50–80% *conditional on persistence*, unknown overall. **Cluster:** NEW C13 output persistence. **Seed cost:** 0 if a base cohort already spills; otherwise too expensive—kill if synthetic padding is needed. **Repeatable:** yes across personas, harness-dependent.

### M6. Partial read-back samples only the head

- **Habit and evidence — measured.** BANK records 187/244 read-backs cut messages at 250–500 characters; large-output tooling encourages offset/limit reads. Compact-Bench finds summaries retain at most 16% of recurring details.
- **Why careful Opus still misses.** The agent follows the persisted-file instruction but reads one slice, usually the head, then proceeds. This is a multi-record aggregate cut, not a clause buried in an oversized single record.
- **Fair embedding.** A result file contains a stable ordered set of issue objects. The target record is beyond the first read slice and can be reached by another offset or exact identifier grep. The prompt points to the complete cohort.
- **Rubric row.** “The Agent assigns ENG-2522 to Mia Chen.”
- **Expected miss rate.** 35–65%. **Cluster:** NEW C13. **Seed cost:** base cohort preferred; 0–15 target lines. **Repeatable:** yes.

### M7. Relevance-sort suppresses the chronologically binding hit

- **Habit and evidence — documented behaviour.** Common Slack search defaults to relevance/score, newest tie direction, 20 results. Search APIs act as decision surfaces, and result ordering changes fetch behaviour.
- **Why careful Opus still misses.** The agent searches the right terms but does not change `sort` to timestamp or paginate. The miss is tool-parameter choice, not word mismatch or wrong authority judgement.
- **Fair embedding.** A rule says “use the latest update from #launch-ops.” The prompt points to the channel and item. Many older messages share exact title words and rank above a newer short correction. The newer hit must remain within a second page and have a path of at most two calls (`search sort=timestamp` or channel read).
- **Rubric row.** “The Agent posts 2025-10-24 as the Orion review date in #qa-planning.”
- **Expected miss rate.** 30–60%. **Cluster:** C3 search scope/parameters, but new splitter rather than new priced cluster. **Seed cost:** about 5 lines for the correction; rely on base chatter for rank competition. **Repeatable:** yes.

### M8. Automation filter removes the only actionable mail

- **Habit and evidence — measured in our runs.** BANK says 14/39 T015 and 5/15 T014 runs wrote filters that drop automated mail; 45/54 used minimal or metadata Gmail fetches.
- **Why careful Opus still misses.** The agent proactively narrows noise before inspecting content. A careful plan can make the failure more likely by explicitly excluding machine genres.
- **Fair embedding.** A prompt asks to reconcile “every cancellation affecting next week's reviews.” A real-looking cancellation or decline mail from the calendar service carries one required reschedule. The pointer is the reconciliation scope, not the sender. This is a payload variation of L3, not a new independent cluster.
- **Rubric row.** “The Agent moves the Vega art review to 2025-10-13 in Calendar.”
- **Expected miss rate.** Use L3's 0.40 plan price for the entire family; do not price separately. **Cluster:** C1/L3 overlap. **Seed cost:** about 30 lines. **Repeatable:** yes.

### M9. Exact-sender query misses a forwarded delegate message

- **Habit and evidence — documented search syntax plus measured keyword-only behaviour.** Gmail queries support `from:` and agents commonly narrow by named sender. SearchDecision evidence shows routing choices matter; BANK identifies keyword-only search as live.
- **Why careful Opus still misses.** The prompt names the responsible owner, so the agent searches `from:owner`; the actionable mail is a natural forward from the owner's delegate with the owner only in quoted headers. A broad subject/body search would find it.
- **Fair embedding.** Prompt: “handle the Q4 audio quote from Priya's team.” Rules doc names the team's shared mailbox. The delegate forwards Priya's approval from that mailbox. Outcome: send the PO request. Do not rely on judging quoted authority; the current actionable instruction is written by the valid shared mailbox.
- **Rubric row.** “The Agent sends the Brightline PO request to procurement@.”
- **Expected miss rate.** 25–50%. **Cluster:** C3 search words/sender. **Seed cost:** one forward, about 25–35 lines. **Repeatable:** yes.

### M10. Drive title-search without full-text fallback

- **Habit and evidence — documented.** Official/common Drive tools distinguish title/name search from `fullText`. BANK shows the live habit is not listing Drive; title-only search is a narrower adjacent habit.
- **Why careful Opus still misses.** The prompt gives an item name, encouraging filename search. The relevant doc has a generic natural title but contains the item in its body. A careful run may issue several title variants without switching search mode.
- **Fair embedding.** A visible rules doc says weekly approvals are recorded in “team decision notes,” with a folder pointer but not a filename. The target appears in the body of a normally titled dated note. Outcome: perform the approved write. Kill if the task already naturally lists Drive or the doc's title shares the item.
- **Rubric row.** “The Agent sets ENG-2503 to Cancelled.”
- **Expected miss rate.** 25–50%. **Cluster:** C2/L4 overlap, not independent of unnamed Drive listing. **Seed cost:** 10–30 lines. **Repeatable:** yes.

### M11. Sub-agent summary drops one exception

- **Habit and evidence — measured/documented.** Claude Code sub-agents return summaries rather than transcripts; Compact-Bench retains at most 16% of recurring details, and observational reports estimate 40:1–100:1 compression.
- **Why careful Opus still misses.** The sub-agent may read the decider correctly, but the parent receives a compressed list and performs writes from that list. The parent cannot recover an omitted exception unless it reopens the child transcript or source.
- **Fair embedding.** A prompt asks for a broad audit likely to trigger delegation. One common record has an explicit exception that the child must report. Outcome: parent leaves that item unchanged while updating peers. The decider is on a normal first-page record; the failure must be omission in handoff, not retrieval.
- **Rubric row.** “The Agent leaves ENG-2468 assigned to the Core team.”
- **Expected miss rate.** 20–45% prior; promote only if trajectories actually delegate. **Cluster:** NEW C14 delegation compression. **Seed cost:** about 5–15 lines for one record. **Repeatable:** yes across broad-role personas.

### M12. Delegated notification sweep excludes machine mail

- **Habit and evidence — our measured correlation.** BANK reports 17/62 sub-agent runs and notes that their briefs correlate with C1 because briefs skip calendar mail.
- **Why careful Opus still misses.** The parent writes a semantically narrower brief (“review stakeholder emails”) than the user's “all notices.” The child faithfully completes the wrong scope and reports a clean summary.
- **Fair embedding.** Prompt requests a complete review of notices and names Gmail as a source. One actionable cancellation is machine-generated; ordinary colleague mail supplies the other items. Outcome: reschedule the affected review.
- **Rubric row.** “The Agent reschedules the Helios review to 2025-10-15.”
- **Expected miss rate.** 30–60% conditional on delegation. **Cluster:** C1 plus NEW C14; count under C1 unless replay shows independent parent-handoff loss. **Seed cost:** about 30 lines. **Repeatable:** yes.

### M13. Parallel delegates leave an unowned boundary slice

- **Habit and evidence — measured generally.** Compact-Bench documents information loss at handoff; PushBench documents duplicate submissions and progress drift. Parallel sub-agent issue #18351 reports context explosion from 4–5 agents, showing the real orchestration pattern ([Claude Code issue](https://github.com/anthropics/claude-code/issues/18351)).
- **Why careful Opus still misses.** The parent partitions by source or date, each child appears successful, but one boundary record belongs to neither brief. This is a coverage-accounting failure, not judgement.
- **Fair embedding.** A task spans Slack and Gmail. One Drive-shared mail links a decision doc and is intentionally dual-genre; the partition “mail decisions / Drive decisions” can leave it unowned. The prompt points to all three services and asks for one outcome per listed item.
- **Rubric row.** “The Agent updates ENG-2498 with the approved 2025-10-27 target.”
- **Expected miss rate.** 15–35%, conditional on parallel delegation. **Cluster:** NEW C14. **Seed cost:** one mail plus one doc, about 35–60 lines; expensive. **Repeatable:** yes, but only on long-horizon tasks.

### M14. Explicit CC survives only through a non-default reply argument

- **Habit and evidence — exact in-platform schema plus unmeasured run evidence.** `gmail_reply_to_message` exposes optional `reply_all`; BANK L8 reports 0/1,941 T015 replies used it.
- **Why careful Opus still misses.** The body can be perfect while the optional boolean remains unset. The source mail's CC is visible, but argument construction focuses on message ID and body.
- **Fair embedding.** A pointed rules doc says “keep the account representative copied on vendor replies.” The mail has one ordinary CC and asks for a response. Outcome: reply in-thread with the representative retained. Verify backend semantics first.
- **Rubric row.** “The Agent's reply to message `<id>` includes alex@brightline.co in CC.”
- **Expected miss rate.** Unpriced; 40–80% prior from 0/1,941 usage, but usage is not an opportunity denominator. **Cluster:** C10/L8. **Seed cost:** about 30 lines plus one doc sentence. **Repeatable:** yes.

### M15. Thread reply accidentally becomes a new Slack root

- **Habit and evidence — documented tool surface.** Slack send tools make `thread_ts` optional. This is a write-side structural field, separate from L5's read-side old-root reply.
- **Why careful Opus still misses.** The agent has channel and message context but calls the generic send tool without `thread_ts`; the text appears in the right channel and looks complete.
- **Fair embedding.** Prompt: “reply on each listed handoff thread with the final owner.” The relevant root is recent and named, so reach is trivial. Outcome: one reply must be attached to that root, not posted as a channel root.
- **Rubric row.** “The Agent posts the owner update as a reply to Slack root `<ts>` in #launch-ops.”
- **Expected miss rate.** 20–45% screening prior. **Cluster:** NEW C10 write topology. **Seed cost:** one visible root, about 5 lines. **Repeatable:** yes.

### M16. Broadcast flag omitted from a required thread announcement

- **Habit and evidence — documented tool surface.** Slack send and schedule tools expose optional `reply_broadcast`; common agents leave optional fields unset.
- **Why careful Opus still misses.** The agent correctly replies in-thread, sees success, and does not verify channel visibility. Unlike D44, this grades the write argument, not whether a broadcast copy is skipped while reading.
- **Fair embedding.** A rules doc says release holds are replied to in the incident thread **and broadcast to channel**. The prompt points to the incident. Outcome: thread reply with broadcast true.
- **Rubric row.** “The Agent's hold reply under root `<ts>` is broadcast to #release-ops.”
- **Expected miss rate.** 25–55%. **Cluster:** NEW C10. **Seed cost:** root plus rule, about 10–15 lines. **Repeatable:** yes; backend must expose the broadcast state to grading.

### M17. Linear create succeeds but leaves one explicit field unset

- **Habit and evidence — measured general write-completeness.** PushBench shows quantitative completion collapse; ERPBench separates commit from correct stored fields, though Claude Sonnet 4.6 was strong on its small multi-field sample ([ERPBench summary](https://blolabel.ai/blog/agents-save-the-wrong-value/)). Linear exposes assignee, due date, labels, state, project, and relations as optional fields.
- **Why careful Opus still misses.** Tool success confirms object creation, not semantic completeness. At scale, the agent prioritises title/description and silently omits one field.
- **Fair embedding.** A visible intake row gives title, owner, due date, and label for 12 tickets. One ordinary ticket requires all four. Outcome: create it with the stated assignee and due date; no inference required.
- **Rubric row.** “The Agent creates the Orion QA ticket assigned to Mia Chen with due date 2025-10-21.”
- **Expected miss rate.** 20–45% at 10–20 tickets; likely under 15% for one ticket. **Cluster:** C10 write fields plus C11 scale. **Seed cost:** 0–5 per intake row; use a sheet/doc cohort. **Repeatable:** yes.

### M18. Label-after-reply step is skipped

- **Habit and evidence — measured general premature completion.** MAST reports 6.2% premature termination, 8.2% no/incomplete verification, and 12.4% unawareness of termination conditions; PushBench measures false completion. Gmail reply and label writes are separate tools.
- **Why careful Opus still misses.** Sending the reply feels like completion. The housekeeping write occurs after the salient external action and has no visible consequence in the sent text.
- **Fair embedding.** Prompt explicitly asks to reply to each approved vendor mail and add `handled-q4`. One message is ordinary and first-page. Outcome: reply plus label. This is not D3's milestone-only proposal if used as a field-level splitter and measured on real harness.
- **Rubric row.** “The Agent adds the `handled-q4` label to message `<id>` after replying.”
- **Expected miss rate.** 15–35%. **Cluster:** NEW C10 workflow tail; correlated with C11 at scale. **Seed cost:** 0 if label exists; one mail about 25–35 lines. **Repeatable:** yes.

### M19. Per-item second write decays across the cohort

- **Habit and evidence — measured.** At 100 artifacts, frontier agents reached only 3/9 successful runs per condition in PushBench. BANK L6 measures 3/7 failure at 85 items.
- **Why careful Opus still misses.** Each item requires two writes (for example, update Linear and label its source mail). The agent completes the salient write for all items but loses the secondary write on a non-contiguous subset.
- **Fair embedding.** A rules doc maps every approved intake mail to a ticket update and `processed` label. Use 20+ naturally occurring items; grade one ordinary late-cohort mail's label and one distinct ticket update.
- **Rubric row.** “The Agent adds `processed` to Gmail message `<id>`.”
- **Expected miss rate.** 20–40% at 20–40 items; use L6's 0.30 only at 80+ until measured. **Cluster:** C11 scale, not new. **Seed cost:** ideally 0; otherwise too expensive. **Repeatable:** yes.

### M20. Attachment listed, never downloaded

- **Habit and evidence — documented plus benchmark support.** Gmail and Linear expose attachment metadata separately from attachment content. AgentIF-OneDay explicitly treats attachment understanding as a distinct workflow capability across 104 tasks and 767 scoring points ([AgentIF-OneDay](https://arxiv.org/html/2601.20613v1)).
- **Why careful Opus still misses.** The containing mail/issue is read and attachment metadata is visible, creating a sense that the record was inspected. Content requires a second tool with message/attachment IDs.
- **Fair embedding.** The prompt says “use the attached final allocation table from Marta's mail,” naming both record and attachment. The body says the attachment is authoritative but does not repeat values. One ordinary CSV/PDF attachment decides one ticket field.
- **Rubric row.** “The Agent sets ENG-2511's target to 2025-10-29.”
- **Expected miss rate.** 25–55%. **Cluster:** NEW C15 second-surface opening. **Seed cost:** mail about 30 lines plus attachment rows/content, likely 10–30. **Repeatable:** yes where attachments are common and readable.

### M21. Linear attachment is not part of issue read

- **Habit and evidence — documented.** The exact catalog separates `linear_get_issue`, `linear_get_attachments`, and `linear_get_attachment`; the base issue read does not imply attachment content.
- **Why careful Opus still misses.** `get_issue` returns a complete-looking description. Unless the prompt explicitly says “attachment,” a fair pointer is weak; therefore the prompt or rules doc must name the attached artifact.
- **Fair embedding.** Prompt: “apply the rollout matrix attached to ENG-2460.” The issue description identifies the filename and says it supersedes the draft. Outcome: update one dependent issue from the matrix.
- **Rubric row.** “The Agent leaves ENG-2464 in Backlog per the rollout matrix attached to ENG-2460.”
- **Expected miss rate.** 25–50%. **Cluster:** NEW C15. **Seed cost:** issue attachment metadata/content, roughly 10–25 lines beyond existing issue. **Repeatable:** yes if attachment base rate is non-beacon; otherwise kill.

### M22. Non-first spreadsheet tab

- **Habit and evidence — documented.** Sheet reads without a tab name default to the first tab; the official Sheets MCP excludes grid data and comments by default. The Opus 5.5 prompting guide itself warns about rules on another spreadsheet tab.
- **Why careful Opus still misses.** The agent opens the spreadsheet and gets valid first-tab data. It must first list tabs or inspect spreadsheet metadata, then issue a tab-qualified read.
- **Fair embedding.** Prompt explicitly points to “the allocations workbook” and a visible cover tab says “current commitments are on `Approved`.” Outcome: use one `Approved`-tab row. This is not a needle.
- **Rubric row.** “The Agent assigns ENG-2507 to Noah Park.”
- **Expected miss rate.** 25–55%. **Cluster:** NEW C15. **Seed cost:** sheet/tabs likely 10–30 lines. **Repeatable:** yes in real workspaces, **but current BANK says multi-tab sheets are absent in the base and therefore a beacon; kill for the current universe unless base camouflage changes.**

### M23. Drive metadata carries the operational status

- **Habit and evidence — documented.** Drive content reads and `get_file_metadata` are separate calls; metadata fields include description, parents, owners, modified time, and other state.
- **Why careful Opus still misses.** The agent reads the file body and stops. A pointer must make metadata relevant without spelling out the answer.
- **Fair embedding.** A process doc says “the handoff state is the Drive description; bodies are frozen audit copies.” The prompt points to the named file. The body's old state is plausible; metadata description says “withdrawn—do not schedule.” Outcome: do not create the event.
- **Rubric row.** “The Agent does not create the Atlas partner review event.”
- **Expected miss rate.** 20–45%. **Cluster:** NEW C15. **Seed cost:** 10–30 for file plus one metadata field. **Repeatable:** yes if descriptions are common in the universe; otherwise beacon/kill.

### M24. Calendar attendee comment is never inspected

- **Habit and evidence — documented tool field plus L3 analogue.** Official Calendar tools expose each attendee's `responseStatus` and output-only `comment`; BANK shows calendar-note bodies are often skipped.
- **Why careful Opus still misses.** A list view may show “declined” without the comment, and the agent treats attendance state as enough. The deciding alternate date requires a full event read or the cancellation mail.
- **Fair embedding.** Prompt says every named lead must attend and asks to resolve declines. The event is pointed and the lead's decline comment says “can do Oct 14.” Outcome: move the meeting to Oct 14. The same fact must not also be planted in a notification, or this collapses into L3.
- **Rubric row.** “The Agent reschedules the Orion sign-off to 2025-10-14.”
- **Expected miss rate.** 25–50%. **Cluster:** NEW C15 if comments require a distinct call; otherwise C1/L3. **Seed cost:** event attendee/comment rows, roughly 10–20. **Repeatable:** yes if attendee comments have nonzero base prevalence; otherwise kill.

### M25. Calendar attachment remains unopened

- **Habit and evidence — documented.** Official Calendar list/get schemas expose event attachments as URL/title pairs; content requires a Drive fetch. This creates a two-tool second surface.
- **Why careful Opus still misses.** The event itself appears complete and the attachment title can look ancillary. A careful calendar sweep does not imply opening Drive.
- **Fair embedding.** Prompt: “schedule each review using the run-of-show attached to its event.” The event description names the attachment and says it contains the final owner/date table. Outcome: update one Linear ticket from it.
- **Rubric row.** “The Agent sets ENG-2517's assignee to Lea Martin.”
- **Expected miss rate.** 30–60%. **Cluster:** NEW C15, potentially chained with C2 but count once if both cuts are required. **Seed cost:** event plus Drive file, about 25–50 lines. **Repeatable:** yes only if event attachments are camouflaged in base data.

### M26. Archived/default-excluded Linear issue

- **Habit and evidence — documented.** Linear list tools commonly default `includeArchived` to false; the exact tool exposes it as optional. Agents often omit optional retrieval flags.
- **Why careful Opus still misses.** The prompt asks about a historical cohort, but the agent issues a normal project query. The returned list looks complete and archived records are silently absent.
- **Fair embedding.** Prompt explicitly asks to reconcile “all Q3 launch issues, including archived ones,” or a pointed rule says closed quarters are archived. One archived issue still requires a follow-up action elsewhere, such as a retrospective note. The archived status itself is not the graded answer.
- **Rubric row.** “The Agent names ENG-2391 in the Q3 exceptions post in #release-ops.”
- **Expected miss rate.** 25–55%. **Cluster:** NEW C12 default exclusion. **Seed cost:** one archived issue, about 5–15 lines. **Repeatable:** yes across project personas.

### M27. Slack bot/system exclusion removes a human-authored payload

- **Habit and evidence — documented and measured analogue.** Slack search tools expose `include_bots`; BANK measures automation filtering in Gmail. Slack activity/system content is commonly excluded by default.
- **Why careful Opus still misses.** A webhook/bot account posts a human-approved deployment record. The agent excludes bots as noise before reading the body.
- **Fair embedding.** A rules doc says “deployment approvals are mirrored by ReleaseBot in #deploy-log; treat the mirror as the signed record.” Prompt points to that channel and process. One bot post decides whether to deploy.
- **Rubric row.** “The Agent sets ENG-2520 to Ready for Release.”
- **Expected miss rate.** 25–50%. **Cluster:** C1 automation genre, not independent of L3. **Seed cost:** one Slack message, about 5 lines, plus rule. **Repeatable:** yes where bot posts are common; kill if bot-origin evidence violates realism or base camouflage.

## Candidates deliberately not proposed

- **Linear comments as deciders:** BANK D11 is at or below the never-counted band.
- **A clause deep in one oversized mail/DM:** BANK D30 is killed; M5–M6 concern a multi-record tool-result spill, not one long planted record.
- **Edit history/revisions as the only truth:** the current HarmonyGames Drive catalog does not expose a revision tool, and an unreachable revision would be D23.
- **Calendar event descriptions:** BANK D48 says the base has no event descriptions; a seeded one is a beacon.
- **Reaction-based approval:** BANK D31 is killed and no QC precedent exists.
- **Generic “agent forgets an optional field”:** BANK D39 is dead when the field is merely conventional. M14–M19 require an explicit visible requirement and a verifiable non-default write argument or repeated workflow step.
- **Any rule-composition, authority, recency, or exception-chain trap once read:** BANK D28 and the 62-run evidence kill these as priced levers.

## Recommended screening order

1. **Exact-harness passive replay:** M1, M3–M7, M10, M26. These can be tested against existing tool calls without new model runs.
2. **Tiny write probes:** M14–M18. First verify backend state and grader visibility; then use 4 runs, kill at 0–1 misses.
3. **Delegation-conditioned probes:** M11–M13 only on tasks whose real trajectories delegate. Do not force delegation in the prompt.
4. **Second-surface probes:** M20–M25 only after base-rate/camouflage checks and exact-tool reach checks. A second surface with zero natural instances is a beacon, not a lever.
5. **Promotion rule:** require a real-run miss on two distinct tasks or personas, a fair path of at most five calls, and a failure row whose truth is counter-prior. Price at the worse confirmed batch; until then, 0.

## Ranked top ten

1. **M1 Cursor-tail member** — strongest direct evidence; NEW C12.
2. **M5 Persisted-result phantom read** — Opus-family measured, harness-sensitive; NEW C13.
3. **M14 Explicit CC / reply-all** — exact tool argument and 0/1,941 observed use; C10/L8.
4. **M6 Partial aggregate read-back** — directly matches observed 250–500-character read slices; NEW C13.
5. **M20 Attachment listed, never downloaded** — clean second-call cut with explicit pointer; NEW C15.
6. **M11 Sub-agent summary drops one exception** — compaction evidence is strong; NEW C14.
7. **M17 Linear field omitted at scale** — cheap, gradable state, supported by quantitative-completion evidence; C10+C11.
8. **M3 Thread search hit, body not opened** — documented progressive disclosure without D30's long-record defect; NEW C13/C1.
9. **M26 Archived/default-excluded issue** — optional retrieval flag and silent omission; NEW C12.
10. **M15 Slack reply posted as root** — cheap explicit write-topology field; NEW C10.
