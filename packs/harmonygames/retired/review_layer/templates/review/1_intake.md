# 1_intake: what we were handed

Filled once, at R0, before any check. This is the record of what the task said when we picked it
up, so a later disagreement about whether we changed something has an answer.

## Task

| Field | Value |
|---|---|
| Review id | {{REVIEW_ID}} |
| Folder | `{{REVIEW_DIR}}` |
| Platform task id / link | |
| Author | |
| Date picked up | {{DATE}} |

## Assignment (Form A in `6_author_forms.txt`)

| Axis | Value |
|---|---|
| Business function | |
| Competency | |
| Task skill | |
| Persona | |
| Task type and tier | Normal 50–100 / Long-Horizon 100–500+ calls |

## Persona (Form B)

Every field as the author selected it. R3 checks each one against the roster row in the Explorer;
a persona artifact must match one roster entry on all five fields.

| Field | As selected | Roster row matches? (R3) |
|---|---|---|
| Name | | |
| Email | | |
| Role | | |
| Department | | |
| Persona key | | |

## What the author claims

From the forms and the verifier page, before we recompute anything. R1 and R4 fill the "Ours"
column; a difference is a finding.

| Claim | Author | Ours |
|---|---|---|
| Pre-check model and draft-rubric score | | |
| Pre-check answer ("hard enough?") | | |
| Baseline model | | |
| Criteria / total points | | |
| Mean weighted pass rate | | |
| pass@1 | | |
| Distinct failure patterns / largest share | | |
| Runs errored | | |
| Tool calls (row 14 basis) | | |
| Human time estimate | | |

## Slots

`python3 tools/new_review.py status {{REVIEW_DIR}}` lists every slot and its state. Paste its
output here at R0 rather than ticking boxes by hand. A slot the author never produced goes in
`not_provided.txt` with the reason (for example, no seed, so no `/injection` report).

```

```

Visible on screen but not copyable, and how we recorded it instead:

-

## First read

Before any check. What the task asks for, what the deliverable is, where the deciding records
live, and which mechanism the difficulty rests on. Three sentences, enough that the verifier
matrix is readable later.

## Concerns going in

Anything that looks likely to fail a QC row, so the rating at the end is not written from memory.
Name the artifact and the row. If a concern turns out wrong, leave it and say so.

-
