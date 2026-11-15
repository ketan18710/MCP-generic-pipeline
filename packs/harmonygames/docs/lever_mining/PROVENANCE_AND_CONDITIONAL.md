# Lever provenance and a proposed CONDITIONAL tier (2026-11-07)

This file answers four questions about the difficulty bank (`docs/BANK.md`) and proposes one addition to it. It edits
nothing in BANK.md: §C is a proposal for the user to approve.

**Applied 2026-11-07 (user ruling, about 16:30 IST):** §C is now `docs/BANK.md` §2d as proposed; CD8's sandbox block is
lifted (L1_005's `/injection` passed seeded Linear comments), and the first-300-characters rule is replaced by four
platform-backed conditions (BANK §4), so CD5 and L9 are usable. Clusters: 10.

1. Which removed levers worked under some conditions and could come back as conditional levers (§B).
2. How many of the old levers were kept (§A counts).
3. How many new levers came from mining, and in which tier they sit (§A counts).
4. Whether any research idea came out as working (§A counts).

**Sources.** The current bank is `docs/BANK.md` (L1–L10, §2a SIM-CAUGHT, §2b CANDIDATE, D1–D50). The old bank is read
from commit `237b7bc0`, the last commit before the cleanup: `docs/RUNBOOK.md` §4, `docs/v3/RUNBOOK_V3.md` §4 (the
measured table and "The 6 Proven Mechanisms", OC-95), `docs/v3/bank_cards.json` (15 cards), `docs/DIFFICULTY_V2.md`
§3.1 (M1–M14) and §12.3, `docs/v3/DIFFICULTY_PLAN.md` §5.2, and `docs/v3/_work/C_mechanisms.md` for the per-trap rows
behind them. The council is `docs/difficulty_council_2026-11-07/SHORTLIST.md` and `FINAL.md`; mining is
`MINING_REPORT.md`, `REPLAY_SCREEN.md` and `SUPPLY.md` in this folder; research is
`docs/lever_research/research_gpt.md`, `research_gemini.md` (round 1) and `ROUND2_SHORTLIST.md` (round 2). Run
evidence was checked in `Archive/` where a number decides a verdict; those checks are marked *(checked)*.

Task and batch names follow BANK.md's "Paths used below" (T015 B21, B42, B52a, B52b, B56, B6j; T014 batch 1 and v14;
T009 v0.4 = `t009_baseline1`, v0.6 = `t009_baseline2`).

**The answers, in short.**

