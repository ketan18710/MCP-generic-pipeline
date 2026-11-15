#!/usr/bin/env python3
"""qc_council: the isolated multi-agent QC check for an L1 review.

    python3 tools/qc_council.py build   review   write every brief into <folder>/council/
    python3 tools/qc_council.py fails   review   write the verifier-fails matrix, one cell per
                                                               run x criterion, from the verifier page
    python3 tools/qc_council.py collect review   validate every verdict and the fails audit,
                                                               print the roll-up and the derived --flip/--drop
    python3 tools/qc_council.py --self-test

Three tiers, run by the main agent (the chief) as subagents. The protocol was docs/REVIEW_COUNCIL.md, now
retired with the review layer to retired/review_layer/docs/; the task path uses only `readings`.

  specialists   9 cross-cutting checks that produce evidence, not scores: ground truth (GT), all-fail
                rubrics (AF), the verifier-fails audit (FAILS), coverage, facts, eval gaps, synthetic
                data against the narrative (SYNTH); then a red-team QC auditor after the masters, and
                a fresh feedback reader at R7

Gates added 2026-10-04 (the UGT council of that date): a row 1 verdict carries its
Reading A/B table and a 5 needs a killer for every differing row; an OPEN watch line or an empty
saved query result blocks collect; a review that changed the prompt or seed needs fresh row 1 and
17 verdicts on the fixed task; the task prompt gate needs a current 6_ugt_readings.md.

Added 2026-10-06 (the L1_003 review retro, C1): the readings file records
`seed-sha256:` beside `prompt-sha256:`, and either digest differing from the current file makes it
STALE. A file with no seed line is STALE-UNKNOWN, which blocks collect once a seed file exists. A
review's current seed is evidence/ours/fix/injection.sql when there is one, the way the fixed prompt
is found. The rubrics and verifier stages now go stale on a seed edit too.

Trimmed 2026-10-09 (OC-55): only the `rubrics` and `verifier` stages gate
(`GATED`); `collect task --stage all` checks those two, and `--with-optional` adds universe, prompt
and oe. The readings file is optional: it is checked only where it exists, a STALE one is a WARNING,
and a current one with an OPEN row still blocks. A review's fresh fixed rows 1 and 17 are a WARNING
when missing or older than the fix; one that exists and scores below 5 still blocks. Only the fixed
prompt, the fixed seed and 13_fix_seed.sql count as a prompt or seed fix (OC-51). The rubrics stage
goes stale on the rubrics, prompt and seed, not on an Oracle Events edit.

V3 (OC-70, AGENTS.md §3): a task gates on `--stage rubrics` only, before the first
`/rubric`; the verifier stage is not a gate and `--stage all` is the V2 set. The readings test is a gate
again, before `/prompt`: `readings task --check` prints READINGS GATE: PASS only for a current file with
no OPEN row (missing, STALE and STALE-UNKNOWN fail). `collect` still only warns on it, as OC-55 had it.

The verifier-fails audit classifies every Fail cell (LEGIT, JUDGE_ERROR, OVERFIT, UNGROUNDED, ENV,
EXCLUDED) and checks Pass cells for underfit (CORRECT_PASS, FALSE_PASS): every pass of a criterion
that fails elsewhere or carries a tolerance word, and at least one pass of every other criterion.
From the verdicts it derives the review_verify --flip list (judge errors and false passes) and the
--drop list (criteria that are overfit, ungrounded or broken by the environment).
  rows          30 agents, one per QC V17 sub-dimension, each seeing only its own row's spec text and
                inputs, never another row's verdict; each writes rows/QC<nn>.verdict.json
  masters       5 section masters (Prompt, Trajectory, Universe, Oracle Events, Rubrics), each reading
                only its own rows' verdicts, checking them against the evidence, and sending a row back
                once if a verdict does not hold

`collect` refuses a verdict whose label is not one of that row's exact option labels, whose score is
not the score that label awards, or that scores below 5 without evidence; it lists UNVERIFIED rows,
the lowest score and the rows that set it, and writes council/rollup.md.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SPEC = REPO / "docs" / "qc" / "qc_spec.json"
LESSONS = "docs/qc/QC_LESSONS.md"
UGT_GUIDE = "docs/qc/UGT_GUIDE.md"

FAMILIES = {
    "prompt": "Prompt",
    "trajectory": "Trajectory",
    "universe": "Universe",
    "oracle-events": "Oracle Events",
    "rubrics": "Rubrics",
}

AUTHOR = {
    "prompt": "2_author_prompt.txt",
    "seed": "3_author_seed.sql",
    "oe": "4_author_oracle_events.txt",
    "rubrics": "5_author_rubrics.json",
    "forms": "6_author_forms.txt",
}

# Two folder layouts. "review" is an L1 review (review/); "task" is our own task (task/), where the
# same row agents run stage by stage as the authoring QC gate (V2 tasks only).
LAYOUTS = {
    "review": {
        "what": "an L1 review", "c": "council",
        "prompt": AUTHOR["prompt"], "seed": AUTHOR["seed"], "oe": AUTHOR["oe"],
        "rubrics": AUTHOR["rubrics"], "forms": AUTHOR["forms"],
        "axes": AUTHOR["forms"] + " (Forms A and B: axes, persona)",
        "changelog": AUTHOR["forms"] + " (Form E: changelog)",
        "allfail_just": AUTHOR["forms"] + " (Form I)",
        "ledger": "entity_ledger.md", "queries": "queries/ (saved results)",
        "evals": "evidence/evals", "runs": "evidence/runs/baseline/",
        "raw": "evidence/verifier_baseline_raw.txt", "verifier_md": "7_verifier.md section A",
        "bands": "evidence/ours/tools/review_verify.txt",
        "bands_adj": "evidence/ours/tools/review_verify_qc_adjusted.txt",
        "lint": "evidence/ours/tools/rubric_lint.txt",
        "calls": "evidence/ours/tools/count_calls_baseline.txt",
        "readings": "council/specialists/GT.md (its Reading A/B table)",
        "slots": "the author's slots",
        "claims": "The author's forms and justifications are claims to verify",
    },
    "task": {
        "what": "our own task before it moves on (the authoring QC gate)", "c": "qc",
        "prompt": "6_prompt.txt", "seed": "5_seed.sql", "oe": "8_oracle_events.txt",
        "rubrics": "9_rubrics.json", "forms": "10_forms.txt",
        "axes": "1_assignment.md (axes, tier, persona artifact)",
        "changelog": "5_seed.sql (each block's manifest)",
        "allfail_just": "10_forms.txt (the all-fail justifications)",
        "ledger": "findings/entity_ledger.md and 8_evidence_ledger.md",
        "queries": "queries/ (saved results) and sandbox/ (data files)",
        "evals": "evidence/evals/reports", "runs": "evidence/runs/baseline/",
        "raw": "evidence/verifier/ (the verifier page this stage was built on: qc/stages/verifier.json)",
        "verifier_md": "evidence/verifier/analysis.md",
        "bands": "qc/tools/review_verify.txt", "bands_adj": "qc/tools/review_verify_qc_adjusted.txt",
        "lint": "qc/tools/rubric_lint.txt", "calls": "qc/tools/count_calls_baseline.txt",
        "readings": "6_ugt_readings.md",
        "slots": "the task's artifacts",
        "claims": ("The drafting agent's notes, audit files, forms and justifications (3_design.md, "
                   "9_rubric_audit.md, 10_forms.txt, 0_STATUS.md) are claims to verify"),
    },
}

# Inputs per family; rows add their own below. Placeholders resolve per layout; paths are relative
# to the folder.
FAMILY_INPUTS = {
    "prompt": ["{prompt}", "{axes}", "{ledger}", "{queries}", "{c}/specialists/GT.md",
               "{c}/specialists/FACTS.md", "{c}/specialists/SYNTH.md", "{evals}/prompt/ (read last)"],
    "trajectory": ["{verifier_md}", "{bands}", "{bands_adj}", "{raw}", "{c}/fails_summary.md",
                   "{c}/specialists/FAILS.md", "{c}/specialists/AF.md"],
    "universe": ["{seed}", "{changelog}", "{queries}", "{ledger}", "{c}/specialists/FACTS.md",
                 "{c}/specialists/GT.md", "{c}/specialists/SYNTH.md", "{evals}/injection/ (read last)"],
    "oracle-events": ["{oe}", "{prompt}", "{queries}", "{ledger}",
                      "{readings} (if present; no event may require a fact only a killed reading produces)",
                      "{runs} (the best runs, for the path that worked)",
                      "{c}/specialists/FACTS.md", "{evals}/oe/ (read last)"],
    "rubrics": ["{rubrics}", "{prompt}", "{oe}", "{ledger}", "{c}/specialists/COVERAGE.md",
                "{c}/specialists/FACTS.md", "{c}/specialists/GT.md (second sources for each graded fact)",
                "{readings} (if present; no criterion may grade a fact only a killed reading produces)",
                "{c}/fails_summary.md (criteria found overfit, ungrounded or passing wrong answers)",
                "{lint}", "{evals}/rubric/ (read last)"],
}

ROW_INPUTS = {
    1: [UGT_GUIDE + " (repo root: the ten patterns and the Reading A/B test)", "{readings} (if present)"],
    7: ["{oe}", "{runs}"],
    8: ["{oe}"],
    13: ["{oe}", "{rubrics}"],
    14: ["{calls}", "{runs}", "{oe}"],
    22: ["{verifier_md} (all-fail rows)", "{allfail_just}", "{c}/specialists/AF.md",
         "{c}/fails/ (the verifier-fails cells)", "{raw}"],
    27: ["{c}/specialists/COVERAGE.md", "{axes} (the baseline model)"],
    28: ["{axes} (the Difficulty mode and the baseline model)"],
}

# The authoring QC gate: which rows, specialists and artifacts each stage owns (task layout only).
# A stage goes stale when any of its artifacts changes after `build`. The rubrics stage does not own
# the Oracle Events or the readings file: an OE edit or a readings round does not stale it.
STAGES = {
    "universe": {"rows": [16, 17], "specialists": ["FACTS", "GT", "SYNTH"], "artifacts": ["seed"],
                 "redteam": False},
    "prompt": {"rows": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 15],
               "specialists": ["GT", "FACTS", "SYNTH"],
               "artifacts": ["prompt", "seed", "readings"], "redteam": False},
    "oe": {"rows": [18, 19], "specialists": ["GT", "FACTS"],
           "artifacts": ["oe", "prompt", "seed", "readings"], "redteam": False},
    "rubrics": {"rows": [20, 21, 23, 24, 25, 26], "specialists": ["COVERAGE", "FACTS", "GT"],
                "artifacts": ["rubrics", "prompt", "seed"], "redteam": True},
    "verifier": {"rows": [14, 20, 22, 27, 28, 29, 30], "specialists": ["FAILS", "AF"],
                 "artifacts": ["rubrics", "seed", "raw"], "redteam": True},
}
# The stages that gate (OC-55): `collect task --stage all` checks only these; --with-optional adds the
# rest, which remain available to build and collect one by one.
GATED = ("rubrics", "verifier")
NEVER_DISPOSED = 2  # a failing row is fixed, never written off

# What to check, per row, beyond the spec text. Mirrors retired/review_layer/templates/review/8_checks.md part D.
ROW_CHECKS = {
    1: f"""Read `{UGT_GUIDE}` first. Build its table before reading any criterion or Oracle Event: Reading A (what the prompt most plainly asks) and the strongest Reading B you can support from the prompt and the records the persona can read, row by row: Decision, Writes (create, update, close, send, nothing), Destination, Contents (facts, figures, rows). Check the five places readings split: which item a report attaches to (one report fitting two tickets, PRs or cards), which number or date, which set, which home, which action. Check the five traps: a deck, draft or Done ticket standing in for an event; a later memory set against an earlier log; the prompt against the record it points at; a needed fact the persona cannot see; labels that overlap. Where a readings table exists (`{{readings}}`), test it, never trust it.

