# Simulator Design

## 1. Architecture
- **CLI over Postgres**: To keep runs cheap and fast, we skip setting up real MCP servers. Instead, we provide a single Python shell CLI (`sim_cli.py`) that the subagent calls via its `Bash` tool (e.g., `sim_cli.py gmail_search_messages '{"query": "..."}'`).
- **Data Source & Writes**: We leverage `tools/localdb.py` to instantly create a cloned database for each run (`CREATE DATABASE sim_run_<id> TEMPLATE hg_2025_10_01_sf4a81cea`). The CLI translates tool calls into SQL queries against this isolated clone. Tool writes (e.g., `slack_send_message`) are executed directly as `INSERT/UPDATE` statements on the clone, entirely sidestepping the complexity of merging JSON logs with SQL in-memory.
- **Probe Overlay**: A probe is simply a small `.sql` file injected into the cloned database right before the run starts. The carrier is the full Task 015 base.

## 2. Isolation
- **Jail via Audit**: We avoid heavy Docker or VM sandboxes. The subagent is jailed to `/tmp/sim_run_<id>/`.
- **Cheating Detection**: Since the subagent has shell access, it *could* technically read the repo's answer keys or design docs. We prevent this by mechanically auditing the subagent's `trajectory.json` post-run. If any tool call (`Bash`, `Read`, `Grep`) accesses a path outside the sandbox jail, the run is instantly failed and disqualified.

## 3. Fidelity list
To reproduce exact failure surfaces, `sim_cli.py` will meticulously mimic the platform's output friction:
- **Snippet Lengths**: Limit Gmail and Drive search results to exact platform character counts (e.g., 100 chars without newlines for snippets) unless explicitly fetched with `format="full"`.
- **Concise Slack Reads**: When `response_format='concise'` is used, rigidly strip `reactions`, `files`, and `blocks`, returning only `ts`, `type`, `text`, `channel`, and `user`.
- **Page Sizes & Spill-to-file**: Enforce default platform `max_results`. If a payload exceeds the platform's size threshold, the CLI will write the JSON to a file and output `{"_file": "/tmp/.../out.json", "message": "Result too large, read this file in slices"}` to stdout, forcing the agent to use `head/cat/grep` to paginate it.
- **Calendar Results**: Ensure cancelled events show exact platform flags (`status: cancelled`) which commonly cause blind spots.

## 4. Calibration
- **Protocol**: We run the simulated Task 015 against our subagent.
- **Pass Criteria**: The mean score must fall in the 54.5–79.7% range (aiming for the 65.2% target). The subagent *must* reproduce the exact failure modes seen on the platform: failing all calendar-cancellation items, and missing Drive docs unless Drive is explicitly searched.
- **Handling Over-performance**: Cursor's `claude-opus-5-5-max` may be more persistent than the platform's Opus. If the subagent scores >80% (is too careful), we will calibrate by either enforcing a hard CLI call limit (e.g., max 20 tool calls) to simulate platform constraints, or swapping the proxy model to `claude-sonnet-5-5-high`. Success is judged entirely by matching the target score and trap signatures.

## 5. Cost
- **Carrier Size**: We use the full Task 015 carrier. Because Postgres `TEMPLATE` cloning is instantaneous and free, reducing the carrier size provides no cost benefit but sacrifices realism.
- **Traps per probe**: We will pack 3–4 non-overlapping candidate levers into a single probe overlay.
- **Runs and Sequential Testing**: 6 runs per probe. We will employ early stopping (drop a candidate if it passes in the first 3 runs) to save money.
- **New Leads**: We will log and parse any unplanned row failures across runs as spontaneous traps, fueling the bank.
- **Total**: ~30 candidates packed into 10 probes x 6 runs = 60 runs max. At ~$0.25/run, the total cost is ~$15 and will complete in under 2 hours.

## 6. Statistics
- **Promotion Rule**: A trap promotes to the bank if it is missed in $\ge 4/6$ runs (pass rate $\le 33\%$), but passes perfectly when the agent is tipped off.
- **Avoiding Inflation**: To prevent inflating the bank's quality by only keeping early winners, a promoted trap must be cross-validated on a second carrier (e.g., Task 014) to prove it is a general habit cluster and not just a Task 015 artifact.

## 7. ETA and top 5 risks
- **ETA**: ~4-6 hours to build the CLI adapter, calibrate, and execute the 60 screening runs.
- **Risks**:
  1. The subagent refuses to use the `sim_cli.py` adapter and tries querying `psycopg2` directly via Python (mitigated by explicit negative prompts and tool audit).
  2. Cursor's max-effort models are too exhaustive and bypass traps the platform Opus fell for (mitigated by call caps or model swaps).
  3. Spill-to-file logic throws the agent into a technical death loop instead of an organic miss (mitigated by clear CLI error messages).
  4. Translating exact platform JSON shapes from DB rows requires heavy boilerplate in `sim_cli.py` (mitigated by reusing `hgq.py` patterns).
  5. Managing 5-6 concurrent Postgres DB clones exhausts local connection limits (mitigated by aggressively dropping cloned DBs post-run).
