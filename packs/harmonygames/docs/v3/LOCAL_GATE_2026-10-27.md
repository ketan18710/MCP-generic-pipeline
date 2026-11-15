# Local gate before any paid eval (OC-91, user 2026-10-27)

The user, 2026-10-27 19:33 IST: "all deliverables must clear the local checks of sandbox evals, run them till both
pass, otherwise it's a liability to us ourselves". Binding on every task and review from that date. It sits on top
of RECON_V3 §5 X5 (the free local dry run) and makes it a gate: no paid portal command is handed to the user until
`tools/local_gate_check.py` prints `LOCAL GATE: PASS` for it.

## Why (task 011, 2026-10-27)

- **Dry runs caught what we called final.** The local `/oe` dry runs `task/qc/dryrun_oe_v5_01.md` and
  `dryrun_oe_v5_02.md` both failed, and a later blind support check (`task/qc/oe_support_check_v5_03.md`) found a
  third fail-level gap in a file we had called final.
- **A confirm run without its follow-up.** On the criteria, the confirm dry run `task/qc/dryrun_rubric_v5_02.md`
  said PASS 5. The same-chat follow-up `task/qc/dryrun_rubric_v5_01_followup.md` (FAIL) had already shown the fix
  still failing, and it was never re-run on the final bytes. The user was told GO and nearly spent a paid `/rubric`.
- **A house rule overrode the eval.** RUBRIC_CHECKLIST H4 and H11 were used to reject findings that the platform's
  own eval text supports (`docs/evals_v2/received_2026-10-11/pkg/3_Rubrics_Eval.md`):
  - `:240` "Per-ticket statuses are separate outcomes even with one shared rule";
  - `:362` "Never argue that a sibling row catches the wrong answer";
  - `:459` "Rows that merely share a likely model root cause are not a group".
- **A trailing newline.** The platform adds one trailing newline on upload, and that stopped `/oe` once on a hash
  mismatch.

## The rule

1. **Scope.** Every deliverable, before any paid platform command:
   - the seed SQL (`/injection`);
   - the prompt (`/prompt`);
   - the Oracle Events (`/oe`);
   - the criteria (`/rubric`, and again before the criteria-builder save);
   - anything else sent to a paid eval (`/hardness` inputs).
2. **Two local checks, on the exact bytes to be sent.** The staged paste copy (`task/paste/UPLOAD_*`) is
   byte-identical to the artifact, and its sha256 is stated at the top of both reports:
   - **(a) the local dry run** of that command, using the eval text the repo holds
     (`docs/evals_v2/received_2026-10-11/pkg/`, RECON_V3 §5 X5), saved as `task/qc/dryrun_<cmd>_<tag>.md`;
   - **(b) the local same-chat follow-up** for that command from `docs/templates/followups/`, run against (a),
     saved beside it as `task/qc/dryrun_<cmd>_<tag>_followup.md`.
3. **Both pass.** Each has a `FINAL VERDICT:` line of PASS. NON-FAIL counts only where AGENTS.md §3 accepts one
   (`/prompt`, `/hardness`); a `/rubric` NON-FAIL is fixed and re-run (ND-23).
4. **Any byte change voids both.** Re-run (a) and (b) on the new bytes. A "confirm run" always means (a) and (b),
   never (a) alone.
5. **The criteria also need a local verifier.** For `/rubric`, also a local verifier dry run by fresh graders over
   the saved baseline trajectories, saved as `task/qc/dryrun_verifier_<tag>.md` on the same sha. No grader may split
   on any row, and the report carries the line `Grader splits: 0`.
   - **FULL, then DELTA (OC-93, `docs/v3/RUBRIC_METHOD_2026-10-28.md`).** For `/rubric`, (a) is first local Run 1
     FULL on every row, then DELTA runs on the Fix List rows only, with every other row locked by its row hash.
     (b) is one fresh agent. The verifier covers every row at FULL and the target rows at DELTA.
