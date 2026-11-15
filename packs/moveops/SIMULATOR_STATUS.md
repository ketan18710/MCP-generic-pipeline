# MoveOps simulator status (2026-11-15)

**Verdict: the tools and the grader are measured; the rollout back-test is not done. Until it is, treat local
rollouts as a one-sided screen.** That means "too easy" can be believed, but "hard enough" still needs the platform's
runs. The universe loads exactly. Golden replay is 99.0% EXACT on the three build tasks and 95.5% EXACT on four
hold-out tasks. The core grader agrees with the platform verifier on 198 of 198 cells. A smoke rollout through core
connected and listed all 141 tools.

Source: `~/Desktop/Personal/MCP_Eval_V3`, branch `moveops-main`, commit ca7cae4, read with `git show` only.

## 1. Universe: row counts against the export

The base database `moveops_2026_04_26` is built by `tools/load_universe.py` from
`Data/MoveOps_Base_Universe_Complete_Data.json`:
- 1,705 rows in 25 non-empty tables, out of 30;
- every table is equal to the combined dump in count and content (`to_jsonb(row)` = dump row: 0 mismatches);
- report: `universe/data/moveops_2026_04_26_rowcounts.tsv`.

| Table | DB = combined dump | Per-table export file |
|---|---|---|
| airtable.bases / tables / records | 2 / 3 / 167 | 2 / 3 / **169** |
| contacts.contacts | 119 | 119 |
| crm.crm_companies / contacts / deals / engagements / leads | 71 / 88 / 44 / 16 / 23 | 71 / 88 / 44 / **17** / 23 |
| email.emails | 494 | **497** |
| linear.linear_users / teams / team_memberships / projects / issues / comments | 19 / 3 / 4 / 8 / 69 / 79 | 19\* / 3 / 4 / 8 / **70** / **80** |
| quickbooks.accounts / bills / customers / invoices / items / vendors | 7 / 17 / 15 / 35 / 31 / 7 | 7 / 17 / 15 / **37** / 31 / 7 |
| slack.slack_users / channels / messages | 21 / 9 / 354 | 21 / 9 / **355** |
| calendar.events, email.jmap_emails / mailboxes / threads | 0 (the schema file lists no columns) | 0 |
| **Total** | **1,705** | **1,716** |

The per-table export files are not a clean base: they hold task 6a44223e…f0da's seed. The seeded copy of that task
(`moveops_2026_04_26_s9150ddd7`, 1,716 rows) equals the per-table files on 23 of 24 tables. The exception is
linear_users: 5 users' created_at and updated_at are 2026-07-02 in the export, a re-creation that is not in the
changelog (\*).

The loader departs from the schema file in three ways, each forced by the data:
- **numeric for 4 integer columns.** quickbooks accounts CurrentBalance and CurrentBalanceWithSubAccounts, and bills
  Balance and TotalAmt, hold decimals in the dump.
- **Every non-key column is nullable.** The platform stored NULL in `crm_companies.zip`, which the file marks as not
  nullable.
- **_changelog takes the export's own keys,** because the file lists it with no columns.

**Seeded databases.** Seven tasks were built with `--task`. Each matches its task's platform changelog row count where
there is one.

| Task | Seed rule | Database |
|---|---|---|
| f0d8 | inject (all 12 changelog row ids are literals in it) | `moveops_2026_04_26_sb07b72fd` |
| f0da | inject (11 ids) | `_s9150ddd7` |
| f708 | inject (10 ids) | `_s6be63387` |
| 7b95 | inject only (no changelog) | `_sa7fda8f1` |
| f0b6 | changelog replay; its first 10 DELETEs clean up an earlier task's rows | `_s94336ec4` |
| f0bb | changelog replay | `_se1fa17db` |
| f0cc | changelog replay | `_scf3eafd1` |

All seven were dropped at the end of the session. `--task <id>` rebuilds any of them in seconds.

## 2. Tools and golden replay

