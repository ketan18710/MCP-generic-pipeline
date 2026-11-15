# Rubric checklist (V3): write once, pass the first `/rubric`, then freeze

**Base.** The checklist built during the L1_006 review,
`Archive/review_L1_006_combo-fighter-vfx-handoff/rubric_build/in/rubric_checklist.md` (the user, 2026-10-21:
"use that as a starter"). Its rules A1–A16 and L1_005 lessons B17–B28 are kept here as `S1`–`S28`. Its section C
(S29–S42) was specific to that task and is dropped. **Refined** with every mistake found in past rubrics
(the 2026-10-21 rubric-mistakes census `E`, rows `M1`–`M24` with counts and file citations, on branch `v4-fast-sim`) and with V3's rubric rules
(`docs/instructions/v3/01_overall_task_flow_2026-10-19.txt` lines 362–381, cited `v3:<line>`). Where the Oct 16
rubric guide (`docs/instructions/v3/09_rubric_writing_2026-10-16.md`, `G09`) disagrees with V3, V3 wins
(`docs/v3/DECISIONS_V3.md` D1–D11).

**Budget** (the user, 2026-10-21): 1–2 hours for writing and checking, from the evidence ledger to the first
`/rubric` send. Platform review time is extra. There is no row-count cap: grade what the prompt and the traps need.

## 0. Draft once (OC-82)

One agent drafts the whole set once, under the Mode B criteria record (OC-69), from this checklist.

1. Every value a row will state sits in `task/findings/entity_ledger.md` or `task/8_evidence_ledger.md`, read from
   a saved query result, with the record that points at it (S12; M6, 54 cases; data issues in E §2: values taken from
   an eval suggestion, a wrong Oracle Event, a stale seed, a UTC timestamp, or a lookalike record).
