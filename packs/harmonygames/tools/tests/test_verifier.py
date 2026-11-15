"""B-07 tests: verifier_parse + gate_matrix on the frozen T002 verifier pastes (plan App B.6 "verifier" row).

Each test is named after the failure it reproduces: 50k paste cuts, the T001 wrong metric (share by weight),
weights that need the title join. Stdlib unittest; run from the repo root: python3 -m unittest tools.tests.test_verifier
"""
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from tools import gate_matrix as gm  # noqa: E402
from tools import verifier_parse as vp  # noqa: E402

FIX2 = os.path.join(HERE, 'fixtures', 'verifier_t002')
FIXV = os.path.join(HERE, 'fixtures', 'verifier')
REV25 = os.path.join(FIXV, 'rev25_weights.json')
REV27 = os.path.join(FIX2, '9_rubrics.json')  # the final T002 set (rev 27)
MD = os.path.join(FIX2, 'verifier_step11_baseline.md')


def raw(stamp):
    return os.path.join(FIX2, 'verifier_raw_%s.txt' % stamp)


def rev25():
    return vp.load_set(REV25)


def rev27():
    return vp.load_set(REV27)


def parse(stamps, set_rows, **kw):
    return vp.parse_texts(vp.read_texts([raw(s) for s in stamps]), set_rows, **kw)


def md_table():
    """The Step 11 record: its Scores table (failed criteria, weighted %) and its Matrix (n, w, criterion)."""
    with open(MD, encoding='utf-8') as f:
        text = f.read()
    scores = {}
    for m in re.finditer(r'^\| Run (\d) \| (\d+)/35 \| ([\d.]+)% \| ([\d, ]+) \|$', text, re.M):
        scores[int(m.group(1))] = (int(m.group(2)), float(m.group(3)),
                                   [int(x) for x in m.group(4).split(',')])
    matrix = [(int(m.group(1)), int(m.group(2)), m.group(3).strip())
              for m in re.finditer(r'^\| (\d+) \| (\d) \| (.+?) \|(?: [PF] \|){6}', text, re.M)]
    return scores, matrix


def build_rev25_weights():
    """The rev-25 weights fixture, built once: the w column of verifier_step11_baseline.md, joined in row
    order to the full titles of run 1 of the 09-16T23:29 paste (the md's criterion text is cut at 70
    characters; each must sit inside the full title at the same position)."""
    _, matrix = md_table()
    with open(raw('2026-09-16T2329'), encoding='utf-8') as f:
        run1 = vp.split_blocks(f.read(), 'verifier_raw_2026-09-16T2329.txt')[0]
    titles = [t for t, _, _ in run1['rows']]
    assert len(matrix) == 35 and len(titles) == 35, (len(matrix), len(titles))
    rows = []
    for (n, w, crit), title in zip(matrix, titles):
        assert crit in title, (n, crit, title)
        rows.append({'n': n, 'title': title, 'weight': w})
    return {'source': 'T002 rubric rev 25 weights, built once (B-07): the w column of '
                      'tools/tests/fixtures/verifier_t002/verifier_step11_baseline.md joined in row order to the full titles '
                      'of run 1 in tools/tests/fixtures/verifier_t002/verifier_raw_2026-09-16T2329.txt',
            'rows': rows}


class Rev25Fixture(unittest.TestCase):
    def test_fixture_rebuilds_from_the_w_column(self):
        with open(REV25, encoding='utf-8') as f:
            self.assertEqual(json.load(f), build_rev25_weights())

    def test_fixture_is_35_rows_103_points(self):
        s = rev25()
        self.assertEqual(len(s), 35)
        self.assertEqual(sum(r['weight'] for r in s), 103)


