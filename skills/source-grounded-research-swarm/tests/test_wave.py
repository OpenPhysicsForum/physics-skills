import unittest
from scripts.check_wave import assess, instant


class WaveTest(unittest.TestCase):
    def setUp(self):
        self.now = instant("2030-01-01T12:00:00Z")
        self.job = dict(handle="agent:7", state="running", decision="limit",
                        evidence="running on host")
        self.wave = dict(goal_id="abc", goal_state="active", objective="Main proof",
                         decision="limit", next_test="Probe endpoint",
                         observed_at="2030-01-01T11:59:00Z",
                         recheck_at="2030-01-01T12:02:00Z", jobs=[self.job])

    def state(self):
        return assess(self.wave, self.now)[0]

    def test_handoff(self):
        self.assertEqual(self.state(), "active")
        self.job["state"] = "finished"
        self.assertEqual(self.state(), "idle")
        self.job.update(state="running", decision="detour")
        self.assertEqual(self.state(), "refocus")

    def test_timeout(self):
        self.job["state"] = "timeout"
        self.assertEqual(self.state(), "reconcile")
        self.job.update(state="running", evidence="")
        self.assertEqual(self.state(), "reconcile")

    def test_deadline_precedes_stale(self):
        self.wave["recheck_at"] = "2030-01-01T12:00:00Z"
        self.assertEqual(self.state(), "refresh")
        self.wave["stop_at"] = "2030-01-01T07:00:00-05:00"
        self.assertEqual(self.state(), "stop")

    def test_pause(self):
        self.wave["goal_state"] = "paused"
        self.assertEqual(self.state(), "hold")

    def test_bad_snapshot(self):
        self.wave["jobs"].append(self.job)
        with self.assertRaises(ValueError):
            self.state()
        with self.assertRaises(ValueError):
            instant("2030-01-01T09:00:00")

    def test_paper(self):
        self.wave["mode"] = "paper"
        with self.assertRaises(ValueError):
            self.state()
        self.wave["paper"] = dict(question="Does the bound extend?",
                                  source="Note section 2", revision="v3",
                                  claim="Interior bound", gap="Endpoint",
                                  destination="Theorem 1")
        self.assertEqual(self.state(), "refocus")
        self.job.update(revision="v3", test="Probe endpoint",
                        if_pass="Include endpoint", if_fail="Include endpoint")
        self.assertEqual(self.state(), "refocus")
        self.job["if_fail"] = "Keep open interval"
        self.assertEqual(self.state(), "active")
        self.wave["jobs"].append(dict(self.job, handle="agent:8", test="Other"))
        self.job["revision"] = "v2"
        self.assertEqual(self.state(), "refocus")
        self.wave["paper"]["source"] = " "
        with self.assertRaises(ValueError):
            self.state()