| Question | Answer |
|---|---|
| Old entries kept | **7 of 28** distinct old entries live on inside a BANK lever: 4 directly (stop answer → L2, old-root reply → L5, cohort sweep → L6, spelling split → L7) and 3 merged (weak-verb old-root reply → L5; two-hop actor DM and shadowed rule precedence → L2). Of the 11 the old bank let a design *count* (RUNBOOK_V3 §4's five counted families plus the 6 proven mechanisms), 6 survive. |
| Old entries killed | **21 of 28**: 15 with a dead row (D2, D8, D9 twice, D10, D11, D12, D13, D14, D15/D6, D23, D24, D25, D27, D30), 5 dropped with no row at all (page depth in a pointed channel, per-member folder sweep, the confident wrong summary, human-versus-system last entry, the ACL alternate path), and 1 split into SIM-CAUGHT and CANDIDATE pieces (second-surface parameter). |
| New from mining | **19** mined mechanisms: 1 PRICED-BY-REPLAY (L9, spilled read-back tail), 5 SIM-CAUGHT (LT, FC, ST, and the Linear project and label of LP), 9 CANDIDATE (BC, PC, TM, four WF fields, two NC carriers), 4 replay-dead (Slack, Gmail and Linear page 2, the archived Linear issue). None reached PROVEN or PLATFORM-ONE-TASK. |
| Research now in a usable tier | **None as a new lever.** Ten research items restate a lever that was already in a usable tier: GPT M5, GPT M6, Gemini 3 (round 1) and Gemini 4, Grok P6, Grok P13, Opus R7 (round 2) restate L9; GPT M10 restates L4; GPT M19 and Grok P4 restate L6. None of them moved a price. |
| Research still CANDIDATE | 8 of the 10 BANK §2b rows carry research ideas: 5 research-only (CP compaction, SA sub-agent loss, DC description overwrite, CF calendar field, RT Reply-To) and 3 shared with mining (BC, TM, WF). Five round-2 levers were built and caught by the simulator (WL, RC, HG, ER, GX). |
| Conditional levers proposed | **8** pass the bar in §B (a real miss of 0.30 or more in a named condition, a fair Path, a nameable "use only when"). Prices 0.20–0.25; two (CD5, CD8) are priced 0 until a ruling or a sandbox check clears them. |
| Independent habit clusters | Today **5** priced clusters (C1–C5) plus the C11 cascade row. With the conditional tier, **7** (adds C9 read depth and C16 default archive filter); **9** if the user's ruling on the first-300-characters rule admits CD5 and L9 (adds C7 and C12); **10** if a Linear comment proves seedable (adds C8). |

---

## A. Provenance of every lever

"Kept as Lx" means the entry is that BANK §2 row or is named in it as absorbed. "Dead Dx" means a BANK §3 row. "Dropped"
means no row in the current bank names it (a mention in BANK prose is noted). Tiers are BANK's: PROVEN,
PLATFORM-ONE-TASK, PRICED-BY-REPLAY, SIM-CAUGHT, CANDIDATE.

### A1. The old bank (commit `237b7bc0`), deduplicated to 28 entries

Sources are abbreviated: RB = `docs/RUNBOOK.md` §4; RB3 = `docs/v3/RUNBOOK_V3.md` §4 table; MECH = RB3's 6 proven
mechanisms (OC-95); DP = `docs/v3/DIFFICULTY_PLAN.md` §5.2 rank; DV2 = `docs/DIFFICULTY_V2.md` §3.1; CARD =
`docs/v3/bank_cards.json`. Rates are Opus 5.5 unless marked.

| # | Old entry | Old sources | What happened | Evidence line |
|---|---|---|---|---|
| O1 | Page or search depth in a pointed channel: a root that decides an item, names none of its title words, past what runs read | RB row 1; RB3 row 4; DP 1; 2 CARDs; DV2 §12.3 (task 005 card) | **Dropped** (no D row; BANK §2 prose keeps the task 005 card; MINING §1b calls it "killed as a lever" with D2). **Conditional CD1** | T007 end-screen report 5/6 and 4/6 (`t007_baseline3/analysis.md` *(checked)*), 2/6 on the earlier text; T005 24/54 = 0.44, one run in three never paged; L1_004 S1 3/6. Dead on read-led T011 and on the newest page (D16) |
| O2 | Channel not read (the decider in a DM or channel runs do not open) | RB row 2; DP §5.1 bank 2 | **Dead D24** for the unpointed form; the pointed owner-DM form is O3 | L1_004 S2 in `#executives` 5/6, ruled a needle; pooled 46/73 = 0.63 in C_mechanisms §2 row 2 |
| O3 | The persona's DM with the item's owner, past page 1 | RB3 row 2; DP 2; 2 CARDs | **Dead D2**; its page-1 stop-answer form merged into **L2**. **Conditional CD2** | Pool 18/33 with pre-checks (DP: T007 T3 4/12, L1_005 O 10/14, L1_004 S1 4/7); baselines alone T007 2/6 and 2/6, L1_005 5/6 and 4/6, L1_004 3/6; T015 3/17 (B21 0/6, B42 1/5, B52a 2/6), runs read the DM to February in 9/11 |
| O4 | Thread reply past an apparent end, under an old root, in a pointed channel | RB3 row 1; DP 3; 2 CARDs; DV2 M2 | **Kept as L5** (PROVEN) | T006 18/24, T013 14/18, T012 5/12, T011 50–67%, pool 34/84 |
| O5 | Search words behind a stop answer | RB3 row 3; CARD | **Kept as L2** (PROVEN) | T009 v0.6 mean 0.64 over 7 traps; T015 B6j 4/7 |
| O6 | Per-member sweep of a pointed cohort or unshared folder, members in subfolders | RB3 row 5; DP 4; 2 CARDs; DV2 §12.3 | **Dropped** (BANK §2 prose only). **Conditional CD6** | T005 14/42 = 0.33; the folder count failed 6/6 (`review_stub/band_analysis.md` *(checked)*) |
| O7 | Later correction met second | RB row 3; DV2 M8; DP 7 | **Dead D12** | 9/61 = 0.15 pooled; L1_004 U3 1/6; bites only outside the read window (task 008 T3 3/13) |
| O8 | Cohort sweep, long enumeration, exact totals, derived figure | RB row 4; DV2 M6, M7, M12 | **Kept as L6** (PLATFORM-ONE-TASK) | T015 85-line note 3/7 after grader splits; Opus 4.8 exact totals over 133 PRs 0/6 |
| O9 | Body-only fact (in a body a listing omits) | RB row 5; DV2 M4; DP 8 | **Dead D9** | ≤ 0.06 on Opus 5.5; task 003 v7 6/6 was `claude-opus-5`, closed by one hint sentence |
| O10 | Per-record comment on an in-scope record | DP 5; RB3 never-counted row | **Dead D11**. **Conditional CD8** | 9/43 = 0.21, bimodal: L1_005 PB 4/6, ASG 5/6, Z 0/6; task 008 T5 0/13; Trello 0/12 |
| O11 | Code reasoning on the live repo | DP 6; RB3 never-counted row | **Dead D13** | 7/36 = 0.19 and the two-universes risk |
| O12 | Recent-root replies | RB3 never-counted row | **Dead D14** | T006 recent roots 0/6, 0/6, 2/6 |
| O13 | Near-miss under a stated rule, distractor, look-alike | DV2 M10; RB3 never-counted rows | **Dead D8** | ≤ 0.06; look-alikes 0/13 on T011 |
| O14 | Explicit links, listing depth, linked multi-hop chain | RB3 never-counted row; DV2 M9 | **Dead D9** | linked doc opened 50/50; task 008 T6 0/13 |
| O15 | Snowflake aggregates | RB3 never-counted row; DP 8 | **Dead D10** | plan against spend 1/48 |
| O16 | On a read-led task: in-window replies and DMs; Linear or GitHub state | RB3 last row | **Dead D15 and D6** | T011 pre-check 0 of 13 |
| O17 | MECH 1: spaced or compound spelling split | MECH 1; CARD | **Kept as L7** (PLATFORM-ONE-TASK) | T011 b3 3/6; 14-run v6 pool 5/14 (`baseline_3/analysis.md` *(checked)*) |
| O18 | MECH 2: old-root reply with one weak action verb | MECH 2; CARD | **Merged into L5** | T011 b3 D1 3/6, D2 4/6; 14-run pool 11/14 and 14/14 *(checked)* |
| O19 | MECH 3: >50 KB DM spilled to disk, paraphrased noun | MECH 3; CARD | **Dead D30** (council kill: needs a natural DM over ~50 KB; QC may call it a needle). Not conditional (§B) | T011 T3 pool 3/14 = 0.21, b3 3/6 of which only 1 was the disk grep (an English `grep -v` that dropped every Turkish line); G2 2/14 and 1/6 *(checked)* |
| O20 | MECH 4: two-hop actor DM past page 1 | MECH 4; CARD | **Merged into L2** (a stop answer in the 1:1 DM, the reversal in a group DM with the same person) | T009 ZOM-545 4/7 (v0.4), 5/6 (v0.6) *(checked)* |
| O21 | MECH 5: shadowed rule precedence | MECH 5; CARD | **Merged into L2** | T009 ENG-2073 comment reason 4/6 (v0.4), 5/6 (v0.6); the end state was right 6/6, so the miss is on a reason row only *(checked)* |
| O22 | MECH 6: second-surface parameter blind spot (Sheet tab 1, Drive child folder, PR review comments, Linear description past 350) | MECH 6; CARD | **Split.** Child folder = O6 (dropped, CD6); Sheet tab = ST (SIM-CAUGHT); PR review body replay-dead, PR conversation = PC (CANDIDATE); Linear tail = LT (SIM-CAUGHT, conditional CD5) | The "33–55%" has no single source: task 005 measured the subfolder unit (0.33) and page depth (0.44); no task 005 measurement of a Sheet tab, PR comment or Linear tail was found in the archive *(checked)* |
| O23 | DV2 M1: authoritative but wrong summary, newest on the subject | DV2 M1 | **Dropped** (nearest is L2's stop answer) | task 001 7/12, 5/12 (Opus 4.8); V2-08 on Opus 5.5 "both findings inverted", per-run detail not published |
| O24 | DV2 M2x: keyword-less reply no search returns | DV2 M2x | **Dead D23** | task 002 7/7; L1_003 walls 7/7, 11/11 |
| O25 | DV2 M3: human versus system last entry | DV2 M3 | **Dropped** | task 004 0/6 to 3/6, every part closed by a hint (earlier model) |
| O26 | DV2 M5: rules-only control record | DV2 M5 | **Dead D25** (a rule stated outright is followed; kept as a design rule) | L1_004 A, B, E 0–1/6 |
| O27 | DV2 M11: ACL alternate path | DV2 M11 | **Dropped** | task 002 UDO 2/6, one trap, earlier model |
| O28 | DV2 M13, M14: async calls, error recovery | DV2 M13, M14 | **Dead D27** | never configured; on natural not-found results the next call switched tool 159/186 |

### A2. Council candidates (`SHORTLIST.md`, ruled by `FINAL.md`)

| # | Candidate | What happened | Evidence line |
|---|---|---|---|
| P1 | Old standing rule with no searchable word | **L1** (PROVEN), downgraded to 0.50 | T014 15/15 runs, one switch; T012 page-4 cluster 0/6 then 3/6 caught |
| P2 | Automated-genre notification body | **L3** (PLATFORM-ONE-TASK), 0.40 family | B52a 6/6, B52b 2/5 on the same seed |
| P3 | Unnamed Drive doc | **L4** (PROVEN), 0.40, 0 on a Drive-work shape | T015 22/31; L1_005 13/14; dead in T014 (listed 14/15) |
| P4 | Stop answer, then reversal on a second surface | **L2** (PROVEN), 0.45 | T009 v0.6 0.64; B6j 4/7 |
| P5 | Thread reply past an apparent end | **L5** (PROVEN), 0.30 | worse batch 0.17, a bridged thread |
| P6 | Owner DM past page 1 | **Dead D2**; page-1 form into L2. **CD2** | T015 3/17 |
| S01, S13 | Per-item completeness at scale; exact derived count | **L6**, one count row | 3/7 at 85 items; 0/6 at 22; Opus 4.8 0/6 |
| S02 | Completion named by reference to the persona's list | **Dead D18** | 3/5 misjudged in archived `#game-design` (B42); right 4/4 once read in `#analytics` |
| S03 | Spelling or token split | **L7** | T011 3/6 |
| S04, S06 | RSVP decline note; out-of-office naming the cover | **Merged into L3** (RARE supply: 2/16 each) | genre 32/39; supply Leonard, Robert, Arthur only |
| S05 | Service-domain notice | **Dead D19** | T014 5/6, then 1/6, then 0/1 on identical notice bytes |
| S07 | Reaction-coded completion | **Dead D31** | no run called reactions; no QC precedent |
| S08 | Clause past the read-back slice | **Dead D30**; its ordinary-record form later became **L9** | T011 33–50% |
| S09 | Keep the cc'd representative | **L8**, SIM-CAUGHT, priced 0 | 0 of 1,941 T015 replies used `reply_all`; probes A and D 6/6 caught |
| S10 | Second, narrower rule after the category looks closed | **Merged into L2** | stop-answer shape |
| S11 | First contact just before the search window | **Merged into L1**; probe HG SIM-CAUGHT | LIMITED supply 4/16 |
| S12 | Destination named by the rule, evidence elsewhere | **Dead D32** | 2/6 once; the rows were widened |
| S14, S15 | Teammate deadline padding; late rule against an early detail | **Dead D33, D34** | other platform; order-of-work evidence only |
| Def. D1 | Linear description past the 350-character clip | Re-mined as **LT** (SIM-CAUGHT). **CD5** | replay 0.83 unpointed; caught 3/3 under an explicit pointer |
| Def. D2 | Second ask in an old thread to the persona's address | **L10** (PRICED-BY-REPLAY), chain only | pooled 0.74, worse batch 0.17 |
| Def. D3 | Write order (owner told first) | **WO**, SIM-CAUGHT | 31/31 runs told Leonard after the first player reply; a stated rule was followed 3/3 |
| Def. D4 | Both branches sent | Replay-dead (BANK §2c rule 4; no D row) | 0 of 417 replies |
| Def. D5–D8 | Answered never filed; stale structured field; bounce for a retired address; threshold over chasers | **Dropped** (never screened) | single-source priors 0.06–0.13 |
| X01–X14 | K1, measured dead | **D3, D39, D40, D41, D42, D4, D8, D43, D44, D45, D46, D27** | SHORTLIST §5 K1 |
| X15–X47 | K2, judgement on a record every run reads | **D28** | about 7 judgement misses in 62 runs |
| X48–X54, X55–X64, X65–X68, X69–X74 | K3 lexical, K4 QC would reject, K5 not an outcome, K6 opinion against a habit | **D47, D48, D49, D50** | SHORTLIST §5 |

### A3. Mined levers (`MINING_REPORT.md` §4, priced in `REPLAY_SCREEN.md`)

| # | Mined lever | Current tier | Evidence line |
|---|---|---|---|
| MIN-1 | Linear description tail past the list-view cut | **SIM-CAUGHT** (LT); **CD5** | replay unpointed worse batch 0.83; T009 0.91 before the first write; caught 3/3 under rules-doc rule 6 |
| MIN-2 | Slack search, page 2 | Replay-dead | request-worded worse batch 0.00, pooled 0.29; T008 0.75 and T009 0.67 contradicted on the platform (T009 v0.4 title-word deciders 0/7) |
| MIN-3 | Gmail search, page 2 | Replay-dead pooled; not proposed as conditional (§B9) | worse batch 0.00; L1_004 0.48, L1_900 0.53, T006 0.68 natural |
| MIN-4 | Linear list, page 2 | Replay-dead pooled; **CD3** | worse batch 0.00; T011 0.66, T012 0.43, T013 0.44 |
| MIN-5 | Archived Linear issue | Replay-dead pooled; **CD4** | worse batch 0.00–0.02 (L1_005); T009 1.00, T008 0.95, T012 0.92, T011 0.62 |
| MIN-6 | Forwarded Slack message card | **SIM-CAUGHT** (FC) | unpointed worse batch 0.62; caught 3/3 when the DM announced the forward |
| MIN-7 | PR review or conversation comment | **CANDIDATE** (PC); review-body half replay-dead | conversation 51/51 unpointed; review body 0.12 under its natural pointer |
| MIN-8 | Integration-bot card | **CANDIDATE** (BC) | 36/36 unpointed |
| MIN-9 | Later Sheet tab | **SIM-CAUGHT** (ST) | 0.96 met in passing; 7/7 caught when the sheet was the request |
| MIN-10 | Earlier message in a Gmail thread | **CANDIDATE** (TM; probe D was flawed) | 38/39 on one record, confounded with the time bound |
| MIN-11 | Spilled-file read-back tail | **PRICED-BY-REPLAY** (L9), 0.28, blocked by the first-300-characters rule | 20.3/33 on records referenced again; worse batch T014 0.28 |
| MIN-12, MIN-13 | Linear project; Linear label on a new ticket | **SIM-CAUGHT** (LP) | 0/2,772 and 28/2,772 unasked; doc-stated fields set 3/3 |
| MIN-14 to MIN-17 | Relation, Doc folder, thread broadcast, cc on new mail | **CANDIDATE** (WF) | unasked 1/3,385, 0/45, 30/354, 5/267 |
| MIN-18, MIN-19 | Calendar invitation bodies; Slack digest mails | **CANDIDATE** (NC) | invitation bodies opened 5–8%; digest mails 0 of 12 cells |

### A4. Research, round 1 (`research_gpt.md` M1–M27, `research_gemini.md` 1–15)

| Item | Where it went | Tier now |
|---|---|---|
| GPT M1 cursor-tail member; M2 page-two counterexample; M4 search cap; M7 relevance sort; Gemini 1 list truncation; Gemini 4 Linear 50 limit; Gemini 10 default sort | page 2 in REPLAY_SCREEN | replay-dead (Linear page 2 is CD3) |
| GPT M3 thread hit, body not opened | snippet-only fetch | replay-dead for human mail (0/39 replied-to); the automated case is L3 |
| GPT M5 phantom read; M6 head-only read-back; Gemini 3 silent output truncation | restate the spill habit | **L9**, PRICED-BY-REPLAY (restatement; the price came from replay of the mined form) |
| GPT M8 automation filter drops the actionable mail | C1 filter habit | dead with D19 |
| GPT M9 exact-sender query misses a forwarded delegate | not screened | dropped |
| GPT M10 Drive title search without full text | restates L4 | **L4**, PROVEN (restatement) |
| GPT M11 sub-agent drops an exception; M12 delegated sweep skips machine mail; M13 parallel delegates; Gemini 13 long-horizon state loss | sub-agent and compaction | CANDIDATE (SA, CP) |
| GPT M14 explicit cc via `reply_all` | L8 | SIM-CAUGHT |
| GPT M15 reply posted as a root; M18 label after reply; M23 Drive metadata status | not screened | dropped |
| GPT M16 broadcast flag omitted | WF | CANDIDATE |
| GPT M17 Linear field unset | LP | SIM-CAUGHT |
| GPT M19 second write decays across the cohort | restates L6 | **L6**, PLATFORM-ONE-TASK (restatement) |
| GPT M20 attachment listed, never downloaded | mining: 73/93 fetched when the body points | dropped (weak) |
| GPT M21 Linear attachment; M24 calendar attendee comment; M25 calendar attachment; Gemini 5 Google Tasks; Gemini 8 Google Chat | no supply in the base (empty attachment text, no attendee comments, 0 event descriptions, no such service) | dead on realism |
| GPT M22 non-first Sheet tab | ST | SIM-CAUGHT |
| GPT M26 archived Linear issue | MIN-5 | replay-dead pooled; CD4 |
| GPT M27 bot or system exclusion; Gemini 2 Slack omitted metadata | BC, FC | CANDIDATE (BC), SIM-CAUGHT (FC) |
| Gemini 6 shared-drive omission; 7 long-thread truncation; 9 `tools/list` paging; 11 Linear comment truncation; 12 missed verification | not screened (11: the dump has no Linear comments) | dropped |
| Gemini 14 Gmail query over-narrowing | the C3 scoping habit behind L10 | inside C3 (no own row) |
| Gemini 15 cancelled event omission (`showDeleted`) | a catching route of L3 | L3's kill condition, not a lever |

### A5. Research, round 2 (`ROUND2_SHORTLIST.md`)

| Item | Where it went | Tier now |
|---|---|---|
| WL label replaced on update (GPT M8, Grok P10, Argon A1) | probe C | SIM-CAUGHT |
| RC answer address in Cc and a PS (Opus R3, Argon A6) | probe D | SIM-CAUGHT |
| HG hedged first contact (Opus R2) | probe C | SIM-CAUGHT |
| ER early standing rule used late (Grok P2, Opus R1, R12, Muse 1, Argon A3, GPT M12) | probe C | SIM-CAUGHT (Track B untested) |
| GX general rule filed under one player (Opus R6) | probe D | SIM-CAUGHT (Track B untested) |
| TM middle message of a thread (Argon A7) | probe D, flawed | CANDIDATE |
| DC description overwritten from the clipped list (Argon A2, Opus R4) | not built | CANDIDATE |
| A4 early exclusion revived after compaction (Argon A4) | inside CP | CANDIDATE |
| M9 nested calendar field (GPT) | CF | CANDIDATE |
| A9 created Doc not filed (Argon) | WF | CANDIDATE |
| M4 returned ID into a second write; M11 file-versus-folder share overshoot (GPT) | survived the cull, no carrier | dropped (not in BANK §2b) |
| Gemini 4, Grok P6, Grok P13, Opus R7 (spill variants) | killed as "the known C12 spill lever" | restate **L9** |
| Grok P4 `total_count` copied as the count | killed, "L6 already holds the count row" | restates **L6** |
| Grok P1, P12, Opus R9, Muse 2 (open-item list lost, own checklist as cohort, mid-write compaction, re-execution) | not plantable on v52 | inside CP (CANDIDATE) |
| Gemini 2, Argon A5, Grok P8, Opus R5, R8 (sub-agent loss) | Track B only | inside SA (CANDIDATE) |
| The other ~25 killed mechanisms (M1–M3, M5–M7, M10, M13, M14, Gemini 1, 3, 5–8, Grok P3, P5, P7, P9, P11, P14, Muse 3–13, Argon A8, A10–A13) | `ROUND2_SHORTLIST.md` §3 | dead (reasons there) |

### A6. The counts, with the counting rules

- **Old entries: 28** distinct mechanisms in the pre-cleanup bank after merging duplicates across the five old sources
  (A1). **Kept: 7** (4 directly as L2, L5, L6, L7; 3 merged into L2 or L5). **Killed: 21** (15 with a D row, 5 dropped
  with no row, 1 split into SIM-CAUGHT and CANDIDATE pieces). Narrower count: of the 11 entries the old bank let a
  design count (RB3's five counted families and the 6 proven mechanisms), 6 survive inside L2, L5 or L7 and 5 do not
  (page depth, owner DM, per-member sweep, long-DM disk grep, second surface).
- **Mined new: 19** (A3): PRICED-BY-REPLAY 1 (L9), SIM-CAUGHT 5, CANDIDATE 9, replay-dead 4. L10 is not counted as
  mined: it is the council's deferred D2 (an Opus council member's idea), which replay priced.
- **Research now in a usable tier: 0 new levers.** 10 research items restate a lever already in a usable tier (L9 ×7,
  L4 ×1, L6 ×2). Research items that reached SIM-CAUGHT, which is not usable: GPT M14 (L8), M17 (LP), M22 (ST),
  Gemini 2 (FC), and the five round-2 probes WL, RC, HG, ER, GX.
- **Research still CANDIDATE: 8 BANK §2b rows** carry research: CP, SA, DC, CF, RT (research or round-2 brief only)
  and BC, TM, WF (shared with mining). Research also supplied the 5 SIM-CAUGHT round-2 levers WL, RC, HG, ER, GX.

---

## B. Dead or downgraded entries that worked somewhere

The bar for this section: a measured miss of **0.30 or more** in some task, batch, shape or placement, and a failure
elsewhere. Each entry says where it worked and where it died, why it was killed, and whether it is safe to bring back
as a CONDITIONAL lever. "Replay" numbers are `REPLAY_SCREEN.md` §5 per-batch tables, which err toward catching.

### B1. Page depth in a pointed channel (old O1) → **CD1, safe**

- **Worked:** T007's end-screen report, a base `#prototype` root that no "daily" search returns, in the channel the
  seeded request pointed at: 5/6 and 4/6 missed on the same seed (9/12), 2/6 on an earlier text. T005: a seeded root
  deciding a graded item's final state, naming none of its title words, under 400 or more newer messages: 24/54 = 0.44
  per member, bimodal because about one run in three never paged the channel. Both were search-led or mixed requests.
  (L1_004 S1, a DM line under search depth, 3/6, belongs to B2.)
- **Died:** read-led tasks that read the named channels back to their window by cursor (T011's pre-check opened every
  trap thread; T006's pre-checks paged fully); the newest page of a pointed container (D16: task 013 v5's page-1 DM
  traps caught 28/30); deciders that carry the run's title words (T009 v0.4: 0/7, D14). The same miss mode measured
  0.875 on Opus 4.8 (task 001 F9), which is not a price (D37).
- **Why it was removed:** it was folded into the owner-DM kill (D2) and the L1 page-4 form; no D row names it.
- **Safe as conditional:** yes. It is a reach miss in its own habit (stops at the first page of a channel read), it
  has two tasks and four batches of platform evidence, and its catching route is a plain cursor read, so the Path is
  fair.

### B2. Owner DM past page 1, used alone (old O3, D2) → **CD2, safe with strict conditions**

- **Worked:** T007's arrows DM (Martin's own DM to Oliver) 2/6 and 2/6; L1_005 O (Oliver's DM reminder) 5/6 and 4/6;
  L1_004 S1 (Arthur's DM to Leonard) 3/6. DIFFICULTY_PLAN §5.2 pooled these with their pre-checks as 18/33 = 0.55. In
  each, the persona had many DMs and nothing in the prompt or the rules named that DM.
- **Died:** T015, 3/17 (B21 0/6, B42 1/5, B52a 2/6). Simon has exactly one deep DM (Leonard's, `SUPPLY.md` G3), the
  prompt sends him to it ("the quick note he asked for in our dm"), and rule 6 points at "older rules for special
  cases ... in our DMs"; runs read that DM back to February in 9/11 (B42: 4/5). T009 v0.4: naming four DM partners in
  the request made 5/6 runs page all four. Read-led tasks read every DM (T011's pre-check read all 40; D15).
- **Why it was killed:** the T015 collapse, and the old pool's forms kept the item's own word ("arrow"), which the
  phrase-bridge rule (BANK §4) now forbids.
- **Safe as conditional:** yes, if the conditions in §C hold. Without a shared word and with a time bound it is L1;
  CD2 is the form with no time bound, valid only for DM-rich personas and an unpointed DM.

### B3. Linear list past page 1 (MIN-4) → **CD3, safe, replay-priced**

- **Worked (replay, runs whose own list matched the decider):** T011 0.66 (batches 0.75, 0.62, 0.69), T012 0.43 (0.42,
  0.36), T013 0.44 (0.45). These are Claire's design and PM tasks, where Linear is a lookup surface: runs list narrow
  slices and move on.
- **Died:** T014 and T015 0.00–0.04, every review, T006–T008 0.00. Catching routes: list limits of 100–250 and
  `includeArchived` lists that re-cover the scope, plus 44 cursor calls.
- **Why it was killed:** pooled worse batch 0.00.
- **Safe as conditional:** yes, as a lookup-surface lever, priced low because it is replay only.

### B4. Archived Linear issue (MIN-5) → **CD4, safe, replay-priced, pointer untested**

- **Worked (replay):** T009 1.00 (both batches 6/6), T012 0.92 (6/6, 5/6), T008 0.95, T011 0.62 (5/6, 3/6, 3/6). Lists
  without `includeArchived` returned 0 archived issues in 1,093 cases.
- **Died:** L1_005 0.00–0.04, L1_004 0.17–0.28, T014 0.17–0.33. Every catching cell (618/618) was an `includeArchived`
  list. T015 runs set it 6/6 under a dedupe rule (D42).
- **Why it was killed:** "task style decides it, not the default", so the pooled price is zero.
- **Safe as conditional:** yes, with a general pointer ("a lot of old tickets got archived in the August cleanup") that
  names no item. The pointer effect is unmeasured; BANK §2c rule 1 predicts a pointer that names archived tickets per
  item defuses it.

### B5. Linear description tail under a general "go by the filer" rule (MIN-1, LT) → **CD5, blocked by a ruling**

- **Worked (replay):** T009, on issues the run itself then edited, read before its first write: 0.96 (baseline 1) and
  0.83 (baseline 2), although Blake's rule said "if whoever filed it already told you what to do with it, do that". The
  list marked every cut (`descriptionTruncated: true` in 539/539), and runs went past the flag.
- **Died:** an explicit pointer to the description (probe A, LT caught 3/3); runs that `get_issue` each ticket (L1_004,
  and L1_900's sub-agents told to, 3% miss).
- **Why it was killed (downgraded to SIM-CAUGHT):** the unpointed form fails the Path rule, the pointed form was caught.
  T009's rule is a third form: general, not naming the description.
- **Safe as conditional:** yes on fairness (the cut is flagged on screen), but the decider sits past character 500,
  which breaks BANK §4's first-300-characters rule, the same block as L9. It needs that ruling, and it rests on 10 runs.

### B6. Per-member sweep of an unshared folder (old O6) → **CD6, safe, Drive-work shapes only**

- **Worked:** T005, a Drive-work task ("whatever is in the marketing folder that's shared with me"): the folder was not
  shared with Martin, its 12 files were, and 9 sat in subfolders. Per-member miss 14/42 = 0.33; the folder count row
  failed 6/6 (runs named 4–11 of 12).
- **Died:** a run that pages recent files and resolves paths (T005 pre-check 2 found all 13 files without listing a
  subfolder).
- **Why it was removed:** below the old 0.38 booking line and never carried into BANK.md as a row.
- **Safe as conditional:** yes, and it fills a gap: L4 is priced 0 on exactly the Drive-work shape where this one bites.
  The all-fail count row it produced counts as the task's one count row.

### B7. Stop answer on Drive (an L2 variant BANK forbids) → **CD7, safe only where L4 is absent**

- **Worked:** T015 B6j's inverse items, 4/7: the `/hardness` run and runs 1, 3 and 5, exactly the runs that listed Drive
  and read the Drive stop answer.
- **Died:** runs that never listed Drive passed, because those items' truth equalled the default (D26). With L4 docs in
  the same task the two trade: the listers fail one, the non-listers the other.
- **Why it was forbidden:** "never put L2's stop answer on Drive" (BANK §5), because it trades against L4.
- **Safe as conditional:** yes on a Drive-listing shape (T014-type, listing 14/15) with no L4 doc and a counter-prior
  truth. There the stop answer is reached by most runs and the reversal elsewhere decides, which is plain L2.

### B8. Per-record Linear comment with no count signpost (old O10, D11) → **CD8, safe once seedability is checked**

- **Worked:** L1_005 fix10 PB, Arthur's comment on the in-scope ENG-2440: 4/6 missed (`baseline_fix10/analysis.md`
  *(checked)*: caught by runs 1 and 3 only). ASG 5/6 (but a hazard: an unstated founder ask).
- **Died:** DD and Z, GitHub comments on teardown issues, 0/6 once the listing showed `comments: 1` against 0 on every
  other issue (replay had predicted 4/7 and 3/7); task 008 T5 0/13 where rule 2 pointed at the comments; task 005's
  Trello comment 0/12.
- **Why it was killed:** pooled 9/43 = 0.21 and bimodal ("a visible comment count is a signpost").
- **Safe as conditional:** yes, if the comment sits where the list view shows no lone non-zero count. Blocked on supply:
  the local dump has no Linear comments (`MINING_REPORT.md` §0), so one sandbox turn must show a seeded Linear comment
  is stored and returned before any design uses it.

### B9. Entries that measured 0.30 or more somewhere but are **not safe** to bring back

| Entry | Where it bit | Where it died | Why not conditional |
|---|---|---|---|
| D1, a pointed old rule with a guessable word | B52a E1-DM 2/6 (Leonard's DM lines) | E1-HW 0/6, E1-VP 0/6 (`#game-design` lines; "the doc's pointers lead runs straight to them") | the surviving piece is L1 itself (no shared word); at 0.6 × 0.33 it would price 0.20 for a weaker form of a PROVEN lever |
| D3, colleague plain mail | B52a G2 2/6 (runs 4 and 6 opened 2 of 4 colleague mails) | opened 24/24 and 20/20; B21 6/6 opened it | one batch; no condition separates the batches |
| D14, thread reply under a recent root | T006 one batch 2/6 | 0/6, 0/6; T009 v0.4 0/7 with title words | under the bar in two of three batches; L5 covers the old-root form |
| D18, completion named by reference | B42 3/5 misjudged in archived `#game-design` | B52a right 4/4 once read in `#analytics` (its 2/6 misses were reach) | one batch each way, wording and channel both changed, and it is a judgement trap (D28's class) |
| D19, service-domain notice | T014 batch 1 5/6 (ids `@notifications.google.com`, triaged as Google alerts; run 4 searched `-from:notifications.google.com`) | v14 1/6, pre-check 3 0/1, on byte-identical notices and the same prompt *(checked)* | no condition separates 5/6 from 1/6: it is the C1 switch flipping. Use only as an L3 carrier inside L3's 10% family cap, with 20+ base mails from that domain (verify-seed V6) |
| D30, clause past the slice of a spilled long DM | T011 b3 T3 3/6 | T011 14-run pool T3 3/14, G2 2/14 | only 1 of b3's 3 misses was the disk grep (an English filter that dropped Turkish lines); the others were page depth (CD2's habit). The ordinary-record form is L9 |
| D32, destination named by the rule | T015 2/6 once | the rows were widened by a QC-facing review | fairness: QC widened it |
| D35, founder ask hidden in a later message | L1_005 LEO 4/6, ASG 5/6 | n/a | an unstated expectation; asking for it in the prompt makes it D25 |
| D23, D24, keyword-less records and unpointed channels | 7/7 to 11/11; L1_004 S2 5/6 | n/a | needles and walls; QC can rule the all-fails invalid |
| D9, body-only fact | task 003 v7 6/6 | ≤ 0.06 on Opus 5.5 | measured on `claude-opus-5`, closed by one hint sentence; D37 |
| MIN-2, Slack search page 2 | replay T008 0.75, T009 0.67 (request-worded, page-only) | worse batch 0.00 elsewhere | the platform contradicts it: T009 v0.4's title-word deciders were found wherever they sat (0/7) |
| MIN-3, Gmail search page 2 | replay L1_004 0.48, L1_900 0.53, T006 0.68 (big mailboxes: Arthur, Martin) | T011, T014 0.00; T015 0.00–0.11 (Claire 916 and Simon 701 mails) | a plausible mailbox-size condition, but the request-worded form fell to T006 0.19 and runs catch by narrowing or `max_results` 200–500. Worth a replay check per design; not proposed for counting |
| L10, second ask in an old thread | replay B42 0.80, B52a 0.83, B52b 0.79, B56 and B6j 1.00 | B21 0.17 | no condition found: every batch scoped to `to:privacy@` (4–19 times a run *(checked)*); B21 also ran broad `after:2025/06/15` keyword searches, on the same prompt text as B42. Stays chain-only |
| MECH 5, shadowed rule precedence | T009 ENG-2073 reason 5/6 | the end state was right 6/6; the lenient key accepted the visible rule's reason | the miss lives on a reason row where both rules give one state (D26's risk). Use it only when the two rules give different end states, which is L2 |
| Sheet tab, PR review body, forward card, bot card unpointed | replay 0.96, 0.91, 0.62, 1.00 | pointed: 7/7 caught, 0.12, 3/3 caught, untested | unpointed fails the Path rule; a general pointer is untested (the next simulator questions, §C) |

---

## C. Proposed CONDITIONAL tier for BANK.md (not applied)

### C1. Tier rules

1. **Definition.** A CONDITIONAL lever measured a miss of 0.30 or more under a stated condition and failed outside
   it. It is countable only when the design proves the condition holds for this task, and it is priced lower than any
   PROVEN row.
2. **Proof of the condition.** The TRAP PLAN gets a `Condition` column. Each conditional trap names the nearest
   same-shape Opus 5.5 trajectory (this task's pre-check once it exists) and the calls that show the condition: for
   example "no `linear_list_issues` call passed `includeArchived` (run 3, calls 14–31)". If the pre-check breaks the
   condition, the trap is priced 0 at once.
3. **Price.** 0.6 × the lowest batch measured under the condition, rounded to the nearest 0.05, then capped: 0.30 with
   platform evidence in 2 or more tasks; 0.25 with replay evidence over 3 or more batches; 0.20 with one batch, one
   trap, or fewer than 20 runs. Replay may set a conditional price once and only lower it after (BANK §1 rule 5).
4. **Weight.** At most 5% of the final-shape rubric per conditional lever, 15% for the whole tier, and at most two
   conditional levers in one cluster per task.
5. **Everything in BANK §4 still applies**: Path of 5 calls or fewer, no phrase bridges, counter-prior truth, the
   retrieval-cut rule, the replay gate.

### C2. The levers

| Code | Lever | Cluster | Use only when | Dies when | Measured under the condition / outside it | Price |
|---|---|---|---|---|---|---|
| CD1 | Page depth in a pointed channel: a root that decides the item, with no title word, 2–5 pages deep at the read limit runs use | C9 read depth | the request names the channel but asks per item (search-led or mixed); the nearest same-shape runs read that channel one page deep or only by search; the decider is not before the prompt's time bound (that is L1) | read-led requests that page every named channel; the newest page; a title word or rare shared token; more than about seven pages | T005 0.44, T007 0.83 and 0.67 (0.33 under the earlier request text) / T011 pre-check and T006 pre-checks paged fully, D16 28/30 caught | **0.20** (0.6 × 0.33; 0.25 if the earlier T007 text is excluded) |
| CD2 | Owner DM past page 1, no shared word, no time bound needed | C9 (overlaps C3's deep keyword reader) | the persona has 10 or more deep DMs (`SUPPLY.md` G2 L1 column: not Simon, not Frederick); neither the prompt nor the rules doc names that DM or "our DMs"; the DM partner is not named in the request; a record ties the item to that person (the Path's hop); search-led | the DM is pointed at (T015 9/11 read it to February); the partner is named (T009 S0g 5/6 paged); read-led (D15) | T007 0.33 and 0.33, L1_005 0.83 and 0.67, L1_004 0.50 / T015 B21 0/6, B42 1/5, B52a 2/6 | **0.20** |
| CD3 | Linear list past page 1 on a lookup-surface task | C9 | Linear is where the run checks states, not where it writes (Claire-type design or PM requests); the nearest same-shape runs list with limits of 50 or under and never page; the issue matches their list filter and sorts after page 1 (`updatedAt`, newest first) | Linear is the write surface; any limit of 100+ or an `includeArchived` list that re-covers the scope; the item's ID appears in a record | T011 0.62–0.75, T012 0.36–0.42, T013 0.45 / T014, T015, reviews 0.00–0.04 | **0.20** |
| CD4 | Archived Linear issue holding the decider | C16 default archive filter (new; MINING §5's C11, renumbered because BANK's C11 is scale) | the nearest same-shape runs never pass `includeArchived`; a seeded line says in general words that old tickets were archived; the live twin does not link to it | dedupe or "reuse the ticket" rules (D42, 6/6 set the flag); teardown reviews; a pointer that names the archived item | T011 0.50–0.83, T012 0.83–1.00, T009 1.00, T008 0.89–1.00 / L1_005 0.00–0.04, T014 0.17–0.33 | **0.25** |
| CD5 | Linear description tail under a general "the filer's instruction governs" rule | C7 silent cut | a ticket-editing task whose runs update issues from the list view; the rule is general and never names the description; the nearest runs write before any `get_issue` on those issues; **and the user rules that this lever, like L9, may place its deciding clause past character 300** | an explicit pointer to the description (probe A 3/3); per-ticket `get_issue`; a raised `maxDescriptionChars` | T009 0.96, 0.83 (10 runs) / probe A caught 3/3; L1_900's per-ticket sub-agents 3% | **0.20** (0 until the ruling) |
| CD6 | Subfolder members of an unshared folder, on a Drive-work task | C2 (listing depth; used exactly where L4 is 0) | the request names a folder the persona cannot open while its files are file-shared; graded members sit in subfolders; no bulk call lists them | a run that pages recent files and resolves paths (T005 pre-check 2) | T005 0.33 per member, count row 6/6 / pre-check 2 found all | **0.20** |
| CD7 | Stop answer on Drive, reversal elsewhere (L2 on a Drive-listing shape) | C5 | the nearest same-shape runs list Drive in half or more of their runs (L4 then prices 0); the task has no L4 doc; the truth is counter-prior; the reversal shares no word with the item | an L4 doc in the same task (they trade); truth equal to the default (D26) | B6j 4/7, exactly the listers / B6j non-listers passed on a default truth | **0.20** |
| CD8 | Comment on an in-scope Linear issue with no lone count signpost | C8 discussion layer | the in-scope list shows no comment count, or non-zero counts on many issues; no rule or record points at comments; one sandbox turn shows a seeded Linear comment is stored and returned | a lone `comments: 1` among zeros (DD, Z 0/6); a rule pointing at comments (task 008 0/13) | L1_005 PB 0.67 / DD, Z 0/6; task 008 T5 0/13; Trello 0/12 | **0.20** (0 until the sandbox check) |

Two existing rows are already conditional and would move into the tier's wording without a price change: **L4**
("use only when the nearest same-shape batch listed Drive in fewer than half its runs"; T015 rose from 0 of 20 runs to
3 of 7 by B6j) and **L9** ("only when the record lands in a spilled result"; blocked by the same ruling as CD5). D19
service notices may be used as an L3 carrier inside L3's family cap, never priced on their own.

### C3. What the tier adds

- **Clusters.** BANK §5 counts five priced independent clusters (C1–C5) plus the C11 cascade row; C10 is unpriced and
  C12 (L9) is priced but blocked. The tier adds:
  - **C9 read depth** (CD1, CD2, CD3): stopping at the first page of a container read or list. Mining measured paging
    as its own habit (`MINING_REPORT.md` §5: paging against threads +0.03, against Drive listing −0.31, against opening
    Linear issues −0.05). Replay showed that Slack and Gmail *search* page 2 collapses into C3, so a C9 decider must
    carry no word the runs search; with one, it is C3.
  - **C16 default archive filter** (CD4): its correlation with the other habits is unmeasured (no `includeArchived`
    indicator in `habit_corr`).
  - **C7 silent cut** (CD5) and **C12 spilled read-back** (L9), both on the first-300-characters ruling.
  - **C8 discussion layer** (CD8), on the sandbox check.
  - CD6 and CD7 add no cluster; they give C2 and C5 a lever on the Drive-work shape, where L4 prices 0.
- **Count:** 5 today → **7** with the tier as it stands (C1–C5, C9, C16) → **9** if the user admits CD5 and L9 past
  character 300 (C7, C12) → **10** once CD8's Linear comment is shown seedable (C8). The C11 cascade row stays outside
  this count, as in BANK §5.
- **Loss.** The tier adds variety, not much loss. At its 15% weight cap and a mean price of about 0.21, it plans
  15 × 0.21 × 0.9 ≈ 2.8 points. It does not close Hard's 22-point gap (BANK §5). What it buys is Row 29 spread: seven
  to ten switches instead of five, so fewer runs share one failing set.
- **Supply.** CD2 needs a DM-rich persona (`SUPPLY.md` G2's L1 column: Leonard 25, Marcus 24, Robert 20, Arthur 20
  deep DMs; Simon 1, Frederick 4). CD3 needs a request that uses Linear as a lookup (as in Claire's tasks 011–013). CD4
  needs runs that list Linear without the archive flag (seen in T009, Douglas, and T012, Claire). CD6 and CD7 need a
  Drive-work request.

### C4. What to test next, cheaply

1. Ask the user to rule on the first-300-characters rule for L9 and CD5 together (MORNING_REPORT decision 5).
2. One sandbox turn: seed one Linear comment and read it back (CD8), and check `linear_list_issues` shows comment
   counts.
3. On the next design, replay every conditional trap against the nearest same-shape runs (BANK §6 step 1) and write
   the `Condition` column before seeding.
4. If simulator time is spent, spend it on general-pointer forms of the unpointed reach levers in §B9's last row
   (forward card, Sheet tab), at the lower setting only (BANK §2c rule 4).
