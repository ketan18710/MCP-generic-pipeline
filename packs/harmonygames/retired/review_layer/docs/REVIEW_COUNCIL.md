# The QC council: isolated agents, one per QC row

A review's QC scoring runs as three tiers of subagents under the main agent (the chief), so that
every one of the 30 QC V2 rows gets a fair, independent look on evidence, and no row's verdict
leans on another's. `python3 tools/qc_council.py build <review folder>` writes every brief into
`<folder>/council/briefs/`; the chief spawns each agent with its brief, fresh, and nothing else.

```
chief (main agent)                      CHIEF.md: runs the tiers, cross-section checks, red team, writes 11_qc_review.txt
├── specialists (evidence, no scores)   GT, SYNTH, AF, FAILS, COVERAGE, FACTS, EVALS; then REDTEAM; FEEDBACK at R7
├── 5 section masters                   prompt, trajectory, universe, oracle-events, rubrics
│     └── 30 row agents                 one per QC V2 row, each writes council/rows/QC<nn>.verdict.json
```

## Why it is fair

- **Isolation.** A row agent sees its own row's verbatim spec text and options, its inputs, the
  specialist evidence and `docs/qc/QC_LESSONS.md`. It never sees another row's verdict, a master
  report, our draft scores, the edits or the feedback.
- **Artifacts before evals, evidence before claims.** The author's forms and justifications, and the
  eval reports, are read last and treated as claims to verify.
- **Both directions.** A score below 5 needs the record that shows the defect plus the author's
  strongest dispute argument and why it fails; a 5 needs what was checked and the strongest
  candidate defect that was cleared.
- **Exact labels and scores.** `collect` rejects any label that is not one of the row's options or
  any score that label does not award.
- **One send-back per route.** Subagents cannot spawn subagents, so a master lists its send-backs
  and the chief gives each row to a fresh agent once, with the master's question. The chief then
  checks the second verdict against everything the master upheld (the rehearsal's second row-20
  verdict silently dropped a criterion the master had upheld as a minor issue).
- **A red team** plays the strict QC auditor on the consolidated result, with the real rulings in
  `QC_LESSONS.md`. Each issue that survives the author's side of a dispute goes to one more fresh
  agent for that row, with the red team's evidence, even if the row was already sent back; that
  verdict stands.

## Unique Ground Truth and synthetic data (added 2026-10-04)

Our council scored Unique Ground Truth 5 on a task QC failed for one report fitting two tickets
(L1_002), and Cross-service Coherence a Minor 3 where QC failed synthetic Snowflake data against
Slack (the task 005 rehearsal). The audit is `docs/audit/2026-10-04_ugt_council/CHIEF.md`. What
changed:

- **Row 1 builds QC's own table** (`docs/qc/UGT_GUIDE.md`): Reading A and the strongest Reading B
  for decision, writes, destination and contents, and a killer (a quoted prompt sentence or a record
  ID) for every row that differs. The verdict carries the table in a `readings` field, and
  `collect` rejects a 5 with a differing row and no killer. "Later", "more specific", "no record
  contradicts it" and "the rubric picks it" are never killers. Row 1 has no severity scale.
- **SYNTH** compares every Snowflake or Confluence fact the task touches with the narrative records,
  by concept (game, country, network, month), and profiles each synthetic table on its own. A
  narrative claim against a missing or zero row is a contradiction. Row 17 counts inconsistencies
  one by one and fails on presence.
- **GT** also sweeps by concept, searches every graded absence for its opposite, lists every ticket a
  report could attach to, and writes the readings table that the Oracle Event and rubric rows read.
- **Rows 18 to 20** report any event or criterion that needs a fact only a killed reading produces;
  the chief sends it to row 1, fixed in the prompt or the seed.
- **The red team and the masters** cannot clear a row 1 or 17 issue with "the author's reading is
  stronger"; a row 1 send-back asks for the killer, never for a fact that makes A likelier.

## Watch items

Every specialist report ends with `## Watch`, and a FAILS cell's `note` may start with a watch line:

    WATCH C32 | <record id> | OPEN | does any Slack post say NZ went live

The chief settles each with a query and marks it `SETTLED <saved result path>` or `DEFECT row <n>`.
`collect` (review and every authoring stage) fails on any OPEN line, and on any empty saved query
result. FAILS writes one whenever a run's deliverable flags or hedges on a source conflict: task
005's runs wrote "Discrepancy to resolve" about facts we graded.

## The readings test

> **Optional since 2026-10-09 (OC-55).**

`python3 tools/qc_council.py readings <folder>` writes one round of the Unique Ground Truth test
(`docs/AUTHORING_V2.md` 3.5): `READER_B.md` and `JUDGE.md` under `briefs/readings/`, with a `CHIEF.md`.
Two fresh subagents, never the drafting agent. On a task the result is `6_ugt_readings.md`, checked
by the prompt gate; on a review it is `evidence/ours/fix/6_ugt_readings.md`, checked by `collect`
once a fixed prompt exists. A new round keeps the old files as `*_round<N>.md`.

## The fixed task

> **Trimmed 2026-10-09 (OC-55):** fixed-task rows 1/17 and the readings check are not gates; both judges on the fixed task are (OC-53).

After any R6 prompt or seed fix, `build` has already written `council/briefs/rows_fixed/` for rows 1
and 17, which score the task as fixed (`evidence/ours/fix/` and `13_fix_seed.sql`). `collect` then
requires `council/rows_fixed/QC01.verdict.json` and `QC17.verdict.json`, newer than every fix file
and at 5. A fix can open a new fork, as a planted "from memory" message with no ranking does.

