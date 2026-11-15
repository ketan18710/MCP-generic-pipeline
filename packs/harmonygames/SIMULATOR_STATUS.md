# HarmonyGames simulator status (2026-11-15)

Verdict: **one-sided screen, not yet a calibrated decider.** Detail: `docs/cleanup/PIPELINE_FIX_2026-11-15.md`.

- **Tools.** 358 platform tool names, 233 implemented (`sim/svc_*.py`). Golden replay on core tools is about 96%:
  Slack search 92–96%; Gmail, Linear, Drive, Docs, Trello and Confluence 100% on the recorded calls. GitHub content
  comes from a recorded cache: hold-out coverage is about 80% for file reads, 60% for code search and 30% for commit
  file lists.
- **Grader.** Agrees with the platform on 2,178/2,184 cells across tasks 009, 011, 012, 013, 014 and 016. Calibrated.
- **Frozen setting C2:** `--effort medium`, `--restricted`, clean environment, permission mode default, CLI 2.1.285.

  | Task | 016 | 014 | 009 | 011 | 012 | 013 |
  |---|---|---|---|---|---|---|
  | Local valid-run mean | 40.8 | 63.7 | 88.9 | 65.9 | 74.6 | 85.8 |
  | Platform mean | 47.0 | 61.2 | 65.2 | 73.8 | 83.3 | 81.7 |

  5 of 6 tasks fall within ±10. 009 is +23.7.
- **Known gaps.**
  - The platform runs in `bypassPermissions`. A local bypass run was blocked by the coordinator's safety classifier;
    the user decides.
  - The platform's tool descriptions (about 228k first-turn tokens) are not recorded.
  - 25–50% of local runs on "post under your name" tasks stop to ask (the platform: 0/36). They are invalid and re-run.
  - The local agent's "today" was the machine's date (2026-11-15), not the universe date. This was found on StarPM on
    2026-11-15 (lesson SIM-16). HarmonyGames prompts state absolute dates (AGENTS.md §7), so the effect is likely
    smaller here, but the back-test above ran without `rollout.model_date`. Check what the platform's agent says
    today is, set `rollout.model_date` if it is the universe date, and re-run the back-test.
  - The golden replay numbers above were counted with the lenient rule of the time, which matched any two id-less
    payloads and left unimplemented calls out. With `golden.py`'s STRICT line (2026-11-15), task 016 is 362/445 =
    81.3% exact. Another 70 calls (15.7%) return the right records in the right order with different content
    (snippets, formatting), 3 are partial and 10 miss. Read the IDS cases before trusting a trap that rests on
    snippet text.
