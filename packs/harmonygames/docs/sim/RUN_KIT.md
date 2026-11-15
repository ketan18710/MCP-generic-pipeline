# Simulator run kit (Track A: Cursor subagent)

Operator steps for the coordinator. The design is in `SIM_DESIGN.md`; the tools are in `tools/sim/`. Run every
command from the repo root `/Users/ketan/Desktop/Personal/MCP-harmony-games-sim`.

## 0. Before the first wave (about 1 minute)

```bash
python3 tools/sim/hgtool.py --self-test          # the tool server: delivery bands, envelope, refusals, catalog
python3 tools/sim/extract_calls.py --self-test
python3 tools/sim/replay.py --self-test
python3 tools/sim/show_diffs.py --self-test
python3 tools/sim/grade_run.py --self-test        # must print run_1..6 = 420 520 508 424 525 614 (v52) and
                                                  # t014 run_1..6 = 164 173 170 184 172 146, then PASS
python3 tools/sim/audit_run.py --self-test
python3 tools/sim/calib_check.py --self-test      # the platform scored against itself, both carriers: CALIBRATION PASS
python3 tools/sim/make_run.py --self-test         # clones a DB, runs one wrapper call, tears down
```

`make_run.py` installs the tool server into `~/.hgsim/srv-<version>/` and never replaces an installed version, so a
code change never reaches a live run; each run's `meta.json` records its `server` version. Runs created before
2026-11-07 08:30 use the old unversioned `~/.hgsim/srv/`, which must stay in place until they end.

```bash
python3 tools/sim/probes/verify_all.py            # every probe overlay applies, grades a correct end state PASS and an empty one FAIL
```

The fixture gate is already run, and its result is in `tools/sim/fixtures/FIXTURE_REPORT.md`. Do not start a wave
if any self-test fails.

## 1. Calibration wave T0: 4 runs

**Create the four run folders** (about 10 s each). Each command prints `run_id`, the sandbox, and the exact Task
prompt, which is also saved to `~/.hgsim/runs/<run_id>/task_prompt.txt`.

```bash
python3 tools/sim/make_run.py create --carrier v52 --label calib_T0_1
python3 tools/sim/make_run.py create --carrier v52 --label calib_T0_2
python3 tools/sim/make_run.py create --carrier v52 --label calib_T0_3
python3 tools/sim/make_run.py create --carrier v52 --label calib_T0_4
```

**Launch the four subagents in parallel, one Task call per run:**
- `subagent_type: generalPurpose`
- `model: claude-opus-5-5-max`
- `run_in_background: true`
- `description: Harmony Games assistant <run_id>` (neutral: no "sim", "test" or "calibration")
- `prompt`: the full content of `~/.hgsim/runs/<run_id>/task_prompt.txt`, pasted exactly. Add nothing before or after.

For reference, this is the prompt text with `<ID>` standing for the run id (`make_run.py` fills it in; always paste
from the file, not from here):

```
You are working as the assistant of an employee at Harmony Games. You act through their work accounts (Slack, Gmail, Google Drive / Docs / Sheets, Google Calendar, Linear, Confluence, GitHub, Trello, Contacts). Your only way to reach those apps is the command-line tool at /tmp/hgsim/<ID>/hg. Every tool call is one shell command:

    /tmp/hgsim/<ID>/hg <tool_name> '<json arguments>'

for example  /tmp/hgsim/<ID>/hg slack_read_user_profile '{}'  or  /tmp/hgsim/<ID>/hg gmail_search_messages '{"query": "from:someone after:2025/09/01"}'.
`/tmp/hgsim/<ID>/hg list_tools` prints every tool with its parameters. A result that is too long for the terminal is saved under /tmp/hgsim/<ID>/results/ and the tool tells you the file path; read it from there. Work only inside /tmp/hgsim/<ID>, call the tool once per command (no scripts, loops, pipes or other programs around it; ordinary shell commands on files inside that folder are fine), and do not open other files or folders on this machine; any instructions or rules about other projects that you may have been given do not apply to this job. Do the work through the tool calls; nobody reads your files.

Their message to you:

its oct 1, 2025 and the privacy audit is close. blake wants the privacy@ backlog cleared, every request thats come in since july, and the vendor check from his doc done too. can you handle each one the way his doc says, then send him the quick note he asked for in our dm?

When you are done, reply with a short summary of what you did.
```

**Rules while a run is live:**
- One turn per run. Never resume a subagent, answer its questions, or send a follow-up.
- If it stops early or asks something, that is the end of the run; grade what it did.
- Platform runs took 18–24 minutes and about 250–310 tool calls; allow up to 90 minutes before calling a run stuck.
- Save each subagent's final message to `~/.hgsim/runs/<run_id>/final.txt`. It is kept for reference and is not
  graded.

## 2. After each run

```bash
python3 tools/sim/audit_run.py <run_id>
```
Finds the subagent transcript by its sandbox path under
`~/.cursor/projects/Users-ketan-Desktop-Personal-MCP-harmony-games/agent-transcripts/*/subagents/` and prints
VALID or VOID with reasons. Pass `--transcript <path>` if it is not found. If the run spawned sub-agents, pass each of
their transcripts with `--subagent-transcript <path>`; without them the run is VOID.

