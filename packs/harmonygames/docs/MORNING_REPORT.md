# Morning report: overnight run of 7 November 2026

## The short version

- The bank (`docs/BANK.md`) now holds 10 priced levers, 11 levers the simulator caught, 10 untested candidates and 50
  dead entries. Every lever has an evidence tier and a repeatability verdict.
- Easy and Medium are supported. Hard is not: the bank is about 22 points short of Hard's 50% target at worse-batch
  prices.
- The simulator works, but it is too careful to give prices. It did confirm the one lever that keeps biting: calendar
  cancellation notes.
- 24 of the 40 simulator runs were used. Nothing was pushed.

## What got done

**Pipeline cleanup.** Retired V1 and V2 docs and tools were deleted (`3b0b378f`). `AGENTS.md` became one rule set
(`23556a79`). `docs/BANK.md` became the one difficulty bank (`f44ae01f`). QC spec V17 was adopted, design targets moved
to about the cap minus 20 with no floor, and `baseline_gate` caps were fixed to V17; they were 80/75/70 and failed valid
tasks (`09359b1a`). The seed readiness gate was built and back-tested on six archived tasks (`2dffac57`).

**The bank's evidence.**
- Mining: 209 saved Opus 5.5 runs over 15 tasks. It named 10 firm habit clusters.
- Free replay: every reach candidate was replayed against the saved runs' own calls. It priced two new levers (L9
  spilled read-back tail 0.28; L10 second ask in an old thread 0.17) and killed seven candidates, all for free.
- Supply census: only 16 of the top 40 people are usable personas. Simon Walker (tasks 014 and 015) is the thinnest.
  Leonard Hayes, Robert and Arthur Blake are the best for Hard.
- Research: round 1 by GPT and Gemini; round 2 by GPT, Gemini, Grok, Opus, Muse and Argon (six families). Round 2 gave
  74 candidates, which merged into about 40 mechanisms; 8 survived the cull.

**The simulator.**
- Built: 69 platform tools over a private copy of the universe per run. Its graders reproduce the platform's six scores
  on task 015 and all 978 verifier cells on task 014.
- Fidelity: replays of 3,416 real calls (task 015) and 839 (task 014). The biggest fix: the tool list did not show
  Slack's format values, so simulator runs never used the short format (0 of 171 reads; the platform used it 136 of
  147). After the fix they used it 95–96% of the time.
- Calibration on task 015 (platform mean 65.2%, range 54.5–79.7%):

| Setting | Scores (%) |
|---|---|
| Opus 5.5 max | 100, 98.6, 100, 99.7 |
| Opus 5.5 max with a pacing line | 81.7, 98.7 |
| Sonnet 5.5 high | 74.8, 79.2 |
| Opus 5.5 at the lower chat setting | 100, 87.0, 99.2, 68.2 (mean 88.6) |

  No setting matched the platform's average. Ruling: the simulator is a one-sided screen. A miss would be trustworthy;
  a catch proves nothing; it never sets a price.
- Probe waves: A and B ran at the extra-high setting. C and D ran at the lower setting, which reproduced the platform's
  misses (run 69a453 scored 67.5% with every calendar item missed).

| Wave | Levers | Runs | Misses |
|---|---|---|---|
| A | Linear ticket tail, keep the cc, tell Leonard first, a line per request at 85 items | 3 | 0 of 12 |
| B | forwarded Slack card, Linear project and label, later Sheet tab | 3 | 0 of 9 |
| C | label replaced on update, early rule used late, hedged first contact | 3 | 0 of 9 |
| D | answer at the cc'd address, middle mail of a thread, general rule filed under one player | 3 | 0 of 9 |

  Meanwhile the calendar notes were left unopened in 3 of 10 lower-setting runs, 1 of 6 extra-high runs and both Sonnet
  runs. Never at max effort.

## What is in the bank now, and how it will be used

| Tier | Count | Levers |
|---|---|---|
| PROVEN (platform, 2+ tasks) | 4 | L1, L2, L4, L5 |
| Platform, one task only | 3 | L3, L6, L7 |
| PRICED-BY-REPLAY | 2 | L9, L10 |
| SIM-CAUGHT | 11 | L8 and 10 probe levers (§2a) |
| CANDIDATE | 10 | §2b |

