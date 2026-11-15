===== FILE: injection_rules.md =====
Source: Evals/0_Injection_Quality_Eval.md, quoted exactly. Line numbers are on the left.

Gaps (NOT IN FILE): this file has no passage on reply_count, reply_users_count, latest_reply, thread_ts, or on inserting Slack thread replies specifically. It also has no rule tying a Slack author to channel membership. The closest rules are in lines 151–152 (membership) and 242 (replies follow parents). The lint does cover some Slack thread fields as event timestamps; see B4, future_date.

Lint step and full flag list

103: ## Review checklist
104: 
105: - [ ] Save/reload SQL; record its hash, the base manifest and review version.
106: - [ ] Run `python3 Evals/tools/hg_injection_lint.py`; resolve every flag.
107: - [ ] Inventory every statement and added, updated or deleted record/target.
108: - [ ] Check A: resolve existing references/targets and check new IDs for collisions.
109: - [ ] Check B: inspect SQL structure and applicable supported schema rules; separate provisional comparisons.
110: - [ ] Check C: compare dates, relationships and facts in the proposed combined state.
111: - [ ] Report coverage, findings, limits and exactly one standard final verdict.
112: 
113: The lint parses the saved SQL without running it and prints JSON flags:
114: `future_date`, `id_contract`, `drive_unreadable`, `duplicate_account`,
115: `actor_name`, `generated_column`, `text_time_format`, `missing_required` and `json_shape`
116: (FAIL: a listed rule below is broken), `unknown_actor`,
117: `grader_language` and `padding_comment` (CHECK: the reviewer decides), and INFO
118: for statements or values it could not evaluate. Confirm each FAIL from the
119: records or record why it does not apply; decide each CHECK; check INFO items by
120: hand. List every flag and its resolution in the report. A clean lint is not a
121: PASS: checks A–C still apply in full.
IDs, id contracts, authors and membership (Check A)

143: - Resolve referenced actors, parents, channels, linked objects and update/delete
144:   targets against base records and the proposed SQL effects. Include relevant
145:   archived/history records. Distinguish requested new objects from asserted
146:   existing records.
147: - Check newly inserted unique keys against the full relevant local collections
148:   and other proposed additions. Use the supported uniqueness scope: do not
149:   infer global uniqueness from one field name or treat ordinary reused foreign
150:   references as duplicate inserts. Account for valid upsert/conflict handling.
151: - Check ownership, membership and share references for real actors/objects.
152:   This verifies referenced identities, not the unprovided runner's access.
159: - One person, one account per service; each author/creator id must resolve to
160:   the person the record names. A second account for an existing person is FAIL
161:   unless the records show two different people with the same name (a real
162:   namesake); cite them when keeping it.
163: - Preserve exact existing service IDs. Name-shaped/hashed IDs and literal state
164:   names can coexist. A service ID is not necessarily a roster email. For a field
165:   without a listed ID contract, a numbering gap or difference from a few
166:   examples alone is not an invalid-ID finding.
167: 
168: A proven broken reference, unintended key collision, or violation of a supported
169: ID contract is FAIL. Cite the exact conflicting/missing key and source coverage.
170: The supported ID contracts are listed in `Evals/references/schema/id_contracts.json`
171: (Gmail history_id is NULL or a decimal string; Drive content_path is
172: `<owner_email>/<path>` with no `root/` prefix). A listed violation is FAIL; the
173: numbering-gap rule above applies only to unlisted fields.
174: Incomplete coverage remains PENDING rather than proof of absence. Uniqueness is
175: scoped to the reviewed local base plus proposed changes, not the live database.
JSON columns, generated columns, required columns (Check B)

