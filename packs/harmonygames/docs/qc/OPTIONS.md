# QC option labels, verbatim — V17

Every scoring option in the spec, with the score it awards and its label exactly as the source page spells it. Copy a label from here rather than retyping it — the platform expects these by name, and the bracket style, spacing and dash characters vary between rows in the source.

Generated from `docs/qc/QC_Spec_Doc.html` (version **V17 · latest** on the page's Version selector, Last updated on Oct 23, 2026 (V17 Ops Hub export)) by `tools/qc_spec_build.py`. 94 options across 30 sub-dimensions. Descriptive text for each option is in `docs/qc/QC_SPEC.md`.

Rows are grouped by family, in the order each family first appears on the source page, and every row number is the page's own. So the numbers do not always ascend: row 15 (Prompt) comes before row 14 (Trajectory). docs/qc/qc_spec.json keeps the page's row order.

Note the dash characters are not uniform: some labels use a hyphen (`Fail - Multiple Valid Answers`) and the Universe rows use an en dash (`Fail – Temporal Field Inconsistency`). That is the source's own inconsistency, reproduced here on purpose.

## Prompt

**1. Unique Ground Truth (UGT)**  (no 3 – 4 option)

```
  [2] [Fail - Multiple Valid Answers]
  [5] (no label on this option — just select the 5)
```

**2. Feasibility**

```
  [2] [Fail - Prompt Impractical Request]
  [2] [Fail - Prompt Impossible Request]
  [2] [Fail - Prompt Conflicting Instructions]
  [2] [Fail - Prompt Feasibility with Tools]
  [3] [Non-Fail - Prompt Impractical Secondary Request]
  [5] (no label on this option — just select the 5)
```

**3. Explicit Tool Mention**

```
  [2] [Fail - Explicit Tool Mention]
  [3] [Non-Fail - Tool/MCP Server Mentioned]
  [3] [Non-Fail - Tool/MCP Server Mentioned]
  [5] (no label on this option — just select the 5)
```

**4. Prompt Clarity and Specificity**

```
  [2] [Fail - Major Clarity / Specificity Issues]
  [2] [Fail - Major Clarity / Specificity Issues]
  [2] [Fail - Action Decision Ambiguity]
  [3] [Non-Fail Minor Clarity / Specificity Issues]
  [5] (no label on this option — just select the 5)
```

**5. Contrived / Unnatural Prompts**

```
  [2] [Fail - Contrived / Unnatural Prompt]
  [3] [Non-Fail - Somewhat Contrived / Unnatural Prompt]
  [5] (no label on this option — just select the 5)
```

**6. Truthfulness**

```
  [2] [Fail - Major Factual Errors]
  [2] [Fail - Minor Factual Errors]
  [3] [Non-Fail - Minor Factual Errors]
  [5] (no label on this option — just select the 5)
```

**7. Tool Use and Cross-Service Requirement**  (no 3 – 4 option)

```
  [2] [Fail - Tool Dependence]
  [2] [Fail - Cross-service Requirement]
  [5] (no label on this option — just select the 5)
```

**8. Investigation**  (no 3 – 4 option)

```
  [2] [Fail - Pre-solved]
  [5] (no label on this option — just select the 5)
```

**9. Coherence**  (no 3 – 4 option)

```
  [2] [Fail - Bolt-on requests]
  [5] (no label on this option — just select the 5)
```

**10. Persona**

```
  [2] [Fail - Persona Mismatch]
  [3] [Non-Fail - Persona Mismatch]
  [5] (no label on this option — just select the 5)
```

**11. Business Function**  (cannot fail)

```
  [3] [Non-Fail - Business Function Mismatch]
  [5] (no label on this option — just select the 5)
```

**12. Competency**  (cannot fail)

```
  [3] [Non-Fail - Competency Mismatch]
  [5] (no label on this option — just select the 5)
```

**13. Task Skill**  (cannot fail)

```
  [3] [Non-Fail - Task Skill Weak]
  [5] (no label on this option — just select the 5)
```

**15. Alignment with Today’s Date**  (cannot fail)

```
  [3] [Non-Fail - Prompt Misaligned with Today]
  [5] (no label on this option — just select the 5)
```

## Trajectory

**14. Task Type & Horizon**

```
  [2] [Fail - Wrong Horizon]
  [3] [Non-Fail - Borderline Horizon]
  [5] (no label on this option — just select the 5)
```

**27. Agent Failure Rate (pass@1)**  (no 3 – 4 option)

```
  [2] [Fail - Too Easy]
  [5] (no label on this option — just select the 5)
```

**28. Average Weighted Rubric Pass Rate**  (no 3 – 4 option)

```
  [2] [Fail - Avg Pass Rate Too High]
  [5] (no label on this option — just select the 5)
```

**29. Failure Signature Concentration**  (no 3 – 4 option)

```
  [2] [Fail - Too Few Signatures]
  [2] [Fail - Signature Over-Concentrated]
  [5] (no label on this option — just select the 5)
```

**30. Error Rate**  (no 3 – 4 option)

```
  [2] [Fail - Too Many Erroneous Runs]
  [5] (no label on this option — just select the 5)
```

## Universe

**16. Universe Feasibility (Data Exists)**  (no 3 – 4 option)

```
  [2] [Fail - Missing Universe Data]
  [5] (no label on this option — just select the 5)
```

**17. Cross-service Coherence**

```
  [2] [Fail – Temporal Field Inconsistency]
  [2] [Fail – Semantic / Category Inconsistency]
  [2] [Fail – Cross-service Referential Inconsistency]
  [2] [Fail – Quantitative / Reconciliation Inconsistency]
  [2] [Fail – State / Lifecycle Inconsistency]
  [2] [Fail – Identifier / Uniqueness / Format Inconsistency]
  [2] [Fail – Other Universe Inconsistency]
  [3] [Non-Fail – Minor Universe Inconsistency]
  [5] (no label on this option — just select the 5)
```

## Oracle Events

**18. Completeness**  (cannot fail)

```
  [3] [Non-Fail - Incomplete Oracle Events]
  [5] (no label on this option — just select the 5)
```

**19. Accuracy**  (cannot fail)

```
  [3] [Non-Fail - Minor Oracle Event Inaccuracies]
  [3] [Non-Fail - Inaccurate Oracle Event]
  [5] (no label on this option — just select the 5)
```

## Rubrics

**20. Overall Rubric Quality**

```
  [2] [Fail - 10%+ Major Rubric Errors]
  [2] [Fail - 15%+ Moderate Rubric Errors]
  [2] [Fail - 20%+ Minor Rubric Errors]
  [3] [Non-Fail - Up to 10% Major Errors]
  [3] [Non-Fail - Up to 15% Moderate Errors]
  [3] [Non-Fail - 5-20% Minor Errors]
  [5] (no label on this option — just select the 5)
```

**21. Criteria Weights**

```
  [2] [Fail - Major Criteria Weight Disagreement]
  [4] [Non-Fail - Minor Criteria Weight Disagreement]
  [5] (no label on this option — just select the 5)
```

**22. All-Failing Rubrics**

```
  [2] [Fail - 2+ Invalid All-Fail Rubrics]
  [3] [Non-Fail - Poor All-Fail Rubric Justification]
  [3] [Non-Fail - One Invalid All-Fail Rubric]
  [5] (no label on this option — just select the 5)
```

**23. Rubric Category Balance**  (no 3 – 4 option)

```
  [2] [Fail - No Outcome Rubrics]
  [5] (no label on this option — just select the 5)
```

**24. Process Criteria**

```
  [2] [Fail - Process Rubric Not Needed]
  [3] [Non-Fail - Missing Process Rubric]
  [5] (no label on this option — just select the 5)
```

**25. Agent Centric Phrasing**

```
  [2] [Fail - Rubric is not written as an action performed by the agent]
  [3] [Non-Fail - Rubric is agent-centric but does not follow the pattern]
  [5] (no label on this option — just select the 5)
```

**26. Negative Criteria**  (no 3 – 4 option)

```
  [2] [Fail - Criteria Framing]
  [5] (no label on this option — just select the 5)
```