- **Coverage:** 96 of the 141 platform tool names are implemented in `sim/svc_*.py`. That includes every tool any of the
  42 saved runs called, and every write they made.
- **Never called:** the other 45 tools return the core's "not available" error.
- **Not platform tools:** `slack_search_messages` and `channels_list` were called but are not platform tools. The
  platform's CLI answered "No such tool available", and the local CLI will too.

The replay covers every recorded call made before the run's first write. Cut outputs ("exceeds maximum allowed
tokens") are skipped; where they could be checked, their sizes match to within 1 character (section 5).

| Corpus | Runs | Calls replayed (skipped) | EXACT | EXACT + IDS |
|---|---|---|---|---|
| Build: f0d8 (zara.kovacevic) | 6 | 118 | 116 | 116 |
| Build: f0da (omar.ibrahim) | 6 | 207 | 205 | 205 |
| Build: f708 (emeka.diallo) | 6 | 89 | 89 | 89 |
| **Build total** | 18 | **414 (44)** | **410 (99.0%)** | 410 (99.0%) |
| Hold-out: 7b95, f0b6, f0bb, f0cc | 24 | **507 (41)** | **484 (95.5%)** | 499 (98.4%) |

Per service:

| Service | Build: replayed / EXACT | Hold-out: replayed / EXACT | Non-exact cases and why |
|---|---|---|---|
| email | 106 / 106 | 152 / 145 | 7 hold-out IDS on 7b95: 3 emails in its inject never appeared in its platform runs. That is a seed-version difference, not a tool error |
| slack | 140 / 136 | 94 / 84 | 4 + 7 SET: search order differs for about 3 base rows. 2 IDS + 1 PARTIAL: thread fields and rows from state the changelog does not hold |
| airtable | 92 / 92 | 114 / 114 | none |
| quickbooks | 32 / 32 | 32 / 26 | 6 hold-out IDS on f0b6: the platform's vendor Balance and phone came from an earlier task's state in a reused environment |
| contacts | 23 / 23 | 14 / 14 | none |
| crm | 17 / 17 | 57 / 57 | none |
| linear | 4 / 4 | 44 / 44 | none |
| calendar | 0 | 0 | no run called a calendar tool, and the universe has no events |

**The hold-out is not fully blind.** No tool was tuned on the hold-out seeded databases, but the email, slack and
crm/linear agents did read those runs' outputs against the base database while inferring semantics. Read it as
"tools generalise across seeds", not as a clean blind test.

**As copied from StarPM, before any change,** golden.py reported 98/138 = 71%. The true figure was 13 EXACT out of
414 replayable calls (3%):
- 72 Slack "IDS" were empty results with the wrong shape;
- 9 contacts "IDS" had `is_user` wrong;
- 115 of the 141 names were not implemented and were left out of golden.py's denominator.

See `BOOTSTRAP_FEEDBACK.md` §4.

**Writes** cannot be golden-scored. The agents checked them by replaying the recorded write calls on scratch copies:

| Write tool | Recorded calls checked | Result |
|---|---|---|
| linear_create_issue | 19 | 19 match (ids masked) |
| linear_update_issue | 19 | 19 match |
| linear_create_comment | 7 | 7 match |
| crm_create_engagement | 18 | 18 match |
| email_send_email | 47 | output shape matches |
| email_reply_to_email | 59 | output shape matches |
| slack_send_message | 58 | output shape matches |
| slack_create_conversation | 3 | output shape matches |
| airtable_update_records | 1 | exact |

Reads see the writes in every case. The stored fields of email writes are guessed: no run reads one back.

## 3. Smoke rollout (2026-11-15 17:20)

`EP_PACK=packs/moveops core/sim/rollout.py` was run with:
- seed `moveops_2026_04_26_sb07b72fd`, persona zara.kovacevic@moveops.com;
- model claude-sonnet-5-5, effort medium, 5-minute timeout;
- a one-line read-only question: the total of BrightLoop's invoice INV-2026-0308.

Result:

