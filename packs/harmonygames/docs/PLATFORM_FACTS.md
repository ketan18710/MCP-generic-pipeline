# Platform facts (observed, not assumed)

Fill this in from real observations only, with a date and task for each. The questions come from `docs/DECISIONS.md` §L.

**Paths** are repo-relative, except that a path with no `Archive/` or `task/` prefix inside an entry
about one task (such as `evidence/verify_3.sql`) is relative to that task's folder.

**Rules in force.** The rules are the V2 guidelines (`docs/instructions/v2/00_changelog.md` …
`11_qc_companion.md`) as revised by the Task Quality Guide
(`docs/instructions/v2/12_task_quality_guide_2026-09-27.txt`), and QC V2 (`docs/qc/QC_SPEC.md`) is
what reviewers score. Precedence is as set out in `docs/instructions/v2/README.md` and
`docs/qc/DELTAS.md`: the TQG is the later statement where it and the V2 set disagree, the QC page is
the standard for an L1 review, and any remaining conflict is logged in `docs/V2_MIGRATION.md`, Open
conflicts, not decided here. Every entry carries a V2 status:

- **Confirmed** — true under V2, or still the right rule.
- **Changed** — still useful; the entry states the V2 version.
- **Superseded** — no longer applies; the text is in `docs/history/PLATFORM_FACTS_superseded.md`
  and a one-line stub here keeps its number or heading.

An open question that V2 does not touch reads `Confirmed — still open; V2 silent`. A V2 fact
taken from a document rather than seen on the platform is marked "documented, not yet observed".

**Numbering.** The table below runs P1–P23. P25 appears inline under "Other observations"; P2, P9
and P24 exist only in `docs/DECISIONS.md` §L (and its staged copy,
`pipeline_v2/cutover/docs/DECISIONS.md`). A second register,
`pipeline_v2/cutover/docs/PLATFORM_FACTS.md`, was staged and never cut over: it repeats P1–P23 and
the inline P25, reserves P26 ("the retro's name for Q-4 and stays free"), adds P27–P48, and has no
P24. `docs/PLAYBOOK.md` 6a.8 allocated P49. V2 facts taken from the documents are **P50–P72**, in
"New under V2" at the end of the file; new observations start at P73 (`docs/PLAYBOOK.md`).
"The other register" below means that staged file.

| # | Question | Observed answer | Date / task | V2 status |
|---|---|---|---|---|
| P1 | What a Query-tab SELECT shows or lets you copy; how errors display | Results come back as **copyable JSON**. An empty result shows "No records found". A single `SELECT` that returns 16 rows of aggregated JSON (~32k tokens of output) came through in full, so combining reads into one superquery works. Error display not yet seen. Larger on review L1_003: a 3,056-byte read returned 2,442 rows, 1,044,933 bytes of JSON, in full (`review/queries/r2_claims_inventory.result.json`). | 2026-09-15 / task 001 (A1, 02c) | **Confirmed.** An Explorer observation that V2 does not describe; the Explorer is still author god-mode, so a Query-tab result sizes the universe but does not show what the persona can read (V2-03 §6). |
| P3 | Any form field asking for a changelog beyond the SQL | | | **Changed.** V2 names the step "Injection SQL and changelog" (V2-01 §5; V2-04 §2 "Injection SQL & Changelog") and says to keep the changelog entry aligned with the SQL, because a mismatch is its own defect (V2-02 §7). Whether a separate changelog field exists on the form is still unobserved. |
| P4 | Is there a Snowflake-backed schema, and can authors seed it? | **The Explorer Postgres has a `snowflake` schema with 54 tables.**<br>- **Metadata tables:** `snowflake_databases`, `snowflake_schemas`, `snowflake_tables`, `snowflake_columns`, `snowflake_query_history`. These probably back the agent's Snowflake tools (unverified).<br>- **49 warehouse tables** named `wh_<db>__<schema>__<table>`, e.g. `wh_analytics__marketing__ua_spend_unified_v2`, `…__install_attribution`, `…__singular_installs_raw`, `…__ad_spend_daily`, `…__app_store_reviews`, plus game_events, monetization, raw_telemetry, finance, live_ops.<br>- **Not yet verified:** whether rows authors insert become visible through the agent's Snowflake tools. | 2026-09-15 / task 001 (A2, S1) V2: confirmed live for task agents (OC-29), but synthetic per QC row 17: no graded fact rests on them alone (OC-39). | **Changed.** Snowflake is a valid task source (V2-00 "Universe work in flight"; V2-02 §2), unclassified for ACL (V2-03 §3), being regenerated (so re-count these tables after the refresh, P61), and "Snowflake answers must be derived" (V2-02 §8). Whether author-seeded Snowflake rows are visible through the agent's tools is still unverified. |
| P5 | superseded, see docs/history/PLATFORM_FACTS_superseded.md | | | |
| P6 | Opus baseline re-run: cost and limits | | | **Changed.** The model is Opus 5.5, and the baseline is "six trajectories on Opus 5.5, one run only" (V2-01 §9; V2-10 §8). Whether the platform allows a re-run, and what one costs, is still unobserved. |
| P7 | The runners' "now" value | | **Resolved 2026-10-04 (OC-01):** QC row 15's "today" is February 14, 2026 00:00, matching the guidelines. | **Changed — answered, but contested.** V2 fixes February 14, 2026, 00:00 UTC (V2-01 §2; V2-02 §3; TQG §1) while QC V2 row 15 still says February 28, 2026; author against Feb 14 (`docs/qc/DELTAS.md` §1.1). Observed: the gateway `get_time` tool returned `2026-02-14T00:03:34Z`, `00:04:08Z` and `00:05:48Z` in three runs on tasks 001–003 (`Archive/task001_…/runs/opus_baseline1/trajectory-run-6.json`, `Archive/task002_…/evidence/runs/opus_baseline/run5.json`, `Archive/task003_…/evidence/runs/baseline_v3/run4.json`), but the container's `date -u` returned the real date, `Tue Sep 15 22:41:14 UTC 2026` (`Archive/task001_…/runs/haiku_run2_trajectory.json`); task 004 records the same clock (`task/0_SHIPPED.md` L4). Confirm again in the first Opus 5.5 trajectory. **Seen on Opus 5.5 (review L1_003, 2026-10-06):** `get_time` returned 2026-02-14T00:01:21Z to 00:02:21Z in 5 of 5 calls (e.g. `review/evidence/ours/runs/baseline_run19/run4.json` idx 113–114; P98). |
| P8 | Do sandbox universe files include our seeds? | | | **Changed.** V2-04 §1 says the sandbox "holds the same universe files the agent will work against", which leaves open whether seeded rows appear there. `/injection` has graded against the archive export (section below), and task 004's run-4 evals found the seeded `ENG-2438` "absent from the base archive" (loose bullet "Never submit the comment-free paste copy…"; `task/evidence/evals/notes/run4_diagnosis.md`, 2026-09-23), which points to No (inferred, not tested). |
| P10 | When the Explorer universe resets; whether `_changelog` empties | **Partly answered.**<br>- **Before the redeploy (2026-09-14 load):** the changelog was not empty. `slack.slack_messages` UPDATE × 683,230 (18:04–18:07Z) and `gmail.gmail_messages` UPDATE × 103,477 (18:09–18:11Z), which were full-text column backfills.<br>- **After the user redeployed the universe (2026-09-15): `_changelog` has 0 rows.** The base data is unchanged: Robert's Slack user (deleted=false) and Contacts row, all 5 channel IDs, last Slack 2026-02-13T04:19:59Z and last Gmail 2026-02-13T02:29:31Z all match session 1. So a redeploy restores the base universe and clears the changelog, as the user said a fresh task should.<br>- **Columns:** `id, timestamp, schema_name, table_name, operation, row_id, summary, changed_fields`.<br>- **Later the same day (round 7 F2, before any seed was run): `_changelog` = 786,707 rows again.** That is exactly the backfill baseline (683,230 + 103,477). So the environment was reloaded between the round-3 sync check and round 7, with no user edits in between, and the load backfill logged itself again. **An empty changelog is not a stable state.** Always verify seeds by literal `row_id`s (round8 W3), never by the total count.
- **Still open:** what triggers the reload (24-hour TTL, a session change, or runners). Check the count again before seeding and after the Opus 5.5 pre-check. | 2026-09-15 / task 001 (A3, S3, round3_sync) | **Confirmed** as an observation. V2 adds that a reviewer re-injects the SQL into a fresh environment when a re-run is needed, so the submitted SQL must reproduce the universe from base data alone (V2-01 §5; V2-02 §7); keep verifying seeds by literal `row_id`s. |
| P11 | What a reviewer "redeploy" restores | | | **Changed — answered in part.** A reviewer re-injects the SQL into a fresh environment; if it does not reproduce the universe, the task cannot be re-run and is returned (V2-02 §7; V2-01 §5). A reviewer redeploy itself is still unseen; the other register's P11 records author redeploys on tasks 001 and 002, the second task-002 one wiping the seed (its P28). **Seen 2026-10-04 and 2026-10-05, review L1_003:** a reviewer redeploy returns the base universe and drops the author's seed ("base only: author seed and fix both gone", `review/0_STATUS.md` L98, L228). After each, the author seed and the fix were pasted again and the checks read all true (`review/queries/r17_1_clean_inject.result_run18.json` 14/14, `r14_1_seed_ready.result_run18.json` 16/16). Re-paste the seed before any fix. Whether `_changelog` empties is UNVERIFIED (not queried). |
| P12 | Enforced PK/unique constraints; do chatbot reversions undo SQL rows? | | | **Confirmed — still open; V2 silent.** Partly answered in "ID and value formats" below (Slack UNIQUE (channel_id, ts); Trello PK `id` only). V2 fails a duplicate key as an Identifier / Uniqueness / Format Inconsistency (V2-09 §6), so check uniqueness yourself. |
| P13 | Multi-block SQL in the Query tab and in `/injection`; executes or lints | **Query tab: answered.**<br>- **Reads:** a paste with 3 statements (C4) showed only the first result, so reads go into one combined `SELECT`.<br>- **Writes:** a paste of `10_seed.sql` (2 `BEGIN…COMMIT` blocks, 7 INSERTs + 1 guarded UPDATE, SQL comment header) **executed every statement**. Round 8: all 8 rows read back; the changelog went 786,707 → 786,715 with exactly our 8 `row_id`s; the board UPDATE applied; seeded Slack rows are found by both `text_fts @@ plainto_tsquery('english', 'readout')` and ILIKE.<br>- **`/injection`:** see the V2 status. | 2026-09-15 / task 001 (C4, round8) | **Confirmed.** Task 004's `/injection` passed on one transaction with two INSERTs, 15 rows (`task/0_SHIPPED.md` "Fingerprints"), so multi-statement SQL is accepted; whether `/injection` executes or only lints is still not shown ("It reads your SQL", V2-04 §5). The SQL is the only record of the change (V2-02 §7). **Shown 2026-10-05/06, review L1_003: no eval executes the SQL.** `/injection` (`injection-static-v2`): "Static review only. The SQL was not executed. The bundled injection schema is unverified and has no FK/unique/check definitions" (`review/evidence/ours/evals/injection/run14.md` L11). `/prompt`, `/oe`, `/rubric` and `/hardness` model it as a static overlay on `universe_manifest.json` (base `hg4-2026-08-31`), "never executed" (`prompt/run14.md` L13, L33; `oe/run5.md` L16; `rubric/run8.md` L16; `hardness/run6.md` L26, all under `review/evidence/ours/evals/`). The live Explorer does have FKs (`ON UPDATE NO ACTION`, `review/queries/r3_3_constraints_finance.result.json`), so constraint and generated-column failures appear only on the live paste: dry-run locally and verify live. |
| P14 | How authors read base Snowflake data | Directly, from the `snowflake` schema in the Query tab (see P4). | 2026-09-15 / task 001 (S1) V2: confirmed live (OC-29), synthetic per QC row 17 (OC-39). | **Confirmed**, and it matters more: Snowflake is a task source and its figures must be derived (V2-02 §2, §8). Re-read after the regeneration (V2-00 "Universe work in flight"). |
| P15 | Do probe runs pollute submission runs? | | | **Changed.** V2's flow has one Opus 5.5 pre-check and then the baseline (V2-01 §8–§9) and describes no probe runs outside it. Still open whether any other run is possible, and whether it would pollute the submission. |
| P16 | How write tools allocate IDs and sequences | | | **Confirmed — still open; V2 silent.** |
| P17 | Which control is the taxonomy persona and which is AMV | | | **Confirmed — still open.** V2 removed the taxonomy screenshots pending a worked example built under the V2 taxonomy (V2-00 "What changed", row "Documentation set"; V2-01 change log). |
| P18 | Where the persona artifact and "universe data" are submitted | | | **Confirmed — still open; V2 silent** on a persona artifact. For universe changes, V2 names the injection SQL as the only record (V2-02 §7). |
| P19 | superseded, see docs/history/PLATFORM_FACTS_superseded.md | | | |
| P20 | How the panel counts signatures when a run is perfect; what exactly 75% shows | | **Superseded in part 2026-10-02 (OC-35, P87):** a mean of 90% or more fails; pass@1 must be 50% or less. | **Changed.** 75% or above fails (V2-01 §14; QC V2 row 28 ">=75%"). Signatures are counted among failing rollouts only; at least 2 patterns are needed, two failing rollouts are different patterns only if they differ on at least 2 rubric results, and no exact set may cover more than half the failing rollouts (QC V2 row 29; V2-10 §6 counts any different set as a new signature, `docs/qc/DELTAS.md` §1.7). The builder's Difficulty & Failure-Pattern Check screen still shows pass@1 < 40% and three signatures and is stale (V2-01 §14; V2-10 §6); the other register's P20 records the T002 panel (6 of 6 failing, 6 signatures, largest 16.7%) but never a panel with a perfect rollout. |
| P21 | Rubric-only fix: new baseline or verifier re-run? | | | **Confirmed — still open under V2.** The other register's P21 records that task 002 re-ran the verifier on the same six rollouts after a rubric-only fix. V2 grades rubrics against the six baseline rollouts only (TQG §3) and does not say whether a fix needs a fresh baseline. |
| P22 | What `linear_show_data` and `contacts_show_data` return | | | **Confirmed — still open; V2 silent.** |
| P23 | superseded, see docs/history/PLATFORM_FACTS_superseded.md | | | |

## V2 status index

One line per entry; the detail sits in place. The V2 facts P50–P72 are in "New under V2" at the
end of the file. A Superseded row points to `docs/history/PLATFORM_FACTS_superseded.md`.

