# BOOTSTRAP: plugging a new project into this pipeline

You are an agent given this repo plus a new project's material. That is usually the project's docs and guidelines,
the platform's eval and QC texts, and sometimes a universe dump and saved agent runs. Your job is to stand up a
working pack for that project with the least new work. Reuse `core/` unchanged, and put everything project-specific in
`packs/<project>/`. Read this whole file first, then `lessons/LESSONS.md` (the failures you must not repeat), then
`core/docs/METHOD.md`.

## What you will receive, and what to do with each

| Material | Where it goes | Notes |
|---|---|---|
| Project guidelines, task-writing rules, rubric rules, QC spec | `packs/<p>/docs/` verbatim, plus `packs/<p>/AGENTS.md` (the house rules you write from them) | Platform texts outrank house rules. Save them verbatim, never retyped |
| The platform's eval and review texts (prompts for its reviewers, checkers) | `packs/<p>/platform/` | Record each text's release or version hash. A stale local copy cost a failed review on HarmonyGames |
| Universe data (SQL dump, JSON, API export) | loaded into a local database; the path goes in `project.json` `universe.*` | If there is none, say so in `SIMULATOR_STATUS.md`. You can still author, but difficulty is then measured only on the platform |
| Saved agent trajectories and verifier outputs | raw files in `packs/<p>/universe/data/` (git-ignored, with `calibration/` inside); the golden corpora built from them in `packs/<p>/sim/` | They are needed to build and to trust a simulator |
| Tool catalog of the agent's environment | `packs/<p>/platform/` and `sim/observed_schema.json` | If it is missing, take the names from the trajectories' init lines |

## Steps

0. **Inventory the material and choose a donor** (minutes, before building anything). Run
   `python3 core/checks/inventory.py <folder>`, or `--git <repo> <ref> <path>` for material in a git branch. It
   prints:
   - where the trajectories, verifier pages, rubrics, prompts, seeds, changelogs and schema files really sit;
   - which of them are empty;
   - how many of the platform's tool names each existing pack already implements.

   Two things follow:
   - Write the layout into your loader and corpus builder, never an assumed one. A copied builder that expected
     `Opus/` folders would have built empty corpora on MoveOps.
   - The overlap says what a donor can give. Within one platform family, MoveOps shared StarPM's export formats, so its
     loader kept 81% of its lines, but only 27 of 141 tool names, so its tools kept 30%. Copy the donor with the best
     overlap, then let `golden.py`'s STRICT line give the real reuse rate.

1. **Copy the template.** Run `cp -R packs/_template packs/<project>`. Fill `project.json` from the material, using
   the key table in `packs/_template/README.md`. Delete the optional keys you do not need. Then run
   `python3 core/checks/pack_check.py packs/<project>` (add `--db` once the universe is loaded); it must PASS, with no
   placeholder left.
2. **Classify the project.** Write the answers into `packs/<p>/AGENTS.md` §1:
   - what a task is (its artifacts);
   - who grades it and how;
   - what difficulty means here: a cap on a model's score, beating a target model, a preference margin, and so on;
   - which model is graded;
   - the universe date;
   - the budget and cost rules.

   If difficulty is not "a score under a cap", set `difficulty.engine` to `"pack"` and name the pack's own check in
   `difficulty.tool` (then `difficulty.caps` is not required), and adapt the band check in that pack-level tool; do not
   edit `core/` for it.
3. **Write the house rules (`packs/<p>/AGENTS.md`).**
   - Start from `packs/harmonygames/AGENTS.md` as the model of structure: stages, gates, freeze/lock, hand-offs,
     seed/prompt/rubric rules.
   - Keep every generic rule whose lesson applies (see `lessons/LESSONS.md`, "generic").
   - Replace HarmonyGames specifics with the new platform's: its review commands, its QC rows, its rubric title laws.
   - Cite the platform text for every rule.
   - Authorship is Mode B (`core/docs/AUTHORING.md`), whatever the platform's docs say about hand-writing: §1 of the
     pack's `AGENTS.md` says so, and the author's record goes in `packs/<p>/docs/permissions/`.
4. **Gates.** Edit `packs/<p>/gates.json` and add one check per platform review and per house rule that can fail. Run
   `python3 core/engine/gates.py --pack packs/<p> --task <task>`. Every check must be able to FAIL: write a fixture
   that fails it, as `packs/harmonygames/tools/tests/test_gate_mustfail.py` does.
5. **Universe and simulator.** Follow `core/docs/SIMULATOR_BUILD.md`: load, collect corpora, implement tools by golden
   test, wire, smoke, calibrate. For the tools, send one agent per service, each with a filled copy of
   `core/docs/TOOL_AGENT_BRIEF.md`; this was the biggest single time saver on MoveOps. Record the verdict in `packs/<p>/SIMULATOR_STATUS.md` ("calibrated decider" or
   "one-sided screen"), with the back-test table.
6. **Bank priors.** Run `python3 core/bank/bank_tool.py status --model <graded model> --project <p>` and `retest-due`.
   Entries measured on another model or universe are priors, not prices. Probe the ones you plan to use (one overlay,
   one control each, 8 runs), and add evidence with `bank_tool.py add-evidence`. Never price a trap from an entry with
   no evidence for this model.
7. **First task.** Run the stages, with gate 3.9m before any platform step. Each FAIL goes back to design.
8. **Write down what you learned.** Add new process failures to `lessons/` (with their guard) and new lever evidence
   to `core/bank/`. Do this every task, not at the end.

## Hard rules (from lessons that cost real time and money)

- Plan with the user before building anything large. "Plan it" means write the plan and wait for a go.
- Never work around a safety or permission denial. Report it and let the user decide.
- **A paper projection never stops, hardens or redesigns.** Measure instead.
- **Platform texts beat house docs.** Check the platform's eval release before every review.
- **Save platform output verbatim before analysing it.** Never paste platform-written text into an artifact.
- **Keep one permanent database.** Drop every copy you make.
- **When copying a repo, take all tracked files and exclude a few folders.** An include list silently drops files: a
  missing `reference/` folder broke a lint self-test.
- **Appending to a cited document keeps its line numbers.** Insert above a line citation and you break it.
