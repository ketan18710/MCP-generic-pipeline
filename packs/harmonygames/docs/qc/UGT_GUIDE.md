# Unique Ground Truth: what fails, and how to prevent it

Unique Ground Truth is the rule that a task has one required outcome. Two reasonable readings are allowed only when they produce the same decision, the same writes, and the same required contents. Wording can differ. The destination being the same is not enough if the contents differ.

This dimension scores **5** or **1–2**. There is no 3 or 4. If it fails, that score is the prompt score whenever it is the lowest dimension.

A reading is reasonable when a careful person can support it from the prompt and from records the persona can actually see. The more likely reading does not win by itself. Something in the prompt or in those records has to rule the other reading out.

## The test before you submit

Write two readings.

| | Reading A | Reading B |
|---|---|---|
| Decision | What is true, or what gets decided | The other defensible version |
| Writes | Create, update, close, send, or do nothing | The other set of actions |
| Destination | Which doc, ticket, channel, or sheet | The other home |
| Contents | The facts that must appear | The facts that differ |

If any row differs, quote the sentence or the record that picks one side. If you cannot quote it, the task fails.

These do **not** fail:

- Two phrasings of the same facts.
- An open recommendation, when any answer inside a stated boundary is acceptable. The boundary has to be real. "Give me a recommendation" does not by itself make every recommendation correct if the records force one answer, and it does not make one answer correct if the records support several.
- A detail the prompt never asked for.

These do fail:

- Different tickets updated.
- A write in one reading and no write in the other.
- The same document with different required facts, numbers, or rows.
- Two homes for the same deliverable.

## 1. One report fits two items

A message names a symptom, a file, or a result, and more than one ticket, pull request, or card matches it.

**Bad**

> Mark done whatever already shipped. Someone said the new faces still cannot be paired in memory or river. Go by that.

**Why it is bad.** The note names no ticket. One ticket is about that symptom. A later pull request is about the memory and river screens. Attaching the note to the first ticket leaves those screens done. Attaching it to the pull request marks them broken. The prompt never says which match to use.

**Good**

> Mark done whatever already shipped. If someone reported it broken after the merge, attach that report to the ticket whose title uses the same words. Do not attach it to a later pull request just because the files overlap.

**Why it is good.** The rule picks one ticket without naming it. A careful reader cannot put the same note on both items.

## 2. A prepared file is treated as the event

A deck, a draft, or a ticket shows that someone prepared something. The prompt asks for something that happened: a conversation, a shipment, a decision.

**Bad**

> List every publisher we talked to about this game, and where each one stands now.

**Why it is bad.** Two publishers exist only as slide decks. Nothing shows an email, a message, or a reply. One reading includes them, because a deck means someone planned to talk. The other leaves them out, because "talked to" means a conversation. Both fit the sentence.

**Good**

> List every publisher we actually talked to about this game. A talk means an email, a Slack message, or a reply from them. A slide deck by itself does not count. Say where each one stands from the latest message.

**Why it is good.** The sentence says what counts. The deck-only names stay out, and there is only one list.

## 3. Two numbers, and no rule for which one

Two measurements, slices, or dates both answer the question. Each one changes the required figure or the required cut.

**Bad**

> The build has to come in under 90 MB. Tell me what we still need to cut.

**Why it is bad.** One report says 96 MB. A later measurement of the same build says 88 MB. Adding the same font puts one of those over the cap and the other under it. The cuts are different, and the prompt does not say which measurement to use.

**Good**

> Use the latest size measurement of the build we are actually shipping, then tell me what still has to come out to get under 90 MB.

**Why it is good.** "Latest" and "the build we are shipping" pick one row. Check that only one measurement meets that description. If two still do, the sentence is not finished.

## 4. A scope phrase that can stretch

Words like "everything on my plate," "the repos," or "the open items" cover a set the records do not bound.

**Bad**

> Clear everything still sitting on my plate before we shut down, and update whatever records need it.

