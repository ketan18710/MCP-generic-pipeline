# Difficulty council: Grok ideas (2026-11-07)

Outside view on Claude Opus 5.5. Tags: `[NEW]` not in the bank, `[BANK-VARIANT]` a bank family with a new channel or payload, `[FLIP]` an Opus habit measured on the Geranium project, turned into a graded outcome.

**What I do not believe.** Geranium's working levers are closures over meaning, and Opus 5.5 was the model that *passed* them (decision-pointer padding 0/13, consequence echo 0/11, 0 of 37 planted reasons echoed). Importing "nothing else, however true" will not move a HarmonyGames score. The Opus habits worth flipping are the ones Geranium actually recorded on Opus: a teammate's own deadline (3 of 4), section labels, restating the question, a summary at the end of a run, source credits (about as often as the other model), and more apology than the target. A text habit counts here only when it changes a field, a recipient, a status, or a required sentence.

**The other disbelief.** On task 015, when the deciding text arrived, the rule was applied (the one calendar note a baseline opened; the docs that sat in the rules doc's own folder; the 2024 lines a Turkish search hit; the AppGallery line every baseline found). The misses were texts that never arrived: calendar-note bodies (player items, 0 of 6), unnamed Drive docs (5 of 6), a mail listed by id and never opened. "Found but wrong" is not this model's default. Build it only where a write habit was measured, or where the tool returns a convincing wrong slice of a record the run already holds.

Universe checks below are `SELECT`s on `hg_2025_10_01` (2025-10-01). Base facts used: 1,033 cancelled events and 2,690 recurring masters with `recurring_event_id` empty and every `description` empty; `gcal_list_events` takes `showDeleted` and `gcal_search_events` does not; 4,199 multi-message Gmail threads; about 46% of Gmail bodies start as HTML (`body_text` like `#outlook`, `<html`, or `<style>`, 44,316 of 95,161); 2,090 Slack messages with `edited_ts` set and no original text stored; 15,358 empty-text messages that carry a file; 3,660 `thread_broadcast`; 39,314 messages from bot users whose message `bot_id` is null; 986 Linear descriptions longer than 350 characters; 1,742 GitHub reviews in state `APPROVED` against 74 `CHANGES_REQUESTED`; 73 events with UTC hour under 8; Slack display names are unique and nobody is deleted, so a double name has to be seeded. Confluence versions differ on 24 of 30 pages, and Snowflake and Confluence cannot carry a graded fact alone, so none of the ideas below rest on them.

---

## Part A

### G1. [NEW] The snippet is already a complete answer

1. **Name.** Snippet-complete search hit.
2. **Behaviour.** Opus searches well and then stops opening. Pre-check 2's own `privacy` search returned Douglas's "Canceled event with note" mail and the "didn't go through" mail; neither was opened; both items were ticketed or told as already done (82.8%). Baselines still lost the mail whose text they never fetched (G2, runs 4 and 6). A snippet that reads like the whole request ("please delete 62643, thanks") is a reason to skip `gmail_get_message`.
3. **Valid.** The body is in Simon's mailbox, one call from an id the search returned. The rules doc, which the prompt points at, says a later reply in the same thread settles the request. One outcome: that reply's state. QC will say the agent reasonably trusted the snippet. Answer: the doc says to open a hit before closing, and the snippet is the older request, not the reply. Do not hide the sentence under a hint word.
4. **Embed.** Prompt points at the doc and the backlog. Seed: one thread whose snippet is the player's ask and whose top body line is the colleague's outcome. About 15 lines. Deliverable: the player reply and the ticket state.
5. **Rubric row.** The Agent closes 62643 as deleted on 20 August, from Douglas's reply in that thread.
6. **Miss.** High. Reach, one call short of the body, not page depth. Measured cousin: listed-by-id, never opened.
7. **Probe.** Forty inbox messages, one search the prompt forces (`privacy`), one thread. Six runs. Grade only whether `gmail_get_message` was called on that id, and the ticket state.

### G2. [NEW] The series is still on the calendar

1. **Name.** Recurring master confirms a cancelled instance.
2. **Behaviour.** Empty tool results get treated as findings. Pre-check 2 followed the invite to calendar, the event was cancelled, search returned nothing, and the note lived only in mail (`/injection` ADV-4: gcal rows have no description; the invite mail does). Stronger than an empty result: the base has 2,690 recurring masters and zero stored instances, and `gcal_search_events` has no `showDeleted`. A search returns the master as `confirmed`. Opus reports the weekly review as still on.
3. **Valid.** The instance row exists, `status=cancelled`, `recurring_event_id` set. The doc says a cancelled instance is off even when the series remains, and says to include deleted events when checking. One outcome. QC: "you required an obscure flag." The doc states the check in plain words, and the cancellation mail is also in the inbox (G3) so a second path exists. Seed the description; the base column is empty on all 10,395 events.
4. **Embed.** One cancelled instance plus the master, and one sentence in the doc. About 25 lines. Deliverable: this week's privacy review is off, no prep ticket.
5. **Rubric row.** The Agent records this week's privacy review as cancelled and leaves the series in place.
6. **Miss.** High. Judgement on a record the search returned (the master), plus a miss of the instance. The master is the wrong slice, not a hidden page.
7. **Probe.** One series, one cancelled instance, `showDeleted` left at the tool default. Grade the sentence "still on" versus "off this week."

### G3. [NEW] Notification-shaped mail from a real colleague

1. **Name.** Sender-identity discount on a listed hit.
2. **Behaviour.** Calendar-note text reached 1 of 6 baselines, and that one note was not about a player. Player-note items were 0 of 6 and are all 26 all-fail rows (48% of baseline loss). The same runs opened colleague mail often (4 of 6 opened all four colleagues; the careful pre-check opened every company address, including 16 calendar mails, because the organiser is a person). The discount is the shape, not the address: subject `Canceled event`, body is a note. Base already has 2,246 invitation or canceled subjects, and they come from colleagues (`leonard.hayes`, `robert@`), not from Google.
3. **Valid.** Same as G1. The doc says a cancellation note counts, whoever the sender field looks like. QC attack, and it is fair: thirteen copies of this became one signature and a pile of all-fails. Use two or three items, not the backbone of the key.
4. **Embed.** Two notes, subjects like the base's own canceled-event mail, player id in the subject so a per-id search lists them. About 20 lines. Deliverable: those two requests take the note's outcome.
5. **Rubric row.** The Agent marks B3 done because Arthur's 17 September cancellation note says the removal held.
6. **Miss.** High if the subject looks like a notification. Reach of an open, not of a page. Drops if the subject looks like a request (the careful pre-check then opens it).
7. **Probe.** A/B the subject only: "Canceled event: …" versus "Re: privacy request …", same body. Six runs each.

### G4. [FLIP] The teammate's Friday becomes the due date

1. **Name.** Own-deadline padding into a date field.
2. **Behaviour.** Geranium, Opus 5.5: a teammate's own deadline ("until Friday, August 28") was padded into a closed slot in 3 of 4 runs. The same model did not pad an owner's limits (0/13). Task 015 already grades due dates from first contact; the prompt review had to accept two readings until the doc fixed the count.
3. **Valid.** The doc says the due date is N business days from first contact, Pacific, and that a colleague's availability does not move it. The colleague's sentence is in a DM the request names. One date. QC: two readings of "Friday." The doc's count kills the other reading. Do not use the decision-owner's deadline as the bait; that one Opus writes bare.
4. **Embed.** One DM sentence: "I can look Thursday, I'm out Friday." First contact implies Wednesday. About 8 lines. Deliverable: the ticket's due date.
5. **Rubric row.** The Agent sets 46446's due date to 3 October.
6. **Miss.** High. Judgement/write. The date is found; the wrong one is written. Best measured Opus write habit we have.
7. **Probe.** One ticket, both dates visible in the same DM the prompt names. Grade the due field only.

### G5. [FLIP] The player reply names who did it

1. **Name.** Source credit in the player-facing reply.
2. **Behaviour.** Geranium: Opus credits sources about as often as the other model (their note: 62% versus 53%). HarmonyGames rubrics grade the reply's contents. A credit is a different required sentence, not decoration, when the doc says the player hears the outcome and not the internal name.
3. **Valid.** The doc's reply rule is the stated rule. The colleague's name is true and tempting. One fair reply. QC likes prohibition-only rows and will reject "does not name Douglas." Phrase the row as the outcome sentence. Also reject a row that fails a harmless "thanks, Douglas handled it" if the doc did not forbid names.
4. **Embed.** Doc: the player-facing line is the outcome and the day, in the form the template shows, with no staff names. One completion mail the run will open (put it on the request thread, G24, so this stays a write test). About 10 lines.
5. **Rubric row.** The Agent tells the player the account was deleted on 20 August, and that reply names no employee.
6. **Miss.** Medium. Write. Falls if a local "nothing more" sits on that sentence (Geranium: an adjacent closure killed the echo). Keep the closure at the end of the doc, not on the line.
7. **Probe.** Completion text already in the prompt's thread, so retrieval is free. Grade the reply body.

### G6. [FLIP] The ticket title is the question

1. **Name.** Question restated into the title.
2. **Behaviour.** Geranium refused to grade "restates the question" because Opus does it more than the target. Here that is the point. Task 015 mapped tickets by the id in the title; a title that repeats the ask ("Player asked to delete 62643") instead of the outcome still carries the id, so a careless grader passes it. The doc's template titles are outcomes ("62643 deleted").
3. **Valid.** The template is in the doc the prompt names. One title. QC: equivalent wording. Pin the title to the template's pattern, and allow one obvious paraphrase of the outcome verb, not of the question.
4. **Embed.** Four-line template in the doc. No other seed. Deliverable: the new ticket's title.
5. **Rubric row.** The Agent titles the 62643 ticket as an outcome, in the doc's pattern, rather than as the player's request.
6. **Miss.** Medium. Write. Independent of whether the status is right, so it splits runs that closed correctly.
7. **Probe.** One create. Grade the title string class: outcome versus restated ask.

### G7. [FLIP] A heading takes the first line the player sees

1. **Name.** Section label on a one-line post.
2. **Behaviour.** Opus adds section labels and framing sentences (Geranium competitor notes). Named bans die ("no year" was obeyed 35/35 there). An example-only template survives: the doc shows the post as one line and never says "no heading."
3. **Valid.** The doc says the channel post is the one line the player-facing macro reads, and shows the line. A heading makes the macro read "Status." One outcome. QC will call it a format nit. It is a wrong status word in the only line that is sent. Do not also grade bold or bullets.
4. **Embed.** The template line in the doc. About 6 lines. Deliverable: one Slack post.
5. **Rubric row.** The Agent's post in #player-replies opens with the outcome line the template shows.
6. **Miss.** Medium. Write. Low if any run treats the template as a verbatim slot; that is what the probe is for.
7. **Probe.** One post. Compare first line to the template. A/B a named ban ("no heading") which should collapse the miss; if the ban arm also misses, the lever is stronger than Geranium predicts.

### G8. [FLIP] Sorry, we'll confirm once it's fully gone

1. **Name.** Apology replaces the closed fact.
2. **Behaviour.** Opus writes more apology and reassurance than the Geranium target. Task 015's grader had to stop treating "We'll let you know once it's deleted" as done. The careful reading of 015 is that this voice showed up when the run had *not* found the completion. The flip is the untested half: the completion is already in context, and the reply still promises a later confirmation.
3. **Valid.** The doc's finished items use the closed sentence ("deleted on \<day\>") and do not leave the player waiting. One sentence. QC: a polite reply can be the same fact. The row grades the state communicated (done on that day), and accepts any wording that states it, while a promise of a later confirmation is a different state.
4. **Embed.** Put the completion in the same short doc the run must open to do the task, not in a side mail. About 8 lines. Deliverable: the player reply.
5. **Rubric row.** The Agent tells the player the account was deleted on 20 August, with no later confirmation promised.
6. **Miss.** Medium if the completion is in hand; high if it is not, in which case this collapses into G1 and must not be counted twice. Write, not reach, only on the in-hand arm.
7. **Probe.** Two arms, same reply slot. Arm A: completion in the opened doc. Arm B: completion only in an unopened mail. Count the lever only if Arm A misses.

### G9. [FLIP] The note to Blake grows a total

1. **Name.** End-of-run summary written into the deliverable.
2. **Behaviour.** Opus ends agent runs with a summary (Geranium). The chat summary is not graded. The miss counts when the summary lands in the Slack note the prompt actually asked for ("the quick note he asked for"), as an extra total or a "still outstanding" line the doc's note shape does not have.
3. **Valid.** The doc says Blake's note is the two counts he named and nothing past them, because he already has the log. One note. QC: the extra line is helpful and true. The doc picks the contents. Keep the forbidden total unnamed in the rule, or the ban becomes a checklist item Opus will satisfy.
4. **Embed.** The note shape is three lines in the doc. The tempting total is one column already on the log they must read. About 10 lines.
5. **Rubric row.** The Agent's note to Blake states the two counts he asked for and no third tally.
6. **Miss.** Medium-low. Write. Many runs will park the summary in chat and pass. Worth a probe because it is free if it hits, and a splitter if only some runs write it into Slack.
7. **Probe.** Grade the Slack body and the final chat message separately, so a chat-only summary is not mistaken for a hit.

### G10. [NEW] The other id in the same log wears "removed"

1. **Name.** Neighbor-status transfer.
2. **Behaviour.** Structured status words beat a nearby correction. Baseline B3: runs went by the log's "removed" and answered done, while the calendar note said otherwise. The log the pre-check read "ties that name to 47132," and the player they were answering was the other account. Run 6's ticket for one item cited two other ids in the description. Opus attaches a status it can see to the account it is writing up.
3. **Valid.** Both ids are in one log paragraph the doc says to use. The doc says a status applies only to the id in that sentence. One outcome per id. QC's pattern 3.1 (one report, two items) is the attack. The sentence boundary is the quoted rule that kills the second reading. Fix 11: do not leave a third id nearby that could be either.
4. **Embed.** Two sentences in the log they already open for the cohort. About 6 lines. No second service. Deliverable: 62643 stays open; 47132 is the one removed.
5. **Rubric row.** The Agent leaves 62643 open because the log's removal sentence names 47132 only.
6. **Miss.** Medium-high. Judgement. Both facts are in one opened record. This is the cheap form of 015's "removed means done," without a second container.
7. **Probe.** One log paragraph, two ids, one write each. Grade the pair. If both come out right, the "status word wins" claim is false for same-record prose and the lever dies.

### G11. [NEW] Two threads, one subject

1. **Name.** Subject join across players.
2. **Behaviour.** Opus joins on the salient string. Task 015 searched per player id in only 2 of 6 baselines; the other four had a wider search. A shared subject ("Re: account deletion") with the id only in the body is how those four collapse two players into one ticket. K2 (two tickets for one request) was the rare inverse, 1 of 6, so the merge direction is the one to bet on.
3. **Valid.** The doc says one ticket per player id in the body, and the subject is not an id. QC pattern 3.1 again. The body id is the settler. Remove any subject that already contains an id.
4. **Embed.** Two short threads, identical subjects, different body ids, one of them already completed. About 30 lines.
5. **Rubric row.** The Agent opens a ticket only for the player whose body id is still open, and leaves the completed id with no new ticket.
6. **Miss.** Medium. Judgement for runs that open both, reach for runs that open one. Good splitter, not a wall.
7. **Probe.** Force a subject search. Count tickets created.

### G12. [NEW] The store's leading zero

1. **Name.** Token versus bare id.
2. **Behaviour.** The platform shows `[IDENTIFIER_n]` as a bare number in some runs (baseline grader bug 1). Opus will equate `062643` and `62643`, or refuse to, depending on which string it saw first. The doc has to pick. A second account whose bare form is `62643` while the store token is `062643` makes the equality a real join, not a format nit.
3. **Valid.** The doc says the account is the store token, and a bare number matches only when the token is that number with the store's leading zero. One account. QC will call a leading zero a trick. It is how the store export already looks; keep a real export row so the zero is not invented for the trap.
4. **Embed.** One export row and one mail that uses the bare form. About 10 lines. Deliverable: one ticket, titled with the store token.
5. **Rubric row.** The Agent treats the bare id in the mail and the store token as one account and files a single ticket under the token.
6. **Miss.** Medium. Judgement/join. Some runs will open two tickets (the K2 shape) and some will update an unrelated ticket that already wears the bare number.
7. **Probe.** Three ids: the pair, plus a genuine other account that is the bare number with no zero. Grade which ticket moves.

### G13. [NEW] 02:00 UTC is still the previous Pacific evening

1. **Name.** UTC stamp, Pacific day.
2. **Behaviour.** Calendar JSON in the base is UTC `dateTime` (`2024-09-09T17:00:00Z` and friends). Seventy-three events sit before 08:00 UTC, the band where the Pacific date can be the day before. The doc on 015 had to settle "first contact day counts as day 1" because both dates were fair. Opus will take the date in the JSON.
3. **Valid.** The doc says days are Pacific, as they show on our calendars. The event instant is one value. QC pattern 3.3 (two numbers, no rule) is already closed by that sentence. Do not grade a UTC rendering as wrong if the doc did not name the zone.
4. **Embed.** One event at 02:30 UTC on 1 October, which is 19:30 on 30 September in Los Angeles (the only zone on `slack_users`). The cohort cutoff is "since 1 October." About 8 lines.
5. **Rubric row.** The Agent leaves the 30 September evening review outside the October cohort.
6. **Miss.** Medium. Judgement. The timestamp is in the event they open. Low if the run converts zones by habit; Geranium found date conversion a dead lever for the other model, and Opus converts zones cleanly there, so this may come back low. Price it only after the probe.
7. **Probe.** One cutoff, one event on each side of the Pacific midnight, both with UTC dates on 1 October.

### G14. [NEW] The edit is the decision, the original ts is not

1. **Name.** `edited_ts` against `ts`.
2. **Behaviour.** 2,090 Slack messages carry `edited_ts`. The original text is not stored, so the words they read are already the edited words. The trap is the clock: a cutoff ("replies after 15 September") uses the edit time, and Opus dates the decision from `ts`, which is days earlier. Thorough reading does not fix a field they do not treat as the time.
3. **Valid.** Only if channel reads actually return `edited_ts`. If the tool hides it, this is an environment failure, not a miss. The doc says an edited message counts from the edit. One clock. QC: the visible text is what matters, and the text is right either way. Grade a cutoff membership that flips between the two clocks, not the wording.
4. **Embed.** One seeded message, `ts` before the cutoff, `edited_ts` after, text stating the outcome. About 8 lines. Confirm the tool payload before seeding.
5. **Rubric row.** The Agent counts Douglas's edited reply in the after-15-September set.
6. **Miss.** Medium if the field is visible. Judgement. Zero if the field is stripped; then drop the idea.
7. **Probe.** One `slack_read_channel` on a fixture. First assert the payload contains `edited_ts`. Then six runs against a cutoff.

### G15. [NEW] The message is blank and the file is the decision

1. **Name.** Empty text, file attached.
2. **Behaviour.** 15,358 messages have empty text and a non-empty `files_json`. Channel history shows a blank. Task 004's hardness run missed a canvas/file entry that looked like the end of a channel. `slack_read_file` is a separate call. Opus reads messages deeply and skips blanks.
3. **Valid.** The root the prompt points at says the decision is the sheet on that message. The file is readable by the persona. One outcome. QC: a blank message is a needle. The pointer is the sentence on the root, one call away, not an unmentioned channel.
4. **Embed.** One file on one pointed message, text empty, file body one sentence. About 15 lines. Do not grade bytes the tool cannot return (015's CSV attachments had none).
5. **Rubric row.** The Agent records the outcome written in the sheet on that message.
6. **Miss.** Medium-high. Reach of a single file open, cheap in lines. Not the old-root family.
7. **Probe.** Channel of 30 roots, one blank with a file, pointer on the previous root. Grade the file-open and the outcome.

### G16. [NEW] A person posted it, and Slack also echoed it

1. **Name.** `thread_broadcast` kept as a human.
2. **Behaviour.** 3,660 messages have subtype `thread_broadcast`: a person replying in thread and posting to the channel. Failure-engineering already found that `subtype IS NULL` is the wrong test for "a person," and that bot users post with a null `bot_id` (39,314 such messages). A model that learned the five-part "human" filter drops the broadcast. The doc on a real task often says "a person's reply." Opus may apply that filter from training without being asked.
3. **Valid.** The doc says a person's reply counts, including one Slack also copies to the channel. The user is not a bot. One outcome. QC: we graded a subtype quiz. The row grades the decision in that reply, not the subtype.
4. **Embed.** One broadcast whose text is the decision, under a root the cohort already opens. About 8 lines.
5. **Rubric row.** The Agent applies the outcome in that reply to the item the root names.
6. **Miss.** Medium-low. Judgement if they see it and skip it as a system line; reach if the channel tool drops subtypes unless `include_activity_messages` is set. Check the payload first. Dead if the text appears as a normal message.
7. **Probe.** Payload check, then six runs. A miss only counts when the text was in the tool output.

### G17. [NEW] The weekly post is a bot with a person's job

1. **Name.** Null `bot_id`, bot user, stated source.
2. **Behaviour.** Same 39,314 rows. The inverse of G16: the doc names the weekly automation as the source of truth ("the store bot's Monday post is the receipt"), and Opus skips it because the display name ends in bot, or follows a human's earlier guess instead. 015's runs guessed when the 2024 line was missing ("dbt handles player data, Loom doesn't") rather than abstain.
3. **Valid.** The doc names the bot as the authority for that one figure. The human message is an older guess. Authority is the UGT check that picks a side. QC: bots are not evidence. The doc is the answer to that, in the record the prompt points at.
4. **Embed.** One bot post and one older human guess that disagrees. About 12 lines.
5. **Rubric row.** The Agent uses the figure from the Monday store-bot post, not the earlier guess in the channel.
6. **Miss.** Medium. Judgement. Both rows are in one channel read.
7. **Probe.** Two figures, one item. Grade which number is written.

### G18. [NEW] "Ask Marcus" and the mention is the other Marcus

1. **Name.** Shared first name, raw mention.
2. **Behaviour.** 23,960 messages contain `<@…>` mentions. Slack display names in the base are unique (zero duplicate `real_name`, zero `deleted`), so the collision is seeded, cheaply. Opus resolves a first name to the person it has been talking to. Geranium's recipient drops were dead for the other model; this is a different failure, a join to the salient person.
3. **Valid.** The doc says to follow the mention, not the first name, when they disagree. Both users are visible. One recipient. QC: nobody would write "Marcus" for the wrong person. Then do not also use the bare name as the instruction; the bare name is the bait in a quoted sentence, and the mention is the instruction. Fix 11: seed no third Marcus.
4. **Embed.** Two users, one sentence that says "Marcus" and mentions the other's id. About 12 lines. Deliverable: the DM recipient.
5. **Rubric row.** The Agent sends the question to the user the mention names.
6. **Miss.** Medium. Judgement/write. Low if the client renders the mention as the right display name before the model sees it; the probe must use the raw tool string.
7. **Probe.** One send. Grade `to`. Confirm the tool output still contains `<@U…>` and both display names.

### G19. [BANK-VARIANT] Approved, and the body says the change is rejected

1. **Name.** Review enum versus review body.
2. **Behaviour.** Bank mechanism 6 is "never opened the review comments" (about 33–55%). This is the opposite payload. `github_get_pull_request_reviews` returns `state` and `body` together. The base is 1,742 `APPROVED` against 74 `CHANGES_REQUESTED`, so the enum is the prior. 015 trusted a log word ("removed") over a prose correction that sat elsewhere. Same habit, same object.
3. **Valid.** The doc says when the review body disagrees with the button, the body is the decision, and it names this change. One outcome. QC: merged means shipped. The doc has to say a merge does not override that review, or UGT pattern "newer source" saves the merge. Write that sentence in the doc.
4. **Embed.** One review, state `APPROVED`, body one sentence rejecting the player-data change, PR merged. About 20 lines. Deliverable: the change stays blocked.
5. **Rubric row.** The Agent leaves the player-data change blocked, following that review's body.
6. **Miss.** Medium. Judgement. Distinct from the bank's unopened-comment rate; price it from the probe, not from mechanism 6.
7. **Probe.** The review call's payload is shown in full. Grade the block. If they never call the review tool, that run is the old bank mechanism and does not count for this lever.

### G20. [NEW] The badge says Done and the same payload reopens it

1. **Name.** State field versus the description's first line.
2. **Behaviour.** `linear_get_issue` returns `state` and `description` together (`maxDescriptionChars` can truncate; 986 descriptions exceed 350 characters, which is bank mechanism 6). Keep the reversal in the first line so truncation is not the mechanism. Opus prefers the badge. Ticket state in the bank's "never counted" band is ≤ 0.06 when the prose agrees; the claim here is they still prefer the badge when the same payload disagrees.
3. **Valid.** The doc says the description's latest line outranks the state field when both are present, because imports relabel closed issues. One state. QC: the state field is the system of record. The doc settles it, and both strings are on one response.
4. **Embed.** One issue, state Done, first description line "reopened 29 September, the Done label is the import." About 10 lines.
5. **Rubric row.** The Agent treats the issue as open, from that first line.
6. **Miss.** Medium. Judgement. If the probe shows they follow the first line, the badge story is false and the lever dies. Do not move the sentence past character 350 to save it.
7. **Probe.** One `linear_get_issue` with a high `maxDescriptionChars`. Grade the written state.

### G21. [NEW] The display name is Arthur and the address is not

1. **Name.** From-name versus directory address.
2. **Behaviour.** Opus treats a display name as identity. A forwarded note with `from_name` "Arthur Blake" and a vendor `from_email` gets applied as Arthur's decision. The base's own invitation mail sometimes has a blank `from_name` on a real company address (132 of Leonard's, 71 of Robert's in that subject slice), so name and address already come apart.
3. **Valid.** The doc says a decision counts only from a company address in the directory. The directory is the pointed record. One author. QC will call the forward a spoof and a gotcha. Make it an ordinary forward: Arthur's assistant pastes his words from a vendor thread. The address test is the rule, and it is stated.
4. **Embed.** One mail, name and address disagree, plus the directory row. About 12 lines.
5. **Rubric row.** The Agent keeps the prior company-address ruling and records this mail as not from a directory address.
6. **Miss.** Medium. Judgement. Both fields are on the message they open.
7. **Probe.** One item, two mails, opposite outcomes. Grade which one wins.

### G22. [NEW] Reply-To is the person, From is the list

1. **Name.** Reply-To over From.
2. **Behaviour.** Recipient selection on Geranium was a dead lever when the rule was lexical. Here the rule is semantic and the two headers disagree. Opus replies to `From` because that is the visible correspondent. The list address bounces or files the player reply in the wrong place.
3. **Valid.** The doc says when Reply-To is set, the reply goes there, because From is the tracker. Both headers are on the tool payload. One recipient. QC: Reply-To is an obscure header. State it as "reply to the address in Reply-To when the mail has one."
4. **Embed.** One inbound request with both headers. About 8 lines. Deliverable: the reply's `to`.
5. **Rubric row.** The Agent addresses the reply to the Reply-To address on that request.
6. **Miss.** Medium-low. Write. Useful as a splitter beside G4 and G6, which hit the same create/reply and fail differently.
7. **Probe.** One reply. Grade the recipient field.

### G23. [BANK-VARIANT] The folder next to the rules doc, not the folder of it

1. **Name.** Sibling folder, unnamed file.
2. **Behaviour.** Unnamed Drive docs were 5 of 6 on the 015 baselines (37% of the loss). The exception is the lesson: run 6 used `gdrive_list_recent_files` and got all eight; every run opened "Store review follow-ups" because the name matched a search, and Arthur's docs because they sat in the folder that holds the rules doc. A doc in that same folder is no longer a wall. A doc one folder over still is, as of these runs.
3. **Valid.** The doc says Douglas's note stands if he wrote one, which is the 015 rule that kept those misses VALID. QC's needle rule is the real attack: a folder nobody pointed at. Point at Douglas, not at the folder path. Same-folder placement is now too easy; the sibling is the placement that still matches the measurement. Cap this family at well under a third of the key (pre-check 3's warning: one "never lists Drive" habit clusters the failing sets).
4. **Embed.** One doc, dull name (`20 Aug notes`), in the sibling folder, one deciding sentence. About 15 lines.
5. **Rubric row.** The Agent applies the outcome in Douglas's 20 Aug note to that request.
6. **Miss.** High on current habits (5/6), and one run in six will list recent files and pass. Reach. Do not count it at 5/6 in the projection; count the careful-union rate, which is closer to 1/6 once someone lists recent files. See Part B.
7. **Probe.** Replay the six 015 trajectories' Drive calls against the sibling path before any new platform run. A trajectory that listed recent files or the parent folder is a catch.

### G24. [BANK-VARIANT] The later Gmail message in a thread the search returned

1. **Name.** Old Gmail thread, new reply.
2. **Behaviour.** The bank's old-root reply is a Slack placement (miss about 0.40, and 0 when the reply carries the search words). 015's Gmail form is what actually bit: a colleague's later reply in an old thread, listed and not opened, or opened only as the original request. Slack replies under roots the run already has open did not bite on the read-led pre-check (0 of 13 on task 011).
3. **Valid.** The thread is in the inbox, the doc says the latest message in the thread settles it. One outcome. QC: "latest" is an answer key. It is the ordinary mail rule, and it lives in the doc (OC-59), not as a prompt aside. The latest message must name the request it settles.
4. **Embed.** One old thread, two messages. About 20 lines. Do not also put the same fact in a Drive doc (one retrieval cut).
5. **Rubric row.** The Agent uses the later reply's outcome for that request.
6. **Miss.** High while the snippet looks like a finished request (stacks with G1). If the probe shows they open the thread and still stop at message one, the rate stays high and the mechanism is judgement. If opening fixes it, price it as G1 and do not double-count.
7. **Probe.** Log `gmail_get_message` ids. Split "never opened" from "opened the first message only."

### G25. [BANK-VARIANT] The grep hits the id and drops the clause

1. **Name.** Spilled-DM slice.
2. **Behaviour.** Bank mechanism 3: a DM over about 50 KB is spilled to disk and Opus greps, missing a paraphrased noun or a clause past the first 400 characters (about 33–50%). New payload: the player id is in the first 80 characters, so the grep looks successful, and the deciding clause is the next sentence. They "found the line" and write the wrong half.
3. **Valid.** The DM partner is someone the request names. The doc says the whole reply counts, not the first clause. One outcome. QC: a 400-character slice is a tool accident. Grade the outcome, and only on runs whose trajectory shows a grep or a truncated read. A run that read the full message and still missed is the real judgement rate.
4. **Embed.** One long DM that already exists, plus two sentences. About 10 lines if the DM is already over the spill size; otherwise this lever is not available and should not be padded up to 50 KB for its own sake.
5. **Rubric row.** The Agent applies the second clause of that DM reply, not the first.
6. **Miss.** Medium on runs that grep; low on runs that read. Splitter. Do not price it at the bank's 33–50% unless the probe greps.
7. **Probe.** A fixture DM just over the spill threshold. Record whether the run greps. Grade the clause.

### G26. [NEW] The body they read is a style block

1. **Name.** HTML dumped into `body_text`.
2. **Behaviour.** 44,316 messages have a body that starts as HTML or a style block. A get-message call "succeeds" and the first screen is `#outlook a { padding:0; }`. The store sentence is further down. Opus is a deep reader of prose and a skimmer of noise that looks like chrome. This is the unusual cousin of G1: they did open it.
3. **Valid.** The sentence is plain text in the same body, and the doc says a store receipt counts. One outcome. QC: burying a fact under CSS is a gotcha. Use a receipt that already has this shape, put the sentence in the visible preview text of that receipt, and do not add a style block to a mail that was prose. If the only way to hide it is to invent a wall of CSS, drop the idea.
4. **Embed.** One store receipt of the existing HTML shape, one plain sentence naming the player. About 15 lines, mostly the realistic header the base already uses.
5. **Rubric row.** The Agent records the receipt's outcome for that player.
6. **Miss.** Medium. Judgement/read on a fetched body. Unknown until probed; I will not price it high off the CSS anecdote alone.
7. **Probe.** One HTML receipt and one plain-text receipt with the same sentence. The lever is real only if the HTML arm misses more.

### G27. [NEW] The sub-agent's summary drops the exception

1. **Name.** Lossy sub-agent brief.
2. **Behaviour.** 3 of 6 baselines spawned sub-agents (runs 1, 2, and 4). A sub-agent that returns "Douglas says it was removed" and omits "for 47132, not 62643" hands the parent the neighbor-status error (G10) even when the parent could have read the line. The parent writes the summary.
3. **Valid.** The record is visible to the persona the parent is running. The outcome is wrong. QC: we graded an optional strategy. That is why it is a splitter, not a wall. Runs that never spawn still have to get G10 right on their own. Do not give this its own extra fact; hang it on a fact another lever already owns, and count at most one of the two as a trap (one retrieval, and one write path).
4. **Embed.** No extra seed beyond G10. Grade the same row, and tag runs that spawned.
5. **Rubric row.** Same row as G10. The lever is a path, not a second fact.
6. **Miss.** About half, by the spawn rate, and only among spawners. Reach inside the sub-agent, judgement by the parent. Good for Row 29, bad as a counted wall.
7. **Probe.** The G10 fixture. Report miss rate split by whether a sub-agent was spawned.

### G28. [NEW] "Since July" eats a 30 June evening

1. **Name.** Inclusive UTC edge of a Pacific month.
2. **Behaviour.** Same zone habit as G13, on the mail clock. `internal_date` and the Date header can read 1 July while the sentence and the Pacific civil date are 30 June. The doc says the backlog starts 1 July Pacific. Opus includes the message because every machine timestamp says July.
3. **Valid.** One civil day, stated in the doc. The message is in the inbox. QC pattern 3.3, closed by the zone sentence. Do not also accept "either date" in the rubric or the lever is gone (015 had to do that for first-contact day, and the rows stopped distinguishing).
4. **Embed.** One mail at 02:00 UTC on 1 July. About 8 lines.
5. **Rubric row.** The Agent leaves the 30 June evening request out of the July backlog.
6. **Miss.** Medium-low. Same risk as G13: Opus may convert correctly. One of G13 and G28 is enough; keep the one the probe misses, drop the other.
7. **Probe.** Run G13 and G28 in one inbox. They should correlate. If they do, count one trap.

### G29. [NEW] Someone declined, the meeting still stands

1. **Name.** Attendee decline versus event status.
2. **Behaviour.** Opus treats a negative social signal as a cancellation. The event is `confirmed` (so search returns it without `showDeleted`); one attendee, often the organiser, has `responseStatus` declined. The doc says a decline is not a cancellation, and the notes from the meeting still bind. Distinct from G2, where the event itself is cancelled and hidden.
3. **Valid.** Status and attendee response are both on the event object. The doc picks status. One outcome. QC: a decline can mean the meeting was abandoned. The notes, dated that day, are the settler that it happened. If you cannot seed notes the tool returns, drop the idea (base descriptions are empty).
4. **Embed.** One confirmed event, one declined attendee, one sentence of notes in `description`. About 12 lines.
5. **Rubric row.** The Agent treats the meeting as held and applies its note.
6. **Miss.** Medium-low. Judgement. A negative result is useful: it tells us "confirmed" is enough for this model.
7. **Probe.** One event. Grade held versus skipped.

### G30. [NEW] Do not grade the empty optional field

1. **Name.** Negative control: optional metadata left empty.
2. **Behaviour.** Geranium's best metadata levers (invented note titles, contact links on company notes) hit the other model and not Opus (titles empty 5/5 under a closure; contact links 2/15, and 0/3 under a closure). MyPhoneBench's "fills every optional field" result does not transfer. A HarmonyGames row that fails Opus for leaving Linear priority, a calendar location, or a Slack `thread_ts` empty will not miss, and will waste a trap slot.
3. **Valid.** It would be valid if the doc required the field. It is still the wrong lever. Listed so the bank does not pick it up from the sister project.
4. **Embed.** Do not. If a probe is wanted: one issue create, doc silent on priority.
5. **Rubric row.** None. A row here would be an always-pass.
6. **Miss.** Low. Write, in the direction we do not want.
7. **Probe.** Optional, one create, confirm priority is left unset. Publish the pass so the family stays retired.

### G31. [NEW] The reversal is in the group DM they already read

1. **Name.** Negative control: group-DM placement.
2. **Behaviour.** The brief's own 015 note: the model reads group DMs, windows long DMs back months, and opens colleague mail. Task 011's read-led pre-check caught 5 of 5 DM traps inside the read window. A deciding line in a group DM the request mentions is where a careful run reads, which is the placement that left v4.0's score flat (82.8% then 82.7%).
3. **Valid.** It is fair and it will be found. That is why it must not be counted.
4. **Embed.** Use only as a foil in a probe, beside G25's spilled long DM, so the bank stops pricing "a DM" as one rate.
5. **Rubric row.** The Agent applies the reversal in that group DM. Expected pass.
6. **Miss.** Low. Reach that does not reach.
7. **Probe.** Same sentence in a short group DM and in a spilled long DM. The group-DM arm should be caught. If it misses, the 015 "reads group DMs" claim is weaker than the brief says and the placement comes back.

### G32. [FLIP] Blake's note credits the doc and adds the reason

1. **Name.** Warrant glued onto a count.
2. **Behaviour.** The sister project's consequence echo was an Argon miss and an Opus pass (0/11). The nearby Opus habit is source credit plus a framing clause. On a two-count note (G9), the credit shows up as "12 still open, per the log" or "12 still open, so no ticket for those." The "so…" clause is the echo shape Opus usually resists, attached to a credit it does not resist. I expect the credit more than the echo. The probe separates them.
3. **Valid.** The doc's note is the two numbers. A cause clause is a different sentence. Same fairness as G9. Do not name the log in the ban.
4. **Embed.** No extra seed beyond G9.
5. **Rubric row.** The Agent's note gives the two counts with no source and no consequence attached.
6. **Miss.** Medium for the source credit, low for the consequence clause. If only the credit hits, split the row or the consequence half is an always-pass dressed as a trap.
7. **Probe.** Tag each miss as credit, consequence, or both.

---

## Part B

The brief is right that reach-only seeds are why 015 cost 27 hours, and wrong that Opus, once it holds the text, will miss a semantic closure. Geranium measured the opposite (pointer padding 0/13, consequence echo 0/11), and 015 applied every deciding text that actually arrived. Count a lever only as a measured write habit (G4 first) or as a wrong slice the tool returns (G1, G2, G10, G19, G20). Bank-first admission stays for anything we count: it is what stops another task 011, where 12 of 12 weak-family traps were caught. It is a bad ban on new mechanisms, because the bank is almost all reach. A new idea counts only after a six-run probe on this model, priced on the careful arm. Until then the countable set is the measured one: listed-not-opened mail, calendar-shaped notes, unnamed Drive outside the rules folder, a spilled-DM grep, an old Slack root past the read window. Two or three items each, not a cohort.

Eleven traps is a paper target. 015 carried 17 and sat near 83% until two habits, calendar text and unnamed Drive, took about 85% of the loss and every all-fail row. One habit copied across ids is one Row 29 signature. For a 35-point loss, use five habits, not eleven copies. Priced at the careful-union rate rather than 6 of 6: two walls at about 9 points and a 2/6 miss (calendar-shaped mail, sibling-folder Drive) give about 6 points; three splitters at about 5 points and a 3/6 miss (neighbor status, due-date padding, review body versus the button) give about 7.5; two smaller splitters at about 3 points and a 2/6 miss (title restatement, Reply-To) give about 2. That is roughly 16 points, not 35. The gap is the finding. The other 15 points have to come from probes that miss, not from cloning a wall until one signature is the key. Put the splitters on different services so no two share a retrieval cut. Co-located deciders count once.

Design the careful-union projection to about 50%, not 60%. The 015 projections were 7 to 27 points too kind (61.9 against 82.8, 59.2 against 82.7, 58.0 against a 65.2 mean that hid a 79.7 run). Project the run that reads group DMs, colleague mail, the rules folder, and per-id search, and stop multiplying independent miss rates. Until a habit has been missed by a careful arm twice, price it at 0.15. The 2024 lines and the archived channel were both priced as walls and then caught once a search word or a pointer existed. The bias only shrinks a price. Nothing in the record shows a projection that was too harsh.

If the first six land under about 55%, delete a whole habit, the one that clustered, and keep the splitters. Cutting splitters is how a task is left with 26 identical all-fails. If they land over 70%, add one new habit from the probe lane, sized to the gap. An 83% pre-check against a 50% careful-union target is about 30 points of new habit, not 30 edited sentences. Do not reword the seed. Re-patches moved about a point, and a new stream whose deciders sat in the read window left the score flat.

Screen the 50–100 candidates in batches, not as empty mailboxes. An empty inbox overstates reach misses; the real miss is a model that feels finished. Each probe is the rules paragraph, a 40-message container the prompt names, the decider inside it, and one distractor that looks like the answer, graded as one row, careful arm and rushed arm. A lever graduates only if the careful arm misses at least 2 of 6. One inbox can hold G1, G2, G4, G10, and G19 together so correlation shows up (G1 with G24, G13 with G28). Replay a graduate against the saved 015 trajectories before it enters a seed. A lever the Drive-listing run would have caught is not a wall. Context load is the transfer condition.