| Entry | V2 status | One-line note | Citation |
|---|---|---|---|
| P1 | Confirmed | Query-tab JSON output; V2 does not describe the tab | V2-03 §6 |
| P2 (recorded in DECISIONS §L only): `/injection` and `INSERT … SELECT` | Confirmed — still open; V2 silent | Literal IDs stay the default | `docs/DECISIONS.md` §L |
| P3 | Changed | Step is "Injection SQL and changelog"; changelog must match the SQL; separate field unobserved | V2-01 §5; V2-02 §7 |
| P4 | Changed | Snowflake is a task source, unclassified for ACL, being regenerated | V2-00 "Universe work in flight"; V2-02 §2, §8; V2-03 §3 |
| P5 | Superseded | Moved to history; the model is Opus 5.5 (P59) | V2-00 "What changed"; V2-09 §9 |
| P6 | Changed | Opus 5.5, "one run only"; re-run cost unobserved | V2-01 §9 |
| P7 | Changed — answered, but contested | Feb 14, 2026 00:00 UTC documented and seen via `get_time`, on Opus 5.5 too (L1_003); QC V2 row 15 says Feb 28 | V2-01 §2; V2-02 §3; `docs/qc/DELTAS.md` §1.1 |
| P8 | Changed | Sandbox holds "the same universe files"; seeds there unobserved, task 004 evidence points to No | V2-04 §1 |
| P9 (recorded in DECISIONS §L only): re-run an errored rollout, never proceed with five | Changed | Up to two errored runs are allowed; three or more fail | QC V2 row 30; V2-09 §9; V2-10 §6 |
| P10 | Confirmed | Plus: the reviewer re-injects the SQL into a fresh environment | V2-01 §5; V2-02 §7 |
| P11 | Changed | Answered in part: re-inject into a fresh environment or the task is returned; a reviewer redeploy returns base only, seed dropped (L1_003) | V2-02 §7; V2-01 §5 |
| P12 | Confirmed — still open; V2 silent | Partly answered by "ID and value formats" | V2-09 §6 |
| P13 | Confirmed | Task 004 `/injection` PASS on one transaction, two INSERTs; no eval executes the SQL (L1_003) | `task/0_SHIPPED.md` "Fingerprints"; V2-02 §7 |
| P14 | Confirmed | Matters more now that Snowflake is a source | V2-02 §2, §8 |
| P15 | Changed | One pre-check then the baseline; no probe runs described | V2-01 §8–§9 |
| P16 | Confirmed — still open; V2 silent | — | — |
| P17 | Confirmed — still open | Taxonomy screenshots removed pending a V2 worked example | V2-00 "What changed", row "Documentation set" |
| P18 | Confirmed — still open; V2 silent | The injection SQL is the only record of universe changes | V2-02 §7 |
| P19 | Superseded | Moved to history; the 100% run's role is P60 | V2-00 "What was removed outright"; V2-10 §2 |
| P20 | Changed | ≥75% fails; ≥2 patterns differing on ≥2 results; ≤50% concentration; builder screen stale | QC V2 rows 28–29; V2-01 §14; V2-10 §6 |
| P21 | Confirmed — still open | Task 002 re-verified the same six rollouts (other register P21) | TQG §3 |
| P22 | Confirmed — still open; V2 silent | — | — |
| P23 | Superseded | Moved to history; Confluence and Snowflake are task sources, ACL unclassified (P61, P64) | V2-00 "Universe work in flight"; V2-02 §2; V2-03 §3 |
| P24 (recorded in DECISIONS §L only) | Superseded | Moved to history; Oracle Events are the V2 artifact | V2-06 §1 |
| P25 (inline under "Other observations") | Changed | Injection SQL at step 5, before the prompt at step 6; no later form (other register P44) | V2-01 "The four stages" |
| P49 (allocated in `docs/PLAYBOOK.md` 6a.8): can a single off-cycle Opus rollout be launched before Manual Step 5, at what cost, and does it count against the baseline? | Changed | V2's pre-check is one Opus 5.5 run after `/injection` and `/prompt`, before `/hardness`, separate from the six; a "too easy" answer blocks until the task is harder (implying a re-run, P72); launching it earlier and its cost are still open. **User, 2026-10-24 (task 010): the pre-check runs only after the evals approve (`/injection` and `/prompt` passed)**, so it cannot be moved earlier | V2-01 §8, "The four stages" |
| "The call-count gate is >15 necessary calls" | Superseded | Moved to history; the stub states the current tier rule | QC V2 row 14; V2-10 §1–2; `docs/qc/DELTAS.md` §3 |
| "Slack reads are NOT access-controlled, and there is no denial shape in this environment" | Changed | Runtime facts stand; V2's written policy is member-only, and a denial reads "not found" | V2-03 §3–§4, §9; FE §4.4 |
| "Full channel membership for all 985 channels is already on disk" | Confirmed | God-mode data; confirm reach from the persona's view | V2-03 §6 |
| "Slack channel metadata is effectively empty: `topic` 1 of 110, `purpose` 16 of 110" | Confirmed | V2 silent | — |
| "Channel reads: agents paginate, but never deeper than 7 calls on one channel" | Changed | Earlier-model behaviour; on Opus 5.5 one page per channel, 27 of 27 reads (L1_003) | FE §4.1, §9.2 |
| "Multi-word Slack search dominates and mostly fails" | Changed | Earlier-model behaviour; on Opus 5.5 multi-word is 12% of searches and 4 of 11 hit (L1_003) | FE §4.1, §9.2 |
| "The zero-call test: a mechanism resting on an unused tool is always-fail by measurement" | Changed | A concentration and invalid-all-fail risk; on Opus 5.5 Docs bodies are read in 60 of 65 runs (L1_003) | FE §4.1; QC V2 rows 22, 29 |
| "Every cohort in this universe arrives in one bulk call" | Confirmed | Extend the test to Confluence and Snowflake | FE §4.3 |
| "Table names (observed, S1, 2026-09-15)" | Confirmed | Re-read the live schema; Confluence and Snowflake tables may move | V2-00 "Universe work in flight"; FE §9.5 |
| "ID and value formats (observed; sample ≥3 per table again before seeding)" | Confirmed | V2 requires IDs in the existing format | V2-02 §6; V2-09 §6 |
| "Explorer chatbot (observed 2026-09-15, task 001)" | Confirmed | LLM ban covers prompt, Oracle Events, criteria; its edits must reach the SQL | V2-04 §1; V2-02 §7 |
| "Agent runtime (observed in Haiku run 1 trajectory, task 001, 2026-09-15)" | Changed | Earlier-model runtime; Confluence and Snowflake are countable sources; Opus 5.5 runtime in P94, P98 | FE §9.2; V2-02 §2 |
| "Added from Opus baseline 1 (6 runs, task 001, 2026-09-15; …)" | Changed | Opus 4.8 behaviour; its Snowflake use is a legitimate path; the "2 KB cut" was a preview, the cut is ~50,000 characters (P94) | FE §9.2; V2-02 §2 |
| "Other observations" | Changed | Step order matches V2's stage table (P25); Gmail's full-text column is generated (L1_003) | V2-01 "The four stages" |
| "The `/injection` eval grades against the archive export, not the live database (observed 2026-09-16, task 002)" | Confirmed | V2 `/injection` seen on L1_003: a static overlay on the archive export, never executed (P13); paste is the SQL only | V2-04 §2, §5; `docs/evals/README.md` |
| "2026-09-21, task 003 — the same field bit us again, and now we know the exact values" | Confirmed | Seed values stand until a V2 `/injection` says otherwise | V2-09 §6 |
| "A record existing is not a record the persona can read (observed 2026-09-16, task 002)" | Confirmed | Strengthened; add Confluence and Snowflake as verify-first | V2-03 §3, §6, §9, §10 |
| "`/rubric` audit — what it actually enforces (observed 2026-09-16, task 002, runs 1–2)" | Changed | Audit-only; V2 checks; coverage against Oracle Events; QC framing rules softer | V2-04 §2, §5; V2-07 §5–§6, §8; QC V2 rows 23, 25–26 |
| "`/rubric` in create mode rewrites before saving — sync back from its report (task 002, run 4)" | Superseded in part | Create mode moved to history; the all-fail and thread-reply findings stay | V2-00 "What changed", row "Rubric prefill"; V2-04 §5 |
| "`/rubric` PASS does not mean the golden is true (task 002, 2026-09-16)" | Changed | A `/rubric` PASS does not verify Oracle Event facts; run `/oe` paired | V2-04 §2–§3 |
| "What to paste with `/rubric` — per the manual, nothing" | Superseded | Moved to history; V2-04 §2 lists five paste items (P54) | V2-04 §2, §7 |
| "Step 10 builder and its AI linters (seen 2026-09-17, task 002)" | Changed | Builder opens empty; two AI linters seen under V2, one reading another task (P106) | V2-07 §1 |
| "Anonymised tokens are not stable identities (golden run 3, task 002)" | Confirmed | Applies to Oracle Events and rubrics | V2-06; V2-00 "Universe work in flight" |
| "From the exact eval prompts (docs/evals/, saved 2026-09-17)" | Changed | `/rubric` lines are from the earlier eval text; the rest moved to history | `docs/evals/README.md` |
| "MCP tools read the live database, and Trello card listings omit `desc` (task 003, 2026-09-21)" | Confirmed | Tool-layer fact; V2 silent | V2-04 §1 |
| "The MCP tool catalog is on disk: 322 tools, with parameter signatures (task 004, 2026-09-22)" | Confirmed | The catalog governs writes | V2-03 §5 |
| "Two entries in this file need qualifying as a result" | Confirmed | Both qualifications stand | V2-02 §8 |
| "Where per-entity call volume actually is: GitHub" | Changed | Tool list stands; the graded count is the rollouts' actual count | QC V2 row 14; FE §4.2 |
| "Every service has an async job pattern" | Confirmed | V2 documents the async setting (P62) | V2-01 §3; V2-02 §8 |
| "Confluence and Snowflake are fully stocked, and P23 still stands" | Superseded in part | "Callable and return real data" stays; the rest moved to history | V2-02 §2 |
| "Slide and PDF content is invisible at the Drive level (task 004, 2026-09-22)" | Confirmed | An Oracle Event must name where the data lives | V2-06 §6 |
| "The schema cache goes stale, and the drift includes design-relevant columns" | Confirmed | Invented columns fail; regeneration may move tables | V2-02 §7; V2-00 "Universe work in flight" |
| "Gmail tool renderings come back base64, and full threads are written to files (task 002)" | Confirmed | Tool-layer fact; on Opus 5.5 bodies are read in 65 of 65 runs (L1_003) | FE §9.2 |
| "A mechanism every run misses removes Golden before the baseline runs (task 002)" | Superseded in part | The label argument moved to history; the tier table stays as earlier-model evidence | FE §4.1; QC V2 rows 22, 29 |
| "The Explorer Query tab mangles SQL comments and leading whitespace (task 003, 2026-09-19)" | Confirmed | V2 silent | — |
| "`github_search_pull_requests` does not support `OR` (task 003, Opus pre-check run 2, 2026-09-21)" | Confirmed | Tool defect; keep Oracle Event parameters off `OR` queries; Gmail `OR` works (P90) | V2-06 §6 |
| "The Deterministic Golden Answer field truncates at 5,000 chars, silently" | Superseded | Moved to history; the V2 fields' caps are unknown (P56) | V2-06 §3; V2-01 §12 |
| "The hinted reference run is on Opus, not Kimi K3, and the eval text disagrees" | Superseded | Moved to history | V2-00 "What was removed outright" |
| "Stripping comments from seed SQL must respect string literals" | Confirmed | Strengthened: the SQL must reproduce the universe | V2-02 §7 |
| "Verification queries go stale with the seed" | Confirmed | V2 silent | — |
| "The platform's prefilled rubric can be scrambled" | Changed | Prefill off; still diff the saved copy before believing a linter | V2-04 §5; V2-07 §1 |
| Loose bullet "Authored narrative files exist alongside the primary export…" | Confirmed | Its "quote only" list omits Confluence and Snowflake, which are sources | V2-02 §2 |
| Loose bullet "Reachability is judged against the ACL matrix…" | Confirmed | Strengthened | V2-03 §9; V2-04 §5 |
| Loose bullet "Never submit the comment-free paste copy of a seed to `/injection`." | Confirmed | Strengthened | V2-02 §7 |
| Loose bullet "When a verification check and a written claim disagree…" | Confirmed | V2 silent | — |
| Loose bullet "A repository with zero rows in the commit table can still hold a full source tree." | Confirmed | V2 silent | — |
| Loose bullet "`confluence_search` and `confluence_get_page` return real content…" | Changed | Confluence is a source: count it for uniqueness and in Oracle Events | FE §4.11, §9.5; V2-02 §2 |

## The call-count gate is >15 necessary calls

Moved to docs/history/PLATFORM_FACTS_superseded.md. The tier is graded on the rollouts' actual
count — the 100% run's count if one exists, else the six-run average — with Normal 50–100 and
Long-Horizon 100–500+; below fails and above is a Borderline non-fail (QC V2 row 14; V2-10 §1–2;
TQG §1; P60). V2's guidelines still fail an average under 15 (V2-09 §9) though QC V2 removed that
row (`docs/qc/DELTAS.md` §1.5). Whether sub-agent calls count toward the minimum is open
(FE §4.2; `docs/V2_MIGRATION.md` ND-01); task 002 recorded main and sub-agent calls separately
(P60).

## Slack reads are NOT access-controlled, and there is no denial shape in this environment

**V2 status: Changed.** The measurements stand as runtime observations, but V2-03 §3
describes Slack as "only channels the persona is a member of", V2-03 §4 says a denied read
returns "not found" (so the two `message_not_found` results below, which this section does not
explain, are the ones to re-check), and V2-03 §9 fails a task that requires a read the persona
cannot make. So reliance on non-member channels is a risk to log, not a licence (FE §4.4; the
member-only default and its written exception are OC-14).

Measured 2026-09-23 across the full **4,271-call, 41-trajectory** corpus (task 004 audit).

**The decisive call:** `Archive/task002_.../evidence/runs/opus_baseline/run1.json` record 312,
`slack_read_channel` on `CC8EEE2F198D`, whose `members_json` is `["EMPLOYEE_0038_SLACK_ID"]` —
Leonard only. The acting identity is pinned by the tool layer's own
`"actor": "robert@harmonygames.co"` in a `gdrive_share_file` result in the same run. It
returned `{"ok": true, "messages": [...]}` with full bodies.

**Corroborated** by `slack_search_public_and_private` returning full message bodies from
`live-ops-site-hook-up`, `[SOURCE_ORG_0001]-tools` and `[SOURCE_ORG_0001]-monkey` — three
ordinary public channels the acting persona was not in.

**ZERO ACL denials exist in 4,271 calls.** `not_in_channel`, `access_denied`,
`not_authorized`, `permission_denied`, `forbidden`, `missing_scope`, `invalid_auth` — **no hits
corpus-wide.** The complete Slack error-code set is `user_not_found` (14, a `from:` filter
failing to resolve), `file_content_unavailable` (6), `invalid_arguments` (4),
`message_not_found` (2), `channel_not_found` (2 — an `in:` filter failing to resolve a *name*,
arriving with a `"did not resolve"` warning, **never an ACL refusal**) and
`missing_query_or_filter` (2).

**Consequence, and it is a ban:** an agent here **cannot be denied, so it can never report a
denial.** Grading a denial report is an always-fail mechanism by measurement. This removes
container-only reachability — which 002's judges called *"the only genuine instance of the
assigned task skill in the entire material set"* — from the available mechanism set entirely.

**Untested:** private non-member reads. Every private channel ever read had the persona as a
member, and the decisive call is an `FC:` pseudo-channel (`created: 0`) — public by every flag
the tool layer exposes, but synthetic.

**Corrected counts** (the earlier 167/15 figure was a subset): `slack_read_channel` **236 calls
across 22 trajectories**, `slack_read_thread` 64/16, `slack_conversations_history` 62/11,
`slack_conversations_replies` 29/9, `slack_get_conversation` 15/8.

**Persona note:** 37 of 41 trajectories ran as `robert@harmonygames.co`; only task 004's
`haiku_v3` and `opus_v4` ran as Arthur, and **both contain zero Slack message reads.**

## Full channel membership for all 985 channels is already on disk

**V2 status: Confirmed.** Still the cheapest membership source. It is Explorer
(god-mode) data, so it sizes the population, and reach must still be confirmed from the persona's
view (V2-03 §6, §10).

`task/queries/round01/s1_persona_backbone.result.json` section `h_channel` carries verbatim
`members_json` for **every** channel, not just the current persona's. Cross-validated against a
task-001-era query — the arrays are identical across eras, so the seeded universe has not
drifted. **Use it instead of writing a new membership query.**

## Slack channel metadata is effectively empty: `topic` 1 of 110, `purpose` 16 of 110

**V2 status: Confirmed.** V2 is silent, and Slack is not part of the Confluence and
Snowflake regeneration (V2-00 "Universe work in flight").

Measured 2026-09-23 across all 110 channels visible to the task-004 persona
(`task/queries/round18/s18_subject.result.json`). **The only `topic` in the entire visible
universe** is `[SOURCE_ORG_0001]-gpt` -> *"Working &amp; GPT-4o"*. Across 20 hand-picked product
concept channels, every `topic` is empty and every `purpose` is empty but one
(`puzzle-editor` -> *"Puzzle editor related issues, "*).

**Consequence:** there is **no mechanical way to classify a Slack channel by subject.** A
cohort defined as "channels about product concepts" cannot be made crisp from data, so it
carries an irreducible Unique-Ground-Truth risk at the margin. Same class of finding as
`slides_pages.notes` and `table_json`, both measured empty everywhere — **check a metadata
field is populated before designing on it.**

## Channel reads: agents paginate, but never deeper than 7 calls on one channel

**V2 status: Changed.** Measured on earlier models (Haiku 4.5, Opus 4.8 and runs
labelled `claude-opus-5`, P59); V2 grades Opus 5.5 (V2-00 "What changed"), so treat the depth cap
as a prior and re-measure on the first Opus 5.5 trajectories (FE §4.1, §9.2). Re-measured
2026-10-06 on review L1_003, at the end of this section.

Measured across all **167 `slack_read_channel` calls in 15 trajectories** (task 004,
2026-09-23). This corrects the single Haiku observation under "Agent runtime" below.

**They do paginate.** 64 of 167 calls (38%) carry a positional parameter — `oldest` 38,
`latest` 39, `cursor` 19 — and `limit` is set on 165 of 167, overwhelmingly small: 100 x 47,
60 x 28, 40 x 25, 30 x 21. The commonest action after a channel read is another channel read,
60 of 167.

**But the depth cap is hard and low.** Consecutive read chains on one channel run 1 to 7, mean
**1.56**, maximum **7**, and 61 of 97 run-channel pairs got exactly one. At the modal limit
that reaches roughly **400-700 messages**.

**Design consequence:** evidence in the most recent ~100 messages of a channel is reachable in
one call. Evidence in the **middle of a channel over ~700 messages is unreachable by any agent
observed**, and grading it is an always-fail mechanism. Ask for "the most recent stretch", never
"read to the end."

**Re-measured on Opus 5.5 (review L1_003, 2026-10-06; 65 trajectories): one page per channel.**
27 channel or DM reads (`slack_read_channel` 23, `slack_conversations_history` 4) in 21 runs, all
newest first: `oldest` set in 17, `cursor` in none, and `has_more: true` left unfollowed 10 times.
The Arthur–Owen DM `D05S1S2AB5M` (4,975 messages, `review/queries/r10_1_owen_arthur_channels.result.json`)
was read in 14 runs, always its newest page. Whether a run opens Slack at all also varies: 17 of 65
runs made no Slack call, 41 of 58 on the fixed task did, and 2 of 6 in the final batch
(`docs/retro/2026-10-06_raw/D_platform_tooling.md` D6). On Opus 5.5 the reachable stretch is a
channel's newest page, and only for runs that open Slack.

## Multi-word Slack search dominates and mostly fails

**V2 status: Changed.** The same earlier-model corpus; re-measure the multi-word share
on Opus 5.5 (FE §4.1, §9.2); re-measured 2026-10-06, at the end of this section. V2 describes search as "fuzzy" and returning "ranked candidates"
(V2-05 §06), which the zero results measured here do not match, so keep seeding plain words.

Of **695 `slack_search_public_and_private` queries**, **539 (78%) are multi-word** — the exact
shape "Agent runtime" below records as returning zero. Real examples:
`'Leonard Combo Fighter paid UA test readout structure'`,
`'posted how I want it put together structure format document'`.

So the most-used tool in the corpus is largely **failing**, and 695 calls is the signature of
repeated failure and retry rather than of successful shortcutting. Two consequences: the search
collapse path is weaker than raw call counts suggest, and **a seeded control record must use
the plain words an agent will actually type.**

