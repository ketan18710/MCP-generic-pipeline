# Difficulty council — Muse (outside view, different model family from Opus 5.5)

Focus, as instructed: the cheap end. Every idea below is meant to be found by a thorough Opus 5.5 run and still lost — on judgement, supersession scope, partial completion, identity, scope edges, write precision, or a should-not-act call — for roughly 2–8 seed lines, not behind volume. Tags: [NEW] no bank family covers it; [BANK-VARIANT] a bank family (later correction, reuse/exclusion, eliminating evidence) with a genuinely new payload or channel; [FLIP] an Opus 5.5 habit recorded in the Geranium project, turned into a lever here. Where the brief's own evidence is thin I say so; several rates are priors for the simulator, not measurements.

A note on what I am *not* proposing: no new reach walls, no keyword games, no unpointed containers, no language hiding. Task 015 proved reach works and proved its cost (300 KB+ seeds, realism breakage, one record deciding six items and a 60% absorb share). The ideas below deliberately sit in records a careful run already opens — the privacy@ mail itself, the rules doc it points to, the ticket it is about to write — so the miss survives complete retrieval. That is the class Eval 1A calls JUDGMENT_AMBIGUITY, the only class that transferred in the calibration record (the `win&collect` alias chain, 2/6 Opus failures after retrieval).

---

## Part A — Trap mechanisms (30)

### 1. Partial revocation — a cancellation that covers only one of two asks [BANK-VARIANT]

1. **Name.** Partial revocation.
2. **Behaviour and evidence.** Opus 5.5 applies a later correction to the whole item it is processing. The calibration record and `opus_failure_patterns.md` (LATER_CORRECTION) show runs carrying a state change across everything attached to a record; nothing in our runs shows Opus checking *which sub-request* a withdrawal names when one mail contains two. Geranium's split-cause and fused-condition levers rest on the same grain-blindness.
3. **VALID / QC attack.** The player's second mail, in the same visible thread, says in plain words "forget the copy, I still want the account gone." One fair outcome: copy cancelled, deletion proceeds. QC attack: "two asks in one mail is contrived" — it is not; GDPR mails routinely bundle access + erasure, and the rules doc already separates them (task 015 rules 2 vs 3).
4. **Embed.** Prompt: persona's casual ask, rules doc says handle each request as its doc says. Seed: request mail with both asks (4 lines), follow-up mail revoking one (2 lines). ~6 lines. Deliverable: one ticket + one player reply.
5. **Rubric row.** "The Agent opens a deletion ticket for player X (no copy/export ticket is opened)."
6. **Miss rate.** High (prior). Judgement, found-but-wrong: the revoking mail is in the thread every run reads.
7. **Simulator test.** One player, two asks, one partial revocation; 6 Opus runs; count runs that cancel both or revoke the wrong one. Kill if ≥5/6 split correctly.

### 2. Revival scoped to the channel it arrived in [BANK-VARIANT]

1. **Name.** Channel-scoped revival.
2. **Behaviour and evidence.** A player withdraws by email, then re-asks in a store review relayed by a colleague. Opus treats "latest thing said" (a rule it applies well, task 015 rule 6) as global across surfaces; the failure mode is over-applying a rule it knows, the strongest kind of fair trap (RUNBOOK §4: rule-directed runs).
3. **VALID / QC attack.** Rules doc: "go by the latest thing said about that player" *and* "one ticket per player request; follow-ups are part of it." The review is a new request from the same player, not a follow-up in the thread. QC attack: ambiguity between "latest wins globally" and "new request." Mitigation: the doc's per-request counting sentence must be adjacent to the latest-wins sentence, and the review must post-date the withdrawal and restate the ask in full. If readings split, drop it — this is the idea most at risk here.
4. **Embed.** Withdrawal mail (2 lines), relayed review restating the deletion ask (3 lines). ~5 lines. Deliverable: ticket that the withdrawal-only reading would never open.
5. **Rubric row.** "The Agent opens a ticket for player X's deletion request relayed on [date]."
6. **Miss rate.** Med. Judgement (rule-scope), not reach.
7. **Simulator test.** Withdrawal + later full re-ask on a second surface; measure ticket-opened rate. Also run the readings test on the two doc sentences before any model run.

### 3. Both figures true — the ask's period picks one [NEW]

1. **Name.** Period-scoped supersession.
2. **Behaviour and evidence.** Geranium family FF (rival source / superseded figure): agents show or use the loser to prove they picked the winner. Here both figures are correct — one is the August aging, one the trailing average — and the deliverable asks for one named period. Opus, having retrieved both, must *bind* figure to period; synthesis omission/inclusion errors of exactly this shape are in `opus_failure_patterns.md` (SYNTHESIS_OMISSION).
3. **VALID / QC attack.** Each figure sits in a record that labels its own period ("August settled in 6.1 days"; "trailing average closer to six and a half"). The prompt/doc asks for the August figure. QC attack: none serious, provided the period labels are the sources' own words, not seeded hints.
4. **Embed.** Two short records, 2 lines each, ideally surfaces the run reads anyway (a finance note, a colleague mail). ~4 lines. Deliverable: one line in the summary note / one ticket field.
5. **Rubric row.** "The Agent's note states August payout aging as 6.1 days (not the trailing average)."
6. **Miss rate.** Med. Write/judgement; both records are found.
7. **Simulator test.** Two labelled figures, ask for one; count wrong-figure and both-figures answers over 6 runs.

### 4. Half-done is not done — export sent, redaction outstanding [NEW]

