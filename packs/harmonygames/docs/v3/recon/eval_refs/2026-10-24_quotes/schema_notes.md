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
