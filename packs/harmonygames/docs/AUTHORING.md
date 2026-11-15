# Authoring: modes, the prompt's fact brief, the readings file, Oracle Events and criteria style

The detail behind `AGENTS.md` §2 (modes), §7 (prompt) and §9 (Oracle Events and rubric) that a tool or a brief sends an
agent to. `AGENTS.md` wins where the two differ.

## 1. Modes, and who drafts what

The platform treats the prompt and the criteria as human-written: drafting or polishing them with an LLM is
prohibited unless a permission covers it, an AI-text detector screens the prompt, and the Oracle Events and time
estimate fields block pasting. The sandbox and every eval may query the universe; they never write the prompt, the
Oracle Events or the criteria. Seed SQL, research, verification and arithmetic are not on that list.

**Mode A is the default.** The author writes the prompt, the Oracle Events, the criteria and the time estimate. The
agent researches, supplies verified facts, runs the checks and reports defects without supplying replacement wording.

**Mode B applies per artifact, only where a record in `docs/permissions/` covers it.** Each task's
`task/0_PERMISSION.md` (from `docs/templates/0_PERMISSION.md`) points at the records. A record carries: who granted it
(or "the author, by own statement"), the date (after 2026-09-26), where (with a screenshot under `evidence/`, or
"none"), the exact wording, the scope (which artifacts; this task or all tasks) and any conditions, followed as
written. A missing, blank or pre-2026-09-26 file means Mode A. Records scoped to one review do not carry over.

On file, for every task:

| Artifact | Mode | Record | In Mode B |
|---|---|---|---|
| Prompt | B | `2026-10-30_prompt_author_statement.md` (and `2026-09-28_raju_kumar_prompt_points.md`) | The agent writes `6_prompt_points.md` and the final `6_prompt.txt` in the author's voice; the author reviews and owns it |
| Oracle Events | B | `2026-10-02_oracle_events_author_statement.md` | The agent drafts `8_oracle_events_draft.txt` from the evidence ledger; the author types the final set into the field, correcting as they go, and saves the typed text as `8_oracle_events.txt` |
| Rubric criteria | B | `2026-09-28_rubrics_author_statement.md` | The agent drafts the set and lints it; the author reviews, edits and owns each criterion |
| Time estimate | B | `2026-10-06_time_estimate_author_statement.md` | The agent writes it from saved volumes (counts of messages, tickets, comments, docs), the arithmetic adding up; the author types it in |
| Recon, design, traps, decisions | delegated | `2026-11-01_pipeline_autonomy.md` | The agent decides and logs; platform actions stay with the user |

Whatever the mode, never paste a prompt, Oracle Event or criterion an eval or sandbox chat wrote.

**Artifact slots** in `task/`:

| File | Written by |
|---|---|
| `6_prompt_brief.md` (§3.1), `6_prompt_points.md`, `6_prompt.txt` | Agent (Mode B) |
| `6_ugt_reader_b.md`, `6_ugt_readings.md` (§3.3); earlier rounds kept as `*_round<N>.md` | Two fresh subagents, never the drafting agent |
| `8_evidence_ledger.md` (§4.1), `8_oracle_events_draft.txt` (Mode B only), `8_oracle_events.txt` (as typed) | Agent; the author types the field |
| `9_rubric_plan.md` (from `docs/templates/RUBRIC_PLAN_V3.md`), `9_rubrics.json` | Agent (Mode B); the author owns it |
| `11_time_estimate.md` | Agent (Mode B); the author types it in |

An agent-produced draft is never overwritten by the author's version; the pairs are the record of who wrote what.

## 2. Persona view and the entity ledger

Every graded record is readable from the persona's view, never just from the Explorer. Slack evidence sits in channels
the persona is a member of (the member-only read predicate, QL Q7 `MEMBER_ONLY = true`), unless the design logs the
other choice with the trajectory that shows a non-member read. Confluence and Snowflake are checked from the persona's
view specifically, re-verified after any data refresh, and never the only proof of a graded fact.

`task/findings/entity_ledger.md`, read by `prompt_check.py --facts` and `rubric_lint.py --facts`, holds every value the
prompt and the criteria use. People are written by full name, because the tool learns names from full names here.

| Entity as written in prompt/criterion | Exact string | Proof (saved result / row) | Readable by the persona? | Checked on |
|---|---|---|---|---|

## 3. The prompt

### 3.1 The fact brief (`6_prompt_brief.md`)

Facts in note form, never sentences meant for the prompt, each with the ledger row or query result that proves it:

1. **What is visibly wrong**, as a colleague would notice it: the symptom, not the cause.
2. **What has to be worked out**: the questions whose answers are the investigation.
3. **What has to be done about it**, across at least two services.
4. **The constraint**: deadline, recipient, or who to tell, in absolute dates. Anything already done sits before the
   universe date; a deadline may sit after it.

Plus the lists the prompt is written from:
- **Pins**: the final state every careful run must reach, each write with its destination and recipient. Pins are half
  of Unique Ground Truth; the other half is that every careful run puts the same facts and figures in them. If a pin
  cannot be stated without an ID, find a human-readable way to reach it or change the design.
- **Ranking rules and rulings** (§3.2).
- **Pointed-at records**: every thread, email or document the prompt points at, with the quote behind each claim the
  prompt makes about it. If a later message changes that record's numbers, a seeded record says which wins.