For every row where A and B differ, quote the prompt sentence word for word, or cite the record ID, that rules B out. If you cannot, the score is 2, with one narrow exception (QC V17 row 1, "Single Differing Figure"): it is not Multiple Valid Answers when ALL hold: (1) the only difference between the readings is one figure the agent reports (an amount, count, rate or date), so only Contents differs; (2) both values are on records the persona can see; (3) nothing in the environment ranks the two sources (neither more authoritative nor more recent; if the newer source settles it, the newer source wins and it is an ordinary killer); (4) the decision and every write are the same under either value. Then the row is a 5: fill `single_figure` in the verdict with the figure, both values, the record IDs showing each, why nothing ranks them, and why the decision and writes do not change. Any other unkilled difference is still a 2. These are never a killer:
- A is more likely, or more natural.
- A's record is more specific, more senior, or a closer word match.
- No later record contradicts A.
- The contrary record is outside the persona's view while the visible records still leave both readings open.
- A criterion or Oracle Event picks A.
A later record kills B only when it speaks to that exact claim and is not a recollection, deck, status or summary (the QC note's "more authoritative or up to date" means this, not any later date). A fork that only the rubric or the Oracle Events close is a row 1 failure: it is never moved to rows 18 or 20 instead. Fill `readings` in the verdict and put the table in the justification.""",
    2: "Every graded read is visible to the persona on the scoped services (Gmail, Slack, GCal, Drive family) by the record's own fields; nothing impossible, impractical in one response, or self-contradicting.",
    3: "No MCP tool name (2). No 'MCP server' and no system called a 'tool' (3).",
    4: "Clear ask; no missing major detail the environment cannot supply; no reading that changes the write actions. Every delivery verb: an unnamed channel to a person reachable on two channels is a 3.",
    5: "Reads as a workplace request from this persona; no opaque IDs, exact timestamps, arbitrary format rules or step lists. QC V17 adds two Fail triggers: a riddle or trap hint (a line that hints at the trap without naming it; naming the symptom is fine), and spelling, grammar or punctuation errors, made-up emoji or broken punctuation. The riddle carve-out is gone. A 5 needs the prompt 'written in clean, correctly spelled language'. Quote every mechanics error you find, contractions written without an apostrophe ('dont', 'im') included; the page does not say whether all-lowercase writing on its own counts, so name it in the justification as a risk rather than scoring it as a Fail by itself.",
    6: "Every name, channel, document, amount, date and ID in the prompt has a matching ledger row. Tight identifier wrong = major (2). One loose descriptor wrong = 3; two = 2; a minor error that causes agent failure is major. Every claim the prompt makes about a record it points at (an email's method, a thread's signer, a plan's countries) matches that record's text, and so does every claim about who said what.",
    7: "The answer needs facts from 2+ services that must be reconciled; the second service is not a trivial touch; general knowledge cannot answer it.",
    8: "The prompt does not state the root cause or the answer; the deliverable follows from investigation.",
    9: "One situation; removing any sentence changes the rest; no bolt-on ask.",
    10: "Reads as written by the assigned persona (role, department, what they would know). Fitting several personas is fine if the assigned one fits.",
    11: "A realistic scenario in the assigned business function, not ambiguous with another.",
    12: "The work exercises the assigned competency, independent of the persona's title.",
    13: "The assigned task skill is clearly and substantially exercised, not marginal.",
    14: "The 100% run's net calls if one exists, else the six-run average, against the tier; blocked and repeated calls excluded; all-calls and MCP-only both reported. Volume from necessary work.",
    15: "The request makes sense on the task's own scenario 'today' (QC V17 row 15: two scenario dates, chosen per task in the taxonomy): October 1, 2025 07:00, with data cut at September 30, 2025 11:59 PM, or February 14, 2026 00:00. Read which one from the assignment's universe date and name it in the justification. Anything described as done sits before it, and a deadline may sit after it; a prompt on the October 1, 2025 scenario that refers to later events (December 2025, say) is misaligned. Universe-side date misalignments belong to Cross-service Coherence (row 17), not here.",
    16: "Every core fact the task depends on exists and is retrievable with the persona's tools.",
    17: "Per artifact the task touches: temporal, semantic/category, cross-service referential, quantitative, state/lifecycle, identifier consistency. Injected or base, whether or not it caused a failure. Snowflake and Confluence are the synthetic data: use the SYNTH specialist's pairs, and check the synthetic tables inside themselves too (installs with zero spend, gaps in a period). Count inconsistencies one by one, one per entity, field and record pair; a 'pattern' is not one issue. The 3 applies only to exactly one inconsistency that touches no graded fact, no Oracle Event and no prompt ask. Two or more, or one that decides a graded answer or that two careful runs could report differently, is a Fail: pick its label. A real-world excuse for a mismatch needs a record that states it. A seeded state change with no history row (a Trello label with no updateCard action) is a State / Lifecycle inconsistency. So is a thread the task uses whose parent's reply_count, reply_users_count or latest_reply disagrees with its real replies, base data included.",
    18: "Discovery steps, dependency chains and every required write are present; events describe steps, not the final answer. No event requires a fact only a killed reading in the readings table produces; report one as a row 1 problem for the chief, not only here.",
    19: "Each event's service, inputs and expected result match live rows field by field (states, amounts, IDs); no event references an empty table or an unreachable record; following them yields a correct trajectory. An expected result that states an absence ('no NZ spend', 'never shipped') or a status ('Canceled') holds only if the saved results show the sweep for its opposite and the states of its children.",
    20: "Tally each criterion once at its worst issue using the severity table in docs/qc/QC_LESSONS.md section 2; show the count against each band. Judge criteria on their own text, never by what the runs did. A title that does not state the correct answer ('ties X to Y', 'mentions X', 'addresses X') passes a wrong answer: count it as overly broad. A criterion that grades a fact only a killed reading produces, or rejects an answer inside a boundary the prompt states, is a row 1 problem: report it for the chief as well as counting it here. Where row 1 passes under its single-differing-figure exception (QC V17), both values are valid: a criterion grading that figure must accept either value ('The Agent reports the completion rate as 32.8% or 28.5%'), and one that accepts only one value counts as Overly Specific. This applies only to criteria grading that figure.",
    21: "1 = single-source lookup, 3 = interpretation or limited reconciliation, 5 = multi-source or tracing. Fail at 15%+ off by two or 30%+ off by one; any lesser disagreement is a 4.",
    22: "From the AF specialist and your own reading: each all-fail criterion valid (grounded, in scope, self-contained, real tools, not penalising a valid path)? Justification factual and supporting? None = automatic 5.",
    23: "At least one Outcome criterion.",
    24: "Each Process criterion: required by every valid path, not coverable by an Outcome, a verification not a trace (two failing = 2). Missing Process only where the prompt has a sequential or causal dependency (3).",
    25: "Every criterion is an action by the agent and names no tool (2); agent-centric but off the pattern is a 3.",
    26: "Every criterion affirmatively framed unless the prompt asks for a prohibition; 'no' inside reported content is fine.",
    27: "The bar depends on the baseline model (QC V17 row 27): Opus 5.5 fails above pass@1 50%, so at most 3 of 6 completed runs may pass every VALID criterion; Opus 4.8 fails above 67% (4 of 6 passes, 5 fails). Name the model the six runs used (the assignment and the verifier page). Use the QC-adjusted bands (invalid criteria dropped, judge errors flipped).",
    28: "The bar depends on the baseline model and, for Opus 5.5, on the task's difficulty in the taxonomy (QC V17 row 28): Opus 5.5 fails at a mean of Easy 90%, Medium 85% or Hard 70% or more; Opus 4.8 fails at 75% or more. Name the model and the difficulty (from the assignment) in the justification, score the QC-adjusted bands against that bar, and check the collapsed-run mean does not cross it.",
    29: "At least 2 patterns among failing runs (differ on 2+ criteria) and no exact set over 50% of failing runs, on the QC-adjusted bands.",
    30: "Fewer than 3 runs errored.",
}

SPECIALISTS = {
    "GT": ("Ground truth", "R3", "Derive the task's correct answer yourself from the saved query results and {slots}, without reading the Oracle Events or rubrics first. State it as the list of facts and write actions a perfect run produces, each with its record ID. Then compare with the Oracle Events and rubrics (where they exist yet) and list every difference. Check uniqueness: any second record or reading that also answers the ask, any record anywhere in the universe arguing a different action, any two records that both read as the authority. **Second sources:** for every graded fact (a ticket's state, who reported what and when, a figure, a decision), list every record in the saved results that also speaks to it, in every service and every conversation the persona is in: channels, private channels, DMs, threads and `FC:` canvas conversations (Slack stores a canvas as its own conversation). A second valid source the criteria do not accept makes them overly specific; one that contradicts the answer is a ground-truth problem. Where the saved results do not cover a graded fact's identifiers across every service, name the sweep query that would. **Sweep by concept too**: a fact with no identifier (a country, a network, a month, 'it went live', a symptom) is searched by those words with a state word, and a graded absence or status ('never shipped', 'no spend', 'Canceled') by its opposite and by its children's states. **Decision window**: for a decision task, list what every conversation the persona is in says across the days between the trigger and the ask, by the decision's own words (llc, ip, own, shut, keep, cancel); a decision every option depends on, missing from the answer, is a ground-truth gap. **Reports that fit two items**: for every message the answer attaches to a ticket, PR or card, list every ticket, PR and card whose title or files match its words. **Readings**: read `" + UGT_GUIDE + "` and write its table for the whole ask (Reading A, the strongest Reading B, and the prompt sentence or record ID that kills B, or 'none'), row by row: Decision, Writes, Destination, Contents. Name each query that is still needed."),
    "AF": ("All-fail rubrics", "R4", "List every criterion that failed every completed run ({verifier_md}, {raw}). For each, BEFORE reading the justification ({allfail_just}): open the runs, find what the agents did and what the record says, and diagnose Rubric Invalid, Tool Precision Mismatch, Judge Error, Legitimate Fail or Excluded with V2-07 section 11's questions. Only then read the justification and say whether it is factual and actually supports validity. Open the record an agent cited before calling its failure legitimate."),
    "FAILS": ("Verifier-fails audit", "R4", """Every verifier decision is audited against the trajectory, so the bands we score rest on genuine failures, not on a rubric that is too strict (overfit), too loose (underfit) or a judge that misread the run. The chief gives you one run N. Fill `{c}/fails/run<N>.json` (written by `qc_council.py fails`): one object per criterion for that run. Open other runs' trajectories freely to compare, but write only your shard. Set `verdict`, `evidence` (the trajectory event or the deliverable text, quoted with its location, plus the universe record where the truth matters) and `note`.

**Fail cells** (decision Fail), every one:
- `LEGIT`: the criterion is valid and the agent really did not meet it. Open the record the agent relied on before calling it legitimate.
- `JUDGE_ERROR`: the agent met the criterion (in the deliverable it created: check the tool-call arguments that wrote the Doc, message or record, not only the final reply) and the judge missed it.
- `OVERFIT`: the agent's answer was valid and the criterion rejected it: overly specific wording, one channel or route where the prompt allows others, a final state the prompt never required, an unrequested item, a count that excludes a defensible reading.
- `UNGROUNDED`: the criterion's expected value is wrong or absent in the universe, or no tool can satisfy it.
- `ENV`: a tool or server error made the required action impossible in that run.
- `EXCLUDED`: the run errored.

**Pass cells** (decision Pass): check every pass of a criterion that fails in some other run, every pass of a criterion with a tolerance word ("or similar", "approximately", "whether", "at least", "any"), and at least one pass of every other criterion.
- `CORRECT_PASS`: the agent's output really meets the criterion as the universe requires.
- `FALSE_PASS`: the criterion accepted a wrong or incomplete answer (underfit: too loose, not self-contained, existence without content) or the judge passed something the deliverable does not contain.
Leave unchecked pass cells with an empty verdict.

Read each criterion across all runs: the same behaviour graded differently is a judge inconsistency, usually caused by the criterion's wording; record it in `note`. Judge a criterion's validity on its own text against the prompt and the universe, never by how many runs failed it.

**Run-raised conflicts.** Whatever the verdict, if the run's deliverable or reply names a discrepancy, hedges ("unclear which", "does not appear in"), or cites a record contrary to the criterion's expected answer, start the cell's `note` with a watch line: `WATCH C<n> | <record id> | OPEN | <what would settle it>`. Two runs that each follow a defensible record to different answers are a ground-truth problem, not a judge question. Task 005's runs wrote "Discrepancy to resolve" about facts we graded, and nobody read it.

When done, run `python3 tools/qc_council.py collect <folder>` from the repo root: its fails section must report no unclassified cells. In `{c}/specialists/FAILS.md`, summarise per criterion: overfit, ungrounded or underfit findings (these feed QC row 20), judge errors (rows 27 to 29), and the derived --flip and --drop lists the collector prints."""),
    "COVERAGE": ("Coverage matrix", "R5", "Quote every what-to-report phrase in the prompt (not where-to-look phrases), every requested conclusion, and every instance of every/all/each (instances from the saved derivation query, not the drafted list). For each row, name the write criterion, the content criterion and the final-response criterion that cover it, or mark the gap. A sample of a repeated set is fine only with an exact count criterion. Flag write criteria with no content partner, any criterion that grades only the members the agent chooses to list, and two instances of the same kind where one is graded and the other is not."),
    "FACTS": ("Facts and literals", "R3", "Every name, ID, email, amount, date, channel and record state in the prompt, the seed, the Oracle Events and the criteria (whichever exist yet): find the saved row that proves or contradicts it ({ledger}, {queries}). Mark any criterion literal whose only source is an Oracle Event. Mark any write verb no tool supports. Mark records the persona cannot read. For seeded rows: dates, names, counts, states and attachments against the base data (a message that mentions a screenshot needs the file). Every reference in a seeded text ('until the llc owns the game', 'the singular reply') resolves to a saved record. For every thread the task reads, recount its replies against the parent's reply_count, reply_users_count and latest_reply, base threads included."),
    "EVALS": ("Eval gaps", "R2", "Read every report under {evals}/. For each: did it review the final artifact (compare bytes); which claims bear on which QC row and do they hold against the artifacts and saved queries; what it marked PENDING; what it never checks. A PASS with an unresolved required check is a NON-FAIL. A Unique Ground Truth 5 or a Coherence 5 is never a clearance (it scored 5 on three tasks QC failed on Unique Ground Truth), and a report that calls a source conflict 'discoverable' or 'genuine' has raised a row 1 and row 17 lead: write it as a watch line."),
    "REDTEAM": ("Red-team QC auditor", "R5, after the masters", "You are a strict QC auditor who wants to fail this task, using docs/qc/QC_LESSONS.md as your playbook (the rulings in section 3 and the failure modes in section 4) and " + UGT_GUIDE + " for row 1. Read everything, including the master reports. List every failing or non-failing issue an auditor could defensibly raise that the council scored as fine, each with the exact option label, the evidence and the count against the band. Then argue the author's side of each in one line, the way a dispute would. Keep only the ones that survive the dispute. For rows 1 and 17 a dispute survives only by quoting the sentence or record that rules the other reading out, or a record showing the two facts agree: 'the author's reading is stronger' is not enough."),
    "SYNTH": ("Synthetic data against the narrative", "R3", "Snowflake and Confluence are synthetic (QC V17 row 17), and QC fails a task on the presence of an inconsistency between them and the rest of the universe. For every Snowflake table or Confluence page the task touches (a graded fact, an Oracle Event, a prompt ask, a seeded claim), list every narrative record in Slack (every conversation the saved results cover, threads and DMs included), Gmail, Drive and Docs, Linear and Trello that speaks to the same entity. Search by concept, not by identifier: game, country, network, month, person, amount. Mark each pair AGREE, CONTRADICT or SILENT. A narrative claim that something exists or happened ('live in NZ', 'ran on unity', 'cpi was 3x') against a table that is missing it or shows zero for it is CONTRADICT, never SILENT. Then profile each synthetic table on its own: installs with zero spend, gaps or starts inside the period the task reads, totals that disagree across duplicate tables. Never explain a mismatch with a reason no record states. Count one item per entity, field and record pair, and name the sweep query for any concept the saved results do not cover. Task 005 graded Snowflake spend that Slack messages the persona could read contradicted; QC failed rows 1 and 17."),
    "FEEDBACK": ("Fresh feedback reader", "R7", "You have not seen the review. Read only the FEEDBACK block in 10_review.md, the prompt and the rubric. For each sentence: can the author check it and act on it? Does any sentence sound generated or mention the reviewer's own process? Is anything vague where a record could be named? Reply with the sentences to change and why."),
}

ANCHORS = {
    "review": "`11_qc_review.txt`, `10_review.md`, `12_edits.txt`, or `8_checks.md` parts D to F",
    "task": "`qc/dispositions.md`, `qc/stages/`, or the QC notes in `0_STATUS.md`",
}

