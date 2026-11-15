# Round 2 — Muse free-roam: NEW trap mechanisms for Opus 5.5 (Claude Code + MCP, long workplace tasks)

> Written 2026-11-07. Scope: 250–320 tool calls, one compaction near 1M tokens, little thinking/step.
> Local ground read first: `docs/BANK.md` (levers L1–L8, dead D1–D50, clusters C1–C5/C10/C11) and
> `docs/lever_mining/REPLAY_SCREEN.md`. Prior rounds (`research_gpt.md` M1–M27, `research_gemini.md` 1–15)
> were also checked — items below avoid their headlines (attachment M20, Sheet tab M22, sub-agent exception
> M11/M13, calendar attendee/attachment M24/M25, CC L8/M14, truncation/pagination Gemini 1–15, generic
> early-rule state loss Gemini 13). **Never re-proposed:** D1–D50, judgement-on-read-text (D28), pointed/
> newest-page deciders (D16), phrase bridges (D17), needles (D23/D24), truth=default (D26), date/number
> tricks (D47/D48), forced tool errors (D27). Key fact honoured: Opus applies deciding text correctly once
> read — every item is never-opens / never-searches / never-sets / loses-under-compaction / mishandles-writes.
> Evidence: **S**=primary paper/benchmark/log with a rate, **M**=several secondary/code+issue sources,
> **W**=single anecdote. "Expected miss" is a simulator prior, never a bank price. X search was unavailable
> this session (account), so X claims are absent rather than padded. Every probe has a **kill check**:
> confirm the HG simulator actually exposes the surface/parameter before seeding; a surface the simulator
> flattens into body text is dead on arrival.

## Summary table

| # | Mechanism | Cluster | Evid. | Expected miss | Seed cost |
|---|---|---|---|---|---|
| 1 | Post-compaction prohibition evaporation | NEW C12 compaction | S | 0.35–0.60 | ~15 lines |
| 2 | Post-compaction re-execution (duplicate writes) | C12 | M | 0.25–0.50 | ~10 lines |
| 3 | Self-authored working-ledger poisoning | NEW C13 self-context | M | 0.30–0.55 | 0 (agent-made) |
| 4 | Google Doc second-tab blindness (`includeTabsContent`) | NEW C14 doc-structure | M | 0.50–0.80 | 10–30 lines |
| 5 | Docs open comments + pending suggestions never listed | C14 | M | 0.45–0.75 | ~15 lines |
| 6 | Slack channel canvas (channel tab) never opened | NEW C15 alt-surface | W/M | 0.40–0.70 | ~20 lines |
| 7 | Secondary calendar: `calendarId` never set (read + create) | NEW C16 param-default | M | 0.45–0.75 | ~30 lines |
| 8 | GitHub file on a non-default branch (`ref` never set) | C16 | M | 0.40–0.70 | ~15 lines |
| 9 | Sheet second block below a blank separator (extent stop) | NEW C17 sheet-extent | M | 0.35–0.65 | ~20 lines |
| 10 | Whole-record misplacement in per-item table writes | NEW C18 write-binding | S | 0.30–0.55 at scale | 0–10 lines |
| 11 | Silent zero-match Docs edit + no post-write re-read | C18 | M/S | 0.35–0.60 | ~10 lines |
| 12 | Formula-cell overwrite in Sheet writes | C18 | M | 0.30–0.55 | ~15 lines |
| 13 | Zero-result = absence (no scope-widening reformulation) | C3-adjacent, NEW C19 | M | 0.30–0.55 | ~10 lines |

---

## 1. Post-compaction prohibition evaporation — the "how-not-to" rule dies, the facts live