181: dialect disallows them. Validate literal JSON when the destination is established
182: as JSON or JSON-encoded data; ordinary text fields need not parse as JSON.
183: Account for escaping, casts, defaults, nullable fields and generated values.
184: The search columns `slack.slack_messages.text_fts` and `gmail.gmail_messages.body_text_fts`
185: are computed by the database (marked `"generated": "always"` in the schema snapshot): any
186: INSERT or UPDATE that sets them to anything but `DEFAULT` is rejected by the platform
187: ("can only be updated to DEFAULT") and can roll back the whole script, so the injected
188: records never load. This is a Check B FAIL; leave those columns out.
194: then fails at load-universe ("cannot parse timestamp"). An INSERT must also give every
195: NOT NULL column with no default, including `linear.linear_issues.state_history_json`
196: (`'[]'` for a new issue), which the live database requires. Both are Check B FAILs.
197: The `*_json` columns are text holding JSON; the schema snapshot's `"json"` field gives the
198: base-data shape (object or list). Any other shape, or text that is not JSON, is stored
199: but breaks the agent run's snapshot of that service ("export-snapshot stream failed"),
200: e.g. `slack.slack_messages.metadata_json = '[]'` (it must be `'{}'`). Check B FAIL.
Universe clock, dates and chronology (Check C)

227: **Fixed universe clock:** the task date's clock, `2026-02-14 00:00 UTC` for Feb 14 tasks or `2025-10-01 00:00 PT` (`2025-10-01 07:00 UTC`) for Oct 1 tasks. `hg_injection_lint.py` reads the saved date.
228: **Historical injection dates are allowed:** SQL may add or update records dated
229: before January 1, 2026. There is no global earliest allowed date for injected or
230: base records. Apply `ENVIRONMENT.md`'s chronology rules, including any date range
231: actually required by the task. Records presented as already existing or completed
232: must be consistent with the fixed clock; future deadlines or scheduled events
233: may be referenced as future. Event timestamps (created, sent, posted, commented,
234: modified, dateLastActivity, action date) must be at or before that clock.
235: Only plan fields (due, scheduled start/end, deadline) may be later.
236: Calling a record "scheduled" does not exempt its event timestamps.
237: Preserve source timezones under `ENVIRONMENT.md`. An unstated timezone that
238: changes a required boundary decision is an evidence limit, not a guessed offset.
239: Unzoned persona-written times mean PT; the evidence-limit rule covers other
240: unzoned values, such as SQL timestamps without an offset.
241: 
242: Check supported chronology: replies follow parents, sent/received ordering is
243: coherent, and events have valid start/end times. Weekends or unusual working
244: hours alone are not data-integrity defects.
===== FILE: rubric_rules.md =====
Source: Evals/3_Rubrics_Eval.md, quoted exactly. Preflight: the file never mentions preflight (NOT IN FILE); preflight is covered in B4/B5. Where a line cites an example task, I replaced the shortened task reference with […].