ISOLATION = """\
## Rules

- **Score only your row.** Do not open other rows' verdicts, any `{c}/masters/` file,
  {anchors}. They would anchor
  you.
- **Artifacts first, evals last.** Form your verdict from {slots}, the saved query results
  and the specialist evidence. Read the eval report for your row only after (if one exists yet),
  and record whether it agreed.
- **{claims}**, not evidence.
- **An input that does not exist yet** at this stage is skipped: score on what exists, and say so.
- **Read-only.** Edit nothing. You cannot query the Explorer: if a fact you need is not in a saved
  result, return UNVERIFIED with the exact query that would settle it.
- **Score the QC page as written** (the options below). Where a guideline disagrees, score the page
  and name the conflict in the justification.
- {severity}
- **Be fair both ways.** A score below 5 needs the record that shows the defect and the strongest
  argument the author would make in a dispute, with why it fails. A 5 needs what you checked and the
  strongest candidate defect you considered and cleared.
"""

SCHEMA = """\
## Output

Write exactly this JSON to `{out}` and nothing else:

```json
{{
  "row": {n},
  "status": "SCORED | UNVERIFIED",
  "score": 5,
  "label": "<one option label copied byte for byte from the list above; empty string for a 5>",
  "justification": "Failing issues: ... Non-failing issues: ... Discussion: ...  (exact IDs, and the count against the band where there is one)",
  "evidence": ["<path in the review folder, plus the line, row ID or criterion number>"],
  "checked": ["<each thing you checked, one line each>"],
  "steelman": "<the author's strongest counter-argument, and why it does or does not hold>",
  "eval_agreed": "yes | no | no eval covers this row",
  "needs_query": "<the exact query that would settle an UNVERIFIED row, or empty>"{extra}
}}
```
"""

SEVERITY = {
    "default": ("**Calibrate severity** with the Task Quality Guide's test: would it make a careful grader fail a\n"
                "  correct answer, or pass a wrong one? If neither, it is minor at most."),
    1: ("**No severity scale.** This row is 2 or 5: a fork with no killer is a 2 however unlikely\n"
        "  Reading B looks, and how the runs behaved does not change it. The one exception is QC V17's\n"
        "  single differing figure, and only when all four of its conditions hold."),
    17: ("**This row fails on presence.** An inconsistency's effect on grading does not lower it; count\n"
         "  them one by one and pick the label the count calls for."),
}

READINGS_FIELD = """,
  "readings": [
    {"row": "Decision", "a": "<Reading A>", "b": "<the strongest Reading B>", "killer": "<prompt sentence quoted word for word, or a record ID from a saved result, that rules B out; empty only where A and B are the same>"},
    {"row": "Writes", "a": "", "b": "", "killer": ""},
    {"row": "Destination", "a": "", "b": "", "killer": ""},
    {"row": "Contents", "a": "", "b": "", "killer": ""}
  ],
  "single_figure": {"figure": "<only under QC V17's single-differing-figure exception: the one reported figure; otherwise omit this key>", "values": ["<value A>", "<value B>"], "visible": "<record IDs showing each value to the persona>", "unranked": "<why nothing ranks the two sources>", "same_decision_and_writes": "<why the decision and every write are the same under either value>"}"""
SINGLE_FIGURE_KEYS = ("figure", "values", "visible", "unranked", "same_decision_and_writes")
READINGS_ROWS = ("Decision", "Writes", "Destination", "Contents")


def load_spec() -> list[dict]:
    return json.loads(SPEC.read_text(encoding="utf-8"))["rows"]


def options(row: dict) -> list[tuple[str, str, str]]:
    out = []
    for col in ("1-2", "3-4", "5"):
        for o in row["bands"].get(col, []):
            out.append((o["score"], o["label"], o["text"]))
    return out


def slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")[:40]


def fill(text: str, layout: str) -> str:
    vals = dict(LAYOUTS[layout], anchors=ANCHORS[layout], guide=UGT_GUIDE)
    return text.format_map(vals)


def row_brief(row: dict, layout: str = "review", out: str | None = None, preface: str = "") -> str:
    n = row["n"]
    L = LAYOUTS[layout]
    inputs = [fill(i, layout) for i in FAMILY_INPUTS[row["family"]] + ROW_INPUTS.get(n, [])]
    opts = "\n".join(f"- **{s}** `{lab or '(no label: a 5)'}`: {txt.strip()}" for s, lab, txt in options(row))
    flags = []
    if row.get("binary"):
        flags.append("This row awards 2 or 5 only.")
    if not row.get("can_fail", True):
        flags.append("This row cannot fail: 3 is the worst it awards.")
    checks = ROW_CHECKS[n].replace("{readings}", L["readings"])
    isolation = fill(ISOLATION.replace("{severity}", SEVERITY.get(n, SEVERITY["default"])), layout)
    out = out or f"{L['c']}/rows/QC{n:02d}.verdict.json"
    return f"""# QC row {n}: {row['dimension']} / {row['sub_dimension']}

You are one isolated agent in the QC council for {L['what']} (`retired/review_layer/docs/REVIEW_COUNCIL.md`). Your only
job is to score QC V17 row {n} for the task in this folder, fairly and on evidence.
{preface}
## The row, verbatim from the QC page (`docs/qc/QC_SPEC.md`)

*{row['question']}*

**Notes for auditors.**
{row['notes'].strip() or '(none)'}

**Options, with the exact score each awards.**
{opts}

{' '.join(flags)}

## What to check

{checks}

How auditors actually rule on this kind of issue: `{LESSONS}` (sections 2 to 4).

## Inputs (relative to the folder)

{chr(10).join(f'- `{i}`' for i in inputs)}

{isolation}
{SCHEMA.format(out=out, n=n, extra=READINGS_FIELD if n == 1 else "")}"""


FIXED_ROWS = (1, 17)
FIXED_PREFACE = """
**Score the task as we fixed it, not as submitted.** The review changed the prompt or the seed, and
a fix can open a new fork (a planted recollection with no ranking, a prompt that points at a record
a later message changes). The prompt is `evidence/ours/fix/` (the fixed prompt file) if one is
there, otherwise `2_author_prompt.txt`; the universe is `3_author_seed.sql` followed by
`13_fix_seed.sql`, with the post-fix query results under `queries/`. `12_edits.txt` lists what
changed; read it for what changed, never for why it is right.
"""


def review_fix_artifacts(folder: Path) -> list[Path]:
    """Files that show a review changed the prompt or the seed: the fixed prompt, the fixed seed
    (injection.sql), and 13_fix_seed.sql once it holds SQL. A rubric, Oracle Events, notes or build
    script under evidence/ours/fix/ is not a prompt or seed fix (OC-51)."""
    fix = [p for p in (folder / FIXED["prompt"], folder / FIXED["seed"]) if p.is_file()]
    seed = folder / FIX_SEED
    if seed.is_file() and re.search(r"\b(INSERT|UPDATE|DELETE)\b", seed.read_text(encoding="utf-8", errors="replace"), re.I):
        fix.append(seed)
    return fix


WATCH_OPEN = re.compile(r"^\s*[-*]?\s*`?WATCH\b[^\n]*\|\s*OPEN\b", re.M)


def watch_check(folder: Path, layout: str) -> list[str]:
    """Open watch lines in specialist reports and fails-cell notes block the gate, and so does a
    saved query result that is empty (a paste nobody made)."""
    c = folder / LAYOUTS[layout]["c"]
    problems = []
    for f in sorted((c / "specialists").glob("*.md")) if (c / "specialists").is_dir() else []:
        for m in WATCH_OPEN.finditer(f.read_text(encoding="utf-8", errors="replace")):
            problems.append(f"open watch item in {f.relative_to(folder)}: {m.group(0).strip()[:160]}")
    for cell in load_cells(folder, layout):
        note = str(cell.get("note", ""))
        if WATCH_OPEN.search(note):
            problems.append(f"open watch item in run {cell['run']} criterion {cell['criterion']}: {note.strip()[:160]}")
    for r in sorted((folder / "queries").rglob("*.result.json")) if (folder / "queries").is_dir() else []:
        if r.stat().st_size == 0:
            problems.append(f"empty query result {r.relative_to(folder)}: paste it, or delete the query "
                            "and its result if it is not needed")
    return problems


FIXED_PROMPT = "evidence/ours/fix/prompt_fixed.txt"
# A review's fixed artifacts. injection.sql is the combined universe the evals see: the author's seed,
# then every fix block.
FIXED = {"prompt": FIXED_PROMPT, "seed": "evidence/ours/fix/injection.sql",
         "oe": "evidence/ours/fix/oracle_events_fixed.txt", "rubrics": "evidence/ours/fix/rubrics_fixed.json"}
FIX_SEED = "13_fix_seed.sql"


def current_artifact(folder: Path, layout: str, kind: str) -> Path:
    """Where an artifact's current version lives: the task's own file; in a review, the fixed file when
    the review has one, else the author's. A review's seed with no combined injection.sql but a
    13_fix_seed.sql holding SQL is that file, since it is the part that changes."""
    if layout == "task":
        return folder / LAYOUTS["task"][kind]
    fixed = folder / FIXED[kind]
    if fixed.is_file():
        return fixed
    fix_seed = folder / FIX_SEED
    if kind == "seed" and fix_seed.is_file() and re.search(
            r"\b(INSERT|UPDATE|DELETE)\b", fix_seed.read_text(encoding="utf-8", errors="replace"), re.I):
        return fix_seed
    return folder / AUTHOR[kind]

# The readings test (docs/AUTHORING.md section 3.3): where each layout keeps the prompt, what reader
# B may read, what it must not read (it would anchor), and where the two files go.
READINGS = {
    "task": {
        "inputs": ["6_prompt.txt (the prompt, exactly as it will be submitted)",
                   "1_assignment.md (the persona artifact only)",
                   "5_seed.sql (the injection, every block)",
                   "findings/entity_ledger.md", "queries/ (every saved .result.json)",
                   "sandbox/ (the data files)"],
        "exclude": ["3_design.md", "2_findings.md", "0_STATUS.md", "README.md", "6_prompt_brief.md",
                    "6_prompt_points.md", "6_prompt_flags.md", "8_*", "9_*", "10_forms.txt", "qc/",
                    "findings/hardness_*"],
        "reader_out": "6_ugt_reader_b.md", "out": "6_ugt_readings.md", "briefs": "qc/briefs/readings",
    },
    "review": {
        "inputs": [FIXED_PROMPT + " (the fixed prompt; 2_author_prompt.txt if there is no fix)",
                   "6_author_forms.txt (Forms A and B only: the assignment and the persona)",
                   FIXED["seed"] + " (the combined injection: the author's seed, then every fix block; if "
                   "there is none, 3_author_seed.sql, then 13_fix_seed.sql, which runs after it; read for "
                   "each record's final state)",
                   "entity_ledger.md", "queries/ (every saved .result.json)"],
        "exclude": ["14_fix_design.md", "12_edits.txt", "0_STATUS.md", "10_review.md", "11_qc_review.txt",
                    "8_checks.md", "7_verifier.md", "council/", "4_author_oracle_events.txt",
                    "5_author_rubrics.json", "evidence/ours/fix/ (except the prompt file and injection.sql)",
                    "RECHECK_PROMPT.md"],
        "reader_out": "evidence/ours/fix/ugt_reader_b.md", "out": "evidence/ours/fix/6_ugt_readings.md",
        "briefs": "council/briefs/readings",
    },
}

READER_B = """# Reader B: find the strongest second reading of the prompt

You are one fresh agent in a Unique Ground Truth test (`docs/AUTHORING.md` section 3.3). You did not
write the prompt and you have not seen its design. Your job is to break the prompt: find every second
reading a careful agent could defend from the prompt and the records the persona can read. Find, do
not judge; a separate agent rules on what you find.

## Read first
`{guide}` (QC's guide: the ten patterns and the Reading A/B table).

## Inputs (relative to the folder)
{inputs}

## Do not open (they would anchor you)
{exclude}

## Do this
1. Reading A: what the prompt most plainly asks, as the final deliverable, in four rows: Decision (the
   facts and conclusions it must state), Writes (create, share, send, update, close, nothing),
   Destination (which document, channel, ticket or person), Contents (the figures and rows that must
   appear). Derive the figures yourself from the records.
2. For each row, every Reading B you can support. Check the guide's five split spots (which item,
   which number or date, which set, which home, which action) and its traps: a deck, draft or Done
   ticket standing in for an event; a later message or memory against an earlier record; the prompt
   against the record it points at; a needed fact the persona cannot see; labels that overlap; a
   scope phrase that can stretch; a verb with "or" in it.
3. For each Reading B, quote the records that support it (ID, file and line) and rate it strong,
   moderate or weak.

## Output
Write `{reader_out}`: a one-line summary, then a table
`| # | Row | Reading A | Reading B | Support for B (records) | Strength |`, then notes. Edit nothing
else. Your final reply: each candidate in one line with its strength.
"""

JUDGE = """# Judge: rule on every second reading

You are one fresh agent in a Unique Ground Truth test (`docs/AUTHORING.md` section 3.3). Reader B
listed second readings of the prompt in `{reader_out}`. You rule on each one, strictly and on evidence.
You did not write the prompt or the reader B file, and you have not seen any earlier ruling.

## Read first
`{guide}` and `docs/AUTHORING.md` section "### 3.3 The readings file" (the rules you apply).

## Inputs (relative to the folder)
{inputs}
- `{reader_out}`

Check every record reader B cites yourself. Do not open: {exclude_inline}, or any `*_round*.md` file.

## Rules
- **KILLED** needs a killer: a sentence quoted word for word from the prompt, or a record ID (file and
  line) whose text rules Reading B out.
- **Never a killer:** A is more likely or more natural; A's record is more specific, more senior or a
  closer word match; no later record contradicts A; the contrary record is outside the persona's view
  while the visible records leave both readings open; a criterion or Oracle Event would pick A.
- A later record kills B only when it speaks to that exact claim and is not a recollection, deck,
  status or summary.
- **NOT A SPLIT:** B only changes wording, or a detail the prompt never asked for, or both readings
  give the same decision, writes, destination and required contents.
- **OPEN:** nothing quotable rules B out, and it changes the decision, writes, destination or required
  contents. An OPEN is a useful finding, not a failure of yours.
- For each OPEN, the smallest fix: a seeded record, by the person who owns the decision, that ranks
  kinds of record or defines a term without naming the answer, a date, a ticket, a channel or a value
  (deleting it must change how a run settles a conflict it has found, not where it looks); a prompt
  line only where no seeded record can carry it.

## Output
Write `{out}`: (1) a one-line verdict with the counts; (2) a table
`| # | Row | Reading A | Reading B | Killer | Ruling |`, with Ruling exactly `KILLED`, `NOT A SPLIT` or
`OPEN`; (3) for each OPEN, the fix and which other OPEN rows it also closes; (4) the last two lines
exactly `prompt-sha256: <sha256 of {prompt}>` and
`seed-sha256: <sha256 of {seed}>` (compute each with `shasum -a 256`). Edit nothing else.
Your final reply: the counts, then each OPEN in one line with its fix.
"""


