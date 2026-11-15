# 7_verifier: the band arithmetic, as submitted and after our fixes

Section A is the author's verifier page, recomputed by us (R1 and R4). Section B exists only if a
fix in `12_edits.txt` needed a new baseline (R6). QC rows 14 and 27–30 score section A: they apply
to the first set of baseline trajectories in the task.

## Do not transcribe the matrix by hand

The author's results page goes into `evidence/verifier_baseline_raw.txt` as a plain select-all:
`Run #N`, then `x/y criteria passed`, then a tab-separated `Rubric / Decision / Justification`
table. Keep the tabs. Then:

    python3 tools/review_verify.py {{REVIEW_DIR}} | tee {{REVIEW_DIR}}/evidence/ours/tools/review_verify.txt

It prints per-run pass counts and weighted pass rates, the QC V2 gate table, the all-fail rows,
and which run row 14 counts calls from. The `gate_matrix` block after it uses `pipeline_v2`'s own
limits; ignore its rule lines. The join is by exact criterion title and refuses a paste whose
titles do not match `5_author_rubrics.json`, which catches a truncated copy. If it refuses because
we edited titles, the author's titles stay in `5_author_rubrics.json` and the revision goes in
`5_rubrics_edited.json` (the tool prefers the edited file, so run section A before creating it).

An errored rollout has no block in the paste: name it with `--not-completed N`. The collapsed-run
check is the same command naming the weakest completed run.

Tool calls for row 14 come from the trajectories, not the page:

    python3 tools/count_calls.py {{REVIEW_DIR}}/evidence/runs/baseline --tier <normal|long> | tee {{REVIEW_DIR}}/evidence/ours/tools/count_calls_baseline.txt
    python3 tools/count_calls.py {{REVIEW_DIR}}/evidence/runs/precheck --tier <normal|long> | tee {{REVIEW_DIR}}/evidence/ours/tools/count_calls_precheck.txt

Run `new_review.py status` first: an empty trajectory file counts as zero calls without warning.

---

## A. The author's baseline, recomputed

| Field | Value |
|---|---|
| Model (from the trajectories) | |
| Criteria / total points | |
| Runs completed without error | __ of 6 |
| Raw paste | `evidence/verifier_baseline_raw.txt` |
| Tool output | `evidence/ours/tools/review_verify.txt`, `evidence/ours/tools/count_calls_baseline.txt` |

### review_verify output

Pasted verbatim from `evidence/ours/tools/review_verify.txt`.

```

```

### Gate arithmetic

Bars are QC V2's (`docs/qc/QC_SPEC.md`). Rows 27–30 award 2 or 5 only; row 14 has a 3.

| QC V2 row | Check | Bar | Author's screen (Form J) | Ours | In band? |
|---|---|---|---|---|---|
| 30 | Runs errored | < 3, so at least 4 of 6 completed | | | |
| 28 | Mean weighted pass rate | < 90% (QC page, Oct 2, 2026; OC-35) | | | |
| 27 | pass@1 | ≤ 50%, at most 3 of 6 perfect (OC-35) | | | |
| 29 | Distinct patterns across failing runs | ≥ 2; two runs differ only if they differ on ≥ 2 rubric results | | | |
| 29 | Largest signature share of failing runs | ≤ 50% (exactly 50% is fine) | | | |
| 14 | Tool calls: the 100% run's count if one exists, else the six-run average; blocked and repeated calls excluded | Normal 50–100, Long-Horizon 100–500+; below is a 2, above is a 3 | | | |

Easy to get wrong:

- **Up to two errored runs are acceptable** under QC V2 row 30, and the denominator becomes the
  completed runs. Our own authoring rule is stricter and does not travel into a review.
- **A perfect run is not a pattern**, and two failing sets one criterion apart are one pattern.
- **Over the tier is a 3, not a 5.** Use `count_calls`'s net figure, and report the all-calls and
  MCP-only counts both (ND-01).

**Collapsed-run check.** Does dropping the weakest completed run push the mean to 90% or above?
Command and result:

### Verifier judgments against the trajectories

