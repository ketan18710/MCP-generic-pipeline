# Early sandbox turn: repo files and attachments the dump cannot show (OC-103)

The local dump holds every table, but not repository file contents or Slack attachment contents. On task 013 the
post-build verifier found a `Skateboard.prefab` already in a third-party pack in `main` and single-colour maracas
assets, after the design had been built on both (`task/sandbox/2026-10-30/sandbox_verify_0ce1b662.result.md`, CHECK 2e
and 3). This one chat-only turn asks for those facts while the design is still open.

## When

At the end of local recon, once the candidate items and lists are known and before the design is frozen; the design
goes on while the user runs it. With no dump loaded, alongside Rounds 2–3. Skipped only when the design grades no repo
file and no attachment; write `EARLY SANDBOX: not needed (<why>)` in `task/3_design.md` (stage gate 3.6e reads it).

## The input list (the author fills it; at most 40 names)

Every item the design may grade, from the local recon results:
1. each cohort record's item name (cards, issues, PRs, Drive files);
2. **every member of every list a request may point at** (a person's enumerated list, a card set, a PR's item list),
   one line per member;
3. for each name, its spaced and joined spellings and its singular (`skate board` / `skateboard`, `ping pong ball` /
   `pingpong`), since asset names join words.

Back-test (`early_sandbox_backtest_013.md`): built from task 013's Rounds 1–2 only, the list named the maracas card,
the helmet card and PR #412 but not the skateboard, which entered with Robert's July 28 list at Round 6. Built at the
end of local recon by this rule, it names all three. The rule was widened from the plan's "Rounds 1–2" for that reason.

## Bounds

One turn; at most 25 tool calls; under 120 lines in chat; no files written; no follow-up turn; no SQL, prompt, Oracle
Event or rubric text drafted. Logged in `task/BUDGET.md` on the early-turn line before it runs. Handed over with
`tools/handoff_table.py <paste>=<result> --no-ql`; the reply is saved verbatim to `task/sandbox/<date>/EARLY_1TURN.md`.

---

COPY FROM HERE

```
ONE-TURN REPO AND ATTACHMENT CHECK (CHAT OUTPUT ONLY — DO NOT WRITE ANY FILES).
Persona: {{PERSONA_NAME}} (Slack {{PERSONA_SLACK_ID}}). Universe clock: {{UNIVERSE_DATE}}T00:00:00Z.
Archive layout: {{EXPORT_LAYOUT}}

RULES:
- Reply entirely in this chat, in one turn, under 120 lines. Write no files. At most 25 tool calls.
- Report facts only, one line each; do not draft or suggest any SQL, prompt, event or rubric text.
- Match names case-insensitively, with spaces, hyphens and underscores ignored.

CHECK A — REPO FILES. For each name below, in every repository in the archive: the paths whose file or folder name
holds it (third-party packs included), each with its byte size (flag 10,240 as CUT), whether it is on the default
branch, and the date of the newest commit that touched it. Say NONE for a name with no path.
CHECK B — ATTACHMENTS. Slack files (PDF, images with text, documents) whose name or readable text holds a name below:
file name, channel or DM id, date, and the line that names it.
CHECK C — SECOND ANSWERS. Anything in the archive that says an item below already exists, exists in other colours or
sizes, or was removed, outside Slack messages and Linear: quote it with its path.

NAMES:
{{NAMES}}
```

COPY TO HERE
