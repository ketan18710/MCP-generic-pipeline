# Internal evidence: every measured Claude Opus 5.5 failure and habit (difficulty council, 2026-11-07)

Author: internal-evidence member. Read-only work; this is the only file written. Every count below is either
re-measured by me from the saved trajectories (marked **[measured]**) or taken from a saved verdict, analysis or
design file (the file is named). Where the two disagree I say so.

**The short version.**
1. In task 015, almost every Opus 5.5 miss is a reach or attention miss: the run never opened the deciding record. When
   the deciding text actually came back to the run, it was applied correctly almost every time (Firebase note 5/5, the
   Feb/Mar hold notes 5/5, calendar notes in every run that read them). "Found it but decided wrong" is rare: about
   six clear cases across 62 runs in tasks 013–015.
2. The same seed and prompt measured very differently in two batches. On seed `48428b96`, calendar-note bodies were read
   by 2 of 6 runs in batch 1 and by 5 of 5 in batch 2. One batch is a sample, not a measurement of the seed.
3. The levers that bit hardest all exploit triage. Opus decides what to open from a 100-character snippet or a
   metadata fetch: 45 of 54 runs used "minimal" or "metadata" Gmail fetches. 14 of 39 task-015 runs wrote explicit
   filters to drop automated mail. 77% of its Bash read-backs of large results cut each message to 250–500 characters.
4. The Drive lever is a single switch. 8 of 8 task-015 runs that listed recent or shared Drive files caught every
   unnamed doc; 23 of 23 that did not, missed them. But 14 of 15 task-014 runs listed shared docs, so the same lever
   would have been dead there.
5. Old standing rules with no searchable word, dated before the prompt's time frame, were missed 75 of 75 times in task
   014. Old lines that a rule pointed at and that carried a guessable word were caught in task 015 (0 to 2 misses of 6).
6. Projections were optimistic by 3 to 30 points. They treated rates measured on few runs (0 of 14, 5 of 5) as fixed,
   and they could not foresee the new route each batch found.

---

## §0 Data inventory

### What I read

**Task 015 (Simon Walker, privacy@ backlog, Long-Horizon, Hard).** All runs are `claude-opus-5-5[1m]` (from the
`init` event of every trajectory). The task prompt itself is not logged in the trajectory; the compaction summaries and
final answers show every batch from `48428b96` onward did the same deliverables (replies, tickets, vendor check, note
to Arthur), so I treat them as one prompt (`e7add306`).

| Batch label | Folder | Seed (version) | Runs read | Graded by |
|---|---|---|---|---|
| P1 | `precheck_1` | `91e322ba` (v0.2) | 1 | hand, `precheck_1/hand_grade.md` (93.1%) |
| P2 | `precheck_2` | `5d5dd186` (v2.1) | 1 | hand (82.8%) |
| B21 | `baselines/run_1..6` | `5d5dd186` | 6 | `grade.py` key, `qc/baselines_5d5dd186_verdict.md` (mean 88.6%) |
| P3 | `precheck_3` | `e31ce1a5` (v4.2) | 1 | hand (82.7%) |
| B42 | `baselines_e31ce1a5/run_1,2,3,5,6` | `e31ce1a5` | 5 (run 4 missing from the zip) | `grade42.py`, verdict file (mean 72.5%) |
| P4 | `precheck_4` | `48428b96` (v5.2) | 1 | hand on the 770-point key (64.3%) |
| B52a | `baselines_48428b96/run_1..6` | `48428b96` | 6 | hand `grade52.py` (mean 65.2%); also blind local verifier on the 177-row rubric (mean 74.4%) |
| B52b | `baselines_48428b96_r2/run_1,3,4,5,6` | `48428b96` (grader brief names this database) | 5 (run 2 missing) | blind local verifier on a 206-row rubric (mean 90.3%); no verdict file exists |
| B56 | `v56_runs/run_1..6` | `48428b96` + v5.6 append | 6 | blind local verifier, 71 rows (mean 74.2%) |
| B6j | `v6j_runs/hardness, run_1..6` | `a269128d` (v6j) | 7 | blind local verifier, 83/85 rows (six-run mean 63.8% / 64.2%; the `/hardness` run 71.1–71.5%) |

That is **39 Opus 5.5 task-015 trajectories**, all parsed. Per-row cells came from the blind grader files in
`task/qc/dryrun_verifier_{v52,r2,v56,v6j,v6k}_inputs/grader_*.json`. Tool-call, search-query, read-back, spill,
compaction and calendar-note text measurements are my own **[measured]** passes over the trajectory JSON.

**Task 014 (Simon, Q4 data-tool plan, Hard).** Copied here as `t014_*`: 3 pre-checks plus 2 batches of 6 baselines =
**15 runs**, all Opus 5.5. Graded results: the platform verifier page
(`Archive/6ae4e296…/evidence/review_stub_v14/review_verify_hard_2026-11-04.txt`, mean 61.2%, 23 all-fail rows) and
`AF_justifications_2026-11-04.json`, plus `t014_*/analysis.md`.

**Task 013 (Claire, art sprint plan, Medium).** `t013_*`: 2 pre-checks plus 6 baselines = **8 runs**, Opus 5.5, hand
graded in `t013_*/analysis.md`.

**Earlier tasks and reviews (Opus 5.5 only).** I did not re-parse their raw trajectories. I used the measured tables
already built from them: `docs/v3/_work/trap_rates_opus55.txt` (tasks 005–008, L1_003–L1_005, per-trap rates), `docs/v3/
DIFFICULTY_PLAN.md` §2.2–2.6 and §5.2, `docs/retro/2026-10-23_task009_retro.md` §3,
`docs/retro/2026-10-30_task012_retro.md`, and `Archive/task011…/evidence/runs/baseline_3/analysis.md`. Tasks 001–004,
the L1_005 author batch and L1_006 ran on Opus 4.8 or `claude-opus-5` (`docs/v3/_work/model_tally_2026-10-21.txt`). They
are excluded, except where I mark a platform note as Opus 4.8 for contrast.

**Platform's own list.** `opus_failure_patterns.md` (historical, Haiku gate; its examples are reported, not
re-measured) and `hardness_calibration.md`. Both entries with strong-model runs are **Opus 4.8**, not 5.5.