**Why it is bad.** The note that triggered the task is about one game. An unpaid invoice is also waiting, and it is not about that game. One reading updates only the game. The other updates the invoice too. "On my plate" covers both.

**Good**

> Clear the items Arthur listed in his message this morning. Leave anything he did not list alone.

**Why it is good.** The set is the list in one message. The invoice stays out because it is not on that list. The prompt does not have to name the items.

## 5. The deliverable has two homes

The prompt says to write it down, track it, or post it, and more than one system or channel fits.

**Bad**

> Write up the open items in one tracker so we do not lose them.

**Why it is bad.** Google is about to be archived. Linear is the system being kept. A tracker fits either one. One reading creates a doc. The other creates Linear issues. The prompt never picks.

**Good**

> Put the open items on the existing Linear project. Do not make a Google doc. That drive is being archived.

**Why it is good.** One system is named, and the other is ruled out. The agent still has to find the project. The home is not a guess.

## 6. The verb allows two actions

"Wrap it up or flag it." "Update the tickets." "Reflect what will ship." One reading creates, closes, or reopens. The other only comments, or does nothing.

**Bad**

> Go through the leftover reviews and wrap them up or flag them.

**Why it is bad.** "Or" is a real choice here. One person closes the reviews. Another only adds a comment. Both did what the sentence asked, and the tickets end in different states.

**Good**

> If a leftover review already has an owner, comment on it and leave it open. If it never shipped and nobody owns it, close it. Do not do both.

**Why it is good.** Each item has one action. "Or" is gone. The rule is a test on the record, not a menu.

Use "or" only when both endings are acceptable and the later grading will accept both.

## 7. Two sources disagree, and nothing ranks them

An older log and a later recollection, or two people, say different things about the same fact. The prompt says to report what is true and does not say which source wins.

**Bad**

> Tell me which screenshots are actually live. Some of the old notes are stale, so go by what really happened.

**Why it is bad.** The store log kept set A. A later message, written from memory, says set B is live. Nothing after the log says the live set changed, and nothing says it stayed. "What really happened" does not pick the log over the memory. The same doc can name either set.

**Good**

> Tell me which screenshots are live. Use the store log. If a later message only remembers a different set, and no upload after the log says it changed, the log wins.

**Why it is good.** The prompt ranks the sources. Memory can still be mentioned as a disagreement. It cannot replace the log.

A missing later record is not a ranking. If you want the log to win, say so, or add a record that contradicts that exact claim.

## 8. The prompt and the message it points at disagree

The prompt assigns an action to one person or one outcome. The thread the agent is told to read assigns it to someone else.

**Bad**

> I am the second signer on the settlement. Read the wind-down thread and send it out for signature.

**Why it is bad.** The thread says the other founder is the second signer. The prompt says this person is. Both are in the materials the agent was told to use. One reading sends it to this person. The other sends it to the founder named in the thread.

**Good**

> The wind-down thread names the second signer. Use that name, even if I assumed it was me. Send it to the person the thread names.

**Why it is good.** One source is in charge. The prompt tells the agent to ignore the assumption. Read the thread before you point at it. If the prompt is supposed to win instead, say the thread is stale and name the part to ignore.

## 9. The fact needed for a single answer is not visible

The prompt asks for an exact figure or a specific write-up. The record is missing, or only another person can see it. Different substitutes then look reasonable.

**Bad**

> Tell me the exact amount each founder still has to cover, including every card charge and the open invoice.

**Why it is bad.** The card charges are not itemized anywhere this person can read. The invoice was emailed only to someone else. One reading guesses from a ledger total. Another leaves the invoice out. The prompt asked for one exact amount, and the records do not contain it.

**Good**

> Tell me the exact amount each founder still has to cover from the charges and invoices in my mail and the shared ledger. If a bill is missing from those, say it is missing. Do not fill it in from somewhere else.

**Why it is good.** The answer uses only records this person can open. A missing bill becomes part of the answer instead of a second invented number.

