import json
import unittest
from unittest.mock import patch
from maia_sample import decisions

class Benchmark(unittest.TestCase):
    def test_reject_training_dates(self):
        with patch('maia_sample.games',return_value=[({'UTCDate':'2025.07.31'},'')]):
            with self.assertRaises(ValueError):
                next(decisions('unused'))

    def test_complete_bins(self):
        with open('maia_results.json') as f:
            bins=json.load(f)
        self.assertEqual(len(bins),5)
        self.assertEqual(sum(b["hits"] for b in bins),3923)
        for b in bins:
            self.assertGreaterEqual(b['n'],1000)
            for key in ['sum','hits','brier']:
                self.assertTrue(0<=b[key]<=b['n'])