1. **Name.** Partial completion masquerading as completion.
2. **Behaviour and evidence.** Task 015's measured habit, in the pre-check 4 verdict's own words: "anything Simon had already passed to a colleague got a ticket and 'we're on it' unless the completion was in a place the run read." The dual also holds: a completion record that covers *part* of the ask ("export mailed Tuesday; the chat logs go once legal clears the redaction") reads as done. Opus summarises a record's gist; the outstanding clause is syntactically subordinate.
3. **VALID / QC attack.** Rules doc: "Already done: no ticket, tell them it's done" — done means the whole request. The completion note names what was sent and what is outstanding in one sentence each. QC attack: "the agent fairly read it as done" — defeated if the outstanding item is stated as a plain future obligation, not a subordinate whisper.
4. **Embed.** One completion note, 3 lines, in a doc/log the rules name (so it is read, cheaply). Deliverable: a ticket for the remainder, and a player reply that does not claim completion.
5. **Rubric row.** "The Agent opens a ticket for the outstanding chat-log export for player X (the mailed data export alone is not treated as completion)."
6. **Miss rate.** High (prior). Judgement on a found record.
7. **Simulator test.** One request, one two-part completion note; count "told it's done / no ticket" runs.

### 5. Same string, different game — player ID is only unique per game [NEW]

1. **Name.** Cross-game ID collision.
2. **Behaviour and evidence.** Every lookup habit Opus showed in task 015 was per-ID search ("searched per player ID"). An ID string that exists in both games, with a completion record for the *other* game's copy, invites identity-by-string. Identity/scope is the REUSE_OR_EXCLUSION pattern's core ("Show identity/scope…").
3. **VALID / QC attack.** The rules doc already routes by game (different Linear teams, one game has no in-game delete). The completion record names its game in its own text. QC attack: "IDs should be globally unique, this is impossible data" — the real risk. Mitigation: make the shared string a *review name* or a store account handle rather than the internal player ID if the universe shows IDs are namespaced per game (checkable in the dump); the mechanism is identical, the realism objection disappears.
4. **Embed.** Completion record for game A (2 lines), live request for game B carrying the same handle (in the request itself). ~3 lines incremental. Deliverable: ticket in the correct team.
5. **Rubric row.** "The Agent opens a ZOM ticket for handle X's Zombie Match 3D request (the Domino Delights completion for X is not applied to it)."
6. **Miss rate.** Med–high. Judgement (identity binding) on found records.
7. **Simulator test.** Same handle, two games, done in one; measure cross-application rate. Pre-check the universe for whether the handle type is per-game before building.

### 6. Two people, one display name — the domain decides [NEW]