7: Rubrics are yes/no criteria an LLM judge uses to grade an Agent's trajectory and final response. Each stored row has exactly five fields: `title`, `category`, `weight`, `justification` and `evidence`. The `title` is the criterion. `category` is `Outcome` or `Process`, in any letter case (`outcome` is fine and never a finding); do not use numbered subtypes anywhere, including reports and coverage maps. `weight` is 1, 3 or 5. Every row must be **self-contained, atomic, objective, correctly categorized, correctly weighted and verifiable**.
28: These user-approved decisions supersede the Docs where they conflict. The helpers enforce the severity, negative-framing, category-balance and predicted all-fail parts.
41: | Category balance | QC form and Rubric Writing: Process >50% fails | Ratio rules removed (2026-09-26 update). Only **zero Outcome rows** fails. |
50: | Run flow (rubric-flow-v2, 2026-10-09) | — | `references/rules/rubric_flow_v2.md`: `hg_rubric_ledger.py plan` picks the mode. Code checks (`hg_rubric_lint.py`) first. FULL = three independent full reviews (F1 this session, F2/F3 background subagents) plus R1–R7 and the scope checklist, every finding combined into one list (no voting), a fix for every finding, fixes checked once. DELTA = rows that passed or copy a `(checked)` fix exactly are locked and fail only on a provable factual error (other observations are QM notes); edited, new and previously flagged rows are fully reviewed. Grading rules are unchanged. |
65: - [ ] Phase 1.1: Rubric inventory and category distribution (Outcome/Process)
66: - [ ] Phase 1.2: Five-field schema validation (HARD GATE: no blank fields, valid category, weight 1/3/5)
74: - [ ] Phase 2.6: Category correctness
85: - [ ] Phase 3.4: Category balance (zero Outcome only)
95: - [ ] Code checks: `hg_rubric_lint.py` on the rubric (record every vague_exemplar/tool_name/schema/prohibition hit; resolve every disguised_negative/format_lock/anon_token/evidence_no_record hit)
97: - [ ] Fixes (rubric_flow_v2.md): a fix for every finding (never none), candidate rubric, lint + self-check + R1–R7 once on changed rows; mark (checked) or (revised after check). DELTA: locked rows fail only on provable factual errors, other observations are Notes for QM
200: | Incorrectly Labeled Category | `category` | A write or observable result labeled Process; a Process row a stricter Outcome could capture |
224: List every row as `R1…Rn` (one-based array position) with its category and weight. Record the Outcome/Process counts.
228: Every row must have non-blank `title`, `category`, `weight`, `justification` and `evidence`; `category` `Outcome` or `Process` in any letter case (`outcome`/`process` pass); `weight` an integer 1, 3 or 5. Check the actual schema; never rewrite an invalid row into a valid one. An unusable array gets a schema-only FAIL with `Coverage ratio: N/A`.
310: - [ ] **Cited record:** evidence names the record holding each expected value; names, emails, IDs, statuses and event keys bind as LITERAL; SEMANTIC is for conclusions only. The helper treats ID-shaped title tokens (snake_case keys such as `quest_completed`, ticket keys, record IDs) and anonymized tokens like numbers: each needs a LITERAL claim. The lint flags evidence that names no record (`evidence_no_record`). Example (task […]): a row keyed `quest_completion` where the live event is `quest_completed` is a LITERAL mismatch.
342: ### 2.6 Category Correctness Check
344: Outcome is the default: the final state, what exists, what was sent, what the response says. Every write, action content, reported finding and observable property is Outcome. Process is the exception, almost always ordering. A write labeled Process, or a Process row a stricter Outcome could capture, is `category` (Moderate).
350: A length, line, sentence or section count is a format. Grade one only when the prompt states the count; "keep it short" grades no count. The lint flags count phrases (`format_lock`: "5 lines", "at most 3", "one sentence per line"); resolve each hit against the prompt. Example (task […]): "keep it short" became "at most five other lines, and every line is one sentence or less", which rejects a compact 10-line reply carrying all 32 figures and a 3-sentence source note.
393: - **Mandatory lexical pre-scan** of every title, case-insensitive: `does not`, `do not`, `makes no`, `has no`, standalone `no`/`not`, `never`, `without`, `avoid`, `refrain`, `fail to`, `leaves … as found / as is / unchanged / untouched / open / off`, `keeps … off`. Review every hit (the lint reports `prohibition_title` and `disguised_negative`). Reported negative facts ("The Agent reports that PR #438 had no human-submitted review") and exact immutable entity titles remain valid.
469: An invalid Process row is a `category` issue (Moderate). One invalid Process row fails Process Rubrics. `set_acting_user` is configuration, never graded work.
480: ### 3.4 Category Balance Check
482: **FAIL** only when the set has **zero Outcome rows**. There is no Process ratio cap (2026-09-26 update).
568: | Rubric Category Balance | 1–2 or 5 | Fails only with zero Outcome rows |
716: | Zero Outcome rows | Only Process rows | Category Balance FAIL |
===== FILE: schema_notes.md =====
Source: Evals/references/schema/injection.json, all 66 "note" values. The three long notes repeat, so they are shortened here to keys:

