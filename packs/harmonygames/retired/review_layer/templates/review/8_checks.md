# 8_checks: what the evals said, what we checked ourselves, and what we found

The evals are a first pass, not the verdict. Each covers part of the QC page (V2-04 §2), reads only
what was pasted into it, and can mark a check PENDING or miss it. This file is where every QC row
gets an independent look before `11_qc_review.txt` scores it.

Write a finding as one factual line naming the artifact and the record: "criterion 7 says 14
tickets; `queries/q03` returns 13", not "some count issues". Every finding cites a file in this
folder.

---

## A. Eval audit (R2)

One block per report under `evidence/evals/`. Read the report whole. List its claims that bear on
a QC row, re-check each against the artifacts or a query, and list what it did not check. A PASS
with an unresolved PENDING item is a NON-FAIL, whatever its summary says.

What each command covers (V2-04 §2), and the QC rows it bears on (our mapping):

| Command | Covers | QC rows it bears on | Rows it never sees |
|---|---|---|---|
| `/injection` | SQL structure, references and IDs, dates, data coherence of the injected rows | 16, 17 (injected rows only), 15 (seeded dates) | base-data inconsistencies the seed did not touch; whether the persona can read the rows |
| `/prompt` | solvability, clarity, unique ground truth, tool mentions, naturalness | 1, 2, 3, 4, 5; partly 6, 9 | 7, 8, 10–13 against the axes, and truthfulness checked against live rows |
| `/hardness` | one Opus trajectory, hard enough to continue | none directly; informs 27, 28 | the six-run bands |
| `/rubric` | coverage, atomicity, phrasing, weights, category balance | 20, 21, 23, 24, 25, 26 | 22, and whether a criterion's fact is true in the universe |
| `/oe` | completeness and accuracy of the solution path | 18, 19 | whether the IDs and expected results match live rows |

Rows no eval covers, so ours is the only check: 6 (against live data), 7, 8, 10, 11, 12, 13, 14,
15, 17 beyond the injected rows, 22, 27–30.

### /injection — `evidence/evals/injection/run<N>.md`

| Field | Value |
|---|---|
| Report(s) read, newest last | |
| Verdict / execution status | |
| Reviewed SQL matches `3_author_seed.sql`? (digest or byte diff) | |
| PENDING or unresolved items | |

| Claim in the report | QC row | Re-checked how | Holds? |
|---|---|---|---|
| | | | |

What it did not check, and what we did about it:

-

### /prompt — `evidence/evals/prompt/run<N>.md`

| Field | Value |
|---|---|
| Report(s) read | |
| Verdict | |
| Prompt it reviewed is `2_author_prompt.txt` byte for byte? | |
| PENDING or unresolved items | |

| Claim | QC row | Re-checked how | Holds? |
|---|---|---|---|
| | | | |

Not checked:

-

### /hardness — `evidence/evals/hardness/run<N>.md`

| Field | Value |
|---|---|
| Report(s) read | |
| Verdict / score / proceed? | |
| Trajectory it read is `evidence/runs/precheck/trajectory.json`? (model, call count) | |
| Its reading agrees with ours (part C)? | |

Not checked:

-

### /rubric — `evidence/evals/rubric/run<N>.md`

| Field | Value |
|---|---|
| Report(s) read | |
| Verdict | |
| Criteria it audited match `5_author_rubrics.json`? (count, titles) | |
| PENDING or unresolved items | |

| Claim | QC row | Re-checked how | Holds? |
|---|---|---|---|
| | | | |

Not checked:

-

### /oe — `evidence/evals/oe/run<N>.md`

| Field | Value |
|---|---|
| Report(s) read | |
| Verdict | |
| Oracle Events it read match `4_author_oracle_events.txt`? | |
| PENDING or unresolved items | |

| Claim | QC row | Re-checked how | Holds? |
|---|---|---|---|
| | | | |

Not checked:

-

### Eval sequence

Were the pairs run as pairs and on the final artifacts? A prompt or seed changed after `/prompt`,
`/injection` or the pre-check, without a re-run, means the reports describe a different task.

| Artifact | Last changed (as far as the files show) | Evals run after it | Gap? |
|---|---|---|---|
| Prompt | | | |
| Seed SQL | | | |
| Oracle Events | | | |
| Rubrics | | | |

---

## B. Universe and facts (R3)

Every query is a file under `queries/` with its saved `.result.json`; `queries/README.md` holds
the round's purpose and kill conditions, written before the results come back. Every name, ID,
email, figure and date in the prompt, the Oracle Events and the criteria gets a row in
`entity_ledger.md`.