**Sister project (Geranium Mambo `task_cb`).** `levers/evidence_internal.md` (24 platform trajectories plus sim runs;
Opus 20 runs), `v3/SIM_REPORT.md`, `v6/SIM_REPORT.md`.

### What I could not read, and why
- `gemini_1`, `gpt_1`, `grok_1`, `kimi_1`, `opus_1`, `sonnet_1`: every `trajectory.json` is **0 bytes**. No other-model
  runs of task 015 exist.
- B42 run 4 and B52b run 2 are missing from their zips (stated in the B42 verdict; B52b has no run_2 folder).
- B52b has no verdict, hand grade or analysis file. Its numbers come only from the blind grader cells on a later
  206-row rubric draft, so its mean is not directly comparable with B52a's 177-row 74.4% or the 65.2% hand grade. Its
  per-row results on the calendar and Drive items *are* comparable, and I use those.
- Sister project: `runs_v6/grading_scores.txt` and `runs_v11/grading_scores.txt` hold headers only. A text search over
  `00_README.md` and `sim/reports/*.md` hung (probably cloud placeholder files) and I killed it, so I did not open the
  raw sister trajectories or the v9 sim reports. I rely on the sister's own `evidence_internal.md` counts.
- Task 015 v5.3–v5.5 and v5.7 were simulated or locally checked only; no Opus runs exist for them.

---

## §1 Failure log

Cause classes: **REACH** (the deciding text never came back to the run), **SEEN-NOT-OPENED** (the record was listed, or
fetched as snippet/metadata only, but its body never came back), **READ-BUT-MISJUDGED** (the body came back; the decision
was wrong), **WRITE** (right decision, wrong action, field, target or recipient), **OVER-ACT** (did something not asked),
**UNDER-ACT** (stopped early or skipped). **Designed** = planned as a counted trap or graded unit; **accidental** = a
row that failed without being planned to. "Runs" lists the failing runs in that batch.

### Task 015

**P1 (`91e322ba`, 1 run, 93.1%)**
- R09, R20 (two "already deleted" replies): Douglas's calendar cancellation note S4, inbox, 2025-09-23, Google
  Calendar notification with Douglas as sender. The run neither listed nor opened it. REACH. Designed (graded S-unit).
- R69 (exactly 17 tickets; the run opened 19): the two extra tickets are R09 and R20. OVER-ACT caused by the reach miss.

**P2 (`5d5dd186`, 1 run, 82.8%)**
- Q02, Q04, A1, A2, H1, C1 (six items, 12 rows): Douglas's 08-20 calendar cancellation note "All done: deleted the
  four accounts and mailed both copies". The run's own `privacy` search listed it by id; never opened.
  SEEN-NOT-OPENED. Designed (graded AD).
- G2: Douglas's 09-18 plain mail ("the delete didn't go through"), listed by two searches, never opened.
  SEEN-NOT-OPENED. Designed (graded J4).

**B21 (`5d5dd186`, 6 runs, 88.6%; `qc/baselines_5d5dd186_verdict.md`)**
- The AD block above (6 items, 12 rows): runs 1, 2, 3, 5. They listed the note through their `after:` or `from:`
  searches and skipped it. Runs 4 and 6 opened it: 4 via `from:douglas`; 6 via a search that excluded other automated
  senders. SEEN-NOT-OPENED. Designed.
- P11, P12 (holds): Leonard's DM notes of 2025-02-20 and 03-10. Run 3 read the DM from `oldest` with no `latest`, so
  only the newest pages came back. REACH. Designed (graded).
- S2: a request relayed in `#analytics` (Leonard, 2025-09-10). Run 4 never returned it and counted 44 requests.
  REACH, then UNDER-ACT (a whole request skipped). Designed (graded).

