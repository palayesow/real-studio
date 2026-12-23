import unittest
from studio.hook_gate import template
from studio.short_review import audit


class ShortReview(unittest.TestCase):
    def setUp(self):
        self.row = template("short")["short_review"]
        self.row.update(cuts=[0], sha256="fixture")
        for i, stage in enumerate(self.row["stages"].values()):
            stage.update(frame=i, observation="synthetic observation")

    def check(self, frames=72, fps=24):
        return audit(self.row, frames, fps, "fixture")

    def test_boundary(self):
        self.assertTrue(self.check()["review_pass"])
        self.assertFalse(self.check(73)["review_pass"])
        self.assertFalse(self.check(90, 29.97)["review_pass"])
        self.assertTrue(self.check(90, 30)["review_pass"])

    def test_all_long_shots_including_last(self):
        self.row["cuts"] = [0, 73, 90]
        self.row["long_shots"]["0"] = dict(decision="conserver", reason="test", effect="test")
        report = self.check(164)
        self.assertEqual([s["reviewed"] for s in report["long_shots"]], [True, False])
        self.row["long_shots"]["90"] = dict(decision="recadrer", effect="test", reason="   ")
        self.assertFalse(self.check(164)["review_pass"])
        self.row["long_shots"]["90"]["reason"] = "fixture"
        self.assertTrue(self.check(164)["review_pass"])

    def test_bad_cuts(self):
        for cuts in ([], [1], [0, 0], [0, 55, 45], [0, 72], [False], [0, 1.5]):
            self.row["cuts"] = cuts
            self.assertFalse(self.check()["review_pass"])

    def test_stage_order_and_evidence(self):
        reaction = self.row["stages"]["reaction"]
        for frame in (-1, 0, 6, 72, True, None):
            reaction["frame"] = frame
            self.assertFalse(self.check()["review_pass"])
        reaction.update(frame=3, observation=" ")
        self.assertFalse(self.check()["review_pass"])
        del self.row["stages"]["reaction"]
        self.assertFalse(self.check()["review_pass"])

    def test_stale_or_missing(self):
        self.row["sha256"] = "previous"
        self.assertFalse(self.check()["review_pass"])
        self.assertFalse(audit(None, 72, 24, "fixture")["review_pass"])
        self.assertNotIn("short_review", template("long"))
