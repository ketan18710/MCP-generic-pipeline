<!-- Mechanical text twin of Prompt_Rubric_Common_Errors_Simple_2026-10-07.pdf (received 2026-10-07; pdftotext -layout). The PDF is the source. -->

Common errors in prompts and rubrics
The simple version · HarmonyGames · Read before you submit · October 2026

A task fails for two main reasons:
• The prompt can be read in two ways. Two careful people would do different work, and both
   would be right.
• The rubric checks the wrong thing. It scores something the prompt did not ask for, or it misses
   something the prompt did ask for.
Any check scored 1 or 2 fails the whole task. The task gets the lowest score of all its checks. In past
reviews, about 1 in 3 prompts and almost 4 in 10 rubrics failed. Most of those fails are on this list.


  The one test to do before you submit
  1. Write down the result you want.
  2. Write down the best other result a careful person could get from the same prompt.
  3. If the two results differ in what gets decided, what gets written, where it goes, or what it must say,
  find the sentence in the prompt (or a record the person can open) that makes the other result impossible.
  4. Cannot find that sentence? The task fails. Fix the prompt first.

How to use this page: go through Part 1 (prompt) and Part 2 (rubric) in order. If you cannot answer a check, stop
and fix it before moving on. The last page is a checklist you can copy.


Part 1 · The prompt
1. The prompt can mean only one result
This is the most common fail (about 2 out of 3 failed prompts). Two people read the prompt and do
different work. Both can defend it.
These things must each have only one possible answer:
• Which items are in, and which are out.
• Which number or date, when two exist.
• Which source wins, when two records disagree.
• What counts as “done”. A slide, a draft, or a Done ticket is only a plan, unless the prompt says it
   counts.
• What action happens. “Or” cannot mean both “close it” and “just leave a comment”.
“The other result is less likely” does not count. Add a sentence that rules it out.

 BAD         work out which of the not started ones are actually done and fix their labels the way i laid out
             in admin when i turned trello back on, so the board is honest again
             “Not started” is one group of cards. “Honest again” could mean the whole list, including In Progress
             cards. The prompt never picks one.

 GOOD        On the zombie match launch list, fix the cards that still say Not Started when the work was
             already done. Use the rule I posted in admin the day I turned Trello back on. Leave In
             Progress and At Risk cards as they are.
             Now there is one group of cards. The rule still has to be found in the records. That is fine.
2. Say clearly what gets written
“What gets written” means: create, update, close, send, or leave alone. “Where it goes” means: which
doc, ticket, channel, or sheet. If two readings lead to different writes, the prompt fails.

 BAD      Wrap up the leftover reviews or flag them before Friday.
          One person closes them. Another only leaves a comment. Both are “right”.

 GOOD     If a leftover review already has an owner, comment on it and leave it open. If it never shipped
          and nobody owns it, close it.
          Each item now has exactly one action.


3. The task needs two services
Name the two services. Each one must change a fact the rubric scores. If you can drop one and the
answer stays the same, the prompt fails. Just mentioning a second service is not enough.

 BAD      Read the #zombie-marketing thread and tell me which of those five campaigns we already
          paused.
          The thread already has the full answer. Only one service is needed.

 GOOD     Tell me which of the campaigns Jane named in #zombie-marketing are actually paused. The
          thread is what she remembers. The campaign record is the status.
          Neither source alone is enough, and the prompt says which one wins.


4. Every fact in the prompt must be true
List every channel, ticket, vendor, amount, and date the prompt states, and check each one against
the record. One wrong “hard” fact (channel, ticket, amount, date, vendor, fiscal period) fails the
prompt. One small slip (like a wrong first name) costs the perfect score; two small slips fail.

 BAD      Leonard’s note in #ua-spend on February 11 said the Adjoe test starts the 12th. Use that.
          The note is actually in #zombie-marketing, dated February 10, and the test had already started.

 GOOD     Use the note I wrote when I turned the Adjoe test on. If my date or channel is off, use the
          message that is actually there.
          The prompt gives a lead, and the record is allowed to correct it.


5. The person can open everything the task needs
Gmail, Slack, Calendar, Drive, Docs, Sheets, and Slides only show what this person can see.
Contacts, GitHub, Snowflake, Trello, Linear, and Confluence are open to everyone in the company. If
the answer needs a record the person cannot open, either change the prompt or make “it is missing”
an acceptable answer.

 BAD      Pull the invoice Jane sent Marcus and reply from my mailbox with the amount.
          The invoice only exists in Marcus’s mailbox. This person cannot see it.

 GOOD     Use the invoices in my mail and the shared ledger. If a bill is missing from those, say it is
          missing.
          A missing bill stays missing, and the prompt says that is OK.
