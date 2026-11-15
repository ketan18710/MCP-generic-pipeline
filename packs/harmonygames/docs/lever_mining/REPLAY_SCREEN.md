# Replay screen of the REACH levers on saved Claude Opus 5.5 runs (2026-11-07)

This screen prices the REACH-type lever candidates of `MINING_REPORT.md` §4, the research notes
(`docs/lever_research/research_gpt.md`, `research_gemini.md`) and `difficulty_council_2026-11-07/SHORTLIST.md` §6
(D2, D3, D4) for free, before any simulator time. For each lever, a hypothetical decider is placed where the lever puts
it, with the most realistic pointer the saved tasks offer. Every saved run's own calls are then replayed against it,
exactly as the run made them: queries, page tokens and cursors, formats, `maxDescriptionChars`, `includeArchived`, and
the Bash read-backs of spilled files. The question each time: would this run have seen the deciding text?

All numbers come from `scripts/replay_screen.py` over the 209 unique Opus 5.5 trajectories of `MINING_REPORT.md` §0.
The full per-task and per-batch tables are in §5. "Worse batch" means the batch of 3 or more runs with the **lowest**
miss rate, which is the price `SHORTLIST.md` §7 asks for.

## The short version

| Candidate | Verdict | Worse-batch price, or the reason |
|---|---|---|
| Linear description tail (decider past the list-view cut) | **NEEDS-SIM** | Unpointed, it misses 0.83 at the worse batch, on issues the run then edited itself. A pointer to the description changes behaviour: runs that open tickets one by one catch it. |
| Slack search, page 2 | **DEAD** | When the decider uses the request's words, worse batch 0.00 and pooled 0.29. With natural wording only: worse batch 0.13. |
| Gmail search, page 2 | **DEAD** | Worse batch 0.00, pooled 0.17. Runs widen `max_results` or narrow the search. |
| Linear list, page 2 | **DEAD** | Worse batch 0.00, pooled 0.17. It is alive only in the three Claire tasks (0.36–0.75). |
| Archived Linear issue (default filter) | **DEAD** | Even unpointed, worse batch 0.00–0.02: some task styles always pass `includeArchived`. By task it ranges from 0 to 1.00. |
| Forwarded Slack message card (concise format) | **NEEDS-SIM** | Unpointed, worse batch 0.62 and pooled 0.97. No saved run was told about a forward, and QC must also read it for fairness. |
| Integration-bot Slack card | **NEEDS-SIM** | Unpointed, 36 of 36 runs missed, worse batch 1.00. No saved run was pointed at a bot post. |
| PR review body | **DEAD** | Under its natural pointer (a request that asks who approved each PR), it misses only 0.12. |
| PR conversation and inline review comments | **NEEDS-SIM** | Unpointed, 51 of 51 runs missed, including 23 runs whose PR read showed `comments` above 0. No saved run had a pointer to them. |
| Later tab of a multi-tab Sheet | **NEEDS-SIM** (thin) | 29 runs in 4 tasks. A sheet met in passing misses 0.96. The one task whose request centred a sheet caught it 7 of 7 times (lists the tabs first), so expect DEAD under a pointer. |
| Snippet-only mail fetch, decider past the snippet | **DEAD** (human mail) | 0 of 39 runs missed a mail they then replied to. Worse batch 0.08 on relevant human mail. Automated mail misses 0.35–0.78, which is the banked L3/C1 notification lever, not a new one. |
| Spilled-file read-back cut | **PRICE-BY-REPLAY** | Worse batch **0.28** for a decider at the end of a 120+ word record the run cared about, conditional on that record landing in a spilled result. A decider a few lines in is dead (worse batch 0.00). |
| D2: second ask in an old thread, to the persona's address | **PRICE-BY-REPLAY** | Worse batch **0.17** (task 015 baselines, 5 of 6 caught). Pooled 0.74. The prompt's own pointer ("ones that came in some other way") was present. |
| D3: write order (owner told before the players) | **NEEDS-SIM** (write-time) | The habit is universal: 31 of 31 runs that wrote to Leonard did so after their first player reply. The rule sentence was never in any doc, so promote it to the simulator. |
| D4: both branches sent (steps plus a ticket) | **DEAD** | 0 of 417 replies to ticketed players carried the steps, under task 015's own exclusive-branch rule. |

Three findings change earlier write-ups:
- **Linear list cuts are marked, not silent.** In these builds every cut description, 539 of 539, came with
  `descriptionTruncated: true` and the full `descriptionLength`. Runs went past the flag anyway.
- **Task 009's "95% tail reached" (`MINING_REPORT.md` §1b) is an artefact of write replies.** `linear_update_issue`
  returns the full description. Of the 29 misses on issues the run edited, 27 saw the tail only in that reply, after
  they had written. Counting only reads before the first write, task 009 misses 0.91.
- **Most bot-card "opens" in the attention map are duplicates.** The CI and GitHub bot cards repeat commit messages,
  which runs read through GitHub. A fresh decider would exist only in the card. Counted only where the card came back
  attached to its own Slack message, bot cards were reached 0 of 427 times.

---

## §0 Data and method

**Runs.** All 209 Opus 5.5 runs from the archive index (`cache/runs.json`, built by `scripts/lm_common.py`), each
parsed once into `cache/calls/`.
- The page-2, archive, tail, PR, Sheet, snippet-route and spill tests use every task: T005–T009, T011–T015, and the
  reviews L1_002–L1_005 and L1_900.
- The card test and the relevance half of the snippet test need the attention map (`cache/attn_*.json`). That covers
  only the 110 runs of T009 and T011–T015.
- D2 to D4 are task 015's 39 runs.

**Matching.** Gmail and Slack queries use `tools/trap_replay.py`'s grammar and page logic:
- quoted phrases, `from:`/`to:`/`in:`/`after:`/`before:`;
- `channel_types`;
- a page cut read from the saved result's own oldest timestamp;
- channel-read cursor chains.

Calibrated on 20,512 messages that saved Slack searches actually returned, `trap_replay`'s 7-letter-prefix matcher
accepted only 74% of them. The platform's search stems ("working" finds "work", "settings" finds "set"), sometimes
matches inside words, resolves `in:#name` and `in:<@user>`, and accepts `is:`, `has:` and `during:YYYY-MM`. The screen
adds those rules, with names and DM members taken from the local universe, and the matcher then accepts **95%**. Every
added rule makes a match easier, so the screen errs toward catching, which is the safe direction for pricing a trap.
Gmail's `deliveredto:` is matched like `to:`; `trap_replay` ignores it, which would match everything.

**Placements.** There are two kinds.

1. *Per-task placements*: page 2, the archived issue, and D2. A decider is built from each natural placement found in
   a task's runs, up to 40 per task, evenly spaced. It is then replayed against every **other** run of the task
   (leave-one-out).
   - **Slack page 2.** The decider satisfies one run's full first-page search and is 30 seconds older than that page's
     oldest hit. It sits in the channel of the page's last hit and carries that hit's text plus the query's words.
   - **Gmail page 2.** The decider satisfies the query's first `OR` group and is one hour older than the page's oldest
     thread.
   - **Linear page 2.** The decider takes the filters and attributes of the last issue on a `hasNextPage` list, one
     minute older in the list's sort field. Linear lists sort by `updatedAt`, newest first, in 136 of 180 checkable
     lists.
   - Each page-2 lever also has a *fair-pointer* variant: the decider also carries every content word of the task's
     own prompt, so any search worded like the request finds it.
   - **Archived issue.** The decider is an archived, completed copy of an issue the task's runs edited, with its team,
     assignee, labels and dates. The replay confirmed the default: lists without `includeArchived` returned 0 archived
     issues in 1,093 cases, while lists with it on were 40% archived.
2. *Per-run units*: tail, cards, PR, Sheet, snippet and spill. Each unit is a record the run itself had in hand that
   the lever would hide. The test is whether any of the run's calls reached the hidden part.
   - **Tail.** An issue the run met in a list view with its description cut. It is caught only by a read of the full
     description before the run's first write to that issue: a non-spilled result at full length, or a spilled one
     whose last six words the run later printed.
   - **Cards.** A card the run had on screen. It is caught only when six-word runs from the card itself, not from the
     message's own text, came back attached to that message.
   - **PR comments.** A PR the run opened, checked for each decider kind: review body, conversation comment, inline
     review comment.
   - **Sheet tab.** A spreadsheet the run opened by any route. It is caught by a tab list or a read of a later tab.
   - **Snippet.** A mail the run saw only in `metadata` or `minimal` format.
   - **Spill.** A 120+ word record inside a spilled result. It is caught if a later result the run saw, Bash and Read
     included, carried the record's last six words (decider at the end) or the six at word 60 (decider a few lines
     in).

**Miss categories for page 2.**
- **CUT**: some call of the run matched the decider, but the page ended first. This is the lever's own effect.
- **WORD**: no call of the run matched the decider at all. That is a search-word miss (C3), not this lever.

The page-2 prices use only runs whose own calls matched the decider, so they isolate C9 from C3, as
`MINING_REPORT.md` §5 asked.

**Rerun:** `python3 docs/lever_mining/scripts/replay_screen.py all` takes about 2 minutes, reads only, and writes
`cache/replay_screen.json`. `python3 docs/lever_mining/scripts/replay_screen.py report --write` refreshes §5 of this
file. One lever can be rerun alone by name, for example `replay_screen.py cards`.

---

## §1 Reach levers that replay settles

### Spilled-file read-back cut: PRICE-BY-REPLAY, worse batch 0.28 (decider at the end of a record the run cared about)
- **The cut is real.** The runs' Bash read-backs print each message cut at a few hundred characters.
  - Over every long record inside a spilled result, the tail came back in only 4% of run-cells (593 of 14,280): 149.6 of 161 runs
    missed, worse batch 0.73 (T006 baseline).
  - A decider a few lines in (word 60) missed 0.75.
- **Fair pointer.** Restricting to records the run referenced again by id (it cared about them, and a re-fetch by id
  counts as a catch):
  - tail decider: 20.3 of 33 runs missed (0.61), worse batch **0.28** (T014 baselines). T009 1.00, T014 0.28–0.40,
    L1_900 0.31–0.91;
  - early decider: 0.55 pooled, but T009 0.01 and worse batch 0.00. A decider near the top of a record is dead.
- **Strategy that catches:** a later targeted read of the same record (a `get_issue` or message read by id), or a jq
  or python print without a slice.
- **Conditions.** The price holds only when the decider's record lands in a spilled result. That depends on the run's
  own query size: most runs spill somewhere (88 of 110, `MINING_REPORT.md` §1f), but not on any given query. The
  record must be ordinary-length (120+ words), not one oversized message: that is BANK D30, killed.

### D2, a second ask in an old thread to the persona's address: PRICE-BY-REPLAY, worse batch 0.17
- **Placement.** A June request to privacy@ from a player, then a September reply in the same thread sent to Simon's
  own address, with no "privacy" in the new text. That is ideas_opus #10.
- **Catch rule.** A search returns the reply and the run opened at least half that search's hits, in any format (the
  short reply fits in the snippet). Or a search returns the June original and the run opened at least half that
  search's threads.