6. **Fresh reviewers.** Agents that did not write the artifact run (a) and (b). Each report has a line stating
   whether it was blind (for example `Blind: yes` or `Blind: no, saw <what>`).
7. **The platform eval text wins.** Where the eval text conflicts with a house checklist (RUBRIC_CHECKLIST,
   PROMPT_CHECKLIST, RECON_V3 §5), the eval text wins. A local finding may be rejected only by quoting the eval
   text (file:line), never by a house rule alone, and a local merger or follow-up may not use `QC Appendix B11` ("unlikely invalid path") to dismiss a structural finding (such as missing artifact destination on content rows, `non_atomic` status+actor bundling, or pass/fail clause overlap) raised by 2+ independent reviewers. Log every conflict found as a proposed OC entry in
   `docs/v3/DECISIONS_V3.md`.
8. **Run till both pass, without churn.**
   - There is no fixed round cap.
   - Each round edits only the rows or lines flagged fail-level or Moderate and worse.
   - Advisory and Minor items are recorded in the audit file with a reason and are not edited.
   - Stop and escalate to the user, with the eval-text quotes, when:
     - the same finding flips between two rounds;
     - two passes demand opposite fixes;
     - two reports on the same bytes disagree on the verdict. Re-running unchanged bytes is not a fix.
9. **No GO before both pass.**
   - No hold file is deleted (`DO_NOT_UPLOAD*`) until then.
   - The GO message names both report paths, their verdict lines and the sha they reviewed (plus the verifier
     report for `/rubric`).
   - The coordinator reads those lines in the files themselves, never from an agent's summary, and runs
     `python3 tools/local_gate_check.py task --cmd <cmd>`.
10. **Every hash variant on the input-check line.** Each input-check line (`task/paste/input_check_lines.txt`)
    lists three sha256 values for every file it names:
    - the exact sha;
    - the sha with one added trailing newline;
    - the sha with the trailing newline dropped.

## Report lines the tool reads

| Line | In | Example |
|---|---|---|
| the artifact's sha256, at the top | (a), (b), verifier | `Reviewed sha256: 251b68e8a21a…` |
| the verdict, last occurrence wins | (a), (b) | `FINAL VERDICT: PASS` |
| the blind statement | (a), (b) | `Blind: yes` |
| the split count | verifier | `Grader splits: 0` |
| the user's ruling on a disagreement (rule 8) | the report set aside | `Void: <the ruling, who, date>` |
| `Mode:`, `Input file:`, `Flagged rows:`, `Base FULL report:`, `Locked rows:` | `/rubric` FULL and DELTA reports | `docs/v3/RUBRIC_METHOD_2026-10-28.md`, "Report lines the gate reads" |

- **The sha line.** A `Reviewed sha256:` line wins when the report has one. Without it, any 64-hex sha, or a prefix
  of 8 or more on a line saying sha, counts, unless the line denies it ("not", "nothing", "changed to",
  "superseded", "stale").
- **Prompt pass files.** `_P1` to `_P4`, `_P1P3` and `_main` are inputs to (a), not reports; the merged report holds
  the verdict.
- **Stale reports.** A report that states an earlier sha for the artifact is stale, even if it passed.

## Check

`python3 tools/local_gate_check.py task --cmd injection|prompt|oe|rubric|hardness [--file <artifact>]` finds the
newest dry run for the command that states the artifact's current sha. It then checks:

- the dry run's follow-up exists and states the same sha;
- both verdicts pass and both reports state whether they were blind;
- no other report on the same bytes failed;
- the staged `UPLOAD_*` copy matches the artifact;
- for `/rubric`, a verifier dry run on the same sha shows `Grader splits: 0`;
- for a `/rubric` DELTA report (`Mode: DELTA`), its base FULL report has its follow-up and passed, or failed only on
  target rows; and every locked row's hash equals its row in the base report's input file (OC-93).

It prints `LOCAL GATE: PASS` or `FAIL` with each reason and exits 1 on FAIL. A missing report counts as FAIL.
`--self-test` runs it on built-in fixtures.
