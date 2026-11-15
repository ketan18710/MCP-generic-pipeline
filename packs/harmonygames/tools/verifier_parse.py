"""verifier_parse: raw platform verifier text -> a checked run matrix (B-07; plan App A.8, HR9, HR12).

The raw text is what the user copies from the "Run rubric verifiers" results page ("select all"):
    Run #N / x/y criteria passed / ... / Rubric<TAB>Decision<TAB>Justification / one row per line.
Text before the first "Run #" line (a preface, an IDE selection) is skipped.

Rows are keyed by the full title and joined to the rubric set's weights; both sides fold U+00A0, U+2009 and
runs of whitespace to one space, so a browser copy of the results table still joins. A title that is not in
the set is a hard error that lists every such title and names any non-ASCII character left in it. A run is complete only when it has exactly y rows,
every set title once, and a Pass count equal to its header's x; a run that ends at a paste cut (the
chat's "[Message truncated" line, or fewer rows than its header says) is cut.

Modes:
  baseline   exactly runs 1..6, all complete; a short or cut paste is refused (never proceed on 5 of 6).
  reference  runs 1..N (N = --runs, default 6); a run the user reports as errored is passed with
             --not-completed K and left out; every other run must be complete. All-fail counts only
             completed runs (T3565).

Several paste files may be given (a run pasted separately after a cut, e.g. run 6); a run found complete
in two pastes must carry the same verdicts. Output: JSON on stdout. Nothing is written to disk.

Usage (from the repo root):
  python3 tools/verifier_parse.py --set task/9_rubrics.json task/inbox/runs.txt [more.txt ...]
  python3 tools/verifier_parse.py --set task/9_rubrics.json --mode reference --not-completed 5 task/inbox/runs.txt
  python3 tools/verifier_parse.py --self-test     runs tools/tests/test_verifier.py
Exit 0 = parsed; exit 2 = refused (the reasons on stderr).
"""
import argparse
import json
import re
import sys

RUN_RE = re.compile(r'^Run #(\d+)\s*$')
COUNT_RE = re.compile(r'^(\d+)\s*/\s*(\d+) criteria passed\s*$')
CUT_RE = re.compile(r'^\[Message truncated')
TABLE_HEAD = 'Rubric\tDecision'
DECISIONS = ('Pass', 'Fail')
BASELINE_RUNS = 6
# A browser copy of the results table can carry these instead of a plain space; both sides of the title join
# fold them (and runs of whitespace) to one space, so the join is not refused over an invisible character.
FOLD_SPACES = '\u00a0\u2009\u202f\u2007\u2002\u2003'


def fold_title(s):
    """The title as the join keys it: the spaces above and runs of whitespace become one space."""
    s = str(s)
    for ch in FOLD_SPACES:
        s = s.replace(ch, ' ')
    return re.sub(r'\s+', ' ', s).strip()


def odd_chars(s):
    """['U+XXXX at n'] for every non-ASCII character left in a title (named so a refusal is readable)."""
    return ['U+%04X at %d' % (ord(c), i) for i, c in enumerate(s, 1) if ord(c) > 127]


class VerifierError(ValueError):
    """A refused paste; .problems holds one line per reason."""

    def __init__(self, problems):
        self.problems = list(problems)
        ValueError.__init__(self, '\n'.join(self.problems))


# ---------- the rubric set ----------

def load_rows(path):
    """Rows of a JSON rubric set: a list of row objects, or an object with a "rows" list."""
    with open(path, encoding='utf-8') as f:
        data = json.load(f)
    if isinstance(data, dict):
        data = data.get('rows')
    if not isinstance(data, list):
        raise VerifierError(['%s: expected a JSON list of rows or an object with a "rows" list' % path])
    return data