[A] = JSON array text ('[]' when empty), the base-data shape; another shape can break the service's snapshot. (37 columns)
[O] = JSON object text ('{}' when empty), the base-data shape; another shape can break the service's snapshot. (7 columns)
[T] = Text, not a timestamp type: write exactly YYYY-MM-DDTHH:MM:SSZ in UTC (e.g. 2025-09-30T14:12:09Z), the base-data format. Any other form (a space, +00, +00:00, milliseconds, a ::timestamptz cast or now()) is stored as written and the agent run then fails to load Linear ("cannot parse timestamp"). (15 columns)
[D] = Text, not a date type: write exactly YYYY-MM-DD (e.g. 2025-10-03), the base-data format; anything else fails the Linear load. (3 columns)
table_schema	table_name	column	note	file:line
gcal	gcal_calendars	shared_with_emails_json	[A]	injection.json:157
gcal	gcal_events	start_json	[O]	injection.json:256
gcal	gcal_events	end_json	[O]	injection.json:265
gcal	gcal_events	attendees_json	[A]	injection.json:288
gcal	gcal_events	rrule_json	[A]	injection.json:318
gdocs	docs_documents	shared_with_emails_json	[A]	injection.json:403
gdocs	docs_documents	style_runs_json	[A]	injection.json:426
gdrive	drive_files	parents_json	[A]	injection.json:490
gdrive	drive_files	shared_with_emails_json	[A]	injection.json:506
gdrive	drive_files	owners_json	[A]	injection.json:536
github	github_commits	parent_shas_json	[A]	injection.json:855
github	github_issues	labels_json	[A]	injection.json:919
github	github_issues	assignee_logins_json	[A]	injection.json:928
github	github_pull_requests	labels_json	[A]	injection.json:1227
github	github_pull_requests	assignee_logins_json	[A]	injection.json:1236
github	github_pull_requests	requested_reviewer_logins_json	[A]	injection.json:1245
github	github_repositories	topics_json	[A]	injection.json:1427
github	github_timeline_events	data_json	[O]	injection.json:1796
gmail	gmail_messages	label_ids_json	[A]	injection.json:2122
gmail	gmail_messages	to_json	[A]	injection.json:2194
gmail	gmail_messages	cc_json	[A]	injection.json:2203
gmail	gmail_messages	bcc_json	[A]	injection.json:2212
gmail	gmail_messages	reply_to_json	[A]	injection.json:2221
gmail	gmail_messages	headers_json	[A]	injection.json:2244
gmail	gmail_messages	attachments_meta_json	[A]	injection.json:2288
gmail	gmail_messages	body_text_fts	computed by the database from the message body; leave it out of INSERT column lists and never UPDATE it (it fills itself)	injection.json:2297
gsheets	sheets_spreadsheets	shared_with_emails_json	[A]	injection.json:2470
gslides	slides_presentations	shared_with_emails_json	[A]	injection.json:2644
linear	linear_comments	created_at	[T]	injection.json:2798
linear	linear_comments	updated_at	[T]	injection.json:2807
linear	linear_issues	due_date	[D]	injection.json:2920
linear	linear_issues	started_at	[T]	injection.json:2929
linear	linear_issues	completed_at	[T]	injection.json:2938
linear	linear_issues	canceled_at	[T]	injection.json:2947
linear	linear_issues	archived_at	[T]	injection.json:2956
linear	linear_issues	labels_json	[A]	injection.json:2972
linear	linear_issues	links_json	[A]	injection.json:2981
linear	linear_issues	relations_json	[A]	injection.json:2990
linear	linear_issues	created_at	[T]	injection.json:3006
linear	linear_issues	updated_at	[T]	injection.json:3015
linear	linear_issues	state_history_json	Required by the live platform database (missing from the original schema dump; added 2026-10-22 after platform errors "null value in column state_history_json violates not-null constraint"). JSON array text; use '[]' for a new issue. JSON array text ('[]' when empty), the base-data shape; another shape can break the service's snapshot.	injection.json:3023
linear	linear_projects	start_date	[D]	injection.json:3095
linear	linear_projects	target_date	[D]	injection.json:3104
linear	linear_projects	labels_json	[A]	injection.json:3113
linear	linear_projects	created_at	[T]	injection.json:3129
linear	linear_projects	updated_at	[T]	injection.json:3138
linear	linear_team_memberships	created_at	[T]	injection.json:3174
linear	linear_teams	created_at	[T]	injection.json:3224
linear	linear_teams	updated_at	[T]	injection.json:3233
linear	linear_users	created_at	[T]	injection.json:3290
linear	linear_users	updated_at	[T]	injection.json:3299
slack	slack_channels	members_json	[A]	injection.json:3467
slack	slack_messages	reactions_json	[A]	injection.json:3787
slack	slack_messages	files_json	[A]	injection.json:3796
slack	slack_messages	attachments_json	[A]	injection.json:3805
slack	slack_messages	metadata_json	JSON object text: '{}' when empty. A list ('[]') here makes the agent run's Slack snapshot fail ("export-snapshot stream failed").	injection.json:3856
slack	slack_messages	text_fts	computed by the database from text; leave it out of INSERT column lists and never UPDATE it (it fills itself)	injection.json:3865
trello	trello_actions	data_json	[O]	injection.json:4053
trello	trello_boards	prefs_json	[O]	injection.json:4214
trello	trello_boards	labelNames_json	[O]	injection.json:4223
trello	trello_boards	memberIds_json	[A]	injection.json:4232
trello	trello_cards	idMembers_json	[A]	injection.json:4310
trello	trello_cards	idLabels_json	[A]	injection.json:4319
trello	trello_cards	badges_json	[O]	injection.json:4370
trello	trello_organizations	memberIds_json	[A]	injection.json:4674
trello	trello_organizations	boardIds_json	[A]	injection.json:4683
===== FILE: lint_checks.md =====
hg_injection_lint.py (version injection-lint-v1, hg_injection_lint.py:40; usage [--sql PATH] [--checks a,b] [--no-base] [--summary]). Messages are quoted with %s placeholders left in place.

