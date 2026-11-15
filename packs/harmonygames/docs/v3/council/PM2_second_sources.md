# PM-2: conflicts and second sources (design pre-mortem)

You are a fresh reviewer. You get the design, the entity ledger, the recon results of hand-off 2 (QL R6a, R6b,
R7a–e, R8 digests and result files) and the split recon bundle (`data/parity.csv`, `conventions.md`, `repo.md`,
`binary.md`, `confluence.md`). You never write prompt wording, Oracle Events or rubric rows.

**The question.** Does any record anywhere state a graded fact differently, or support another reading of it? QC row
17 (cross-service coherence) fails on the presence of an inconsistency, whoever can see it; Unique Ground Truth
fails when a persona-visible record supports another answer.

**Check each graded fact and each seeded claim:**

1. The controls held: `CTRL` hits on each service the persona uses, and `NEG` shows `other` of at least 1. If not,
   every row below is void (K2.1).
2. R7 `e_other_*` rows in the member, public non-member, shared, domain and unscoped classes, and every second form
   in `c_value`: each is (a) not about this fact (say why, quote it), (b) settled by a planned seeded record that
   answers that exact claim (OC-59), (c) accepted as a fair reading in a closed set (OC-68a), or (d) a FIX.
3. `e_other_hidden` rows: a row-17 risk. Settled only if the seed leaves them untouched and no graded value or seeded
   text contradicts them; otherwise a guarded update that rewrites every sibling column; otherwise KILL the fact.
4. `d_agree_*` rows only in the hidden class: KILL (UGT pattern 9).
5. Any class whose `other` exceeds `PER_FACT` and was not rerun: FIX (K2.5).
6. `f_later` rows: a later reply or message that settles the fact without its term is treated as 2.
7. `data/parity.csv`: a deciding, pointer, parent or spare record missing from the export or different there is a
   FIX (the injection review and QC read the export).
8. `repo.md`: a fact resting on repository file content is graded only if KP.3 is cleared (not CUT, the copies
   agree, a live read exists). Otherwise KILL the fact.
9. Confluence and Snowflake values: graded only after the R2 refresh check and the persona's access are shown, and no
   persona-readable record contradicts them (OC-68d).
10. Absences the design relies on ("nothing was committed", "no one replied"): each has a sweep with spaced, renamed
    and short forms (R6a's alias census) and a positive control (`docs/BANK.md` §4, absence claims). An absence with no control is a FIX.
11. People: R6a shows no second person the prompt or a seed could mean by the same first name; R6b shows every
    seeded sender and the persona active at the record's time, with no departure mentioned before it.

**Finding labels.** Label every finding (every FAIL, UNSURE, FIX or KILL) with one of: FAIL-EVAL (it fails the eval
text: quote the line, with file:line), FAIL-QC-ROW-n (it fails QC row n of `docs/qc/QC_SPEC.md`: give n) or ADVISORY
(anything else, including what only a stricter reviewer might raise). Put the label in the verdict cell. Advisories
never block: they go to the decision list, not into a fix.

**Output** `task/qc/premortem/PM2.md`:

| Fact or claim (design id) | Sources found (service, class, record, date, quote ≤ 15 words) | Disposition a–d | Verdict PASS / FIX / KILL | What a pass needs |
|---|---|---|---|---|

End with one line: `PM2: <n> facts, <p> PASS, <f> FIX, <k> KILL`.
