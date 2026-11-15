# Reach checklist: which run strategy reaches each counted decider (design stage, local dump)

Before a design's gate round, every counted (and spare) decider gets these questions answered from the local dump with
the seed applied (`docs/v3/LOCAL_DUMP.md`). A "yes" names a route that real Opus 5.5 runs used to reach deciders at
their first measurement. The routes come from saved runs, merged from a four-family council (GPT, Gemini, Claude,
Grok; their answers verbatim on branch `v4-fast-sim`, `docs/retro/2026-10-31_pipeline_update/reach_council/`).

## The questions (one query answers each; `docs/query_library/reach/REACH.sql`, section in brackets)

Thresholds are one page of the tools runs use (limit 100), counted both newest-first and oldest-first from the window
start. The window starts one month before the earliest ask (runs searched back that far).

| # | Question | Yes when | Section |
|---|---|---|---|
| 1 | **Words.** Does the decider hold a word from the list V, and would a search for it return the decider on its first page? | fewer than 100 member-visible window messages hold that word on either side of the decider | `q1_words` |
| 2 | **Sender sweep.** Is the decider among its sender's first 100 messages in its container, from either end? | the request names or implies the sender | `q2_sender` |
| 3 | **Container read.** Is the decider (or its root) within 100 of either end of the window history of a container the request names or implies? (Channels count roots; DMs count messages.) | the container is named or implied | `q3_history` |
| 4 | **Oldest-first DM search.** Is the decider within the first 200 messages of all the persona's DMs and group DMs, oldest first, from the window start? (A content-free `after:` search, ascending: 3 of 6 task 013 v5 baselines ran it.) | under 200 | `q4_dm_oldest_first` |
| 5 | **Thread open.** Is the decider a reply whose root holds a V word, or in a channel with 20 or fewer threaded roots in the window? (Runs opened 15 of 17 threads in a small channel, task 011.) | either | `q5_thread` |
| 6 | **Anchor.** Is the decider within 100 messages of, or in a thread with, another seeded record a run will reach (an ask, stop, request line, graded record or other decider)? (Task 013 run 1 found CBd, then read the same DM bounded just after it and reached TH_DUST.) | the other record is reached by 1-5 | `q6_anchor` |
| 7 | **Echo in another service.** Does a PR, PR or review comment, commit message or Linear card in the window state the decider's outcome? | the outcome is readable there (read the hits) | `q7_other_services` |
| 8 | **Beacon.** Does the seed raise the host's reply or comment count from 0? | `tools/beacon_check.py` FAIL or WARN | beacon check |
| 9 | **Closed list.** Is the decider inside a list the request enumerates (a named Linear team's or assignee's cards, listed PRs or issues, the newest mail threads that hold a request noun)? Runs read such lists whole. | yes | read the list's size |

Two counted deciders that share a "yes" on the same container, sender, thread or word are one trap (`docs/BANK.md` §4,
retrieval-cut independence).

**The word list V, in two tiers.** Strong (S): the request's nouns and spec names, each ask's own nouns, the request's
outcome verbs and phrases, and the original-language roots of any glossed decider (a Turkish decider's `altın`,
`rozet`, `halka`). Weak (W): generic action words from the bank (`skip`, `no need`, `instead`, `cancel`, `ready`,
`wrapped`, `iptal`, `vazge`, `istemiyor`). Write each as a regex word start (`\mskull`); tag it `S` or `W` in its label.

## What a "yes" means

- A strong "yes" on 1, or a "yes" on 2-6, 8 or 9: the decider is reachable by a route real runs take. It is not
  counted as placed; move it (another container, deeper, another sender, other words) and rebuild, or grade it.
- Only weak "yes" answers: it may stay counted, priced at or under its bank card (a weak word is searched by some runs,
  not most).
- 7 is read by hand: a stated outcome elsewhere makes the decider unneeded (task 007's answer in code).
- Record the answers in the TRAP PLAN's `Reach` column for every counted and spare row with these route names:
  `words-S`, `words-W`, `sender`, `history`, `dm-oldest`, `thread`, `anchor`, `echo`, `beacon`, `list`, or `none`, each
  with its counts and the word where there is one, for example `words-W: wrapped (1/1)` or `none`. Name the result file
  once under the table. `python3 tools/trap_plan_check.py task/3_design.md --reach` enforces it: a counted or spare
  trap with any route but `words-W` or `none` is an ERROR (move it or grade it); one weak word reaching more than two
  thirds of the planned loss is B5's cap (ERROR), more than one third WARNs. Stage gate 3.5r checks that the result is
  newer than the seed, and 3.5c runs this check.

## How to run

Fill `docs/query_library/reach/REACH.sql`'s placeholders in a JSON map (`PERSONA_SLACK_ID`, `WINDOW_START`, `CLOCK`,
`DECIDERS` from the seed manifest, `V_TOKENS`, `NAMED_CONTAINERS`, `NAMED_SENDERS`, `SEEDED_RECORDS`; examples in
`tools/tests/fixtures/reach/`), then:

    python3 tools/localdb.py run docs/query_library/reach/REACH.sql --date <universe date> \
        --seed task/5_seed.sql --fill task/qc/reach_fill.json --out task/qc/reach_<seed sha8>.result.json

It runs on a copy of the base with the seed applied (cached per seed sha; the base is never written) in seconds. The
seed and its rows are not yet on the platform: this is the design loop, before any paid step.

## Back-test (2026-11-01)

| Design | Traps | Result |
|---|---|---|
| Task 013 v5 (seed `2daf656f`), six baselines | 12 | the 8 caught by 5 or 6 runs: each reached by a strong route (DM history for TH_RIB, TH_SLOT, TH_STICK; the Turkish roots of the spec or ask for T_JUL, TH_DAY, TH_POSTER, TH_CRATE; `fruit`, `veg` for CBd). TH_POL and TH_EDGE (missed 5 and 4 of 6): no route. TH_RADAR (missed 5 of 6): weak only (`wrapped`). TH_DUST (missed 3 of 6): the spec word `ground` and a sender sweep 99 deep, the borderline case |
| Task 012 v1 (seed `f482a229`), pre-check | 11 | all 11 caught; each reached by a strong word (`lonca`, `prestij`, `pano`, `skulls`, `gold`, `slice`, `skate`, `fruit`, `cereal`, `ping`) |

19 of 20 agree with what the runs did; TH_DUST is the edge.

## What it cannot see

- Repo file contents and Drive folder listings: the P-5 sandbox turn.
- What a run chooses to do, and how often: weight by `tools/strategy_freq.py` on same-shape requests (pipeline branch).
- In-run learning (a run that infers the hiding style), invented paraphrases, and reasoning after a record is found:
  real-run replay (`tools/trap_replay.py`) and the pre-check.
- Run-to-run noise (identical bytes scored 56.3–93.8% on task 013): only the six baselines.
