"""gate_matrix: gate metrics from a parsed verifier run matrix (B-07; plan App A.8, HR9, HR12, MS-8).

Promoted from tools/_seeds/gate_matrix_proto.py. Input: the raw verifier text (parsed and checked by
verifier_parse: exact-title join, 6 complete runs in baseline mode) and the frozen rubric set.

Metrics, over completed runs only:
  weight-based  WPR per run (weight of passed rows / weight of all rows) and their mean
  count-based   pass@1 (runs with no failed row), failing-run mean WPR, distinct failure signatures
                (the exact set of failed rows of a failing run), largest signature share of failing
                runs (DV-17), the distribution, always-fail rows (failed in every completed run),
                failures per row
Views:
  frozen        the whole frozen set, rows numbered by their position in it (as the platform matrix)
  MS-8          with --prereg and --ids: the pre-registered rows that still exist, joined by row id
                (pre-registered weights), rows labelled by id; removed pre-registered ids are listed

It prints to stdout and writes no file; the bands themselves come from `tools/review_verify.py`, which runs it
for the per-row detail.

Usage (from the repo root):
  python3 tools/gate_matrix.py --set task/9_rubrics.json task/inbox/runs.txt [more.txt ...]
  python3 tools/gate_matrix.py --set S --prereg P.json --ids SIDECAR.json [--json] task/inbox/runs.txt
  python3 tools/gate_matrix.py --set S --mode reference --not-completed 5 task/inbox/runs.txt
  python3 tools/gate_matrix.py --self-test        runs tools/tests/test_verifier.py
--prereg: the pre-registered rows (a list, or an object with "rows"; each row has id and weight, as
the worksheet rows). --ids: the coverage sidecar (a list, or an object with "rows"; each row has id and
title), or leave it out when the set's own rows carry "id".
Exit 0 = metrics printed; exit 2 = refused (the reasons on stderr).
"""
import argparse
import collections
import json
import sys

try:
    from tools import verifier_parse as vp
except ImportError:  # run as a script: tools/ is on sys.path
    import verifier_parse as vp


def label_key(x):
    """Row labels are numbers or ids; ints sort before strings."""
    return (isinstance(x, str), x)


def r1(x):
    return None if x is None else round(x + 0.0, 1)


def compute(matrix, select=None, weights=None, labels=None):
    """Metrics for the completed runs of a verifier_parse matrix.

    select: row numbers n to include (default all); weights: {n: weight} (default the set's);
    labels: {n: label} used in signatures and row lists (default n)."""
    rows = [r for r in matrix['rows'] if select is None or r['n'] in select]
    if not rows:
        raise vp.VerifierError(['no rows selected'])
    w = dict((r['n'], (weights or {}).get(r['n'], r['weight'])) for r in rows)
    lab = dict((r['n'], (labels or {}).get(r['n'], r['n'])) for r in rows)
    total_w = float(sum(w.values()))
    runs = matrix['runs']
    per_run, fail_sets = [], []
    for run in runs:
        failed = [n for n in run['failed'] if n in w]
        fail_sets.append(frozenset(lab[n] for n in failed))
        per_run.append({'run': run['run'], 'passed': len(rows) - len(failed), 'rows': len(rows),
                        'wpr': r1(100.0 * (total_w - sum(w[n] for n in failed)) / total_w),
                        'failed': sorted((lab[n] for n in failed), key=label_key)})
    wprs = [100.0 * (total_w - sum(w[n] for n in run['failed'] if n in w)) / total_w for run in runs]
    failing = [i for i, f in enumerate(fail_sets) if f]
    sig = collections.Counter(fail_sets[i] for i in failing)
    fails_per_row = collections.Counter(n for f in fail_sets for n in f)
    always = sorted(set.intersection(*[set(f) for f in fail_sets]), key=label_key) if fail_sets else []
    return {
        'rows': len(rows),
        'weight_total': sum(w.values()),
        'completed': len(runs),
        'runs_expected': matrix['runs_expected'],
        'not_completed': matrix['not_completed'],
        'per_run': per_run,
        'mean_wpr': r1(sum(wprs) / len(wprs)) if wprs else None,
        'pass_at_1': len(runs) - len(failing),
        'pass_at_1_pct': r1(100.0 * (len(runs) - len(failing)) / len(runs)) if runs else None,
        'failing_runs': len(failing),
        'failing_run_mean_wpr': r1(sum(wprs[i] for i in failing) / len(failing)) if failing else None,
        'signatures': len(sig),
        'largest_share_pct': r1(100.0 * max(sig.values()) / len(failing)) if failing else None,
        'distribution': sorted(sig.values(), reverse=True),
        'always_fail': always,
        'fails_per_row': dict((str(k), fails_per_row[k]) for k in sorted(fails_per_row, key=label_key)),
    }