The brief named four tiers. L3, L6 and L7 were measured on the platform in only one task, so they got their own tier
rather than being called PROVEN.

The five best usable levers, at their plan prices:
1. L1, an old standing rule with no shared word: 0.50 (up to 15% of the weight).
2. L2, a stop answer, then the reversal elsewhere: 0.45 (up to 15%).
3. L3, calendar cancellation notes: 0.40 for the whole family (up to 10%).
4. L4, an unnamed Drive doc: 0.40, or 0 if the work touches Drive (up to 8%, two docs).
5. L5, a thread reply under an old root: 0.30 (up to 8%).

On the next task: pick a persona from the census, then build the trap plan from L1 to L7 only. Put L3 in wherever the
persona's mailbox has natural notes. Use general pointers, never a line that names the decider. Run the free replay
screen on day 1. Simulator and candidate levers are priced 0: they can be graded, never counted.

## What did not work, and why

- **The simulator as a price tool.** Even at the lower setting it averaged 88.6% against the platform's 65.2%. Only
  some runs read like the platform.
- **Explicit pointers.** Waves A and B named each lever in the rules doc or a DM. Opus reads rules docs fully and
  follows them, write-time rules included. So the probes defused their own levers. Wave C used general pointers and
  was still caught.
- **Some wave C tests were weak.** The middle-mail test could pass without opening that mail (3 of 3 runs). The cc'd
  address was reached by keeping the Cc, not by reading the PS. The early-rule and general-rule tests each passed once
  with no record of the rule being read.
- **Compaction.** The platform compacted in 14 of 39 task 015 runs. Cursor has no compaction, so those levers could not
  be tested.
- **Blocked levers.** PR comments (Simon has no GitHub identity; the simulator has no GitHub tools). Bot cards (no
  supply for Simon). The Sheet-tab lever needs one sandbox turn first.
- **The seed readiness neighbour scan** is weak outside task 015: it caught 2 of 19 known problems before tuning and 6
  of 19 after.
- **Audit noise.** 9 of the 12 probe runs were marked VOID, all for harmless reasons such as chained calls. No lever was
  missed, so none of this changed a result.

## Decisions waiting for you

1. **Prompt voice under QC V17.** Row 5 now fails spelling and punctuation errors. Our lowercase "im / dont / cant"
   voice may count. Keep it as a recorded risk, or switch to apostrophes? (`docs/qc/SPEC_CHANGE_2026-11-07.md`)
   *Decided 2026-11-07: lowercase stays, contractions take apostrophes; `prompt_check.py` ERRORs on them.*
2. **The seed readiness gate.** Recommendation: lean on the blind skeleton-rubric draft and the reader-B readings, and
   keep the neighbour scan as a helper only.
   *Decided 2026-11-07 (coordinator, user-delegated): the skeleton decides `--check`; neighbour rows are WARN leads.*
3. **Track B for compaction levers.** Local Claude Code over the same tools: about $18–25 per run, plus 2–3 hours to
   build. It is the only way to test the compaction levers, the likeliest new source of loss for Hard.
4. **Persona for the next task.** Leonard Hayes carries every cluster and every rare form. Robert and Arthur Blake are
   next. Avoid Simon Walker (3 of 7 clusters).
5. **New: L9 and the first-300-characters rule.** L9 needs the deciding clause at the end of a record. The bank's
   fairness rule wants it in the first 300 characters. As written, L9 cannot be counted unless you relax that rule for it.
   **Ruled 2026-11-07:** the rule is replaced by four platform-backed conditions (`docs/BANK.md` §4); L9 and CD5 count.

## Next three steps

1. Choose the persona and the mode. With today's bank, aim for Easy or Medium. Hard only after Track B finds new loss.
2. On the new design, run mining and the replay screen on every planned decider first. It is free and settles reach.
3. If you approve Track B, build it and test two or three compaction levers on task 015 at a platform-like setting.
