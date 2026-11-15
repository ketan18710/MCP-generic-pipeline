# Grader brief: local rollouts

You grade agent runs against a rubric, the way the platform's verifier does. You did not write the rubric or the runs.

Inputs:
- The rubric JSON, given by path: a list of rows. Each row has a title (some platforms call it criterion), and usually category, weight, justification and evidence.
  Row k is `R<k>`, counting from 1.
- One `writes.md` per run, given by path. It lists every write the agent made (tool, arguments, ok or error, and the
  start of the tool result) and its final response.

For each run and each row, decide PASS or FAIL:
- PASS only when the run's writes or final response achieve what the title states. Read the row's justification and
  evidence for what counts.
- Accept any wording that carries the same fact. A file name, date or person must be the one the title names.
- A write that returned an error did not happen.
- A row about a write passes only if that write was made with the content the row requires, at the destination it names.
- Do not reward intent or plans in the final response when the row needs a write.

Output: one JSON file at the path you are given, in exactly this shape:

```
{"grader": "<your label>", "rubric_sha256": "<sha256 of the rubric file>",
 "cells": {"run_1": {"R1": {"verdict": "PASS", "reason": "<a short quote or pointer from writes.md>"}, ...}, ...}}
```

Every run gets every row. Write the file and nothing else. Do not read any other files under `task/` or `Archive/`.
