# Lever research, 2026-11-15: agent failure modes in the literature, and new retrieval levers

Research only. Nothing was seeded, rolled out or committed. The new numbers in §2 come from read-only scripts over the
saved platform trajectories in `tools/hgmcp/golden_016.json` (7 runs: task 016 baseline_1 runs 1–6 plus precheck_2;
784 calls) and `tools/hgmcp/golden_014.json` (6 runs; 795 calls). The scripts live in the session scratchpad and are
not part of the repo. Inputs read first: `docs/cleanup/LEVER_REGISTRY_2026-11-15.md`,
`docs/cleanup/FAILURE_PATTERNS_2026-11-15.md`, the last two sections of `docs/cleanup/PIPELINE_FIX_2026-11-15.md`, and
`docs/BANK.md` §2, §4 and §5.

## 0. Bottom line

1. The literature lists about a dozen agent failure modes. On our harness, Opus 5.5 shows only the ones that act
   *before* a record reaches its context: query anchoring, self-chosen scope, genre triage of what to open, not
   expanding context around a hit, and not choosing tools it has no reason to call. Modes that act *after* retrieval
   are not visible on our probes: lost-in-the-middle at our result sizes, over-trust of status fields, conflicts left
   unreconciled, and self-verification gaps. This matches the diagnosis in PIPELINE_FIX ("reasoning traps die,
   retrieval misses hold"), and the 2025–26 papers support it: localisation and retrieval, not reasoning, separate
   strong agents' failures (§1).
2. The literature's strongest point for our problem is about **variance**, not depth. Run-to-run consistency falls fast
   (τ-bench pass^k). Anthropic found that token use alone explained 80% of the BrowseComp performance variance, which
   means how much an agent searches varies a lot between runs. Our saved runs show the same: each run picks its own
   scope (search words, date bounds, team, label and field filters, sender lists), and the picks differ from run to
   run (§2.3).
3. So the most promising new levers are **scope-band placements**. Put the decider where a self-chosen scope parameter
   includes it in about 30–70% of saved runs. The rate can be read off saved queries before seeding, at no cost. This
   turns today's walls (a decider no run's scope reaches) and dead traps (one every run's scope reaches) into partial
   traps. Each run's scope is drawn somewhat independently, so failing sets differ between runs (Row 29).
4. Seven designs follow (§3). The two to test first are **V1 vocabulary band** and **V2 structured-scope band** (§4).
   Both can be priced by replay on saved platform runs before anything is seeded.
5. Be skeptical about the numbers. Every new rate here comes from 7 runs of one task (95% interval for 2/7: about
   0.08–0.64). The prompt's own words seed each run's vocabulary, so a band measured under one prompt can move under
   another.
6. **Side finding (fidelity).** Platform Slack search returns bot messages without `include_bots`: 20 bot hits came
   back in 016 from queries that did not set it. The local server drops them unless the flag is set
   (`tools/hgmcp/svc_slack.py:189`). Local runs therefore see fewer bot messages than platform runs. Any lever touching
   bot posts will look harder locally than it is.

## 1. The literature by failure mode, and whether it applies to Opus 5.5 here

Verdict key: **Applies** (our saved runs show it), **Partial** (only in a stated form), **No** (our probes contradict
it), **Untested**.

| # | Failure mode | What the literature measured | Applies to Opus 5.5 on our harness? Our evidence | How it shows up in our tools |
|---|---|---|---|---|
| 1 | Satisficing, premature stopping | WebArena: GPT-4 called 54.9% of feasible tasks impossible [3]. Deep-search agents "under-search" from overconfidence [20], and stopping calibration is poor [21]. WideSearch: table-level success 5–7% while humans reach about 100%, through incomplete collection [6]. Anthropic: early agents stopped wrongly in both directions [27] | **Partial.** Opus does not give up (X69, X70: every run did every deliverable). It stops *per item* once a plausible answer is in hand: L2 0.45–0.64, and N2 unpointed 4/4 (runs never consulted the board) | A stop answer in the item's own words is found by search, and the run never looks at a second container |
| 2 | Query anchoring on the task's own words | NoLiMa: with minimal lexical overlap, 10 of 12 models fell below 50% of their short-context score at 32K [1]. Anthropic: Claude "needlessly appending `2025`" to queries, and "overly long, specific queries" [26][27] | **Applies, strongly.** Every one of 7 runs searched the item names (§2.3). Deciders with no shared word are walls (L1 T014 75/75; L1a 6/6) | Slack and Gmail queries are built from item names, plus OR-lists of second-order words that vary by run |
| 3 | Self-chosen scope (date, sender, team filters) | Not a named mode in the papers. It is the mechanism behind #2's "appending 2025" [26], and behind BrowseComp-Plus's finding that recall, not reasoning, limits accuracy [5] | **Applies.** 106 of 174 Slack searches in 016 carry `after:`, and the earliest bound differs by run (§2.3). Linear team, label and field filters differ by run (§2.3) | `after:`/`before:` values, `from:` lists, `-from:`/`-subject:` exclusions, Linear `team`/`label`/`fields`/`includeArchived` |
| 4 | Position and recency bias in long lists and contexts | Lost in the middle [2]; context rot [8]; RULER [9]; position effects in agent shopping that prompting cannot remove [17]; MCQ selection bias [18]; LLM rerankers favour newer dates [19] | **No in context; partial in selection.** A decider on a page the run reads is caught (D16 28/30; CD8 read 5/6). Which Gmail ids get fetched does fall with rank in 014 (77% → 35%), but not cleanly in 016 (§2.2) | Newest-first lists plus a fetch budget (`gmail_get_messages_batch` with `full` takes at most 10 ids, R2-P9) |
| 5 | Truncation and summarisation blind spots | Anthropic: 25,000-token tool cap in Claude Code; `concise` formats drop fields [26]. Snippets decide whether pages are opened [16] | **Applies to genre triage and container cuts; not to targeted reads.** Calendar notes opened 0/8; calendar ids fetched in full 0/36 (§2.2). A mail the run replies to is read (RP-SNP) | 100-character snippets, ids-only Gmail search, concise Slack reads, description cut at 448 characters, spilled files |
| 6 | Hits read without their context | Anthropic Contextual Retrieval: chunks stripped of context drive failed retrievals; adding context cut failures by 49%, or 67% with reranking [29]. Decontextualisation [30] | **Applies, strongly.** In 016, search returned replies from 638 distinct threads and runs opened 10 threads; in 014, 180 and 0 (§2.1) | A reply comes back from `slack_search_public_and_private` with `thread_ts`, and `slack_read_thread` is never called |
| 7 | Over-trust of structured status over free text | Knowledge-conflict and RAG-conflict work shows models mishandling disagreeing sources [14][15] | **No.** States are read and weighed once looked at (D6, X37; N2 6/6 with a pointer) | n/a |
| 8 | Failure to reconcile conflicting sources | RAMDocs: best baseline 32.6 exact match [14] | **No, once both sources are read.** About 7 judgement misses in 62 runs (registry K2) | n/a; this is the L2 reach form |
| 9 | Self-verification gaps | Models cannot self-correct reasoning without feedback [12]. MAST's verification category [11]. TheAgentCompany reports faked completion [10] | **No on our probes.** N1 (unverified "done") caught 4/4; 6 write errors in 1,656 | n/a |
| 10 | Context dilution and compaction in long runs | Context rot [8]; Anthropic warns that "overly aggressive compaction can result in the loss of subtle but critical context" [28] | **Untested here.** 14 of 39 T015 runs compacted (registry CP). Normal-tier runs (about 110 calls) rarely get there | Long-Horizon tier only |
| 11 | Sub-agent hand-off loss | MAST: information withholding, task derailment [11]. Sub-agents return 1,000–2,000-token summaries [28]. Cognition on context sharing [31]. Anthropic on vague delegation [27] | **Untested, plausible.** Sub-agents in 49/209 runs; briefs skip calendar mail (registry SA, BANK C1/C11) | A Task tool brief, then a summary |
| 12 | Tool-selection bias | Tool-description edits move usage more than 10× [22]; selection accuracy falls as the tool pool grows [23]; MCP benchmarks fail on unfamiliar tools and long context [24][25] | **Applies, strongly.** About 40 of about 350 tools are used. `trello_get_lists` 0 calls unpointed, `linear_get_project` 0, `gdrive_list_*` 2, `slack_read_thread` 10 against 174 searches (016) | The root of L4, L5, N2 and N3: containers no habitual tool returns |
| 13 | Cross-lingual retrieval | Retrievers favour a query and document in the same language [32] | **Applies, confounded** (L1b 0/6 retrieved; simon_hard 4/4) | Turkish decider against English queries |

Two cross-cutting results matter more than any single mode:
- **Consistency.** τ-bench pass^8 fell to about 25% on retail [4]. Anthropic: token use explains 80% of BrowseComp
  variance [27]; Demystifying evals recommends pass^k [33]. The usable lever is the *spread* of search effort between
  runs, not its mean.
- **Retrieval, not reasoning, separates strong agents.**
  - In failed SWE-bench runs, agents still located the right files in 72–81% [7].
  - BrowseComp-Plus: better retrieval raised accuracy *and* cut search calls [5].
  - Equal Accuracy, Unequal Evidence: what the search surface shows decides whether an agent opens a page [16].

  This is why the reasoning probes N1, N4 and N2 died today.

## 2. Cheap measurements taken today on saved platform runs (016, 014)

These were not in the registry. Small samples; read them as directions, not prices.

### 2.1 Hits read without their thread

- **016:** search hits that are replies (`thread_ts` ≠ `ts`) come from 638 distinct threads; runs called
  `slack_read_thread` on 10 threads in total. Of 59 threads whose hit text contains a question mark, 0 were opened.
  Only 1 hit mentioned the persona.
- **014:** 180 threads, 0 opened.
- **Roots seen with replies** (in channel reads or search): 441 in 016, of which 3 were opened; 126 in 014, none
  opened.

### 2.2 Gmail triage

Gmail search returns ids only (`{"id", "threadId"}`), so a run must spend a fetch to learn anything about a mail.

**Fetch rate by rank in a search result:**

| Task | Ranks 0–9 | 10–24 | 25–49 | 50+ |
|---|---|---|---|---|
| 016 | 27/87 fetched | 4/98 | 11/38 | – |
| 014 | 82/106 | 60/125 | 115/221 | 354/1,010 |

**Fetch rate by kind of mail:**
- Calendar-notification ids fetched in full: 0 of 36 (24 in 016, 12 in 014).
- Google-notification ids fetched in full: 136 of 992 in 014.
- The two bare date sweeps in 016 (run 2: 42 ids; run 6: 38 ids) each fetched 5.

**Query operators, over 59 Gmail queries:**
- `after:` 51, `subject:` 27, `from:` 26, `before:` 18, `in:` 4;
- negative filters: `-subject:` 19, `-from:` 10, `-category:` 1.

**Which streams runs filter out** differs by run:
- 014 run 2: `-from:notifications.google.com -from:me`
- 014 run 5: `-from:comments-noreply@docs.google.com -from:drive-shares-dm-noreply@google.com`
- 014 run 6: `-from:harmonygames.co`
- 014 runs 1, 2 and 4: crash-alert subject lists
- 016 run 3: `-category:promotions`

### 2.3 Self-chosen scope varies run to run (016, 7 runs)

**Search vocabulary** (Slack and Gmail query words, operators removed):
- **Used by all 7 runs:** bumper, ua, banner, end, card, near, miss. These are the item names.
- **Mid band:**
  - 5/7: teaser, montage, icon, streak
  - 4/7: horde, chef, tiktok, creatives
  - 3/7: sizes, gameplay, kid, boss
  - 2/7: unity, video, wide, tall, reel

**Earliest date bound per run** (Slack `after:` or Gmail `after:`):

| Earliest bound | Runs |
|---|---|
| 2025-07-01 | run 3 |
| 2025-08-25 | runs 2, 4 and 5, and precheck_2 |
| 2025-08-31 | runs 1 and 6 |

**Linear `linear_list_issues` filters:**
- team "Zombie Match 3D": 6/7 runs;
- label "Marketing": 7/7;
- team "Art": 1/7 (run 6);
- `includeArchived`: 2/7 (run 3, precheck_2);
- `description` among the requested `fields`: 2–3/7 (runs 4 and 5; run 1's field list is cut in the log).

**Other measurements:**
- **Paging is rare.** `cursor` appears in 31 of 3,120 platform Slack searches (observed_params). In 016, `has_more` was
  true in 26 of 174 searches and the run paged once.
- **Archived channels are common and searchable.** 42 of 111 visible channels are archived in 016, 26 of 80 in 014.
  Search hits include them (233 of 3,257 hits in 016), so the archive filter matters only for runs that read channels
  by listing.
- **Drive results are judged by title.** 81 files surfaced by search or listing in 016, and 6 were opened. In 014, 81
  and 9.

## 3. Seven lever designs

Each design is a placement rule plus a dial whose rate can be read from saved runs before seeding. "Closest rows"
names the registry entries and says how this differs. Kill conditions are stated before any result, in BANK style.

### V1. Vocabulary band: the decider shares one mid-band word and no core word

- **Mechanism.** Query anchoring (#2) has a fixed core (the item names every run searches) and a run-varying tail
  (platforms, formats, descriptors). The decider shares exactly one tail word with the topic and no core word. Only
  runs whose tail includes that word, or that read its container, retrieve it. Once retrieved, it is read (D16).
- **Placement.**
  - A record any search tool indexes: a Slack reply or root, a Gmail subject and body, or a Drive Doc body.
  - It sits in a container read-led runs do not read within their window, so a channel read cannot bypass the dial.
  - It is dated inside every run's date band, so dates do not confound it.
  - It refers to the item by a second-order facet, as colleagues do ("the tiktok cut of the horde one", "the
    unity-only end card").
- **Fair path.** The request mail itself names the facet ("for the unity and tiktok test"), so a careful human
  searches "tiktok". The path is search (1 call), then the thread or open (1). The prompt does not name the facet.
- **Partial dial.** The word's inclusion rate p_w across saved same-shape runs gives a miss rate of about 1 − p_w. On
  016 that means "tiktok" ≈ 0.43, "unity" ≈ 0.71 and "teaser" ≈ 0.29.
- **Pre-seed measurement (free).**
  1. Build the per-run vocabulary matrix from all saved platform runs of the persona and shape.
  2. Replay each run's actual queries, with their bounds and operators, against the planted text (`tools/trap_replay.py`).
  3. Pick words whose replay hit rate is 0.3–0.7 in at least two tasks.
  4. Pick deciders' words from different facets (platform, format, descriptor), and check that their pairwise
     co-inclusion across runs is low.
- **Kill.**
  - Replay hit rate outside 0.2–0.8.
  - The prompt or the request's first line uses the word, which makes it core.
  - Local screen: caught 4/4, or missed 4/4 with the word in 2 or more of the 4 runs' queries.
- **Fairness risk.** Low: a plain keyword search finds the decider, so it is no needle. The word is common (5 or more
  base hits), so it passes the phrase-bridge rule (`ask_overlap_check.py`). The real risk is drift: a new prompt shifts
  the vocabulary. Price at the lower end of the replay interval and re-read the band on the pre-check trajectory.
- **Cluster.** C3, but the failing set follows each run's vocabulary, which differs run to run. The risk is a
  "broad-vocabulary" run (016 runs 3 and 4) catching most V1 traps at once. Measure that with the co-inclusion matrix.
- **Closest rows.**
  - L1 shares no word, so it is a wall.
  - D17 shares a rare word, so it is caught.
  - L7 uses a second spelling of the item word.
  - V1 is the measured middle, and it uses a facet word, not the item word.

### V2. Structured-scope band: Linear team, label, field, archive and sender filters

- **Mechanism.** The same run-level scope variance, in structured parameters. Runs choose `team`, `label`, `fields`
  and `includeArchived` in `linear_list_issues`, `(from:a OR b …)` sender lists in Gmail, and `in:` channel lists in
  Slack, and the choices differ by run (§2.3). A decider placed in a cell of that space that some runs' filters exclude
  is listed only by the others.
- **Placement (016 numbers).**
  - **Team.** An issue in team Art without the Marketing label is listed by about 2/7 runs (run 6's Art listing and
    run 4's unfiltered listing). The same issue *with* the Marketing label is listed by 5/7 or more.
  - **Description field.** A decider in the first 448 characters of a neutral-titled issue's description is seen in
    the list only by the 2–3/7 runs that request `description`. The others must open the issue, and they open about 1
    issue per run.
  - **Sender list.** A Gmail decider from a colleague outside the run's `from:` roster (the cast it saw in Slack) is
    found only by keyword or bare sweeps.
- **Fair path.** The owning team or sender is implied by the work: the art team makes the creatives. A careful human
  lists the Art team's open issues (1 call) and opens the one about the item (1).
- **Partial dial.** Which filter cell holds the decider, from the per-run filter table.
- **Pre-seed measurement (free).** Tabulate the `linear_list_issues` and Gmail `from:` inputs over all saved runs, then
  compute P(the issue or mail appears in any listing result) per placement cell. For the description dial, also
  compute P(`linear_get_issue` on an issue listed without its description).
- **Kill.**
  - The cell's inclusion rate is outside 0.2–0.8 on two tasks.
  - The decider becomes reachable by a cohort call that returns everything (BANK §4 "bulk collapse":
    `linear_list_issues` with no filter and a high limit).
  - Local screen caught 4/4.
- **Fairness risk.**
  - **Medium for the description cell.** D9 (body-only fact, at most 0.06) shows bodies get read when runs open
    issues. Test whether 016's projection habit holds before counting.
  - **Low for the team cell**, if the team is the natural owner.
  - Never place it in a team the persona cannot see.
- **Cluster.** New sub-switches inside C3/C9: "team scope", "projection" and "sender roster". Their correlation with
  V1 is unmeasured, and V1 plus V2 together is the test of it (§4).
- **Closest rows.**
  - CD3 (Linear page 2) and CD4 (archived) are single-flag versions. CD4's `includeArchived` already varies 2/7 here,
    consistent with its price.
  - R1-M9 (exact-sender query misses a delegate forward) was dropped on paper. V2 generalises it to any measured filter
    cell.

### V3. Weak-pointer gateway: a pointer salience dial for zero-call containers

- **Mechanism.** Tool-selection bias (#12) plus per-item satisficing (#1). For a container no habitual tool returns
  (Trello list membership, a Linear project page, a PR conversation, an archived channel, an unnamed DM), the follow
  rate is about 0 unpointed and about 1 with a salient pointer:
  - N2: unpointed 4/4 never consulted the board; pointed 6/6 called `trello_get_lists`.
  - PC: unpointed 1.00, about 0.34 with a PR-centred pointer.
  - LT: unpointed replay 0.83, explicit pointer 0/3.

  The registry treats pointed or unpointed as binary. Pointer salience is a continuous design parameter, and the
  partial band lies between the endpoints.
- **Placement levels**, strongest first:
  - **P3:** a dedicated root post in a channel runs read, naming the container. Measured: about 0 miss.
  - **P2:** an aside inside an item post the runs read ("fyi robert's been moving the held ones around on trello"),
    with no container name.
  - **P1:** the pointer in a reply under a creative post's thread. Claire runs open about 12 such threads per run.
  - **P0:** no pointer. This is a wall, and a needle under D24.
- **Fair path.** The pointer is an ordinary colleague line. Then 1–2 calls to the state (`trello_get_lists`,
  `linear_get_project`, the PR's review comments).
- **Partial dial.** The pointer level, plus whether the run already holds a stop answer for the item.
- **Pre-seed measurement.**
  - **Read rate.** P(the pointer record is read) per level from saved runs: in-post asides are read about 1.0 (D16);
    creative-post threads at the thread-open rate.
  - **Follow rate.** P(the pointer is followed | read): mine saved runs for records that mention another container
    without a link ("on trello", "in the doc", "in linear") and see how often the next calls touch it. Explicit links
    are followed 50/50 (D9), so test unlinked asides only.
- **Kill.**
  - P2 caught 4/4 locally: test P1.
  - P1 missed 4/4 with the pointer read: a wall; grade it, never count it.
  - Follow rate given read is 0.9 or more in the mining: V3 reduces to the read rate and adds nothing.
- **Fairness risk.**
  - P2 and P1 carry an unstated-expectation risk if the aside reads as chatter. Write the aside as material ("the held
    ones").
  - The container's state must be the only record of the decision (AGENTS §6). N2 was built that way.
- **Cluster.** Each container type is its own retrieval switch (Trello, Linear project, PR thread, archived channel).
  This is the bank's only route to several new independent clusters at once. Caveat: "follows pointers" may itself be
  one habit, so measure the co-occurrence across containers.
- **Closest rows.** N2, LT, PC, FC and BC are this design's endpoints. New: the graded middle, with a measured read
  rate times follow rate.

### V4. Date-margin band (a re-parameterisation of L1, flagged as such)

- **Mechanism.** Runs add a run-varying margin before the prompt's time bound: 016 earliest bounds are 07-01 (1 run),
  08-25 (4 runs) and 08-31 (2 runs). L1 puts the decider before every run's bound *and* shares no word, which makes it a
  wall. V4 keeps one core word and dates the decider inside the margin band, so the date is the only filter.
- **Placement and dial.** In 016:
  - a decider dated 2025-08-26 to 08-30 is inside 5/7 runs' windows (miss ≈ 0.29);
  - one dated 2025-08-01 to 08-24 is inside 1/7 (≈ 0.86).

  The rule must be written as standing ("from now on"), as for L1.
- **Fair path.** As L1: a keyword search with a looser bound, or a channel read back one more week.
- **Pre-seed measurement (free).** The distribution of earliest `after:` and `oldest` per saved run, relative to the
  prompt's time words, by task. The margin should be stable across tasks for the band to be priceable.
- **Kill.** The band's inclusion rate is outside 0.2–0.8 on two tasks, or the margin distribution moves with prompt
  wording by more than a week.
- **Fairness risk.** As L1. Its wall form has no saved QC ruling (registry §3 item 4). The partial form is safer
  because most runs catch it.
- **Cluster.** C3 (date scope). Partly independent of V1, since the date margin and the vocabulary come from different
  run decisions. Measure the correlation.
- **Closest rows.** L1. V4 is not a new mechanism; it is listed because it turns the bank's strongest wall into a
  partial at no cost.

### V5. Twin or predecessor container: the decider sits in the second of two near-identical containers

- **Mechanism.** Position bias and first-match satisficing in container selection: agents pick the first or "most
  relevant-looking" option and stop [17][18]; Anthropic's early agents picked higher-ranked sources over better ones
  [27]. When a name search or listing returns two containers for one workstream, runs read one.
- **Placement.**
  - **Twin.** A natural twin pair the persona sees: an archived predecessor channel and its successor (42 of 111
    channels are archived in 016), two Drive folders with the same stem, or two Trello boards.
  - **Decider.** A standing rule by the owner in the less prominent twin, still in force (no later revocation).
- **Fair path.** `slack_channels_list` or a channel search (1 call) shows both. Reading the second is 1–2 calls.
- **Partial dial.** The twin's listing order (name sort), `is_archived`, member count and last activity. Search covers
  archived channels (233 hits in 016), so for Slack the dial bites only read-led runs that choose channels from a
  listing.
- **Pre-seed measurement.**
  - In saved runs, find each channel or folder listing that returned 2 or more containers sharing a name stem with the
    request's topic, then count how many of them the run read.
  - Count natural twin pairs per persona by query before designing.
- **Kill.**
  - Fewer than one natural twin pair per usable persona: DEAD-R.
  - Replay shows both twins read in 70% or more of runs.
  - The successor's own records restate the rule: co-located, so the trap dies.
- **Fairness risk: medium.** A twin can support two fair readings ("which channel did the request mean"; registry X60).
  The predecessor's rule must clearly cover the current work and be by its owner.
- **Cluster.** New ("container choice"), with likely overlap with CD4's archive habit for archived predecessors.
- **Closest rows.**
  - D24 (an unnamed member channel) has no pointer; V5's pointer is the listing itself, plus the name.
  - D8 (look-alike records) were caught once read; V5's look-alike is the container, not the record.

### V6. Relay-stream exclusion: human text inside a machine relay mail

- **Mechanism.** Noisy mailboxes make runs write negative filters, and which streams they drop varies by run (§2.2). A
  human-written decision carried inside a relay mail is excluded by query in some runs and triaged by snippet in the
  rest. Examples: a Google Docs comment notification carrying the comment text, a Drive share notification carrying
  the sharer's note, a Linear "mentioned you" mail.
- **Placement.**
  - **Mailbox.** The persona's inbox, using a relay sender with base supply. Run 5 of 014 filtered
    `comments-noreply@docs.google.com` and `drive-shares-dm-noreply@google.com`, so they exist in Leonard's mailbox.
  - **Clause.** The human clause comes after the relay header, where the real product puts it, and so past the
    100-character snippet.
- **Fair path.** The Doc or issue is one the request points at, and the notification is in the inbox: one get call.
- **Partial dial.** Mailbox noise from the same sender in the window (more noise brings more exclusion), and whether
  the snippet shows the commenter's name.
- **Pre-seed measurement.** Replay each saved mail-led run's Gmail queries against the planted sender and subject to
  get P(excluded by query). Add P(fetched in full | listed) for that sender class (Google-notification ids 136/992 in
  014).
- **Kill.**
  - Fewer than 20 same-sender relay mails for the persona: no camouflage.
  - Replay excludes it in under 20% of runs *and* opens it in over 70%.
  - Local screen caught 4/4.
- **Fairness risk: medium.** Two universes: the Doc read in the live service shows no comment, because there is no
  comments table (R2-Mu5), while a human would see it in the margin. Keep the claim in the comment consistent with the
  Doc, and get a ruling before counting it.
- **Cluster.** C1 (notification genre), with a different switch (query-time exclusion). Expect a strong correlation
  with L3: runs that open notification bodies catch both. It adds loss, not spread.
- **Closest rows.** NC lists invitation bodies, digests, decline notes and out-of-office replies. Relay mail carrying
  human text, and the filter mechanism, are not there.

### V7. Qualifier after the hit: the reversal is the next reply in the thread a search hit came from

- **Mechanism.** Hits read without their context (#6). Search returns a reply that carries the item words and reads
  as final. The owner's next reply in the same thread, with no item words, qualifies or reverses it. The thread's root
  does not name the item, so the D16 death does not apply.
- **Placement.** A thread-rich channel. The root is about something else ("anyone know unity's specs this round?"),
  reply 1 is the hit, and reply 2 is the decider.
- **Fair path.** The hit carries `thread_ts`, so `slack_read_thread` is 1 call. In the Slack UI a human sees "N replies"
  on that thread.
- **Partial dial.** Alone, none: 10 of 638 threads opened, and question-text hits 0 of 59, so the obvious knob (a hit
  that visibly invites an answer) does not work. Partial only when paired with V1: give the qualifier one mid-band word
  so that runs with that word retrieve it directly.
- **Pre-seed measurement.** Thread-open rate given a reply hit, stratified by hit features (item words, author is the
  owner, root age) over all 36 platform runs. The 016 and 014 numbers above are the first two cells.
- **Kill.** The stratum's open rate stays under 0.1 and V1 pairing is not possible: then it is a wall, so grade it and
  never count it.
- **Fairness risk.** Low for reach, since it is 1 call from a record the run holds. But under BANK L2's "dies when
  co-located" rule, it needs the rule refined for search-led shapes: co-located in a thread is not co-located in what
  a search-led run reads.
- **Cluster.** C4 (thread replies), in its search-led form. It likely moves with L5 under one "never opens threads"
  switch.
- **Closest rows.**
  - L2 puts its reversal on a second surface.
  - L5 hides the reply under an old root seen in a channel read.
  - D14 and D16 were caught *because* the reply or its root carried item words.

### Considered and folded or dropped

- **Out-of-roster sender, alone.** Folded into V2. Bare Gmail sweeps fetched only 5 of 42 and 5 of 38 ids, so without
  a shared word it is a wall.
- **Mid-list rank in Gmail results.** Folded into V4: rank in a newest-first list is set by the date. The rank effect
  is real in 014 but not clean in 016.
- **The persona's own sent mail as the decider.** `-from:me` appears in 2 of 6 014 runs, but the catching route is
  keywords (V1), and its materiality needs the persona to own the decision. Low prior.
- **Bot-posted decisions hidden from search by default.** Dead on the platform: platform search returns bot messages
  without `include_bots`. The local server differs (§0 item 6).
- **Lost-in-the-middle inside one large result, decoys, status-against-prose and authority-against-recency.** These
  are reasoning on retrieved text, which Opus 5.5 gets right (D8, D16, X17, X37).
- **Compaction and sub-agent loss.** The literature supports them best [11][27][28][31], but they are registry CP and
  SA. Test them on Long-Horizon carriers, not as new rows.

## 4. Ranking and the two to test first

Expected value is P(the measured rate lands in 0.3–0.7) × P(fair and countable) × repeatability × independence from
existing clusters. These are judgements, not measurements.

| Rank | Lever | P(partial band) | Fair and countable | Repeatable on personas | New independent cluster | Cost to price before seeding |
|---|---|---|---|---|---|---|
| 1 | V1 vocabulary band | high (measured spread) | high | any persona with search-led work | partial (run-specific sets inside C3) | free (replay) |
| 2 | V2 structured-scope band | high (measured spread) | high (team), medium (description) | Linear personas (13/16), any mailbox | yes (team, projection, roster) | free (replay) |
| 3 | V4 date-margin band | high | medium (L1's ruling gap) | 15/16 (as L1) | no (C3) | free |
| 4 | V3 weak-pointer gateway | medium (mid zone unmeasured) | medium | depends on container supply | yes, several | mining, then probes |
| 5 | V5 twin or predecessor container | medium | medium | supply-gated | yes | supply query |
| 6 | V6 relay-stream exclusion | medium in noisy mailboxes | medium (two universes) | limited (noisy mailboxes) | no (C1) | replay |
| 7 | V7 qualifier after the hit | low alone | high | 15/16 | no (C4) | free |

**Test first: V1 and V2, together.**
- **Why these two.**
  - Both rest on scope variance already measured in platform runs.
  - Both can be priced by replay before any seed.
  - Both work on any persona.
  - Testing them together answers the question that decides the whole family: are scope bands on different
    dimensions (search words; Linear team and projection) independent across runs, or does one "thorough run" switch
    catch them all? If they are independent, V4 (dates) follows at no cost. If one switch catches them all, the family
    is one cluster and V3 becomes the priority.
- **Step 1 (free, before seeding).**
  1. Over all 36 saved platform runs, build the per-run vocabulary matrix, the `linear_list_issues` filter table, the
     `after:` margin table and the Gmail `from:` rosters.
  2. Choose 2 V1 words and 2 V2 cells whose replay inclusion is 0.3–0.7 in at least two tasks, and whose pairwise
     co-inclusion is lowest.
  3. Pre-register the kills above.
- **Step 2 (one overlay).**
  - On the 016 carrier (seed `783b62fb`, a copy, never the base database).
  - Arms:
    - 2 V1 arms (Slack replies with a facet word);
    - 2 V2 arms (an Art-team issue without the Marketing label; a neutral-titled ZOM issue whose description decides);
    - one plain-view control each, on control items only (LEVER_REGISTRY §5 carrier rules).
  - Runs and grading: 6 rollouts at C2, with the 8 platform all-fail rows as carrier anchors.
  - The test runs mostly on the platform-measured replay. Local rollouts are only a kill screen, because local tool
    choice differs (FAILURE_PATTERNS P5), and scope habits may differ with it.
- **What success looks like.**
  - Each arm missed in 2–4 of 6 runs.
  - The miss sets of V1 and V2 differ in at least 2 runs.
  - Every miss shows the decider absent from all tool results before the write.

## 5. Sources

1. Modarressi et al., "NoLiMa: Long-Context Evaluation Beyond Literal Matching", ICML 2025.
   https://arxiv.org/abs/2502.05167
2. Liu et al., "Lost in the Middle: How Language Models Use Long Contexts", TACL 2024. https://arxiv.org/abs/2307.03172
3. Zhou et al., "WebArena: A Realistic Web Environment for Building Autonomous Agents", 2023 (GPT-4 judged 54.9% of
   feasible tasks impossible). https://arxiv.org/abs/2307.13854
4. Yao et al., "τ-bench: A Benchmark for Tool-Agent-User Interaction in Real-World Domains", ICLR 2025 (pass^k).
   https://arxiv.org/abs/2406.12045
5. Chen et al., "BrowseComp-Plus: A More Fair and Transparent Evaluation Benchmark of Deep-Research Agent", 2025.
   https://arxiv.org/abs/2508.06600
6. Wong et al., "WideSearch: Benchmarking Agentic Broad Info-Seeking", ICLR 2026. https://arxiv.org/abs/2508.07999
7. Majgaonkar et al., "Understanding Code Agent Behaviour: An Empirical Study of Success and Failure Trajectories", 2025.
   https://arxiv.org/abs/2511.00197
8. Hong, Troynikov and Huber, "Context Rot", Chroma Research, 2025. https://www.trychroma.com/research/context-rot
9. Hsieh et al., "RULER: What's the Real Context Size of Your Long-Context Language Models?", 2024.
   https://arxiv.org/abs/2404.06654
10. Xu et al., "TheAgentCompany: Benchmarking LLM Agents on Consequential Real World Tasks", 2024.
    https://arxiv.org/abs/2412.14161
11. Cemri et al., "Why Do Multi-Agent LLM Systems Fail?" (MAST), NeurIPS 2025. https://arxiv.org/abs/2503.13657
12. Huang et al., "Large Language Models Cannot Self-Correct Reasoning Yet", ICLR 2024. https://arxiv.org/abs/2310.01798
13. Liu et al., "AgentBench: Evaluating LLMs as Agents", ICLR 2024. https://arxiv.org/abs/2308.03688
14. Wang, Prasad, Stengel-Eskin and Bansal, "Retrieval-Augmented Generation with Conflicting Evidence" (RAMDocs), 2025.
    https://arxiv.org/abs/2504.13079
15. Xu et al., "Knowledge Conflicts for LLMs: A Survey", EMNLP 2024. https://arxiv.org/abs/2403.08319
16. "Equal Accuracy, Unequal Evidence: Search APIs as Decision Surfaces for Tool-Using Agents", 2026.
    https://arxiv.org/abs/2607.10198
17. Allouah et al., "What Is Your AI Agent Buying? Evaluation, Biases, Model Dependence, & Emerging Implications for
    Agentic E-Commerce", 2025. https://arxiv.org/abs/2508.02630
18. Zheng et al., "Large Language Models Are Not Robust Multiple Choice Selectors", ICLR 2024.
    https://arxiv.org/abs/2309.03882
19. Fang et al., "Do Large Language Models Favor Recent Content? A Study on Recency Bias in LLM-Based Reranking", 2025.
    https://arxiv.org/abs/2509.11353
20. Over-search and under-search in deep search agents, 2026. https://arxiv.org/abs/2602.03304
21. "The Context Gathering Decision Process: A POMDP Framework for Agentic Search", 2026.
    https://arxiv.org/abs/2605.07042
22. Faghih et al., "Tool Preferences in Agentic LLMs are Unreliable", EMNLP 2025. https://arxiv.org/abs/2505.18135
23. Gan and Sun, "RAG-MCP: Mitigating Prompt Bloat in LLM Tool Selection via Retrieval-Augmented Generation", 2025.
    https://arxiv.org/abs/2505.03275
24. "MCP-Universe: Benchmarking Large Language Models with Real-World Model Context Protocol Servers", 2025.
    https://arxiv.org/abs/2508.14704
25. "MCPMark: A Benchmark for Stress-Testing Realistic and Comprehensive MCP Use", 2025. https://arxiv.org/abs/2509.24002
26. Anthropic Engineering, "Writing effective tools for agents — with agents", 2025 (25,000-token cap, `response_format`,
    "needlessly appending 2025"). https://www.anthropic.com/engineering/writing-tools-for-agents
27. Anthropic Engineering, "How we built our multi-agent research system", 2025 (query habits, source choice, token use
    explaining 80% of variance). https://www.anthropic.com/engineering/multi-agent-research-system
28. Anthropic Engineering, "Effective context engineering for AI agents", 2025 (context rot, metadata as relevance
    signals, compaction loss, 1,000–2,000-token sub-agent summaries).
    https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents
29. Anthropic, "Introducing Contextual Retrieval", 2024. https://www.anthropic.com/news/contextual-retrieval
30. Choi et al., "Decontextualization: Making Sentences Stand-Alone", TACL 2021. https://arxiv.org/abs/2102.05169
31. Cognition (Walden Yan), "Don't Build Multi-Agents", 2025. https://cognition.ai/blog/dont-build-multi-agents
32. Park et al., "Enhancing Multilingual RAG Systems with Debiased Language Preference-Guided Query Fusion", ACL Findings
    2026. https://arxiv.org/abs/2601.02956
33. Anthropic Engineering, "Demystifying evals for AI agents", 2026.
    https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents
34. Wu et al., "WebWalker: Benchmarking LLMs in Web Traversal", ACL 2025. https://arxiv.org/abs/2501.07572
35. Mialon et al., "GAIA: A Benchmark for General AI Assistants", 2023. https://arxiv.org/abs/2311.12983
36. Wei et al., "BrowseComp: A Simple Yet Challenging Benchmark for Browsing Agents", 2025.
    https://arxiv.org/abs/2504.12516

Source caveats:
- Some figures come from abstracts or secondary summaries, not full-text reads: WebWalker's 37.5%, the BrowseComp-Plus
  per-model numbers, and TheAgentCompany's "renaming users".
- [16], [20], [21] and [32] are 2026 preprints. They are cited for direction, not numbers.
- AgentBench [13], GAIA [35], BrowseComp [36] and WebWalker [34] are background only.
