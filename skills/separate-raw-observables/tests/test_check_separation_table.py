import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
SCRIPT = SKILL / "scripts" / "check_separation_table.py"

# Illustrative table only; it does not report a measurement.
GOOD = {
    "claim": "Example: a quoted bound is said to exclude a class of models.",
    "source": "Example source",
    "quantities": [
        {"id": "Q1", "quantity": "photon arrival times", "layer": "raw", "obtained_from": []},
        {"id": "Q2", "quantity": "normal points", "layer": "reduction", "obtained_from": ["Q1"]},
        {
            "id": "Q3",
            "quantity": "fitted model parameter",
            "layer": "interpreted",
            "obtained_from": ["Q2"],
            "assumptions": ["dynamical model used in the fit"],
            "stated_in_source": "yes",
        },
    ],
    "verdict": {"level": "model-dependent", "basis": "The bound is a parameter of the fitted model.", "depends_on": ["Q3"]},
}


class SeparationTableTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.work = Path(directory.name)

    def run_table(self, table, *args):
        path = self.work / "table.json"
        path.write_text(table if isinstance(table, str) else json.dumps(table), encoding="utf-8")
        return subprocess.run(
            [sys.executable, str(SCRIPT), "check", str(path), *args],
            cwd=self.work, text=True, capture_output=True, timeout=5,
        )

    def result(self, table):
        run = self.run_table(table)
        return run.returncode, json.loads(run.stdout)

    def test_complete_table_passes(self):
        code, result = self.result(GOOD)
        self.assertEqual(code, 0)
        self.assertEqual(result["status"], "complete")
        self.assertEqual(result["quantities_by_layer"], {"raw": 1, "reduction": 1, "interpreted": 1})
        self.assertEqual(result["verdict"], "model-dependent")

    def test_interpreted_quantity_needs_an_assumption(self):
        table = copy.deepcopy(GOOD)
        table["quantities"][2]["assumptions"] = []
        code, result = self.result(table)
        self.assertEqual(code, 1)
        self.assertIn("Q3: an interpreted quantity must list at least one assumption", result["errors"])

    def test_unknown_layer_and_unknown_input_are_errors(self):
        table = copy.deepcopy(GOOD)
        table["quantities"][1]["layer"] = "derived"
        table["quantities"][2]["obtained_from"] = ["Q9"]
        code, result = self.result(table)
        self.assertEqual(code, 1)
        self.assertTrue(any("Q2: 'layer' must be one of" in e for e in result["errors"]))
        self.assertIn("Q3: 'obtained_from' refers to unknown id 'Q9'", result["errors"])

    def test_cycle_is_an_error(self):
        table = copy.deepcopy(GOOD)
        table["quantities"][0]["obtained_from"] = ["Q3"]
        code, result = self.result(table)
        self.assertEqual(code, 1)
        self.assertTrue(any(e.startswith("cycle in 'obtained_from'") for e in result["errors"]))

    def test_raw_observable_verdict_reaching_a_model_is_warned(self):
        table = copy.deepcopy(GOOD)
        table["verdict"] = {"level": "raw-observable", "basis": "Claimed directly measured.", "depends_on": ["Q3"]}
        code, result = self.result(table)
        self.assertEqual(code, 0)
        self.assertEqual(result["status"], "complete-with-warnings")
        self.assertIn("verdict is 'raw-observable' but depends on interpreted quantities: Q3", result["warnings"])
        self.assertEqual(self.run_table(table, "--strict").returncode, 1)

    def test_raw_observable_verdict_on_reduced_data_is_not_warned(self):
        table = copy.deepcopy(GOOD)
        table["quantities"] = table["quantities"][:2]
        table["verdict"] = {"level": "raw-observable", "basis": "Follows from reduced arrival times.", "depends_on": ["Q2"]}
        code, result = self.result(table)
        self.assertEqual(code, 0)
        self.assertEqual(result["status"], "complete")

    def test_circularity_under_a_raw_observable_verdict_is_warned(self):
        table = copy.deepcopy(GOOD)
        table["quantities"][1]["flags"] = ["circularity"]
        table["verdict"] = {"level": "raw-observable", "basis": "Claimed directly measured.", "depends_on": ["Q2"]}
        _, result = self.result(table)
        self.assertIn("verdict is 'raw-observable' but circularity is flagged on: Q2", result["warnings"])

    def test_layer_order_and_unstated_prior_warnings(self):
        table = copy.deepcopy(GOOD)
        table["quantities"][1]["obtained_from"] = ["Q3"]
        table["quantities"][2]["flags"] = ["unstated-prior"]
        _, result = self.result(table)
        self.assertIn("Q2: reduction obtained from interpreted quantity Q3; check the layers", result["warnings"])
        self.assertIn("Q3: flagged 'unstated-prior' but 'stated_in_source' is not 'no' or 'partial'", result["warnings"])

    def test_missing_verdict_and_bad_verdict_level_are_errors(self):
        table = copy.deepcopy(GOOD)
        del table["verdict"]
        code, result = self.result(table)
        self.assertEqual(code, 1)
        self.assertIn("missing 'verdict' object with 'level' and 'basis'", result["errors"])
        table["verdict"] = {"level": "wrong", "basis": "x"}
        _, result = self.result(table)
        self.assertTrue(any("'verdict.level' must be one of" in e for e in result["errors"]))

    def test_unreadable_inputs_report_usage_errors(self):
        run = self.run_table("{not json")
        self.assertEqual(run.returncode, 2)
        self.assertIn("is not valid JSON", run.stderr)
        missing = subprocess.run(
            [sys.executable, str(SCRIPT), "check", str(self.work / "absent.json")],
            text=True, capture_output=True, timeout=5,
        )
        self.assertEqual(missing.returncode, 2)
        self.assertIn("cannot read", missing.stderr)


