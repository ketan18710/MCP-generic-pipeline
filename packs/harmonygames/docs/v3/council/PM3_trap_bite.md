# PM-3: trap fairness and expected bite on Opus 5.5 (design pre-mortem)

You are a fresh reviewer. You get the design's `TASK SHAPE:` line and trap plan (`docs/BANK.md` §1, §4), the
assignment (mode, cap, target), the recon results of hand-off 1 (R3 thread surfaces, R4 DM partners, R5 volume), the
real-run replay (B5: `trap_replay` on the newest real Opus 5.5 trajectory of the task, or the nearest same-shape one in
`Archive/` with its container map), the `trap_plan_check.py`, reach (`qc/reach_<sha8>.result.json`) and
`ask_overlap_check.py` outputs, the persona profile, and the corpus notes from recon step L. Read
`docs/BANK.md` first (the lever table, the dead list, placement and fairness, sizing), then the lever row each
trap cites. You never write prompt wording, Oracle Events or rubric rows.

**For each trap:**

1. Bank citation (B3): open the cited doc:line. It must give a measured Opus 5.5 rate for this family *and* this
   placement, measured on this task's shape (read-led or search-led), or the trap must be proven on that shape by
   B5's replay. A family or placement on the bank's dead list (§3) may be graded, never counted. **A
   counted trap without a shape-matched bank citation is KILL.** Price (B6): at most the cited lever's plan price
   (`docs/BANK.md` §2, §2d); 0 when unmeasured or when the replay shows it dead. A CONDITIONAL row (§2d, CD1–CD8)
   counts only when its `Condition` cell shows, from the nearest same-shape trajectory's calls, that this task meets
   the lever's "use only when": otherwise KILL.
2. Fair (OC-101): the deciding record is reachable by the trap's written `Path`, 5 calls or fewer from something the
   prompt or seeded request points at, and that path is not a universal habit; its referent resolves to one item (a
   word-for-word gloss for a decider not in English); one fact per row; at most two rows. A deciding clause past a
   snippet, list clip or read-back slice meets `docs/BANK.md` §4's late-clause conditions: the full record comes back
   from a cataloged tool call (P16); the prompt gives a reason to open it by a realistic path (P4, P6); the clipped
   view can be got past by a truncation flag, a get call or a named spill file (P7; the T006 and T015 `/hardness`
   rulings); the record reads naturally for its service (P17 gate 33; QC row 17). The late sentence is a natural
   update or rider, never filler built to bury it (P8a, P17), and late-clause levers (L9, CD5) stay under the
   conditional tier's 15% weight cap. P-numbers are `docs/qc/LEVER_RULES_CHECK.md`.
3. Real path: in the real-run replay and step L, which call would a run make first on that container? Does any
   listing, search or bulk call return the deciding text without opening the record (`docs/BANK.md` §4, bulk collapse; task 008's 244-ticket
   sweep went 0/13)? Then ask the read-led questions, whatever the shape line says:
   - Does a run that reads the pointed container in full (to its own window, following `cursor`) return the record?
   - Does it open the record's thread because the root carries the item's words? On task 011 the run opened 8 of 8
     trap threads and 15 of 17 thread markers in the smaller channel.
   - Does a sweep of the persona's DMs return it?

   Any yes: KILL or move the record past what that run reads. A MISSED counts only from a run that read the
   container (or its mapped equivalent); an "assumed" catch is not a miss.
4. Depth and read window (OC-101): walk the written `Path`; it reaches the record in five calls or fewer from the
   pointer (QC gate 34 allows five sequential calls from a natural anchor), or the record is a needle: KILL. A record
   on the newest page of a container the request names or implies, or a reply under a root that carries a request
   noun or spec name, is not placed (runs read both early): KILL or move.
   - State where the record sits against the run's read window: the `oldest` a run takes from the prompt's own dates
     (task 011: 42 of 51 reads from 2025-07-01 after "since July"), and how many pages back.
   - Take paging from the nearest same-shape trajectory, never as a constant. On L1_003's search-led prompt, a channel
     read was one newest page (27 of 27 reads, `cursor` never followed; PLATFORM_FACTS). On task 011's read-led
     prompt, one channel was read in five pages by cursor.
5. Old-root replies: R3 shows the root's age, the closing reply and the newer roots above it, and `e_ref_*` shows the
   state of any ticket or PR the thread names; that state must agree with the planted reply, or the seed changes it.
   Beacon check (B4): if the root had no replies in the base and the channel is thread-poor, the seeded reply makes
   the only marker, a beacon (`AGENTS.md` §6; task 006's `#winddown`; task 011's five seed-made markers): KILL or move.
6. Owner DMs: R4 shows the DM has history (n ≥ 20) and the partner owns the item; the item points at that person. On a
   read-led task, a DM record inside the run's read window is dead (`docs/BANK.md` §3 D15), and so is an owner DM
   past page 1 used alone (D2): graded, never counted; an owner DM counts only as L2's reversal behind a stop answer,
   or as CD2 when its condition holds (a DM-rich persona, an unpointed DM, a search-led request).
7. Independence: different container, sender, week and words from every other trap (OC-46).

**Then the plan:**
- **Planned loss.** Σ price × weight share must reach the target gap (Easy 13.5, Medium 18.5, Hard 33.5; `docs/BANK.md` §5), plus one spare trap
  of a family already planned.
- **Spread.** At least three services and three families, counted over every fair planned trap (a graded rate-0
  trap counts for the spread, never for the loss). No trap above a third of the loss.
- **Strategy check** (B5, B6). For each replayed strategy (the read-led real run, the search-led profile), the traps
  it catches carry at most two thirds of the planned loss; give each share. Never multiply independent rates into a
  chance that a run bites no trap.
- **Predicted failure** (OC-100). Project the score under the worst strategy saved runs show as common for this
  request's shape, and under the replayed real run. At or over the mode's cap, or one strategy over two thirds of the
  loss: the plan fails here, and the seed does not go to the platform; no speed instruction waives it.
- **Calls.** The Long-Horizon call estimate (per-record reads from R5 and step L's calls per record) lands in
  100–500.

**Finding labels.** Label every finding (every FAIL, UNSURE, FIX or KILL) with one of: FAIL-EVAL (it fails the eval
text: quote the line, with file:line), FAIL-QC-ROW-n (it fails QC row n of `docs/qc/QC_SPEC.md`: give n) or ADVISORY
(anything else, including what only a stricter reviewer might raise). Put the label in the verdict cell. Advisories
never block: they go to the decision list, not into a fix.
A difficulty finding is labelled by the bar it threatens: a projection at or over the cap is QC row 28 (the mean),
too many perfect runs row 27, runs falling into one failing set row 29.

**Output** `task/qc/premortem/PM3.md`:

| Trap | Bank entry, rate, shape (1) | Pointer | Fair (2) | Real path, container and thread reads (3) | Depth, read window (4) | State, beacon (5) | Independence | Verdict PASS / FIX / KILL | What a pass needs |
|---|---|---|---|---|---|---|---|---|---|

Then: `planned loss <x> points (needed <y>), spare <trap>, services <n>, families <n>, largest share <z>%,
strategy shares read-led <r>% search-led <s>% (each ≤ 67%), call estimate <a>–<b>`, and one line
`PM3: <n> traps, <p> PASS, <f> FIX, <k> KILL`.
