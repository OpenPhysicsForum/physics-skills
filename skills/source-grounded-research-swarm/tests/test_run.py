import unittest
from scripts.check_run import gaps

class RunTest(unittest.TestCase):
    def setUp(self):
        self.task = dict(id="T",state="accepted",author="A",reviewer="B",revision="v2",open_objections=[],evidence="review.txt")
        self.worker = dict(id="A",state="finished",evidence="exit 0")
        self.board = dict(tasks=[self.task],workers=[self.worker,dict(id="B",state="finished",evidence="exit 0")],integration="v2 applied",verification="suite passed")
    def test_complete(self):
        self.assertEqual(gaps(self.board),[])
    def test_unknown_stop(self):
        self.worker.update(state="stop_requested")
        self.assertTrue(gaps(self.board))
    def test_self_review(self):
        self.task.update(reviewer="A")
        self.assertTrue(gaps(self.board))
    def test_pending(self):
        self.task.update(state="queued")
        self.assertTrue(gaps(self.board))
    def test_objection(self):
        self.task.update(open_objections=["Q1"])
        self.assertTrue(gaps(self.board))
    def test_missing_verification(self):
        del self.board["verification"]
        self.assertTrue(gaps(self.board))
    def test_retired_optional_only(self):
        self.task.update(state="superseded", reason="outside objective")
        self.assertTrue(gaps(self.board))
        self.task.update(required=False)
        self.assertTrue(gaps(self.board))
        self.board["tasks"].append(dict(self.task,id="main",state="accepted",required=True))
        self.assertFalse(gaps(self.board))
        self.task.update(required=True)
        self.assertTrue(gaps(self.board))

    def test_review_identity(self):
        self.board["coordinator"] = "lead"
        self.task.update(author="lead",reviewer="missing")
        self.assertTrue(gaps(self.board))
        self.task.update(reviewer="B")
        self.assertFalse(gaps(self.board))