class ReviewFeedbackTest(unittest.TestCase):
    setUp = SeparationTableTest.setUp
    run_table = SeparationTableTest.run_table
    result = SeparationTableTest.result
    def raw_verdict_table(self):
        table = copy.deepcopy(GOOD)
        table["quantities"][2] = {"id": "Q3", "quantity": "binned counts", "layer": "reduction", "obtained_from": ["Q2"]}
        table["verdict"] = {"level": "raw-observable", "basis": "Follows from reduced counts.", "depends_on": ["Q3"]}
        return table

    def test_raw_observable_with_missing_or_empty_depends_on_still_warns(self):
        for depends in (None, []):
            with self.subTest(depends=depends):
                table = copy.deepcopy(GOOD)
                table["verdict"] = {"level": "raw-observable", "basis": "Claimed directly measured."}
                if depends is not None:
                    table["verdict"]["depends_on"] = depends
                code, result = self.result(table)
                self.assertEqual(code, 0)
                self.assertIn(
                    "verdict is 'raw-observable' but 'verdict.depends_on' is missing or empty; checking every quantity instead",
                    result["warnings"],
                )
                self.assertIn("verdict is 'raw-observable' but the table contains interpreted quantities: Q3", result["warnings"])

    def test_model_dependent_with_missing_depends_on_warns(self):
        table = copy.deepcopy(GOOD)
        del table["verdict"]["depends_on"]
        _, result = self.result(table)
        self.assertIn(
            "verdict is 'model-dependent' but 'verdict.depends_on' is missing or empty; checking every quantity instead",
            result["warnings"],
        )

    def test_inconclusive_without_depends_on_is_not_warned(self):
        table = copy.deepcopy(GOOD)
        table["verdict"] = {"level": "inconclusive", "basis": "Source product definition not checked."}
        code, result = self.result(table)
        self.assertEqual(code, 0)
        self.assertEqual(result["warnings"], [])

    def test_unhashable_entries_give_clean_invalid_json(self):
        cases = []
        table = copy.deepcopy(GOOD)
        table["quantities"][2]["obtained_from"] = [{"id": "Q2"}, ["Q2"]]
        cases.append(table)
        table = copy.deepcopy(GOOD)
        table["verdict"]["depends_on"] = [{"id": "Q3"}]
        cases.append(table)
        table = copy.deepcopy(GOOD)
        table["verdict"] = {"level": "raw-observable", "basis": "x", "depends_on": ["Q3"]}
        table["quantities"][1]["obtained_from"] = 1
        cases.append(table)
        table = copy.deepcopy(GOOD)
        table["verdict"] = {"level": "raw-observable", "basis": "x", "depends_on": ["Q3"]}
        table["quantities"][1]["obtained_from"] = "Q1"
        cases.append(table)
        for table in cases:
            with self.subTest(table=table):
                run = self.run_table(table)
                self.assertEqual(run.returncode, 1, run.stderr)
                self.assertNotIn("Traceback", run.stderr)
                self.assertEqual(json.loads(run.stdout)["status"], "invalid")

    def test_self_loop_is_an_error(self):
        table = copy.deepcopy(GOOD)
        table["quantities"][0]["obtained_from"] = ["Q1"]
        code, result = self.result(table)
        self.assertEqual(code, 1)
        self.assertIn("Q1: cannot be obtained from itself", result["errors"])

    def test_duplicate_id_keeps_the_first_definition(self):
        table = copy.deepcopy(GOOD)
        table["quantities"].append({"id": "Q2", "quantity": "duplicate", "layer": "interpreted", "obtained_from": ["Q1"], "assumptions": ["x"], "stated_in_source": "yes"})
        code, result = self.result(table)
        self.assertEqual(code, 1)
        self.assertIn("Q2: duplicate id; keeping the first definition", result["errors"])
        self.assertEqual(result["quantities_by_layer"], {"raw": 1, "reduction": 1, "interpreted": 1})

    def test_raw_with_assumptions_is_warned(self):
        table = copy.deepcopy(GOOD)
        table["quantities"][0].update(assumptions=["template"], stated_in_source="yes")
        _, result = self.result(table)
        self.assertIn("Q1: a raw observable lists assumptions; check whether it belongs to reduction", result["warnings"])

    def test_reduction_or_interpreted_without_inputs_is_warned(self):
        for index, layer in ((1, "reduction"), (2, "interpreted")):
            with self.subTest(layer=layer):
                table = copy.deepcopy(GOOD)
                table["quantities"][index]["obtained_from"] = []
                _, result = self.result(table)
                qid = table["quantities"][index]["id"]
                self.assertIn(f"{qid}: {layer} quantity lists no inputs in 'obtained_from'", result["warnings"])

    def test_model_dependent_checks_reach_not_whole_table(self):
        table = copy.deepcopy(GOOD)
        table["verdict"]["depends_on"] = ["Q2"]
        _, result = self.result(table)
        self.assertIn(
            "verdict is 'model-dependent' but no quantity it depends on is 'interpreted' or a 'reduction' with assumptions or 'prior-sensitivity'",
            result["warnings"],
        )
        _, result = self.result(GOOD)
        self.assertEqual(result["warnings"], [])

    def test_partial_stated_in_source_with_unstated_prior_is_not_warned(self):
        table = copy.deepcopy(GOOD)
        table["quantities"][2].update(stated_in_source="partial", flags=["unstated-prior"])
        code, result = self.result(table)
        self.assertEqual(code, 0)
        self.assertEqual(result["warnings"], [])
        table["quantities"][2]["stated_in_source"] = "yes"
        _, result = self.result(table)
        self.assertIn("Q3: flagged 'unstated-prior' but 'stated_in_source' is not 'no' or 'partial'", result["warnings"])

    def test_assumptions_with_omitted_or_na_stated_in_source_are_warned(self):
        for stated in (None, "n.a."):
            with self.subTest(stated=stated):
                table = copy.deepcopy(GOOD)
                table["quantities"][1].update(assumptions=["selection cut"])
                if stated is not None:
                    table["quantities"][1]["stated_in_source"] = stated
                _, result = self.result(table)
                self.assertIn(
                    "Q2: lists assumptions but 'stated_in_source' is 'n.a.' or omitted; say whether the source states them",
                    result["warnings"],
                )

    def test_raw_observable_reaching_reduction_with_assumptions_or_prior_sensitivity(self):
        for extra in ({"assumptions": ["foreground template"], "stated_in_source": "yes"}, {"flags": ["prior-sensitivity"]}):
            with self.subTest(extra=extra):
                table = self.raw_verdict_table()
                table["quantities"][1].update(extra)
                _, result = self.result(table)
                self.assertIn(
                    "verdict is 'raw-observable' but depends on reduction quantities with assumptions or 'prior-sensitivity': Q2",
                    result["warnings"],
                )
        code, result = self.result(self.raw_verdict_table())
        self.assertEqual(code, 0)
        self.assertEqual(result["warnings"], [])



    def test_model_dependent_accepts_reduction_with_assumptions_under_strict(self):
        table = {
            "claim": "Example: foreground-subtracted counts show an excess.",
            "source": "Example source",
            "quantities": [
                {"id": "Q1", "quantity": "raw detector counts", "layer": "raw", "obtained_from": []},
                {
                    "id": "Q2",
                    "quantity": "foreground-subtracted counts",
                    "layer": "reduction",
                    "obtained_from": ["Q1"],
                    "assumptions": ["parametric foreground template"],
                    "stated_in_source": "yes",
                },
            ],
            "verdict": {
                "level": "model-dependent",
                "basis": "The excess depends on the foreground template used during reduction.",
                "depends_on": ["Q2"],
            },
        }
        run = self.run_table(table, "--strict")
        self.assertEqual(run.returncode, 0, run.stderr)
        result = json.loads(run.stdout)
        self.assertEqual(result["status"], "complete")
        self.assertEqual(result["warnings"], [])



    def test_deep_chain_does_not_hit_recursion_limit(self):
        n = 1200
        chain = [{"id": "Q1", "quantity": "raw input", "layer": "raw", "obtained_from": []}]
        for i in range(2, n):
            chain.append({"id": f"Q{i}", "quantity": f"step {i}", "layer": "reduction", "obtained_from": [f"Q{i - 1}"]})
        chain.append({
            "id": f"Q{n}",
            "quantity": "final inferred value",
            "layer": "interpreted",
            "obtained_from": [f"Q{n - 1}"],
            "assumptions": ["physical model"],
            "stated_in_source": "yes",
        })
        for order, quantities in (("oldest-first", chain), ("newest-first", list(reversed(chain)))):
            with self.subTest(order=order):
                table = {
                    "claim": "Example deep chain.",
                    "source": "Example source",
                    "quantities": quantities,
                    "verdict": {"level": "model-dependent", "basis": "Uses final inferred value.", "depends_on": [f"Q{n}"]},
                }
                run = self.run_table(table, "--strict")
                self.assertEqual(run.returncode, 0, run.stderr)
                result = json.loads(run.stdout)
                self.assertEqual(result["status"], "complete")
                self.assertEqual(result["warnings"], [])


if __name__ == "__main__":
    unittest.main()