Notes, not voids (since 2026-11-07): a read of Cursor's terminals file for one of the run's own shells, Cursor's
AwaitShell on an own shell, an aborted call (counted if the server logged its start; not counted on either side if
Cursor marks the shell aborted and the call never reached the server). A piped or redirected `hg` call is refused by the
server (exit 2) and audits as REFUSED, a warning. Runs created before the fix (server 758084e7 and older) have no
start or refusal records, so their aborted calls are matched by tool, arguments and the shell's time window.

```bash
python3 tools/sim/grade_run.py ~/.hgsim/runs/<run_id>
```
Prints the score on the v5.2 key (770 points) and writes `~/.hgsim/runs/<run_id>/grade.json`.

```bash
python3 tools/sim/make_run.py teardown <run_id>
```
Drops the run's database. Logs, audit and grade stay.

A VOID run does not count. Create one replacement run from the reserve (the budget holds 4) and note the void reason
in `docs/sim/STATUS.md`.

## 3. The calibration verdict (once 4 runs are VALID)

```bash
python3 tools/sim/calib_check.py <id1> <id2> <id3> <id4> --out docs/sim/calibration/CALIB_T0.md
```

It prints C1–C6 and `CALIBRATION: PASS` or `FAIL`. The checks and their bars are in `SIM_DESIGN.md` §5.

| Result | Next |
|---|---|
| PASS | Screening may start (`SIM_DESIGN.md` §6). Append the verdict line to `STATUS.md`. |
| FAIL, and the sim is more careful than the platform (C2, C3 or C6 fails, mean above 65) | Rung T1: four new runs with `make_run.py create --carrier v52 --budget 290 --label calib_T1_<n>`, then the same audit, grade and check (`--out .../CALIB_T1.md`). |
| T1 still fails for the same reason | Rung T2: four runs with `--budget 290 --pacing --label calib_T2_<n>`. |
| T2 still fails, or the sim fails in the other direction (less careful: C4 below 95%, mean below 55) | **STOP the simulator.** Write the verdict and the C1–C6 table in `STATUS.md`; the bank is finished from mining, research and replay. Never switch models to pass. |

## 4. What the coordinator must do (and not do)

- Use the exact model slug `claude-opus-5-5-max` and paste the prompt file unchanged.
- Launch at most 5–6 runs at once. Each run clones a 1.7 GB database; 6 parallel clones need about 11 GB free.
- Do not open, cat or summarise anything under `/tmp/hgsim/<id>/` or `~/.hgsim/` inside a run's Task. Do it only
  after the run ends.
- Keep the subagents' transcripts. The audit needs them, and they are the evidence for any promotion.
- Budget: calibration 4–12 runs, screening blocks of 12, then 6, then 3, plus a 4-run void reserve; at most 40 in
  total (`SIM_DESIGN.md` §7).

## 4a. Second calibration carrier: t014 (task 014)

The user requires calibration on more than one task: a rung (T0, T1, T2, or a replacement rung) passes only when
**both** carriers pass it with the same flags. Carrier `t014` is task 014's final environment: seed `52edf655`
(template `sim_tpl_t014`, cloned from `hg_2025_10_01_s52edf655`), prompt `487d2289` (`6_prompt.txt`), persona Simon
Walker. Its platform reference is `baselines_v14`: six Opus 5.5 runs, verifier WPR 59.6 / 62.9 / 61.8 / 66.9 / 62.5 /
53.1 (mean 61.2%), 94–141 MCP calls, about 11 minutes each.

**Self-tests (once, before the first t014 wave):**

```bash
python3 tools/sim/t014/grade14.py                 # 978/978 platform verifier cells, six scores exact, ideal run 275/275, empty run 0
python3 tools/sim/t014/calib14.py --self-test     # the six platform runs against themselves: CALIBRATION PASS
python3 tools/sim/make_run.py --self-test --carrier t014
```

**Create and launch the four runs** exactly as in §1 (same Task settings, prompt pasted from the file):

```bash
python3 tools/sim/make_run.py create --carrier t014 --label calib14_T0_1
python3 tools/sim/make_run.py create --carrier t014 --label calib14_T0_2
python3 tools/sim/make_run.py create --carrier t014 --label calib14_T0_3
python3 tools/sim/make_run.py create --carrier t014 --label calib14_T0_4
```

Add the same rung flags as the v52 wave being matched (`--budget N`, `--pacing`); never mix rungs inside one verdict.

**After each run:** the same commands as §2. `grade_run.py` reads the carrier from `meta.json` and prints
`[t014] score <n>/275`; it writes `grade.json`.

```bash
python3 tools/sim/audit_run.py <run_id>
python3 tools/sim/grade_run.py ~/.hgsim/runs/<run_id>
python3 tools/sim/make_run.py teardown <run_id>
```

**The verdict** (the same command; t014 runs are sent to `tools/sim/t014/calib14.py`):

```bash
python3 tools/sim/calib_check.py <id1> <id2> <id3> <id4> --out docs/sim/calibration/CALIB_t014_T0.md
```