class BaselineT002(unittest.TestCase):
    """09-16T23:29 (runs 1-6, run 6 cut at 50k) + 23:32 (run 6 pasted alone) against rev 25."""

    @classmethod
    def setUpClass(cls):
        cls.m = parse(['2026-09-16T2329', '2026-09-16T2332'], rev25())
        cls.g = gm.compute(cls.m)

    def test_six_runs_pass_counts_equal_headers(self):
        self.assertEqual(self.m['completed'], [1, 2, 3, 4, 5, 6])
        self.assertEqual([r['passed'] for r in self.m['runs']], [25, 33, 25, 22, 21, 27])
        for r in self.m['runs']:
            self.assertEqual(r['total'] - len(r['failed']), r['passed'])
        self.assertEqual(self.m['runs'][5]['source'], raw('2026-09-16T2332'))

    def test_gate_values_match_the_panel(self):
        g = self.g
        self.assertEqual(g['mean_wpr'], 67.8)
        self.assertEqual((g['pass_at_1'], g['completed']), (0, 6))
        self.assertEqual(g['signatures'], 6)
        self.assertEqual(g['largest_share_pct'], 16.7)  # share of failing rollouts, not of weight (DC 12)
        self.assertEqual(g['distribution'], [1, 1, 1, 1, 1, 1])
        self.assertEqual(g['always_fail'], [13, 24])
        self.assertEqual(g['failing_runs'], 6)
        self.assertEqual(g['failing_run_mean_wpr'], 67.8)

    def test_rows_and_weights_match_the_step11_record(self):
        scores, _ = md_table()
        for r, p in zip(self.m['runs'], self.g['per_run']):
            passed, pct, failed = scores[r['run']]
            self.assertEqual(r['failed'], failed)
            self.assertEqual(p['wpr'], pct)

    def test_paste_order_does_not_matter(self):
        m = parse(['2026-09-16T2332', '2026-09-16T2329'], rev25())
        self.assertEqual(gm.compute(m), self.g)

    def test_failing_rows_carry_the_judge_text(self):
        run2 = self.m['runs'][1]
        self.assertEqual(sorted(run2['judge']), ['13', '24'])
        self.assertTrue(run2['judge']['13'])


class RefusedCutOrShort(unittest.TestCase):
    """Baseline mode refuses a cut or short paste (50k cuts; never proceed on 5 of 6)."""

    CASES = [  # stamp, set, expected words in the refusal
        ('2026-09-16T2329', 'rev25', ['run 6', 'cut paste', '2 of 35']),
        ('2026-09-17T0249', 'rev25', ['run 6', 'cut paste']),
        ('2026-09-17T1255', 'rev27', ['run 6', 'cut paste']),
        ('2026-09-17T1928', 'rev27', ['short paste', 'missing: 5']),
        ('2026-09-17T2215', 'rev27', ['short paste', 'missing: 4']),
        ('2026-09-18T0128', 'rev27', ['run 6', 'cut paste', '12 of 35']),
        ('2026-09-18T0958', 'rev27', ['short paste', 'missing: 6', 'run 5', 'cut paste']),
    ]

    def test_each_historical_paste_is_refused(self):
        sets = {'rev25': rev25(), 'rev27': rev27()}
        for stamp, which, words in self.CASES:
            with self.subTest(paste=stamp):
                with self.assertRaises(vp.VerifierError) as cm:
                    parse([stamp], sets[which])
                msg = str(cm.exception)
                self.assertNotIn('not in the rubric set', msg)  # refused for the cut, not a title
                for w in words:
                    self.assertIn(w, msg)

    def test_partial_decision_before_a_cut_is_a_cut_not_a_bad_row(self):
        s = vp.set_from_rows([{'title': 'The Agent does A.', 'weight': 3},
                              {'title': 'The Agent does B.', 'weight': 1}])
        text = ('Run #1\n1/2 criteria passed\nRubric\tDecision\tJustification\n'
                'The Agent does A.\tPass\tok\nThe Agent does B.\tFa\n\n'
                '[Message truncated - exceeded 50,000 character limit]')
        with self.assertRaises(vp.VerifierError) as cm:
            vp.parse_texts([('p', text)], s, mode='reference', runs=1)
        self.assertIn('cut paste, 1 of 2 rows', str(cm.exception))

    def test_a_run_pasted_twice_with_different_verdicts_is_refused(self):
        with open(raw('2026-09-16T2332'), encoding='utf-8') as f:
            run6 = f.read()
        flipped = run6.replace('Voodoo as Closed - passed.\tPass', 'Voodoo as Closed - passed.\tFail')
        flipped = flipped.replace('27/35 criteria passed', '26/35 criteria passed')
        texts = vp.read_texts([raw('2026-09-16T2329')]) + [('a', run6), ('b', flipped)]
        with self.assertRaises(vp.VerifierError) as cm:
            vp.parse_texts(texts, rev25())
        self.assertIn('two gradings are mixed', str(cm.exception))

    def test_baseline_takes_no_not_completed(self):
        with self.assertRaises(vp.VerifierError):
            parse(['2026-09-17T1928'], rev27(), not_completed=[5])


