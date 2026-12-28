import json
import unittest
import numpy as np
from train import ROOT, fit, features


class TestTraining(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.models, cls.metrics = fit(ROOT / "positions.jsonl.gz")

    def test_browser_coefficients(self):
        line = next(
            s
            for s in (ROOT / "app.js").read_text(encoding="utf8").splitlines()
            if s.startswith("const models=")
        )
        np.testing.assert_allclose(
            self.models, json.loads(line.split("=", 1)[1]), atol=1e-5
        )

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