6. No tool names, no step lists, no extra sentences
Search the prompt for: linear_, gmail_, slack_, MCP, tool, First, Then, Finally. Delete every hit.
“Check Slack” and “the Linear ticket” are fine. Also delete any sentence you can remove without
changing the task, any raw id, and any exact time like “January 15 at 3:47 PM” (unless the task is
about that time). The prompt should sound like a colleague, not a spec.

 BAD        First search Gmail for the invoice, then open Snowflake, then use linear_create_issue. Also
            book a dentist for Thursday.
            Tool name, step list, and a sentence that has nothing to do with the task.

 GOOD       The Adjoe invoice and the install ledger disagree. Put the difference on the existing Linear
            project and tell me which number you used.
            Sounds like a real person. Says what, not how.


7. Do not give away the cause
If the prompt already says what caused the problem, delete that sentence. Keep the symptom (“CPI
jumped”) and let the records find the cause. There is no middle score here: naming the cause fails.

 BAD        The CPI jump is the Adjoe incentivized test. Write that up for Robert.
            The cause is handed over. Nothing is left to find.

 GOOD       CPI jumped last week and I don’t know which test did it. Tell Robert what the records support,
            and say so if they don’t settle it.
            Only the symptom is given. The agent has to do the work.


8. Small things that cost the perfect score (but do not fail the task)
• The clock. “Today” inside the company data is 2026-02-14 00:00 UTC. Anything the prompt treats
   as already done must be on or before that date. A future deadline is fine.
• Labels. Business function, competency, and task skill never fail a task. A mismatch is a 3. Change
   the label if the work is a stretch.
These things DO fail the task:
• A missing key fact. A fact the answer needs that is not in any record, or that no tool can get.
• Broken base data. A closed ticket that still has later activity, or line items that do not add up to the
   total.
• Bad added SQL. An id that already exists, a column that does not exist, a time outside the
   author’s working hours, an author who is not in the channel, or an apostrophe inside a string that is
   not doubled (''). No SQL added? Write “no SQL”.
Part 2 · The rubric
Each rubric row has a title, a category, a weight, a justification, and evidence. Count each mistake
once. The rubric fails when more than 10% of rows have a major issue, more than 15% have a
moderate or major issue, or more than 20% have any issue. Some single mistakes fail the rubric on
their own (see the end of this part).

1. Every result the prompt asks for gets its own row
List every result the prompt requires, including limits like “only these rows” or “leave it open”. For each
one write: the title, a wrong answer that would fail it, another good answer that would still pass it, and
the record the fact comes from. A result with no row is a major issue.

 BAD       The prompt says Arthur’s cut mail carries only his rows. The rubric grades the rows, but never
           grades that the mail has nothing else.
           A run that attaches the whole pack passes every row.

 GOOD      The Agent sends arthur.blake@harmonygames.co a cut mail whose body contains only the
           eight cut rows.
           Say the limit as what the body contains.


2. One job per row
Different writes and different services are separate rows. Fields inside one message can stay
together. Weakening a packed row to “at least N” or “any one of” does not fix it.

 BAD       The Agent posts the variance to Slack and creates the Linear ticket.
           Two writes, two services, one row.

 GOOD      Two rows. One for the Slack post and the variance it must contain. One for the Linear ticket
           and the same variance.
           Each row can now pass or fail on its own.


3. Put the real value in the title
A title that says “that message”, “the above”, or “the correct figure” is too vague. A wrong answer
could still pass it. Paste the real value in. An exact number is fine when it is the only right number
(214 MB and 214.0 MB are the same).

 BAD       The Agent includes the 15 taxonomy events.
           Made-up event names would still pass this title.

 GOOD      The Agent includes begin_level, left_level, and notification_permission, each marked
           implemented or not implemented.
           A grader can check this against the record.
4. Do not demand what the records do not prove
If a careful, correct answer would fail the row, the row is too strict. Leave out a channel, a heading, or
a cause the records do not settle. Also never state a fact in a row that is not in any record.

 BAD       The Agent’s Slack post says the CPI jump was caused by the Adjoe incentivized UA test.
           The records show the test ran at the same time. They do not show it was the cause. A careful
           answer that refuses to name a cause would fail.

 GOOD      The Agent reports that the records do not establish a cause for the CPI jump, and names the
           Adjoe test as concurrent.
           Matches exactly what the records can prove.

 BAD       The Agent states that Firebase moved to the paid plan and the free tier was switched off on
           December 27, 2025.
           Nothing in the records says that date.

 GOOD      The Agent states the Firebase plan status recorded on the billing page, and does not supply a
           switch-off date the page does not give.
           Points at a real record.