**Re-measured on Opus 5.5 (review L1_003, 2026-10-06): no longer dominant.** 11 of 91 Slack
searches (12%) were multi-word, against 78% above. Their words are ANDed, and 4 of the 11 returned
hits (`combo fighter UA` 5; `Singular LLC` 0). The rest were one word, a sender or a date (P93;
`docs/retro/2026-10-06_raw/D_platform_tooling.md` D5). The plain-words rule stands.

## The zero-call test: a mechanism resting on an unused tool is always-fail by measurement

**V2 status: Changed** (FE §4.1). A near-zero tool predicts a criterion that fails every run, which then sits in every
failing signature and risks the concentration band (QC V2 row 29) and an invalid all-fail (QC V2
row 22). Recount on Opus 5.5; recounted 2026-10-06, after the table.

Counted across **4,271 recorded calls in 41 unique trajectories** (task 004 audit, 2026-09-23;
19 files on disk are byte-identical duplicates, so dedup by content hash before counting).

| Tool | Calls | Trajectories | Status |
|---|---:|---:|---|
| `slack_search_public_and_private` | 695 | 25 | dominant collapse path |
| `slack_read_channel` | 167 | 15 | strongest per-container read |
| `slack_read_thread` | 50 | 11 | proven |
| `github_search_code` | 29 | 4 | max 14 in one run |
| `linear_get_issue` | 23 | 11 | proven |
| `github_get_file_history` | **4** | 2 | effectively unusable |
| `gslides_get_presentation_text` | **0** | 0 | **banned** |
| `gdocs_get_document` | **0** | 0 | **banned** |
| `trello_get_board` | **0** | 0 | **banned** |
| `github_get_blame` | **0** | 0 | **banned** |

It is behavioural, not availability — all of these appear in the exposed tool list of every run
(356-379 tools). **Run this test before designing a mechanism, not after.** It has now killed
four: the slide-deck spine, per-path file history, and any design leaning on Docs or Trello
container reads.

**Recounted on Opus 5.5 (review L1_003, 2026-10-06; 65 trajectories, 3,568 calls): Docs reads are
not banned.** The table counted `gdocs_get_document` on earlier models. On Opus 5.5, 60 of 65 runs
called `gdrive_read_file` (83 calls in 44 runs) or `gdocs_get_document_text` (140 in 21), and Owen's
load-test doc (`f_8c41d2e07b93a5f61e2d7c`), linked from a ticket, was opened by id in 50 of the 50
runs made after it was seeded. A fact in a Drive doc that `gdrive_search` (141 calls in 61 runs)
returns is read by nearly every run. Trello (19 calls), Confluence (6) and Snowflake (1, no
`snowflake_execute_query`) stay near zero, which agrees with the table
(`docs/retro/2026-10-06_raw/D_platform_tooling.md` D7, "Other counts").

## Every cohort in this universe arrives in one bulk call

**V2 status: Confirmed.** Extend the collapse test to Confluence (`confluence_search`
with CQL and `includeBody`) and Snowflake (`snowflake_execute_query`), both task sources
(FE §4.3; V2-02 §2).

Measured across four task-004 designs: `github_list_pull_requests` returns all 37 PRs in one
39.8 KB response; `gsheets_values_batch_get` returns a whole sheet; `github_list_commits` with
`since` returns the entire post-cutoff set; 78 decks are one query. **No entity set here has
per-member evidence that resists a bulk listing.** It is the reason crisp-rule designs come out easy — one bulk read answers many rows,
so a strong model applies the rule consistently. Detail: `task/STRUCTURAL_FINDING.md`.

## Table names (observed, S1, 2026-09-15)

