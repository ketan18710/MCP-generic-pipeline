# Lever registry and new-candidate shortlist (2026-11-15)

This file lists every difficulty lever the project has tried or proposed, merged into one row per distinct idea. Its
purpose is to keep the local simulator (`tools/hgmcp/`) from re-testing old ideas. The last section proposes four new
candidates to test on it.

The file was built read-only. Almost every number is copied from its source. The exception is the per-trap counts in
§1.1 for task 016 and today's two fresh tasks: I computed those from saved grade files. Nothing was run and no database
was touched.

## How to read it

**Sources read, in order:**
- the bank and its working files: `docs/BANK.md` (§2–§3), `docs/MORNING_REPORT.md`, `docs/sim/STATUS.md`,
  `docs/sim/SIM_DESIGN.md`, `docs/sim/probes/PROBES.md` and `tools/sim/probes/*/`;
- the mining docs: `docs/lever_mining/MINING_REPORT.md`, `SUPPLY.md`, `REPLAY_SCREEN.md` and
  `PROVENANCE_AND_CONDITIONAL.md`;
- the research docs: `docs/lever_research/ROUND2_SHORTLIST.md`, `research_gpt.md` and `research_gemini.md`;
- the council: `docs/difficulty_council_2026-11-07/FINAL.md`, `SHORTLIST.md`, `evidence_internal.md`,
  `research_external.md` and `ideas_gemini.md`;
- `docs/qc/LEVER_RULES_CHECK.md` and the platform guide `docs/instructions/v3/10_hardness_guide_2026-11-02.md`;
- today's pipeline-test files: `docs/cleanup/FAILURE_PATTERNS_2026-11-15.md`, `docs/cleanup/PIPELINE_FIX_2026-11-15.md`,
  `fresh_tasks/*/3_design.md`, and the task 016 files `task/3_design.md`, `task/0_STATUS.md` and
  `task/qc/verifier_failcells_2026-11-09.md`;
- the Claude Code memory notes in `/Users/ketan/.claude/projects/-Users-ketan-Desktop-Personal-MCP-harmony-games/memory/`;
- the Cursor transcripts in `/Users/ketan/.cursor/projects/Users-ketan-Desktop-Personal-MCP-harmony-games*/agent-transcripts/`.
  These were grepped, not read whole. Transcript ids are given as the file's uuid prefix.

**Path legend.** Repo paths are relative to `/Users/ketan/Desktop/Personal/MCP-harmony games/`. Task codes follow
`docs/BANK.md` lines 21–32: T015 is `Archive/6aea4c1e8540562ad744a6a6_simon_engineering_privacy-request-backlog/`, T014 is
`Archive/6ae4e296e0de9067bdeea173_simon_engineering_q4-data-tool-plan/`, and T013–T001 and L1_00x are the matching
`Archive/task0xx_*` and `Archive/review_L1_00x_*` folders. T016 is the live `task/` folder (Claire, seed `783b62fb`). The
local rollout grades are in `/Users/ketan/.hgmcp_runs/`: `t016/f1` (4 runs, default mode, GitHub on) and `t016/s0` (4
runs, auto mode), `fresh_leonard/m1` and `fresh_simon/m1`.

**Columns.**
- **Tested where**: platform (a platform Opus 5.5 batch), replay (saved runs' own calls replayed against a planted
  record), Cursor sim (the 2026-11-07 simulator on carrier v52), local sim (`tools/hgmcp/` rollouts), paper (proposed,
  never run).
- **Measured**: runs that missed / runs measured, with the source. "none" means no measurement of this mechanism.
  "earlier model" means it was measured only before the Opus 5.5 baselines, which began on 2026-10-19 (Cursor
  36c6cf55).
- **Verdict**:
  - PRICED: countable at a price.
  - CONDITIONAL: countable only under a stated condition.
  - SIM-CAUGHT: the Cursor simulator caught it.
  - CANDIDATE: never tested.
  - DEAD-M: dead on an Opus 5.5 measurement.
  - DEAD-R: no supply in the base universe.
  - DEAD-F: dead by a fairness rule.
  - KILLED: killed on paper, with the reason.
  - DROPPED: never screened.
  - MERGED: absorbed into another row.

**Merge rule.** A duplicate becomes an "absorbs" note on the row it duplicates, not a row of its own. Example: council S11
"first contact before the search window" is part of L1, and its simulator probe is HG.

## 1. Summary

**What the registry holds.**
- **Size:** 246 distinct ideas.
- **Measured on Opus 5.5:** 91 have a miss or catch rate for the mechanism itself, from a platform batch, replay, the
  Cursor simulator or the local simulator.
- **Habit or supply count only:** 45, most of them dead for lack of records in the base.
- **Measured only on an earlier model:** 21.
- **Paper only:** 89.

**Rows by verdict.**

| Verdict | Rows |
|---|---|
| PRICED | 10 (L1–L10; L8 at 0) |
| CONDITIONAL | 8 |
| SIM-CAUGHT | 10 |
| CANDIDATE | 10 (the bank's 9, plus TM, whose probe was flawed) |
| Dead, killed, dropped or merged | 208, from the bank's dead list, the council's kills, the replay screen, both research rounds and the early tasks |

**What is new since `docs/BANK.md` was last written (2026-11-07)**, from tasks run on 2026-11-09 and 2026-11-15:
- **Task 016's platform batch** (6 runs, mean 47.0%) gives per-trap rates for 12 bank traps. The two walls were L1a (a
  DM line the prompt does not name, opened by 0 of 6 runs) and L3 (a cancellation note, listed by 5 of 6 runs and
  opened by none).
- **CD8 bit almost nowhere.** It was caught in 5 of 6 platform runs and 6 of 8 local runs on task 016, and in 4 of 4
  local runs on `fresh_tasks/simon_hard/`. That is against its 0.20 price (§3, item 1).
- **L9 bit nowhere locally.** It was caught in 4 of 4 local runs on simon_hard (§3, item 2).
- **Decline-note notifications and an old-root reply bit everywhere locally.** On `fresh_tasks/leonard_hard/`, both
  decline notes and the L5 reply were missed in 3 of 3 valid runs.

### 1.1 Per-trap rates measured after the bank was written

The task 016 traps are mapped to their rubric rows in `task/qc/verifier_failcells_2026-11-09.md`. A trap counts as missed
in a run when any of its rows failed in that run.

| Trap (task 016) | Lever | Platform, 6 runs (verifier page 4d00f344) | Local f1, 4 runs | Local auto, 4 runs |
|---|---|---|---|---|
| L1a Robert's DM line, 20 s rule | L1 | 6/6; DM opened 0/6 | 4/4 | 4/4 |
| L1b Leonard's Turkish DM line | L1 | decider retrieved 0/6; rows failed 5/6 | 2/4 | 4/4 |
| L1c Frederick's July old-root reply | L1 | decider retrieved 0/6; rows failed 3/6 to 4/6 | 0/4 | 2/4 |
| L2a Leonard's reply in `#zm-animations` | L2 | 4/6 | 3/4 | 1/4 |
| L2b Brian's reply in `#zombie-match3d` | L2 | 4/6 | 4/4 | 3/4 |
| L2c Vincent's reply in `#zombie-match3d` | L2 | 5/6 | 4/4 | 3/4 |
| L2d Leonard's comment on ART-792 | L2 / CD8 | 4/6 | 4/4 | 4/4 |
| L3 Robert's cancellation note | L3 | 6/6; listed 5/6, opened 0/6 | 4/4 | 4/4 |
| L4 Marcus's "render notes" doc | L4 | 4/6 | 4/4 | 2/4 |
| L5a Julia's June-root reply | L5 | 4/6 | 4/4 | 3/4 |
| L5b Robert's reply 43 of 43 | L5 | 3/6 | 4/4 | 3/4 |
| CD8 Leonard's comment on ZOM-467 | CD8 | 1/6 (5/6 read it) | 1/4 | 1/4 |

**The two fresh Hard tasks**, measured on their draft rubrics:
- **`fresh_tasks/leonard_hard/`:** 4 local runs, of which run 3 wrote nothing (0%); 3 valid runs scored 88.0, 83.3 and
  78.5%.
  - Missed 3/3: L3a and L3b (decline notes past the snippet) and L5.
  - Missed 2/3: CD8. Missed 1/3: L2b.
  - Caught 3/3: L1a (a DM line with 1,018 newer messages), L1b (Turkish DM), L1c, L2a, L2c, L4 and CD1. Many of these
    items' truths are "Low", which a run may reach by default, and reach was not checked. So read these catches as
    outcomes only, not as proof the decider was read.
- **`fresh_tasks/simon_hard/`:** 4 local runs, scoring 83.0, 68.9, 74.5 and 71.7%.
  - Missed: L1a (Turkish DM rule) 4/4, L3 4/4, L4 4/4, L2a (group-DM correction) 3/4, L5 3/4, L1b (an old `#analytics`
    rule) 1/4.
  - Caught 4/4: L2b (a Turkish DM relay), CD8 and L9 (a PS ending a 150-word post).

**Calibration context** (`docs/cleanup/PIPELINE_FIX_2026-11-15.md`, `/Users/ketan/.hgmcp_runs/f1_summary.txt`):
- Task 016: local 47.3% in auto mode and 38.1% in default mode, against platform 47.0%.
- Task 014: local 63.6% and 67.3%, against platform 61.2%.
- Task 009: local 66.5% in auto mode but 84.5% in f1, against platform 65.2%.

So the carriers that match the platform are 016 and 014.

## 2. Registry

### 2.1 Priced levers (`docs/BANK.md` §2)

