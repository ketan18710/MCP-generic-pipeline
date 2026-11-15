# Fixture replay report (2026-11-07)

**What was replayed.** Every saved MCP call of 12 task 015 runs on the exact carrier bytes went through the simulator,
in order, each run on a fresh clone of `sim_tpl_v52` (seed `48428b96`). That is 3,416 calls: the six baselines, the
five `_r2` runs and `precheck_4`. Tool: `tools/sim/replay.py`; merge: `tools/sim/fixture_report.py`; raw output:
`replay_v52/` (`report.md`, `diffs.jsonl`).

**Supplementary.** 729 calls from 5 runs on three other locally loaded seeds (`a269128d` v6j, `e31ce1a5`,
`c68c4549`), in `replay_other_seeds/`. These DBs are not byte-verified against what the platform held: VERSIONS.md
says `a269128d` was "saved as d2ee59d2, CRs lost". So they add calendar coverage but are not the gate.

**Task 014 (second calibration carrier, 2026-11-07).** Replayed on its exact final bytes: template `sim_tpl_t014`
(seed `52edf655`), the six `baselines_v14` runs and `precheck_3`, 839 calls, raw output in `replay_t014/`. See the
task 014 section at the end.

## Per family, exact carrier bytes (`replay_v52`)

| Family | Calls | Exact | Equal after id/clock map | Cosmetic only | Spill matched | Lever diff | Spill diff | Sim error | Platform infra error | Lever-clean |
|---|---|---|---|---|---|---|---|---|---|---|
| Slack read | 326 | 320 | 0 | 0 | 6 | 0 | 0 | 0 | 0 | **100%** |
| Slack search | 706 | 649 | 0 | 0 | 29 | 25 | 0 | 3 | 0 | 96.0% |
| Slack write | 76 | 1 | 75 | 0 | 0 | 0 | 0 | 0 | 0 | **100%** |
| Slack other | 18 | 18 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **100%** |
| Gmail search | 126 | 118 | 0 | 0 | 0 | 8 | 0 | 0 | 0 | 93.7% |
| Gmail fetch | 350 | 23 | 0 | 319 | 5 | 2 | 0 | 0 | 1 | 99.4% |
| Gmail write | 986 | 0 | 167 | 819 | 0 | 0 | 0 | 0 | 0 | **100%** |
| Gmail other | 22 | 22 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **100%** |
| Drive | 90 | 32 | 31 | 0 | 2 | 25 | 0 | 0 | 0 | 72.2% |
| Docs | 95 | 92 | 0 | 0 | 0 | 3 | 0 | 0 | 0 | 96.8% |
| Calendar | 8 (+9 other seeds) | 5 (+8) | 0 | 3 (+1) | 0 | 0 | 0 | 0 | 0 | **100%** |
| Linear read | 83 | 62 | 7 | 9 | 2 | 3 | 0 | 0 | 0 | 96.4% |
| Linear write | 477 | 0 | 440 | 0 | 0 | 36 → **0** | 0 | 0 | 1 | **100%** (see below) |
| Confluence | 19 | 16 | 0 | 0 | 0 | 2 | 0 | 1 | 0 | 84.2% |
| Other (time, contacts, Trello, Snowflake) | 19 | 1 | 14 | 0 | 0 | 3 | 0 | 1 | 0 | 78.9% |

- Every family has at least 20 calls except Calendar. Only 19 calendar calls exist in all saved runs; 17 are
  replayable on loaded seeds, and all 17 are clean.
- Linear write: all 36 remaining diffs in the final pass were the issue URL and branch slug. After the pass, the slug
  rule was fitted offline (URL slug cut at a word boundary at 70 characters, branch slug at 60) and reproduces all
  1,752 saved `linear_create_issue` results exactly.
- Platform infra errors are calls that failed on the platform itself (ECONNRESET, 29 of 13,506 saved calls, 0.2%).
  The replay does not run them, so the clone follows the platform's state; the sim does not emulate them.

## Lever-relevant behaviours: the gate

