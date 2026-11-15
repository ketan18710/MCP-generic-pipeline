import json
import tempfile
import unittest
from pathlib import Path

from tools.hgq import core

DUMMY = {"str": "x", "int": 1, "ident": "slack.slack_users", "list": ["a", "b"]}


class ProbeLibraryTest(unittest.TestCase):
    def test_every_probe_renders_and_is_readonly(self):
        probes = core.load_probes()
        self.assertGreater(len(probes), 20)
        for probe in probes.values():
            params = {p.name: DUMMY[p.kind] for p in probe.params if p.default is None}
            sql = core.render_probe(probe, params)
            self.assertNotIn("{{", sql, probe.id)
            core.check_readonly(sql, probe.id)
            self.assertIn(probe.mode, core.MODES)
            self.assertIn(probe.cost, core.COSTS)

    def test_missing_and_unknown_params(self):
        probe = core.load_probes()["slack_user_activity"]
        with self.assertRaises(core.HgqError):
            core.render_probe(probe, {})
        with self.assertRaises(core.HgqError):
            core.render_probe(probe, {"slack_user_id": "U1", "nope": 1})


class RenderingTest(unittest.TestCase):
    def test_literals_are_escaped(self):
        self.assertEqual(core.sql_literal("it's"), "'it''s'")

    def test_param_kinds(self):
        self.assertEqual(core.render_param(core.Param("n", "int"), "30"), "30")
        self.assertEqual(core.render_param(core.Param("l", "list"), ["a", "b'c"]), "('a', 'b''c')")
        self.assertEqual(core.render_param(core.Param("l", "list"), "a|b"), "('a', 'b')")
        self.assertEqual(core.render_param(core.Param("t", "ident"), "snowflake.wh_x__y"), "snowflake.wh_x__y")
        for kind, bad in (("int", "3; drop"), ("ident", "slack.users; drop"), ("list", []), ("str", ["x"])):
            with self.assertRaises(core.HgqError, msg=kind):
                core.render_param(core.Param("p", kind), bad)


class ReadonlyTest(unittest.TestCase):
    def test_rejects_writes_and_semicolons(self):
        for sql in ("UPDATE slack.slack_users SET name = 'x'", "SELECT 1; DELETE FROM t",
                    "DELETE FROM slack.slack_messages", "WITH a AS (SELECT 1) INSERT INTO t SELECT * FROM a",
                    "DROP TABLE x"):
            with self.assertRaises(core.HgqError, msg=sql):
                core.check_readonly(sql, "t")

    def test_allows_keywords_inside_literals_and_names(self):
        core.check_readonly("SELECT updated_at, deleted, \"dateLastActivity\" FROM t WHERE text ~* 'update|delete;'", "t")
        core.check_readonly("SELECT $q$ drop table; $q$ AS s", "t")


class ComposeTest(unittest.TestCase):
    def test_compose_structure_and_tag_collision(self):
        blocks = [core.Block("A1", "first", "rows", "SELECT 1 AS n"),
                  core.Block("A2", "has $q$ inside", "value", "SELECT to_jsonb($q$x$q$::text)")]
        sql = core.compose(blocks, "t")
        self.assertIn("SELECT id, purpose, query, result", sql)
        self.assertEqual(sql.count("UNION ALL"), 1)
        self.assertIn("$q1$SELECT to_jsonb($q$x$q$::text)$q1$", sql)
        self.assertTrue(sql.rstrip().endswith("ORDER BY ord;"))

    def test_plan_defaults_exclude_and_duplicates(self):
        with tempfile.TemporaryDirectory() as tmp:
            plan = Path(tmp) / "r.plan.json"
            plan.write_text(json.dumps({
                "defaults": {"slack_user_id": "EMPLOYEE_0016_SLACK_ID", "unused": 1},
                "blocks": [{"as": "R1", "probe": "slack_user_activity"},
                           {"as": "C1", "mode": "value", "sql": "SELECT to_jsonb(1)"},
                           {"as": "X", "probe": "linear_teams"}]}))
            _, blocks = core.load_plan(plan, core.load_probes(), exclude=["X"])
            self.assertEqual([b.alias for b in blocks], ["R1", "C1"])
            self.assertIn("'EMPLOYEE_0016_SLACK_ID'", blocks[0].sql)
            plan.write_text(json.dumps({"blocks": [{"as": "D", "probe": "linear_teams"},
                                                   {"as": "D", "probe": "confluence_spaces"}]}))
            with self.assertRaises(core.HgqError):
                core.load_plan(plan, core.load_probes())


    def test_universe_date_sets_probe_windows(self):
        with tempfile.TemporaryDirectory() as tmp:
            plan = Path(tmp) / "u.plan.json"
            for date, until, since in (("2025-10-01", "'2025-10-01'", "'2025-06-18'"),
                                       ("2026-02-14", "'2026-02-14'", "'2025-11-01'")):
                plan.write_text(json.dumps({"universe_date": date, "defaults": {"pattern": "x"},
                                            "blocks": [{"as": "S", "probe": "slack_search"}]}))
                _, blocks = core.load_plan(plan, core.load_probes())
                self.assertIn(until, blocks[0].sql)
                self.assertIn(since, blocks[0].sql)
            plan.write_text(json.dumps({"universe_date": "2026-01-01", "blocks": []}))
            with self.assertRaises(core.HgqError):
                core.load_plan(plan, core.load_probes())
        sql = core.render_probe(core.load_probes()["slack_search"], {"pattern": "x"})
        self.assertIn("'2026-02-14'", sql)


class PackTest(unittest.TestCase):
    def test_heavy_alone_and_budget(self):
        mk = lambda a, c: core.Block(a, a, "rows", "SELECT 1", cost=c)
        blocks = [mk("L1", "light"), mk("H1", "heavy"), mk("M1", "medium"), mk("M2", "medium"),
                  mk("M3", "medium"), mk("L2", "light"), mk("H2", "heavy")]
        parts = core.pack(blocks, budget=10)
        self.assertEqual([[b.alias for b in p] for p in parts],
                         [["L1", "M1", "M2", "M3"], ["L2"], ["H1"], ["H2"]])
        with self.assertRaises(core.HgqError):
            mk("X", "huge")


class IngestTest(unittest.TestCase):
    def test_ingest_string_encoded_results_digest_and_cache(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            (tmp / "round9.blocks.json").write_text(json.dumps({"S": {"probe": "schema_tables"}}))
            rows = [{"id": "S", "purpose": "tables", "query": "q", "result": json.dumps({"slack": ["slack_users"]})},
                    {"id": "L", "purpose": "list", "query": "q", "result": json.dumps([{"a": i} for i in range(15)])}]
            (tmp / "round9.result.json").write_text("pasted:\n" + json.dumps(rows, indent=1))
            cache = tmp / "cache.json"
            info = core.ingest(tmp / "round9.result.json", cache_path=cache)
            out = Path(info["out_dir"])
            self.assertEqual(out.name, "round9")
            self.assertEqual(json.loads((out / "L.json").read_text())["result"][0], {"a": 0})
            digest = (out / "digest.md").read_text()
            self.assertIn("## L: list", digest)
            self.assertIn("5 more", digest)
            self.assertEqual(json.loads(cache.read_text())["tables"], {"slack": ["slack_users"]})
            self.assertEqual(core.schema_warnings("SELECT * FROM slack.nope", json.loads(cache.read_text()), "b"),
                             ["b: slack.nope is not in the schema cache"])


if __name__ == "__main__":
    unittest.main()
