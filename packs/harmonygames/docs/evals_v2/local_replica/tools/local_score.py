#!/usr/bin/env python3
"""Score a /rubric record locally with the package's own tally (hg_rubric_qc.calculate).

The platform saves the record with `hg_write_output.py rubric-score`, which runs
hg_review_score.validate_score: that also binds the eval release (needs the sibling claude/
folder) and reconciles every check against the universe exports (EvidenceReader). Neither is
available locally, so this wrapper first tries validate_score and records its error, then runs
the same severity/threshold/gate arithmetic (`calculate(record, rubric)` with no evidence
check) and prints the verdict. The thresholds, local overrides and gates are the package's code,
unchanged.

Usage (from the workspace root):
  python3 <this file> <record.json> [--rubric Evals/task_inputs/09_Rubrics.json]

Minimal record shape (format 4; see Evals/references/rules/review_scoring.md):
{
  "format_version": 4, "review_mode": "AUDIT",
  "rubric_path": "Evals/task_inputs/09_Rubrics.json",
  "issues": [
    {"type": "non_atomic", "rows": [4], "severity": "Major", "provenance": "rubric_original",
     "impact": "accepts_wrong" | "rejects_correct" | "precision_only",
     "witness": "<run that is graded wrongly>"  (or "omission_test" when precision_only),
     "reason": "<why>"},
    {"type": "missing_coverage", "rows": [], "outcome_id": "M1", "criticality": "critical",
     "provenance": "rubric_original", "impact": "accepts_wrong", "witness": "...", "reason": "..."},
    {"type": "duplicate", "duplicate_kind": "OVERLAP_GROUP", "overlap_group_id": "G1", "rows": [9, 10], ...}
  ],
  "weight_reviews": [{"row": 1, "expected_weight": 1, "work_kind": "direct_lookup",
                      "source_ids": ["S1"], "reason": "..."}, ... one per row ...],
  "hard_gates": {"schema": {"result": "PASS", "reason": "..."}, "self_containment": {...},
                 "accuracy_acceptance": {...}, "atomicity": {...}, "coverage": {...},
                 "duplicates": {...}, "weights": {...}, "contradiction": {...}},
  "hard_gate_score": null,
  "dimensions": {"overall_quality": {"score": 1, "reason": "..."}, "criteria_weights": {...},
                 "category_balance": {...}, "process": {...}, "agent_centric": {...}, "negative": {...}},
  "coverage": {"required_outcomes": 30, "covered_outcomes": 27},
  "predicted_all_fail": [],
  "unresolved": []
}
work_kind values: direct_lookup, literal_verification (1); interpretation, calculation,
comparison, limited_reconciliation (3); multi_source_reconciliation, deep_reasoning,
cross_modal, tracing (5); UNRESOLVED (expected_weight null).
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / 'Evals/tools'))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('record', type=Path)
    ap.add_argument('--rubric', type=Path, default=Path('Evals/task_inputs/09_Rubrics.json'))
    args = ap.parse_args()
    content = args.record.read_text(encoding='utf-8')
    record = json.loads(content)
    rubric = json.loads((ROOT / args.rubric).read_text(encoding='utf-8'))
    out = {'rubric_sha256': hashlib.sha256((ROOT / args.rubric).read_bytes()).hexdigest(),
           'record_sha256': hashlib.sha256(content.encode('utf-8')).hexdigest()}
    try:
        import hg_review_score
        out['hg_review_score'] = hg_review_score.validate_score(ROOT, content)
    except Exception as error:  # the platform-only bindings are expected to fail locally
        out['hg_review_score_error'] = f'{type(error).__name__}: {error}'
    from hg_rubric_qc import calculate
    try:
        out['local_calculate'] = calculate(record, rubric)
    except Exception as error:
        out['local_calculate_error'] = f'{type(error).__name__}: {error}'
        print(json.dumps(out, indent=1, default=str))
        sys.exit(1)
    print(json.dumps(out, indent=1, default=str))


if __name__ == '__main__':
    main()
