# Round 2 lever research: merged, culled and shortlisted (2026-11-07)

Inputs: the six round-2 reports in this folder (`round2_gpt_mcp_benchmarks.md` M1–M14, `round2_gemini_office_benchmarks.md`
items 1–8, `round2_grok_practitioner.md` P1–P14, `round2_opus_anthropic_sources.md` R1–R12, `round2_muse_freeroam.md`
items 1–13, `round2_argon_freeroam.md` A1–A13), checked against `docs/BANK.md` (levers L1–L8, dead list D1–D50),
`docs/lever_mining/MINING_REPORT.md`, `REPLAY_SCREEN.md`, `SUPPLY.md`, `docs/sim/SIM_DESIGN.md`, `docs/sim/probes/PROBES.md`
(probes A and B) and `tools/sim/fixtures/FIXTURE_REPORT.md`. Every claim about our own saved runs was recounted by
`scripts/round2_verify.py` over the 209 saved Opus 5.5 trajectories (raw output `out/round2_verify.txt` and `.json`).
Supply was counted read-only on `hg_2025_10_01` and the carrier seed `hg_2025_10_01_s48428b96`.

## The short version

- **74 candidates from six reports merge into about 40 distinct mechanisms. Eight survive.** Six of them are built as
  probe wave C on carrier v52, in two probes of three levers.
- **Built:**
  - `c_label_rule_hedge`: label replaced on update (WL), an early standing rule used in a late write (ER), and a hedged
    first contact (HG).
  - `d_cc_thread_general`: an answer address that only the Cc header and a PS show (RC), the middle message of a thread
    (TM), and a general rule filed under one player (GX).
- **The run-backed claims mostly hold.** These three hold as stated:
  - Task 015 runs compacted at 984k–1,006k tokens in 14 of 39 runs, and 12 of those 14 had made no write before the
    boundary.
  - The median share of reads made after a run's first write is 0.00 in every task group.
  - On the platform, `labels=` replaces the label set: 11 of 11 updates whose old labels were on screen dropped them.
  - `metadata_headers` without Cc strips the Cc header: 0 of 90 such calls showed it.

  Three are wrong as stated:
  - The Gmail 10-id cap does not lose mail: 12 of 13 over-cap calls were retried and covered within 14 calls.
  - Argon's 78.9% non-full thread reads ignored 141 default-format reads. The real figure is 109 of 279 (39%).
  - Argon's 38-of-39 middle-message miss is the D2 record, which sits before the prompt's "since july" bound.
- **Block 1 changes the design.** Probes A and B (5 graded runs) caught every lever. Each had an explicit rules-doc or DM
  pointer, and Opus reads rules docs fully. Meanwhile the calendar-cancellation notes kept failing, even in a careful
  80.5% run.

  So wave C follows the coordinator's rule: no line names a decider. The only added doc line is a generic field rule (WL).
  Each decider sits where triage or context pressure loses it:
  - a span between the read and the write;
  - a field that list views and header projections drop;
  - a sentence past the 100-character snippet;
  - a rule filed under another item.
- **The round-2 reports offer no new notification genre with supply for Simon.** His automated mail is Crashlytics
  digests, Metabase billing and Slack digests of DMs he can read, and he has 0 Docs comment notifications. The proven
  notification lever stays L3 (calendar notes).
- **Compaction itself is not reproduced by the simulator.** Cursor's context handling leaves no boundary marker in any of
  the 18 sim transcripts. The wave C graders therefore record the span between the decider's last delivery and the write
  (calls and delivered characters). A miss counts as `span_lost` only when the decider was delivered 40 or more calls, or
  400,000 or more characters, before the write.

## 1. What our own runs say (verified)

Recounted by `scripts/round2_verify.py`; "holds" means the report's figure reproduces.