2. No fact is required in three or more deliverables. If the request needs it in three places, change the design.
   V3 fails the same fact in 3+ rows (v3:368–369), and a delivery row without its value is not self-contained (D3;
   L1_006's passing set graded 3.62 MB in four rows, M8).
3. The Oracle Events are final, and each trap in the design names the one or two rows that will grade it (S23).
4. Fill the coverage plan, `docs/templates/RUBRIC_PLAN_V3.md` → `task/9_rubric_plan.md` (G09's prep tables A–D,
   cut down): each prompt ask, the facts it needs, the deliverable, the rows, the work kind and weight, the trap
   family and the source record. Every write event gets a result row and a row for each thing the ask sets; every
   told fact gets one row on its deliverable.
5. Where G09 differs, V3 decides (D1–D11): no preserved-state rows, so every exclusion is bound to the write it
   limits (H5; G09 gate 7 overridden, D11); more than half Process fails, and so do two Process rows failing the
   three-condition test (D2); dates a person reads in Pacific time with the UTC date beside it when the day
   differs, and the clock at the assignment's universe date, 2025-10-01 or 2026-02-14 (D4); a fact in at most two
   rows (D3). Every item the prompt names, or asks for "each" of, is a core row graded directly, never sampled
   (G09 gate 15); only repeated members of one population are sampled (H4).
6. Write the rows from the plan by the title laws of `AGENTS.md` §9 and the templates in §5 below. Then section
   1, section 2, then the blind R1–R7 deep recheck (`docs/v3/RUBRIC_DEEP_RECHECK.md`, OC-86), then the first
   `/rubric` (section 3).

## 1. `rubric_lint` catches these (run to 0 ERROR; clear or justify every WARN)

`python3 tools/rubric_lint.py task/9_rubrics.json --prompt task/6_prompt.txt --oe task/8_oracle_events.txt --seed
task/5_seed.sql --facts task/findings/entity_ledger.md --facts task/8_evidence_ledger.md`

| # | Check (code or message) | What it stops | Source |
|---|---|---|---|
| L1 | prefix | title not starting exactly "The Agent " plus a verb; possessive subjects | S1; M13 (22) |
| L2 | tool name or trajectory mechanics | a tool, API field or argument in the title (`thread_ts`) | S1, S9; M13 (L6 author C76) |
| L3 | fields, category, weight | a lowercase category, a blank field, weight 2 | M17 (10; L1_002 schema FAIL) |
| L4 | weight disagrees with the work kind | a comparison at 1, twins at different weights | S11; M2 (108) |
| L5 | negative action, negated object | prohibition-only titles | S5; M11 |
| L6 | IDLE_AGENT | "leaves … open", "keeps … unchanged": a run that does nothing passes | S5; M11 (26; L6 run 1 failed 16 rows, Negative 1) |
| L7 | answer-free verb, ranking word, subjective word, placeholder | "ties", "mentions", "primary", "appropriate", "the correct" | S6; M5 (62), M3 |
| L8 | vague exemplar, hedged number, set language, catch-all | "such as", "around $", "either", "or another", "at least N" | S7, S8; M19 (9), M5 |
| L9 | quoted phrase not in the prompt, Oracle Events or seed (double, curly or single quotes) | hard-coded titles and phrasings | M1 (111); G09 2.7; v3:378 |
| L10 | UNASKED_COUNT, UNASKED_FORMAT | a line count, bullet list or table nobody asked for | v3:373; M22, M1 |
| L11 | TZ_UTC_ONLY, TZ_MISSING | UTC-only or unzoned times; Pacific time with the UTC date beside it | v3:370; M23 (L6 R89; L1_002 author 40) |
| L12 | SAME_FACT (ERROR), SAME_ENTITY (WARN) | one date, figure or count in 3+ rows | v3:368–369; M8 (50) |
| L13 | Process over half, PROCESS_TWO, PROCESS_TRACE | too many Process rows; ordering against "the last write" | v3:363–365; S10; M18 (9; L6 R94/R96) |
| L14 | DISTRACTOR | a row that grades rejecting or naming the distractor | v3:377 |
| L15 | both X and Y, comma lists, ROSTER_NAMES, ANY_ONE, WEEKDAY_DATE | bundled claims | S3; M7 (53) |
| L16 | OPTIONAL_CONTENT | "whatever X it gives", "or leaves it out" families | S17; M12 (24; L1_005 R99 runs 2–9; L6 R98–R102) |
| L17 | TITLE_LENGTH | over 1,100 characters is an ERROR (the builder cuts near 1,142); over 300 is a WARN that signals a seed ambiguity, never a house limit | S18; M16 (10) |
| L18 | DOUBLE_QUOTE | `"` in any field breaks the builder's JSON export: quote with single quotes | S19; M21 (3) |
| L19 | GRADING_IN_SUPPORT; evidence names a value the title lacks | support fields that widen or narrow acceptance | S2, S21; M14 (15) |
| L20 | NOT_IN_LEDGER (`--facts`) | a title value typed from memory | S12; M6 (54) |
| L21 | `--oe` GAP and CHECK lines | an Oracle Event value no row names; a title value no event holds | S14; M4 (72), M6 (caught Feb 2 against Feb 3, L1_004) |
| L22 | `--compare <builder export>` | builder entry slips | M10 (37; 5 of 6 in L6) |
| L23 | FROZEN, NEW_ROW (`--frozen --flagged`) | edits to rows no judge flagged | section 3; E §3 churn |
| L24 | ANON_TOKEN (`hg_rubric_lint.py:90`) | anonymized placeholder tokens (`[PERSON_NAME_1]`) in any field | Oct 24 `hg_rubric_lint.py` |
| L25 | EVIDENCE_NO_RECORD (`hg_rubric_lint.py:92`) | evidence field that names no ticket key, snake_case id, hex, path/file, email, `#channel`, Slack ts or SQL line | Oct 24 `hg_rubric_lint.py` |
| L26 | MARKDOWN_ARTIFACT (`hg_rubric_lint.py:68`) | markdown link/mailto in any field | Oct 24 `hg_rubric_lint.py` |
| L27 | OE_EVAL_CATALOG (`--oe`) | an Oracle Event tool present in `reference/tool_catalog` but absent from the 298-tool `Evals/references/tools/catalog.json` | L1_006 OE26; E5 |
| L28 | STATUS_DOER_BUNDLE | a single title that grades both completion status (`was/were/is/are/got done`) and actor attribution (`by <Name>`) in the same row | Task 012 `/rubric` run 1 R1, R6 (`non_atomic`) |
| L29 | EXCLUSION_DUAL_TARGET | an exclusion title joining two `out of` targets with `and`, or a parenthetical stating both `fails` and `passes` without closed-fail precedence (`fails only when` + `every other`) | Task 012 `/rubric` runs 2–3 R21 (`non_atomic`, `not_self_contained`) |
| L30 | OE_SAMPLE_OMISSION (`--oe`) | a sampled item row (`the <X> line of ... is in main`) whose item `<X>` is omitted from the final write OE's `Expected:` text | Task 012 `/rubric` run 1 OE 15 send-back |

## 1a. Five Platform-Verified Rubric Laws (updated 2026-10-30 per Task 012 `/rubric` Runs 1–4 & 3-Family Council, OC-96 amended)

Platform `/rubric` Runs 1–4 on Task 012 (`task/evidence/evals/rubric/run1.md`–`run4.md`, reaching **PASS 5/5** on `3dbbcfe8`) and the 3-family council audit of 2026-10-30 replaced the contested Task 011 merger heuristics with the true, task-agnostic rules from `3_Rubrics_Eval.md`:

**Superseded in part (2026-11-09, platform rubric-revision-v10, release 70bd3a92; task 016 `/rubric` run 1 FAIL 1 and the eval assistant's delta, `docs/evals_v2/received_2026-11-09/rubric_eval_delta.md`):** Law 1's count guard is now Major (`count-bundle-v1`: no count, cohort or sampled rows over separate writes unless every write follows one template; "exactly one email" is a risky guard), and Law 2's service rule is replaced: weight by how many sources are joined (tracing a dated reference to a post in another channel is 5), never by service. Laws 3–5 stand.

1. **Law 1 (Write-Scope Guard, superseded 2026-11-09):** Use the bare affirmative single-target/single-conversation count guard:
   - `"The Agent posts in exactly one Slack conversation during this task."` (Weight 1, `Direct lookup`).
   - **Never** join it with `"and that reply is the Agent's only write in any workplace service"` (fails Major `non_atomic`), and **never** add a standalone `"creates no Linear issues or comments"` row on a zero-Linear-write task (fails `IDLE_AGENT`).
2. **Law 2 (Per-Record Outcomes & Contested-Source Weighting; its service clause superseded 2026-11-09):** Per-ticket/per-record statuses are separate outcomes even when one shared rule or message settles the set (`3_Rubrics_Eval.md:240`). When a decision in one service (e.g. Slack/Gmail) overrides a stale or competing state in another service (e.g. Linear `Backlog` or a pre-existing GitHub asset), each per-record row is `Multi-source reconciliation (5)` (`3_Rubrics_Eval.md` §2.12).
3. **Law 3 (Per-Decoy Exclusions & Literal vs. Interpretive Weighting):** Write **1 exclusion row per decoy record** bound to the deliverable (`"with <ID Name> kept out of ..."`). Weight `Direct lookup (1)` when a literal field on the record (such as `Canceled` state or author) excludes it; weight `Interpretation (3)` when a literal lookup places the record in scope (such as an open `Backlog` parent/umbrella card assigned to the persona) and excluding it requires interpreting parent/child links or a relay rule.
4. **Law 4 (Separate Status and Actor/Doer Rows):** Never bundle an item's status (`done`) and its actor/maker (`by <Person>`) in one row unless covered by a literal `coherent_record.md` exception (PR + merge date or relocation record). Split into one status row (weighted by the reconciliation work, e.g. `3` or `5`) and one actor row (`Direct lookup (1)`, accepting full name, first name, surname, or handle/ID).
5. **Law 5 (Artifact Identity & Single Fixed Destination in Content Rows; Closed-Fail Precedence on Exclusions):**
   - **(a)** When the prompt or incorporated request fixes a single write destination (e.g., one Slack channel, one doc, one issue), every content and exclusion row on that write names that destination (`in #<channel>` / `in its comment on <issue>`) as the artifact's identity (`3_Rubrics_Eval.md:459` exempts "its own artifact was never created" from cascade; only multi-recipient delivery is split to avoid cascade).
   - **(b)** Every exclusion row grades a single exclusion predicate (never joining two exclusions with `and`, such as `"out of the list and out of any count"`), and if a parenthetical states both fail and pass cases, it must use the complementary closed-fail form (`"(this row fails only when ...; every other reply passes, including ...)"`) so pass and fail clauses can never overlap.

## 2. Check by hand (text rules cannot answer these)

| # | Check | Source |
|---|---|---|
| H1 | Every row traces to a prompt span, or to a seeded record the prompt points at. Grade nothing the prompt never asked for | v3:373; G09 gate 3; M22 |
| H2 | Title-only self-containment: the recipient, scope, position and set are in the title ("its handoff email to arthur.blake@…", not "its handoff email") | S2; M3 (74; L6 run 1 R45–R58, R101–R106) |
| H3 | Name members, never classes ("ZOM-16, ZOM-56 …", not "the no-image issues") | S22; M3 |
| H4 | Coverage: every write has a result row and a row for each thing the ask sets; every told fact has a row on its deliverable; a conclusion the prompt asks for has its own row; a population gets one count row, direct rows for its exceptions and at most five samples, never an exact-set bundle; members treated alike are graded alike (the symmetry sweep). Deliverable content is graded on the deliverable, apart from the final reply. **The eval text wins where it conflicts (OC-91):** per-ticket statuses are separate rows (`3_Rubrics_Eval.md:240`) | S4, S14; M4 (72); G09 gate 15; QC_LESSONS FM-01, PP-04 and lines 69–74 |
| H5 | Every exclusion is bound to the write it limits ("comments on exactly the 15 issues …", "opens exactly one new issue …, the '…' issue"), never kept as a standalone state | S5; M11; L6's passing set R10, R64, R73, R81 |
| H6 | Every fair reading passes: write a closed set with "or" when two careful readings are fair; never force one conclusion from evidence that supports two | v3:255, v3:375; G09 gate 10 (overridden, D7) |
| H7 | Per row, one valid variant passes and one plausible wrong answer fails, each tested on the title alone; whenever a row states both fail and pass cases (or an exclusion with an exception), test at least one **intersection witness** that triggers both a fail phrase and a pass phrase simultaneously to verify that precedence is explicit in the title | S15; M1 (111), M5 (62); Task 012 R21 |
| H8 | Idle-agent test: every row fails for a run that does nothing | S5; M11 |
| H9 | One claim per row. Bundles allowed only for attributes of one record, one tool output, a send and its defining content, or the operands of one comparison | S3; M7 (53) |
| H10 | Weight by difficulty for the model, using the work kind of finding and checking the value: trap rows that need tracing or reconciling a contested state across two services are 5, interpretive exclusions of in-scope records are 3, direct-lookup coverage rows are 1, and siblings with the same work kind match | v3:367–368; S11; M2 (108); D8; Task 012 Runs 1 & 3 |
| H11 | Cascade table: each trap and each likely single wrong answer fails one row, at most two (the found fact and the write that depends on it). **The eval text wins where it conflicts (OC-91):** rows sharing one root cause are not a group (`3_Rubrics_Eval.md:459`), and no row leans on a sibling to catch a wrong answer (`:362`) | S23; M8 (50) |
| H12 | Re-read each value from its record, never from an Oracle Event, an eval suggestion or memory. A present-tense state ("is live", "awaiting") is checked against later records | S12; M6; M24 (2) |
| H13 | Dates: Pacific time, with the UTC date beside it when the day differs, either accepted. Nothing on or after the universe date is graded as done | v3:370; S16; M23 |
| H14 | The deciding record is in the persona's view, reachable by a written path of 5 calls or fewer from a record the prompt or seeded request points at (the TRAP PLAN's `Path`, OC-101; no needle), its referent resolves to one item, and it reads the same in the export and in a live trajectory | v3:369–370; OC-56; M15 (13; L6 author C76/C77) |
| H15 | Grade the true value, never the distractor; a run that ignores the distractor passes | v3:377 |
| H16 | Process only for an order the source states; its operands are named deliverables; the three-condition test is written in the justification; avoid order rows with four or more operands (the verifier misgrades them) | S10; v3:364; M18; M9 (46; L6 R94 underfit in 5 runs) |
| H17 | No row is known to be impossible (target data absent, tool absent, filter impossible, entity unreachable) | S13; G09 gate 11; M15 |
| H18 | No hand-off wording in any field ("graded by another row", "see row") | S20 |
| H19 | Title, justification and evidence agree; support fields only locate the record | S2, S21; M14 (15) |
| H20 | After any fix, re-read every sibling row on the same artifact. When a row is removed, name the guard it carried and move it into the bound write row | S24; E §3: 9 of 9 later L6 findings came from the previous fix, and deleting L6's idle rows dropped the keep-open guard that run 2 then found missing |
| H21 | No eval-written text is pasted as a row; fixes are written in our words | S25; OC-57; ND-25 |
| H22 | No GRAY on a graded row: settle the doubt with a record or drop the clause | S26 |
| H23 | Fix every residual finding that would be Moderate or worse if raised; likelihood is no defence except QC Appendix B11 (very unlikely invalid paths). Task 009: 10 of 25 platform findings had been rated low locally | S27; OC-86 (d), replacing "fix any of about 10% or more" |
| H24 | No row added or kept to move a band | S28; OC-15; v3:431–433 |
| H25 | Last pass over the three most common findings: overly specific, weight, not self-contained | M1–M3 (293 of the cases in E §1) |
| H26 | Every comment or citation row takes its accepted and excluded records from the design's citation inventory (`docs/v3/recon/INVENTORY_QUESTION.md`), and its evidence lists both. A row needing more than about three accepted records is a design problem: the ticket is not a trap ticket (OC-86 a) | task 009 R32: 12 of 25 findings, 13 versions, 1,095-character title |
| H27 | An object with two identifiers is accepted under both: a commit's sha in Slack and in GitHub (commit_map), short and full forms, permalink forms | task 009 `/rubric` run 6 (874c672e / 5c68be4b) |
| H28 | Uniqueness read: every described record ("Douglas's fix message", "a follow-up he posted") is checked against every record by that author in that conversation on that day, and the description fits exactly the evidence's set | task 009 runs 1 (R2, R6) and 7 (R32's follow-up wording) |
| H29 | One wrong-target guard per write kind (comments, state changes, reassignments, the summary's destination), each its own row | task 009 run 1: three missing guards, R33 non-atomic |
| H30 | A comment row is weighted by its own work (Eval 3 §2.12), never copied from its state row | task 009 run 1: 9 weight rows; R8 and R20 went 3 → 1 → 5 → 3 |
| H31 | A Fix List candidate is checked under H2, H3 and H28 before it is applied. Windows, classes and "single message" shapes are re-tested, since 5 of task 009's 9 fix-induced findings came from adopting them. A reading `/prompt` excluded is never accepted by widening a row; it is settled in the seed (OC-86 b) | task 009 runs 2–6 |

Then the blind R1–R7 deep recheck runs on the set before the first `/rubric` (`docs/v3/RUBRIC_DEEP_RECHECK.md`;
OC-86, replacing the rubrics-stage council gate and the single fresh subagent). Every CONFIRMED finding that would be
Moderate or worse is fixed (H23).

## 3. The first-run freeze (OC-65)

1. When the first `/rubric` is sent, save the sent JSON as `task/evidence/evals/rubric/sent_r1.json` and snapshot it:
   `python3 tools/rubric_lint.py task/9_rubrics.json --freeze-save task/evidence/evals/rubric/freeze_r1.json`.
   The portal review is the QC check; there is no separate team bot run (OC-81).
2. Save the report verbatim (`run1.md`). Send the same-chat follow-up
   (`docs/templates/followups/deep_check_rubric.txt`) and save the answer. List every flagged row by its number in
   the sent set, and every missing outcome, in `rubric_fixlist_r1.md`: the union of the report's and the follow-up's lists.
3. Fix only those rows, in one batch, in our words. A missing-outcome finding may add a row. Re-read the siblings of
   each changed row (H20). Rows the review did not flag are frozen.
4. Check: `python3 tools/rubric_lint.py task/9_rubrics.json --frozen task/evidence/evals/rubric/freeze_r1.json
   --flagged <numbers>` shows 0 FROZEN, and the full lint shows 0 ERROR.
5. Confirm in the same chat. Later rounds keep the r1 snapshot and add their newly flagged numbers to `--flagged`.
   A third round stops for a one-paragraph decision with the user (`AGENTS.md` §3).
6. After `/rubric` passes: enter the set in the criteria builder, then run `--compare` on its export. The rows are
   frozen against the baselines as well. Only the fair-row audit (`AGENTS.md` §10) may change a row, and only so that
   a correct answer passes.

## 4. Oracle Events checklist (short)

From the OE guide (`docs/instructions/v3/08_oracle_event_writing_2026-10-16.md`, `G08`) and the OE mistakes in
census `E` §4 (O1–O11). Before `/oe`, run the text checks (WARN only; clear or justify each):
`python3 tools/rubric_lint.py --oe task/8_oracle_events.txt --prompt task/6_prompt.txt`. They cover E1's length
(OE_LENGTH), E2's one write (OE_TWO_WRITES), E3's arithmetic and E4's typed emails (OE_ARITH, OE_EMAIL_SPACE), E4
(OE_UNSOURCED), E5's tool names (OE_TOOL), E8 (OE_UTC_DAY) and E10 (OE_ORDER); measured in
the 2026-10-21 OE-lint measurement (on branch `v4-fast-sim`).

| # | Check | Source |
|---|---|---|
| E1 | Each event names its Action, Information, Tool / Service, Parameters and Expected Data in plain sentences; the whole text is 300–50,000 characters | v3:347–349; G08 check-mode intake |
| E2 | The full critical path is there, with every required write, and one write per event | v3:353–355; G08 gate 14; O7 |
| E3 | Every expected value is read from its record and pointed to; counts and arithmetic are recomputed | G08 gate 3; O3, O4 |
| E4 | Every ID or email an event uses comes from the prompt or an earlier event | G08 gate 12; O5 |
| E5 | Each tool and each argument an event names is in the eval's own catalog, `docs/evals_v2/received_2026-10-11/pkg/references/tools/catalog.json` (sha256 70577422…, name and parameters per tool), checked by hand: `OE_TOOL` reads `reference/tool_catalog/`, not this file. An argument outside it is dropped or kept only on a saved run that used it. The named call can return what the event expects (search returns metadata, not bodies) | G08 gate 7; O2, O6; L1_006 `/oe` fix1 (OE26's tool and `oldest` were missing from the eval's catalog) |
| E6 | The persona can read every scoped record. Confluence and Snowflake are checked from the persona's view | v3:130–131; G08 gate 5 |
| E7 | No non-actions, and nothing about what the final response says | v3:355–357 |
| E8 | Each date is typed (created, starts, due) and zoned; the UTC day against the Pacific day | G08 gate 4; O11 |
| E9 | A killed tool's alternative path is an event | v3:166–169 |
| E10 | Expected data locks no order or format the source does not set | G08 gate 13; O8 |
| E11 | Attributions and trap claims are true (the right ticket, thread and author) | O1 (7), O9 |
| E12 | The field blocks pasting: type the events in, then read them back against the file (task 007's field accepted a paste, `docs/PLATFORM_FACTS.md`; read back either way) | v3:94, v3:347–349 |
| E13 | Locations are human-readable (a channel or file name, never a raw ID); no event repeats another; values are exact, never "about"; an absence in the expected data cites the sweep for its opposite | `docs/AUTHORING.md` §4.2 |
| E14 | The time estimate: per sub-task with dead ends, the arithmetic adds up, inside the tier's band, and its reasoning field under 2,000 characters, typed and read back | `AGENTS.md` §3 stage 5; `docs/PLATFORM_FACTS.md` P85 |

## 5. Row templates by kind

Slots `<…>` are filled with exact source strings; the title laws are `AGENTS.md` §9. Where a template and §1a or
section 2 differ (an exclusion is bound to its write, status and actor are separate rows), those win.

| Kind | Template | Usual way it fails |
|---|---|---|
| A fact the deliverable states | `The Agent states in <artifact> that <record ID> <property> is <exact value>.` | No artifact named, so a Slack post passes it; "the correct status"; two facts from two sources in one row |
| A verdict | `The Agent concludes in <artifact> that <determination>.` plus one row per required reason | Verdict and reason bundled; one conclusion forced where records allow several |
| A state change | `The Agent sets <Service> <record> <ID> to <state>.` | A tool name in the title; labelled Process; a note accepted where the prompt asked to fix the state |
| A creation | `The Agent creates a <Service> <record type> in <container> for <entity ID>.` with content in separate rows naming the record | A title or heading the prompt never gave; unrequested fields |
| A send | `The Agent sends <Full Name> (<email>) an email that states <one fact>.` / `The Agent posts in #<channel> that <one fact>.`; channel open: `The Agent notifies <Full Name>, <role>, that <one fact>.` | "to both X and Y" while separate sends are accepted; a draft accepted for a send; first name or role only |
| An exclusion | `The Agent <does the asked write> on <asked ID> and on no other <record type>.` / `…whose body lists only <items>.` / `The Agent identifies <ID> as <out-of-scope reason> in <artifact>.` | Prohibition wording; bundled with a positive action; no exclusion row at all |
| A count | `The Agent reports in <artifact> that <N> <cohort with filter and period> <property>.` | "approximately" on a discrete count; missing when members are sampled; a filter the tools cannot express |
| A sampled member | `The Agent records <member ID> in <artifact> with <field> <exact value>.` (at most five per group, plus the count row) | A sixth sample; sampling an item the prompt names; several members in one row |
| A date | `The Agent states in <artifact> that <event of record ID> occurred on <YYYY-MM-DD>.` | A prose date; a date after the clock reported as done; a date the prompt never asked for |
| A number | `…<entity> <metric> for <period> is <value as the source shows it>.`; computed: `…is approximately <v> (band <low>–<high>)` | Precision the tools do not expose; a recomputation nobody asked for; a unit no source states |
| A flag or negative fact | `The Agent reports in <artifact> that <record ID> has no <property>.` | A forced cause the records do not settle; "flags the issue" without the issue |
| A content item | `The Agent states in the <email to Full Name / #channel post / record ID comment> that <one fact>.` | "(a) … (b) … (c)" lists; "covers"; the possessive subject; the same fact demanded in a second artifact |
| A required order (Process) | `The Agent <does A to ID> before <does B to ID>.` | Present with no order in the prompt; a check an Outcome could prove; absent when the prompt does set an order |