| Behaviour | Levers | Evidence | Diffs |
|---|---|---|---|
| Concise Slack reads drop reactions, files and reply counts; page size, order, cursors | L5, P6, S07 | 326 Slack reads | **0** |
| Snippet-only Gmail search and fetch (100-character snippet; minimal and metadata carry no body) | L3, S11 | 350 fetches; the 2 lever diffs are one header-list length | 2 (no snippet or body diff) |
| Gmail search membership and order | L1, S11 | 126 searches | 8 (see residuals) |
| Reply recipients (sender only; no `reply_all` in 986 writes) and sent-message shape | L8 | 986 writes | **0** |
| Calendar `showDeleted` and cancelled-event shape | L3 | 17 calls | **0** |
| Linear list description clip (448 characters plus suffix above 500; flags) | D1 | 49 of 49 clipped items in the fit; 0 in the final pass | **0** |
| Linear query ranking and cursor | D-family | 13 of 13 queries exact | **0** |
| Drive name search, `ownerEmail`, `gdrive_list_recent_files` | L4 | name searches and listings exact | **0** |
| Drive `fullText` membership | L4 | 21 calls | **21** (see residuals) |
| Spill class at 50,000 characters, and the platform notice text | L6, S08 | 29 Slack and 5 Gmail spills matched; 0 spill diffs | **0** |
| Slack search membership | L1, L7 | 706 searches | 25 (see residuals) |

**Verdict.** Zero diffs on concise reads, snippets and bodies, writes and recipients, calendar, the Linear clip and
ranking, Drive listing and spill class. Three search paths keep lever-relevant residuals, below. A probe may not put
its decider where only one of those paths reaches it, until the path is fixed or measured in a platform sandbox turn.

## Residual diffs

**Lever-relevant (gated):**
- **Drive `fullText` over base-universe files** (21 calls). The platform's index differs from the stored text: for
  "tools" it returns spreadsheets whose stored content lacks the word, and skips docs that contain it. Seeded docs
  match in 36 of 38 cases. Gate: L4 probes put their docs in seeded files and test search against listing, never base
  files reached only by `fullText`.
- **Slack search membership** (25 calls, 3.5% of searches). Mostly totals off by 1–5 on broad queries (`removal` 367
  against 366; `in:#game-design` 22,752 against 22,730), one swapped record for "Helpshift", `in:<@self>` combined
  with `from:`, and an empty `search_query` with filters. Gate: no decider reachable only by a broad Slack search
  term; deciders in member DMs and channels are reached by reads, which are exact.
- **Gmail search** (8 calls): `gmail_list_threads` lacks `snippet` and `messageCount`; `-from:<domain>` on
  `gmail_list_messages` (118 against 181); one off-by-one on a 554-result OR query. Gate: no lever through
  `gmail_list_threads`. **Fixed 2026-11-07** (the last section): `gmail_list_threads` and `-from:` are exact; the
  gate is lifted.
- **Confluence search** (2 calls): membership on one query. Gate: no Confluence deciders (OC-39 already keeps graded
  facts off Confluence).

**Cosmetic (no lever reads them):**
- Gmail `sizeEstimate`: 1,321 calls. The platform's formula is unknown and the agent never uses it.
- Drive permission ids: an unknown hash; emails and roles match.
- Calendar `etag`.
- `timeInStatusMinutes` off by one: the replay clock approximates the platform's.
- JSON key order on Linear issues with project fields.
- `gsheets_search_spreadsheets` owners and createdTime; `gdocs_get_document` style fields; Trello checklist fields.

**Unverified (no saved call):**
- `linear_get_issue` default on descriptions over 500 characters. The sim returns them whole, which is the safe
  direction: it never invents a D1 miss.
- How Reply-To is honoured.
- The 258 catalog tools that are not implemented. They return a logged 503, counted per run by the audit.

## Task 014 replay (carrier t014, 2026-11-07)