- **Voice facts**: the persona's role, what they saw and did not see, and why they are asking rather than answering.
- **Must not appear**: the root cause, the correction the agent has to find (its location, date or value), internal
  IDs, exact titles that collapse discovery to one fetch, tool or server names.

### 3.2 Ranking rules and rulings

Every ranking rule and ruling is a **seeded record** the persona can read, written by the person who owns the
decision; the prompt points at it in plain words and never restates it.

- **A ranking rule** settles a conflict no record settles by itself. It ranks kinds of record: by time (later beats
  earlier on the same claim), by role (the person who did the work beats the person who asked for it), or by type (a
  log or a message from the time beats a recollection, deck, status or summary). It names no date, item, channel,
  document title or value. Two tests: delete it, and where a careful run looks must not change, only how it settles a
  conflict it has found; and it covers every graded member of its kind, not one.
- **A ruling** settles one other place two readings split (`docs/qc/UGT_GUIDE.md` patterns 1–10): what counts as the
  event ("a talk means an email or a reply; a deck does not count"); which home; one action per state of an item ("if
  it has an owner, comment; if not, close it"); what to do when a fact is missing ("say it is missing").

### 3.3 The readings file (`6_ugt_readings.md`)

QC fails Unique Ground Truth when two careful readers could reach different decisions, writes, destinations or
contents (`docs/qc/UGT_GUIDE.md`). The test is written down by two fresh subagents, because the evidence is too large
to check by hand. `python3 tools/qc_council.py readings task` writes the briefs (`READER_B.md`, `JUDGE.md`, `CHIEF.md`
under `task/qc/briefs/readings/`) and moves an earlier round to `*_round<N>.md`; the briefs name every input and every
file the subagent must not open.

1. **Reader B** did not draft the prompt. It gets the guide, the prompt, the persona, the seed, the ledger and the saved
   results, nothing from the design, and writes Reading A (what the prompt most plainly asks) and the strongest
   Reading B it can support, row by row: Decision, Writes, Destination, Contents. It checks the guide's five split
   spots (which item, which number, which set, which home, which action) and its traps (a deck, draft or Done ticket
   standing in for an event; a later memory against an earlier log; the prompt against the record it points at; a
   needed fact the persona cannot see; labels that overlap).
2. **The judge**, a second fresh subagent, rules on each row where A and B differ: KILLED, NOT A SPLIT or OPEN. A killer
   is a sentence quoted word for word from the prompt, or a record ID from a saved result, that rules B out. Never a
   killer: A is more likely; A's record is more specific, more senior or a closer word match; no later record
   contradicts A; the contrary record is outside the persona's view while the visible records leave both open; a
   criterion or Oracle Event picks A. A later record kills B only when it speaks to that exact claim and is not a
   recollection, deck, status or summary.
3. **The file** holds the table, the ruling per row, and the lines `prompt-sha256: <digest of 6_prompt.txt>` and
   `seed-sha256: <digest of 5_seed.sql>`. An edit to either file makes it stale; a file without the seed line reads
   STALE-UNKNOWN.

`python3 tools/qc_council.py readings task --check` prints READINGS GATE: PASS only for a current file with no OPEN
row. An OPEN row is fixed in the seed first (a seeded record that settles it, §3.2), the prompt second, and never in
the criteria or the Oracle Events, which are written after the prompt and cannot make it unique. Where both readings
are acceptable on purpose, the seeded record states the boundary, and the events and criteria accept every answer
inside it. A readings PASS is necessary, not sufficient, and a `/prompt` UGT score of 5 is a second opinion, never the
evidence: on our record it scored 5 on three prompts QC then failed on Unique Ground Truth.

## 4. Oracle Events

### 4.1 The evidence ledger (`8_evidence_ledger.md`)

Grouped by source, not by step, one row per fact the task depends on:

| Service | Locator | Filter or range | Expected values | Proof | Readable by the persona? |
|---|---|---|---|---|---|

### 4.2 The rules the events meet

Five fields per event (action, information, tool or service, parameters, expected data), in the shape the approved
sets use:

    OE <n> <what the step is for, and where: service and human-readable location> (<parameters>)
     Expected: <the actual values, and any trap>

- The full critical path, the discovery steps, the dependencies, every required write, and the recovery path if a
  tool is killed.
- Human-readable locations (`#prototype`, "the daily ad-spend table"), never raw channel IDs or function names.
- Every value in an Expected line was found by an earlier step; no step starts from something the agent could not
  know yet.
- No redundant events: one per distinct part of the path. No non-actions ("does not give up"), nothing about the
  final reply.
- Exact values, never "on the order of".
- No event requires a fact from a reading the judge killed, and none narrows a boundary the prompt left open. An
  Expected line stating an absence ("never shipped") cites the sweep for the opposite claim.

## 5. House style for criteria (`rubric_lint.py --house-style`)

An optional check of the title, justification and evidence of every criterion, after the exact `The Agent ` prefix,
which the platform requires and which always wins:

- Lowercase otherwise, people's names included; no commas between clauses and no full stop at the end; lists join with
  "and"; no markdown, numbered steps or "please ensure".
- Values keep every character, because the verifier grades against them: `1.0.56`, `11.75`, `$4,510.33`,
  `2026-01-19 06:41`, email addresses, file names, identifiers such as `ENG-2438`.
- Criteria are never vague (each names the exact answer) and carry no deliberate typos.

It is a house choice, not a platform rule: no AI-text detector screens criteria.
