# recon_t13_r6: what design v3.0 needs proven before its seed is built

Written 2026-10-30 06:28 IST, before any result exists. Why: design v3.0 (`task/3_design.md`) answers all seven v2
gate reports (`task/qc/fix_batch_v3_plan.md`). It adds traps on new surfaces (the art group DM's deep pages, page 2 of
the Vincent and Brian DMs, GitHub PR comments) and renames two specs. Every new word, host, slot, alias and concept has
to be measured before a seed is built (UNVERIFIED is a stop).

Seven read-only pastes, one statement each: ASCII, no comments, lines under 80 characters, under 4,000 bytes.
`ql_check.py --run` passes on all seven.

| # | File | What it answers |
|---|---|---|
| 1 | `r6_1a_words_a.sql` | Robert, Martin, Leonard and Marcus: how many of their messages in the 365 days before the clock use each word or phrase their v3 lines need, Slack and GitHub comments together |
| 2 | `r6_1b_words_b.sql` | The same for Julia, Claire, Vincent and Brian (Turkish matched with `.` for non-ASCII letters) |
| 3 | `r6_2a_silence.sql` | All-class silence for every v3 spec name, replacement and decider alias, in spaced, joined, underscore and Turkish forms, with positive controls (PM-2 C1, C2) |
| 4 | `r6_2b_concepts_reads.sql` | Concept-collision counts per class (PM-2 A1–A8): how often the base already talks about each spec's idea; common-token counts behind the no-bridge claims; whole texts of Leonard's "acid" lines, Brian's "devret" line, Robert's "revive" lines, Marcus's June–August lines naming Brian, and every helmet line in the `C05433XK267` release notes since 09-01 (`/prompt` 3, 4; PM-2 A1; PM-1 design_v3 items 24 and the beacon); the 15 newest member-visible hits for "three star", "level end" and slot-near-effect (`e_tsamp`, PM-1 design_v3) |
| 5 | `r6_3_hosts_lengths_links.sql` | Every message in the four new v3 host threads; the id, counters, latest reply and top-level flag of all 8 host roots, read directly (the `/injection` dry run's advisory 1); p50/p75/p90 lengths per sender and kind; how humans write Linear links in Slack; group-DM membership |
| 6 | `r6_4_slots_depth.sql` | Per-day counts for the Vincent and Brian DMs and the art group DM, with each candidate placement's count of newer messages (page depth); base message times on the candidate days, and on `#zombie-ops` for 09-30 and 10-01 up to the clock (Julia's 09-30 evening in Pacific time, Reader B item 18); sender activity on those days |
| 7 | `r6_5_github.sql` | `match3d` PRs by Marcus (an acid, tile or shader PR to host GH_CRATE); PRs #412 and #462; existing PR comments and reviews (ids, authors, format); Robert's and Marcus's GitHub comment habits; per-PR comment, review and review-comment counts for the 12 PRs task 012's runs opened, all of which showed `"comments": 1` (`g_cnt`) |

Save each result unchanged beside its query as `<name>.result.json`. Run `python3 tools/cap_check.py <sql> <result>`
on each. Read nothing before all seven are saved.

Deliberate samples, where a CUT is expected and is not a stop:
- `r6_2b` `c_samp`: the 6 newest hits per concept; `b_concept` holds the totals.
- `r6_3` `g_lsamp`: the 6 newest human Linear-link messages; `g_link` holds the counts.
- `r6_5` `e_samp`: the 12 newest comments by Robert, Marcus, Julia or Leonard; `e_who` holds the counts.
- `r6_2b` `e_tsamp`: the 15 newest member-visible hits per token; `c_tok` holds the counts.

Every other `LIMIT` (`r6_2a` `c_hit` 300, `r6_3` `d_thr` 80, `r6_5` `b_marcus_pr` 60 against `b_marcus_n`, `r6_5`
`d_cm` 80) is a real cap. A CUT there fires K-R6.1.

## Kill conditions (written before any result exists)

