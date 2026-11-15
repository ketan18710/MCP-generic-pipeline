# Bank entry schema (version 1.0)

`bank.json` is the source of truth; `BANK.md` is rendered from it by `bank_tool.py render`; `bank_tool.py validate`
enforces everything marked **checked** below. The bank is project-independent: every measurement says which model,
harness, project, universe, platform and date it came from, and every status is scoped to one (model, project) pair.

## Top level

| Key | Meaning |
|---|---|
| `schema_version` | `"1.0"` (**checked**) |
| `updated` | ISO date of the last bulk edit |
| `statuses` | the six statuses and their definitions (**checked**: keys) |
| `families` | access-path families and one-line descriptions (**checked**: every entry's `family` is a key) |
| `harnesses` | how a measurement was taken (legend) |
| `projects` | per project: platform, repo, universes, services |
| `sources_migrated` | files the bank was built from, with model and date |
| `harness_notes` | fidelity notes that change how evidence should be read |
| `contradictions` | places where sources disagree, kept rather than resolved |
| `entries` | the list of entries below |

## Entry

| Field | Type | Required | Meaning |
|---|---|---|---|
| `id` | kebab string | yes, unique (**checked**) | Stable bank id, named for the mechanism, never for a project's code. |
| `name` | string | yes | Short human name. |
| `aliases` | list of strings | yes | Every original id the entry absorbs, namespaced by source: `HG:` HarmonyGames (BANK.md codes L1–L10, CD1–CD8, D1–D50, sim codes, FAILURE_PATTERNS `FP-P<n>`, registry ids X/MIN/R1/R2/GEM/E/DEF and council ids), `STARPM:` MCP_Eval_V3 (guide G1–G3, Learnings sections), `SBX:` MCP_Eval_Sandbox (seed `M0nn`, candidate `C<n>`), `MJB:` mj_blue OpenClaw (lever keys, `atlas <code>`). Duplicate ideas are merged into one entry and keep all their ids here. |
| `family` | enum (`families`) | yes (**checked**) | The access path: where the decider sits relative to how runs read (notification-snippet, thread-reply, search-vocabulary, structured-scope, unnamed-doc, dm, cross-lingual, reasoning-trap, …). `design-rule` marks a rule rather than a lever; `harness-artifact` marks tool behaviour. |
| `secondary_families` | list of family enums | no (**checked**) | Other paths the mechanism also depends on. |
| `subfamily` | string | no | Finer label, often the source's own taxonomy (sandbox families: anchoring, synthesis-shortcut, …). |
| `tier` | `core` · `paper-pool` · `benchmark-pool` | yes (**checked**) | `core`: has a measurement (or is a design rule) in one of our projects. `paper-pool`: never measured. `benchmark-pool`: mined from public benchmark trajectories, never measured by us. |
| `origin` | `curated` · `imported` | no | Curated entries are hand-merged and rendered in full; imported rows (registry long tail, sandbox candidates, Atlas modes) are copied mechanically and rendered compactly. |
| `umbrella`, `parent` | bool, id | no (**checked**: parent exists) | An umbrella entry (for example `judgement-on-read-record`) holds the shared evidence of its children. |
| `mechanism` | one sentence | yes (**checked**) | What the agent does that makes it miss. |
| `fairness_conditions` | list of strings | yes, non-empty (**checked**) | What makes a planted instance fair under the platform's rules (reachable path, one reading, owner of the decision, material miss). `"not recorded in source"` when the source gives none. |
| `placement` | string | yes | The recipe: where and how to plant the decider. |
| `dies_when` | list of strings | yes (may be empty) | Kill conditions: shapes or run habits under which the mechanism is caught. |
| `how_to_measure` | object | yes (**checked**) | `pre_seed`: the cheap measurement before any seed (replay saved runs' own calls, read an open-rate stratum, count supply). `rollout_probe`: the run-based probe (hidden arm plus in-run plain-view control, pre-registered kills). `method_source`: where the method is written. |
| `evidence` | list of measurement objects | yes (may be empty) | See below. Never delete a row; superseded rows stay. |
| `status_by_context` | list of status objects | yes (may be empty) | See below. |
| `portability` | object | yes (**checked**) | `class`: `universal` (seen across projects or models, or rests on a habit the literature reports generally), `conditional` (holds only when the universe or tools meet a stated condition, given in `note`), `project-specific` (depends on one platform's tool behaviour; re-derive on a new platform). `note`: the condition and what to re-check. |
| `last_measured` | `{model, date}` or null | yes (**checked**: equals the latest `measured`, `habit-count` or `benchmark-mined` row) | Kept current by `add-evidence`. |
| `retest_due` | string | yes | The re-test rule. Default: a new model, a new project or a new universe makes the entry **untested** in that context until measured there; inside a measured context, re-measure when the harness setting changes, when a tool's default output changes (snippet length, list projection, spill threshold), or when two batches on the same seed disagree. |
| `paper_only` | bool | no (**checked** when present) | True when no row is a measurement or habit count. |
| `project_params` | object keyed by project | no | Project-local design numbers that are not evidence: plan price, worse batch, weight cap, habit cluster, evidence tier, repeatability, seed lines, platform-rule verdicts. These never transfer. |
| `sources` | list of `path[:line]` | yes, non-empty (**checked**) | Where the entry came from. Paths use `~/Desktop/Personal/...`. |
| `source_verdicts` | list of `{source, verdict}` | no | Each source's own verdict, verbatim (PRICED 0.50, CONDITIONAL 0.20, SIM-CAUGHT, DEAD-M, KILLED K2, DROPPED …). |
| `related` | list of ids | no (**checked**: ids exist) | Near neighbours and the entries a kill condition points to. |
| `notes` | list of strings | no | Provenance caveats and contradictions specific to the entry. |

## Measurement (`evidence[]`)

| Field | Required | Meaning |
|---|---|---|
| `model` | yes (**checked**) | Exact model id as the source states it (`claude-opus-5-5`, `claude-sonnet-5-5`, `claude-opus-4-8`, `claude-opus-5`). When the source does not state the version, say so: `claude-opus-4-x` (OpenClaw log: "Model A = Opus", "Opus 4.x"), `claude-opus (version not stated)`, `pre-opus-5-5 (model not stated)`, `various (literature)`, `various (MCP-Atlas public trajectories)`. |
| `harness` | yes (**checked**: enum) | `platform-batch` (the evaluation platform's own runs), `platform-verifier-local-grade`, `replay` (saved runs' own calls replayed against a planted record; can kill or lower a price, never raise one), `habit-count` (open rates, tool-call counts, supply), `local-sim` (local rollouts of the target model), `cursor-sim` (one-sided screen), `blind-test`, `benchmark-mining`, `paper`, `guide`. |
| `setting` | no | Harness setting: batch name (`B52b`), simulator effort (`lower`, `extra-high`, `max`), local mode (`f1`, `auto mode`). |
| `platform` | no | `harmonygames-platform`, `hgmcp-local-sim`, `cursor-sim`, `mcp-eval-v3-runner`, `openclaw`, `mcp-atlas`, `literature`. |
| `project`, `universe` | yes (**checked**) | Project key and universe (`hg_2025-10-01`, `hg_2026-02-14`, or a stated unknown). HarmonyGames universe dates per task were read from the task folders: T009, T011–T016 and the 2026-11-15 fresh tasks 2025-10-01; T005, T007, L1_003–L1_005 2026-02-14; T006, T008, L1_900 not stated. |
| `task` | no | Task or run folder code as the source names it. |
| `date`, `date_basis` | date optional (**checked**: ISO date or ISO interval) | Measurement date, or an interval when only bounded (`2026-10-19/2026-11-07`: Opus 5.5 platform baselines began 2026-10-19; recorded in BANK.md by 2026-11-07). `date_basis` says which. |
| `runs_missed`, `runs_measured` | optional numbers (**checked**: missed ≤ measured) | Copied exactly; fractional when the source pools (`20.3` of `33`). Null when the source gives a rate or range only. |
| `unit` | no | `runs` by default; `records`, `trap-runs`, `lever-runs`, `opens`, `calls`, `searches` when the count is not of runs. Habit strata count records shown and not opened. |
| `rate`, `rate_range` | optional (**checked**: 0–1) | The miss rate as stated, or computed from the counts. A stated rate that differs from the counts is kept as stated (WARN). |
| `kind` | yes (**checked**: enum) | `measured`, `habit-count`, `platform-review`, `benchmark-mined`, `literature`, `guide`. Only the first three count as measurements. |
| `valid` | no (default true) | False for a flawed probe (control failed, outcome reachable without the decider, failed for the wrong reason). Invalid rows never count toward a model being measured. |
| `quote` | yes (WARN if absent) | The source's words; table cells as `row | column: value`; elisions marked `…`. |
| `note` | no | Our caveat on the row. |
| `source` | yes (**checked**) | `path:line` or `path:line-line` of the quoted text. |

## Status (`status_by_context[]`)

| Field | Meaning |
|---|---|
| `model`, `project` | The context (**checked**: both set). One row per pair. |
| `universe` | Optional, when the status is universe-specific. |
| `status` | One of the six (**checked**). For a lever: **proven** measured in the partial band (above the counted floor, about 0.21) on 2 or more tasks in this context; **partial** measured in the band but thin (one task, replay-only, local-only, conditional, or qualitative); **wall** measured miss of about 0.85 or more (all-fail rows likely); **caught** measured under the floor in the latest measurement; **dead** retired in this context (repeatedly caught, killed by a fairness rule, killed on paper, or no supply); **untested** no valid measurement. For a `design-rule` entry, proven means the rule held when measured. |
| `as_of`, `basis`, `source_verdict` | When, why (**checked**: basis set), and the source's own words. |
| `previous` | Set by `set-status` when a status is replaced. |

**Checked:** a `proven`, `partial`, `wall` or `caught` status needs at least one evidence row in the same (model,
project) context (design rules excepted). Any (model, project) pair with no status row is **untested**, whatever the
entry did elsewhere; that is how a new model or project starts.

## Adding, re-testing, retiring

- `bank_tool.py add-evidence --id X --model M --project P --universe U --harness H --missed a --measured b --source path [--quote … --setting … --date … --task …]`
  appends a row, updates `last_measured`, moves a `paper-pool` entry to `core` on its first measurement, and gives a
  new context a provisional status from the rate band (wall ≥ 0.85, partial > 0.21, else caught). Confirm or correct
  it with `set-status`. A change that breaks validation is not saved.
- `bank_tool.py set-status --id X --model M --project P --status dead --basis "…"` retires an entry in one context;
  the old status is kept in `previous`. Nothing is ever deleted.
- `bank_tool.py status --model M --project P` and `retest-due --model M` answer "what may I count here" and "what
  must I re-measure first".
- A new source is migrated by adding curated entries (merge into an existing entry when the mechanism is the same,
  adding the source's id to `aliases`) and re-rendering; run `validate` and `--self-test` after any schema change.
