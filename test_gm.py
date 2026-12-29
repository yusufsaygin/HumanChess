import json,unittest
from pathlib import Path
from gm_rates import aggregate

class GMTests(unittest.TestCase):
    def test_grouping(self):
        rows=['1|2600|bullet|a|1|3|2|fen|a2a3|a2a3,',
              '1|2600|bullet|a|0|3|2|fen|a2a4|a2a3,',
              '2|2400|blitz|b|1|3|2|fen|1|a2a3']
        groups=aggregate(rows)
        self.assertEqual(groups['bullet:1'],[1,2,1])
        self.assertEqual(groups['bullet:1:low'],[1,1,1])
        self.assertEqual(groups['blitz:2'],[1,1,1])

    def test_clocks(self):
        db=json.loads(Path('gm_rates.json').read_text())
        for k,(hits,n,players) in db.items():
            self.assertTrue(0<=hits<=n and 0<players<=n)
            if k.count(':')==1:
                for i in (0,1):
                    self.assertEqual(db[k][i],sum(db.get(k+s,[0,0])[i] for s in (':low',':high')))
