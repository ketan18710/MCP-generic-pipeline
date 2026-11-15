Eval assistant 4:53 PM
I compared your copy with the current files, rule by rule. Line numbers are in the current 3_Rubrics_Eval.md (757 lines); "old" is the matching line in your copy. Your five rule files all still exist and have all changed (rubric_sampling 112→117 lines, rubric_checks 190→234, rubric_flow_v2 187→333, common_errors 354→376, scoring.json the same length with about 20 lines reworded).

On part 3: I won't copy whole eval files into a file-by-file package. Those files are the instructions the reviewer runs on. I've quoted the exact current wording of every rule you asked about below, and the one new paragraph in rubric_sampling.md in full.

1. Changes that affect how a row is graded
Rule	Line (old → new)	Old	New
Self-containment	15, 38, §2.1 (248→254)	Title only	The title read with the prompt and the other titles; justification, evidence and the data still can't supply a value. A value only the records give must be in the title
Overly broad	33, 390	Moderate	Minor (QC B11); not flagged when the wrong path is very unlikely. "Never repair an overly broad row with a count, format or phrasing; name the value"
Ranking word in a title (primary, main)	40	Moderate	Minor (still Major when only evidence states what's excluded)
Negative criteria	37, §2.9 (383→413)	"does not close" → write "leaves ENG-123 open"	A row an agent passes by doing nothing fails, however it's worded, including "leaves … open / as found" and "keeps X off". Each row records a do_nothing_case. New: an absence inside a required write ("…without presenting X as still open") also fails
Spot checks	43, 515	5 samples + 1 volume row	The same, but separate writes are never sampled unless they all follow one template
Atomicity	§2.2 (277→284–287, 299, 301)	"Fields of one write → one result"	Destination + one fact = one result. Several parts of one reply from different sources (status, citation, next step, link, request) are Major, one row each. Counts over separate writes, several writes in one row, and a write joined to a scope limit are all Major non_atomic
Category	§2.6 (337→354–356), 483	Checked one way	Checked both ways: an Outcome row that only the trajectory can show ("checks / searches X and finds none") is category Moderate
Format counts	362 (new)	—	Line, sentence or length counts only when the prompt states them; "keep it short" grades no count (format_lock)
Searched alternatives	50, 366–372 (new)	—	A row that rejects a correct answer the records support is Major overly_specific, and the alternative must be found by a search that's recorded in the scoring record
Decision forks	49, 401–403 (new)	—	Major masks_decision_fork; the fix goes upstream into the data
Both-fair figures	46, 246 (new)	—	A BOTH_FAIR_FIGURE from the prompt report must be accepted either way
Deliverables and reachable evidence	337–340 (new)	—	A link or attachment row is allowed only if the tools can produce it (Confluence pages have no URL, nothing attaches files). A deciding record that's only in Trash, only in an attachment with no content, or that nothing points to makes the row unobservable (Major). Gmail attachments are readable
Clock and dates	45, 445	2026-02-14 only	The task's own clock (Oct 1 = 2025-10-01 00:00 PT). When PT and UTC fall on different days, a day row must accept both
Oracle Events	62, 151, 476–477	Optional	Required when the task has OEs. Each row maps to OE steps; a row that would fail an agent following the OE exactly is a conflict to settle from the records
Category letter case	7, 230	Exactly Outcome/Process	Any case passes
Non-fail bands	common_errors.md 17–18, 232, 251–259; scoring.json 206	No non-fail band	Minor on 5–10% of rows = 3. Weights: ≤10% of rows one level off and none two levels off = NON-FAIL 4. At most 10% of titles starting "The Agent's …" = 3. Exactly one missing ordering check = 3
Scoring record	11, 603	Format 4	Format 5, which adds a valid_case and a do_nothing_case per row and an oe_cross_check
a. count-bundle-v1 (rubric_flow_v2.md 151–166; eval 37, 287, 416, 428, 474)
Count rows over separate writes or items: never allowed. "The Agent leaves Linear comments on exactly four tickets" and "names exactly two clashes" are Major non_atomic even next to per-item rows. There are only two exceptions:
the one volume row of a spot-check group of template writes;
a single total the prompt asks the agent to report ("states that 23 cards were relabeled"). Before writing that row, you search the records for every item that meets its rule.
Cohort rows over writes ("every issue it opens", "comments on each of …", "every / all" over separate writes): Major non_atomic (eval 287). There's no cohort exception for writes. The cohort and reconciliation rows in rubric_sampling.md and long_horizon.md apply only to table rows and cells.
What a template write is (eval 515; flow "Large N"): every write follows one template, for example "Duplicate of ZOM-###", and differs only by its target. It is "never for comments that carry distinct facts". Writes whose content differs per target get one row each, with no cap.
What the volume row must state: the text says only "one volume row stating the template", alongside at most five exact-value edge samples. Nothing more is defined.
Decoys: grade a decoy through one affirmative row on a reply or report the prompt requires ("The Agent's summary states ZOM-261 needs no follow-up because …"). If no required reply or report can carry it, the decoy gets no row. An extra write then passes, which counts as overly_broad (Minor), and the missing row is not missing_coverage.
b. Weights (§2.12, unchanged word for word)
1: direct lookup or literal check from one source ("sending to an address found in Contacts, even when it is the point of the task").
3: interpretation, calculation, comparison or limited reconciliation, one reasoned outcome ("a 12% variance from one dataset").
5: multi-source reconciliation, deeper reasoning, cross-modal evidence or tracing ("a root cause drawn from Slack, GitHub and the incident record").
The only other wording is in deep_recheck.md R4: "lookup 1, comparison 3, join across sources 5". There are no further definitions beyond these examples. In practice, reconciliation inside one source is 3, and joining or tracing across sources is 5.
The service doesn't change the weight. "Weight the work for that atomic result, never business importance, call count or grader effort." What matters is how many sources the agent has to join.
What did change is the band: rows one level off on 10% or fewer of the rows (none two levels off) is now NON-FAIL 4 instead of a fail.
c. Guard rows ("exactly one email", "only for these items")
Negative Criteria: a standalone guard that an idle agent passes (eval 413). An absence-only acceptance inside a required write also fails, unless the prompt itself forbids that content (eval 415–416).
Major non_atomic (scope_tail): a limit joined to a write ("…and to no other issue", "creating no new issue", "the only ticket it comments on"). With N ≥ 2, "exactly N" over separate writes is count_bundle.
unauthorized:
the limit isn't in the prompt (an expectation the prompt never stated, eval 400);
a row requires naming or classifying an item that a "leave it out / skip / ignore" instruction excludes. This also applies when the instruction is in a message the prompt points to (the v1.1 excludes / conflicting_rows check).
Not covered by any rule: "sends exactly one email" with N = 1. The lint's count_bundle only fires at N ≥ 2. The nearest rule is a write joined to a restriction checked across other tool calls, which is Major. Treat it as risky.
Stale wording to ignore: the lint's scope_tail description still says "use the bare count guard". The eval and the flow file now say no count row.
d. A free-text write the prompt gives no wording for (for example a Slack heads-up)
One row per write, naming the destination and the facts it must state: one row per independent fact, or one row for every field of one record. That row also proves the write was made.
Every other required part gets its own row naming the same destination.
A row that only proves the write, with no fact row, leaves the fact missing_coverage (eval 475).
"Accept every valid rendering."
No line or length count unless the prompt states one (format_lock).
A status accepts the plain-word state ("still open").
Locking a heading, format, channel or wording the records don't settle is overly_specific.
common_errors.md 137: "Wording can differ."
Nothing grades tone or exact wording.
e. When a closed set of accepted values masks a fork (eval 49, 401–403; qc_rubric_v10.md 206)
It masks a fork when the accepted values are different end states for one item: a different write, a different state, or write versus no write. Examples are "In Validation or In Progress" and "in both builds, or only partly". It's also a fork when:
a count drops an item because its outcome is open;
a row puts a boundary item that no record settles (cancelled, reverted, duplicate, draft) on one side.
Accepting several values is allowed only for:
a BOTH_FAIR_FIGURE from the prompt report;
a SAME_MATERIAL_RESULT, meaning the same decision, writes and destinations;
different renderings of one value (prefix, case, short SHA, PT/UTC day, plain-word state).
Recording exemptions: these go in fork_exemptions (BOTH_FAIR_FIGURE, SAME_MATERIAL_RESULT or NOT_A_FORK, quoted from the row). A real fork is never exempt.
The fix is upstream: settle the item in the injection data and rerun /prompt. The ledger refuses to mark an "accept both" fix as checked.
2. Linters, helpers and reference files
hg_acceptance_search.py (new, acceptance-search-v1, 2026-11-07, plus v1.1):
What it does: supplies hits() and count_bundle() to the lint, and checks the acceptance_searches entries in the scoring record.
Entry kinds: COUNT, VALUE or DELIVERABLE, the last checked against references/tools/tool_outputs.json.
Results: NONE_FOUND, ACCEPTED, SETTLED_AGAINST, REJECTED or FORK. REJECTED or UNSUPPORTED requires an overly_specific finding; FORK requires masks_decision_fork.
v1.1 additions: raw_user_id (a Slack or GitHub id where the person's name is the natural answer, so the row must accept the name); relative_readings for dates that rest on "yesterday" or "last week"; a forward search for later corrections; and excludes / conflicting_rows.
When it runs: inside the code checks before any reviewer starts, and again on every candidate fix. The scorer refuses a record that's missing these entries.
hg_rubric_lint.py: your copy names only vague_exemplar, tool_name, schema and the prohibition check. I can't tell which of the following already existed in your older lint code, because the code wasn't in your copy. The current lint also runs:
disguised_negative, absence_acceptance and format_lock;
anon_token and evidence_no_record;
bundled_writes, scope_tail and multi_part_write;
trajectory_only_outcome and decision_fork;
count_claim, deliverable_claim, exact_state, placeholder_address, source_claim and count_bundle;
a new --precheck mode.
Other helpers now named: hg_rubric_ledger.py fixcheck, which runs the fix loop (up to 3 rounds, then the row is restructured) and refuses fixes that still trip decision_fork. hg_decision_forks.py holds the list of hedge phrases.
Reference files:
None of yours were dropped.
Newly used: references/tools/tool_outputs.json / .md and references/known_base_issues.md.
Also used, changed 2026-11-07/08, but not in your copy: deep_recheck.md, qc_rubric_v10.md, review_scoring.md and rubric_factual_checks.md.
rubric_checks.md adds reachability, excludes / conflicting_rows, valid_case, do_nothing_case, pt_or_utc_date and the final-reply test.
3. The new paragraph in rubric_sampling.md (lines 17–21, the only change)
Separate writes are not repetitive items. Comments, messages and other writes whose content differs per target each need direct coverage, however many there are; sample them only when every one follows one template (at most five exact-value edge samples plus one volume row stating the template). See the scope checklist in rubric_flow_v2.md (2026-10-23).

None of this grades anything. Your grade comes only from sending /rubric.