def set_from_rows(rows, where='rubric set'):
    """[{n, title, weight}] in set order; titles must be unique and weights numeric."""
    out, seen, problems = [], set(), []
    for i, r in enumerate(rows, 1):
        title = (r.get('title') or '').strip() if isinstance(r, dict) else ''
        w = r.get('weight') if isinstance(r, dict) else None
        if not title:
            problems.append('%s row %d has no title' % (where, i))
            continue
        if isinstance(w, bool) or not isinstance(w, (int, float)) or w <= 0:
            problems.append('%s row %d has no positive numeric weight: %r' % (where, i, title))
            continue
        if title in seen:
            problems.append('%s has a duplicate title (rows are keyed by title): %r' % (where, title))
            continue
        seen.add(title)
        out.append({'n': i, 'title': title, 'weight': w})
    if problems:
        raise VerifierError(problems)
    if not out:
        raise VerifierError(['%s is empty' % where])
    return out


def load_set(path):
    return set_from_rows(load_rows(path), path)


# ---------- raw text -> run blocks ----------

def split_blocks(text, source='paste'):
    """Run blocks of one paste: {run, source, passed, total, rows[(title, decision, justification)], cut}."""
    blocks, cur, bad = [], None, []

    def close(block, cut):
        if block is None:
            return
        if cut:
            block['cut'] = True
            # the last line before a cut may hold a partial decision ("Title<TAB>Pa"): drop it
            if block['raw'] and block['raw'][-1][1] not in DECISIONS:
                block['raw'].pop()
        for title, decision, just in block['raw']:
            if decision in DECISIONS:
                block['rows'].append((title, decision, just))
            else:
                bad.append('%s run %s: a row with an unknown decision %r: %r'
                           % (source, block['run'], decision, title[:120]))
        del block['raw']
        blocks.append(block)

    lines = text.replace('\r\n', '\n').replace('\r', '\n').split('\n')
    for line in lines:
        s = line.strip()
        m = RUN_RE.match(s)
        if m:
            close(cur, False)
            cur = {'run': int(m.group(1)), 'source': source, 'passed': None, 'total': None,
                   'rows': [], 'raw': [], 'cut': False}
            continue
        if cur is None:
            continue  # preface before the first run header
        if CUT_RE.match(s):
            close(cur, True)
            cur = None
            continue
        if cur['total'] is None:
            c = COUNT_RE.match(s)
            if c:
                cur['passed'], cur['total'] = int(c.group(1)), int(c.group(2))
                continue
        if line.startswith(TABLE_HEAD) or '\t' not in line:
            continue  # page labels ("Outcome", "x/y passed") and blank lines
        parts = line.split('\t', 2)
        title = fold_title(parts[0])
        decision = parts[1].strip() if len(parts) > 1 else ''
        just = parts[2].strip() if len(parts) > 2 else ''
        if not title:
            continue
        cur['raw'].append((title, decision, just))
    close(cur, False)
    if bad:
        raise VerifierError(bad)
    return blocks


def block_state(b):
    """(complete?, reason) for one block; complete = not cut, header read, rows == total, passes == x."""
    rows = len(b['rows'])
    if b['total'] is None:
        return False, 'run %d (%s): no "x/y criteria passed" line after its header (%d rows)' % (
            b['run'], b['source'], rows)
    if b['cut']:
        return False, 'run %d (%s): cut paste, %d of %d rows before the truncation line' % (
            b['run'], b['source'], rows, b['total'])
    if rows < b['total']:
        return False, 'run %d (%s): cut paste, %d of %d rows' % (b['run'], b['source'], rows, b['total'])
    return True, ''


# ---------- the parse ----------

