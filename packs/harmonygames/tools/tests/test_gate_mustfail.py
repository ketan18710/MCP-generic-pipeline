"""Must-FAIL tests for the stage gate (OC-108): every gate has to be able to FAIL.

Run: python3 -m unittest tools.tests.test_gate_mustfail
Fixtures: tools/tests/fixtures/gate_mustfail/README.md
"""
import json
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
ROOT = os.path.dirname(TOOLS)
FIX = os.path.join(HERE, "fixtures", "gate_mustfail")
sys.path.insert(0, TOOLS)

import stage_gate as sg  # noqa: E402
import trap_plan_check as tpc  # noqa: E402

# Gates that pass on an empty task because there is nothing yet to check. Each has an earlier gate that fails first:
# 1.4/1.5 after 1.1/1.2, 4.2/4.5 after 4.1/4.4, 4.7 after 4.3/4.6, 5.2d after 5.2, 6.4 after 6.1.
VACUOUS = {"1.4", "1.5", "4.2", "4.5", "4.7", "5.2d", "6.4"}


def check_by_id(cid):
    for st in json.load(open(sg.MANIFEST))["stages"]:
        for c in st["checks"]:
            if c["id"] == cid:
                return c
    raise KeyError(cid)


def empty_task(tmp):
    t = os.path.join(tmp, "task")
    os.makedirs(t)
    shutil.copy(os.path.join(ROOT, "docs", "templates", "TASK_README_V2.md"), os.path.join(t, "README.md"))
    shutil.copy(os.path.join(ROOT, "docs", "templates", "BUDGET_V3.md"), os.path.join(t, "BUDGET.md"))
    for f in ("1_assignment.md", "0_PERMISSION.md"):
        shutil.copy(os.path.join(FIX, f), os.path.join(t, f))
    return t