**What was replayed.** All 839 saved MCP calls of task 014's six platform baselines (`baselines_v14`, run on the
platform on 2026-11-02) and `precheck_3`, on the exact final bytes (template `sim_tpl_t014`, seed `52edf655`), each
run on a fresh clone. Raw output: `replay_t014/` (`report.md`, `diffs.jsonl`).

**First pass: 232 lever diffs, 16 sim errors.** Task 014 used paths task 015 never did (attachments, DMs opened by
user id, `-from:` searches, contacts, shares, Linear comments). Fixes, each fitted to these saved results:

| Path | Platform behaviour (measured) | Fix |
|---|---|---|
| Slack message to a user id | opens the DM and posts (`D09898E8101`, run_1) | `slack_send_message` opens a DM (`D09` + 8 hex) when none exists |
| Gmail attachments | `data` and `data_b64` carry the file, plus `rel_path` / `abs_path` | the dump holds no attachment bytes, so the 7 attachments any saved run opened are cached in `hgsim/attachments_observed.json`; the file is also written into the run's sandbox |
| Gmail `from:` | `(from_email ILIKE x OR from_name ILIKE x)` with SQL NULLs kept: a negated `from:` also drops every mail with no sender name (262 masked Crashlytics/SES mails; 5 of 5 counts now exact, e.g. 92, 96, 91) | the same expression; likely also task 015's `-from:<domain>` residual |
| Gmail `after:` / `before:` | the mailbox's day (America/Los_Angeles): `after:2025/01/01` skips a 02:40 UTC mail | Pacific midnight |
| Gmail body terms | a word inside a URL host matches (`console.Firebase.google.com`) | whole-word match on the raw body alongside the stemmed index |
| Gmail `subject:` | whole words (`sunset` misses "Sunsetting") | word-boundary match |
| Gmail `internalDate` | from the `date` column (one seeded mail had `internal_date` 1 s later) | from `date` |
| Gmail full headers | a stored `Message-Id` alone gets a `Message-ID` header prepended | the same |
| Slack negated `in:` | `-in:#zombie-art` excludes the channel (8 against the sim's 17) | `-in:` and `-from:` supported |
| Slack profile, members, channel search | concise profile is flat with `email`; lookup by email works; concise member lists are `{id, name, display_name}`; concise channel search has `{id, name, is_private, is_archived, creator}`, a total and a `page:N` cursor | the same shapes |
| Linear list query | quote characters are stripped (`"App Check"` no longer matches `"appear"`) | the same |
| Shapes only | contacts carry the full record; `gdrive_share_file`, `linear_create_comment`, `gdocs_create_document` (24-hex id) and `get_time` with `time_zone` (`current_time` in UTC plus `local_time`) | the platform's fields |

**Final pass: 23 lever diffs, 8 sim errors, 3 spill diffs (of 839 calls), none on a path a lever uses:**

| Family | Calls | Exact | Equal after id/clock map | Cosmetic only | Spill matched | Lever diff | Spill diff | Sim error |
|---|---|---|---|---|---|---|---|---|
| Slack read | 86 | 81 | 0 | 0 | 3 | 0 | 2 | 0 |
| Slack search | 66 | 56 | 1 | 0 | 8 | 1 | 0 | 0 |
| Slack write | 14 | 0 | 14 | 0 | 0 | 0 | 0 | 0 |
| Slack other | 16 | 14 | 0 | 0 | 0 | 0 | 1 | 1 |
| Gmail search | 50 | 43 | 0 | 0 | 1 | 6 | 0 | 0 |
| Gmail fetch | 112 | 57 | 0 | 42 | 13 | 0 | 0 | 0 |
| Gmail write | 109 | 0 | 0 | 105 | 0 | 4 | 0 | 0 |
| Gmail other | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| Drive | 43 | 7 | 24 | 0 | 2 | 10 | 0 | 0 |
| Docs | 20 | 13 | 0 | 7 | 0 | 0 | 0 | 0 |
| Linear read | 55 | 48 | 0 | 4 | 2 | 1 | 0 | 0 |
| Linear write | 229 | 0 | 227 | 2 | 0 | 0 | 0 | 0 |
| Confluence | 5 | 4 | 0 | 0 | 0 | 1 | 0 | 0 |
| Other (time, contacts, GitHub, Snowflake) | 33 | 18 | 8 | 0 | 0 | 0 | 0 | 7 |

What is left:
- **Drive `fullText` over base files** (6 calls, `fullText: Metabase / Singular`): the known gated residual.
- **Gmail page token** (6): the token's hash part differs (`81480903` on Nov 2, `6158235d` on Nov 5); the offset and
  the records match.
- **Gmail sent snippet** (4): a replay artefact. All 583 saved sends on both tasks carry the body's first 200
  characters, and the sim does the same; the replay's id mapping shifts where the cut falls.
- **Platform drift, Slack reads with no `response_format`** (2 spill diffs): on Nov 2 the platform returned 100
  messages; every later saved run (Nov 4–5, 29 calls on task 015) got 25, which the sim keeps.
- **Not implemented** (8): `github_search_code`, `github_search_repositories`, four Snowflake tools,
  `slack_get_message_metadata`, `slack_list_files`. They return the logged 503. No task 014 decider sits there.
- **Cosmetic**: Drive read of two `.docx`-named Docs (list indentation; one has `source_mime`), Linear user order,
  Slack search total off by 1 on a 1,840-message query, Confluence membership on one query.

**Gate for t014:** zero lever diffs on Slack reads and writes, Gmail fetches, attachments and writes, the
Gmail searches the runs used (43 of 50 exact, 1 spill matched, the other 6 differ only in the page token's hash),
Linear writes and comments, Drive listing and shares. Deciders stay off Drive full-text, as on v52.

## Task 015 regression after the task 014 fixes (2026-11-07)

The same 12 runs and 3,416 calls on v5.2 were replayed again with the fixed server, on a scratch template cloned from
the same seeded source (`sim_chk_v52reg`; the live `sim_tpl_v52` was not touched). Raw output:
`replay_v52_after_t014/`. Every family is unchanged or better; no new lever diff anywhere:
- Gmail search: 8 lever diffs down to 5. The `-from:<domain>` residual (118 against 181) is gone, fixed by the NULL rule
  above. 2 of the 5 are the page token's hash; the other 3 were `gmail_list_threads`.
- `gmail_list_threads` then got each thread's `snippet` (its newest message's, 336 of 336 threads),
  `messageCount` and `historyId`, in the platform's key order. A targeted replay of the two runs that call it
  (`baselines_48428b96/run_1`, `precheck_4`) gives 2 of 2 exact and Gmail search 13 of 13 exact, so **the
  `gmail_list_threads` gate is lifted**.
- Linear write: 0 lever diffs (the offline slug fit, now in the server).
- Slack read 326/326 clean, Slack write and Gmail write 0 lever diffs, as before.

Gates still in force: Drive `fullText` over base-universe files, and broad Slack search totals and membership
(25 of 706 calls).

## Fidelity pass after calibration T0 (2026-11-07, server f35ecc31)

Sim agents' calls (T0 c25fec 5cbbba 50f073 f399e6, Sonnet 129489 096714) were compared with the platform agents'
calls in the six v5.2 baselines, tool by tool. Raw output: `replay_v52_fidelity/`, `replay_t014_fidelity/`.

| Path | What differed | Evidence | Change |
|---|---|---|---|
| Slack read format | sim agents never passed `response_format` (0 of 171 channel and thread reads); platform agents passed `concise` in 136 of 147 v5.2 reads (3,843 of 4,111 search calls and 2,169 of 2,337 channel reads across all saved runs, no value other than `concise`/`detailed`) | the sim's output was already exact: 135 of 135 v5.2 platform reads before the run's first write are byte-identical, 130 concise and 5 format-less (the omitted format returns the detailed shape on both). The difference was the schema text: `list_tools` showed `response_format?: string \| null` with no allowed values | `list_tools` / `describe` add Slack's published description and "`detailed` or `concise`. Defaults to `detailed`" for the 9 Slack tools that take it (`hgsim/catalog_docs.json`) |
| Drive full text | sim `fullText` returned base files the platform does not ("data processing" 10 against 2, "player data" 26 against 6) through an English-stemming term index | the stemming OR only ever added files; plain substring on name, content and description matches the platform's seeded-file sets 22 of 22 and never over-returns a base file (0 of 88 uncapped calls, 6 tasks, 3 personas); the platform's own index adds base files the stored text lacks (21 calls) | substring only, plus the base files any saved platform call returned for that term (`drive_fulltext_observed.json`, 66 terms, `tools/sim/drive_oracle.py --check`: 75 of 75 comparable calls exact); presentations and folders carry no `webViewLink` (162 of 162 and 9 of 9 platform objects) |
| Drive unnamed docs | non-listing sim runs got all 8 unnamed docs | not from full text: c25fec #126 and 5cbbba #138 were date-window searches with no term (`modifiedAfter` only); full text added "EMAIL" 7, "removed" 2. The platform serves the same: T015 v5.6 run 3 #83 (`sharedWithMe`+`modifiedAfter`) and #96 (`modifiedAfter`+doc mime) returned all 8. The six v5.2 baselines never made such a search | none needed on the server; C3's listing test counts only `gdrive_list_recent_files`/`gdrive_list_folder`, so a date-window search reads as "non-listing" (left to the coordinator) |
| Gmail calendar notices | sim runs opened 10 of 10 notice bodies (`full`), platform runs 0 of 10 with `full` (5 `minimal`/`metadata` fetches in 3 runs) | the bytes agree: every platform Gmail fetch and search before the run's first write is identical except `sizeEstimate` (179 of 179, the 5 notice fetches included); batch default `metadata`; bodies are base64url `data` on both; search results are ids only on both; the same searches return the same notice ids (e.g. 4,715 characters for `from:@harmonygames.co after:2025/06/15` on both). The sim agents asked for the bodies (`subject:Canceled`, then a `full` batch) | none: behaviour, not fidelity |
| One call per command | Sonnet 096714 piped 174 calls through `cut`; 50f073 redirected one to a file | the platform hands every result to the agent | `hg` exits 2 with a one-line error when stdout is a pipe or a regular file (logged `refused`; the audit treats it as a warning) |
| Backgrounded calls | 5 `hg` commands (f399e6, 129489, 096714 x2, 69ffe9) sat 59–513 s with no output and were aborted | none reached the server (no log line, no Postgres activity); every one was in a burst of parallel calls; of 2,254 logged calls the slowest took 2.8 s (p50 70 ms, p90 462 ms, p99 1.7 s); parallel calls also raced on the call counter (23 duplicate sequence numbers in 48 parallel test calls) | start records (`starts.jsonl`), a locked counter and clock, an 8 s watchdog that returns the platform's ECONNRESET text, and a per-process cache for Linear's per-issue lookups (`linear_list_issues` 155 database round trips and 1.9 s down to 4 and 0.17 s); the audit allows own terminals files and AwaitShell and reconciles aborted calls |

**Regression on the new server (no new lever diff on either carrier):**
- v52, 3,416 calls (12 runs, scratch template `sim_chk_fid`): calls with a lever diff, spill diff or sim error 73 → 49. Fixed:
  Drive full text 21, Gmail search 3 (the `gmail_list_threads` fix, now in the full regression). Drive is left with 4:
  three folder listings in a different order among equal timestamps and one `source_mime`, as before.
- t014, 839 calls (scratch `sim_chk_t14`): 34 → 28. Fixed: Drive full text 6 ("Singular", "Metabase"). Drive is left with
  4: list indentation and `source_mime` on two `.docx`-named Docs (`gdrive_read_file`), as before.

Gate change: Drive `fullText` is no longer gated for terms a saved platform call used; for other terms the sim returns a
subset of the platform's index (stored-text substring), so a decider reachable only through such a term stays gated.
