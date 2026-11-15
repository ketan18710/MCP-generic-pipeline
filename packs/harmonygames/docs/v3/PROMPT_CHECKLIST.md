# Prompt checklist (V3): pass `/prompt` on the first run

**Why it exists.** `/prompt` is the costliest loop after difficulty: task 007 spent 30.1 wall hours on prompt
versions v1–v12, nine readings rounds and seven `/prompt` rounds, and L1_006's prompt and injection loop took
18.4 hours (the 2026-10-21 task and review timelines G and H, kept on branch `v4-fast-sim`). The items come from every
`/prompt` report, team-bot report and QC ruling on file: 18 mistake types with counts and citations in
the 2026-10-21 prompt-lessons census (`F`, types `T1`–`T18`, on branch `v4-fast-sim`). V3's prompt rules are
`docs/instructions/v3/01_overall_task_flow_2026-10-19.txt` lines 200–236 (cited `v3:<line>`). It is the prompt
counterpart of `docs/v3/RUBRIC_CHECKLIST.md`, and it adds no stage: it is stage 3's prompt work (`AGENTS.md` §3, §7).

**Order.** Prompt and seed final, then section 1, then section 2, then the readings test, then `/prompt`
(section 3). The portal review is the QC check; there is no separate team bot run (OC-81).

## 1. `prompt_check` catches these (0 ERROR; clear or justify every WARN; read every NOTE)

`python3 tools/prompt_check.py task/6_prompt.txt --sentences --facts task/findings/entity_ledger.md --universe-date <2025-10-01|2026-02-14>`

