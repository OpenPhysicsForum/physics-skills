import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "review_pin.py"


class ReviewPinTest(unittest.TestCase):
    def setUp(self):
        area = tempfile.TemporaryDirectory()
        self.addCleanup(area.cleanup)
        self.root = Path(area.name)
        (self.root / "note.md").write_text("Uniform area", encoding="utf-8")
        self.dep = self.root / "sampler rule.txt"
        self.dep.write_text("r/R = sqrt(u)", encoding="utf-8")

    def run_cli(self, *args):
        return subprocess.run([sys.executable, str(SCRIPT), *args], cwd=self.root,
                              capture_output=True, text=True, timeout=10)

    def make_pin(self):
        run = self.run_cli("pin", "note.md", self.dep.name)
        self.assertEqual(run.returncode, 0, run.stderr)
        (self.root / "pin.json").write_text(run.stdout, encoding="utf-8")
        return json.loads(run.stdout)

    def test_dependency_change_invalidates_unchanged_note(self):
        self.make_pin()
        self.assertEqual(self.run_cli("check", "pin.json").returncode, 0)
        self.dep.write_text("r/R = u", encoding="utf-8")
        changed = self.run_cli("check", "pin.json")
        self.assertEqual(changed.returncode, 1)
        self.assertIn("changed  sampler rule.txt", changed.stdout)
        self.assertIn("match  note.md", changed.stdout)

    def test_missing_dependency_is_reported(self):
        self.make_pin()
        self.dep.unlink()
        run = self.run_cli("check", "pin.json")
        self.assertEqual(run.returncode, 1)
        self.assertIn(self.dep.name, run.stderr)

    def test_empty_manifest_cannot_pass(self):
        (self.root / "bad.json").write_text('{"format":"sha256-v1","files":{}}', encoding="utf-8")
        self.assertNotEqual(self.run_cli("check", "bad.json").returncode, 0)

    def test_only_complete_pins_are_emitted(self):
        run = self.run_cli("pin", "note.md", "missing")
        self.assertNotEqual(run.returncode, 0)
        self.assertEqual(run.stdout, "")


if __name__ == "__main__":
    unittest.main()
