# Review layer (retired from the main flow, 2026-11-07)

The L1 path for reviewing another author's task, parked here so the task pipeline doesn't load it. Nothing in
`AGENTS.md`, the stage gate or the hooks points here.

| Was | Now |
|---|---|
| `.claude/skills/v2-review/` | `skill/v2-review/` |
| `tools/new_review.py`, `tools/feedback_check.py` | `tools/` |
| `docs/REVIEW.md`, `docs/REVIEW_COUNCIL.md` | `docs/` |
| `docs/templates/review/` | `templates/review/` |

To bring it back, move each item to its old path (`git mv`) and re-add the review section to `AGENTS.md`.
`qc_council.py build|fails|collect review` and `review_verify.py` stayed in `tools/` (the task path uses them too).
The tools' self-tests assume the old paths, so run them only after moving back.