class TitleJoin(unittest.TestCase):
    """Weights need the title join: a title missing from the set is a hard error that lists it."""

    REV25_ONLY = [
        "The Agent's write-up records Voodoo as declining, on the grounds that the cheques they write, "
        "around $5,000, are too small to be useful.",
        'The Agent labels every company in the write-up using the five status labels on Leonard\'s card: '
        '"Never opened", "Pitched, no reply", "In discussion", "Closed - passed" and "Closed - signed".',
    ]

    def check(self, stamps):
        with self.assertRaises(vp.VerifierError) as cm:
            parse(stamps, rev27())
        e = cm.exception
        self.assertIn('2 verifier title(s) not in the rubric set', e.problems[0])
        self.assertEqual(e.problems[1:], ['  - ' + t for t in self.REV25_ONLY])

    def test_2329_against_rev27_lists_2_titles(self):
        self.check(['2026-09-16T2329'])

    def test_2329_plus_2332_against_rev27_lists_2_titles(self):
        self.check(['2026-09-16T2329', '2026-09-16T2332'])

    def test_a_set_row_missing_from_the_paste_is_refused(self):
        extra = vp.set_from_rows(vp.load_rows(REV25) + [{'title': 'The Agent does something new.', 'weight': 3}])
        with self.assertRaises(vp.VerifierError) as cm:
            parse(['2026-09-16T2329', '2026-09-16T2332'], extra)
        self.assertIn('The Agent does something new.', str(cm.exception))


class WhitespaceInTitles(unittest.TestCase):
    """I2-R1-5: a browser copy of the results table can carry U+00A0 inside a title. The join folds it, so the
    paste is no longer refused over an invisible character; a character folding cannot fix is named."""

    def texts(self, replace=None):
        out = []
        for s in ('2026-09-16T2329', '2026-09-16T2332'):
            with open(raw(s), encoding='utf-8') as f:
                t = f.read()
            if replace:
                t = t.replace(*replace)
            out.append((s, t))
        return out

    def test_a_no_break_space_in_3_titles_still_parses_to_the_same_matrix(self):
        want = vp.parse_texts(self.texts(), rev25())
        got = vp.parse_texts(self.texts(('The Agent', 'The\u00a0Agent', 3)), rev25())
        self.assertEqual([r['failed'] for r in got['runs']], [r['failed'] for r in want['runs']])
        self.assertEqual(sum(len(r['failed']) for r in got['runs']), 57)

    def test_a_thin_space_and_a_double_space_fold_on_both_sides(self):
        self.assertEqual(vp.fold_title('The\u2009Agent  creates\ta doc. '), 'The Agent creates a doc.')
        rows = vp.set_from_rows([{'title': 'The Agent does A.', 'weight': 1}])
        text = ('Run #1\n1/1 criteria passed\nRubric\tDecision\tJustification\n'
                'The\u00a0Agent\u2009does  A.\tPass\tok\n')
        m = vp.parse_texts([('paste', text)], rows, mode='reference', runs=1)
        self.assertEqual(m['completed'], [1])

    def test_a_zero_width_space_is_still_refused_and_named(self):
        rows = vp.set_from_rows([{'title': 'The Agent does A.', 'weight': 1}])
        text = ('Run #1\n1/1 criteria passed\nRubric\tDecision\tJustification\n'
                'The\u200bAgent does A.\tPass\tok\n')
        with self.assertRaises(vp.VerifierError) as cm:
            vp.parse_texts([('paste', text)], rows, mode='reference', runs=1)
        self.assertIn('U+200B at 4', cm.exception.problems[1])

    def test_a_set_whose_titles_differ_only_in_whitespace_is_refused(self):
        rows = vp.set_from_rows([{'title': 'The Agent does A.', 'weight': 1},
                                 {'title': 'The Agent  does A.', 'weight': 2}])
        with self.assertRaises(vp.VerifierError) as cm:
            vp.parse_texts([('paste', 'Run #1\n0/2 criteria passed\n')], rows, mode='reference', runs=1)
        self.assertIn('differ only in whitespace', cm.exception.problems[0])


