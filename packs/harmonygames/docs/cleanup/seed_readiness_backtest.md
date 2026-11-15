# seed_readiness back-test on six archived tasks (2026-11-07)

`tools/seed_readiness.py` was built and checked on task 015 alone. This back-test runs its neighbour scan on every
archived task that has a final seed, a manifest (or a design table of graded records) and a final rubric on a universe
date the local dump holds, and scores it against the causes of the carve-outs those tasks' final rubrics carry.

**Result.** After the parser was generalised and five key changes kept, the scan catches 6 of 19 record causes (5 on
the cause record itself, 1 in the same conversation) and raises 42 rows that turned out harmless, against 3 caught and
132 harmless with the parser change alone. The tool as committed before this work caught 2 (both on task 015) and read
no graded record on the other five tasks. Every kept change improved the six-task totals; task 015's results are
unchanged by the tuning.

| Task | Records scanned | Caught: before (HEAD) | Caught: parser only | Caught: after | Missed after | False alarms: before / parser only / after |
|---|---|---|---|---|---|---|
| 009 Douglas, Linear cleanup | 24 | 0 of 4 | 0 + 1 adjacent | 0 + 1 adjacent | 3 | 0 / 33 / 10 |
| 011 Claire, round-3 board kit | 17 | 0 of 3 | 0 | 2 | 1 | 0 / 12 / 0 |
| 012 Claire, October roadmap lock | 18 | 0 of 3 | 0 | 0 | 3 | 0 / 14 / 0 |
| 013 Claire, October art sprint plan | 24 | 0 of 3 | 0 | 1 | 2 | 0 / 20 / 4 |
| 014 Simon, Q4 data tool plan | 28 | 0 of 4 | 0 | 0 | 4 | 0 / 28 / 3 |
| 015 Simon, privacy request backlog | 61 | 2 of 2 | 2 | 2 | 0 | 25 / 25 / 25 |
| **Total** | | **2 of 19** | **2 + 1** | **5 + 1** | **13** | **25 / 132 / 42** |

"Before" read 0 graded records on tasks 009 to 014, so it raised no rows there: its zero false alarms on those tasks
are silence, not precision. Of the 13 misses, 11 rest on records the dump holds; one is a graded record's own wording
(014 N1) and one sits in mail attachments the dump does not hold (014 N2).

## Scope

| Task | In | Why |
|---|---|---|
| 009, 011, 012, 013 | yes | seed, manifest, final `9_rubrics.json`; universe 2025-10-01 |
| 014 `6ae4e296…` | yes | same; its manifest has no `role` column, so graded records come from the design's items and TRAP PLAN |
| 015 `6aea4c1e…` | yes | the task the tool was built on, kept so tuning cannot regress it; its manifest is stale against the archived seed (79 graded Gmail records missing by id) |
| 010 | no | expired before a rubric: no `9_rubrics.json` |
| 001–007 | no | universe 2026-02-13/14, not loaded locally (`localdb.py status` holds only 2025-10-01); 002–007 also have no seed manifest |

Views come from the local dump on a seeded copy (`localdb.seeded_db`); the base databases were never written. The
archive folders were only read.

## Method

**Parser (step 1).** The five other manifests use four layouts: a `Seed | role | id | ts | channel` table with texts as
bullets (011–013), the same without `role` (009), per-block tables with text in a column plus Gmail and Linear tables
keyed by subject and ticket (014), and task 015's `name | role` tables with a work-items table. The parser now takes
any table with a name column (`name`, `seed`, `key`, `ticket`) and a locator column; a role-less record is `decider`
when a `decided by` or `deciding record` cell or a TRAP PLAN row names it (stems such as `S6` and ranges such as
`S10a–c` expanded) and `graded` otherwise; work items come from the design when the manifest has none (009, 014);
records are found by id, by (channel, ts), by Linear identifier or by mail subject and day; the persona's address falls
back to the assignment's most frequent address matching the persona's first name. Nothing names a task.

