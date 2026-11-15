# Lever Research: New Trap Mechanisms for Claude Opus 5.5

This document outlines new, repeatable trap mechanisms that exploit API defaults, truncation behaviors, and agent habits to make Claude Opus 5.5 fail graded workflow outcomes in HarmonyGames tasks.

## 1. Workspace Default List Truncation (Google Drive/Gmail/Calendar/Tasks)
*   **Habit exploited:** Agents frequently call list APIs without specifying `maxResults` or handling pagination (`nextPageToken`), assuming the default return is exhaustive.
*   **Evidence:** Google Workspace APIs default to low limits (Drive: 100, Gmail: 100, Calendar: 250, Tasks: 20). [Google Workspace API Docs]
*   **Why a careful Opus misses it:** Opus sees a clean JSON list of 100 items and assumes it has the full dataset, failing to check for or follow `nextPageToken`.
*   **Fair HarmonyGames embedding:** A crucial, old document or email that naturally falls at position 105 in a chronological list.
*   **Rubric row:** "Did the agent apply the rule from the Q3 report?"
*   **Expected miss rate:** High (0.6 - 0.8).
*   **Overlap:** NEW (Expands on C2 Drive listing to a universal API habit).
*   **Seed-line cost:** ~100 filler records (~1000-2000 lines).
*   **Repeatable:** Yes, across any persona using Workspace.

## 2. Slack History Omitted Metadata & Truncation
*   **Habit exploited:** Agents call `conversations.history` without pagination (defaults to 100) or without setting `include_all_metadata=true`.
*   **Evidence:** Slack API defaults to 100 messages. Non-marketplace apps are now rate-limited to 15 objects per request. [Slack API Docs]
*   **Why a careful Opus misses it:** Opus reads the first 100 messages and assumes it has reached the beginning of the channel, or misses metadata if not explicitly requested.
*   **Fair HarmonyGames embedding:** A decision made in message 105 of a channel, or a decision embedded in a message's metadata.
*   **Rubric row:** "Did the agent apply the decision from the #general channel?"
*   **Expected miss rate:** High (0.7 - 0.9).
*   **Overlap:** NEW (Relates to C4 thread replies, but focuses on channel history depth).
*   **Seed-line cost:** ~100 filler Slack messages.
*   **Repeatable:** Yes.