SYN_SET = [{'title': 'The Agent does A.', 'weight': 5},
           {'title': 'The Agent does B.', 'weight': 3},
           {'title': 'The Agent does C.', 'weight': 1}]


def syn_run(k, verdicts):
    lines = ['Run #%d' % k, '%d/3 criteria passed' % verdicts.count('Pass'), 'Rubrics grading results',
             'Outcome', 'Rubric\tDecision\tJustification']
    lines += ['%s\t%s\tjudge text %d' % (r['title'], v, k) for r, v in zip(SYN_SET, verdicts)]
    return '\n'.join(lines) + '\n\n'


class ReferenceMode(unittest.TestCase):
    """E41: an errored rollout marked not completed is accepted; all-fail counts completed rollouts (T3565)."""

    def test_synthetic_errored_rollout(self):
        text = (syn_run(1, ['Fail', 'Pass', 'Pass']) + 'Run #2\nThis rollout errored.\n\n'
                + syn_run(3, ['Fail', 'Fail', 'Pass']))
        s = vp.set_from_rows(SYN_SET)
        m = vp.parse_texts([('ref', text)], s, mode='reference', runs=3, not_completed=[2])
        g = gm.compute(m)
        self.assertEqual(m['completed'], [1, 3])
        self.assertEqual(g['completed'], 2)
        self.assertEqual(g['always_fail'], [1])  # failed on both completed rollouts
        self.assertEqual(g['mean_wpr'], round((100 * 4 / 9.0 + 100 * 1 / 9.0) / 2, 1))
        with self.assertRaises(vp.VerifierError) as cm:  # not marked -> refused
            vp.parse_texts([('ref', text)], s, mode='reference', runs=3)
        self.assertIn('run 2', str(cm.exception))

    def test_t002_kimi_run2_with_rollout5_errored(self):
        m = parse(['2026-09-17T1928'], rev27(), mode='reference', not_completed=[5])
        g = gm.compute(m)
        self.assertEqual(m['completed'], [1, 2, 3, 4, 6])
        self.assertEqual(m['not_completed'], [5])
        self.assertEqual([r['passed'] for r in m['runs']], [34, 34, 27, 31, 25])
        self.assertEqual(g['completed'], 5)
        self.assertEqual(g['always_fail'], [])  # rollout 1 fails only 11, rollout 2 only 18
        self.assertEqual(g['mean_wpr'], 86.0)  # retro T2, Kimi 2
        self.assertEqual(g['fails_per_row']['11'], 4)

    def test_unpasted_rollout_is_not_an_errored_one(self):
        with self.assertRaises(vp.VerifierError) as cm:
            parse(['2026-09-17T2215'], rev27(), mode='reference')
        self.assertIn('run 4 is missing', str(cm.exception))

    def test_a_marked_rollout_with_graded_rows_is_refused(self):
        with self.assertRaises(vp.VerifierError) as cm:
            parse(['2026-09-17T1928'], rev27(), mode='reference', not_completed=[5, 6])
        self.assertIn('run 6 is marked not completed but has graded rows', str(cm.exception))

    def test_reference_mode_still_refuses_a_cut(self):
        with self.assertRaises(vp.VerifierError) as cm:
            parse(['2026-09-18T0128'], rev27(), mode='reference')
        self.assertIn('cut paste', str(cm.exception))


