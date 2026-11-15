# 0_PERMISSION.md — Mode B record for task 00N

Copy this file into the task's working folder at step 0 (`AGENTS.md` §3) and fill in every field. The
fields are `docs/AUTHORING.md` §1. If this file is missing, blank, or dated before 2026-09-26, the
task runs in Mode A.

## Records this task relies on

One row per artifact. A permission not tied to one task lives once in `docs/permissions/`; point at
it here rather than copying it.

| Artifact | Mode | Record |
|---|---|---|
| Prompt (points and paragraph drafted by the agent in the author's voice, owned by the author) | A or B | `docs/permissions/2026-10-30_prompt_author_statement.md` (and `2026-09-28_raju_kumar_prompt_points.md`), or none |
| Oracle Events | A or B | `docs/permissions/<file>.md`, or none |
| Rubric criteria (drafted by the agent, owned by the author) | A or B | `docs/permissions/<file>.md`, or none |
| Human time estimate | A or B | `docs/permissions/<file>.md`, or none |

As of 2026-10-06, the records on file cover all four artifacts for every task: the prompt (written,
Queue Manager, 2026-09-28), the rubric criteria (the author's statement, 2026-09-28), Oracle Events
(the author's statement, 2026-10-02) and the time estimate (the author's statement, 2026-10-06). Mode B
stays (user, 2026-10-09). Records scoped to one review (L1_004) do not carry over. Whatever the mode,
never paste a prompt, Oracle Event or criterion an eval or sandbox chat wrote (OC-57).

## A permission given for this task only

Fill this in only if a permission was given for this task alone.

| Field | What goes in it |
|---|---|
| Granted by | Name and role (QM, CSM, project lead), or "the author, by own statement" |
| Date | When it was given, and that it was given under Spec V2 (after 2026-09-26) |
| Where | Channel or thread, with a screenshot saved under `evidence/`; for an author's statement, "none" |
| Exact wording | Quoted, not paraphrased |
| Scope | Which artifacts: prompt, Oracle Events, rubric criteria, time estimate. This task or all tasks |
| Conditions | Any disclosure or process the permission asks for. Follow it as written |

## Consequences for the folder

- Oracle Events in Mode A: do not create `8_oracle_events_draft.txt` (`docs/AUTHORING.md` §1, artifact slots).
- Criteria in Mode B: the agent drafts `9_rubrics_draft.json`; the author owns `9_rubrics.json`.
