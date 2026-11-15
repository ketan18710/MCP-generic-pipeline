# StarPM simulator: tools and golden corpora

Built 2026-11-15 by `tools/load_universe.py` and `tools/make_golden.py`. The tool implementations (`svc_*.py`) are not written yet; this file is the work list. Recorded call counts are from `recon/sim_tool_priority.tsv` (74 Opus + 74 Gemini runs on v4-StarPM). R/W is the explicit list in `sim/write_tools.json`.

**Replayable** = a call made before the run's first write (`before_write`) whose recorded output was not cut by the client ("exceeds maximum allowed tokens"). Opus corpora (`golden_<task>.json`) are the Claude Code stream-json runs; Gemini corpora (`golden_<task>_gemini.json`) are converted separately (bare outputs wrapped as `{"result": ...}`).

## Corpora

| Corpus | Task | Seed | Seeded DB | Persona | Opus runs / calls / replayable | Gemini runs / calls / replayable |
|---|---|---|---|---|---|---|
| `12b4` | `6a62cca28baa8e61615012b4` | changelog (29 rows) then inject (2 new ids absent from the changelog: a later append) | `starpm_2026_07_01_sd425f0d7` | brooke.phillips@starpm.com | 6 / 241 / 174 | 6 / 220 / 157 |
| `hvac_readiness_signoff` | `hvac_readiness_signoff_6a62cca2` | inject only (all 18 inject ids are in the 20-row changelog: same seed) | `starpm_2026_07_01_s8df2169e` | elias.navarro@starpm.com | 6 / 160 / 113 | 6 / 218 / 185 |
| `alamo_hvac_toofeasy` | `alamo_hvac_toofeasy_6a601ed7` | inject only (no changelog) | `starpm_2026_07_01_se2c94c9a` | john.smith@starpm.com | 6 / 122 / 112 | 6 / 223 / 213 |
| `makeready_closeout` | `makeready_closeout_11b_deferred_floor` | inject only (no changelog) | `starpm_2026_07_01_s8d70dc61` | john.smith@starpm.com | 6 / 126 / 82 | 6 / 162 / 122 |
| `5fa4` | `6a601ed7c6008d15eb965fa4` | changelog only (inject empty) | `starpm_2026_07_01_sd5a92d5c` | elias.navarro@starpm.com | 6 / 222 / 174 | 6 / 250 / 208 |
| `5fce` | `6a601ed7c6008d15eb965fce` | changelog only (inject empty) | `starpm_2026_07_01_s4fa70394` | brooke.phillips@starpm.com | 6 / 218 / 152 | 6 / 229 / 169 |
| `fd7b` | `6a6525cd79712508d8dafd7b` | changelog only (inject empty) | `starpm_2026_07_01_s4f1c4b93` | carlos.mendez@starpm.com | 6 / 197 / 138 | 6 / 191 / 139 |
| `fd97` | `6a6525cd79712508d8dafd97` | changelog only (inject empty) | `starpm_2026_07_01_s23a86491` | sandra.allen@starpm.com | 6 / 218 / 156 | 6 / 273 / 223 |
| `2955` | `6a5edd8f8ff3d52983052955` | changelog only (inject empty) | `starpm_2026_07_01_scd69c346` | unknown | 1 / 54 / 46 | 1 / 43 / 36 |
| `2961` | `6a5edd8f8ff3d52983052961` | changelog only (inject empty) | `starpm_2026_07_01_sb34ebb52` | unknown | 1 / 42 / 32 | 1 / 61 / 46 |
| `2969` | `6a5edd8f8ff3d52983052969` | changelog only (inject empty) | `starpm_2026_07_01_sfb63b778` | unknown | 1 / 45 / 38 | 1 / 52 / 45 |
| **all** | 11 tasks | | | | 51 / 1645 / 1217 | 51 / 1922 / 1543 |

## Top tools by recorded call count, with replayable Opus calls per corpus