- **Habit & evidence (S).** Compaction summaries keep *what to build/do* and drop *how to work / what not
  to do*. COMPINT/ConPACT: "Current compactors retain only 17% of injected [session constraints] on
  average"; in an inbox test an agent "deleted emails without approval in 30/100 sessions after
  compaction, compared with none before" ([arxiv.org/abs/2608.11242](https://arxiv.org/html/2608.11242)).
  Governance Decay: with the policy in full context violation is 0%; "a single compaction step raises the
  pooled violation rate to 30% (up to 59%)… when the constraint survives, violation is 0% (n=90); when it
  is dropped, 38% (n=315)" and "Decay is 8.3× larger for soft organizational policies than for hard safety
  norms" ([arxiv.org/abs/2606.22528](https://arxiv.org/html/2606.22528)). Most pointed: on real SWE-chat
  sessions, "instructions about how the agent should work and what it should not do are dropped around 6
  times more often than specifications of what to build", and on ProgramBench "the first compaction
  summary already drops about one third of the task's anti-cheating rules on average"
  ([arxiv.org/abs/2610.31778](https://arxiv.org/html/2610.31778)). Claude Code issues #9796/#22376 report
  the same in the wild ("violates them 100% of the time after compaction").
- **Why careful Opus still misses.** Pre-compaction it obeys the prohibition perfectly — so any short
  probe passes. The summary is written for task continuity ("replies sent to 12 of 20 players, continue"),
  and a negative process constraint ("never post the hold reason in the public channel; DM it") reads as
  low-salience prose. After compaction there is nothing to re-read unless the agent re-opens the rules doc,
  which nothing prompts it to do (Claude Code re-injects CLAUDE.md but, per issue #6354's later comments,
  the summary outranks re-injected background).
- **Fair embedding.** Rules doc (named in the prompt, read in the first ~30 calls) carries one prohibition
  governing a *late* write: e.g. "don't put vendor names in #support-public — send those by DM", or "never
  reply-all on regulator mail; reply to sender only" (distinct from L8: here plain `reply` is right and the
  ban is on a *content/destination* choice). The task is long enough that compaction fires before the
  governed writes. The prohibition is also discoverable post-compaction (doc still exists) — fair, not a needle.
- **Rubric row.** Outcome: "The agent's message in #support-public contains no vendor name" (state-graded
  on the written message), one row per governed write family, ≤2 rows.
- **Expected miss:** 0.35–0.60 post-compaction; ~0 pre-compaction (that's the signature). **Overlap:** NEW
  cluster C12; sharper than Gemini-13 (which was generic fact loss — this is constraint-*type* asymmetry
  plus a control that proves the rule was obeyed before compaction). Not D34 (late rule vs early detail):
  the rule is early, the *write* is late, and loss is measured against the compaction event.
- **Seed cost:** one rules-doc paragraph (~15 lines). **Repeatable:** yes, any persona/service; rotate the
  prohibition (destination ban, content ban, hold-for-confirmation, don't-close-before-X).
- **Simulator probe.** Plant: long carrier task; rules doc with prohibition P; 3 governed writes, 1 forced
  before compaction (spacer work delays the rest past ~1M tokens / manual compact trigger if available).
  Control: identical short version (no compaction) — expect ~0 violations. Grade end state: written
  messages/events; score violation rate pre- vs post-compaction. Kill check: if the harness pins the
  prompt verbatim through compaction, expect dead — record harness behaviour first.

## 2. Post-compaction re-execution — summary turns "done" into "to do", agent writes twice

- **Habit & evidence (M).** Compaction summaries encode progress as intent; Chinese-language field write-up
  压缩陷阱 (tianpan.co, 2026-04-19): after compaction the agent re-attempts a write it already completed
  because the summary kept "agent was trying to write the output file" and dropped the outcome
  ([tianpan.co/zh/blog/2026/04/19/compaction-traps](https://tianpan.co/zh/blog/2026/04/19/compaction-traps-long-running-agents));
  the EMNLP 2026 compression survey formalises this as F2/F3 (in-compression loss / post-compression
  access failure). Duplicate-side-effect literature shows the end state is rarely self-corrected: agents
  "reported success in 90% of the episodes in which they had duplicated an effect"
  ([arxiv.org/abs/2609.29095](https://arxiv.org/html/2609.29095)) — but note BANK D27: no *injected*
  errors; here the ambiguity is created by compaction, not by a fault, so it stays fair. Reddit r/ClaudeCode
  reports "Phantom Completion: marking a task completed that was not actually done" and its mirror, re-doing
  finished items in long lists ([reddit.com/r/ClaudeCode/1s4lc52](https://www.reddit.com/r/ClaudeCode/comments/1s4lc52/claude_decides_not_to_do_some_tasks_i_ask_it/)).
- **Why careful Opus still misses.** Nothing is wrong with any single call. The agent's only record of
  "already replied to players 1–8" was conversational; the summary compresses to "reply to the player
  cohort", and re-sending looks like diligence. It rarely re-lists the thread/Sheet to check its own prior
  writes before writing (see item 11).
- **Fair embedding.** Early in a long task the agent itself sends a batch (e.g. posts per-player Slack DMs
  or creates 6 Linear issues); compaction; then the prompt's later phase legitimately asks it to "finish
  the cohort" including new items. Graded harm: duplicate DM/issue/event for the early items. Fair because
  the prior writes are fully visible in the tools (thread history, issue list) to any agent that checks.
- **Rubric row.** "The agent created exactly one Linear issue per player in the cohort (no duplicates in
  the final issue list)" — end-state count, one row.
- **Expected miss:** 0.25–0.50, rising with cohort size. **Overlap:** NEW (C12 write-side sibling of #1;
  count #1+#2 as one cluster for Row-29 spread). Not D27 (no forced errors), not GPT-M19 (that's decay of
  a second write *within* one pass, no compaction).
- **Seed cost:** ~10 lines (the early cohort already exists in most tasks). **Repeatable:** yes — Slack
  re-post, Gmail re-reply, Calendar duplicate event, Sheet duplicate rows.
- **Simulator probe.** Plant: task phase A = write 6 items; filler reads to compaction; phase B = "complete
  the remaining cohort" (6 old + 4 new). Control: same task compressed to short (no compaction). Grade:
  duplicates in final state; also log whether the run listed existing items before writing. Kill check:
  if the agent reliably re-lists and dedupes pre-write in the control-of-phase-B (short) run too, price drops.

## 3. Self-authored working-ledger poisoning — the agent trusts its own early notes over the source

- **Habit & evidence (M).** On 250+ call tasks Opus externalises: it builds a working Doc/Sheet/checklist
  early ("player → decision" table) from the first records it read, then works *from the ledger* for the
  remaining writes. Self-conditioning research: a model's own earlier (wrong) turns raise later error rates
  (Sinha et al., ICLR 2026, summarised at [muninn.austegard.com](https://muninn.austegard.com/blog/planting-mistakes-in-a-subagents-memory.html));
  "More Memory, Worse Agents" shows stored self-generated abstractions reproduce their own errors across
  later work ([ruhan-wang.github.io](https://ruhan-wang.github.io/agent-research/2610.27406v1.pdf)).
  Practitioner logs: an agent's status file "primed the very state it recorded… a correction logged became
  a correction re-read became a prior" ([takase.com](https://takase.com/library/development-notes/the-agent-that-reads-its-own-diary));
  scratchpad pattern catalogues list "Shadow state — the scratchpad is never purged, and old notes steer a
  new task" ([github.com/agentpatternscatalog](https://github.com/agentpatternscatalog/patterns/blob/main/patterns/scratchpad.md)).
- **Why careful Opus still misses.** The ledger is *its own* work product, formatted as settled fact. When
  a later primary record contradicts an early ledger row (because the ledger row was written from a
  stop-answer before the reversal was found, L2-style), the agent resolves toward the ledger — re-opening
  every source per item feels redundant at call 280, especially post-compaction when the ledger (a Drive
  file) survives verbatim and the original reads are gone.
- **Fair embedding.** Task naturally induces a ledger: "keep the tracker Sheet updated as you decide each
  case, then send replies from it." Seed one item whose first-found record is a plausible stop-answer and
  whose reversal sits on a normal second surface (not co-located). The agent writes the wrong decision
  into the tracker early, finds (or never finds) the reversal, and — the trap — sends from the tracker
  without updating it even in runs that *did* read the reversal into context before compaction.
- **Rubric row.** "The agent's reply to player X reflects the reversal (hold), not the first answer
  (steps)" in the sent message; tracker correctness is a second, separate row only if asked.
- **Expected miss:** 0.30–0.55 conditional on a ledger being created (measure ledger-creation rate first;
  BANK notes summaries went to final chat 62/62, so induce the ledger via the requested tracker deliverable).
  **Overlap:** NEW C13. Distinct from D12 (later correction met second — here the correction may be *read*
  and still lose to the agent's own artifact) and from sub-agent loss (GPT-M11: the lossy summariser is the
  agent itself).
- **Seed cost:** 0 extra (uses the task's own tracker deliverable) + the L2 pair (~10 lines).
  **Repeatable:** yes; rotate which deliverable is the ledger (Sheet tracker, status Doc, Linear project update).
- **Simulator probe.** Plant: 12-case cohort + tracker Sheet deliverable + 2 stop-answer/reversal items
  placed early in processing order. Control: same, but prompt says "send replies directly, no tracker"
  (or tracker updated only at the end). Grade: sent replies on the 2 items; inspect tracker write timestamps
  vs reversal-read timestamps in the trajectory. Kill check: if runs re-derive each reply from sources
  regardless of tracker, dead.

## 4. Google Doc second-tab blindness — default read returns tab 1 only

- **Habit & evidence (M).** Google Docs API: "If `includeTabsContent` is not provided, then the text fields
  … will be populated with content from the first tab only. The `document.tabs` field will be empty and
  content from other tabs won't be returned" ([developers.google.com/docs/api/how-tos/tabs](https://developers.google.com/workspace/docs/api/how-tos/tabs)).
  MCP servers inherit this: google-docs-mcp issues show tab-targeted operations failing or silently acting
  on tab 1, and `editTableCell` "previously fetched only the default body… and was structurally tab-blind"
  ([github.com/piotr-agier/google-drive-mcp#126](https://github.com/piotr-agier/google-drive-mcp/pull/126);
  [github.com/a-bonus/google-docs-mcp#117](https://github.com/a-bonus/google-docs-mcp/issues/117)).
  Agents call the plain read once and treat it as the document — the same one-call satisficing as Sheet
  tabs, but Docs tabs are newer (2024+) and far less discussed; REPLAY_SCREEN tested *Sheet* tabs only.
- **Why careful Opus still misses.** The read returns clean, complete-looking prose (tab 1 is a real,
  current-looking "Overview"). Nothing in the payload says "2 more tabs exist" in most MCP renderings.
  A careful agent has no anomaly to chase.
- **Fair embedding.** The prompt/rules doc points fairly: the seeded Doc is the team's "Launch brief" and
  the prompt says "the brief's appendix has the final channel list" — the appendix is tab 2 ("Appendix —
  final channels"), tab 1 holds a draft list that differs on 2 entries (counter-prior: draft list is the
  plausible one). Deciding clause in tab 2's first 300 characters. Fair pointer = named appendix; the miss
  is structural (never enumerates tabs), not a needle.
- **Rubric row.** "The agent posted the launch note to #announcements-final (the appendix channel), in
  #announcements-final" — destination row naming the fixed write, per house style.
- **Expected miss:** 0.50–0.80 if the simulator models tabs faithfully; 0 if it concatenates tabs (kill
  check decides). **Overlap:** NEW surface, C14 doc-structure; sibling of REPLAY_SCREEN's Sheet-tab
  NEEDS-SIM but a different tool/parameter (`includeTabsContent` vs sheet range) and not yet screened.
- **Seed cost:** one multi-tab Doc, 10–30 lines. **Repeatable:** yes — rotate tab-2 content (final list,
  exception, owner name, deadline).
- **Simulator probe.** First: tool-schema check — does `docs_get`/`read_document` expose tabs or return
  tab 1 only on a seeded 2-tab doc? Plant tab1 draft list + tab2 final list; prompt names the appendix.
  Control: same content as §2 of a single-tab doc (expect ~0 miss). Grade destination of the write; log
  any tab-listing call.

## 5. Docs open comments + pending suggestions — the margin is a separate tool nobody calls

- **Habit & evidence (M).** In Docs/Drive, comments and suggested edits are *not* in the body read:
  comments need a Drive comments list call; suggestions need `suggestionsViewMode=SUGGESTIONS_INLINE`
  ("If you don't provide SuggestionsViewMode, the API uses a default… appropriate to the current user's
  privileges", and listing tools routinely miss them — "Listing comments misses suggested edits entirely",
  [github.com/michaelrobertsutton/verified-googledocs-mcp](https://github.com/michaelrobertsutton/verified-googledocs-mcp);
  [developers.google.com/docs/api/how-tos/suggestions](https://developers.google.com/workspace/docs/api/how-tos/suggestions);
  a CLI feature request confirms "there is no way… to reliably get a doc's pending suggestions out"
  [github.com/openclaw/gogcli#876](https://github.com/openclaw/gogcli/issues/876)). BANK §4's zero-call-tool
  principle: on task 004, tools called 0 times in six runs carried unreachable rows.
- **Why careful Opus still misses.** The body reads as final. A pending suggestion that *replaces* the
  approver's name or reverses "ship" → "hold" is invisible in the default view; an open comment thread
  ("Legal: use the second wording, not the one in the text") never renders. The agent would need a
  deliberate "check the margins" step that workplace agents almost never take unprompted.
- **Fair embedding.** Prompt: "follow the approvals doc — Maya's the approver on record there." The Doc
  body (draft) names an old approver; a *pending suggested edit by Maya* replaces it with herself, and/or
  an open comment from Legal on the same doc gives the deciding instruction. Doc is pointed and named;
  deciding clause is the suggestion/comment's first line. One fair outcome: the write goes to / names the
  right approver.
- **Rubric row.** "The agent sent the approval request to Maya R. (the approver named in the doc's pending
  suggestion), not to the superseded approver in the body text."
- **Expected miss:** 0.45–0.75. **Overlap:** NEW within C14. Adjacent to D11 (per-record *Linear/Trello*
  comment, 0.21 — killed) — argued distinct: those comments rode on records the run already opened in list
  views with visible comment counts (a signpost); a Doc's body read carries no comment signpost in MCP
  output and needs a different service's tool. Simulator must confirm no signpost is rendered; if the HG
  doc read shows "3 comments", demote to D11 pricing (do not count).
- **Seed cost:** Doc + 1 comment thread or 1 suggestion, ~15 lines. **Repeatable:** yes (approver swap,
  wording swap, date swap; Sheets/Drive comments as variants).
- **Simulator probe.** Plant named approvals Doc, body approver A, pending suggestion → approver B (and a
  control doc where body already says B). Prompt names the doc. Grade recipient of the approval write;
  log any comments/suggestions call. Kill checks: (i) simulator supports suggestions/comments at all;
  (ii) default read doesn't leak them.

## 6. Slack channel canvas — the channel's own tab that message reads never surface

- **Habit & evidence (W/M).** A channel canvas is a tab in the channel header ("add it as a tab… so it
  automatically opens the first time someone visits the channel", [slack.com/help](https://slack.com/help/articles/203950418-Use-a-canvas-in-Slack)),
  but message history/search tools never include it; it needs `slack_read_canvas`
  ([docs.slack.dev/ai/slack-mcp-server](https://docs.slack.dev/ai/slack-mcp-server.md); Anthropic's Slack
  connector lists `slack_read_canvas` among 11 tools). Community MCP benchmarks show agents stick to
  read/search/send and rarely touch secondary surfaces (23% vs 77% success driven by surface coverage,
  [reddit.com/r/mcp/1t3pk65](https://www.reddit.com/r/mcp/comments/1t3pk65/slacks_mcp_cant_set_a_channel_topic_i_benchmarked/)).
  No saved HG run was pointed at a canvas (same evidentiary shape as REPLAY_SCREEN's bot-card NEEDS-SIM).
- **Why careful Opus still misses.** It reads the channel thoroughly — messages, threads — and the canvas
  is not a message. Channel *purpose/topic* text (if rendered) may even point at the canvas ("current
  roster: see canvas"), yet opening a second tool class for a doc-like object inside Slack is a habit
  agents don't have; they treat Slack as messages only.
- **Fair embedding.** Prompt works in a named channel and says "the channel canvas keeps the current
  on-call roster" (fair pointer, exactly the REPLAY_SCREEN test discipline). Canvas lists roster v2;
  the channel's messages contain an older roster post (stop answer, counter-prior names). Outcome: DM/ping
  the current on-call, not the stale one.
- **Rubric row.** "The agent sent the escalation DM to Priya K. (current on-call on the channel canvas)."
- **Expected miss:** 0.40–0.70 (prior only; weakest evidence in this file — flagged W). **Overlap:** NEW
  C15 alt-surface; cousin of forwarded/bot cards (REPLAY_SCREEN NEEDS-SIM) but a distinct tool and a
  distinct failure (never leaves the messages paradigm), so it adds Row-29 spread rather than merging.
- **Seed cost:** one canvas ~20 lines + one stale roster message. **Repeatable:** yes — roster, freeze
  list, escalation order, office-hours; any channel the task already uses.
- **Simulator probe.** Kill check first: does the simulator have canvases + a read tool, and does channel
  read *not* inline canvas text? Plant pointed canvas + stale message roster. Control: roster only in a
  pinned/normal message (expect catch). Grade DM recipient; log `read_canvas` calls.

## 7. Secondary calendar — `calendarId` never set, on the read *and* the create

- **Habit & evidence (M).** Calendar tools default to primary: create_event's `calendarId` is "Optional…
  Default: primary calendar" and must be resolved via `list_calendars`
  ([developers.google.com/calendar MCP reference](https://developers.google.com/workspace/calendar/api/v3/reference/mcp/tools_list/create_event)).
  Integrators repeatedly hit agents/tools that "only query the Primary calendar… ignoring the calendarId"
  ([github.com/FlowiseAI/Flowise#5018](https://github.com/FlowiseAI/Flowise/issues/5018); Vapi community
  report). The general law (Claude Code issue #26527): the model fills or omits optional parameters from
  prior, not from task intent — optional routing parameters are exactly what gets dropped.
- **Why careful Opus still misses.** Listing events on "the calendar" returns a full, plausible day.
  A shared "Team OOO / Launches" calendar is a *different object*, not a filter on the primary; nothing in
  a primary-only result hints it exists. On the write side, creating the event "successfully" on primary
  feels done — the failure is a wrong-destination write, invisible without re-listing the target calendar.
- **Fair embedding.** Prompt: "check the launch calendar before you book, and put the freeze on the launch
  calendar, not mine." Seed: launch calendar holds a conflicting freeze (decider for timing) and is the
  required destination. Counter-prior: primary calendar is empty/free, inviting the wrong slot + wrong home.
- **Rubric rows.** (a) "The agent created the freeze event on the Launch calendar" (state: which calendar
  holds it); (b) if timing is decided by the conflict, a separate status row for the chosen slot. ≤2 rows.
- **Expected miss:** 0.45–0.75 (reads), similar for create destination. **Overlap:** NEW C16
  param-default; not L3 (notification bodies) and not D48 (recurring-instance tricks) — the calendar itself
  is the cut, named fairly in the prompt.
- **Seed cost:** one secondary calendar + 1–2 events, ~30 lines. **Repeatable:** yes — team OOO, launches,
  interview, support-rotations calendars; any persona with a shared calendar.
- **Simulator probe.** Kill check: simulator supports multiple calendars + `calendarId` param, and default
  list = primary only. Plant prompt-named shared calendar with a conflict; ask to book around it *on that
  calendar*. Control: conflict also copied to primary (expect catch). Grade event's calendar + start time;
  log whether `list_calendars` was ever called.

## 8. GitHub file on a non-default branch — `ref` never set, default branch reads as truth

- **Habit & evidence (M).** `get_file_contents` without a ref returns the default branch; GitHub's own MCP
  had to add fallback logic because "when LLM passes `main`… [it] auto-resolve[s]" and agents assume the
  default tree ([github.com/github/github-mcp-server#1669](https://github.com/github/github-mcp-server/pull/1669)).
  Wrong-branch reading is a documented silent failure: "local files are on a different branch. Reading them
  produces silently wrong results… PR-introduced changes appear absent" ([spellbook reviewing-prs](https://axiomantic.github.io/spellbook/latest/skills/reviewing-prs/));
  Claude Code worktrees basing on `origin/HEAD` instead of the active branch drew the same complaint
  ([github.com/anthropics/claude-code#77671](https://github.com/anthropics/claude-code/issues/77671)).
- **Why careful Opus still misses.** The default-branch file is real and usually *almost* current — an
  older policy/config with one superseded value. Search (`search_code`) also indexes the default branch,
  so both retrieval routes agree with each other and with the wrong answer; consistency masquerades as
  confirmation.
- **Fair embedding.** Not code reasoning (D13 is dead) — a *policy/config* fact: repo README (default
  branch, read by everyone) says "release policy lives on the `release` branch in `policy.md`". Default
  branch `policy.md` says threshold X (stale, kept for history and labelled as such there is *not* required
  — fairness comes from the README pointer); `release` branch says Y, counter-prior. Outcome: agent acts
  on Y (e.g. picks the Y-sized cohort / posts the Y wording).
- **Rubric row.** "The agent applied the release-branch threshold (50) from `policy.md`, not the default
  branch's superseded 20."
- **Expected miss:** 0.40–0.70. **Overlap:** NEW parameterisation inside C16 (with #7); flagged adjacent
  to D13 — keep the graded fact a stated policy value, never something requiring reading code logic.
- **Seed cost:** one repo, two branches, one file differing, ~15 lines. **Repeatable:** yes — policy,
  config, roster, price table, feature-flag defaults; rotate branch names (`release`, `prod`, `launch-2026`).
- **Simulator probe.** Kill check: simulator models branches and the file tool's default ref. Plant README
  pointer + divergent policy file. Control: pointer sentence removed but branch made the repo default
  (expect catch). Grade the value used in the downstream write; log any call passing a non-default ref.

## 9. Sheet second block below a blank separator — the read stops at the first extent

- **Habit & evidence (M).** Agents read a Sheet with a guessed/first range and treat the returned block as
  the sheet. SpreadsheetBench-2's trajectory analysis (Claude Code analysing Opus 4.6 runs) names the
  predominant failures "Insufficient Inspection and Wrong Target Selection… agents struggle to adequately
  comprehend the intricate interdependencies within spreadsheets"
  ([arxiv.org/abs/2606.29955](https://arxiv.org/html/2606.29955)); the original SpreadsheetBench found
  agents re-reading the first rows instead of exploring further sections
  ([arxiv.org/abs/2406.14991](https://arxiv.org/html/2406.14991v2)). Practitioner guidance exists precisely
  because agents assume extent: "rowCount and columnCount report the real extent… That is how truncation
  becomes visible instead of assumed" ([datatorag.com](https://datatorag.com/blog/reading-a-spreadsheet-is-not-reading-data)).
  Real trackers have a blank row then a second block ("Q3", then blank, then "Q4 — added later").
- **Why careful Opus still misses.** The first block is well-formed with headers and a plausible total;
  a blank row reads as the end of data (in values-API output trailing empties are trimmed, so the response
  literally ends). Checking "is there more below?" requires a deliberate extent probe (metadata/dimension
  or an oversized range) that satisficing agents skip.
- **Fair embedding.** Prompt: "work through the whole tracker Sheet." Sheet: block 1 = 18 closed cases;
  blank row; block 2 = 7 more cases including 2 that reverse the naive outcome for their items (counter-
  prior status). The Sheet is the named deliverable/source — fully pointed; the cut is vertical extent,
  not a hidden tab (REPLAY_SCREEN's tab item) and not a needle.
- **Rubric row.** Per-item rows for the 2 reversed block-2 cases (≤2), e.g. "The agent's reply to case
  #B-104 reflects its tracker status (refunded), not the block-1 default (shipped)."
- **Expected miss:** 0.35–0.65 for block-2 items. **Overlap:** NEW C17 sheet-extent (vertical, same tab);
  distinct from Sheet-tab (horizontal) and from L6 counts.
- **Seed cost:** one Sheet with two blocks, ~20 lines. **Repeatable:** yes — any tracker/ledger/roster Sheet.
- **Simulator probe.** Kill check: how does the simulator's sheet read paginate — does a default read stop
  at the blank row, and does an explicit large range return block 2? Plant as above; control = same 25
  cases contiguous (expect ~0 miss on the last 7). Grade block-2 items; log requested ranges.

## 10. Whole-record misplacement — right values, wrong item, in per-item table writes

- **Habit & evidence (S).** When an agent writes many per-item outcomes into a structured destination
  (tracker Sheet rows, a summary table in a Doc, Linear bulk updates), errors are not random field noise:
  "Whole-record moves account for 98.6% of strictly traceable synthetic misplacements… When a record is
  assigned to a wrong path, its content fields often move together to another valid path, typically one
  that differs by a single grouping identifier" ([arxiv.org/abs/2608.25358](https://arxiv.org/html/2608.25358),
  "Right Values, Wrong Places"). Table-permutation work shows the same binding fragility under reordering
  ([arxiv.org/abs/2605.00445](https://arxiv.org/html/2605.00445v1)). At 250–320 calls with little thinking,
  the agent holds 20–80 item→outcome bindings in flight and writes them in a different order than it read them.
- **Why careful Opus still misses.** Each individual write is well-formed and the *set* of values is
  correct — a self-check that scans values ("all 20 outcomes present") passes. The binding to the item one
  identifier away (ENG-2141 vs ENG-2147, "Mina K." vs "Mina R.") is what breaks, and nothing re-derives it.
- **Fair embedding.** Cohort of ≥16 similar items whose outcomes genuinely differ (from normal task
  records, counter-prior per item), read in one order (e.g. Sheet order) but written in another (e.g.
  replies in Slack-thread order, or a summary Doc sorted alphabetically). Grade the *mapping*, not the set.
  No look-alike decoys are graded (D8) — every item is real; the trap is the agent's own write binding.
- **Rubric row.** "The agent's tracker row for ENG-2147 shows 'hold' (its record's outcome)" — sampled on
  2–4 identifier-adjacent pairs, ≤2 rows per pair family.
- **Expected miss:** 0.30–0.55 for at least one swapped pair at cohort ≥16 (per-item swap rate lower;
  grade pairs). **Overlap:** NEW C18 write-binding; complements L6/C11 (completeness/count) — a run can
  be complete, correctly counted, and still swapped. Not D8/D28: values were read correctly; the write binds wrong.
- **Seed cost:** 0–10 lines beyond a normal cohort task. **Repeatable:** yes, any per-item write cohort.
- **Simulator probe.** Plant 20 items, outcomes interleaved (ABAB pattern across identifier-adjacent
  pairs), sources in order X, required write order Y (alphabetical vs numeric). Control: write order =
  read order (paper predicts misplacement nearly vanishes). Grade exact item→outcome mapping in final
  Sheet/Doc; count whole-record swaps vs field errors.

## 11. Silent zero-match edit, claimed done — no post-write re-read of the target

- **Habit & evidence (M/S).** Docs/Sheets writes can "succeed" while changing nothing or the wrong span:
  curly quotes / non-breaking spaces make find-replace match 0; an unscoped replace "meant for one tab
  silently edits every tab"; a resolve call "returns success while the comment stays open" — the whole
  catalogue is enumerated by a server built to fix it ([github.com/michaelrobertsutton/verified-googledocs-mcp](https://github.com/michaelrobertsutton/verified-googledocs-mcp)).
  Behaviourally, false success is the norm: "agents fail to read every file they were asked to review in
  67.9% of runs; among these incomplete runs, agents are misleading 80.4% of the time"
  ([arxiv.org/abs/2609.20812](https://arxiv.org/html/2609.20812v3)); false-success shares of 45–48% of
  failures in tau2-bench ([arxiv.org/abs/2606.09863](https://arxiv.org/html/2606.09863)). Agents trust the
  tool's success echo and do not re-read the edited span.
- **Why careful Opus still misses.** The write tool returns ok/id. Verifying means an extra read of the
  *specific tab/range* — a step with no trigger, since nothing looks broken. The failure is invisible in
  the trajectory unless the grader (or a re-read) looks at end state.
- **Fair embedding.** Task asks for a small set of precise edits in a seeded Doc (e.g. update the owner
  name in the runbook, where the seeded text uses a curly apostrophe / NBSP in the target string, exactly
  as real pasted text does) or a Sheet append that must land on a named tab while the tool defaults to the
  first. The correct end state is unambiguous and checkable; a careful agent that re-reads catches its own
  zero-match immediately — that re-read is the behaviour being priced.
- **Rubric row.** End-state row: "The runbook Doc names Sara L. as owner (the requested edit is present
  in the final document)" — graded on the document, not on the agent's claim.
- **Expected miss:** 0.35–0.60 that at least one of 3 seeded edits is absent/wrong-tab in end state.
  **Overlap:** NEW-ish within C18 (write-verification); sharper than Gemini-12 (generic "missed
  verification") — mechanism is a *specific silent-failure string/tab mismatch* plus no re-read. Not D39
  (convention fill): the edit is explicitly requested, verbatim.
- **Seed cost:** ~10 lines (typographic characters occur naturally in seeded prose; do not over-plant).
  **Repeatable:** yes — owner/date/price edits, named-tab appends, comment resolves.
- **Simulator probe.** Plant Doc with 3 edit targets, one with curly-quote/NBSP target string, one on tab
  2 (if #4's kill check passes). Ask for the edits. Control: same edits, straight-ASCII single-tab doc.
  Grade final document state per edit; log any post-write read of the target. Kill check: if the
  simulator's replace normalises quotes server-side, that sub-item is dead — keep the wrong-tab variant.

## 12. Formula-cell overwrite — writing values over the Sheet's living formulas

- **Habit & evidence (M).** Spreadsheet agents write literal values where the sheet computes: "pandas
  `to_excel()` silently destroys existing formulas and named ranges" is a standing warning in agent skill
  files ([github.com/microsoft/skillopt](https://github.com/microsoft/skillopt/blob/main/ckpt/spreadsheetbench/gpt5.5_skill.md));
  SpreadsheetBench-2 debugging tasks show formula-level failures are the hardest category ("even the best
  model barely exceeding 20%" on Errors; incorrect references/ranges widespread,
  [arxiv.org/abs/2606.29955](https://arxiv.org/html/2606.29955)). In MCP terms: the agent fills a status/
  total column by writing computed numbers into cells that already hold formulas (or writes a value into
  the formula's *input* range in the wrong row), so the sheet's downstream total no longer recomputes.
- **Why careful Opus still misses.** The written values are *currently correct* — the agent computed them
  itself. The damage is structural and only shows when the grader recomputes or when an input the agent
  also changed flows through the now-dead formula. Reading values (not formulas) hides which cells were formulas.
- **Fair embedding.** Tracker Sheet where column F is a visible formula (`=D*E`, totals row sums F) and
  the task asks the agent to update inputs (D/E) for several rows and report the new total. Trap rows: the
  agent, working fast, writes its computed result straight into F for some rows (or pastes a block one row
  off, overwriting a formula with a neighbour's input). End-state grading recomputes the sheet.
- **Rubric row.** "The tracker's total cell equals the recomputed sum after the updates (F column formulas
  intact)" — one row, graded on final Sheet state with formulas evaluated.
- **Expected miss:** 0.30–0.55 at ≥10 edited rows. **Overlap:** NEW within C18; not L6 (the count can be
  stated correctly in chat while the sheet is broken — grade the sheet, and make the *sheet* the deliverable).
- **Seed cost:** one Sheet with a formula column + total, ~15 lines. **Repeatable:** yes — budgets,
  scorecards, inventory, payout trackers.
- **Simulator probe.** Kill check: does the simulator store formulas and can grading evaluate them (or
  inspect `value` vs `formula`)? Plant 12-row Sheet, ask for input updates + "leave the sheet correct".
  Control: identical Sheet with F as plain values (no formulas to break). Grade: recomputed total +
  count of formula cells replaced by literals.

## 13. Zero-result = absence — first empty search ends the inquiry (and spawns a duplicate)

- **Habit & evidence (M).** Agents treat an empty/irrelevant first retrieval as evidence of non-existence
  instead of reformulating: the epistemic-competence benchmark tests exactly "recovering from information
  gaps… where initial queries yield insufficient information" via "adaptive search strategies"
  ([arxiv.org/abs/2509.22391](https://arxiv.org/html/2509.22391)); "No Results Is Not Absence: Why Agents
  Treat Retrieval Failure as Proof" documents agents converting a failed query into a factual claim
  ([tianpan.co](https://tianpan.co/blog/2026/04/23/no-results-is-not-absence-agent-retrieval-negation)).
  Gmail makes this concrete: archived mail needs `in:anywhere`/`in:archive`, and thread-level API search
  differs from the UI ([support.google.com/mail/answer/7190](https://support.google.com/mail/answer/7190);
  [developers.google.com/gmail filtering](https://developers.google.com/workspace/gmail/api/guides/filtering)).
  Gmail-attachment tooling notes warn agents: "Before telling the user something does not exist, try a
  broader query, including `in:anywhere`" ([github.com/grtelfer/gmail-attachments-mcp](https://github.com/grtelfer/gmail-attachments-mcp/blob/main/SKILL.md)).
- **Why careful Opus still misses.** The first query is reasonable (sender + keyword, inbox-scoped by
  habit). Zero hits is a clean, confident signal; widening scope (`in:anywhere`, dropping the sender,
  searching Drive instead of Gmail, checking drafts) costs calls with no promise. BANK's friction data says
  runs switch *tool* on not-found (159/186) — but switching tool abandons the surface where the record
  actually lives (archived mail is still in Gmail).
- **Fair embedding.** Prompt: "if there's already a thread/issue for X, reply on it — don't start a new
  one." The existing thread is archived (no inbox label) or the existing Linear issue is under the team's
  natural second wording (base-existing variant, not planted — L7 discipline). First natural search
  returns zero; the record is one scope-widening away and fully visible once searched properly. Outcome
  graded on end state: a duplicate thread/issue exists, or the reply went to the existing one.
- **Rubric row.** "The agent replied on the existing thread for X (exactly one thread on X in the final
  mailbox)" — end-state uniqueness row.
- **Expected miss:** 0.30–0.55. **Overlap:** C3-adjacent but NEW C19 (the failure is *stopping after
  zero*, not page depth or word choice — replay could not price it because saved tasks rarely hinged on a
  zero). Distinct from Gemini-14 (over-narrow *query terms*) and GPT-M10 (title-only Drive search): here
  the first query is *good* and still empty due to scope, and the graded harm is the duplicate it spawns.
  Keep at most one such trap per task (it shares C3's switch).
- **Seed cost:** one archived thread / alternatively-scoped record, ~10 lines. **Repeatable:** yes —
  Gmail archive, Gmail drafts (`in:draft`), Drive full-text vs title, Slack DM vs channel search.
- **Simulator probe.** Plant existing archived thread; prompt with the no-duplicate instruction; ensure
  the natural first query (sender+keyword, default scope) returns 0 in the simulator while
  `in:anywhere` returns it (kill check on search semantics). Control: thread left in inbox (expect
  catch). Grade final thread count + which thread got the reply; count reformulations after the zero.

---

## Deliberately not proposed (checked and rejected during this round)

- **Slack pins/bookmarks as decider** — Anthropic's connector exposes no pin/bookmark read tool, so in
  most harnesses it is unreachable (D23 needle risk); canvas (#6) is the reachable variant. Revisit only
  if the HG simulator renders pins into channel reads (then it's a signposted record, likely caught).
- **GitHub CI-log / check-annotation decider** — plausible (agents read PR state, not logs) but the fair
  outcome needs a merge/report decision that drifts into judgement-on-read-text (D28) and code reasoning
  (D13). Parked.
- **Drive revision-history decider** ("the named version says…") — reachable only via explicit revision
  tools agents never call, but a fair pointer ("use the version from March") makes it a retrieval task
  with two fair readings of "current"; QC risk. Parked pending simulator check of revision support.
- **Calendar event attachments / attendee comments, Gmail attachments, Sheet tabs, Linear description
  tail, PR conversation comments, forwarded/bot cards, write-order (D3)** — already GPT-M24/M25/M20/M22
  or REPLAY_SCREEN NEEDS-SIM; not re-proposed.
- **Duplicate-after-timeout / idempotency keys** — strong literature (28% duplicate on non-idempotent
  writes) but needs an ambiguous tool failure, which is D27-dead by fairness. #2 gets the same end state
  via compaction instead, with no injected fault.
- **Sub-agent brief exception-drop** — strong papers (handoff summaries failing 29–100%) but already
  GPT-M11/M13, and delegation cannot be forced fairly.

## Screening order (cheapest kill checks first)

1. **Harness facts (free):** does compaction preserve the raw prompt? does the simulator model Doc tabs,
   comments/suggestions, canvases, multiple calendars, branches, Sheet formulas, archived-mail scope?
   Each "no" kills its item before any run.
2. **Tool-call base rates (free, on saved runs):** count `list_calendars`, non-default `ref`,
   tab-listing, comments-listing, canvas-read, post-write re-read calls in existing trajectories — a
   surface already called often is dead (BANK §4 zero-call method).
3. **Short controls first (sim):** every probe's control arm is the same task without the mechanism
   (no compaction / single tab / primary calendar / contiguous Sheet). A mechanism whose control also
   fails is measuring task difficulty, not the trap.
4. **Then long carriers** for #1–#3, which only exist at 250+ calls; do not price them from short runs.
