#!/usr/bin/env python3
"""Fill the reviewer prompt templates for one local /rubric replica run.

Usage (from docs/evals_v2/local_replica/):
  python3 tools/make_prompts.py --calib calib_<id> [--evidence-extra prompts/evidence_<id>.md] [--version v1|v2]
                                [--workspace workspace]

v1 (the faithful core) reads prompts/{ENV,F1,F2_F3,R_pass,merger}.md and writes
<calib>/prompts/{F1,F2,F3,R1..R7,merger}.md.
v2 reads prompts/v2/ and also writes decoy.md (the decoy-sheet builder), D1..D7.md (the blind passes of
the house deep check, whose text comes verbatim from docs/templates/followups/deep_check_rubric.txt Part 2)
and deep_check.md (the deep-check adjudicator, with the whole follow-up text quoted); F3 gets the
mutation-test duty (prompts/v2/F3_mutation.md).
R1-R7 pass texts come verbatim from workspace/Evals/references/rules/deep_recheck.md "Rubric passes".
The rubric hash and row count come from workspace/Evals/task_inputs/09_Rubrics.json.
--evidence-extra is the task-specific list of local evidence sources (items b-d of the ENV block).
"""
import argparse
import hashlib
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
REPO = HERE.parents[2]
FOLLOWUP = REPO / 'docs/templates/followups/deep_check_rubric.txt'
DECOY_INPUT = 'Evals/task_inputs/attachments/extra/decoy-sheet/decoy_sheet.md'


def passes(deep_recheck):
    text = deep_recheck.read_text(encoding='utf-8')
    section = text.split('## Rubric passes', 1)[1]
    found = re.findall(r'### (R\d) · ([^\n]+)\n(.*?)(?=\n### R\d · |\Z)', section, re.S)
    return {pid: (title.strip(), body.strip()) for pid, title, body in found}


def followup_passes(text):
    part2 = text.split('Part 2.', 1)[1].split('Part 3.', 1)[0]
    return {f'D{m.group(1)}': m.group(0).strip() for m in re.finditer(r'^- R(\d) .*$', part2, re.M)}


def quote(text):
    return '\n'.join('> ' + line if line else '>' for line in text.splitlines())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--calib', required=True)
    ap.add_argument('--evidence-extra', default=None)
    ap.add_argument('--version', choices=('v1', 'v2'), default='v1')
    ap.add_argument('--workspace', default='workspace', help='workspace folder under local_replica/')
    args = ap.parse_args()
    ws = HERE / args.workspace
    calib = (HERE / args.calib).resolve()
    tools = HERE / 'tools'
    tdir = HERE / 'prompts' / ('v2' if args.version == 'v2' else '')
    rubric_path = ws / 'Evals/task_inputs/09_Rubrics.json'
    rubric = json.loads(rubric_path.read_text(encoding='utf-8'))
    extra = Path(args.evidence_extra).read_text(encoding='utf-8').rstrip('\n') if args.evidence_extra else \
        '   (no task-specific extracts were supplied)'
    subs = dict(WS=str(ws), CALIB=str(calib), TOOLS=str(tools), REPO=str(REPO), ROWS=str(len(rubric)),
                RUBRIC_SHA=hashlib.sha256(rubric_path.read_bytes()).hexdigest(), EVIDENCE_EXTRA=extra,
                DECOY=DECOY_INPUT)

    def fill(text, **more):
        for k, v in more.items():
            text = text.replace('{' + k + '}', v)
        for k, v in subs.items():
            text = text.replace('{' + k + '}', v)
        return text

    def tpl(name):
        return (tdir / f'{name}.md').read_text(encoding='utf-8')

    env = fill(tpl('ENV'))
    out = calib / 'prompts'
    out.mkdir(parents=True, exist_ok=True)
    (out / 'F1.md').write_text(fill(tpl('F1').replace('{ENV}', env)), encoding='utf-8')
    for n in ('2', '3'):
        more = dict(N=n)
        if args.version == 'v2':
            mutation = tpl('F3_mutation') if n == '3' else ''
            more['F_EXTRA'] = mutation
            more['F_EXTRA_OUT'] = (' Then a `## Mutation tests` section with every MUT line. In `F3.json` also add '
                                   '`"mutations": [{"id": "MUT-1", "run": "...", "rejected_by": [..], '
                                   '"accepted_by": [..], "verdict": "OK|HOLE"}]`.') if n == '3' else ''
        (out / f'F{n}.md').write_text(fill(tpl('F2_F3').replace('{ENV}', env), **more), encoding='utf-8')
    for pid, (title, body) in sorted(passes(ws / 'Evals/references/rules/deep_recheck.md').items()):
        (out / f'{pid}.md').write_text(
            fill(tpl('R_pass').replace('{ENV}', env), PASS_ID=pid, PASS_TITLE=title, PASS_TEXT=quote(body)),
            encoding='utf-8')
    (out / 'merger.md').write_text(fill(tpl('merger').replace('{ENV}', env)), encoding='utf-8')
    if args.version == 'v2':
        follow = FOLLOWUP.read_text(encoding='utf-8').rstrip('\n')
        (out / 'decoy.md').write_text(fill(tpl('decoy').replace('{ENV}', env)), encoding='utf-8')
        for pid, bullet in sorted(followup_passes(follow).items()):
            (out / f'{pid}.md').write_text(
                fill(tpl('D_pass').replace('{ENV}', env), PASS_ID=pid, PASS_TEXT=quote(bullet)), encoding='utf-8')
        (out / 'deep_check.md').write_text(
            fill(tpl('deep_check').replace('{ENV}', env), FOLLOWUP=quote(follow)), encoding='utf-8')
    for p in sorted(out.glob('*.md')):
        left = sorted(set(re.findall(r'\{[A-Z_]+\}', p.read_text(encoding='utf-8'))))
        print(p.name, 'unfilled:' + ','.join(left) if left else 'ok')


if __name__ == '__main__':
    main()