| Rank | Tool | Service | R/W | Recorded calls | `12b4` | `hvac_readiness_signoff` | `alamo_hvac_toofeasy` | `makeready_closeout` | `5fa4` | `5fce` | `fd7b` | `fd97` | `2955` | `2961` | `2969` | Opus replayable | Gemini replayable |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `list_issues` | linear | R | 524 | 13 | 6 | 12 | 11 | 6 | 10 | 13 | 8 | 3 | 3 | 1 | 86 | 211 |
| 2 | `slack_search_public` | slack | R | 497 | 11 | 19 | 19 | 6 | 6 | 32 | 16 | 25 | 6 | 1 | 4 | 145 | 194 |
| 3 | `search_threads` | gmail | R | 482 | 33 | 9 | 10 |  | 16 | 24 | 7 | 10 | 8 | 4 | 11 | 132 | 178 |
| 4 | `list_comments` | linear | R | 370 | 3 | 30 | 2 | 1 |  |  |  | 1 |  |  | 1 | 38 | 65 |
| 5 | `save_issue` | linear | W | 281 |  |  |  |  |  |  |  |  |  |  |  | 0 | 0 |
| 6 | `list_records_for_table` | airtable | R | 249 | 5 | 9 | 6 | 18 | 8 | 7 | 9 | 7 | 1 | 4 | 2 | 76 | 104 |
| 7 | `slack_read_channel` | slack | R | 245 | 3 | 6 | 7 | 6 | 10 | 3 | 20 | 9 | 5 | 4 | 2 | 75 | 73 |
| 8 | `slack_search_channels` | slack | R | 238 | 4 | 6 | 7 | 9 | 10 | 8 | 20 | 16 | 3 | 5 | 1 | 89 | 59 |
| 9 | `save_comment` | linear | W | 221 |  |  |  |  |  |  |  |  |  |  |  | 0 | 0 |
| 10 | `slack_send_message` | slack | W | 207 |  |  |  |  |  |  |  |  |  |  |  | 0 | 0 |
| 11 | `list_events` | gcalendar | R | 180 | 8 | 1 |  |  | 9 | 6 | 8 |  |  |  |  | 32 | 40 |
| 12 | `create_draft` | gmail | W | 173 |  |  |  |  |  |  |  |  |  |  |  | 0 | 0 |
| 13 | `get_thread` | gmail | R | 149 | 14 |  |  |  | 1 | 9 | 1 | 6 | 5 | 1 | 4 | 41 | 50 |
| 14 | `list_tables_for_base` | airtable | R | 137 | 6 | 6 | 7 | 6 | 6 | 6 | 6 | 6 | 1 | 1 | 1 | 52 | 54 |
| 15 | `search_bills` | quickbooks | R | 134 | 7 | 2 | 6 |  | 6 | 9 |  |  |  | 1 |  | 31 | 55 |
| 16 | `list_bases` | airtable | R | 133 | 6 | 6 | 6 | 6 | 6 | 6 | 6 | 6 | 1 | 1 | 1 | 51 | 51 |
| 17 | `get_issue` | linear | R | 120 | 1 | 2 | 7 | 6 | 5 |  |  | 2 | 1 |  | 1 | 25 | 33 |
| 18 | `search_crm_objects` | hubspot | R | 110 | 4 |  |  |  | 30 | 1 | 13 | 40 | 1 |  | 2 | 91 | 89 |
| 19 | `update_records_for_table` | airtable | W | 95 |  |  |  |  |  |  |  |  |  |  |  | 0 | 0 |
| 20 | `create_event` | gcalendar | W | 93 |  |  |  |  |  |  |  |  |  |  |  | 0 | 0 |
| 21 | `update-bill` | quickbooks | W | 84 |  |  |  |  |  |  |  |  |  |  |  | 0 | 0 |
| 22 | `contacts_search_contacts` | contacts | R | 76 | 1 |  |  |  | 4 |  | 6 |  | 3 | 2 |  | 16 | 26 |
| 23 | `list_teams` | linear | R | 73 | 4 | 5 | 4 | 6 | 6 | 6 | 3 | 5 | 1 |  | 1 | 41 | 11 |
| 24 | `search_invoices` | quickbooks | R | 70 |  |  |  |  |  | 7 |  |  | 1 |  | 1 | 9 | 33 |
| 25 | `search_vendors` | quickbooks | R | 61 | 5 | 2 | 5 |  | 6 | 4 |  |  |  | 4 | 1 | 27 | 20 |
| 26 | `update_event` | gcalendar | W | 43 |  |  |  |  |  |  |  |  |  |  |  | 0 | 0 |
| 27 | `slack_search_public_and_private` | slack | R | 40 |  |  | 5 |  |  | 1 |  |  |  |  |  | 6 | 9 |
| 28 | `slack_search_users` | slack | R | 39 |  | 2 |  | 1 | 5 | 4 |  |  | 1 |  |  | 13 | 9 |
| 29 | `search_records` | airtable | R | 31 | 2 | 1 | 2 | 5 |  |  | 2 |  |  |  | 1 | 13 | 14 |
| 30 | `search_bases` | airtable | R | 30 | 3 | 1 | 2 | 1 | 1 | 6 | 2 |  |  |  | 1 | 17 | 3 |
| 31 | `create_record_comment` | airtable | W | 29 |  |  |  |  |  |  |  |  |  |  |  | 0 | 0 |
| 32 | `list_issue_statuses` | linear | R | 29 |  |  |  |  |  |  |  |  |  |  |  | 0 | 6 |
| 33 | `create_records_for_table` | airtable | W | 28 |  |  |  |  |  |  |  |  |  |  |  | 0 | 0 |
| 34 | `list_projects` | linear | R | 27 |  |  |  |  |  |  |  |  |  |  |  | 0 | 2 |
| 35 | `update_invoice` | quickbooks | W | 24 |  |  |  |  |  |  |  |  |  |  |  | 0 | 0 |
| 36 | `search_customers` | quickbooks | R | 20 | 4 |  |  |  |  |  |  |  | 2 |  | 1 | 7 | 17 |
| 37 | `search_bill_payments` | quickbooks | R | 20 | 6 |  |  |  |  |  |  |  |  |  |  | 6 | 7 |
| 38 | `get_user_details` | hubspot | R | 19 |  |  |  |  | 4 |  | 4 | 6 |  |  |  | 14 | 15 |
| 39 | `list_users` | linear | R | 19 |  |  |  |  |  |  | 1 |  |  |  |  | 1 | 6 |
| 40 | `get_crm_objects` | hubspot | R | 18 |  |  |  |  | 11 |  |  | 4 |  |  |  | 15 | 17 |
| 41 | `search_accounts` | quickbooks | R | 17 | 7 |  |  |  |  |  |  |  |  |  |  | 7 | 9 |
| 42 | `slack_read_thread` | slack | R | 14 | 1 |  |  |  |  |  | 1 |  |  |  |  | 2 | 6 |
| 43 | `search_purchases` | quickbooks | R | 14 | 1 |  |  |  | 2 | 1 |  |  |  |  |  | 4 | 6 |
| 44 | `list_calendars` | gcalendar | R | 14 | 2 |  |  |  |  |  |  |  |  |  |  | 2 | 4 |
| 45 | `manage_crm_objects` | hubspot | W | 13 |  |  |  |  |  |  |  |  |  |  |  | 0 | 0 |