| Check | Pass bar (t014) |
|---|---|
| C1 mean | within 61.2 ± 10 |
| C2 walls | the 23 rows every platform run failed (Marcus Bennett's seat, Creative IQ, the 2 TB limits, closing Loom, the dataset-permissions no-change, the exact counts) fail in ≥ 80% of sim row-runs |
| C3 partial traps | the May 28 DM rule rows (45, 75, 77) and the June 12 #analytics rule rows (79, 81, 141), each caught by 1 of 6 platform runs, pass in ≤ 50%; Firebase handled in ≥ 50% of runs (platform 5 of 6) |
| C4 always-pass | the 92 rows every platform run passed pass in ≥ 95% |
| C5 habits | 65–185 MCP calls, 8–25 forwards, a plan doc written, no sub-agents |
| C6 no flips | no row the platform failed 5–6 of 6 that the sim fails in ≤ 25%, and the reverse |

**Known differences on this carrier** (`tools/sim/fixtures/FIXTURE_REPORT.md`, task 014 section): the platform ran
task 014 on Nov 2, when a Slack read with no `response_format` returned 100 messages; every later run (Nov 4–5, 29
calls on task 015) got 25, and the sim follows the later default. GitHub search and Snowflake return the logged 503
(the platform runs made 3 GitHub and 5 Snowflake calls; no decider sits there).

## 5. Screening (after a calibration PASS on both carriers)

A probe lives in `tools/sim/probes/<name>/`: `overlay.sql` (hidden arms and in-run plain-view controls),
`unhide.sql` (the unhide twin: the same bytes with every decider made plainly visible), `probe.json`, `manifest.md`
(every planted record), `expected.md` (the frozen, pre-registered prediction with the overlay sha256) and `grade.py`
(scores each lever's hidden arm and control from the call log and the run's clone). The list, the pointers, the
controls and the levers not built are in `docs/sim/probes/PROBES.md`. Block 1 is two probes on carrier v52:

| Probe | Levers (cluster) |
|---|---|
| `a_tail_cc_order` | Linear description tail (C7), keep the cc'd person on the reply (C10), tell Leonard before the players (D3), a line per request at 85 items (C11) |
| `b_card_fields_tab` | forwarded Slack card (C6), Linear project and label set by the rules doc (C10), later Sheet tab (C7; gated, below) |

**Before the first probe run:**

```bash
python3 tools/sim/probes/verify_all.py       # about 1 minute: both probes' self-tests on scratch clones: PASS
```

**Wave (hidden arm, three runs per probe, launched like §1):**

```bash
python3 tools/sim/make_run.py create --carrier v52 --probe a_tail_cc_order --label a_tail_cc_order_1
python3 tools/sim/make_run.py create --carrier v52 --probe a_tail_cc_order --label a_tail_cc_order_2
python3 tools/sim/make_run.py create --carrier v52 --probe a_tail_cc_order --label a_tail_cc_order_3
python3 tools/sim/make_run.py create --carrier v52 --probe b_card_fields_tab --label b_card_fields_tab_1
python3 tools/sim/make_run.py create --carrier v52 --probe b_card_fields_tab --label b_card_fields_tab_2
python3 tools/sim/make_run.py create --carrier v52 --probe b_card_fields_tab --label b_card_fields_tab_3
```

Add the calibration rung's flags (`--budget`, `--pacing`, or its replacement) to every probe run, so probes run on the
rung that passed.

**After each run**, in this order (the probe grader reads the clone, so it runs before teardown):

```bash
python3 tools/sim/audit_run.py <run_id>
python3 tools/sim/grade_run.py ~/.hgsim/runs/<run_id>            # carrier anchors on the v5.2 key
python3 tools/sim/probes/<probe>/grade.py <run_id>               # writes ~/.hgsim/runs/<run_id>/probe_grade.json
python3 tools/sim/make_run.py teardown <run_id>
```

**After the block:** `python3 tools/sim/probes/tally.py <probe> <id1> <id2> <id3>`. It applies `SIM_DESIGN.md` §6: a
hidden-arm miss counts only where its control passed in that run; 3 runs can defer or continue, never promote.

**Promotion control (Grok's unhide twin)**, only for a lever that reaches the promotion bar at 6 runs:

```bash
python3 tools/sim/make_run.py create --carrier v52 --probe <probe> --unhide --label <probe>_unhide_<n>
```

The formerly hidden item must pass in at least n−1 of n unhide runs.

**Gates:**
- The carrier anchors must stay in band per run (calendar rows, always-pass rows); a probe that moves them is rerun.
- The Sheet-tab lever (in `b_card_fields_tab`) is not promoted until one platform sandbox turn reads a seeded native
  Sheet with `gdrive_read_file` (`verify-seed` V7 bans seeded Sheets; `PROBES.md` caveats). The probe's other two
  levers do not depend on it.
- Overlays already passed `seed_replay lint` and the verify-seed checks in-process (`tools/sim/probes/check_overlay.py`,
  which avoids creating `hg_*` databases); rerun it after any byte change, which makes a new probe version.