`collect` runs after the last change, not only at R5: a verdict older than any artifact it judged is
stale and is rerun. On L1_003 `collect` never ran after R5, so fixed-row verdicts older than the last
two seed blocks were never caught (retro 2026-10-06 C2). A council build used as a final gate, such
as a fresh council on the fixed task, runs the row agents, the masters and `collect`, not only the
specialists, and keeps `evidence/ours/fix/6_ugt_readings.md` and the `rows_fixed` briefs in its
folder so `collect` still enforces them. L1_003's final council ran its 12 specialists and stopped,
with every row unscored and 40 WATCH lines open (retro C3). A round stopped before `collect` leaves
each unrun gate UNVERIFIED by name.

## The verifier-fails audit

The bands are only meaningful if every failure is genuine. `qc_council.py fails <folder>` writes one
shard per completed run, `council/fails/run<N>.json`, with a cell per criterion, from the verifier
page. One FAILS specialist per run opens the trajectory for each cell and classifies it:

| Cell | Verdict | Means | Effect |
|---|---|---|---|
| Fail | LEGIT | valid criterion, the agent really missed it | none |
| Fail | JUDGE_ERROR | the agent met it (often in the Doc or message it wrote) and the judge missed it | `--flip` |
| Fail | OVERFIT | the agent's answer was valid and the criterion rejected it (too specific, unrequested, one route) | `--drop`, row 20 finding |
| Fail | UNGROUNDED | the criterion's expected value is wrong or unsatisfiable in the universe | `--drop`, row 20 finding |
| Fail | ENV | a tool or server error made it impossible | `--drop` |
| Fail | EXCLUDED | the run errored | none |
| Pass | CORRECT_PASS | the output really meets it | none |
| Pass | FALSE_PASS | a loose criterion (underfit) or the judge accepted a wrong answer | `--flip`, row 20 finding |

Every Fail cell needs a verdict and evidence. Passes are checked for underfit: every pass of a
criterion that fails in another run or carries a tolerance word ("or similar", "approximately",
"whether", "at least", "any"), and at least one pass of every other criterion. `collect` blocks until
that holds, then prints the --flip and --drop lists and writes `council/fails_summary.md`, which the
trajectory and rubric rows read.

## Order, inside the review stages

| Stage | Who |
|---|---|
| R2 | EVALS |
| R3 | FACTS, GT, SYNTH; their "queries still needed" become one Explorer paste for the user |
| R4 | `qc_council.py fails`, then FAILS (the verifier-fails audit) and AF; the chief runs `review_verify` with the --drop/--flip that `collect` derives from the audit |
| R5 | COVERAGE, then the 30 row agents (parallel by section), then the 5 masters, then the chief's cross-section checks, then REDTEAM, then `qc_council.py collect` |
| R6 | after every prompt or seed change, the last one included: the readings test, fresh row 1 and row 17 agents on `council/briefs/rows_fixed/`, then `qc_council.py collect` |
| R7 | FEEDBACK reads the version that will be submitted, cold, after `feedback_check.py` passes |

Subagents cannot query the Explorer or touch the platform. A row that needs a fact no saved result
holds comes back UNVERIFIED with the exact query, and `collect` will not pass until it is settled.

## Authoring mode: the QC gate on our own task

> **Trimmed 2026-10-09 (OC-55):** authoring runs only the `rubrics` and `verifier` stages; never `collect --stage all`.

The same agents run inside authoring, stage by stage, on `task/` (`docs/PLAYBOOK.md` §6 intro,
`docs/V2_MIGRATION.md` OC-37). `python3 tools/qc_council.py build task --stage <stage>` writes the
briefs for only the rows that stage owns under `task/qc/briefs/<stage>/`, with a `CHIEF.md` and a
checksum manifest in `task/qc/stages/`; `collect task --stage <stage>` is the gate.

The evals run first; each gate runs as soon as the eval for its artifact comes back positive.

| Stage | Runs when | Rows | Specialists | Red team |
|---|---|---|---|---|
| universe | `/injection` PASS | 16, 17 | FACTS, GT, SYNTH | no |
| prompt | `/prompt` PASS or NON-FAIL, and `6_ugt_readings.md` current | 1–13, 15 | GT, FACTS, SYNTH | no |
| oe | `/oe` PASS | 18, 19 | GT, FACTS | no |
| rubrics | `/rubric` PASS or NON-FAIL | 20, 21, 23–26 | COVERAGE, FACTS, GT | yes |
| verifier | verifier page saved | 14, 20, 22, 27–30 | FAILS per run, AF | yes |

Differences from a review: the drafting agent is the chief and never scores; the task's own notes
(`3_design.md`, `9_rubric_audit.md`, `10_forms.txt`, `0_STATUS.md`) are claims to verify; an input
that does not exist yet at that stage is skipped. The gate passes only with every row fresh (written
after the build) and a 5, or a 3–4 with a line in `task/qc/dispositions.md`; a 2 is never written
off. A fix goes back through its eval first, then the gate reruns; any edit to an artifact the
stage judged makes it STALE until then. The prompt, oe and rubrics stages also go STALE when
`6_ugt_readings.md` changes, and the prompt gate fails if that file is missing, was written for a
different prompt (its `prompt-sha256`), or has an OPEN row. `collect task --stage all` checks every
stage at once and opens the pre-QC checklist.

## Model

All agents run on the session's model unless the user names others. Seat diversity (a different
model family for the red team, say) is a choice for the user, not a default.
