import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

scripts = Path(__file__).resolve().parents[1] / "scripts"


class CommitTest(unittest.TestCase):
    def call(self, *cmd, ok=True):
        p = subprocess.run(cmd, cwd=self.root, text=True, capture_output=True)
        self.assertEqual(p.returncode == 0, ok, p.stderr + p.stdout)
        return p.stdout

    def check(self, *args, **kwargs):
        return self.call(sys.executable, scripts / "check.py", *args, **kwargs)

    def write(self, name, obj):
        (self.base / (name + ".json")).write_text(json.dumps(obj))
        self.call("git", "add", ".openphysics")

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.call("git", "init", "-q")
        for k, v in [("user.name","Test"), ("user.email","tester@example.org"),
                     ("core.hooksPath", "/dev/null"), ("commit.gpgSign", "false")]:
            self.call("git", "config", k, v)
        self.base = self.root / ".openphysics/research"
        self.base.mkdir(parents=True)
        self.write("authors", {"a":"Ada","b":"Ben"})
        self.write("claims", [dict(id="gap", title="Area bound", claim="Does focusing give the bound?",
                                   status="open", credit=["a"], inputs=[])])
        self.row = dict(id="one", authors=["a"], at="2026-12-15T10:00:00Z",
                        title="Area bound", summary="Identified a missing estimate.",
                        flags=["Notes"], claims=["gap"])
        self.write("contributions", [self.row])

    def test_window(self):
        for author, hour, expected in [("a",12,"update"),("a",13,"new"),("b",11,"new"),("a",9,"update")]:
            result = self.check("suggest",author,f"2026-12-15T{hour:02}:00:00Z")
            self.assertEqual(json.loads(result)["action"],expected)

    def test_link(self):
        self.check("check","one")
        self.call("git","commit","-m","Ask question","--trailer","Contribution-ID: one")
        self.check("verify","one")
        self.call("git","commit","--allow-empty","-m","Invalid","--trailer","Contribution-ID: one",
                  "--trailer","Contribution-ID: two")
        self.check("verify","one",ok=False)

    def test_invalid(self):
        for changes in [dict(flags=["Slack"]),dict(claims=["unknown"]),dict(at="2026-01-01"),
                        dict(flags=["Other"]),dict(claims=[])]:
            self.write("contributions", [dict(self.row, **changes)])
            self.check("check","one",ok=False)
        self.write("contributions", [self.row, dict(self.row,id="two")])
        self.check("check","one",ok=False)

    def test_editor(self):
        msg = self.root / "template"
        msg.write_text("Subject\n")
        self.call("sh", scripts/"prompt.sh", msg, "message")
        self.assertEqual(msg.read_text(), "Subject\n")
        self.call("sh", scripts/"prompt.sh", msg)
        self.assertIn("Contribution-ID:", msg.read_text())