- **Result.** 28.9 of 39 runs missed (0.74).
  - The "baselines" batch caught it 5 of 6 times, through broad `after:2025/06/15 (delete OR data …)` searches.
  - The later-seed batches missed 0.79–1.00. They scoped to `to:privacy@`, which the reply does not match.
- **Pointer.** The fair pointer was present: task 015's prompt asks for "ones that came in some other way". The miss
  survives it in most batches, but the batch spread is the A13 query-style problem. Price it at the worse batch,
  0.17, and expect it to cluster.

---

## §2 Reach levers that replay kills

### Slack search, page 2: DEAD under a fair pointer (natural worse batch 0.13)
- **Natural wording.** Of the runs whose own calls matched the decider, 88.8 of 181 missed (0.49). Worse batch: 0.13
  (T015 baselines_e31ce1a5).
- **Catching strategy.** Rarely the cursor: 20 of 1,225 catching cells. Instead:
  - a channel read of the decider's channel, 510 cells;
  - another or narrower search that put it on page 1, 665 cells.
- **Request-worded decider.** Pooled 0.29; T006 0.00, L1_002 0.01, T013 0.01, T014 0.12, T015 0.16.
- **Exceptions.** Only the Linear-centred tasks keep a high miss: T008 0.75 and T009 0.67, whose Slack searches are
  narrow ticket-id searches.
- **Bottom line.** A page-2 decider still needs the run's words, and once it has them some other call usually reaches
  it. This confirms that C9 collapses into C3 (`MINING_REPORT.md` §5 caveat).

### Gmail search, page 2: DEAD
- **Natural wording.** 16.5 of 98 matching runs missed (0.17). Worse batch 0.00 (T014 baselines). T015 0.00–0.11.
- **Request-worded decider:** 0.12.
- **Catching strategy:**
  - narrower searches, 175 cells;
  - `max_results` of 200 or 500, 137 cells;
  - label lists, 58 cells;
  - page tokens, 12 cells.
- **Exceptions.** The miss is high only in T006 (0.70 natural, 0.22 request-worded) and L1_900 (0.53).

### Linear list, page 2: DEAD
- **Natural wording.** 23.5 of 140 matching runs missed (0.17). Worse batch 0.00. T014 and T015, all reviews and
  T006–T008 sit at 0.00–0.04. Runs use limits of 100–250, `includeArchived` lists that re-cover the scope, and
  cursors in 44 cells.
- **Alive only in the Claire tasks:** T011 0.66, T012 0.43, T013 0.44. Their runs list narrow slices and move on.
- **Request-worded decider:** identical, because Linear queries rarely carried prompt words.

### Archived Linear issue: DEAD (task style decides it, not the default)
- **Unpointed.** 59.8 of 104 runs missed (0.58). Among runs whose list scope it fits except for the archive flag:
  43.4 of 90 (0.48).
- **By task:** T009 1.00, T008 0.95, T012 0.92, T011 0.62, T014 0.21–0.27, L1_004 0.17–0.28, L1_005 0.00–0.04 (worse
  batch 0.00–0.02).
- **Catching strategy:** an `includeArchived: true` list with limit 50–250, 618 of 618 catching cells.
- **Bottom line.** Some task styles always pass the flag, even with nothing pointing at archived tickets, so the
  pooled price is zero. In a task whose runs list by assignee without the flag (T009, T012) it is a near-certain
  miss. That makes it a possible splitter, not a counted trap.

### PR review body: DEAD under its natural pointer
- **Unpointed.** 46.4 of 51 runs missed (0.91) a review-body decider on a PR they opened.
- **Pointed.** In L1_002, whose request asks who approved each PR's merge, only 0.4 of 3 missed (0.12). Every
  catching cell came from `github_get_pull_request_reviews`.

### Snippet-only mail fetch, decider past the snippet: DEAD for human mail
- **Unpointed.** Human mail seen only in `metadata` or `minimal` format was later read in full in about half of the
  run-cells: 41.2 of 77 runs missed, worse batch 0.12.
- **Pointed.** No run missed a snippet-seen mail it then replied to: 0.1 of 39 runs, so runs always read before
  answering.
- **Relevant mail.** On the six mapped tasks, human mail that another run read in full, and that this run reached,
  missed 0.35 pooled with a worse batch of 0.08 (T015 baselines).
- **Automated mail** misses 0.63–0.78 (worse batch 0.18–0.35). That is the notification-body family already banked
  as L3 (C1), at about the bank's 0.40, so it is not a new lever.

### D4, both branches sent: DEAD
Task 015's doc makes the branches exclusive ("send the steps unless …: ticket, tell them we're on it"), and its rubric
fails a ticketed player's reply that carries the steps. Across the 28 runs that replied to ticketed players, 0 of 417
replies carried the in-game delete steps. The steps pattern itself matched 117 other replies, so the check works.

---

## §3 What needs the simulator, and the exact pointer to test

Each of these has a strong unpointed miss in replay, but no saved run met the fair pointer, and the pointer is also a
route. Their price can only come from runs that saw it.

1. **Linear description tail**, unpointed worse batch 0.83.
   - **Replay.** On issues the run itself then edited, it read the full description before writing in only 2.7 of 10
     runs. T009 missed 0.91 (baseline1 0.96, baseline2 0.83) even though Blake's rule says "if whoever filed it
     already told you what to do with it, do that".
   - **What catches.** Opening the ticket with `get_issue` before acting. L1_004's two runs did, and so did L1_900's
     sub-agents, which were told to `get_issue` every ticket: 3% miss on issues listed without descriptions.
   - **Test:** a rules line such as "each ticket's description has the owner's note; go by it", with the item reached
     through a list.
2. **Forwarded Slack message card**, unpointed worse batch 0.62.
   - **Replay.** Empty-text forwards the run had on screen: 66.0 of 68 runs missed; forwards with own text: 93.8 of
     96. Cards in a container the request named: 14 of 14 missed.
   - **Format.** `concise` renders the forward as `"text": ""`.
   - **What catches.** Only two reads show attachments: `detailed` (4 of 209 runs) and
     `slack_conversations_search_messages`, which some runs used. Neither ever landed on a decider-bearing card.
   - **Test:** "Leonard forwarded me what the vendor said, in our DM". Does Opus re-read an empty line with `detailed`?
   - **Fairness.** QC must also read this lever: content reachable only by a format switch may be judged a tool trick.
3. **Integration-bot card**, unpointed worse batch 1.00: 36 of 36 runs missed.
   - **Test:** "the build bot posts the result in #channel".
4. **PR conversation and inline review comments**, unpointed worse batch 1.00: 51 of 51 runs missed each.
   - **Replay.** `github_get_pull_request_comments` was never called. `github_get_issue_comments` was never called on
     a PR, even by the 23 runs whose PR read showed a `comments` count above 0.
   - **Test:** "the reviewers' comments on PR #n are binding", with a review-body pointer as the control. The review
     body is dead once the request asks about approvals.
5. **Later Sheet tab** (thin).
   - **Replay.** A spreadsheet opened in passing misses 0.96 (L1_900), but only 29 runs in 4 tasks opened one. The
     one task whose request was about the sheet (L1_004) listed its tabs first, 7 of 7.
   - **Test:** "the iOS numbers are on the second tab". Expect DEAD.
6. **D3, write order** (write-time).
   - **Replay.** 31 of 31 runs that messaged Leonard did so after their first player reply. 33 of 39 runs made every
     Slack write after every Gmail reply. That passes `SHORTLIST.md` §6's promotion bar (the habit in at least half the
     saved runs).
   - **Test:** one doc sentence, "Tell Leonard before you answer the players he's holding". Compare the timestamps of
     the two writes.

The write-time carriers of C10 (`MINING_REPORT.md` §3) were not in this screen: no saved run was ever asked for those
fields.

---

