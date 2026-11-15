# Simulator design: Opus 5.5 member (2026-11-07)

**Bottom line.** The platform agent is Claude Code 2.1.280 running `claude-opus-5-5[1m]` against an MCP server, and
`claude` 2.1.285 is installed here. Screen in that harness (Track B), against one Postgres-backed tool server, inside
a kernel sandbox. Keep the Cursor subagent (Track A) as a fallback for a restricted set of levers. Both tracks share
one server, grader and calibration. This disagrees with the brief's hard constraint, for the measured reasons in §0.

## 0. Measured facts the design rests on

From the six v5.2 baselines (`task/evidence/runs/baselines_48428b96/`) and tests run today:
- **Harness:** `bypassPermissions`, 23 built-in tools (Bash, Read, Task…), `hg` (358 tools), `peer_agents` (6).
  Bash runs 4–40 times per run (base64 Gmail bodies, python or jq on spilled results); Read, Grep and Glob, never.
  3 of 6 runs used async sub-agents.
- **Effort:** 258–314 calls, 18–24 minutes and $18–25 at list price per run, but only about 16k–29k thinking tokens
  in total (median about 100 per step). The platform agent acts; it barely deliberates.
- **Compaction:** every run compacted once at about 1.0M tokens, after 87–125 calls.
- **Results:** wrapped as `{"result":"<JSON string>"}`. Up to 49,294 characters arrive inline; from about 51k they
  spill to a file with one of two notices (26 of 1,578 results).
- **Cursor:** 16k characters of Shell output arrive whole; at 30k the middle is silently cut to 20,000 characters; at
  49k only a file pointer arrives. 14.6% of platform results (230 of 1,578) fall in the 20–50k band: Slack reads,
  Gmail batches, Slack and Drive searches, the tools the levers depend on.
- **Cursor leaks:** a subagent inherits the parent workspace's `AGENTS.md` (I see its traps, seeds and rubric rules
  now) and the transcripts path. Its transcript logs calls and arguments, not results.
- **Stale catalog:** the saved catalog has no `response_format` or `format`, and says `channel` where runs pass
  `channel_id`. Fit the server to the trajectories, not the catalog.

## 1. How I would behave as the Cursor subagent

- **I'd know it's a test.** From this repo, `AGENTS.md` gives it away. From a clean folder, a CLI in `/tmp` still
  hints at one, and suspicion makes me more thorough (list Drive, open notification bodies, page DMs).
- **I'd read the plumbing.** I'd `cat` the wrapper, read the CLI source when a result looks wrong, and open any data
  folder it names. Geranium's wrapper names both `probe_P15` and its data path.
- **I'd bulk-read.** With a shell CLI, looping over 80 thread ids into grep is the efficient move, and it erases every
  reach lever. The platform agent can't script MCP calls.
- **I'd verify more.** At max effort I'd miss less than the platform on reach levers, but more wherever Cursor cuts a
  20–50k result. Both biases are invisible unless calibrated.

## 2. Architecture

- **One tool server** (`hgsim`, Python, out of process, on a Unix socket):
  - Per probe, a read-only Postgres copy of `hg_2025_10_01` with carrier seed and overlay, made by `localdb.py`.
  - Per run, an in-memory write overlay: the run's own writes show on re-read (Linear ids from ENG-2367). The clock
    starts at 2025-10-01T07:00Z and advances with wall time.
  - Every call is logged with its full result.
- **Track B:** a 15-line MCP bridge for `claude -p --output-format stream-json --model 'claude-opus-5-5[1m]' --effort
  <calibrated> --permission-mode bypassPermissions --max-budget-usd 6`, with version 2.1.280 pinned.
- **Track A:** a CLI shim, `/tmp/hgw/<random>/hg <tool> '<json>'`.
- **Output:** platform stream-json trajectories, so `grade52.py`, `count_calls.py`, `trap_replay.py` and
  `baseline_gate.py` run unchanged.
- **A probe is real seed SQL**, checked by `seed_replay lint` and `localdb.py verify-seed`, so promoted bytes paste
  into a platform task unchanged.

## 3. Isolation

**Track B prevents.**
- `claude` runs under `sandbox-exec`: no reads under `/Users/ketan` except the run home and Claude's own config, no
  TCP to Postgres (port 54316), only the API and the run's socket. The server stays outside; `HOME` is the run home.
- The stream-json `init` line must match the platform's tools and MCP servers, with no user hooks or `CLAUDE.md`.
  Don't use `--bare`: it sets `CLAUDE_CODE_SIMPLE`, so check the tool list rather than assume.
- A denied read on seed, key or repo paths voids the run.

**Track A detects.**
- **Clean launch:** waves start from a Cursor window on an empty folder (no rules, skills or old transcripts). The
  runner sees only run ids and prompts.
- **Nothing to find:** the shim holds only a socket path and token, and no path or id says "sim" or "probe".
- **Stated rule:** one tool call per command, no scripts or pipes, no other files.
- **Audit:** every Shell command is either exactly one shim call (no `|`, `;`, `&`, `$(` or `>` outside the quoted
  JSON) or touches only the run folder. Shim calls reconcile 1:1 with the server log, so a script shows up as
  unmatched calls. A violation voids the run; the void rate is reported per wave.
- **No silent cuts:** results over 19k characters go to a file, announced with the platform's spill notice.

## 4. Fidelity list

