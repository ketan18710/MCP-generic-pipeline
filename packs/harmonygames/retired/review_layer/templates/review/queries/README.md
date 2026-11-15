# queries: our read-only Explorer checks for review {{REVIEW_ID}}

One `.sql` and one `.result.json` per query, named `qNN_<topic>.sql` and `qNN_<topic>.result.json`.
The fix seed's pre-flight and verification queries are `sNN_<topic>.*`. Save the result before
reading it; never retype a result.

Templates come from `docs/query_library/` (QL ids); fill the placeholders and run the shell block
in its README "Paste rules" before handing a query over. Strip `--` comments before pasting. Batch
several checks into one paste with `python3 hgq.py build <plan>` and split the results with
`python3 hgq.py ingest`.

Read-only except for `13_fix_seed.sql`. Nothing here writes to the universe.

## Before the results

Write the purpose of each query and the result that would mean a defect (the kill condition)
before the results come back, so the reading is not fitted afterwards.

| Query | Purpose | QC row | Defect if |
|---|---|---|---|
| | | | |

## Results

| Query | Result in one line | Defect? | Ledger / 8_checks row |
|---|---|---|---|
| | | | |
