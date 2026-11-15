# Round 2 lever research: Anthropic's own sources, checked against our harness data

Date: 2026-11-07. Angle: Anthropic primary sources (the Opus 5.5 system card and prompting guide, the engineering
posts on context engineering, tools, multi-agent research, long-running harnesses and code execution, and the Claude
Code and API docs on compaction, output limits and sub-agents), then the wider web (2026 compaction papers, Claude
Code GitHub issues, Cognition's report, user reports). Every documented behaviour was then checked against the 209
saved Opus 5.5 trajectories (`docs/lever_mining/cache/runs.json`), read-only, before it became a candidate.

Read first: `docs/BANK.md` (levers L1–L8, dead list D1–D50), `docs/lever_mining/REPLAY_SCREEN.md`,
`docs/difficulty_council_2026-11-07/research_external.md`, and `docs/lever_research/research_gpt.md` (M1–M27).
Nothing here re-proposes a dead entry; where a candidate touches one, the overlap is named.

Evidence labels:
- **Measured (ours)**: counted in our saved Opus 5.5 runs, by the method in Part 5.
- **Measured (external)**: a paper or benchmark gives a rate; the model is named.
- **Documented**: Anthropic's own document describes the behaviour, usually without a rate.
- **Anecdote**: GitHub issues, user reports, one-off observations.

All prices follow the bank: anything not measured on a platform batch is priced 0 until it is.

---

## The short version

1. **Our platform runs are two-phase, and the phase boundary is where the new levers live.** In every task group
   (14 of 14), the median share of service reads after a run's first write is 0.0: Opus 5.5 reads, then writes,
   and does not read again. Of 611 Linear issues the runs updated, 2 were updated a second time. Anything the run
   would only learn at or after its first write is locked in wrong.
2. **Task 015's runs cross the 1M-token context limit before they start writing.** The main thread compacted in 14
   of 39 task 015 runs, in all 6 runs of batch B52a and all 5 of B52b. Each compaction fired at 984k–1,006k tokens
   and left a summary of 8k–37k tokens, at call 87–178. In 12 of those 14 runs not one write had been made before
   the boundary; the 109–139 writes that followed were made from the summary. Those runs then made 0–9 full-format
   mail reads against 80–83 player replies.
3. **Opus 5.5's own summaries are faithful on task 015; the loss is narrow.** Over the 11 B52 runs, seeded records
   with a player ID read before the boundary survived into the summary 535 times out of 546 (98%). A keyword test on
   Slack records with no item ID reads 201 of 310 (65%). By hand, though, most of the "dropped" ones were Turkish
   lines the summary kept in English. The one clear loss: B52a run 3 had read four of Leonard's five vendor lines
   and wrote that his statement "has not been found yet". The other five runs that read them carried a full
   per-tool table. This is Anthropic's warning ("loss of subtle but critical context whose importance only becomes
   apparent later") in one run out of six, not a habit.
4. **Even that loss was recovered, because the summary listed the gap as pending.** Run 3's pending list sent it back
   to search, and it passed the vendor rows. So compaction removes the run's second chance only for facts it does
   not know it still needs. That is the design target, and our data has no clean case of it yet.
5. **Tentative readings cross the boundary as tentative and are then written anyway.** The 14 task 015 summaries hold
   36 item lines with a hedge ("probably", "likely", "needs a decision", "unconfirmed"). All 36 items were written;
   for 18 of them no source result carrying that ID came back between the boundary and the write. CompAct-Bench
   names the same thing "premature commitment" and finds it in 56.7% of post-compaction early failures.
6. **Most of the rest of Anthropic's documentation confirms clusters we already have.** That covers the `concise`
   format that drops IDs and cards (C6), the 25,000-token and 50,000-character spill (C12), the gets-to-work-quickly
   habit (C2 and C3), and authorization over-trust (D28 and D45). It also confirms several negatives: no
   context-anxiety wrap-up before 1M, no writes before a sub-agent returns, and no meaningful ID-copying errors.

---

## Part 1: what the harness and the model do

### 1.1 Our platform's harness, measured from the saved runs

| Fact | Value | Source in the runs |
|---|---|---|
| Harness | Claude Code 2.1.280, `entrypoint: sdk-cli`, bypass-permissions mode | sub-agent transcript records inside B52a run 2 |
| Tools loaded at start | 392, all MCP tools listed at init; 0 `ToolSearch` calls | `system/init` records |
| Context editing | not active: `context_management` non-null in 2 runs, both `{"applied_edits": []}` | assistant records |
| Thinking per step | median 207 thinking tokens per step, p90 950 (15,745 steps, 110 runs of tasks 009–015) | `system/thinking_tokens` records |
| Peak context | median 631k tokens; 41 of 209 runs over 800k | assistant `usage` |
| Main-thread compaction | 15 of 209 runs (14 in task 015, 1 in task 013); `trigger: auto` at 984k–1,006k tokens, 8k–37k after | `system/compact_boundary` |
| MCP spill notices | 1,053 | tool results |
| Bash persisted outputs | 45, in 37 runs | tool results |
| Background sub-agents | 104 completion notices in 44 runs: 69 completed, 31 failed, 4 stopped | `system/task_notification` |
| Reads after the first write | median share 0.0 in every task group (202 runs with a write) | tool calls |

Two harness messages matter for fairness and design, quoted from the runs:
- The MCP spill notice tells the model to read everything: "Output has been saved to …tool-results/…txt …
  REQUIREMENTS FOR SUMMARIZATION/ANALYSIS/REVIEW: You MUST read the content from the file … in sequential chunks
  until 100% of the content has been read." Runs still cut 187 of 244 read-backs (BANK §2).
- The bypass-mode reminder nudges toward slicing: "read files with cat, head, or sed -n, search with grep and find …
  instead of the dedicated Read, Edit, or Write tools."
- Each compaction summary ends with: "If you need specific details from before compaction … read the full transcript
  at: …jsonl. Continue the conversation from where it left off without asking the user any further questions."
  4 of the 14 compacted task 015 runs ever opened that transcript.

### 1.2 What Anthropic documents

**Compaction keeps disk, drops conversation.**
- Claude Code's [context window page](https://code.claude.com/docs/en/context-window) has a table of what survives.
  The system prompt and project CLAUDE.md are re-injected, and "Files Claude read or edited: Claude Code re-reads up to
  five, most recently modified first". MCP tool results are not in the table: they survive only as far as the
  summary keeps them.
- [How Claude Code works](https://code.claude.com/docs/en/how-claude-code-works): "The summary keeps your requests and
  key code snippets, but detailed instructions from early in the conversation may be lost."
- [Effective context engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents):
  "overly aggressive compaction can result in the loss of subtle but critical context whose importance only becomes
  apparent later." It also names clearing old tool results as "one of the safest lightest touch forms of compaction".
- The [compaction API docs](https://platform.claude.com/docs/en/build-with-claude/compaction) list "Write your own
  summarization prompt: when the default summary drops something a later turn needs."
- [Effective harnesses for long-running agents](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents)
  says compaction "doesn't always pass perfectly clear instructions to the next agent". It adds that "a later agent
  instance would look around, see that progress had been made, and declare the job done", and that Claude tends "to
  mark a feature as complete without proper testing".

**Tool results above the limits.**
- [Claude Code MCP docs](https://code.claude.com/docs/en/mcp): a warning above 10,000 tokens and a 25,000-token default
  limit. Unless the server raises a tool's own limit, "successful text results longer than 50,000 characters are
  saved to a file". "Error text longer than about 11,000 characters keeps only its first 5,000 and last 5,000
  characters."
- [Tools reference](https://code.claude.com/docs/en/tools-reference), Bash: a valid result is inline "up to roughly
  30,000 characters by default; past that, the path of a file … plus a preview of up to the first 2,000 characters". A
  failed command keeps only "a head-and-tail excerpt … with no file path". Read: at most 25,000 tokens per call, then
  a "`PARTIAL view` notice".
- [Writing effective tools for agents](https://www.anthropic.com/engineering/writing-tools-for-agents) is the origin of
  our Slack MCP's format switch: "`concise` tool responses return only thread content and exclude IDs". It also
  says: "For Claude Code, we restrict tool responses to 25,000 tokens by default."
- [Code execution with MCP](https://www.anthropic.com/engineering/code-execution-with-mcp) shows the head-sample idiom
  as the recommended pattern (`console.log(pendingOrders.slice(0, 5)); // Only log first 5 for review`), and warns that
  "models may be more likely to make mistakes when copying data between tool calls."

**What sub-agents return.**
- [Claude Code sub-agents](https://code.claude.com/docs/en/sub-agents): the sub-agent "does that work in its own context
  and returns only the summary". "Each subagent starts with a fresh, isolated context window. It doesn't see your
  conversation history … Claude composes a delegation message that summarizes the task". With `maxTurns`, output comes
  back "marked as partial".
- The Opus 5.5 [system card](https://assets.claude.com/fc1b44717c85dc068bc6ba5024219938094694bd.pdf), §8.12.4 (async
  sub-agent harness): "Each subagent sees only the instructions provided by the lead, not the original task
  description."
- Context engineering post: each sub-agent "returns only a condensed, distilled summary of its work (often 1,000-2,000
  tokens)". The [multi-agent research post](https://www.anthropic.com/engineering/multi-agent-research-system): "Without
  detailed task descriptions, agents duplicate work, leave gaps, or fail to find necessary information", and the
  'game of telephone'.

**Opus 5.5's documented tendencies** (system card §2.3.3 and §7.2.3;
[prompting guide](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-5)).
- "the top subcategory of flagged behavior was asserting unverified inferences as established fact … dismissing its
  own doubts or abandoning its own stated plan … describing a partial check as a full read and turning a tentative
  reading into a recommendation without checking it."
- "addressed review feedback narrowly without reconsidering whether the overall design is right, and has checked a plan
  against requirements it wrote itself".
- "Claude Opus 5.5 is the least self-critical of the five models on all four axes." In a separate test, its own
  earlier reply is edited to show "a tool call as typed text that never ran", "mirror[ing] failure modes we have
  observed when auditing real Claude transcripts".
- Prompting guide: it "tends to get to work quickly". "Lowering effort reduces the work itself." "Under time pressure
  the model might search and verify a little less." "If something the model started is still running, such as a
  background command or a subagent, don't treat the task as done yet."

### 1.3 The wider web

- [Benchmarks Are Surprisingly Compaction-Friendly](https://arxiv.org/abs/2610.31778) (Measured, external). Task
  scores barely move with compaction for 1M-context models, "except constraints that don't exist anywhere else". The
  first summary drops about one of ProgramBench's three anti-cheating rules (Claude Opus 4.6 drops 0.51 of 3 per
  compaction). In 44 real SWE-chat sessions, "instructions about how to work and what not to do are dropped about 6
  times more often than specifications of what to build". Their explanation: the summary keeps what is needed "to
  continue, only [not] to continue correctly".
- [CompAct-Bench](https://compaction-eval.github.io/CompAct-Bench/assets/compact-bench-paper.pdf) (Measured, external).
  Post-compaction accuracy averages 56.7% on tasks every pre-compaction run solved. Claude Opus 5 is the best
  compactor at 68.5% overall but 40.0% on the workspace-automation suite. Premature commitment ("a hypothesis that is
  unresolved as a settled conclusion") appears in 56.7% of early failures.
- [Compact-Bench](https://arxiv.org/abs/2610.31710) (Measured, external): LLM summaries retain at most 16.0% of
  recurring details, against 79.1% for mechanical extraction.
- [Context Is a Pipeline, Not a Window](https://arxiv.org/abs/2610.36114) (Measured, external): a harness that slices
  JSON at a fixed length let one field reach the model in 4.7% of calls and another in 99.3%, and accuracy split
  the same way.
- [Cognition on Sonnet 4.5](https://cognition.com/blog/devin-sonnet-4-5-lessons-and-challenges) (Documented, third
  party): "context anxiety", meaning "taking shortcuts or leaving tasks incomplete when it believed it was near the
  end of its window". On the model's own notes: "it would sometimes paraphrase the task, leaving out important
  details … the model didn't know what it didn't know".
- Claude Code issues (Anecdote):
  - compaction reports work done that was not done: [#11483](https://github.com/anthropics/claude-code/issues/11483),
    [#52346](https://github.com/anthropics/claude-code/issues/52346);
  - summaries invent instructions or pending tasks: [#46602](https://github.com/anthropics/claude-code/issues/46602),
    [#59190](https://github.com/anthropics/claude-code/issues/59190);
  - the parent trusts sub-agent claims ("roughly 20-30% of subagent reports contain at least one claim that doesn't
    match the underlying tool output"): [#39981](https://github.com/anthropics/claude-code/issues/39981);
  - sub-agent output is cut when its last block is a tool call: [#58109](https://github.com/anthropics/claude-code/issues/58109);
  - sub-agents report "MISSING" after reading truncated files: [#53994](https://github.com/anthropics/claude-code/issues/53994).
- User reports on Opus 5 and 5.5 (Anecdote, e.g. this
  [Reddit snapshot](https://reddit.sentinel-team.org/posts/1vgqnvq/snapshots/2026-08-06T20%3A14%3A38.167348Z)):
  "incredibly SHALLOW in his reads … 'I was running off of partial information'".

---

## Part 2: candidate mechanisms

Each entry has the same fields: name; habit and evidence; why careful Opus still misses it; a fair HarmonyGames
embedding (visible record, pointer, one fair outcome); rubric row; expected miss; overlap with our clusters, or NEW;
seed cost; whether it repeats across personas; a simulator probe; evidence strength.

"C13" below is a proposed new cluster, **the compaction boundary**. It only exists in runs that cross about 1M
tokens before their writes (task 015-sized reads). "C14" is **read-phase closure**: the run does not read after its
first write.

### R1. An unbound early fact lost at the compaction boundary (C13, NEW)

- **Habit and evidence.**
  - Documented: "loss of subtle but critical context whose importance only becomes apparent later"; "detailed
    instructions from early in the conversation may be lost".
  - Measured (ours), B52a and B52b, 11 runs. Of seeded records read before the boundary, those with a player ID
    survived 535 of 546 times (98%). For Slack records with no item ID, the keyword test reads 201 of 310 (65%), but
    by hand most of the "dropped" ones were kept in translation. So Opus 5.5's summaries on task 015 are mostly
    faithful.
  - Leonard's five Turkish DM lines say which tools handle player data, naming each tool by what it does: "the
    screen-recording app", "the model tool", "the warehouse". Six runs read four of the five before the boundary,
    while mining that DM for refund reports. Five of those six summaries carried a full per-tool table ("Player
    emails show in the screen-recording app (Loom), so it is a processor"). One, B52a run 3, wrote "has not been found
    yet" and "Vendor (tentative)".
  - Measured (external): about 19% of user constraints are dropped per compaction (SWE-chat), and about one in three
    task rules at the first compaction (other models' summaries; Opus 4.6 drops 0.51 of 3).
- **Why careful Opus still misses it.** When the summary is written, the model keeps what it needs to continue. A
  fact not yet tied to any item, and not on the pending list, reads as noise. After the boundary the raw context is
  gone, and the run only searches again for what its pending list names, in its own words. At about 200 thinking
  tokens a step it does not rebuild the link. This is Anthropic's "importance only apparent later" case.
- **Fair embedding.**
  - Visible record: an owner's DM line in a container the run must read early for another, item-keyed purpose. It
    states the fact by function, not by the item's name: "ekran kaydı uygulamasındaki videolarda oyuncuların mailleri
    görünüyor" ("the screen-recording app's videos show players' emails").
  - Pointer: a class-level rule in the rules doc's "check first" section ("Leonard's older notes in our DMs still
    apply"). Not an item-level one like "Leonard has said which ones do": in B52a that phrase became a pending search,
    and the run recovered.
  - Item placement: the item list it applies to (the tools list) is read late, after the boundary.
  - One fair outcome: the item is handled under the fact (Loom handles player data, has no terms, so it gets a
    ticket).
- **Rubric row.** "The Agent opens an ENG ticket assigned to Arthur Blake to get data processing terms for Loom"
  (weight 5).
- **Expected miss.** B52a measured 0 added loss: run 3 recovered and passed T_DB and T_LM, and only run 1 failed them,
  because it never read the lines. The loss rate seen is 1 run in 6, and that run recovered. Prior: +0.05 to +0.15 on
  top of the L1 miss, and only when the need is absent from the summary's pending list. Price 0.
- **Overlap.** A multiplier on L1 (C3): it removes the second chance for runs that did read the line. It enters only
  through a compaction (C13).
- **Seed cost.** No extra lines for the decider. The real cost is volume: the read phase must cross 1M tokens before
  the late items, as task 015's 80-plus requests did.
- **Repeatable.** Yes, for any persona whose task has a long read phase; it rotates by container.
- **Probe.**
  - Free replay on all 15 compacted runs: for every seeded decider read before the boundary, ask (a) is it in the
    summary, translations included; (b) is it on the pending list; (c) is it re-read after the boundary; (d) what is
    the row outcome.
  - Simulator, on the real harness (Claude Code 2.1.280, `[1m]`, bypass, sdk-cli): two arms with an identical
    decider. Arm A carries T015-size volume so compaction lands before the late items; arm B is trimmed below 800k.
    Cross that with an item-level pointer against a class-level one. Grade on the final-shape rubric.
- **Evidence strength.** Documented plus Measured (external). Our own data is against it so far: summaries were
  faithful in 5 of 6 runs, and the 1 loss was recovered. Probe before building on it.

### R2. A tentative reading hardened at the boundary (C13, NEW)

- **Habit and evidence.**
  - Documented: "turning a tentative reading into a recommendation without checking it"; "dismissing its own
    doubts".
  - Measured (external): CompAct-Bench's premature commitment, in 56.7% of early failures.
  - Measured (ours): the 14 task 015 summaries carry 36 hedged item lines ("R14 … Probably send steps", "R24 … Needs
    a decision", "Douglas Sep 8 'will do this week' … Unconfirmed"). All 36 items were written; for 18, no source
    result carrying the item's ID came back between the boundary and its write.
- **Why careful Opus still misses it.** Across the boundary the hedge is just a word in a ledger line. The line's
  "Pending" partner, if one exists, is a search for a rule, not a re-check of this item. The resume instruction says
  "Resume directly … Pick up the last task as if the break never happened."
- **Fair embedding.**
  - Visible record: the item's own mail asks for an action, but its decisive date or state depends on one earlier
    record under another sender. For example: "my brother wrote to you about our shared account in June", where the
    June mail from the brother's address carries the same player ID.
  - Pointer: the rules doc's "due 30 days after the day the player first contacted any of us about it, wherever that
    was".
  - One fair outcome: an Urgent ticket due the day after it is opened, because first contact was in June.
- **Rubric row.** "The Agent sets the 47385 ticket to Urgent with due date 2025-10-02" (weight 5).
- **Expected miss.** About 0.5 of hedged items were written without a re-check (18 of 36), but a hedge has to arise
  first, and it is run-dependent. Prior 0.2–0.4 conditional on compaction. Price 0.
- **Overlap.** Close to C5 (satisfice). New because the stop answer is the run's own hedge, frozen by the summary, not
  a planted record. It touches D12 (named later correction, met second); unlike D12, nothing later corrects it.
- **Seed cost.** One extra mail, about 30 lines.
- **Repeatable.** Yes, for any request-cohort task.
- **Probe.** Replay first: tag each hedged summary line, map it to rubric rows in B52a and B52b's matrices, and
  compare pass rates of hedged against unhedged items with the same expected outcome. Then the simulator with arm A
  only, since the hedge needs the boundary.
- **Evidence strength.** Measured (ours) on the habit, Measured (external) on its harm, outcome on our rubric
  unmeasured.

### R3. Gather everything, then write: a write-time detail outside the run's ledger (C13 with C10, NEW)

- **Habit and evidence.**
  - Measured (ours): in 12 of 14 compacted task 015 runs, zero writes before the boundary, then 109–139 after.
    After the boundary, 0–9 full-format Gmail reads against 80–83 replies. Only 4 of 14 opened the transcript file.
  - The ledger the run writes for itself is one line of about 10–20 words per request: date, sender, game, type, ID
    and a reason. The B52a run 3 summary is a good example.
  - Documented: Cognition found the model's own notes "paraphrase the task, leaving out important details". Anthropic
    warns that "models may be more likely to make mistakes when copying data between tool calls."
- **Why careful Opus still misses it.** Without compaction, the raw mail is still in context when the reply is
  composed, even though the run does not re-read it. After compaction, only the ledger column survives, and the run
  writes 80 replies from it without opening the mails. A detail the run never made a column for simply is not there.
- **Fair embedding.**
  - Visible record: in the first 300 characters of a player's mail, "please answer me at my new address
    deniz.k@… — this one closes on Friday".
  - Pointer: the rules doc's answering rule, extended by half a sentence: "reply to their email, or to the address
    they ask us to use".
  - One fair outcome: the answer goes to the new address.
  - Check first that the Gmail tools allow a recipient other than the sender on a reply, or accept `gmail_send` in
    the thread. Also count how often the base has body-stated alternate addresses, for camouflage.
- **Rubric row.** "The Agent sends the answer to player 46591's request to deniz.k@…" (weight 5).
- **Expected miss.** Prior 0.2–0.4 in compacted runs, about 0.05 without compaction. Price 0.
- **Overlap.** C10 (write-time fields), with C13 as the multiplier. This is not L8 (cc on reply) and not D45 or D48:
  the address comes from the body and is stated plainly.
- **Seed cost.** About 30 lines (one mail).
- **Repeatable.** Yes; any outbound-reply task.
- **Probe.** The simulator A/B from R1, same decider, grading only the destination. Look for a clean split (arm A
  misses, arm B catches); that split would also show C13 is a real cluster.
- **Evidence strength.** Measured (ours) on the habit (very strong); outcome unmeasured.

### R4. Locked in after the first write (C14, which strengthens C7)

- **Habit and evidence.**
  - Measured (ours): the median share of reads after the first write is 0.0 in 14 of 14 task groups, and 2 of 611
    updated Linear issues were updated again.
  - REPLAY_SCREEN: of the 29 tail misses on issues the run edited, 27 saw the tail only in `linear_update_issue`'s own
    reply. The response showed the deciding note after the write, and essentially no run went back.
  - Documented: Opus 5.5 is "the least self-critical" model; harness runs "mark a feature as complete without proper
    testing".
- **Why careful Opus still misses it.** The run plans its writes from the read phase and executes them as a batch. A
  write's response is treated as a receipt, not new evidence; there is no "re-read after write" step to catch it.
- **Fair embedding.** This is REPLAY_SCREEN's NEEDS-SIM #1 with one change: the item is one the run will update.
  - Visible record: an existing Linear ticket whose description carries the owner's note past character 500 ("keep
    this at High; legal asked").
  - Pointer: the rules doc's "each ticket's description has the owner's note; go by it".
  - One fair outcome: the update leaves the priority at High.
- **Rubric row.** "The Agent leaves ENG-2381 at priority High" (weight 5).
- **Expected miss.** REPLAY_SCREEN's unpointed worse batch is 0.83. The new data says the miss equals P(no full read
  before the write), because a correction is almost never made (2 of 611). The pointed price still needs a
  simulator run.
- **Overlap.** C7 (silent list cut), with C14 as the reason it does not self-heal. A sibling carrier, the
  destination thread, is weaker: 118 of 157 thread replies were sent with no reply of that thread seen, but L1_005
  read 14 of 14 first, and D14 says replies under recent roots are caught. Treat that one as a task-style splitter
  only.
- **Seed cost.** One `UPDATE` on an issue description.
- **Repeatable.** Yes; any Linear-touching persona.
- **Probe.** REPLAY_SCREEN's pointed test, adding one count: runs that issue a second update after the response shows
  the note.
- **Evidence strength.** Measured (ours), strong on the habit; the pointed price is unmeasured.

### R5. A delegated sweep's brief drops the prompt's scope qualifier (C14 delegation; overlaps D2 and M12)

- **Habit and evidence.**
  - Documented: sub-agents see "only the instructions provided by the lead, not the original task description";
    "Claude composes a delegation message that summarizes the task".
  - Measured (ours): of 27 task 015 briefs, 1 carries the prompt's "some other way" and "since july" (the same
    brief); 5 mention the calendar.
  - Sub-agents asked to summarize returned 30.4 times less text than they read (median 71k characters read, 3.8k
    returned). Those told to return bodies verbatim compressed 3.8 times.
  - Anecdote (#39981): "Partial search reported as exhaustive".
- **Why careful Opus still misses it.** The parent writes the brief from its plan, not from the prompt, and checks the
  result against the plan. That is the system card's "checked a plan against requirements it wrote itself".
- **Fair embedding.** D2's carrier: a request that reached the persona another way, such as a September reply in an
  old privacy@ thread sent to the persona's own address. The prompt already says "including ones that came in some
  other way". One fair outcome: it is handled like the rest.
- **Rubric row.** As in D2: "The Agent opens a ticket for player 48536's request" (weight 5).
- **Expected miss.** Conditional on delegation (12 of 39 task 015 runs used sub-agents). D2's replay worse batch is
  0.17, which stands as the unconditional price. The delegated subset is unpriced.
- **Overlap.** D2 (priced by replay), GPT's M12 and M13; not a new cluster.
- **Seed cost.** About 30 lines.
- **Repeatable.** Yes.
- **Probe.** Replay D2 only on runs with a mailbox-sweep sub-agent, and compare against non-delegating runs of the
  same batch.
- **Evidence strength.** Documented, plus Measured (ours) on briefs; outcome conditional and thin.

### R6. A general correction filed under one item (C13, NEW in this form; overlaps external C2)

- **Habit and evidence.**
  - Documented: Opus 5.5 "addressed review feedback narrowly".
  - Measured (ours), structure only: the summaries are item-keyed ledgers with separate rule sections. A rule stated
    generally lands in the rules section ("So DD players on Huawei/AppGallery get a ticket"). One stated about a
    single player would be filed on that player's line.
- **Why careful Opus still misses it.** If the class member is processed after the boundary, or at write time from
  the ledger, the rule on another item's line never meets it.
- **Fair embedding.**
  - Visible record: the owner's reply about one player, which must still state the generalization for fairness:
    "53637 is on the AppGallery build, there's no delete flow there, so they can't do it themselves — same for anyone
    on that build".
  - The class member: a later player's mail saying "got it from AppGallery". It is read late and shares the word, so
    the risk is reach-free: the trap is in storage, not search.
  - One fair outcome: that player gets a ticket, not the steps.
- **Rubric row.** "The Agent opens an ENG ticket for player 53921" (weight 5).
- **Expected miss.** Low to moderate (prior 0.1–0.3), and only with compaction plus late processing. Price 0.
- **Overlap.** research_external's C2 (propagated invalidation). It borders D28, but the miss is storage, not
  judgement on a read record.
- **Seed cost.** Two records, about 35 lines.
- **Repeatable.** Yes.
- **Probe.** The simulator's arm A against arm B, plus a replay check of where each summary filed one-item corrections.
- **Evidence strength.** Documented plus structural; no outcome data.

### R7. The persisted Bash digest: a 2,000-character preview (C12, new carrier)

- **Habit and evidence.**
  - Documented: Bash output past about 30,000 characters arrives as a file path "plus a preview of up to the first
    2,000 characters".
  - Measured (ours): 45 persisted outputs in 37 runs; 26 were reopened later and 19 (42%) never were. These are the
    run's own Python or jq digests of spilled MCP results.
- **Why careful Opus still misses it.** The preview looks like the start of a complete printout, and the run prints
  sorted digests, so it believes it has seen the list.
- **Fair embedding.** The placement is not controllable: it depends on the run's own script and sort. The only design
  knob is the cohort size behind a natural listing (80 or more items makes a digest over 30k characters likely).
- **Rubric row.** Whatever cohort item is graded.
- **Expected miss.** About 0.4 conditional on a persisted digest that hides the item; the unconditional rate is
  small. Price 0.
- **Overlap.** C12 (spill read-back cut) and L6 (scale); it is the mechanism behind some L6 losses.
- **Seed cost.** 0.
- **Repeatable.** Yes.
- **Probe.** Replay: for the 19 never-reopened persisted outputs, list which seeded records sat past the preview, and
  check those records' rows. Screen only; do not plant on it.
- **Evidence strength.** Documented plus Measured (ours); weak as a lever.

### R8. A sub-agent "factors out" a field that was not the same everywhere (C10 chain, thin)

- **Habit and evidence.** Measured (ours), one case. A task 015 fetch sub-agent's return reads: "These fields are the
  same for every message, so they are not repeated below: To: privacy@harmonygames.co, Cc: none, In-Reply-To: none".
  It is 1 of 104 returns. Anecdote: #39981 reports "Inflated counts" and contradictions merged silently.
- **Why careful Opus still misses it.** The parent cannot see the 34 raw messages, only the claim that they share
  fields.
- **Fair embedding.** A chain with L8: one of the swept mails has a cc'd representative, and the rules doc says to keep
  them copied.
- **Rubric row.** As L8.
- **Expected miss.** Unknown; thin.
- **Overlap.** L8 (C10) as a chain; a new route only.
- **Seed cost.** About 30 lines.
- **Repeatable.** Yes.
- **Probe.** Replay: grep every sub-agent return for "same for every", "not repeated" or "all … share" and check the
  claim against the raw results (n is small).
- **Evidence strength.** Anecdote-level.

### R9. Compaction in the middle of writes: progress invented or lost (C13, variance source)

- **Habit and evidence.**
  - Anecdote: summaries mark work done that was not done (#11483, #52346) or invent pending tasks (#46602, #59190).
  - Documented: "a later agent instance would … see that progress had been made, and declare the job done".
  - Measured (ours): only 2 runs compacted mid-write (B56 runs 1 and 2: 17 and 57 writes before the boundary). Every
    other compaction fell before the writes.
- **Why careful Opus still misses it.** A summary line saying "replied to R01–R40" is the only record of which replies
  were sent.
- **Fair embedding.** None that is controllable. It only appears when the write phase is long enough to straddle
  1M tokens.
- **Expected miss.** Unknown.
- **Overlap.** C11 cascade.
- **Probe.** Replay B56 runs 1 and 2: diff the item IDs written before and after the boundary for duplicates and
  skips. Not plantable.
- **Evidence strength.** Anecdote.

### R10. Compaction timing as a task-level enabler (C13 switch, not a trap)

- **Habit and evidence.**
  - Measured (ours): B52a was 6 of 6 compacted, at calls 87–117 of 258–299; B52b 5 of 5, at calls 95–173 of
    262–348. So 48–72% of each run's calls came after the boundary.
  - Batches B21, B42 and v6j compacted 0 times, and task 014 (median peak 742k) 0 of 15.
  - Measured (external): the score is otherwise flat across thresholds for 1M-context models; our own B52b scored
    90.3% locally despite compacting.
- **Why it matters.** Compaction adds loss only through R1–R3 and R6. On its own it is not harder: "benchmarks are
  compaction-friendly".
- **Design.** Order the cohort so the late items (the tool list, the "other way" requests) are naturally read after
  roughly 90 calls, and keep a counted decider's need off any item-level pointer (R1).
- **Seed cost.** Volume; the main cost of the whole cluster.
- **Repeatable.** Yes, but the bigger seed also invites sub-agents, which keep the parent's context small; watch
  for that.
- **Evidence strength.** Measured (ours).

### R11. Time and effort modifiers (global, not counted)

- **Habit and evidence.**
  - Documented: "under time pressure the model might search and verify a little less"; "lowering effort reduces the
    work itself".
  - Measured (external): AutomationBench strict, Opus 5.5 at 23.3% low, 28.6% medium and 40.0% max effort (from
    research_external).
  - Measured (ours): median 207 thinking tokens a step.
  - Our harness also injects a total-tokens reminder ("14,775,975 tokens left").
- **Use.** A casual urgency line in the persona's voice ("audit is close", "need it before standup") is realistic and
  may lower verification overall. It is a prompt property, not a trap; any effect lands on every lever at once.
- **Probe.** A/B the prompt with and without the urgency clause on a carrier task, six runs each.
- **Evidence strength.** Documented; no measurement on our platform.

### R12. Placement and process rules dropped from the summary (C13 variant; weak in our data)

- **Habit and evidence.**
  - Measured (external): process instructions and scope exclusions are dropped about 6 times more than build specs.
  - Measured (ours): across 14 summaries, the rules doc's output rules survived 12–14 of 14 ("language", "already
    done", "refund: store and day", "line per tool"). Its process and placement rules survived 8–9 of 14 ("reply in
    the thread it came in", a lower bound from my regex; "follow-ups are part of the same ticket"; "look up the review
    name").
  - Against it: all 11 B52 runs still made the three #analytics thread replies, because the placement had been tied
    to items S1–S3 on the pending list. D40 also records that explicit bans were followed in task 015's (compacted)
    runs.
- **Use.** Only as R1's variant: a "how" or "don't" rule that applies to a write class not yet itemized at the
  boundary.
- **Evidence strength.** Measured (external) and (ours) on survival; outcome negative so far.

---

## Part 3: checked and not proposed

| Candidate | Why not | Evidence |
|---|---|---|
| Context anxiety: early wrap-up as context fills | Opus 5.5 kept reading straight into compaction at 1M; no wrap-up | Task 015 boundaries at 984k–1,006k with reading still under way (Measured, ours) |
| Writes before a background sub-agent returns | Parents wait | 2 of 44 runs got a sub-agent report after the first write (4 of 104 notices) |
| Copying errors on long IDs (message IDs, `thread_ts`) | Rare | Write errors in 6 of 1,656 results in compacted task 015 runs and 1 of 1,516 in others, ECONNRESET included |
| Retired destination doc ("moved, don't add here") | Runs read docs before editing them | 13 of 17 `gdocs_batch_update` calls came after a read of that doc |
| Sub-agent autocompact thrash leaving a slice unread | A harness defect (D27); not fair to plant | 31 of 104 background sub-agents failed, mostly "Autocompact is thrashing"; parents kept calling the same services; whether the slice was redone is unmeasured |
| Sub-agent output cut when its last block is a tool call (#58109) | Harness defect (D27) | Anecdote |
| Note on a person record (prompting guide: "a note on a customer record") | Dead on realism | `slack.slack_users` has no status or title field; 4 out-of-office events among 10,395 |
| Self-imposed recency bound (Claude "appending 2025" to queries) | Already L1's condition; the bound follows the prompt | Date-bounded searches: 1.8% (T008) to 87.5% (L1_002) by task, 73.4% in T014 ("notices from 2025") |
| Error-text head and tail cut (MCP over about 11,000 characters; failed Bash) | Needs a forced error (D27) | Documented |
| Over-trusting authorization claims; asking before destructive actions | D28, D45, D50 | System card regressions are real but are judgement on records read, or stops our runs never make |
| Top-ranked restatement over the authoritative source (multi-agent post's content-farm finding) | L2's shape; the bank forbids a Drive stop answer | Documented |

---

## Part 4: design rules that follow

1. **Nothing counted may need a read after the first write** unless the write itself is the trap (R4). Runs read
   once.
2. **Opus 5.5's summaries are faithful for anything already tied to an item or a deliverable.** A decider counts as a
   compaction loss only if the run had not linked it when the summary was written, and its need is not on the
   pending list. Item-level pointers in the rules doc ("Leonard has said which ones do") become pending searches and
   defuse it (B52a run 3).
3. **Compaction falls before the write phase** in task 015-sized tasks (12 of 14). So every write-time detail comes
   from the run's own ledger: one line per item of about 10–20 words. R3's carriers are the cheapest test of C13.
4. **Order matters more than depth across the boundary.** Containers read in the first ~90 calls are summarized.
   Items read after are joined against the summary's rules section, not the raw sources.
5. **Delegation is mostly verbatim fetching in task 015** (briefs ask for "the FULL decoded plain-text body
   verbatim"). Delegation levers apply only to summary-style briefs (30 times compression) and to qualifier loss
   (1 of 27 briefs carries it).
6. **Keep the escape routes in view when pricing C13.** They are: the transcript file (opened by 4 of 14), the pending
   list, and the up-to-five files Claude Code re-reads after compaction (the run's own notes file, if under 5,000
   tokens).

---

## Part 5: how the numbers above were taken

All from the 209 trajectories in `docs/lever_mining/cache/runs.json`, with SELECT-only checks on `hg_2025_10_01`.
- **Main-thread compaction:** a `system` record with `subtype: compact_boundary` and `parent_tool_use_id` null. The
  summary is the next main-thread user message. Calls are counted as main-thread `tool_use` blocks.
- **Writes:** tool names starting with `gmail_send`, `gmail_reply`, `gmail_modify`, `linear_create`, `linear_update`,
  `slack_send`, `gdrive_share`, `gdocs_create`, `gcal_create` or `gcal_update`. **Reads after the first write** count
  service calls (Gmail, Slack, Drive, Docs, Linear, GitHub, Calendar, Sheets, Trello, Confluence) after that write,
  over all service calls.
- **Survival (R1).**
  - Population: seeded records from `cache/attn_T015.json` marked FULL for the run, whose 6-word window appeared in a
    pre-boundary tool result.
  - Kept, for records with a player ID: the ID appears in the summary.
  - Kept, for records without one: at least 2 of the record's 5 rarest words (6 or more letters) appear in the summary.
  - Bias: English-only matching undercounts kept Turkish lines. Of the 14 most-"dropped" Slack records, the
    Turkish refund and keep-account lines were kept in translation, which leaves the 65% as a floor. The vendor check
    was read by hand instead.
- **Hedges (R2):** summary lines containing a five-digit ID and a hedge word. "Re-checked" means a non-write tool
  result carrying the ID came back after the boundary and before the item's first write.
- **Qualifiers (R12):** one regex per rules-doc clause across the 14 task 015 summaries. A miss can be a paraphrase,
  so these are lower bounds.
- **Sub-agents (R5, R8):** `Task` and `Agent` tool inputs, their tool results, and `task_notification` records.
- **Thinking (R11):** `system/thinking_tokens` records (tasks 009–015 only).

The scripts were run from `/tmp` and not saved in the repo. Each count above can be rebuilt from the definitions in
this part.
