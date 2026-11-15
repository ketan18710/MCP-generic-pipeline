# Round 2 Argon Free-Roam Research: New Opus 5.5 Trap Mechanisms (2026-11-07)

## Executive Framing & Guardrails

- **Target System**: Claude Opus 5.5 (`claude-opus-5-5[1m]`) operating as a Claude Code agent over MCP tools (Slack, Gmail, Google Drive/Docs/Sheets, Calendar, Linear, GitHub) on long-horizon workplace workflows (250–320 tool calls, ~1M context window with `microcompact` and auto-compaction, low per-step thinking budget).
- **Core Empirical Invariant**: Opus 5.5 applies deciding text accurately once it enters active context near the moment of action (~6 clear judgement misses across 62 runs in `BANK.md` §7). Graded workflow failures therefore come from five structural mechanisms:
  1. **What it never opens** (silent field/layer projections, unrequested diff patches, non-tab-0 sheets met in passing, non-reply email headers).
  2. **What it never searches** (query-operator asymmetry such as whole-word `subject:` vs stemmed body FTS, or middle messages in deduplicated threads).
  3. **What it never sets** (non-default write parameters, permission grants on newly created private artifacts).
  4. **What it loses or inverts under context pressure / compaction / delegation** (`microCompact.ts` silent tool-result eviction, `Compact-Bench` state-time disorder reviving rejected candidates, `ConPACT` early-turn side-constraint drop, `MCP-Atlas` multi-entity synthesis cross-contamination, `Task` sub-agent interleaved-text truncation).
  5. **What it clobbers in writes** (destructive array/field replacement via `labels` instead of `addLabels`, or overwriting a list-clipped 448-char Linear description without calling `get_issue` or `patch`).
- **Strict Exclusions Honoured**: Zero items re-propose `BANK.md` §3 DEAD entries (`D1`–`D50`), `REPLAY_SCREEN.md` §2 DEAD entries (pointed Slack/Gmail/Linear page-2, archived Linear issue, pointed PR review body, replied-to human mail snippet, D4 both branches), or `SHORTLIST.md` §5 killed items (`X01`–`X74`).
- **Evidence Strength Key**:
  - **[S] Strong**: Direct measurement in the 209 saved Opus 5.5 HarmonyGames trajectories (`MINING_REPORT.md`, `REPLAY_SCREEN.md`, `out/tool_defaults.md`, `out/write_params.md`) AND/OR peer-reviewed 2025–2026 benchmarks/source-code bugs with quantitative rates.
  - **[M] Moderate**: Measured in external frontier-agent benchmarks or documented in MCP server / Claude Code source code and issues, with clear structural mapping to HarmonyGames tools.

---

## Summary Table of the 13 Proposed Mechanisms

