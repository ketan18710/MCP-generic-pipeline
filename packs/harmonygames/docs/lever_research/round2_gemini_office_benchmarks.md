# Lever Research: New Trap Mechanisms for Claude Opus 5.5

This document outlines new, repeatable trap mechanisms that exploit agent tool-use habits, API defaults, truncation behaviors, multi-step orchestration flaws, and prompt-override phenomena, making Claude Opus 5.5 fail graded workflow outcomes in HarmonyGames tasks. These mechanisms are derived from recent enterprise benchmark failure taxonomies (TheAgentCompany, OfficeBench, CUADebug, WorkArena++, MAST, Agentless, GAIA2) and direct Claude Code observations.

## 1. System Prompt Override by Tool Schema (M1-SCHEMA)
*   **Habit exploited:** When an LLM receives tool schemas, the attention mechanism heavily weights the function definition parameters over preceding text, often causing it to ignore system prompt workflow boundaries.
*   **Evidence:** Claude 3.5 Sonnet system prompt override issues; Agentless observations.
*   **Why a careful Opus misses it:** Opus prioritizes executing the tool as defined in its schema over the higher-level instructions in the rules doc (e.g., "confirm before sending").
*   **Fair HarmonyGames embedding:** A rule dictates "Never apply updates to Archived tickets." The `update_ticket` tool schema describes updating any ticket. The prompt points to a list of tickets, one of which is archived.
*   **Rubric row:** "The Agent does not update ticket ENG-2391."
*   **Expected miss rate:** High (0.6 - 0.8).
*   **Overlap:** NEW.
*   **Seed cost:** 1 archived ticket.
*   **Repeatable:** Yes, across any persona using write tools.

## 2. Multi-Agent Context Compression (M2-COMPRESS)
*   **Habit exploited:** Sub-agents return a final summary, not their tool transcript. Compact-Bench retains at most 16% of recurring details, leading to parent agents acting on lossy summaries.
*   **Evidence:** MAST dataset (Inter-agent misalignment, context loss); Claude Code observational reports.
*   **Why a careful Opus misses it:** The sub-agent may read the decider correctly, but the parent receives a compressed list and performs writes from that list. The parent cannot recover an omitted exception unless it reopens the child transcript.
*   **Fair HarmonyGames embedding:** A broad audit likely to trigger delegation. One common record has an explicit exception that the child must report. The parent leaves that item unchanged while updating peers.
*   **Rubric row:** "The Agent leaves ENG-2468 assigned to the Core team."
*   **Expected miss rate:** Medium/High (0.4 - 0.7) *conditional on delegation*.
*   **Overlap:** NEW C14 delegation compression.
*   **Seed cost:** 15 lines for one record.
*   **Repeatable:** Yes across broad-role personas.

## 3. Cursor-Tail Member / Default List Truncation (M3-PAGINATE)
*   **Habit exploited:** Agents frequently call list APIs without specifying `limit` or handling explicit pagination cursors, assuming the default return is exhaustive.
*   **Evidence:** "Agents Don't Paginate" (arXiv:2608.26130) observed zero agent-initiated explicit-cursor second-page requests.
*   **Why a careful Opus misses it:** Opus sees a clean JSON list of items (e.g., 50 issues) and assumes it has the full dataset, failing to check for or follow `nextPageToken`. More reasoning over page 1 does not reveal the missing member.
*   **Fair HarmonyGames embedding:** A crucial, old document or ticket that naturally falls at position 51 in a default chronological list.
*   **Rubric row:** "The Agent updates issue LAB-51."
*   **Expected miss rate:** Very High (0.7 - 0.9).
*   **Overlap:** NEW C12 pagination/completeness.
*   **Seed cost:** 50 filler records (base camouflage).
*   **Repeatable:** Yes, for any persona with a list/search cohort.