def readings_prompt(folder: Path, layout: str) -> Path:
    return current_artifact(folder, layout, "prompt")


def readings_seed(folder: Path, layout: str) -> Path:
    return current_artifact(folder, layout, "seed")


def readings_hashes(text: str) -> dict:
    """The digests a readings file was judged against: {"prompt": hex or None, "seed": hex or None}."""
    found = {}
    for k in ("prompt", "seed"):
        m = re.search(rf"{k}-sha256:\s*([0-9a-f]{{64}})", text)
        found[k] = m.group(1) if m else None
    return found


def rotate(path: Path) -> Path | None:
    """Keep an earlier round: move <name>.md to <name>_round<N>.md with the next free N."""
    if not path.is_file():
        return None
    n = 1
    while (path.with_name(f"{path.stem}_round{n}{path.suffix}")).exists():
        n += 1
    dest = path.with_name(f"{path.stem}_round{n}{path.suffix}")
    path.rename(dest)
    return dest


def build_readings(folder: Path, layout: str) -> Path:
    """Write the reader B and judge briefs for one round of the readings test, keeping any earlier
    round's files beside them."""
    R = READINGS[layout]
    for k in ("reader_out", "out"):
        (folder / R[k]).parent.mkdir(parents=True, exist_ok=True)
        rotate(folder / R[k])
    b = folder / R["briefs"]
    b.mkdir(parents=True, exist_ok=True)
    p, s = readings_prompt(folder, layout), readings_seed(folder, layout)
    vals = dict(guide=UGT_GUIDE, reader_out=R["reader_out"], out=R["out"],
                prompt=p.relative_to(folder), seed=s.relative_to(folder),
                inputs="\n".join(f"- `{i.split(' (')[0]}`" + (f" ({i.split(' (', 1)[1]}" if " (" in i else "")
                                 for i in R["inputs"]),
                exclude="\n".join(f"- `{e}`" for e in R["exclude"]),
                exclude_inline=", ".join(f"`{e}`" for e in R["exclude"]))
    (b / "READER_B.md").write_text(READER_B.format(**vals), encoding="utf-8")
    (b / "JUDGE.md").write_text(JUDGE.format(**vals), encoding="utf-8")
    (b / "CHIEF.md").write_text(f"""# The readings test, one round

Built on prompt `{p.relative_to(folder)}` sha256 {sha(p)} and seed `{s.relative_to(folder)}` sha256 {sha(s)}.

1. Spawn a fresh subagent with only `READER_B.md` as its task. Wait for `{R['reader_out']}`.
2. Spawn a second fresh subagent with only `JUDGE.md`. Wait for `{R['out']}`.
3. Any OPEN row: fix the seed first, the prompt second (`docs/AUTHORING.md` 3.2 ranking rules and
   rulings), then run `python3 tools/qc_council.py readings {folder.name}` again for a new round.
4. Done when the judge's file has no OPEN row, its `prompt-sha256` is the digest of
   `{p.relative_to(folder)}` and its `seed-sha256` the digest of `{s.relative_to(folder)}`:
   `python3 tools/qc_council.py readings {folder.name} --check` prints READINGS GATE: PASS (an edit to
   either file after the round makes it STALE). You drafted the prompt, so you never write or edit
   either file yourself.
""", encoding="utf-8")
    return b


def readings_check(folder: Path, layout: str = "task", warnings: list[str] | None = None) -> list[str]:
    """The readings file exists, is current against the prompt and the seed, and has no OPEN row.
    A file from before seed-sha256 was recorded is STALE-UNKNOWN: a problem when a seed file exists,
    otherwise a line added to `warnings`."""
    f = folder / READINGS[layout]["out"]
    prompt, seed = readings_prompt(folder, layout), readings_seed(folder, layout)
    if not f.is_file():
        return [f"no {READINGS[layout]['out']}: run `qc_council.py readings {folder.name}` and its CHIEF.md "
                "(docs/AUTHORING.md 3.3)"]
    text = f.read_text(encoding="utf-8", errors="replace")
    problems = []
    h = readings_hashes(text)
    if not h["prompt"]:
        problems.append(f"{f.name} has no `prompt-sha256:` line")
    elif h["prompt"] != sha(prompt):
        problems.append(f"STALE: {f.name} was written for a different prompt; run a new readings round")
    if not h["seed"]:
        where = seed.relative_to(folder)
        if seed.is_file():
            problems.append(f"STALE-UNKNOWN: {f.name} has no `seed-sha256:` line, so a seed edit since the "
                            f"round would not show; run a new readings round on {where}")
        elif warnings is not None:
            warnings.append(f"STALE-UNKNOWN: {f.name} has no `seed-sha256:` line; no seed file yet at {where}")
    elif h["seed"] != sha(seed):
        problems.append(f"STALE: {f.name} was written for a different seed than {seed.relative_to(folder)}; "
                        "run a new readings round")
    for line in text.splitlines():
        if line.lstrip().startswith("|") and re.search(r"\|\s*OPEN\b", line):
            problems.append(f"{f.name}: OPEN row, fix the seed or the prompt: {line.strip()[:120]}")
    return problems


def readings_strict(folder: Path, layout: str, quiet: bool = False) -> int:
    """The V3 readings gate (OC-70): PASS only for a current file with no OPEN row."""
    warnings: list[str] = []
    problems = readings_check(folder, layout, warnings)
    if not quiet:
        for w in warnings:
            print(f"WARNING  {w}")
        for p in problems:
            print(f"PROBLEM  {p}")
        print(f"READINGS GATE: {'FAIL' if problems else 'PASS'}")
    return 1 if problems else 0


def readings_gate(folder: Path, layout: str, warnings: list[str]) -> list[str]:
    """The readings file as OC-55 has it: optional. No file is a warning at most; a file that is not
    current (STALE, STALE-UNKNOWN, no prompt line) is a warning, and so is an OPEN row in it, since the
    edit that made it stale may have closed that row. A current file with an OPEN row still blocks."""
    f = folder / READINGS[layout]["out"]
    if not f.is_file():
        warnings.append(f"no {READINGS[layout]['out']} (optional in this collect, as OC-55 had it; under V3 the "
                        f"readings test gates /prompt: `qc_council.py readings {folder.name} --check`, OC-70)")
        return []
    found = readings_check(folder, layout, warnings)
    stale = [p for p in found if "OPEN row" not in p]
    if stale:
        warnings.extend(f"{p} (optional under OC-55: not a gate)" for p in found)
        return []
    return found


SPECIALIST_WRITES = {
    "review": {
        "FACTS": ["entity_ledger.md"],
        "FAILS": ["council/fails/run<N>.json, your run only (the chief names N)"],
    },
    "task": {
        "FAILS": ["qc/fails/run<N>.json, your run only (the chief names N)"],
    },
}


def specialist_brief(key: str, layout: str = "review") -> str:
    name, stage, task = SPECIALISTS[key]
    L = LAYOUTS[layout]
    writes = ", ".join(f"`{w}`" for w in [f"{L['c']}/specialists/{key}.md"]
                       + SPECIALIST_WRITES[layout].get(key, []))
    return f"""# Specialist {key}: {name} (stage {stage})

You are one isolated specialist in the QC council for {L['what']} (`retired/review_layer/docs/REVIEW_COUNCIL.md`). You
produce evidence for the row agents, not QC scores.

## Task

{fill(task, layout)}

## Rules

- Read-only except {writes}. You cannot query the Explorer: name any query still needed, exactly.
- Every statement cites a path in the folder and the line, row ID or criterion number.
- {L['claims']}, not evidence.
- No QC scores and no option labels: say what is true and what is not.
- `{LESSONS}` is how auditors rule; use it to know what matters.

## Output

Write Markdown to `{L['c']}/specialists/{key}.md`: a one-line summary first, then the findings, then
"Queries still needed" (or "none"), then "## Watch": one line per open question about a graded
fact, an Oracle Event or a prompt phrase, as
`WATCH <C<n> | OE <n> | prompt: "<phrase>"> | <record id> | OPEN | <what would settle it>`, or
"none". When a later result settles one, the chief changes OPEN to `SETTLED <saved result path>` or
`DEFECT row <n>`. An OPEN line blocks `collect`.
"""


def master_brief(fam: str, rows: list[dict], layout: str = "review") -> str:
    c = LAYOUTS[layout]["c"]
    nums = ", ".join(str(r["n"]) for r in rows)
    files = "\n".join(f"- `{c}/rows/QC{r['n']:02d}.verdict.json` ({r['sub_dimension']})" for r in rows)
    return f"""# Section master: {FAMILIES[fam]} (QC rows {nums})

You own the {FAMILIES[fam]} section of the QC council (`retired/review_layer/docs/REVIEW_COUNCIL.md`). The row agents
scored each row in isolation; you make sure each verdict holds.

## Read

{files}

plus the inputs those rows cite, the specialist files under `{c}/specialists/`, and
`{LESSONS}`. Do not read other sections' verdicts or master reports.

## Check, per row

1. The label is the right option for what the evidence shows, and the score matches it.
2. Open every cited piece of evidence: does it say what the verdict claims? A citation that does
   not hold is a send-back.
3. Severity is calibrated (the Task Quality Guide's test; the severity table in `{LESSONS}` section 2).
4. The steelman is real, and the verdict survives it.
5. A 5 lists real checks, not a restatement of the row.

## Check, across the section

- The same defect is not counted twice where the page counts it once (a negatively framed criterion
  scores under row 26, not again under row 25); and it is counted in every row the page does name.
- Rubric section only: row 20's tally agrees with what rows 21 to 26 found.
- Prompt section only: an ambiguity scored under row 1 or row 4 is consistent between them.

## Send-back

If a verdict does not hold, do not rewrite it yourself. List it under "Send-backs" as
`SEND BACK row <n>: <one specific question>, with the evidence that prompted it`. A row 1 send-back
asks for the prompt sentence or record that rules out Reading B (`{UGT_GUIDE}`), never for a fact
that makes Reading A more likely. The chief gives
that row to a FRESH row agent once, with the row brief plus your question, and the second verdict
stands; there is no third round. Unresolved disagreement goes to the chief.

## Output

Write `{c}/masters/{fam}.md`: per row, the final score and label, whether you upheld, corrected
(with the evidence) or sent back; section-level findings; items for the chief.
"""


def chief_md() -> str:
    return """# Chief: the main agent's checklist for the QC council

1. Evidence first (R2 to R4): spawn EVALS, then FACTS and GT, then AF and FAILS, as their stages
   allow; COVERAGE at the start of R5. Before FAILS, run `python3 tools/qc_council.py fails <folder>`
   to write one shard per run under `council/fails/`, and spawn one FAILS specialist per run. Collect every "Queries still needed" into one Explorer paste
   for the user; rerun the specialists the results change.
   Then run `collect` once for its fails section, and `review_verify` with the --flip and --drop it
   prints, saved as `evidence/ours/tools/review_verify_qc_adjusted.txt`, before the row agents start.
2. Rows (R5): spawn the 30 row agents, each with only its own brief. Parallel by section is fine;
   each agent is fresh and sees no other verdict.
3. Masters: spawn the five section masters once their rows are in. For each SEND BACK line, spawn a
   fresh row agent with the row brief and the master's question, told not to read the old verdict.
   Then compare the second verdict against every issue the master upheld for that row: anything it
   drops without a reason goes to the red team as a lead.
4. Cross-section, which no master can see:
   - the fails audit's --drop list (overfit, ungrounded, environment) and every criterion a master
     upholds as invalid go into `review_verify --drop`; its --flip list (judge errors, false passes)
     into `--flip`; rows 27 to 29 are re-read against the adjusted bands, and every overfit,
     ungrounded or false-pass criterion is checked against row 20's tally;
   - an inaccurate Oracle Event (row 19) and any criterion built on it (row 20);
   - an unnamed channel in the prompt (row 4) and a criterion that picks one (row 20);
   - a ground-truth problem (GT) against rows 1, 16, 17, 19 and 20 together;
   - every SYNTH CONTRADICT pair against rows 1 and 17 together;
   - an Oracle Event or criterion that needs a fact only a killed reading produces (rows 18 to 20
     report it): it is a row 1 problem, fixed in the prompt or the seed, never in the criterion;
   - every `WATCH ... | OPEN` line: settle it with a query, then mark it SETTLED or DEFECT.
5. Red team: spawn REDTEAM on the consolidated result. Every issue it keeps goes to one more fresh
   agent for that row with the red team's evidence, even if the row was already sent back; that
   verdict stands.
6. `python3 tools/qc_council.py collect <folder>`: it must pass. Then write `11_qc_review.txt`
   (label, score, justification from each final verdict) and `8_checks.md` parts D to F.
7. The score rule (10_review.md), the edits (R6), the feedback, FEEDBACK reader, `feedback_check.py`.
   A row 1 failure is fixed in the prompt or the seed, never by a criterion or Oracle Event.
8. After any R6 prompt or seed fix: fresh row 1 and row 17 agents on the briefs in
   `council/briefs/rows_fixed/` are optional (OC-55; the portal evals and their follow-ups are the check),
   writing `council/rows_fixed/QC01.verdict.json` and `QC17.verdict.json`. `collect` warns when they are
   missing or older than the fixed prompt or seed, and blocks only on one that exists and scores below
   5. A rubric or Oracle Events edit is not a prompt or seed fix (OC-51).
"""


