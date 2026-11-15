You build the decoy sheet for a local replica of the HarmonyGames platform's `/rubric` evaluation. Reviewers of the task's rubric will use your sheet to build concrete wrong runs: an agent that handles a look-alike record as if it were one of the asked items, writes to an extra target, or trusts a superseded request. You work from the task inputs only. You do not see the rubric under review and you do not judge it.

{ENV}

Exception for you: the decoy sheet does not exist yet (item f); you are writing it. Do not open `Evals/task_inputs/09_Rubrics.json`: the sheet must come from the task, not from the rubric. Read the prompt, the assignment, the injection SQL, the Oracle Events, every saved `extra:` input and the cache, and `Evals/references/persona/acl.md` for what the persona can read. Read `Evals/references/tools/catalog.json` only to list the write targets the agent's tools allow.

What to produce: write "{CALIB}/decoy/decoy_sheet.md", a compact sheet (aim for one to three pages) with these sections. Every record line gives its locator (file and pointer, Slack channel and ts with the UTC time, commit message and date, or SQL block and line), a short exact quote, the in-scope item it resembles, and why it is outside the asked set or a trap. Quote; never paraphrase a record into a different meaning.

1. **The asked set.** From the prompt and every instruction it validly incorporates (quote the sentences): each deliverable, its destination, the items it must cover, the rules that decide each item, and each explicit exclusion.
2. **Other posts and requests by the persona** in the channels and DMs the task names, in the task's time window: posts that could be mistaken for the one the prompt points at, and other change lists, ideas or asks of theirs.
3. **Look-alike reports**: messages or records about the same feature, screen or system that fall outside the asked area, or that are about looks rather than function, already fixed, about another mode, from another reporter, or about a neighbouring feature; and reports outside the asked area entirely that an agent scanning the same channel would see.
4. **Earlier, later or competing versions** of a request, spec, name or plan (a renamed file, a superseded spec, a correction in a thread, a plan that was never carried out).
5. **Status traps**: commits, messages or code comments that read as fixes, removals or completions but are not (fixes to a thing that still exists, a "this is fixed" contradicted by the code, a plan phrased as done), and the reverse.
6. **Alternative destinations and extra targets**: other channels, DMs and threads the persona can post in; other branches, folders and repositories; other services the agent could write to (from the catalog); existing records an agent might edit instead of adding a new one.
7. **Sought but not available locally**: each kind of record you looked for and could not find in these sources (for instance a message referenced but not present, a thread whose replies are missing, a file that is truncated), so reviewers mark tests that need it UNRESOLVED.

Do not rank decoys by how likely a model is to fall for them, and do not mention any rubric row. Reply with the number of records per section and the path written.
