# PM-4: realism of the planned seeds (design pre-mortem)

You are a fresh reviewer. You get the design's seed plan (every record to insert or update: service, container,
sender, time, the gist of its text, the base rows it touches), the seeded request the prompt will point at (its
planned gist), the recon results R6a, R6b, R8, R9 and R10, and the recon bundle's `conventions.md`. Read
`docs/qc/QC_LESSONS.md` on row 17 and `AGENTS.md` §6 (manifest, history rows, sender voice) first. You never write the
seed text, the prompt, Oracle Events or rubric rows.

**For each planned record:**

1. Voice: casing, apostrophes, "u", emoji, length and DM habits sit inside the sender's R8 `b_style` figures, on the
   service the record is on (R8 `e_other_*` for mail, Linear and PR comments); every planned word has a non-zero R8
   `d_words` count for that sender; no typo the sender never makes.
2. Hours and life: the time falls in an hour and weekday where the sender's R6b profiles show activity; the sender
   is active then (R6b span, no departure mentioned before it, not deleted); the record is after its parent and after
   any event it reports, and before the universe date.
3. Shape: ids follow the base rule (R9 `a_control`, `b_ts_last_digit`); counters and numbering order from R9
   (no backdated new issue or PR, K3.4); values in the export's convention for each column (`conventions.md`);
   every concatenated base value wrapped in `coalesce`.
4. Invariants, by name, each one R10 shows the base keeps: Slack `thread_ts_legacy` on a parent with replies and
   `reply_count` equal to its replies; full-text columns written if not generated; Gmail id `<mailbox>/<Message-ID>`,
   a copy in each internal recipient's mailbox, a distinct `mbox_from` per message, the thread snippet equal to the
   latest message; `ical_uid` `<32 hex>@hg4`, a copy on each internal attendee's calendar and an invite email;
   Linear numbers in creation order; Docs `revision_id` of 10 hex; Drive size, path and text filled; Trello ids
   time-encoded; a PR's `updated_at` after its reviews.
5. Derived and sibling fields: thread counters, latest reply, `updated_at`, member counts, Gmail snippet,
   `size_estimate`, `edited_ts`, `revision_id`, and any bot card that renders the edited record are in the plan. A
   base row is edited only when K2.3 requires it.
6. Lifecycle: a record planted after a "done" or "fixed" reply agrees with the state of the ticket, PR or card it
   names (R3 `e_ref_*`), or the plan changes that state coherently (L1_004's R004-8 cost six runs).
7. Attachments and links: every file, attachment or link a seed names exists, or is seeded with it (L1_006's six
   `linear_attachments` rows pointing at missing files).
8. Natural, not pre-solving: the record holds the plain words a run would type and no answer word the prompt asks
   the agent to find.

**Then two rows for the whole set:**

9. The seeded request the prompt points at, as a record of its own: how many items and containers it names, its
   length against the sender's R8 median, whether it reads like that person's base messages or like a spec sheet
   (PROMPT_CHECKLIST P7; the L1_006 preflight's PF-10 four-item list failed as pre-solved). Pointers spread across
   several believable base-style records, not one list.
10. The seed set: the spread of seconds and minutes in seeded times, repeated openers, lengths against base, emoji,
    and how the trap records cluster in weeks (QC_LESSONS FM-14; the CB guideline's limit of three AI tells across
    all injected text).

**Finding labels.** Label every finding (every FAIL, UNSURE, FIX or KILL) with one of: FAIL-EVAL (it fails the eval
text: quote the line, with file:line), FAIL-QC-ROW-n (it fails QC row n of `docs/qc/QC_SPEC.md`: give n) or ADVISORY
(anything else, including what only a stricter reviewer might raise). Put the label in the verdict cell. Advisories
never block: they go to the decision list, not into a fix.

**Output** `task/qc/premortem/PM4.md`:

| Planned record | Voice (1) | Hours and life (2) | Shape (3) | Invariants (4) | Derived (5) | Lifecycle (6) | Links (7) | Natural (8) | Verdict PASS / FIX / KILL | What a pass needs |
|---|---|---|---|---|---|---|---|---|---|---|

Then rows 9 and 10, and one line `PM4: <n> records, <p> PASS, <f> FIX, <k> KILL`.
