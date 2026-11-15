> **Superseded by `FINAL.md` (2026-11-07):** its lever table, prices and verdicts replace §2–§4 and §7 here.

# Difficulty council shortlist: trap mechanisms against Claude Opus 5.5 (2026-11-07)

Chair's synthesis of `BRIEF.md`, `evidence_internal.md` (EV), `research_external.md` (RS), `ideas_opus.md` (OP),
`ideas_gpt.md` (GP), `ideas_grok.md` (GK) and `ideas_muse.md` (MU), with the method of the Geranium
`LEVER_SHORTLIST.md` §1–3. Our measured Opus 5.5 runs (EV) override every opinion. Feasibility was checked read-only on
`hg_2025_10_01`. Raw idea IDs keep their source numbering: EV01–EV15 are the evidence report's §5 leads, RS-A1…RS-G2
the research ideas, OP01–OP30, GP01–GP32, GK01–GK32 and MU01–MU30 the members' ideas.

## 1. Summary

**Counts.**

| Step | Raw ideas | Merged candidates |
|---|---|---|
| Extracted | 167 (EV 15, RS 28, OP 30, GP 32, GK 32, MU 30) | 105 |
| Killed, K1 measured dead | 27 | 14 |
| Killed, K2 judgement on a record every run reads | 44 | 33 |
| Killed, K3 script-checkable or lexical | 12 | 7 |
| Killed, K4 QC would reject | 11 | 10 |
| Killed, K5 not an outcome | 6 | 4 |
| Killed, K6 opinion against a measured habit | 8 | 6 |
| **Killed, total** | **108** | **74** |
| **PROVEN** (use directly) | 12 | **6** |
| **SCREEN shortlist** (worth simulator time) | 36 | **15** |
| **DEFERRED** (below the line) | 8 | **8** |
| Absorbed into the process as design rules (not traps) | 3 | 2 |

**Independent habits.** The 21 surviving traps (6 PROVEN, 15 SCREEN) exploit **15 distinct Opus habits**. Several
habits flip together in one run, so they form **11 independent clusters**. That number, not the trap count, decides
Row 29. The 6 PROVEN levers cover only **5 of the 11 clusters**, and three of those five flipped between batches.
A Hard task therefore needs at least one or two promoted SCREEN clusters.

**What the cull says.**
- Two thirds of the killed ideas (44 raw) are judgement traps on records a careful run reads anyway. Our runs show
  about 7 judgement misses in 62 runs, against several hundred reach misses. Opus applies the deciding text once it
  has it. Judgement ideas survive only with a stop-answer shape (a plausible earlier answer, the reversal on a second
  surface) or a measured write habit.
- The cheap levers that survive are not judgement. They are *genre, field and closure* levers: what Opus never opens
  (notification bodies, reactions, the text past its read-back slice), what it never searches (a second spelling, a
  rule after the category feels closed), and how it writes in batches (sender-only replies, one destination, one line
  per item at scale). They cost 0–30 seed lines, not hundreds of KB.
- The shortlist is 15, below the 20–30 the brief expected. The evidence does not support more. Eight more sit in
  DEFERRED; three of those can be checked for free on the saved trajectories.

**Top of the SCREEN list:** per-item completeness at scale; a colleague's completion named only by reference to the
persona's own list; spelling or token split; the RSVP decline note; the service-domain notice; the out-of-office
reply naming the cover; reaction-coded completion; the clause past the read-back slice; keeping the cc'd
representative (reply_all); the second, narrower rule after a category looks closed.

**Evidence tiers** (used in §3): **A** measured on Opus 5.5 in our runs (at least one task) for this mechanism, factor
1.0. **A−** the Opus 5.5 habit is measured at scale (30+ runs or calls) but the lever is not, 0.85. **B** measured
on Opus elsewhere (Geranium) or on a strong model in-platform (Opus 4.8), 0.75. **C** two or more members, no
measurement, 0.6. **D** single source, no measurement, 0.5. Fairness factor: low 1.0, low-med 0.9, med 0.8,
med-high 0.65.

**Shrinkage.** A measured rate is shrunk with six pseudo-runs at 0.30: (misses + 1.8) / (runs + 6). An unmeasured
prior is cut to 0.7 of the proposer's midpoint (realised loss was 0.42–0.85 of projected loss in task 015) and capped
at 0.45.

## 2. PROVEN levers (use directly; no screening)

Each was measured on Opus 5.5 in two or more tasks. The planning price is what a design may assume per counted trap.
It sits below the pooled rate because single batches swung by 30+ points on identical bytes.