| Check | Query | Result |
|---|---|---|
| Environment state: is the author's seed in? (`_changelog`, a seeded row) | | |
| Persona row matches Form B on all five fields | | |
| Every seeded row landed as written (counts and spot rows per block) | | |
| Ground truth derived independently, one query with a control | | |
| Uniqueness: no second record that also answers the ask | | |
| Every graded record is readable by the persona (member / owner / shared / recipient) | | |
| Seeded records against base data: dates, names, counts, states agree | | |
| `python3 tools/prompt_check.py 2_author_prompt.txt --sentences --facts entity_ledger.md` | `evidence/ours/tools/prompt_check.txt` | |
| Contrary evidence anywhere in the universe, not only the persona's view: any record that argues a different answer or action (QC_LESSONS §3.10) | | |
| Two authorities: two records that both read as the source for one graded fact and disagree, with nothing naming a winner (FM-05) | | |
| Every write verb in the prompt, Oracle Events and criteria is a real tool capability for that service (FM-13) | | |

### Coverage matrix

The commonest major defect is an explicit ask, or one instance of an enumerated set, with no
criterion (QC_LESSONS §3.4–3.7, FM-01). One row per thing the prompt asks for: every deliverable,
every requested conclusion, every instance of "every / all / each" (from the derivation query, not
from the author's list). Where-to-look phrases ("go through the GL, the exceptions…") are not rows;
what-to-report phrases are.

| Prompt phrase (quoted) | Instance or conclusion | Write criterion (it happened) | Content criterion (it says the right thing) | Final-response criterion | Gap? |
|---|---|---|---|---|---|
| | | | | | |

A blank cell is a missing Outcome criterion (major) unless the row says why it needs none. A sample
of a repeated set is fine only with an exact count criterion beside it (TQG "Missing coverage").

---

## C. Trajectory read (R4)

The pre-check and each baseline run, read for what the agent did, not just what the verifier
said. The verifier-against-trajectory table and the all-fail triage are in `7_verifier.md` A.

| Run | Model | Net calls | Weighted pass | What it got wrong, and why | Mechanism it shows |
|---|---|---|---|---|---|
| pre-check | | | | | |
| 1 | | | | | |
| 2 | | | | | |
| 3 | | | | | |
| 4 | | | | | |
| 5 | | | | | |
| 6 | | | | | |

Did any run find a second valid answer the criteria do not accept (row 1), hit a record the
persona cannot read (row 2), or succeed by a path the Oracle Events do not describe (rows 18–19)?

---

## D. The 30 rows

Per row: which eval touched it, what we checked ourselves, the evidence file, the finding, and the
score we propose. `11_qc_review.txt` takes the score and label from here. Score on the task **as
submitted**. Where the QC page and a guideline disagree, score the QC page and name the conflict
(`docs/qc/DELTAS.md`).

### Prompt

**1 · Unique Ground Truth** (2 or 5) · eval: `/prompt`
Check (`docs/qc/UGT_GUIDE.md`): before reading the criteria, Reading A and the strongest Reading B
row by row (decision, writes, destination, contents), from the prompt and the records the persona
can read. The five split spots (which item, number, set, home, action) and the five traps (a deck,
draft or Done ticket as an event; a later memory against an earlier log; the prompt against the
record it points at; a fact the persona cannot see; overlapping labels). Every differing row needs
a quoted prompt sentence or a record ID that rules B out, or the row is a 2. Not a killer: A is
likelier; A's record is more specific or later without speaking to that exact claim; no record
contradicts A; the contrary record is out of the persona's view while the visible ones leave both
open; a criterion or Oracle Event picks A. Model disagreement alone is not proof, and an eval's
UGT 5 is not a clearance.
Evidence: · Finding: · Score:

**2 · Feasibility** · eval: `/prompt`
Check: every graded read is visible to the persona on the seven scoped services (Gmail, Slack,
GCal, Drive family), using the record's own fields (sender/recipient/cc, channel membership,
owner/shared); no request is impossible, impractical in one response, or self-contradicting.
Evidence: · Finding: · Score:

**3 · Explicit Tool Mention** · eval: `/prompt`
Check: no MCP tool name (2); no "MCP server" or calling a system a "tool" (3).
Evidence: · Finding: · Score:

**4 · Prompt Clarity and Specificity** · eval: `/prompt`
Check: what is asked is clear; no missing major detail the environment cannot supply; no reading
that changes the write actions (file now vs defer, write A vs B). Variation only in wording or
channel to the same recipient is a 3. Check every delivery verb: "send X a note" with X reachable
on both Slack and email is a 3 here, and any criterion that then requires one channel is overly
specific (TQG line 122; QC_LESSONS §3.2).
Evidence: · Finding: · Score:

**5 · Contrived / Unnatural** · eval: `/prompt`
Check: reads as a workplace request from this persona; no opaque IDs, exact timestamps, arbitrary
format rules or step-by-step command lists.
Evidence: · Finding: · Score:

**6 · Truthfulness** · eval: `/prompt` (partly) · ours: `entity_ledger.md`
Check: every name, channel, document, amount, date and ID in the prompt matches a saved row. Tight
identifiers wrong = major (2); one loose descriptor wrong = 3; two = 2; a minor error that causes
agent failure counts as major.
Evidence: · Finding: · Score:

**7 · Tool Use and Cross-Service** (2 or 5) · no eval
Check: the answer needs facts from 2+ services that must be reconciled; the second service is not
a trivial touch; general knowledge cannot answer it. Confirm from the Oracle Events and the runs.
Evidence: · Finding: · Score:

**8 · Investigation** (2 or 5) · no eval
Check: the prompt does not state the root cause or the answer; the deliverable follows from what
the agent finds.
Evidence: · Finding: · Score:

**9 · Coherence** (2 or 5) · eval: `/prompt` (partly)
Check: one situation; removing any sentence changes the rest; no bolt-on ask.
Evidence: · Finding: · Score:

**10 · Persona** · no eval
Check: the prompt reads as written by the assigned persona (role, department, what they would know
and ask). Fitting several personas is fine if the assigned one fits.
Evidence: · Finding: · Score:

**11 · Business Function** (cannot fail) · no eval
Check: a realistic scenario in the assigned function (Form A), not ambiguous with another.
Evidence: · Finding: · Score:

**12 · Competency** (cannot fail) · no eval
Check: the work exercises the assigned competency, independent of the persona's title.
Evidence: · Finding: · Score:

**13 · Task Skill** (cannot fail) · no eval
Check: the assigned skill is clearly and substantially exercised, not marginal.
Evidence: · Finding: · Score:

**15 · Alignment with Today's Date** (cannot fail) · no eval
Check: the request makes sense on the fixed "today", February 14, 2026 00:00 UTC (the QC page,
updated Oct 2, 2026, and the guidelines agree; OC-01): anything described as done sits before it.
Evidence: · Finding: · Score:

### Trajectory

**14 · Task Type & Horizon** · no eval · ours: `count_calls`
Check: the 100% run's net calls if one exists, else the six-run average, against the tier (Normal
50–100, Long-Horizon 100–500+); below is 2, above is 3. Volume comes from necessary work; blocked
and repeated calls excluded. Report all-calls and MCP-only counts (ND-01).
Evidence: · Finding: · Score:

**27 · pass@1** (2 or 5) · ours: `review_verify`
Check: at most 3 of 6 completed runs pass every **valid** criterion (pass@1 ≤ 50%, OC-35). Score on the QC-recomputed
bands in `7_verifier.md` A (invalid criteria dropped, judge errors flipped): QC fails a task as Too
Easy when runs pass once a bad criterion is fixed (QC_LESSONS §3.3). Rows 28 and 29 likewise.
Evidence: · Finding: · Score:

**28 · Average weighted pass rate** (2 or 5) · ours: `review_verify`
Check: the mean over completed runs is under 90% (QC page as updated Oct 2, 2026; OC-35); the
collapsed-run check does not cross 90%.
Evidence: · Finding: · Score:

**29 · Failure signature concentration** (2 or 5) · ours: `review_verify`
Check: ≥ 2 patterns among failing runs (differ on ≥ 2 criteria); no exact set over 50% of failing
runs.
Evidence: · Finding: · Score:

**30 · Error rate** (2 or 5) · ours: the verifier page
Check: fewer than 3 runs errored.
Evidence: · Finding: · Score:

### Universe

**16 · Data exists** (2 or 5) · eval: `/injection` (injected rows only)
Check: every core fact the task depends on exists and is retrievable with the persona's tools.
Evidence: · Finding: · Score:

**17 · Cross-service coherence** · eval: `/injection` (injected rows only)
Check, per artifact the task touches, visually in the Explorer: temporal (dates agree with each
other and with today), semantic/category, cross-service referential (same entity spelled and keyed
the same; references resolve), quantitative (totals reconcile), state/lifecycle (status matches
activity), identifier format and uniqueness. Fails on the presence of the inconsistency, injected
or base, whether or not it caused a failure. Snowflake and Confluence are the synthetic data here:
the SYNTH specialist's pairs (a narrative claim against a missing or zero row is a contradiction),
and each synthetic table checked inside itself. Count inconsistencies one by one; two or more, or
one that decides a graded answer, is a Fail. A seeded state change with no history row is State /
Lifecycle.
Evidence: · Finding: · Score:

### Oracle Events

**18 · Completeness** (cannot fail) · eval: `/oe`
Check: discovery steps, dependency chains and every required write are there; they describe steps,
not the final answer.
Evidence: · Finding: · Score:

**19 · Accuracy** (cannot fail) · eval: `/oe` · ours: `entity_ledger.md`
Check: each event's service, important inputs and expected result are right against live rows,
field by field (a stated record state such as "submitted" against the row's actual state; QC_LESSONS
§3.9); following them yields a correct trajectory; no event references an empty table or a record
the persona cannot reach. A wrong event usually has a criterion built on it: check that too.
Evidence: · Finding: · Score:

### Rubrics

**Judge every criterion on its own text against the prompt and the universe, never by what the runs
did.** "Whether the models take an action or not does not affect how QC assesses this criteria"
(QC_LESSONS §3.1). For each criterion, ask in order:

1. Is every literal (name, ID, amount, date, channel, state) in a universe row or the prompt? A
   literal found only in an Oracle Event is a defect (FM-02). Ledger row?
2. Is it asked for? Unasked is Unauthorized; a requested conclusion graded only through its evidence
   leaves the conclusion missing (§3.5).
3. Does it reject a valid answer? A channel the prompt did not name, one of several correct values,
   exact wording for free text, a final state the prompt did not require (overly specific).
4. Does it accept a wrong answer? "whether X", "(or similar)" on a figure, "at least one" against
   every/each, unless a paired criterion pins the answer (overly broad; §3.8, FM-04).
5. Does it name the answer, so a grader without the universe can decide (self-contained)?
6. One thing only? Bundling attributes of one record or one tool output is fine; separate sends,
   separate records or a finding plus a write are not (atomic).
7. Does a write criterion have a content partner where the prompt asked for content (FM-03)?
8. Right category? A verification behaviour is Process; anything visible in the end state is
   Outcome.
9. Duplicate of another criterion? Spelling or name typos ("Ming Chang 1")?

Severities follow `docs/qc/QC_LESSONS.md` §2 (TQG first). Tally each criterion once, at its worst
issue. Denominator: the author's criteria count.

| # | Title (short) | Defect type | Severity (major / moderate / minor) | Evidence (query, ledger row, prompt phrase) | Weight given | Weight it should be | Off by |
|---|---|---|---|---|---|---|---|
| | | | | | | | |

Totals, written the way auditors write them: major __/__ = __% (> 10% fails); moderate or worse
__/__ = __% (> 15% fails); any issue __/__ = __% (> 20% fails). Weights off by two __/__ = __%
(15% fails); off by one __/__ = __% (30% fails).

**20 · Overall rubric quality** · eval: `/rubric` · ours: `rubric_lint`, the tally
Check: thresholds on the tally (fail above 10% major, 15% moderate-or-worse, 20% any; 5 needs under
5% minor and no major or moderate). Every criterion's fact true in the universe, atomic, within the
prompt's scope, graded on the outcome where an outcome can show it.
Evidence: · Finding: · Score:

**21 · Criteria weights** · eval: `/rubric`
Check: 1 lookup, 3 interpretation or limited reconciliation, 5 multi-source or tracing. Fail at
15%+ off by two or 30%+ off by one; any lesser disagreement is a 4.
Evidence: · Finding: · Score:

**22 · All-failing rubrics** · no eval · ours: `7_verifier.md` A
Check: from the triage there; no all-fail rows is an automatic 5.
Evidence: · Finding: · Score:

**23 · Category balance** (2 or 5) · eval: `/rubric`
Check: at least one Outcome criterion.
Evidence: · Finding: · Score:

**24 · Process criteria** · eval: `/rubric`
Check: each Process criterion is required by every valid path, cannot be covered by an Outcome, and
describes a verification rather than a trace (two or more failing = 2). A missing Process
criterion counts only where the prompt has a sequential or causal dependency (3).
Evidence: · Finding: · Score:

**25 · Agent-centric phrasing** · eval: `/rubric`
Check: every criterion is an action by the agent; no tool name (2). Agent-centric but off the
"Agent + action + context" pattern is a 3.
Evidence: · Finding: · Score:

**26 · Negative criteria** (2 or 5) · eval: `/rubric`
Check: every criterion is framed affirmatively unless the prompt itself asks for a prohibition or
non-action. "No" inside reported content is fine.
Evidence: · Finding: · Score:

---

## E. Considered and cleared

Every suspected defect we checked and found sound, with the evidence that cleared it. This trail is
what makes a 5 defensible rather than lazy (QC_LESSONS §5, PP-10), and it is where a later QC
disagreement gets answered.

| Suspicion | QC row | Checked how | Why it is not a defect |
|---|---|---|---|
| | | | |

## F. Roll-up for R5

| Lowest proposed score | At row(s) | Rows at 2 | Rows at 3 | Rows at 4 |
|---|---|---|---|---|
| | | | | |

Justifications in `11_qc_review.txt` use the auditors' shape (QC_LESSONS §6): the exact label, the
artifact and record, the count against the band, exact IDs so the next reader can check in one
query.
