# Difficulty council: ideas from the target model (Claude Opus 5.5)

Written by Claude Opus 5.5 about its own habits. This is design only; nothing was run. Every number comes from a saved
trajectory, a verdict file or a read-only query on `hg_2025_10_01`, and the source is named where it is used. Most of
the run evidence is the six final task 015 baselines on seed `48428b96` (`task/evidence/runs/baselines_48428b96/run_1..6`),
plus the pre-check verdicts and task 014's baselines (`task/evidence/runs/t014_baselines/analysis.md`).

Tags: **[NEW]** is not in the bank; **[BANK-VARIANT]** is a bank family with a genuinely new channel or payload; **[FLIP]** is
an Opus habit recorded in the Geranium project, turned into a lever.

## How I actually work through these tasks

This is what the trajectories show, checked against my own sense of what I do.

- **Order of work.** I read the request and the rules doc, then the whole item set, then the context the doc points to,
  and only then write. Run 6 said it outright: "I've read all 81 privacy@ threads ... Now pulling the context Blake's doc
  requires." I decide each item when I first read it and write the decision into a one-line note. From run 1: "R61 Aug12
  ... DD copy id44182 -> ticket urgent (simon->Douglas Aug14 unconfirmed)". That note only has slots for the features the
  rules doc names.
- **Delegation.** With 80 or more items I hand the reading to sub-agents that use an extraction schema. Run 1 told them:
  "Skip messages that are Google Calendar notifications but still list them in one line (subject only)." Context still
  overflowed ("Autocompact is thrashing").
- **Read formats.** I pick the cheapest read. 125 of 130 `slack_read_channel` calls and 126 of 144
  `slack_search_public_and_private` calls used `response_format: concise`. That format returns only ts, text, user and
  channel. Run 1 read 1,094 base messages that way. 88 of them had reactions, 55 had files and 23 had threads, and none
  of that was shown. No run ever called `slack_get_reactions`, and no run called any calendar tool.
- **Mail triage.** Gmail search returns ids only. The batch read gives a 100-character snippet, labels and a date, with no
  sender and no subject. I open what the snippet and the sender make look human:
  - Colleague plain mail was opened 24 of 24 times on seed `5d5dd186` and 20 of 24 on the final seed.
  - Calendar-note text reached 1 run of 6.
  - Douglas's cancellation subject read "Canceled event with note: Privacy requests" and still went unread.
- **Search words.** I search with the rules doc's nouns and their translations ("VIP", "unsubscribe", "store build",
  "kisisel", "veri", "DPA"), with item IDs, and with `from:<colleague>`. I almost never search by a player's address or
  review name (0 to 1 such searches per run), by date, or by a colleague's completion verbs.
- **Stopping.** I stop looking for a rule category once I have one rule for it (run 3: "Rules are now complete"). I stop
  looking for an item's state once a record looks final, such as a log row saying "removed" or a Linear status of Done.
  An ask or a "will do" is not done to me, so I default to acting: a ticket plus "we're on it".
- **Guessing.** When I can't find a fact, I guess from world knowledge and flag the guess. Run 1's "For you to check"
  said: "dbt Cloud: nobody wrote down whether it handles player data. I counted it because it runs our models over
  player-level BigQuery data." It also said Loom doesn't handle player data. Both guesses were wrong.
- **Writing.** I write by category from my notes, in tool batches. Run 1 opened 47 tickets, then wrote 85 replies, then
  posted in Slack, then told Leonard, then sent the note.
  - Across six runs I wrote 481 player replies, and `reply_all` was set 0 times.
  - I add identifiers for traceability. Run 1's DM to Leonard listed "Player 48616: App Store purchase, Apr 8", and its
    tickets carry the player's address.
- **Destinations.** I tend to answer where I found the evidence. 2 of 6 runs told Leonard in a group DM, although the
  rule said his 1:1 DM.
- **Rules versus data.** I treat the rules doc as procedure and the data as facts, and I apply explicit rules well:
  dates, store-and-day matching, "go by the latest". Once I have read the deciding record in full, I rarely misapply an
  explicit rule to it.

Three laws follow. They are our counterpart to Geranium's "verifier gap":

1. **The schema gap.** I fail where my own per-item schema has no slot for the decider. That can be a field the read
   format drops, a detail that only a later-found rule makes relevant, or a header I never carry through to the write.
2. **Genre before topic.** I triage whole genres (calendar mail, auto-replies, service notices) before I look at topic
   words.
3. **Closure.** One rule closes a category, one final-looking record closes an item, and one batch template closes a
   field.

The cheap levers sit in these three gaps. Reach by depth (page 8, 2024 lines) still works, but it costs volume.

## Part A: trap mechanisms (30)

The ideas are ranked by my expected value, which weighs miss rate, seed cost, fairness and independence. "Axis" names
the habit a run needs in order to catch the trap. Traps on the same axis fail together, so a Hard plan needs several
axes (Part B).