**Carve-outs (step 2).** Every final-rubric row was read and put in one class: **T** a carve-out on a counted or spare
trap; **N** a carve-out whose cause is a record in the persona's data; **D** a design or rule choice with no record
behind it (ticket granularity, count rules, rule-derived alternatives, accepted extra true content); **F** an accepted
wording of one answer (name forms, thread or new message, a forward or a new mail). Only N causes are what the
neighbour scan is for, so only they are scored. Causes come from each task's `0_STATUS.md`, readings files, rubric
eval reports and fix lists (cited per cause below). The labels are in `CAUSES` and `CARVE_ROWS` of
`seed_readiness_backtest.py`; one reader made them.

| Task | Rubric rows | T | N | D | F |
|---|---|---|---|---|---|
| 009 | 38 | 0 | 5 | 4 | 1 |
| 011 | 29 | 0 | 3 | 1 | 3 |
| 012 | 36 | 1 | 4 | 0 | 7 |
| 013 | 33 | 3 | 3 | 3 | 13 |
| 014 | 163 | 0 | 12 | 42 | 25 |
| 015 | 85 | 0 | 3 | 21 | 5 |

**Scoring (step 3).** A cause is *caught* when a scan row is the cause record (exact), or a record in the same
conversation within 24 hours that the scan ties to the same graded record or work item (adjacent: the author reading
that row lands on the cause). A *false alarm* is any row not prefilled `HARMLESS: auto` that points at no cause: each
shipped without a seed change, so each was harmless. In 015, 20 of its 25 are seeded records of the design (the author
disposes them in seconds); in the other tasks they are base records.

## Causes, task by task