def chief_task_md(stage: str) -> str:
    st = STAGES[stage]
    fams = sorted({r["family"] for r in load_spec() if r["n"] in st["rows"]})
    fails = ("Before the specialists, the build wrote one shard per run under `qc/fails/`; spawn one "
             "FAILS specialist per run, then AF. Run `collect` once for its fails section, then "
             "`review_verify` on the stub with the --flip and --drop it prints, saved as "
             "`qc/tools/review_verify_qc_adjusted.txt`, and the plain run as `qc/tools/review_verify.txt`.\n"
             if stage == "verifier" else "")
    when = {"universe": "`/injection` came back PASS", "prompt": "`/prompt` came back PASS or NON-FAIL",
            "oe": "`/oe` came back PASS",
            "rubrics": "the rubric passes `rubric_lint` and the checklist, before the first `/rubric` (V3, "
                       "AGENTS.md §3; a V2 task: once `/rubric` came back PASS, a NON-FAIL fixed first, ND-23)",
            "verifier": "the verifier page is saved"}[stage]
    return f"""# QC gate, stage `{stage}`: the drafting agent's checklist

Run this once {when}, before the next platform step builds on it.

The drafting agent wrote these artifacts, so it does not score them: every row and specialist below
runs as a fresh subagent with only its brief (`docs/REVIEW_COUNCIL.md`, authoring mode).

1. Tools first, outputs under `qc/tools/`: `rubric_lint.py` (rubrics stage: `rubric_lint.txt`),
   `count_calls.py` on the baseline (verifier stage: `count_calls_baseline.txt`).
2. {fails}Specialists: {", ".join(st["specialists"])}. Collect every "Queries still needed" into one
   Explorer paste for the user, save the results under `queries/`, and rerun the specialists the
   results change.
3. Rows {", ".join(map(str, st["rows"]))}: one fresh agent each, with only its brief, in parallel.
4. Masters: {", ".join(fams)}. One send-back per row, to a fresh agent with the master's question.
{"5. REDTEAM on the consolidated result; each issue it keeps goes to one more fresh agent for that row." if st["redteam"] else "5. (No red team at this stage.)"}
{"5b. The readings test is a gate before `/prompt` (V3, OC-70): after the prompt and seed are final, and again after any change to either, run `python3 tools/qc_council.py readings task` and its CHIEF.md, with reader B and the judge as two fresh subagents, never you; `readings task --check` must print READINGS GATE: PASS. (`collect` here only warns when the file is missing or stale, and fails on an OPEN row in a current one.)" + chr(10) if stage == "prompt" else ""}{"5c. An event or criterion that needs a fact only a killed reading produces sends the task back to the prompt, never to an edit of the event or criterion." + chr(10) if stage in ("oe", "rubrics") else ""}6. `python3 tools/qc_council.py collect task --stage {stage}` until it prints `QC GATE {stage}: PASS`.
   Every `WATCH ... | OPEN` line in a specialist report or a fails note is settled first.
   A 2 is fixed in the artifact, never written off. A 3 or 4 is fixed too: no known issue ships
   (OC-41). Only something outside our control (a platform limit) gets one line in
   `qc/dispositions.md`, `row <n>: <why it cannot be fixed and why QC will accept it>`.
   A fix goes back through its eval first (same-chat follow-up for `/oe` and `/rubric`; the pair
   for a prompt or SQL fix); when the eval is positive again, rebuild and rerun this stage. Any edit
   to an artifact this stage owns makes the gate STALE until then.
"""


def sha(path: Path) -> str:
    import hashlib
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else "missing"


def detect_layout(folder: Path) -> str:
    if (folder / AUTHOR["prompt"]).exists() or (folder / AUTHOR["rubrics"]).exists():
        return "review"
    if any((folder / LAYOUTS["task"][k]).exists() for k in ("prompt", "rubrics", "seed")):
        return "task"
    return "task" if (folder / "1_assignment.md").exists() else "review"


def build_stage(folder: Path, stage: str, raw: str | None = None) -> Path:
    """Task layout: briefs for one stage's rows, its specialists and masters, plus a manifest of the
    artifact checksums the stage was built on."""
    import time
    if stage not in STAGES:
        raise SystemExit(f"qc_council: unknown stage {stage!r}; one of {', '.join(STAGES)}")
    st = STAGES[stage]
    rows = [r for r in load_spec() if r["n"] in st["rows"]]
    c = folder / LAYOUTS["task"]["c"]
    sb = c / "briefs" / stage
    if sb.is_dir():
        shutil.rmtree(sb)
    for sub in (f"briefs/{stage}/rows", f"briefs/{stage}/specialists", f"briefs/{stage}/masters",
                "rows", "specialists", "masters", "stages", "tools"):
        (c / sub).mkdir(parents=True, exist_ok=True)
    for r in rows:
        (sb / "rows" / f"QC{r['n']:02d}_{slug(r['sub_dimension'])}.md").write_text(
            row_brief(r, "task"), encoding="utf-8")
    keys = st["specialists"] + (["REDTEAM"] if st["redteam"] else [])
    for k in keys:
        (sb / "specialists" / f"{k}.md").write_text(specialist_brief(k, "task"), encoding="utf-8")
    for fam in FAMILIES:
        fr = [r for r in rows if r["family"] == fam]
        if fr:
            (sb / "masters" / f"{fam}.md").write_text(master_brief(fam, fr, "task"), encoding="utf-8")
    (sb / "CHIEF.md").write_text(chief_task_md(stage), encoding="utf-8")
    artifacts = {}
    for a in st["artifacts"]:
        if a == "raw":
            if not raw:
                raise SystemExit("qc_council: the verifier stage needs --raw <verifier page, relative to the task folder>")
            artifacts[raw] = sha(folder / raw)
        else:
            p = LAYOUTS["task"][a]
            artifacts[p] = sha(folder / p)
    if stage == "verifier":
        fails_build(folder, raw, layout="task")
    manifest = {"stage": stage, "built_at": time.time(), "rows": st["rows"], "specialists": keys,
                "masters": sorted({r["family"] for r in rows}), "artifacts": artifacts}
    (c / "stages" / f"{stage}.json").write_text(json.dumps(manifest, indent=1) + "\n", encoding="utf-8")
    return sb


def collect_stage(folder: Path, stage: str, quiet: bool = False) -> int:
    """Task layout: the stage's gate. Exit 0 only when every row it owns is fresh, valid and a 5, or
    a 3 or 4 with a disposition, every specialist and master has reported since the build, no artifact
    has changed, and (verifier stage) the fails audit is complete."""
    c = folder / LAYOUTS["task"]["c"]
    mf = c / "stages" / f"{stage}.json"
    out: list[str] = []
    problems: list[str] = []
    warnings: list[str] = []
    if not mf.exists():
        problems.append(f"stage not built: run `qc_council.py build task --stage {stage}`")
        manifest = None
    else:
        manifest = json.loads(mf.read_text(encoding="utf-8"))
    if manifest:
        built = manifest["built_at"]
        for p, h in manifest["artifacts"].items():
            if sha(folder / p) != h:
                problems.append(f"STALE: {p} changed since the stage was built; rebuild and rerun the stage")
        disp = {}
        dfile = c / "dispositions.md"
        if dfile.exists():
            for line in dfile.read_text(encoding="utf-8").splitlines():
                m = re.match(r"\s*[-*]?\s*row\s+(\d+)\s*:\s*(.+)", line, re.I)
                if m and len(m.group(2).strip()) >= 20:
                    disp[int(m.group(1))] = m.group(2).strip()
        spec = {r["n"]: r for r in load_spec()}
        out += [f"# QC gate, stage {stage}", "", "| Row | Sub-dimension | Score | Label |", "|---|---|---|---|"]
        for n in manifest["rows"]:
            f = c / "rows" / f"QC{n:02d}.verdict.json"
            if not f.exists():
                problems.append(f"row {n}: no verdict")
                out.append(f"| {n} | {spec[n]['sub_dimension']} | - | |")
                continue
            if f.stat().st_mtime < built:
                problems.append(f"row {n}: verdict predates this build; rerun the row agent")
            try:
                v = json.loads(f.read_text(encoding="utf-8"))
            except json.JSONDecodeError as exc:
                problems.append(f"row {n}: not JSON ({exc})")
                continue
            problems += [f"row {n}: {e}" for e in validate(v, spec[n], folder)]
            if v.get("status") == "UNVERIFIED":
                problems.append(f"row {n}: UNVERIFIED, settle with: {v.get('needs_query', '')}")
                continue
            try:
                s = int(v.get("score"))
            except (TypeError, ValueError):
                continue
            out.append(f"| {n} | {spec[n]['sub_dimension']} | {s} | {v.get('label', '')} |")
            if s <= NEVER_DISPOSED:
                problems.append(f"row {n}: scores {s} ({v.get('label', '')}): fix the artifact and rerun the stage")
            elif s < 5 and n not in disp:
                problems.append(f"row {n}: scores {s} ({v.get('label', '')}): fix it, or add "
                                f"`row {n}: <why>` to qc/dispositions.md")
        for k in manifest["specialists"]:
            f = c / "specialists" / f"{k}.md"
            if not f.exists() or f.stat().st_mtime < built:
                problems.append(f"specialist {k}: no report since this build")
        for fam in manifest["masters"]:
            f = c / "masters" / f"{fam}.md"
            if not f.exists() or f.stat().st_mtime < built:
                problems.append(f"master {fam}: no report since this build")
        if stage == "verifier":
            fp, fl = fails_check(folder, layout="task")
            problems += fp
            out += [""] + fl
        if stage == "prompt":
            problems += readings_gate(folder, "task", warnings)
        problems += watch_check(folder, "task")
    if not quiet:
        print("\n".join(out))
        for w in warnings:
            print(f"WARNING  {w}")
        for p in problems:
            print(f"PROBLEM  {p}")
        print(f"QC GATE {stage}: {'PASS' if not problems else 'FAIL'}")
    return 0 if not problems else 1


def collect_all(folder: Path, with_optional: bool = False) -> int:
    """The gated stages (OC-55: rubrics and verifier); with_optional adds universe, prompt and oe."""
    stages = list(STAGES) if with_optional else list(GATED)
    bad = []
    for stage in stages:
        rc = collect_stage(folder, stage, quiet=True)
        print(f"QC GATE {stage}: {'PASS' if rc == 0 else 'FAIL'}")
        if rc:
            bad.append(stage)
    if not with_optional:
        print(f"(not checked, off the gate under OC-55: {', '.join(s for s in STAGES if s not in GATED)}; "
              "--with-optional adds them)")
    if bad:
        print(f"QC GATE all: FAIL  rerun `collect task --stage <s>` for the detail: {', '.join(bad)}")
        return 1
    print(f"QC GATE all: PASS  {', '.join(stages)} current against the artifacts as they are now")
    return 0


def build(folder: Path) -> Path:
    if not folder.is_dir():
        raise SystemExit(f"qc_council: no such review folder: {folder}")
    rows = load_spec()
    c = folder / "council"
    if (c / "briefs").is_dir():
        shutil.rmtree(c / "briefs")  # generated; a stale brief from an older version must not linger
    for sub in ("briefs/rows", "briefs/specialists", "briefs/masters", "rows", "specialists", "masters"):
        (c / sub).mkdir(parents=True, exist_ok=True)
    for r in rows:
        (c / "briefs/rows" / f"QC{r['n']:02d}_{slug(r['sub_dimension'])}.md").write_text(row_brief(r), encoding="utf-8")
    (c / "briefs/rows_fixed").mkdir(parents=True, exist_ok=True)
    (c / "rows_fixed").mkdir(exist_ok=True)
    for r in rows:
        if r["n"] in FIXED_ROWS:
            (c / "briefs/rows_fixed" / f"QC{r['n']:02d}_{slug(r['sub_dimension'])}.md").write_text(
                row_brief(r, out=f"council/rows_fixed/QC{r['n']:02d}.verdict.json", preface=FIXED_PREFACE),
                encoding="utf-8")
    for k in SPECIALISTS:
        (c / "briefs/specialists" / f"{k}.md").write_text(specialist_brief(k), encoding="utf-8")
    for fam in FAMILIES:
        fr = [r for r in rows if r["family"] == fam]
        (c / "briefs/masters" / f"{fam}.md").write_text(master_brief(fam, fr), encoding="utf-8")
    (c / "CHIEF.md").write_text(chief_md(), encoding="utf-8")
    return c


def validate(v: dict, row: dict, folder: Path) -> list[str]:
    errs = []
    for k in ("row", "status", "score", "label", "justification", "evidence", "checked", "steelman"):
        if k not in v:
            errs.append(f"missing key '{k}'")
    if errs:
        return errs
    if v["status"] == "UNVERIFIED":
        if not str(v.get("needs_query", "")).strip():
            errs.append("UNVERIFIED without the query that would settle it")
        return errs
    allowed = {lab: int(s) for s, lab, _ in options(row)}
    try:
        score = int(v["score"])
    except (TypeError, ValueError):
        return [f"score '{v['score']}' is not a number"]
    label = v["label"].strip()
    if score == 5 and label in ("", None):
        pass
    elif label not in allowed:
        errs.append(f"label {label!r} is not one of row {row['n']}'s options")
    elif allowed[label] != score:
        errs.append(f"label {label!r} awards {allowed[label]}, not {score}")
    if score < 5:
        if not v["evidence"]:
            errs.append("scores below 5 with no evidence")
        if not str(v["steelman"]).strip():
            errs.append("scores below 5 with no steelman")
    if score == 5 and not v["checked"]:
        errs.append("a 5 with nothing listed as checked")
    if row["n"] == 1:
        rd = v.get("readings")
        got = {str(x.get("row", "")).strip(): x for x in rd} if isinstance(rd, list) else {}
        missing = [r for r in READINGS_ROWS if r not in got]
        if missing:
            errs.append(f"row 1 verdict lacks its readings table (rows {', '.join(missing)}): "
                        f"build Reading A and B per {UGT_GUIDE}")
        elif score == 5:
            open_rows = []
            for r in READINGS_ROWS:
                x = got[r]
                a, b = str(x.get("a", "")).strip(), str(x.get("b", "")).strip()
                if b and a != b and not str(x.get("killer", "")).strip():
                    open_rows.append(r)
            if open_rows == ["Contents"] and not single_figure_errors(v.get("single_figure")):
                pass
            elif open_rows == ["Contents"]:
                errs.append("row 1 scored 5 with an unkilled Contents difference: that is a 2 unless QC V17's "
                            "single-differing-figure exception holds, and its single_figure block is incomplete: "
                            + "; ".join(single_figure_errors(v.get("single_figure"))))
            else:
                errs.extend(f"row 1 scored 5, but its {r} readings differ with no killer: that is a 2"
                            for r in open_rows)
    errs.extend(bar_errors(v, row["n"]))
    for e in v["evidence"]:
        path = str(e).split()[0].rstrip(",:;")
        if ("/" in path or "." in path) and not cited_path_ok(path, folder):
            errs.append(f"cited path does not exist: {path}")
    return errs


def single_figure_errors(sf) -> list[str]:
    """What a row 1 verdict's single_figure block lacks for QC V17's narrow exception; empty when complete."""
    if not isinstance(sf, dict):
        return ["no single_figure block"]
    out = [f"single_figure.{k} is empty" for k in SINGLE_FIGURE_KEYS
           if k != "values" and not str(sf.get(k, "")).strip()]
    vals = sf.get("values")
    vals = [str(x).strip() for x in vals] if isinstance(vals, list) else []
    if len(vals) != 2 or not all(vals) or vals[0] == vals[1]:
        out.append("single_figure.values needs exactly two different values")
    return out


