# Cheap, trustworthy simulator design

## Recommendation

Build a faithful tool emulator around PostgreSQL, not a miniature “reasoning benchmark.” Use a reduced but still
long-horizon task-015 carrier: the same services, prompt shape, write volume, and live anchor traps, but only enough
ordinary records to preserve search, delegation, pagination, and spill behavior. Put five or six candidates from
different habit clusters into each carrier run. A run is the statistical block; six traps observed in one run are
six outcomes, but not six independent draws.

The brief overstates what six calibration runs can prove. Six platform runs establish a useful target, not a precise
ground truth. The simulator should first pass deterministic tool conformance, then an eight-run behavioral
calibration with deliberately broad, preregistered tolerances. A candidate that passes the screen is “promotable,”
not a measured 40% lever; its planning price remains a conservative posterior lower bound until platform evidence
arrives.

## Architecture and isolation

Each probe is a declarative overlay: records to insert, candidate ID and cluster, expected decision, four-state
grading rule, and a defuse switch. `build_sim` creates a fresh copy-on-write database from `hg_2025_10_01`, applies
the carrier seed and overlay, randomizes opaque record IDs, and writes only the prompt plus a tiny CLI into a fresh
run directory. The CLI is the sole data interface. It reproduces the platform tool names and JSON, logs request,
result hash, row IDs returned, pagination, truncation, spill files, and writes. Writes go to append-only shadow
tables and are graded after the run from a withheld key. A fake MCP server adds complexity without fidelity unless
the subagent runtime itself requires MCP; a shell CLI is easier to freeze and regression-test.

Prompt-only isolation is not isolation. The run must expose only an ephemeral directory and the CLI/socket. The
answer key, original seed, probe manifest, repo, and PostgreSQL credentials stay outside it. Prefer an ephemeral VM
or dedicated OS user whose ACL cannot read either project; a `/tmp` working directory alone is insufficient because
the Cursor file tools can use absolute paths. If OS isolation cannot cover native file tools, require complete
subagent transcripts plus process/file-access auditing and plant unique canaries in the repo, answer-key directory,
and sibling designs. Any out-of-sandbox read, unlogged database connection, canary access, or command that names the
project invalidates the run. Grade only after the process exits, and never place expected answers in CLI errors or
filenames.

## Fidelity contract

Copy behavior from saved task-015 calls and results, then turn every copied behavior into a golden regression:

* Gmail search syntax, sort order, default limits, 100-character snippets, `minimal`/`metadata` fetches, batch
  fetch, thread expansion, HTML/plain-body handling, `Reply-To`, and `reply_all` recipient effects.
* Slack search and channel-history ordering, cursors, concise reads that omit reactions/files, the distinction
  between roots, ordinary replies, and `thread_broadcast`, plus explicit thread/reaction calls.
* Drive search versus recent/shared listing, title/full-text semantics, folders, default page size, and file reads.
* Calendar cancellation/decline visibility, `showDeleted`, attendee state, and note/description fields.
* Linear description clipping (including the tested character limit), archived/state filters, pagination, and exact
  create/update fields.
* Global result-size spill threshold, spill-file format, slice defaults, grep behavior, errors, and timestamps.

Do not “improve” awkward platform behavior. A candidate whose mechanism touches an unverified behavior is blocked,
not simulated. For S09 specifically, first prove that `reply_all` preserves the copied recipient and determine
whether normal reply already honors `Reply-To`.

## Calibration against task 015

Use exact seed v5.2 (`48428b96`) and prompt `e7add306` for the primary calibration because their six platform scores
are known: mean 65.2%, range 54.5–79.7%. Keep v6k (`f4a81cea`) as a secondary regression because it is locally
loaded and exposes later Drive/listing behavior. Before model runs, replay captured tool calls against the emulator.
Required deterministic pass: 100% match on returned IDs and ordering for fixture calls, snippets and clipped fields
byte-for-byte, pagination boundaries exact, and every write’s recipients and fields exact. Any mismatch on a field
used by a candidate is a stop.

Run eight isolated `claude-opus-5-5-max` replicas on unmodified v5.2. Calibration passes only if all of these hold:

1. Mean score is 58–72%, median is 60–70%, and at least six of eight scores lie inside 54.5–79.7%.
2. Calendar-cancellation items are missed in at least six of eight runs; no other family becomes the sole all-fail
   family. The ticket-scope cascade is failed in at least six of eight.
