# Lever mining over the saved Claude Opus 5.5 trajectories (2026-11-07)

This report mines the saved Opus 5.5 runs for record classes and write fields that Opus reliably fails to open,
search or set. It does not brainstorm. Every number below comes from a script in `scripts/` run over the archive
and the local PostgreSQL universe. The generated tables are in `out/`. "Known" means the class is already a lever,
kill condition or dead item in `docs/difficulty_council_2026-11-07/FINAL.md` or a lead in `evidence_internal.md`.

**The short version.**
- **Ten independent habit clusters can now be named, and twelve if two weaker ones hold.** The five known clusters
  stay. Mining adds four clear new ones, each seen in two or more tasks:
  - Slack's default `concise` format drops attachment cards, such as forwarded messages and integration posts.
  - Linear's list view silently cuts descriptions at 500 characters, and runs trust the cut.
  - Pull-request review and conversation comments are never opened unless the task points at the PR.
  - Runs read only the first page of Gmail search, Slack search and Linear lists.
  The write-time cluster (FINAL's C10) gains five more carriers. Default archive filters and spilled-file read-backs
  are the two weaker clusters.
- **The strongest new lever is the Linear description tail.** Runs saw 308 descriptions cut by the list view, in 31
  runs over 7 tasks, and opened 2 of those issues in full. On issues of 500–1,999 characters, the tail came back in
  only 4–17% of reads in tasks 011, 012, 014 and 015. Task 009's runs opened tickets one by one and got 95%.
- **The forwarded-Slack-message card is unsearchable and invisible in the default format.** In 89 of 110 runs (6
  tasks) a forwarded message with empty own text was on screen. Its content came back in 6 of 319 such cells (2%).
  Only 4 of 209 runs ever asked for the `detailed` format that shows it.
- **Write-time fields are the biggest untested pool.** On 2,772 ticket creations, runs never set a Linear project,
  set a label 28 times and set a relation once. They never placed a created Doc in a folder (0 of 45), rarely sent a
  thread reply to the channel too (30 of 354) and rarely cc'd anyone on new mail (5 of 267). No rubric ever asked
  for these fields, so the habit when a rules doc requires them is unmeasured. Measuring it needs the simulator.
- **Several plausible levers are dead on realism**, because the base has none of the record type: mail in Spam or
  Trash, trashed Drive files, calendar-event descriptions, channel topics, text in Slack files and Linear
  attachments.

---

## §0 Data used

**Runs.** The scripts hashed every trajectory file under `Archive/`. They followed the symlink from task 015's
`evidence/runs` into `MCP-harmony games/task/evidence/runs`, which is where task 015's runs actually live. That gave
**209 unique Opus 5.5 trajectories** (`claude-opus-5-5` or `[1m]`, read from each file's model field). Opus 4.8 and
`claude-opus-5` runs are excluded.

| Task | Persona | Runs | Batches | Used in |
|---|---|---|---|---|
| T015 privacy backlog | Simon | 39 | P1–P4, B21, B42 (5), B52a, B52b (5), B56, B6j (7 incl. `/hardness`) | A, B, C |
| T014 Q4 data-tool plan | Simon | 15 | P1–P3, batch 1, v14 | A, B, C |
| T013 art sprint plan | Claire | 8 | P1, P2, baseline | A, B, C |
| T012 roadmap lock | Claire | 13 | P1, two baselines | A, B, C |
| T011 board kit | Claire | 21 | P1–P3, three baselines | A, B, C |
| T009 Linear cleanup | Douglas | 14 | P1, P2, two baselines (`runN.json`) | A, B, C |
| T005–T008, reviews L1_002–L1_005, L1_900 | various | 99 | — | B, C only |

**Pass A, the attention map, covers the 110 runs of tasks 009 and 011–015.** For each run, the map holds every
record the persona can see in the pointed containers:
- the whole mailbox;
- every Slack channel or DM the persona belongs to, plus channels a third of the runs passed as an argument;
- Drive files shared with the persona or visible to the domain, with each Sheet tab as its own record;
- the persona's calendar events;
- the Linear teams the runs used or the persona works in.

That is 35k–205k records per task. Records come from the seeded copy of the universe the batch actually ran on:
- Task 015: `hg_2025_10_01_s{91e322ba, 5d5dd186, e31ce1a5, 48428b96, a269128d}`.
- Task 014: `s4ae40958` and `s52edf655`.
- Tasks 009 and 011–013: the copies that `tools/localdb.py run --seed` made from each task's final `5_seed.sql`
  (`sca0820b6`, `sf03fe405`, `sa484ddc5`, `s2daf656f`).

All databases were read with SELECT only.

**How "opened" is measured.**
- What the model saw is the visible text of every tool result. Gmail base64 bodies are decoded, JSON is unwrapped,
  and the main agent and sub-agents are kept apart.
- A spilled result counts only through what the run printed back. Its full payload is a separate "file only" layer.
- A record is **FULL** when a 6-word window unique to that record, taken from its late body, came back. It is
  **CUT** when the middle of the body came back but not its end. It is **PART** when only the header or snippet came
  back, and **LISTED** when only its ID came back.
- The Gmail snippet zone (the first ~120 characters) never counts as a full read.

**Check against the hand counts in `evidence_internal.md`.** The classifier reproduces them:
- calendar-note bodies read: B56 0 of 6 runs; pre-check 4 none; B52a runs 1 and 5 one each;
- B52b runs 1, 3 and 5 at 10–14 notes, and runs 4 and 6 at 3–4;
- B6j: only run 4 read most notes; B21: runs 4 and 6;
- Drive listers caught every unnamed doc (B52a run 6; B56 runs 1, 3, 5);
- task 014: the 2024 DM lines reached in 0 of 15 runs; Firebase notices opened in batch 1 by run 5 only, and in v14
  missed by run 6 only.

The validation script is `scripts/validate.py`.

**What I could not parse or map.**
- `gemini_1`, `gpt_1`, `grok_1`, `kimi_1`, `opus_1` and `sonnet_1` hold 0-byte trajectories. B42 run 4 and B52b run 2
  are missing.
- B56's v5.6 append has no cached database, so its appended records are not in B56's map.
- Tasks 009 and 011–013 record no batch-to-seed map, so each uses its final seed. Base records are exact; a seeded
  record an earlier version lacked would count as never touched.
- About a quarter of records (slack messages under 6 words, and pure template copies) have no unique 6-word window.
  They are "UNPROBED" and left out of every rate.
- The local dump has **no Linear comments** (runs read them on the platform), **no mail-attachment bodies**, no Drive
  comments and no repo file contents. Those layers come only from the trajectories' own results.
- Sub-agent reads count as reached, flagged `_SUB` in the cache.

**Rerun, in order:**
1. `scripts/lm_common.py`
2. `build_calls.py`
3. `extract_records.py <task>`
4. `classify.py <task>`
5. `features.py <tasks…>`
6. `report_attention.py`
7. `pivot.py PEER|SEEDED|ALL`
8. `tool_defaults.py`, `write_params.py`, `followthrough.py`, `habit_corr.py`
9. `validate.py` and `low_records.py <task>` for checks

The caches in `cache/` are large and can be deleted.

---

## §1 Attention map

Full tables: `out/attention_tables.md` (per task, three populations) and `out/pivot_{PEER,SEEDED,ALL}.md`
(cross-task). The three populations are:
- **ALL:** every probed record.
- **SEEDED:** records the task seeded, built to matter.
- **PEER:** records that at least one run of the same task read in full, so demonstrably relevant to the request.

The open rate is the mean, over records, of (runs that read it in full) ÷ (runs that had it).

**1a. The per-task baseline.** A peer-relevant top-level Slack message is read in full by 30–58% of runs (T015 32%,
T014 58%, T013 58%, T012 45%, T011 46%, T009 30%). A class is a lever lead when it sits well under its own task's
baseline in two or more tasks.

**1b. Peer-relevant classes opened in under 30% of runs, in two or more tasks** (open rate per task, records in
brackets):

| Class | T009 | T011 | T012 | T013 | T014 | T015 | Status |
|---|---|---|---|---|---|---|---|
| Slack thread reply | 24% (277) | 24% (1186) | 28% (1170) | 25% (1434) | 20% (130) | 9% (676) | Known: L5 / C4 (6 of 6 tasks) |
| Slack reply under a root on page 1 | 19% | 22% | 28% | 21% | 20% | 10% | Known: L5 (the root's page does not help) |
| Slack message >365 days old | 21% | 19% | 23% | 39% | 25% | 11% | Known: L1 / C3 |
| Slack top-level past page 10 | 22% | 17% | 16% | 31% | 20% | 9% | Known: P6 page depth, killed as a lever |
| Slack, archived channel | 25% | 36% | 25% | 35% | 45% | 11% | Known: S02 killed (right 4/4 once the channel is read) |
| Slack integration-bot post | 16% (49) | 23% (41) | 28% (33) | 30% (85) | – | 6% (5) | **NEW**: content sits in the attachment card (§2) |
| Slack bot card or link preview with empty own text | 7% | 27–28% | 27–32% | 24–34% | – | – | **NEW**: same mechanism |
| Linear issue, any | 53% (47) | 11% (79) | 24% (45) | 40% (25) | 19% (54) | 13% (97) | **NEW**: the list view cuts descriptions (§2) |
| Linear issue, 500–1,999 characters | 85% (7) | 5% (4) | – | – | – | 3% (4) | **NEW**: tail past character 500 |
| Gmail calendar invitation / cancellation (T015) | | | | | | 8% (8) / 21% (10) | Known: L3 / C1 |

**1c. Seeded records opened in under 30% of runs** (from `scripts/low_records.py`). All but two belong to known
clusters:
- **T015.** Calendar invitation and cancellation notices, 11 each, read by 0–26% of runs, with 74–87% of cells
  seen as a list row only: known L3.
- **T015.** Twelve Slack **digest mails** ("You've got 1 unread message") at 0%: a known C1 carrier, but new as a
  form. They are dead as a decider while the Slack original is readable, and alive only if the persona has left the
  original channel.
- **T015.** Two unnamed Drive docs at 21–25%: known L4.
- **T014.** The 2024 DM lines and the old-root replies at 0/15: known L1 and L5.
- **T011.** Thread replies at 10% and 29%, and "skate board" at 19%: known L5 and L7.
- **T012.** Three Turkish lines on page 4 of a DM at 23%: known L1/P6.
- **T009 and T013.** Thread replies: known L5.

**1d. Two classes that 1b cannot show, because no run ever opened them.**
- **Forwarded Slack messages whose own text is empty.** Runs had one on screen in 89 of 110 runs (all 6 tasks:
  T009 14/14, T011 19/21, T012 7/13, T013 8/8, T014 2/15, T015 39/39). The forwarded content came back in 6 of 319
  such cells. Forwards with a short own comment showed the comment but not the card ("CUT" 57 of 58 cells in T015).
  **NEW.**
- **Earlier message of a Gmail thread whose later reply was read.** One T015 player's first "delete account" mail
  was opened by 1 of 39 runs, while its later reply was opened. In T011, 8 of 44 such cells came back. **NEW but
  thin**: one record in each task.

**1e. Classes with no gap.**
- Colleague plain mail: T015 seeded 85–93%.
- DMs and group DMs: 36–65%, at or above baseline.
- Turkish text: no lower than English.
- The persona's own messages, and messages with a file attached.
- Recipient count, and To versus Cc.

Mail with an attachment, Reply-To set, or the Updates category looks low in T015 (8–15%). It is the calendar
notices again: they carry the `.ics`, the Reply-To and the label.

**1f. Spills and cuts (lead 7, known habit).**
- 88 of 110 runs had at least one record whose full text sat in a spilled file the run never printed.
- Long Slack messages were cut in only 4–16% of reads. Long mail (2,000+ characters) was cut in 3–22%.
- Linear issues over 500 characters were cut in 83–96% of reads (T011, T012, T014, T015). That is the list-view
  cut, not the run's own Bash slicing.

---

## §2 Read-tool defaults

Source: `out/tool_defaults.md` and `.json`, over all 209 runs. "Override" is how often runs changed the default. The
second-surface lever L2 (stop answer, then a reversal elsewhere) is in the bank already and is not repeated here.

| Tool and default | What it hides (measured) | Override | Verdict |
|---|---|---|---|
| Slack read, search and thread `response_format` (runs pass `concise`) | `concise` returns ts, text, channel, user and thread_ts only: no attachments, files, reactions or reply counts. A forward renders as `"text": ""`. One task-015 `detailed` read showed share cards and fallbacks. | `detailed` in 5 of about 8,200 Slack reads; 4/209 runs | **NEW lever** (forward card, bot card) |
| Slack search index | A forward with empty own text has an empty `text_fts` (200/200 sampled), so no search finds its content | — | Strengthens the card lever |
| `slack_read_channel` `include_activity_messages=false` | 1,614 activity messages in the base (joins, canvas updates, 16 purpose changes, 0 topics) | 6/2,337 calls | Dead on realism (no natural rule carrier) |
| `slack_read_channel`: no thread replies | Replies come only through search or a thread read | — | Known: L5 |
| Slack search `limit` (default 20) and `cursor` | 774 searches came back with more results waiting; 108 were paged | 35 cursor calls / 4,111 | **NEW**: first page only |
| `slack_search_channels` `include_archived=false` | Archived channels not listed | 37/160 calls (26/115 runs) | Known: archived channel (S02 dead) |
| Default Slack search scope | Covers DMs and group DMs (1,174 default searches returned DM hits) | — | No lever |
| Gmail search `max_results` (default 100) and `page_token` | 90 searches returned a next-page token; 2 were followed (51/53 runs left one unfollowed) | 2/612 | **NEW**: first page only |
| Gmail `format` on batch and thread reads | `minimal` or `metadata` return the ~100-character snippet. Thread reads used `minimal` 75, `metadata` 34, `full` 29 times | — | Known: L3 / C1 |
| Gmail `include_spam_trash=false` | Nothing: the base holds 0 Spam and 0 Trash messages for six personas | 0/612 searches | Dead on realism |
| `gmail_get_attachment` (separate call) | Attachment content | When the body points to it, 73/93 fetched (T014) | Weak |
| `linear_list_issues` description cut at 500 characters, no marker | 103/261 default-listed descriptions cut; the base has 689 issues over 500 characters | `maxDescriptionChars` 111/565, often set lower (0, 200, 300) | **NEW lever** |
| `linear_get_issue` | Full description by default (180/180) | — | The escape route |
| `linear_list_issues` `includeArchived=false` | 977 archived issues in the base (278 with a description over 200 characters) | 278/565 calls; 124/196 runs ever | **NEW, moderate** |
| `linear_list_issues` paging | 182 lists came back with more; 37 were paged (101/110 runs left one) | 33 cursor calls | **NEW**: first page only |
| `gdrive_search` returns titles; `sharedWithMe` rarely set | Bodies and unnamed docs | 36/541 calls (22 runs) | Known: L4 / C2 |
| `gdrive_search` `includeTrashed=false` | Nothing: 0 trashed files in the base | 2/541 | Dead on realism |
| `gdrive_read_file` on a Sheet | **Returns tab 0 only, as CSV, with no sign other tabs exist** (verified on "App Version Tracker": its iOS tab is absent). 147/356 spreadsheets have more than one tab; 937 later tabs hold data | `sheetIndex` 5/13 range reads (2 runs); `gdrive_list_sheets` in 20/209 runs | **NEW lever, thin** (2 multi-tab reads observed, 0 reached a later tab) |
| `gdrive_list_recent_files` paging | 14 flags, 2 followed | — | Inside L4 |
| `gcal_list_events` `showDeleted=false`, cap 250 | Cancelled events; 10 calls hit 250 and none was paged | `showDeleted` 4/22 | Known: L3's kill condition |
| GitHub PR comments and reviews (separate tools) | `github_get_pull_request_comments` was never called. Runs read PRs but no comments in 63/63 runs over 6 tasks; when a review pointed at PRs, 23/35 runs | — | **NEW lever** |
| Linear attachments, Slack files | Images, audio and video only; no text in the base | — | Dead |
| Bash read-back of spilled files | Each message cut at 250–500 characters (lead 7); measured cut rates in §1f | — | Known habit, weak lever |

**Paging, across services** (`out/followthrough.md` §4): runs that got a next-page flag, and runs that left one
unfollowed.

| Tool | Runs with a flag | Left one unfollowed |
|---|---|---|
| Slack channel reads | 180 | 175 (but 48% of flags were followed) |
| Slack search | 149 | 148 |
| Linear lists | 110 | 101 |
| Gmail search | 53 | 51 |
| Drive recent | 12 | 12 |

GitHub PR search is the exception: 223 of 276 flags were followed.

---

## §3 Write parameters

Source: `out/write_params.md` (all 209 runs). An optional field set in under 10% of writes is a candidate when a
rules doc could fairly require it.

| Write tool | Optional field | Set in calls | Set in runs | Base prevalence | Candidate |
|---|---|---|---|---|---|
| `gmail_reply_to_message` | `reply_all` | 12/1,967 | 12/65 | No natural cc'd player mail in T014/T015 (0 replies to a cc'd mail) | Known: L8, still unmeasured |
| `gmail_send_message` | `cc` | 5/267 | 4/49 | — | **NEW** |
| `gmail_send_message` | `thread_id` (send inside a thread) | 53/267 | 7/49 | — | Weak (runs reply instead) |
| `gmail_send_message` | `attachments` | 6/267 | 2/49 | — | Only when asked (T014) |
| `linear_create_issue` | `project` | **0/2,772** | 0/68 | 2,209/3,687 issues (60%) have one | **NEW** |
| `linear_create_issue` | `labels` | 28/2,772 | 14/68 | 2,964/3,687 (80%) | **NEW** |
| `linear_create_issue` | `blockedBy`, `blocks`, `relatedTo`, `duplicateOf` | 1/2,772 | 1/68 | 152 relations (32 duplicates, 107 related) | **NEW** |
| `linear_create_issue` | `estimate`, `cycle`, `links` | 0/2,772 | 0/68 | 34 estimates | Low realism |
| `linear_create_issue` | `priority` / `dueDate` / `state` | 53% / 54% / 50% | 68 / 64 / 15 of 68 | — | Commonly set |
| `linear_update_issue` | `duplicateOf` / relations / `project` | 0/613 | 0/56 | as above | **NEW** (close as duplicate) |
| `linear_create_comment` | `parentId` (reply under a comment) | 0/802 | 0/65 | — | Weak fairness |
| `slack_send_message` | `thread_ts` | 157/354 | 90/188 | — | Common |
| `slack_send_message` | `reply_broadcast` (also send to channel) | 30/354 | 30/188 | — | **NEW** |
| `gdocs_create_document` and Drive moves | Parent folder (`driveFileId`, or no `gdrive_move_file` afterwards) | 0/45 | 0/45 | 23,257 folders | **NEW** |
| `gdrive_share_file` | `role` | writer 58 / commenter 11 / reader 6 | — | — | Set when asked |
| `gcal_create_event` | `sendUpdates` | 21/22 | 21/21 | — | Common |

No task's rubric ever graded a Linear project, label or relation, a Doc folder, a cc on new mail or the channel copy
of a thread reply. So every **NEW** row above records the habit **when the field was not asked for**. Whether Opus
sets it when a rules doc requires it has never been measured.

---

## §4 Ranked candidate levers

**Score** = open-rate gap × number of tasks with evidence × fairness (good 0.9, moderate 0.7, doubtful 0.5) ×
independence (0.5 when the lever leans on a known cluster). "Replay" means the saved trajectories can price it for
free (`tools/trap_replay.py`, or the cached calls here). "Sim" means a new run is needed, because no saved run met
the pointer.

### NEW, priced from the runs

| Rank | Lever | Habit (one line) | Evidence | Fair pointer | Seed cost | Realism (base count) | Correlates with | Price by | Score |
|---|---|---|---|---|---|---|---|---|---|
| 1 | **Linear description tail**: the decider is past character 500 of a ticket's description | Trusts the list view's silent 500-character cut and opens the ticket only when named | 2 of 308 cut descriptions later opened (31 runs, 7 tasks); tails of 500–1,999-character issues reached in 4–17% (T011, T012, T014, T015); 95% in T009, whose runs opened tickets one by one or raised `maxDescriptionChars` | "Each ticket's description has the owner's notes; go by them" (rules doc), with the item found through a list | One `UPDATE` or one issue row | 689 issues over 500 characters | New cluster (silent cut) | Replay for reach; Sim for the pointer | 6.2 |
| 2 | **Slack search, page 2**: the decider matches the natural search but ranks after the first page | Never follows Slack search cursors | 666/774 flagged searches unpaged; 148/149 runs; 15 tasks | Any task that sends the run to search Slack | One message plus crowding by natural matches | Natural (busy channels) | C3 search scope | Replay (rank in each saved query) | 5.2 |
| 3 | **Gmail search, page 2** | Never follows Gmail page tokens; widens `max_results` instead | 88/90 tokens unfollowed; 51/53 runs; 13 tasks | Mailbox-led tasks | One mail, old enough to sit past the cap | Mailboxes of 700–5,100 mails | C3; L1 when old | Replay | 5.1 |
| 4 | **Linear list, page 2** | Does not page Linear lists | 145/182 unpaged; 101/110 runs; 15 tasks | Team sweep tasks | One issue past the list cap | 2,270 ENG issues | C3 | Replay | 4.8 |
| 5 | **Archived Linear issue** holds the decider (closed and archived with its last note) | Leaves the default archive filter on | 72/196 Linear-listing runs never set `includeArchived`; 15 tasks | "Archived tickets still count" (rules doc) | One `is_archived` flag | 977 archived (278 with a description) | New, weak (default filters) | Replay | 4.4 |
| 6 | **Forwarded Slack message card**: the content lives only in a forward of a message from a channel the persona is not in | Reads the default `concise` format and never re-reads an empty line | Content reached in 6/319 seen cells; 89/110 runs saw one; 6 tasks; `detailed` used in 4/209 runs; search cannot find it | "Leonard forwarded me what the vendor said, in our DM" | One message with a share attachment | 683 forwards (521 with under 40 characters of own text) | New cluster (format layer) | Replay for reach; Sim, and a QC fairness read, for the pointer | 4.1 |
| 7 | **PR review or conversation comment** decides | Reads the PR record, not its discussion | 0/63 PR-reading runs opened comments (6 tasks); with a PR-centred pointer, 23/35 (3 reviews), so about 0.34 missed | "The reviewers' comments on PR #n are binding" | One comment row | 638 PR comments and 1,067 review comments over 80 characters | New cluster (discussion layer) | Sim (pointed price) | 2.8 |
| 8 | **Integration-bot card**: the decider is a CI or app post whose text is in the attachment | As rank 6 | Peer-relevant open 6–30% in 4 tasks (16, 23, 28, 6%) | "Check the build bot in #channel" | One bot message | 13,447 empty-text bot cards | Rank 6's cluster | Replay | 1.8 |
| 9 | **Later Sheet tab** | Reads the Drive export, which silently returns tab 0 | 0/2 multi-tab reads reached a later tab (2 tasks); `gdrive_list_sheets` in 20/209 runs | "The iOS numbers are on the second tab" (or no tab named, for a stronger form) | One tab row | 147 multi-tab sheets, 937 data tabs | Rank 1's cluster (silent cut) | Sim (too few reads) | 0.8 |
| 10 | **Earlier message in a Gmail thread** | Reads the newest message of a thread | 38/39 runs on one T015 record; 36/44 cells in 2 T011 runs | "The player gave the account ID in the first mail" | One mail | Common threads | Rank 7's cluster (layers) | Replay | 0.4 (thin) |
| 11 | **Spilled-file tail** (lead 7) | Prints spilled results with its own per-message cut | 88/110 runs left content in files; long Slack cut 4–16%, long mail 3–22% | none needed | Long message | Natural | Rank 1 (truncation) | Replay | 0.5 |

### NEW, write-time (cluster C10, unpriced: no run was ever asked)

| Lever | Unasked rate | Tasks | Fair pointer | Seed cost | Realism | Price by |
|---|---|---|---|---|---|---|
| Ticket filed in the named Linear project | 0/2,772 creates | 4 | Rules doc: "privacy tickets go in project X" | 0 (one rule line) | 60% of issues have a project | Sim; also check the backend writes it |
| Ticket carries the required label | 28/2,772 | 4 | "Label every player-data ticket Privacy" | 0 | 80% labelled | Sim |
| Duplicate closed as a duplicate of the original (relation) | 1/3,385 writes | 8 | "Close repeats as a duplicate of the first ticket" | 0 | 32 duplicate relations | Sim |
| Created Doc placed in the named folder | 0/45 | 5 | "Notes go in the Vendor reviews folder" | 0 | 23,257 folders | Sim |
| Thread reply also sent to the channel | 30/354 | 13 | "When you answer in a thread, also send it to the channel" | 0 | Natural | Sim |
| New mail cc's the named person | 5/267 | 4 | "Always cc Leonard on vendor mail" | 0 | Natural | Sim |
| Reply keeps the cc'd representative (FINAL L8) | 12/1,967 | 3 | as FINAL | 0 | No natural case yet | Sim; check the backend writes the cc |

### Known, re-measured here (FINAL.md levers)

| FINAL lever | What the attention map shows |
|---|---|
| L1 old rule, no shared word | T014 2024 lines 0/15 × 5 records; Slack >365 days peer-relevant 11–39% (5 tasks) |
| L2 stop answer, then reversal | Not measurable from attention alone; unchanged |
| L3 notification body | T015 invitations 5–8%, cancellations 19–21%, 74–87% of cells list-only; **new carriers**: invitation bodies, and Slack digest mails (0% of 12) |
| L4 unnamed Drive doc | T015 seeded docs 62% mean; listing in 12/39 T015 runs and 14/15 T014 runs |
| L5 old-root thread reply | Replies 9–28% peer-relevant in 6/6 tasks against 30–58% for top-level |
| L6 scale, L7 spelling, L8 reply_all | L7: "skate board" 19% (T011); L6 and L8 not measurable here |

### Dead on this mining (do not plant)

- Mail in Spam or Trash, and trashed Drive files: 0 natural records.
- Calendar-event descriptions: 0 events over 80 characters in six personas' calendars.
- Channel topics and purposes: 0 topics, 16 purposes.
- Slack file text and Linear attachment text: media only.
- DM exclusion from search: default search covers DMs.
- Mail attachments when the body points to them: 73/93 fetched.
- Archived Slack channels: S02 is already dead.

---

## §5 Independent habits after adding the new ones

`out/habit_corr.md` builds one indicator per run for each careful behaviour and correlates them **inside each task**,
so differences between tasks do not show up as habit links. The indicators:
- listed Drive;
- used the calendar;
- opened 3 or more threads;
- followed half or more of its next-page flags;
- used `detailed`;
- opened 3 or more Linear issues one by one;
- read PR comments;
- spawned a sub-agent.

Most pairs sit between −0.3 and +0.3:
- Drive listing against calendar use: −0.04.
- Drive listing against opening Linear issues: +0.02.
- Threads against paging: +0.03.
- Paging against opening Linear issues: −0.05.
- Drive listing against paging: −0.31, a negative link: runs that page do not list, and the other way round.
- The one high pair, calendar use against PR comments (+0.75), comes from a single review task with 14 runs.

| # | Cluster | Levers | Status |
|---|---|---|---|
| C1 | Notification bodies unread | L3, plus invitation and digest carriers | Known |
| C2 | Drive not listed | L4 | Known |
| C3 | Search-word scope and time bound | L1, L7 | Known |
| C4 | Old-root thread replies | L5 | Known |
| C5 | Satisfice on the first answer | L2 | Known |
| C6 | **Default `concise` format drops the attachment layer** | Forward card, bot card | **New**, 6 tasks |
| C7 | **Trusts a silent cut in the list or export view** | Linear description tail, later Sheet tab | **New**, 7 tasks (Sheet tab thin) |
| C8 | **Never opens a record's discussion layer** | PR comments, earlier thread message | **New**, 6 tasks unpointed (pointed price 0.34) |
| C9 | **First page only** | Slack search, Gmail search, Linear list (and the calendar cap) | **New**, 15 tasks; leans on C3 |
| C10 | Write-time optional fields | L8 plus project, label, relation, folder, channel copy, cc | FINAL's possible cluster, with 6 new carriers; unpriced |
| C11 | Default archive filter | Archived Linear issue | **Weak** (0.37 miss) |
| C12 | Spilled-file read-back cut | Spill tail | **Weak** (lead 7; cuts of 4–22%) |

**Count: 10 independent clusters firm (C1–C10), 12 if C11 and C12 hold.** That covers about **20 candidate levers**:
FINAL's 8, plus 11 priced here, plus 6 write-time carriers. About 16 of them pass realism and fairness on paper.

Two caveats:
- C9 must be shown not to collapse into C3 once seeded. A page-2 decider still needs words the run searches for.
- C6–C8 each rest on a default that one parameter defeats. That is the same fragile class as the Trello `fields`
  note in `PLATFORM_FACTS.md`. They are alive only while runs keep not using that parameter (4/209, 2/308 and 0/63
  today).

---

## §6 What needs the simulator

**Free replay is enough to kill or price reach.** The saved runs' own calls show whether a planted record would have
come back:
- the Linear tail (did the run `get_issue` that ID?);
- page 2 in Slack search, Gmail search and Linear lists (the record's rank in each saved query's result);
- archived issues (`includeArchived` per run);
- forward and bot cards (any `detailed` read of that channel);
- spilled-file tails (the run's own slice length against the decider's position).

Replay stays optimistic, as `evidence_internal.md` §4 warns, because a new seed changes the searches.

**The simulator is needed for:**
1. **Every write-time lever (C10).** No saved run was ever told to set a project, label, relation, folder, channel
   copy or cc, so the asked-for rate is unknown. Check first that the backend actually stores each field (the
   project, the cc on send and reply, `reply_broadcast`).
2. **The pointer effect on C6–C8.** Does "Leonard forwarded me…" make Opus notice `"text": ""` and re-read with
   `detailed`? Does "the reviewers' comments are binding" send it to PR comments (the review-task evidence says
   about 66% of runs)? Does "the owner's notes are in each ticket" make it open tickets? The fairness pointer is
   also a route (evidence §4 point 3), so these prices can only come from runs that saw the pointer.
3. **The later Sheet tab.** Only 2 multi-tab reads exist in 209 runs.
4. **A platform check** that `detailed` shows share cards in the platform build. One task-015 read did, so this is
   a confirmation, not a discovery. QC should also read the forward-card lever for fairness: content reachable only
   by a format switch may be judged a tool trick.
