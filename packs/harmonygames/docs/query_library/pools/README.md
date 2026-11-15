# Pool templates (pipeline update P-1, P-2; PROPOSED until D-1 is adopted)

These templates pull pools once, at the start of a task, instead of measuring each draft's words, hosts and slots in
later rounds. The plan was the 2026-10-31 pipeline update (P-1 to P-7; on branch `v4-fast-sim`);
the evidence is the task 013 prototype, copied to `tools/tests/fixtures/frontload_task013/`.

| Template | When | What it returns | Status |
|---|---|---|---|
| `P0_size.sql` | end of round 1 | row counts and text bytes per member channel and month, per sender, per Linear team, per repo and year (PRs), per repo (commits), over everything the persona can see; the other pools are split from it so no file is expected to pass about 700 KB | new |
| `P1_vocab.sql` | round 3 | every word each sender used in the 365 days before the clock, with the number of their messages that hold it; apostrophes stay inside words | validated on task 013 (276 of 276 single-word checks), apostrophe change fixture-tested |
| `P2_profile.sql` | round 3 | per sender and place (home channel root/reply, other channels, DMs and group DMs with and without the persona): length p50/p75/p90, casing, apostrophes, mentions, ASCII share; UTC hours; weekdays; first and last message per day | validated (every saved profile answer matched) |
| `P3_container_dump.sql` | round 3, two or more files per large container | every message of one container in a date range: time, sender, thread parent, reply counters, full text, file names, and an `a_chan` row naming the channel | validated for `#zombie-art` (603 of 603 checks) |
| `P4a_window_times.sql` | round 3 | every member-visible message in the window, in time order: second-level time, sender, channel (a numbered dictionary) and thread parent (a back-reference inside the window, or `x<ts>`) | validated in its two-field form; channel and parent fixture-tested |
| `P4b_window_chunks.sql` | round 3, three files by `CHUNK_PREDICATE` (`^[a-g]`, `^[h-r]`, `!~ '^[a-r]'`) | every whitespace-delimited chunk with the messages it appears in (daily counts above 300); chunks over 80 characters are split at link punctuation | validated (49 of 52 exact depth items; the 3 misses were the long links this split now fixes, fixture-tested) |

Not built yet (P-3): the Linear and GitHub whole dump (with commits), the round 3b name-pool silence check and concept
sweep, and dumps of other containers. Each is validated against task 013's saved answers before use.

**Filling.** `P_examples.json` holds task 013's values. `WINDOW_EPOCH` is `WINDOW_START` in Unix seconds. Check every
filled file with `python3 tools/ql_check.py docs/query_library/pools/P*.sql --examples <fills.json> --run`, and the
templates' behaviour with `node tools/tests/test_pool_templates.mjs`.

**After the paste.** Save each result beside its query, run `tools/cap_check.py`, then
`python3 tools/pool_check.py --pools <folder> load` (parsed counts against each file's own count rows) before reading
anything. `pool_check.py` answers the standard questions offline (`word`, `depth`, `volume`, `day`, `thread`); its
`--self-test` re-derives task 013's saved answers from the fixtures.

**Known limits.** The word table answers single words; a pattern spanning words is reported as not answerable. Depth is
exact for a pattern without a space that touches no chunk with daily counts; otherwise it is a range. The window table
cannot give all-time counts, so the 5-hit bridge test (K-R6.16) uses the closing paste (plan P-4).