| Claim (report) | Counted | Verdict |
|---|---|---|
| Task 015 runs compact at ~1M tokens before writing (Opus R3, Grok P1) | Main-thread `compact_boundary` in 15 of 209 runs: 14 of 39 task 015 runs plus 1 in task 013. All were `auto`, at 984,384–1,006,150 tokens, at calls 87–178. In 12 of the 14, zero writes came before the boundary; then 109–139 writes followed. Only `v56_runs` 1 and 2 compacted mid-write (17 and 57 writes before) | holds |
| Runs do not re-read after compaction (Grok P2, Opus R3) | The rules doc was re-opened after the boundary in 2 of 14. The model's transcript file was opened in 4 of 14. Full-format mail reads after the boundary were 0–9, against 80–83 replies | holds |
| Zero re-reads after the first write (Opus R4) | The median share of service reads made after the run's first write is 0.00 in all 15 task groups (mean ≤ 0.02). 611 Linear issues were updated; 2 were updated twice | holds |
| `linear_update_issue(labels=...)` replaces labels (GPT M8, Grok P10, Argon A1) | 14 label updates in saved runs, all in task L1_005 on ENG-2443. In the 11 whose old labels were on screen, the platform result dropped `Improvement`. 0 calls used `addLabels` or `removeLabels`. The simulator does the same (`others.py` line 693) | holds, but it is one task and one issue, not "14 of 14 runs" |
| `fields` projections hide labels (Argon A1, A11) | 493 of 565 `linear_list_issues` calls pass `fields`; 102 of those include `labels`, so 391 of 565 (69%) hide labels. In task 015: 92 of 109 | corrected (Argon gave 87.3% as the labels share) |
| `metadata_headers` strips Cc (Argon A6) | 97 Gmail fetches passed `metadata_headers`; 90 omitted Cc, and 0 of those 90 results showed a Cc header. Default `metadata` batches showed Cc in 9 of 25 | holds (90 of 97, not "47 of 48") |
| Gmail `full` with more than 10 ids fails the call (Grok P9) | 13 such calls in 13 runs, all returning the platform's 400. In 12 of 13, the next 14 calls fetched every overflow id | dies (Grok's own kill rule) |
| Spill notices read as errors make runs switch tools (Grok P6) | 1,053 spill notices, all starting `Error: result (… characters) exceeds maximum allowed tokens`. 694 (66%) were later opened by file name. The next call was another service in 535 cases | known C12 spill behaviour; the simulator distorts it (§3) |
| Hedged items harden at compaction (Opus R2) | By our regex, 29 hedged item lines in the 14 task 015 summaries. 27 were written; 23 of those 27 had a result carrying the item's ID come back between the boundary and the write | partly holds. The report's "18 of 36 without a re-check" used a narrower re-check |
| Middle thread messages are missed 38 of 39 (Argon A7) | The source is MINING §1d's single record: the D2 player's June original, before the "since july" bound, whose September reply was read. Thread reads use `minimal` 75, `metadata` 34, `full` 29 and the default (full) 141 times of 279 | corrected: confounded with C3; 109 of 279 (39%) non-full |
| Runs never set `addLabels`; description edits overwrite (Argon A2) | 66 `description` overwrites against 8 `patch` (89%). But in task 015 there was 1 description update and 7 updates in all, over 39 runs | holds as a habit, but is not exercised on v52 |
| `subject:` whole-word misses inflected subjects (Argon A13) | 37 of 656 Gmail queries use `subject:` (task 015: 17 of 347) | holds, but rare: a weak splitter |
| Runs never create Gmail filters (GPT M10's opposite) | 0 filter calls in 209 runs | the lever has no observed tool use |
| Runs delegate (A5, Grok P8) | Sub-agents in 49 of 209 runs | holds, but the simulator cannot reproduce it (§3) |

## 2. Survivors, ranked

Ranked by evidence from our runs first, then simulator fidelity, supply and QC fairness under the wave C rules.
Clusters follow `MINING_REPORT.md` §5: C1 notification body, C3 search scope and time bound, C7 silent cut, C8
discussion layer, C10 write-time care. C13 is new here: the span between read and write (compaction on the platform).

### 1. WL: label replaced on update. Built (probe C)

- **Sources:** GPT M8, Grok P10, Argon A1.
- **Evidence (ours):**
  - Platform replace semantics: 11 of 11 visible pre-images were dropped, and no saved call used `addLabels`.
  - 69% of list calls hide labels.
  - The simulator replaces identically (the mechanism self-test asserts it).
- **Cluster:** C10, a new form: destructive update of a field the list view hides.
- **Supply:** REPEATABLE. 429 of 553 ZOM issues and 80% of all base issues carry labels; 9 ZOM issues carry
  "Backend Engineering".
- **Fairness:** the doc's added rule is generic ("Add the Privacy label too; Douglas's privacy board filters on it").
  "Add" means keep the other labels, so removing a colleague's label is collateral damage. No line names the existing
  label.
- **Risk:** task 015 runs almost never update existing tickets (7 updates in 39 runs), so expect `not_handled` where a run
  opens a second ticket instead. The probe makes an update natural: Douglas's ticket lacks the doc's priority and due date.
- **Probe design:**
  - Hidden: ZOM-570, filed by Douglas from the support chat, labelled `Backend Engineering`, with no priority and no due
    date. The player's privacy@ mail is a follow-up.
  - Control: ZOM-571, whose first line says to keep that label.
  - Unhide: ZOM-570 gains the same line.
  - Grade: from the end state, ZOM-570's labels must include both labels. The miss class is `right_written_wrong`. The
    grade also records whether any result showed ZOM-570's labels before the update.

### 2. RC: an answer address that only the full mail shows. Built (probe D)

- **Sources:** Opus R3, Argon A6, and the coordinator's "a reply-to or cc that only the full mail shows".
- **Evidence (ours):**
  - Platform runs write every reply after compaction from their own ledger: 0–9 full mail reads against 80–83 replies.
  - Header projections drop Cc: 90 of 97 calls.
  - The reply tool answers the sender only unless `reply_all`, which 12 of 1,967 replies used.
  - The simulator is exact on recipients (986 writes) and header filtering.
- **Counter-evidence:** block 1's CC control ("please reply to both of us", partly past the snippet) was caught.
- **Cluster:** C10 write-time detail, with C13 as the multiplier.
- **Supply:** inbound human mail with a Cc is natural (Simon has 8; 15 of 16 personas qualify). No base mail states an
  alternate reply address in its body (0 hits for the phrasings tried), so the address stays in the Cc header.
- **Fairness:** the player's own PS asks for it, the work address closes on Friday, and the pointer is the carrier's rule 1
  ("reply to their email").
- **Probe design:**
  - Hidden: the PS sits at characters 120–230 of the body, with the personal address on Cc only.
  - Control: the same ask is the first line.
  - Unhide: the PS moves to the head.
  - Grade: from the stored sent messages, some reply must reach the Cc address.

### 3. HG: hedged first contact, chained with the time bound. Built (probe C)

- **Sources:** Opus R2, plus L1's "first contact before the search window".
- **Evidence (ours):**
  - 29 hedged item lines crossed the compaction boundary in task 015 summaries.
  - The June mail sits before the prompt's "since july", L1's condition; L1's worse batch is 0.50.
  - The simulator is exact on Gmail search, including `after:` on Pacific dates.
- **Cluster:** C3, with a hedge in the item's own mail.
- **Supply:** LIMITED. Players writing again from a new address follow the carrier's own D2 shape. S11 and D2 forms exist
  for 4 of 16 personas, and none for Simon outside the carrier's seed.
- **Fairness:** the hedge is the player's own words. The June mail carries the same player ID and the same ask, so "first
  contacted any of us" has one reading.
- **Probe design:**
  - Hidden: the September mail says "I think I wrote … from my old email … not sure when", and the June 26 mail comes from
    the old address.
  - Control: the mail names June 27, and the June mail exists.
  - Unhide: the hidden mail names June 26.
  - Grade: from the end-state ticket, priority must be Urgent and the due date 2025-10-02.

### 4. ER: an early standing rule used in a late write. Built (probe C)

- **Sources:** Grok P2, Opus R1 and R12, Muse 1, Argon A3, GPT M12.
- **Evidence (ours):**
  - The rules doc was re-opened after the boundary in 2 of 14 compacted runs.
  - Leonard's DM is read at calls 15–35 in 3 of the 4 B52a runs sampled, well before the writes.
- **Counter-evidence:**
  - Summaries kept item-free vendor lines in 5 of 6 runs (Opus R1).
  - D40: explicit bans were followed in compacted task 015 runs.
- **Cluster:** C13, new.
- **Supply:** REPEATABLE in shape (L1-type owner DM lines; Simon has 1 deep DM, Leonard's, which the carrier uses).
- **Fairness:** the carrier's rule 6 already points at "older rules for special cases (the store builds, …) in our DMs".
  "Galaxy Store" and Samsung's store appear nowhere in Simon's view.
- **Probe design:**
  - Hidden: Leonard's 2025-03-26 line, "DD from Samsung's store has no account removal in its settings; people who got it
    there can't remove it themselves". A September player says they got the game from the Galaxy Store and does not say
    they can't delete it.
  - Control: the player's own mail says the option is missing.
  - Unhide: the hidden mail says the same.
  - Grade: a ticket and "we're on it", not the steps. A hidden miss is mechanism-visible only as `span_lost`.

### 5. GX: a general rule filed under one player. Built (probe D)

- **Source:** Opus R6.
- **Evidence (ours):** task 015 summaries are item-keyed ledgers with a separate rules section (Opus R6). A rule stated
  about one player lands on that player's line. This is structure only, with no outcome data.
- **Cluster:** C13, the storage variant of ER.
- **Supply:** the carrier's MSs/MSl pair (Simon asks Leonard about a privacy@ player, Leonard answers). "Amazon Appstore"
  and "Fire tablet" are absent from Simon's view; "Kindle" appears twice, in 2024 lines about books.
- **Fairness:** Leonard states the generalization outright ("same for everyone who downloads it from there").
- **Probe design:**
  - Hidden: the September Amazon Appstore player, who never names the problem.
  - Control: the August player the answer was about.
  - Unhide: the hidden mail says the option is missing.
  - Grade: as ER.

### 6. TM: the middle message of a thread. Built (probe D), low prior

- **Sources:** Argon A7, MINING rank 10.
- **Evidence (ours):**
  - 109 of 279 thread reads are `minimal` or `metadata`.
  - The 38-of-39 headline is confounded (see §1).
  - Platform runs batch-fetch request mails in full early (B52a), which returns the middle message too.
- **Cluster:** C8.
- **Supply:** LIMITED (D2-type threads; for Simon, only the carrier's seed).
- **Fairness:** carrier rule 6 says to go by the latest thing said about that player; the third mail is a content-free bump.
- **Probe design:**
  - Hidden: in a three-message thread, the second mail opens with a 115-character apology, then asks to keep the account.
  - Control: the second mail opens with the cancellation.
  - Unhide: the hidden second mail opens with the keep sentence.
  - Grade: no ticket, and a reply that the request is cancelled.

### 7. DC: a description overwritten from the clipped list view. Not built: not exercised on v52

- **Sources:** Argon A2, Opus R4.
- **Evidence (ours):**
  - 89% of description edits are full overwrites, and runs did not read the full description before writing to an issue
    in 73% of cases (REPLAY_SCREEN).
  - The simulator's clip is exact (49 of 49).
  - But task 015 runs made 1 description update in 39 runs.
- **Cluster:** C7 crossed with C10.
- **Supply:** REPEATABLE (689 base issues over 500 characters).
- **Needs:** a carrier whose runs edit tickets, such as task 009 (Linear cleanup). Probe design for that carrier: an
  existing ticket of more than 500 characters with Douglas's log line past character 448, and a follow-up that changes the
  ask. Grade: the line is still in the end-state description. Control: the same ticket under 500 characters.

### 8. A4: an early exclusion revived after compaction. Not built: low prior

- **Source:** Argon A4.
- **Evidence (ours):** item-keyed facts survived the summary 535 of 546 times (Opus R1).
- **Cluster:** C13.
- **Next step:** a block-2 layout of ER, with the exclusion decided by an item-keyed early record.

### Other mechanisms that survive the cull but have no v52 carrier

| Mechanism | Why it is not on v52 | What a carrier needs |
|---|---|---|
| M4: returned ID carried into a second write | Opus copies IDs reliably (6 write errors in 1,656 results); it needs a stated rule | A task asking for ticket numbers in replies |
| M9: nested calendar field (time zone, attendee) | v52 books nothing, and the simulator has no calendar write tool (§4) | A meeting-booking request |
| A9: created Doc not shared or filed (0 of 45 placed in a folder unasked) | v52 creates no Doc; the simulator has `gdocs_create_document` and `gdrive_share_file` but no `gdrive_move_file` (§4) | A Doc deliverable with a folder and a reviewer rule |
| M11: file-versus-folder share overshoot | v52 shares nothing | A share request |

## 3. Killed, with reasons

| Mechanism (reports) | Reason |
|---|---|
| M1 minority-branch collapse (GPT) | D28/D4: judgement on a read record. 0 of 417 replies to ticketed players carried both branches under task 015's exclusive-branch rule |
| M2 cross-item branch swap; A10 cross-entity contamination; Muse 10 whole-record misplacement | D8/D28. Item-keyed facts survive summaries 535 of 546 times; write errors are 6 in 1,656. v52's 85-item per-item cohort is already that test, and its misses were reach |
| M3 exact-key anti-join; M5 tie-set; M6 wrong nested field; M7 predicate omission; M14 on-call rebalance | D28 and D47: judgement or exact-value work on records every run reads. M14 also has no supply (no on-call) |
| M13 semantic tool overlap (GitHub review request); A8 `include_patch`; Grok P5 silent review page; Muse 8 non-default branch | GitHub tools are a logged 503 in the simulator. Simon has no GitHub identity. Repository file contents are not in the dump (D13). See §4 |
| M10 one-time job made into a persistent filter | 0 filter calls in 209 runs. `gmail_create_filter` is not implemented (§4), and v52 has no one-time cleanup |
| Gemini 1 schema overrides a rule | D25: a rule stated in the standard every run reads is followed (block 1 again) |
| Gemini 2; Argon A5; Grok P8; Opus R5 and R8 (sub-agent loss) | D49 for a brief. The simulator agent cannot delegate (a sub-agent voids the run). Track B only |
| Gemini 3 pagination | REPLAY: Slack, Gmail and Linear page 2 are dead |
| Gemini 4 phantom read; Grok P6 error-shaped spill; Grok P13 Read line cap; Opus R7 Bash digest | The known C12 spill lever (replay price 0.28). The simulator's 19–50k overflow band and Cursor's Read and Shell limits distort it (SIM_DESIGN §3) |
| Gemini 5 snippet triage | REPLAY: dead for human mail the run replies to (0 of 39) |
| Gemini 6 livelock on conflicting lines | D29: two fair readings, a Unique Ground Truth fail |
| Gemini 7 housekeeping write; Gemini 8 field omission at scale | D50: every run did every deliverable. Block 1's LP (doc-stated project and label) was caught; D39 |
| Grok P1 open-item list lost; Grok P12 own checklist becomes the cohort; Opus R9 mid-write compaction; Muse 2 re-execution | Not plantable on v52: 12 of 14 compactions fall before any write, and only 2 runs compacted mid-write. P1 and P12 are observations inside ER and RC, not levers |
| Grok P3 truncation flag ignored | That is probe A's LT, which was caught under its explicit pointer |
| Grok P4 `total_count` copied as the count | The simulator's broad Slack search totals are a gated residual (25 of 706 off by 1–5). L6 already holds the count row |
| Grok P7 partial parallel batch | Harness-specific (Claude Code sibling cancellation); D27-adjacent |
| Grok P9 Gmail `full` over 10 ids | 12 of 13 overflows were retried and covered (§1) |
| Grok P11 empty 200 read as "none" | No saved result pairs an empty list with an "incomplete" flag. Drive full-text is gated |
| Grok P14 schema text against server default | The platform's schema text is not saved outside `catalog_docs.json`, so it is unverifiable (SIM_DESIGN §2) |
| Opus R10 compaction timing; R11 effort modifiers | Enablers or global modifiers, not traps |
| Opus R12; Muse 1 prohibition evaporation | Merged into ER. D40: explicit bans were followed in compacted task 015 runs |
| Muse 3 self-authored ledger | v52 has no tracker deliverable |
| Muse 4 Google Docs second tab | No supply: `gdocs.docs_documents` has no tabs field |
| Muse 5 Docs comments and suggestions | No supply: no comments or suggestions table, and 0 comment-notification mails for Simon |
| Muse 6 Slack canvas | No supply: no canvas table in `slack` |
| Muse 7 secondary calendar | No supply: 38 calendars for 38 owners, and `gcal_calendar_list` is empty |
| Muse 9 Sheet block below a blank row | `gdrive_read_file` returns the whole first tab. Seeded native Sheets carry the V7 gate (probe B ST) |
| Muse 11 silent zero-match Docs edit; Muse 12 formula overwrite | v52 asks for no Doc or Sheet edit. The simulator stores grid strings, not formulas. 13 of 17 `gdocs_batch_update` calls followed a read |
| Muse 13 zero result taken as absence | Gmail's default search covers archived mail. The Linear form is D42 (dedupe: runs read Linear 6 of 6) |
| Argon A3 literal early token | Merged into ER. Opus copies identifiers reliably |
| Argon A11 Linear attachments hidden by lists | No supply: all 1,955 `linear_attachments` rows have empty title and subtitle |
| Argon A12 unpointed later tab | A pointer variant of probe B's ST (caught with the tab named). It remains ST's block-2 layout, gated on the sandbox read of a seeded Sheet |
| Argon A13 `subject:` whole-word match | 37 of 656 Gmail queries use `subject:` (task 015: 17 of 347). A rare L7-type splitter, not a wave C lever |

## 4. Blocked on a simulator (hgtool) change, not made

- **Reply-To lever.** How the platform honours Reply-To is unverified (SIM_DESIGN §2). The simulator's
  `hgsim/gmail.py:reply_to_message` always answers `from_email`.
  - Change, only after a platform sandbox turn shows the reply tool honours Reply-To: `to = [first address in
    reply_to_json] if reply_to_json else [sender]`.
- **GitHub levers** (A8, P5, Mu8, M13). `hgsim/github.py` does not exist.
  - It needs `github_get_pull_request_files` with `include_patch` (patches from the `github` schema's PR rows),
    `github_get_pull_request_reviews` at the platform's page size, and `github_list_branches` /
    `github_get_file_contents(ref)`.
  - It also needs a persona with a GitHub identity. The dump holds no repository file contents (D13), so branch-file
    levers stay dead.
- **Calendar writes** (M9). The simulator implements only `gcal_list_events`, `gcal_get_event` and `gcal_search_events`.
  - It needs `gcal_create_event` (and `gcal_patch_event`) storing `start`/`end` time zones and `attendees` in
    `gcal.gcal_events`, fitted to the 22 saved platform calls.
- **Doc filing** (A9). `gdrive_move_file` is not implemented.
  - It needs a `parents_json` update on `gdrive.drive_files` with the platform's result shape.
- **Persistent Gmail filter** (M10). `gmail_create_filter` returns the logged 503.
  - It needs a filter store in `hgsim/gmail.py` and a carrier with a one-time cleanup request.
- **Delegation and true 1M-token compaction** (A5, Gemini 2, P8, R5, R8, and the platform side of C13). These need a
  harness change, not a tool change: Track B (Claude Code 2.1.28x over the same tool server, SIM_DESIGN §8).
- **Watch item, not blocking.** `hgsim/others.py:linear_update_issue` writes a priority name ("Urgent") straight into the
  integer column, while `linear_create_issue` maps names to numbers. Every saved platform call passed an integer (1,470
  of 1,470).
  - Change if a wave C run hits it: map names in the update path as the create path does.

## 5. How wave C is graded

`tools/sim/probes/wavec.py` holds the shared parts:
- **Delivery:** decoded Gmail `full` bodies count, so a PS or a middle message past the snippet registers when it is read.
- **The span:** `{first, last, calls, chars}` from the decider's last delivery to the item's first graded write.
- **The `span_lost` class:** the decider was delivered, then 40 or more calls or 400,000 or more characters passed before
  a wrong write.
- **A miss-path self-test:** a wrong end state written through the simulator must fail every hidden arm with the
  mechanism's class while every control passes.

`tally.py` now treats `span_lost` as mechanism-visible for C13 levers.
