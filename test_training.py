import unittest
from train import ROOT, fit, features


class TestTraining(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _, cls.metrics = fit(ROOT / "positions.jsonl.gz")

    def test_holdout(self):
        for site, size in [("Lichess", 7911), ("Chess.com", 7917)]:
            scores = self.metrics[site]
            self.assertEqual(scores["train"] + scores["test"], size)
            self.assertLess(scores["brier"], scores["baseline_brier"])

    def test_encoding(self):
        row = [1, "rapid", 2000, 20, 0, False, False, False, "p", True]
        self.assertEqual(features(row)[-3:], [False, True, 1])
        row[0] = 0
        self.assertEqual(features(row)[-3:], [False, False, 1])