Writes (W) are replayable only as a run's first write; their outputs are the templates for the write tools, and every later read sees the run's own writes, so it is not replayed.

## Notes for the tool builders

- Output envelope: every MCP result is `{"result": "<json string>"}`. Slack search/read tools return a markdown string inside it (`{"results": "# Search Results for: ..."}`); compare those by text, not by ids (`golden.py` id matching does not apply).
- Slack renders times in Pacific time with a `PDT` suffix ("Time: 2026-06-18 08:00:00 PDT") although the universe zone is America/Chicago.
- The platform clock is 2026-07-01T14:00:00Z (`project.json` universe.clock); confirm it on the `slack_send_message` outputs (message_ts).
- Seeded DBs carry `public._changelog` rows written by row triggers (the seed's own changes), in the platform's 4_Changelog shape.
- QuickBooks rows are keyed (id, entity_type), as the platform's changelog row_id shows.
- Company PDFs (`/workspace/company_files/**`) are not in the universe; the `Read` results in the runs hold only `PDF file read: <path>`.
- Tasks 2955, 2961 and 2969 are Run1-only, their `2_Persona.txt` is empty and no run output names the logged-in user, so `persona` is null; 2955 (2026-07-21) and possibly 2961 (2026-07-23) ran before the 2026-07-23 base sync, so their recorded outputs may reflect an older base.
