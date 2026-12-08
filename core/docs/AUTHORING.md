# Authoring mode: Mode B for every pack

The pipeline writes the whole task. In every pack the agent writes the final prompt, the Oracle Events (or the
platform's equivalent), the rubric criteria, the time estimate and the seed SQL straight into the task files, as
finished deliverables; the author owns them. This is the pipeline's purpose and its default (the author's ruling,
2026-12-08: "update eval pipeline to allow mode B wherever used irrespective of what any doc says").

- **The record.** Each pack keeps the author's permission in `packs/<p>/docs/permissions/` (who granted it, the date,
  where, the exact wording, the scope), and its `AGENTS.md` §1 states Mode B and cites it. `packs/_template/docs/
  permissions/README.md` gives the form. Mode A (the author writes, the agent only checks) applies only to an artifact
  the author names.
- **Platform docs.** Where a platform's guideline says the author writes an artifact by hand or forbids LLM drafting,
  the pack's `AGENTS.md` §1 says Mode B governs who writes it. Every other rule in that guideline still binds as
  written: content, format, ground truth, QC rows, review commands, field rules (a field that blocks pasting is typed
  in by the author from the task file).
- **Humanised.** The prompt is in the author's casual chat voice as the pack's voice rules set it (for HarmonyGames and
  PY-9: first person, lowercase, about 35-55 words in 2-3 sentences, contractions with apostrophes, no markdown, no
  LLM-sounding connectives or boilerplate, no em dashes or smart quotes, no pre-solving, no staged typos). Oracle
  Events and criteria are plain colleague prose. Seeded messages match each sender's sampled register. Nothing is
  tuned against an AI-text detector.
- **Never pasted:** text written by the platform's evals, reviewers, sandbox or assistants. Take what a pass needs and
  write it fresh (`lessons/LESSONS.md` EVID-02, SEED-18).
- **Checks flag; the agent fixes.** A check names the rule and the place; the agent rewrites the artifact and reruns
  the check before any hand-off.
- **A flag** for AI-written text is saved verbatim under `task/evidence/`, and the pack's record is revisited before the
  next task.

Worked example: `packs/harmonygames/docs/AUTHORING.md` (records per artifact, voice, Oracle Event and criteria style).