## 10. Overlapping labels

The categories in the request can describe the same item in more than one way.

**Bad**

> For each item, say whether it needed an approval nobody ever asked for, already has an approval nobody recorded, or has an approval that was never written down.

**Why it is bad.** Those phrases overlap. The same gap can be "nobody asked" and "nobody wrote it down." The row filed under one label is a different row from the same gap filed under another.

**Good**

> Use one label per item. "Not requested" means there is no ask in the thread. "Requested, not written down" means the ask is there and the approval file is empty. If both seem to fit, use "Not requested" only when no ask exists.

**Why it is good.** Each label is a check on a record, and the last sentence stops an item from landing in two buckets.

## What to do when you want more than one acceptable answer

Say so. State the boundary: any recommendation grounded in the listed facts, extra defects named in the same ticket, status written in the comment or in the description. Then the other review stages have to accept every answer inside that boundary.

Do not rely on a later rubric or oracle to pick the reading. Those are written after the prompt. They cannot make an open prompt unique, and they fail if they require one of the two readings.

## Author checklist

1. Write Reading A and Reading B using the table at the top.
2. For every difference, quote the prompt sentence or the visible record that kills one side.
3. Check the five spots that usually split: which item, which number, which set, which home, which action.
4. Check that a deck, a Done ticket, or a draft is not being asked to stand in for an event.
5. Check that a later memory is not the only support for a fact an earlier log contradicts, unless you have said memory loses.
6. Check that every record the answer depends on is visible to this persona.
7. If both readings are acceptable, write the boundary in the prompt, and keep it in the oracle events and the rubric.

## Appendix: the 23 fails these patterns came from

Each row is the newest saved prompt report for that task, except `…702`, which was scored in review and has no saved report yet. The score is the Unique Ground Truth score.

| Task | Pattern | What split |
|---|---|---|
| `…702` | Prepared file vs event | HOMA and UDO Games are only slide decks. |
| `…714` | Two sources, no ranking | Tile River log vs a later HexaSort memory. |
| `…70f` | One report, two items | The 21 November note fits ENG-2436, or ENG-2432 and ENG-2433. |
| `…70a` | Two numbers | 96 MB vs 88 MB. |
| `…834a` | Two numbers | All-country CPI and playtime vs the US slice and the design-doc playtime. |
| `…707` | Scope phrase | Combo Fighter only, or everything on the plate, including an unrelated invoice. |
| `…716` | Two homes | Tracker in Google, or in Linear. |
| `…718` | Two actions | Wrap the leftover reviews up, or only flag them. |
| `…71a` | Fact not visible | Per-founder amount depends on hidden charges and an invoice someone else received. |
| `…4671` | Two actions | Deliver the sheet, doc, and post, or only surface the findings. |
| `…ea6c` | Overlapping labels | The same approval gap can be filed under more than one bucket. |
| `…eaa5` | Prompt vs the message it points at | Arthur is the second signer, or Leonard is. |
| `…2a2e` | Two homes | The brief can go to different channels, or become a new doc. |
| `…2a50` | Two actions | Push the web game live, hand it to the LLC, or get out. |
| `…3958` | Two actions | EPI-20 stays Done, or it goes back to Todo. |
| `…3961` | Two actions | Create a post-mortem ticket, or only update ENG-2438. |
| `…3965` | Scope phrase | One repo on develop, or that repo plus the backend. |
| `…3968` | Scope phrase | Which Linear and Trello items get written is not fixed. |
| `…397a` | Fact not visible | The emailed numbers report is not in the mailbox. |
| `…80fd` | Two actions | Which Season Pass cards are cleaned up, and whether the blocker is created or reused. |
| `…8102` | One report, two items | The link-back comment goes on ENG-1391, or on ENG-1769. |
| `…8112` | Two homes | The continuity plan has no set place to be written. |
| `…8113` | Two homes | The hire-tracking cleanup has more than one possible home, and the existing sheet is not readable. |