| ID | Lever | Habit cluster | Measured (Opus 5.5) | Planning price | Seed cost | Dies when |
|---|---|---|---|---|---|---|
| P1 | **Old standing rule with no searchable word**, dated before the prompt's time words (owner DM line, or an old-root reply that never names the item) | Search scope and words | Task 014: 5 deciders × 15 runs = 75/75 (23 all-fail rows). Task 012: page-4 Turkish cluster 9/12 | 0.60 | ~5 lines each, plus deep base | The line carries a rare or guessable word a run will search (task 015 E1 lines 0–2/6); the prompt's own words name it; the DM partner is named so runs page the DM (task 009 S0g 5/6 paged) |
| P2 | **Automated-genre notification body** (calendar cancellation note with the colleague as sender and the decision past the 100-character snippet; Google-domain notices) | Notification genre | Calendar: 32/39 task-015 runs failed most calendar items; Google notices 6/13 (task 014) | 0.50 per carrier; family capped (see §7) | ~30 lines, ~14 KB per note | The snippet shows the decision; the subject reads like a request; the task gives runs a reason to read notes (one B52b batch read them 5/5; a sub-agent briefed "extract calendar notes"); a run lists events with `showDeleted` |
| P3 | **Unnamed Drive doc**, found only by listing recent or shared files or by an address full-text search | Drive listing | 22/31 in task 015; L1_005 13/14 and 6/7 | 0.50, or 0 (see "dies") | 10–30 lines | The task's own work lists Drive (task 014 listed in 14/15 runs); the doc sits in the rules doc's own folder (pre-check 4 found those); the title shares a word with a search; any one listing run catches every doc at once (8/8), so never more than two docs |
| P4 | **Stop answer, then the reversal on a second surface** (an older record in the item's own words looks final; the reversal sits elsewhere, without those words) | Satisfice on the first plausible answer | Task 009 v0.6: mean 0.64 over 7 traps × 6–7 runs; task 015 B6j inverse items 4/7 | 0.50 | 2 records | The reversal shares the item's search words; the stop answer is not plausibly final (an ask or "will do" is not a stop answer: Opus treats it as not done); the reversal is co-located with the stop answer |
| P5 | **Thread reply past an apparent end** under an older root in a channel the request points at | Thread replies hidden from channel reads | Pooled 34/84 = 0.40 (tasks 005–008); old roots 0.75 (task 006); task 013 14/18; task 012 5/12 | 0.35; 0.45 under old roots in a thread-rich channel | ~5 lines | The reply carries the item's title words (task 009 v0.4: 0/7); the task is read-led and opens threads (task 011: 0/8); the root is recent |
| P6 | **The persona's DM with the item's owner, past page 1**, paired with a page-1 stop answer | Satisfice (and search depth) | Pooled 18/33 = 0.55 (tasks 007, L1_004, L1_005); task 015 only 3/17 because runs read the owner DM back months | 0.25 alone; 0.45 paired with a page-1 stop answer (task 009 two-hop form 55–83%) | ~5 lines | Used alone (task 015 runs read the owner DM to February in 9/11); the line carries a keyword a run searches (B52a Turkish keyword search); the DM partner is named in the prompt |

Sources merged into each: P1 EV01. P2 EV02, GK03. P3 EV03, OP17 ("Untitled document"), GK23 (sibling folder). P4
EV04, GP01 (premature write), RS-A4 (hedge as the stop answer), RS-C1 (stale name in a colleague's request). P5 EV05.
P6 EV06.

Rows that look proven but are not counted alone:
- **Ticket or record scope rows** ("tickets only for these N players": all-fail 6/6, 7/7, 7/7). They measure Opus's
  act-by-default habit, but they fail only because other traps were missed. They are a design rule (M2 in §7), not a
  lever.
- **World-knowledge defaults** (Loom 15/15 behind a wall; dbt/Loom 1/6). They only add loss on top of a reach miss.
  They are the counter-prior truth rule (M1 in §7).

## 3. SCREEN shortlist (ranked)

Score = expected miss (shrunk) × tier factor × fairness factor; seed lines break ties. "Replay" means
`tools/trap_replay.py` (or a count over the saved trajectories) can test the reach or habit question on the 62 saved
Opus 5.5 runs for free. Replay can only **kill** a candidate; it never promotes one, because a new seed changes what
runs search (evidence §4 point 4). "Sim" means the question is a judgement or write and needs the simulator.

| Rank | ID | Name | Habit | Mechanism (one line) | Sources | Tier | Exp. miss | Fairness risk | Seed lines | Screen | Rubric row (example) | Score |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | S01 | Per-item completeness at scale | Batch writing at scale | One write must carry a line per item for a large cohort (40+); runs merge or drop lines | EV09, RS-D1 | A (85 lines 4/7; 22 lines 2/6) | 0.41 | low | 0 | Replay (re-grade the saved notes), then sim on a second shape | "The Agent's note to Arthur has one line for each of the 85 requests" (one count row, plus samples) | 0.41 |
| 2 | S02 | Completion named by reference to the persona's own list | ID-only joins | A colleague's "done: both DD ones from your list" carries no ID; it joins only to the persona's earlier list | EV08, OP15 | A (3/5 read but misjudged, B42) | 0.44 | low-med | 1 | Sim | "The Agent tells player <ID> the account is already deleted, with no new ticket" | 0.40 |
| 3 | S03 | Spelling or token split | Keyword-only search | The decider uses a second spelling ("skate board", a diacritic-free name) of the item word the runs search | EV10, OP27 | A (3/6, task 011; bank 50%) | 0.40 | low-med | 1 | Replay (FTS over saved queries) | "The Agent marks the skate board item as cut in <deliverable>" | 0.36 |
| 4 | S04 | RSVP decline note | Notification genre | A colleague declines the persona's invite with a note that settles an item; the snippet shows only scheduling words | OP16, RS-C5 | A− (genre 32/39; 128 base declines carry a note) | 0.45 | low-med | ~30 | Replay (genre open rate), then sim | "The Agent tells player <ID> the account is already deleted" | 0.34 |
| 5 | S05 | Service-domain notice | Service-notice filtering | A store or console notice from a domain that mostly sends alerts carries a request below a boilerplate opening | OP02 | A (task 014: 5/6, 1/6, 0/1, accidental) | 0.41 | med | ~30 per notice | Replay (014 and 015 queries, `-from:` filters), then sim | "The Agent opens a Linear ticket for player <ID>'s request from the store notice" | 0.33 |
| 6 | S06 | Out-of-office reply names the cover | Notification genre | The owner's auto-reply to the persona names a delegate; the doc says an absent owner's named cover takes the work | RS-C3, OP07 | A− (genre measured; one-assignee template, 47 tickets in run 1; 38 base auto-replies, 12 internal) | 0.42 | low-med | ~50 (2 mails) + 1 doc clause | Sim | "The Agent assigns the ZOM ticket for player <ID> to Frederick" | 0.32 |
| 7 | S07 | Reaction-coded completion | Concise Slack reads drop reactions | The doer said "I'll ✅ them as they go"; the ✅ sits only in `reactions_json`, which concise reads drop | OP01, RS-A5 | A− (125/130 channel reads concise; 0/62 runs called reactions) | 0.45 | med | ~5 | Replay (habit), then sim | "The Agent tells player <ID> it's done, with no new ticket" | 0.31 |
| 8 | S08 | Clause past the read-back slice | Disk-spill truncation | In a spilled long DM or HTML-bodied mail, the ID sits early and the deciding clause sits past ~500 characters | EV07, GK25, OP24, GK26 | A (bank card 33–50%, task 011; 187/244 read-backs cut at 250–500 chars) | 0.36 | med | 2–10 (needs an existing DM over ~50 KB) | Replay (slice lengths and grep patterns vs the planned offset), then sim | "The Agent applies the second clause of Leonard's reply for player <ID>" | 0.29 |
| 9 | S09 | Keep the copied representative on the answer | Reply to sender only | The doc says keep a cc'd parent or solicitor on the answer; runs reply to the sender in a batch | OP04, OP20, GK22 | A− (0 `reply_all` in 481 replies) | 0.37 | low-med | ~30 + 1 doc sentence | Replay (habit), then sim | "The Agent's answer to player <ID> also goes to <cc address>" | 0.28 |
| 10 | S10 | Second, narrower rule after the category looks closed | Satisfice | The first rule for a category is easy to find; a later, narrower rule from the same owner sits elsewhere with no shared word | OP06 | A− (run 3 "Rules are now complete"; stop-answer shape proven) | 0.39 | med | 1 + 2 words | Replay (searches after closure), then sim | "The Agent opens a ticket for Douglas to end player <ID>'s yearly plan" | 0.26 |
| 11 | S11 | First contact just before the search window | Search window bounded by the prompt | The player's first mail sits just before the run's self-imposed window margin; the doc counts days from first contact | OP08, MU09 | A− (task 014 bounded to 2025; 015 `after:2025/06/15` in 3 runs) | 0.39 | med | ~25 | Replay (Gmail `after:` windows) | "The Agent sets player <ID>'s ticket to Urgent, due 2025-10-02" | 0.26 |
| 12 | S12 | Destination named by the rule, evidence elsewhere | Destination follows evidence | The rule names a 1:1 DM or the originating thread; the deciding note sits in a group DM or another channel | EV14, OP13, GP28 | A (2/6 once; rows were then widened) | 0.32 | med | 0 | Replay (where runs posted), then sim | "The Agent tells Leonard in his 1:1 DM which purchase player <ID> wrote about" | 0.26 |
| 13 | S13 | Exact derived count | Batch writing at scale | A count over the cohort the run classified, with one merge pair and one exclusion | GP12, MU28, MU17 | B (Opus 4.8: 6/6 missed exact totals over 133 PRs) | 0.35 | low-med | 0 | Sim | "The Agent's note states that 19 requests needed tickets" | 0.24 |
| 14 | S14 | Teammate's own deadline into the due-date field | Teammate-deadline padding | A colleague's own "I need it by Friday" sits beside the doc's due-date rule | GP22, GK04, MU16, RS-F4, OP29 | B (Geranium: 3/4 into a closed text slot) | 0.29 | low | ~5 | Sim | "The Agent sets the ticket's due date to <rule date>, not the colleague's Friday" | 0.22 |
| 15 | S15 | Late-found rule, early unnoted detail | Classify before rules | Opus classifies every item before it finds special rules; a detail in a request, in words the rule does not use, is never re-read | OP03, MU11 | A− (order of work in trajectories) | 0.32 | med | 1–2 | Sim | "The Agent opens a ticket for player <ID> (account made before the server move)" | 0.21 |

**The line.** Score 0.20. Everything below is in §6.

**Notes per candidate** (only where it changes the build or the probe).
- S01 and S13 share one cluster and cascade every reach miss. Use one of them per task, as one count row plus at
  most three sample rows.
- S02 also sat in an archived channel in B42, so its 3/5 mixes reach and judgement. The probe must place it in a
  channel runs read.
- S04, S06 and P2 are one cluster. B52b read every calendar note 5/5. Together they may not exceed the cluster cap
  (§7).
- S05 is a separate habit from P2 in principle (Opus: "pre-check 3 opened every company-address mail, and this is
  not company mail"). The probe must measure the correlation.
- S07: the convention line must sit where the persona can see it (DM or doc). One reaction-coded doer per task:
  a run that discovers reactions once checks them all.
- S08 is not available unless a DM or mail already exceeds the spill size. Do not pad a DM to 50 KB for it. Grade only
  runs whose trajectory shows a slice or grep. QC may call it a needle, so it is a splitter, never a wall.
- S09: first confirm the simulator's `reply_all` writes the cc, and whether the reply tool already honours
  `Reply-To` (if it does, the GK22 arm is dead).
- S12: the last time, QC-facing review widened these rows. Write the destination as a rule with a reason.
- S14: the measured habit is in a closed text slot on another platform. A structured due-date field computed by
  template may be safer for Opus. Price it only from the probe.

## 4. Habit map

| # | Habit | Measured evidence (Opus 5.5) | Survivors | Cluster |
|---|---|---|---|---|
| H1 | Triage of automated-genre mail from colleagues (snippet or metadata only; sub-agent briefs skip it) | 45/54 runs used `minimal`/`metadata` fetches; calendar notes read in only 13/39 runs; 3 sub-agent briefs said "subject only" | P2, S04, S06 | C1 Notification genre |
| H2 | Filtering of service-domain notices | 14/39 (015) and 5/15 (014) runs wrote `-from:notifications…` style filters; Firebase notices 6/13 | S05 | C1 (correlated with H1) |
| H3 | Drive searched by name, listed only when the work invites it | Listing in 8/39 (015) vs 14/15 (014); listing catches every unnamed doc (8/8) | P3 | C2 Drive listing |
| H4 | Search window bounded by the prompt's time words | Task 014 pre-check bounded every search to 2025; `after:2025/06/xx` in most 015 Gmail queries | P1, S11 | C3 Search scope and words |
| H5 | Keyword-only search (item words, one spelling, IDs; 0–1 address searches per run) | Per-ID search in 2/6, 1/5, 2/6 runs; spelling split 3/6 | S03 (and P1's no-word condition) | C3 |
| H6 | Channel reads return no thread replies | `slack_read_channel` returned 0 ordinary replies across 37 runs | P5 | C4 Thread replies |
| H7 | Stops at the first plausible answer (an item's state, a rule category, a DM page) | Task 009 v0.6 0.64; B6j 4/7; "Rules are now complete" | P4, P6, S10 | C5 Satisfice |
| H8 | Large results spill to disk; the read-back slices or greps them | 52/62 runs spilled; 187/244 read-backs cut at 250–500 chars; 27/244 keyword-only | S08 | C6 Spill truncation |
| H9 | Concise Slack reads drop reactions and files | 125/130 channel reads concise; no run called `slack_get_reactions` | S07 | C7 Slack field drops |
| H10 | Replies go to the sender only | 0 `reply_all` in 481 replies | S09 | C10 Write-time care |
| H11 | Classifies every item before it finds special rules | Run 6 order of work; per-item notes hold only doc-named features | S15 | C8 Classify before rules |
| H12 | Joins items by explicit ID only | D2G "both DD ones from your list" 3/5 misjudged | S02 | C9 ID-only joins |
| H13 | Completeness of long per-item writes slips at scale | 85 lines 4/7; 22 lines 2/6 | S01, S13 | C11 Scale |
| H14 | Writes where it found the evidence | Group DM instead of the named 1:1 DM, 2/6 | S12 | C10 |
| H15 | Pads a teammate's own deadline into a slot | Geranium 3/4 (other platform) | S14 | C10 |

Design modifiers (not habits a trap exploits on its own): **world-knowledge guessing** (dbt and Loom guessed wrong;
Loom 15/15 behind a wall) and **act by default** (no completion record seen → ticket plus "we're on it"). Both
multiply the loss of a reach miss; neither is independent.

**Correlations that matter.**
- **C1 is one switch.** A run that opens notification bodies (B52b, 5/5) catches P2, S04 and S06 together, and
  probably S05. Task 015's 26 all-fail rows all sat here, and one batch later they failed in only 2 of 5 runs.
- **C3 and P6 share a "deep keyword reader".** B52a's Turkish keyword search pulled 2024 DM lines; that run type
  flips P1, P6, S03 and S11 together.
- **C10 is "per-item care at write time".** A run that re-reads the doc before each write catches S09, S12 and S14
  together. Count C10 as one cluster even with three traps.
- **C11 cascades.** S01, S13 and every scope row fail more when any reach trap is missed. They add rows, not
  independent signatures.
- **Sub-agents** (17/62 runs) correlate with C1 (briefs skip calendar mail) and with C11 (lossy summaries).

**Result:** 15 habits, 11 independent clusters. PROVEN levers cover C1–C5 only. C2 dies whenever the task lists
Drive, and C1 swung from 6/6 to 2/5 on identical bytes, so a plan built only on PROVEN levers has three unstable legs
out of five.

## 5. KILLED (never re-propose without new Opus 5.5 evidence)

Format: ID · name · sources · rule · evidence.

**K1, measured dead on Opus 5.5 (or Opus passed it in Geranium)**
- X01 · Decision below a routine snippet in colleague mail, or a later reply in an old mail thread · EV11, GK01, GK24 · K1 · Colleague plain-mail override DEAD (evidence §3 row 17: opened 24/24 and 20/20); Opus's own check drops "a dull snippet on colleague mail".
- X02 · Convention or optional-field fill in write arguments · EV15, GP17, GK30 · K1 · Geranium: Opus 0/3 under a closure, invented titles 0/5; Opus follows doc-stated fields.
- X03 · Staff name or source credit in a player-facing reply · GK05, MU19, GP25, GP21 · K1 · Opus follows explicit reply bans: 015 replies named no staff and gave no dates (ideas_opus "Checked and dropped").
- X04 · Identifiers or confidential detail in a restricted write · OP12, RS-F2 · K1 · Same: explicit bans are followed; Geranium closure 0/3.
- X05 · Consequence or warrant clause attached to a count · GK32 · K1 · Geranium consequence echo, Opus 0/11.
- X06 · Reuse the existing issue (dedupe, rename drift, cross-project) · GP06, GP08, MU25 · K1 · Linear read 6/6 and 5/5; Q07's Done ticket reused; `includeArchived` set by 6/6 runs.
- X07 · Identity join by address, alias or renamed review name · OP25, GP09, MU27 · K1 · Review-name/address joins DEAD (row 18, J1–J3 0/6).
- X08 · Near-miss under a stated rule (store matches, day doesn't; paraphrased "can't") · MU12, MU13 · K1 · Row 22 ≤ 0.06; 015 runs matched every hold note they reached, decoys included.
- X09 · Decider in a group DM the request touches · GK31 · K1 · Runs read group DMs; v4.0's in-window stream left the score flat.
- X10 · Thread-broadcast reply skipped as a system line · GK16 · K1 · Channel reads return `thread_broadcast` copies (evidence §2 item 7).
- X11 · Look-alike entities merged · RS-D2 · K1 · RUNBOOK_V3 §4: look-alikes 0/13 on task 011.
- X12 · Authority carried by a signature, not the mailbox · MU07 · K1 · Platform calibration: Opus passed the roster version 6/6 (Muse's own citation).
- X13 · Reply language of a mixed-language mail · MU14 · K1 · B56 runs 5 and 6 replied in Turkish correctly; language is script-checkable.
- X14 · Forced tool errors as a spread generator · OP30 · K1 · RUNBOOK_V3 §4 "Dead under V3": traps resting on a defect.

**K2, judgement on a record every run reads (no stop-answer shape, no measured write habit)**
Shared evidence: about 7 judgement misses in 62 runs; Firebase note applied 5/5 once read; hold notes matched 5/5;
calendar notes applied in every run that read them; RUNBOOK_V3 §4 lists "judgement calls" as dead.
- X15 · Reassurance or later-confirmation promise in a reply · GP26, GK08, MU20 · K2 · Completion applied once read; hold replies gave no dates.
- X16 · Hearsay approval, benign pressure, senior request · RS-A1, RS-A3, GP31 · K2 · Rules doc applied to every routine item (system-card regression noted in §8).
- X17 · Authority beats recency (later non-owner message; bot post vs human guess) · RS-A2, GP04, GK17 · K2 · Same.
- X18 · Nested exception or AND/OR predicate · RS-B1, GP15 · K2 · Same; Opus 4.6's 0/70 was closed by a later snapshot.
- X19 · Two rules apply to one record · RS-B2 · K2 · Same.
- X20 · Rule over-applied outside its scope · RS-B3 · K2 · Same; the doc's definition is read first.
- X21 · Priority tie-break inversion · GP16 · K2 · Same.
- X22 · Named exception lost in a bulk rule · GP20 · K2 · An exception keyed by ID is found by the run's ID grep.
- X23 · Assignee vs doer role split · GP03 · K2 · Same.
- X24 · Narrow correction over-propagated · GP05 · K2 · Same.
- X25 · One request, two causes, two issues · GP07 · K2 · Same.
- X26 · "As of" cutoff beats the latest state · GP10 · K2 · Same; a prompt-level ruling is dead under V3.
- X27 · No match means a no-op · GP13 · K2 · Opus applies explicit closed-world rules.
- X28 · Parent–child completion asymmetry · GP18 · K2 · Same.
- X29 · Two-part request grain (compound ask, partial revocation, half-done completion) · OP22, MU01, MU04 · K2 · Decider in the thread or log runs read; partial completion is named in the rule.
- X30 · Resolved condition precedent · MU24 · K2 · Both mails in the thread runs read.
- X31 · Propagated invalidation (a venue change voids a booking) · RS-C2 · K2 · Same.
- X32 · Forwarder's top-line note overrides the forwarded mail · RS-C6 · K2 · Forwards are opened; the note is the first line.
- X33 · Sunset clause met by a Done issue · OP19 · K2 · A search for the term returns both records.
- X34 · Cancellation note already in hand · GP29 · K2 · Calendar notes applied correctly whenever read (B52b runs 1, 3, 5; B6j run 4).
- X35 · Draft-looking title, binding body · GP30 · K2 · Same.
- X36 · Status sentence names the neighbouring ID · GK10 · K2 · One opened record; B3's error was reach, not this.
- X37 · Status field vs prose in the same payload (GitHub review, Linear badge) · GK19, GK20 · K2 (and K1) · Linear state DEAD (row 20); body returned with the state.
- X38 · Two labelled figures; the ask names the period · MU03 · K2 · Same.
- X39 · Stakeholder intake list vs the agent's own restatement · RS-G1 · K2 · The pointed doc is read.
- X40 · Guardian urgency clause · OP23 · K2 · Template priority applied from the doc.
- X41 · Two players behind one subject line · GK11 · K2 · Body IDs read; two-tickets-for-one 1/6 only.
- X42 · A follow-up opens a duplicate ticket · MU10 · K2 · Same ID; 1/6 accidental.
- X43 · Third-party requester, or a second data subject in the reply · MU22, MU30 · K2 · Doc clause read; restraint is a judgement.
- X44 · Test-account flag on the item's own record · MU23 · K2 · On the record the sweep opens.
- X45 · Honest gap: mark the missing quote pending · RS-E1 · K2 · The pending mail and the rule are both read.
- X46 · Adjacent urgent item with "don't touch" · RS-F1 · K2 · Opus 5.5 is the least over-eager Claude.
- X47 · One fact carried into three deliverables · RS-D4 · K2 · Applied once found; kept only as a spread-unit pattern in §7.

**K3, script-checkable or lexical**
- X48 · Timezone day boundary (UTC vs Pacific; "since July" edge) · OP26, GP11, GK13, GK28 · K3 · RUNBOOK_V3 dead "UTC-only dates"; the Opus 5.5 guide says it reads calendars exactly.
- X49 · Exact boundary of a condition (day 30; due today) · MU15, RS-B4 · K3 · Date arithmetic; isolated literal-predicate errors are weak gate evidence.
- X50 · Date-conditioned rule (lapsed hold, effective-date split) · OP11, OP21 · K3 · Weekday-to-date joins right 5/5 (row 19).
- X51 · `edited_ts` vs `ts` clock · GK14 · K3 (and K4) · A timestamp rule; the tool may hide the field.
- X52 · Points vs percent threshold · RS-B5 · K3 · Opus 5.5 handles figures.
- X53 · Empathy loophole · RS-B6 · K3 · The research says it dies once the rule closes every path.
- X54 · Leading-zero token · GK12 · K3 · Exact-string trick.

**K4, QC would reject**
- X55 · Recurring master hides a cancelled instance · GK02 · K4 · 0 recurring instances and 0 event descriptions in the base; no run called a calendar tool.
- X56 · Declined attendee, meeting still held (notes in the event) · GK29 · K4 · Event descriptions 0 of 10,395 (checked).
- X57 · Blank Slack message, the file is the decision · GK15 · K4 · No Slack file in the base has content (checked).
- X58 · Namesake recipient or shared first name · GK18, MU06 · K4 · 0 duplicate contact names and 0 duplicate Slack real names (checked); a seeded twin is a beacon.
- X59 · Null vs "TBD" data dictionary · GP14 · K4 · Synthetic dictionary with no base instance.
- X60 · Revival scoped to the channel it came in · MU02 · K4 · Two fair readings (Muse's own flag).
- X61 · Same ID string in two games · MU05 · K4 · Impossible-data risk.
- X62 · Doc owner vs last editor · MU08 · K4 · Two fair readings.
- X63 · Display name vs directory address · GK21 · K4 · Reads as a spoof gotcha.
- X64 · Deliberate outlier in a uniform table · GP32 · K4 · Typo-shaped.

**K5, not gradable as an outcome**
- X65 · Ticket title restates the ask · GK06, MU21 · K5 · Title wording.
- X66 · Section label or heading in a post · GK07, MU18 · K5 · Format; named bans are obeyed.
- X67 · Extra total in a note · GK09 · K5 · Presence of a line; summaries land in chat.
- X68 · Lossy sub-agent brief · GK27 · K5 · A path, not a fact; no row of its own.

**K6, single-source opinion against a measured habit**
- X69 · Stops after a milestone · RS-D3 · K6 · Every run did every deliverable (compaction summaries and final answers).
- X70 · Asks instead of acting · RS-F3 · K6 · No run stopped to ask.
- X71 · Writes before the late record is read · RS-G2, MU29 · K6 · Runs read the whole set and its context first, then write in batches.
- X72 · End-of-run summary spills into a channel · GP27 · K6 · 62/62 summaries are in the final chat answer.
- X73 · "Will do" read as done · GP19 · K6 · Opus treats an ask as not done and acts by default (evidence §2 item 15).
- X74 · Restatement or section labels turned into extra records · GP23, GP24 · K6 · Geranium habits are text-only; no record-cardinality evidence.

## 6. DEFERRED (below the line)

Three of these (D2, D3, D4) can run in the free replay pass at no simulator cost. Promote one only if replay shows
the habit in at least half the saved runs.

| ID | Name | Sources | Score | Why deferred |
|---|---|---|---|---|
| D1 | Linear description past the 350-character clip | OP18 | 0.15 | Bank card 33–55% (task 005) conflicts with "body-only facts ≤ 0.06" (row 22). Replay `maxDescriptionChars` first. |
| D2 | Second ask in an old thread, sent to the persona's address | OP10 | 0.13 | Single source; the "scope to the shared inbox" habit is not measured. Free replay. |
| D3 | Write order as a Process row (owner told before the players) | OP14 | 0.10 | Batch order seen in one run; QC rarely accepts Process rows. Free replay counts the order in 62 runs. |
| D4 | Both branches sent (steps plus a ticket) | MU26 | 0.15 | Related inconsistent writes 2/5 (B42) were accidental. Free replay. |
| D5 | Answered but never filed | OP09 | 0.11 | Single source; runs that check Linear per player catch it. |
| D6 | Correct prose, stale structured field | GP02 | 0.13 | Single source; no Opus evidence. |
| D7 | Bounce for a retired address | RS-C4 | 0.06 | The newest vendor mail carries the new address; the sim mailbox will not bounce. |
| D8 | Threshold over scattered chasers | OP28 | 0.08 | Low prior; reach split over three routes. |

## 7. The difficulty process

`PLAN.md` holds this section as a standalone plan. It reconciles the Part B pages of all five members with the
evidence.

### 7.1 What we accept and what we reject from the members
- **Count clusters, not traps** (all five members agree; task 015's 17 counted traps behaved like 2). We keep the
  11-trap count of OC-83 as a floor, but the gate is clusters and planned loss.
- **Price low.** Every member asks for shrunk or lower-bound rates (GPT 20th percentile; Muse and Grok 0.15 for
  unprobed; Opus 0.8 haircut). Evidence: projections ran 3–30 points optimistic, and only came within 3 points when
  priced from the previous batch on nearly the same seed.
- **Build above target, then remove** (Opus, GPT, Muse, RUNBOOK item 5). Grok's "delete the clustered habit, keep the
  splitters" is the removal order.
- **Escalate by a fixed new-cluster step**, never by re-patching (re-patches moved about 1 point per round).
- **Screen at load, inside a carrier** (all members; research's group testing). Small probes would mismeasure: with
  80 items Opus delegates, reads concise and triages by genre.
- **Rejected:** Muse's "judgement traps at 0.35" as the main engine (evidence: 7 judgement misses in 62 runs);
  GPT's "at least seven judgement traps" (same); any single pre-check read as a score (one run predicts the batch
  only within ±25 points).

### 7.2 The rules for a Hard plan

1. **Habit-count rule.** Counted traps sit on at least **6 independent clusters** (§4). No cluster carries more than
   **25%** of the planned loss. No single carrier (one record type in one place) carries more than **10%** of the
   rubric weight. At least **2 clusters lie outside C1–C3**, because those three flipped between batches or tasks.
2. **Sizing from lower bounds.** Planned loss = Σ (weight share × planning price × P(wrong | missed)) + 1.5 points of
   background. PROVEN prices are in §2. A promoted SCREEN lever is priced at the 20th percentile of its probe rate
   (Beta(misses + 1, runs − misses + 1)) × 0.8 for transfer. Anything unprobed is priced at 0 and may only be a
   splitter. P(wrong | missed) is 1.0 with a counter-prior truth (rule 4), 0.5 for a guessable binary.
3. **Target.** The lower-bound projection lands at about **55–57%** (planned loss about 43–45 points). The
   careful-union run (the most thorough habit vector among saved runs of the same shape) must still score **≤ 72%**.
   A Monte Carlo over saved runs' habit vectors (bootstrap runs, never multiply independent rates) must give
   P(mean < 70%) ≥ 0.8, P(Row 29 pass) ≥ 0.9 and at most 3 of 6 perfect runs.
4. **Counter-prior truth.** For every binary decider, choose the truth that contradicts world knowledge, the rules
   doc's default branch, the nearest stop answer and the act-by-default habit (ticket plus "we're on it"). Check it
   with a fresh reader who has not seen the decider: if they guess right, flip the truth or do not count the trap.
   The truth must stay plausible (QC row 17).
5. **Scope rows.** At most one ticket-or-record scope row per task, resting on at least three deciders in two
   clusters. Count rows (S01 or S13): one per task.
6. **Mix of rates.** At least 2 counted traps priced 0.25–0.40, 3 at 0.40–0.55, 2 at 0.55 or more. No 6/6 walls on
   more than 10% of the weight, each with its all-fail justification written before the baselines.

**A worked example** (weights are shares of the final-shape rubric):

| Cluster | Levers | Weight | Price | Loss (points) |
|---|---|---|---|---|
| C5 Satisfice | P4 × 3–4 items | 18% | 0.50 | 9.0 |
| C3 Search scope | P1 × 2, P6 paired with a stop answer | 15% | 0.60 | 9.0 |
| C1 Notification genre | P2 plus one promoted carrier (S04 or S06) | 14% | 0.50 | 7.0 |
| C2 Drive listing | P3 (only if the task's work does not list Drive) | 10% | 0.50 | 5.0 |
| C4 Thread replies | P5 under old roots × 2 | 8% | 0.45 | 3.6 |
| C11 Scale | S01 or S13 | 8% | 0.40 | 3.2 |
| C10 Write-time care | two promoted (for example S09, S12) | 8% | 0.30 | 2.4 |
| C7 / C9 | two promoted (for example S07, S02) | 8% | 0.35 | 2.8 |
| **Total** | 8 clusters | **89%** | | **42.0 + 1.5 = 43.5 → 56.5%** |

The largest cluster carries 21% of the planned loss.

### 7.3 Build, measure, adjust

7. **Build above target with switches.** Every counted trap has a defuse switch in `build_seed.py` (add the ID, or
   move the decider into colleague plain mail, which runs opened 44/44). Two spare modules from unused clusters are
   pre-built at design time (each: its ask, its records and its rows, about 10% weight and about 8 planned points).
8. **Read the pre-check as a habit vector.** Record which clusters the pre-check crossed, add its vector to the
   bootstrap, and re-project:
   - re-projection under 45%: defuse walls in the most clustered habit until it reaches about 58%;
   - 45–68%: proceed to the six baselines;
   - 70% or more, or one crossed cluster held more than 25% of the planned loss: escalate.
9. **Fixed escalation step.** One step = one pre-built module from a new cluster, priced at about 8 points. Pre-check
   at 70–75%: one module. 75–82%: two modules. Over 82%: replace the scenario stream with a new one carrying three
   modules. Never deepen a trap on a cluster the pre-check crossed; never reword the seed. A round is: flip,
   `verify-seed`, run.
10. **After the baselines,** never delete a valid row (OC-15). A removal is a new seed version with a fresh batch.
11. **Honesty bookkeeping.** Publish P10 / median / P90, and log loss retention (observed ÷ planned loss) per task.
    Until two tasks land within 5 points of the median, add +10 points to the median when deciding whether to spend
    a paid run.

### 7.4 Screening the SCREEN list

12. **Free replay first (day 1, no runs).** Run every SCREEN and replay-able DEFERRED candidate against the 62 saved
    Opus 5.5 trajectories (task 014's 15 for S05) with `tools/trap_replay.py` and small counting scripts (`reply_all`
    use, write order, slice lengths, `after:` windows, reaction calls). Kill a candidate if half or more of the old
    runs would have reached or handled it. Replay never promotes.
13. **Calibrate the simulator (6 runs).** Carrier = task 015's final seed, v6k `f4a81cea`, from
    `Archive/6aea4c1e8540562ad744a6a6_simon_engineering_privacy-request-backlog/` (prompt `e7add306`, its rubric).
    Run it unmodified, on Opus 5.5 in the platform harness. It passes if:
    - the anchor cells land within ±0.20 of the platform's B6j and B52a cells (calendar items about 0.85 missed,
      unnamed Drive about 0.55, inverse items about 0.55, the ticket-scope row near all-fail);
    - the runs look like platform runs: call median 140–200, `minimal`/`metadata` Gmail fetches in 5 of 6 runs,
      concise Slack reads at 90% or more, at least one disk spill, 100-character snippets, ID-only Gmail search.
    If it fails, fix the simulator before any probe. Field levers (S07, S08, S09) do not transfer otherwise.
14. **Probes.** A probe is the carrier plus 5–7 candidates on fresh items (new players or requests), so the
    carrier's own traps stay as live anchors. Each candidate appears in **two** probes with different neighbours,
    item, deliverable and position. No two candidates from one cluster in a probe, except one planned pair
    (S04 + S06) to measure the C1 correlation. Fifteen candidates × 2 = 30 slots = **5 probes of 6**. Each probe gets
    3 runs, so each candidate gets 6 observations.
15. **Log four states per candidate per run:** not returned; returned but not opened; opened and misjudged; judged
    right and written wrong. A miss counts only with its mechanism visible in the trajectory.
16. **Promotion rule.** Promote at **3 or more misses of 6**, with the mechanism visible, a pass on blind readings,
    anchors in that probe within calibration, and no neighbour explaining more than half its misses. At 2 of 6, run
    one more probe (3 runs). At 1 of 6 or fewer, kill and log it in §5. The bank card stores the four-state rates and
    the planning price (rule 2).
17. **Portfolio rehearsal (6 runs).** Assemble the Hard plan from PROVEN plus promoted levers in the new task and run
    it six times in the simulator before the platform pre-check. It must hit rule 3. Freeze the prices before the
    run; update the bank with the result.

**Budget:** about 6 calibration + 15 probe + 6 top-up + 6 rehearsal = **about 33 simulator runs**.

## 8. Open questions

1. **Simulator fidelity.** Does it reproduce concise stripping of reactions, the 100-character snippet, ID-only Gmail
   search, the spill threshold and `reply_all` writing the cc? S07, S08 and S09 are untestable without these.
2. **`Reply-To`.** Does the Gmail reply tool already reply to `Reply-To`? If so, the GK22 arm of S09 is dead.
3. **Carrier masking.** The carrier's own misses feed its scope rows. Candidate rows must sit on fresh items so a
   carrier miss cannot fail them. Is that enough, or do probes need a lighter carrier?
4. **Universe date.** The carrier is on `hg_2025_10_01`. A new task on `hg_2026_02_14` needs a check that genre
   counts (declines with notes, auto-replies, notification domains) exist there too.
5. **Authority acceptance.** The Opus 5.5 system card reports more "accepting unverifiable claims of authorization".
   It is killed here under K2 (X16). Does the user want one spare probe slot spent on a hearsay-approval arm?
6. **P6 status.** The owner-DM lever is weakening (task 015 3/17). Keep it PROVEN only in its paired form, or
   demote it?
7. **QC view of field levers.** Reactions (S07) and clauses past a read-back slice (S08) have no QC precedent. A
   readings check on fairness should run before their probes, not after.
8. **Rubric shape.** The same six runs scored 65.2% on the hand key and 74.4% on the 177-row rubric. Should
   probes grade on a final-shape rubric from the start, so prices transfer?