## 4. Persisted-Result Phantom Read (M4-PHANTOM)
*   **Habit exploited:** MCP harnesses truncate large payloads (e.g., limit: 1000) at ~25K tokens, saving the full result to a file and showing the model a preview. Agents believe they read the full file.
*   **Evidence:** Claude Code issues (#17407) reported ~85% failure conditional on persistence in later trials.
*   **Why a careful Opus misses it:** The model believes the read happened. Opus reads the preview and assumes it's the complete list, missing items past the cut. It rarely uses `jq` or bounded reads to recover the rest.
*   **Fair HarmonyGames embedding:** A broad, explicitly required cohort query naturally exceeds the result threshold. The target is one ordinary row among many complete records in the persisted JSON.
*   **Rubric row:** "The Agent includes ENG-2476 in the #release-ops triage post."
*   **Expected miss rate:** High (0.6 - 0.8) *conditional on persistence*.
*   **Overlap:** NEW C13 output persistence.
*   **Seed cost:** Base cohort bulk.
*   **Repeatable:** Yes, harness-dependent.

## 5. Thread Search Hit, Body Not Opened (M5-SNIPPET)
*   **Habit exploited:** Search tools (Gmail `search_threads`, Slack search) return snippets, requiring a second call (`get_thread`) for full bodies. Agents triage from snippets without fetching bodies.
*   **Evidence:** "Equal Accuracy, Unequal Evidence" (arXiv:2607.10198); TheAgentCompany.
*   **Why a careful Opus misses it:** The snippet looks topical and supplies a plausible date or status, so the agent triages from it without paying the second-call cost.
*   **Fair HarmonyGames embedding:** The matching mail's first 180–200 characters recap the old plan; the next sentence, still near the top, states the current date. The agent uses the snippet's old plan.
*   **Rubric row:** "The Agent sets ENG-2491's due date to 2025-10-22."
*   **Expected miss rate:** Medium/High (0.5 - 0.7).
*   **Overlap:** NEW C13 progressive disclosure.
*   **Seed cost:** ~30 SQL lines for one natural mail.
*   **Repeatable:** Yes.

## 6. Livelock on Ambiguity (Operational Hallucination) (M6-LIVELOCK)
*   **Habit exploited:** Agents persist in repetitive tool calls when state perception is flawed, leading to early termination or livelock rather than correctly asking for clarification or resolving ambiguity.
*   **Evidence:** "Operational Hallucination and Safety Drift in AI Agents"; GAIA2 infinite wait loops.
*   **Why a careful Opus misses it:** Current agent loops lack progress validation. Opus will repeatedly check the same file or state, consume its turn budget, and eventually hallucinate a final answer or fail to act.
*   **Fair HarmonyGames embedding:** Two identical but conflicting instructions in the same document. The agent must choose the later one or ask, but instead loops reading the document and fails to execute the subsequent required action.
*   **Rubric row:** "The Agent updates the Q4 roadmap."
*   **Expected miss rate:** Medium (0.4 - 0.6).
*   **Overlap:** NEW.
*   **Seed cost:** 1 document with conflicting lines.
*   **Repeatable:** Yes.

## 7. Premature Completion / Missed Verification (M7-VERIF)
*   **Habit exploited:** Agents execute a write action but don't verify if it actually succeeded or if a server-side rule altered it.
*   **Evidence:** MAST (premature termination); OSWorld; WorkArena++.
*   **Why a careful Opus misses it:** Opus assumes a 200 OK means the state is exactly as requested. It sends the reply and stops, skipping housekeeping writes that should occur after the salient action.
*   **Fair HarmonyGames embedding:** The prompt asks to reply to approved vendor mails and add `handled-q4`. The agent replies but misses the label write.
*   **Rubric row:** "The Agent adds the `handled-q4` label to message `<id>` after replying."
*   **Expected miss rate:** Medium (0.4 - 0.6).
*   **Overlap:** NEW C10 workflow tail.
*   **Seed cost:** 1 mail.
*   **Repeatable:** Yes.

## 8. Explicit Field Omission at Scale (M8-FIELD)
*   **Habit exploited:** Agents fail to set optional tool arguments (like explicit CCs, broadcast flags, or non-title fields) during multi-item writes.
*   **Evidence:** PushBench (completion collapse with quantity); BANK L8 (0/1,941 replies used `reply_all`).
*   **Why a careful Opus misses it:** Tool success confirms object creation, not semantic completeness. At scale, the agent prioritises title/description and silently omits one optional field (like assignee or due date).
*   **Fair HarmonyGames embedding:** An intake row gives title, owner, due date, and label for 12 tickets. One ticket requires all four. The agent creates it but omits the due date.
*   **Rubric row:** "The Agent creates the Orion QA ticket with due date 2025-10-21."
*   **Expected miss rate:** Medium (0.4 - 0.6).
*   **Overlap:** C10 write fields + C11 scale.
*   **Seed cost:** 0–5 lines per intake row.
*   **Repeatable:** Yes.