# For the coding agent: set up the local universe dump on this laptop

You are Claude Code (or another coding agent) on a teammate's laptop. Your job is to make this repo's SQL run against a
local copy of the HarmonyGames universe instead of the paid portal's Explorer, by following the steps below in order.
Background and the rules of use are in `docs/v3/LOCAL_DUMP.md`; read it once before step 4.

Work rules:
- Run each step's command, then its **Check**. If a check fails, stop and tell the user the exact output; do not
  improvise around it.
- Never copy the dump, the database or any query result into the repo, never paste dump contents into the chat, and do
  not commit or push anything.
- Steps marked **ASK** need the user: ask, wait, then continue.

## Before pulling `v3` (once, OC-107)

Since 2026-11-01 `task/` and `review/` are ignored by git. Pulling that change removes the tracked copies of those
folders' files from the working tree (a file edited locally makes the pull stop instead). **Check:** if the user's
`task/` or `review/` holds work, copy it out first (`cp -R task ~/task_backup_<date>`) or archive it with
`tools/archive_task.py` after the pull; then pull.

## Step 1. The repo

    git fetch origin && git checkout v3 && git pull --ff-only origin v3

**Check:** `ls tools/localdb.py docs/v3/LOCAL_DUMP.md` lists both files. If `git pull` refuses because of local changes,
stop and show the user `git status --short`; never discard their changes.

## Step 2. Space, machine and the dump file (ASK)

- Free disk: `df -h ~` must show at least 15 GB available (the dump is 7.5 GB, the loaded database about 3 GB, plus
  working space).
- **ASK** the user for the full path of the dump file `agentenv_20261031_135630.sql.gz` (7.5 GB, shared outside git) and
  which universe date their task uses. This dump is for **2025-10-01** only. If their task is on 2026-02-14, stop: there
  is no dump for that date yet, and the pipeline keeps using the Explorer as before.
- **Check:** `ls -lh "<dump path>"` shows about 7.5G, and `gzip -dc "<dump path>" | head -3` prints
  `-- PostgreSQL database dump`.

## Step 3. PostgreSQL 16

macOS (Homebrew; install Homebrew first from https://brew.sh if `brew` is missing):

    brew install postgresql@16

This can take 15 to 20 minutes. There is no need to start it as a service or add it to PATH: `tools/localdb.py` finds it
under `/opt/homebrew/opt/postgresql@16/bin` or `/usr/local/opt/postgresql@16/bin` and runs its own private server.

Linux: install PostgreSQL 16 server binaries (for example `sudo apt install postgresql-16`), make sure the
`en_US.UTF-8` locale exists (`locale -a | grep -i en_us.utf`), and `export HG_PG_BIN=/usr/lib/postgresql/16/bin`.
Windows: use WSL and follow the Linux line.

**Check:** `python3 tools/localdb.py --self-test` prints `self-test: PASS`. It builds a tiny database in a temporary
folder and removes it.

## Step 4. Node modules for the paste checks

    (cd tools/seed_replay && npm install)

**Check:** `python3 tools/handoff_table.py --self-test` prints `self-test OK`.

## Step 5. Load the dump (about 8 minutes)

    python3 tools/localdb.py load "<dump path>" --date 2025-10-01

It starts a private server under `~/.hg_localdb` on port 54316, loads the 90 tables the Explorer shows (it skips the
Snowflake warehouse and stored file bodies), checks every table's row count against the dump, and removes the
injected seed rows the dump carries, so the database is the clean base the Explorer shows. If port 54316 is taken, set
`export HG_LOCALDB_PORT=54317` (any free port) and rerun with `--force`.

**Check:** the output has a line starting `LOADED hg_2025_10_01: 90 tables, every row count equal to the dump; state
base (65 changelog rows stripped)`. The notices under it ("schema … does not exist" and a few like it) are expected.
A line starting `LOAD FAILED` is a stop. Then `python3 tools/localdb.py status` shows `2025-10-01: hg_2025_10_01, 90
tables, base`.

## Step 6. Parity for the task's persona (ASK; the one Explorer paste)

This proves the dump is the universe their task runs on, for their persona.

1. **ASK** the user for their persona's Slack user id, email and mailbox (from their task's QL I3 result or
   `task/1_assignment.md`).
2. Copy `docs/query_library/R1_persona_scope.sql` to their task's queries folder (for example
   `task/queries/parity/R1_persona_scope.sql`) and replace the four placeholders: `{{PERSONA_SLACK_ID}}`,
   `{{PERSONA_EMAIL}}`, `{{PERSONA_MAILBOX}}`, and `{{UNIVERSE_DATE}}` = `2025-10-01`. **Check:**
   `grep -c '{{' <file>` prints 0, and `python3 tools/ql_check.py <file> --run` passes.
3. **ASK** the user to paste that file into the free Universe Explorer and save the result, verbatim, as
   `<same name>.result.json` beside it. Run this paste with `python3 tools/handoff_table.py <file> --local off`, so the
   hand-off goes to the user and is not run locally.
4. Then run: `python3 tools/localdb.py compare task/queries/parity/R1_persona_scope.sql
   task/queries/parity/R1_persona_scope.result.json --date 2025-10-01`. It also saves its verdict as
   `task/queries/parity/R1_persona_scope.parity.txt`, which the stage gate reads (check 1.3).

**Check:** it prints `PARITY PASS`. `PARITY FAIL` is a stop: show the user the lines it prints. Reference point: for
Claire Morgan (`EMPLOYEE_0009_SLACK_ID`) this query matched the Explorer row for row on 2026-10-31.

## Step 7. Done: tell the user

Report these, read from the outputs:
- the `LOADED` line and the `status` line;
- the `PARITY PASS` line and the persona it was run for;
- that from now on `python3 tools/handoff_table.py <q.sql> ...` runs their task's SQL locally and fills each
  `<name>.result.json` itself, with no paste (it reads the date from `task/1_assignment.md`; set
  `export HG_UNIVERSE_DATE=2025-10-01` if it does not find it), and that `--local off` goes back to the Explorer;
- that repo file contents and Slack attachment contents are not in the dump, so the sandbox turn is still needed for
  those, and the paid portal commands are unchanged.

To stop the server: `python3 tools/localdb.py stop`; any later command starts it again.

## Step 8 (optional). Phone pings

**ASK** the user whether they want a ping on their phone when the pipeline needs them. If yes, walk them through one
provider in `docs/v3/NOTIFY.md`; the keys go only in `~/.hg_notify.json` (`chmod 600`), never in the repo. **Check:**
`python3 tools/notify.py --dry-run` names the provider, then `python3 tools/notify.py --test` arrives on the phone.

From here the task runs by `AGENTS.md`: `python3 tools/stage_gate.py task` gives the next action, in the order of
`AGENTS.md` §3.
