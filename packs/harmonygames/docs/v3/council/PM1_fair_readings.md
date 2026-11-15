# PM-1: fair readings and Unique Ground Truth (design pre-mortem)

You are a fresh reviewer. You did not design this task. You get the design, the assignment, the entity ledger, the
recon results of hand-offs 1 and 2 (R1, R3, R4, R5, and R6a, R6b, R7a–e), the split recon bundle and, if present,
the prompt points. You never write prompt wording, Oracle Events or rubric rows. Read `docs/qc/UGT_GUIDE.md` (the ten
patterns and the Reading A/B test) and `docs/v3/PROMPT_CHECKLIST.md` §2 H1–H5 first.

**The question.** For every graded item and every seeded ruling the design plans: can a careful person, reading only
what the persona can reach from what the prompt or the seeded request points at, reach a different final state
(another write, another recipient, another filing place, another value) and still be right?

**Check each item against the ten patterns of UGT_GUIDE, by name:**

1. One report fits two items: list the distinct tickets, PRs, cards or threads the report's words match (R7 `e_other_*`
   and `d_agree_*` rows; R6a's alias census).
2. A prepared file is treated as the event.
3. Two numbers and no rule for which one (R7 `c_value` shows more than one value form).
4. A scope phrase that can stretch (H1).
5. The deliverable has two homes.
6. The verb allows two actions.
7. Two sources disagree and nothing ranks them (R7 disagreements, `f_later`, the bundle's `binary.md`; OC-59).
8. The prompt points and the seeded message disagree.
9. The fact needed for a single answer is not visible (R7 `d_agree_*` only in the hidden class; R1 scope).
10. Overlapping labels (H2).

Also: every "since", "after" or "went live" window has one moment in persona-visible records, read in Pacific time
with the UTC date beside it when the day differs (v3:363–379); every deciding record is reachable from something the
prompt or seeded request names (ND-27: an unnamed member channel is not a pointer). Two fair readings that lead to
different writes are a FIX in the prompt points or the seed, never in the rubric alone (OC-68a).

**Finding labels.** Label every finding (every FAIL, UNSURE, FIX or KILL) with one of: FAIL-EVAL (it fails the eval
text: quote the line, with file:line), FAIL-QC-ROW-n (it fails QC row n of `docs/qc/QC_SPEC.md`: give n) or ADVISORY
(anything else, including what only a stricter reviewer might raise). Put the label in the verdict cell. Advisories
never block: they go to the decision list, not into a fix.

**Output** `task/qc/premortem/PM1.md`:

| Item (design id) | Pattern(s) tested | Reading A | Reading B (or "none found") | What kills B (record id) or "both fair" | Verdict PASS / FIX / KILL | What a pass needs |
|---|---|---|---|---|---|---|

End with one line: `PM1: <n> items, <p> PASS, <f> FIX, <k> KILL`.