**V2 status: Confirmed.** Re-read the live schema at the start of a task (section "The
schema cache goes stale" below). The `snowflake` line points to P4's 54 tables, and both the
`confluence` and `snowflake` tables may move with the regeneration (V2-00 "Universe work in
flight"); FE §9.5 notes that our QL I1 schema-verify list has never included `snowflake`.

- **slack:** slack_channels, slack_drafts, slack_emojis, slack_files, slack_messages, slack_scheduled_messages, slack_users
- **gmail:** _workspace_contract, gmail_attachments, gmail_label_user_counters, gmail_labels, gmail_messages, gmail_threads, gmail_users
- **gdrive:** _workspace_contract, drive_files, drive_sheets, drive_users
- **gdocs:** _workspace_contract, docs_documents
- **gsheets:** _workspace_contract, sheets_sheets, sheets_spreadsheets
- **gslides:** _workspace_contract, slides_page_elements, slides_pages, slides_presentations
- **gcal:** gcal_calendars, gcal_events
- **contacts:** _workspace_contract, contacts
- **linear:** linear_attachments, linear_comments, linear_issues, linear_projects, linear_team_memberships, linear_teams, linear_users, linear_workflow_states
- **trello:** trello_actions, trello_attachments, trello_boards, trello_cards, trello_check_items, trello_checklists, trello_labels, trello_lists, trello_members, trello_organizations
- **confluence:** confluence_attachments, confluence_comments, confluence_labels, confluence_page_versions, confluence_pages, confluence_spaces, confluence_users
- **github:** github_branches, github_commit_map, github_commits, github_issues, github_labels, github_pr_comments, github_pull_request_commits, github_pull_requests, github_releases, github_repositories, github_review_comments, github_reviews, github_tags, github_timeline_events, github_users
- **snowflake:** see P4
- **public:** _changelog

## ID and value formats (observed; sample ≥3 per table again before seeding)

**V2 status: Confirmed.** V2 requires seeded IDs to follow the existing format and bars
invented fields ("Structurally valid", V2-02 §6), and scores a break as an Identifier / Uniqueness /
Format Inconsistency Fail (V2-09 §6; QC V2 row 17). Where the live DB and the export differ, follow
the `/injection` section below.

| Where | Format seen | Source |
|---|---|---|
| Linear team id | `team_<KEY>` (team_ART, team_DES, team_ENG, team_EPI, team_ZOM) | C4b |
| Linear issue identifier | `<KEY>-<number>` (ENG-2436, ZOM-439, ART-790) | L5 |
| Linear `state_id` | Holds the state **name** (Canceled, Validation, PR, Done, Bugs, Backlog) | L5 |
| Linear `updated_at` | `2026-01-28T16:22:20Z` | L5 |
| Confluence space id | `space_<KEY>` (COMPANY, ENG, OPS, PROD) | C4c |
| Drive file / folder id | `f_` + 22 hex / `d_` + 22 hex | L2 |
| Sheets `spreadsheet_id` | Same `f_` + 22 hex as the Drive file | L6 |
| Trello board id | 24 hex | C4 |
| Trello card id | 24 hex. **The first 8 hex digits are the creation Unix time.** Checked by hand: `67cf1b50` = 1741626192 = 2025-03-10T17:03:12Z, the exact `createCard` action date for that card | round5 T3, T5 |
| Trello action id | 24 hex. The same time prefix as the card it creates (card `67cf1b506d78ad3c72e02a35` → action `67cf1b506d78ad3c72e02a51`) | round5 T5 |
| Trello `idShort` | Sequential per board. UA/BD max = 40 | round5 T3 |
| Trello `shortLink` / `url` / `shortUrl` | 8 alphanumeric characters. `url` = `https://PERSON_6092_TRELLO_USERNAME.com/c/<shortLink>/<idShort>-<slug>`; `shortUrl` = `https://trello.com/c/<shortLink>` | round5 T3, T4 |
| Trello `pos` | Powers-of-two spacing (16384, 32768, …) plus halves (7680, 9216) | round5 T2, T3 |
| Trello `badges_json` | A full JSON string with `comments`, `description`, `checkItems`, `votes` and similar | round5 T4 |
| Trello actions: `idMemberCreator` on UA/BD | Every sampled action is `66d8b5f2056097e16e2f5b26`. **That id is not in `trello_members`**, whose 6 rows are anonymised (`PERSON_609N_TRELLO_USER_ID`). Board `memberIds_json` = `[]` | round5 T1, T5, T6 |
| Slack message `id` | 32 hex, MD5-like (`8c8cfbce71a0ec55c7fcb5343f3c6913`) | round6 X1–X3 |
| Slack `ts` | String `<unix seconds>.<6 digits>`, equal to `created_at` (`1770741594.530789` = 2026-02-10T16:39:54Z). **UNIQUE (channel_id, ts)** | round6 X3, X6 |
| Slack thread parent | `thread_parent_id` NULL; `thread_ts_legacy` = its own `ts` **only when it has replies** (NULL otherwise); `reply_count`, `reply_users_count`; `latest_reply` = the latest reply's `ts` | round6 X1, X3 |
| Slack thread reply | `thread_parent_id` = the parent's **id** (32 hex, a FK to `slack_messages`); `thread_ts_legacy` = the parent's ts; `reply_count` 0; `reply_users_count` 0; `latest_reply` NULL | round6 X2 |
| Slack message constants | `type` "message"; `metadata_json` "{}"; `reactions_json`/`files_json`/`attachments_json` "[]"; `is_activity_message` false; `bot_id`, `subtype`, `edited_ts`, `edited_user`, `client_msg_id`, `permalink` NULL | round6 X1–X3 |
| Slack `text_fts` | tsvector, nullable, **not generated, no default, no fill trigger**. Base rows have it filled (the load backfill). **Seeded rows must set it themselves** (config: round7 F1). **Changed 2026-10-06 (review L1_003):** a seeded message whose INSERT omitted it had it filled, and it followed a later UPDATE; mechanism UNVERIFIED. Check `pg_attribute.attgenerated` before writing it, and read it back after seeding ("Other observations") | round6 X3, X4, X5; `review/queries/r17_1_clean_inject.result_run18.json` check 05 |
| Slack FKs | `channel_id` → channels, `user_id` → users, `thread_parent_id` → messages (insert the parent first) | round6 X6 |
| #executives `C07C2866011` | Private, 9 members incl. Robert (0016), Leonard (0038), Arthur (0025). Leonard's top-level messages have no thread fields | round6 X7, X3 |
| Triggers | Only `_changelog_trigger` (AFTER INSERT/UPDATE/DELETE) on every slack.* and trello.* table | round6 X5 |
| Trello keys | PK `id` only on cards, actions and boards. No unique key on `idShort`/`shortLink`, so check them yourself | round6 X6 |
| Sheets `sheets_spreadsheets` | `spreadsheet_id` = `drive_file_id` = `f_` + 22 hex. Columns: title, owner_email, shared_with_emails_json (JSON list), visibility ("private"/"domain"/"anyone"), created_time, modified_time | round9 H1, H4 |
| Sheets `sheets_sheets` (tabs) | `sheet_id` int (0 for the first tab), `title`, `"index"`, `row_count`, `column_count`, **`grid_json` = JSON array of row arrays** (header strings; numbers as JSON numbers; "" for blanks). Leonard's data tabs are Metabase downloads named like `query_result_2026-01-15T18_14_2` | round9 H3 |
| Drive `drive_files` for a sheet | Same id as the spreadsheet; name `<title>.xlsx`; mime `application/vnd.google-apps.spreadsheet`; `parents_json` = owner root folder (Leonard `d_63fffeb4fab5233ed5bb73`); `owners_json`; `content_path` `<owner email>/<name>`; `web_view_link` `https://drive.google.com/file/d/<44-char id>/view`; `shared_roles_json`/`visibility_role`/`shared_groups_json`/`icon_link`/`description` NULL; **`content_text` = the sheet as CSV (`\r\n` rows)**. The live row has no `drive_id` key | round9 H2, H5 |
| `gdrive.drive_sheets` | **Empty (0 rows)** even for existing spreadsheets, so Sheets seeds need only `gsheets.sheets_spreadsheets` + `gsheets.sheets_sheets` + `gdrive.drive_files` | round10 P1 |
| Trello `data_json` (actions) | JSON string: `board{id,name,shortLink}`, `card{id,idShort,name,shortLink[,pos,idLabels]}`, `list{id,name}` and `old{…}` on updates | round5 T5 |
| Contacts `contact_id` | 24 hex | B1 |
| Slack user id | Anonymised tokens: `EMPLOYEE_00NN_SLACK_ID`, `PERSON_NNNN_SLACK_ID` | B2, L3 |
| Slack channel id | `C` + 10 chars (C05KNDCHAAG), `D` + 10 for DMs; also 12-hex style (CAF6F2198BF6, C1C2137664A3) | R2 |
| Gmail mailbox | One row per `user_email`; placeholders include `EMPLOYEE_00NN_EMAIL`, `SVC_00NN_EMAIL` | R5 |
| Drive owner | Either an email or `Resource: <number>` | C5, L2 |

## Explorer chatbot (observed 2026-09-15, task 001)

**V2 status: Confirmed.** V2 bars any model from generating the prompt, the Oracle
Events or the rubric criteria (V2-04 §1; V2-00 "What changed"), so keep the chatbot to data
questions; anything it creates must still end up in the submitted SQL, the only record (V2-02 §7).

- **Input hint:** "Ask, create, edit, or delete — use /slack /email /calendar /fintrack /messaging for SQL generation." So the chatbot is an **SQL-generating assistant** with service-scoped slash modes, and it can create, edit or delete (seed) data, not just answer questions.
- **`/fintrack` and `/messaging` don't match any schema in S1.** The hint text is probably generic across universes. Don't assume those services exist here.
- **A broad cross-service summary prompt (C1) returned "Error: Failed to reach server".** Big multi-service questions look unreliable.
- **Working rule [CHOICE]:**
  - Exploration runs on our own read-only superqueries in the Query tab.
  - If the chatbot is used, give it one narrow, single-service question with a slash mode.
  - Anything it creates or edits must be recovered from `public._changelog` and written into the injection SQL (builder step "Injection SQL and changelog", V2-01 §5). By default we seed with hand-written SQL (DECISIONS B2.1).

## Agent runtime (observed in Haiku run 1 trajectory, task 001, 2026-09-15)

**V2 status: Changed.** Observed on `claude-haiku-4-5`; re-measure on the first Opus 5.5
trajectories (FE §4.1, §9.2). Confluence and Snowflake are task sources (V2-02 §2), so
`page_combo_gdd` is a possible source to count, not only a distractor.

- **Tools and model:** the init event lists **350 tools** with MCP prefix `mcp__mcp_<id>__`; model `claude-haiku-4-5`; `permissionMode: bypassPermissions`; cwd `/app`.
  - Counts: Trello 52, Confluence 29, GDrive 21, Sheets 12, **Snowflake 10**, Contacts 9.
  - **Opus 5.5 (review L1_003, 2026-10-06):** model `claude-opus-5-5`, Claude Code 2.1.177, **392 tools** with prefix `mcp__hg__`, plus `mcp__peeragentsmcp__*` and `Workflow` (P98).
- **Confluence and Snowflake are callable by the agent.** `confluence_search` and `confluence_get_page` returned base pages. They also act as live distractors the agent may read. Example: the base page `page_combo_gdd` "Combo Fighter — Game Design Document" (space_PROD) contains CF Meta test facts ("low four figures" spend, installs by build).
- **Large tool outputs are persisted.** A 52.2 KB `slack_read_channel` result came back as a `<persisted-output>` note with a **2 KB preview** plus a file path. Haiku never read the file. Records past the first ~2 KB of a big result are effectively invisible unless the agent reads the file or paginates. Busy channels (#executives, 200 messages) hit this.
  - **Corrected 2026-10-06 (review L1_003, Opus 5.5, Claude Code 2.1.177):** the cut is about **50,000 characters**, and the notice now carries **no preview**, only the file path. Opus 5.5 read 31 of 33 such files with Bash (P94).
- **Search tools miss multi-word queries.** Every multi-word `slack_search_public_and_private` query in the run returned 0 messages. Single-term "Combo Fighter" returned hits. Two multi-word `gdrive_search` queries returned 0. **Seeds must contain the plain words an agent will type** (the full game name, not only "CF").
  - **Qualified 2026-10-06 (review L1_003, Opus 5.5):** multi-word Slack searches are ANDed, not always empty; 4 of 11 returned hits (P93).
- **`linear_search_issues` does not exist** in this catalog; `linear_list_issues` with a query does.
- **`gdrive_share_file` accepted an unknown email** (`leonard@harmonygames.co`) and returned a permission object. Shares to wrong addresses succeed silently.
- **`gdocs_create_document`** returns documentId = driveFileId with the owner set to the persona.

### Added from Opus baseline 1 (6 runs, task 001, 2026-09-15; `tasks/001…/runs/opus_baseline1/analysis.md` §3c)

**V2 status: Changed.** Observed on `claude-opus-4-8`; re-measure on Opus 5.5 (FE §9.2). The run-5 Snowflake use below is a legitimate path (V2-02 §2).

- **`trello_search` returns the full card `desc` in the search result.** One search gives the agent the whole control text without opening the card.
- **`trello_search` "CF paid UA readout" returned only the open card #42.** The closed card #41 "CF paid UA readout - draft" was not returned, even though its name matches the query more closely. **0/6 runs ever received the closed card.** Treat closed Trello cards as invisible to search. A stale/retired record on a closed card will not anchor an agent.
- **`slack_search_public_and_private` returns thread replies as separate hits** (with `thread_ts`). Single-word "readout" returned Leonard's reply **first**, then its parent. A reply that shares the prompt's keyword is surfaced directly by search, so it isn't "buried".
- **Opus mostly doesn't hit the 2 KB persisted-output cut.** 5/6 runs found the pointer via search. The run that read #executives history paginated with small limits and still missed the pointer (run 5). It then used Snowflake.
  - **Corrected 2026-10-06 (review L1_003):** 2 KB was the preview size, not the cut; the cut is about 50,000 characters. On Opus 5.5, 33 results were persisted in 31 of 65 runs, mostly unfiltered Slack searches (P94).

## Other observations

**V2 status: Changed.** The step order below matches V2's stage table, with injection SQL at
builder step 5 before the prompt at step 6 (V2-01 "The four stages"); see P25. The other bullets
are Explorer observations that V2 does not touch.

- **The builder's criteria export does not escape double quotes inside a field** (review L1_003, 2026-10-05). An evidence field containing `"LLC engineering tooling budget - first 12 months (draft)"` came back with bare inner quotes, so the export is not valid JSON (`review/evidence/ours/fix/builder_export_run2.json`). Escaping only those quotes gives a copy that `rubric_lint.py --compare` reads as a MATCH (`builder_export_run2_parsed.json`), so the stored text is right. Keep `"` out of criterion fields to avoid it. Now P105, with two more export defects.
- **The injection declaration comes before the prompt step** (task 001, 2026-09-15). After the Step 3 pickers and 3a upload, the platform shows the **injection declaration form** ("Are you planning to inject?" plus a required "Injection SQL" textarea: "Paste the SQL injection query you used") **before the prompt step**. Consequence: seed SQL has to be final, run and verified before this form is submitted.
  - **P25 — is there a later injection form? V2 status: Changed; no.** V2 puts "injection SQL" at builder step 5, before "the prompt" at step 6 (V2-01 "The four stages"), which matches what task 001 saw; the other register's P44 records one injection declaration and no later form on task 002 (T716). Answer Yes with the final SQL at that step.
- **Changelog baseline: fixed by the redeploy.** The 2026-09-14 load logged ~787k backfill UPDATEs, a platform engineering issue per the user. After the 2026-09-15 redeploy the changelog is empty (P10). Still verify our seeds by **our literal `row_id`s** or by `timestamp` after our paste, never by "the changelog is non-empty" (DECISIONS B2.5). A backfill, a chatbot edit or a runner could add rows at any time.
- **The platform fills Slack and Gmail full-text columns.** It did so via logged UPDATEs, right after load. After seeding a Slack or Gmail row, read back its full-text column (`text_fts` for Slack, `body_text_fts` for Gmail) to confirm it's searchable.
  - **Corrected 2026-10-06 (review L1_003).** Gmail `body_text_fts` is a stored generated column, `to_tsvector('english', COALESCE(body_text, ''))`: it covers the body only, not the subject, and fills itself, so no backfill is needed and an INSERT must not name it (`review/queries/r4_3_fts_masking.result.json` sections `a_fts_col`, `b_fts_cfg`). Slack `text_fts` also filled itself on a seeded message whose INSERT did not set it (`review/queries/r17_1_clean_inject.result_run18.json` check 05; `review/evidence/ours/fix/injection.sql` names `text_fts` nowhere), and search found that message by a word a later UPDATE added; whether it is generated or filled by a trigger is UNVERIFIED (read `pg_attribute.attgenerated`). Whether `gmail_search_messages` also matches subject or sender text is UNVERIFIED. After seeding, read back `IS NOT NULL` and one `@@` match on a planted word.
- **The data is anonymised.** Placeholders appear: `[PERSON_NAME_8008]`, `[USERNAME_26907]`, `[EMAIL_147302]`, `[SOURCE_ORG_0001]`. Don't build ground truth on redacted tokens.
- **More people exist than the persona roster.** Seen: `felix.young@`, `lauren@`, `thomaslee@`, `oscar.bennett@`, `marcus@` (mailbox), `employee_0024@`.

## The `/injection` eval grades against the archive export, not the live database (observed 2026-09-16, task 002)

**V2 status: Confirmed.** No V2 `/injection` text has been captured yet
(`docs/evals/README.md`), so re-check this on the first V2 run. V2-04 §2 lists only the SQL as the
`/injection` paste, and V2-04 §5 says it "reads your SQL, not your description of it", which fits
the lesson below to keep convention claims out of the paste. **Re-checked on review L1_003
(2026-10-05/06):** V2's `injection-static-v2` still reads the SQL as a static overlay on the archive
export (`universe_manifest.json` over `hg4-2026-08-31.zip`) and never executes it (P13).

`/injection` run 1 raised finding #2: the injected card's `shortUrl` used
`https://trello.com/c/…`, and the eval reported that across the archive export
*"803/803 existing cards' `url` and 5/5 boards' `url`/`shortUrl` use
`PERSON_6092_TRELLO_USERNAME.com` exclusively; the literal string `https://trello.com`
occurs nowhere else in the 4.18 MB export."*

**But the live database disagrees.** `evidence/verify_3.sql`, run in the Explorer against
the live DB, returned three real `trello_cards` rows and every one of them has:

```
"url":      "https://PERSON_6092_TRELLO_USERNAME.com/c/XIcVS41B/447-playable-kickoff"
"shortUrl": "https://trello.com/c/XIcVS41B"
```

So in the live DB, `url` uses the placeholder domain and `shortUrl` uses the real
`trello.com` domain. The archive export apparently does not carry `shortUrl` for cards
at all, so the eval's scan found no `trello.com` and read our row as an anomaly.

Task 001's seed used the same `shortUrl = 'https://trello.com/c/…'` pattern and
`/injection` run 3 **passed**, so this is either a stricter review version
(`injection-static-v2`) or a deeper scan than before.

**Working rule:** where the live DB and the archive export disagree on a field's
convention, **write what the eval's export expects** — the gate is binding and the field
does not change what any agent can do. Record the divergence here rather than arguing it.
Check this specifically for any URL-shaped or derived column before seeding.

### 2026-09-21, task 003 — the same field bit us again, and now we know the exact values

**V2 status: Confirmed.** The seed values in the table stand until a V2 `/injection`
run says otherwise; a format break is a Fail under V2 (V2-09 §6).

Task 003 rev19 `/injection` **FAILED Check C** on this identical field, because we chose to
match the live DB and pre-declared it in the paste. Pre-declaring did not help; the eval
scanned and contradicted the claim. The report gives the numbers task 002 could only infer:

> `shortLink` and `shortUrl` are `null` on **100% of the 803 cards** in the entire export —
> including all 216 on DD Product Roadmap — with zero exceptions. Every card's `url` instead
> uses the anonymised domain, and even the 5 **boards**' own `shortUrl` fields use it. The
> literal string `trello.com` never appears as a live domain anywhere in the Trello export.

So it is not "the export omits `shortUrl`" (task 002's guess) — the column exists and is
**uniformly NULL**. Correct seed values for a Trello card:

| column | write | why |
|---|---|---|
| `shortLink` | **NULL** | 803/803 null in export |
| `shortUrl` | **NULL** | 803/803 null in export |
| `url` | `https://PERSON_6092_TRELLO_USERNAME.com/c/<code>/<idShort>-<slug>` | populated throughout base |
| `dateLastActivity` | `...Z` suffix | 803/803 use `Z`; live DB renders `+00:00` |

The "ID and value formats" table describes the **live DB**, which is accurate for reading base
data — just do not copy it into a seed.

**Wider lesson, worth more than the field itself:** do not put a confident claim about base
conventions into an eval paste unless it was derived from the *export*. Live-DB recon
(Query tab) is the right tool for finding values, and the wrong tool for asserting
conventions. Two of our three rev19 findings were self-inflicted this way — the `shortUrl`
claim, and "all 248 review-less PRs carry exactly merged+closed" (true for 54/248, 21.8%).
Understate, or say "checked against the live DB, not the export".

**Also confirmed by the same run:** `pos` is not free. Within one list the base uses a
clean 16384 ladder, and across all 803 cards there is **no** case of two simultaneously
open cards sharing a `pos` — duplicates only ever pair one closed card with one open
card. A new card must take the next rung, not reuse one.

## A record existing is not a record the persona can read (observed 2026-09-16, task 002)

**V2 status: Confirmed**, and strengthened: V2 fails a task that depends on a read the
persona cannot make (V2-03 §9) and requires every piece of evidence to be opened from the persona's
view (V2-03 §6, §10). The scoped list below matches V2-02 §4; add Confluence and Snowflake as
unclassified, verify before use (V2-03 §3).

`/prompt` run 1 scored Universe / Task-State Coherence **4** on one finding: a message the
design leaned on sat in private group-DM `D05HB64NMQU`, whose members are `EMPLOYEE_0005`,
Leonard and three external contacts — **not the persona**.

The cause was our own query. `evidence/verify_2.sql` built a `vis` CTE of the persona's
channels and then used it for `cohort_reach` but **not** for `roster_message`, so the
message was found without ever asking whether the persona could see it.

**Working rule:** every Slack, Gmail or Drive query written for design purposes must join
to the persona's visibility set, or carry an explicit `persona_can_see` column. A bare
`SELECT … FROM slack.slack_messages WHERE text ILIKE …` answers "does this exist", which
is not the question. The persona-scoped services are Gmail, Slack, GCal, GDrive, GDocs,
GSheets, GSlides; Trello, Linear, GitHub and Contacts are not.

Corollary for design: DMs look like ordinary channels in `slack_channels` and will match a
text search, but every 1:1 DM record lists 4 members and group DMs list their own set — a
persona is frequently absent from both.

## `/rubric` audit — what it actually enforces (observed 2026-09-16, task 002, runs 1–2)

**V2 status: Changed.** `/rubric` is audit-only and the builder opens empty (V2-04 §5;
V2-07 §1). The checks include weights by difficulty axes (V2-07 §5), the four don'ts (V2-07 §6),
spot checks of five or fewer per group for repetitive items (V2-07 §8) and at least one Outcome (QC
V2 row 23), and `/rubric` takes the verified Oracle Events as input (V2-04 §2), which are the
coverage reference (V2-06 §8); whether the five-key schema still applies to builder entry is
unobserved. QC V2 is softer on framing than the task-002 eval runs below: "The Agent's
status update covers X" is an off-pattern non-fail (QC V2 row 25; V2-09 §8.3), a negative
criterion that mirrors an explicit prohibition in the prompt is allowed (QC V2 row 26; V2-09 §8.3),
and a word like "no" inside the reported content is not negative framing (QC V2 row 26 note).

**Schema is exactly five keys, and it checks programmatically:** `title`, `category`,
`weight`, `justification`, `evidence`. `category` must be the bare string `Outcome` or
`Process` — the 1.1 / 1.2 / 2.1 split is a way of thinking, never a stored value. A
missing, blank, extra or renamed key fails the whole set. `criterion` is not accepted in
place of `title`. Run 1 scored 1 on this alone.

**Agent-centric means the Agent is the grammatical head.** "The Agent …" and the possessive
"The Agent's write-up …" both pass. "The write-up includes …" fails. "Every card the Agent
creates …" names the Agent but is off-pattern and scores NON-FAIL, not PASS. A single
violation fails the dimension.

**Negative criteria are binary.** "does not list X" and "No card is created for …" fail
even when they mirror an explicit prohibition. Rewrite as an affirmative classification:
"places X outside the cohort and states the reason". Status *values* such as "Never
opened" are not negations and are not flagged.

**Evidence may not add a condition the title does not carry.** Run 2 flagged an evidence
field that added "the four existing cards were left untouched": not in the title, didn't
name the cards, not required by the control. Its phrasing: *"a golden answer, rubric or
hint cannot create its own authority."*

**Coverage is checked against the reference answer's write actions, not just the prompt.** The
Oracle Events are that reference (V2-06 §8). If they say three cards, three card rubrics are needed. Grading one of three lets an agent
pass the set while skipping two-thirds of the instruction.

**Weights are validated one criterion at a time** against the 1/3/5 difficulty bands. No
portfolio ratio is enforced; forcing one is itself a defect (see PLAYBOOK 9.3).

**Grouping uniform facts is accepted.** A rubric naming nine companies that all receive the
same treatment is not an atomicity violation ("Split Completely" exception). Split only
when members are assigned independently decided values.

## `/rubric` in create mode rewrites before saving — sync back from its report (task 002, run 4)

**V2 status: Superseded in part.** The create-mode and prefill finding moved to
docs/history/PLATFORM_FACTS_superseded.md; generate mode and prefill are gone (V2-00 "What
changed", row "Rubric prefill"; V2-04 §5). The two findings below, from the same task-002 runs,
still hold; all-fail justifications cover the six baseline rollouts only (TQG §3; QC V2 row 22).

Run 4 was the first to score **All-Failing Rubrics**. It stays N/A until baseline
run evidence is supplied in the paste. Supply the rubric-by-run matrix and a structural
case for each all-fail rubric. The eval verifies that case against base data itself and
classifies under `Evals/references/rules/all_failing.md`: legitimate agent failure,
rubric invalid, or environment/tool-observability failure.

**A thread reply that its parent advertises counts as reachable.** A channel read returns
top-level messages with `reply_count` and `latest_reply_time`. If the reply is newer than
anything else in view and one declared thread-read call reaches it, a run that never opens
it has made a legitimate failure.

This was the eval's reading, not agent behaviour. On task 004's six v8 runs, `slack_read_thread` was called zero times, and `slack_read_channel`
returned replies only with subtype `thread_broadcast`; plain replies reached a run only through
search (`docs/DIFFICULTY_V2.md` §2.5; FE §6.3 item 2). A reply is reachable in practice when a
search a careful run makes returns it. Task 002's keyword-less reply, which no search returns, was
missed 7 of 7. Design to that, not to "advertised" (PLAYBOOK 4.2).

## `/rubric` PASS does not mean the golden is true (task 002, 2026-09-16)

**V2 status: Changed.** `/rubric` takes "verified Oracle Events" as input and runs paired with
`/oe` (V2-04 §2–§3). A `/rubric` PASS does not verify an Oracle Event's facts; the task-002
evidence below shows why.

On task 002, `/rubric` treated the supplied golden answer as verified ("treated as verified GTFA per stage
input contract, not re-audited as a `/golden` review"). A 5/5 meant the rubrics were well
built and consistent with that answer, nothing more. It did spot-check a few facts, but
not exhaustively.

Task 002 ran `/rubric` four times, all PASS 5, before running `/golden` once. `/golden`
then failed the golden on CrazyGames and UDO. `/rubric` run 1 had spot-checked the
CrazyGames claim and made the same miss ("no later confirmation of signing found"),
because the deciding message, "ok, contract signed", does not name the company. Three
rubrics then had to change, and the stale set was already saved as the prefill source.

**Rule:** run `/oe` paired with `/rubric` (V2-04 §2–§3). Never treat a `/rubric` PASS as
evidence that an Oracle Event fact is right.

**Also:** status-per-entity queries must read each source to its last message, not only
the latest messages that contain the entity's name. A closing message often does not
repeat the name ("ok, contract signed").

## What to paste with `/rubric` — per the manual, nothing

Moved to docs/history/PLATFORM_FACTS_superseded.md. V2-04 §2 lists the `/rubric` paste: rubric
criteria, exact prompt, verified Oracle Events, assignment and persona, injection SQL (P54).

## Step 10 builder and its AI linters (seen 2026-09-17, task 002)

**V2 status: Changed.** The builder opens empty (V2-07 §1); whether the AI linter panel persists
under V2 is unobserved. Keep "such as", "e.g.",
"like" and "for example" out of all fields as a house rule. **Observed 2026-10-06, review L1_003:**
it persists. Two linters ran on the saved criteria, "Rubrics Atomicity - IMPORTED" and "AI Linter -
Rubric Self-Containment - IMPORTED", and the second analysed another task's criteria (P106).

- The builder shows a weight summary: **Positive vs negative** points, and weight by
  category. So the builder supports negative-weight criteria, even though we use none.
- An AI linter panel sits under the criteria with four checks: *Rubric Tests Unrequested
  Scope*, *No Vague Example Phrases*, *Not More Specific Than Prompt*, *Prompt Requirement
  Coverage*. Each gives a verdict and can be marked invalid; the panel has **Re-check**.
  The panel warns that not all findings are valid and not all issues are found.
- "No Vague Example Phrases" applies to justifications too, so keep "such as", "e.g.",
  "like" and "for example" out of all three text fields.

## Anonymised tokens are not stable identities (golden run 3, task 002)

**V2 status: Confirmed.** The rule applies to Oracle Events and rubrics (V2-06 §1); the
other register's P39 adds that each masked copy renders the same way in every run. The
Confluence and Snowflake artifacts are being cleared of personal information (V2-00 "Universe work
in flight"), so re-check masking there after the refresh.

The export's `[PERSON_NAME_xxxx]` / `[ORG_NAME_xxxx]` / `[USERNAME_xxxx]` placeholders are
generated **per rendering**. In one email thread with three quoted copies, Voodoo appeared as
`Voodoo`, `[PERSON_NAME_1436]` and `Voodoo`. The same slot in the same sentence was
`[PERSON_NAME_0854]` in one mailbox and `[ORG_NAME_4453]` in another.

Rule: **never state that a token is a specific company or person** in an Oracle Event, rubric
or form, even when timing or a signature line looks conclusive. Treat a masked entry as "cannot
be tied to a company" and apply the card's "no record I can open" rule. A company's status
must rest on records that name it in plain text.

## From the exact eval prompts (docs/evals/, saved 2026-09-17)

**V2 status: Changed.** The lines below are from the earlier `/rubric` eval text
(`docs/evals/README.md`) and hold only until the V2 `/rubric` text is captured.

- `/rubric`: audit mode is documented to write only the report, not `5_Rubric.json` (task 002 run 8 re-saved it anyway when asked).
- `/rubric`: "one of" is allowed by the eval when the complete accepted set is written out; the rubric checklist bans the phrase outright, so avoid it.
- `/rubric`: justification should be 1-2 sentences; objectivity ban list adds appropriate, well, comprehensive, sufficient, reasonable, adequate, properly, correctly, accurately.
- `/rubric`: a list of names in one criterion is allowed only as membership alone; if each name also carries its own status or value, split per name.

## MCP tools read the live database, and Trello card listings omit `desc` (task 003, 2026-09-21)

**V2 status: Confirmed.** A tool-layer observation that V2 does not change. It is why P8
matters: the agent reads the live database, while the eval sandbox holds "universe files" (V2-04
§1).

Both established from task 003's `opus_hardness_run2` trajectory, not from a probe; the file is
at `Archive/task003_robert_liveops_buildrecord/evidence/runs/opus_hardness_run2/`.

**1. Seeded rows are visible to MCP tools.** The card we inserted, id `674f7ab05c6dddd2edb58ab8`
("... Tollgate (aka Win and Collect) reward track"), came back inside a Trello tool result in an
Opus run. So the MCP servers read the same live database we seed into; there is no separate index
or snapshot that seeded rows must propagate to. This is the general answer to "will the agent be
able to see what we seed", and it removes most of the risk behind the long-open item 32. The
`tollgate OR sluice` search returning zero is explained by the `OR` defect already recorded below,
not by seeded rows being invisible.

**2. A Trello card listing returns only `id`, `name`, `idList` and `closed`.** No `desc`. The
observed payload shape is exactly:

    {"id": "...", "name": "...", "idList": "...", "closed": false}

**Design consequence, and it is a useful one.** Anything in a card *name* is free to every run
that lists a board. Anything in a card *desc* costs a separate per-card fetch. So a name carries
zero difficulty and a description carries one necessary call — regardless of whether the search
tools index descriptions, which is still unmeasured. The right pattern for an alias is therefore:
put the **canonical** name in the card name, so the card is reachable by an obvious search, and
put the **codename** in the description, so reaching it requires opening the card. Putting both in
the name is what caused the task 003 v4 backfire (`0_STATUS.md` item 39).

**A plain Claude Code session has no MCP tools.** A probe run pasted into one returned
`tools_found=1` with every data-tool role `TOOL_NOT_FOUND`. Tool-behaviour questions can only be
answered inside an actual task run, or inferred from a stored trajectory as above.

## The MCP tool catalog is on disk: 322 tools, with parameter signatures (task 004, 2026-09-22)

**V2 status: Confirmed.** The catalog is still the source for what the persona can write
(V2-03 §5).

`tools.zip`, extracted to `reference/tool_catalog/` — fourteen JSON files, one per service, with
each tool's parameters and required/optional flags. Full analysis in
`task/findings/tool_catalog_analysis.md`. Counts: github 62, trello 51, linear 37, gmail 36,
slack 30, confluence 28, gdrive 21, gcal 16, gsheets 11, snowflake 9, contacts 7, gslides 7,
gdocs 6, gateway 1. Task 001's Haiku init event reported 350, so this is close to but maybe not
exactly what a run sees. Opus 5.5 init events on review L1_003 (2026-10-06) list 392 tools, the
peer-agents server and `Workflow` included (P98), so re-read the init event of a current run.

**It gives signatures, not return shapes.** A `fields` parameter existing does not prove a value
is honoured or returned. Return shapes still come only from a live run or a stored trajectory.

### Two entries in this file need qualifying as a result

**V2 status: Confirmed.** Both qualifications stand; V2's "Search is fuzzy; fetch is
exact" (V2-02 §8) agrees that one fetch reaches a body. The `fields` parameter is still untested.

**1. "A Trello card listing returns only `id`, `name`, `idList`, `closed` — no `desc`" is the
*default* shape, not the only one.** `trello_get_cards_on_board` and `trello_get_cards_in_list`
both take a **`fields`** parameter, and `trello_get_board` takes a **`cards`** parameter. So task
003's 6/6 miss rate may record that no rollout passed `fields`, rather than a property of the
tool. Whether `fields=desc` is honoured is unverified. **Do not reuse that mechanism at face
value without testing the parameter**, because a hurdle a single argument defeats is the same
fragile class as the `OR` defect below.

**2. Reaching a body is one call on every surface, so body-vs-title is knowledge-gated, not
cost-gated.** `gslides_get_presentation_text(presentationId)` returns a whole deck in one call
and `gdocs_get_document_text(documentId)` a whole document; `gdrive_read_file` takes
`exportMimeType`, `offset` and `length`. A 29-page deck is one read, not 29. The mechanism works
only because the Agent does not think to look — which is real, and measured, but it also means
**document breadth supplies entities, not call volume.**

### Where per-entity call volume actually is: GitHub

**V2 status: Changed.** The tool list stands. The graded number is the rollouts' actual count
(QC V2 row 14; FE §4.2), and padding with blocked or repeated calls is a failing error (V2-10 §2).

Each of these answers a distinct question about one repo: `list_pull_requests`, `list_commits` (with `path`,
`author`, `since`, `until`), `list_branches`, `list_releases`, `list_issues`,
`get_repository_tree` (recursive), `get_file_contents` (with `start_line`/`end_line`),
`get_file_history` (`follow_renames`), `get_blame`, `compare_commits`, and the four
`get_pull_request_*` readers. Ten to twelve necessary calls per repository with no re-reads.

Linear too, on review L1_003 (2026-10-06): one `linear_list_comments` call per issue, most of every
run's count (P97).

Also: **`github_search_pull_requests` takes `owner` and `repo` as real parameters**, so a run
need not embed `repo:` in the query string. The `OR` defect concerns the query string only.

### Every service has an async job pattern

**V2 status: Confirmed.** V2 now documents what the async setting does: search becomes
submit → check → get at 30–35 seconds per call and fetch is unaffected (V2-01 §3; V2-02 §8), and
agents have been seen bypassing the slow path (V2-01 §9). See P62.

`submit` → `get_job_status` → `get_job_result` on confluence, gdrive, github (code search),
gmail, linear, slack, snowflake and trello. We leave the Step 3 async picker empty, but a
trajectory may show job polling instead of a direct result.

### Confluence and Snowflake are fully stocked, and P23 still stands

**V2 status: Superseded in part.** The distractor-only reading moved to
docs/history/PLATFORM_FACTS_superseded.md; both services are task sources (V2-02 §2), with ACL
unclassified (V2-03 §3). The tool-layer fact stands: 28 Confluence tools including
`confluence_search` with CQL, and 9 Snowflake tools including `snowflake_execute_query`. They are
callable and return real data.

## Slide and PDF content is invisible at the Drive level (task 004, 2026-09-22)

**V2 status: Confirmed.** An Oracle Event must name the service where the data actually
lives (V2-06 §6), so deck content belongs to the Slides surface, not Drive.

Measured on the persona's own 687-file Drive view, `task/queries/round01/s2_surfaces.result.json`.

**`gdrive.drive_files.content_text` is empty for every presentation and every PDF.**

| Type | Files | With a body | Max chars |
|---|---:|---:|---:|
| Google Slides | 78 | **0** | **0** |
| PDF | 125 | **0** | **0** |
| Google Doc | 188 | 163 | 92,842 |
| Google Sheet | 99 | 91 | 1,000,000 (capped) |
| text/csv | 38 | 38 | 1,000,000 (capped) |

For slides this is not absence, it is *location*: the same decks carry up to 27,197 characters in
`gslides.slides_page_elements.text`. So deck content is reachable only through the slides surface,
never through the Drive surface.

**This is the body-vs-title mechanism occurring naturally in base data.** An agent that lists a
folder or reads Drive metadata gets a title and nothing else, with no signal that fourteen
thousand characters sit behind it. Task 003 had to seed an equivalent; here it is free, and
stronger, because Drive returns *nothing* rather than a truncated field.

For PDFs it really is absence. **125 files with zero extractable text: nothing graded may depend
on a PDF's contents.** They remain a distractor the agent can waste calls on.

**Corollary: check `elems` and `body_chars`, never `pages`, before designing around a deck.** The
deck named `Balancy` has 20 pages and **5 elements totalling 485 characters**. Task 002 dropped a
planned eleven-deck exercise after finding its two decisive decks were 10 pages with zero figure
elements; the same shell-deck shape exists in this universe.

## The schema cache goes stale, and the drift includes design-relevant columns

**V2 status: Confirmed**, and more pressing: "Invented columns fail" (V2-02 §7), and the
Confluence and Snowflake tables may change with the regeneration (V2-00 "Universe work in flight").

`knowledge/schema_cache.json` is dated 2026-09-14. Re-reading `information_schema.columns` on
2026-09-22 (task 004 `s0`) returned 71 tables and **17 differences**: six new tables and eleven
tables with added columns.

New: `github.github_reactions`, `linear.linear_issue_labels`, `linear.linear_issue_relations`,
`linear.linear_pending_uploads`, `linear.linear_project_statuses`, `slack.slack_meta`.

Two looked like they changed what is designable. **Both were then measured and are empty**
(task 004 `r2a`, all 78 decks):

- ~~`gslides.slides_pages.notes` — speaker notes, a second hidden layer beneath the slide body.~~
  **Measured: `pages_with_notes = 0` and `note_chars = 0` on every deck.** The column exists and
  carries no data. There is no speaker-notes layer in this universe.
- ~~`gslides.slides_page_elements.table_json` — tables on slides hold structured data separately
  from `text`.~~ **Measured: `table_chars = 0` on every deck.** No structured tables on slides.

So a deck's entire content is `slides_page_elements.text`, one layer deep, and the figures in the
section above are complete rather than an understatement.

**The lesson is about the sequence, not the columns.** A new column name was treated as a new
capability and written into this file as "design-relevant" before anything was measured. It cost
one query to disprove. Read the column, then claim the mechanism — never the reverse. This is the
same failure mode as task 002's five wrong mechanism predictions.

Also added: `linear.linear_attachments` gained `title`, `subtitle`, `asset_url` and `content_b64`;
`github.github_issues` gained `state_reason`, `milestone_number`, `parent_issue_number` and
`duplicate_of_number`; `gdocs.docs_documents` gained `text_style_runs_json`.

**Rule: re-read the live schema at the start of every task rather than trusting the cache.** It is
one small query and it caught two mechanisms that would otherwise have been invisible. Nothing was
removed in this drift, so cached column names stay valid — the risk is missing new columns, not
using dead ones.

## Gmail tool renderings come back base64, and full threads are written to files (task 002)

**V2 status: Confirmed** as a tool-layer fact; the other register's P34 counts 94 of 94
bodies as base64 across seven task-002 trajectories. Whether an agent decodes them is model
behaviour, so re-measure that on Opus 5.5 (FE §9.2).

Recorded 2026-09-22 from the task 002 retro, which found it only while reading baseline
trajectories. It was not in this file at design time, and it should have been.

**All 64 observed Gmail message renderings in the task 002 baseline returned the body as
base64.** Separately, a large `gmail_get_thread` with `full` format was persisted to a file
rather than returned inline, so reading it required a Bash call to decode and page through.

**Design consequence.** A Gmail body is not a free surface. Putting a graded value only in an
email body adds a decode step and, for long threads, a file read, on top of finding the thread.
That is real difficulty but it is *mechanical* difficulty, and it lands unevenly: a run that
never decodes fails the cell for a reason unrelated to the retrieval reasoning being graded.
Prefer a structured home (a ticket field, a sheet cell, a card body) for anything load-bearing,
and treat Gmail as corroboration. Where a graded value must live in email, check the run
actually decoded it before reading a miss as evidence the hurdle worked.

**Measured on Opus 5.5 (review L1_003, 2026-10-06; 65 trajectories): decoding is not a hurdle.**
123 Gmail body payloads carried base64 `data`, and 65 of 65 runs read bodies
(`gmail_get_messages_batch` with `format: full` 66 calls, `gmail_get_thread` 50, `gmail_get_message`
14). 18 runs decoded with Bash (29 `base64` commands); the other 47 used no decode tool and still
quoted body-only figures: `review/evidence/ours/runs/baseline_run19/run1.json` made 0 Bash calls and
cites Dana's "$3,400 flat with a 3-month minimum, billed by whole calendar month", which sits past the
100-character snippet. Once a thread is opened, its body is read; the cost is finding the thread
(P91). The design consequence above is an earlier-model result.

## A mechanism every run misses removes Golden before the baseline runs (task 002)

**V2 status: Superseded in part.** The label argument moved to
docs/history/PLATFORM_FACTS_superseded.md. The mechanism-tier table below stays as evidence from
earlier models; an always-miss mechanism is a concentration and invalid-all-fail risk (FE §4.1;
QC V2 rows 22, 29), and an always-fail is allowed if valid (PLAYBOOK 4.4).

Task 002 shipped two criteria that every run failed, #13 and #24 (6/6). The census splits those
two: #13 is the keyword-less reply (a wall), while #24 is a rubric defect, a criterion the prompt
did not ask for (`docs/DIFFICULTY_V2.md` §2.3, §3.1, §10.2 3a).

Task 002's measured mechanism tiers, pooled with task 001 over distinct records:

| Class | Example | k/n | Rate |
|---|---|---|---|
| ALWAYS (a) — **ban** | unanchored thread reply, no pointer | 7/7 | 1.0 |
| ALWAYS (b) — **ban** | keyword-less message in a high-traffic channel | 12/12 | 1.0 |
| OFTEN | same name masked differently per copy | 4/6 | .67 |
| MEDIUM | off-list entity, evidence on a second surface | 6/14 | .43 |
| MEDIUM (avoid) | two of the control's rules both plausibly apply | 5/14 | .36 |
| SOMETIMES | container-only reachability | 2/7 | .29 |
| RARELY | entity named outright in a plain summary | 1/7 | .14 |
| NEVER | roster lookup, easy name collisions | 0/57 | 0 |

**How to read the rates.** The band probability rises with the miss rate only while a unit's
misses are random within a run; with a first-page stop a shallow run misses every hard member and
concentration binds earlier (`docs/DIFFICULTY_V2.md` §12.5). Effort units are booked per member
against Opus 5.5, as min(0.8 × k/n, k/n) pooled over members that share a property written before
measurement; the published shapes need about 0.38–0.54 per member (PLAYBOOK 4.2–4.4;
`docs/DIFFICULTY_V2.md` §4.1, §12.1). The rates in this table are earlier-model rates, and the
MEDIUM row's pooled 6/14 would book 0.34, below that requirement.

Note the bottom row: a distractor nobody opens is not a hurdle. Its BoD deck was expected to carry
a boundary exclusion and measured **0/6 because no run ever opened it**, and `reply_count` on a
parent message was seen by 2 of 7 runs and ignored by both, so it does not function as an anchor.

## The Explorer Query tab mangles SQL comments and leading whitespace (task 003, 2026-09-19)

**V2 status: Confirmed.** An Explorer observation; V2 is silent, and the rules below
stand.

Two separate preprocessing bugs, both found the hard way. Neither is a Postgres behaviour —
the same SQL is valid against Postgres directly.

**1. `--` comments in a long query can break it. Root cause not established.** `check_6.sql`
(6,057 chars, 27 comment lines) failed twice with

    ERROR: pq: syntax error at or near "'E_cards'"

where `E_cards` was the eighth and last key of one `jsonb_build_object`, about 40 lines below
anything suspicious. The SQL was **not** at fault, and this was verified three ways: paren
depth is 0 at the end with every top-level key starting at depth 1, quote parity is clean, and
`sqlglot` parses it against the postgres dialect. A first guess that an apostrophe inside a
comment (`"that game's code"`) was being read as a string-literal opener turned out to be
**wrong** — removing all three changed nothing.

What actually fixed it: stripping every comment line and blank line, leaving the SQL tokens
byte-identical (verified by tokenising both versions and comparing). 6,057 chars to 4,083.

So the trigger is comment volume, total length, or some interaction of the two; the sibling
files do not separate these. `check_4.sql` ran first time at 5,998 chars with 22 comment
lines, and `check_6.sql` failed at 6,057 with 27, which puts any size threshold suspiciously
near 6,000 but does not prove one.

**Update (task 003, 2026-09-21): size is not the trigger.** `check_20.sql` failed with

    ERROR: pq: syntax error at or near "ORDER"

at **1,150 chars** with **five** comment lines — a seventh of `check_6.sql`'s length. The only
`ORDER` tokens are the trailing `ORDER BY 1, 2` of a `UNION ALL` and an `ORDER BY` inside a
`string_agg`, both valid Postgres. Stripping the five comment lines and the blank lines fixed
it, tokens unchanged, exactly as it did for `check_6.sql`. So the near-6,000 threshold above is
a coincidence and **any `--` comment can break any pasted query**. The rule below is not a
precaution for long queries; it is unconditional.

Rules until someone isolates it properly:
- **Keep comments out of anything pasted into the Query tab.** Keep the documentation in a
  sibling `.md` or in `4_check.md`, not in the SQL.
- Keep a pasted query **under ~4,000 chars**. Split into lettered parts (`check_6a`, `6b`, …)
  that each return plain rows rather than one giant `jsonb_build_object`; a small query that
  fails tells you where the problem is, a large one does not.
- **Do not trust the error position.** It pointed 40 lines away from anything real. Verify
  parens and quoting mechanically before believing the message, then suspect the tab.

**3. A long line can come back with a space inserted inside a keyword (task 003, 2026-09-21).**
`check_12.sql` failed with

    ERROR: pq: syntax error at or near "M"

The offending line was 129 characters and held nested `count(*) FILTER (WHERE EXISTS (SELECT 1
FROM …))`. The file on disk was verified byte-correct by grep: it reads `FROM`. What reached the
server read `FRO M`, so the tab broke the keyword while wrapping the long line. Nothing about the
SQL was wrong.

**Rule:** keep every pasted line short, roughly under 80 characters. Break nested aggregate
expressions into a CTE that computes plain counts, then aggregate those in the outer select,
rather than writing one long `FILTER (WHERE EXISTS (…))` line. This is separate from the ~4,000
character whole-query limit; a short query with one long line still fails.

**4. `errors in parsing json response` = the tab failed before SQL ever ran (task 003,
2026-09-21).** `seed_verify_3.sql` came back with that message rather than a `pq:` error. A
`pq:` prefix means the server parsed and rejected the SQL; this message has no prefix, so the
failure is on the tab's side of the wire and the SQL itself is not implicated.

**Oracle Events field accepts paste (task 007, 2026-10-09, the user).** V2-06 says the Oracle Events field blocks pasting; on this task the author reports both the Oracle Events field and the criteria builder accept a paste. Treat V2-06's warning as stale until it changes again.

**Also an expired Explorer session (task 007, 2026-10-08, confirmed by the user).** Every paste,
including a one-line `count(*)`, returned "ERROR: Failed to parse the JSON response." until the
session was renewed. When the message appears, first run a trivial known-good query; if that fails
too, renew the session (or redeploy) before changing any SQL.

Two rule violations were present at once and **the cause was not isolated** — both were fixed in
the same edit, so treat each as suspected, not proven:
- two `★` characters in `--` comment lines. This was the only SQL file in the task carrying any
  non-ASCII; the thirteen `check_*.sql` files and `5_seed.sql` are all clean and all ran.
- 4,588 chars total, 3,934 with comments stripped — over/at the ~4,000 ceiling in rule 1. The
  earlier 11-check version of this same file ran fine; two added checks pushed it over.

**Rule:** before pasting, mechanically check all three properties at once —

    wc -c file.sql                  # under ~4,000, comments stripped
    rg -c '[^\x00-\x7F]' file.sql   # expect 0
    awk '{print length($0)}' file.sql | sort -rn | head -1   # under ~80

Non-ASCII is easy to reintroduce because `★`, `⚠`, `→` and `—` are natural in the markdown notes
these files are written alongside. It stays fine in `.md`; the ban is on pasted query text.

**Corollary on splitting:** when a verify query outgrows the budget, split it into lettered parts
(`seed_verify_3a`, `3b`) that are **comment-free on disk**, rather than keeping one commented
file and trusting yourself to strip it at paste time. The documentation lives in `4_check.md`.

**2. Leading whitespace is stripped from every line on paste.** Harmless for SQL, but it
silently rewrites string literal *content*. The `5_seed.sql` description for ENG-2438 was
inserted with the four sub-lines under rule 2 indented three spaces; the stored value has no
indent, 1222 chars instead of 1234. Anything that depends on a seeded value being
byte-identical has to account for this, so verify a seed with an md5 taken from the
whitespace-normalised text, not from the file as written.

## `github_search_pull_requests` does not support `OR` (task 003, Opus pre-check run 2, 2026-09-21)

**V2 status: Confirmed.** A tool defect, seen in a run labelled `claude-opus-5`; recheck
on Opus 5.5. An Oracle Event's parameters must produce a working path when followed (V2-06 §6), so
never write one around an `OR` query.

The agent-facing GitHub search MCP tool silently returns `total_count: 0` for any query using
the `OR` operator. It appears to treat the whole query as one literal/AND string rather than a
boolean expression. The defect is this tool's, not the gateway's: Gmail `OR` works on Opus 5.5
runs (P90). Three confirmations inside a single trajectory:

| Query | Returned | Truth |
|---|---|---|
| `repo:…/match3d leaderboard OR ranking OR arena OR treasure in:title is:merged` | 0 | that repo is full of leaderboard PRs |
| `repo:…/match3d "season pass" OR seasonpass in:title is:merged` | 0 | match3d #438 is "Feature/season pass" |
| `org:… plague in:title is:merged` (single term) | 6 | single terms work |

**Why this matters for task design, not just for agents.** A hurdle that depends on the agent
searching for a term can be cleared or failed purely on query syntax. In that run the agent
found the alias bridge, correctly hypothesised the codenames, searched
`tollgate OR sluice in:title is:merged`, got a false zero, and concluded the PRs did not
exist — so a weight-5 cell turned on an operator rather than on reasoning. When a design's
discriminator is "will the run find this string", expect the observed pass rate to carry this
noise and do not read a miss as evidence the hurdle is sound.

**Corollary for verifying a seeded decoy.** A zero result from this tool is not evidence the
seeded rows are missing. Confirm reachability with a **single-term** query before concluding
anything about the seed.

## The Deterministic Golden Answer field truncates at 5,000 chars, silently

Moved to docs/history/PLATFORM_FACTS_superseded.md. The V2 Oracle Events and human time estimate
fields block pasting and their character caps are unobserved (P56).

## The hinted reference run is on Opus, not Kimi K3, and the eval text disagrees

Moved to docs/history/PLATFORM_FACTS_superseded.md. The pre-check and the baseline run on Opus 5.5
(P59).

## Stripping comments from seed SQL must respect string literals

**V2 status: Confirmed**, and strengthened: the submitted SQL must reproduce the
universe exactly in a fresh environment (V2-02 §7).

Task 003, 2026-09-22. The comment-free copy of the seed is generated by dropping `--` lines and
blank lines. A naive version also drops blank lines **inside a multi-line string literal**, and
the ENG-2438 ticket body is exactly that: a long quoted description with paragraph breaks in it.
Collapsing `\n\n` to `\n` changes the ticket's length and md5, so the seed still applies cleanly
and the verification query then fails on a value nobody edited.

**Generate it with a stripper that tracks quote state,** and prove the result with a token-level
comparison against the source (`1710 == 1710` on this task) rather than by eye. The two files must
differ only in comments and outside-string whitespace.

## Verification queries go stale with the seed

**V2 status: Confirmed.** V2 is silent.

Same task. `seed_verify_v7.sql` asserted that one card's description did **not** contain a
codename. That was true when ITERATION 4 landed and false after ITERATION 4b put the codename
back. Running the old file against a correctly seeded database reports a failure that is not
there.

**Re-read every verification query after each seed iteration, do not just re-run it.** Cheaper
still: keep one consolidated query and edit it in place, so there is only ever one file to keep
true. One query covering fifteen checks fits in 3,935 characters using CTEs to avoid repeating
subqueries, which is inside the Query tab's roughly 4,000-character ceiling.

## The platform's prefilled rubric can be scrambled

**V2 status: Changed.** Prefill is off (V2-04 §5; V2-07 §1), but the rule to diff the
platform's saved copy against the local file before believing any linter still stands.

Same task. The rubric stored on the platform held the correct 52 titles in the correct order with
**justification and evidence from a different array underneath them**, and a total of 142 points
against a local 96. Criterion 1 read "creates a Google Sheet" with a justification about a
completed ticket on an unrelated row.

This matters beyond the paste itself: **the AI linters read the platform's saved copy, not your
local file.** An "overlapping items" linter quoting evidence strings that exist nowhere locally is
not necessarily hallucinating. Export the platform's copy and diff it against the local JSON
before writing any dismissal, and re-diff after every correction, because a paste can land
partially.

**V2 status, loose bullets below: Confirmed, except the last (Changed).** "Authored
narrative files…" Confirmed, though its "quote only" list omits Confluence and Snowflake, which are
sources (V2-02 §2). "Reachability is judged against the ACL matrix…" Confirmed and strengthened by
V2-03 §9 and V2-04 §5. "Never submit the comment-free paste copy…" Confirmed and strengthened by
V2-02 §7. "When a verification check and a written claim disagree…" and "A repository with zero
rows in the commit table…" Confirmed; V2 is silent. "`confluence_search` and `confluence_get_page`
return real content…" Changed: Confluence is a valid source, so the fact that agents reach for it
unprompted means it goes into the cross-surface uniqueness count and, if it carries a graded fact,
into the Oracle Events (FE §4.11, §9.5).

- **Authored narrative files exist alongside the primary export and must not be treated as ground truth.** `HarmonyGames_Other_Services/metadata/*.resolved.yaml` are episode-summary files that read as pre-authored scaffolding for this evaluation pipeline rather than as primary export data. A sandbox pass refused them on inspection and found that **one asserts something the primary email record does not support** — that the Telegram initiative was explicitly excluded or traded away, for which no ticket, email or document exists anywhere in the export (`task/evidence/sandbox/v7_dispositions_report.md` L1, L653). Quote only Slack, Linear, Trello, Gmail, GitHub, Slides, Sheets and Docs. Anything derived from a `.resolved.yaml` is suspect and should be re-derived from primary data. Task 004's findings are unaffected: they come from the Explorer Query tab against the live database and from recorded trajectories, and the metadata directory is not present in this workspace at all.

- **Reachability is judged against the ACL matrix, not against observed tool behaviour. These two facts look contradictory and both are true.** The tool layer demonstrably does *not* enforce Slack channel membership: 4,271 recorded calls contain zero access denials of any kind, and `slack_read_channel` returned full message bodies for a channel the acting persona was not a member of (`Archive/task002_.../opus_baseline/run1.json` record 312). **But the `/prompt` evaluator derives the persona-scoped set from `Evals/references/persona/acl.md`, the access matrix**, and raises the STRONG HARD GATE on Persona-Scoped Read Feasibility for any required source outside it, regardless of whether a tool would actually refuse. This cost task 004 a cohort member at run 4. Use the unscoped-reads finding to predict agent *behaviour*; never use it to justify putting an out-of-ACL source on the graded path. Affirmative-denial reporting is not an escape either, because no denial shape exists in this environment to report.
- **Never submit the comment-free paste copy of a seed to `/injection`.** It is iteration-2-only and cannot create the row it updates. On task 004's run 4 the 2,096-byte UPDATE-only copy went to both `/injection` and `/prompt` as the injection SQL: `/injection` confirmed receiving the 2,096 bytes, the evals found `ENG-2438` absent from the base archive (3,852 of 3,852 rows scanned) and read the control record as phantom, and `/prompt` scored Truthfulness 1 and Task-State Coherence 1, score 1 under grade-to-the-lowest (`task/evidence/evals/notes/run4_diagnosis.md` L3, L7, L19). The canonical artifact is the append-only master carrying every iteration in order, replayable against a fresh universe. Never paste the comment-free copy as the injection SQL to any eval or form (`docs/PLAYBOOK.md` 8.5).
- **When a verification check and a written claim disagree, fix whichever one is lying — never relax the check and leave the claim standing.** At run 4 the description contained `Archiving` but not `archived`; the checker was relaxed to the stem while the eval input kept asserting all six words survived intact. The evaluator did not object to the wording, it caught a statement that was objectively false about our own submission.

- **A repository with zero rows in the commit table can still hold a full source tree. Never use commit count as a proxy for repository content.** `rpg-prototype` is one of the eight repositories recorded as having branches and zero commits, and task 004 concluded from that that nothing survived for the concept behind it. A baseline run called `github_get_repository_tree(owner, repo)` and got back a populated Unity project — `Assets/`, `BuildData/`, `CHANGELOG.html`, `.gitattributes`, `.gitignore` — so the repository plainly contains code. The commit table's coverage is incomplete for these repositories; the tree is authoritative for content. This is the **third** failure of the same family in this task: matching concept terms against repository *names*, then searching only literal channel names without spaced or de-underscored forms, and now treating commit count as content. The general lesson is that each of these used an easily-queried proxy in place of the thing actually being claimed. Check content with `github_get_repository_tree`, not with counts.
- **`confluence_search` and `confluence_get_page` return real content and agents will reach for them unprompted.** In the task 004 baseline the agent called `confluence_search(text="prototype")`, got 4 results including `page_combo_gdd`, fetched it, and used the Combo Fighter Game Design Document as the sole cited exception to a graded aggregate. The prompt does not have to mention it for an agent to use it, so count Confluence in the uniqueness check and, where it carries a graded fact, in the Oracle Events. Whether the V2 `/prompt` still carries the earlier retired-server gate is unobserved; ask the sandbox to quote its current reference file (`docs/V2_MIGRATION.md`, Open conflicts).

## New under V2

Facts about the platform stated in the V2 set, the TQG or QC V2. Each is documented, not yet
observed, unless the Status column says what our records already show. Rules about how to write a
prompt, an Oracle Event or a rubric are not platform facts and are not listed here.

| # | Fact | Source | Status |
|---|---|---|---|
| P50 | One eval sandbox, provisioned once and open for the whole task; there is no `/setup`, and no deliverables are captured from it. Five commands: `/injection`, `/prompt`, `/hardness`, `/rubric`, `/oe`; `/golden` is retired. If it takes more than ten minutes to load, refresh the browser; a refresh re-attaches and does not reset the sandbox. | V2-04 §1–§2; V2-01 §7; V2-00 "What changed", row "Eval sandbox" | Documented, not yet observed. |
| P51 | Four verdicts: PASS; NON-FAIL, which is a pass; FAIL, which blocks with no override; NOT EVALUATED. NON-FAIL appears only on `/prompt`, `/hardness` and `/rubric`; `/oe` is PASS or FAIL only. NEEDS-REVISION is retired. The evals are deterministic: an unchanged input returns the same verdict. | V2-04 §3–§4; V2-06 §9; V2-00 "What was removed outright" **Corrected 2026-10-09:** `/rubric` has no NON-FAIL band since 2026-10-05 (Eval 3 local overrides); and fresh chats on unchanged input differ (24% of 172 rubric findings appeared or vanished; retro 2026-10-09 L1), hence the same-chat follow-up (RUNBOOK rule 1). | Documented, not yet observed. Consistent with the earlier capture, where the `/injection` radio listed PASS / FAIL / NOT EVALUATED and `/hardness` also listed NON-FAIL (other register P48). |
| P52 | Paired runs: `/injection` with `/prompt` after the prompt, and `/rubric` with `/oe` after the Oracle Events, each as two chat sessions at once, then Capture Files once. The loop is Run → Capture Files → Save → verdict. Save takes a few seconds; a second Save click or an early exit (refreshing or navigating away while Save runs) gives a missing report and NOT EVALUATED. With nothing seeded, the first pair collapses to `/prompt` alone. | V2-04 §2 "When a command does not apply", §3, §6 | Documented, not yet observed. |
| P53 | `/hardness` needs the Opus 5.5 pre-check trajectory JSON uploaded into the sandbox as a file; the prompt and SQL alone give NOT EVALUATED. | V2-04 §2, §5, §6; V2-01 §8 | Documented, not yet observed. |
| P54 | The paste lists, quoted. `/injection`: "Your injection SQL". `/prompt`: "Exact prompt · assignment and persona · injection SQL · error and async configuration · optionally any files the prompt references". `/hardness`: "Exact prompt · injection SQL · one Opus trajectory run JSON, uploaded into the sandbox as a file". `/rubric`: "Your rubric criteria · exact prompt · verified Oracle Events · assignment and persona · injection SQL". `/oe`: "Oracle Events · exact prompt · assignment and persona · injection SQL · optionally any files the prompt references". The live screens still title both Run Evals steps "in Sandbox 1", the `/prompt` list still mentions dynamic context, and the `/rubric` chat lists no paste items; the guideline list governs. | V2-04 §2, §7 | Documented, not yet observed. |
| P55 | Rubric prefill is disabled; the Criteria Builder opens empty, and `/rubric` only audits what was written. | V2-04 §5; V2-07 §1; TQG §3 | Documented, not yet observed. |
| P56 | The Oracle Events field (free-form text, not JSON) and the human time estimate field block pasting. Their character caps are unknown; on the earlier builder page the time-reasoning box had `maxlength` 2000 and the answer box 5000 (other register P45). | V2-06 §3; V2-01 §10, §12; V2-10 §5; TQG §2 | Documented, not yet observed. Measure the caps on the first V2 task. **Measured since:** the time estimate reasoning box cuts at 2,000 characters (P85); the Oracle Events field cuts at 50,000 characters (P111, review L1_005, 2026-10-20). |
| P57 | An AI-text detector screens the prompt "before anything else in the pipeline". No detector is documented for rubric criteria: the TQG names the prompt only, although criteria must also be written by hand. | V2-05 §4.1; V2-01 §6; V2-00 "What changed"; TQG §1, §3 | Documented, not yet observed. |
| P58 | Stale builder screens, which the guidelines override: Verifier Instructions (two verifiers, a hint step); Error Injection & Async Wait ("all four runs… the reference-trajectory (hinted) agent run"); Reference File Uploads ("both the baseline and hinted runs"); Task Type & Horizon still shows Super-Long-Horizon, which is paused; Difficulty & Failure-Pattern Check (pass@1 under 40%, three signatures); both Run Evals steps titled "in Sandbox 1". | V2-00 "Known inconsistencies in the live taxonomy"; V2-01 §14; V2-04 §7; V2-10 §1, §6 | Documented, not yet observed. |
| P59 | Model: Opus 5.5 for the pre-check and all six rollouts; any other model is a failing error. No QC V2 row scores the model. Our saved trajectories' `model` field never reads 5.5: task 004's all read `claude-opus-5`, including the file filed as the Haiku pre-check (`task/evidence/runs/haiku_v3/`); task 003's first pre-check (`opus_hardness_run1`) reads `claude-opus-4-8` and its later runs `claude-opus-5`, with 7 `claude-haiku-4-5-20251001` lines in `v7_precheck`; tasks 001–002 read `claude-opus-4-8` with `claude-haiku-4-5-20251001` lines, and task 001's two Haiku runs `claude-haiku-4-5`. Check the field on the first V2 pre-check before trusting the label. | V2-00 "What changed"; V2-09 §2, §9; `docs/qc/DELTAS.md` §1.8; `"model":` counted 2026-09-28 in `task/v8/runs`, `task/evidence/runs/*`, `Archive/*/evidence/runs/*`, `Archive/task001*/runs/*` | Documented. The field values are observed. **Observed as 5.5 on review L1_003 (2026-10-06):** `claude-opus-5-5` in the init of 65 of 65 files (P98). |
| P60 | Tool-call count: the 100% ("golden") run's count if one exists, else the six-run average. A golden run is a rollout that scored 100% on the rubric, not the Oracle Events. QC V2 row 14 says blocked and repeated calls "don't count", V2-02 §8 says they "still count"; read together, exclude them before comparing. V2 is silent on sub-agent calls. The page leaves open which run counts if several scored 100%, and what "the 6 baseline rollouts" means when some errored. | QC V2 row 14; V2-10 §2; TQG §1; V2-06 §2.3; `docs/qc/DELTAS.md` §1.6, §5; FE §4.2 | Documented, not yet observed on a V2 task. Task 002's baseline recorded main and sub-agent calls separately, run 1 being 171 = 39 main + 132 sub-agent (`docs/retro/2026-09-18_task002_retro.md` §1.4). |
| P61 | Confluence and Snowflake are being regenerated to match the real Drive and Excel data and cleared of personal information. Re-verify any figure recorded before the refresh, this file's P4 counts included, because "a rubric asserting a stale figure becomes an incorrect criterion". | V2-00 "Universe work in flight"; V2-02 §2; V2-01 §2 V2: confirmed live (OC-29), synthetic per QC row 17; no graded fact rests on them alone (OC-39). | Documented, not yet observed. |
| P62 | Friction settings: error rate 1.0 fails every call and no retry clears it; below 1.0 fails that proportion of calls, marked transient; async wait turns search into submit → check → get at 30–35 seconds per call and never affects fetch; a forced error on a scoped tool is indistinguishable from an ACL denial. Agents have been observed bypassing the slow path. | V2-01 §3, §9; V2-02 §8; V2-03 §8; V2-05 §05, §06 | Documented, not yet observed; we have never set friction ("Every service has an async job pattern"). On task 001 the Step 3 error picker offered neither Confluence nor Snowflake; the V2 picker is unobserved. |
| P63 | Uploaded reference files are available to the agent during the baseline run; if the prompt references a file, paste it with `/prompt` and `/oe` as well. | V2-01 §4; V2-04 §2 | Documented, not yet observed. |
| P64 | Scoped reads: on Gmail, Slack, Calendar and the Drive family, list, search and read-by-ID all filter, and a denied read returns "not found". GitHub, Trello, Linear and Contacts are unscoped; Confluence and Snowflake are unclassified. | V2-03 §1, §3–§4; V2-02 §4 | Documented. Contradicted by our measurements on tasks 001–004: zero denials in 4,271 calls and a full read of a non-member channel ("Slack reads are NOT access-controlled"; FE §4.4). |
| P65 | Contributor scoring: tasks are scored 1–5 at the attempt and reviewer layers; two consecutive tasks scoring 4 or above that reach the delivery layer promote; a 2 is fixable, a 1 is spam or unrecoverable; two consecutive scores of 2 or below disable the account. The first task is live-reviewed by a QM, and the War Room has three breakout rooms: attempters, reviewers and blockers. | V2-01 §16; V2-09 §1; V2-11 "How scoring works" (scoring only); V2-00 "What changed", row "Support" | Documented, not yet observed. |
| P66 | The QC V2 page has 30 rows; its legend is Fail · 2, Non-Fail · 3, Pass · 4–5; no option awards 1; row 21's minor weight option awards 4; the page states no rule for combining rows. "Capped at the lowest dimension" is our house rule, not on the page. | `docs/qc/QC_SPEC.md` "How it scores"; `docs/qc/V1_TO_V2.md`; `docs/qc/DELTAS.md` §1.14 | Read from the archived page (`docs/qc/QC_Spec_Doc.html`, Sep 28). |
| P67 | "Don't sit and watch": trigger the six baseline rollouts and click Next immediately, then write the Oracle Events and rubrics while they run; watching costs about an hour per task. | V2-01 "The four stages" callout; V2-10 §8 | Documented, not yet observed. |
| P68 | The verifier and the agent both read through the persona's scoped view; Universe Explorer is author god-mode and shows everything. | V2-02 §4 callout; V2-03 §1, §6 | Documented, not yet observed for the verifier. |
| P69 | Writes are never governed by the ACL; what the persona can write comes from the tool catalog. | V2-03 §5; V2-02 §4 callout; V2-01 §1 | Documented, not yet observed. |
| P70 | One verifier, run against the six baseline rollouts; the all-fail rating covers rubrics that failed every completed run, where "all runs" means runs that finished without an error. | V2-01 §13; V2-09 §8.5; QC V2 row 22; TQG §3 | Documented, not yet observed. **Observed in part on review L1_003 (2026-10-05/06):** one page per six-run batch, matching our hand grade on 102 of 102 and 120 of 120 cells; its justifications cite the agent's tool calls ("called gdrive_share_file with emailAddress='arthur.blake@harmonygames.co' and role='reader'", `review/evidence/ours/verifier/verifier_run18_raw.txt`; `review/0_STATUS.md` L145, L234). |
| P71 | The band statistics are computed for you from the six baseline rollouts. | V2-10 §6 | Documented, not yet observed. On earlier tasks the panel printed its own pass line, "All checks pass." (other register P47), and its band label was not evidence (other register P33). |
| P72 | The pre-check step blocks: answering "No — Opus passed too easily" blocks the rest of the task until it is made harder. | V2-01 §8; V2-10 §7 | Documented, not yet observed. The earlier option text already named Opus: "Yes — Opus failed on substantive parts, task is hard enough" (other register P27, T1199). |

## Observed under V2 (P73 onward)

Session-0 answers from task 005 (PLAYBOOK §12). Each cites the saved result under `task/queries/round01/`.

| # | Fact | Source | Status |
|---|---|---|---|
| P73 | Probe 1 (re-confirms P1). A single `SELECT … UNION ALL …` of eleven sections returned 110 `sec, k, v` rows in full as a JSON array, including a scalar-subquery control (`one=1`) and a `row_to_json` branch. The widest paste this session was 3,092 bytes, and none errored. | `q01_platform_persona.result.json`; `q04_explore_portfolio_gtm.result.json` (932 lines) | Observed 2026-09-30, task 005 |
| P74 | Probe 2. `public._changelog` holds **0 rows** at the start of task 005, before any seed; its columns are unchanged: `id, timestamp, schema_name, table_name, operation, row_id, summary, changed_fields`. This is the baseline for probe 13 (reset timing). | `q01` `a_changelog` (`n=0 latest=-`, no `a_changelog_row`); `q02` `c_table` `public._changelog` | Observed 2026-09-30, task 005 |
| P75 | Probe 3. The live Explorer has **138 tables in 14 schemas** (`_workspace_contract` excluded). Snowflake: 54 tables, 607 columns, 565 of them upper case; I1b's `GAME_ID` control is found (n=1). Trello has 37 camelCase columns, which need double quotes. Against `knowledge/schema_cache.json` (2026-09-14) the drift is **additive only**: 18 new non-Snowflake tables (e.g. `slack.slack_meta`, `github.github_reactions`, `linear.linear_project_members`, `contacts.contact_groups`), the 46 Snowflake tables whose columns the cache lacked, and new columns on 15 tables (e.g. `linear_projects` +9, `github_review_comments` +6, `contacts.source`, `slides_pages.notes`). Nothing renamed or dropped. | `q02_schema_all.result.json` | Observed 2026-09-30, task 005 |
| P76 | `pg_class.reltuples` is **-1** (never analysed) for all 54 Snowflake tables and 43 others (including `github_repositories`, `linear_projects`, `trello_boards`, `confluence_spaces`), so catalog row estimates cannot size those tables; count them exactly. | `q04` `a_rows` | Observed 2026-09-30, task 005 |
| P77 | Probe 16 (sub-agent calls) is not asked. The user kept ND-01's standing rule on 2026-09-30: report every rollout both ways and design so both clear the tier. | `docs/V2_MIGRATION.md` ND-01 | Decision, 2026-09-30 |
| P78 | Exact row counts (task 005, 2026-09-30): 26 of 138 tables are empty, among them `linear.linear_comments`, `github.github_issues`, `github.github_releases`, `github.github_tags`, `slack.slack_meta`, `slack.slack_drafts`. `gdrive.drive_files` holds 53,866 rows against a `reltuples` estimate of 34,769, so estimates are stale even where they are set (P76). Snowflake's `snowflake_tables.row_count` equals the exact count for all 40 non-empty warehouse tables. | `task/queries/round02/r02_1_persona_active_counts.result.json` `g_count`; `r02_3_snowflake_marketing.result.json` `z_meta_tables` | Observed 2026-09-30, task 005 |
| P79 | A Slack "has left the channel" message does not remove the user from `slack_channels.members_json`: Martin Walsh's leave messages of 2026-02-11 20:41 in four channels sit beside `members_json` values that still list him. Which one the runtime ACL reads is unobserved. | `task/queries/round01/q01` `f_member_channel`; `task/queries/round02/r02_1` `b_last_slack`; `task/queries/round03/r03_1` `c_leave_join` (all four `channel_leave` rows show `still_in_members=true`) | Confirmed in data 2026-09-30, task 005; which one the runtime ACL reads is unobserved. Until a trajectory shows it, grade no evidence that sits only in a channel the persona left |
| P80 | The eval sandbox's first provisioning for task 005 held only `HarmonyGames_Gmail` and `HarmonyGames_GitHub`; `HarmonyGames_Other_Services` (Slack, Calendar, Drive family, Linear, Trello, Contacts, Confluence, Snowflake) was missing, and Pass 1 stopped to ask. A rebuild by the user brought the missing services in. Check 0A's PRESENT/ABSENT list before reading any Pass 1 result. | `task/sandbox/2026-09-30/interceptions/`; user report 2026-09-30 | Observed 2026-09-30, task 005 |
| P82 | The live task's baseline confirmation step reads "pass@1 ≤ 50%, average weighted pass rate < 90%, ≥ 2 distinct failure patterns (≥ 2 rubric differences), largest ≤ 50%", stricter than QC V2 row 27 on pass@1 (≤ 67%) and looser than row 28 on the mean (< 75%). **Resolved 2026-10-02:** QC V2 rows 27–28 updated the same day to pass@1 ≤ 50% and mean < 90%, matching this screen (OC-35); design still aims at 60–65%. | `task/evidence/linters/2026-10-01_baseline_difficulty_confirm.png` | Observed 2026-10-01, task 005. **Seen again 2026-10-02, task 006**: "Avg weighted rubric pass rate 75.1% · below 90% · PASS … All checks pass" while QC V2 row 28 fails it (`task/evidence/verifier/platform_difficulty_table_2026-10-02.txt`). The screen is a gate, not the QC score |
| P81 | `/hardness` keeps the Opus trajectory from an earlier run in its saved inputs and can assess that one instead of the file uploaded with a new command: run 2 reported "all previously saved and reused unchanged this turn" and scored the run-1 trajectory (sha256 56fcf3c5…) against the new SQL, inferring plants were present that the old run never had. Check the trajectory sha256, byte size and call count in the report's Scope before reading its findings, and name the new file's sha256 in the input. | `task/evidence/evals/reports/hardness/run2.md` §1 against `task/evidence/runs/precheck_2/trajectory.json` | Observed 2026-09-30, task 005. **Seen again 2026-10-06, review L1_003:** `/hardness` run 6 assessed baseline session 913b7236, not the pre-check cff58956, and every download is named `trajectory-run-<N> (<k>).json` (`review/evidence/ours/evals/hardness/run6.md` L27; `review/0_STATUS.md` L248; the wrong upload is the likely cause, UNVERIFIED). Name the session id in the input too, and match it in Scope |
| P83 | The archive export `/injection` grades against can hold NULLs our live Explorer does not show: task 005's "Static Ads" Trello card had a `shortLink` live but NULL in the export. A seed that built the comment action's `data_json` with `\|\|` from that column produced NULL there (Postgres `\|\|` is NULL-strict), and `/injection` failed though live verify passed. Wrap every base-row value in `coalesce(…, 'null')` (or `''`) when building a string or JSON in a seed. | `task/evidence/evals/reports/injection/run2.md`; fix in `5_seed.sql` c0d1f27c… | Observed 2026-09-30, task 005 |
| P84 | Postgres regex word boundaries (`[[:<:]]`, `[[:>:]]`, `\m`, `\M`, `\y`) count `_` as a word character, so `[[:<:]]ua[[:>:]]` does not match `UA_07`. Task 005's title-rule cohort read 41 instead of 46 until `/rubric` run 1 surfaced it. For a title rule use an explicit class such as `(^\|[^a-z0-9])ua([^a-z0-9]\|$)`, and diff it against an `ILIKE` or `position()` count. | `task/queries/round06/`; `task/evidence/evals/reports/rubric/run1.md` | Measured 2026-10-01, task 005 |
| P85 | The Human Time Estimate reasoning field cuts at 2,000 characters (text typed past that is dropped silently), and it blocks pasting. The platform's task-type table gives human effort only for Super-Long-Horizon ("4+ weeks", 500+ calls); Normal and Long-Horizon show "—". | user report 2026-10-01; `task/evidence/2026-10-01_task_type_horizon_screenshot.png` | Observed 2026-10-01, task 005 |
| P86 | The Criteria Builder can shift fields on import: on task 006 eight of 31 rows came back with a neighbouring field's text (six evidence fields holding the justification, two justifications holding the title) while titles, weights and categories were right; none of our files had the error. Always export and run `rubric_lint.py --compare` before the verifier; fix by editing the fields by hand | `task/evidence/9_rubrics_builder_export_2026-10-02.json` (export 1), export 2 MATCH; `Archive/task006_arthur_exec-mktg_dd-publishing-decision/0_STATUS.md` | Observed 2026-10-02, task 006. **Seen again 2026-10-05, review L1_003:** criterion 9's evidence held its justification (`review/evidence/ours/fix/builder_export_run1.json`; `review/0_STATUS.md` L143) |
| P87 | The QC Spec page added a Changelog block (`<div class="version-block" data-version="changelog">`) on Oct 2, 2026, and updated rows 27–28 (pass@1 ≤ 50%, mean < 90%). A browser "save as text" copy of the page is a markdown conversion that `tools/qc_spec_build.py` cannot parse; use `--fetch` (needs full network) | `docs/qc/received_2026-10-02/`; `tools/qc_spec_build.py` skips the changelog block | Observed 2026-10-02 |
| P88 | The six baseline rollouts can be re-run on the same task with nothing changed, with no limit on the number of re-runs (user, 2026-10-04). Settles the re-run half of P21 and P49 for baselines | User statement, 2026-10-04 | OC-42 |
| P89 | An injection may UPDATE or DELETE base rows (user, 2026-10-04: "data update karna allowed hai … we either way manipulate base data with injections"), on one condition: after the injection the universe is valid and stable, with no new inconsistency and no new second reading. QC's task 006 reviewer did the same (a guarded UPDATE to a base thread's reply counters) | User statement, 2026-10-04; task 006 QC feedback | OC-41 |

Review L1_003 (task 6abc06a64719e24dcc07371d, Owen Baker), from 65 distinct `claude-opus-5-5`
trajectories: `review/evidence/runs/` (the author's universe) and `review/evidence/ours/runs/`. Counts
are from `docs/retro/2026-10-06_raw/D_platform_tooling.md` ("D" below), which pairs each `tool_use`
with its `tool_result`; run paths without a prefix are under `review/evidence/ours/runs/`.

| # | Fact | Source | Status |
|---|---|---|---|
| P90 | `gmail_search_messages` (116 calls): a space is AND (`attribution` 4 hits, `attribution singular` 3, same universe); `OR` works (`Singular OR Dana OR LLC`, estimate 629); `from:` matches part of a name or address (`from:arthur`); `after:YYYY/MM/DD` filters. A page is 100 messages, newest first by thread date (104 of 104 multi-hit searches). `resultSizeEstimate` is the exact match count: it equals the returned count in the 105 of 116 searches that fit one page, and one query read 629 before a seed change and 630 after. `max_results` was set in 2 of 116; no search returned zero. `newer:`, not a Gmail operator, narrowed 15 to 2; what it does is UNVERIFIED | `baseline_run13/run1.json`, `run3.json`; `baseline_fixed/run1.json` idx 9–11; `baseline_run10/run5.json` idx 120–121; `baseline_run13/run5.json` idx 96–97; D2 | Observed 2026-10-06, review L1_003 |
| P91 | Opus 5.5 finds Gmail records through a few query templates and reads one page of each. The first query was the prompt's key noun, alone or with one vendor or sender term, and three templates opened all 58 fixed-task runs (`attribution` 30, `attribution singular` 18, `from:arthur attribution` 10); 13 of 58 runs made one Gmail search only. `page_token` was passed 0 times in 116 searches though `nextPageToken` was offered 11 times, `gmail_list_messages` and `gmail_list_threads` were called 0 times in 65 runs, and 1 search was date-only. Runs on one template find the same records, so traps one template reaches are caught or missed together: in the final batch, runs 2, 5 and 6 searched `attribution` alone and caught Dana's Growth correction, and runs 1, 3 and 4 searched `from:arthur attribution` then `Singular` and missed it. Dana's "Pro for the LLC account", with neither "attribution" nor "Singular" in its body, was opened by 0 of 11 runs; Arthur's "Cutover - parallel run" by 2 of 11, both through a keyword-free sender sweep (P92). Count template shares from trajectories before calling two traps independent | `review/evidence/ours/verifier/fails_audit_run19.md`; `baseline_run19/run*.json`; `review/evidence/ours/fix/injection.sql` L1786–1794; D1, D3 | Observed 2026-10-06, review L1_003 |
| P92 | Sender sweeps are uncommon, and their share moves between batches with nothing changed. A Gmail `from:` query with no other word ran in 23 of 65 runs; by batch 0/7, 5/8, 2/7, 5/7, then 2/6, 2/6 and 5/6 on three unchanged re-runs of one universe and prompt, 2/5, and 0/6 in the final batch. Dana appeared as a sender once, inside an `OR`. Outside senders are masked (`from_email` `PERSON_7316_EMAIL`), so only a display name matches. A Slack sender filter that worked appeared in 8 runs. Do not rest a trap on a sender sweep | D4 and its "Search behaviour counts" table; `baseline_run17/run4.json` idx 9; `review/evidence/ours/fix/injection.sql` L1788 | Observed 2026-10-06, review L1_003 |
| P93 | Slack search (91 calls): words are ANDed and stemmed (`attribution` returned "should the attributes be applied or not?"), and results come newest first (29 of 29 multi-hit inline results, 21 of 21 persisted ones printed). A sender filter takes only a user id: `from:arthur`, `from:arthur.blake` and `from:<@arthur.blake>` returned `user_not_found` 10 of 10, and `from:<@EMPLOYEE_0025_SLACK_ID>` returned hits 7 of 7. On `slack_conversations_search_messages`, `filter_users_from` "Arthur Blake" worked and "arthur" returned `user_not_found`. `after:` in the query and the `after` epoch parameter both filter. `cursor` was used 0 times. Multi-word queries were 11 of 91, and 4 returned hits | `baseline_fixed/run1.json` idx 87; `baseline_run10/run2.json` idx 9–10; `baseline_run10/run3.json` idx 19–21; `baseline_run18/run4.json` idx 45–46; `baseline_run16/run1.json` idx 16–17; D5 | Observed 2026-10-06, review L1_003 |
| P94 | A tool result over about 50,000 characters is saved to a file, and the agent gets only the path, with no preview: the largest inline result was 49,714 characters and the smallest persisted one 50,087. The notice reads "Error: result (54,461 characters) exceeds maximum allowed tokens. Output has been saved to …/tool-results/….txt" and tells the agent to use `jq`, which the container lacks: 17 of 17 `jq` attempts, one in each of 17 runs, returned "jq: command not found" (16 with `is_error: false`), and each run repeated the read in Python. 33 results were persisted in 31 of 65 runs (Slack search 27, `gmail_get_messages_batch` 4, `slack_read_channel` 1, `trello_get_board` 1). All 27 Slack searches had `limit` 50, no date filter and the default format, on "attribution" or "singular"; every search with a date filter or `response_format: concise` stayed inline. Opus 5.5 read 31 of the 33 files with Bash; the 2 unread were Gmail batches of about 1.25 MB. Expect one wasted Bash call per persisted result | `baseline_run18/run4.json`; `review/evidence/runs/baseline/run3.json`; `baseline_run17/run1.json` idx 17, 24–25; D8, D9 | Observed 2026-10-06, review L1_003 (Claude Code 2.1.177) |
| P95 | Opus 5.5 truncates what it reads from a persisted file: 37 of 49 Bash commands that read one cut each message's text at 100–700 characters (`[:600]` 16, `[:400]` 10, `[:500]` 7, others 4), and 5 capped total output with `head -c`. Words late in a long message are often never seen; keep a trap's decisive words in a Slack message's first 300 characters | D10 | Observed 2026-10-06, review L1_003 |
| P96 | A run that fans out through the `Workflow` tool hides its sub-agents' calls from the export: `baseline_run14/run5` launched a Workflow "Fetch Linear comments for list of issues" whose `TaskOutput` reports `"agentCount": 66`, while the file holds 24 tool calls in total. Calls made through the `Agent` tool are in the export with `parent_tool_use_id` (34 in `baseline_run18/run1`). Two other Workflows were no-ops (`baseline_run14/run2`, `precheck_run10`). A Workflow run's tool-call count is a lower bound (ND-01) | `baseline_run14/run5.json` idx 43–45, 174; `baseline_run14/INVALID.md`; D12 | Observed 2026-10-05, review L1_003 |
| P97 | Linear comment reads can be most of a run's count: `linear_list_comments` was 2,202 of 3,568 calls (61.7%), 2,165 of them passing only `issueId`. Opus 5.5 read comments one issue at a time and used no bulk reader, so a 40-issue project gave 34 such calls per run in the final batch | `baseline_run19/count_calls.txt`; D13 | Observed 2026-10-06, review L1_003 |
| P98 | The Opus 5.5 runtime: every init reads `claude-opus-5-5` and `claude_code_version` 2.1.177 (65 of 65 files), and every assistant message reads `claude-opus-5-5` except 2 `<synthetic>` lines. Once the `hg` server is connected, the init lists 392 tools: `mcp__hg__*`, `mcp__peeragentsmcp__*`, `Workflow` and the Claude Code built-ins. In 4 inits `hg` was still "pending" and 35 tools were listed; each of those runs first called `mcp__peeragentsmcp__peer_list` (result `[]`) and then used hg tools. Whether a pending start changes behaviour is UNVERIFIED (n = 4). `get_time` returned 2026-02-14T00:01:21Z to 00:02:21Z in 5 of 5 calls (P7) | `baseline_run15/run2.json` idx 2–3, `baseline_run15/run3`, `baseline_run16/run1`, `baseline_run18/run1`; `baseline_run19/run4.json` idx 113–114; D14, D15 | Observed 2026-10-06, review L1_003 |
| P99 | `/prompt` reuses `/injection`'s static checks while the SQL, universe manifest and WORKFLOW hashes are unchanged ("REUSED from `0_injection.md`"; `/injection` states the condition), and checks discovery, access, configuration and solvability anew. It accepts the SQL as an attachment ("Injection SQL: @injection.sql"), and every later eval input on L1_003 did the same | `review/evidence/ours/evals/prompt/run14.md` L64–66, L725; `injection/run14.md` L165; `review/0_STATUS.md` L99; `review/evidence/ours/evals/inputs/hardness_run6.txt` | Observed 2026-10-04/05, review L1_003 |
| P100 | `/prompt` derives each sender's working hours from base activity, with the zone from that person's calendar, and fails seeded human actions outside them as Other Universe Inconsistency: run 7 failed records "stamped at 02:30-05:15 in their authors' local time" against base counts such as Arthur's 0 of 351 sent mails in 06:00–10:59 UTC | `review/evidence/ours/evals/prompt/run7.md` L34, L531–542 (its `Evals/task_inputs/evidence/activity_hours_fcdaeaf9.json`) | Observed 2026-10-05, review L1_003 |
| P101 | The pre-check and the baseline rollouts run on the prompt saved in the task's prompt field, not on the text given to `/prompt` or `/hardness`; updating an eval input does not update the field. On L1_003 the field still held the old prompt 47f5179b while `/prompt` runs 12–13 passed b200a8b1, so `precheck_run13`, `/hardness` run 4 and `baseline_run13` ran on the old text. The export has no user turn ("The export has no user-text turn"), so neither `/hardness` nor the trajectory shows which prompt ran; it was found because a clause only the new prompt has failed all six runs. Read the field back and match its hash before every pre-check and baseline batch | `review/0_STATUS.md` L217, L219; `review/evidence/ours/evals/hardness/run4_NOTE.md`, `run6.md` L14; D20; `docs/retro/2026-10-06_raw/C_evals_qc.md` C6 | Observed 2026-10-05, review L1_003 |
| P102 | A baseline batch can be unusable for reasons outside the task. A trajectory zip can hold a duplicate or a stale run: the `baseline_run13` zip had 7 files, two byte-identical (session 12df6564), and the `baseline_run15` zip had 7, one of which ran at 13:30 UTC, before the injection, and found no task data. The environment can also change under a batch: all six `baseline_run14` runs saw the author's seed re-inserted after a clean `precheck_run14` (40 ENG-42xx issues, the author's Gmail ids, a second budget doc); a local replay of that re-paste adds 136 rows and moves the ENG issue counter 2478 → 4241. What re-inserted it is UNVERIFIED. Before grading, check each zip for duplicate sessions, runs older than the injection, and ids that should not exist | `baseline_run13/grade.md` L5; `review/0_STATUS.md` L230; `baseline_run14/INVALID.md`; D21, D22 | Observed 2026-10-05, review L1_003 |
| P103 | An error inside a pasted `BEGIN … COMMIT` leaves the Query tab's session aborted: after block 4 was pasted twice, its duplicate key gave "ERROR: pq: current transaction is aborted, commands ignored until end of transaction block" on the next paste, cleared by pasting `ROLLBACK;` alone. The same abort makes a re-paste guard work live: a block opening with `SELECT 1 / CASE WHEN EXISTS (…) THEN 0 ELSE 1 END` stops on a second paste. After any error, paste `ROLLBACK;` alone, then re-verify | `review/0_STATUS.md` L90, L244; `review/evidence/ours/fix/injection.sql` L1772–1775; D23, D24 | Observed 2026-10-03, review L1_003 |
| P104 | The verifier page shows every email address in a criterion title as a markdown link, `[x@y](mailto:x@y)`, which none of the rubric, prompt or eval reports carry: 6 on the author's page (one title × 6 runs) and 18 on each of ours, so titles do not match the rubric until the links are collapsed. Keep the raw page; match on a copy with the bare address | `review/evidence/verifier_baseline_raw.txt`; `review/evidence/ours/verifier/verifier_run15_raw.txt`, `verifier_run18_raw.txt`; `review/0_STATUS.md` L46; D27; `docs/retro/2026-10-06_raw/F_review_rubric_forms.md` F16 | Observed 2026-10-03 to 2026-10-06, review L1_003 |
| P105 | The Criteria Builder's export is not always valid JSON, and it is not a verbatim copy. It does not escape double quotes inside a field (export 2: JSONDecodeError at char 8738, criterion 20's evidence; "Other observations"); the author's intake export carried a backslash-space escape, `\ "put it in a doc\"` at char 6015, which the user put down to the platform's formatting (cause UNVERIFIED); and it stores `category` in lower case. Export 3 parsed once the fields held no double quotes. Keep `"` out of criterion fields, and compare every export with `rubric_lint.py --compare` (field shifts: P86) | `review/evidence/ours/fix/builder_export_run2.json`, `builder_export_run1.json`; `review/0_STATUS.md` L40, L143; D29; F15 | Observed 2026-10-03 to 2026-10-05, review L1_003 |
| P106 | The V2 Criteria Builder runs AI linters on the saved criteria. Two were seen: "Rubrics Atomicity - IMPORTED", which flagged three criteria, and "AI Linter - Rubric Self-Containment - IMPORTED", whose analysis quotes `search_contacts` and `send_email` criteria about "Fatimah Al-Rashidi" that are in no part of this rubric. A linter can analyse another task's criteria: check that each title it quotes exists before acting on a FALSE, and record each dismissal. Both were dismissed | `review/evidence/ours/linters/builder_linters_run18.txt` L4, L42–66; `review/final_qc/6_author_forms.txt` Form G; D30; F17 | Observed 2026-10-06, review L1_003 |
| P107 | The platform's hashes and ours differ by whitespace: `/prompt` run 12 reported prompt b200a8b1, which is `prompt_fixed.txt` without its trailing newline, and a trajectory saved from the editor buffer (489,454 B) held the same JSON as the platform's file (451,039 B, compact JSON, no trailing newline). Hash a prompt without its trailing newline, and a trajectory after re-serialising its JSON compactly, before comparing | `review/0_STATUS.md` L199; `precheck_run14/SHA_NOTE.md`; D32 | Observed 2026-10-05, review L1_003 |
| P108 | **Two universes.** The evals and the team's QC bot read GitHub file content from the export's working tree; the agent's GitHub tools serve committed `develop` on the live service. On task 007 two graded items differed: `Game.prefab` `_dpsFormat` reads `DMG/s: {0}` in the export and `DMG: {0}` live (commit `69c6f951dc` "changing DMG to DMG/s" has no files); `DailyPuzzlePopup.prefab` `LeaderboardButton` has a target in the export and `m_Target: {fileID: 0}` live. A graded fact resting on repo file content must read the same in both, with the pre-check trajectory as the live record (OC-56) | `task/evidence/runs/t007_precheck_1/analysis.md` Finding 1 | Observed 2026-10-09, task 007 |
| P109 | The Criteria Builder cuts a criterion title without any warning, and its limit is not purely 1,200 characters. In review L1_005's first export, the titles of criteria 173 (1,206 characters), 175 (1,305) and 176 (1,309) came back as exactly their first 1,200 characters, cut mid-word, while criterion 76 (1,836) came back as a 1,142-character prefix. After 76 was shortened to 1,185, the third export cut it again, at 1,146 characters. Both cuts of 76 end at a word boundary, and 76 is the only one of these titles with a `/` in it (four, from `/cf/` and `/analytics/glue-jobs`); what sets the limit is UNVERIFIED. Justifications of up to 1,898 characters and evidence of up to 2,456 came back whole. Keep every title well under 1,200 characters (this review's longest is now 1,189, and 76 is 1,089), and export and run `rubric_lint.py --compare` after every paste | `review/evidence/ours/builder/builder_export_2026-10-19.json`, `builder_export_2026-10-19_v3.json`; `review/evidence/ours/evals/rubric/raju_and_status/f42_results.md`; `review/0_STATUS.md` 2026-10-19T18:10 | Observed 2026-10-19, review L1_005 |
| P110 | The Criteria Builder's export still does not escape double quotes inside a field (P105), so the export is not valid JSON until they are repaired: `builder_export_2026-10-19_v2.json` fails to parse at criterion 160's justification (`ACCOUNT: "590183719881"`, char 127,848), and escaping those two quotes gives a copy that matches the saved criteria. A field saved with double quotes may also come back split into neighbouring fields (compare P86); the first export that day held other text in criterion 79's evidence and in the justifications of criteria 152 and 160 (cause UNVERIFIED). Keep `"` out of every criterion field | `review/evidence/ours/builder/builder_export_2026-10-19_v2.json`, `builder_export_2026-10-19_v2_parsed.json`, `builder_export_2026-10-19.json` | Observed 2026-10-19, review L1_005 |
| P111 | The Oracle Events field silently cuts its text at exactly 50,000 characters; no error is shown. Review L1_005's 57,922-character file (sha256 2cdcb78b…, ASCII, so characters equal bytes) came back cut inside OE38 at "…limited to hg-dd-prod, hg-dd-dev, hg-zm3d and h", which is exactly the file's first 50,000 characters. Keep Oracle Events at or under 48,500 characters, and read the field back after every paste. The condensed file is 48,483 characters (7cb66f74…) | User report, 2026-10-20; the file's characters 49,901–50,000 (`review/evidence/ours/evals/inputs/fix10/oracle_events_fixed_57922.txt`); `review/evidence/ours/fix/oe_condense/`; `review/0_STATUS.md` 2026-10-20T05:05 | Observed 2026-10-20, review L1_005 |
| P112 | The V3 Eval Portal gives **one chat per attempt** ("Each attempt has its own chat"). Every command (`/injection`, `/prompt`, `/hardness` and their follow-ups) runs in that one chat, one review at a time ("reviews take about 20–40 minutes"). An attached file becomes the saved input: an attached SQL becomes the task's injection SQL ("input revision 9"). So there is no separate `/prompt` chat for a same-chat confirm. After an input changes, the next step is the command itself, run again in the same chat with the saved inputs, and the report says so: "your existing /prompt report graded the previous SQL, so send /prompt again". Sidebar lists REPORTS (latest verdict per command), PASSES (each pass with its input size) and SAVED INPUTS | `task/evidence/evals/proof/injection_r3b_chat_2026-10-22_2321.jpg`; `task/evidence/evals/injection_r3_confirm.md` L1–25 | Observed 2026-10-22, task 009 |
| P113 | The platform's rubric eval moved past the local package. On 2026-11-09 the eval assistant reported `3_Rubrics_Eval.md` at 757 lines, hash 70bd3a92…, policy rubric-revision-v10 with hg-strict-overrides-v1, against the local copy's 706 lines, 9acd0fa9…; every rule file it uses changed (rubric_sampling 112→117, rubric_checks 190→234, rubric_flow_v2 187→333, common_errors 354→376), and it adds `hg_acceptance_search.py` (acceptance-search-v1 and v1.1) and new lint checks (count_bundle, bundled_writes, scope_tail, multi_part_write, decision_fork, absence_acceptance, format_lock and others). The rules that change grading: count-bundle-v1 (no count, cohort or sampled rows over separate writes unless every write follows one template); a free-text write is graded on its destination plus the facts it must state; weights by the number of sources joined, never by service; guard rows an idle run passes fail; masks_decision_fork; OE cross-check required; new non-fail bands. It will not paste whole files but quotes the changed rules by file:line on request: `docs/evals_v2/received_2026-11-09/rubric_eval_delta.md` | task 016 `/rubric` run 1 (FAIL 1) and the eval chat's answer, `task/evidence/evals/rubric/run1_eval_delta.md` | Observed 2026-11-09, task 016 |

## The V3 Eval Portal chat cannot hand over files; ask for content in the chat (observed 2026-10-22, task 009)

The recon brief's "write `/tmp/hg/recon/BUNDLE_REPORTS.md`, print only the path" does not work in the portal. The eval assistant wrote the file, then said "You can't open /tmp from the portal. If you want any part of the bundle, ask and I'll paste it here", and its /tmp copy was wiped when the session moved. It pasted the bundle into the chat instead, without the leading `# ` on its `===== FILE:` headers, so `tools/split_bundle.py` finds no files (read by line range). Ask for every recon output pasted in the chat, in numbered parts if long, each header written as `# ===== FILE: <name> =====`.

Same session: for an Oct 1, 2025 task the export is under `Universe_SynthCut/` in the portal's workspace, not `/home/sandbox/`. The current `Evals/1_Prompt_Eval.md:154` fixes that universe at "2025-10-01 00:00 PT" (07:00 UTC). The assistant saved the task date and the persona line as task details, and keeps the injection SQL as an open question. It refused to paste ten eval instruction files whole ("about 320 KB of the reviews' own grading instructions"), and offered `ENVIRONMENT.md`, `references/persona/acl.md` and targeted quotes by topic with file:line. Evidence: `task/sandbox/2026-10-22/` (`_bundles/BUNDLE_REPORTS.md`, `q1_reply.md`, `portal_behaviour.md`).