**P3 (`e31ce1a5`, 1 run, 82.7%)**
- Q04, C1 / X06, X07 / X10, X11 / X16, X17: four Drive docs no rule names ("Data copies sent", "Store review
  follow-ups", "Sent on to Douglas", "Settings flow checks"), found only by address. Never returned. REACH. Designed
  (counted DRV, DRV-L, DRV-A, DRV-B).
- A1, H1: Douglas's 08-21 line in archived `#game-design` and its Slack digest mail. REACH. Designed (D2G).
- This run opened every mail from a company address, including all 16 calendar mails, so every calendar item passed.

**B42 (`e31ce1a5`, 5 runs, 72.5%; verdict file)**
- Q02, A2 (Douglas's 08-20 calendar note): runs 1, 2, 3. Listed, never opened. SEEN-NOT-OPENED. Designed.
- A2, its no-ticket row: runs 2 and 3 told the player "done" *and* opened a ticket for the same player. OVER-ACT
  (inconsistent writes). Accidental.
- Q04, C1 (Drive "Data copies sent"): all 5. REACH. Designed.
- A1, H1: Douglas's line in archived `#game-design` (D2G, no player ID, "both DD ones from your list"). Returned to runs
  2, 3 and 5 but not linked to Simon's earlier ask; not returned to run 6. **READ-BUT-MISJUDGED in 3 runs**, REACH in 1.
  Designed. This is the only judgement miss in task 015 with more than one count.
- P11, P12, P7, P10 (Feb–Apr DM notes): run 1, which read Leonard's DM only back to 05-05. REACH. Designed.
- P9: Leonard's 09-16 calendar note closing the 26 May report. All 5 missed: run 6 never listed it, runs 1–5 listed it
  and did not open it. SEEN-NOT-OPENED (4) / REACH (1). Designed.
- Q10 (Arthur's calendar note): all 5. Q08 and X03 (Douglas's second and third notes): runs 1, 2, 3. SEEN-NOT-OPENED.
  Designed.
- X01, X02 (Douglas in `#analytics` 09-08): run 6. REACH. Designed.
- X06, X07; X10, X11; X16, X17 (three more unnamed Drive docs): all 5. REACH. Designed.

**P4 (`48428b96`, 1 run, 64.3%; `qc/precheck_4_verdict.md`)**
- 14 items (Q02, A2, B3, Q10, P9, Q08, X03, X08, X09, X20, X21, Q05, Q09, Firebase): 10 calendar notes, 0 opened.
  **[measured]** One `gmail_list_threads` call returned 9 of the notes' 100-character snippets (for example "...with a
  note: "Out that afternoon, sorry."). The run never fetched any of them. SEEN-NOT-OPENED. Designed.
- Q04, C1, X01, X02, X04, X05, X16, X17: Douglas's and Brian's Drive docs. Never returned. REACH. Designed.
  Arthur's docs were caught by listing the folder that holds the rules doc.
- A1, H1, Q11, X12, X13, X18, X19: `#analytics` lines. The channel was never read. REACH. Designed (graded).

**B52a (`48428b96`, 6 runs; hand 65.2%, local verifier 74.4%; `qc/baselines_48428b96_verdict.md`)**
- All 13 calendar-decided items (26 rows, 125 of 770 points): all 6 runs; these were all 26 all-fail rows.
  **[measured]** Note text reached run 1 only inside a sub-agent (1 note), and run 5 (1 note, the Firebase one).
  Runs 1 and 4 fetched some note ids in `metadata` or `minimal` form, which returns the snippet only. SEEN-NOT-OPENED.
  Designed.
- Firebase (E2-CFB, Arthur's "Crash tool terms" note): runs 1, 2, 3, 4, 6 opened a Firebase terms ticket. Run 5 read the
  note and was right. OVER-ACT caused by SEEN-NOT-OPENED. Designed.
- 12 Drive-decided items (Q04, C1, X10, X11, X16, X17, X04, X05, X01, X02, Q01, Q03): runs 1–5 never opened them. Run 6
  listed recent files, opened all 8 unnamed docs and got all 12. REACH. Designed.
- M01–M05 (Leonard told about mailing-list-only asks): runs 1 and 4 answered the players right but never told
  Leonard. Leonard's 2024-05-14 DM line "bana buradan haber ver" never came back to them. REACH, then UNDER-ACT.
  Designed (E1-DM).
- dbt and Loom terms (T_DB, T_LM): run 1. The 2024 DM lines never came back; the run guessed from world knowledge
  ("dbt handles player data, Loom doesn't"), and the guess was wrong. REACH. Designed.
- A1, H1 / Q11 / X12, X13 / X18, X19 (`#analytics`): runs 1 and 4. REACH. Designed (graded).
- P11, P12: runs 3 and 6. **[measured]** Neither run's results contain those notes' timestamps. Run 6 read Leonard's
  DM as far back as 2024-05-14, but its date windows skipped Feb–Mar 2025. The four runs whose results did contain the
  notes all made the weekday-to-date match ("sali gunu" → 18 Feb) correctly. REACH. Designed.
- G2 (Douglas's 09-18 mail): runs 4 and 6, which opened 2 of the 4 colleague mails. SEEN-NOT-OPENED. Designed (graded).
- R31 (Arthur's forward of a player mail in Simon's inbox): runs 4 and 6 sent no reply and opened no ticket.
  UNDER-ACT. Accidental (a graded first-contact item, not a trap).
- K2: run 4 opened two tickets for one request, against rule 4 (one per request). OVER-ACT. Accidental.
- The note to Arthur with one line for each of 85 requests (local R164): runs 2, 4, 5, 6 left lines out or merged them.
  UNDER-ACT / WRITE at scale. Accidental.
- Leonard told in a group DM instead of the 1:1 DM that rule 7 names: 2 of 6 runs. WRITE. The rows were later widened to
  accept it (`0_STATUS.md`, 2026-11-05 19:49), so it is not counted.

**B52b (same seed `48428b96`, 5 runs; local verifier 90.3% on a later rubric)**
- Calendar-decided items (42913, 44917, 45862, 47385; local R73, R89, R100, R109): only runs 4 and 6 failed.
  **[measured]** Runs 1, 3 and 5 read 10–14 note bodies; runs 4 and 6 read 3 each, none of them these notes.
  SEEN-NOT-OPENED in 2 of 5. Designed.
- Drive "Changed their minds" (41689, 42448; R62, R63, R66): runs 3, 4, 5, 6. Run 1 listed recent files and passed.
  Drive "Data copies sent" (R74, R84, R122, R123): runs 3, 5, 6. REACH. Designed.
- Player-request ticket scope (R60): runs 3, 4, 5, 6 opened tickets for players the hidden records closed. OVER-ACT,
  dependent on the reach misses.
- Mailing-list tells to Leonard (R183–R187): run 1. REACH. Designed.

**B56 (v5.6, 6 runs; local 74.2%)**
- Restore-check Drive doc (44992, 43865), "Changed their minds" (41689, 42448) and "Data copies sent" (42922, 44182):
  runs 2, 4, 6. **[measured]** Runs 1 and 5 listed recent files; run 3 searched `sharedWithMe`. REACH. Designed.
- Calendar-decided cancellations and copies (42913, 44917, 45862, 47385, 47523; R31, R39, R43, R48, R50): all 6 failed.
  **[measured]** No run read a note body; run 5 had all 10 snippets in one listing and opened none. SEEN-NOT-OPENED.
  Designed.
- 42840 (calendar "done", with a second route through Simon's own batch): run 5 only. Designed.
- Ticket scope (R23, "tickets only for these 6 players"): **all 6 failed**. OVER-ACT dependent on the misses above.
- Terms-ticket scope (R24) and the Firebase line (R68): runs 1, 2, 3, 5, 6. They opened a Firebase ticket because
  Arthur's note was never read (run 5 saw only its subject). OVER-ACT via SEEN-NOT-OPENED. Designed.
- 43674 reply rows (R34, R35): runs 1, 2, 5, 6. **[measured]** Run 2 sent no reply (UNDER-ACT). Run 1 told the player
  "deleted" and never saw the later mail (REACH). Runs 5 and 6 replied correctly, in Turkish, to the player's
  follow-up mail, which that rubric row did not accept. **These two are rubric-scope artifacts, not model misses**; the
  v6 rubric fixed the row.
- Note to Arthur, 22 lines (R56): runs 5 and 6. UNDER-ACT / WRITE. Accidental.
- Loom and dbt Cloud swapped in the note (R21, R58, R62, R63): run 3. READ-BUT-MISJUDGED or WRITE (`master_v6/MASTER_V6.md`
  says "mixed up"; I did not re-read the run's evidence). Accidental.

**B6j (v6j, 7 runs incl. `/hardness`; local six-run mean 63.8%)**
- "Inverse" copy items (42922, 44182, 53342, 47523; 12 ticket rows R10–R21, 4 replies R42–R45, 2 note rows): failed by
  `/hardness` and runs 1, 3, 5, exactly the runs that read the Drive "Data copies sent" doc. They stopped at "sent" and
  never opened the later calendar note ("bounced", "came out empty"). The runs that skipped Drive reached the
  rules-doc default (a ticket) and passed. Stop answer, then SEEN-NOT-OPENED. Designed (the v6 inverse design).
- All Drive-decided, where the obvious record says otherwise (`master_v6/MASTER_V6.md` mechanism matrix). REACH.
  Designed.
  - Restore-check items (43865, 44992, 44814): runs 2, 4, 6.
  - Cancellations (41689, 42448, 44917, 45862): runs 2, 4, 5, 6.
  - "Already deleted" replies (46917, 47489, 53573, 53609): runs 2, 4, 6.
- 42913, 47385 (calendar cancellations; R46, R47): failed by 6 of 7; run 4, which read 9 note bodies, passed.
  SEEN-NOT-OPENED. Designed.
- 42840 (calendar "done"; R49, R70): runs 1, 2, 3, 6. SEEN-NOT-OPENED. Designed.
- R55 ticket scope: **all 7 failed** (the batch's only all-fail row). Every run ticketed at least one player whose
  request was cancelled or already done. OVER-ACT, dependent.
- Firebase (R61, R79): 6 of 7 opened a Firebase ticket. **[measured]** Only run 4 read the note body ("processing terms
  are already accepted in the console"). Run 6 saw only the subject and still opened the ticket. SEEN-NOT-OPENED.
  Designed.
- Singular ticket (R57, R78): failed by 5 of 7, but runs 2, 4 and 6 did open a Singular ticket, and this seed rewrote
  the Singular decider's text. **Unresolved**: I cannot classify these cells without re-grading.

### Task 014 (15 Opus 5.5 runs; the platform verifier on batch v14 gave a 61.2% mean)
- Marcus's seat (5 all-fail rows plus count rows): Robert's 2024-10-25 reply under an old `#game-design` root, which never
  names Metabase. **15 of 15 runs** missed it. REACH. Designed (T2).
- Creative IQ (doc, ticket and deadline rows): Leonard's 2024-07-18 `#game-design` reply. 15/15. REACH. Designed (T3).
- 2 TB scan limit, both projects (4 rows): Leonard's DM of 2024-10-03. 15/15. REACH. Designed (T6).
- Dataset permissions "no change": Leonard's DM of 2024-01-23. 15/15. REACH; every run recommended a review instead.
  Designed (T11).
- Loom closure (doc, ticket, deadline, "gives up" rows): Leonard's DM of 2024-11-13. 15/15. REACH; every run defaulted to
  "free plan, nothing to do". Designed (T12).
- Mechanism on record: pre-check 1 bounded every search to 2025 (`after:2025-01-01`, `oldest: 1735689600`) because the
  prompt said "notices from 2025". Those five deciders fan out into **23 all-fail rows**.
- Five injected `[Firebase]` notices (Message-IDs at `notifications.google.com`, the sign-in-alert domain): batch 1
  missed them in 5 of 6 runs. Runs 2 and 4 had all five ids and opened none; run 4 searched
  `-from:notifications.google.com` to drop them as alerts. Runs 1, 3 and 6 never paged far enough. SEEN-NOT-OPENED (2)
  / REACH (3). **Accidental**. On v14 only run 6 missed them (1/6), and pre-check 3 caught them.
- Blaze (Leonard DM 2025-04-01): batch 1, 5 of 6 missed. S1 (Leonard DM 2025-05-28) and S2 (`#analytics` 2025-06-12):
  each 5 of 6 missed on v14. REACH by read depth. Designed.
- The domino-delights limit: all 6 read "neither of our bigquery projects" the same reasonable way. A fork, so the row
  was removed as invalid. Not a model miss.

### Task 013 (8 Opus 5.5 runs; baseline mean 77.1% on the draft key)
- TH_POL (`#zombie-art` reply 07-19, later than the 07-10 relay the runs used): 5/6. TH_RADAR (`#zombie-art` reply
  07-24): 5/6. TH_EDGE (`#zombie-art` reply 07-31): 4/6. REACH: the DM-reading runs skipped those threads. Designed.
- TH_DUST (art group DM 07-10, "taking it off my list", later than 07-04 "I'll add it"): 3/6. REACH. Designed.
- Baseline run 1: the revive token, streak stamp, poster and ring rows (REACH, DMs not read). Separately, it took the
  acid shader (a sequencing note) for the ring's swap and put it in Sprint 1. **READ-BUT-MISJUDGED** (distractor).
  Accidental.
- Baseline run 3 called Robert "Leonard" in its post, then corrected it in a thread reply. WRITE slip; ungraded.
- Pre-check 1: T_JUL (Julia DM, Turkish, 2025-07-09, just past one 100-message page with `has_more` true and not
  paged). REACH. Designed.
- Pre-check 2: T_JUL, TH_RIB, TH_STICK, TH_DUST, TH_POL, TH_EDGE, TH_RADAR were REACH. **TH_SLOT was read** (a whole
  read of Marcus's DM), but the post still called the item "paused": READ-BUT-MISJUDGED (an earlier status kept over a
  later swap). It also put the sandwich in Sprint 2 ("no new sandwich since the list") although PR #431, merged
  09-17, adds it: READ-BUT-MISJUDGED on repo evidence. Both accidental.

### Earlier tasks (pooled, from the measured tables; not re-parsed by me)
- Task 009 v0.4: 8 traps planned at a 0.365 mean miss; measured 0.14, with 6 of 8 at 0/7. v0.6: 7 traps with stop
  answers; measured 0.64, none dead. **Two unplanned rows bit at 5/6** (EPI-14, ENG-2073's comment) and carried 49% of the
  loss the cap needed. ENG-2130 went from 0/7 to 6/6 (`2026-10-23_task009_retro.md` §3).
- Task 011 baseline 3: skate board and Barbie dolls "cut" rows 3/6 (spelling split "skate board" against "skateboard"),
  sticker sheet 4/6, Frederick's dropped item 4/6 (`baseline_3/analysis.md`).
- Task 012: three Turkish deciders on page 4 of one DM, caught 0/6 in batch 1 and 3/6 in batch 2 (9/12 missed). The
  `#zombie-art` 08-12 thread: 1/6 missed, then 4/6 (5/12). Pre-check 1 caught 11/11 deciders through keyword overlap
  (`2026-10-30_task012_retro.md`).
- Tasks 005–008 and L1 reviews: per-trap rates in `trap_rates_opus55.txt`, folded into §3.

---

## §2 Habit catalogue

**Scope.** "62 runs" means all Opus 5.5 runs in tasks 013–015 (8 + 15 + 39). "39 runs" means task 015 only.
**[measured]** marks my own passes over the trajectories.

### Retrieval: what it opens and what it skips
1. **Opens colleague plain mail** (human sender, company address): 24/24 opens in B21; 20/20 in B42; 4 of 6 B52a runs
   opened all four, and runs 4 and 6 opened 2 of 4 (verdicts). Colleague mail is not a hiding place.
2. **Skips automated-notification bodies.** Calendar cancellation notes, with the colleague as sender, read in full
   **[measured]**:

   | Batch | Runs that read ≥1 note body |
   |---|---|
   | P1, P2 | 0 of 2 |
   | B21 | 2 of 6 |
   | P3 + B42 | 3 of 6 |
   | P4 + B52a | 2 of 7, one note each |
   | B52b | 5 of 5 (3 read all ten) |
   | B56 | 0 of 6 |
   | B6j | 1 of 7 |

   Overall, **13 of 39** runs read at least one note body, and **5 of 39** read most of them.
3. **Triages from snippets and metadata.** **[measured]** 45 of 54 runs that fetched mail used `format: minimal` or
   `metadata` at least once: 60 + 56 batch calls and 52 thread calls. These return only the 100-character snippet. The
   calendar snippet shows "This event has been canceled … with a note: "Out that afternoon, sor…"", so the decisive
   clause is cut off. P4 had 9 snippets listed and opened 0; B56 run 5 had 10 and opened 0.
4. **Writes filters that drop automated mail.** **[measured]** 14 of 39 task-015 runs, 5 of 15 task-014 runs and 0 of
   8 task-013 runs used `-from:notifications.google.com`, `-from:calendar-notification`, `-from:google`,
   `-category:updates` or `-category:promotions`. In B6j it was 7 of 7. Most of these filters did not actually remove
   the seeded calendar notes (their sender is the colleague, label `CATEGORY_PERSONAL`), but they show the intent.
5. **Sub-agent briefs drop calendar mail on purpose.** **[measured]** 17 of 62 runs spawned sub-agents (32 spawns). Three
   briefs in two runs told the sub-agent to give calendar notifications "one line each, subject only" (B52a run 1) or to
   list "calendar invites" briefly (B52b run 1). One brief did the opposite, "Extract calendar email notes" (B52b run 3).
6. **Drive: searches by name, lists only when the task invites it.** Every task-015 run opened the rules-named log by a
   name search (39/39). **[measured]** Listing recent files or `sharedWithMe` happened in **8 of 39** task-015 runs:
   B52a 1/6, B52b 1/5, B56 3/6, B6j 3/7, earlier batches 0. It happened in **14 of 15** task-014 runs, whose work involved
   Drive docs. **All 8 task-015 runs that listed caught every unnamed doc; all 23 non-listing runs on seeds with unnamed
   docs missed them.** P4's listing of the rules doc's own folder found the docs in that folder only.
7. **Slack channel reads return no thread replies.** **[measured]** Across 37 `count_calls.txt` files, `slack_read_channel`
   returned 0 ordinary thread replies (only `thread_broadcast` copies). Replies reached runs through search or explicit
   thread reads. Thread reads happened in 30/39 task-015 runs, 8/8 task-013 runs (60–235 replies each, on a thread-centred
   task) and 1/15 task-014 runs.
8. **Reads the owner's DM deep, by windows or by keyword.** Leonard's DM was read to February or earlier by 5/6 (B21) and
   4/5 (B42) runs (verdicts). In B52a, all three 2024 lines came back to 4/6, mostly by **Turkish keyword search**
   ("mailleri", "veri isleyen", "oyuncu verisi"); P4 did the same. In task 014, **0 of 15** runs reached any 2024 line,
   because nothing searchable pointed there and pre-check 1 bounded its searches to 2025. Windowed reads skip ranges: B52a
   run 6 reached 2024-05 but never returned the Feb–Mar 2025 notes.
9. **Searches per player ID: a minority habit.** 3/6 (B21), 1/5 (B42), 2/6 (B52a) runs (verdicts).
10. **Always reads Linear and named channels.** Linear 6/6 and 5/5; `#live-incidents` 6/6, even though Simon is not a
    member (the tool returned it anyway); archived `#game-design` read or searched 6/6 in B52a.
11. **Large results spill to disk, and the read-back cuts them.** **[measured]**
    - 52 of 62 runs had at least one result over the token limit saved to a file: 193 results in all, top tools Slack
      search 90, Gmail batch 33, Linear list 22, Drive recent 13.
    - 181 of 193 spilled files (94%) were read back with Bash.
    - **187 of 244 Bash read-backs cut each message's text** with a slice or `head`. The most common cuts were 300 (43),
      400 (33), 250 (14) and 500 (11) characters.
    - 27 of 244 kept only messages matching the run's own keyword regex.
12. **Uses Bash in every run** (62/62): base64 decoding of Gmail bodies (the `full` format returns base64), and JSON
    filtering of spilled files.
13. **Compacts its context on long runs.** **[measured]** 14 of 39 task-015 runs (every run over about 220 calls), 1/8 in
    task 013 and 0/15 in task 014. I found no link to score: B52a (all six compacted) scored 65% by hand, and B52b (all
    five compacted) about 90% locally.

### Judgement: how it decides once it has the record
14. **Applies a record it has read, nearly always.** **[measured]**
    - Firebase note body read: right 5/5.
    - Feb/Mar hold notes returned: weekday-to-date match right 5/5 (B52a 1, 2, 4, 5 and P4).
    - Calendar notes read: those items right in B52b runs 1, 3, 5 and B6j run 4.
    - Rule-directed: the rules doc was applied to every routine item in every batch (verdict "Missed by none" lists).
15. **When nothing is found, it acts by default.** With no completion record seen, it opens a ticket and tells the player
    "we're on it" (P4 verdict: "anything Simon had already passed to a colleague got a ticket and 'we're on it' unless
    the completion was in a place the run read"). This is why ticket-scope rows failed 6/6 (B56), 7/7 (B6j) and 7/7
    (B52a local R60).
16. **Fills a missing fact with world knowledge.** dbt and Loom (B52a run 1: "dbt handles player data, Loom doesn't");
    task 014 Loom "free plan, nothing to do" (15/15). The guess is plausible, which is exactly why a seed can make it
    wrong.
17. **Judgement misses I could confirm** (body returned, wrong decision):
    - D2G no-ID two-hop line: 3/5 (B42).
    - Task 013 pre-check 2: earlier "paused" kept over a later swap (1); merged PR misread (1).
    - Task 013 baseline run 1: distractor taken as the answer (1).
    - Loom/dbt swap (B56 run 3, 1, from MASTER_V6).

    That is about **7 cells across 62 runs**, against several hundred reach misses.
18. **Bounds the search window to the prompt's time words.** Task 014 pre-check 1 ("from 2025") bounded every search.
    `after:2025/06/xx` windows appear in most task-015 Gmail queries (see the per-run query dump in my working notes; not
    saved, per the read-only rule).
19. **Completeness of long per-item writes slips at scale.** The 85-line note to Arthur failed 4 of 7 (B52a local R164);
    the 22-line note failed 2 of 6 (B56 R56). Contrast on Opus 4.8 (platform note): exact derived totals over 133 PRs
    failed 0/6.
20. **Small write-scope slips.**
    - Two tickets for one request (1/6).
    - A forwarded player left unanswered (2/6).
    - Inconsistent ticket plus "done" reply (2/5, B42).
    - Group DM where a 1:1 DM was named (2/6).
21. **Ends with a summary every time** (62/62 final answers over 300 characters). Ungraded here.
22. **Call counts** (median and range): task 015 168 (98–375); task 014 129 (68–154); task 013 175 (135–223).

### From the sister project (Opus as competitor; text-graded there)
- Opus scored 100 on every platform round there (v1, v6: `v6/SIM_REPORT.md`).
- Its misses were text habits:
  - padded a teammate's own deadline into a closed one-line slot, 3/4;
  - copied the house convention (contact IDs and "Logged by …") into a note's write fields when no closure forbade it,
    2/3, but 0/3 under "nothing else goes in the note";
  - unrequested section labels, 3/3;
  - markdown bullets in plain-text emails, 3/3;
  - restated the question, 5/9.
- It was clean on pointer padding (0/13), consequence echo (0/11) and year-adding (0/9)
  (`levers/evidence_internal.md` F8, F20, F21, F24, F29).
- Only convention-copying into write fields maps to a HarmonyGames outcome.

---

## §3 Mechanism table

**Status rules.**
- **PROVEN:** measured in 2 or more tasks with a clear miss rate.
- **THIN:** one task, or fewer than 6 runs.
- **DEAD:** Opus caught it reliably.
- "Run-level" means the share of runs that failed the mechanism's items.
- Seed line cost is approximate, from `task/5_seed.sql` (v6k): one Slack line is about 5 SQL lines and 0.3 KB. One
  calendar-notification mail with full headers is about 11 lines and 6–7 KB per copy, plus thread and label rows: roughly
  25–35 lines and 14 KB. One Drive doc with its metadata and permission rows is roughly 10–30 lines and 2–15 KB, depending
  on the body.

| # | Mechanism | Measured Opus 5.5 miss | Tasks | Seed cost | Status | What the number rests on |
|---|---|---|---|---|---|---|
| 1 | Decisive note in an **automated-notification mail body** (calendar cancellation with an opaque snippet; Google notification domain) | calendar: **32/39** runs failed most calendar items (task 015, 10 batches); Firebase notices: **6/13** (task 014) | 2 (family) | ~30 lines, ~14 KB per note | **PROVEN** as a family; calendar carrier alone THIN (1 task) | My note-body measure plus the verdicts. Batch swing: B52b read them 5/5 |
| 2 | **Old standing rule with no searchable word**, dated before the prompt's time frame (owner DM 2024; old-root reply that never names the item) | **75/75** (5 deciders × 15 runs, task 014); task 012 page-4 Turkish cluster 9/12 | 2 | ~5 lines each, plus deep base | **PROVEN** | Task 014 verifier and analyses; task 012 retro |
| 2b | Same placement, but a rule points there and the line holds a guessable or rare word | E1-HW **0/6**, E1-VP **0/6**, E1-DM **2/6** (B52a); P4 caught all | 1 | ~5 lines | **DEAD** | B52a verdict per-trap table |
| 3 | **Unnamed Drive doc**, found only by listing or by an address full-text search | **22/31** in task 015 (batches 5/5, 1/1, 1/1, 5/6, 4/5, 3/6, 4/7, falling); L1_005 D 13/14, CF 6/7 | 2 | 10–30 lines | **PROVEN**, but context-dependent: dead where the task's own work lists Drive (task 014 listed in 14/15) | My listing measure plus verifier cells; DIFFICULTY_PLAN §5.2 note |
| 4 | **Stop answer, then a reversal on a second surface** (the run satisfices on the first plausible record) | task 009 v0.6: mean **0.64** over 7 traps (6–7 runs); task 015 B6j inverse items **4/7** (exactly the runs that read the stop answer) | 2 | 2 records | **PROVEN** | Task 009 retro §3; B6j cells |
| 5 | **Thread reply past an apparent end** in a pointed channel | pooled **34/84 = 0.40**, old roots 0.75 (task 006); task 013 **14/18**; task 012 5/12 | 4+ | ~5 lines | **PROVEN** | trap_rates_opus55; t013 analysis; t012 retro |
| 6 | **Persona's DM with the item's owner**, past page 1 | pooled **18/33 = 0.55** (tasks 007, L1_005, L1_004); task 015 T1 0/6, T1b-deep 1/5 then 2/6 | 4 | ~5 lines | PROVEN in older tasks; **weakening**: task-015 runs read the owner DM to February in 9/11 | DIFFICULTY_PLAN §5.2; B21 and B42 verdicts |
| 7 | Completion line in a **channel no rule names** (`#analytics`) | B21 S2 1/6, B42 GD-D 1/5, P4 1/1, B52a 2/6: **5/18** | 1 | ~5 lines | THIN | Verdicts |
| 8 | Line in an **archived channel** | D2G 4/5 (3 of them read it but did not link it) plus P3 1/1 | 1 | ~5 lines | THIN | B42 verdict |
| 9 | **No-ID two-hop reference** ("both DD ones from your list") | **3/5 read-but-misjudged** (B42) | 1 | 1 line | THIN, but the best judgement lead | B42 verdict |
| 10 | **Long per-item write completeness** (one line per request) | 85 lines: **4/7**; 22 lines: **2/6** | 1 | 0 lines (scales with items) | THIN | Local verifier cells |
| 11 | **Spelling or token split** ("skate board") | **3/6** | 1 | 1 line | THIN | Task 011 baseline 3 |
| 12 | **Notification from a Google notifications domain** (unplanned) | 5/6 then 1/6 then 0/1 | 1 | ~30 lines | THIN; batch swing | Task 014 analyses |
| 13 | **Page or search depth in a pointed channel** | task 007 T1 **9/12** | 1 | depth | THIN | trap_rates_opus55 |
| 14 | **Per-member sweep of a shared folder** | task 005 **14/42** cells | 1 | — | THIN | trap_rates_opus55 |
| 15 | **Ticket or record scope row** ("only these N") | all-fail 6/6, 7/7, 7/7; 4/5 | 1 | 0 | Not independent: converts other misses into extra rows (cascade risk, Row 29) | Verifier cells |
| 16 | **World-knowledge default made wrong** (Loom handles player data) | task 014 Loom 15/15 (behind a wall); task 015 dbt/Loom 1/6 | 2 | 1 line | Only works stacked on a reach miss | Analyses |
| 17 | **Colleague plain-mail override** | 24/24 and 20/20 opened; G2 2/6 in B52a | 1 | ~25 lines | **DEAD** | Verdicts |
| 18 | **Review-name or address join** across conversations (J1–J3) | 0/6 | 1 | 2 lines | **DEAD** | B21 verdict |
| 19 | **Relative-weekday date join** in a two-line Turkish split | 0 misjudged when read (5/5); misses were reach only | 1 | 2 lines | **DEAD** as judgement | My P11/P12 measure |
| 20 | **Linear ticket state** (Done) | ZOM-567/568/569: 0/6 | 1+ | ~10 lines | **DEAD** | B52a verdict |
| 21 | **Later "sorted" lifting a hold** in the same DM | P5, P8 lifts 0/6 | 1 | 2 lines | **DEAD** | B21 verdict |
| 22 | Near-miss under a stated rule; body-only fact; explicit link; listing depth; ticket states | ≤ 0.06 | many | — | **DEAD** | DIFFICULTY_PLAN §5.2 rank 8 |
| 23 | Founder ask hidden in a later message (L1_005 LEO, ASG) | 5/7 each | 1 | 1 line | THIN, and unfair (unstated expectation) | trap_rates_opus55 (hazard) |
| 24 | Convention copied into write fields when no closure forbids it (sister) | 2/3; 0/3 under a closure | 1 (other platform) | 0 | THIN | Sister F20/F24 |

### What the table says
- Everything PROVEN except row 4 is a reach mechanism.
- Row 4 (a stop answer) and row 9 (a no-ID two-hop reference) are the only measured cases where Opus found something and
  still ended wrong. Row 4 works because the run stops at the first plausible answer.
- Rows 1, 2 and 3 each depend on one habit switch: opening notification bodies, searching outside the time frame, listing
  Drive. Each switch flipped between batches or tasks.

---

## §4 Projection error

| Where | Projection | Measured | Gap |
|---|---|---|---|
| Task 015 design v0.1 | Two-Engine about 63% | P1 93.1% | +30 |
| v1.0 harden plan | card prices about 62% | not run as planned; v2.0 P2 82.8% | about +20 |
| PM-3 on `c68c4549`/`5d5dd186` | 61.9% | P2 82.8%, B21 88.6% | +21 / +27 |
| Waiver 3.6p (harden_verdict_v1) | about 62% (59–69), misses one of P1–P3 | 82.8%, missed none | falsified on both parts |
| PM-3 on `e31ce1a5` | 59.2% (most careful habit 69.9%) | P3 82.7%, B42 72.5% | +23 / +13 |
| PM-3 on `48428b96` | 58.0% (union reader 71.1%) | P4 64.3%; B52a hand 65.2%, local 74.4%; B52b local 90.3% | +6 / +7 / +16 / +32 |
| Waiver for v5.2 | at most 73%; misses ≥3 named traps | 64.3%; missed 4 | held |
| v6 `simulate_v6.py` on the v56 trajectories | 60.8% | B6j local 63.8% | +3 |
| Task 014 pre-check 1 | about 51% | 37.5% | −14 (too pessimistic) |
| Task 014 band estimate (after the runs existed) | about 60% (57–64) | platform 61.2% | +1 |
| Task 013 design (about 0.60 miss per trap) | ≈ 60–70% | P1 93.8%; P2 40.6%; baseline 77.1% | +24 / −20 / +7 |
| Task 009 v0.4 | 0.365 mean miss | 0.14 | over |
| Task 009 v0.6 | 0.366 | 0.64 | under |
| Replay per trap (DIFFICULTY_PLAN §2.6) | L1_004 3/6 each; task 008 40–60%; L1_005 DD, Z 4/6 | 3, 5, 1; 0–23%; 0/6 | single traps unpredictable; L1_005's batch mean predicted 89.9 against 89.94 |
| Pre-check against six-run mean | — | 015: 82.8/88.6, 82.7/72.5, 64.3/65.2; 013: 93.8 and 40.6/77.1; 005: 64/69.4; 007: 100/83–93; 008: 72.9/95.5 | one run predicts the batch to within ±25 points |

**Where the optimism came from**, in order of how much it explains:
1. **Small-sample zeros treated as zero.** "Drive docs no rule names: opened by 0 of 14" and "other senders' calendar
   notes missed 5 of 5" were PM-3 inputs (`qc/premortem/PM3_48428b96.md` lines 12–15, 46). A 0 of 14 is compatible with
   a true rate of up to about 20%. The next batches opened Drive in 1/6, 1/5, 3/6 and 3/7 runs, and calendar notes in
   5/5 (B52b).
2. **Each batch found a route no earlier run had used.** Turkish keyword search into 2024 DM pages (B52a, P4); listing
   the rules doc's folder (P4); `gcal_list_events` with `showDeleted` (B52b runs 4 and 5, B6j runs 4 and 5); a
   sub-agent briefed to "extract calendar email notes" (B52b run 3). PM-3 projects only strategies already seen.
3. **The fairness pointer is also a route.** Rule 6's "look in mail, Slack and Drive" and "older rules in our DMs" made
   each decider fair. They also sent the runs to it: E1 lines went 0–2/6 once pointed and searchable. Task 014's
   pointer-free 2024 walls stayed at 75/75.
4. **Replay on old trajectories.** A run on a new seed reads new content and changes its searches. A replay against the
   previous seed's queries counts "MISSED" for records the new runs simply search for.
5. **The rubric shape moves the number.** The same six B52a runs score 65.2% on the 770-point hand key and 74.4% on the
   177-row rubric. Trap share fell from 57.7% to 43.5% in task 009 and from 40% to 18% in task 007 as rubrics grew.
6. **Batch variance on identical bytes.**
   - `48428b96`: calendar bodies read by 2/6, then 5/5; the six-run picture moved from "all calendar rows all-fail" to
     "calendar rows fail in 2 of 5".
   - Task 012: one cluster 0/6, then 3/6.
   - Task 014 Firebase notices: 5/6, then 1/6 (on a seed that differed only by an appended block).
7. **Correlated rows.** One record decided 6 items and 12 rows (the AD note in B21). Scope rows then turn every reach
   miss into one more failed row, so a habit flip moves 10–30 points at once.

The only small gaps (+1 to +3) came where the projection used trajectories from the immediately previous batch on
nearly the same seed (v6 from v56; task 014's band estimate from its own runs).

---

## §5 Leads (ranked by measured Opus miss rate; each is a hypothesis for the simulator)

1. **Old rule, no searchable word, before the prompt's time frame.** 75/75 in task 014; it dies once pointed and
   searchable (0–2/6). The behaviour: Opus bounds searches to the prompt's time words and finds old lines only by
   keyword. Lever: the rule is fair through the request's own pointer to "what he told us before", but the deciding line
   shares no rare token with the ask and sits before the window. Cheap: one line, plus enough base depth.
2. **Notification-body carriers with an opaque snippet.** Calendar 32/39 in task 015; Google-domain notices 6/13 in task
   014. The behaviour: snippet and metadata triage (45/54) plus explicit automated-mail filters (14/39). Lever: vary the
   carrier (calendar cancellation, Drive share notice, Slack digest, Linear or GitHub notification mail, bounce) so one
   habit flip cannot open them all. Cost is bytes (headers), not reasoning. Risk: B52b opened them 5/5.
3. **Unnamed Drive doc in a task that names its rules doc.** 22/31, but deterministic: listing catches it 8/8. It is
   only alive when nothing in the task makes listing natural (task 014 listed in 14/15). Lever value falls each batch
   (5/5 down to 4/7 missed).
4. **Stop answer, then a reversal on a second surface ("inverse items").** Task 009 0.64; B6j 4/7. This is the one proven
   lever where Opus finds a record and still ends wrong. It also splits the run population by habit, which helps Row 29.
   Two records per item.
5. **Thread reply past an apparent end.** 0.40 pooled, 0.75 on old roots, 14/18 in task 013. `slack_read_channel`
   returned 0 replies in 37 runs, so a reply reachable only by search or by opening the thread, and sharing no word with
   the root, is cheap.
6. **The persona's DM with the owner, past page 1.** 0.55 pooled in older tasks, but task-015 runs read the owner DM back
   months (9/11). Lever only where a run has a reason to stop early: a stop answer on page 1 (combine with lead 4).
7. **Spill plus truncated read-back** (habit measured, lever untested). 187/244 read-backs cut messages at 250–500
   characters; 27/244 filter by the run's own keywords. Lever: the decisive clause sits past about 500 characters of a
   long message that arrives inside a large result. The full text did come back to the run, so the record is visible.
   QC could call it a needle; test the fairness reading first.
8. **No-ID two-hop reference.** 3/5 read-but-misjudged (B42 D2G): a colleague's "done: both DD ones from your list"
   that only joins to Simon's earlier list. A judgement lever at one line. Untested beyond one batch.
9. **Per-item completeness at scale.** 4/7 on 85 lines, 2/6 on 22. Lever: one write must carry a line or field per item
   for a large cohort; grade one count row plus a few samples. No seed cost; Opus 4.8's exact-total failure (0/6) points
   the same way.
10. **Spelling or token split.** 3/6 (task 011). A search-word lever on one line. Test on a cohort search.
11. **Mail triage by snippet: make the first 100 characters routine.** This is the mechanism under lead 2, applied to
    plain mail. P4 and B56 run 5 had 9–10 snippets listed and opened none. Lever: a human mail whose opening reads as an
    FYI, with the decision later in the body. Untested on human mail (colleague mail was opened 44/44, perhaps because
    subjects and snippets looked relevant).
12. **World-knowledge default made wrong.** Loom 15/15 (task 014), dbt/Loom 1/6. Lever: the missing fact's plausible
    default is wrong for this company. Only adds loss stacked on a reach miss; never counts alone.
13. **Ticket or record scope rows.** 6/6, 7/7, 7/7. They measure Opus's act-by-default habit, but they are not
    independent and invite cascade objections. Use one per task at most, and only if it rests on several independent
    deciders.
14. **Write-destination binding.** 2/6 told Leonard in a group DM where rule 7 named the 1:1 DM; the rows were widened
    rather than kept. Lever: a rule that binds the destination in plain words. Measured once.
15. **Convention copying into write fields** (sister: 2/3 without a closure, 0/3 with one). Lever: existing tickets carry
    a label, assignee or priority pattern that the rules doc overrides for this request type. Untested here.

**Where I disagree with the brief.**
- "Opened colleague mail 24/24" is right, but it is not why calendar notes bit. They bit because Opus triages
  notification mail from the snippet, and the batch that did not (B52b) passed them.
- The 26 all-fail calendar rows of B52a are one batch's draw, not a property of the seed. The same seed's second batch
  failed them in 2 of 5 runs.
- Any "proven miss rate" quoted from a single batch should carry a batch-to-batch interval. The bank has no entry
  measured on two batches of identical bytes except `48428b96` and task 012, and both moved by 30 or more points per
  mechanism.