The verifier is a model and can be wrong, and a rubric can be too strict or too loose. Every Fail
decision, and the passes at risk of underfit, are audited cell by cell in `council/fails/run<N>.json`
(`python3 tools/qc_council.py fails {{REVIEW_DIR}}`, then one FAILS specialist per run;
`docs/REVIEW_COUNCIL.md` "The verifier-fails audit"). `council/fails_summary.md` gives the verdict
counts and the derived --flip and --drop lists. Copy the cells that change a band or a QC row below.

Then read each criterion **across** the runs: the same behaviour or the same figure graded Pass in
one run and Fail in another is a judge inconsistency, almost always caused by the criterion's
wording ("(or similar)", "approximately"; QC_LESSONS FM-07). That is a rubric finding as well as a
flip.

| Run | Criterion | Verifier said | The trajectory shows | Judge error? |
|---|---|---|---|---|
| | | | | |

### The bands as QC will recompute them

QC drops a criterion it rules invalid and re-reads the runs; one task failed as Too Easy because
"3 runs pass when criteria 12 above is fixed" (QC_LESSONS §3.3). So the bands we score are the ones
left after every invalid criterion from `8_checks.md` D is dropped and every confirmed judge error
above is flipped:

    python3 tools/review_verify.py {{REVIEW_DIR}} --drop <N> --flip <RUN:N> | tee {{REVIEW_DIR}}/evidence/ours/tools/review_verify_qc_adjusted.txt

| Dropped (invalid criteria) | Flipped (judge errors) | Mean | pass@1 | Patterns / largest share | Any band lost? |
|---|---|---|---|---|---|
| | | | | | |

If a band is lost here, rows 27–29 score against this table, not the platform's screen, and the
fix needs a rerun (`12_edits.txt`).

### All-fail rows

Every criterion that failed every completed run. Diagnose each as Rubric Invalid, Tool Precision
Mismatch, Judge Error, Legitimate Fail or Excluded, using V2-07 §11's questions before reading the
author's justification. The invalid shapes QC row 22 names: fictional tool name, overly specific
wording, beyond prompt scope, unfairly penalising a valid approach, not grounded in ground truth.

Row 22: no all-fail rows is an automatic 5; one invalid all-fail is a 3; two or more is a 2; valid
rubrics with a justification that is unfactual, irrelevant or does not support validity is a 3.

| # | Criterion | Author's justification (Form I) | Our diagnosis | Justification adequate? | Action |
|---|---|---|---|---|---|
| | | | | | |

---

## B. Our rerun after a fix (only if `12_edits.txt` needed one)

Order matters: **redeploy, then inject `3_author_seed.sql`, then `13_fix_seed.sql`, then launch.**
A redeploy clears `_changelog` and the author's rows, and every run snapshots the universe at
launch, so the seed has to be in before the six rollouts start.

| Field | Value |
|---|---|
| Why a rerun (EDIT numbers) | |
| Redeploy date | |
| Author seed applied cleanly? | |
| Fix seed applied and verified? (`queries/`) | |
| Evals rerun, verdicts (`evidence/ours/evals/`) | |
| Rollouts completed | __ of 6 |
| Raw paste | `evidence/ours/verifier_rerun_raw.txt` |
| Trajectories | `evidence/ours/runs/baseline/run1.json` … `run6.json` |

    python3 tools/review_verify.py {{REVIEW_DIR}} --raw evidence/ours/verifier_rerun_raw.txt | tee {{REVIEW_DIR}}/evidence/ours/tools/review_verify_rerun.txt
    python3 tools/count_calls.py {{REVIEW_DIR}}/evidence/ours/runs/baseline --tier <normal|long> | tee {{REVIEW_DIR}}/evidence/ours/tools/count_calls_rerun.txt

```

```

| QC V2 row | Bar | Rerun observed | In band? |
|---|---|---|---|
| 30 | < 3 errored | | |
| 28 | < 90% | | |
| 27 | ≤ 50% | | |
| 29 | ≥ 2 patterns, largest ≤ 50% | | |
| 14 | tier band | | |

All-fail rows on the rerun go to `9_forms.txt`, which is what we type back.
