# reach/: the design-stage reach queries

`REACH.sql` answers questions 1-7 of `docs/v3/REACH_CHECKLIST.md` for every counted decider, on a copy of the local
base with the seed applied. It runs only locally (`tools/localdb.py run --seed --fill`), never in the Explorer, which
has no seed. Example fills: `tools/tests/fixtures/reach/fill_013v5.json` and `fill_012v1.json` (the back-tests).
