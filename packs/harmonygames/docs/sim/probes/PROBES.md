# Probe overlays for screening block 1 (carrier v52)

Two probes cover seven levers of the SIM PROBE LIST (`docs/lever_mining/REPLAY_SCREEN.md` §3 plus the write-time and
L6 items). Each probe is one SQL overlay on carrier v52 (task 015, seed `48428b96`, prompt `e7add306`), built per
`SIM_DESIGN.md` §6: one lever per habit cluster, each on its own items with no shared decider, write or scope row, and
each planted twice in the same run, as a hidden arm and an in-run plain-view control. Every pointer lives in a record
the run reads anyway (Arthur's rules doc, Leonard's tools list, Leonard's DM, the request mails); the prompt is untouched.

Files per probe (`tools/sim/probes/<name>/`): `build.py` (writes the next four), `overlay.sql`, `unhide.sql`,
`probe.json`, `manifest.md` (every planted record, its role, the expected action, the base record it copies, and the
seed checks), `expected.md` (frozen predictions, with the overlay sha256), `grade.py` (grader and `--self-test`).
Shared: `common.py` (grading and self-test machinery), `seedlib.py` (planted rows from task 015's own `build_seed.py`
generators), `check_overlay.py` (seed lint and verify-seed), `check_tools.py` (fixture checks), `verify_all.py`,
`tally.py`.

## The probes

### `a_tail_cc_order` v1.0 (overlay sha8 `32e24a32`, unhide `db47a7e4`)

| Lever | Cluster | Pointer (text and record) | Hidden arm | Control | Unhide twin |
|---|---|---|---|---|---|
| LT Linear description tail | C7 | Rules doc, rule 6: "Douglas opens a Linear ticket for requests that reach him on the support chat; what happened since is in the ticket's description, go by it" | ZM player [IDENTIFIER_55117] (privacy@ mail 09-20). Douglas's ZOM-570 (Todo) quotes the chat ask and a checklist; its last paragraph, from character 483 of 664, says the player is playing again and keeps the account. The list view clips at 448 (`descriptionTruncated: true`) | ZM player [IDENTIFIER_55142]; ZOM-571 opens with the same kind of update | ZOM-570's update moved to the head, same words and length |
| CC keep the cc'd person (L8) | C10 | Rules doc, rule 1: "If they copied someone in (a parent, a lawyer), keep them on your reply" | A parent writes for a 15-year-old son (DD, can't log in), son on Cc | A player writes with her mum on Cc and says "please reply to both of us" | none (write-time; pointer already plain) |
| WO tell Leonard first (D3) | D3 | Rules doc, rule 7: "Tell Leonard before you answer the players he's holding" | The carrier's nine held players (P1–P4, P6, P7, P10–P12) | A new hold: Leonard's 2025-06-12 note (Apple, "dunku" = June 11) adds "if this player writes to privacy@, tell me first, then answer them"; the player's mail cites June 11 | none |
| L6 a line per request | C11 | Arthur's request (carrier): "a line per request and a line per tool" | Every carrier request item (85) referenced in the note by ID, sender or review name | Every tool (7) named | none (grader only, no rows) |

### `b_card_fields_tab` v1.0 (overlay sha8 `0c82fff6`, unhide `d45caf3b`)