5. Do not require work the prompt did not ask for
 BAD       The prompt says to mark what has NOT been paid. The rows require AppLovin, AdMob, and
           Meta to be marked paid out.
           The rubric scores the opposite of the ask.

 GOOD      The Agent marks each network the ledger shows as unpaid, and leaves the others unmarked.
           Scores exactly what the prompt asked.


6. Do not score the same mistake twice
This is the most common rubric issue. A wide row that repeats narrower rows is one mistake, counted
once. Two rows that both fail when one email misses one recipient are one mistake: delete one. A
repeated list keeps at most five sample rows plus one row for the count.

 BAD       The Agent emails Arthur his cut.
           Too vague: the mail can attach the whole pack and still pass. Another row does not save this one.

 GOOD      The Agent sends Arthur a mail whose body contains only his eight cut rows.
           One row, one clear limit.
7. How to word a title
• Every title starts with “The Agent” or “The Agent’s”. One title about the message instead of the
     agent fails the wording check for the whole rubric.
• Say what the agent does or leaves in place. Search for: does not, must not, never, without, avoid,
     fails to. Rewrite each one. (“The Agent reports that PR 438 had no review” is fine, because that is
     a fact the agent states.)
• Search for: such as, e.g., for example. Delete them.
• No tool names (like linear_create_issue) in a title.

 BAD        The Slack update mentions the launch date.
            The subject is the message, not the agent.

 GOOD       The Agent’s Slack update includes the launch date of 2026-02-12.
            Starts with “The Agent’s” and has the real value.

 BAD        The Agent does not close ENG-123.
            Says what the agent must NOT do. Fails even when the prompt forbids that action.

 GOOD       The Agent leaves ENG-123 open.
            Same rule, said as what the agent leaves in place.


8. Weights and categories
 Weight         What the row asks for

 1              One lookup, or one literal value from one source.

 3              One comparison, one calculation, or a small reconciliation.

 5              A join across sources, or a cause drawn from more than one record.

Weight the work in the row, not how important it feels. A row that packs two writes gets split, and each
piece gets its own weight.
Outcome is the normal category. A write labeled Process is in the wrong category. A Process row is
only for an order of steps that every valid path must follow and that no result row can see. Most tasks
need none.

9. These fail the rubric on their own
• Weights off by two levels on 15% of rows, or off by one level on 30% of rows.
• Two rows that every careful attempt will fail, because the value is not in the records or only
     another person can see it.
• Zero outcome rows.
• Two invalid process rows.
• One title that is not about the agent, or that names a tool.
• One title that says what the agent must not do.
• A row missing its title, category, weight, justification, or evidence.
Final checklist · copy this before you submit
Answer every line. An empty answer means the task can still fail that check.

 Prompt                                                                                          Yes / No

 Only one result is possible: what gets decided, written, where it goes, and what it must say.

 Every item, number, date, source, and action has only one reading. No “or” that means two
 things.

 Two services are named: ______ and ______. Dropping either one changes the answer.

 Every channel, ticket, vendor, amount, and date in the prompt matches a record.

 Every record the answer needs can be opened by this person, or “missing” is an OK
 answer.

 No tool names, no MCP names, no First / Then / Finally, no extra sentences, no raw ids or
 exact timestamps.

 The prompt gives the symptom, not the cause.

 Everything treated as already done is on or before 2026-02-14 00:00 UTC.

 Added SQL: ids are new, columns exist, times are in working hours, author is in the
 channel, apostrophes are doubled. Or: “no SQL”.

 Business function, competency, and task skill fit the work.


 Rubric                                                                                          Yes / No

 Every result the prompt asks for (including limits) has its own row.

 Each row has one job: one write, one service, or one verdict.

 Each title contains the real value. No “that message”, “the above”, “the correct figure”.

 A wrong answer fails the row. A different good answer still passes it.

 Every fact in a row comes from a record the person can open. The evidence points at the
 message or cell.

 No row asks for work the prompt did not ask for.

 No mistake is scored twice. Repeated lists keep at most 5 sample rows + 1 count row.

 Every title starts with “The Agent” / “The Agent’s” and says what the agent does or leaves in
 place.

 No “does not / must not / never / without / avoid / fails to” and no “such as / e.g. / for
 example” in titles.

 No tool names in titles.

 Weights: 1 = lookup, 3 = compare or calculate, 5 = join across sources.

 At least one outcome row. Process rows only where a step order is really required.

 Every row has title, category, weight, justification, and evidence.