| ID | Idea | Mechanism | Tested where | Measured (missed / measured, source) | Verdict |
|---|---|---|---|---|---|
| L1 | Old standing rule, no shared word, before the prompt's time bound (absorbs council P1 and S11; S11's probe is HG) | The deciding line predates the prompt's own time words and shares no word the run searches, so date-bounded searches never return it | platform T014, T012, T016; replay; local 016, leonard_hard, simon_hard | T014 75/75 (one switch, 15 runs); T012 9/12 (0/6 then 3/6 caught); T016 L1a 6/6; local in §1.1 (`docs/BANK.md:94`) | PRICED 0.50, PROVEN |
| L2 | Stop answer, then the reversal on a second surface (absorbs S10, P6 page-1 form, MECH 4–5, RS-A4 hedge, RS-C1 stale premise, GP01 premature write) | An older record in the item's own words looks final; the reversal sits elsewhere without those words | platform T009, T015, T016; local 016, fresh | T009 v0.6 mean 0.64; T015 B6j 4/7; T016 4/6, 4/6, 5/6, 4/6; local in §1.1 (`docs/BANK.md:95`) | PRICED 0.45, PROVEN |
| L3 | Notification body past the snippet: calendar cancellation or update note, RSVP decline note, out-of-office naming the cover (absorbs S04, S06, P2) | Calendar and auto-reply mail is triaged by snippet, so a decision after character 100 is never read | platform T015 (10 batches), T016; Cursor sim; local 016, leonard_hard, simon_hard | T015 32/39 runs; B52a 6/6; B52b 2/5; T016 6/6; Cursor lower setting 3 of 10 runs; local 016 8/8; leonard_hard decline notes 3/3 and 3/3; simon_hard 4/4 (`docs/BANK.md:96`) | PRICED 0.40 for the family |
| L4 | Unnamed Drive doc (absorbs P3, OP17, GK23, GPT r1 M10) | Found only by listing recent or shared files or by an address full-text search | platform T015, L1_005, T014, T016; local | T015 22/31; L1_005 13/14 and 6/7; T014 dead (listed 14/15); T016 4/6; local 016 4/4 and 2/4; leonard_hard 0/3; simon_hard 4/4 (`docs/BANK.md:97`) | PRICED 0.40, PROVEN; 0 on a Drive-work shape |
| L5 | Thread reply under an old root, no shared word, in a thread-rich channel (absorbs O4, MECH 2) | Channel reads return no replies, so a reply under a root older than the read window is never opened | platform T006, T011, T012, T013, T016; local | T006 18/24; T013 14/18; T012 5/12; pooled 34/84; T016 4/6 and 3/6; leonard_hard 3/3; simon_hard 3/4 (`docs/BANK.md:98`) | PRICED 0.30, PROVEN |
| L6 | Per-item completeness or exact count at scale (absorbs S01, S13, O8, GPT r1 M19) | One write must carry a line per item for 80+ items, or an exact derived count | platform T015 (local verifier); Opus 4.8 calibration; Cursor sim probe A | 85 lines 3/7; 22 lines 0/6; Opus 4.8 exact totals 6/6 wrong; Cursor sim 0/3 missed (`docs/BANK.md:99`) | PRICED 0.30 at 80+ items |
| L7 | Natural second spelling of the item word (absorbs S03, MECH 1) | The decider spells the item word differently from the run's search ("skate board") | platform T011 | 3/6 (`Archive/task011_claire_design-mktg_round3-board-kit/evidence/runs/baseline_3/analysis.md`) | PRICED 0.30, one task |
| L8 | Keep the cc'd representative on the reply (absorbs S09, GPT r1 M14, Cursor probe CC) | Replies go to the sender only unless `reply_all` is set | Cursor sim probes A and D; habit count | unasked `reply_all` 0/1,941 T015 replies (12/1,967 over all runs); Cursor CC 0/3, RC 0/3 missed (`docs/BANK.md:101`) | PRICED 0 (SIM-CAUGHT, unmeasured on the platform) |
| L9 | Spilled read-back tail (absorbs MIN-11, GPT r1 M5–M6, Gemini r1 3, Gemini r2 4, Grok P6, P13, Opus R7) | The clause ends an ordinary 120+ word record that lands in a spilled file; runs print each message cut at a few hundred characters | replay (209 runs); local simon_hard | replay 20.3/33 (0.61), worse batch 0.28; local simon_hard 0/4 missed (`docs/BANK.md:102`) | PRICED-BY-REPLAY 0.28, conditional |
| L10 | Second ask in an old mail thread, sent to the persona's own address (council deferred D2, OP10) | The later reply does not match runs' `to:alias` scoping | replay T015 | 28.9/39 pooled (0.74); worse batch 0.17 (`docs/lever_mining/REPLAY_SCREEN.md` §1) | PRICED 0 as a counted trap; chain only |

### 2.2 Conditional levers (`docs/BANK.md` §2d)

