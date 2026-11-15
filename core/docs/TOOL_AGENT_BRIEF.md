# Template brief: one agent per service, implementing tools by golden test

Fill the `<...>` parts. Send one copy per service family, all in parallel (`SIMULATOR_BUILD.md` §3). Filled examples:
`packs/starpm/sim/TOOL_AGENT_BRIEF.md` (written for building from scratch) and `packs/moveops/sim/TOOL_AGENT_BRIEF.md`
(written for adapting a donor pack). On MoveOps, four agents with the second brief reached 99% strict golden on 414
calls in 11 minutes of wall time.

---

# Brief: implement the `<services>` tools of `<project>` by golden test

Repo: `<repo>`.
- **What you may edit:** ONLY `packs/<p>/sim/svc_<service>.py` for your services, plus new
  `svc_<service>_*.py` helpers.
- **What you may not edit:** `core/`, other packs, other agents' files, `project.json` or the corpora.
- **What you may not run:** git commands that write, commits, or the `claude` CLI.
- **`<source repo>` is read-only.** Do not touch it; you should not need it.

## Starting point
<Choose one:
- "No donor: write the module from the recorded outputs."
- "Each svc file is a copy of <donor pack>'s; the donor's tool names overlap N of M (core/checks/inventory.py). Reuse
  helpers, paging and formatting, and rewrite the rest.">

## Read first
- `core/docs/SIMULATOR_BUILD.md` §3.
- `core/sim/registry.py` (`@tool`, `ToolError`, `ctx()`) and `core/sim/db.py` (`rows`, `execute`, `lit`).
- `packs/<p>/sim/observed_schema.json`: the tool names, and the parameters the runs passed.
- `<catalog file>`: parameters and descriptions.
- `<tool call frequency file>`: calls per tool over the saved runs. Start with the most-called tools.
- The tables: `\d <schema>.<table>`. <Per-service notes: JSON text columns, quoted column names, empty tables.>

## Data
- **PostgreSQL 16:** `<socket, port, user, bin>`.
- **Base:** `<base db>`.
- **Seeded copies:** `<db (task, persona)>`, one per corpus. Each golden entry carries its db and persona.
- Never write to these databases. Never create or drop a database except your own scratch copy
  (`createdb -T <seeded db> <base>_t_<service>`), and drop it before you finish.

## Golden test
`EP_PACK=$PWD/packs/<p> python3 core/sim/golden.py <corpora> --tool <name> --show 3`

- **The number that counts is the STRICT line:** EXACT plus ERRMATCH over every replayable call, unimplemented ones
  included. Read every IDS or SET case by eye.
- **Outputs and errors:**
  - Recorded outputs are `{"result":"<json string>"}`. Return the payload and the registry wraps it; return a list for
    a list result.
  - Errors are `raise ToolError(payload)`.
- **Cut outputs** ("exceeds maximum allowed tokens") are skipped. Their size still tells you the real output's volume.
- **Learn the semantics from many outputs, not one:**
  - query syntax (substring, tokens, fields);
  - scope (whose records);
  - order;
  - default limits and cursors;
  - the exact key set and key order;
  - NULL handling;
  - date formats and time zones.
- **The universe:** its date is `<date>` (`<tz>`). The tools' clock is `ctx()["now"]`.

## Writes (after the reads)
Golden replays only reads made before a run's first write.
- Make the write tools the runs used INSERT or UPDATE the run's database copy, and return the recorded output shape.
  Examples are the corpus entries with `before_write: false`.
- Test them on your scratch copy only.

## Time box
Hard stop at `<HH:MM>`. Partial work is fine; report it honestly.

## Final reply (concise)
1. For each tool, the golden counts by class, before and after.
2. What you reused and what you rewrote, in lines, with the reason for each kind of change (names, parameters, schema,
   output shape, semantics).
3. The writes you implemented.
4. The gaps, and anything in the core harness that got in the way.
