# Review stub: running `tools/review_verify.py` on your own task

`tools/review_verify.py` takes a folder in the review layout. It reads two files and nothing else:

| File in the stub | Copy it from |
|---|---|
| `5_author_rubrics.json` | the rubric set **as the platform graded it**: your `9_rubrics.json` if you have not edited it since the baseline |
| `evidence/verifier_baseline_raw.txt` | the verifier's results page, saved verbatim (AGENTS.md §11) |

**For your own task, never create `5_rubrics_edited.json`.** The tool reads that file instead of
`5_author_rubrics.json` whenever it exists (`tools/review_verify.py` L14, L72–74), so the bands would
be computed on weights and titles QC did not grade (QC V2 rows 27–29 apply to the graded set). If the
titles do not join, restore the graded ones in `5_author_rubrics.json`. A rubric revised after the
baseline needs a re-verify on the platform (P21), not a local edit. The
edited-file route is for reviewing other authors' tasks under `review/`. No code change is needed.

## Build it

```bash
mkdir -p task/evidence/review_stub/evidence
cp task/9_rubrics.json task/evidence/review_stub/5_author_rubrics.json
cp <the saved verifier page> task/evidence/review_stub/evidence/verifier_baseline_raw.txt
python3 tools/review_verify.py task/evidence/review_stub
```

For an errored rollout, add `--not-completed N`. A paste saved under another name can be given with
`--raw <path relative to the stub>`.

## What it prints

Per-run WPR and failed sets; QC V2 rows 27–30 with row 29's two-criterion pattern rule; the all-fail
rows that need a justification; and which run row 14 counts calls from. It cannot see tool calls:
count them with `python3 tools/count_calls.py <trajectories> --tier normal` (or `long`), and compare
the net count, with blocked and repeated calls excluded and plain errors kept (QC V2 row 14; OC-06).

## Tested

2026-09-29 on task 004's v8 baseline, in a scratch folder: `task/9_rubrics.json` plus
`task/v8/evidence/verifier_step11_baseline.txt`. The first run refused, correctly: criterion 3's title
had been edited after grading ("… 93 as ending on the system, and 1 as holding only automated
entries" is the graded wording). With the graded title restored, it printed a mean of 68.9%, no
perfect run, 5 patterns (6 exact sets), a largest share of 16.7%, and criterion 6 as the all-fail.
These match task 004's verifier analysis (`FE §9.10` in `docs/FAILURE_ENGINEERING.md`, on branch `v4-fast-sim`).
