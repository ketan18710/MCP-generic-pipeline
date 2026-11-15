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