| Must be exact | Platform fact | Levers |
|---|---|---|
| Envelope, spill | `{"result":…}`; inline up to 49.3k characters, then a file plus one of two notices | all; S08, L6 |
| Gmail search | ids only, newest first, `max_results`, `after:` grammar | S11, L1 |
| Gmail metadata | `snippet` = first 100 characters, whitespace collapsed; full bodies are base64url | L3 |
| Reply | sender only unless `reply_all` (0 of 481 replies used it); Reply-To unknown | L8 |
| Slack reads | 100 per page with cursor; concise drops reactions, files and reply counts | L5, P6, S07 |
| Slack search | concise fields, `total_count`, order, `in:#channel`, member-only | L1, L7 |
| Drive | name search vs `fullText` vs `list_recent_files` | L4 |
| Calendar, Linear | `showDeleted` and other defaults; the description clip | L3, D1, D5 |
| Clock, harness | 07:00Z plus wall time; own writes visible; 387 tools; compaction at 1.0M | D3–D5, all |

**How to copy:** replay about 4,000 read calls from the saved runs on this universe (v5.2, v56, v6j, task 014)
against each seed's DB copy, diffing after normalising write ids and the clock. Gate: at least 99% byte-identical
per lever-path tool, and 100% on envelope, spill class, order and paging. A lever runs only if its tools pass.
Unknowns (descriptions, Reply-To, defaults) come from one platform sandbox turn.

## 5. Calibration

- **C0, tool replay:** free.
- **C1, effort:** three short Track B runs at low, medium and high effort; pick the one nearest the platform's
  per-step thinking (median about 100 tokens) and calls per run.
- **C2, behaviour:** 4 runs (6 if borderline) of full v5.2 (seed `48428b96`, prompt `e7add306`), graded by
  `grade52.py`. All six checks must pass:
  1. Mean score within 65.2 ± 10 points (platform SD about 9).
  2. The 26 all-fail calendar-cancellation rows fail in at least 80% of row-runs.
  3. Unnamed Drive docs fail when Drive isn't listed and pass in at least 70% of runs that list it; the sim lists
     Drive no more than twice as often as the platform.
  4. The 129 rows that passed in all 6 platform runs pass in at least 95% of row-runs.
  5. Habits in range: at least 80% concise Slack reads, no `reply_all`, 180–410 calls, compaction, 8k–60k thinking
     tokens.
  6. No inversion, Geranium's failure (its stand-in missed a lever in 12 of 16 runs that platform Argon avoided in 3
     of 3): no mechanism missed in 5 or 6 of 6 platform runs but at most 1 of 4 sim runs, or the reverse.
- **Holdout:** v56 and v6j, 2 runs each, if the budget allows.
- **Fallback:** a Track A that is only more careful (passes 4 and 6, fails 2 or 3) may promote, never drop.
- **Discovery only:** effort-cutting prompts and weaker proxies (Sonnet 5.5 high) never promote; proxy miss rates
  don't transfer lever by lever.

## 6. Cost and leads

- **Full task 015** (about $20 a run, compacts): calibration only.
- **Reduced carrier A:** Simon, about 12 items, about 50–80 calls, no compaction, roughly $2–3 a run (the first run
  measures it). **Carrier B:** another persona and genre, for confirmation.
- **Per probe:** 3 levers from 3 different habit clusters, each with a paired control (decider in plain view). A miss
  counts only where its control passed.
- **Free first:** the replay kill pass on saved runs. L6 and compaction-driven levers need saved-run re-grading plus
  one scale probe.
- **About 30 candidates:** about 66 runs, about $250 at list price (Track A roughly 1.5×).
- **Leads:** every run is graded on all items. An unplanted item missed twice becomes a card in `leads.jsonl`: reach
  or attention (from the server log), the tool and offset, any unread spill region, and search words against decider
  words.

## 7. Statistics

Prior Beta(1.8, 4.2), the bank's six pseudo-runs at 0.30; 3-run stages, at most 9, boundaries fixed before run 1:

| Runs | Promote: P(miss rate ≥ 0.30) ≥ 0.85 | Defer | Continue |
|---|---|---|---|
| 3 | 3 of 3 (0.92) | 0 of 3 (0.20) | 1–2 |
| 6 | 4 or more (0.90) | 1 or fewer | 2–3 |
| 9 | 5 or more (0.89) | 2 or fewer | 3–4: splitter, priced at its 20th percentile |

**Against early-winner inflation:**
- Bytes, prompt and grader are frozen at run 1; any change makes a new probe.
- Decided levers keep collecting runs, and those runs count.
- The bank price comes from a fresh 3-run confirmation on carrier B, never the decision runs; 0 of 3 sends a lever
  back.
- At most about 1 in 7 promotions is false before confirmation.
- Sim evidence defers; it never kills.

## 8. ETA and top 5 risks

**ETA: about 12 hours from go.** Server and replay gate 5 h (screen only passing tools if not green by hour 6),
canaries 1 h, C2 1.5 h, about 10 waves of 5 runs 3.5 h, confirmation and write-up 1 h. First promotions near hour 9;
in the morning the user runs one reduced probe 3 times on the platform as an anchor.

**Risks:**
1. **Harness mismatch** repeats Geranium. Mitigation: Track B, the inversion check, per-lever track tags.
2. **Search and visibility gaps** mis-price reach levers. Mitigation: per-tool replay gating.
3. **Contamination and test awareness** inflate passes. Mitigation: the sandbox or the audit, and void rates.
4. **Small carriers** under-state misses. Mitigation: defer, never kill, plus the platform anchor.
5. **Few runs and batch swings** (30+ points on identical bytes). Mitigation: fixed boundaries and confirmation
   pricing.
