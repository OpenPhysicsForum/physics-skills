import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
SCRIPT = SKILL / "scripts" / "bubble_probe.py"


class BubbleProbeTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.work = Path(directory.name)

    def invoke(self, *args):
        return subprocess.run(
            [sys.executable, str(SCRIPT), *map(str, args)],
            cwd=self.work, text=True, capture_output=True, timeout=5,
        )

    def check(self, *args):
        result = self.invoke("check", *args)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_exact_nonlocal_witness_at_four(self):
        witness = self.check("--mr", "4")
        self.assertEqual(witness["status"], "counterexample")
        self.assertEqual(witness["mr"], "4")
        self.assertEqual(witness["exact_exponent"], "-8")
        self.assertEqual(witness["exact_sign"], "positive")
        self.assertEqual(witness["finite_local_value"], "0")

    def test_restricted_domain_rejects_four_before_certifying_a_witness(self):
        result = self.check("--mr", "4", "--min-mr", "5")
        self.assertEqual(result["status"], "out-of-scope")
        self.assertEqual(result["domain"], {"mr_gt": "0", "mr_min_inclusive": "5"})
        self.assertNotIn("exact_exponent", result)

    def test_fractional_exponent_is_exact_and_lower_bound_is_inclusive(self):
        result = self.check("--mr", "7/3", "--min-mr", "7/3")
        self.assertEqual(result["status"], "counterexample")
        self.assertEqual(result["exact_exponent"], "-14/3")

    def test_suppressed_tail_is_not_rounded_to_zero(self):
        result = self.check("--mr", "1000")
        self.assertEqual(result["status"], "counterexample")
        self.assertEqual(result["exact_exponent"], "-2000")
        self.assertEqual(result["exact_sign"], "positive")

    def test_contact_and_negative_separation_are_out_of_scope(self):
        for mr in ("0", "-4", "-1/2"):
            with self.subTest(mr=mr):
                result = self.check(f"--mr={mr}")
                self.assertEqual(result["status"], "out-of-scope")
                self.assertNotIn("finite_local_value", result)

    def test_invalid_separation_and_negative_lower_bound_are_errors(self):
        for args, message in (
            (("--mr", "1/0"), "expected a finite rational separation"),
            (("--mr", "4", "--min-mr", "-1"), "minimum mr must be nonnegative"),
            (("--mr=4", "--min-mr=-1/2"), "minimum mr must be nonnegative"),
        ):
            with self.subTest(args=args):
                result = self.invoke("check", *args)
                self.assertEqual(result.returncode, 2)
                self.assertIn(message, result.stderr)

    def test_demo_writes_a_consistent_witness(self):
        out = self.work / "demo"
        result = self.invoke("demo", "--out", out)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual({path.name for path in out.iterdir()}, {"witness.md", "witness.json"})
        witness = json.loads((out / "witness.json").read_bytes())
        self.assertEqual(witness, self.check("--mr", "4"))
        self.assertEqual(json.loads(result.stdout), witness)
        memo = (out / "witness.md").read_text(encoding="utf-8")
        self.assertIn(f"e^{{{witness['exact_exponent']}}}>0", memo)

    def test_demo_does_not_overwrite_a_reviewed_witness(self):
        out = self.work / "demo"
        out.mkdir()
        witness = out / "witness.md"
        witness.write_text("prior review", encoding="utf-8")
        result = self.invoke("demo", "--out", out)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(witness.read_text(encoding="utf-8"), "prior review")


if __name__ == "__main__":
    unittest.main()