| Cause | Rows | What | Source | After |
|---|---|---|---|---|
| 009 N1 | 2 | Douglas's other "we deployed a fix" reply in `#zombie-bugs` (08-06) beside S2a | `/rubric` run 1, R2 | missed |
| 009 N2 | 6 | Douglas's and Vincent's other 09-30 messages in their DM (ZOM-563) | run 1, R6 | adjacent (Vincent's 09-30 line naming ZOM-563) |
| 009 N3 | 28 | PR #57 / #78 bot cards and Douglas's 06-14 second Nakama URL beside S16 | run 1, R28 | missed (bot cards have empty text in the dump) |
| 009 N4 | 31, 32 | ENG-2277 rule-3 fork: Blake's 07-28 offer, the `#builds` negative-lives hack | run 1, R31/R32; status 10-23 09:55 | missed |
| 011 N1 | 15 | open parent card ZOM-137 FOOD ITEMS beside the five open fruit and veg cards | status 10-27 17:55 | caught (family) |
| 011 N2 | 16 | canceled siblings ZOM-153 Onion, ZOM-157 Cauliflower | status 10-28 03:32 | caught (family) |
| 011 N3 | 27 | Claire's "I'm adding backpack to the list" in Robert's 07-28 list thread | rubric plan; request S0h | missed |
| 012 N1 | 21 | ZOM-137 parent card | rubric runs | missed (CBd names no card, no claim table) |
| 012 N2 | 21–23 | ZOM-153, ZOM-157 canceled | rubric runs | missed (same) |
| 012 N3 | 34 | the backpack line | carried from 011 | missed |
| 013 N1 | 4 | the backpack line | rubric runs | missed |
| 013 N2 | 12 | Marcus's seeded hand-off S-L4 beside TH_RADAR (maker split) | rubric runs, R12 | missed (two seeded records, no shared key) |
| 013 N3 | 14 | ZOM-137 parent of TH_POL's ZOM-148 and ZOM-151 | rubric runs, R14 | caught (family) |
| 014 N1 | 45, 75, 77, 79, 81, 141 | S1 and S2 give a day of the month without a month: October or November | status 11-03 05:25; run 5 item 9 | missed (the record's own wording) |
| 014 N2 | 5, 127 | base attachments list a third project, zombie-match-3d | status 11-02 09:50 | missed (attachments are not in the dump) |
| 014 N3 | 52, 57 | the 2025-03-24 Firebase Blaze upgrade mail: a notice or not | status 11-03 18:15 | missed |
| 014 N4 | 52, 55–57 | one notice in two or three mails (Gemini, daily limit) | design §4b, `/prompt` run 1 | missed |
| 015 N1 | 46 | Q09b, the player's second mail in the thread | trap plan Q09 row | caught (id) |
| 015 N2 | 48, 53 | A2's second mail to Simon, outside the manifest | rubric rows 48, 53 | caught (id) |

## Tuning trials

Each change was scored alone on the same saved views, against the parser-only baseline (3 caught, 132 false alarms),
and kept only if it improved the six-task totals.

| Change | Caught | False alarms | Tasks it moved | Kept |
|---|---|---|---|---|
| Request cues only when an ask or the request itself reads like a contact request | 0 | −74 | 009, 011, 012, 013, 014 | yes |
| `date+sender`: "the 22nd" needs a contact word, as a month and day already did; never from an automated sender | 0 | −13 | 009, 012, 013, 014 | yes |
| `family`: a Linear card a graded record or work item names brings its parent and its siblings that are neither done nor in the named cards' state | +1 | +6 (+5 once a done parent is skipped too) | 009, 013 | yes, with the next row |
| ...plus IDs in a manifest table keyed by record names (`Seeds \| Claim`) and `ZOM-147/148` shorthand | +3 | +5 | 009, 011, 013 | yes |
| A work item's own ID in an automated notification or a bot post is no key | 0 | −6 | 009 | yes |
| A work item's own Linear ticket, touched only by the records that decide it, is prefilled `HARMLESS: auto` | 0 | −2 | 009 | yes |
| GitHub PR and issue URLs as `id` keys | 0 | +1 | 009 | no |

The last two kept rows moved only task 009, the one task whose work items are Linear tickets; they changed nothing on
the other five. The family key's gain rests on one base structure: tasks 011–013 share Claire's FOOD ITEMS cards, so
its three catches are one recurring pattern, not three independent ones. Its five harmless rows are two open parent
cards and one canceled sibling of 009's tickets, and the two canceled siblings in 013, whose rubric did not need them.
The first trial also flagged a done parent card in 009; skipping done parents, as done siblings already were, took it
out and lost nothing.

**The `--check` carve-out detector**, read against the same labels (rows flagged out of rows in each class):

| Detector | N | T | D | F | no carve-out |
|---|---|---|---|---|---|
| before | 8/30 | 4/4 | 52/71 | 2/54 | 2/225 |
| after: "kept out" and "left out" added | 15/30 | 4/4 | 54/71 | 2/54 | 2/225 |

The added pattern finds the exclusion rows of 011–013 ("with ZOM-137 kept out of", "with the backpack left out of")
and flags no wording-only or plain row. The skeleton brief now lists "kept out of" beside the other words.

## What the scan cannot see

- **Semantic forks** (009 N1, N4; 014 N3, N4): a second record that settles the same item in other words. No shared ID,
  name, phrase or date ties them; a word-overlap key wide enough to reach them would flood every task.
- **A graded record's own wording** (014 N1): "by the 20th" with no month is one record read two ways. The skeleton
  brief is the check that reaches it.
- **Records with no key at all** (the backpack line in 011–013; CBd in 012, which names no card): a seeded or base line
  that names neither the item nor its IDs.
- **Data outside the dump** (014 N2 attachments; 009 N3's bot cards, empty in the dump).

## Reproduce

```bash
python3 docs/cleanup/seed_readiness_backtest.py                       # the after table (builds the views once, about 2.5 min a task)
git show <rev>:tools/seed_readiness.py > /tmp/sr_old.py
python3 docs/cleanup/seed_readiness_backtest.py --tool /tmp/sr_old.py  # any older version on the same views
python3 docs/cleanup/seed_readiness_backtest.py --carve                # the carve-out detector table
python3 docs/cleanup/seed_readiness_backtest.py --rows                 # every row with its cause or FA mark
```

Views are cached in `~/.cache/seed_readiness_backtest/` (`--corpus-dir`), so tool versions score on identical data. The
tool's self-test gained a fixture from task 013 (`tools/tests/fixtures/seed_readiness_t013/`: the family rows, the cue
gate and the date+sender change on real records) and an inline manifest in task 009's role-less shape.
