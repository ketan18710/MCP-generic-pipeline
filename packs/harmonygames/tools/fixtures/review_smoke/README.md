# review_smoke — a fixture with known answers

`python3 tools/review_verify.py --self-test` runs against this and checks nine values it already
knows, then the two worked examples QC V2 row 29 gives for counting failure patterns. The point is
to tell a broken setup apart from a broken task: if the self-test passes and a real review looks
wrong, the task is wrong.

Four criteria at weights 5, 3, 3, 1 — twelve points — and six runs whose failures were chosen so
every branch of the arithmetic is exercised at once.

| File | What |
|---|---|
| `rubrics.json` | The four-criterion set, in the same five-key shape as a real `9_rubrics.json` |
| `verifier_raw.txt` | Six runs, in the platform's select-all format: `Run #N`, `x/y criteria passed`, then a tab-separated table |
| `verifier_raw_run4_errored.txt` | The same, with run 4's block absent, which is what an errored rollout looks like |

## The values it asserts

| Run | Passed | WPR | Fails |
|---|---|---|---|
| 1 | 4/4 | 100.0 | — |
| 2 | 3/4 | 58.3 | 1 |
| 3 | 3/4 | 75.0 | 2 |
| 4 | 2/4 | 33.3 | 1, 2 |
| 5 | 3/4 | 91.7 | 4 |
| 6 | 2/4 | 66.7 | 2, 4 |

Mean weighted pass rate 70.8%, pass@1 1 of 6 (16.7%), largest signature share 20%, no all-fail
row, and run 1 perfect — so under QC V2 row 14 its tool-call count is the one measured against the
tier, and under the V1 flow the branch is Golden.

The signature count comes out three ways, and the fixture asserts all three on purpose so none can
drift unnoticed:

- **3 patterns on QC V2 row 29.** V2 counts two failing rollouts as different only *"when they
  differ on at least 2 rubric results"*. The five failing sets are {1}, {2}, {1,2}, {4} and {2,4};
  the largest group that pairwise differs on two or more is three of them, e.g. {1}, {2}, {4}.
  The V2 bar is 2.
- **6 signatures on QC V1 row 30.** V1's worked example counted an all-passing rollout as a
  distinct signature, and run 1 passed everything. The V1 bar was 3. Used with `--qc v1`.
- **5 on `gate_matrix`**, which counts exact sets among failing rollouts only.

See `docs/qc/V1_TO_V2.md` for the row text behind each.

Two more things the fixture is built to demonstrate:

- **The collapsed-run check.** Running with `--not-completed 4` drops the worst rollout and the
  mean rises from 70.8% to **78.3%**, over the 75% bar. A task that only stays in band because one
  run collapsed has not genuinely passed the gate.
- **Why the join is by exact title.** Change one character of a title in `rubrics.json` and the
  parse is refused rather than partially scored.

Nothing here is a real criterion and none of it describes the HarmonyGames universe.