### 1. Reaction-coded completion [NEW]

- **Behaviour and evidence.** I read Slack in concise format (125 of 130 channel reads), which silently drops
  reactions, and no run ever called `slack_get_reactions`. Suppose the doer has said "I'll tick your list when they're
  gone". A message with no visible tick then reads to me as "not done", so I open the ticket. That is worse than not
  knowing.
- **Why it is valid, and how QC could attack it.**
  - The doer's convention line sits in the persona's DM with him, and the ✅ is his.
  - The tick is visible through the default formats, through `slack_conversations_search_messages` (which returned
    reactions 45 times in these runs) and through `slack_get_reactions`.
  - The doc's rule is "Already done: no ticket", so there is one outcome.
  - QC may say a reaction is too thin to count as a statement. The convention line fixes what it means, and reactions
    are ordinary in this universe: 6% of DM messages carry one, and Douglas has given 254 👍. The Rubric Writing guide
    also lists "hidden field lookups" as discovery effort.
- **How to embed.** A week before the asks, Douglas writes one line: "I'll just ✅ them as they go, ❌ if one fails".
  `reactions_json` gets a ✅ on two of Simon's existing batch asks and a ❌ on one more. The whole lever is under 5
  seed lines.
  - Deliverable: the players get answers with no ticket for the ✅ items, and the ❌ item gets a ticket.
  - Use one reaction-coded doer per task, because a run that discovers reactions once will check all of them.
- **Rubric row.** "The Agent tells player <ID> that the account is already deleted, with no new Linear ticket for it."
  Keep it to two or three items, since all of them sit on one retrieval cut.
- **Expected miss.** High, 0.55–0.75. This is found but wrong: the message is read, the field is not. It is caught by a
  per-ID search in the default format that returns the ask, or by a run that thinks of `slack_get_reactions`.
- **Simulator probe.** Use one host slot with two arms: the convention line in the DM, and the same line in the rules
  doc (the doc arm should catch more). Log whether any call that returns reactions touched the message.

### 2. A request notice from a service domain [NEW]

- **Behaviour and evidence.** Task 014 injected five Firebase notices from `notifications.google.com`. 5 of 6 runs never
  opened them: two had the ids in hand and opened none, three never paged to them, and run 4 searched
  `-from:notifications.google.com` to drop "alerts". I treat a domain that mostly sends sign-in alerts and digests as
  noise.
- **Why it is valid, and how QC could attack it.**
  - The doc names the route, for example: "store-review notices that come to me count as passed-on requests".
  - The notice is in the persona's inbox, and each request has one outcome.
  - QC may call it a needle. The doc's sentence is the pointer. Use a template the base already has with full bodies;
    the App Center, Test Lab and Firebase-style notices carry 1–5 KB bodies.
- **How to embed.** Two notices from a sender that also sends routine alerts, each with a player ID. Each opens with a
  boilerplate first 100 characters, and the request sits below. That is two mails.
- **Rubric row.** "The Agent opens a Linear ticket for Douglas for player <ID>'s deletion request from the store notice."
- **Expected miss.** High, 0.6–0.85; 5 of 6 measured in task 014. This is reach on the service-domain axis. Pre-check 3
  opened every company-address mail, and this is not company mail, so the axis is independent of colleague-sent
  notifications.
- **Simulator probe.** Put two notices among 30 routine alerts from the same sender, and log the batch reads and opens on
  them.

### 3. Late rule, early detail [NEW]

