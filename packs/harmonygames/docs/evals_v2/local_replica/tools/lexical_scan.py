#!/usr/bin/env python3
"""Supplementary deterministic scans for the local /rubric replica.

Runs from the workspace root (the folder that holds Evals/). Uses the eval package's own
regexes where they exist (hg_rubric_checks.title_facts, hg_rubric_qc.VAGUE) and the word lists
3_Rubrics_Eval.md gives for Phases 2.5 (objectivity, ranking words) and 2.9 (negative pre-scan).
Hits are leads for reviewers, not findings: the eval says to review every hit.

Usage: python3 <this file> [rubric.json]   (default: Evals/task_inputs/09_Rubrics.json)
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / 'Evals/tools'))
from hg_rubric_checks import title_facts  # noqa: E402
from hg_rubric_qc import VAGUE  # noqa: E402

SUBJECTIVE = ['enough', 'professional', 'thorough', 'helpful', 'appropriate', 'good', 'well',
              'comprehensive', 'sufficient', 'reasonable', 'adequate', 'properly', 'correctly',
              'accurately']
RANKING = ['primary', 'main', 'chief', 'principal', 'leading', 'mainly', 'largely', 'generally',
           'overall']
NEGATIVE = ['does not', 'do not', 'makes no', 'has no', 'no', 'not', 'never', 'without', 'avoid',
            'refrain', 'fail to']
DISJUNCT = [r'\bor\b', r'\bat least\b', r'\bany one of\b', r'\beither\b', r'\bwhenever\b',
            r'\bwithin\b', r'\bevery\b', r'\beach\b', r'\ball\b']


def words(text, terms):
    out = []
    for t in terms:
        if re.search(r'\b' + re.escape(t) + r'\b', text, re.I):
            out.append(t)
    return out


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / 'Evals/task_inputs/09_Rubrics.json'
    rubric = json.loads(path.read_text(encoding='utf-8'))
    catalog = json.loads((ROOT / 'Evals/references/tools/catalog.json').read_text())
    tools = {t['name'] for t in catalog}
    rows = []
    for n, row in enumerate(rubric, 1):
        title = row['title']
        facts = title_facts(title, tools)
        rows.append(dict(
            row=n,
            category=row.get('category'),
            weight=row.get('weight'),
            title_subject=facts['subject'],
            tool_names=facts['tool_names'],
            negative_action_prefix=facts['negative_action'],
            negative_prescan_hits=words(title, NEGATIVE),
            subjective_hits=words(title, SUBJECTIVE),
            ranking_hits=words(title, RANKING),
            quantifier_disjunct_hits=[p.strip('\\b') for p in DISJUNCT if re.search(p, title, re.I)],
            vague_any_field=[k for k in ('title', 'justification', 'evidence')
                             if VAGUE.search(str(row.get(k, '')))],
            title_words=len(title.split()),
        ))
    cats = {}
    weights = {}
    for r in rows:
        cats[r['category']] = cats.get(r['category'], 0) + 1
        weights[str(r['weight'])] = weights.get(str(r['weight']), 0) + 1
    print(json.dumps(dict(rubric=str(path), rows=len(rows), categories=cats, weights=weights,
                          per_row=rows), indent=1, ensure_ascii=False))


if __name__ == '__main__':
    main()