| # | Check (rule label) | What it stops | Source |
|---|---|---|---|
| P1 | MCP tool name, catalog tool name, parameter language, internal ID, placeholder token (ERROR or WARN) | "Name a tool, a parameter, or an MCP server"; IDs a person would not know | v3 Never list; RULES |
| P2 | relative date, weekday with no date, ordinal with no month; a past date on or after the universe date (NOTE) | "by sunday", "the 15th"; a "today" that is not the universe date | v3:224–226; F T15 (task 007 v11 "by sunday") |
| P3 | heading, bullet, numbered list, markdown, enumerated steps (ERROR or WARN) | "Format it like a document" | v3 Never list |
| P4 | formal register, brief framing, alternate deliverable, em or en dash, curly quote (WARN) | brief-style text and AI-text tells; two runs ending in different states | v3:209–213; TQG §1, §4 |
| P5 | ruling typed into the prompt; ranking clause ("go by the latest", "X counts too"); distrust clause ("don't trust what people said") (WARN) | a ruling or ranking that belongs in a seeded record, and the fork it opens | OC-59; `docs/BANK.md` §3 D29; F T4, T8 (task 007 runs 1 and 3; L1_005 fix9 UGT FAIL; QC failed L1_002's ruling prompt on UGT) |
| P6 | outcome label set ("say if it's done, X or Y") (WARN) | the prompt setting the answer's categories like a spec | v3 Never list "write it like a spec"; F T7 (task 007 runs 1 and 3) |
| P7 | four or more commas in a sentence; five or more conditionals in the prompt (NOTE) | a spec sheet written as prose: item lists and stacked rules | F T7 (task 007 v5 and v9, L1_004-parallel r11 all failed Contrived; no passing prompt reaches five conditionals) |
| P8 | hints at the trap ("careful", "just renamed", "might be stale") (WARN) | "hint at the trap" | v3 Never list; F T17 (task 007 v5) |
| P9 | answer-key clause ("there should be 28"); announced failure or wait ("keeps timing out, retry") (WARN) | "add an answer-key clause"; "announce an injected failure or wait" | v3 Never list (no case on file yet) |
| P10 | not in the facts file: every figure, date, ID, email, channel, file and person's name (ERROR) | a value typed from memory; a ticket that does not exist | `AGENTS.md` §11 (every value from a saved result); F T9 (task 004 run 4, ENG-2438 absent) |
| P11 | over 250 words (WARN) | "unnaturally complete" | V2-05 4.1. A weak signal: task 007 v9 (240 words) failed Contrived; L1_004-parallel r4 (283) passed |
| P12 | weekday or date that is not real (ERROR) | a mangled date | RULES |
| P13 | catch-all ask ("answer their queries") (NOTE) | a sub-question no record settles | F T5 (L1_006 fix2 UGT FAIL) |
| P14 | contraction without an apostrophe (`im`, `dont`, `cant`, `didnt`, `thats`, ...; never `its`, `well`, `were`, `id`) (ERROR, with the fix) | a mechanics error QC row 5 now fails | QC V17 row 5 ("spelling, grammar or punctuation errors"; Pass: "clean, correctly spelled language"); user ruling 2026-11-07 |

Measured on the 14 distinct prompts that passed `/prompt` and the 8 that failed
(the 2026-10-21 prompt-rules measurement): P5's new clauses, P6 and P8 give no WARN on a passing prompt
except three ranking or distrust clauses that broke OC-59 anyway (task 006, L1_003's final, L1_005's author
prompt, which failed fix9 on that clause). Every prompt that failed on its text gets at least one hit; the three
that failed on the seed or on competency get none, as they should.

## 2. Check by hand (text rules cannot answer these)

| # | Check | Source |
|---|---|---|
| H1 | **Scope.** Every phrase that picks a set ("the upgrades", "which ones", "broken") has exactly one scope in the records the prompt leads to | F T2 (5: task 007 run 6 and team bot; L1_006 fix1; QC on L1_002); `docs/qc/UGT_GUIDE.md` |
| H2 | **Labels.** No item fits two seeded labels or rules | F T3 (task 007 runs 3 and 5, "dmg/s") |
| H3 | **Sources.** No clause sets one source against another (code against what people said) unless a seeded record ranks them | F T4 (task 007 run 3; L1_005 fix9) |
| H4 | **Settled questions.** Every question in the seeded message the prompt points at has a record that settles it | F T5 (L1_006 fix2) |
| H5 | **Seed, do not type.** Rulings, item lists and asks live in a seeded message; the prompt points at it and does not restate it | v3:203–208; OC-59; F T8, T14 (L1_004-parallel r11) |
| H6 | **True premises.** Every premise the prompt states ("none of us went back to it", a ticket it cites) is true in the records | F T9 (L1_004-parallel r11 Truthfulness 1; task 004 run 4) |
| H7 | **Coherence.** Every record the prompt leads to agrees with every other: dates in order, a PR body matches its commits, a label matches its own comments, nothing cites a doc written later. Check each seeded claim against the records it names before `/injection` | F T1: 17 findings, the most common extra `/prompt` round (task 007 run 4; task 008 runs 1–2; L1_003 ours runs 1, 5, 7; L1_004 ours run 2) |
| H8 | **Competency and function.** The work exercises the assigned competency and business function. `/prompt` fails competency as a hard gate even though QC row 12 cannot fail it: design for `/prompt` | F T10 (7: task 004 run 1 and v8 variant A; L1_004 team bot) |
| H9 | **Access.** The persona can reach every deciding record; none sits in a private channel the persona is not in; Confluence and Snowflake only after the OC-68d check | F T11 (task 001 run 1; task 004 run 5) |
| H10 | **Not pre-solved.** No sentence states the root cause the agent is meant to find | v3 Never list |
| H11 | **Load-bearing.** Delete each sentence in turn; if nothing else changes, cut it. No bolt-on ask | v3 Always list |
| H12 | **Voice & Framing Rotation (OC-97, OC-98).** Under `docs/permissions/2026-10-30_prompt_author_statement.md` (OC-98), the agent authors `6_prompt.txt` directly in the user's authentic casual chat voice: short (2–3 sentences, ~35–55 words), first-person, casual lowercase human chat typing with natural conversational flow, contractions spelled with their apostrophes (`i'm`, `don't`, `can't`, `didn't`, `that's`; QC V17 row 5 fails spelling and punctuation errors; user ruling 2026-11-07, which supersedes the record's `im`/`dont` example; `prompt_check` P14), zero markdown/bullets, zero LLM connectives, no staged typos (this overrides V2-05:81 "leave a typo in"), and no jargon the persona never uses. Rotate the natural hook and request framing across tasks (OC-97: never repeat the same `"yesterday <X> asked me in #<channel>..."` opening on back-to-back tasks) | v3:209–213; F T13 (task 007 run 3); OC-97, OC-98 |
| H13 | **Destination.** Where the output goes is named when the person would know it ("email Leonard", not "tell Leonard") | v3 Always list; F T18 (L1_004-parallel author prompt) |
| H14 | **Depth and tier.** Two or three services each carry real weight; naming nothing collapses the search to one fetch; the shallow-path call estimate fits the tier | v3 Always list; F T12 (task 004 runs 2 and 6) |

## 3. Gates, in order

1. Section 1 at 0 ERROR, then section 2 by hand.
2. **The readings test** (OC-70): `python3 tools/qc_council.py readings task`, its CHIEF.md with two fresh
   subagents, then `python3 tools/qc_council.py readings task --check` prints READINGS GATE: PASS.
3. **A readings PASS is necessary, not sufficient.** Task 007 passed it on v9, v10 and v11, and `/prompt` then
   failed Unique Ground Truth on runs 3, 5 and 6 (`task/0_STATUS.md` lines 89–91, 98, 118). Before sending,
   re-read H1–H4 against the judge's table.
4. `/prompt` after its pre-flight list (`docs/v3/RECON_V3.md` §5, P1–P6; OC-79), the field read back, then the same-chat follow-up
   (`docs/templates/followups/deep_check_prompt.txt`) every round. A `/prompt` UGT 5 is not evidence on its own:
   QC failed UGT on three prompts that `/prompt` had scored 5 (`docs/AUTHORING.md` §3.3).
5. A `/prompt` FAIL is fatal (v3:307): one fix batch in our words, a confirm in the same chat; a third round
   stops for a decision with the user (`AGENTS.md` §3).