| Item | Value |
|---|---|
| Server | `moveops` `connected` |
| MCP tools listed | 141 of 141 names (0 missing, 0 extra) |
| permissionMode | `default` |
| Built-in tools | Task, Edit, Glob, Grep, Read, Write (no Bash) |
| Return code / time | rc 0, 1.1 min |
| MCP calls | 3 |
| Writes | 0 |
| Answer | $11,350.00, which matches the seed |

- **Run database:** `hgrun_54e862596e`, dropped by rollout.py.
- **Files:** in the session scratchpad (`smoke/run/`).
- **How the agent behaved:**
  - its first search passed `doc_number` (an unknown criterion, which is ignored, as on the platform) and got the full
    70 KB invoice list;
  - it grepped the saved tool-result file 17 times, then read the invoice by id.

## 4. Grader calibration

`core/sim/grade.py --from-trajectory` (Opus graders, unchanged core) was run on each task's six platform Opus runs with
`10_Rubrics_Platform.json`. The result was compared with `core/sim/platform_cells.py` applied to `8_Verifier_Fails.txt`.
All 11 titles matched in every task.

| Task | Rubric rows | Runs | Cells agreeing | Platform mean | Local mean | All-pass runs |
|---|---|---|---|---|---|---|
| f708 | 11 | 6 | 66/66 | 36.4% | 36.4% | 0 / 0 |
| f0d8 | 11 | 6 | 66/66 | 54.5% | 54.5% | 0 / 0 |
| f0da | 11 | 6 | 66/66 | 53.0% | 53.0% | 0 / 0 |
| **Total** | | 18 | **198/198 (100%)** | | | |

The means are unweighted, because MoveOps rubric rows carry no weight field. Files are under
`universe/data/calibration/<task>/`: `platform_cells.json`, `local_grades.json` and `_grading/`.

## 5. Gaps

- **No rollout back-test yet** (SIMULATOR_BUILD §5 steps 2-4). There is no pre-registration, no tune/test split and
  no harness-setting sweep. So local rollout scores are not yet a decider.
- **Harness fidelity:**
  - **Permission mode, CLI and cwd:** the platform runs were bypassPermissions on CLI 2.1.177 with cwd `/app`. Local
    runs use `default` on CLI 2.1.285. Turning bypass on is the user's decision.
  - **The agent's "today" is unknown.** The platform's write outputs carry wall-clock times (Slack ts 1782981167 =
    2026-07-02), not the universe date, and no saved MoveOps run states a date. So `rollout.model_date` is unset, and
    local runs will see the machine date. On StarPM this one setting moved a task from 19.9 to 90.7.
  - **26 Slack tools have no catalog description.** The platform catalog `6_Server_Tools_Details.json` lists 115
    tools, and the init lines list 141. The 26 missing Slack tools get the server's auto description
    (`Slack: search public and private.`), which is not the platform's text.
- **Calendar:** `calendar.events` has no columns in the schema file and no rows. The read tools return guessed empty
  shapes; the writes are not built.
- **Guessed tools:** the zero-call tools that were built are guesses, not measurements. They include the crm
  create/delete tools, `linear_list_projects` / `users` / `cycles`, `quickbooks_show_data` (85 characters short of the
  recorded size) and `email_get_email_by_index`. The other 45 names are not built.
- **Slack search order:** about 3 base rows sort differently on the platform. No column in the dump explains it
  (7 SET cases).
- **Seed provenance:** three hold-out effects come from the platform's state, not from our tools.
  - 7b95 has no changelog, and its inject holds 3 emails its runs never saw.
  - f0b6's platform state carried an earlier task's vendor edits.
  - The export's linear_users were re-timestamped.

  A task's own changelog is the only trustworthy seed. Tasks without one should be checked against their runs before
  they are used.
- **Not done in this pack** (BOOTSTRAP steps 2-4, 6-8): `AGENTS.md`, the platform docs and evals under
  `docs/`/`platform/`, the gates, and bank probes. The `difficulty.caps` value is a placeholder, marked UNVERIFIED in
  `project.json`.