def parse_texts(texts, set_rows, mode='baseline', runs=None, not_completed=()):
    """texts: [(source, raw text)]; set_rows: set_from_rows(...). Returns the matrix dict or raises VerifierError."""
    if mode not in ('baseline', 'reference'):
        raise VerifierError(['unknown mode %r (baseline or reference)' % mode])
    not_completed = sorted(set(int(k) for k in not_completed))
    if mode == 'baseline':
        if not_completed:
            raise VerifierError(['baseline mode takes no --not-completed: all 6 rollouts must be complete '
                                 '(re-run an errored rollout; never proceed on 5 of 6)'])
        if runs not in (None, BASELINE_RUNS):
            raise VerifierError(['baseline mode is always %d runs' % BASELINE_RUNS])
        runs = BASELINE_RUNS
    runs = runs or BASELINE_RUNS

    blocks = []
    for source, text in texts:
        blocks.extend(split_blocks(text, source))
    if not blocks:
        raise VerifierError(['no "Run #N" header found in %s' % ', '.join(s for s, _ in texts)])

    # 1. the title join (hard error first: a wrong or stale set, whatever else is wrong)
    by_title = {}
    for r in set_rows:
        key = fold_title(r['title'])
        if key in by_title:
            raise VerifierError(['the rubric set has two titles that differ only in whitespace (rows are keyed by '
                                 'the title): %r and %r' % (by_title[key]['title'], r['title'])])
        by_title[key] = r
    unmatched = []
    for b in blocks:
        for title, _, _ in b['rows']:
            if title not in by_title and title not in unmatched:
                unmatched.append(title)
    if unmatched:
        shown = []
        for t in unmatched:
            odd = odd_chars(t)
            shown.append('  - ' + t + (' [non-ASCII: %s]' % ', '.join(odd[:6]) if odd else ''))
        raise VerifierError(['%d verifier title(s) not in the rubric set (rows are keyed by the exact title, '
                             'whitespace folded):' % len(unmatched)] + shown)

    # 2. per run number: complete blocks, cut blocks, conflicts
    problems = []
    groups = {}
    for b in blocks:
        groups.setdefault(b['run'], []).append(b)
    chosen, incomplete = {}, {}
    for k in sorted(groups):
        complete, reasons = [], []
        for b in groups[k]:
            ok, why = block_state(b)
            (complete if ok else reasons).append(b if ok else why)
        if complete:
            first = dict((t, d) for t, d, _ in complete[0]['rows'])
            for other in complete[1:] + [b for b in groups[k] if b not in complete]:
                for t, d, _ in other['rows']:
                    if t in first and first[t] != d:
                        problems.append('run %d: %s and %s disagree on %r (%s vs %s); two gradings are mixed'
                                        % (k, complete[0]['source'], other['source'], t[:80], first[t], d))
                        break
            chosen[k] = complete[0]
        else:
            incomplete[k] = reasons

    # 3. the mode's run rule
    present = sorted(groups)
    wanted = list(range(1, runs + 1))
    extra = [k for k in present if k not in wanted]
    if extra:
        problems.append('run header(s) %s outside runs 1-%d' % (', '.join(map(str, extra)), runs))
    if mode == 'baseline':
        missing = [k for k in wanted if k not in groups]
        if missing:
            problems.append('short paste: %d run header(s) (runs %s); baseline needs exactly %d (missing: %s)'
                            % (len(present), ', '.join(map(str, present)) or 'none', runs,
                               ', '.join(map(str, missing))))
        for k in wanted:
            if k in incomplete:
                problems.extend(incomplete[k])
    else:
        for k in not_completed:
            if k not in wanted:
                problems.append('--not-completed %d is outside runs 1-%d' % (k, runs))
            elif k in groups and any(b['rows'] for b in groups[k]):
                problems.append('run %d is marked not completed but has graded rows in the paste; '
                                'an errored rollout has none: paste it in full instead' % k)
        for k in wanted:
            if k in not_completed:
                continue
            if k not in groups:
                problems.append('run %d is missing from the paste and not marked --not-completed '
                                '(an errored rollout is marked; an unpasted one is pasted)' % k)
            elif k in incomplete:
                problems.extend(incomplete[k])
        if not [k for k in wanted if k not in not_completed]:
            problems.append('no completed run left')
    if problems:
        raise VerifierError(problems)

    # 4. complete runs: pass count = header, every set title exactly once
    out_runs = []
    for k in wanted:
        if k not in chosen or k in not_completed:
            continue
        b = chosen[k]
        seen, dup = {}, []
        for t, d, j in b['rows']:
            if t in seen:
                dup.append(t)
            seen[t] = (d, j)
        missing = [r['title'] for r in set_rows if fold_title(r['title']) not in seen]
        passes = sum(1 for t, d, _ in b['rows'] if d == 'Pass')
        if dup:
            problems.append('run %d: title(s) graded twice: %s' % (k, '; '.join(t[:80] for t in dup)))
        if missing:
            problems.append('run %d: %d set row(s) not graded (header says %d rows, the set has %d):'
                            % (k, len(missing), b['total'], len(set_rows)))
            problems.extend('  - ' + t for t in missing)
        if len(b['rows']) != b['total']:
            problems.append('run %d: %d rows but the header says %d' % (k, len(b['rows']), b['total']))
        if passes != b['passed']:
            problems.append('run %d: %d Pass rows but the header says %d/%d passed'
                            % (k, passes, b['passed'], b['total']))
        failed = [r['n'] for r in set_rows if seen.get(fold_title(r['title']), ('Pass',))[0] == 'Fail']
        out_runs.append({'run': k, 'passed': b['passed'], 'total': b['total'], 'source': b['source'],
                         'failed': failed,
                         'judge': dict((str(r['n']), seen[fold_title(r['title'])][1]) for r in set_rows
                                       if r['n'] in failed)})
    if problems:
        raise VerifierError(problems)
    return {'mode': mode, 'runs_expected': runs, 'rows': set_rows, 'runs': out_runs,
            'completed': [r['run'] for r in out_runs], 'not_completed': not_completed}