# Rows whose bar the scenario date, the baseline model or the Difficulty mode sets (QC V17 rows 15, 27,
# 28): a scored verdict must name what it scored against, so the wrong bar cannot pass silently.
SCENARIO_DATE = re.compile(r"October 1, 2025|Oct(ober)? 1,? 2025|2025-10-01|February 14, 2026|Feb(ruary)? 14,? 2026|"
                           r"2026-02-14")
MODEL = re.compile(r"Opus[ -]?(4\.8|5\.5)", re.I)
DIFFICULTY = re.compile(r"\b(Easy|Medium|Hard)\b", re.I)


def bar_errors(v: dict, n: int) -> list[str]:
    said = " ".join([str(v.get("justification", ""))] + [str(x) for x in v.get("checked", [])])
    errs = []
    if n == 15 and not SCENARIO_DATE.search(said):
        errs.append("row 15 does not name the task's scenario date (QC V17: October 1, 2025 07:00 or "
                    "February 14, 2026 00:00)")
    if n in (27, 28) and not MODEL.search(said):
        errs.append(f"row {n} does not name the baseline model (QC V17 sets the bar per model: Opus 4.8 or Opus 5.5)")
    if n == 28 and re.search(r"Opus[ -]?5\.5", said, re.I) and not DIFFICULTY.search(said):
        errs.append("row 28 does not name the Difficulty mode (QC V17 Opus 5.5 bars: Easy 90%, Medium 85%, "
                    "Hard 70%)")
    return errs


def cited_path_ok(path: str, folder: Path) -> bool:
    """A citation resolves if it names a file in the review folder or the repo, a file by its stem
    (round05/r05_2 for r05_2_<topic>.result.json), or a range of files in an existing folder
    (run1..run6.json, run1-6.json, run1,2,5.json)."""
    path = path.split("#")[0].split(":")[0]
    for base in (folder, REPO):
        p = base / path
        if p.exists():
            return True
        if p.parent.is_dir() and list(p.parent.glob(p.name + "*")):
            return True
        if p.parent.is_dir() and re.search(r"\.\.|\d-\d|\d,\d", p.name):
            return True
    return False


FAIL_VERDICTS = {"LEGIT", "JUDGE_ERROR", "OVERFIT", "UNGROUNDED", "ENV", "EXCLUDED"}
PASS_VERDICTS = {"CORRECT_PASS", "FALSE_PASS"}
TOLERANCE = re.compile(r"\(or similar\)|\bor similar\b|\bapproximately\b|\babout\b|\broughly\b|\bwhether\b|"
                       r"\bat least\b|\bany\b", re.I)
MATRIX_DIR = "council/fails"  # one shard per run: run<N>.json


def matrix_dir(layout: str) -> str:
    return f"{LAYOUTS[layout]['c']}/fails"


def parsed_verifier(folder: Path, raw: str = "evidence/verifier_baseline_raw.txt", layout: str = "review") -> dict:
    sys.path.insert(0, str(REPO))
    from tools import review_verify as rv  # noqa: E402
    rubrics = folder / LAYOUTS["task"]["rubrics"] if layout == "task" else rv.pick_rubrics(folder)
    return rv.analyse(rubrics, folder / raw, "baseline", [], 6)


def fails_build(folder: Path, raw: str = "evidence/verifier_baseline_raw.txt", layout: str = "review") -> Path:
    """One cell per completed run x criterion; existing verdicts are kept, so it can be rerun."""
    parsed = parsed_verifier(folder, raw, layout)
    rows = {r["n"]: r for r in parsed["rows"]}
    out = folder / matrix_dir(layout)
    old = {(c["run"], c["criterion"]): c for c in load_cells(folder, layout)}
    cells = []
    for run in parsed["runs"]:
        if run["run"] not in parsed["completed"]:
            continue
        failed = set(run["failed"])
        for n, r in sorted(rows.items()):
            prev = old.get((run["run"], n), {})
            cells.append({
                "run": run["run"], "criterion": n, "weight": r["weight"],
                "decision": "Fail" if n in failed else "Pass",
                "title": r["title"],
                "judge": run.get("judge", {}).get(str(n), ""),
                "verdict": prev.get("verdict", ""), "evidence": prev.get("evidence", ""),
                "note": prev.get("note", ""),
            })
    out.mkdir(parents=True, exist_ok=True)
    for run_n in sorted({c["run"] for c in cells}):
        shard = [c for c in cells if c["run"] == run_n]
        (out / f"run{run_n}.json").write_text(json.dumps(shard, indent=1, ensure_ascii=False) + "\n",
                                              encoding="utf-8")
    return out


def load_cells(folder: Path, layout: str = "review") -> list[dict]:
    d = folder / matrix_dir(layout)
    cells: list[dict] = []
    for f in sorted(d.glob("run*.json")) if d.is_dir() else []:
        cells += json.loads(f.read_text(encoding="utf-8"))
    return cells