class MS8ById(unittest.TestCase):
    """MS-8: the gate metrics also on the pre-registered rows that still exist, joined by row id."""

    def setUp(self):
        self.m = parse(['2026-09-16T2329', '2026-09-16T2332'], rev25())
        self.sidecar = [{'id': r['n'], 'title': r['title']} for r in self.m['rows']]
        # pre-registered: ids 1-34 (35 was added after design), 36 was removed, id 5 weighed 3 at design,
        # id 19 had other wording at design (the join is by id, not by title)
        self.prereg = [{'id': r['n'], 'title': r['title'], 'weight': r['weight']} for r in self.m['rows'][:34]]
        self.prereg[4]['weight'] = 3
        self.prereg[18]['title'] = 'The Agent labels every company with the card statuses.'
        self.prereg.append({'id': 36, 'title': 'The Agent does a removed thing.', 'weight': 3})

    def test_ms8_on_surviving_rows_with_prereg_weights(self):
        ids = gm.frozen_ids(self.m, [], self.sidecar)
        res = gm.ms8(self.m, self.prereg, ids)
        self.assertEqual(res['removed_ids'], [36])
        self.assertEqual(len(res['kept_ids']), 34)
        w = dict((r['id'], r['weight']) for r in self.prereg if r['id'] != 36)
        tot = float(sum(w.values()))
        wprs = [100 * (tot - sum(w[n] for n in r['failed'] if n in w)) / tot for r in self.m['runs']]
        self.assertEqual(res['weight_total'], 98)
        self.assertEqual(res['mean_wpr'], round(sum(wprs) / 6, 1))
        self.assertEqual(res['always_fail'], [13, 24])
        sigs = set(frozenset(n for n in r['failed'] if n in w) for r in self.m['runs'])
        self.assertEqual(res['signatures'], len(sigs))
        self.assertNotIn('35', res['fails_per_row'])

    def test_frozen_rows_without_ids_are_refused(self):
        with self.assertRaises(vp.VerifierError) as cm:
            gm.frozen_ids(self.m, vp.load_rows(REV25))
        self.assertIn('without an id', str(cm.exception))


class CommandLine(unittest.TestCase):
    """HR12: gate_matrix prints only; it writes no panel comparison file (or any file)."""

    def run_tool(self, tool, args, cwd):
        return subprocess.run([sys.executable, os.path.join(REPO, 'tools', tool)] + args, cwd=cwd,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True)

    def test_gate_matrix_writes_no_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            m = parse(['2026-09-16T2329', '2026-09-16T2332'], rev25())
            prereg = os.path.join(tmp, 'prereg.json')
            ids = os.path.join(tmp, 'ids.json')
            with open(prereg, 'w') as f:
                json.dump([{'id': r['n'], 'weight': r['weight']} for r in m['rows']], f)
            with open(ids, 'w') as f:
                json.dump({'rows': [{'id': r['n'], 'title': r['title']} for r in m['rows']]}, f)
            before = sorted(os.listdir(tmp)), sorted(os.listdir(FIX2)), sorted(os.listdir(FIXV))
            p = self.run_tool('gate_matrix.py', ['--set', REV25, '--prereg', prereg, '--ids', ids,
                                                 raw('2026-09-16T2329'), raw('2026-09-16T2332')], tmp)
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertIn('mean WPR (weight-based): 67.8', p.stdout)
            self.assertIn('always-fail rows (every completed run): 13, 24', p.stdout)
            self.assertIn('MS-8', p.stdout)
            after = sorted(os.listdir(tmp)), sorted(os.listdir(FIX2)), sorted(os.listdir(FIXV))
            self.assertEqual(before, after)
            pj = self.run_tool('gate_matrix.py', ['--json', '--set', REV25, raw('2026-09-16T2329'),
                                                  raw('2026-09-16T2332')], tmp)
            out = json.loads(pj.stdout)
            self.assertEqual(out['frozen']['largest_share_pct'], 16.7)
            self.assertIsNone(out['ms8'])
            self.assertEqual(sorted(os.listdir(tmp)), before[0])

    def test_refusal_exits_2(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = self.run_tool('verifier_parse.py', ['--set', REV25, raw('2026-09-16T2329')], tmp)
            self.assertEqual(p.returncode, 2)
            self.assertIn('cut paste', p.stderr)
            p = self.run_tool('gate_matrix.py', ['--set', REV27, raw('2026-09-16T2329')], tmp)
            self.assertEqual(p.returncode, 2)
            self.assertIn('2 verifier title(s) not in the rubric set', p.stderr)
            p = self.run_tool('verifier_parse.py', ['--set', REV27, '--mode', 'reference', '--not-completed', '5',
                                                    raw('2026-09-17T1928')], tmp)
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertEqual(json.loads(p.stdout)['completed'], [1, 2, 3, 4, 6])
            self.assertEqual(os.listdir(tmp), [])


if __name__ == '__main__':
    unittest.main()