def read_texts(paths):
    texts = []
    for p in paths:
        with open(p, encoding='utf-8') as f:
            texts.append((p, f.read()))
    return texts


def parse_files(paths, set_path, mode='baseline', runs=None, not_completed=()):
    return parse_texts(read_texts(paths), load_set(set_path), mode, runs, not_completed)


def int_list(values):
    out = []
    for v in values or []:
        for part in str(v).split(','):
            if part.strip():
                out.append(int(part))
    return out


def add_args(ap):
    ap.add_argument('pastes', nargs='+', help='raw verifier text file(s), e.g. task/inbox/runs.txt')
    ap.add_argument('--set', required=True, help='rubric set JSON (the frozen 9_rubrics.json)')
    ap.add_argument('--mode', default='baseline', choices=['baseline', 'reference'])
    ap.add_argument('--runs', type=int, default=None, help='reference mode: rollouts fired (default 6)')
    ap.add_argument('--not-completed', action='append', default=[], metavar='K',
                    help='reference mode: a rollout the platform reports as errored (repeat or comma list)')


def self_test():
    """Run tools/tests/test_verifier.py, which covers this parser and gate_matrix.py."""
    import os
    import unittest
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    suite = unittest.defaultTestLoader.loadTestsFromName('tools.tests.test_verifier')
    ok = unittest.TextTestRunner(stream=sys.stderr, verbosity=0).run(suite).wasSuccessful()
    print('self-test: PASS' if ok else 'self-test: FAIL')
    return 0 if ok else 1


def main(argv=None):
    if '--self-test' in (sys.argv[1:] if argv is None else argv):
        return self_test()
    ap = argparse.ArgumentParser(description='Parse raw verifier text into a checked run matrix (JSON).')
    add_args(ap)
    a = ap.parse_args(argv)
    try:
        m = parse_files(a.pastes, a.set, a.mode, a.runs, int_list(a.not_completed))
    except VerifierError as e:
        sys.stderr.write('verifier_parse: REFUSED\n' + str(e) + '\n')
        return 2
    except (OSError, ValueError) as e:
        sys.stderr.write('verifier_parse: ERROR: %s\n' % e)
        return 2
    sys.stdout.write(json.dumps(m, indent=1, ensure_ascii=False) + '\n')
    return 0


if __name__ == '__main__':
    sys.exit(main())