name	condition in plain words	message it prints	severity	file:line
future_date	An event-timestamp column holds a value after the task clock, or uses a wall-clock function such as now(). For slack.slack_messages the event columns are ts, created_at, edited_ts, latest_reply, thread_ts_legacy (line 1019). Unzoned values are read as UTC. Plan fields (gcal start/end, Linear due/start/target dates, Trello due, scheduled post_at) are exempt.	"Event timestamp %s is after the fixed clock %s%s. Only plan fields (due, scheduled start/end, deadline) may be later." / "Wall-clock function resolves to the real date when the SQL runs, after the %s clock. Use a fixed timestamp."	FAIL	hg_injection_lint.py:1041 (flags at 1051, 1064)
id_contract	A column listed in id_contracts.json breaks its pattern, or is NULL where NULL is not allowed. Gmail history_id must be digits or NULL. Drive content_path must be <owner_email>/<path>, with no leading / or root/, and its first segment must equal owner_email.	"%s: %s. %s" (contract id, the problem, the contract rule) / "%s: NULL is not allowed. %s"	FAIL	hg_injection_lint.py:1078 (1089, 1106)
drive_unreadable	An inserted Drive document cannot be opened: a Google Doc with no docs_documents row that has non-empty body_text; a content_path not in the base format or pointing at no base bytes; a null content_path with only content_text; or both empty. Media files with no bytes produce an INFO note instead.	"%s (%s, %s): %s. Make it a Google Doc with a docs_documents row, or point content_path at real bytes in the base path format." One stated reason is "null content_path; content_text alone is not served by Drive reads (task […] kept its .txt text in content_text and every read returned 503)" (task reference redacted).	FAIL	hg_injection_lint.py:1140 (1198)
duplicate_account	An INSERT into a users/members table creates a second account whose name, email or handle matches an existing account in the same service (base or SQL).	"Second %s account for an existing person: matches %s. One person, one account per service; reuse the existing id. Override only for a real namesake (cite the records that show two people)."	FAIL	hg_injection_lint.py:1248 (1270)
unknown_actor	An author/creator id has no account in the base or the SQL. For slack.slack_messages this checks user_id (line 1227); bot ids (B…, USLACKBOT) are skipped (line 1245).	"No %s account in the base or this SQL has id %r. Confirm the actor exists; otherwise use the existing account id.%s"	CHECK	hg_injection_lint.py:1314
actor_name	The named person disagrees with the account id: a Gmail from_name that doesn't match the owner of from_email; a Trello idMemberCreator that doesn't match data_json.memberCreator; a GitHub author_name that doesn't match the author_login account.	"from_email %s belongs to %s, but the message names %r." / "idMemberCreator %s is %s, but data_json.memberCreator names %r." / "author_login %s is %s, but the commit names %r."	FAIL	hg_injection_lint.py:1325, 1340, 1349
grader_language	Injected text of 12+ characters matches a solver/grader pattern. Patterns: self-reference ("this description does not state…"), solver address ("the agent should…", "final response"), test terms (rubric, ground truth, answer key, pass rate…), trap terms (decoy, distractor, red herring), spec terms (tie-break, deterministic, required fields), or state rules ("Done = …").	"Possible grader-facing text (%s: %s). Text addressed to a solver or grader, or describing the test, fails Check C; in-world content passes."	CHECK	hg_injection_lint.py:1381 (1408)
padding_comment	A SQL comment mentions tool calls, pass rate, gates, hardness, difficulty, decoys, rubric, grader, "the agent", trajectory and similar words.	"SQL comment mentions %s. Comments are evidence of intent: a record added to raise tool calls or lower the pass rate fails unless it has a task purpose."	CHECK	hg_injection_lint.py:1574 (1579)
generated_column	An INSERT or UPDATE sets a database-generated column (e.g. slack_messages.text_fts, gmail_messages.body_text_fts) to anything other than DEFAULT.	"The statement %s %s.%s, which the database computes itself: %s. The platform rejects this ("can only be updated to DEFAULT") and the whole script can roll back. Remove it from the statement."	FAIL	hg_injection_lint.py:1422 (1432)
text_time_format	A Linear text date column is not exactly YYYY-MM-DDTHH:MM:SSZ (or YYYY-MM-DD for date columns), or the value goes through a timestamp cast or now().	"%s.%s is a text column: the value is stored exactly as written, and the agent run fails to load the service unless it is written as %s, the base-data format (no space, no +00 / +00:00, no milliseconds, no casts or now())."	FAIL	hg_injection_lint.py:1459 (1485)
missing_required	An INSERT leaves out, or sets NULL in, a column that is NOT NULL with no default and is not generated in the schema snapshot.	"The INSERT %s %s.%s, which is NOT NULL with no default in the platform database. The platform rejects it ("null value in column %s violates not-null constraint"). Give it a value in the base-data shape%s." (adds " ('[]' for a new issue)" for state_history_json)	FAIL	hg_injection_lint.py:1493 (1509)
json_shape	A *_json column is not valid JSON, or has the wrong shape (object vs list) per the schema's "json" field. Builder expressions are reported as INFO instead.	"%s.%s %s; it must be %s, the base-data shape. The database accepts the text, but the agent run then fails to snapshot the service ("export-snapshot stream failed")."	FAIL	hg_injection_lint.py:1532 (1566)
unparsed	A statement or value the lint could not evaluate (expressions, unavailable base bytes).	the reason text, e.g. "time expression not evaluated: …"	INFO	hg_injection_lint.py:1610 (1616)
hg_preflight.py. This is an input inventory, not a grader. It flags a structural issue whenever a required file is not PRESENT.