class EmptyTask(unittest.TestCase):
    def test_nothing_passes_after_stage_0_but_the_vacuous_gates(self):
        with tempfile.TemporaryDirectory() as tmp:
            rows, _, _, _ = sg.gate(empty_task(tmp), every=True)
        passed = {r["id"] for r in rows if r["status"] == "PASS" and r["stage"] != 0}
        self.assertEqual(passed - VACUOUS, set(), "gates that PASS on an empty task: they check nothing")

    def test_premortem_gate_ignores_the_template_example(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = empty_task(tmp)
            v = sg.variables(t)
            self.assertEqual(sg.run_check(check_by_id("3.6p"), v)[0], "FAIL")
            open(os.path.join(t, "5_seed.sql"), "w").write("BEGIN; COMMIT;\n")
            v = sg.variables(t)
            with open(os.path.join(t, "0_STATUS.md"), "w") as f:
                f.write(f"pre-mortem: PASS 2026-11-08 {v['seed8']} (PM1 9/9, PM2 9/9, PM3 9/9, PM4 9/9)\n")
            self.assertEqual(sg.run_check(check_by_id("3.6p"), v)[0], "PASS")


class KilledDesign(unittest.TestCase):
    text = open(os.path.join(FIX, "design_016_v04.md"), encoding="utf-8").read()

    def test_trap_plan_check_fails_it_on_medium(self):
        findings, _ = tpc.check(self.text, root=ROOT, difficulty="medium")
        errors = {(f[2], f[1]) for f in findings if f[0] == "ERROR"}
        for want in [("LEVER_CAP", "L3"), ("LEVER_CAP", "L4"), ("LEVER_CAP", "L5"), ("TRAP_WEIGHT", "-")]:
            self.assertIn(want, errors)
        # the counted-trap number is a design guide since OC-111: reported, never an error
        self.assertIn(("WARN", "CUT_COUNT"), {(f[0], f[2]) for f in findings})

    def test_a_plan_without_weights_cannot_dodge_the_caps(self):
        no_weight = self.text.replace("| Weight |", "| Notes |")
        findings, _ = tpc.check(no_weight, root=ROOT, difficulty="medium")
        self.assertTrue([f for f in findings if f[0] == "ERROR" and f[2] == "COLUMN" and "Weight" in f[3]])

    def test_without_a_mode_they_are_warnings(self):
        findings, _ = tpc.check(self.text, root=ROOT)
        self.assertFalse([f for f in findings if f[0] == "ERROR" and f[2] in ("CUT_COUNT", "LEVER_CAP", "TRAP_WEIGHT")])

    def test_gate_2_2_is_wired_to_the_mode(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = empty_task(tmp)
            shutil.copy(os.path.join(FIX, "design_016_v04.md"), os.path.join(t, "3_design.md"))
            status, detail = sg.run_check(check_by_id("2.2"), sg.variables(t))
        self.assertEqual(status, "FAIL", detail)
        self.assertIn("ERROR", detail)


class AskOverlapNameRoute(unittest.TestCase):
    """Gate 3.5w passed task 016 v0.4: it never saw file names, split 'GoldFrame', or checked the spec against the seed."""
    import ask_overlap_check as ao
    design = {"name": "t016", "request": "send me the file for the card upgrade video", "spec_titles": [],
              "request_verbs": [], "names": ["Marcus"]}
    trap = {"id": "T05", "status": "counted", "ts": "1758301100.3",
            "decider": "Also GoldFrame_9x16 has the top row cut off, Marcus needs to re-export it",
            "ask": "Card upgrade video", "stop": "card upgrade 15s is up, it's the gold frame one. both sizes",
            "ask_nouns": ["card", "upgrade", "video"],
            "counts": {"goldframe": {"newer": 0, "all": 0}, "gold": {"newer": 2, "all": 40},
                       "frame": {"newer": 1, "all": 30}, "top": {"newer": 60, "all": 900},
                       "row": {"newer": 60, "all": 900}, "cut": {"newer": 60, "all": 900}}}
    seed = ("INSERT INTO slack.slack_messages VALUES\n  ('id1', '1758301100.3', 'C1', 'message', 'U1',\n"
            "   'Also GoldFrame_9x16 has the top row cut off, Marcus needs to re-export it',\n   '[]'),\n"
            "  ('id2', '1757503132.4', 'C1', 'message', 'U2',\n"
            "   'card upgrade 15s is up, it''s the gold frame one. both sizes',\n"
            "   '[{\"name\": \"ZM_UA_GoldFrame_9x16.mp4\"}]');\n")

    def flags(self, trap, **kw):
        spec = {"designs": [dict(self.design, traps=[trap])]}
        _, n, table = self.ao.run(spec, self.ao.Counts(), with_d=True, quiet=True, **kw)
        return n, table[0][2]

    def test_the_stop_nickname_finds_the_decider(self):
        n, r = self.flags(dict(self.trap, decider_files=[], stop_files=[]))
        self.assertEqual(n, 1)
        self.assertTrue(r["N"] or r["C"], r)

    def test_file_names_come_from_the_seed(self):
        n, r = self.flags(self.trap, require_files=True, seed_sql=self.seed)
        self.assertEqual(n, 1)
        self.assertFalse(r.get("F"), "with the seed, the file names are read from it")
        self.assertFalse(r.get("S"))

    def test_a_stale_spec_fails(self):
        stale = dict(self.trap, decider="the cook in the 9:16 has his hat going through the counter")
        n, r = self.flags(stale, require_files=True, seed_sql=self.seed)
        self.assertEqual(n, 1)
        self.assertTrue(r.get("S"))

    def test_a_glossed_decider_is_no_name_route(self):
        tr = dict(self.trap, decider="Ağustos build'inden hiçbir video reklama çıkmasın",
                  gloss="ağustos=august build+inden=build video=video reklam+a=ad",
                  stop="win streak montage, both sizes, made from the august build", decider_files=[], stop_files=[],
                  counts={"ağustos": {"newer": 0, "all": 3}, "build": {"newer": 0, "all": 3}})
        _, r = self.flags(tr)
        self.assertFalse(r["N"], r)

    def test_gate_3_5w_is_wired(self):
        cmd = check_by_id("3.5w")["cmd"]
        for flag in ("--strict", "--with-d", "--require-files", "--seed-sql"):
            self.assertIn(flag, cmd)


class StatusClock(unittest.TestCase):
    def test_a_status_line_written_ahead_of_the_clock_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = empty_task(tmp)
            with open(os.path.join(t, "0_STATUS.md"), "w") as f:
                f.write("- 2026-11-08T00:30+05:30 START Design\n- 2099-01-01T04:35+05:30 · council done\n")
            self.assertEqual(sg.run_check(check_by_id("0.5"), sg.variables(t))[0], "FAIL")
            with open(os.path.join(t, "0_STATUS.md"), "w") as f:
                f.write("- 2026-11-08T00:30+05:30 START Design\n")
            self.assertEqual(sg.run_check(check_by_id("0.5"), sg.variables(t))[0], "PASS")


@unittest.skipUnless(__import__("localdb").available("2025-10-01"), "needs the 2025-10-01 dump (tools/localdb.py)")
class SeedCoherence(unittest.TestCase):
    """verify-seed V10-V14 (OC-109) on task 016's real seeds: each check fails the seed whose dry run or PM-4 found
    that defect, and passes the build that fixed it."""
    import localdb
    seeds = os.path.join(FIX, "seeds")
    expect = {
        "seed_016_v03_9db25561.sql": {"V11_cancelled_vs_held", "V12_notice_copies", "V13_sender_presence",
                                      "V14_slack_file_ids"},
        # V3: its `messages_total = (SELECT count(*) ...)` set Vincent one under the export's count (+N-1 for N new mails),
        # the defect platform /injection run 1 on task 016 failed (C-1); V3 now checks the counter's move, not rows.
        "seed_016_v04_f26bb9ca.sql": {"V3_service_counters", "V10_thread_fields", "V12_notice_copies"},
        "seed_016_parked_80552498.sql": {"V3_service_counters"},  # the same count(*) update as f26bb9ca
        "seed_016_order_broken.sql": {"V3_service_counters", "V10_thread_fields", "V15_order"},  # built from 80552498
    }

    def test_each_seed_fails_exactly_its_known_defects(self):
        for name, want in self.expect.items():
            with tempfile.TemporaryDirectory() as tmp:
                out = os.path.join(tmp, "v.json")
                self.localdb.verify_seed(os.path.join(self.seeds, name), "2025-10-01", json_out=out)
                got = {c["id"] for c in json.load(open(out))["checks"] if c["status"] == "FAIL"}
            self.assertEqual(got, want, name)


class PrecheckStop(unittest.TestCase):
    def run_grade(self, grade):
        with tempfile.TemporaryDirectory() as tmp:
            t = empty_task(tmp)
            d = os.path.join(t, "evidence", "runs", "precheck_1")
            os.makedirs(d)
            json.dump(grade, open(os.path.join(d, "hand_grade.json"), "w"))
            return sg.run_check(check_by_id("5.1p"), sg.variables(t))

    def test_task_015_style_score_over_the_cap_hardens(self):
        self.assertEqual(self.run_grade({"score_pct": 93.1, "planned_traps_missed": 3})[0], "FAIL")

    def test_no_planned_trap_missed_hardens(self):
        self.assertEqual(self.run_grade({"score_pct": 70.0, "planned_traps_missed": 0})[0], "FAIL")

    def test_well_under_the_cap_with_misses_proceeds(self):
        self.assertEqual(self.run_grade({"score_pct": 50.0, "planned_traps_missed": 4})[0], "PASS")

    def test_within_25_of_the_cap_needs_the_step(self):
        # one pre-check predicts its batch only to within about 25 points (PIPELINE_FIX_2026-11-15)
        self.assertEqual(self.run_grade({"score_pct": 70.0, "planned_traps_missed": 4})[0], "FAIL")

    def test_within_25_of_the_cap_with_the_step_on_proceeds(self):
        self.assertEqual(self.run_grade({"score_pct": 70.0, "planned_traps_missed": 4, "harden_step_on": True})[0], "PASS")

    def test_no_grade_saved_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(sg.run_check(check_by_id("5.1p"), sg.variables(empty_task(tmp)))[0], "FAIL")


if __name__ == "__main__":
    unittest.main()