def fails_check(folder: Path, layout: str = "review") -> tuple[list[str], list[str]]:
    """Problems that block the council, and the summary lines; writes <council>/fails_summary.md."""
    cells = load_cells(folder, layout)
    if not cells:
        return [f"no {matrix_dir(layout)}/run<N>.json: run `qc_council.py fails <folder>` and the FAILS specialists"], []
    problems = []
    by_crit: dict[int, list[dict]] = {}
    for c in cells:
        by_crit.setdefault(c["criterion"], []).append(c)
        v = c.get("verdict", "").strip()
        where = f"run {c['run']} criterion {c['criterion']}"
        if c["decision"] == "Fail":
            if v not in FAIL_VERDICTS:
                problems.append(f"fails audit: {where} (Fail) has no valid verdict ({v or 'empty'})")
            elif not c.get("evidence", "").strip():
                problems.append(f"fails audit: {where} is {v} with no evidence")
        elif v:
            if v not in PASS_VERDICTS:
                problems.append(f"fails audit: {where} (Pass) has verdict {v}, not CORRECT_PASS or FALSE_PASS")
            elif not c.get("evidence", "").strip():
                problems.append(f"fails audit: {where} is {v} with no evidence")
    for n, cs in sorted(by_crit.items()):
        passes = [c for c in cs if c["decision"] == "Pass"]
        if not passes:
            continue
        mixed = any(c["decision"] == "Fail" for c in cs)
        risky = bool(TOLERANCE.search(cs[0]["title"]))
        unchecked = [c["run"] for c in passes if not c.get("verdict", "").strip()]
        if (mixed or risky) and unchecked:
            why = "fails in other runs" if mixed else "carries a tolerance word"
            problems.append(f"fails audit: criterion {n} {why}, so every pass needs checking; "
                            f"unchecked run(s) {unchecked}")
        elif len(unchecked) == len(passes):
            problems.append(f"fails audit: criterion {n} has no pass checked for underfit")
    flips = sorted({(c["run"], c["criterion"]) for c in cells
                    if c.get("verdict") in ("JUDGE_ERROR", "FALSE_PASS")})
    drops = sorted({c["criterion"] for c in cells if c.get("verdict") in ("OVERFIT", "UNGROUNDED", "ENV")})
    counts: dict[str, int] = {}
    for c in cells:
        if c.get("verdict"):
            counts[c["verdict"]] = counts.get(c["verdict"], 0) + 1
    n_fail = sum(1 for c in cells if c["decision"] == "Fail")
    cmd = "python3 tools/review_verify.py <folder> --difficulty <mode> (or --qc v2)" + \
          "".join(f" --drop {d}" for d in drops) + \
          "".join(f" --flip {r}:{n}" for r, n in flips)
    lines = ["# Verifier-fails audit summary", "",
             f"Fail cells: {n_fail}; verdicts: " + (", ".join(f"{k} {v}" for k, v in sorted(counts.items())) or "none"),
             f"--flip (judge errors and false passes): {' '.join(f'{r}:{n}' for r, n in flips) or 'none'}",
             f"--drop (overfit, ungrounded, environment): {' '.join(map(str, drops)) or 'none'}",
             f"Command: {cmd}", "",
             "Criteria with a rubric finding (row 20 must account for each):"]
    for n, cs in sorted(by_crit.items()):
        found = sorted({c["verdict"] for c in cs if c.get("verdict") in ("OVERFIT", "UNGROUNDED", "ENV", "FALSE_PASS")})
        if found:
            lines.append(f"- criterion {n}: {', '.join(found)} (runs "
                         f"{', '.join(str(c['run']) for c in cs if c.get('verdict') in found)})")
    if len(lines) and lines[-1].startswith("Criteria with"):
        lines.append("- none")
    (folder / LAYOUTS[layout]["c"] / "fails_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return problems, lines


def collect(folder: Path) -> int:
    rows = {r["n"]: r for r in load_spec()}
    c = folder / "council"
    problems, unverified, scores = [], [], {}
    fail_problems, fail_lines = fails_check(folder)
    problems += fail_problems
    for n, row in rows.items():
        f = c / "rows" / f"QC{n:02d}.verdict.json"
        if not f.exists():
            problems.append(f"row {n}: no verdict file")
            continue
        try:
            v = json.loads(f.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            problems.append(f"row {n}: not JSON ({exc})")
            continue
        for e in validate(v, row, folder):
            problems.append(f"row {n}: {e}")
        if v.get("status") == "UNVERIFIED":
            unverified.append((n, v.get("needs_query", "")))
        elif "score" in v:
            try:
                scores[n] = (int(v["score"]), v.get("label", ""))
            except (TypeError, ValueError):
                pass
    problems += watch_check(folder, "review")
    fixes = review_fix_artifacts(folder)
    warnings: list[str] = []
    # OC-55: the readings file is optional; checked only where it exists, and a stale one only warns.
    if (folder / READINGS["review"]["out"]).is_file():
        problems += [f"readings: {p}" for p in readings_gate(folder, "review", warnings)]
    if fixes:
        newest = max(p.stat().st_mtime for p in fixes)
        for n in FIXED_ROWS:
            f = c / "rows_fixed" / f"QC{n:02d}.verdict.json"
            if not f.exists():
                warnings.append(f"fixed row {n}: the review changed the prompt or seed and no fresh row {n} "
                                f"verdict is on file (optional under OC-55; briefs in council/briefs/rows_fixed/)")
                continue
            if f.stat().st_mtime < newest:
                warnings.append(f"fixed row {n}: verdict predates the latest prompt or seed fix (optional "
                                "under OC-55)")
            try:
                fv = json.loads(f.read_text(encoding="utf-8"))
            except json.JSONDecodeError as exc:
                problems.append(f"fixed row {n}: not JSON ({exc})")
                continue
            problems += [f"fixed row {n}: {e}" for e in validate(fv, rows[n], folder)]
            if fv.get("status") != "SCORED" or str(fv.get("score")) != "5":
                problems.append(f"fixed row {n}: scores {fv.get('score')} on the fixed task; the fix is not done")
    missing_masters = [f for f in FAMILIES if not (c / "masters" / f"{f}.md").exists()]
    lines = ["# QC council roll-up", "", "| Row | Sub-dimension | Score | Label |", "|---|---|---|---|"]
    for n, row in rows.items():
        s, lab = scores.get(n, ("-", ""))
        lines.append(f"| {n} | {row['sub_dimension']} | {s} | {lab} |")
    lowest = min((s for s, _ in scores.values()), default=None)
    at = [n for n, (s, _) in scores.items() if s == lowest]
    lines += ["", f"Lowest: {lowest} at row(s) {', '.join(map(str, at)) or '-'}",
              f"Unverified: {', '.join(str(n) for n, _ in unverified) or 'none'}",
              f"Section masters missing: {', '.join(missing_masters) or 'none'}"]
    lines += [""] + fail_lines
    (c / "rollup.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    for n, q in unverified:
        print(f"UNVERIFIED row {n}: {q}")
    for w in warnings:
        print(f"WARNING  {w if w.startswith('fixed row') else 'readings: ' + w}")
    for p in problems:
        print(f"PROBLEM  {p}")
    ok = not problems and not unverified and not missing_masters
    print("COUNCIL COMPLETE" if ok else "COUNCIL INCOMPLETE  fix the problems above, or settle the UNVERIFIED rows")
    return 0 if ok else 1


def _quiet(fn, *args, **kwargs) -> tuple[int, str]:
    """Run a printing function and return its result with what it printed (self-test use)."""
    import contextlib
    import io
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = fn(*args, **kwargs)
    return rc, buf.getvalue()


def self_test() -> int:
    bad = []
    rows = load_spec()
    if len(rows) != 30 or set(ROW_CHECKS) != {r["n"] for r in rows}:
        bad.append("ROW_CHECKS does not cover exactly the spec's 30 rows")
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture = REPO / "tools" / "fixtures" / "review_smoke"
        shutil.copy(fixture / "rubrics.json", folder / AUTHOR["rubrics"])
        (folder / "evidence").mkdir()
        shutil.copy(fixture / "verifier_raw.txt", folder / "evidence" / "verifier_baseline_raw.txt")
        c = build(folder)
        fails_build(folder)
        cells = load_cells(folder)
        if len(cells) != 24 or sum(1 for x in cells if x["decision"] == "Fail") != 7:
            bad.append("fails matrix: expected 24 cells with 7 Fail on the fixture")
        if not any("no valid verdict" in p for p in fails_check(folder)[0]):
            bad.append("fails gate should block on unclassified Fail cells")
        # Fixture fails: 2:1 3:2 4:1 4:2 5:4 6:2 6:4. Run 6's criterion 2 is a judge error, run 5's
        # criterion 4 is overfit, run 1's criterion 3 a false pass; the rest legit or correct.
        special = {(6, 2): "JUDGE_ERROR", (5, 4): "OVERFIT", (1, 3): "FALSE_PASS"}
        for x in cells:
            v = special.get((x["run"], x["criterion"]))
            if v is None:
                v = "LEGIT" if x["decision"] == "Fail" else ("CORRECT_PASS" if x["criterion"] != 3 or x["run"] == 2 else "")
            x["verdict"], x["evidence"] = v, ("run doc text" if v else "")
        for run_n in range(1, 7):
            (folder / MATRIX_DIR / f"run{run_n}.json").write_text(
                json.dumps([x for x in cells if x["run"] == run_n]), encoding="utf-8")
        fp, fl = fails_check(folder)
        if fp:
            bad.append(f"fails gate should pass once classified: {fp}")
        summary = "\n".join(fl)
        if "--flip (judge errors and false passes): 1:3 6:2" not in summary or "--drop (overfit, ungrounded, environment): 4" not in summary:
            bad.append(f"derived flip/drop lists wrong:\n{summary}")
        if len(list((c / "briefs/rows").glob("QC*.md"))) != 30:
            bad.append("build did not write 30 row briefs")
        b1 = next((c / "briefs/rows").glob("QC01_*.md")).read_text(encoding="utf-8")
        if "[Fail - Multiple Valid Answers]" not in b1 or "council/rows/QC01.verdict.json" not in b1:
            bad.append("row 1 brief lacks its option label or output path")
        if collect(folder) != 1:
            bad.append("collect on an empty council should be INCOMPLETE")
        for r in rows:
            v = {"row": r["n"], "status": "SCORED", "score": 5, "label": "",
                 "justification": FIXTURE_BARS.get(r["n"], "No issues."),
                 "evidence": [], "checked": ["read the row's inputs"], "steelman": "", "eval_agreed": "yes",
                 "needs_query": ""}
            if r["n"] == 21:
                v.update(score=4, label="[Non-Fail - Minor Criteria Weight Disagreement]",
                         evidence=[AUTHOR["rubrics"] + " criterion 3"], steelman="weight 3 defensible; it is a lookup")
            if r["n"] == 1:
                v["readings"] = [{"row": x, "a": "same", "b": "same", "killer": ""} for x in READINGS_ROWS]
            (c / "rows" / f"QC{r['n']:02d}.verdict.json").write_text(json.dumps(v), encoding="utf-8")
        for fam in FAMILIES:
            (c / "masters" / f"{fam}.md").write_text("upheld", encoding="utf-8")
        if collect(folder) != 0:
            bad.append("collect on a complete, valid council should pass")
        if "Lowest: 4 at row(s) 21" not in (c / "rollup.md").read_text(encoding="utf-8"):
            bad.append("roll-up did not find the lowest score at row 21")
        if not (c / "briefs/specialists/SYNTH.md").exists():
            bad.append("build should write the SYNTH specialist brief")
        b1 = next((c / "briefs/rows").glob("QC01_*.md")).read_text(encoding="utf-8")
        if UGT_GUIDE not in b1 or '"readings"' not in b1 or "{readings}" in b1:
            bad.append("row 1 brief should cite the guide, ask for the readings field and resolve {readings}")
        b17 = next((c / "briefs/rows").glob("QC17_*.md")).read_text(encoding="utf-8")
        if "fails on presence" not in b17 or "Calibrate severity" in b17:
            bad.append("row 17 brief should replace the grader-impact severity test with 'fails on presence'")
        r1 = rows[0]
        v1 = json.loads((c / "rows" / "QC01.verdict.json").read_text(encoding="utf-8"))
        no_tab = dict(v1)
        no_tab.pop("readings")
        if not any("readings table" in e for e in validate(no_tab, r1, folder)):
            bad.append("a row 1 verdict without its readings table should be rejected")
        fork = dict(v1, readings=[{"row": x, "a": "A", "b": "B" if x == "Contents" else "A", "killer": ""}
                                  for x in READINGS_ROWS])
        if not any("single-differing-figure" in e for e in validate(fork, r1, folder)):
            bad.append("a row 1 five with an unkilled Contents difference and no single_figure block should be rejected")
        figure = {"figure": "October completion rate", "values": ["32.8%", "28.5%"],
                  "visible": "msg 101 in #ua-weekly; Doc d-7 row 4", "unranked": "same week, same owner, no ruling",
                  "same_decision_and_writes": "the same pause decision and the same one Slack post either way"}
        if validate(dict(fork, single_figure=figure), r1, folder):
            bad.append(f"a row 1 five under QC V17's single-figure exception should pass: "
                       f"{validate(dict(fork, single_figure=figure), r1, folder)}")
        if not any("two different values" in e for e in
                   validate(dict(fork, single_figure=dict(figure, values=["32.8%"])), r1, folder)):
            bad.append("a single_figure block with one value should be rejected")
        wide = dict(v1, single_figure=figure, readings=[
            {"row": x, "a": "A", "b": "B" if x in ("Contents", "Writes") else "A", "killer": ""} for x in READINGS_ROWS])
        if not any("Writes readings differ with no killer" in e for e in validate(wide, r1, folder)):
            bad.append("the single-figure exception should never cover an unkilled Writes difference")
        for n, text, want in ((15, "No issues.", "scenario date"), (27, "No issues.", "baseline model"),
                              (28, "Opus 5.5: mean 80%.", "Difficulty mode"),
                              (28, "Opus 4.8: mean 70%, under 75%.", "")):
            got = validate(dict(v1, row=n, justification=text, readings=None), rows[n - 1], folder)
            if want and not any(want in e for e in got):
                bad.append(f"row {n} verdict {text!r} should be rejected for not naming its {want}: {got}")
            if not want and got:
                bad.append(f"row {n} verdict {text!r} names the model, and Opus 4.8 needs no difficulty: {got}")
        (c / "specialists" / "GT.md").write_text(
            "summary\n## Watch\nWATCH C32 | msg 123 | OPEN | does any Slack post say NZ went live\n", encoding="utf-8")
        if collect(folder) != 1:
            bad.append("an OPEN watch line in a specialist report should block collect")
        (c / "specialists" / "GT.md").write_text(
            "summary\n## Watch\nWATCH C32 | msg 123 | SETTLED queries/p1.result.json | checked\n", encoding="utf-8")
        if collect(folder) != 0:
            bad.append("a SETTLED watch line should not block collect")
        (folder / "queries").mkdir()
        (folder / "queries" / "p9.result.json").write_text("", encoding="utf-8")
        if collect(folder) != 1:
            bad.append("an empty saved query result should block collect")
        (folder / "queries" / "p9.result.json").unlink()
        fixdir = folder / "evidence" / "ours" / "fix"
        fixdir.mkdir(parents=True)
        for name in ("rubrics_fixed.json", "oracle_events_fixed.txt", "build_rubric_v9.py", "notes.md"):
            (fixdir / name).write_text("x\n", encoding="utf-8")
        if review_fix_artifacts(folder):
            bad.append(f"rubric, OE, notes and build-script edits are not a prompt or seed fix (OC-51): "
                       f"{review_fix_artifacts(folder)}")
        rc, said = _quiet(collect, folder)
        if rc != 0 or "fixed row" in said:
            bad.append("a rubric-only fix should neither block collect nor ask for fixed rows 1 and 17")
        (fixdir / "prompt_fixed.txt").write_text("fixed\n", encoding="utf-8")
        if review_fix_artifacts(folder) != [folder / FIXED_PROMPT]:
            bad.append("the fixed prompt should count as a prompt fix")
        rc, said = _quiet(collect, folder)
        if rc != 0 or "WARNING  fixed row 1" not in said:
            bad.append("a review fix with no fixed row 1 and 17 verdicts should warn, not block (OC-55)")
        if not list((c / "briefs/rows_fixed").glob("QC01_*.md")):
            bad.append("build should write the fixed-task row 1 brief")
        for n in FIXED_ROWS:
            fv = json.loads((c / "rows" / f"QC{n:02d}.verdict.json").read_text(encoding="utf-8"))
            (c / "rows_fixed" / f"QC{n:02d}.verdict.json").write_text(json.dumps(fv), encoding="utf-8")
        rc, said = _quiet(collect, folder)
        if rc != 0 or "readings" in said:
            bad.append("a fixed prompt with no readings file should pass collect without a readings line (OC-55)")
        f17 = c / "rows_fixed" / "QC17.verdict.json"
        good17 = f17.read_text(encoding="utf-8")
        f17.write_text(json.dumps(dict(json.loads(good17), score=2, label=next(
            lab for s, lab, _ in options(rows[16]) if s == "2"), evidence=[FIXED_PROMPT],
            steelman="the author would call it cosmetic")), encoding="utf-8")
        if collect(folder) != 1:
            bad.append("a fixed row 17 verdict that exists and scores 2 should still block collect")
        f17.write_text(good17, encoding="utf-8")
        rb = build_readings(folder, "review")
        if not all((rb / f).exists() for f in ("READER_B.md", "JUDGE.md", "CHIEF.md")):
            bad.append("readings should write READER_B.md, JUDGE.md and CHIEF.md")
        rbt = (rb / "READER_B.md").read_text(encoding="utf-8")
        if FIXED_PROMPT not in rbt or "14_fix_design.md" not in rbt or UGT_GUIDE not in rbt:
            bad.append("the review reader B brief should name the fixed prompt, the guide and the excluded design")
        out = folder / READINGS["review"]["out"]
        (folder / READINGS["review"]["reader_out"]).write_text("x\n", encoding="utf-8")
        out.write_text(f"| 1 | Contents | a | b | quote | KILLED |\nprompt-sha256: {sha(folder / FIXED_PROMPT)}\n",
                       encoding="utf-8")
        if collect(folder) != 0:
            bad.append("fresh fixed rows at 5 and a current readings file (no seed line, no seed file) "
                       "should let collect pass")
        if readings_seed(folder, "review") != folder / AUTHOR["seed"]:
            bad.append("a review with no fix seed should take 3_author_seed.sql as its seed")
        (folder / FIX_SEED).write_text("BEGIN; INSERT INTO t VALUES (1); COMMIT;\n", encoding="utf-8")
        if readings_seed(folder, "review") != folder / FIX_SEED:
            bad.append("a review with only 13_fix_seed.sql should take it as its seed")
        inj = folder / FIXED["seed"]
        inj.write_text("-- the author's seed\nBEGIN; INSERT INTO t VALUES (1); COMMIT;\n", encoding="utf-8")
        if readings_seed(folder, "review") != inj:
            bad.append("a review's combined injection.sql should be its seed, as the fixed prompt is its prompt")
        if not any(p.startswith("STALE-UNKNOWN") for p in readings_check(folder, "review")):
            bad.append("a readings file with no seed line should be STALE-UNKNOWN once a seed file exists")
        rb = build_readings(folder, "review")
        if f"seed-sha256: <sha256 of {FIXED['seed']}>" not in (rb / "JUDGE.md").read_text(encoding="utf-8") \
                or sha(inj) not in (rb / "CHIEF.md").read_text(encoding="utf-8"):
            bad.append("the review judge brief should ask for injection.sql's digest and CHIEF.md record it")
        out.write_text(f"| 1 | Contents | a | b | quote | KILLED |\nprompt-sha256: {sha(folder / FIXED_PROMPT)}\n"
                       f"seed-sha256: {sha(inj)}\n", encoding="utf-8")
        if readings_check(folder, "review"):
            bad.append(f"a readings file current on both digests should pass: {readings_check(folder, 'review')}")
        out.write_text(f"| 1 | Contents | a | b | none | OPEN |\nprompt-sha256: {sha(folder / FIXED_PROMPT)}\n"
                       f"seed-sha256: {sha(inj)}\n", encoding="utf-8")
        if _quiet(collect, folder)[0] != 1:
            bad.append("a current readings file with an OPEN row should still block collect")
        inj.write_text(inj.read_text(encoding="utf-8") + "BEGIN; DELETE FROM t; COMMIT;\n", encoding="utf-8")
        if not any("different seed" in p for p in readings_check(folder, "review")):
            bad.append("a seed edit after the readings round should make the file STALE")
        rc, said = _quiet(collect, folder)
        if rc != 0 or "WARNING  readings: STALE" not in said or "PROBLEM" in said:
            bad.append("a stale readings file (OPEN row included) should be a WARNING, not a PROBLEM (OC-55)")
        build_readings(folder, "review")
        if not (out.with_name("6_ugt_readings_round2.md")).exists() or out.exists():
            bad.append("a new readings round should keep the previous files as _round1, _round2")
        bogus = {"row": 1, "status": "SCORED", "score": 3, "label": "[Fail - Multiple Valid Answers]",
                 "justification": "x", "evidence": [], "checked": [], "steelman": ""}
        errs = validate(bogus, rows[0], folder)
        if not any("awards 2, not 3" in e for e in errs) or not any("no evidence" in e for e in errs):
            bad.append(f"validate missed a wrong score or missing evidence: {errs}")
    bad += self_test_task()
    print()
    for b in bad:
        print(f"SELF-TEST FAIL  {b}")
    if bad:
        return 1
    print("SELF-TEST PASS  30 row briefs from the spec, specialist and master briefs, the fails matrix "
          "(cells, gate, derived --flip/--drop), roll-up and lowest score, and verdict validation "
          "(wrong label score, missing evidence, row 1 readings and killers, QC V17's single-figure "
          "exception, rows 15, 27 and 28 naming their date, model and difficulty) all behave; open watch "
          "lines, empty query results and a fixed row 1 or 17 below 5 block collect, while missing fixed "
          "rows, a missing readings file and a stale one only warn (OC-55), and a rubric, OE or notes "
          "edit is not a prompt or seed fix (OC-51); the task-folder QC gate (stage briefs, freshness, "
          "staleness on an edited artifact or seed but not on an OE edit for rubrics, dispositions, a 2 "
          "never written off, an OPEN row in a current readings file, STALE on either edit, STALE-UNKNOWN "
          "with no seed line, --stage all on rubrics and verifier only, --with-optional adding the rest) "
          "behaves, and so does a review's seed resolution.")
    return 0


# Scored-verdict justifications that name what QC V17 rows 15, 27 and 28 score against (bar_errors).
FIXTURE_BARS = {
    15: "Scenario date February 14, 2026 00:00 (the assignment's universe date); nothing in the prompt is later.",
    27: "Opus 5.5 baselines: 2 of 6 perfect, at most 3 allowed.",
    28: "Opus 5.5, Medium: adjusted mean 71.0%, under the 85% bar.",
}


def self_test_task() -> list[str]:
    """The authoring QC gate on a task-layout folder: stage build, freshness, staleness, dispositions."""
    import os
    import time
    bad = []
    fixture = REPO / "tools" / "fixtures" / "review_smoke"
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        shutil.copy(fixture / "rubrics.json", t / "9_rubrics.json")
        for f, body in (("6_prompt.txt", "a prompt\n"), ("8_oracle_events.txt", "OE 1\n"), ("5_seed.sql", "BEGIN; COMMIT;\n")):
            (t / f).write_text(body, encoding="utf-8")
        (t / "evidence" / "verifier").mkdir(parents=True)
        shutil.copy(fixture / "verifier_raw.txt", t / "evidence" / "verifier" / "verifier_page.txt")
        if detect_layout(t) != "task":
            bad.append("a folder with 9_rubrics.json and 6_prompt.txt should be detected as a task")
        sb = build_stage(t, "rubrics")
        if len(list((sb / "rows").glob("QC*.md"))) != 6:
            bad.append("rubrics stage should brief rows 20, 21, 23, 24, 25, 26")
        b20 = next((sb / "rows").glob("QC20_*.md")).read_text(encoding="utf-8")
        if "qc/rows/QC20.verdict.json" not in b20 or "9_rubrics.json" not in b20 or "council/" in b20:
            bad.append("task row brief should cite qc/ and 9_rubrics.json, never council/")
        if not (sb / "specialists" / "REDTEAM.md").exists():
            bad.append("rubrics stage should brief the red team")
        if collect_stage(t, "rubrics", quiet=True) != 1:
            bad.append("an unscored stage should FAIL")
        time.sleep(0.01)
        c = t / "qc"

        def write_rows(scores: dict) -> None:
            for n in STAGES["rubrics"]["rows"]:
                s = scores.get(n, 5)
                lab = {4: "[Non-Fail - Minor Criteria Weight Disagreement]",
                       2: "[Fail - 15%+ Moderate Rubric Errors]"}.get(s, "")
                v = {"row": n, "status": "SCORED", "score": s, "label": lab, "justification": "x",
                     "evidence": ["9_rubrics.json criterion 1"] if s < 5 else [], "checked": ["read it"],
                     "steelman": "the author would say so" if s < 5 else "", "eval_agreed": "yes", "needs_query": ""}
                (c / "rows" / f"QC{n:02d}.verdict.json").write_text(json.dumps(v), encoding="utf-8")
            for k in ("COVERAGE", "FACTS", "GT", "REDTEAM"):
                (c / "specialists" / f"{k}.md").write_text("done", encoding="utf-8")
            (c / "masters" / "rubrics.md").write_text("upheld", encoding="utf-8")

        write_rows({})
        if collect_stage(t, "rubrics", quiet=True) != 0:
            bad.append("a fresh, all-5 rubrics stage should PASS")
        write_rows({21: 4})
        if collect_stage(t, "rubrics", quiet=True) != 1:
            bad.append("a 4 with no disposition should FAIL")
        (c / "dispositions.md").write_text("row 21: one weight is a judgement call both ways; kept at 3\n", encoding="utf-8")
        if collect_stage(t, "rubrics", quiet=True) != 0:
            bad.append("a 4 with a disposition should PASS")
        write_rows({20: 2})
        (c / "dispositions.md").write_text("row 20: trying to write off a failing row here\n", encoding="utf-8")
        if collect_stage(t, "rubrics", quiet=True) != 1:
            bad.append("a 2 must FAIL even with a disposition")
        write_rows({})
        (t / "9_rubrics.json").write_text((t / "9_rubrics.json").read_text(encoding="utf-8") + " ", encoding="utf-8")
        if collect_stage(t, "rubrics", quiet=True) != 1:
            bad.append("editing 9_rubrics.json after the build should make the stage STALE")
        build_stage(t, "rubrics")
        old = time.time() - 3600
        os.utime(c / "rows" / "QC20.verdict.json", (old, old))
        if collect_stage(t, "rubrics", quiet=True) != 1:
            bad.append("a verdict older than the build should FAIL")
        build_stage(t, "rubrics")
        time.sleep(0.01)
        write_rows({})
        if collect_stage(t, "rubrics", quiet=True) != 0:
            bad.append("a rebuilt, freshly scored rubrics stage should PASS")
        (t / "8_oracle_events.txt").write_text("OE 1\nOE 2\n", encoding="utf-8")
        (t / "6_ugt_readings.md").write_text("a readings round written after the build\n", encoding="utf-8")
        if collect_stage(t, "rubrics", quiet=True) != 0:
            bad.append("an Oracle Events edit or a new readings file should not stale the rubrics stage")
        (t / "6_ugt_readings.md").unlink()
        (t / "5_seed.sql").write_text("BEGIN; INSERT INTO t VALUES (1); COMMIT;\n", encoding="utf-8")
        if collect_stage(t, "rubrics", quiet=True) != 1:
            bad.append("editing 5_seed.sql after the build should make the rubrics stage STALE")
        if not any("no 6_ugt_readings.md" in p for p in readings_check(t)):
            bad.append("readings_check should report a missing 6_ugt_readings.md")
        warned = []
        if readings_gate(t, "task", warned) or not any("optional" in w for w in warned):
            bad.append("a missing readings file should only warn under OC-55")
        if readings_strict(t, "task", quiet=True) != 1:
            bad.append("readings --check should FAIL with no readings file (OC-70)")
        tb = build_readings(t, "task")
        tbt = (tb / "READER_B.md").read_text(encoding="utf-8")
        if "6_prompt.txt" not in tbt or "3_design.md" not in tbt or "6_ugt_reader_b.md" not in tbt:
            bad.append("the task reader B brief should name the prompt, exclude the design and name its output")
        if "seed-sha256: <sha256 of 5_seed.sql>" not in (tb / "JUDGE.md").read_text(encoding="utf-8"):
            bad.append("the task judge brief should ask for the digest of 5_seed.sql")

        def judged(*kinds: str, ruling: str = "KILLED") -> str:
            return (f"| Row | A | B | Killer | Ruling |\n|---|---|---|---|---|\n| Contents | x | y | z | {ruling} |\n"
                    + "".join(f"{k}-sha256: {sha(t / LAYOUTS['task'][k])}\n" for k in kinds))

        (t / "6_ugt_readings.md").write_text(judged("prompt", "seed"), encoding="utf-8")
        if readings_check(t):
            bad.append(f"a current readings file with every row KILLED should pass: {readings_check(t)}")
        if readings_strict(t, "task", quiet=True) != 0:
            bad.append("readings --check should PASS on a current file with every row KILLED (OC-70)")
        (t / "5_seed.sql").write_text("BEGIN; INSERT INTO t VALUES (2); COMMIT;\n", encoding="utf-8")
        if not any("different seed" in p for p in readings_check(t)):
            bad.append("editing the seed should make the readings file STALE")
        if readings_strict(t, "task", quiet=True) != 1:
            bad.append("readings --check should FAIL on a STALE readings file (OC-70)")
        (t / "6_ugt_readings.md").write_text(judged("prompt"), encoding="utf-8")
        if not any(p.startswith("STALE-UNKNOWN") for p in readings_check(t)):
            bad.append("a readings file with no seed line should be STALE-UNKNOWN while 5_seed.sql exists")
        seed_body = (t / "5_seed.sql").read_text(encoding="utf-8")
        (t / "5_seed.sql").unlink()
        warned: list[str] = []
        if readings_check(t, "task", warned) or not any(w.startswith("STALE-UNKNOWN") for w in warned):
            bad.append("with no seed file yet, a readings file with no seed line should only warn")
        (t / "5_seed.sql").write_text(seed_body, encoding="utf-8")
        (t / "6_ugt_readings.md").write_text(judged("prompt", "seed"), encoding="utf-8")
        (t / "6_prompt.txt").write_text("an edited prompt\n", encoding="utf-8")
        if not any("STALE" in p for p in readings_check(t)):
            bad.append("editing the prompt should make the readings file STALE")
        warned = []
        if readings_gate(t, "task", warned) or not any(w.startswith("STALE") for w in warned):
            bad.append("a stale readings file should only warn under OC-55")
        (t / "6_ugt_readings.md").write_text(judged("prompt", "seed", ruling="OPEN"), encoding="utf-8")
        if not any("OPEN row" in p for p in readings_check(t)):
            bad.append("an OPEN row in the readings file should block the prompt gate")
        if not any("OPEN row" in p for p in readings_gate(t, "task", [])):
            bad.append("an OPEN row in a current readings file should still block under OC-55")
        if "before the first `/rubric`" not in chief_task_md("rubrics"):
            bad.append("the rubrics CHIEF should run the gate before the first /rubric (AGENTS.md §3)")
        vb = build_stage(t, "verifier", "evidence/verifier/verifier_page.txt")
        if len(load_cells(t, "task")) != 24 or not (vb / "CHIEF.md").exists():
            bad.append("verifier stage should write the 24-cell fails matrix under qc/fails/")
        rc, said = _quiet(collect_all, t)
        if rc != 1:
            bad.append("collect --stage all should FAIL while stages are unbuilt or unscored")
        if "QC GATE universe" in said or "QC GATE rubrics" not in said or "QC GATE verifier" not in said:
            bad.append(f"collect --stage all should check only {GATED} (OC-55):\n{said}")
        # Score the gated stages, leave universe, prompt and oe unbuilt: --stage all passes, and
        # --with-optional fails on the optional stages.
        build_stage(t, "rubrics")
        time.sleep(0.01)
        for shard in sorted((c / "fails").glob("run*.json")):
            cells = json.loads(shard.read_text(encoding="utf-8"))
            for x in cells:
                x["verdict"] = "LEGIT" if x["decision"] == "Fail" else "CORRECT_PASS"
                x["evidence"] = "run doc text"
            shard.write_text(json.dumps(cells), encoding="utf-8")
        for n in sorted(set(STAGES["rubrics"]["rows"]) | set(STAGES["verifier"]["rows"])):
            v = {"row": n, "status": "SCORED", "score": 5, "label": "", "justification": FIXTURE_BARS.get(n, "x"),
                 "evidence": [], "checked": ["read it"], "steelman": "", "eval_agreed": "yes", "needs_query": ""}
            (c / "rows" / f"QC{n:02d}.verdict.json").write_text(json.dumps(v), encoding="utf-8")
        for k in ("COVERAGE", "FACTS", "GT", "REDTEAM", "FAILS", "AF"):
            (c / "specialists" / f"{k}.md").write_text("done", encoding="utf-8")
        for fam in FAMILIES:
            (c / "masters" / f"{fam}.md").write_text("upheld", encoding="utf-8")
        rc, said = _quiet(collect_all, t)
        if rc != 0:
            bad.append(f"collect --stage all should PASS on scored rubrics and verifier stages alone:\n{said}")
        rc, said = _quiet(collect_all, t, with_optional=True)
        if rc != 1 or "QC GATE universe: FAIL" not in said:
            bad.append("collect --stage all --with-optional should also check universe, prompt and oe")
    return bad


def main() -> int:
    ap = argparse.ArgumentParser(description="Build or collect the QC council for a review, or the "
                                             "stage-by-stage QC gate for our own task (task/).")
    ap.add_argument("--self-test", action="store_true")
    sub = ap.add_subparsers(dest="cmd")
    rp = sub.add_parser("readings", help="write the reader B and judge briefs for one round of the "
                                         "readings test (docs/AUTHORING.md 3.3), keeping earlier rounds")
    rp.add_argument("folder", nargs="?", default="review")
    rp.add_argument("--check", action="store_true",
                    help="write nothing; the V3 gate before /prompt (OC-70): PASS only for a current readings "
                         "file with no OPEN row")
    for name in ("build", "fails", "collect"):
        p = sub.add_parser(name)
        p.add_argument("folder", nargs="?", default="review")
        if name in ("build", "collect"):
            p.add_argument("--stage", choices=list(STAGES) + (["all"] if name == "collect" else []),
                           help="task folder only: the authoring stage to build or gate (V3: `--stage "
                                f"rubrics` only, OC-70; collect --stage all is the V2 set {', '.join(GATED)}, OC-55)")
        if name == "collect":
            p.add_argument("--with-optional", action="store_true",
                           help="with --stage all: also check the optional stages "
                                f"({', '.join(s for s in STAGES if s not in GATED)})")
        if name in ("fails", "build"):
            p.add_argument("--raw", default=None,
                           help="verifier page, relative to the folder (review default "
                                "evidence/verifier_baseline_raw.txt; required for the task verifier "
                                "stage). A re-grade after rubric edits: move the old shards aside "
                                "first, since cells are matched by run and criterion number")
    args = ap.parse_args()
    if args.self_test:
        return self_test()
    if not args.cmd:
        ap.print_help()
        return 2
    folder = Path(args.folder)
    if not folder.is_dir():
        folder = REPO / args.folder
    if not folder.is_dir():
        raise SystemExit(f"qc_council: no such folder: {args.folder}")
    layout = detect_layout(folder)
    if args.cmd == "readings":
        if args.check:
            return readings_strict(folder, layout)
        b = build_readings(folder, layout)
        print(f"wrote {b.relative_to(REPO) if b.is_relative_to(REPO) else b}: READER_B.md, JUDGE.md, "
              f"CHIEF.md for the {layout} layout; earlier rounds kept as *_round<N>.md. Follow its CHIEF.md")
        return 0
    if layout == "task":
        if args.cmd == "fails":
            raise SystemExit("qc_council: on a task folder the fails matrix is part of "
                             "`build task --stage verifier --raw <page>`")
        if not args.stage:
            raise SystemExit(f"qc_council: {folder.name} is a task folder: give --stage "
                             f"({', '.join(STAGES)}{', all' if args.cmd == 'collect' else ''})")
        if args.cmd == "build":
            sb = build_stage(folder, args.stage, args.raw)
            print(f"wrote {sb.relative_to(REPO) if sb.is_relative_to(REPO) else sb}: stage "
                  f"{args.stage}, rows {', '.join(map(str, STAGES[args.stage]['rows']))}; follow its CHIEF.md")
            return 0
        if args.stage == "all":
            return collect_all(folder, getattr(args, "with_optional", False))
        return collect_stage(folder, args.stage)
    if getattr(args, "stage", None):
        raise SystemExit("qc_council: --stage is for a task folder; a review builds every row at once")
    if args.cmd == "build":
        c = build(folder)
        print(f"wrote {c.relative_to(REPO) if c.is_relative_to(REPO) else c}: 30 row briefs, "
              f"{len(SPECIALISTS)} specialist briefs, {len(FAMILIES)} master briefs, CHIEF.md")
        return 0
    if args.cmd == "fails":
        out = fails_build(folder, args.raw or "evidence/verifier_baseline_raw.txt")
        cells = load_cells(folder)
        n_fail = sum(1 for c in cells if c["decision"] == "Fail")
        print(f"wrote {out.relative_to(REPO) if out.is_relative_to(REPO) else out}: {len(cells)} cells in "
              f"{len(list(out.glob('run*.json')))} run shards, {n_fail} Fail; existing verdicts kept. "
              "Next: one FAILS specialist per run shard.")
        return 0
    return collect(folder)


if __name__ == "__main__":
    sys.exit(main())
