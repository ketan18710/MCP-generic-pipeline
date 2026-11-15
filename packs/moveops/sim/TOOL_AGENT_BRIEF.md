# Brief: adapt StarPM simulator tools to MoveOps by golden test

Repo: ~/Desktop/Personal/eval-pipeline. Edit ONLY `packs/moveops/sim/svc_<service>.py` for the services you are given
(plus new `svc_<service>_*.py` helpers if needed). Do not edit `core/`, `packs/starpm/`, `packs/harmonygames/`, other
agents' service files, `project.json` or the corpora. No `claude` CLI, no git commands that write, no commits.
`~/Desktop/Personal/MCP_Eval_V3` is READ-ONLY (uncommitted user work): never touch it; you do not need it.

## Starting point
Each `packs/moveops/sim/svc_*.py` is an unmodified copy of StarPM's (`packs/starpm/sim/svc_<same>.py`; email was
`svc_gmail.py`, calendar `svc_gcalendar.py`, crm `svc_hubspot.py`). MoveOps is the same platform family but its tool
NAMES, parameters and table layout differ: tools are `<service>_<verb>` (`email_search_emails`, `airtable_list_tables`,
`crm_search_companies`, `quickbooks_search_invoices`, `slack_conversations_history`...). Reuse whatever StarPM code
fits (helpers, paging, formatting), rewrite the rest. Remove StarPM-only tools that do not exist in MoveOps if they get
in the way (the server only lists names in `sim/observed_schema.json`, so extra registrations are harmless).

## Read first
- `core/docs/SIMULATOR_BUILD.md` §3; `core/sim/registry.py` (`@tool`, `ToolError`, `ctx()`), `core/sim/db.py`
  (`rows`, `execute`, `lit`).
- `packs/moveops/sim/observed_schema.json` (the 141 tool names + params the runs passed) and
  `packs/moveops/sim/tool_catalog_flat.json` (catalog params and descriptions; it lacks 26 Slack tools).
- `packs/moveops/universe/data/tool_call_freq.tsv` (calls per tool over all 42 saved runs).
- Schema: `\d <schema>.<table>` in the DB. Tables: airtable.{bases,tables,records} (fields/views are JSON text
  columns), calendar.events (EMPTY, no columns), contacts.contacts, crm.{crm_companies,crm_contacts,crm_deals,
  crm_engagements,crm_leads}, email.emails (folder, sender, recipients_json, cc_json, subject, content, timestamp,
  parent_id, is_read, attachments_json; jmap_emails/mailboxes/threads are EMPTY), linear.{linear_users,linear_teams,
  linear_team_memberships,linear_projects,linear_issues,linear_comments}, quickbooks.{accounts,bills,customers,invoices,
  items,vendors} (QuickBooks-cased columns "Id", "TotalAmt"...), slack.{slack_users,slack_channels,slack_messages}.

## Data
PostgreSQL 16: socket `~/.hg_localdb/sock`, port 54316, user postgres, `/opt/homebrew/opt/postgresql@16/bin/psql`.
Base `moveops_2026_04_26`; seeded copies `moveops_2026_04_26_sb07b72fd` (task f0d8, persona zara.kovacevic@moveops.com),
`moveops_2026_04_26_s9150ddd7` (f0da, omar.ibrahim@moveops.com), `moveops_2026_04_26_s6be63387` (f708,
emeka.diallo@moveops.com). Each golden entry carries its db and persona. NEVER write to these databases, never create
or drop any database except your own scratch copy `moveops_2026_04_26_t_<yourservice>` (createdb -T <seeded db>), and
drop it before you finish. Do not touch any other database (hg_*, starpm_*, hgrun_*, hgtpl_*).

## Golden test
`cd ~/Desktop/Personal/eval-pipeline && EP_PACK=$PWD/packs/moveops python3 core/sim/golden.py packs/moveops/sim/golden_f0d8.json packs/moveops/sim/golden_f0da.json packs/moveops/sim/golden_f708.json --tool <name> --show 3`

- Recorded outputs are `{"result":"<json string>"}`; return the payload dict and the registry wraps it. A tool whose
  result is a JSON list returns the list. Errors: `raise ToolError(payload)`.
- Calls whose recorded output was cut ("exceeds maximum allowed tokens", "Output too large") are SKIPped; their
  character count still tells you the size of the real output, so you can sanity-check volume.
- Learn semantics from many recorded outputs: query syntax (substring? tokens? which fields?), scope (persona's mailbox
  or channels?), ordering, default limits, cursors, exact key sets and key order, NULL handling, date formats.
- Universe date 2026-04-26 (America/Los_Angeles); the local clock is `ctx()["now"]`.

## Writes (after reads)
Golden replays only reads. If time remains, make the write tools the runs used (see tool_call_freq.tsv) INSERT/UPDATE
the run's DB copy and return the recorded output shape (find examples with `before_write: false` in the corpora). Test
them on your scratch copy only.

## Time box
Hard stop at **18:15 local** (`date +%H:%M`). Partial is fine; report honestly.

## Final reply (concise)
1. Per tool: golden counts by class, before (StarPM copy as is) and after.
2. What you reused from the StarPM file vs rewrote: `diff <(cat packs/starpm/sim/<orig>.py) packs/moveops/sim/svc_<x>.py | grep -c '^[<>]'`
   and the lines of the final file; why each change was needed (tool names, params, schema, output shape, semantics).
3. Writes implemented. 4. Gaps and anything in the core harness that got in the way.
