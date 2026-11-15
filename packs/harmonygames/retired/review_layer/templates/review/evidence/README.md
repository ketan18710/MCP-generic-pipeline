# evidence: every input and verdict, verbatim, as a file

Save each file the moment it lands, exactly as it came: no header, no summary, no reformatting.
Ask for reports as attachments rather than inline pastes; a file can be copied byte for byte. This
is `docs/PLAYBOOK.md` 2.6. Superseded reports stay: number them in order and the newest is current.

## What the author handed us (R0)

| Path | What |
|---|---|
| `verifier_baseline_raw.txt` | The verifier results page, plain select-all, tabs kept |
| `runs/precheck/trajectory.json` | The Opus 5.5 pre-check trajectory, as exported |
| `runs/baseline/run1.json` … `run6.json` | The six baseline rollouts, one file each, numbered as the verifier page numbers them |
| `evals/injection/run1.md` | `/injection` report; add `run2.md`, `run3.md` for each further report, oldest first |
| `evals/prompt/run1.md` | `/prompt` report |
| `evals/hardness/run1.md` | `/hardness` report |
| `evals/rubric/run1.md` | `/rubric` report |
| `evals/oe/run1.md` | `/oe` report |
| `linters/` | Platform linter output or screenshots, if the author's builder showed any |

A file the author never produced (no seed, so no `/injection`; an errored rollout with no export)
goes in the review folder's `not_provided.txt`, one `<path>  <reason>` per line, rather than left
empty. `python3 tools/new_review.py status <folder>` then reads it as NOT PROVIDED.

## What we produce

| Path | What |
|---|---|
| `ours/tools/new_review_status.txt` | The R0 intake status |
| `ours/tools/prompt_check.txt` | `prompt_check.py --sentences --facts entity_ledger.md` on the prompt |
| `ours/tools/rubric_lint.txt` | `rubric_lint.py` with `--oe` and `--prompt` (no `--house-style`: house rules do not travel into a review) |
| `ours/tools/count_calls_precheck.txt`, `count_calls_baseline.txt` | `count_calls.py --tier <tier>` |
| `ours/tools/review_verify.txt` | `review_verify.py` on the author's page, plus any `--not-completed` reruns |
| `ours/tools/review_verify_qc_adjusted.txt` | The bands with invalid criteria dropped and judge errors flipped (`--drop`, `--flip`) |
| `ours/evals/<command>/run<N>.md` | Evals we reran after a fix |
| `ours/verifier_rerun_raw.txt` | The verifier page of our rerun, select-all |
| `ours/runs/baseline/run1.json` … | Our rerun's rollouts |
| `ours/seed_paste_note.md` | Only if a paste needed a workaround: what the Query tab did and what we changed to get it in |