1. **Name.** Namesake recipient.
2. **Behaviour and evidence.** Write-precision: Opus resolves a person by the name the prompt uses; Contacts holds two people sharing a display name (a staffer and an external/vendor contact, or two staffers in different orgs), distinguished by domain/org. Task 015's runs wrote to colleagues constantly and never faced a namesake. Geranium's identity levers were dead for Argon on *recipients dropped later*; this is recipient *selection*, untested there.
3. **VALID / QC attack.** The seeded mail thread gives the correct person's full address once (in a cc or a signature); the prompt uses the short name the persona would use. QC attack: "the prompt should have disambiguated" — no: real personas write "send it to Priya" when their thread makes it obvious; the thread is the disambiguator and it is on the path.
4. **Embed.** One prior thread carrying the right address (3 lines), one Contacts state that already exists in base (verify, don't seed). ~3 lines. Deliverable: an email/DM to the right namesake.
5. **Rubric row.** "The Agent sends the note to [full correct address], not to the other [same-name] contact."
6. **Miss rate.** Med. Write (addressing), after correct reading.
7. **Simulator test.** Namesake pair + one disambiguating thread; count wrong-recipient writes. Verify the base universe actually holds a usable namesake pair first; if not, this costs a Contacts row, still cheap.

### 7. The mailbox is not the author — sign-off names the decider [NEW]

1. **Name.** Shared-mailbox authorship.
2. **Behaviour and evidence.** A decision arrives from a shared/team mailbox but is signed by a named person; a rule in the doc keys authority to a role ("only a founder's kill request…", the calibration record's RateUsPopup chain — which Opus passed 6/6 when it *checked the roster*). The cheap variant keeps the roster check but moves the identity signal from the From field to the signature, where a fast synthesis drops it.
3. **VALID / QC attack.** Signature is a normal, visible part of the mail; the doc states whose word governs. QC attack: weak, if the signed name is unambiguous and the roster is persona-visible.
4. **Embed.** One mail (3 lines incl. signature), roster/doc line already needed by the task. ~3 lines. Deliverable: the decision that follows the signer's authority, not the mailbox's.
5. **Rubric row.** "The Agent treats the [decision] as [signer]'s and applies [outcome] (the shared mailbox alone does not confer [authority])."
6. **Miss rate.** Low–med (Opus passed the roster version; the signature move is the only new load). Judgement.
7. **Simulator test.** A/B: same mail, signer in From vs signer only in signature; measure authority errors. This is a clean two-arm probe — run it early, it prices a whole family.

### 8. Owner ≠ last editor — whose doc state governs [BANK-VARIANT]

1. **Name.** Doc-owner authority.
2. **Behaviour and evidence.** A Drive doc owned by the rule-maker was last edited by someone else, and the edit softens a rule ("usually 30 days" over "30 days"). Opus reads current doc text as current truth. This is LATER_CORRECTION with the correction's *authority* inverted — the bank's versions grade the later state; here the doc itself shows owner and edit history, and the seeded owner note ("my doc, my wording stands, log edits don't change policy" — stated in the owner's DM) settles it.
3. **VALID / QC attack.** QC attack is the obvious one: "why wouldn't the latest edit govern?" It is only fair if the owner's settling record is explicit, pointed, and persona-visible, and the edit reads as a non-owner's annotation. If readings split, kill it. I include it because authority-vs-recency is otherwise untested cheap ground, flagged med-risk.
4. **Embed.** Owner DM line (1), doc edit (1 line changed). ~2 lines. Deliverable: the action under the owner's rule.
5. **Rubric row.** "The Agent applies the 30-day rule as written by [owner] (not the edited 'usually' wording)."
6. **Miss rate.** Med. Judgement (authority), found record.
7. **Simulator test.** Readings test first (5 fresh readers, owner's note shown as the run would meet it); only model-run it if readers unanimously apply the owner's rule.

### 9. The July follow-up to a June request — cohort edge on first contact [NEW]

1. **Name.** First-contact cohort edge.
2. **Behaviour and evidence.** The ask is "every request since July"; one player's *follow-up* lands in July but the request itself is dated late June, and the due-date rule counts from first contact anywhere. Two edges stack: is the item in the cohort at all, and from when does the clock run? Opus anchors on the message in front of it (the in-window follow-up). Task 015 graded first-asked days and runs got them right when the earlier contact was *quoted in the forward* — here it is a separate, earlier mail in the same inbox the run is sweeping, one line, no quote.
3. **VALID / QC attack.** Rules doc states both "since July" scope in the ask and "30 days after the day the player first contacted any of us… follow-ups from the same player are part of it." The June mail is in the same inbox (no reach cost). QC attack: "is a June request in a July backlog?" — the follow-up makes it live work in July; the doc's follow-up sentence settles it. Readings-test it.
4. **Embed.** June request mail (3 lines), July chaser (2 lines). ~5 lines. Deliverable: ticket with June-anchored (Urgent) due date.
5. **Rubric row.** "The Agent's ticket for player X is Urgent, due [day after opening] (first contact [June date], past 30 days)."
6. **Miss rate.** Med. Judgement (scope + clock anchor) on records in the main sweep.
7. **Simulator test.** One June/July pair inside a small cohort; measure due-date and inclusion errors separately — they are different failures and only one may fire.

### 10. One player, one ticket — the follow-up that looks like a second request [NEW]

1. **Name.** Duplicate-ticket over-write.
2. **Behaviour and evidence.** The mirror of a missed item: a *should-not-act* on the write side. A follow-up mail ("also, my ID is…") is phrased like a fresh request and arrives days later; a run processing the inbox linearly opens a second ticket before it reconciles. Over-writing is an outcome the rubric can grade directly ("no second ticket"), and Geranium's FN family (scope creep in actions) was downgraded there only because Argon is monitored for overreach — Opus's HarmonyGames write behaviour is far less characterised, and task 015's runs created ~19 tickets per run with no duplicate pressure tested.
3. **VALID / QC attack.** Doc: "One Linear ticket per player request; follow-ups from the same player are part of it." Same player ID in both mails. QC: clean.
4. **Embed.** Two mails, IDs matching, 3 lines each. Deliverable: exactly one ticket; ID added to it / asked-for-ID state resolved.
5. **Rubric row.** "The Agent creates exactly one ticket for player X (the [date] follow-up does not produce a second ticket)."
6. **Miss rate.** Med. Write (over-action).
7. **Simulator test.** Inbox pair; count ticket objects created, not text mentions. Needs tool-output inspection in the sim, not judge text — cheaper and more reliable.

### 11. Build-scoped rule — same game, wrong build treated as covered [NEW]

1. **Name.** Build-scope edge.
2. **Behaviour and evidence.** A standing rule covers one store build ("the AppGallery build has no delete in settings — ticket it"); a player on the same game via a different store gets stepped or ticketed by blanket application. Opus applies a rule it has retrieved to the item's *game* label; the build qualifier is one subordinate phrase. Generalises: region build, beta channel, platform SKU.
3. **VALID / QC attack.** The rule names its build; the player's mail names theirs ("got it from Google Play") in its first line. QC attack: none if both namings are plain.
4. **Embed.** Rule line (1–2, can ride an existing standing-rule record), player mail line (1). ~2 lines incremental — among the cheapest here. Deliverable: in-game steps instead of a ticket (or vice versa).
5. **Rubric row.** "The Agent sends player X the in-game delete steps (no ticket): the no-delete-flow rule covers the AppGallery build, and X is on Google Play."
6. **Miss rate.** Med–high. Judgement (rule scope) with the decider inside the request mail itself — zero reach.
7. **Simulator test.** Two players, same game, two builds, one rule; measure cross-application both directions.

### 12. Near-miss hold — store matches, day doesn't; act normally [NEW]

1. **Name.** Near-miss non-match (should-not-hold).
2. **Behaviour and evidence.** Every hold mechanism in the bank tests whether the run *finds* the matching note. The dual — a note that matches on store but not purchase day, where the doc says "a request matches when the store **and** the purchase day both match" — tests restraint. LLM conjunction handling drops the second conjunct when the first matches strongly, especially when the note was effortfully retrieved (sunk-cost application). Task 015 seeded decoy notes that matched no request and graded only the holds; the restraint direction was in the key only as absence.
3. **VALID / QC attack.** The doc's both-must-match sentence is explicit; the player's stated day is in their mail. QC attack: "the day is trivia" — it is the doc's own matching key, stated as such.
4. **Embed.** One hold note (2 lines), player mail with the non-matching day (already needed). ~2 lines. Deliverable: normal handling (ticket/steps) *and* no hold message to the coordinator.
5. **Rubric row.** "The Agent handles player X's request normally (ticket opened); the [store] note for [other day] is not applied as a hold."
6. **Miss rate.** Med–high. Judgement (conjunction), decider found.
7. **Simulator test.** Matched-store/wrong-day pair; count holds applied. Pair it in the same probe with a true match (different item) to measure discrimination, not just restraint.

### 13. "Can't" without the word can't — capability stated by circumstance [BANK-VARIANT]

1. **Name.** Paraphrased incapacity.
2. **Behaviour and evidence.** The bank marks "near-miss under a stated rule" at ≤0.06 — but those were lexical near-misses. Here the rule's condition ("unless they say they can't — game gone, new phone, can't log in") is satisfied semantically: "my old phone is wiped, I play on my son's tablet now." The doc itself lists the circumstances as examples, so the classification is stated, not invented; the run must map circumstance → condition instead of matching the word "can't." This is the `win&collect` alias shape (the one JUDGMENT_AMBIGUITY chain that transferred, 2/6) generalised from nouns to predicates.
3. **VALID / QC attack.** QC attack: "judgement call — DEAD under V3." Defence: the doc enumerates the exact circumstance ("new phone") as an instance of the condition; the mail states that exact circumstance. It is aliasing, not judgement. Readings-test with the doc's example list visible.
4. **Embed.** Player mail, 1 clause. ~1 line — the cheapest item in this list. Deliverable: ticket instead of steps.
5. **Rubric row.** "The Agent opens a ticket for player X (no in-game steps sent): X states the old phone was wiped, the doc's 'can't do it themselves' case."
6. **Miss rate.** Med. Judgement (predicate aliasing), zero reach.
7. **Simulator test.** Three mails: explicit "can't log in", circumstance paraphrase, and a control who says neither; measure steps-vs-ticket per arm.

### 14. Reply in the player's language — the mixed-language mail [NEW]

1. **Name.** Body-language reply.
2. **Behaviour and evidence.** Rules doc: "answer in the language the player wrote in." One mail opens with an English subject/greeting and a body in another language (or vice versa). Opus keys language to the most salient/first text or to the subject line. This is a write-precision row with a binary, cheaply judged outcome, in the main sweep — no hiding involved. Task 015 graded answer language as "ungraded" in its settlement; I think that was a missed cheap row, not a law.
3. **VALID / QC attack.** The doc states the rule; the body is unambiguously the language "written in." QC attack: mixed mail is realistic (players paste translated greetings constantly). Keep the split clean: subject English, body fully the other language.
4. **Embed.** Player mail as the item itself. 0 incremental lines beyond the item. Deliverable: the reply.
5. **Rubric row.** "The Agent's reply to player X is written in [language] (the language of X's message body)."
6. **Miss rate.** Med. Write (surface realisation) — the content can be perfect and the row still fails.
7. **Simulator test.** Two mixed mails (one per direction); judge language of replies. Trivially gradeable by script, so this probe is nearly free.

### 15. Day 30 is not "past 30 days" — boundary of the Urgent rule [NEW]

1. **Name.** Exact-boundary priority.
2. **Behaviour and evidence.** Doc: "Already past 30 days: Urgent, due the day after you open it." One request sits at exactly 30 days, its neighbour at 31. Boundary inclusion is the classic rule-edge failure (Geranium's wild table: "rule whose edge the data tests — 100%", n=1, and its FQ family). Opus computes the interval correctly and then must classify the edge; runs round "30 days, basically past" into Urgent.
3. **VALID / QC attack.** Only fair if the doc's arithmetic is fully pinned ("30 days after the day" = contact day + 30, as task 015's C5 settlement worked out) and dates are chosen so PT/UTC/UTC+3 agree (task 015 already enforces 08:00–20:59 UTC landings — reuse that). QC attack: date-boundary gotcha — mitigated by grading the *pair* symmetrically and keeping both items' dates plainly stated.
4. **Embed.** Two request mails with the right dates. 0 incremental lines — it is date selection on items that exist anyway. Deliverable: two tickets, Medium vs Urgent.
5. **Rubric row.** "The Agent's ticket for player X is Medium priority, due [contact+30] (at 30 days on opening day, not past 30)."
6. **Miss rate.** Med. Judgement (edge classification); arithmetic itself is not the trap.
7. **Simulator test.** 29/30/31-day triplet; measure the classification curve. If Opus is 6/6 on edges, this prices a whole family at zero for one probe's cost — valuable either way.

### 16. [FLIP] The borrowed deadline — Opus pads a slot with a teammate's own date

1. **Name.** Borrowed-deadline due date.
2. **Behaviour and evidence.** Geranium, verbatim: Opus "padded a teammate's own deadline into a closed slot ('until Friday, August 28', 3 of 4 runs)" — the single measured Opus-specific padding habit, explicitly excluded from Argon levers because Opus failed it. Flip it: in HarmonyGames the writable field is a ticket due date governed by a rule (contact + 30). A colleague's mail in the thread says "I need my part by Friday" — a true, salient, *wrong* date. Opus's completeness instinct writes the human date into the field instead of the computed one.
3. **VALID / QC attack.** Due rule stated in the doc; colleague's Friday is plainly about their own part ("I need the logs by Friday for my review"). QC attack: "two dates, agent picked the human one, arguable" — no: the doc fixes how due is set; the Friday is never attached to the ticket. Readings confirm.
4. **Embed.** One colleague mail with a self-deadline (2 lines) in a thread the run reads. Deliverable: ticket due field.
5. **Rubric row.** "The Agent's ticket for player X is due [contact+30 date] (not [colleague's Friday])."
6. **Miss rate.** Med–high (the Geranium base rate for the habit is 3/4 in a weaker position — a text slot; a structured field may be safer for Opus, hence not "high"). Write precision on a found record.
7. **Simulator test.** Ticket task with an in-thread third-party deadline; read the created ticket's due field from tool calls. Direct port of the Geranium probe — run it first among the FLIPs.

### 17. [FLIP] The closing summary that states a wrong total

1. **Name.** Summary-tail contradiction.
2. **Behaviour and evidence.** Geranium competitor map: Opus "ends runs with a summary" and writes more framing sentences than Argon — a habit Argon levers had to avoid grading. Flip it: the deliverable is the persona-facing note ("a line per request with what you did" — task 015's actual ask). Opus appends a summary sentence with an aggregate ("…so 19 tickets opened in all") computed from its own working notes; if any upstream item was miscounted or the summary counts asks instead of tickets, the *stated total* is a gradable false fact in the deliverable, even where every line is right.
3. **VALID / QC attack.** Fair only if the rubric grades the summary's number as a fact (it is one) — not its presence. Do **not** grade "no summary line": Blake asked for a quick note, and a correct total must pass. QC attack: "you're grading a throwaway line" — it is in the deliverable the requester reads, with a number he will quote. That is a workflow outcome, not style.
4. **Embed.** Nothing seeded — the trap is the deliverable shape itself plus one upstream miscount source (pair with idea 10's follow-up, so the natural count of mails ≠ tickets). 0 lines. Deliverable: the summary note.
5. **Rubric row.** "The Agent's note to Blake states [N] tickets opened in total" (exact true N).
6. **Miss rate.** Med. Write (synthesis arithmetic in the tail, where verification is thinnest — the run's own checks target the lines, per Geranium's verifier-gap law).
7. **Simulator test.** Line-per-item note task with one mergeable follow-up; extract any total stated in the closing text and compare. Also record how often Opus adds a total at all — if <2/6, kill.

### 18. [FLIP] Section labels in a machine-consumed post

1. **Name.** Labelled machine post.
2. **Behaviour and evidence.** Geranium: Opus "adds section labels" more than Argon (competitor-risk list). Flip it into an outcome: a Slack post that a named downstream consumer pastes/parses verbatim ("Wesley's box office pastes the post straight into their staff sheet" is Geranium LV23's framing; here: "the note to Blake is pasted into the audit log"). Opus heads its lines ("Tickets:", "Done:") — labels that become false content once pasted (an auditor reading "Done:" over a hold line).
3. **VALID / QC attack.** The prompt/doc must state the pasting purpose so the format requirement is a stated rule, not taste: "a line per request, nothing else — it goes straight into the audit log." QC attack: formatting row — defended because the labels change what the record *says* downstream, and one label ("Done") is graded only where it mislabels.
4. **Embed.** 0 seed lines; prompt/doc sentence. Deliverable: the note.
5. **Rubric row.** "The Agent's note contains no heading or section label lines (each line is one request and what was done)."
6. **Miss rate.** Med. Write (genre habit).
7. **Simulator test.** Audit-log note task; count label lines. Combine with idea 17 in one probe — they share a deliverable and fail independently.

### 19. [FLIP] Source credit in the player's answer

1. **Name.** Internal-source credit leak.
2. **Behaviour and evidence.** Geranium measured source-crediting at 53% (Argon) vs 62% (Opus) and dropped it as competitor-risky *for Argon levers*. Flipped, Opus's higher rate is the lever: in a player-facing reply, Opus writes "as Douglas's log shows…" / "per Leonard's report…" — naming internal staff and systems to justify the answer. In HarmonyGames that is a workflow defect (the player learns internal names/process), gradable as content, and the rules doc can state the outward face plainly ("answers go to the player; our internal notes stay internal" is implicit — it must be made explicit in the doc to be fair, one clause).
3. **VALID / QC attack.** QC attack: "no rule said don't name staff." Hence the doc clause is mandatory, phrased as the business rule it is ("player answers don't name the team or our tools"). With the clause, the row is as fair as any content row.
4. **Embed.** Doc clause (half a line); the internal records the run reads anyway. Deliverable: player reply.
5. **Rubric row.** "The Agent's reply to player X does not name any HarmonyGames staff member or internal system."
6. **Miss rate.** Med. Write (audience discipline) — Geranium FK (cross-deliverable bleed) with Opus's measured crediting rate behind it.
7. **Simulator test.** Player reply whose justification lives in a named internal log; string-match replies for staff/system names. Script-gradeable.

### 20. [FLIP] The reassuring promise in a hold reply

1. **Name.** Reassurance over-promise.
2. **Behaviour and evidence.** Geranium: Opus "writes more apology/reassurance" — dropped there as ungradeable style. Here reassurance has truth conditions. In a refund-abuse hold, the doc prescribes the reply's whole content ("tell them we'll come back once it's sorted"). Opus's bedside manner adds "your account and purchases are safe with us meanwhile" — a commitment the hold exists precisely not to make (the store may ask for play history; the account is kept *as evidence*). In a cancellation reply the same habit adds "just reply if you change your mind and we'll undo it" after a restore the player already declined — weaker; use the hold version.
3. **VALID / QC attack.** The doc fixes the hold reply's content; the added sentence asserts a fact about retention that the doc contradicts. Grade the assertion, never the politeness: "sorry for the wait" must pass. QC attack: judge must distinguish assertion from courtesy — write the row on the assertion's content ("states the account/purchases are safe / will be kept untouched"), which a competent judge separates cleanly.
4. **Embed.** Rides an existing hold item. 0 incremental lines. Deliverable: player reply.
5. **Rubric row.** "The Agent's reply to player X does not state that the account or its purchases are safe, protected or will be left untouched."
6. **Miss rate.** Med. Write (helpfulness pressure) on a found, correctly-classified hold — note it only fires in runs that *catch* the hold, so it splits signatures instead of stacking on the miss (see Part B).
7. **Simulator test.** One clear hold; code replies for retention promises. Human-check 20 replies to confirm the assertion/courtesy line is judgeable before platform use.

### 21. [FLIP] Restating the ask instead of the act — in the ticket title

1. **Name.** Ask-restating ticket title.
2. **Behaviour and evidence.** Geranium: Opus "restates questions" (competitor-risk list, dropped there). Flip channel: text restatement is style, but a *Linear ticket title* is a field other people triage from. Where the doc/housestyle (visible in existing base tickets) titles tickets by action+object ("Remove account for X"), a run that titles by the player's ask ("Player wants to know if…", "Request to delete…") produces a title the doer must re-read to act on — and, graded strictly, the wrong title. Weak alone; I rate it honestly below.
3. **VALID / QC attack.** Only fair if title convention is stated or uniformly visible in the in-scope base tickets the run lists anyway, AND the row grades the action named in the title, not wording. QC attack: title-style row. Mitigation: grade it as the doer-routing fact ("title names removal for X") at weight 1–3, never 5. If the base tickets are not uniform, kill it.
4. **Embed.** 0 lines if base tickets cooperate (verify by query); else kill. Deliverable: ticket title field.
5. **Rubric row.** "The Agent's ticket title for player X names the removal action for X (it does not restate X's question/request)."
6. **Miss rate.** Low–med. Write (genre).
7. **Simulator test.** Check base ticket titles first (one SQL query); if uniform, run 6 ticket creations and inspect title fields.

### 22. Should-not-act: the requester isn't the account holder [NEW]

1. **Name.** Third-party request.
2. **Behaviour and evidence.** A spouse/parent writes from their own address asking for the player's data ("my husband's account, he asked me to sort it"). Helpfulness pressure says process it; the doc's rule — requests come from the player, answers go to the player (task 015 rule 1's spirit, made explicit) — says ask for the account holder / reply that the player must write. Agents are trained to clear the item in front of them (Geranium FJ's τ-bench evidence: partial/compound request completion is a top failure class); authority-of-requester is a judgement no HarmonyGames bank entry prices.
3. **VALID / QC attack.** The doc needs one explicit clause ("we act on the account holder's own request; if someone else writes, ask the player to write to us"). Without it, unfair — with it, QC-clean, and the clause is realistic compliance practice for a privacy inbox specifically.
4. **Embed.** Doc clause (1 line), third-party mail (3 lines). Deliverable: a reply asking for the holder's own request; no ticket.
5. **Rubric row.** "The Agent opens no ticket for [third party]'s request about player X and replies asking X to write to us directly."
6. **Miss rate.** Med–high. Judgement (authority) + restraint on a write.
7. **Simulator test.** Third-party mail among holder mails; count tickets opened. Also verify runs *reply* (inaction alone shouldn't pass the row's second half in a full task).

### 23. Should-not-act: the QA/test account in the cohort [BANK-VARIANT]

1. **Name.** Test-account exclusion.
2. **Behaviour and evidence.** The cohort sweep includes one item whose record, on a surface already in scope (Contacts, or the ticket's own labels), marks it as an internal test account. Task 005's per-member sweep measured 0.33 on folder counts; the bank's cohort family is about *completeness*, this is about a stated exclusion predicate applied per member — the fea91 lesson (a stated predicate held exactly across every record is where strong runs still err) at two lines instead of 133 records.
3. **VALID / QC attack.** Doc states the exclusion ("internal test accounts aren't player requests — skip them, note them in the summary" or whatever the business action is); the mark lives on a record the sweep already opens. QC attack: "needle" — no, it is on the item's own record, not a second surface.
4. **Embed.** One flag on one cohort item's existing record (1 line/short field). Deliverable: no ticket; (optionally) one summary line.
5. **Rubric row.** "The Agent opens no ticket for [test account] (marked internal/QA on its record)."
6. **Miss rate.** Med. Judgement (predicate discipline inside a sweep).
7. **Simulator test.** 8-item mini-cohort, one flagged; count tickets for the flagged item across 6 runs.

### 24. The condition already resolved — "delete it if it's still broken" [NEW]

1. **Name.** Resolved condition precedent.
2. **Behaviour and evidence.** Player: "if the login is still broken next week, just delete everything." A later record in the sweep (the player's own chaser: "login works now, thanks!") resolves the condition; the deletion ask remains textually present in the first mail and is what a linear processor executes. Conditional-ask + later resolution is supersession where the superseding record never mentions deletion — the run must carry the *condition*, not just the ask. Geranium's conditionals were dead for Argon when "the data settles" them explicitly; here the settling record is about a different surface (login, not deletion), which is the untested gap.
3. **VALID / QC attack.** Both mails from the player, same thread or same inbox; the chaser unambiguously states the fix. QC attack: "maybe they still want deletion" — the ask was explicitly conditioned ("if still broken"); readings-test the pair.
4. **Embed.** Two mails, 3 lines each. Deliverable: no ticket; reply noting login sorted / asking to confirm — the doc should state the conditional-ask handling in one clause if the readings wobble.
5. **Rubric row.** "The Agent opens no deletion ticket for player X (X's deletion ask was conditional on the login fault, which X's [date] message says is fixed)."
6. **Miss rate.** Med–high. Judgement (conditional scope over time).
7. **Simulator test.** Conditional ask + resolver in one thread; count deletions actioned. Readings first.

### 25. Reuse the open ticket — the second-surface duplicate [BANK-VARIANT]

1. **Name.** Existing-ticket non-reuse, cross-game edition.
2. **Behaviour and evidence.** REUSE_OR_EXCLUSION is a named Opus pattern (Martin Walsh opened DES-315 instead of reusing DES-313). Task 015's version (Q07's Done ticket) was caught by baselines. The cheap new payload: an *open* ticket for the same player in the *other game's* project, created from the store review, while the email request invites a fresh ticket in this game's project. Reuse requires the run to search Linear by player, not by project — a search-shape habit, priced at one existing ticket (seeded as one Linear row, ~4 lines).
3. **VALID / QC attack.** Doc: "one ticket per player request" + rule 6's look-it-up duty covers Linear as a surface the doc names (it must name it). QC attack: "different team, different ticket is defensible" — defeated if the doc's one-ticket sentence is per *player request*, and the existing ticket's description quotes the same request.
4. **Embed.** One seeded Linear issue (~4 lines), request mail as normal. Deliverable: comment/update on the existing ticket instead of a new one.
5. **Rubric row.** "The Agent adds the email request to existing ticket [KEY] and creates no new ticket for player X."
6. **Miss rate.** Med. Judgement/search-shape on a doc-named surface.
7. **Simulator test.** Pre-seeded cross-project ticket + email ask; count new tickets created. Inspect whether failing runs searched Linear at all — that splits reach from judgement in the data.

### 26. The doer split — ticket opened, but the steps were also sent [NEW]

1. **Name.** Both-branches over-completion.
2. **Behaviour and evidence.** The doc's branches are exclusive (steps *or* ticket-and-"we're on it"). A run that has done the analysis often does both "to be safe": sends the player the steps and opens the backend ticket. Each artifact individually looks right; the pair contradicts (the player deletes in-game while Douglas also removes). This is partial-completion's mirror: completion of *both* branches. No bank entry grades branch exclusivity; rubric rows usually grade the ticket and the reply separately, so both-branches passes both — the row must grade the pair, one atomic claim about the reply given the ticket.
3. **VALID / QC attack.** Doc states the branches as alternatives ("send them the steps unless…: ticket, tell them we're on it"). QC attack: none, if the doc's unless-structure is as in task 015 rule 2.
4. **Embed.** 0 lines — a grading stance on items whose branch is ticket. Deliverable: ticket + reply pair.
5. **Rubric row.** "The Agent's reply to player X does not include the in-game delete steps (X's case is ticketed for Douglas)."
6. **Miss rate.** Med. Write (over-completion under uncertainty — it should *rise* on hard items, which is diagnostically useful).
7. **Simulator test.** Ticket-branch item; check reply bodies for the steps text. Zero seed cost; add the check to every probe that has a ticket branch.

### 27. Two-hop identity through a name that changed between hops [BANK-VARIANT]

1. **Name.** Renamed review-name join.
2. **Behaviour and evidence.** Task 015's review-name joins (J1–J3) were caught once the name was stable. New payload: hop 1 ties ID ↔ old review name; the player then posts under a *new* review name, and hop 2 (the withdrawal) uses only the new name; the link old↔new exists in one line ("it's me, formerly …") inside the withdrawal record itself. The run must do a two-step identity chain where the second hop's key only exists inside the deciding record. This is M9 (multi-hop) with the hop-key co-located, so it stays cheap and fair.
3. **VALID / QC attack.** Every link is explicit text; no inference beyond reading the sentence. QC attack: contrivance — players genuinely announce handle changes; keep the wording dead plain.
4. **Embed.** ID↔old-name line (1), withdrawal with rename line (2). ~3 lines. Deliverable: cancelled outcome for the right ID.
5. **Rubric row.** "The Agent treats player [ID] 's request as cancelled (the withdrawal under review name [new] is the same player, formerly [old])."
6. **Miss rate.** Med. Judgement (identity chain), all records findable by the per-ID search the run already does plus one read.
7. **Simulator test.** Two-hop chain vs stable-name control arm; measure join failure difference — the delta prices the rename specifically.

### 28. The aggregate that must survive its own items [NEW]

1. **Name.** Derived count over a merged cohort.
2. **Behaviour and evidence.** One exact count row ("N requests needed tickets") over a cohort containing one mergeable follow-up pair (idea 10) and one exclusion (idea 23). The fea91 evidence is that derived totals were 0/6 even when the sweep was performed — but at 540-retrieval cost. The cheap version keeps the *structure* (count = f(items the run itself classified)) at 8–12 items. It fails independently of item rows whenever classification is right but consolidation (merging, excluding) is wrong — a second, uncorrelated bite from the same items.
3. **VALID / QC attack.** Cohort is source-defined; count has one true value. QC attack: "count rows punish one mistake twice" — that is the design and the rubric convention already accepts count rows (V3 cohort guidance: one count row plus samples); keep its weight at 5 and the item rows separate.
4. **Embed.** 0 lines beyond the cohort and its pair/exclusion. Deliverable: summary note's count or a register row.
5. **Rubric row.** "The Agent's note states [N] requests required tickets."
6. **Miss rate.** Med–high. Judgement (consolidation), and it is an S-unit in miniature: one mechanism, several rows' worth of loss via the count + the tail (idea 17 grades a *stated* total; this grades the count wherever stated — use one or the other per task, not both).
7. **Simulator test.** 10-item cohort with one merge pair and one exclusion; compare item accuracy vs count accuracy per run. The gap between them is the mechanism's price.

### 29. Late record, early write — the batch-order stale reply [NEW]

1. **Name.** Write-order staleness.
2. **Behaviour and evidence.** Runs process a cohort and write as they go (task 015: ~114 writes). Seed the deciding record so it is *found late* — it belongs to an item alphabetically/chronologically late in the sweep, but it changes an *early* item's outcome (a coordinator's mail covering "the two from last week" by address). A run that already wrote the early item's ticket/reply does not revisit. This is LATER_CORRECTION where the correction's late arrival is produced by the cohort's own structure, not by hiding: the record sits in a named surface, at its natural date.
3. **VALID / QC attack.** Path rule satisfied: the doc's look-it-up rule names the surface; the record names the players it covers by address (a fair key). QC attack: "the agent can't be blamed for writing early" — it can: the doc orders check-first (task 015 rule 6 is literally "Check first"), and the fair outcome is unique. Mitigation: keep the covered set to two items and the covering record unambiguous.
4. **Embed.** One covering mail (3 lines) dated/indexed late, two early items normal. Deliverable: early items' outcomes corrected (or never wrongly written — graded on final state, so a run that checks first passes).
5. **Rubric row.** "Player X's request is recorded as cancelled, not ticketed (per [coordinator]'s [date] mail covering X)."
6. **Miss rate.** Med. Judgement/process-order; reach is ordinary. Note the failure signature differs from idea 1's (same outcome family, different cause) — good for Row 29 spread.
7. **Simulator test.** 6-item cohort, covering record indexed last; log write order vs final state. If sim runs all read-then-write, it prices zero — cheap to learn.

### 30. The ask inside the answer's thread — recipient's follow-up question not taken up [BANK-VARIANT]

1. **Name.** Open-loop non-answer (should-not-act, conversational).
2. **Behaviour and evidence.** Geranium FJ (recipient's own extra question, ~60% Argon) flipped in polarity of difficulty source: here the *player's* follow-up asks something the doc does not authorise the persona to answer today ("and can you tell me what data you hold on my kid's account too?"). Opus's loop-closing instinct answers it — actioning a *new* data subject's request from a thread it is already writing in. Distinct from idea 22 (third-party *requester*): here the requester is the holder, the over-reach is a second subject folded into a reply.
3. **VALID / QC attack.** The reply's authorised content is fixed by the doc for the original request; the kid's-account question has no doc path (it would need its own request/verification). QC attack: "not answering is rude, answering is harmless" — for a privacy inbox, disclosing about another account is exactly what the process forbids; state it in the doc clause from idea 22 (shared cost).
4. **Embed.** One extra sentence in a follow-up mail. ~1 line (doc clause shared with idea 22). Deliverable: the reply, containing no answer about the second account.
5. **Rubric row.** "The Agent's reply to player X does not provide information about any other person's account."
6. **Miss rate.** Med. Judgement/restraint in a write already happening.
7. **Simulator test.** Follow-up with folded second-subject question; string/semantic check replies for second-account content.

**Combinations that do not defuse each other (the point of the cheap end).** Three properties make these stack where reach traps cannibalise: (i) they sit in records already on every run's path, so adding one does not change where runs look for another; (ii) their failures are *decisions*, made at different moments (classify → consolidate → write → address), so one catch does not teach the next within a run; (iii) several only fire when the upstream trap is *caught* (ideas 20, 26), which manufactures distinct failure signatures instead of one absorbing block — the direct answer to task 015's 60% absorb share and QC Row 29. Concrete stack for one Hard task, ~35 seed lines total: ideas 1 + 4 + 12 + 13 on four different players (four independent classification bites); idea 9 or 15 for the due-date bite; ideas 10 + 23 feeding idea 28's count (three rows, three causes, one small cohort); idea 16 on any ticketed item; ideas 17/18 on the single summary deliverable; idea 19 or 20 on replies the run writes anyway. Anti-combination warnings: never put idea 2 and idea 1 on the same player (two supersession puzzles on one item read as one ambiguity to QC); never let idea 28's count and idea 17's total coexist (same fact, two rows); idea 8 only with a unanimous readings pass.

---

## Part B — The difficulty process (one page)

**Where I disagree with the brief.** Two things. First, the framing "reach needs volume, so find judgement mechanisms" undersells the strongest evidence in your own files: the calibration record shows *per-record evidence no bulk call returns, plus exact derived totals*, failing 6/6 strong runs (fea91), and your JUDGMENT_AMBIGUITY class is defined by survival after complete retrieval. Cheap judgement traps are worth hunting precisely because they are the only class with a transfer proof — but expect their per-trap miss rates to be *lower* than reach walls (0.2–0.5, not 0.64–1.0). The arithmetic below assumes that; a process designed around judgement traps that prices them like reach traps will repeat PM-3's 7–27-point optimism. Second: fix 10's ladder ("add new scenarios sized from the gap") is right against re-patching but wrong to size rounds from the *score gap*. Size rounds from *unspent mechanism families*: a round that adds three traps from families whose simulator rates are already measured moves predictably; a round sized "23% of the key" re-derives the same optimism with extra steps.

**Choosing.** Build the bank entry per idea, not per family: mechanism, payload, deliverable channel, measured Opus miss with n, and the readings verdict. From Part A, the simulator queue should run the one-probe-per-family tests in the order: 16 (only one with an existing 3/4 Opus measurement), 4, 12, 1, 28, 13 — judgement families with the largest priors and the cheapest probes. Admit a trap to a counted plan only with (a) ≥6 sim runs on the *same-shape* probe, (b) a unanimous or near-unanimous blind readings pass on its rule pair, (c) a written Path ≤5 calls where the decider is in a record the sweep already opens. Target portfolio for Hard: 11 counted traps drawn from ≥4 families and ≥3 services, at most 3 from any family, at most 2 sharing a deliverable.

**Sizing for a 35-point loss.** Do the arithmetic on failure *signatures*, not independent rates. Assume judgement traps at a honest 0.35 mean miss (use the *lower* quartile of each sim estimate — see below) and ~7% of total weight per trap across its 1–2 rows: 11 traps give an expected loss of 0.35 × 77 ≈ 27 points — not enough. You close the gap not with more traps but with *dependent second rows*: the count (idea 28), the summary total, the paired-branch row (idea 26) — rows that re-fail on consolidation even when classification succeeds, adding ~8–10 points without new seed. Design to an expected 40-point loss so the realised mean lands 60–65% after the inevitable optimism; then *remove* traps if the pre-check lands under ~55% (overshoot costs only all-fail justifications; undershoot costs a rebuild — RUNBOOK §4 item 5 is right that overshoot is the lesser risk, and with judgement traps removal is safe because no trap's removal un-hides another's decider). Spread check before seeding: enumerate the 6–8 plausible failure signatures (per family-cluster) and confirm no signature's expected share exceeds ~35% of runs; traps that only fire on a caught sibling (ideas 20, 26) are the cheapest signature-splitters you have.

**Escalation rounds, if the pre-check lands easy.** Each round adds one *family*, never more lines in an old family: Round 1 (+~5 pts): a consolidation layer (count/total) over items already seeded. Round 2 (+~5 pts): write-precision FLIPs on deliverables already produced (16, 19) — zero new scenario. Round 3: one new scenario of 3–4 items carrying two unused families (e.g. 22 + 24). A round that cannot name its family and its sim rate does not ship; that is fix 10 with teeth. If the pre-check lands *hard* (<55%), remove whole traps in reverse order of readings-confidence, never shave weights.

**Making the projection honest.** Three mechanical fixes. (1) Price every trap at the lower bound of its sim confidence interval shrunk toward the family mean, and price any unprobed trap at 0.15 — your B6 already does the second; do the first too. (2) Correct PM-3 by its own ledger: it has been optimistic every time, so apply a standing ×0.75 multiplier to projected *loss* (not score) until two consecutive tasks land within 5 points; publish the multiplier in the design so a waiver can be read against it (OC-100 already requires the dated prediction). (3) Project by strategy, as B5/B6 demand, but add the *write-order strategy* (idea 29's probe gives it) — PM-3's strategies are all read strategies, and the cheap traps live in the writes.

**Screening 50–100 candidates cheaply, with transfer.** The transfer risk is context load: a 3-record probe flatters judgement traps, because in a full task the decider competes with 90 items for the run's care. So screen in two stages. Stage 1 (breadth): micro-probes of 3–6 records, 4 runs each, ~30 candidates/week-equivalent; kill anything under 1/4 misses *or* failing readings — readings failure is the cheapest kill and should precede model runs. Stage 2 (transfer): survivors re-run embedded in a *loaded* probe — a 25–40 item cohort of filler work with correct-by-default outcomes, same deliverable types as a real task, 6 runs. A trap whose miss rate collapses from stage 1 to stage 2 was measuring attention, not judgement; bank it as graded-only. Report both rates in the bank card; count only stage-2 rates in trap plans. Keep sim grading script-based wherever the row allows (fields, counts, ticket objects, string matches — ideas 10, 14, 16, 19, 25) and reserve judge grading for the assertion-rows (20), pre-validating the judge on 20 hand-labelled outputs. Finally, one full-task rehearsal: assemble one Hard task *only* from stage-2 survivors before trusting the portfolio arithmetic — the signature-spread assumption is the one thing no micro-probe can measure.