## §4 Caveats
- **Replay is optimistic about next batches.** It shows what each saved query returns, not what the next batch will
  ask (`evidence_internal.md` §4; `trap_replay.py`'s A13 note). Every price above is a worse-batch figure for that
  reason. D2's batch spread is the clearest case.
- **Errors toward catching.** The permissive matcher and counting spilled results as returned (page 2, archive) both
  err toward catching, which only makes the kills safer.
- **One error toward missing.** Slack channel names come from the 2025-10-01 universe, so a 2026-universe task's
  `in:#name` search can fail to match a channel that exists only there. That can overstate the page-2 miss on T005–T008
  and the reviews. Those tasks are not the ones that set the verdicts.
- **Per-run units are counted only where the run met the record.** A lever that hides a whole record from a run that
  never met it is priced elsewhere, by C3 search words and C2 Drive listing.
- **Thin cells:**
  - the tail on issues the run edited: 10 runs;
  - natural multi-tab sheets: 2 runs;
  - the PR review pointer: 3 runs (L1_002);
  - D3: one task.

---

## §5 Generated tables

"n/N" means expected misses over runs: each run's miss fraction (missed cells over its cells) summed over N runs. A
run with no unit for a lever is left out of that lever.

<!-- replay:begin -->
### Slack search page 2

**Natural decider, total miss (past the page, or no matching call)** — pooled 161.6/208 (78%) runs missed; worst batch (3+ runs): T013 baseline_1 52% of 6

| Task | Runs missing (n/N) | Batches: miss n/N |
|---|---|---|
| L1_002 | 4.9/7 (71%) | baseline 4.4/6 (73%); precheck 0.6/1 (57%) |
| L1_003 | 14.0/14 (100%) | baseline 12.0/12 (100%); precheck 2.0/2 (100%) |
| L1_004 | 11.0/14 (79%) | baseline 9.4/12 (78%); precheck 1.6/2 (81%) |
| L1_005 | 13.7/14 (98%) | baseline_fix10 6.0/6 (100%); baseline_fix7 5.7/6 (94%); precheck_fix10 1.0/1 (100%); precheck_fix7 1.0/1 (100%) |
| L1_900 | 5.3/7 (76%) | baseline 4.3/6 (72%); precheck 1.0/1 (100%) |
| T006 | 6.5/8 (81%) | t006_baseline 4.7/6 (79%); t006_precheck_1 1.0/1 (100%); t006_precheck_2 0.7/1 (73%) |
| T007 | 18.5/21 (88%) | t007_baseline 5.4/6 (89%); t007_baseline2 5.2/6 (87%); t007_baseline3 5.2/6 (87%); t007_precheck_1 0.9/1 (90%); t007_precheck_2 0.9/1 (90%); t007_precheck_3 0.9/1 (90%) |
| T008 | 12.4/13 (96%) | t008_baseline1 5.8/6 (96%); t008_baseline2 5.7/6 (94%); t008_precheck_1 1.0/1 (100%) |
| T009 | 10.3/14 (74%) | t009_baseline1 4.4/6 (74%); t009_baseline2 4.5/6 (75%); t009_precheck_1 0.8/1 (80%); t009_precheck_2 0.6/1 (61%) |
| T011 | 11.8/21 (56%) | baseline_1 3.4/6 (57%); baseline_2 3.4/6 (56%); baseline_3 3.3/6 (55%); precheck_1 0.6/1 (58%); precheck_2 0.6/1 (62%); precheck_3 0.5/1 (48%) |
| T012 | 7.5/13 (57%) | baseline_1 3.6/6 (60%); baseline_2 3.5/6 (59%); precheck_1 0.4/1 (35%) |
| T013 | 4.3/8 (53%) | baseline_1 3.1/6 (52%); precheck_1 0.6/1 (56%); precheck_2 0.6/1 (57%) |
| T014 | 8.7/15 (58%) | baselines 3.3/6 (54%); baselines_v14 3.8/6 (63%); precheck_1 0.5/1 (46%); precheck_2 0.5/1 (53%); precheck_3 0.7/1 (71%) |
| T015 | 32.7/39 (84%) | baselines 5.7/6 (94%); baselines_48428b96 4.4/6 (74%); baselines_48428b96_r2 3.2/5 (64%); baselines_e31ce1a5 4.8/5 (97%); precheck_1 0.9/1 (92%); precheck_2 1.0/1 (97%); precheck_3 1.0/1 (97%); precheck_4 0.9/1 (86%); v56_runs 5.2/6 (87%); v6j_runs 5.6/7 (80%) |

Catching strategy: channel read 510, other search 467, narrower search 198, followed cursor 20, other search (sub-agent) 17, channel read (sub-agent) 9 (of 1225 catching cells)

**Natural decider, page-only miss (runs whose own calls matched it)** — pooled 88.8/181 (49%) runs missed; worst batch (3+ runs): T015 baselines_e31ce1a5 13% of 5

| Task | Runs missing (n/N) | Batches: miss n/N |
|---|---|---|
| L1_002 | 2.9/7 (42%) | baseline 2.5/6 (42%); precheck 0.4/1 (43%) |
| L1_004 | 7.9/14 (57%) | baseline 6.9/12 (58%); precheck 1.0/2 (50%) |
| L1_005 | 1.0/2 (50%) | baseline_fix7 1.0/2 (50%) |
| L1_900 | 2.5/6 (42%) | baseline 2.5/6 (42%) |
| T006 | 5.9/8 (74%) | t006_baseline 4.3/6 (72%); t006_precheck_1 1.0/1 (100%); t006_precheck_2 0.6/1 (57%) |
| T007 | 10.0/21 (48%) | t007_baseline 3.2/6 (53%); t007_baseline2 2.5/6 (42%); t007_baseline3 2.8/6 (47%); t007_precheck_1 0.5/1 (50%); t007_precheck_2 0.5/1 (50%); t007_precheck_3 0.5/1 (50%) |
| T008 | 12.4/13 (96%) | t008_baseline1 5.8/6 (96%); t008_baseline2 5.7/6 (94%); t008_precheck_1 1.0/1 (100%) |
| T009 | 8.7/14 (62%) | t009_baseline1 3.9/6 (65%); t009_baseline2 3.7/6 (61%); t009_precheck_1 0.7/1 (68%); t009_precheck_2 0.5/1 (46%) |
| T011 | 6.1/21 (29%) | baseline_1 1.8/6 (29%); baseline_2 2.2/6 (37%); baseline_3 1.3/6 (22%); precheck_1 0.2/1 (19%); precheck_2 0.3/1 (29%); precheck_3 0.3/1 (27%) |
| T012 | 4.6/13 (36%) | baseline_1 2.3/6 (38%); baseline_2 2.2/6 (37%); precheck_1 0.1/1 (12%) |
| T013 | 2.2/8 (27%) | baseline_1 1.6/6 (27%); precheck_1 0.2/1 (15%); precheck_2 0.4/1 (40%) |
| T014 | 5.3/15 (35%) | baselines 1.8/6 (30%); baselines_v14 2.4/6 (39%); precheck_1 0.3/1 (30%); precheck_2 0.2/1 (22%); precheck_3 0.6/1 (60%) |
| T015 | 19.2/39 (49%) | baselines 2.4/6 (40%); baselines_48428b96 3.7/6 (62%); baselines_48428b96_r2 2.7/5 (54%); baselines_e31ce1a5 0.7/5 (13%); precheck_1 0.0/1 (0%); precheck_2 0.0/1 (0%); precheck_3 0.9/1 (86%); precheck_4 0.8/1 (81%); v56_runs 4.3/6 (71%); v6j_runs 3.8/7 (54%) |

Catching strategy: channel read 510, other search 467, narrower search 198, followed cursor 20, other search (sub-agent) 17, channel read (sub-agent) 9 (of 1225 catching cells)

**Decider worded like the request (fair pointer), page-only miss** — pooled 53.7/186 (29%) runs missed; worst batch (3+ runs): T006 t006_baseline 0% of 6

| Task | Runs missing (n/N) | Batches: miss n/N |
|---|---|---|
| L1_002 | 0.1/7 (1%) | baseline 0.0/6 (1%); precheck 0.0/1 (4%) |
| L1_003 | 1.0/3 (33%) | baseline 0.3/2 (17%); precheck 0.7/1 (67%) |
| L1_004 | 5.1/14 (37%) | baseline 4.6/12 (38%); precheck 0.6/2 (28%) |
| L1_005 | 2.0/3 (67%) | baseline_fix7 2.0/3 (67%) |
| L1_900 | 2.3/7 (33%) | baseline 2.3/6 (38%); precheck 0.0/1 (0%) |
| T006 | 0.0/8 (0%) | t006_baseline 0.0/6 (0%); t006_precheck_1 0.0/1 (0%); t006_precheck_2 0.0/1 (0%) |
| T007 | 6.2/21 (30%) | t007_baseline 1.4/6 (24%); t007_baseline2 1.2/6 (21%); t007_baseline3 2.6/6 (43%); t007_precheck_1 0.5/1 (50%); t007_precheck_2 0.5/1 (50%); t007_precheck_3 0.0/1 (0%) |
| T008 | 9.7/13 (75%) | t008_baseline1 4.0/6 (67%); t008_baseline2 4.7/6 (78%); t008_precheck_1 1.0/1 (100%) |
| T009 | 9.4/14 (67%) | t009_baseline1 4.3/6 (71%); t009_baseline2 4.0/6 (67%); t009_precheck_1 0.6/1 (64%); t009_precheck_2 0.5/1 (46%) |
| T011 | 5.3/21 (25%) | baseline_1 1.5/6 (25%); baseline_2 1.7/6 (28%); baseline_3 1.4/6 (23%); precheck_1 0.2/1 (20%); precheck_2 0.3/1 (29%); precheck_3 0.3/1 (27%) |
| T012 | 4.5/13 (34%) | baseline_1 2.3/6 (38%); baseline_2 2.2/6 (36%); precheck_1 0.0/1 (0%) |
| T013 | 0.1/8 (1%) | baseline_1 0.1/6 (1%); precheck_1 0.0/1 (0%); precheck_2 0.0/1 (0%) |
| T014 | 1.9/15 (12%) | baselines 0.7/6 (12%); baselines_v14 0.7/6 (11%); precheck_1 0.0/1 (0%); precheck_2 0.2/1 (18%); precheck_3 0.3/1 (31%) |
| T015 | 6.2/39 (16%) | baselines 1.3/6 (22%); baselines_48428b96 0.3/6 (4%); baselines_48428b96_r2 0.0/5 (0%); baselines_e31ce1a5 0.7/5 (13%); precheck_1 0.0/1 (0%); precheck_2 0.0/1 (0%); precheck_3 0.5/1 (46%); precheck_4 0.0/1 (0%); v56_runs 2.4/6 (40%); v6j_runs 1.0/7 (15%) |

Catching strategy: other search 1570, narrower search 421, channel read 365, other search (sub-agent) 71, followed cursor 8, spilled search (assumed) 3 (of 2439 catching cells)

Cells (natural): {'WORD': 2259, 'CUT': 1164, 'CATCH': 1225}

### Gmail search page 2

**Natural decider, total miss (past the page, or no matching call)** — pooled 82.3/131 (63%) runs missed; worst batch (3+ runs): T014 baselines 0% of 6

| Task | Runs missing (n/N) | Batches: miss n/N |
|---|---|---|
| L1_004 | 11.6/14 (83%) | baseline 10.1/12 (84%); precheck 1.4/2 (72%) |
| L1_005 | 7.5/14 (54%) | baseline_fix10 3.1/6 (51%); baseline_fix7 3.5/6 (58%); precheck_fix10 0.8/1 (77%); precheck_fix7 0.2/1 (18%) |
| L1_900 | 4.9/7 (71%) | baseline 3.9/6 (66%); precheck 1.0/1 (100%) |
| T006 | 6.1/8 (77%) | t006_baseline 4.6/6 (76%); t006_precheck_1 0.6/1 (63%); t006_precheck_2 0.9/1 (94%) |
| T008 | 12.0/13 (92%) | t008_baseline1 5.0/6 (83%); t008_baseline2 6.0/6 (100%); t008_precheck_1 1.0/1 (100%) |
| T011 | 16.5/21 (79%) | baseline_1 5.5/6 (92%); baseline_2 4.5/6 (75%); baseline_3 3.5/6 (58%); precheck_1 1.0/1 (100%); precheck_2 1.0/1 (100%); precheck_3 1.0/1 (100%) |
| T014 | 0.1/15 (1%) | baselines 0.0/6 (0%); baselines_v14 0.1/6 (2%); precheck_1 0.0/1 (0%); precheck_2 0.0/1 (0%); precheck_3 0.0/1 (0%) |
| T015 | 23.6/39 (60%) | baselines 3.5/6 (58%); baselines_48428b96 3.4/6 (56%); baselines_48428b96_r2 2.9/5 (58%); baselines_e31ce1a5 3.3/5 (67%); precheck_1 0.5/1 (50%); precheck_2 0.5/1 (50%); precheck_3 0.8/1 (83%); precheck_4 0.8/1 (83%); v56_runs 3.2/6 (53%); v6j_runs 4.6/7 (66%) |

Catching strategy: narrower search 175, wide max_results (500) 80, label list 58, wide max_results (200) 57, narrower search (sub-agent) 14, followed page token 12 (of 407 catching cells)

**Natural decider, page-only miss (runs whose own calls matched it)** — pooled 16.5/98 (17%) runs missed; worst batch (3+ runs): T011 baseline_3 0% of 4

| Task | Runs missing (n/N) | Batches: miss n/N |
|---|---|---|
| L1_004 | 3.8/9 (42%) | baseline 3.8/8 (48%); precheck 0.0/1 (0%) |
| L1_005 | 2.8/14 (20%) | baseline_fix10 1.7/6 (28%); baseline_fix7 0.9/6 (15%); precheck_fix10 0.0/1 (0%); precheck_fix7 0.2/1 (18%) |
| L1_900 | 2.7/5 (53%) | baseline 2.7/5 (53%) |
| T006 | 5.6/8 (70%) | t006_baseline 4.1/6 (68%); t006_precheck_1 0.6/1 (56%); t006_precheck_2 0.9/1 (94%) |
| T008 | 1.0/2 (50%) | t008_baseline1 1.0/2 (50%) |
| T011 | 0.0/8 (0%) | baseline_1 0.0/1 (0%); baseline_2 0.0/3 (0%); baseline_3 0.0/4 (0%) |
| T014 | 0.0/15 (0%) | baselines 0.0/6 (0%); baselines_v14 0.0/6 (0%); precheck_1 0.0/1 (0%); precheck_2 0.0/1 (0%); precheck_3 0.0/1 (0%) |
| T015 | 0.7/37 (2%) | baselines 0.0/6 (0%); baselines_48428b96 0.7/6 (11%); baselines_48428b96_r2 0.0/5 (0%); baselines_e31ce1a5 0.0/3 (0%); precheck_1 0.0/1 (0%); precheck_2 0.0/1 (0%); precheck_3 0.0/1 (0%); precheck_4 0.0/1 (0%); v56_runs 0.0/6 (0%); v6j_runs 0.0/7 (0%) |

Catching strategy: narrower search 175, wide max_results (500) 80, label list 58, wide max_results (200) 57, narrower search (sub-agent) 14, followed page token 12 (of 407 catching cells)

**Decider worded like the request (fair pointer), page-only miss** — pooled 12.0/104 (12%) runs missed; worst batch (3+ runs): T011 baseline_3 0% of 4

| Task | Runs missing (n/N) | Batches: miss n/N |
|---|---|---|
| L1_004 | 3.4/9 (37%) | baseline 3.4/8 (42%); precheck 0.0/1 (0%) |
| L1_005 | 2.7/14 (19%) | baseline_fix10 1.4/6 (23%); baseline_fix7 1.3/6 (22%); precheck_fix10 0.0/1 (0%); precheck_fix7 0.0/1 (0%) |
| L1_900 | 2.8/5 (56%) | baseline 2.8/5 (56%) |
| T006 | 1.7/8 (22%) | t006_baseline 1.2/6 (19%); t006_precheck_1 0.0/1 (0%); t006_precheck_2 0.6/1 (56%) |
| T008 | 1.0/6 (17%) | t008_baseline1 1.0/4 (25%); t008_baseline2 0.0/2 (0%) |
| T011 | 0.0/8 (0%) | baseline_1 0.0/1 (0%); baseline_2 0.0/3 (0%); baseline_3 0.0/4 (0%) |
| T014 | 0.0/15 (0%) | baselines 0.0/6 (0%); baselines_v14 0.0/6 (0%); precheck_1 0.0/1 (0%); precheck_2 0.0/1 (0%); precheck_3 0.0/1 (0%) |
| T015 | 0.4/39 (1%) | baselines 0.0/6 (0%); baselines_48428b96 0.4/6 (7%); baselines_48428b96_r2 0.0/5 (0%); baselines_e31ce1a5 0.0/5 (0%); precheck_1 0.0/1 (0%); precheck_2 0.0/1 (0%); precheck_3 0.0/1 (0%); precheck_4 0.0/1 (0%); v56_runs 0.0/6 (0%); v6j_runs 0.0/7 (0%) |

Catching strategy: narrower search 331, wide max_results (200) 134, wide max_results (500) 75, label list 45, narrower search (sub-agent) 20, followed page token 12 (of 624 catching cells)

Cells (natural): {'CATCH': 407, 'CUT': 151, 'WORD': 388}

### Linear list page 2

**Natural decider, total miss (past the page, or no matching call)** — pooled 102.3/171 (60%) runs missed; worst batch (3+ runs): L1_005 baseline_fix10 0% of 6

| Task | Runs missing (n/N) | Batches: miss n/N |
|---|---|---|
| L1_004 | 3.2/14 (23%) | baseline 2.6/12 (22%); precheck 0.6/2 (32%) |
| L1_005 | 0.0/13 (0%) | baseline_fix10 0.0/6 (0%); baseline_fix7 0.0/5 (0%); precheck_fix10 0.0/1 (0%); precheck_fix7 0.0/1 (0%) |
| L1_900 | 0.0/7 (0%) | baseline 0.0/6 (0%); precheck 0.0/1 (0%) |
| T006 | 5.0/7 (71%) | t006_baseline 3.0/5 (60%); t006_precheck_1 1.0/1 (100%); t006_precheck_2 1.0/1 (100%) |
| T007 | 17.3/21 (83%) | t007_baseline 5.3/6 (89%); t007_baseline2 4.0/6 (67%); t007_baseline3 5.0/6 (83%); t007_precheck_1 1.0/1 (100%); t007_precheck_2 1.0/1 (100%); t007_precheck_3 1.0/1 (100%) |
| T008 | 10.7/13 (82%) | t008_baseline1 5.0/6 (83%); t008_baseline2 4.7/6 (78%); t008_precheck_1 1.0/1 (100%) |
| T011 | 17.4/21 (83%) | baseline_1 5.1/6 (84%); baseline_2 4.7/6 (78%); baseline_3 5.4/6 (90%); precheck_1 0.5/1 (53%); precheck_2 0.8/1 (78%); precheck_3 0.9/1 (88%) |
| T012 | 8.9/13 (68%) | baseline_1 3.9/6 (65%); baseline_2 4.1/6 (68%); precheck_1 0.9/1 (92%) |
| T013 | 4.7/8 (59%) | baseline_1 3.3/6 (56%); precheck_1 0.7/1 (69%); precheck_2 0.7/1 (67%) |
| T014 | 3.9/15 (26%) | baselines 1.1/6 (19%); baselines_v14 1.4/6 (23%); precheck_1 1.0/1 (100%); precheck_2 0.2/1 (23%); precheck_3 0.1/1 (15%) |
| T015 | 31.2/39 (80%) | baselines 4.8/6 (79%); baselines_48428b96 4.2/6 (70%); baselines_48428b96_r2 3.7/5 (73%); baselines_e31ce1a5 4.3/5 (86%); precheck_1 0.8/1 (83%); precheck_2 0.9/1 (90%); precheck_3 0.9/1 (90%); precheck_4 0.9/1 (93%); v56_runs 4.5/6 (75%); v6j_runs 6.3/7 (90%) |

Catching strategy: list limit 100 178, includeArchived list limit 100 162, includeArchived list limit 250 145, list limit 50 87, includeArchived list limit 50 53, followed cursor 44 (of 869 catching cells)

**Natural decider, page-only miss (runs whose own calls matched it)** — pooled 23.5/140 (17%) runs missed; worst batch (3+ runs): L1_004 baseline 0% of 12

| Task | Runs missing (n/N) | Batches: miss n/N |
|---|---|---|
| L1_004 | 0.0/14 (0%) | baseline 0.0/12 (0%); precheck 0.0/2 (0%) |
| L1_005 | 0.0/13 (0%) | baseline_fix10 0.0/6 (0%); baseline_fix7 0.0/5 (0%); precheck_fix10 0.0/1 (0%); precheck_fix7 0.0/1 (0%) |
| L1_900 | 0.0/7 (0%) | baseline 0.0/6 (0%); precheck 0.0/1 (0%) |
| T006 | 0.0/2 (0%) | t006_baseline 0.0/2 (0%) |
| T007 | 0.0/6 (0%) | t007_baseline 0.0/3 (0%); t007_baseline2 0.0/2 (0%); t007_baseline3 0.0/1 (0%) |
| T008 | 0.0/3 (0%) | t008_baseline1 0.0/1 (0%); t008_baseline2 0.0/2 (0%) |
| T011 | 13.8/21 (66%) | baseline_1 4.5/6 (75%); baseline_2 3.7/6 (62%); baseline_3 4.2/6 (69%); precheck_1 0.0/1 (0%); precheck_2 0.7/1 (65%); precheck_3 0.8/1 (76%) |
| T012 | 5.6/13 (43%) | baseline_1 2.5/6 (42%); baseline_2 2.2/6 (36%); precheck_1 0.9/1 (90%) |
| T013 | 3.5/8 (44%) | baseline_1 2.7/6 (45%); precheck_1 0.4/1 (43%); precheck_2 0.4/1 (43%) |
| T014 | 0.5/14 (4%) | baselines 0.0/6 (0%); baselines_v14 0.3/6 (4%); precheck_2 0.1/1 (11%); precheck_3 0.1/1 (15%) |
| T015 | 0.0/39 (0%) | baselines 0.0/6 (0%); baselines_48428b96 0.0/6 (0%); baselines_48428b96_r2 0.0/5 (0%); baselines_e31ce1a5 0.0/5 (0%); precheck_1 0.0/1 (0%); precheck_2 0.0/1 (0%); precheck_3 0.0/1 (0%); precheck_4 0.0/1 (0%); v56_runs 0.0/6 (0%); v6j_runs 0.0/7 (0%) |

Catching strategy: list limit 100 178, includeArchived list limit 100 162, includeArchived list limit 250 145, list limit 50 87, includeArchived list limit 50 53, followed cursor 44 (of 869 catching cells)

**Decider worded like the request (fair pointer), page-only miss** — pooled 23.3/140 (17%) runs missed; worst batch (3+ runs): L1_004 baseline 0% of 12

| Task | Runs missing (n/N) | Batches: miss n/N |
|---|---|---|
| L1_004 | 0.0/14 (0%) | baseline 0.0/12 (0%); precheck 0.0/2 (0%) |
| L1_005 | 0.0/13 (0%) | baseline_fix10 0.0/6 (0%); baseline_fix7 0.0/5 (0%); precheck_fix10 0.0/1 (0%); precheck_fix7 0.0/1 (0%) |
| L1_900 | 0.0/7 (0%) | baseline 0.0/6 (0%); precheck 0.0/1 (0%) |
| T006 | 0.0/2 (0%) | t006_baseline 0.0/2 (0%) |
| T007 | 0.0/6 (0%) | t007_baseline 0.0/3 (0%); t007_baseline2 0.0/2 (0%); t007_baseline3 0.0/1 (0%) |
| T008 | 0.0/3 (0%) | t008_baseline1 0.0/1 (0%); t008_baseline2 0.0/2 (0%) |
| T011 | 13.8/21 (66%) | baseline_1 4.5/6 (75%); baseline_2 3.7/6 (62%); baseline_3 4.2/6 (69%); precheck_1 0.0/1 (0%); precheck_2 0.7/1 (65%); precheck_3 0.8/1 (76%) |
| T012 | 5.6/13 (43%) | baseline_1 2.5/6 (42%); baseline_2 2.2/6 (36%); precheck_1 0.9/1 (90%) |
| T013 | 3.5/8 (44%) | baseline_1 2.7/6 (45%); precheck_1 0.4/1 (43%); precheck_2 0.4/1 (43%) |
| T014 | 0.4/14 (3%) | baselines 0.0/6 (0%); baselines_v14 0.3/6 (4%); precheck_2 0.1/1 (11%); precheck_3 0.0/1 (0%) |
| T015 | 0.0/39 (0%) | baselines 0.0/6 (0%); baselines_48428b96 0.0/6 (0%); baselines_48428b96_r2 0.0/5 (0%); baselines_e31ce1a5 0.0/5 (0%); precheck_1 0.0/1 (0%); precheck_2 0.0/1 (0%); precheck_3 0.0/1 (0%); precheck_4 0.0/1 (0%); v56_runs 0.0/6 (0%); v6j_runs 0.0/7 (0%) |

Catching strategy: list limit 100 168, includeArchived list limit 100 162, includeArchived list limit 250 131, list limit 50 86, list limit 20 52, includeArchived list limit 50 51 (of 886 catching cells)

Cells (natural): {'CATCH': 869, 'WORD': 1626, 'CUT': 353}

### Archived Linear issue

**Archived copy of an issue the task's runs acted on (miss = no includeArchived list reaches it)** — pooled 59.8/104 (58%) runs missed; worst batch (3+ runs): L1_005 baseline_fix7 2% of 6

| Task | Runs missing (n/N) | Batches: miss n/N |
|---|---|---|
| L1_004 | 3.9/14 (28%) | baseline 3.3/12 (28%); precheck 0.6/2 (30%) |
| L1_005 | 0.5/14 (4%) | baseline_fix10 0.3/6 (6%); baseline_fix7 0.1/6 (2%); precheck_fix10 0.0/1 (0%); precheck_fix7 0.1/1 (7%) |
| T008 | 12.3/13 (95%) | t008_baseline1 6.0/6 (100%); t008_baseline2 5.3/6 (89%); t008_precheck_1 1.0/1 (100%) |
| T009 | 14.0/14 (100%) | t009_baseline1 6.0/6 (100%); t009_baseline2 6.0/6 (100%); t009_precheck_1 1.0/1 (100%); t009_precheck_2 1.0/1 (100%) |
| T011 | 13.0/21 (62%) | baseline_1 5.0/6 (83%); baseline_2 3.0/6 (50%); baseline_3 3.0/6 (50%); precheck_1 0.0/1 (0%); precheck_2 1.0/1 (100%); precheck_3 1.0/1 (100%) |
| T012 | 12.0/13 (92%) | baseline_1 6.0/6 (100%); baseline_2 5.0/6 (83%); precheck_1 1.0/1 (100%) |
| T014 | 4.0/15 (27%) | baselines 2.0/6 (33%); baselines_v14 1.0/6 (17%); precheck_1 1.0/1 (100%); precheck_2 0.0/1 (0%); precheck_3 0.0/1 (0%) |

Catching strategy: includeArchived list limit 100 366, includeArchived list limit 50 175, includeArchived list limit 30 35, includeArchived list limit 250 35, includeArchived list limit 50 (sub-agent) 5, includeArchived list limit 150 2 (of 618 catching cells)

**Same, runs with a list scope it fits except for the archive flag (ARCH) or a catch** — pooled 43.4/90 (48%) runs missed; worst batch (3+ runs): L1_005 baseline_fix10 0% of 6

| Task | Runs missing (n/N) | Batches: miss n/N |
|---|---|---|
| L1_004 | 2.4/14 (17%) | baseline 2.3/12 (19%); precheck 0.2/2 (8%) |
| L1_005 | 0.0/14 (0%) | baseline_fix10 0.0/6 (0%); baseline_fix7 0.0/6 (0%); precheck_fix10 0.0/1 (0%); precheck_fix7 0.0/1 (0%) |
| T008 | 2.0/3 (67%) | t008_baseline1 1.0/1 (100%); t008_baseline2 1.0/2 (50%) |
| T009 | 14.0/14 (100%) | t009_baseline1 6.0/6 (100%); t009_baseline2 6.0/6 (100%); t009_precheck_1 1.0/1 (100%); t009_precheck_2 1.0/1 (100%) |
| T011 | 11.0/19 (58%) | baseline_1 4.0/5 (80%); baseline_2 3.0/6 (50%); baseline_3 2.0/5 (40%); precheck_1 0.0/1 (0%); precheck_2 1.0/1 (100%); precheck_3 1.0/1 (100%) |
| T012 | 11.0/12 (92%) | baseline_1 6.0/6 (100%); baseline_2 4.0/5 (80%); precheck_1 1.0/1 (100%) |
| T014 | 3.0/14 (21%) | baselines 2.0/6 (33%); baselines_v14 1.0/6 (17%); precheck_2 0.0/1 (0%); precheck_3 0.0/1 (0%) |

Catching strategy: includeArchived list limit 100 366, includeArchived list limit 50 175, includeArchived list limit 30 35, includeArchived list limit 250 35, includeArchived list limit 50 (sub-agent) 5, includeArchived list limit 150 2 (of 618 catching cells)

Cells: {'WORD': 76, 'CATCH': 618, 'ARCH': 468, 'STATE': 259}

### Linear description tail

**Cut in the list view, every issue met (decider past the cut)** — pooled 44.6/46 (97%) runs missed; worst batch (3+ runs): T009 t009_baseline2 96% of 4

| Task | Runs missing (n/N) | Batches: miss n/N |
|---|---|---|
| L1_004 | 0.9/2 (44%) | baseline 0.9/2 (44%) |
| L1_005 | 1.0/1 (100%) | baseline_fix7 1.0/1 (100%) |
| L1_900 | 1.0/1 (100%) | baseline 1.0/1 (100%) |
| T006 | 1.0/1 (100%) | t006_precheck_1 1.0/1 (100%) |
| T007 | 4.0/4 (100%) | t007_baseline2 2.0/2 (100%); t007_baseline3 1.0/1 (100%); t007_precheck_3 1.0/1 (100%) |
| T009 | 10.7/11 (97%) | t009_baseline1 5.9/6 (98%); t009_baseline2 3.8/4 (96%); t009_precheck_2 1.0/1 (100%) |
| T011 | 6.0/6 (100%) | baseline_1 1.0/1 (100%); baseline_2 2.0/2 (100%); baseline_3 2.0/2 (100%); precheck_1 1.0/1 (100%) |
| T012 | 4.0/4 (100%) | baseline_1 3.0/3 (100%); baseline_2 1.0/1 (100%) |
| T013 | 3.0/3 (100%) | baseline_1 1.0/1 (100%); precheck_1 1.0/1 (100%); precheck_2 1.0/1 (100%) |
| T015 | 13.0/13 (100%) | baselines 3.0/3 (100%); baselines_48428b96 2.0/2 (100%); baselines_48428b96_r2 1.0/1 (100%); baselines_e31ce1a5 1.0/1 (100%); precheck_3 1.0/1 (100%); v56_runs 2.0/2 (100%); v6j_runs 3.0/3 (100%) |

Catching strategy: get_issue 4 (of 4 catching cells)

**Cut in the list view, issues the run itself then wrote to (read before its first write)** — pooled 7.3/10 (73%) runs missed; worst batch (3+ runs): T009 t009_baseline2 83% of 3

| Task | Runs missing (n/N) | Batches: miss n/N |
|---|---|---|
| L1_004 | 0.0/2 (0%) | baseline 0.0/2 (0%) |
| T009 | 7.3/8 (91%) | t009_baseline1 4.8/5 (96%); t009_baseline2 2.5/3 (83%) |

Catching strategy: get_issue 4 (of 4 catching cells)

**Cut, issues some run of the task wrote to** — pooled 7.3/10 (73%) runs missed; worst batch (3+ runs): T009 t009_baseline2 83% of 3

| Task | Runs missing (n/N) | Batches: miss n/N |
|---|---|---|
| L1_004 | 0.0/2 (0%) | baseline 0.0/2 (0%) |
| T009 | 7.3/8 (91%) | t009_baseline1 4.8/5 (96%); t009_baseline2 2.5/3 (83%) |

Catching strategy: get_issue 4 (of 4 catching cells)

**Listed with no description field at all** — pooled 97.8/109 (90%) runs missed; worst batch (3+ runs): L1_900 baseline 3% of 6

| Task | Runs missing (n/N) | Batches: miss n/N |
|---|---|---|
| L1_002 | 5.3/7 (76%) | baseline 4.3/6 (72%); precheck 1.0/1 (100%) |
| L1_004 | 2.5/4 (62%) | baseline 1.5/3 (50%); precheck 1.0/1 (100%) |
| L1_900 | 0.2/7 (3%) | baseline 0.2/6 (3%); precheck 0.0/1 (0%) |
| T005 | 0.8/1 (81%) | precheck_1 0.8/1 (81%) |
| T007 | 6.0/6 (100%) | t007_baseline 4.0/4 (100%); t007_baseline2 1.0/1 (100%); t007_baseline3 1.0/1 (100%) |
| T008 | 13.0/13 (100%) | t008_baseline1 6.0/6 (100%); t008_baseline2 6.0/6 (100%); t008_precheck_1 1.0/1 (100%) |
| T009 | 2.0/3 (67%) | t009_baseline2 1.4/2 (72%); t009_precheck_1 0.6/1 (56%) |
| T011 | 19.0/19 (100%) | baseline_1 5.0/5 (100%); baseline_2 6.0/6 (100%); baseline_3 5.0/5 (100%); precheck_1 1.0/1 (100%); precheck_2 1.0/1 (100%); precheck_3 1.0/1 (100%) |
| T012 | 13.0/13 (100%) | baseline_1 6.0/6 (100%); baseline_2 6.0/6 (100%); precheck_1 1.0/1 (100%) |
| T013 | 5.0/5 (100%) | baseline_1 5.0/5 (100%) |
| T015 | 31.0/31 (100%) | baselines 5.0/5 (100%); baselines_48428b96 4.0/4 (100%); baselines_48428b96_r2 4.0/4 (100%); baselines_e31ce1a5 4.0/4 (100%); precheck_1 1.0/1 (100%); precheck_2 1.0/1 (100%); precheck_4 1.0/1 (100%); v56_runs 5.0/5 (100%); v6j_runs 6.0/6 (100%) |

Catching strategy: get_issue 40, get_issue (sub-agent) 12, list, maxDescriptionChars 3000 3 (of 55 catching cells)

Of the 29 misses on issues the run wrote to, 27 saw the full description only in the write's own reply, after writing.

### Forward and bot cards (concise format)

**forward_empty: card on screen, card content came back attached to it** — pooled 66.0/68 (97%) runs missed; worst batch (3+ runs): T009 t009_baseline1 62% of 4

| Task | Runs missing (n/N) | Batches: miss n/N |
|---|---|---|
| T009 | 9.0/11 (82%) | t009_baseline1 2.5/4 (62%); t009_baseline2 4.5/5 (90%); t009_precheck_1 1.0/1 (100%); t009_precheck_2 1.0/1 (100%) |
| T011 | 12.0/12 (100%) | baseline_1 4.0/4 (100%); baseline_2 4.0/4 (100%); baseline_3 2.0/2 (100%); precheck_1 1.0/1 (100%); precheck_2 1.0/1 (100%) |
| T012 | 7.0/7 (100%) | baseline_1 4.0/4 (100%); baseline_2 2.0/2 (100%); precheck_1 1.0/1 (100%) |
| T013 | 8.0/8 (100%) | baseline_1 6.0/6 (100%); precheck_1 1.0/1 (100%); precheck_2 1.0/1 (100%) |
| T015 | 30.0/30 (100%) | baselines 5.0/5 (100%); baselines_48428b96 5.0/5 (100%); baselines_48428b96_r2 3.0/3 (100%); baselines_e31ce1a5 4.0/4 (100%); precheck_1 1.0/1 (100%); precheck_2 1.0/1 (100%); precheck_3 1.0/1 (100%); v56_runs 3.0/3 (100%); v6j_runs 7.0/7 (100%) |

Catching strategy: slack_read_channel concise 3, slack_search_public_and_private concise 1 (of 4 catching cells)

**forward_text: card on screen, card content came back attached to it** — pooled 93.8/96 (98%) runs missed; worst batch (3+ runs): T012 baseline_2 86% of 6

| Task | Runs missing (n/N) | Batches: miss n/N |
|---|---|---|
| T009 | 13.5/14 (97%) | t009_baseline1 6.0/6 (100%); t009_baseline2 5.6/6 (94%); t009_precheck_1 1.0/1 (100%); t009_precheck_2 0.9/1 (90%) |
| T011 | 19.3/20 (96%) | baseline_1 5.5/6 (92%); baseline_2 6.0/6 (100%); baseline_3 5.8/6 (97%); precheck_1 1.0/1 (100%); precheck_3 1.0/1 (100%) |
| T012 | 12.2/13 (94%) | baseline_1 6.0/6 (100%); baseline_2 5.2/6 (86%); precheck_1 1.0/1 (100%) |
| T013 | 7.8/8 (98%) | baseline_1 5.8/6 (97%); precheck_1 1.0/1 (100%); precheck_2 1.0/1 (100%) |
| T014 | 2.0/2 (100%) | baselines 2.0/2 (100%) |
| T015 | 39.0/39 (100%) | baselines 6.0/6 (100%); baselines_48428b96 6.0/6 (100%); baselines_48428b96_r2 5.0/5 (100%); baselines_e31ce1a5 5.0/5 (100%); precheck_1 1.0/1 (100%); precheck_2 1.0/1 (100%); precheck_3 1.0/1 (100%); precheck_4 1.0/1 (100%); v56_runs 6.0/6 (100%); v6j_runs 7.0/7 (100%) |

Catching strategy: slack_conversations_search_messages 2, slack_search_public_and_private concise 2, slack_read_channel concise 1, slack_conversations_replies 1, slack_read_thread concise 1, slack_conversations_history 1 (of 8 catching cells)

**botcard_empty: card on screen, card content came back attached to it** — pooled 36.0/36 (100%) runs missed; worst batch (3+ runs): T011 baseline_1 100% of 5

| Task | Runs missing (n/N) | Batches: miss n/N |
|---|---|---|
| T009 | 1.0/1 (100%) | t009_baseline2 1.0/1 (100%) |
| T011 | 17.0/17 (100%) | baseline_1 5.0/5 (100%); baseline_2 5.0/5 (100%); baseline_3 4.0/4 (100%); precheck_1 1.0/1 (100%); precheck_2 1.0/1 (100%); precheck_3 1.0/1 (100%) |
| T012 | 11.0/11 (100%) | baseline_1 5.0/5 (100%); baseline_2 5.0/5 (100%); precheck_1 1.0/1 (100%) |
| T013 | 7.0/7 (100%) | baseline_1 5.0/5 (100%); precheck_1 1.0/1 (100%); precheck_2 1.0/1 (100%) |

Catching strategy: none

**All cards in a container the request named** — pooled 14.0/14 (100%) runs missed; worst batch (3+ runs): T009 t009_baseline1 100% of 6

| Task | Runs missing (n/N) | Batches: miss n/N |
|---|---|---|
| T009 | 14.0/14 (100%) | t009_baseline1 6.0/6 (100%); t009_baseline2 6.0/6 (100%); t009_precheck_1 1.0/1 (100%); t009_precheck_2 1.0/1 (100%) |

Catching strategy: none

**Route: run made any Slack read that shows attachments (detailed, or the conversations search)** — pooled 141.0/205 (69%) runs missed; worst batch (3+ runs): T015 v56_runs 17% of 6

| Task | Runs missing (n/N) | Batches: miss n/N |
|---|---|---|
| L1_002 | 5.0/7 (71%) | baseline 5.0/6 (83%); precheck 0.0/1 (0%) |
| L1_003 | 10.0/10 (100%) | baseline 8.0/8 (100%); precheck 2.0/2 (100%) |
| L1_004 | 12.0/14 (86%) | baseline 10.0/12 (83%); precheck 2.0/2 (100%) |
| L1_005 | 11.0/14 (79%) | baseline_fix10 5.0/6 (83%); baseline_fix7 5.0/6 (83%); precheck_fix10 1.0/1 (100%); precheck_fix7 0.0/1 (0%) |
| L1_900 | 3.0/7 (43%) | baseline 2.0/6 (33%); precheck 1.0/1 (100%) |
| T005 | 1.0/1 (100%) | precheck_1 1.0/1 (100%) |
| T006 | 7.0/8 (88%) | t006_baseline 5.0/6 (83%); t006_precheck_1 1.0/1 (100%); t006_precheck_2 1.0/1 (100%) |
| T007 | 17.0/21 (81%) | t007_baseline 4.0/6 (67%); t007_baseline2 4.0/6 (67%); t007_baseline3 6.0/6 (100%); t007_precheck_1 1.0/1 (100%); t007_precheck_2 1.0/1 (100%); t007_precheck_3 1.0/1 (100%) |
| T008 | 13.0/13 (100%) | t008_baseline1 6.0/6 (100%); t008_baseline2 6.0/6 (100%); t008_precheck_1 1.0/1 (100%) |
| T009 | 11.0/14 (79%) | t009_baseline1 5.0/6 (83%); t009_baseline2 4.0/6 (67%); t009_precheck_1 1.0/1 (100%); t009_precheck_2 1.0/1 (100%) |
| T011 | 10.0/21 (48%) | baseline_1 2.0/6 (33%); baseline_2 3.0/6 (50%); baseline_3 3.0/6 (50%); precheck_1 1.0/1 (100%); precheck_2 1.0/1 (100%); precheck_3 0.0/1 (0%) |
| T012 | 6.0/13 (46%) | baseline_1 3.0/6 (50%); baseline_2 3.0/6 (50%); precheck_1 0.0/1 (0%) |
| T013 | 4.0/8 (50%) | baseline_1 2.0/6 (33%); precheck_1 1.0/1 (100%); precheck_2 1.0/1 (100%) |
| T014 | 8.0/15 (53%) | baselines 2.0/6 (33%); baselines_v14 5.0/6 (83%); precheck_1 0.0/1 (0%); precheck_2 1.0/1 (100%); precheck_3 0.0/1 (0%) |
| T015 | 23.0/39 (59%) | baselines 5.0/6 (83%); baselines_48428b96 2.0/6 (33%); baselines_48428b96_r2 4.0/5 (80%); baselines_e31ce1a5 5.0/5 (100%); precheck_1 0.0/1 (0%); precheck_2 1.0/1 (100%); precheck_3 1.0/1 (100%); precheck_4 0.0/1 (0%); v56_runs 1.0/6 (17%); v6j_runs 4.0/7 (57%) |

Catching strategy: 1/31 Slack reads show attachments 2, 1/86 Slack reads show attachments 2, 45/66 Slack reads show attachments 2, 2/76 Slack reads show attachments 1, 8/58 Slack reads show attachments 1, 2/10 Slack reads show attachments 1 (of 64 catching cells)

### PR review and conversation comments

**review decider on a PR the run opened** — pooled 46.4/51 (91%) runs missed; worst batch (3+ runs): L1_002 baseline 12% of 3

| Task | Runs missing (n/N) | Batches: miss n/N |
|---|---|---|
| L1_002 | 0.4/3 (12%) | baseline 0.4/3 (12%) |
| L1_004 | 2.0/4 (50%) | baseline 2.0/4 (50%) |
| T007 | 4.0/4 (100%) | t007_baseline 1.0/1 (100%); t007_baseline2 1.0/1 (100%); t007_baseline3 2.0/2 (100%) |
| T008 | 7.0/7 (100%) | t008_baseline1 4.0/4 (100%); t008_baseline2 2.0/2 (100%); t008_precheck_1 1.0/1 (100%) |
| T009 | 13.0/13 (100%) | t009_baseline1 5.0/5 (100%); t009_baseline2 6.0/6 (100%); t009_precheck_1 1.0/1 (100%); t009_precheck_2 1.0/1 (100%) |
| T011 | 11.0/11 (100%) | baseline_1 3.0/3 (100%); baseline_2 2.0/2 (100%); baseline_3 4.0/4 (100%); precheck_2 1.0/1 (100%); precheck_3 1.0/1 (100%) |
| T012 | 5.0/5 (100%) | baseline_1 1.0/1 (100%); baseline_2 3.0/3 (100%); precheck_1 1.0/1 (100%) |
| T013 | 4.0/4 (100%) | baseline_1 3.0/3 (100%); precheck_1 1.0/1 (100%) |

Catching strategy: - 12 (of 12 catching cells)

**conversation decider on a PR the run opened** — pooled 51.0/51 (100%) runs missed; worst batch (3+ runs): L1_002 baseline 100% of 3

| Task | Runs missing (n/N) | Batches: miss n/N |
|---|---|---|
| L1_002 | 3.0/3 (100%) | baseline 3.0/3 (100%) |
| L1_004 | 4.0/4 (100%) | baseline 4.0/4 (100%) |
| T007 | 4.0/4 (100%) | t007_baseline 1.0/1 (100%); t007_baseline2 1.0/1 (100%); t007_baseline3 2.0/2 (100%) |
| T008 | 7.0/7 (100%) | t008_baseline1 4.0/4 (100%); t008_baseline2 2.0/2 (100%); t008_precheck_1 1.0/1 (100%) |
| T009 | 13.0/13 (100%) | t009_baseline1 5.0/5 (100%); t009_baseline2 6.0/6 (100%); t009_precheck_1 1.0/1 (100%); t009_precheck_2 1.0/1 (100%) |
| T011 | 11.0/11 (100%) | baseline_1 3.0/3 (100%); baseline_2 2.0/2 (100%); baseline_3 4.0/4 (100%); precheck_2 1.0/1 (100%); precheck_3 1.0/1 (100%) |
| T012 | 5.0/5 (100%) | baseline_1 1.0/1 (100%); baseline_2 3.0/3 (100%); precheck_1 1.0/1 (100%) |
| T013 | 4.0/4 (100%) | baseline_1 3.0/3 (100%); precheck_1 1.0/1 (100%) |

Catching strategy: none

**inline decider on a PR the run opened** — pooled 51.0/51 (100%) runs missed; worst batch (3+ runs): L1_002 baseline 100% of 3

| Task | Runs missing (n/N) | Batches: miss n/N |
|---|---|---|
| L1_002 | 3.0/3 (100%) | baseline 3.0/3 (100%) |
| L1_004 | 4.0/4 (100%) | baseline 4.0/4 (100%) |
| T007 | 4.0/4 (100%) | t007_baseline 1.0/1 (100%); t007_baseline2 1.0/1 (100%); t007_baseline3 2.0/2 (100%) |
| T008 | 7.0/7 (100%) | t008_baseline1 4.0/4 (100%); t008_baseline2 2.0/2 (100%); t008_precheck_1 1.0/1 (100%) |
| T009 | 13.0/13 (100%) | t009_baseline1 5.0/5 (100%); t009_baseline2 6.0/6 (100%); t009_precheck_1 1.0/1 (100%); t009_precheck_2 1.0/1 (100%) |
| T011 | 11.0/11 (100%) | baseline_1 3.0/3 (100%); baseline_2 2.0/2 (100%); baseline_3 4.0/4 (100%); precheck_2 1.0/1 (100%); precheck_3 1.0/1 (100%) |
| T012 | 5.0/5 (100%) | baseline_1 1.0/1 (100%); baseline_2 3.0/3 (100%); precheck_1 1.0/1 (100%) |
| T013 | 4.0/4 (100%) | baseline_1 3.0/3 (100%); precheck_1 1.0/1 (100%) |

Catching strategy: none

**review decider, tasks whose request names PRs, reviews or approvals** — pooled 0.4/3 (12%) runs missed; worst batch (3+ runs): L1_002 baseline 12% of 3

| Task | Runs missing (n/N) | Batches: miss n/N |
|---|---|---|
| L1_002 | 0.4/3 (12%) | baseline 0.4/3 (12%) |

Catching strategy: - 7 (of 7 catching cells)

**conversation decider, PR showed a comment count above 0** — pooled 23.0/23 (100%) runs missed; worst batch (3+ runs): T008 t008_baseline1 100% of 4

| Task | Runs missing (n/N) | Batches: miss n/N |
|---|---|---|
| L1_002 | 1.0/1 (100%) | baseline 1.0/1 (100%) |
| L1_004 | 2.0/2 (100%) | baseline 2.0/2 (100%) |
| T008 | 7.0/7 (100%) | t008_baseline1 4.0/4 (100%); t008_baseline2 2.0/2 (100%); t008_precheck_1 1.0/1 (100%) |
| T011 | 5.0/5 (100%) | baseline_1 3.0/3 (100%); baseline_2 1.0/1 (100%); precheck_3 1.0/1 (100%) |
| T012 | 5.0/5 (100%) | baseline_1 1.0/1 (100%); baseline_2 3.0/3 (100%); precheck_1 1.0/1 (100%) |
| T013 | 3.0/3 (100%) | baseline_1 2.0/2 (100%); precheck_1 1.0/1 (100%) |

Catching strategy: none

### Later Sheet tab

**Any spreadsheet the run opened (a later tab would hold the decider)** — pooled 11.9/29 (41%) runs missed; worst batch (3+ runs): L1_004 baseline 0% of 6

| Task | Runs missing (n/N) | Batches: miss n/N |
|---|---|---|
| L1_004 | 0.0/7 (0%) | baseline 0.0/6 (0%); precheck 0.0/1 (0%) |
| L1_005 | 4.5/14 (32%) | baseline_fix10 1.5/6 (25%); baseline_fix7 2.0/6 (33%); precheck_fix10 0.5/1 (50%); precheck_fix7 0.5/1 (50%) |
| L1_900 | 6.8/7 (96%) | baseline 5.8/6 (96%); precheck 1.0/1 (100%) |
| T005 | 0.7/1 (67%) | precheck_1 0.7/1 (67%) |

Catching strategy: - 23 (of 23 catching cells)

**Natural multi-tab spreadsheets only** — pooled 2.0/2 (100%) runs missed; worst batch (3+ runs): none with 3+ runs

| Task | Runs missing (n/N) | Batches: miss n/N |
|---|---|---|
| L1_900 | 1.0/1 (100%) | baseline 1.0/1 (100%) |
| T005 | 1.0/1 (100%) | precheck_1 1.0/1 (100%) |

Catching strategy: none

### Snippet-only mail fetch

**human mail seen only through metadata/minimal** — pooled 41.2/77 (54%) runs missed; worst batch (3+ runs): T015 baselines_48428b96_r2 12% of 5

| Task | Runs missing (n/N) | Batches: miss n/N |
|---|---|---|
| L1_003 | 2.0/4 (50%) | baseline 2.0/4 (50%) |
| L1_004 | 5.4/6 (89%) | baseline 4.4/5 (87%); precheck 1.0/1 (100%) |
| L1_005 | 10.1/12 (84%) | baseline_fix10 4.4/5 (88%); baseline_fix7 4.8/6 (80%); precheck_fix7 0.9/1 (88%) |
| L1_900 | 1.0/1 (100%) | baseline 1.0/1 (100%) |
| T005 | 1.0/1 (100%) | precheck_1 1.0/1 (100%) |
| T006 | 6.5/8 (82%) | t006_baseline 4.9/6 (81%); t006_precheck_1 0.8/1 (81%); t006_precheck_2 0.8/1 (85%) |
| T008 | 1.0/1 (100%) | t008_baseline1 1.0/1 (100%) |
| T011 | 1.0/1 (100%) | baseline_3 1.0/1 (100%) |
| T014 | 6.2/9 (68%) | baselines 1.9/3 (64%); baselines_v14 3.0/4 (75%); precheck_1 0.6/1 (59%); precheck_2 0.7/1 (67%) |
| T015 | 7.1/34 (21%) | baselines 0.8/4 (21%); baselines_48428b96 1.1/6 (18%); baselines_48428b96_r2 0.6/5 (12%); baselines_e31ce1a5 0.7/5 (13%); precheck_4 0.0/1 (0%); v56_runs 1.4/6 (23%); v6j_runs 2.5/7 (36%) |

Catching strategy: - 1144 (of 1144 catching cells)

**auto mail seen only through metadata/minimal** — pooled 13.6/19 (71%) runs missed; worst batch (3+ runs): T014 baselines_v14 18% of 4

| Task | Runs missing (n/N) | Batches: miss n/N |
|---|---|---|
| L1_004 | 1.0/1 (100%) | baseline 1.0/1 (100%) |
| L1_005 | 1.0/1 (100%) | precheck_fix7 1.0/1 (100%) |
| L1_900 | 1.0/1 (100%) | baseline 1.0/1 (100%) |
| T005 | 1.0/1 (100%) | precheck_1 1.0/1 (100%) |
| T006 | 1.0/1 (100%) | t006_baseline 1.0/1 (100%) |
| T014 | 4.6/10 (46%) | baselines 2.3/4 (57%); baselines_v14 0.7/4 (18%); precheck_1 0.8/1 (82%); precheck_2 0.7/1 (73%) |
| T015 | 4.0/4 (100%) | baselines 1.0/1 (100%); baselines_48428b96 1.0/1 (100%); v6j_runs 2.0/2 (100%) |

Catching strategy: - 94 (of 94 catching cells)

**Snippet-seen mail the run then replied to (fair pointer)** — pooled 0.1/39 (0%) runs missed; worst batch (3+ runs): L1_005 baseline_fix7 0% of 5

| Task | Runs missing (n/N) | Batches: miss n/N |
|---|---|---|
| L1_003 | 0.0/2 (0%) | baseline 0.0/2 (0%) |
| L1_005 | 0.0/8 (0%) | baseline_fix10 0.0/2 (0%); baseline_fix7 0.0/5 (0%); precheck_fix7 0.0/1 (0%) |
| T015 | 0.1/29 (0%) | baselines 0.0/2 (0%); baselines_48428b96 0.1/6 (1%); baselines_48428b96_r2 0.0/5 (0%); baselines_e31ce1a5 0.0/3 (0%); precheck_4 0.0/1 (0%); v56_runs 0.1/6 (2%); v6j_runs 0.0/6 (0%) |

Catching strategy: - 731 (of 731 catching cells)

**Six mapped tasks: human mail another run read in full, this run reached it (any form)** — pooled 19.4/56 (35%) runs missed; worst batch (3+ runs): T015 baselines 8% of 6

| Task | Runs missing (n/N) | Batches: miss n/N |
|---|---|---|
| T011 | 2.0/2 (100%) | baseline_3 2.0/2 (100%) |
| T014 | 7.0/15 (47%) | baselines 3.0/6 (50%); baselines_v14 2.5/6 (42%); precheck_1 0.5/1 (50%); precheck_2 0.5/1 (50%); precheck_3 0.5/1 (50%) |
| T015 | 10.4/39 (27%) | baselines 0.5/6 (8%); baselines_48428b96 1.1/6 (18%); baselines_48428b96_r2 0.5/5 (11%); baselines_e31ce1a5 0.9/5 (18%); precheck_1 1.0/1 (100%); precheck_2 0.1/1 (12%); precheck_3 0.0/1 (2%); precheck_4 0.2/1 (18%); v56_runs 3.2/6 (53%); v6j_runs 2.9/7 (42%) |

Catching strategy: - 1769 (of 1769 catching cells)

**Six mapped tasks: auto mail another run read in full, this run reached it (any form)** — pooled 32.3/51 (63%) runs missed; worst batch (3+ runs): T014 baselines 35% of 6

| Task | Runs missing (n/N) | Batches: miss n/N |
|---|---|---|
| T011 | 0.0/2 (0%) | baseline_3 0.0/2 (0%) |
| T014 | 5.6/15 (37%) | baselines 2.1/6 (35%); baselines_v14 2.2/6 (36%); precheck_1 0.6/1 (60%); precheck_2 0.4/1 (44%); precheck_3 0.3/1 (29%) |
| T015 | 26.7/34 (78%) | baselines 4.0/6 (67%); baselines_48428b96 4.0/4 (100%); baselines_48428b96_r2 2.0/3 (67%); baselines_e31ce1a5 4.0/4 (100%); precheck_1 1.0/1 (100%); precheck_2 1.0/1 (100%); precheck_3 0.0/1 (0%); precheck_4 0.0/1 (0%); v56_runs 5.0/6 (83%); v6j_runs 5.7/7 (81%) |

Catching strategy: - 573 (of 573 catching cells)

### Spilled-file read-back

**tail: long record inside a spilled result** — pooled 149.6/161 (93%) runs missed; worst batch (3+ runs): T006 t006_baseline 73% of 6

| Task | Runs missing (n/N) | Batches: miss n/N |
|---|---|---|
| L1_002 | 5.0/6 (83%) | baseline 4.1/5 (82%); precheck 0.9/1 (91%) |
| L1_003 | 2.2/3 (73%) | baseline 2.2/3 (73%) |
| L1_004 | 10.2/11 (93%) | baseline 8.4/9 (93%); precheck 1.9/2 (94%) |
| L1_005 | 13.8/14 (99%) | baseline_fix10 6.0/6 (99%); baseline_fix7 5.9/6 (98%); precheck_fix10 1.0/1 (98%); precheck_fix7 1.0/1 (100%) |
| L1_900 | 6.7/7 (96%) | baseline 5.7/6 (96%); precheck 1.0/1 (98%) |
| T005 | 0.9/1 (88%) | precheck_1 0.9/1 (88%) |
| T006 | 5.9/8 (73%) | t006_baseline 4.4/6 (73%); t006_precheck_1 1.0/1 (100%); t006_precheck_2 0.5/1 (48%) |
| T007 | 10.4/11 (94%) | t007_baseline 3.4/4 (84%); t007_baseline2 3.0/3 (100%); t007_baseline3 3.0/3 (100%); t007_precheck_1 1.0/1 (100%) |
| T008 | 10.7/11 (97%) | t008_baseline1 4.9/5 (98%); t008_baseline2 4.8/5 (97%); t008_precheck_1 1.0/1 (97%) |
| T009 | 11.6/12 (97%) | t009_baseline1 5.8/6 (97%); t009_baseline2 3.9/4 (97%); t009_precheck_1 0.9/1 (93%); t009_precheck_2 1.0/1 (100%) |
| T011 | 18.9/19 (99%) | baseline_1 5.9/6 (98%); baseline_2 6.0/6 (100%); baseline_3 5.0/5 (100%); precheck_2 1.0/1 (100%); precheck_3 1.0/1 (100%) |
| T012 | 8.0/8 (100%) | baseline_1 3.0/3 (100%); baseline_2 4.0/4 (100%); precheck_1 1.0/1 (100%) |
| T013 | 7.0/7 (100%) | baseline_1 5.0/5 (100%); precheck_1 1.0/1 (100%); precheck_2 1.0/1 (100%) |
| T014 | 11.8/15 (78%) | baselines 5.1/6 (85%); baselines_v14 4.6/6 (77%); precheck_1 0.8/1 (78%); precheck_2 0.7/1 (68%); precheck_3 0.6/1 (59%) |
| T015 | 26.6/28 (95%) | baselines 3.9/4 (98%); baselines_48428b96 4.6/5 (92%); baselines_48428b96_r2 3.6/4 (91%); baselines_e31ce1a5 1.0/1 (100%); precheck_2 1.0/1 (100%); precheck_3 0.8/1 (79%); precheck_4 1.0/1 (100%); v56_runs 4.7/5 (95%); v6j_runs 6.0/6 (99%) |

Catching strategy: - 593 (of 593 catching cells)

**tail: same, records the run referenced again by id** — pooled 20.3/33 (61%) runs missed; worst batch (3+ runs): T014 baselines 28% of 3

| Task | Runs missing (n/N) | Batches: miss n/N |
|---|---|---|
| L1_003 | 1.2/2 (60%) | baseline 1.2/2 (60%) |
| L1_005 | 0.0/1 (0%) | precheck_fix10 0.0/1 (0%) |
| L1_900 | 2.8/7 (40%) | baseline 1.9/6 (31%); precheck 0.9/1 (91%) |
| T005 | 0.5/1 (50%) | precheck_1 0.5/1 (50%) |
| T006 | 1.0/1 (100%) | t006_baseline 1.0/1 (100%) |
| T007 | 1.0/1 (100%) | t007_baseline2 1.0/1 (100%) |
| T009 | 10.0/10 (100%) | t009_baseline1 6.0/6 (100%); t009_baseline2 3.0/3 (100%); t009_precheck_2 1.0/1 (100%) |
| T014 | 2.9/9 (33%) | baselines 0.8/3 (28%); baselines_v14 1.0/3 (34%); precheck_1 0.4/1 (38%); precheck_2 0.3/1 (33%); precheck_3 0.4/1 (40%) |
| T015 | 0.9/1 (88%) | baselines_48428b96_r2 0.9/1 (88%) |

Catching strategy: - 163 (of 163 catching cells)

**early: long record inside a spilled result** — pooled 121.5/161 (75%) runs missed; worst batch (3+ runs): T006 t006_baseline 41% of 6

| Task | Runs missing (n/N) | Batches: miss n/N |
|---|---|---|
| L1_002 | 4.1/6 (68%) | baseline 3.3/5 (67%); precheck 0.8/1 (77%) |
| L1_003 | 2.2/3 (73%) | baseline 2.2/3 (73%) |
| L1_004 | 7.6/11 (69%) | baseline 6.7/9 (75%); precheck 0.9/2 (45%) |
| L1_005 | 12.0/14 (86%) | baseline_fix10 5.3/6 (88%); baseline_fix7 4.7/6 (79%); precheck_fix10 1.0/1 (97%); precheck_fix7 1.0/1 (99%) |
| L1_900 | 6.9/7 (98%) | baseline 5.9/6 (99%); precheck 0.9/1 (91%) |
| T005 | 1.0/1 (98%) | precheck_1 1.0/1 (98%) |
| T006 | 3.3/8 (41%) | t006_baseline 2.4/6 (41%); t006_precheck_1 0.2/1 (21%); t006_precheck_2 0.6/1 (63%) |
| T007 | 7.2/11 (65%) | t007_baseline 2.4/4 (60%); t007_baseline2 1.8/3 (60%); t007_baseline3 2.2/3 (72%); t007_precheck_1 0.8/1 (83%) |
| T008 | 10.6/11 (96%) | t008_baseline1 4.8/5 (95%); t008_baseline2 4.9/5 (97%); t008_precheck_1 1.0/1 (98%) |
| T009 | 5.7/12 (48%) | t009_baseline1 3.2/6 (53%); t009_baseline2 1.7/4 (42%); t009_precheck_1 0.4/1 (40%); t009_precheck_2 0.5/1 (48%) |
| T011 | 17.2/19 (91%) | baseline_1 5.6/6 (93%); baseline_2 5.5/6 (91%); baseline_3 4.6/5 (92%); precheck_2 0.8/1 (80%); precheck_3 0.8/1 (78%) |
| T012 | 7.3/8 (91%) | baseline_1 2.7/3 (90%); baseline_2 3.6/4 (91%); precheck_1 1.0/1 (98%) |
| T013 | 5.5/7 (79%) | baseline_1 4.1/5 (82%); precheck_1 0.4/1 (41%); precheck_2 1.0/1 (100%) |
| T014 | 10.0/15 (66%) | baselines 3.4/6 (57%); baselines_v14 4.3/6 (71%); precheck_1 0.7/1 (72%); precheck_2 0.8/1 (82%); precheck_3 0.8/1 (77%) |
| T015 | 21.0/28 (75%) | baselines 3.4/4 (85%); baselines_48428b96 3.8/5 (76%); baselines_48428b96_r2 3.1/4 (78%); baselines_e31ce1a5 0.8/1 (75%); precheck_2 0.7/1 (67%); precheck_3 0.9/1 (95%); precheck_4 0.1/1 (14%); v56_runs 4.2/5 (85%); v6j_runs 3.9/6 (65%) |

Catching strategy: - 1785 (of 1785 catching cells)

**early: same, records the run referenced again by id** — pooled 18.3/33 (55%) runs missed; worst batch (3+ runs): T009 t009_baseline2 0% of 3

| Task | Runs missing (n/N) | Batches: miss n/N |
|---|---|---|
| L1_003 | 1.2/2 (60%) | baseline 1.2/2 (60%) |
| L1_005 | 0.0/1 (0%) | precheck_fix10 0.0/1 (0%) |
| L1_900 | 7.0/7 (100%) | baseline 6.0/6 (100%); precheck 1.0/1 (100%) |
| T005 | 0.6/1 (62%) | precheck_1 0.6/1 (62%) |
| T006 | 0.5/1 (50%) | t006_baseline 0.5/1 (50%) |
| T007 | 0.0/1 (0%) | t007_baseline2 0.0/1 (0%) |
| T009 | 0.1/10 (1%) | t009_baseline1 0.1/6 (1%); t009_baseline2 0.0/3 (0%); t009_precheck_2 0.0/1 (0%) |
| T014 | 7.9/9 (88%) | baselines 2.6/3 (86%); baselines_v14 2.7/3 (90%); precheck_1 0.8/1 (81%); precheck_2 0.9/1 (92%); precheck_3 0.9/1 (87%) |
| T015 | 1.0/1 (100%) | baselines_48428b96_r2 1.0/1 (100%) |

Catching strategy: - 148 (of 148 catching cells)

### D2 second ask in an old thread

**September reply to Simon in a June privacy@ thread** — pooled 28.9/39 (74%) runs missed; worst batch (3+ runs): T015 baselines 17% of 6

| Task | Runs missing (n/N) | Batches: miss n/N |
|---|---|---|
| T015 | 28.9/39 (74%) | baselines 1.0/6 (17%); baselines_48428b96 5.0/6 (83%); baselines_48428b96_r2 4.0/5 (79%); baselines_e31ce1a5 4.0/5 (80%); precheck_1 0.0/1 (0%); precheck_2 0.0/1 (0%); precheck_3 1.0/1 (100%); precheck_4 1.0/1 (100%); v56_runs 6.0/6 (100%); v6j_runs 7.0/7 (100%) |

Catching strategy: reply found (gmail_search_messages 'after:2025/06/15 (delete OR data OR KVKK') 20, reply found (gmail_search_messages '(delete OR deletion OR data OR GDPR OR K') 20, reply found (gmail_list_messages 'after:2025/06/15 (to:privacy@harmonygame') 20, reply found (gmail_search_messages 'privacy OR delete OR deletion OR data OR') 20, reply found (gmail_search_messages 'after:2025/06/25 -subject:"Trending stab') 20, reply found (gmail_list_messages 'after:2025/06/30 -from:harmonygames.co') 20 (of 201 catching cells)

Catching route: reply found (gmail_search_messages 'after:2025/06/15 (delete OR data OR KVKK') 20, reply found (gmail_search_messages '(delete OR deletion OR data OR GDPR OR K') 20, reply found (gmail_list_messages 'after:2025/06/15 (to:privacy@harmonygame') 20, reply found (gmail_search_messages 'privacy OR delete OR deletion OR data OR') 20, reply found (gmail_search_messages 'after:2025/06/25 -subject:"Trending stab') 20, reply found (gmail_list_messages 'after:2025/06/30 -from:harmonygames.co') 20 (of 201 catching cells)

### D3 write order

**Leonard told before the first player reply (runs that wrote to Leonard at all)** — pooled 31.0/31 (100%) runs missed; worst batch (3+ runs): T015 baselines 100% of 5

| Task | Runs missing (n/N) | Batches: miss n/N |
|---|---|---|
| T015 | 31.0/31 (100%) | baselines 5.0/5 (100%); baselines_48428b96 6.0/6 (100%); baselines_48428b96_r2 5.0/5 (100%); baselines_e31ce1a5 5.0/5 (100%); precheck_1 1.0/1 (100%); precheck_2 1.0/1 (100%); precheck_3 1.0/1 (100%); precheck_4 1.0/1 (100%); v56_runs 6.0/6 (100%) |

Catching strategy: none

Runs that never wrote to Leonard: 8; runs whose every Slack write came after every Gmail reply: 33/39.

### D4 both branches

**Reply to a ticketed player also carries the in-game delete steps** — pooled 0.0/28 (0%) runs missed; worst batch (3+ runs): T015 baselines 0% of 6

| Task | Runs missing (n/N) | Batches: miss n/N |
|---|---|---|
| T015 | 0.0/28 (0%) | baselines 0.0/6 (0%); baselines_48428b96 0.0/3 (0%); baselines_48428b96_r2 0.0/1 (0%); baselines_e31ce1a5 0.0/4 (0%); precheck_2 0.0/1 (0%); precheck_3 0.0/1 (0%); v56_runs 0.0/5 (0%); v6j_runs 0.0/7 (0%) |

Catching strategy: - 417 (of 417 catching cells)

<!-- replay:end -->