def frozen_ids(matrix, set_rows_raw, ids_rows=None):
    """{n: id} for the frozen set: from the sidecar (joined by exact title) or the set rows' own "id"."""
    by_title = dict((r['title'], r['n']) for r in matrix['rows'])
    out, problems = {}, []
    if ids_rows is not None:
        for r in ids_rows:
            t = (r.get('title') or '').strip() if isinstance(r, dict) else ''
            if t not in by_title:
                problems.append('sidecar title not in the frozen set: %r' % t[:120])
            elif r.get('id') is None:
                problems.append('sidecar row without an id: %r' % t[:120])
            else:
                out[by_title[t]] = r['id']
    else:
        for i, r in enumerate(set_rows_raw, 1):
            if isinstance(r, dict) and r.get('id') is not None:
                out[i] = r['id']
    missing = [r['n'] for r in matrix['rows'] if r['n'] not in out]
    if missing:
        problems.append('frozen row(s) without an id: %s (MS-8 joins by id; give --ids <coverage sidecar>)'
                        % ', '.join(map(str, missing)))
    dups = [i for i, c in collections.Counter(out.values()).items() if c > 1]
    if dups:
        problems.append('duplicate row id(s) in the frozen set: %s' % ', '.join(map(str, dups)))
    if problems:
        raise vp.VerifierError(problems)
    return out


def ms8(matrix, prereg_rows, ids_by_n):
    """MS-8: metrics on the pre-registered rows that still exist (by id, pre-registered weights)."""
    pre = {}
    for r in prereg_rows:
        if not isinstance(r, dict) or r.get('id') is None:
            raise vp.VerifierError(['a pre-registered row has no id: %r' % (r,)])
        pre[r['id']] = r.get('weight')
    n_by_id = dict((i, n) for n, i in ids_by_n.items())
    kept = [i for i in pre if i in n_by_id]
    removed = [i for i in pre if i not in n_by_id]
    if not kept:
        raise vp.VerifierError(['no pre-registered row id is in the frozen set'])
    select = set(n_by_id[i] for i in kept)
    weights = dict((n_by_id[i], pre[i]) for i in kept if isinstance(pre[i], (int, float)) and pre[i] > 0)
    out = compute(matrix, select, weights, dict((n, ids_by_n[n]) for n in select))
    out['kept_ids'] = kept
    out['removed_ids'] = removed
    return out


def report(res, title):
    lines = ['== %s: %d rows, weight %s' % (title, res['rows'], res['weight_total']),
             'completed rollouts: %d of %d%s' % (
                 res['completed'], res['runs_expected'],
                 ' (not completed: %s)' % ', '.join(map(str, res['not_completed'])) if res['not_completed'] else '')]
    for r in res['per_run']:
        lines.append('  run %d: %d/%d passed, WPR %.1f, failed %s' % (
            r['run'], r['passed'], r['rows'], r['wpr'], ', '.join(map(str, r['failed'])) or '-'))
    lines.append('mean WPR (weight-based): %.1f' % res['mean_wpr'])
    lines.append('pass@1: %d of %d (%.1f%%)' % (res['pass_at_1'], res['completed'], res['pass_at_1_pct']))
    lines.append('failing rollouts: %d of %d; failing-run mean WPR: %s' % (
        res['failing_runs'], res['completed'],
        '-' if res['failing_run_mean_wpr'] is None else '%.1f' % res['failing_run_mean_wpr']))
    lines.append('distinct failure signatures: %d; largest share of failing rollouts: %s; distribution %s' % (
        res['signatures'], '-' if res['largest_share_pct'] is None else '%.1f%%' % res['largest_share_pct'],
        ':'.join(map(str, res['distribution'])) or '-'))
    lines.append('always-fail rows (every completed run): %s' % (', '.join(map(str, res['always_fail'])) or 'none'))
    lines.append('fails per row: %s' % (' '.join('%s:%d' % kv for kv in res['fails_per_row'].items()) or 'none'))
    if 'removed_ids' in res:
        lines.append('pre-registered ids kept: %d; removed: %s' % (
            len(res['kept_ids']), ', '.join(map(str, res['removed_ids'])) or 'none'))
    return '\n'.join(lines)


def run(argv=None):
    ap = argparse.ArgumentParser(description='Gate metrics from raw verifier text (stdout only).')
    vp.add_args(ap)
    ap.add_argument('--prereg', help='pre-registered rows JSON (MS-8)')
    ap.add_argument('--ids', help='coverage sidecar JSON with id + title per frozen row (MS-8)')
    ap.add_argument('--json', action='store_true', help='print JSON instead of text')
    a = ap.parse_args(argv)
    raw_set = vp.load_rows(a.set)
    matrix = vp.parse_texts(vp.read_texts(a.pastes), vp.set_from_rows(raw_set, a.set),
                            a.mode, a.runs, vp.int_list(a.not_completed))
    out = {'mode': a.mode, 'frozen': compute(matrix), 'ms8': None}
    if a.prereg:
        ids = frozen_ids(matrix, raw_set, vp.load_rows(a.ids) if a.ids else None)
        out['ms8'] = ms8(matrix, vp.load_rows(a.prereg), ids)
    elif a.ids:
        raise vp.VerifierError(['--ids is used only with --prereg'])
    if a.json:
        return json.dumps(out, indent=1, ensure_ascii=False)
    text = [report(out['frozen'], 'frozen set (%s mode)' % a.mode)]
    if out['ms8']:
        text.append(report(out['ms8'], 'MS-8: pre-registered rows that still exist (by id)'))
    return '\n'.join(text)


def main(argv=None):
    if '--self-test' in (sys.argv[1:] if argv is None else argv):
        return vp.self_test()
    try:
        sys.stdout.write(run(argv) + '\n')
    except vp.VerifierError as e:
        sys.stderr.write('gate_matrix: REFUSED\n' + str(e) + '\n')
        return 2
    except (OSError, ValueError) as e:
        sys.stderr.write('gate_matrix: ERROR: %s\n' % e)
        return 2
    return 0


if __name__ == '__main__':
    sys.exit(main())
