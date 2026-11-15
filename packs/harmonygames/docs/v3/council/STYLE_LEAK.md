# Style-leak test (OC-106, plan P-17)

A design tends to hide every trap the same way: the same kind of paraphrase, the same language switch, the same kind
of container. A run that finds one trap then knows how to look for the rest. This test asks a blind reader to learn the
style from the most exposed traps and hunt for the others with it.

**When.** In the inner loop, after the reach checklist and with the design gate (`AGENTS.md` §3 stage 3), on the built
seed. Again whenever a counted decider changes.

**Who.** One fresh subagent, never the author, that has not read the design, the trap plan or any review.

## Steps

1. The author picks the two or three most exposed counted deciders: the ones with the highest price, or the ones the
   reach result came closest to reaching (fewest hits ahead of them). The author gives the reader, verbatim: the
   prompt, the seeded request lines, and those deciders with their asks. Nothing else.
2. The reader writes `task/qc/style_leak_<sha8>.md`: how these were hidden (in its own words), then a hunt brief for
   finding others hidden the same way, as concrete inputs only:
   - words and word starts to search, each as a regex word start (`\mgerek`), up to 20;
   - senders to sweep (Slack ids or names as the packet shows them), up to 5;
   - containers to read and how deep (channel or DM id, pages), up to 5.
   It never sees the other deciders and never names them.
3. The author adds the reader's words to the reach fill as strong tokens (`S`, label `leak:<word>`), its senders to
   `NAMED_SENDERS` and its containers to `NAMED_CONTAINERS`, and reruns `docs/query_library/reach/REACH.sql` on the
   seeded copy (`tools/localdb.py run … --seed task/5_seed.sql --fill <fill>`), saving it as
   `task/qc/reach_leak_<sha8>.result.json`.
4. Any counted decider, other than the ones shown to the reader, that the rerun reaches by a strong route is a leak:
   it is not counted (move it to another style, or grade it), exactly as a reach "yes" (`docs/v3/REACH_CHECKLIST.md`).

**Finding labels.** Label every finding (each leak step 4 finds) with one of: FAIL-EVAL (it fails the eval
text: quote the line, with file:line), FAIL-QC-ROW-n (it fails QC row n of `docs/qc/QC_SPEC.md`: give n) or ADVISORY
(anything else, including what only a stricter reviewer might raise). Put the label beside the leak. Advisories
never block: they go to the decision list, not into a fix.

Record `style-leak: PASS <date> <seed sha8>` in the status block when no leak is left (stage gate 3.5s), or the traps
moved and the rerun that cleared them.

## Also at design (no tool)

- **Vary the hiding style** across counted traps: no single style (language switch, paraphrase, deep DM page, old-root
  reply, second surface) carries more than half of them. `trap_plan_check.py` warns when one family does.
- **A closed "for each item" list is one trap** unless its members need different tools.
- **Rotate containers.** The persona is fixed; its containers are not. A design that shares three or more container ids
  with the previous task does not use that task's runs as its counting replay (B5).
