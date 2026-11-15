# Design gate: the `/prompt` hard gates on a design, before the local gate round (pipeline update P-9b)

Who runs it: one fresh subagent per design version, never the design's author and never an agent that has read the
task's dry runs or eval reports. It costs nothing. Run it once the seed is built, before the pre-mortem council and the
local dry runs, so a draft that is sure to fail `/prompt` is fixed before the expensive local round. The paid
`/prompt` and its local dry run (OC-91) still run later.

## Inputs (read these and nothing else)

1. The input packet the author writes for this version: the five assignment fields; **the prompt the agent receives**
   (`task/6_prompt.txt`, verbatim); **the request lines read from the built seed** (not from the design's prose, which
   can lag the seed); the items with the records that decide them, **every member of a list the answer key grades on
   its own line with its deciding record** (read from the local dump and the seed; a list given only as a rule, such as
   "each merged line", cannot be judged and comes back UNSURE); **every exclusion or ruling with its record's line quoted**,
   not the author's summary of it; the answer key. Not the design's own argument for its skill or competency.
2. `docs/evals_v2/received_2026-10-11/pkg/1_Prompt_Eval.md` (sha in `docs/v3/recon/eval_refs/HASHES.md`): §1.5
   "Assignment & Complexity Dimensions" (lines 529-594) and §2.1 "Unique Ground Truth" (from line 596).
3. `docs/instructions/v2/SOURCE_CB_Guidelines_2026-10-02.md:2060-2080` (competencies and their outputs; the skills).

Do not open `task/`, `Archive/`, any `dryrun_*` file, any eval report or any web page.

## What to judge

| Gate | Eval text | The question |
|---|---|---|
| Assigned Competency | 1_Prompt_Eval.md:556-560 | Does the work fall inside the assigned competency's focus and outputs? Judge the kind of work, not the persona's title |
| Assigned Task Skill | :562-566; SOURCE_CB:2078 | Is the assigned primary skill a real part of the work (:566)? For Planning & Decision Support, the agent recommends a course of action, plan or schedule, with tradeoffs. List the choices the agent makes. A choice is **the agent's own** when the request poses it as open (a capacity, a priority, a deadline, a pick among options) and the agent must weigh what the records show to make it and say what is given up, even when the request states the goal or the criterion. A choice is **a lookup** when a request line or a record names the answer itself. FAIL only when no choice of the first kind is a real part of the deliverable |
| Complexity dimensions | :568-579 | Is at least one of Ambiguity, Dynamic Change or Multi-Source load-bearing? Name the records |
| Data seeding | :581-585 | Is **the prompt the agent receives** a short, natural trigger, or a recipe that restates what the environment should hold? Seeded messages (the request lines, the rulings) are the environment: operating detail belongs there (`AGENTS.md` §6, rule zero), so their length or rules are not a Data seeding defect |
| Unique Ground Truth | §2.1 | For each material outcome in the answer key: the best-supported reading and the strongest plausible alternative, with the packet lines behind each; FAIL when two materially different outcomes are both supported and no seeded line or record settles them |

For every gate give PASS, FAIL or UNSURE. For a FAIL or UNSURE, say what property the draft lacks and which eval line
requires it. Do not write replacement request lines, records or rubric text: the author writes every artifact (OC-57).

**Finding labels.** Label every finding (every FAIL, UNSURE, FIX or KILL) with one of: FAIL-EVAL (it fails the eval
text: quote the line, with file:line), FAIL-QC-ROW-n (it fails QC row n of `docs/qc/QC_SPEC.md`: give n) or ADVISORY
(anything else, including what only a stricter reviewer might raise). Put the label in the verdict cell. Advisories
never block: they go to the decision list, not into a fix.

## Report (write it to the path you are given, then return its verdict lines)

    # Design gate: <design version>, <date>
    Inputs read: <paths and sha256 first 8>

    | Gate | Verdict | Eval line | Evidence (packet line, quoted) | What a PASS needs |
    |---|---|---|---|---|

    ## Task skill: the agent's choices
    | Choice | Open choice the agent weighs, or a lookup (the line or record that names the answer) | Tradeoff |

    ## Unique Ground Truth readings
    | Outcome | Best-supported reading | Strongest alternative | Settled by |

    DESIGN GATE: PASS | FAIL (<gates>)

The author records the verdict line in the status block as `design gate: PASS <date> <seed sha8>` (stage gate 3.5d).

## Back-test (before use; `design_gate_backtest/`)

Blind, on task 013. Written first: v4.4's request (every placement fixed by the request's own rules; the v43 follow-up's
finding C1) FAILs Assigned Task Skill; the v5 request as seeded (`2daf656f`, whose platform `/prompt` scored Task Skill
5 for the "Sprint placement and capacity pick", `task/evidence/evals/prompt/run2.md:84,291`) PASSes it.

| Round | Brief and packet | v4.4 | v5 |
|---|---|---|---|
| 1 | packet without the prompt; Data seeding row did not say which text it judges | Claude: FAIL Task Skill, UGT UNSURE | Claude: UGT UNSURE; GPT: FAIL Data seeding (it judged the seeded request as the prompt) |
| 2 | prompt added; Data seeding judges the prompt only | Claude: FAIL Task Skill, UGT UNSURE | Claude: UGT UNSURE (the July 28 list given as "each merged line"); GPT: PASS |
| 3 | every graded list line with its deciding record (from the local dump and the seed) | not rerun (already FAIL) | Claude (two readers): PASS on all five gates |

Result: matches the platform on both versions. Each correction was in what the packet carried, not in the questions:
the prompt itself, the request read from the seed, and graded lists line by line. Reports in `design_gate_backtest/`
(`round1/`, `round2/`, `report_r3_*.md`).