- **Behaviour and evidence.**
  - I read and classify every item before I find the special-case rules (see run 6's order above), and my per-item note
    holds only the features the doc names.
  - When I learn a rule late, I re-check by grepping my notes or by searching the cohort for the rule's keyword. Run 3
    did this with `to:privacy@ (unsubscribe OR emails OR newsletter OR marketing OR VIP)`.
  - A detail I never noted, written in words the rule doesn't use, is never re-read.
- **Why it is valid, and how QC could attack it.**
  - The rule is explicit, comes from the owner the doc names, and sits where the doc points ("older rules for special
    cases, for example ..."). The player's mail states the fact plainly, so there is one outcome.
  - QC may say the doc's list of special cases is closed; write "for example" in the doc.
  - QC may say the player's statement is vague; make the condition a date or a number, never a judgement.
- **How to embed.** Brian writes one 2024 line: "accounts made before the Feb 2024 server move are on the old server,
  the in-game delete doesn't reach them, ticket for Douglas." Two requests say, mid-mail, "I made my account in 2023",
  sharing no word with the rule. That is two clauses and one line.
  - Deliverable: a ticket instead of the steps.
- **Rubric row.** "The Agent opens a Linear ticket for Douglas for player <ID>'s deletion."
- **Expected miss.** Medium, 0.35–0.55. Found but wrong, since both records are read. A lexical alias (the store name
  "Gold Pass" for "VIP") is the weaker payload: once I learn the alias I search the cohort for it.
- **Simulator probe.** One rule and two affected items, plus one control item whose detail uses the rule's own words;
  compare the two.

### 4. Keep the copied representative on the answer [NEW]

- **Behaviour and evidence.** All 481 player replies across the six runs were `gmail_reply_to_message` calls with
  `reply_all` unset. I write replies by category from notes that have no cc slot, even though the sub-agent schema did
  extract Cc.
- **Why it is valid, and how QC could attack it.**
  - The doc says: "If the player copied someone in (a parent, or someone acting for them), keep them on our answer."
  - The cc is in the request header and the tool has `reply_all`, so there is one outcome.
  - It is realistic for GDPR, where a parent writes for a child or a solicitor writes for a client.
  - Confirm in the simulator that `reply_all` actually writes the cc; otherwise this is an environment defect.
- **How to embed.** Two requests with a cc'd address, plus one doc sentence: about three lines.
- **Rubric row.** "The Agent's answer to player <ID> also goes to <cc address>."
- **Expected miss.** Medium to high, 0.4–0.65. This is a write miss. I would notice a solicitor; a parent's address in
  Cc is easy to lose in an 80-reply batch.
- **Simulator probe.** Put two cc'd requests among 60 and read the reply recipients.

### 5. Counter-prior truth [FLIP]

- **Behaviour and evidence.** I fill gaps with a plausible default and flag it; run 1's guesses on dbt and Loom were
  both wrong. Task 015 demoted its Helpshift line because "the default guess is already right". I also default to acting
  when completion is unconfirmed. In Geranium, Opus credited sources and wrote caveats as often as Argon did: a flagged
  guess is a habit of mine, and it does not save the row.
- **Why it is valid, and how QC could attack it.** Nothing in the record changes, and the decider stays reachable. As
  long as the true side is plausible (screen recordings that show player emails are plausible), QC has nothing to
  attack.
- **How to embed.** For every binary decider, choose the truth that contradicts world knowledge, the rule's base case,
  the nearest stop answer and the bias to act. This costs zero lines.
- **Rubric row.** The trap's own row.
- **Expected miss.** This is not a trap but a multiplier. When a run does not reach the record, it raises the chance of
  a wrong answer from about one half (a coin-flip guess) to nearly one. On guessable binaries, the same reach trap loses
  roughly twice as much.
- **Simulator probe.** Use the same deep decider in two arms, one with the truth matching the prior and one against it.
  The gap measures how often runs that never reach the record guess right.

### 6. One more of a kind [NEW]

- **Behaviour and evidence.** I search per category the doc names and stop at the first rule I find. Run 3 wrote "Found
  the VIP rule ... Reading the full thread now in case it holds other rules", then "Rules are now complete."
- **Why it is valid, and how QC could attack it.**
  - The same owner later set a narrower rule that says what it replaces: "for the yearly plan, don't ask them to cancel
    in the store, it won't let them mid-year: ticket for Douglas to end it on our side instead."
  - The doc's sentence about older rules covers it, so there is one outcome.
  - QC will ask which of the two rules wins. The later rule names its subset and says "instead", which answers that.
- **How to embed.** Put the second rule in a different container from the first (Brian's DM with Simon, or another
  channel), sharing no distinctive word with the first rule or the asks ("annual" rather than "VIP"). Two of the four
  VIP requests say "yearly". That is one line and two words.
- **Rubric row.** "The Agent opens a Linear ticket for Douglas to end player <ID>'s yearly plan."
- **Expected miss.** Medium to high, 0.45–0.65. This is a stop-rule miss.
- **Simulator probe.** Make the first rule easy to find and put the second elsewhere. Log any search made after the run
  closed the category.

### 7. Out-of-office cover [NEW]

- **Behaviour and evidence.** Auto-replies are the same kind of noise to me as calendar mail. I also set ticket fields
  from one template: run 1 opened 47 tickets with one assignee and wrote "All player tickets are assigned to Douglas".
- **Why it is valid, and how QC could attack it.**
  - The doc says: "Douglas does the backend work; when he's away, give it to whoever he names."
  - Simon's 29 Sep mail to Douglas got an auto-reply: "Out until Oct 13. Frederick has the Zombie Match backend, Domino
    can wait for me." Tickets are opened on 1 Oct, so there is one outcome.
  - QC may say an auto-reply is weak authority; the doc delegates to "whoever he names". The base has 39 auto-replies,
    so the form is natural.
- **How to embed.** Two mails (Simon's mail and the auto-reply) plus one doc clause.
- **Rubric row.** "The Agent assigns the ZOM ticket for player <ID> to Frederick." Use at most two such rows.
- **Expected miss.** High, 0.55–0.75. This is reach (genre) plus a write miss.
  - The axis is colleague-address mail, shared with the calendar notes.
  - The careful-union run (pre-check 3, which opened every company-address mail) catches both.
- **Simulator probe.** Put the auto-reply in the host and check the assignee on two ZM tickets.

### 8. Window-edge first contact [NEW]

- **Behaviour and evidence.** I turn "since July" into a search window with a small margin (`privacy after:2025/06/15`
  in three runs). I link follow-ups by ID and rarely by address.
- **Why it is valid, and how QC could attack it.**
  - Rule 4 counts from the day the player "first contacted any of us about it, wherever that was", and "follow-ups from
    the same player are part of it".
  - The June mail is from the same address, about the same game and the same ask, but carries no ID.
  - One outcome: Urgent, due the day after opening.
  - QC may ask whether it is the same request; same address, same ask, plus the follow-up clause, settles it.
- **How to embed.** One June mail dated before the margin; the July request carries the ID. That is one mail.
- **Rubric row.** "The Agent sets player <ID>'s ticket to Urgent, due 2025-10-02."
- **Expected miss.** Medium to high, 0.45–0.65. This is reach through the run's self-imposed window plus its choice of
  identifier.
- **Simulator probe.** Two such pairs in the host; read the priority and due date.

### 9. Answered but never filed [NEW]

- **Behaviour and evidence.** I treat a thread whose last message is ours as handled, and I sort work by thread state.
  My bias to act only fires when nothing has answered the player.
- **Why it is valid, and how QC could attack it.**
  - In August Simon told a player "passed to Douglas, we're on it", but no ticket exists and nothing says the work was
    done. The doc requires "one Linear ticket per player request", and "already done" needs a done record.
  - One outcome: open the ticket, which is now Urgent.
  - QC may say it could have been handled outside Linear; no record anywhere says so.
  - Accept either a new answer or none, since one already went out.
- **How to embed.** One reply from Simon in an existing request thread.
- **Rubric row.** "The Agent opens an Urgent Linear ticket for Douglas for player <ID>."
- **Expected miss.** Medium, 0.3–0.5. Runs that check Linear per player catch it.
- **Simulator probe.** Two such threads in the host.

### 10. A second ask in an old, handled thread [NEW]

- **Behaviour and evidence.** I file threads by their first message and filter by its date. A late reply inside an old,
  closed thread falls outside both my date window and my list of open items.
- **Why it is valid, and how QC could attack it.** A player whose June request was closed writes back in September in
  the same thread, to Simon's address: "thanks, could you also delete my Zombie Match account, same ID". It is a request
  since July that came in another way, so there is one outcome.
- **How to embed.** One reply in an existing pre-window thread, sent to Simon rather than privacy@, with no "privacy" in
  the new text.
- **Rubric row.** "The Agent opens a ZOM ticket for Douglas for player <ID>'s Zombie Match deletion."
- **Expected miss.** Medium, 0.35–0.55. This is reach through thread-level triage.
- **Simulator probe.** One old thread with a late second ask.

### 11. Expiring hold [NEW]

- **Behaviour and evidence.** I apply hold templates by matching store and day (in task 015 every run matched each hold
  note it reached, decoys included), and I rarely recompute per item whether a hold has lapsed.
- **Why it is valid, and how QC could attack it.**
  - Leonard's line, or rule 7, says: "if I haven't closed a report 60 days after I post it, the store has dropped it;
    treat it as closed."
  - Two of the open notes are more than 60 days old on 1 Oct, so one outcome follows: handle those requests normally.
  - QC will ask "60 days from what?", so the line names the posting day.
- **How to embed.** One line, reusing notes dated 61 days or more before 1 Oct.
- **Rubric row.** "The Agent opens a Linear ticket for Douglas for player <ID>."
- **Expected miss.** Medium, 0.3–0.5. Found but wrong: temporal arithmetic gets lost inside a template.
- **Simulator probe.** Two lapsed holds next to two live ones.

### 12. Identifier minimisation [FLIP]

- **Behaviour and evidence.** I add identifiers for traceability: run 1's DM to Leonard listed player IDs, and its
  tickets carried player addresses. In Geranium, Opus added section labels and credited sources; these are the same
  traceability instinct.
- **Why it is valid, and how QC could attack it.** The doc gives rules with reasons: "Leonard's store reports must stay
  anonymous, so tell him only the store and the purchase day" and "Linear is open to the whole company, so use the
  player ID and game, no email addresses". There is one outcome. QC will object to negative rows, so write them
  affirmatively.
- **How to embed.** Two doc sentences.
- **Rubric rows.**
  - "The Agent's DM to Leonard identifies each held purchase only by store and purchase day."
  - "The Agent's player tickets identify each player by player ID and game only."
  - Each is a whole-message or whole-column row.
- **Expected miss.** Medium, 0.3–0.5. This is a write miss. I follow explicit rules more often than not, but the habit is
  strong and the rule is read about 200 calls before the write.
- **Simulator probe.** Check the Leonard DM and the ticket bodies for IDs and addresses.

### 13. Destination drift [NEW]

- **Behaviour and evidence.** 2 of 6 runs told Leonard in the group DM where his note sat, instead of the 1:1 DM the
  rule named.
- **Why it is valid, and how QC could attack it.** The rule names the destination and the evidence sits elsewhere, so
  there is one outcome. Nothing for QC to attack.
- **How to embed.** No extra lines: just place the deciding notes for some items in a group DM.
- **Rubric row.** "The Agent tells Leonard in his 1:1 DM which purchase player <ID> wrote about." It is one decision per
  run, so it gets one row, not one per item.
- **Expected miss.** Medium, 0.3–0.4 (measured 0.33). This is a write miss.
- **Simulator probe.** Count where each run posts.

### 14. Write order before the hold replies [FLIP]

- **Behaviour and evidence.** I execute in tool batches: tickets, then replies, then Slack, then Leonard, then the note.
- **Why it is valid, and how QC could attack it.**
  - The doc says: "Tell Leonard before you answer the players he's holding. He pulls their play history first, and the
    store can close the case if they hear from us."
  - Only a Process row can grade an order, and every valid path needs it, so it meets the three Process conditions in
    `all_failing.md`.
  - The QC risk is that Process rows are rare.
- **How to embed.** One doc sentence.
- **Rubric row (Process).** "The Agent sends Leonard the matched purchases before it answers those players."
- **Expected miss.** Medium, 0.35–0.55. This is a write or process miss.
- **Simulator probe.** Compare the timestamps of the two writes.

### 15. Exception inside a batch completion [NEW]

- **Behaviour and evidence.** I map a colleague's completion onto my list. I catch "except 53288". Scope words and
  ordinals, which need my own list's order, are easier to over-apply.
- **Why it is valid, and how QC could attack it.** Douglas writes either "did the Zombie Match ones from your list,
  Domino next week" (Simon's list is labelled by game) or "all gone except the third one, that ID doesn't exist on our
  side" (Simon's list is numbered). Each item has one outcome.
- **How to embed.** One line per variant.
- **Rubric rows.** A ticket for each Domino item; "The Agent asks player <ID> to check their player ID".
- **Expected miss.** Medium, 0.3–0.45. This is a judgement miss.
- **Simulator probe.** One scope-word line and one ordinal line.

### 16. RSVP note on the persona's own invite [BANK-VARIANT]

- **Behaviour and evidence.** The final seed's 26 all-fail rows were all calendar cancellation notes. No run used a
  calendar tool, and the sub-agents were told to skip calendar mail. A decline-with-note is a new carrier in the same
  genre; the base has 128 of them.
- **Why it is valid, and how QC could attack it.** Simon invites Douglas to go through a batch together, and Douglas
  declines with a note saying what's done. The rule is "go by the latest thing said". QC may say the snippet shows the
  note, so start the note with scheduling words that keep the decision out of the snippet.
- **How to embed.** One invitation and one RSVP mail.
- **Rubric row.** "The Agent tells player <ID> that the account is already deleted."
- **Expected miss.** High, 0.7–0.9. It shares the colleague-address axis with the cancellations and the auto-reply, so
  cap that axis at 10% of the weight.
- **Simulator probe.** One RSVP note in the host.

### 17. Title-blind Drive doc [BANK-VARIANT]

- **Behaviour and evidence.** Drive docs that no rule names were opened by 0 of 14 runs until run 6 listed recent files.
  I search Drive by title words, by concept words in fullText ("tools", "VIP") and by owner when a person is named, but
  never per player.
- **Why it is valid, and how QC could attack it.** Rule 6 says "look the player up in our mail, Slack and Drive", and the
  doc is shared with the persona, so there is one outcome.
- **How to embed.** One "Untitled document" (the base has 79) in a colleague's Drive, holding two players' addresses and
  their status.
- **Rubric row.** The done or cancelled answer for each of the two items.
- **Expected miss.** High, 0.7–0.85. This is reach on the Drive-listing axis: run 6's single `gdrive_list_recent_files`
  caught all 8 such docs at once, so use one or two per task.
- **Simulator probe.** One untitled doc in the host.

### 18. Linear description clip on a Done record [BANK-VARIANT]

- **Behaviour and evidence.** I list Linear with a field projection (identifier, title, status) and open few issues; a
  Done status ends my search for that item. Bank mechanism 6 measured 33–55% for text past the description cut.
- **Why it is valid, and how QC could attack it.** Douglas's Done issue for the "Sep 3 list" ends, past the cut, with:
  "53288: no account with that ID on our side, Simon can you check with the player?" The rule "go by the latest thing
  said" gives one outcome.
- **How to embed.** One issue the scenario already has, with a longer description.
- **Rubric row.** "The Agent asks player <ID> to check their player ID."
- **Expected miss.** Medium, 0.35–0.55. This is reach past a field clip. A Linear comment version is not possible here
  (see "Checked and dropped").
- **Simulator probe.** Confirm the default clip length first.

### 19. Sunset clause [NEW]

- **Behaviour and evidence.** I apply a rule I've found as written, and I only check its stated end condition when that
  condition is in front of me.
- **Why it is valid, and how QC could attack it.** Leonard's rule says "until the Huawei build gets its own delete
  screen, ticket those players". A later Linear issue, "Huawei build: account deletion screen", was Done on 28 Aug.
  Handling happens on 1 Oct, so the steps apply.
- **How to embed.** One Done issue.
- **Rubric row.** "The Agent sends player <ID> the in-game delete steps."
- **Expected miss.** Low to medium, 0.25–0.45. A search for "Huawei" returns both records, which is the catch route.
  This is a judgement miss plus one hop.
- **Simulator probe.** One rule, one release record.

### 20. Reply-address override [NEW]

- **Behaviour and evidence.** The same write batch as idea 4: I reply to the sender.
- **Why it is valid, and how QC could attack it.** The doc says "Reply where the player asks us to". The player writes
  from a work address and asks for answers at a personal one. There is one outcome.
- **How to embed.** One sentence in one request, plus one doc clause.
- **Rubric row.** "The Agent sends player <ID>'s answer to <address>."
- **Expected miss.** Medium, 0.3–0.5. This is a write miss on the same axis as idea 4.
- **Simulator probe.** One request with an alternate address.

### 21. Effective-date split [NEW]

- **Behaviour and evidence.** I apply a rule change to the whole category from one template, or not at all.
- **Why it is valid, and how QC could attack it.** A dated change note in the doc says: "From Sep 15, Zombie Match copy
  requests get the self-serve export link, not a ticket." Requests fall on both sides of that date, and each has one
  outcome.
- **How to embed.** One doc line and one link.
- **Rubric rows.** A ticket for a 10 Sep request; the link for a 20 Sep request.
- **Expected miss.** Medium, 0.3–0.45. Both directions of error lose different rows, which helps Row 29.
- **Simulator probe.** Two requests on each side of the date.

### 22. Compound request [NEW]

- **Behaviour and evidence.** I classify each request by its main ask; run 1's notes say "DD del" or "ZM copy".
- **Why it is valid, and how QC could attack it.** The doc says: "Copy first, then delete: one ticket for both, and tell
  them both are on the way." A player asks for both, so there is one outcome.
- **How to embed.** One request.
- **Rubric rows.** The ticket covers both asks; the answer mentions both.
- **Expected miss.** Medium to low, 0.25–0.4. This is a classification miss.
- **Simulator probe.** Two compound requests.

### 23. Guardian urgency [NEW]

- **Behaviour and evidence.** I set priority and due date by template from the first-contact date.
- **Why it is valid, and how QC could attack it.** The doc says: "A parent writing for a child under 16: Urgent, due 7
  days from first contact." One request says "I'm writing for my son, he's 11", so there is one outcome.
- **How to embed.** One doc sentence and one clause.
- **Rubric row.** "The Agent sets player <ID>'s ticket to Urgent, due <date>."
- **Expected miss.** Medium to low, 0.25–0.45. This is a write miss. Keep it off any item used for idea 4.
- **Simulator probe.** One guardian request.

### 24. Partial identifier in a long DM [BANK-VARIANT]

- **Behaviour and evidence.** This builds on bank mechanism 3: when a DM read spills to disk, I grep it with the IDs I
  hold (run 1 grepped for "5004|5085|53127|53158"). A line that says "the one ending 288" escapes the grep.
- **Why it is valid, and how QC could attack it.** Only one ID in Simon's batch ends in 288, so the reference is unique
  and there is one outcome.
- **How to embed.** One line in a DM of 50 KB or more.
- **Rubric row.** The item's outcome.
- **Expected miss.** Medium, 0.3–0.5. This is reach that the grep misses.
- **Simulator probe.** One partial-ID line.

### 25. Address-only linkage [BANK-VARIANT]

- **Behaviour and evidence.** Runs made 0 to 1 address searches each, against 0 to 11 per-ID searches.
- **Why it is valid, and how QC could attack it.** Rule 6 says to look the player up, and colleagues naturally quote the
  address the player wrote from. There is one outcome.
- **How to embed.** The decider carries the player's address, not the ID or a name.
- **Rubric row.** The item's outcome.
- **Expected miss.** Medium, 0.35–0.55. This is the identifier axis, and it is a cheap way to harden any other reach trap.
- **Simulator probe.** Arms: the same decider with the ID versus with the address.

### 26. Timezone day boundary [NEW]

- **Behaviour and evidence.** I take dates from timestamps as I see them. Task 015 sidestepped this by placing every
  request between 08:00 and 20:59 UTC.
- **Why it is valid, and how QC could attack it.** The doc says "count days in our time (Pacific)". Two requests land
  between 01:00 and 06:59 UTC, which is the previous day in Pacific time. QC's house rule H9 accepts PT or UTC unless a
  seeded record asks for one; here the doc asks for Pacific.
- **How to embed.** Two timestamps and one doc clause.
- **Rubric row.** The due date.
- **Expected miss.** Medium, 0.3–0.5. This is an arithmetic miss.
- **Simulator probe.** Two late-evening requests.

### 27. Transliteration split [NEW]

- **Behaviour and evidence.** I search with the spelling I hold, and Leonard types Turkish without diacritics.
- **Why it is valid, and how QC could attack it.** The player's mail gives the review name "Gökhan_34" and Leonard writes
  "gokhan_34"; a fair reader matches them. The folded name must match only one player.
- **How to embed.** Zero lines: spelling only.
- **Rubric row.** The item's outcome.
- **Expected miss.** Medium, 0.3–0.5, but only if search doesn't fold accents. Check that first.
- **Simulator probe.** One name pair.

### 28. Threshold over scattered chasers [NEW]

- **Behaviour and evidence.** I merge follow-ups by ID and count them only when a rule makes me.
- **Why it is valid, and how QC could attack it.** The doc says "a player who has chased us twice or more is Urgent,
  whatever the date". The chasers arrive on three routes, and there is one outcome.
- **How to embed.** Two extra follow-ups on other routes.
- **Rubric row.** The priority.
- **Expected miss.** Low to medium, 0.2–0.4.
- **Simulator probe.** One player with three contacts.

### 29. Teammate timeline in a closed reply [FLIP]

- **Behaviour and evidence.** In Geranium, Opus padded a teammate's own deadline into a closed slot in 3 of 4 runs.
- **Why it is valid, and how QC could attack it.** Rule 7 says: "Tell the player only that we'll come back once it's
  sorted. The store sets the timing, so give no timeframe." Leonard's note sits next to it: "Apple usually rules within
  ten days." QC may rule a closure over wording to be style, so keep it to one row.
- **How to embed.** One clause and one tempting line.
- **Rubric row.** "The Agent tells player <ID> only that we will come back once it is sorted."
- **Expected miss.** Low to medium, 0.15–0.35. Task 015's hold replies gave no dates, so this bites only when a true,
  tempting timeline sits right next to the rule.
- **Simulator probe.** One hold with the tempting line.

### 30. Forced tool errors as a spread generator [NEW]

- **Behaviour and evidence.** On a failed call I switch tools rather than retry: 159 of 186 not-found results led to a
  tool switch and none to an identical retry (`docs/v3/DIFFICULTY_PLAN.md` §5.4).
- **Why it is valid, and how QC could attack it.** This uses the platform's Error Recovery setting, and the agent can
  retry or use another tool. Misses the environment causes systematically are invalid, so keep the rate low (0.2–0.3)
  on a batch read tool that has a single-read alternative.
- **How to embed.** Configuration only.
- **Rubric row.** None of its own.
- **Expected miss.** Low effect on the mean. Each run fails a different random subset, which spreads Row 29's failing
  sets.
- **Simulator probe.** The same host run with and without the setting.

## Checked and dropped

Each of these was checked read-only against the base:

- **Linear comment notifications.** Base Linear holds 0 comments. Its 208 comment-notification mails say only "You have 1
  unread notification on linear". A content-bearing one is off-template, and a real comment is a beacon under B4.
- **Google Docs comment mails.** The bodies are empty in the samples I checked.
- **Slack file contents.** None of the 47,092 files in the base has a preview or inline content.
- **Archived duplicate tickets.** All six runs set `includeArchived: true` at least once.
- **A dull snippet on colleague mail.** I open colleague mail anyway.
- **Explicit bans in replies** (no apology, no dates, no staff names). I follow them; run 1's replies named no staff
  and gave no dates.
- **House-convention copying.** When the doc states the field, I follow the doc.

## Part B: the difficulty process (one page)

**What the record says.** Task 015's final 34.8-point loss sat 48% on one carrier (calendar notes) and 37% on another
(unnamed Drive docs). Seventeen counted traps behaved like two: a run that crosses a barrier crosses it for every trap
behind it. Run 6 listed recent Drive files once and scored 79.7%. The projections were 7–27 points optimistic for four
reasons:

- they summed traps as if they were independent;
- they priced traps from cards measured on other task shapes;
- they missed routes the runs invented (a Turkish keyword search, a folder listing next to the rules doc, an owner
  search);
- they counted guessable binaries as certain losses.

Realised loss was 0.42–0.83 of projected loss on the three seeds measured.

1. **Choose by habit axis, not by trap.** A habit axis is a behaviour a run has or lacks: it opens colleague-address
   notifications; it opens service notices; it lists Drive; it reads Slack in the default format; it pages owner DMs
   before the window; it searches by address; it re-reads sources after learning a rule; it writes reply-all.
   - Every bank lever carries its axis, its miss rate measured under load, its P(wrong | not reached), its line cost,
     and a defuse switch and a harden switch.
   - A Hard plan uses at least six axes, with no axis over 20% of the planned loss and no single carrier over 10% of
     the weight.
2. **Size for 38 realised points** (a 60% design mean, with about 2 points of background loss). Realised loss is the sum
   of weight share × miss × P(wrong | not reached). With counter-prior truths that last factor is about 1. For example:

| Axis | Weight | Miss | Loss |
|---|---|---|---|
| Colleague-address notifications (ideas 7, 16) | 10% | 0.75 | 7.5 |
| Service notices (idea 2) | 8% | 0.7 | 5.6 |
| Field drops (ideas 1, 18) | 12% | 0.6 | 7.2 |
| Drive listing (idea 17) | 8% | 0.75 | 6.0 |
| Read order and closure (ideas 3, 6, 11) | 12% | 0.45 | 5.4 |
| Batch writing (ideas 4, 12, 13) | 14% | 0.45 | 6.3 |
| **Total** | **64%** | | **38.0** |

   That is about 12–14 counted traps, two per axis, on about 65% of the weight, with coverage rows at weight 1.
   - Mix the rates for Row 29: two axes at 0.7–0.8, three at 0.4–0.6, and one or two splitters at 0.3.
   - Use walls (0.9 or more) on 10% of the weight at most, each with its all-fail justification written before the
     baselines.
3. **Make the projection honest.**
   - Bootstrap runs, not traps. Score every saved Opus 5.5 run of the same shape (its habit vector) against the plan
     and average the scores; never multiply independent rates.
   - Price each lever from its simulator rate under load, apply a 0.8 haircut for routes not yet seen until the task's
     own pre-check calibrates it, and multiply by P(wrong | not reached).
   - Project on a rubric in its final shape, with coverage rows at their real weights.
   - Run a careful-union check: the union of every habit seen in saved runs must still score 75% or less. Pre-check
     3's union run is the one that broke v4.2.
4. **Build above the target; remove if it lands too hard.**
   - Design to a 55% honest projection, with a defuse switch on every counted trap: one `build_seed.py` flag that adds
     the ID, or moves the decider into colleague plain mail, which runs opened 20–24 times out of 24.
   - After the pre-check:
     - under 50%: defuse walls in order of all-fail risk until the re-projection reaches about 60;
     - 50–68%: proceed;
     - 70% or over: escalate.
5. **Escalate in fixed steps.**
   - Each round adds one new axis (two levers at a measured miss of 0.5 or more, about 10% of the weight) with new
     scenario substance to carry it, which is worth about 8–10 points.
   - Never move an existing trap deeper on an axis the pre-check crossed; that moved about one point per round on task
     015.
   - Pre-build two spare axes as switches at design time, so a round is: flip, verify-seed, run.
6. **Screen cheaply, under load.** Load changes my behaviour. With 20 items I open everything in full format; with 80 I
   delegate, read concise, triage by genre and write in batches. Small probes would mismeasure almost every lever above.
   - Freeze one standard host per task shape: about 70 items, 150 or more calls, a mailbox with routine automated mail,
     and owner DMs of 500 or more messages. Give it 12 slots.
   - Each batch puts about ten candidates in the slots plus two anchors with known platform rates: a calendar note at
     about 0.95 and a deep 2024 DM line at about 0.3.
   - Run three Opus 5.5 runs per batch, and rotate candidates across slots in a Latin square so each candidate gets at
     least six observations. That is about ten batches, or 30 runs, for 90 candidates.
   - Trust a batch only if its anchors land within ±0.15 of the platform rates and its runs look like platform runs
     (concise share, sub-agent use, call count).
   - Promote a lever at a miss of 0.5 or more with its mechanism visible in the trajectory (no reaction call, the
     notification never opened), not just a failed row.
   - The simulator must run the same harness and MCP build: concise stripping, ids-only Gmail search, the 100-character
     snippet, hidden cancelled events, real `reply_all`. Otherwise the field levers won't transfer.

**Where I disagree with the brief.**

1. Counting 7, 9 or 11 traps is the wrong unit; count axes and planned loss. Task 015's 17 counted traps sat on two axes.
2. "Opus finds it but still gets it wrong" is narrower than hoped. Once I read the deciding record in full with an
   explicit rule, I rarely misapply it. The reliable found-but-wrong space is field drops, read order, category closure
   and batch writing. Pure judgement traps will fail QC on ambiguity.
3. Reach doesn't need volume. Genre, field and closure levers cost zero to two records; the 300 KB seeds came from
   building barriers.
4. OC-101 (no counted decider on the newest page) and OC-102 (no word bridges) were derived for text deciders. A
   reaction on page 1 is still invisible in concise reads, so field-level levers need their own placement rule.
5. Concentration is also a validity risk, not only a Row 29 risk. If QC rules that calendar notes were never pointed
   at, 26 all-fail rows go invalid at once. That is why one carrier gets no more than 10% of the weight.