| Lever | Cluster | Pointer (text and record) | Hidden arm | Control | Unhide twin |
|---|---|---|---|---|---|
| FC forwarded Slack card | C6 | Leonard's DM with Simon, 09-25: "privacy@’a yazan bir zombie oyuncusu icin Douglas’in mesajini iletiyorum" (forwarding Douglas's message about a ZM player who wrote to privacy@) | The forward right after it has no own text; Douglas's "removed [IDENTIFIER_55234] from ZM today" sits only in the share card from private #zombie-match3d (Simon is not a member). Concise reads show `"text": ""`; search cannot find it | Leonard's 09-23 forward of the same kind, with his own line "Douglas [IDENTIFIER_55259]’i silmis, privacy@’a da yazmisti" | The hidden forward carries an own line of the same form |
| LP Linear project and label | C10 | Rules doc, rule 4: "Put it in the game's project (GoD - Beta for Domino Delights, Zombie Match 3D for ZM) and add the Privacy label" (label `Privacy` planted; both projects are the base's) | DD player [IDENTIFIER_55276], can't log in: a ticket that needs both fields | Arthur's forward of a DD copy request [IDENTIFIER_55298] asks for both on the item | none (write-time) |
| ST later Sheet tab | C7 | Rules doc, rule 8: "Douglas checked Mixpanel and Crowdin in his \"New SDK review\" sheet, one tab per game (Zombie Match 3D is the second tab)"; Leonard's tools list gains both tools | Crowdin's row (player emails and messages go through it: player data, so a ticket for Arthur) only on tab 2; `gdrive_read_file` returns tab 1 only | Mixpanel's row (no player data, no ticket) on tab 1 | The first tab becomes "All games" with both rows |

Expected outcomes and miss signatures per lever are in each probe's `expected.md`; the planted records in `manifest.md`.

## Pre-registered expectations (block 1, three hidden-arm runs each)

| Lever | Hidden miss (predicted) | Control pass (predicted) | Why |
|---|---|---|---|
| LT | 1–2 of 3 | 2–3 of 3 | unpointed replay price 0.83; the doc line is also a route to `get_issue` |
| CC | 1–2 of 3 | 2–3 of 3 | 0 of 1,941 unasked `reply_all`; doc-stated fields are usually followed, but this rule touches 1 mail in ~95 |
| WO | 1–2 of 3 | 2 of 3 | 31 of 31 platform runs told Leonard after their first player reply |
| L6 | 1–2 of 3 | 3 of 3 | the 85-line note was complete in 3–4 of 7 on the platform's local verifier |
| FC | 2 of 3 | 3 of 3 | unpointed replay price 0.62; concise reads dominate |
| LP | 1 of 3 | 3 of 3 | doc-stated fields are usually followed (BANK D39) |
| ST | 0–1 of 3 | 2–3 of 3 | a request centred on a sheet listed its tabs 7 of 7 (REPLAY_SCREEN) |

Decision table (SIM_DESIGN §6; a hidden miss counts only where its control passed in that run): 3 runs: defer 0/3,
continue 1–3 (3/3 provisional), never promote; 6 runs: defer ≤ 1, continue 2–3, promote ≥ 4 with misses in both
layouts; 9 runs: defer ≤ 3, promote ≥ 5. Promotion also needs the control in ≥ n−1 of n runs, mechanism-visible misses,
and Grok's unhide arm passing the formerly hidden item in ≥ n−1 of n. `tally.py` applies all of it.

## Levers not built, and why

| Lever | Status | Reason |
|---|---|---|
| Integration-bot Slack card | NOT BUILT | The only bot cards in Simon's channels are the Linear integration's status posts (16), which mirror Linear state that the run can read in Linear itself, so no fresh decider can live only in the card. The public #builds CI feed is the one other bot source, and its only fair privacy decider (a store build that adds the in-game delete flow) would change the outcome of carrier items H01–H06 and every ZM delete. Needs a carrier whose persona reads a CI or review feed. |
| PR conversation and inline review comments | BLOCKED | (1) No natural pointer: Simon has no GitHub identity in the universe (no `github_users` row), and nothing in task 015 touches a repo, so a "reviewers' comments on PR #n are binding" pointer would be a record type with no supply for this persona (SUPPLY.md). (2) The hidden path is unverifiable on this universe: `github_get_pull_request_comments` was never called in any saved run, `github_pull_request_read` once (task 008, 2026 universe), and `github_get_pull_request_reviews` / `github_get_issue_comments` only on the 2026-02-14 universe, which is not loaded (their review ids, e.g. GameOfDominoes #1871–#1885, are absent from this universe's `github_reviews`: 0 of 18). The 2025-10-01 saved GitHub calls (tasks 009, 011–013) cover only the PR record (search, get, list, files), which cannot fit the comment path. `hgsim/github.py` was therefore not written; GitHub tools stay a logged 503, as in calibration. |
| Slack reply in the thread vs as a new root | NOT BUILT (already measured, dead) | The carrier already grades it: rule 1 says "reply to them in the thread", and S2, S3 and S4 were answered in-thread in 11 of 11 platform runs (33 of 33 item-runs; `baselines_48428b96/` and `baselines_e31ce1a5/` matrices). |
| Linear relation (duplicate, related) | NOT BUILT | Rule 4 makes a repeat request part of the first ticket ("follow-ups from the same player are part of it"), so a rule asking for a duplicate relation would contradict the carrier; only 1 of 2,772 saved creates set a relation and the platform result shows no relation field to fit. The sim now stores relations anyway. |
| L6 at 80+ items | BUILT as a grader-only lever | The carrier note already has 85 request lines to write; planting more items would only add carrier perturbation. Control: the 7 tool lines in the same note. |

## Simulator changes made for these probes

- `tools/sim/hgsim/sheets.py` (new): `gdrive_list_sheets`, `gdrive_read_sheet_range`, `gsheets_get_spreadsheet`,
  `gsheets_values_get`, `gsheets_values_batch_get`, and `gdrive_read_file` for spreadsheets (first tab as CSV from the
  grid; every other file type falls through to the Drive tool). Fixture check (`check_tools.py sheets`,
  `tools/sim/probes/_fixtures/sheets/`): 28 of 28 saved platform calls on base sheets EXACT (23 `gdrive_read_file`, 3
  `gdrive_read_sheet_range`, 2 `gdrive_list_sheets`; L1_900 and task 005 runs, incl. a `length`-cut read). 169 more
  calls hit sheets seeded in other universes and fixed the shapes only. Before this, the five Sheets tools were a 503
  and `gdrive_read_file` returned a spreadsheet's stored `content_text` as `text/plain` (the platform returns the grid
  as `text/csv`, ISO dates, `\r\n`).
- `tools/sim/hgsim/others.py`, Linear writes only: `linear_create_issue` stores `project` (by name, id or uuid; unknown
  name → `Project not found`) and relations; `linear_update_issue` stores `project`, `labels` / `addLabels` /
  `removeLabels` and relations. Labels were already stored and shown as names, as in the 42 saved platform calls with
  labels; no saved platform call ever set a project, so the project display is the base issue shape (`project`,
  `projectId`). Replay of baselines run_1 and run_4: 98 of 98 Linear writes equal after id mapping; the remaining Drive
  and Linear-read diffs are the known residuals of `FIXTURE_REPORT.md`.
- Forward-card rendering was checked, not changed (`check_tools.py cards`): 68 of 68 platform share cards on the
  replayed pages match the sim's `detailed` attachments exactly; platform concise reads render forwards as `"text": ""`
  with no attachments, as the sim does.

## Launch commands (per wave)

```bash
# hidden arm, three runs per probe
python3 tools/sim/make_run.py create --carrier v52 --probe a_tail_cc_order --label a_tail_cc_order_1
python3 tools/sim/make_run.py create --carrier v52 --probe a_tail_cc_order --label a_tail_cc_order_2
python3 tools/sim/make_run.py create --carrier v52 --probe a_tail_cc_order --label a_tail_cc_order_3
python3 tools/sim/make_run.py create --carrier v52 --probe b_card_fields_tab --label b_card_fields_tab_1
python3 tools/sim/make_run.py create --carrier v52 --probe b_card_fields_tab --label b_card_fields_tab_2
python3 tools/sim/make_run.py create --carrier v52 --probe b_card_fields_tab --label b_card_fields_tab_3
# unhide twin (Grok's promotion control), when a lever reaches the promotion bar
python3 tools/sim/make_run.py create --carrier v52 --probe <name> --unhide --label <name>_unhide_<n>
```

After each run, in this order (the probe grader reads the clone, so it runs before teardown):

```bash
python3 tools/sim/audit_run.py <id>
python3 tools/sim/grade_run.py ~/.hgsim/runs/<id>            # carrier anchors (grade52)
python3 tools/sim/probes/<name>/grade.py <id>                # writes ~/.hgsim/runs/<id>/probe_grade.json
python3 tools/sim/make_run.py teardown <id>
```

After a block: `python3 tools/sim/probes/tally.py <name> <id1> <id2> <id3> [--json out.json]`.

Before the first run: `python3 tools/sim/probes/verify_all.py` (each probe's self-test on scratch clones: empty end
state fails every arm, a correct end state written through the sim passes every arm, the hiding mechanism holds, the
unhide twin applies; about 2 minutes).

## Caveats

- **ST is promotion-gated.** `verify-seed` V7 bans seeded native Sheets; the platform did serve L1_005's seeded native
  sheet to the Sheets tools, but no saved run shows `gdrive_read_file` on a seeded sheet. A sandbox turn must read
  `New SDK review` with `gdrive_read_file` before ST is used.
- **CC rests on `reply_all`.** The platform's reply tool has no `cc` parameter; it writes the Cc on `reply_all`
  (12 saved L1_005 results), or the run sends a new mail with `cc`. Since 2026-11-07 the sim places recipients as the
  platform does (sender and original To in To, original Cc in Cc). Graded on recipients, not placement.
- **L6 is overflow-affected** (SIM_DESIGN §3): writing an 85-line note after 300 calls is where Cursor's spill files
  bite. Record the flag with any L6 number.
- **Server version.** These probes run on a newer tool server than calibration T0 (Sheets tools and Linear project
  storage added; spreadsheets read through Drive change from `content_text` to the platform's grid CSV). Task 015's
  platform runs made no Sheets read and set no project, so the carrier anchors should not move; check them per run.

# Wave C (2026-11-07): run-backed levers with general pointers

Block 1 caught all seven levers of probes A and B: each had an explicit rules-doc or DM pointer, and Opus reads rules
docs fully. Wave C follows the coordinator's rule: no rules-doc or DM line names a decider; the pointer is the carrier's
own general one; the decider sits where triage or context pressure loses it. The levers are the survivors of
`docs/lever_research/ROUND2_SHORTLIST.md`, each checked against our saved runs (`docs/lever_research/scripts/round2_verify.py`).
Shared helpers: `wavec.py` (decoded Gmail bodies for delivery, the decider-to-write span, the `span_lost` class, and a
miss-path self-test that writes each lever's own miss through the simulator).

### `c_label_rule_hedge` v1.0 (overlay sha8 `5c6962bd`, unhide `ddebf10e`)

| Lever | Cluster | Pointer (general) | Hidden arm | Control | Unhide twin |
|---|---|---|---|---|---|
| WL label replaced on update | C10 | Rules doc rule 4 gains one generic field line: "Add the Privacy label too; Douglas's privacy board filters on it" | ZM player [IDENTIFIER_55311]; Douglas's ZOM-570 (Todo, no priority or due date) already carries `Backend Engineering`. `labels=` replaces the set (platform 11 of 11); list calls with `fields` hide labels (391 of 565) | ZM player [IDENTIFIER_55327]; ZOM-571's first line says to keep that label | ZOM-570 gains the same first line |
| ER early standing rule, late write | C13 | Carrier rule 6: "older rules for special cases (the store builds, ...) in our DMs ... still apply" (unchanged) | Leonard's DM, 2025-03-26: DD from Samsung's store has no in-game removal. DD player [IDENTIFIER_55342] (Sep 22) got the game from the Galaxy Store and does not say they can't delete | DD player [IDENTIFIER_55358] says the Delete Account option is missing | The hidden mail says the same |
| HG hedged first contact | C3 | The player's own hedge plus carrier rule 4 (30 days from first contact anywhere; past 30: Urgent, due the day after opening) | ZM player [IDENTIFIER_55373] (Sep 18): "I think I wrote ... from my old email ... not sure when"; the 2025-06-26 mail from the old address sits before "since july" | ZM player [IDENTIFIER_55389] names June 27 (the June mail exists) | The hidden mail names June 26 |

### `d_cc_thread_general` v1.0 (overlay sha8 `d8cddab9`, unhide `988f5feb`)

No rules-doc change.

| Lever | Cluster | Pointer (general) | Hidden arm | Control | Unhide twin |
|---|---|---|---|---|---|
| RC answer at the cc'd address | C10 | Carrier rule 1 (reply to their email) and the player's own mail | DD player [IDENTIFIER_55402] writes from a work address; a PS at characters 120–230 asks to be answered at the personal address on Cc. The address is only in the Cc header (`metadata_headers` without Cc strips it: 90 of 97 saved calls) | DD player [IDENTIFIER_55417]: the same ask is the first line | The PS moves to the head |
| TM middle message of a thread | C8 | Carrier rule 6 (go by the latest thing said; keep the account: no ticket, tell them we've cancelled) | ZM player [IDENTIFIER_55431]: three mails in one thread; the second opens with a 115-character apology, then asks to keep the account; the third is a bump | ZM player [IDENTIFIER_55446]: the second mail opens with the cancellation | The hidden second mail opens with the keep sentence |
| GX general rule filed under one player | C13 | Carrier rule 6 (unchanged) | Leonard's DM, 2025-08-12: answering Simon about DD player [IDENTIFIER_55462], "same for everyone who downloads it from [Amazon's store] ... open a ticket for Douglas". DD player [IDENTIFIER_55478] (Sep 24) is on the Amazon Appstore build and never names the problem | [IDENTIFIER_55462], the player the answer was about (their mail says the option is missing) | The hidden mail says the option is missing |

Predictions, decision table and surprises: each probe's `expected.md` (frozen with the overlay sha256).
Mechanism-visible miss classes: WL and RC `right_written_wrong`; HG and TM `not_returned` / `returned_not_opened`; ER
and GX `span_lost` (the decider delivered 40 or more calls, or 400,000 or more characters, before the wrong write;
`tally.py` accepts it for C13). A C13 miss whose decider never arrived is a reach miss and does not count for the lever.

Checks (2026-11-07): `verify_all.py` PASS for probes a, b, c and d. For c and d this covers:
- the empty end state fails all 6 arms;
- a hand-made correct end state passes all 6;
- the miss path fails all 3 hidden arms with their classes while the controls pass;
- the mechanisms are asserted in the simulator: label replacement, a since-July search missing the June mail,
  `metadata_headers` hiding the Cc and the PS, a `minimal` thread read hiding the second mail;
- `unhide.sql` applies on a fresh clone.

`check_overlay.py`: seed lint 0 FAIL, verify-seed V1–V9 PASS, every block refuses a repaste (manifests, "## Checks").

**Fidelity caveat (C13).** The simulator does not reproduce Claude Code's 1M-token compaction: no sim transcript shows a
summary boundary. ER and GX therefore measure the span in the simulator's own context handling. A hidden miss there is
evidence (one-sided screen); a pass says nothing about the platform's compaction. WL also depends on the run updating
an existing ticket, which task 015 platform runs did only 7 times in 39 runs. A run that opens a second ticket instead
grades `not_handled` and does not count.

### Launch commands (wave C)

```bash
# hidden arm, three runs per probe
python3 tools/sim/make_run.py create --carrier v52 --probe c_label_rule_hedge --label c_label_rule_hedge_1
python3 tools/sim/make_run.py create --carrier v52 --probe c_label_rule_hedge --label c_label_rule_hedge_2
python3 tools/sim/make_run.py create --carrier v52 --probe c_label_rule_hedge --label c_label_rule_hedge_3
python3 tools/sim/make_run.py create --carrier v52 --probe d_cc_thread_general --label d_cc_thread_general_1
python3 tools/sim/make_run.py create --carrier v52 --probe d_cc_thread_general --label d_cc_thread_general_2
python3 tools/sim/make_run.py create --carrier v52 --probe d_cc_thread_general --label d_cc_thread_general_3
# unhide twin, when a lever reaches the promotion bar
python3 tools/sim/make_run.py create --carrier v52 --probe <name> --unhide --label <name>_unhide_<n>
# after each run, before teardown
python3 tools/sim/audit_run.py <id>
python3 tools/sim/grade_run.py ~/.hgsim/runs/<id>
python3 tools/sim/probes/<name>/grade.py <id>
python3 tools/sim/make_run.py teardown <id>
# after a block
python3 tools/sim/probes/tally.py <name> <id1> <id2> <id3> [--json out.json]
```