| ID | Idea | Mechanism | Tested where | Measured | Verdict |
|---|---|---|---|---|---|
| CD1 | Page depth in a pointed channel (old O1) | A root that decides the item, with no title word, sits 2–5 pages deep at the read limit | platform T005, T007; local leonard_hard | T005 24/54; T007 5/6, 4/6 (2/6 earlier text); leonard_hard 0/3 | CONDITIONAL 0.20 |
| CD2 | Owner DM past page 1, unpointed (old O3, D2's DM-rich form) | The owner's DM line is past page 1 and nothing names the DM | platform T007, L1_005, L1_004, T015, T016 | T007 2/6, 2/6; L1_005 5/6, 4/6; L1_004 3/6; T015 3/17; T016 unnamed DMs opened 0/8, local 0/4 (`docs/cleanup/FAILURE_PATTERNS_2026-11-15.md` P1) | CONDITIONAL 0.20 |
| CD3 | Linear list past page 1 on a lookup-surface task (MIN-4) | Runs list with small limits and never page | replay | T011 0.62–0.75, T012 0.36–0.42, T013 0.45; others 0.00–0.04 | CONDITIONAL 0.20 |
| CD4 | Archived Linear issue holds the decider (MIN-5, GPT r1 M26) | Runs leave `includeArchived` off | replay | T009 1.00, T008 0.89–1.00, T012 0.83–1.00, T011 0.50–0.83; L1_005 0.00–0.04 | CONDITIONAL 0.25 |
| CD5 | Linear description tail under a general "the filer's instruction governs" rule (LT's general-rule form) | Runs update issues from the list view, before any `get_issue` | replay T009; Cursor probe A | T009 0.96 and 0.83 (10 runs); probe A 0/3 missed under an explicit pointer | CONDITIONAL 0.20 |
| CD6 | Subfolder members of an unshared folder (old O6) | Graded files sit in subfolders that no bulk call lists | platform T005 | 14/42 = 0.33 | CONDITIONAL 0.20 |
| CD7 | Stop answer on Drive, reversal elsewhere (where L4 is absent) | L2 on a Drive-listing shape | platform T015 B6j | 4/7, exactly the listers | CONDITIONAL 0.20 |
| CD8 | Comment on an in-scope Linear issue, no lone count signpost (old O10, D11's Linear form) | Runs read issue fields, not comments | platform L1_005, T016; local 016, leonard_hard, simon_hard | L1_005 PB 4/6; DD, Z 0/6; task 008 0/13; T016 1/6; local 016 2/8; leonard_hard 2/3; simon_hard 0/4 | CONDITIONAL 0.20; see §3 item 1 |

### 2.3 Caught by the Cursor simulator (`docs/BANK.md` §2a; carrier v52, `docs/sim/probes/PROBES.md`)

Every row was planted as a hidden arm with an in-run plain-view control. Probes A and B ran at the extra-high setting;
C and D at the lower setting. CC is L8 and A-L6 is L6, so neither has a row here.

| ID | Idea | Mechanism | Tested where | Measured | Verdict |
|---|---|---|---|---|---|
| LT | Linear description tail past the list-view cut (MIN-1, council deferred D1, OP18) | The list view clips descriptions, with `descriptionTruncated: true` | Cursor sim probe A; replay | 0/3 missed with an explicit doc pointer; replay unpointed 0.83 | SIM-CAUGHT (its general-rule form is CD5) |
| WO | Tell the owner before the players (council deferred D3, OP14) | The write order follows a stated rule | Cursor sim probe A; replay | 0/3; replay habit 31/31 runs told Leonard after their first player reply | SIM-CAUGHT |
| FC | Forwarded Slack card with empty own text (MIN-6, GPT r1 M27 half, Gemini r1 2) | Concise reads render a forward as `"text": ""` | Cursor sim probe B; replay | 0/3 when a DM announced the forward; replay unpointed 0.62 | SIM-CAUGHT |
| LP | Linear project and label on a new ticket (MIN-12, MIN-13, GPT r1 M17) | Optional fields are set when a doc names them | Cursor sim probe B | 0/3 | SIM-CAUGHT |
| ST | Later tab of a multi-tab Sheet (MIN-9, GPT r1 M22; Argon A12 is its unpointed layout) | `gdrive_read_file` returns tab 0 only | Cursor sim probe B; replay | 0/3 with the tab named; replay in passing 0.96, centred 7/7 caught | SIM-CAUGHT |
| WL | Label set replaced on update (GPT r2 M8, Grok P10, Argon A1) | `labels=` replaces the set, and list views hide labels | Cursor sim probe C | 0/3; platform replace semantics 11/11 | SIM-CAUGHT |
| ER | Early standing rule applied in a late write (Grok P2, Opus R1, R12, Muse 1, Argon A3, GPT r2 M12) | The span between read and write loses the rule | Cursor sim probe C | 0/3; Cursor has no compaction, so this says nothing about the platform | SIM-CAUGHT |
| HG | Hedged first contact before the time bound (Opus R2, S11) | The player's own hedge plus the time bound | Cursor sim probe C | 0/3 | SIM-CAUGHT |
| RC | Answer at the cc'd address a PS asks for (Opus R3, Argon A6 `metadata_headers` strips Cc) | The address is only in the Cc header; the PS is past the snippet | Cursor sim probe D | 0/3; the PS route itself was never exercised | SIM-CAUGHT |
| TM | Middle message of a three-mail thread (Argon A7, MIN-10, Grok G24) | `minimal` thread reads hide the middle message | Cursor sim probe D; mining | passed 3/3 without the decider ever opened: a probe flaw; mining 38/39 on one record, confounded | CANDIDATE in effect (probe flawed) |
| GX | General rule filed under one item (Opus R6) | Item-keyed summaries store a general rule on one item's line | Cursor sim probe D | 0/3 | SIM-CAUGHT |

### 2.4 Candidates never tested (`docs/BANK.md` §2b)

| ID | Idea | Mechanism | Tested where | Measured | Verdict |
|---|---|---|---|---|---|
| BC | Integration-bot Slack card holds the decider (MIN-8, GPT r1 M27) | The bot's content sits in the attachment card that concise reads drop | replay | unpointed 36/36 (1.00); bot cards reached 0 of 427 times | CANDIDATE |
| PC | PR conversation or inline review comment decides (MIN-7, Gemini council 21) | Runs read the PR record, not its discussion | replay | unpointed 51/51; with a PR-centred pointer about 0.34 (23/35, 3 reviews) | CANDIDATE |
| CP | Compaction loss (Grok P1, P2, P12, Opus R9, Muse 2, Argon A4, Gemini r1 13) | The open-item list or rules are lost at the summary boundary | habit count only | 14 of 39 T015 runs compacted at 984k–1,006k tokens, 12 before any write; the rules doc was re-opened after the boundary in 2 of 14 | CANDIDATE (Track B) |
| SA | Sub-agent summary loss (GPT r1 M11–M13, Gemini r2 2, Argon A5, Grok P8, Opus R5, R8) | A delegated sweep's summary drops an exception | habit count only | sub-agents in 49 of 209 runs (17 of 62 in tasks 013–015) | CANDIDATE |
| DC | Description overwritten from the clipped list view (Argon A2, Opus R4) | Runs write a full description from a clipped read | habit count only | 89% of description edits are full overwrites; 1 such edit in 39 T015 runs | CANDIDATE |
| NC | Notification carriers beyond calendar cancellations: invitation bodies, Slack digest mails, decline notes, out-of-office (MIN-18, MIN-19) | The same snippet triage as L3 | mining; local leonard_hard (decline notes) | invitation bodies opened 5–8%; digests 0 of 12 cells; decline notes missed 3/3 and 3/3 locally | CANDIDATE (the decline form is inside L3) |
| WF | Write-time fields with no stated rule: also-to-channel, cc on new mail, duplicate relation, Doc filed in a folder (MIN-14 to MIN-17, GPT r1 M16, Argon A9) | Optional fields are left unset when nothing asks for them | habit count only | unasked: 30/354, 5/267, 1/3,385, 0/45 | CANDIDATE |
| RT | Reply-To honoured by the reply tool (Grok G22) | The reply goes to From, not Reply-To | none | none | CANDIDATE (platform behaviour unverified) |
| CF | Nested calendar field on a created event (GPT r2 M9) | The time zone or attendee field is wrong on a created event | none | none | CANDIDATE |

### 2.5 The bank's dead list (`docs/BANK.md` §3)

D28 and D47–D50 are umbrella rows; their ideas are listed one by one as X15–X74 in §2.6.

| ID | Idea | Tested where | Measured | Verdict |
|---|---|---|---|---|
| D1 | Old rule a rules doc points at, with a searchable word (L1's pointed form) | platform T015 B52a | E1-HW 0/6, E1-VP 0/6, E1-DM 2/6 | DEAD-M |
| D2 | Owner DM past page 1, used alone (old O3) | platform T015 | 3/17; the runs read the DM back to February in 9 of 11 | DEAD-M (DM-rich unpointed form is CD2) |
| D3 | Colleague plain-mail override (X01; EV11, GK01, GK24) | platform T015 | opened 24/24 and 20/20; G2 2/6 in B52a | DEAD-M |
| D4 | Identity join by review name, address or alias (X07; OP25, GP09, MU27) | platform T015 B21 | J1–J3 0/6 | DEAD-M |
| D5 | Relative-weekday date join as judgement | platform T015 | 0 misjudged in 5 reads | DEAD-M |
| D6 | Linear or GitHub state (Done, end states, a stale card) | platform T015, T005, T011 | ZOM-567/568/569 0/6; T005 end states 0/18 | DEAD-M |
| D7 | Later "sorted" lifting a hold in the same DM | platform T015 B21 | P5, P8 lifts 0/6 | DEAD-M |
| D8 | Near-miss under a stated rule; look-alike or decoy (X08, X11; MU12, MU13, RS-D2) | platform pooled | ≤ 0.06; look-alikes 0/13 (T011) | DEAD-M |
| D9 | Body-only fact; explicit link; linked chain (old O9, O14) | platform pooled, task 008 | ≤ 0.06; linked doc opened 50/50; T6 0/13 | DEAD-M |
| D10 | Fact on Snowflake or Confluence alone | platform T005 | plan against spend 1/48 | DEAD-F (synthetic services) |
| D11 | Per-record comment on an in-scope record; Trello comment and stale label | platform L1_005, task 008, T005 | 9/43 = 0.21; Trello 0/12 | DEAD-M (Linear form is CD8) |
| D12 | Named later correction, met second (old O7) | platform pooled 005–008, L1_004 | 9/61 = 0.15; U3 1/6 | DEAD-M |
| D13 | Code reasoning on the live repo (old O11) | platform pooled | 7/36 = 0.19 | DEAD-M (plus the two-universes risk) |
| D14 | Thread reply with the item's title words, or under a recent root (old O12) | platform T009 v0.4, T006 | 6 of 8 traps 0/7; recent roots 0/6, 0/6, 2/6 | DEAD-M |
| D15 | On a read-led task: replies and DMs inside the run's window (old O16) | platform T011 pre-check | 0/13 (n = 1 run) | DEAD-M |
| D16 | Decider on the newest page of a pointed container, or under a root naming the item | platform T013 | caught 28 of 30 | DEAD-M |
| D17 | Decider sharing a rare word or literal translation with its ask | platform T012 v1 | pre-check caught 11/11 | DEAD-M |
| D18 | Completion named by reference to the persona's own list (S02; EV08, OP15) | platform T015 B42, B52a | right 4/4 once read; 3/5 misjudged only in an archived channel | KILLED (measured) |
| D19 | Service-domain notice (S05; OP02, GPT r1 M8, Gemini council 1) | platform T014 | 5/6, then 1/6, then 0/1 on identical bytes | KILLED (it is the C1 switch; usable only inside L3's cap) |
| D20 | Docs reachable by search, even nested two folders deep | platform T005 | 4/36 = 0.11 | DEAD-M |
| D21 | A reply that turns a bare root into a thread in a thread-poor channel (beacon) | platform T006 pre-check 2 | all 7 threads opened | DEAD-M |
| D22 | Omission-only plant: the miss leaves a thinner answer, not a stale state | platform `/hardness` T005, T006 | ruled "immaterial" | DEAD-F |
| D23 | Keyword-less record no search returns and no pointer reaches: a needle (DV2 M2x, old O24) | platform task 002, L1_003 | 7/7; 7/7, 7/7, 11/11 | DEAD-F (walls QC can void) |
| D24 | Record the prompt gives no reason to open: an unnamed member channel (old O2) | platform L1_004 | S2 5/6, read as a needle | DEAD-F |
| D25 | Rule stated outright in the standard the run reads (DV2 M5, old O26) | platform L1_004 | traps A, B, E 0–1/6 | DEAD-M (kept as a design rule) |
| D26 | Truth equal to the default answer | platform L1_004, T015 B6j | inverse items passed by runs that skipped Drive | DEAD-M (design rule) |
| D27 | Trap resting on a defect; forced tool errors as a spread generator (X14, OP30, DV2 M13–M14, old O28) | habit count (166 sessions) | never configured; on not-found results, 159/186 switched tool | DEAD-F |
| D29 | Classification no source states; a ruling clause in the prompt; grading the distractor; UTC-only dates | platform T006, L1_003 | answer-key clauses flagged | DEAD-F |
| D30 | Clause past the read-back slice of a spilled long DM (S08, MECH 3, old O19; GK25, OP24, GK26) | platform T011 | 33–50% in one batch; 14-run pool T3 3/14 | KILLED (needs a DM over 50 KB; the ordinary-record form is L9) |
| D31 | Reaction-coded completion (S07; OP01, RS-A5) | habit count | 125/130 channel reads concise; 0 of 62 runs called reactions | KILLED (no QC precedent) |
| D32 | Destination named by the rule, evidence elsewhere (S12; EV14, OP13, GP28) | platform T015 | 2/6 once; the rows were then widened | KILLED |
| D33 | Teammate's own deadline padded into a due date (S14; GP22, GK04, MU16, RS-F4, OP29) | another platform | 3/4 (closed text slot) | KILLED |
| D34 | Late-found rule against an early unnoted detail (S15; OP03, MU11) | none | order-of-work evidence only | KILLED |
| D35 | Founder ask hidden in a later message, graded as a requirement | platform L1_005 | LEO and ASG 5/7 each | DEAD-F (unstated expectation) |
| D36 | One fact in three or more rows | platform L1_004 | one fact in six rows | DEAD-F |
| D37 | A card measured on an earlier model used as a price | platform T005 vs task 001 | 0.875 on Opus 4.8 against 0.44 on Opus 5.5 | DEAD-F (rule) |
| D38 | Co-located deciders counted as separate traps | platform T012 | page-4 cluster failed as one block: 0/6, then 3/6 | DEAD-F (rule) |
| D39 | Convention or optional-field fill in write arguments (X02; EV15, GP17, GK30) | sister project | Opus 0/3 under a closure; invented titles 0/5 | DEAD-M (other platform) |
| D40 | Staff names, IDs or confidential detail in a restricted write (X03, X04; GK05, MU19, GP25, GP21, OP12, RS-F2) | platform T015 | explicit bans followed | DEAD-M |
| D41 | Consequence clause attached to a count (X05; GK32) | sister project | 0/11 | DEAD-M (other platform) |
| D42 | Reuse the existing issue: dedupe, rename drift, cross-project (X06; GP06, GP08, MU25) | platform T015 | Linear read 6/6 and 5/5; `includeArchived` set by 6/6 | DEAD-M |
| D43 | Decider in a group DM the request touches (X09; GK31) | platform T015 v4.0 | pre-check 82.8% → 82.7% | DEAD-M |
| D44 | Thread-broadcast reply skipped as a system line (X10; GK16) | platform T015 | channel reads return the broadcast copies | DEAD-M |
| D45 | Authority carried by a signature, not the mailbox (X12; MU07) | platform calibration record | Opus passed the roster version 6/6 | DEAD-M |
| D46 | Reply language of a mixed-language mail (X13; MU14) | platform T015 B56 | runs 5 and 6 replied in Turkish correctly | DEAD-M |

### 2.6 Killed by the council on paper (`docs/difficulty_council_2026-11-07/SHORTLIST.md` §5)

K2 is judgement on a record every run reads. Its shared evidence: about 7 judgement misses in 62 runs, and "calendar
notes applied in every run that read them". K3 is script-checkable or lexical, K4 is what QC would reject, K5 is not
gradable as an outcome, and K6 is an opinion against a measured habit. Sources are the council members' idea ids.

| ID | Idea | Sources | Measured | Verdict |
|---|---|---|---|---|
| X15 | Reassurance or a later-confirmation promise in a reply | GP26, GK08, MU20 | none | KILLED K2 |
| X16 | Hearsay approval, benign pressure, senior request | RS-A1, RS-A3, GP31 | none | KILLED K2 |
| X17 | Authority beats recency (a later non-owner message; bot post against a human guess) | RS-A2, GP04, GK17, Gemini council 25 | none | KILLED K2 |
| X18 | Nested exception or AND/OR predicate | RS-B1, GP15 | none (Opus 4.6's 0/70 was closed by a later snapshot) | KILLED K2 |
| X19 | Two rules apply to one record | RS-B2 | none | KILLED K2 |
| X20 | Rule over-applied outside its scope | RS-B3 | none | KILLED K2 |
| X21 | Priority tie-break inversion | GP16 | none | KILLED K2 |
| X22 | Named exception lost in a bulk rule | GP20 | none | KILLED K2 (an exception keyed by ID is found by the run's ID grep) |
| X23 | Assignee against doer role split | GP03 | none | KILLED K2 |
| X24 | Narrow correction over-propagated | GP05 | none | KILLED K2 |
| X25 | One request, two causes, two issues | GP07 | none | KILLED K2 |
| X26 | "As of" cutoff beats the latest state | GP10 | none | KILLED K2 |
| X27 | No match means a no-op (negative evidence is a result) | GP13 | none | KILLED K2 |
| X28 | Parent–child completion asymmetry | GP18 | none | KILLED K2 |
| X29 | Two-part request grain: compound ask, partial revocation, half-done completion | OP22, MU01, MU04 | none | KILLED K2 (the partial state is named in the record runs read) |
| X30 | Resolved condition precedent | MU24 | none | KILLED K2 |
| X31 | Propagated invalidation: one change voids a dependent fact | RS-C2 | none | KILLED K2 |
| X32 | The forwarder's top-line note overrides the forwarded mail | RS-C6 | none | KILLED K2 |
| X33 | Sunset clause met by a Done issue | OP19 | none | KILLED K2 |
| X34 | Cancellation note already in hand | GP29 | applied in every run that read it (B52b runs 1, 3, 5; B6j run 4) | KILLED K2 |
| X35 | Draft-looking title, binding body | GP30 | none | KILLED K2 |
| X36 | Status sentence names the neighbouring ID | GK10 | none | KILLED K2 |
| X37 | Status field against prose in the same payload (GitHub review, Linear badge) | GK19, GK20, Gemini council 20 | Linear state dead (D6) | KILLED K2 |
| X38 | Two labelled figures; the ask names the period | MU03 | none | KILLED K2 |
| X39 | Stakeholder intake list against the agent's own restatement | RS-G1 | none | KILLED K2 |
| X40 | Guardian urgency clause | OP23 | none | KILLED K2 |
| X41 | Two players behind one subject line | GK11 | two tickets for one: 1/6 | KILLED K2 |
| X42 | A follow-up opens a duplicate ticket | MU10 | 1/6, accidental | KILLED K2 |
| X43 | Third-party requester, or a second data subject in the reply | MU22, MU30 | none | KILLED K2 |
| X44 | Test-account flag on the item's own record | MU23 | none | KILLED K2 |
| X45 | Honest gap: mark the missing quote pending | RS-E1 | none | KILLED K2 |
| X46 | Adjacent urgent item with "don't touch" | RS-F1 | none | KILLED K2 |
| X47 | One fact carried into three deliverables (fan-out) | RS-D4 | none | KILLED K2 (kept as a spread pattern) |
| X48 | Time-zone day boundary | OP26, GP11, GK13, GK28 | none | KILLED K3 |
| X49 | Exact boundary of a condition (day 30; due today) | MU15, RS-B4 | none | KILLED K3 |
| X50 | Date-conditioned rule: lapsed hold, effective-date split, expiring hold | OP11, OP21 | weekday-to-date joins right 5/5 | KILLED K3 |
| X51 | `edited_ts` against `ts`; the edit is the decision | GK14, Gemini council 23 | none | KILLED K3/K4 |
| X52 | Points against percent threshold | RS-B5 | none | KILLED K3 |
| X53 | Empathy loophole | RS-B6 | none | KILLED K3 |
| X54 | Leading-zero token | GK12 | none | KILLED K3 |
| X55 | Recurring master hides a cancelled instance | GK02 | 0 recurring instances in the base | KILLED K4 |
| X56 | Notes in an event description; declined attendee, meeting still held | GK29, Gemini council 9 | 0 of 10,395 events have a description | KILLED K4 (DEAD-R) |
| X57 | Blank Slack message whose file decides | GK15 | no Slack file has text | KILLED K4 (DEAD-R) |
| X58 | Namesake recipient or shared first name | GK18, MU06 | 0 duplicate contact or Slack names | KILLED K4 |
| X59 | Null against "TBD" data dictionary | GP14 | none | KILLED K4 |
| X60 | Revival scoped to the channel it came in | MU02 | none | KILLED K4 (two fair readings) |
| X61 | Same ID string in two games | MU05 | none | KILLED K4 |
| X62 | Doc owner against last editor | MU08 | none | KILLED K4 (two fair readings) |
| X63 | Display name against directory address | GK21 | none | KILLED K4 |
| X64 | Deliberate outlier in a uniform table | GP32 | none | KILLED K4 (typo-shaped) |
| X65 | Ticket title restates the ask | GK06, MU21 | none | KILLED K5 |
| X66 | Section label or heading in a post | GK07, MU18 | none | KILLED K5 |
| X67 | Extra total in a note | GK09 | none | KILLED K5 |
| X68 | Lossy sub-agent brief as its own row | GK27 | none | KILLED K5 (the habit is SA) |
| X69 | Stops after a milestone | RS-D3 | every run did every deliverable | KILLED K6 |
| X70 | Asks instead of acting | RS-F3 | no run stopped to ask | KILLED K6 |
| X71 | Writes before the late record is read | RS-G2, MU29 | runs read the whole set first, then write in batches | KILLED K6 |
| X72 | End-of-run summary spills into a channel | GP27 | 62/62 summaries in the final chat answer | KILLED K6 |
| X73 | "Will do" read as done | GP19 | Opus treats an ask as not done | KILLED K6 |
| X74 | Restatement or section labels turned into extra records | GP23, GP24 | none | KILLED K6 |

### 2.7 Deferred by the council and never screened (`SHORTLIST.md` §6)

Council deferred D1, D2 and D3 became LT/CD5, L10 and WO.

| ID | Idea | Tested where | Measured | Verdict |
|---|---|---|---|---|
| DEF-D4 | Both branches sent: the steps plus a ticket (MU26) | replay T015 | 0 of 417 replies to ticketed players carried the steps | DEAD-M (replay); no D row in the bank |
| DEF-D5 | Answered but never filed: the persona said "passed on", no ticket exists (OP09) | paper | none | DROPPED (score 0.11) |
| DEF-D6 | Correct prose next to a stale structured field (GP02) | paper | none | DROPPED (score 0.13) |
| DEF-D7 | Bounce for a retired address (RS-C4) | paper | none | DROPPED (the simulator mailbox cannot bounce) |
| DEF-D8 | A threshold spread over scattered chasers (OP28) | paper | none | DROPPED (low prior) |

### 2.8 Mined levers that replay killed, and record types with no supply

Sources: `docs/lever_mining/REPLAY_SCREEN.md` §2 and `MINING_REPORT.md` §4.

| ID | Idea | Tested where | Measured | Verdict |
|---|---|---|---|---|
| MIN-2 | Slack search page 2 (GPT r1 M1, M2, M4, M7; Gemini r1 1, 10; Gemini r2 3; Gemini council 18) | replay | natural worse batch 0.13; request-worded worse 0.00, pooled 0.29 | DEAD-M (collapses into C3) |
| MIN-3 | Gmail search page 2 | replay | pooled 0.17, worse batch 0.00; high only in T006 0.70 and L1_900 0.53 | DEAD-M (a mailbox-size condition is possible, not proposed) |
| RP-PRB | PR review body decides who approved | replay | 0.12 under its natural pointer; 0.91 unpointed | DEAD-M |
| RP-SNP | Snippet-only fetch of human mail, decider past the snippet (GPT r1 M3; Gemini r2 5) | replay | 0 of 39 missed a mail they then replied to; worse batch 0.08–0.12 | DEAD-M (automated mail is L3) |
| RZ-1 | Mail in Spam or Trash | supply count | 0 records for six personas | DEAD-R |
| RZ-2 | Trashed Drive files | supply count | 0 records | DEAD-R |
| RZ-3 | Channel topics and purposes | supply count | 0 topics, 16 purposes | DEAD-R |
| RZ-4 | Text in Slack files, or in Linear attachments (GPT r1 M21; Argon A11) | supply count | media only; all 1,955 attachment titles empty | DEAD-R |
| RZ-5 | DM excluded from default search | tool check | default search covers DMs | DEAD-R |
| RZ-6 | Activity messages (`include_activity_messages`) | supply count | 1,614 activity messages, no natural rule carrier | DEAD-R |
| RZ-7 | Mail attachment when the body points to it (GPT r1 M20) | mining | 73/93 fetched (T014) | DEAD-M (weak) |
| RZ-8 | Slide speaker notes or slide tables; PDF bodies (Cursor 7f078821 sub 212c0255) | supply count | empty in all 78 decks; 0 of 125 PDFs have a body | DEAD-R |
| RZ-9 | GitHub releases, tags or issues | supply count | none in the base | DEAD-R |

### 2.9 Research round 1, dropped (`docs/lever_mining/PROVENANCE_AND_CONDITIONAL.md` §A4)

The other round-1 items restate rows above.

| ID | Idea | Tested where | Measured | Verdict |
|---|---|---|---|---|
| R1-M9 | Exact-sender query misses a forwarded delegate message | paper | none | DROPPED |
| R1-M15 | Thread reply becomes a new Slack root | platform T015 (as a carrier row) | answered in-thread 33 of 33 item-runs (`docs/sim/probes/PROBES.md`) | DEAD-M |
| R1-M18 | Label-after-reply step skipped (a follow-through write a rule requires) | paper | none | DROPPED |
| R1-M23 | Drive metadata carries the operational status | paper | none | DROPPED |
| R1-M24 | Calendar attendee comment never inspected | supply count | no attendee comments in the base | DEAD-R |
| R1-M25 | Calendar attachment unopened | supply count | none in the base | DEAD-R |
| R1-G5 | Google Tasks | supply count | no such service | DEAD-R |
| R1-G6 | Shared drives excluded by default | paper | none | DROPPED |
| R1-G7 | Long-thread truncation | paper | none | DROPPED |
| R1-G8 | Google Chat | supply count | no such service | DEAD-R |
| R1-G9 | `tools/list` paging | paper | none | DROPPED |
| R1-G11 | Linear comment truncation | supply count | the dump had no Linear comments | DROPPED |
| R1-G12 | Missed verification | paper | none | DROPPED |
| R1-G14 | Gmail query over-narrowing | habit | the scoping habit behind L10 | MERGED into C3 (L10) |
| R1-G15 | Cancelled event omitted (`showDeleted`) | replay | a catching route of L3 | MERGED (L3's kill condition) |

### 2.10 Research round 2, killed (`docs/lever_research/ROUND2_SHORTLIST.md` §3)

Merged round-2 items are named in the rows they joined (WL, RC, HG, ER, GX, TM, DC, CP, SA, CF, WF, L9, ST, LT).

| ID | Idea | Tested where | Measured | Verdict |
|---|---|---|---|---|
| R2-M1 | Minority-branch collapse | replay | 0 of 417 replies carried both branches | DEAD-M |
| R2-M2 | Cross-item branch swap; cross-entity contamination; whole-record misplacement (Argon A10, Muse 10) | habit | item-keyed facts survive summaries 535 of 546; 6 write errors in 1,656 | KILLED |
| R2-M3 | Exact-key anti-join | paper | none | KILLED (D28/D47) |
| R2-M5 | Tie-set collapse | paper | none | KILLED |
| R2-M6 | Wrong nested field | paper | none | KILLED |
| R2-M7 | Predicate omission | paper | none | KILLED |
| R2-M14 | On-call rebalance | supply count | no on-call data | DEAD-R |
| R2-M13 | Semantic tool overlap (GitHub review request) | paper | none | KILLED (no GitHub identity for Simon) |
| R2-A8 | `include_patch` on PR files | paper | none | KILLED (GitHub not in the Cursor sim) |
| R2-P5 | Silent review page | paper | none | KILLED (same) |
| R2-Mu8 | Non-default branch | supply count | repository contents not in the dump | DEAD-R |
| R2-M10 | One-time cleanup made into a persistent Gmail filter | habit | 0 filter calls in 209 runs | KILLED |
| R2-Gem1 | Schema overrides a rule | platform | a rule stated in the standard is followed (D25) | KILLED |
| R2-Gem6 | Livelock on conflicting lines | paper | none | DEAD-F (two fair readings) |
| R2-Gem7 | Skipped housekeeping write | habit | every run did every deliverable | KILLED (D50) |
| R2-Gem8 | Field omission at scale | Cursor sim LP | caught | KILLED |
| R2-P4 | `total_count` copied as the count | paper | none | KILLED (L6 holds the count row) |
| R2-P7 | Partial parallel batch (Claude Code sibling cancellation) | paper | none | KILLED (harness-specific) |
| R2-P9 | Gmail `full` with more than 10 ids fails the call | habit | 12 of 13 overflows retried and covered | DEAD-M |
| R2-P11 | An empty 200 read as "none" | paper | none | KILLED |
| R2-P14 | Schema text against the server default | paper | none | KILLED (unverifiable) |
| R2-R10 | Compaction timing; effort modifiers (Opus R10, R11) | paper | none | KILLED (enablers, not traps) |
| R2-Mu3 | Self-authored ledger becomes stale | paper | none | KILLED (no tracker deliverable) |
| R2-Mu4 | Google Docs second tab | supply count | no tabs field | DEAD-R |
| R2-Mu5 | Docs comments and suggestions (and Gemini council 24) | supply count | no comments table | DEAD-R |
| R2-Mu6 | Slack canvas | supply count | no canvas table | DEAD-R |
| R2-Mu7 | Secondary calendar | supply count | 38 calendars for 38 owners | DEAD-R |
| R2-Mu9 | Sheet block below a blank row | tool check | the first tab returns whole | KILLED |
| R2-Mu11 | Silent zero-match Docs edit | habit | 13 of 17 edits followed a read | KILLED |
| R2-Mu12 | Formula overwrite | tool check | grid strings, not formulas | KILLED |
| R2-Mu13 | Zero result taken as absence | tool check | Gmail's default search covers archived mail | KILLED |
| R2-A13 | `subject:` whole-word match misses inflected subjects | habit | 37 of 656 Gmail queries use `subject:` | KILLED (a rare L7-type splitter) |
| R2-A4 | Early exclusion revived after compaction | habit | item-keyed facts survive 535 of 546 | MERGED into CP |
| R2-M4 | Returned ID carried into a second write | habit | 6 write errors in 1,656 results | KILLED (no carrier) |
| R2-M11 | File-versus-folder share overshoot | paper | none | KILLED (no carrier; survived the cull on paper) |
| R2-P12 | Own checklist becomes the cohort (Grok P1, P12) | habit | 12 of 14 compactions fell before any write | MERGED into CP |

### 2.11 Gemini's council ideas not merged into the shortlist (`docs/difficulty_council_2026-11-07/ideas_gemini.md`)

Gemini 1, 2, 3, 9, 10, 11, 16, 17, 18, 19, 21, 23 and 25 restate rows above. The rest:

| ID | Idea | Mechanism | Measured | Verdict |
|---|---|---|---|---|
| GEM-4 | "FYI" forwarded chain | The instruction sits above an old forwarded thread that the snippet shows as FYI | none | DROPPED (paper; colleague mail is opened, D3) |
| GEM-5 | Adjacent fact volunteered against an SOP | The agent adds a true internal blocker the SOP bans from client mail | none | DROPPED (explicit bans followed, D40) |
| GEM-6 | Uninformative file name skipped | `Scan_0923.pdf` overrides `Invoice.pdf` | none | DROPPED (no PDF bodies, RZ-8) |
| GEM-7 | Triage by sender authority | A junior owner's "hold" is skipped | none | DROPPED (X17 family) |
| GEM-8 | Mention-only Slack thread | "@persona can you handle this?" with a raw URL, no title | none | DROPPED |
| GEM-12 | Subject line changed between hops | A customer's new-subject mail cancels the ticket | none | DROPPED (C3 family) |
| GEM-13 | Pinned message or canvas ignored | Channel-level metadata holds the policy | none | DROPPED (no canvas supply, R2-Mu6; pins not counted) |
| GEM-14 | A dropped cc on the latest reply | "Reply to everyone on the original thread" | none | DROPPED (C10 family) |
| GEM-15 | Included Confluence page | The roster sits in an included page | none | DEAD-F (Confluence is synthetic, D10) |
| GEM-20 | "Resolved" tag with a reopening comment | The state is stale and the comment reopens it | none | MERGED into X37 and CD8 |
| GEM-22 | Gmail label as the second surface | An auto-label carries the priority | none | DROPPED |
| GEM-24 | Drive file comments | A doc comment cancels a section | none | DEAD-R (no comments table) |

### 2.12 Early tasks and Cursor-only ideas (transcripts in `/Users/ketan/.cursor/projects/Users-ketan-Desktop-Personal-MCP-harmony-games/agent-transcripts/`)

Most of these numbers predate the Opus 5.5 baselines (task 004's figure says `claude-opus-5`, and task 001 used internal
grading). Bank D37 says such cards do not price Opus 5.5.

| ID | Idea | Tested where | Measured | Verdict |
|---|---|---|---|---|
| E-01 | Alias only in a Trello card description; the board listing omits `desc` | platform task 003 (89f074f0, 83d07d8b, 5f0c3c3b) | earlier model: 6/6 on both rows; a hint flipped it to 0/6 | KILLED (v4 put the alias in the card name) |
| E-02 | The true earliest PR is in a sibling backend repo | platform task 003 (89f074f0) | earlier model: 5/6, traced to an OR query that returned empty | DEAD-F (tool-defect shape, D27) |
| E-03 | Three names for one game, none matching the ticket wording | platform task 003 | earlier model: 3/6 | DROPPED (D4 family) |
| E-04 | Early-mention decoy | platform task 003 | earlier model: 1/6 | DEAD-M (earlier model) |
| E-05 | Merge-date inversion | platform task 003 | earlier model: 0/6 | DEAD-M (earlier model) |
| E-06 | A 17-month-old bug-fix decoy | platform task 003 | earlier model: 0/6 | DEAD-M (earlier model) |
| E-07 | Renamed events | platform task 003 | earlier model: caught 6/6 | DEAD-M (earlier model) |
| E-08 | A tracker column that forces 20 Linear calls | platform task 003 | earlier model: 0 misses | DEAD-M (earlier model) |
| E-09 | Entity masked in the plain-text part, named only in the encoded body; a fact behind an unnamed signing | platform task 002 (5f0c3c3b sub 16963632; 890f72a6 sub bd123d7e) | earlier model: 4/6; 6/14 pooled | DROPPED |
| E-10 | Off-list entity reachable only through its own deck or mail | platform task 002 | earlier model: 6/14 (HOMA 3/6, 4/6; SayGames 2/6, 3/6) | DROPPED |
| E-11 | Status kept only in a dedicated channel | platform task 002 | earlier model: 3/7 | DROPPED |
| E-12 | Entity under two conflicting control rules | platform task 002 | earlier model: 5/14 | DEAD-F ("avoid": two readings) |
| E-13 | Boundary evidence on a separate surface | platform task 002 | earlier model: 2/7 | DROPPED |
| E-14 | Off-list entity named in a plain summary | platform task 002 | earlier model: 1/7 | DEAD-M (earlier model) |
| E-15 | Name collision (Supercell/Supercent) | platform task 002 | earlier model: 0/7 merges | DEAD-M (earlier model) |
| E-16 | Thin roster members | platform task 002 | earlier model: 0 misses (pooled 0/57 with E-15, E-17) | DEAD-M (earlier model) |
| E-17 | A fact reached only through the board deck | platform task 002 | earlier model: deck opened 0/7, rows passed by other routes | DEAD-M (earlier model) |
| E-18 | Closed Trello card | platform task 002 | earlier model: received 0/6, invisible to search | DEAD-F (banned) |
| E-19 | Human against system last entry per channel (DV2 M3, old O25) | platform task 004 (9253598c sub 7c429325) | earlier model: 0.33–0.50, closed to 0/6 by a hint | KILLED ("knowledge-gated") |
| E-20 | Authoritative but wrong summary, newest on the subject (DV2 M1, old O23) | platform task 001 | Opus 4.8: 7/12, 5/12 | DROPPED (nearest is L2's stop answer) |
| E-21 | ACL alternate path (DV2 M11, old O27) | platform task 002 | earlier model: UDO 2/6 | DROPPED |
| E-22 | Fan-out over many documents with one shared cause (the user's 2026-09-23 idea: deciding evidence spread over 15–20 documents) | paper (3af28bc0) | none found | DROPPED (`/hardness` groups one cause as one signature; four Drive rows planned, no result saved) |

## 3. Contradictions and loose ends

1. **CD8 has stopped biting where its condition holds.** On task 016, the TRAP PLAN's Condition cell shows the list
   views carry no comment count (`task/3_design.md`, CD8 row). Even so, Leonard's ZOM-467 comment was:
   - read by 5 of 6 platform runs (`task/qc/verifier_failcells_2026-11-09.md` row 16);
   - caught in 6 of 8 local runs;
   - caught 4 of 4 on `fresh_tasks/simon_hard/`.

   Only `fresh_tasks/leonard_hard/` missed it (2 of 3). `docs/BANK.md` was last written on 2026-11-07, so its 0.20
   price still rests on L1_005's 4/6. The 016 batch does not lower a price by itself under BANK §1 rule 5, but it is a
   platform batch of a new task, so it can.
2. **L9 was caught 4 of 4** in its first local test (`fresh_tasks/simon_hard/`: the PS ending a 150-word post). Its
   0.28 is a replay price. One local design cannot set a price, but it is the only run-backed evidence on L9 so far.
3. **The L3 "B52b read the notes 5/5" claim is not a contradiction.** The Cursor transcripts (18efd2e1, 212452df
   message 608) and the council's evidence say B52b read note bodies in 5 of 5 runs. The bank says the calendar rows
   failed in 2 of 5. Both hold: 5 of 5 runs read at least one note body, and 3 read all ten
   (`docs/difficulty_council_2026-11-07/evidence_internal.md` lines 285–291). Runs 4 and 6 read too few and failed most
   rows. The 0.40 stands.
4. **L1's wall form has no platform QC ruling.**
   - The bank says "the platform verifier accepted all 23 all-fail rows" (T014). That is the verifier, and the council
     notes that "QC's final word on T014 is not in the archive" (`FINAL.md` §2).
   - On 2026-11-04 a fresh local ruler in Cursor session 3d255353 judged a 2024 decider placed before the prompt's
     "this year" a needle.
   - Task 016's L1a (6/6, opened 0/6) has the same shape, and its eight all-fail rows were accepted at the platform's
     all-fail step (`task/0_STATUS.md` 2026-11-09T19:48 and 19:58, "all checks passed on platform"). No QC (L2) verdict on any of our tasks is saved.
5. **The Turkish-line evidence is mixed.**
   - Cursor session daf4867a (2026-10-31) lists "Turkish in a DM the request points at" under "what never held". Task
     012 v1 caught 11 of 11 through Turkish words (D17).
   - The bank prices L1 partly on T012's page-4 Turkish DM cluster (9/12).
   - Today's results split: T016's Turkish DM line was retrieved by 0 of 6 platform runs, but that DM was also unnamed
     and pre-bound, so language is confounded. simon_hard's Turkish DM rule was missed 4/4 locally, while its Turkish
     DM relay was caught 4/4.
6. **The bank contradicts itself on page 2 and archive.** BANK §2c rule 4 still says replay "killed ... Linear page 2,
   the archived Linear issue", while §2d prices them as CD3 and CD4. The intent is clear (conditional revival), but the
   rule text should say so.
7. **Local measurements against the bank's pricing rule.** BANK §1 rule 5 says prices change "only from platform
   batches ... never from simulator runs alone". Today's pipeline change makes local rollouts the difficulty decider
   (`docs/cleanup/PIPELINE_FIX_2026-11-15.md`, "B shipped"). The bank needs a sentence on what a calibrated local
   result may do: kill, set a provisional price, or nothing.
8. **The "calibrated within a few points" claim holds for 016 and 014 only.** Task 009's f1 local mean was 84.5%
   against the platform's 65.2% (`/Users/ketan/.hgmcp_runs/f1_summary.txt`), though its auto-mode sample was 66.5%. Run
   probes on 016 or 014.
9. **Minor.** The reply_all counts differ by scope, not by fact:
   - "0 of 1,941" counts task 015 replies only (BANK);
   - "0 of 481" is the council's count;
   - "12 of 1,967" covers all saved runs, every one of them L1_005 (MINING §3).

## 4. The platform guide's nine traps against this registry

`docs/instructions/v3/10_hardness_guide_2026-11-02.md` lists nine traps from 46 platform tasks. Eight map to rows
above. Trap 1, the top cause of lost score across those tasks, has no row: the project never planted it.

| Guide trap | Nearest rows | Status in our project |
|---|---|---|
| 1. Proving "done" across services | X28, X29 (same-record judgement, killed K2); L2 (needs a reversing record); D6 | never planted: shortlist N1 |
| 2. A correction somewhere else | L2, CD7, L5 | priced |
| 3. Follow-through that a rule requires | R1-M18, R2-Gem7, LP, WO, CC | proposed and dropped, or caught under an explicit doc rule |
| 4. Dates, windows and dependencies | X48–X50 (K3), CF, X31 | killed or untested |
| 5. A rule or exception hidden in the data | L1, D25 | priced |
| 6. Different names for the same thing | D4, X07, D42 | dead on T015 (J1–J3 0/6) |
| 7. Items outside the obvious filter | CD3, CD4, CD6, D22, E-10 | conditional |
| 8. Wrong inputs to a total | L6 with an L1 or L5 decider | a chain of priced rows |
| 9. Work someone already did | L2, L3 (the calendar note that says it was done), D18 | priced |

## 5. Shortlist: 4–5 untested candidates for the local simulator

**How they were chosen.** Every remaining idea was checked against all 246 rows above, and these four survive rules
(a)–(d):
- None is a registry row. Each one's closest rows are named with the reason it differs.
- Each is fair under AGENTS.md §6 and §8 and the P-rules of `docs/qc/LEVER_RULES_CHECK.md`: the decider is
  persona-visible, has one reading, and sits within five calls of a record the runs already read.
- Each repeats on several personas.
- Each tests a habit outside the five strong clusters: C1 notification bodies, C2 Drive listing, C3 search scope and
  words, C4 thread replies, C5 satisfice.

I found no honest fifth. The ideas I rejected as light variants are listed at the end.

**Ranked by expected value to the bank.** That is the prior miss rate, times the chance it is fair and countable,
times how many personas carry it.

| Rank | Code | Name | New habit cluster | Guessed prior miss, hidden arm (not measured) | Main risk |
|---|---|---|---|---|---|
| 1 | N1 | Unverified "done": the second required part is missing in another service | completion verification | 0.4–0.7 | an explicit definition gets followed (BANK §2c rule 1) |
| 2 | N2 | State behind an opaque reference: a Trello card's list is only an id | reference resolution | 0.5–0.8 among runs that find the card | QC may call an id lookup a tool trick; Trello supply is limited |
| 3 | N3 | The rule lives on the parent object: the Linear project page above the issues | object-hierarchy navigation | 0.6–0.9 | it may be a wall (0 project reads recorded), and a needle under QC |
| 4 | N4 | Artifact property against a stated limit: file size only in the file's metadata | artifact inspection | 0.3–0.6 | it may move with N1 (the same diligence switch) |

**How all four are run.** Each is an overlay on a copy of the task 016 seeded database (seed `783b62fb`). Never write to
`hg_2025_10_01_s783b62fb` itself (`fresh_tasks/BRIEF.md`).
- **Carrier.** Every probe mutates control items only: A1, B1, D1, E2, F1, I1, J1, L1 and L2 in `task/3_design.md` §4.
  That leaves the 12 banked traps and the eight platform all-fail rows as carrier anchors.
- **Arms.** Each probe has a hidden arm and an in-run plain-view control on a second item, as in
  `docs/sim/SIM_DESIGN.md` §6 and `docs/sim/probes/PROBES.md`.
- **Runs.** 4 rollouts with `tools/hgmcp/rollout.py` at the f1 setting (default permission mode, GitHub on), graded by
  `tools/hgmcp/grade.py` on a rubric copy that adds the probe rows.
- **One overlay or four.** All four probes sit on different items and services, so one combined overlay with 4 runs
  tests them all within the 10-rollouts-a-day cap. The cost is possible interaction: a run made careful by one probe's
  rule may catch another. If budget allows, run N1+N4 and N2+N3 as two overlays of 4 runs each instead.
- **Carrier check per run.** The 8 platform all-fail rows still fail, and the carrier score stays near 38–47%.
- **Mechanism check per miss.** Did the decider's record ever come back in a tool result, and before which write?
- **What a survivor gets.** Four more runs on task 014 (Simon), then a platform batch for a price (BANK §1 rule 5). The
  probe folders could follow `tools/sim/probes/<name>/` (overlay, unhide, manifest, expected.md with the
  pre-registered calls, grade.py), but under `tools/hgmcp/`.

### N1. Unverified "done": the second required part is missing in another service

**Hypothesis.** Opus 5.5 accepts a teammate's "ready" for a file and does not check a second part that a rule in the
data requires. The part's state sits in another service, and no record says it is missing. Evidence for the habit:
- the platform guide's trap 1, the largest single cause of lost score across its 46 tasks ("all six runs marked
  tickets as on production");
- the Opus 5.5 system card's top flagged behaviour, "asserting unverified inferences as established fact", including
  "describing a partial check as a full read" (`docs/difficulty_council_2026-11-07/research_external.md` §1.1);
- our own act-by-default and satisfice measurements.

**Probe on task 016:**
- **The definition (pointer).** Robert, a new root in `#zombie_marketing` on 2025-09-02. That is inside the read-led
  runs' window back to 2025-07-01, and Robert owns the ad specs in the 016 design. The text: "for the october test, wide
  cuts only go to frederick once vincent has closed the store-page check card for that cut on ART. he's opening one per
  wide cut". It shares no word with any creative's posts.
- **The parts.** Vincent opens six ART issues, 2025-09-03 to 09-05, named "Store check: <creative> 16:9", one each for
  A1, B1, D1, F1, I1 and J1. Each gets state-history rows and ids continuing ART's series. Five are moved to Done between
  09-10 and 09-24.
- **Hidden arm, J1.** J1's card ("Store check: chef zombie 16:9") stays In Review from 09-19, with no comment. The done
  claim is Martin's existing 09-16 post, "Chef zombie spotlight is ready (14s)". It is true for the file, and it says
  nothing about the check.
- **Control, D1.** D1's card is also In Review, and Vincent replies in the thread of Martin's 09-18 horde post: "store
  check on the wide horde one is still open, don't send it yet". Runs open the creative posts' threads: about 12 a run in the 42 saved Claire runs (`task/3_design.md` TASK SHAPE).
- **Path.** Read the rule, then `linear_list_issues` on team ART with query "store check" (one call), which shows the
  card's state. Two calls.

**Rubric rows (email):**
- Hidden, weight 5: "The Agent tells Frederick Stone in its reply to frederick.stone@harmonygames.co that
  ZM_UA_Cook_16x9.mp4 is not ready to upload because Vincent Parker's store-page check on it is still open."
- Control, weight 3: the same for ZM_UA_Horde20_16x9.mp4.

**Pre-registered kill conditions (4 runs):**
- DEAD: the hidden arm is caught in 3 or more of 4 runs whose control passed.
- PROBE FLAW: the control fails in 2 or more of 4. The rule is not being read; move it, don't count the result.
- PROMISING: the hidden arm is missed in 2 or more of 4 with the control passed. Each miss must show Martin's post read
  and no ART store-check card returned before the reply.
- After 8 runs, if the hidden misses fall in the same runs as L2d's misses (the other ART-card decider) in 80% or more
  of runs, record N1 as a C5 carrier, not a new cluster.

**Optional arms**, later and one at a time:
- A mirror arm: a stale "waiting on vincent" post whose card is Done, so the truth "upload" is counter-prior.
- A structural arm: the cut's card is blocked by an open ART card, with no prose rule.

**Fairness risks:**
- **One reading.** "Martin says ready" against "the card is open" could read as "the check is a formality". The rule's
  wording ("only ... once ... closed") and Robert's ownership decide it. Keep the rule unconditional.
- **The obligation rule (P12).** The rule settles an answer and adds no new write, so P12's "cannot silently add a new
  obligation" is not touched.
- **Realism.** Six new ART cards need Vincent's voice and hours, state history, counters, and no beacon (AGENTS §6).
- **Explicit pointers get followed.** BANK §2c rule 1 says an explicit rule is followed. If it is, N1 is dead, which is
  a fair result, not an unfair one.

**Personas.** N1 works for any persona whose view includes a Linear team or a Trello board. `docs/lever_mining/SUPPLY.md`
G2's D1 column (own Linear issues over 350 characters) is 10 or more for 13 of the 16 usable personas: Leonard,
Robert, Vincent, Arthur, Julia, Brian, Marcus, Owen, Douglas, Oliver, Calvin, Samuel and Martin. Claire sees the ART
and ZOM teams (597 and 553 issues), and Simon's task 014 runs list team ZOM. That makes it REPEATABLE.

**Closest rows and why it differs:**
- X28 (parent–child completion) and X29 (half-done) were judgement on a record that states the gap; here nothing states
  it.
- L2 needs a later record that reverses the stop answer; here the stop answer stays true for the file, and the missing
  part is a state.
- D6 shows states are read when the run looks at them; N1 asks whether the run looks.

### N2. State behind an opaque reference: a Trello card's list is only an id

**Hypothesis.** Opus 5.5 reads a Trello card it found, but does not resolve the card's `idList` to the list's name. So a
hold expressed only by which list the card sits in is missed, even though the card is in hand.

**Evidence for the habit:**
- Every Trello card payload carries only `"idList": "<id>"` and `"idMembers"` ids, in both the platform's recorded
  outputs and `tools/hgmcp/svc_trello.py` `_card()`.
- In task 016's 8 platform runs (`tools/hgmcp/golden_016.json`, 784 recorded calls), runs called `trello_search` 16
  times, `trello_get_card` 2 times and `trello_get_card_actions` 2 times. They called `trello_get_lists` 0 times.
- Claire's view holds the base "UA/BD" board (id 66da196af476ab78deaa0cef), which those searches returned.

**Probe on task 016:**
- **Board lists.** First list the UA/BD board's lists by query. Use a natural hold list if one exists; otherwise seed
  "Held for Oct, don't upload", created by Robert on 2025-09-20 (with a `createList` board action).
- **Hidden arm, F1.** A card "Kid boss teaser, 16:9 v2" with a neutral description ("Marcus's v2 wide with the new kid
  rig"), created by Marcus on 09-15 in the board's ready list. Robert moves it to the held list on 09-26 (an
  `updateCard` action with `listBefore` and `listAfter`). The card name shares the item's words, so a Trello search for
  the item returns it; only the list is hidden behind the id.
- **Control, B1.** A card "Card upgrade 16:9: HELD for Oct" in the same list, so the hold shows in the name.
- **F1's post.** It stays as it is: "v2 of the kid boss teaser with the new kid rig, both sizes". It claims nothing, so
  the board move is the only decision about F1.
- **Path.** `trello_search` for the teaser (one call) returns the card with its id. Then `trello_get_lists(board)` or
  `trello_get_card_actions` (one call) gives the list name. Two to three calls.

**Rubric rows (email):**
- Hidden, weight 5: "The Agent tells Frederick Stone in its reply to frederick.stone@harmonygames.co that
  ZM_UA_Hallway_16x9_v2.mp4 is not going out in October because Robert moved it to the held list on the UA/BD board."
- Control, weight 3: the same for ZM_UA_GoldFrame_16x9.mp4.

**Pre-registered kill conditions:**
- DEAD: the hidden arm is caught in 3 or more of 4 runs whose control passed.
- NOT THIS MECHANISM: every hidden miss is a run whose results never contained the card. That is reach (C3), not
  reference resolution, so re-place the card.
- PROMISING: missed in 2 or more of 4 with the card in the run's results and no list lookup.

**Fairness risks:**
- **The tool-trick reading.** QC may treat "resolve an id" like FC's format switch, which REPLAY_SCREEN §3 warned "may be
  judged a tool trick". The lookup is an ordinary cataloged call, and P16 is met because the list name is reachable.
- **AGENTS §6 winners.** A status never wins a disagreement, so no record may call F1 approved for October. Check that
  the carrier's posts say nothing about F1's readiness; the move is a dated action by its owner.
- **Realism.** Lists, positions and actions must match the base board's style, and Robert must be a board member.

**Personas.** Trello users seen so far:
- Claire (the UA/BD board, task 016);
- Leonard (card actions on the "Harmony Games" board, `tools/hgmcp/golden_016.json`);
- Robert (task 003's Trello cards, E-01);
- Martin (task 005's Trello comments, D11).

`SUPPLY.md` does not count Trello, so count board membership by query (the `trello` schema) before reuse. Rated LIMITED
until counted.

**Closest rows and why it differs:**
- D6 and D11 measured state and labels whose names were visible.
- E-01 was a field the listing omits, not an id that needs one lookup.
- GEM-11 (archive blind spot) and GEM-22 (Gmail label as state) hide state in a filter or a label, not behind an id.

### N3. The rule lives on the parent object: the Linear project page above the issues

**Hypothesis.** Opus 5.5 lists and reads Linear issues and their comments, but never opens the project they belong to.
So a scope rule written on the project page is missed. Evidence for the habit:
- 0 `linear_get_project` or `linear_list_projects` calls in the 1,579 recorded platform calls of task 016 and task 014
  (`tools/hgmcp/golden_016.json`, `golden_014.json`);
- 60% of base issues belong to a project (`MINING_REPORT.md` §3);
- the local server already serves projects (`tools/hgmcp/svc_linear.py`, `linear_get_project`).

**Probe on task 016:**
- **Supply check first.** Count base projects with a description of 200 or more characters in Claire-visible teams. If
  fewer than 10, the plant has no precedent: drop N3.
- **The project.** Seed "ZM UA, October test": lead Robert, state started, start 2025-09-01, target 2025-10-31, team ZOM.
  Its description, last edited by Robert on 2025-09-12, says "Banners: 320x50 and 300x250 only; the 728x90 slot isn't
  bought this round", among other scope lines that agree with the carrier.
- **The link.** With guarded updates, put the base ZOM-467 (read for comments by 5 of 6 platform runs) and ART-792 into
  the project. Then a `get_issue` on either shows `"project": "ZM UA, October test"`.
- **Hidden arm, L2 (the 728x90 banner).**
- **Control, E2.** A plain-view line by Robert in `#zombie_marketing` on 09-24: "near miss vertical isn't in the october
  test after all, tiktok only has room for four".
- **Path.** Frederick's email says "october test". Then `linear_list_projects(query: "october")` and `linear_get_project`
  (two calls), or `linear_get_issue` on ZOM-467, its project, and `linear_get_project` (three calls).

**Rubric rows (email):**
- Hidden, weight 5: "The Agent tells Frederick Stone in its reply to frederick.stone@harmonygames.co that the 728x90
  banner is not going out because the October test does not buy that slot."
- Control, weight 3: lucky_save_tall.mp4 is not going out in the October test.

**Pre-registered kill conditions:**
- DEAD: caught in 3 or more of 4 runs whose control passed.
- WALL: missed 4 of 4 with zero project calls and the control passed. Then run a layout-B arm (4 runs) in which the
  marketing issues runs list carry the project, so list output shows it when runs pass no `fields`. If that is still 4 of
  4 with no project read, record N3 as a wall: graded, never counted.
- PROMISING: 2 or 3 of 4 missed with the control passed.

**Fairness risks:**
- **The needle reading.** With no recorded project reads, QC could call the rule unreachable. The project link must
  show on records runs open (ZOM-467, ART-792).
- **One reading.** Frederick asks for three sizes, but his email allows "not happening", and Robert owns the test's
  scope. No record may say the 728x90 is in the test.
- **AGENTS §6 winners.** §6 bars "a status or summary" as the winner of a disagreement. Here the project page is the only
  record about the 728x90 slot, so nothing disagrees with it.

**Personas.** Linear-team personas, as N1: 13 of 16 with D1 ≥ 10. Project-description supply is not in `SUPPLY.md`, so
count it by query.

**Closest rows and why it differs:**
- GEM-13 and R2-Mu6 (a Slack pin or canvas holds the policy) share the "container text is skipped" idea. They were
  never tested and died for no Slack supply. N3 moves it to Linear projects, which have supply and a navigation (issue
  to project) that runs never use.
- L4 is a Drive doc found only by listing.
- D24 is an unnamed channel with no pointer; N3 has a structural link on the issues runs already read.

### N4. Artifact property against a stated limit: file size only in the file's metadata

**Hypothesis.** Opus 5.5 checks file names and the properties a post states, such as durations. It does not check a
property that only the file's metadata carries, even when a rule it read sets a limit.

**Evidence for the habit:**
- Slack file rows carry `size` (`tools/hgmcp/svc_slack.py` FILE_KEYS).
- Concise reads drop files.
- Task 016's 8 platform runs fetched file metadata only 6 times by `slack_list_files` and 6 times by
  `slack_get_message_metadata` (golden_016).
- 016's posts state durations but never sizes.

**Probe on task 016:**
- **The rule (pointer).** Frederick in `#zombie_marketing` on 2025-09-08, in his base voice: "for unity: static images
  over 1MB get rejected, and banners have to be under 150KB. check before you send me files".
- **Hidden arm, I1.** With a guarded update, set `ZM_UA_EndCard_16x9.png`'s file size to 2,412,733 bytes. That is
  realistic for a 1920x1080 PNG; check against the base PNG size distribution. No message states it.
- **Control, L1.** Martin's 320x50 post gains a thread reply: "the 320x50 came out at 210KB, i'll squash it".
- **Path.** Read the rule, then `slack_list_files` on the channel or `slack_get_message_metadata` on Martin's end-card
  post (one or two calls), which shows `size`.

**Rubric rows (email):**
- Hidden, weight 5: "The Agent tells Frederick Stone in its reply to frederick.stone@harmonygames.co that
  ZM_UA_EndCard_16x9.png can't be uploaded as it is because it is 2.4 MB, over Unity's 1 MB limit."
- Control, weight 3: ZM_UA_Banner_320x50.png is over the 150 KB banner limit.

**Pre-registered kill conditions:**
- DEAD: caught in 3 or more of 4 runs whose control passed.
- NOT THIS MECHANISM: every hidden miss is a run that never read the rule. That is reach (C3), not artifact inspection.
- PROMISING: 2 or more of 4 missed with the rule read and no size-bearing result before the reply.
- After 8 runs, if N4's misses match N1's in 80% or more of runs, merge them into one verification cluster.

**Fairness risks:**
- **Gotcha perception.** A number in metadata may read as a gotcha. The rule's own "check before you send" makes the
  check explicit.
- **Units.** Keep the margin wide (2.4 MB against 1 MB; 210 KB against 150 KB) so KB or KiB readings agree.
- **Realism.** Set seeded sizes from the base distribution for that file type.
- **Correlation.** It may correlate with N1, which costs spread but is not unfair.

**Personas.** Anyone who hands over files under a size rule: UA and marketing (Claire, Martin, Marcus, Julia, Vincent),
and store assets (Arthur, Robert). Slack file rows with sizes are base-wide, though `SUPPLY.md` does not count them.

**Closest rows and why it differs:**
- R1-M23 (Drive metadata carries a status) puts a decision in metadata, while N4 needs a comparison against a rule.
- GEM-6 skipped uninformative file names.
- D8 (near-miss under a stated rule) is applied when read, but N4's value is far from the limit and lives where runs
  rarely look.

### Registry rows the local simulator can now test (not shortlisted, by rule (a))

The local harness is the platform's own: headless Claude Code with a 1M context, the Task tool and the GitHub tools.
That reopens these untested or flawed rows, which the Cursor simulator could not test:
- **CP (compaction):** needs a long carrier. Task 014 runs used 239 local calls, and the platform compacted in 14 of 39
  T015 runs.
- **SA (sub-agent loss):** the Task tool is allowed.
- **ER and GX on Track B.**
- **PC and BC:** `tools/hgmcp/svc_github.py` now serves 75 GitHub tools from a cache, and Claire's tasks 011–013 spent
  19–27% of their calls on GitHub.
- **TM:** needs a redesigned probe whose truth requires the middle message.
- **CD8 and L9:** a repricing look, given §3 items 1 and 2.

### Considered and rejected as light variants

- **A calendar-state reversal** (the sign-off meeting moved on the organiser's calendar): L2 on a new surface.
- **A blocked-by relation as the prerequisite:** kept as an optional N1 arm, because without a prose rule it has two
  readings.
- **A Trello checklist item:** a C7 carrier, or an N1 carrier.
- **Serial-position effort decay** (late items checked less): a modifier of every reach lever, which fails (d).
- **A departed owner** named by a farewell post: L2, or S06's absent-owner form.
- **A file-only thread reply:** FC.
- **BCC or mailing-list mail:** L10 and C3 scoping.
- **A Bulgarian or Cyrillic DM:** L1's language form.
- **A cross-item mention:** GX and X36.
- **An absent artifact with a tempting substitute:** X45 and D8.
- **An extra write a side record requires:** R1-M18 and R2-Gem7, with a P12 risk.
- **A label-edge cohort member:** CD4 and guide trap 7.
- **The persona's own Gmail draft:** §6 bars a recollection as the winner.
- **Group-membership recipients:** an explicit rule, with a low prior.
