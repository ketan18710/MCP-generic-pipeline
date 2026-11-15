# The blind R1–R7 deep recheck before `/rubric` (OC-86)

> **Since OC-93 (2026-10-28):** these passes run inside local Run 1 FULL, and on the target rows in each DELTA run, never as a separate round (`docs/v3/RUBRIC_METHOD_2026-10-28.md`).

Replaces the rubrics-stage council gate (OC-70). It is the platform's own Phase 5.5 recheck, run locally:
`docs/evals_v2/received_2026-10-11/pkg/references/rules/deep_recheck.md`, passes R1–R7. On task 009 its rejections
matched the platform's on the same rows, and it found the two real issues before `/rubric` run 7, which passed
(`task/evidence/x5_r7_deep/` in `Archive/task009_*`).

## When

- Before the first `/rubric`, on every row (FULL).
- Before every later send, on the changed rows only (DELTA; R4 still compares against all rows, R3 checks coverage
  of the whole set).

## Run

1. Start seven fresh subagents at once, one per pass ID (R1 overly specific; R2 incorrect; R3 missing coverage;
   R4 duplicates, weights and process; R5 overly broad; R6 self-contained; R7 atomic).
2. Each gets only:
   - its pass section of `deep_recheck.md` and `common_errors.md`;
   - the rubric file and the task inputs (prompt, task details, oracle events, seed SQL, persona `acl.md`);
   - the raw data: `task/queries/**/*.result.json`, the sandbox replies (the design inventory first), and the saved
     trajectories.
3. Blind rules. A pass never opens: eval reports, ledgers, findings, council files, status or budget files, READMEs or
   OUTCOMES, the rubric build script, or `Archive/`. No brief says what a change was meant to do or cover.
4. Each pass writes `task/evidence/x5_rubric_deep_<n>/R<k>.md` in the `deep_recheck.md` finding format, or `none`
   with its count.

## Main-session check (`rubric_flow_v2.md` step 4)

Reject a finding only when:
- (a) the cited record or quote does not exist or does not say what the finding claims;
- (b) it contradicts an explicit QC spec rule or Local Override, quoted;
- (c) it duplicates another finding.

A ruling from an earlier platform run on the same point counts under (b) **only** for rows whose relevant clause is unchanged from the platform-reviewed text (or a verbatim `(checked)` platform fix). It **never** applies to an author-rewritten row that the platform marked `"needs your own rewrite"` or to a newly edited clause. Disagreement is not a reason. Write
`CHECK.md` with every finding CONFIRMED or REJECTED and the reason.

## Then

- Fix every CONFIRMED finding that would be Moderate or worse. Likelihood is no defence, except QC Appendix B11 for
  very unlikely invalid paths.
- Re-lint, re-check the freeze (`--frozen … --flagged …`), and send.