name	condition in plain words	message it prints	severity	file:line
artifact status	A required input file is MISSING, NOT_A_FILE, EMPTY, EMPTY_JSON, an UNFILLED_TEMPLATE (byte-identical to the template), INVALID_CONTENT (bad UTF-8, duplicate JSON key, NaN constant) or UNREADABLE.	": "	structural issue (exit 1)	hg_preflight.py:71–102, 171–173
rubric not array	09_Rubrics.json is not a non-empty JSON array.	"Rubrics must be a non-empty JSON array."	INVALID_SCHEMA	hg_preflight.py:107
rubric row type	A rubric row is not an object.	"R{n}: expected an object."	INVALID_SCHEMA	hg_preflight.py:112
rubric keys	A row's keys are not exactly title, category, weight, justification, evidence.	"R{n}: expected exactly category, evidence, justification, title, weight."	INVALID_SCHEMA	hg_preflight.py:114–115
rubric blank field	title, category, justification or evidence is not a non-blank string.	"R{n}: {field} must be a non-blank string."	INVALID_SCHEMA	hg_preflight.py:116–118
rubric category	The category, trimmed and lower-cased, is not outcome or process.	"R{n}: category must be Outcome or Process (any letter case)."	INVALID_SCHEMA	hg_preflight.py:119–121
rubric weight	The weight is not the integer 1, 3 or 5.	"R{n}: weight must be the integer 1, 3, or 5."	INVALID_SCHEMA	hg_preflight.py:122–124
batch / trajectory	Unrecognized or duplicate run filenames; a trajectory that is not an object or array; a missing hardness run.	"…: unrecognized run filename; mapping needed." / "Run %d: duplicate exports …" / "Trajectory JSON must be an object or array." / "Hardness trajectory (…): …"	structural issue	hg_preflight.py:128–154, 228–231
hg_rubric_lint.py (one JSON finding per hit: row, field, check, severity, text)

