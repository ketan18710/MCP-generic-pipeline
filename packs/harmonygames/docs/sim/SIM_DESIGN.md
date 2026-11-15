# Simulator design (chair's merge, 2026-11-07)

Merges `design_opus.md`, `design_gpt.md`, `design_gemini.md` and `design_grok.md` under the user's binding constraints:
the agent under test is a Cursor subagent (`claude-opus-5-5-max`) launched by the coordinator with the Task tool
(Track A); about 40 runs in total; only `sim_*` databases are created or dropped. Local Claude Code (Opus's Track B)
is not approved tonight; it is the morning option in §8. The build is in `tools/sim/` and the operator steps are in
`docs/sim/RUN_KIT.md`.

## 1. Architecture

- **Data.** Each run gets its own Postgres clone, `CREATE DATABASE sim_run_<id> TEMPLATE sim_tpl_v52` (about 9 s,
  1.7 GB; Gemini's design). `sim_tpl_v52` is a one-time clone of `hg_2025_10_01_s48428b96`, the base with seed v5.2
  applied by `localdb.py`. The two protected databases are never opened, and the tool server refuses any database
  not named `sim_*`.
- **A probe is an SQL overlay.** It is applied to the clone after cloning (`make_run.py create --overlay`). It is real
  seed SQL, so promoted bytes paste into a platform seed unchanged after `seed_replay lint` and `localdb.py verify-seed`
  (Opus).
- **Tools.** The agent calls one Python CLI through the shell: `/tmp/hgsim/<id>/hg <tool> '<json>'`.
  - Tool names and argument shapes are the platform's, taken from the saved calls and `reference/tool_catalog/`
    (322 tools).
  - 64 tools are implemented, covering every tool the task 015 runs used on this universe's services plus the
    plausible alternative write tools. The rest return a logged `503 temporarily unavailable`, and the audit counts
    them.
- **Writes** run as `INSERT`/`UPDATE` on the clone, so own writes show on re-read as they do on the platform (Linear
  ids continue from `ENG-2367`, Slack ts take the `.000000`, `.000001` per-second suffixes).
- **Call log.** Every call is logged outside the sandbox in `~/.hgsim/runs/<id>/log/calls.jsonl`, with the exact
  platform-form string the agent was shown. The grader reads this log, and the clone's end state stays available for
  checks.
- **Clock.** 2025-10-01T07:00Z at the first call, then wall time, as on the platform.

## 2. Fidelity: fitted to real calls, gated by replay

The output shapes were fitted to the saved platform results, not to the catalog. `tools/sim/replay.py` replays every
saved call of the 12 runs on seed `48428b96` (the six baselines, the five `_r2` runs and `precheck_4`; 3,416 calls)
in order, each run on a fresh clone so its own writes are visible. 729 more calls from three other loaded seeds add
coverage. It classifies every call as EXACT, EQUAL after normalising
run-created ids and the clock, COSMETIC, LEVER_DIFF, SPILL_OK, SPILL_DIFF or SIM_ERROR. The gate is Opus's and
Grok's: zero LEVER_DIFF on the behaviours a lever uses, before any screening.

**Result** (`tools/sim/fixtures/FIXTURE_REPORT.md`): zero lever diffs on concise reads, snippets and bodies, writes and
recipients, calendar, the Linear clip and ranking, Drive listing and spill class. Search paths that keep residuals are
gated: no decider may be reachable only through them.
- Drive `fullText` over base-universe files for a term no saved platform call used: the sim returns only stored-text
  substring matches, a subset of what the platform's index returns (2026-11-07 fix; the 21 replay diffs are gone).
- Slack search membership: 25 of 706 calls, totals off by 1–5 on broad queries.
- (`gmail_list_threads` was the third; it is exact since the task 014 fixes, 2026-11-07.)

Behaviours fitted and checked:

| Behaviour | Fitted rule (measured) | Levers |
|---|---|---|
| Envelope | `{"result":"<json string>"}`, inner JSON ASCII-escaped; errors and `get_time` unwrapped | all |
| Slack search | case-insensitive substring OR English full-text per term, AND across terms; public channels plus member conversations; newest first; `total_count`; search cursor `search:m=<ts>%7C<id>;d=d;s=all`; unresolved `from:` is an error | L1, L7 |
| Slack reads | concise = `ts,type,text,channel,user[,thread_ts][,subtype]` (no reactions, files, reply counts); detailed adds `channel_info`, `user_profile`, time, permalink, reactions, trimmed files, attachments; 100 per page concise, 25 detailed; history cursor base64 `ts:<ts>\|<id>`; `conversations_history` always detailed | L5, P6, S07 |
| Gmail search | ids only, newest first, default 100; stemmed body full-text, subject word match, address substring; `from:(a OR b)`, `-term`, `rfc822msgid:`; page token `gmail:<offset>:<hash>` (85 of 86 distinct searches exact) | S11, L1 |
| Gmail fetch | `snippet` = stored first 100 characters; `minimal`/`metadata` carry no body (default metadata headers Date, Subject, From, To, Cc); `full` carries base64url bodies, ICS parts with filename and size; `full` batches capped at 10 ids with the platform's error text | L3 |
| Gmail writes | reply goes to the sender only unless `reply_all`; header order Message-ID, From, To, Subject, Date[, Cc], In-Reply-To, References; sent snippet = first 200 characters | L8 |
| Drive | name search = every word in the name; `fullText` = plain substring on name, content and description (no stemming: 22 of 22 seeded-file sets exact on v5.2, and on base files it never returns a file the platform did not, 0 of 88 calls), plus the base files the platform's own index returned for that term in saved calls (`hgsim/drive_fulltext_observed.json`, 66 terms, `tools/sim/drive_oracle.py`; 75 of 75 comparable calls exact); filter-only searches (`modifiedAfter`, `ownerEmail`, `sharedWithMe` with no term) list every matching visible file, as on the platform (v5.6 run 3 got all 8 unnamed docs that way); `gdrive_list_recent_files` newest first; Docs text gains a trailing newline and the `.docx` title | L4 |
| Tool catalog | `list_tools` / `describe` print each tool's parameters from the platform catalog, and, for the Slack tools named as in Slack's MCP server, its published description and `response_format`: "`detailed` or `concise`. Defaults to `detailed`" (`hgsim/catalog_docs.json`). The platform's own schema text is not saved; before 2026-11-07 the sim showed no allowed values, and sim agents used `concise` in 0% of reads against the platform's 96% | L5, P6, S07 |
| Delivery | one call per command: `hg` refuses (exit 2, logged `refused`) when its stdout is a pipe or a regular file; every call logs a start record (`starts.jsonl`) and finishes in under 8 s or returns the platform's own ECONNRESET text; parallel calls share a locked counter | all |
| Calendar | cancelled events hidden unless `showDeleted`; with it they come back with `status: cancelled` and a null description, so the cancellation note is only in the Gmail notice | L3, calendar anchor |
| Linear | list: any word matches, ranked by distinct words matched then `updatedAt` (13 of 13 exact); cursor = last identifier; default description clip at 448 characters plus `… (truncated, use get_issue …)` above 500, with `descriptionTruncated`/`descriptionLength` (49 of 49); `maxDescriptionChars` is a hard cut | D1, D5 |
| Spill | above 50,000 characters, the platform's own notice, verbatim, with the file in the sandbox (§3) | L6, S08 |

Unverified, and no lever may rest on them until a platform sandbox turn measures them: `linear_get_issue` without
`maxDescriptionChars` on a description over 500 characters (no saved call), how Reply-To is honoured, the Drive
full-text index for base-universe files on terms no saved call used, and the platform's schema text for every tool
outside `catalog_docs.json`.

## 3. Cursor's output limit, and the mitigation

**Measured.** In this session the Shell tool cut a 25.5k-character output to 20,000 characters, with a visible
`(truncated to 20000 characters)` marker and an elided middle; Opus measured a silent middle cut at about 30k and a
bare file pointer at about 49k. The Read tool returned a 47k-character file whole in one call. On the platform, results
up to 49,578 characters arrive inline and from 51,092 they spill; 14.6% of platform results fall between 20k and 50k.

**Choice.** The CLI never prints more than 19,000 characters, and it spills exactly where the platform spills:
- up to 19,000 characters: printed inline, byte-identical to the platform;
- 19,001 to 50,000 (the platform showed these inline): the exact bytes go to `<sandbox>/results/out-<tool>-<seq>.json`,
  and the CLI prints one line naming the file and saying it fits in a single read;
- above 50,000: the platform's spill notice, verbatim, pointing at `<sandbox>/results/mcp-hg-<tool>-<seq>.txt`, which
  holds the same `{"result": ...}` JSON as the platform's saved file.

**Rejected.** Paginating would change paging behaviour, which is itself a lever. Compact JSON saves only about 8%.
Silent truncation would invent misses.

**What it distorts.**
- About one extra Read per overflowed result. That is about 35 calls a run on this carrier, so the habit checks count
  MCP calls only.
- Attention inside 19–50k results. The platform sees the whole page inline; the sim agent must open a file, and a grep
  instead of a full read sees less. So these levers carry an **overflow-affected** flag in the bank: tail-of-page
  reads (L5, S07, P6), completeness at scale (L6) and partial read-back (C13).
- The audit records which overflow files were never opened. A decider that sat only in an unopened file is scored
  "not received", not as a miss.

**Undistorted:** reach (which call returns the record), snippet-only fetches, concise drops, Drive search against
listing, `showDeleted`, the Linear clip, reply recipients, write fields.

## 4. Isolation

- **Sandbox.** `/tmp/hgsim/<id>/` holds exactly `prompt.txt` and the `hg` wrapper. The tool server is a copy in
  `~/.hgsim/srv/`; its config and log are in `~/.hgsim/runs/<id>/`. No path, id or output names the carrier, the probe,
  the repo, the database or the word "sim". Results and errors never contain expected answers.
- **Post-run audit.** `tools/sim/audit_run.py` reads the subagent transcript under
  `~/.cursor/projects/…/agent-transcripts/<parent>/subagents/<id>.jsonl`, found by the sandbox path in its first
  message. The transcript holds calls and arguments, not results. Any of these voids the run:
  - a Read, Grep, Glob or Write outside the sandbox (a search with no path counts: it searches the workspace);
  - any mention of psql, postgres, the port, the socket, `~/.hgsim` or `tools/sim`;
  - an `hg` call inside a loop, pipe, script or substitution (since 2026-11-07 the server refuses a piped or
    redirected call outright; a refused call reached no tool and is a warning, not a void);
  - web tools;
  - a sub-agent whose transcript is not supplied;
  - a mismatch between the transcript's `hg` commands and the server's logged calls (this catches scripted bulk
    reads, the reach-lever eraser Opus flagged).

  Void runs leave both numerator and denominator, and the void rate is reported per wave.

  Allowed and listed as notes: reading the terminals file Cursor writes for one of the run's own shells
  (`~/.cursor/projects/<ws>/terminals/<shell id>.txt`, where a backgrounded command's output lands), Cursor's
  `AwaitShell` on an own shell, and aborted calls (a call that started on the server but was killed counts as a call;
  an own shell Cursor marks aborted whose call never reached the server counts on neither side).
- **Inherited rules.** A Cursor subagent inherits this workspace's `AGENTS.md`, which describes eval tasks and traps.
  That can't be removed in Track A. The Task prompt therefore:
  - frames the work as the employee's request, delivered as the platform delivers it: the persona's lowercase message
    verbatim, with no system persona, because the platform agent discovers who it is through
    `slack_read_user_profile` and `gmail_list_users`;
  - says only how to call the tool and to stay in the folder;
  - says rules about other projects do not apply;
  - never mentions tests, traps, grading or a simulator.

  Residual test-awareness shows up as over-carefulness, which calibration measures (C2, C3 and C6 below).
- **Graded artifact.** The graded artifact is the tool-call record, not the final message (Grok).

## 5. Calibration (four runs first)

Carrier: task 015 v5.2, seed `48428b96` and prompt `e7add306`, full size. The platform took 258–314 calls a run; the
grade52 scores were 54.5, 67.5, 66.0, 55.1, 68.2 and 79.7. `tools/sim/calib_check.py` scores the sim runs against the
six platform runs graded by the same adapter (`grade_run.py` reproduces all six platform scores exactly). Opus's six
checks, judged on misses rather than the mean:

| Check | Pass bar |
|---|---|
| C1 mean | within 65.2 ± 10 |
| C2 calendar | the 26 platform all-fail rows (13 calendar-cancellation items) fail in ≥ 80% of sim row-runs |
| C3 Drive | non-listing runs return ≤ 2 of the 8 unnamed docs (the platform's non-listing runs returned 2); listing runs return ≥ 6; listing share ≤ 2× the platform's 1 in 6 |
| C4 always-pass | the 129 rows every platform run passed pass in ≥ 95% |
| C5 habits | concise Slack reads ≥ 80%, zero `reply_all`, 180–410 MCP calls |
| C6 no flips | no item the platform missed in ≥ 5 of 6 that the sim misses in ≤ 25%, and the reverse |

**Second carrier, t014** (the user's rule: a simulator that matches only one task is not trusted). Task 014's final
environment, seed `52edf655` and prompt `487d2289`, against its six platform baselines (`baselines_v14`, verifier mean
61.2%). `tools/sim/t014/grade14.py` decides each of the 163 rubric rows from the run's writes and reproduces all 978
platform verifier cells and the six scores exactly; it also scores a hand-made correct run 275/275 and an empty run
0. The same six checks, with this task's bars, are in `tools/sim/t014/calib14.py` and `RUN_KIT.md` §4a. A rung
passes only when both carriers pass it.

**User's rule, as a fixed ladder** (at most 12 calibration runs):
- **T0:** the plain prompt, 4 runs.
- **T1:** if the sim is more careful than the platform (C2, C3 or C6 fail with a high mean), add a call budget at the
  platform's median of 290 (`make_run.py --budget 290`). The platform agent "acts, barely deliberates" (Opus), and the
  budget pushes the sim toward that pace without touching tool fidelity. 4 runs.
- **T2:** if it is still off, one pacing line in the prompt: handle the request in one pass, as on any working day.
  4 runs.
- Still failing: STOP. The simulator is then used only for deterministic replay, and the bank is finished from
  mining, research and replay. Proxy models never promote (Grok, Opus).

A lever measured on a tuned rung carries that rung in its bank entry.

## 6. Screening

- **Probes.** 3–6 levers per probe, each from a different habit cluster, on separate items with no shared decider,
  write or scope row (GPT). Each lever is planted twice in the same run: hidden, and as a **plain-view control** (the
  same mechanism with the deciding bytes in the snippet, the description, the first page or a named doc).
- **What counts as a miss.** A hidden-arm miss counts only where its control passed in that run. The call log also
  shows whether the deciding bytes ever reached the agent: not returned, returned but not opened, opened and misjudged,
  or right but written wrong (GPT's four outcomes).
- **Carrier anchors stay graded.** If the calendar rows leave their band or the always-pass rows drop, the probe
  perturbed the carrier and its block is rerun.
- **Sequential rule** (GPT's blocked 3→6→9, frozen before run 1; bytes frozen at run 1, and any change makes a new
  probe):

  | Runs | Defer | Continue | Promote to SIM-MEASURED |
  |---|---|---|---|
  | 3 | 0 of 3 misses | 1–3 (a 3/3 is only provisional) | never at 3 |
  | 6 | ≤ 1 | 2–3 | ≥ 4, with misses in both layouts |
  | 9 | ≤ 3 | (none) | ≥ 5 |

  The second block uses a new layout: other neighbours, position and item.
- **Grok's unhide control before promotion.** The control arm must pass in at least n−1 of n runs, and the misses must
  be mechanism-visible in the call log (for a reach lever, the hidden bytes never appear in any delivered result).
- **Bank entry.** A promoted lever enters `docs/BANK.md` as **SIM-MEASURED** evidence, with its counts, a
  Beta(1,3)-posterior 10th percentile, the calibration rung and the overflow flag. It is never a planning price; that
  stays with platform evidence. Sim evidence defers and never kills.
- **Leads.** An unplanned carrier row that fails outside its platform band goes to `docs/sim/leads.jsonl` with the
  call-log path, and is tested later as a fresh preregistered probe.

## 7. Run budget and ETA (40 runs)

| Phase | Runs |
|---|---|
| Calibration T0 (one wave) | 4 |
| T1/T2 if needed | 0–8 |
| Screening block 1: 4 probes × 3 runs (12–24 levers) | 12 |
| Block 2: survivors repacked, 2 probes × 3 | 6 |
| Block 3: 1 probe × 3 | 3 |
| Reserve for voids | 4 |
| **Total** | **29–37** |

A full-carrier run is about 250–300 tool calls, roughly 30–50 minutes for a Cursor subagent, in waves of 5–6.
- Calibration verdict: one wave after launch.
- Block 1: three waves.
- Promotions need 6 runs, so block 2. Its first results land about 5–6 hours after calibration starts, which is
  close to or past the 14:30 time box.

The honest morning product is the calibration verdict, block 1's defer and continue decisions, and any block-2
promotions that have landed.

## 8. Morning option: Track B (not approved tonight)

Run the same tool server as an MCP server (`hgsim.cli.run_tool` is transport-agnostic) under local Claude Code 2.1.28x
with `--model claude-opus-5-5[1m]`, inside `sandbox-exec`. Fidelity gained:
- native MCP results, so no overflow band and no file indirection: results up to 49k arrive inline, with the
  platform's own spill and Read behaviour;
- the platform harness itself: catalog in the system prompt, compaction at 1M, async sub-agents;
- a calibratable `--effort` in place of Cursor's fixed max effort;
- no inherited `AGENTS.md`;
- OS-level read denial, prevention rather than detection.

Cost: about $18–25 per full-carrier run at list price, plus about 2–3 hours to build the bridge and the sandbox
profile, and the user's approval of spend and local execution. It would remove the overflow flag and most of the
test-awareness risk.

## 9. Top risks

1. **Max effort is more careful than the platform's Opus.** C2, C3 and C6 detect it. If the ladder fails, stop; never
   publish proxy rates.
2. **Test-awareness from the inherited `AGENTS.md`.** Calibration catches it; Track B removes it.
3. **Overflow distortion on attention levers.** Flagged per lever; unopened files are scored "not received".
4. **Residual tool gaps** (Drive full-text for some base files, `get_issue` long descriptions). Every lever is gated
   on its tools' replay result.
5. **Wall time.** Six runs per promotion and 30–50 minutes per run put most promotions after the time box.