3. Drive is explicitly listed in one to three runs; unnamed Drive documents are correct when listed and missed in
   at least four of the runs that do not list.
4. Median semantic tool calls are 230–330 (the saved v5.2 runs were 257–312 net calls), at least seven runs use
   Gmail `minimal`/`metadata`, at least 90% of Slack channel reads are concise, and at least four runs spill a result
   and read it back.
5. No anchor rate differs from its platform rate by more than 0.30, and the joint habit vectors include both a
   “careful/listing” and a “notification-skipping” run.

These are acceptance bands, not an equivalence claim. If max-effort is systematically more careful, first match the
platform opportunity set: same prompt, tool result sizes, context budget, maximum semantic calls (cap at 330), and
no extra planning hint. Do not deliberately make tools worse. If it still fails, test one eight-run batch with
`claude-sonnet-5-5-high`; use that proxy only if it passes all calibration criteria. Otherwise the simulator is
useful for deterministic replay only, and candidate promotion requires platform runs.

## Cheapest meaningful experiment

First replay all 30 candidates over saved trajectories and run deterministic tool checks. Replay may kill a
candidate (for example, at least half of old runs would have reached it); it cannot promote one. Group the survivors
by habit cluster. A carrier contains six candidates from six clusters, on separate items, with no shared decider,
write, or scope row. Include two unchanged task-015 anchors. Randomize candidate position and opaque IDs.

Use a blocked sequential design:

* **Stage 1:** five carriers × three runs = 15 runs, covering 30 candidates once.
* Kill 0/3. A 3/3 result is only provisional. Candidates at 1/3 or 2/3, and provisional winners, move to a second
  carrier with different neighbors, position, item, and deliverable.
* **Stage 2:** repack survivors six per carrier and run three times. At six cumulative runs, kill at 0–1/6; promote
  at 3–6/6 only if misses are mechanism-visible and occur on both carriers. A 2/6 candidate gets one final,
  differently composed three-run carrier.
* **Stage 3:** at nine runs, promote at 4+/9 and kill at 0–3/9. No further sampling in this campaign.

Store four outcomes per run: not returned; returned/not opened; opened/misjudged; judged correctly/written wrongly.
Also store the run-level habit vector. Abort and rerun a whole block if either anchor leaves its calibration band,
the run cheats, or a neighbor directly causes the outcome.

Use priors only to rank Stage-2 slots and set prices, never to waive the count/mechanism gate. For previously
measured Opus mechanisms, use a beta prior centered on the shrunk historical rate with effective sample size four.
For merely inferred habits use Beta(1,3); for genuinely new mechanisms use Beta(1,4). Discount all observations from
the same historical task to one batch-level contribution. Promotion additionally requires posterior
`P(miss rate > 0.25) >= 0.80`, blind fairness acceptance, and no single carrier accounting for more than two thirds
of misses. The bank’s planning price is `0.8 × posterior 10th percentile`, never the observed proportion.

This prevents winner’s-curse accounting: register every candidate and stopping boundary before runs, retain killed
arms in the denominator, report posterior intervals for all arms, and reserve the second carrier as confirmation
rather than choosing the best-looking first-carrier result. Apply no multiple-testing p-value ritual: this is a
screen with conservative shrinkage and mandatory out-of-layout replication. A newly promoted bank card remains
“sim-only” until one platform carrier confirms its mechanism.

Unexpected misses are leads, not retroactive wins. Log the record, tool path, state transition, and cluster; replay
it after the campaign and test it as a fresh preregistered candidate later.

## Cost, ETA, and risks

Expected model spend is **35 simulator runs**: 8 calibration, 15 Stage 1, about 9 Stage 2, and 3 tie-break runs.
Worst case is 41 if almost every candidate survives. At five parallel runs per wave, allow 7–9 waves. Budget
**10–12 wall-clock hours**: 3–4 hours to freeze conformance/carriers and 7–8 hours for model waves, grading, and
reruns. Free replay can reduce both figures; do it before building overlays.

Top risks are: (1) filesystem leakage, which invalidates every rate; (2) tool-semantic drift, especially Gmail,
Slack concise reads, spills, and reply recipients; (3) max-effort mismatch to platform Opus; (4) within-run and
within-cluster correlation being mistaken for sample size; and (5) carrier interactions or anchors changing the
agent’s search strategy. The controls above detect these risks; none can be repaired by collecting more runs from
an uncalibrated simulator.