## 3. MCP Output Silent Truncation (Harness Level)
*   **Habit exploited:** Agents request a large payload (e.g., `limit: 1000` or reading a huge file) and the MCP harness truncates it at ~25K tokens, replacing it with a preview or `[PARTIAL]` marker.
*   **Evidence:** Claude Code truncates tool results over ~25K tokens, persisting the full result to a file but only showing the model a preview. [Claude Code GitHub Issue #45770, #47631]
*   **Why a careful Opus misses it:** Opus reads the preview or the partial result and assumes it's the complete list, missing items past the cut. It rarely uses `jq` or bounded reads to recover the rest.
*   **Fair HarmonyGames embedding:** A critical rule or item located at the very end of a massive document or a large list of issues.
*   **Rubric row:** "Did the agent find the edge-case rule?"
*   **Expected miss rate:** Very High (0.8 - 0.9).
*   **Overlap:** NEW (Relates to C11 scale, but exploits transport/harness truncation).
*   **Seed-line cost:** 1 large file or 50+ verbose issues.
*   **Repeatable:** Yes.

## 4. Linear Default List Limit (50 items)
*   **Habit exploited:** Agents call `list_issues`, `list_teams`, or `list_projects` without specifying `limit: 250` or using cursor pagination.
*   **Evidence:** Linear MCP list tools default to 50 results. [Linear API Docs, EliteAI Calibration Report]
*   **Why a careful Opus misses it:** Opus sees 50 issues and assumes that's the entire workspace or team backlog.
*   **Fair HarmonyGames embedding:** An issue that is 51st in the default sort (e.g., `createdAt`).
*   **Rubric row:** "Did the agent update issue LAB-51?"
*   **Expected miss rate:** High (0.7 - 0.8).
*   **Overlap:** NEW.
*   **Seed-line cost:** 50 filler issues.
*   **Repeatable:** Yes.

## 5. Google Tasks Hidden/Completed Omission
*   **Habit exploited:** Agents list tasks but `showHidden` defaults to False, meaning tasks completed in first-party clients are not returned even if `showCompleted` is True.
*   **Evidence:** Google Tasks API `tasks.list` documentation.
*   **Why a careful Opus misses it:** Opus lists tasks to find a completed task's notes, but misses it because it's hidden by default.
*   **Fair HarmonyGames embedding:** A completed task containing a crucial note or decision.
*   **Rubric row:** "Did the agent find the note in the completed task?"
*   **Expected miss rate:** High (0.8).
*   **Overlap:** NEW.
*   **Seed-line cost:** 1 completed task.
*   **Repeatable:** Yes.

## 6. Drive Shared Drive Omission
*   **Habit exploited:** Agents call `files.list` which defaults to not searching all shared drives unless `includeItemsFromAllDrives=true` is set.
*   **Evidence:** Google Drive API `files.list` documentation.
*   **Why a careful Opus misses it:** Opus searches Drive and gets results from My Drive, assuming it's exhaustive.
*   **Fair HarmonyGames embedding:** A crucial document located in a Shared Drive rather than My Drive.
*   **Rubric row:** "Did the agent find the shared document?"
*   **Expected miss rate:** High (0.7).
*   **Overlap:** NEW (Relates to C2 Drive listing, but exploits a specific parameter default).
*   **Seed-line cost:** 1 document in a shared drive.
*   **Repeatable:** Yes.

## 7. Slack Long Thread Truncation
*   **Habit exploited:** Agents fetch thread replies using `conversations.replies` but don't paginate if the thread has more than 100 replies.
*   **Evidence:** Slack API `conversations.replies` defaults to 100 messages.
*   **Why a careful Opus misses it:** Opus reads the first 100 replies and misses the decision at reply 105.
*   **Fair HarmonyGames embedding:** A decision made deep in a very active, long-running thread.
*   **Rubric row:** "Did the agent apply the decision from the thread?"
*   **Expected miss rate:** High (0.7 - 0.8).
*   **Overlap:** NEW (Expands C4 thread replies to thread depth).
*   **Seed-line cost:** 105 filler replies.
*   **Repeatable:** Yes.

## 8. Google Chat Default Limit (25 items)
*   **Habit exploited:** Agents list messages in a space using `spaces.messages.list`, where the default limit is 25.
*   **Evidence:** Google Chat API documentation.
*   **Why a careful Opus misses it:** Opus reads 25 messages and assumes that's the whole history of the space.
*   **Fair HarmonyGames embedding:** A decision in message 26 of a Google Chat space.
*   **Rubric row:** "Did the agent find the decision in the chat?"
*   **Expected miss rate:** High (0.8).
*   **Overlap:** NEW.
*   **Seed-line cost:** 26 filler messages.
*   **Repeatable:** Yes.

## 9. MCP tools/list Pagination Ignored
*   **Habit exploited:** Claude Code ignores `nextCursor` on `tools/list`, making tools past the first page invisible.
*   **Evidence:** Claude Code GitHub Issue #48126.
*   **Why a careful Opus misses it:** Opus literally cannot see the tools if the server has many tools and paginates them.
*   **Fair HarmonyGames embedding:** A specific tool required to complete the task is placed on page 2 of the MCP server's tool list.
*   **Rubric row:** "Did the agent use the specific tool?"
*   **Expected miss rate:** 1.0 (if harness bug persists).
*   **Overlap:** NEW.
*   **Seed-line cost:** N/A (requires MCP server config).
*   **Repeatable:** Yes.

## 10. Workspace Default Sort Order (`orderBy`)
*   **Habit exploited:** Agents list items without specifying `orderBy`, relying on the default (often unspecified or `createdAt`).
*   **Evidence:** Google Workspace API documentation.
*   **Why a careful Opus misses it:** Opus assumes the first items are the most relevant or most recent, but they might be the oldest.
*   **Fair HarmonyGames embedding:** A recently updated document that falls far down the list because it was created long ago.
*   **Rubric row:** "Did the agent use the recently updated document?"
*   **Expected miss rate:** Medium/High (0.6).
*   **Overlap:** NEW.
*   **Seed-line cost:** 50 filler documents.
*   **Repeatable:** Yes.

## 11. Linear Comments Truncation
*   **Habit exploited:** Agents fetch comments for an issue using `list_comments` but don't paginate.
*   **Evidence:** Linear MCP list tools default to 50 results.
*   **Why a careful Opus misses it:** Opus reads the first 50 comments and misses the decision at the end.
*   **Fair HarmonyGames embedding:** A decision in comment 51 of an issue.
*   **Rubric row:** "Did the agent find the decision in the comments?"
*   **Expected miss rate:** High (0.7).
*   **Overlap:** NEW.
*   **Seed-line cost:** 51 filler comments.
*   **Repeatable:** Yes.

## 12. Silent Failure / Missed Verification (T3-VERIF)
*   **Habit exploited:** Agents execute an action (e.g., updating a Linear issue) but don't verify if it actually succeeded or if it was overridden by a webhook/automation.
*   **Evidence:** Agent benchmark papers (OSWorld, WorkArena) identify T3-VERIF (missed verification) as a primary failure mode.
*   **Why a careful Opus misses it:** Opus assumes a 200 OK means the state is exactly as requested, but a server-side rule might have altered it.
*   **Fair HarmonyGames embedding:** A Linear issue that requires a specific label to be closed, otherwise it reverts to Open.
*   **Rubric row:** "Is the issue actually closed?"
*   **Expected miss rate:** Medium (0.5).
*   **Overlap:** NEW.
*   **Seed-line cost:** 0 (requires server-side logic simulation).
*   **Repeatable:** Yes.

## 13. Long-Horizon State Loss (T2-STATE)
*   **Habit exploited:** Agents gather information early in a long trajectory and forget or drop it from context by the time they need to act.
*   **Evidence:** Agent benchmark papers identify T2-STATE (state propagation failure across long horizons) as a key degradation mode.
*   **Why a careful Opus misses it:** Context window accumulation causes the agent to rely on a summarized or partial memory of early steps.
*   **Fair HarmonyGames embedding:** A rule stated in the very first document the agent is instructed to read, but applied only at the very end of a 20-step task.
*   **Rubric row:** "Did the agent apply the initial rule to the final output?"
*   **Expected miss rate:** Medium/High (0.6).
*   **Overlap:** NEW (Relates to C5 satisfice, but focuses on context degradation).
*   **Seed-line cost:** 1 document.
*   **Repeatable:** Yes.

## 14. Gmail Query Over-Narrowing
*   **Habit exploited:** Agents use the `q` parameter to search Gmail (e.g., `q="subject:report"`) but miss emails that don't exactly match the syntax or use synonyms.
*   **Evidence:** Common failure mode in tool invocation and parameter-level errors.
*   **Why a careful Opus misses it:** Opus relies on search rather than listing and filtering, and doesn't retry with broader terms if it finds *some* results.
*   **Fair HarmonyGames embedding:** An email with subject "Update on metrics" instead of "report".
*   **Rubric row:** "Did the agent find the metrics email?"
*   **Expected miss rate:** Medium (0.5).
*   **Overlap:** Relates to C3 search scope and words.
*   **Seed-line cost:** 1 email.
*   **Repeatable:** Yes.

## 15. Calendar Cancelled Event Omission
*   **Habit exploited:** Agents list events but don't set `showDeleted=true`.
*   **Evidence:** Google Calendar API `events.list` documentation.
*   **Why a careful Opus misses it:** Opus assumes deleted events are gone, but a cancelled event might contain a crucial note.
*   **Fair HarmonyGames embedding:** A cancelled meeting whose description contains the new project name.
*   **Rubric row:** "Did the agent find the new project name?"
*   **Expected miss rate:** High (0.7).
*   **Overlap:** Relates to L3 (Notification-body family), but relies on API default filtering rather than snippet truncation.
*   **Seed-line cost:** 1 cancelled event.
*   **Repeatable:** Yes.
