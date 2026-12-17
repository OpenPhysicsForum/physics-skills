#!/usr/bin/env python3
"""Build a bundled synthetic reader and check navigation with Node.js.

The test uses temporary output and requires no browser, packages, or network.
It skips when Node.js is not available on PATH.
"""

from contextlib import redirect_stderr, redirect_stdout
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_reader import main


SCRIPTS = Path(__file__).resolve().parent
NODE = shutil.which("node")


@unittest.skipUnless(NODE, "Node.js is required for dynamic reader checks")
class ReaderRuntimeTests(unittest.TestCase):
    def test_synthetic_reader_navigation_with_and_without_footer(self):
        for footer in (None, {
            "credit": "Created by the Example Authors for reader regression tests.",
            "rights": "Synthetic test content; see example terms.",
            "rights_url": "https://example.org/terms",
        }):
            with self.subTest(footer=footer), tempfile.TemporaryDirectory() as directory:
                raw = json.loads((SCRIPTS / "fixtures/runtime-demo.json").read_text(encoding="utf-8"))
                if footer is not None:
                    raw["site_footer"] = footer
                input_path = Path(directory) / "work.json"
                output = Path(directory) / "index.html"
                input_path.write_text(json.dumps(raw), encoding="utf-8")
                stdout, stderr = io.StringIO(), io.StringIO()
                with redirect_stdout(stdout), redirect_stderr(stderr):
                    code = main([str(input_path), str(output)])
                self.assertEqual(code, 0, stderr.getvalue())
                # A different working directory catches implicit workspace dependencies.
                result = subprocess.run(
                    [NODE, str(SCRIPTS / "test_reader_runtime.cjs"), str(output)],
                    cwd=directory, capture_output=True, text=True, timeout=30,
                )
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertIn("PASS:", result.stdout)


if __name__ == "__main__":
    unittest.main()