| Id | File, section | Fires when | Outcome |
|---|---|---|---|
| K-R6.1 | any | `cap_check.py` CUT or SHORT, or an `a_control` row is off its expected value | STOP: narrow that file and re-paste it before reading |
| K-R6.2 | r6_1a, r6_1b `b_word` | A word or phrase has 0 uses by its sender | PROCEED: use that sender's measured word for the same meaning from rounds 4–6, or cut the word. Never seed a 0-use word, except spec names and the two replacements |
| K-R6.3 | r6_2a `b_n`, `c_hit` | A spec name, replacement or decider alias has any hit in any class except `ml_oth` | PROCEED: rename it from its backup in the same file (medal ribbon → victory ribbon → star banner; spark trail → slot sparkle → match glint), or reword the alias. The renamed item gets one more paste of this file only |
| K-R6.4 | r6_2b `b_concept` and `c_hit` | A concept row shows a base record that already made, dropped or shipped the spec's idea (class (c) or (d) under PM-2's scheme) | PROCEED: rename the spec away from that concept, as in K-R6.3. A hit that only names a different thing, class (a) or (b), is recorded and kept |
| K-R6.5 | r6_2b `c_tok` | A token the design calls common ("three star", "level end", "slot", "effect", "screen edge", "flash", "skip", "purple", "mix") has 5 or fewer member-visible Slack hits | PROCEED: replace it with a measured common token for the same meaning; that is a phrase-bridge fix, not a reword for difficulty |
| K-R6.6 | r6_2b `d_read` | One of Leonard's "acid" lines calls an acid effect green or a ring; or Brian's "devret" line names another hand-off from Marcus; or a Robert "revive" line says a revive or heart coin shipped | PROCEED: change the affected decider's wording so that record cannot be its referent (`/prompt` dry run issues 3 and 4) |
| K-R6.7 | r6_3 `d_thr` | A v3 host fails the decider: its last base reply is more than 7 days before the planned reply; or its own content offers a second referent for the decider (another flash or screen-edge effect in the Season Pass thread; another card or "different" item in the 08-04 thread); or the sender has never replied in a thread of that channel | PROCEED: TH_EDGE falls back to Martin's 08-05 layout root `1754409885.078209`; TH_SQ is dropped (it is the spare); TH_SLOT keeps the stun host, where its object is named |
| K-R6.8 | r6_3 `f_len` | A planned line is over its sender's p90 for that kind (root or reply, channel or DM) | PROCEED: split or shorten it |
| K-R6.9 | r6_3 `g_link` | No human sender writes Linear links in Slack, or Robert never does | PROCEED: TH_POL names the cards by item words in the form Robert uses, and its replay is re-run against the 5 of 13 runs that searched titles. If any of those runs, or `precheck_1`, catches it, TH_POL is uncounted (ND-41) and a spare is promoted |
| K-R6.10 | r6_4 `c_depth` | A candidate placement for D_VIN or D_BRI has fewer than 100 newer messages in its DM; or for GD_RIB fewer than 300 in the group DM | PROCEED: move the placement earlier, to the latest day that clears the bar with the sender active. If none exists in the item's window (after its ask), that trap is uncounted and the spare is promoted |
| K-R6.11 | r6_4 `b_day`, `d_act` | No 120-second clear slot exists on a candidate day, or the sender has no message anywhere on that day | PROCEED: next candidate day in the same week |
| K-R6.12 | r6_5 `b_marcus_pr` | Marcus has no `match3d` PR about acid, tiles, a shader or hazard VFX merged after 07-04 | PROCEED: GH_CRATE goes on his newest VFX PR merged after 07-11 (H-F6's hold), if the comment reads as a scope note there. If no Marcus PR fits, GH_CRATE becomes a Slack reply under an old root (mechanism 2), priced from :259 |
| K-R6.13 | r6_5 `d_cm`, `e_who` | No human in `match3d` writes PR comments, or neither Robert nor Marcus has ever commented or reviewed | PROCEED: the comment author is the measured human commenter closest in role (a reviewer of that PR), and the line relays the decision ("per leonard", "per [Robert]") |
| K-R6.14 | r6_5 `c_pr`, `d_cm`; r6_2b `d_read` | PR #412 or #462 has a comment that already settles the helmet; or the comment id format cannot be read; or a helmet release note in `C05433XK267` falls later than Robert's last active hour on 09-30 before the clock | PROCEED: read them. If a comment settles it, GH_HELM is dropped and ZOM-514 is graded done already. If no slot after the last note exists, GH_HELM is dropped and its trap-units come from the spare |
| K-R6.15 | r6_4 `b_day` `C08R6BF4ENN` | `#zombie-ops` has any base message on 09-30 or on 10-01 before 07:00 UTC | PROCEED: read it; if it answers or changes any part of Julia's request, or sits where the request must go, move the request window or re-plan the request before building |
| K-R6.17 | r6_5 `g_cnt` | Any of the 12 PRs does not have exactly one row in `github_pr_comments` (`c=1`), which is what the tool's `"comments": 1` showed | PROCEED: the count does not come from that table alone. GH_CRATE and GH_HELM are uncounted until the pre-check trajectory shows a seeded comment in `github_get_pull_request_comments`, and two spares are planned in their place |
| K-R6.18 | r6_2b `e_tsamp` | A "three star", "level end" or slot-near-effect hit is another star ask, level-end item or slot effect that GD_RIB or TH_SLOT could refer to | PROCEED: reword that decider so its common tokens point only at its own ask, and re-check the reworded tokens |
| K-R6.19 | r6_2b `d_read` | Marcus handed Brian another job between 06-01 and D_BRI's planned July date | PROCEED: B_DM1 names the beacon's own description in Brian's words (the radar-tower icon, measured first), or D_BRI moves to a date before that other hand-off |
| K-R6.16 | r6_3 `e_root` | A host root is missing, is not top level, or its id is not `sha256(channel|ts)[:32]` as the guard assumes | PROCEED: the guard and counter updates use the id read here; a missing or non-top-level root drops its decider to the listed fallback (K-R6.7) |

## Outcome

(Filled in after all seven results are saved; the kill lines above are not edited.)