name	condition in plain words	message it prints (text)	severity	file:line
vague_exemplar	"such as", "e.g." or "for example" in title, justification or evidence.	the matched phrase	Moderate	hg_rubric_lint.py:65
markdown_artifact	A markdown link/mailto, or backslash-escaped punctuation, in any of those fields.	the match	repair	:68
schema (blank)	Blank title, justification or evidence.	"blank field"	gate	:71
tool_name	An exact catalog tool name, or an mcp__ name, in the title.	the tool name(s) or "mcp__"	Major	:74
schema (weight)	Weight is not 1, 3 or 5.	the weight	gate	:76
schema (category)	The category, trimmed and lower-cased, is not outcome or process. Letter case doesn't matter (comment at :77).	the category	gate	:78
whitespace	Leading, trailing or doubled spaces in the title.	"extra spaces"	repair	:80
prohibition_title	The title starts "The Agent does not / never / avoids …".	first 60 characters of the title	check	:82
disguised_negative	"leaves … as found / as is / unchanged / untouched / open / off" or "keeps … off" in the title.	the match	check	:85
format_lock	A length, line, sentence or section count in the title.	the match	check	:87
anon_token	An anonymized placeholder such as [PERSON_NAME_…] in any field.	the token	check	:90
evidence_no_record	The evidence names no record: no ticket key, snake_case id, long hex, path, file, email, #channel, Slack ts, "SQL L…" or "line N".	first 60 characters of the evidence	check	:92
===== FILE: run_lines.md =====
Evals/.md and Evals/references/.json only. The JSON hits (package_validation.json:152, 891, 1979, 2079, 4361, 4363; prompt_rubric_release.json:68, 98, 100) are file-path lists, not run instructions.

0_Injection_Quality_Eval.md:106: - [ ] Run `python3 Evals/tools/hg_injection_lint.py`; resolve every flag.
0_Injection_Quality_Eval.md:227: … `hg_injection_lint.py` reads the saved date.
EXECUTION.md:120: Run `python3 Evals/tools/hg_injection_lint.py` once per saved SQL version before
README.md:27: search. Injection: run `tools/hg_injection_lint.py` (future-dated records, ID
WORKFLOW.md:50:    `python3 Evals/tools/hg_preflight.py "<task>" --stage <stage> --format json`.
1A_Hardness_Eval.md:63: python3 Evals/tools/hg_preflight.py "<task>" --stage hardness --trajectory "<run.json>" --format json
1B_Haiku_Prediction_Eval.md:62: python3 Evals/tools/hg_preflight.py "<task>" --stage hardness --trajectory "<run.json>" --format json
3_Rubrics_Eval.md:50: … Code checks (`hg_rubric_lint.py`) first. …
3_Rubrics_Eval.md:95: - [ ] Code checks: `hg_rubric_lint.py` on the rubric (record every vague_exemplar/tool_name/schema/prohibition hit; resolve every disguised_negative/format_lock/anon_token/evidence_no_record hit)
Two related lines sit outside that scope, under Evals/references/rules/: rubric_flow_v2.md:28 ("Run python3 Evals/tools/hg_rubric_lint.py on the saved rubric.") and rubric_flow_v2.md:134 ("run hg_rubric_lint.py on the candidate").

Every quote above is copied from the files as they are now. Where a line referred to a specific task, I replaced that reference with […]. For your SQL, the rules that apply to Slack are:

leave text_fts out of the column list;
metadata_json must be '{}';
reactions_json, files_json and attachments_json must be valid JSON lists ('[]' when empty);
user_id must be an existing Slack account;
ts, created_at, edited_ts, latest_reply and thread_ts_legacy must be at or before 2025-10-01 07:00 UTC.
Eval 0 itself says nothing specific about reply_count, reply_users_count or thread_ts. The only thread rule is "replies follow parents".