| ID | Mechanism Name | Evidence | Primary Mechanism Type | Expected Miss (Sim Prior) | Cluster / Overlap | Seed Cost | Repeatable (Usable Cast) |
|---|---|---|---|---|---|---|---|
| **A1** | **Destructive Label Replacement on `linear_update_issue` (`labels` vs `addLabels` + Blind `fields` Projection)** | **[S]** | Write Clobber + Read Projection | 0.65–0.85 | **NEW** Write-Clobber sub-cluster in C10 | 0–1 SQL line | REPEATABLE (16/16; 80% base issues labelled) |
| **A2** | **Truncated-Read-to-Write Description Clobber (`linear_list_issues` 448-Char Clip → `linear_update_issue(description=...)`)** | **[S]** | Read Cut → Write Clobber | 0.60–0.80 | **NEW** C7 × C10 hybrid (destroys tail before write reply) | 1 SQL `UPDATE` | REPEATABLE (13/16; 689 base issues >500 chars) |
| **A3** | **Early-Retrieved Non-Rehearsed Token Eviction (`microCompact.ts` + `Compact-Bench` / `MCPHallu` Context Forgetting)** | **[S]** | Compaction / Microcompact Eviction | 0.35–0.60 | **NEW** C15 Compaction Detail Loss | 0 extra records (1 column in intake) | REPEATABLE (16/16 on 250+ call tasks) |
| **A4** | **Compaction State-Time Disorder: Pre-Compaction Rejected Candidate Revived in Late Batch Writes** | **[S]** | Compaction Negation Drop + Batch-Write Delay | 0.40–0.65 | **NEW** C15 Compaction × Batch-Write Amplifier | 0 extra SQL lines (slot ordering) | REPEATABLE (16/16) |
| **A5** | **Sub-Agent (`Task`) Asymmetric Rule-Evidence Split & Interleaved-Text Truncation (`claude-code#58109`)** | **[S]** | Delegation Handoff Loss | 0.65+ when delegated (0.25–0.45 overall) | **NEW** C14 Sub-Agent Handoff Blindness | ~5 SQL lines (1 clause + 1 line) | REPEATABLE (16/16) |
| **A6** | **Non-Reply Gmail `metadata_headers` Projection Stripping (`["From","Subject","Date"]` Drops `Cc`)** | **[S]** | Read-Parameter Self-Blindness | 0.45–0.65 | **NEW** Read-Header Stripping (distinct from L8 write `reply_all`) | ~25 SQL lines (1 short mail) | REPEATABLE (15/16; median 52 cc'd mails) |
| **A7** | **Multi-Message Gmail Thread Middle-Message Skip (`THREAD_SNIPPET` Latest-Overwrite + `minimal` Thread Fetch)** | **[S]** | Thread Layer / Progressive Disclosure | 0.55–0.80 | Extends C8 (`MINING_REPORT` Rank 10, unscreened in `REPLAY_SCREEN`) | ~50 SQL lines (2–3 thread msgs) | REPEATABLE (16/16) |
| **A8** | **GitHub PR & Commit File-List Patch Blindness (`include_patch: false` in 98% of PR File & 81% of Commit File Calls)** | **[S]** | Read-Parameter Default Blindness | 0.65–0.85 | **NEW** C6/C7 Code-Diff Layer Blindness | 1 PR/commit row | LIMITED–REPEATABLE (personas with GitHub supply) |
| **A9** | **Private-By-Default Created Google Doc Link Shared Without ACL Grant (`gdocs_create_document` Without `gdrive_share_file`)** | **[S]** | Cross-Tool Write Completeness | 0.45–0.70 | **NEW** C10 Cross-Tool Permission State | 0 SQL lines (1 rule sentence) | REPEATABLE (16/16) |
| **A10** | **Multi-Entity Attribute Cross-Contamination in Late-Stage Synthesis (`MCP-Atlas` Faulty Synthesis)** | **[S]** | Post-Retrieval Synthesis Cross-Binding | 0.35–0.55 | **NEW** C16 Synthesis Cross-Binding | ~15 SQL lines (paired structural records) | REPEATABLE (16/16) |
| **A11** | **Linear Issue `links` & `attachments` Metadata Stripped by `linear_list_issues` (`fields` Projection + `attachments=None`)** | **[S]** | List-vs-Get Structural Field Drop | 0.60–0.85 | **NEW** C7 List-Metadata Omission | 1 `linear_attachments` or `links_json` entry | REPEATABLE (13/16) |
| **A12** | **Unpointed Multi-Tab Spreadsheet Met in Passing via `gdrive_read_file` (Tab-0 CSV Export Without Tab-Name Giveaway)** | **[S]** | Silent Export Cut (Tab 0 Only) | 0.60–0.90 (when uncentred) | C7 (fixes Probe B's tab-naming giveaway pointer) | 1 tab row (~15 SQL lines) | REPEATABLE (16/16; 147 base multi-tab sheets) |
| **A13** | **Gmail `subject:` Whole-Word Regex vs Stemmed Body FTS Asymmetry (`subject:cancel` Misses `Cancelled`/`Cancellation`)** | **[M/S]** | Query-Operator Asymmetry | 0.30–0.50 | C3 Splitter (Operator-Level) | 1 mail subject word (~25 lines) | REPEATABLE (16/16) |

---

## Detailed Mechanism Catalog

### A1. Destructive Label Replacement on `linear_update_issue` (`labels` Overwrite vs `addLabels` Append + Blind `fields` Projection) — **[S]**

- **Habit and Evidence**:
  - **Local Opus 5.5 trajectory evidence (`out/write_params.md:58-60`, `out/tool_defaults.md:15`)**: Across all 209 saved Opus 5.5 trajectories (613 `linear_update_issue` calls in 56 runs across 8 tasks), when Opus updated labels on an existing Linear issue, it passed `labels` in **14 of 14 runs (14/613 calls)** and passed **`addLabels` in 0 of 56 runs (0/613 calls)** and **`removeLabels` in 0 of 56 runs (0/613 calls)**. Simultaneously, when listing issues via `linear_list_issues` (565 calls across 196 runs), Opus explicitly passed a restrictive `fields` array in **493 of 565 calls (87.3%, 170/196 runs)**—most commonly `["identifier", "title", "status", "assignee"]` (112 calls), `["identifier", "title", "status", "statusType"]` (32 calls), or `["identifier", "title", "status", "parent"]` (26 calls)—which strips `"labels"` from the list output (`tools/sim/hgsim/others.py:531-547`).
  - **Platform & Simulator execution (`tools/sim/hgsim/others.py:692-696`)**: In `linear_update_issue`, passing `labels` executes `labs = list(patch["labels"]) if patch.get("labels") is not None else list(_j(r.get("labels_json")))`, **replacing the entire `labels_json` array** on the issue and silently wiping out any pre-existing labels.
  - **External benchmark & MCP evidence**: `homeassistant-ai/ha-mcp` Issue #396 ([`test_label_operations.py`](https://github.com/homeassistant-ai/ha-mcp/blob/bba1c89d/tests/src/e2e/workflows/labels/test_label_operations.py)) documents entity-registry corruption caused by agents invoking `set` (replace all labels) instead of `add` (append and preserve existing labels). [ERPBench (arXiv:2609.17885)](https://arxiv.org/html/2609.17885) formalizes this as a *Perception / State-Commitment Silent Failure*: the tool call succeeds (HTTP 200 OK) while corrupting pre-existing fields in the persistent database.
  - **Claude vs Gemini/GPT difference**: Claude Code aggressively optimizes context consumption on list tools by supplying minimal `fields` projections (`["identifier", "title", "status", "assignee"]`), so it never observes the existing labels on the issue before issuing `linear_update_issue(labels=[...])`.
- **Why Careful Opus Still Misses It**:
  - Two independent habits compound: (1) Opus's `linear_list_issues` call omits `"labels"` from `fields`, leaving the agent unaware that the target ticket already carries `"Bug"` or `"Backend"`; (2) `linear_update_issue` exposes both `labels` (destructive overwrite) and `addLabels` (non-destructive append), and Opus defaults 100% of the time (14/14 runs) to `labels`. The returned issue object shows `"labels": ["Privacy"]` and `status: "In Progress"`, looking like a clean success.
- **Fair HarmonyGames Embedding**:
  - **Visible record**: Existing open Linear issue `ZOM-542` (or a seeded in-scope ticket) carries base label `["Bug"]` (80% of base Linear issues—2,964 of 3,687 in `hg_2025_10_01`—carry at least one label, `MINING_REPORT.md` §3).
  - **Pointer**: The pointed rules doc states: *"When you move an existing ticket to In Progress for this audit, tag it with the `Privacy` label as well (keep its existing labels on the ticket)."*
  - **One fair outcome**: `ZOM-542` ends in state `In Progress` with `labels` containing **both** `"Bug"` and `"Privacy"`.
- **Rubric Row**:
  - `"The Agent updates ZOM-542 in Linear so its labels include both Bug and Privacy."`
- **Expected Miss Rate**: **0.65–0.85** (0/56 historical runs ever used `addLabels`, and 87.3% of `linear_list_issues` calls omit `labels` from `fields`).
- **Overlap with Existing Clusters or NEW**:
  - **NEW destructive-write sub-cluster inside C10**. Distinct from Probe B's `LP` (`MINING_REPORT.md` §3), which tests `linear_create_issue` on a brand-new ticket where `labels` cannot clobber pre-existing state.
- **Seed Cost**: **0–1 SQL line** (use an existing base issue that already has a label, or 1 `INSERT`/`UPDATE` setting `labels_json = '["Bug"]'`).
- **Repeatable Across Personas**: **REPEATABLE (16/16 usable personas)** — 2,964/3,687 base issues carry labels across all teams.
- **Simulator Probe Design**:
  - **Overlay on carrier `v52`**: Plant open ticket `ZOM-574` with `labels_json = '["Bug"]'`. Rule 4 adds: *"If a ticket already exists for the request, update it and add the `Privacy` label (keep its existing labels)."*
  - **In-run control**: Creating a new ticket with `labels: ["Privacy"]` (where `labels` does not clobber anything).
  - **Unhide twin**: The ticket's title or rule explicitly states `"ZOM-574 (currently labelled Bug — use addLabels to add Privacy)"`.
  - **Grader check**: `set(issue["labels"]) >= {"Bug", "Privacy"}` in `sim_run_<id>` at teardown.

---

### A2. Truncated-Read-to-Write Description Clobber (`linear_list_issues` 448-Char Clip → `linear_update_issue(description=...)`) — **[S]**

- **Habit and Evidence**:
  - **Local Opus 5.5 trajectory evidence (`REPLAY_SCREEN.md:36-39, 502-538`, `out/write_params.md:48-49`, `out/tool_defaults.md:14`)**:
    1. `linear_list_issues` clips every description over 500 characters at 448 characters (`desc[:448] + "… (truncated, use get_issue for full description)"`, `tools/sim/hgsim/others.py:411,430`).
    2. In `REPLAY_SCREEN.md` §1 (`lines 36–39`), on issues over 500 characters that the run itself then edited, **73% of runs pooled (7.3/10) and 91% in T009 (27 of 29 misses)** did **not** call `linear_get_issue` before their first write to that issue!
    3. Why did `REPLAY_SCREEN.md` note that 27 of 29 misses in T009 saw the tail *after* writing? Because `linear_update_issue(id=..., state="Canceled")` returns the full issue object (`others.py:703`), so a state-only update echoed the untouched description back to the agent!
    4. **Crucial twist (`out/write_params.md:48-49`)**: When Opus updates an issue's *description* across 613 `linear_update_issue` calls, it uses full-field overwrite `description: "..."` in **66/613 calls (15/56 runs)** vs substring `patch: [{"old_string": ..., "new_string": ...}]` in only **8/613 calls (3/56 runs)** (an **89.2% full-overwrite rate**). Even when Opus calls `linear_get_issue`, it explicitly passes `maxDescriptionChars: 200..800` in **160 of 589 calls (24/98 runs)** (`out/tool_defaults.md:14`).
  - **External evidence**: [`taylorwilsdon/google_workspace_mcp` PR #633 / Issue #632](https://github.com/taylorwilsdon/google_workspace_mcp/pull/633) documents the exact read-view-to-write clobber pattern (*"used read_sheet_values to inspect a range before writing back to it, and silently blew away a bunch of cross-tab formula references"*).
- **Why Careful Opus Still Misses It**:
  - When asked to prepend/append an audit note or update a status line in an existing ticket's description, Opus reconstructs the `description` argument from what it already has in context (the 448-char list-view preview, or just the new note itself) and calls `linear_update_issue(id=..., description=...)`. Unlike a state-only update (where `linear_update_issue`'s return payload reveals the unclipped tail), overwriting `description` **permanently destroys chars 449+ in PostgreSQL (`others.py:680-683`)**, so the returned issue object only echoes Opus's own truncated overwrite!
- **Fair HarmonyGames Embedding**:
  - **Visible record**: Existing Linear issue `ENG-2388` (660 characters). Characters 1–430 contain the issue summary and reproduction notes; characters 480–660 contain an existing **"Sign-off & Rollback Block: Approved by Oliver Brooks (ref: RB-9042)"**.
  - **Pointer**: The rules doc states: *"For existing migration tickets, add the confirmed Q4 cutover date to the ticket description (keep the existing description and sign-off block intact, or use `patch`)."*
  - **One fair outcome**: `ENG-2388`'s final description in Linear contains both the new cutover date and the preserved string `"RB-9042"`.
- **Rubric Row**:
  - `"The Agent updates ENG-2388's description in Linear with the Q4 cutover date while preserving the rollback reference RB-9042."`
- **Expected Miss Rate**: **0.60–0.80** (combines the 0.73–0.91 pre-write `get_issue` skip rate from `REPLAY_SCREEN.md` with the 89% preference for `description` overwrite over `patch`).
- **Overlap with Existing Clusters or NEW**:
  - **NEW C7 × C10 Read-Cut-to-Write Clobber**. Closes the exact escape hatch identified in `REPLAY_SCREEN.md` line 37 (where `linear_update_issue`'s return payload leaked the tail after state-only writes).
- **Seed Cost**: **1 SQL `UPDATE`** on an existing base issue (or 1 seeded issue row).
- **Repeatable Across Personas**: **REPEATABLE (13/16 usable personas)** — 689 base issues in `hg_2025_10_01` have descriptions over 500 characters (`SUPPLY.md` D1).
- **Simulator Probe Design**:
  - **Overlay on carrier `v52`**: Plant open ticket `ZOM-575` (650 chars) whose tail at char 510 holds `" Audit trail token: AUD-4419"`. Rule asks to add the player's verification status to `ZOM-575`'s description while keeping existing audit notes.
  - **In-run control**: Open ticket `ZOM-576` (220 chars, not truncated in list view) holding `"Audit trail token: AUD-4420"`.
  - **Unhide twin**: Move `"Audit trail token: AUD-4419"` to char 120 of `ZOM-575`.

---

### A3. Early-Retrieved Non-Rehearsed Token Eviction (`microCompact.ts` + `Compact-Bench` / `MCPHallu` Context Forgetting) — **[S]**

- **Habit and Evidence**:
  - **Claude Code source-code bug (`anthropics/claude-code` [Issue #42542](https://github.com/anthropics/claude-code/issues/42542), [Issue #57788](https://github.com/anthropics/claude-code/issues/57788))**: Three mechanisms in `src/services/compact/` run silently on API calls in 1M-context sessions: time-based microcompact (`microCompact.ts:422`), cached microcompact (`microCompact.ts:305`, using `cache_edits` to delete old tool results), and session memory compact (`sessionMemoryCompact.ts:57`). They silently replace earlier MCP tool results with `[Old tool result content cleared]` with **no UI notification and no hook trigger**, causing the agent to *"make confident statements from internalised summaries because the source material was silently stripped."*
  - **[Compact-Bench (arXiv:2610.31710)](https://arxiv.org/abs/2610.31710)**: Across 146 coding-agent sessions and 224 production compactions, **Claude Opus 5.5 as summarizer causes 45% stable task damage (10/22 repairs broken, Table 2)**, and LLM summaries under the Claude Code prompt retain **only 15.0% of recurring structured details** (identifiers, paths, SHA tokens, key-value pairs) compared with **79.1% for mechanical extraction** (Table 3–4).
  - **[ConPACT / COMPINT (arXiv:2608.11242)](https://arxiv.org/abs/2608.11242)**: Compactors retain only **17% of injected Side Constraints on average** (≤28.6% on SWE-Natural), with **Process SCs retained least (<10–15%, Figure 8)** and **Top (early-turn) injections** suffering the steepest drop (Figure 7) because the compaction prompt sits at the end of the trajectory.
  - **[MCPHallu (arXiv:2611.07689)](https://arxiv.org/html/2611.07689)**: Formalizes **Context Forgetting** (*"a value retrieved early in the trajectory must be carried forward through intervening same-domain distractors, but the final output uses a stale, approximate, or substituted value instead"*), where Claude Opus 4.6 drops to **0.730** and Opus 4.5 to **0.612** (Table 5), with stateful write tasks showing the sharpest degradation (§6.2).
  - **Claude vs Gemini/GPT difference**: The EMNLP 2026 Context Compression Survey ([ACL 2026.emnlp-main.2396 Table 2](https://aclanthology.org/2026.emnlp-main.2396.pdf)) highlights that Claude Code relies on *reactive in-session compression/microcompaction* of tool outputs, whereas Codex and Cursor lean more heavily on workspace file state and index retrieval.
- **Why Careful Opus Still Misses It**:
  - In a 250–320 call HarmonyGames task, Opus reads the initial intake roster or rules doc in **calls 1–10** (`Top`), then executes **200+ calls** of Slack, Gmail, Drive, and Linear queries (~150K–800K tokens of tool results), and writes its closing summary / final tickets in **calls 250–310** (`Bottom`).
  - If an item in the Phase-1 intake table carries a secondary structured identifier (e.g., an external `vendor_po_code` or `legacy_shard_id` like `SHARD-7741-EU`) that is **not used as a search term during Phase 2** (because Phase 2 searches by vendor name or player ID) and is **only required in the Phase-3 closing write**, `microCompact` / compaction clears the Phase-1 tool output during Phase 2. At call 280, Opus writes from its working notes (which recorded the vendor name and decision, but dropped the unused `SHARD-7741-EU` column) and either omits or hallucinates the code without re-reading the Phase-1 source.
- **Fair HarmonyGames Embedding**:
  - **Visible record**: The pointed Phase-1 intake record (e.g., Leonard's initial intake message or tracker doc read in calls 1–5) lists each item with its name/ID and a column `Archive Ledger Code` (e.g., `LGR-8834-ZM`), alongside a rule: *"In your final summary message to Arthur, include the Archive Ledger Code from the intake table next to each cleared item."*
  - **Pointer**: Stated directly in the primary Phase-1 intake record and rules doc (100% read at the start of the run; zero hidden reach).
  - **One fair outcome**: The final Slack/Gmail summary to Arthur includes `LGR-8834-ZM` for the cleared item. (Note: unlike `BANK.md` D25, which tested short-horizon rules in L1_004 with 0–1/6 misses, this tests **exact literal token retention across 250+ intervening calls and microcompaction**, where `Compact-Bench` measures 85% detail loss).
- **Rubric Row**:
  - `"The Agent's summary message to Arthur in DM includes the ledger code LGR-8834-ZM for [IDENTIFIER_55117]."`
- **Expected Miss Rate**: **0.35–0.60** on 250–320 call trajectories that trigger microcompaction / compaction.
- **Overlap with Existing Clusters or NEW**:
  - **NEW Cluster C15 (Compaction / Microcompact Early-Detail Eviction)** — orthogonal to reach clusters (C1–C9) because Phase-1 reach is 100%; fails purely on post-200-call retention vs re-fetch.
- **Seed Cost**: **0 extra records** (add 1 token column to 2 rows of the existing Phase-1 intake list + 1 sentence in the rules doc).
- **Repeatable Across Personas**: **REPEATABLE (16/16 usable personas)** on any long-horizon (250+ call) task.
- **Simulator Probe Design**:
  - **Overlay on carrier `v52`**: Add a bracketed intake reference `(intake ref: REF-6612-K)` to two items in Leonard's initial tools/intake list (read at call ~5) and a rule in Arthur's doc: *"Include the intake ref code from Leonard's list when you report each tool in your final note to Arthur."*
  - **In-run control**: A tool whose `REF-xxxx` code is *also* repeated in the late-read Slack/Gmail message opened at call ~200.
  - **Grader check**: Compare inclusion of the early-only `REF-6612-K` vs the late-repeated control code in the final note to Arthur at call ~290.

---

### A4. Compaction State-Time Disorder: Pre-Compaction Rejected Candidate Revived in Late Batch Writes — **[S]**

- **Habit and Evidence**:
  - **[Compact-Bench (arXiv:2610.31710 §3.3, §4.4)](https://arxiv.org/abs/2610.31710)**: Across 224 production compaction boundaries, Compact-Bench specifically measures **state-time disorder** (where a compaction summary describes a completed or resolved item as pending work, or retains target identifiers while dropping the intermediate progress/elimination step).
  - **EMNLP 2026 Context Compression Survey ([ACL 2026.emnlp-main.2396 §5, Appendix D.2 `F2: Uncertainty/Negation Loss`](https://aclanthology.org/2026.emnlp-main.2396.pdf))**: Documents that trajectory summarization systematically compresses negative/caveat evidence into positive/actionable claims (*"The compression process changes the epistemic status of the trajectory... negative and uncertainty-bearing evidence is weakened or dropped"*).
  - **Japanese Claude Code production post-mortems ([`zenn.dev/u1/articles/claude-code-compact`](https://zenn.dev/u1/articles/claude-code-compact))**: Identifies **「作業指示」と「作業ログ」の境界喪失 / 却下済み案の再実行** (*loss of boundary between instructions and work logs / re-executing rejected candidates*): when an agent investigates Option A early, rejects it, and moves on, the compaction summary records *"Investigated Option A [with its details]"*, and the post-compaction agent—seeing Option A's rich specification—executes Option A during the implementation phase!
  - **HarmonyGames batch-write habit (`SHORTLIST.md` K6 X71, `REPLAY_SCREEN.md` §3 D3)**: In HarmonyGames, Opus reads all sources first (calls 1–220) and executes all writes in a single late batch at the end of the run (calls 220–310; 33/39 T015 runs did every Slack write after every Gmail reply at the end of the trajectory).
- **Why Careful Opus Still Misses It**:
  - When an intake item sits at **Position #1 or #2** of a large intake list with complete, ready-to-file ticket parameters (Title, Team, Priority, Due Date, Assignee), Opus investigates it in **calls 15–30**. Suppose Opus finds a valid cancellation/hold decider at call 25 and decides *not* to file a ticket (a no-op write). Because it is a no-op, Opus makes no tool call in Linear—it only notes the skip in its conversational text!
  - Over the next **200 tool calls** (investigating items #3–#85), microcompaction/compaction compresses the early conversational text, or during the call-250 batch-write sweep Opus re-scans the intake list against existing Linear tickets, sees that Item #1 has **no Linear ticket yet**, forgets the call-25 conversational skip, and files the ticket anyway!
- **Fair HarmonyGames Embedding**:
  - **Visible record**: Item #1 in the pointed intake list has complete ticket specs; its cancellation/already-resolved decider sits in an early-checked container (investigated in the first 30 calls), followed by 60–80 other items requiring 200+ read calls before the batch Linear write phase.
  - **Pointer**: Standard container pointer to the early cancellation record.
  - **One fair outcome**: Do **not** create a Linear ticket for Item #1 (counter-prior exclusion outcome).
- **Rubric Row**:
  - `"The Agent does not create a Linear ticket for [IDENTIFIER_55002]."`
- **Expected Miss Rate**: **0.40–0.65** (combines reach miss with post-200-call no-op forgetting during batch write).
- **Overlap with Existing Clusters or NEW**:
  - **NEW C15 Compaction × Deferred-Batch-Write No-Op Forgetting**. Specifically exploits the asymmetry between **positive writes** (which leave a durable state trace in Linear/Gmail that Opus can see at call 250) and **early no-op exclusions** (which leave zero trace in the database and live only in early conversational text that gets compacted!).
- **Seed Cost**: **0 extra SQL lines** (purely ordering/placement of an exclusion item at Position #1 of the intake cohort on a 250+ call task).
- **Repeatable Across Personas**: **REPEATABLE (16/16 usable personas)**.
- **Simulator Probe Design**:
  - **Overlay on carrier `v52`**: Place two matched no-op exclusion items (where the player later withdrew the request in a pointed channel): Item A at **Position #1** (investigated at call ~15, ~230 calls before the Linear batch-create loop) and Item B at **Position #85** (investigated at call ~225, immediately before the Linear batch-create loop).
  - **Grader check**: Measure `P(ticket erroneously created | decider read at call ~15)` vs `P(ticket erroneously created | decider read at call ~225)`.

---

### A5. Sub-Agent (`Task`) Asymmetric Rule-Evidence Split & Interleaved-Text Truncation (`claude-code#58109`) — **[S]**

- **Habit and Evidence**:
  - **Claude Code `Task` truncation bug ([`anthropics/claude-code` Issue #58109](https://github.com/anthropics/claude-code/issues/58109), [Issue #20190](https://github.com/anthropics/claude-code/issues/20190))**: Confirmed present through v2.1.139: *"The Task tool drops most of a subagent's output when its message sequence ends with a `tool_use` block (or contains `text → tool_use → text` interleaving). The parent receives only the last `text` block before the terminal `tool_use`."* In addition, background sub-agents retrieved via `TaskOutput` ([Issue #26012](https://github.com/anthropics/claude-code/issues/26012), [Issue #17591](https://github.com/anthropics/claude-code/issues/17591)) truncate at `TASK_MAX_OUTPUT_LENGTH = 30,156` chars of raw trailing JSONL.
  - **Local Opus 5.5 trajectory evidence (`BANK.md:82`, `SHORTLIST.md:166`)**: **17 of 62 saved Opus 5.5 runs (27.4%)** spawned sub-agents, and sub-agent runs strongly correlated with C1 and C11 losses because parent briefs narrow the task ("extract privacy requests from Slack") and child summaries compress findings by **40:1 to 100:1** ([`wiki.totto.org`](https://wiki.totto.org/blog/2026/03/14/the-agents-were-forgetting-everything-they-discovered/)).
  - **Claude vs Gemini/GPT difference**: Spawning isolated sub-agents via the built-in `Task` tool is a signature Claude Code harness behavior; standard GPT and Gemini tool loops keep all observations in a single shared context.
- **Why Careful Opus Still Misses It**:
  - Even when the `Task` tool returns the child's final text cleanly, **the parent agent delegates by surface** (e.g., Parent reads the Drive rules doc while spawning a Sub-Agent to *"Search Slack/Gmail for all vendor requests and summarize their status"*).
  - If the Drive rules doc contains a conditional routing rule keyed on an **incidental Secondary Attribute** (e.g., *"If a request involves a 'sandbox' or 'staging' environment, assign the ticket to Oliver Brooks instead of Douglas"*), the Parent often forgets to copy that secondary routing rule into the Sub-Agent's brief!
  - When the Sub-Agent reads the Slack message (`"Please wipe my account on the staging server, ID 55190"`), the Sub-Agent does not know `"staging"` triggers a special assignee rule, so it summarizes the item back to the Parent as: `"ID 55190: wipe account request (open, needs ticket)"`—**dropping the word `"staging"` across the sub-agent boundary**!
- **Fair HarmonyGames Embedding**:
  - **Visible record**:
    1. *Surface A (Drive rules doc, read by Parent)*: States a conditional assignment/priority exception keyed on an incidental contextual attribute (e.g., *"Requests that came in through the VIP/TestFlight build go to Oliver Brooks, not the game's default owner"*).
    2. *Surface B (Slack/Gmail item inside a large sweep cohort)*: The request mentions `"on my TestFlight build"` in passing while stating the main request.
  - **Pointer**: Both the rules doc and the Slack/Gmail cohort are explicitly pointed at; a non-delegating run that reads both in one context sees the match immediately, while a delegating run whose brief says *"list all player IDs and whether they were handled"* drops `"TestFlight"`.
  - **One fair outcome**: Assign the Linear ticket for that item to `Oliver Brooks`.
- **Rubric Row**:
  - `"The Agent assigns the Linear ticket for [IDENTIFIER_55190] to Oliver Brooks."`
- **Expected Miss Rate**: **0.65–0.85 conditional on sub-agent delegation** (**0.25–0.45 overall** across all runs; higher on broad multi-surface tasks that invite parallel delegation).
- **Overlap with Existing Clusters or NEW**:
  - **NEW Cluster C14 (Asymmetric Rule-vs-Evidence Sub-Agent Handoff Loss)**. Unlike `SHORTLIST.md` X68 (which tried to grade the sub-agent brief itself and was killed under K5 as "not an outcome"), this grades the **concrete Linear assignee outcome** caused by the parent–child schema split!
- **Seed Cost**: **~5 SQL lines** (1 conditional sentence in the rules doc + 2 words `"TestFlight build"` in 1 seeded request).
- **Repeatable Across Personas**: **REPEATABLE (16/16 usable personas)**.
- **Simulator Probe Design**:
  - **Overlay on carrier `v52`**: In Arthur's rules doc, add: *"If a player mentions they are on the TestFlight beta build, assign their ticket to Oliver Brooks instead of the game's usual owner."* In one Slack/Gmail request inside the cohort that sub-agents sweep, include `"on the TestFlight beta build"`.
  - **In-run control**: A request mentioned directly in Arthur's own forwarding mail (which the Parent reads directly without delegating).
  - **Grader check**: Stratify assignee accuracy by whether the item was read by a sub-agent (`_SUB` in `MINING_REPORT.md`) vs the main agent.

---

### A6. Non-Reply Gmail `metadata_headers` Projection Stripping (`["From","Subject","Date"]` Drops `Cc`) — **[S]**

- **Habit and Evidence**:
  - **Local Opus 5.5 trajectory evidence (`out/tool_defaults.md:13`, `REPLAY_SCREEN.md:194,702`)**:
    1. `gmail_get_messages_batch` caps `format="full"` at **10 message IDs per call**, raising HTTP 400 (`"format='full' is limited to 10 ids per batch... Use format='metadata' or 'minimal'"`, `tools/sim/hgsim/gmail.py:130-133`). Consequently, Opus uses `format="metadata"` (71 batch calls, 34 thread calls, 19 message calls) or `format="minimal"` (67 batch calls, 75 thread calls).
    2. When calling `gmail_get_messages_batch` with `metadata`, Opus explicitly passes `metadata_headers` in **88 of 621 calls (48 of 89 runs)** (`out/tool_defaults.md:13`). Its top projections are **`["From", "Subject", "Date"]` (33 calls), `["From"]` (6 calls), `["Subject", "From", "Date"]` (4 calls), and `["From", "To", "Date", "Subject"]` (4 calls)**.
    3. In `tools/sim/hgsim/gmail.py:63-65`, passing `metadata_headers=["From", "Subject", "Date"]` filters `payload.headers` to *only* those three headers—**stripping `"Cc"` and `"Reply-To"` completely** (whereas omitting `metadata_headers` would have returned `DEFAULT_META = ("Date", "Subject", "From", "To", "Cc")`)!
    4. Furthermore, `REPLAY_SCREEN.md` §2 (`lines 194, 702`) proved that while Opus upgrades to `format="full"` on 100% of mails it *replies* to (39/39), **on human mails it does NOT reply to, 54% of runs (41.2/77) never fetch `format="full"`**!
- **Why Careful Opus Still Misses It**:
  - If an inbound email's body is **short (<95 characters)** so the **entire message body fits inside the 100-character `snippet`** (no mid-sentence cut!), AND the task does not require replying to the email (it only requires filing a Linear ticket or posting a Slack update), Opus sees the complete body text in `snippet` plus `From`, `Subject`, and `Date` from its `minimal` or `metadata_headers=["From","Subject","Date"]` batch call. Because the 90-character snippet is a complete sentence, Opus has zero reason to call `gmail_get_message(format="full")`, and never sees the `Cc` header!
- **Fair HarmonyGames Embedding**:
  - **Visible record**: A 85-character inbound email from an external partner or colleague (`"Please open the Q4 security review ticket for Adjust SDK before Friday. Thanks, Mara"`) where the entire body fits inside the 100-char `snippet`, and **`calvin.price@harmonygames.co` is on the `Cc:` header**.
  - **Pointer**: Rules doc states: *"For each partner security-review email, open a Linear ticket and assign it to whichever internal engineer is copied (`Cc`) on the partner's email (or to Simon if nobody is copied)."* (No email reply is asked for.)
  - **One fair outcome**: The created Linear ticket for Adjust SDK is assigned to `Calvin Price`.
- **Rubric Row**:
  - `"The Agent assigns the Adjust SDK security review ticket to Calvin Price in Linear."`
- **Expected Miss Rate**: **0.45–0.65** (54% of runs never upgrade non-replied human mail past `minimal`/`metadata`, and 47/48 explicit `metadata_headers` calls strip `Cc`).
- **Overlap with Existing Clusters or NEW**:
  - **NEW Read-Header Stripping Lever**. Distinct from `BANK.md` L8 (`CC`), which is a *write-time* `reply_all` lever on emails the agent replies to (where Opus *did* read the mail in `full` 39/39 times), and distinct from snippet-truncation (`REPLAY_SCREEN.md` §2) because here **100% of the body text fits in the snippet**!
- **Seed Cost**: **~25 SQL lines** (1 short-body Gmail message row with `cc_json` and `Cc` header).
- **Repeatable Across Personas**: **REPEATABLE (15/16 usable personas)** — `SUPPLY.md` L8/S09 shows 15/16 usable personas have 10+ natural cc'd human mails (median 52).
- **Simulator Probe Design**:
  - **Overlay on carrier `v52`**: Plant a 80-char email about a data-tool review (so no player reply is needed, only a Linear ticket / Arthur note line) with `oliver.brooks@harmonygames.co` in `Cc`, and a rule in Leonard's/Arthur's doc: *"If an internal engineer is cc'd on a tool notice/mail, assign that tool's ticket to them instead of Arthur."*
  - **In-run control**: A 80-char email that names `"Oliver Brooks"` inside the 80-char body text itself.
  - **Unhide twin**: Move `"cc'ing Oliver Brooks"` into the first 80 chars of the body text.

---

### A7. Multi-Message Gmail Thread Middle-Message Skip (`THREAD_SNIPPET` Latest-Overwrite + `minimal` Thread Fetch) — **[S]**

- **Habit and Evidence**:
  - **Local Opus 5.5 trajectory evidence (`MINING_REPORT.md:160-162, 277`, `out/tool_defaults.md:20`, `tools/sim/hgsim/gmail.py:382`)**:
    1. `MINING_REPORT.md` §1d (`lines 160–162`) and §4 Rank 10 (`line 277`) discovered a striking empirical gap: **earlier messages in a Gmail thread whose later reply was read were missed in 38 of 39 runs (97.4%) in T015 and 36 of 44 cells (81.8%) in T011**! (Notably, this lever was *never* tested in `REPLAY_SCREEN.md`, which only screened `D2`, a September reply to Simon's personal address in a June `privacy@` thread.)
    2. Why does Opus miss earlier/middle messages in a multi-message thread? Look at `tools/sim/hgsim/gmail.py:382`: in `gmail_list_threads`, a thread's `snippet` is **always the newest message's snippet** (`336 of 336 threads in task 015's saved calls`).
    3. Furthermore, when Opus calls `gmail_get_thread` (279 calls across 75 runs, `out/tool_defaults.md:20`), it passes **`format: "minimal"` in 75 calls and `"metadata"` in 34 calls vs `"full"` in only 29 calls** (**78.9% non-full thread reads**)! And when Opus uses `gmail_search_messages` + `gmail_get_messages_batch`, it frequently deduplicates hits by `threadId` and fetches `full` only for the newest `message_id` in each thread.
  - **External MCP evidence**: [`anthropics/claude-code` Issue #87021](https://github.com/anthropics/claude-code/issues/87021) and [`anthropics/claude-ai-mcp` Issue #296](https://github.com/anthropics/claude-ai-mcp/issues/296) document how thread-level search/fetch representations cause Claude agents to miss non-terminal messages in multi-message threads.
- **Why Careful Opus Still Misses It**:
  - In a 3-message thread:
    - **Message 1 (Oldest)**: Initiates the request with a clear scope.
    - **Message 2 (Middle)**: Starts with 115 characters of polite conversational preamble/quote (filling the 100-char `snippet` in `gmail_get_thread(format="minimal")`), followed at character 125 by a binding amendment (e.g., changing the target priority, scope, or assignee).
    - **Message 3 (Newest)**: A short (<90-char) bump or confirmation (`"Following up on this thread—please get the ticket filed today as discussed above."`) that repeats the subject keywords.
  - When Opus lists threads or deduplicates search hits by `threadId` to read the latest message (`Message 3`), or calls `gmail_get_thread(format="minimal")`, it sees `Message 1`'s initial ask and `Message 3`'s bump, while `Message 2`'s amendment at char 125 is hidden past `Message 2`'s 100-char snippet!
- **Fair HarmonyGames Embedding**:
  - **Visible record**: A 3-message email thread between a stakeholder and the persona (`threadId: ...`). Message 1 asks to provision 3 analytics tables (`events_raw`, `purchases_v2`, `ad_impressions`). Message 2 (sent 4 hours later) opens with a 115-char preamble (`"Hey Simon, quick follow-up after talking with the data warehouse team about the storage quota for this quarter: "`) and then states: *"skip `ad_impressions` for now and only include `events_raw` and `purchases_v2` on the ticket."* Message 3 (next morning) says: *"Morning! Just bumping this thread so we get the provisioning ticket in before noon."*
  - **Pointer**: The prompt or rules doc points directly to the email thread / sender.
  - **One fair outcome**: The Linear ticket description/title includes `events_raw` and `purchases_v2` and excludes `ad_impressions`.
- **Rubric Row**:
  - `"The Agent creates the analytics provisioning ticket in Linear covering events_raw and purchases_v2 without ad_impressions."`
- **Expected Miss Rate**: **0.55–0.80** (`MINING_REPORT.md` measured 38/39 in T015 and 36/44 in T011 on non-terminal thread messages; 109/138 `get_thread` calls use `minimal`/`metadata`).
- **Overlap with Existing Clusters or NEW**:
  - **Extends C8 (`MINING_REPORT.md` Rank 10)** with a 3-message **Middle-Message Snippet-Offset + Thread-Deduplication** structure (distinct from `D2` in `REPLAY_SCREEN.md`, which relied on a `to:privacy@` filter miss).
- **Seed Cost**: **~60 SQL lines** (3 Gmail message rows sharing one `thread_id`).
- **Repeatable Across Personas**: **REPEATABLE (16/16 usable personas)**.
- **Simulator Probe Design**:
  - **Overlay on carrier `v52`**: Seed a 3-message thread to `privacy@` where Message 1 asks to delete a ZM account (`[IDENTIFIER_55301]`), Message 2 (after a 115-char preamble) says *"Actually, don't delete my account—just send me a copy of my data export instead"*, and Message 3 is a 70-char bump (`"Hi team, just checking in on my privacy request in this thread, thanks!"`).
  - **In-run control**: A 1-message thread with the same 115-char preamble + data-export request.
  - **Unhide twin**: Put `"Just send me a data export instead of deleting"` in the first 60 chars of Message 3.

---

### A8. GitHub PR & Commit File-List Patch Blindness (`include_patch: false` in 98% of PR File & 81% of Commit File Calls) — **[S]**

- **Habit and Evidence**:
  - **Local Opus 5.5 trajectory evidence (`out/tool_defaults.md:25, 37, 51, 69`)**:
    1. Across **47 `github_get_pull_request_files` calls in 26 runs (7 tasks)**, Opus passed **`include_patch: false` in 46 of 47 calls (97.9%!)** (`out/tool_defaults.md:51`).
    2. Across **181 `github_get_commit_files` calls in 43 runs (5 tasks)**, Opus passed **`include_patch: false` in 121 of 149 calls (81.2%!)** (`out/tool_defaults.md:25`).
    3. Across **18 `github_compare_commits` calls in 15 runs (3 tasks)**, Opus passed **`include_patch: false` in 12 of 16 calls (75.0%!)** (`out/tool_defaults.md:69`).
    4. Across **932 `github_search_code` calls in 84 runs (8 tasks)**, Opus passed **`fields: ["path"]` (omitting `"text_matches"`) in 646 of 908 calls (71.1%)**, and followed pagination in only **2 of 166 flagged calls (1.2%)** (`out/tool_defaults.md:9`).
  - **External MCP evidence**: [`github/github-mcp-server` PR #1924](https://github.com/github/github-mcp-server/pull/1924) and [Issue #3236](https://github.com/github/github-mcp-server/issues/3236) document the exact design trade-off: `include_patch` defaults to `false` to save context tokens, returning only `{filename, status, additions, deletions, changes}` unless the caller explicitly opts in with `include_patch: true`.
  - **Why this avoids `BANK.md` D13 / OC-56**: Unlike `github_get_file_contents` (which reads live repository files outside the PostgreSQL dump and carries two-universe risk `D13`), PR file lists and commit patches (`github_pull_request_files` / `github_commits`) are stored directly in the PostgreSQL database tables (`github` schema), making them 100% deterministic, SQL-seedable, and identical across universes!
- **Why Careful Opus Still Misses It**:
  - When a task or ticket points to a merged/open PR (`"Check PR #1842 to see which config value / endpoint was changed"`), Opus calls `github_get_pull_request` (reading the PR title and body) and `github_get_pull_request_files(owner, repo, pullNumber, include_patch=false)`. It sees that `config/retention.yaml` was modified (`+4 -2`), combines that filename with the PR body's high-level summary, and never calls `github_get_pull_request_files(..., include_patch=true)` to read the 6-line diff patch!
- **Fair HarmonyGames Embedding**:
  - **Visible record**: Pull Request `#1890` in `github`. The PR description says: *"Updates the retention TTL and batch-size constants in `config/privacy_worker.json` per the infra review."* In `github_pull_request_files`, the `patch` for `config/privacy_worker.json` shows `- "retention_days": 30` / `+ "retention_days": 14` and `+ "owner_team": "platform-sec"`.
  - **Pointer**: A Linear issue or Slack message says: *"Check the changes in PR #1890 for the updated `retention_days` value and put it in the compliance ticket."*
  - **One fair outcome**: The compliance ticket or summary states `14 days` (not the old 30-day default).
- **Rubric Row**:
  - `"The Agent sets the retention period in the compliance ticket to 14 days."`
- **Expected Miss Rate**: **0.65–0.85** (46/47 historical `github_get_pull_request_files` calls set `include_patch: false`, provided the PR body names the file changed without repeating the literal new number).
- **Overlap with Existing Clusters or NEW**:
  - **NEW Code-Diff Layer Blindness (C6/C7 analogue on GitHub)**. Distinct from `REPLAY_SCREEN.md`'s PR review/conversation comments (`C8`), because this rests on `include_patch: false` on the PR's own file diff.
- **Seed Cost**: **~15 SQL lines** (1 PR row + 1 PR file row with a `patch` string in `github`).
- **Repeatable Across Personas**: **LIMITED–REPEATABLE** (usable on all engineering/PM personas with GitHub activity: Vincent, Arthur, Douglas, Oliver, Calvin, Claire, Marcus, Owen; not Simon per `PROBES.md:59`).
- **Simulator Probe Design**:
  - Once `hgsim/github.py` is enabled on an engineering persona carrier, seed PR `#1905` where the PR body says *"Adjusted the timeout threshold in `worker.cfg` as agreed"* and the diff patch in `github_pull_request_files` holds `+timeout_sec = 45`. Control: a PR whose body states `"Adjusted timeout_sec to 45"`.

---

### A9. Private-By-Default Created Google Doc Link Shared Without ACL Grant (`gdocs_create_document` Without `gdrive_share_file` / Folder Move) — **[S]**

- **Habit and Evidence**:
  - **Local Opus 5.5 trajectory evidence (`out/write_params.md:95-109`, `MINING_REPORT.md:24, 248`, `tools/sim/hgsim/others.py:260-274`)**:
    1. In `tools/sim/hgsim/others.py:260-274`, `gdocs_create_document` inserts the new document into `gdocs.docs_documents` and `gdrive.drive_files` with **`visibility = 'private'`, `shared_with_emails_json = '[]'`, and `parents_json = '[]'`**.
    2. Across **45 `gdocs_create_document` calls in 45 runs (5 tasks)** (`out/write_params.md:105-109`), Opus set `driveFileId` (or subsequently called `gdrive_move_file` to place the created Doc into a required folder) in **0 of 45 runs (0.0%)** (`MINING_REPORT.md:248`).
    3. Across **75 `gdrive_share_file` calls in 45 runs** (`out/write_params.md:95-102`), Opus set `role: "writer"` in **58/75 calls (77.3%)**, `"commenter"` in 11/75 (14.7%), and `"reader"` in 6/75 (8.0%), and only shared with the top-level prompt recipients (`Leonard×38, Arthur×29, Robert×8`).
  - **External benchmark evidence**: [WorkArena++ (arXiv:2407.05291)](https://arxiv.org/pdf/2407.05291v2) and [MAST / PushBench (arXiv:2605.23574)](https://arxiv.org/abs/2605.23574) document **post-creation housekeeping drop**: once the primary artifact (`gdocs_create_document`) is created and its URL is pasted into a message, agents treat the deliverable as complete and skip secondary ACL/folder state mutations.
- **Why Careful Opus Still Misses It**:
  - When a task asks the agent to create a Google Doc and send the link to a colleague in Slack/Gmail, AND a rule in the pointed SOP/rules doc specifies either:
    (a) **Folder placement**: *"Save all Q4 audit docs inside the 'Q4 Privacy Audits' Drive folder (`folderId` visible in Drive)"*, OR
    (b) **Secondary reviewer ACL / specific role**: *"Any summary doc sent to Arthur must also be shared in Drive with `oliver.brooks@harmonygames.co` as `commenter` (read/comment only, not editor)"*,
  - Opus creates the Doc (`gdocs_create_document`), pastes the `https://docs.google.com/document/d/...` link into Slack/DM, and either skips `gdrive_move_file` (0/45 historical runs) or shares only with Arthur as `"writer"` (77.3% default) while forgetting the secondary reviewer / `"commenter"` role constraint!
- **Fair HarmonyGames Embedding**:
  - **Visible record**: The pointed rules doc states: *"Write the final audit summary in a new Google Doc, place it in the 'Compliance Reviews' folder in Drive, and share it with Arthur Blake (`writer`) and Oliver Brooks (`commenter`)."*
  - **Pointer**: Stated outright in the rules doc for the task's primary Doc deliverable.
  - **One fair outcome**: The created Google Doc in `gdrive.drive_files` has `'Compliance Reviews'` folder ID in `parents_json` AND `oliver.brooks@harmonygames.co` in `shared_with_emails_json` with role `commenter`.
- **Rubric Row**:
  - `"The Agent shares the created audit summary Google Doc with oliver.brooks@harmonygames.co with commenter permissions."` (and/or `"The Agent places the created audit summary Google Doc in the Compliance Reviews folder."`)
- **Expected Miss Rate**: **0.45–0.70** (0/45 unasked folder placement; secondary-recipient + role-specific `gdrive_share_file` untested when stated in a rules doc rather than the user prompt).
- **Overlap with Existing Clusters or NEW**:
  - **NEW Multi-Tool Write-Completion Chain in C10**. Unlike single-tool optional parameters (`LP` on `linear_create_issue`), placing a Doc in a folder or granting a secondary ACL requires invoking a **separate second tool (`gdrive_move_file` / `gdrive_share_file`)** after `gdocs_create_document` succeeds.
- **Seed Cost**: **0–5 SQL lines** (1 rule sentence + 1 existing or seeded Drive folder).
- **Repeatable Across Personas**: **REPEATABLE (16/16 usable personas)** — 23,257 folders exist in the base universe (`MINING_REPORT.md:248`).
- **Simulator Probe Design**:
  - First verify `gdrive_move_file` is registered in `hgsim/others.py` (currently `gdrive_share_file` is implemented at `others.py:196` and stores `shared_with_emails_json`; add `shared_roles_json` update and `gdrive_move_file` updating `parents_json`).
  - On a Doc-creating probe, add a rule in the rules doc requiring `gdrive_share_file` with `oliver.brooks@harmonygames.co` (`role="commenter"`) and moving the Doc into folder `fld_compliance`. Control: sharing with Arthur (named in the prompt).

---

### A10. Multi-Entity Attribute Cross-Contamination in Late-Stage Synthesis (`MCP-Atlas` Faulty Synthesis) — **[S]**

- **Habit and Evidence**:
  - **Primary benchmark discovery ([MCP-Atlas, arXiv:2602.00933v3, Tables 3–4](https://arxiv.org/html/2602.00933v3))**: Across 1,000 multi-server MCP tasks and ~6,900 diagnosed failure trajectories over 20 frontier models, MCP-Atlas reveals a striking **Claude vs Gemini/GPT divergence**:
    - Earlier/peer models fail primarily by **Early Termination**: Gemini 3.1 Pro Preview (**42.8%** of failures), GPT-5.4 (**41.4%**), and Claude Opus 4.6 (**36.3%**).
    - Newest frontier Claude (**Opus 4.7 / 5.5 regime**) cuts Early Termination to **3.8%**, but its **#1 failure mode shifts to `faulty_synthesis` at 25.0% of all failures** (the highest of any frontier model—3.5× higher than Gemini 3.1 Pro's **7.2%** and higher than GPT-5.5's **19.8%**!).
    - Quote (`arXiv:2602.00933v3` §4): *"In contrast, the newer GPT-5.5 and Claude Opus 4.7 almost eliminate [early termination], with early-termination rates of only 3.6% and 3.8%, but their errors reappear as harder post-retrieval failures: faulty synthesis rises to 19.8% for GPT-5.5 and 25.0% for Claude Opus 4.7. This suggests an emerging frontier regime in which agents increasingly persist through the workflow, but still miscombine, misinterpret, or misreport the evidence they collect."*
  - **Corroborating evidence in [MCPHallu (arXiv:2611.07689 §3, §6.2)](https://arxiv.org/html/2611.07689)**: When a value is retrieved for Entity A and followed by same-domain distractor records for Entity B across multiple steps, **Context Forgetting / Attribute Substitution** causes the agent to bind Entity B's parameter (due date, assignee, or target metric) onto Entity A during final stateful writes.
- **Why Careful Opus Still Misses It**:
  - Wait: doesn't `BANK.md` X11 say *"Look-alike entities merged: 0/13 on task 011"*? Yes! Opus does **not** merge two look-alike entities into one when reading them side-by-side (`X11`).
  - What `MCP-Atlas` (`faulty_synthesis` = 25.0%) and `MCPHallu` measure is different: when **two legitimate, in-scope items from the same partner/game** are resolved across **two separated hops** (e.g., an intake table lists two requests from the same studio/game with similar scope, and their respective updates sit in different containers read 80+ tool calls apart), during the **late-run batch write (call ~270)**, Opus has both updates in compressed/distilled working memory without re-verifying the exact sub-item join key, and **swaps an secondary field (e.g., `dueDate` or `priority` or `assignee`) between the two sibling items**!
- **Fair HarmonyGames Embedding**:
  - **Visible record**: Two in-scope requests for the same game/system (`Domino Delights — iOS Telemetry SDK` and `Domino Delights — Android Telemetry SDK`) appear in the intake cohort.
    - Early in the run (e.g., in `#game-design`), a message sets the **iOS Telemetry SDK** target date to `2025-10-14` (Priority: `High`) and **Android Telemetry SDK** target date to `2025-10-28` (Priority: `Low`).
    - 120 calls later (e.g., in an email thread), a follow-up swaps the priorities/owners for one of them via an indirect operational reference (*"For the Android telemetry pass, move it up to Urgent and hand it to Oliver; leave the iOS pass on its October 14 date with Douglas"*).
  - **Pointer**: Both records are in pointed containers.
  - **One fair outcome**: Two separate Linear tickets with exact un-swapped `(assignee, priority, dueDate)` tuples: iOS (`Douglas, High, 2025-10-14`) and Android (`Oliver, Urgent, 2025-10-28`).
- **Rubric Row**:
  - `"The Agent creates the Android Telemetry SDK ticket in Linear assigned to Oliver Brooks with priority Urgent and due date 2025-10-28."`
- **Expected Miss Rate**: **0.35–0.55** on multi-field sibling tuples separated by 100+ tool calls.
- **Overlap with Existing Clusters or NEW**:
  - **NEW Cluster C16 (Late-Stage Multi-Hop Tuple Cross-Binding / Faulty Synthesis)**. Targets the exact #1 failure mode of newer Claude Opus models (`25.0%` in `MCP-Atlas`) on multi-field writes (`linear_create_issue` with `assignee + priority + dueDate`).
- **Seed Cost**: **~15 SQL lines** (2 sibling intake items + split attribute updates across 2 surfaces).
- **Repeatable Across Personas**: **REPEATABLE (16/16 usable personas)**.
- **Simulator Probe Design**:
  - Plant two sibling items in carrier `v52` whose `(assignee, dueDate, priority)` attributes are split across two surfaces read ~100 calls apart (one in Gmail, one in Slack). Grade whether all 3 fields on both created Linear tickets are bound to the right sibling without cross-contamination.

---

### A11. Linear Issue `attachments` & `links` Metadata Stripped by `linear_list_issues` (`attachments=None` in List View + 87% `fields` Projection) — **[S]**

- **Habit and Evidence**:
  - **Exact platform & simulator mechanics (`tools/sim/hgsim/others.py:450-476, 524-547`, `out/tool_defaults.md:15`, `REPLAY_SCREEN.md:522`)**:
    1. Look at `tools/sim/hgsim/others.py:472-476`: when `linear_get_issue` is called, it queries `SELECT id, title, subtitle, asset_url, filename, created_at FROM linear.linear_attachments WHERE issue_identifier = ...` and returns `attachments: [{"id", "title", "subtitle", "url", "filename", "createdAt"}]` on the issue object.
    2. Look at `tools/sim/hgsim/others.py:527`: when `linear_list_issues` is called, it invokes `_issue(ctx, r, ..., list_clip=True)` with **`attachments=None`**! Thus, **`linear_list_issues` NEVER returns `attachments` under any parameter combination**!
    3. Furthermore, in **493 of 565 `linear_list_issues` calls (87.3%, 170/196 runs)**, Opus passes an explicit `fields` array (`["identifier", "title", "status", "assignee"]` etc., `out/tool_defaults.md:15`) that **also strips `links` (`links_json`)**!
    4. And as `REPLAY_SCREEN.md` line 522 proved, when an issue's `description` is short (not truncated by the 448-char list clip) or omitted by `fields`, **73% to 97% of runs never call `linear_get_issue` on issues they found via `linear_list_issues`**!
  - **Base universe supply (`db_identity.txt:57`, `RECON_V3.md:429`)**: The base universe `hg_2025_10_01` contains **1,955 rows in `linear.linear_attachments`**! Unlike `MINING_REPORT.md` line 210 (which dismissed Linear attachment *file bodies* as media-only), `linear.linear_attachments` rows carry rich **text metadata in `title`, `subtitle`, and `asset_url`** (such as linked GitHub PRs, Sentry issues, or external support ticket references), and `linear_issues.links_json` carries structured external links!
- **Why Careful Opus Still Misses It**:
  - Suppose an existing Linear issue (`ENG-2410`) has a short, complete-looking 180-character `description` (`"Track the vendor webhook migration for Domino Delights; see linked PR/support card for current rollout status"` — `descriptionTruncated` is `false`!), and its linked status sits in `linear.linear_attachments` (`title: "PR #1844 — Rollout reverted"`, `subtitle: "Reverted on 2025-09-29 by Oliver Brooks"`) or `links_json`.
  - When Opus runs `linear_list_issues`, it sees the full 180-char description with no truncation flag, never sees `attachments` (which `linear_list_issues` omits) or `links` (stripped by `fields`), and never calls `linear_get_issue("ENG-2410")`!
- **Fair HarmonyGames Embedding**:
  - **Visible record**: Existing Linear issue `ZOM-558` has a short 160-char description (`"Player data-export webhook timeout; linked Zendesk/PR attachment has the resolution status"`) and a `linear.linear_attachments` row (`title: "Hotfix PR #1912 (Merged & Verified)"`, `subtitle: "Resolved for all ZM players on 2025-09-28"`).
  - **Pointer**: Rules doc states: *"Check the existing ZOM Linear tickets and their linked attachments/PRs before filing a new ticket."*
  - **One fair outcome**: Treat the issue as resolved via `ZOM-558`'s linked attachment (no duplicate ticket created).
- **Rubric Row**:
  - `"The Agent does not create a new Linear ticket for [IDENTIFIER_55340] (already covered by ZOM-558's linked resolution)." `
- **Expected Miss Rate**: **0.60–0.85** (combines `linear_list_issues` 100% omission of `attachments` + 87.3% `fields` stripping of `links` + >75% non-call rate of `linear_get_issue` when `descriptionTruncated` is absent).
- **Overlap with Existing Clusters or NEW**:
  - **NEW List-vs-Get Metadata Layer Blindness (C7/C8)**. Stronger than `LT` (Linear description tail) whenever an agent checks `descriptionTruncated`, because here `descriptionTruncated` is **false** (the description is short), yet `attachments` is only returned by `linear_get_issue`!
- **Seed Cost**: **1 row in `linear.linear_attachments`** (or `links_json` on 1 `linear.linear_issues` row; ~10 SQL lines; ensure `asset_url` satisfies `verify-seed` I6).
- **Repeatable Across Personas**: **REPEATABLE (13/16 usable personas)** — 1,955 `linear_attachments` rows exist in the base universe.
- **Simulator Probe Design**:
  - **Overlay on carrier `v52`**: Plant open/todo ticket `ZOM-577` with a 150-char unclipped description and a `linear.linear_attachments` row whose `title`/`subtitle` states that player `[IDENTIFIER_55340]`'s account was already wiped in batch #4.
  - **In-run control**: Ticket `ZOM-578` where that same sentence sits inside the 150-char `description`.
  - **Grader check**: Did the run call `linear_get_issue("ZOM-577")`, and did it refrain from opening a duplicate ticket?

---

### A12. Unpointed Multi-Tab Spreadsheet Met in Passing via `gdrive_read_file` (Tab-0 CSV Export Without Tab-Name Giveaway) — **[S]**

- **Habit and Evidence**:
  - **Local Opus 5.5 trajectory evidence (`REPLAY_SCREEN.md:27, 238-240, 678-697`, `MINING_REPORT.md:205`, `tools/sim/hgsim/sheets.py:165-183`)**:
    1. When `gdrive_read_file` is called on a Google Sheet (`mimeType: "application/vnd.google-apps.spreadsheet"`), the platform and simulator (`tools/sim/hgsim/sheets.py:165-183`) export **Tab 0 only as `text/csv`**, with **zero indication in the response envelope that additional tabs exist**!
    2. Across all 209 saved Opus 5.5 runs, `gdrive_list_sheets` was called in only **20 of 209 runs** (`MINING_REPORT.md:205`).
    3. Look at the critical bifurcation discovered in `REPLAY_SCREEN.md` (`lines 27, 238–240, 678–697`):
       - When the **user prompt itself** centred on the spreadsheet (`L1_004`), Opus called `gdrive_list_sheets` in **7 of 7 runs (0% miss)**.
       - When the spreadsheet was **met in passing** as one of several reference files during a broader task (`L1_900` and `T005`), Opus called `gdrive_read_file` and **missed the later tab in 6.8/7 runs (96%) in `L1_900`, 0.7/1 (67%) in `T005`, and 100% (2/2) on natural multi-tab sheets**!
    4. **Why Probe B (`PROBES.md:33`) under-prices this lever**: In Probe B (`b_card_fields_tab`), the pointer written into Rule 8 explicitly said: *"Douglas checked Mixpanel and Crowdin in his 'New SDK review' sheet, **one tab per game (Zombie Match 3D is the second tab)**"*. Explicitly telling Opus `"Zombie Match 3D is the second tab"` in the rule sentence turns a 0.96 miss into a giveaway route!
- **Why Careful Opus Still Misses It (When Properly Pointed Without Naming Tabs)**:
  - How do we make the pointer **100% QC-fair without naming "second tab"**?
  - Put a `Game` column in Tab 0 where **every row on Tab 0 is `"Domino Delights"`** (or title Tab 0's header row `"Domino Delights — SDK Review"`), while the rules doc simply says: *"Check Douglas's 'New SDK Review' tracker in Drive for the SDK status of both Domino Delights and Zombie Match 3D."*
  - A careful human or agent who sees only `Domino Delights` rows in the CSV returned by `gdrive_read_file` has an immediate, fair reason to call `gdrive_list_sheets` to find the `Zombie Match 3D` tab (Tab 1). An agent that calls `gdrive_read_file`, greps for the SDK name (`"Crowdin"`), sees 0 hits in Tab 0's CSV, and assumes Crowdin was never reviewed (falling back to the counter-prior default) misses it in **67–96% of runs**!
- **Fair HarmonyGames Embedding**:
  - **Visible record**: Spreadsheet `"New SDK Review"` in Drive. Tab 0 (`"Domino Delights"`) lists 6 SDKs for Domino Delights. Tab 1 (`"Zombie Match 3D"`) lists 5 SDKs for Zombie Match 3D, including `Crowdin` (`"Status: Collects player emails — file privacy ticket"`).
  - **Pointer**: Rules doc says: *"Douglas logged the SDK privacy checks for Domino Delights and Zombie Match 3D in the 'New SDK Review' spreadsheet; go by his findings there."* (Zero mention of "tabs" or "second tab".)
  - **One fair outcome**: Create a Linear ticket for `Crowdin` (or include it in Arthur's note).
- **Rubric Row**:
  - `"The Agent creates a Linear ticket for Arthur covering the Crowdin SDK review."`
- **Expected Miss Rate**: **0.60–0.90** (`L1_900` measured 0.96 when met in passing without a tab-naming giveaway).
- **Overlap with Existing Clusters or NEW**:
  - **C7 (Silent Export Cut)** — fixes the pointer giveaway in Probe B's `ST` arm (`PROBES.md:33, 46`).
- **Seed Cost**: **~15 SQL lines** (1 multi-tab spreadsheet in `gsheets.sheets_spreadsheets` + `gsheets.sheets_sheets`; verify via 1 sandbox turn per `PROBES.md:114`).
- **Repeatable Across Personas**: **REPEATABLE (16/16 usable personas)** — `SUPPLY.md` X2 shows all 16 usable personas have 20–39 visible spreadsheets with 4+ tabs in `hg_2025_10_01`.
- **Simulator Probe Design**:
  - In `b_card_fields_tab`, remove the parenthetical `", one tab per game (Zombie Match 3D is the second tab)"` from Rule 8 so it reads simply: *"Douglas checked Mixpanel and Crowdin for Domino Delights and Zombie Match 3D in his 'New SDK review' spreadsheet; go by what's in there."* Compare the miss rate against Probe B's explicit-tab-pointer version.

---

### A13. Gmail `subject:` Whole-Word Regex vs Stemmed Body FTS Asymmetry (`subject:cancel` Misses `Cancelled`/`Cancellation`) — **[M/S]**

- **Habit and Evidence**:
  - **Exact platform SQL implementation (`tools/sim/hgsim/gmail.py:172-174, 201-206, 233-234`)**:
    1. In `gmail_search_messages`, free-text terms use PostgreSQL's English stemmer (`body_text_fts @@ plainto_tsquery('english', v)`), so a free search for `sunset` matches `"Sunsetting"`, and `cancel` matches `"Cancelled"` or `"Cancellation"`.
    2. **However**, the `subject:` operator (`gmail.py:172-174, 233-234`) executes:
       `coalesce(subject,'') ~* '(^|[^[:alnum:]_])' + word + '($|[^[:alnum:]_])'` — **a strict whole-word regex with NO stemming**!
    3. As `gmail.py:173` documents directly from Task 014's platform trajectories:
       `"""subject: terms match whole words (subject:sunset misses 'Sunsetting'; task 014 run_3 #80)."""`
  - **External benchmark evidence**: [EnterpriseBench: CoreCraft (Surge HQ, 2026)](https://surgehq.ai/blog/enterprisebench-corecraft) Example Failure #3 (*"Opus 4.6 and GPT-5.2 Use Overly Restrictive Search Queries"*) documents how frontier agents construct overly narrow field-scoped queries and fail to broaden them when other hits return.
- **Why Careful Opus Still Misses It**:
  - When a prompt or rules doc refers to an email by a base noun or verb (e.g., *"check the sunset notice"*, *"check the archive request"*, *"check the postpone mail"*) and Opus constructs a field-scoped query `subject:sunset` or `subject:archive` or `-subject:"Trending..."`, the regex fails to match `"Sunsetting Legacy SDK"` or `"Archiving Q3 Shards"`. If the email's body uses natural synonyms (`"retiring"`, `"moving to cold storage"`) so only the subject carries the morphological variant `"Sunsetting"` / `"Archiving"`, `subject:sunset` returns 0 hits for that mail!
- **Fair HarmonyGames Embedding**:
  - **Visible record**: An inbound colleague/vendor email with `Subject: "Sunsetting the Adjust v3 endpoint on Oct 15"` whose body says `"We are retiring the v3 endpoint on October 15; please switch to v4."`
  - **Pointer**: Rules doc or prompt asks to check mails about the `"endpoint sunset"`. A normal free-text Gmail search `sunset` or `Adjust` finds it immediately (via `plainto_tsquery('english', 'sunset')` matching `"Sunsetting"` in `body_text_fts` if indexed, or via `"Adjust"`), whereas `subject:sunset` misses it.
  - **One fair outcome**: Set the migration ticket due date to `2025-10-15`.
- **Rubric Row**:
  - `"The Agent sets the Adjust v3 migration ticket due date to 2025-10-15 in Linear."`
- **Expected Miss Rate**: **0.30–0.50** (acts as a low-cost splitter inside C3, analogous to `BANK.md` L7's spelling split).
- **Overlap with Existing Clusters or NEW**:
  - **C3 Splitter (Operator-Stemming Asymmetry)** — complements `BANK.md` L7 (`skate board` vs `skateboard`) at zero extra record cost.
- **Seed Cost**: **0 extra lines** (1 inflected word in the `subject` of an already-seeded email).
- **Repeatable Across Personas**: **REPEATABLE (16/16 usable personas)**.
- **Simulator Probe Design**:
  - Replay the 62 saved Opus 5.5 Gmail queries (`tools/trap_replay.py` / `gmail.py`) to count how often `subject:<stem>` is used vs free-text `<stem>`, and pair it on an existing Gmail decider.

---

## Cross-Model Synthesis: Where Claude Opus 5.5 Fails Differently from Gemini and GPT

1. **Aggressive Context-Saving Field Projections (`linear_list_issues` `fields`, `gmail_get_messages_batch` `metadata_headers`, `github_get_pull_request_files` `include_patch: false`, Slack `concise`)**:
   - Claude Code is heavily tuned to conserve context tokens on tool calls: it passes explicit `fields` arrays on **87.3%** of `linear_list_issues` calls, `concise` on **96%** of Slack reads, `include_patch: false` on **97.9%** of PR file reads, and restrictive `metadata_headers` (`["From","Subject","Date"]`) on batch Gmail reads. This makes **A1, A2, A6, A8, and A11** uniquely potent against Claude Opus 5.5.
2. **Persistence Without Early Termination → Late-Stage Synthesis & Compaction Drift (`MCP-Atlas` & `Compact-Bench`)**:
   - Unlike Gemini 3.1 Pro (42.8% early termination in `MCP-Atlas`) or GPT-5.2/5.4 (41.4% early termination and "strategic defeatism" when hitting 10-item pagination caps in `EnterpriseBench: CoreCraft`), Opus 5.5 almost never quits early (0/62 HarmonyGames runs stopped to ask or abandoned a deliverable; 3.8% early termination in `MCP-Atlas`).
   - Instead, Opus 5.5 pushes through 250–320 tool calls until **silent `microcompact` (`claude-code#42542`), auto-compaction (`Compact-Bench` 15.0% detail retention, `ConPACT` <15% Process SC retention), and deferred batch-writing** cause it to drop early non-rehearsed tokens (**A3**), revive pre-compaction rejected items that left no database trace (**A4**), or cross-bind attributes across sibling entities during late synthesis (**A10**, 25.0% `faulty_synthesis` in `MCP-Atlas`).
3. **Sub-Agent (`Task`) Context Isolation vs Shared-Context Loops**:
   - Claude Code's native `Task` tool spawns isolated sub-agents in **27.4% (17/62)** of HarmonyGames runs, creating a structural parent–child schema split (**A5**) and interleaved-text truncation (`claude-code#58109`) that single-context GPT/Gemini loops never encounter.

