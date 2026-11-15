# The citation and blind-spot inventory question (OC-85)

Sent once at design, before seeding, as a numbered follow-up in the recon chat. Its answer is saved unchanged as
`task/sandbox/<date>/inventory_reply.md` before it is read. Kill conditions go in that folder's README before the
result, as for every round. It replaces the per-item SQL sweeps of task 009 (`h7_18`–`h7_33`), whose job was this
inventory, done one finding at a time.

Why the sandbox: the platform's eval passes search the same raw export (`deep_recheck.md`, "Pass inputs"). Every
record listed here is one an eval can find. A comment row that accepts fewer, or more, of them is the finding.

## Fill

- `<ITEMS>`: every graded item, with id, title, filer and the item's two or three title words.
- `<PERSONA_ID>`: the persona's Slack id.
- `<WINDOW>`: the universe's history window, for example 2025-01-01 to the clock in UTC.

## Text (send as written once filled; no `--` comments, no SQL)

```text
N. One more numbered follow-up, find only, nothing written. Use the export under Universe_SynthCut/ (Slack incl.
attachments and canvases, Linear, GitHub data.json incl. commit_map and the git objects, Confluence). Paste
everything here in the chat as CSV blocks (no files). Times in UTC. Keep text whole up to 400 characters (whitespace
collapsed). Only conversations <PERSONA_ID> is a member of, plus GitHub, Linear and Confluence.

For each item in this list: <ITEMS>

a. Every Slack message, thread reply, canvas or attachment in <WINDOW> that names the item's id, links its Linear URL,
   or contains two or more of its title words: channel id, channel name, ts, thread_ts, user id, text.
b. Every message by the item's filer, and by the persona, in the item's channel or in a DM or group DM between them,
   that mentions the item's subject: same columns. Include replies under old thread roots.
c. Linear: the item's fields, labels, comments, attachments, links, relations and any history the export holds.
d. GitHub: every PR, branch and commit (git objects, commit_map and the commits list) whose title, body, branch name
   or message mentions the item's id or title words: repo, number or sha (with any mapped sha), author, dates, state,
   branches containing it, title or message, whether it is in the commits list.
e. Confluence: every page or comment that names the item: page id, title, version, date, the sentence.
f. Every other identifier any of these records carries for the same object: a second sha, a short sha, a permalink
   form, a forwarded or shared copy in another conversation.

Nothing else, no summary.
```

## Reading the answer

- For each item, mark the deciding record, the stop answer, and every record a run could cite as the reason.
- An item with more than about three citable records for its comment row is not a trap ticket (OC-86 a). Grade its
  state only, or change the seed so one message decides it.
- Every alternate identifier becomes an accepted form in its row (task 009 R32: 874c672e or 5c68be4b).
- Records that look like a reason but back none (a reply about another bug, a bot relay) go in the row's evidence
  under "backing neither reason".
