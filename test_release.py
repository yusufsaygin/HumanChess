import json
import unittest
from pathlib import Path
import build_stats as bs

class Release(unittest.TestCase):
    data=json.loads(Path('human_stats.json').read_text())['platforms']['Lichess']

    def test_counts(self):
        for kind in ('mate1','mate2','mate3','mate4','first','equivalent'):
            for k,v in self.data[kind].items():
                self.assertTrue(0<=v['hits']<=v['n'])
                if k.count(':')==1 and kind.startswith('mate'):
                    for field in ('hits','n'):
                        self.assertEqual(sum(self.data[kind].get(k+s,{}).get(field,0) for s in (':low',':high')),v[field])
        for n,moves in self.data['book'].values():
            self.assertGreaterEqual(n,30)
            self.assertLessEqual(sum(h for _,h in moves),n)

    def test_retrain(self):
        keys='legal k ply check rating mode fold first hit'.split()
        rows=[dict(zip(keys,json.loads(line),strict=True)) for line in Path('decisions.jsonl').read_text().splitlines()]
        self.assertEqual(len(rows),self.data['meta']['positions'])
        for kind,label in [('first','first'),('equivalent','hit')]:
            groups={}
            for r in rows:
                self.assertFalse(r['first'] and not r['hit'])
                bs.add(groups,f"{r['mode']}:{r['rating']//200*200}",r[label])
            self.assertEqual(groups,self.data[kind])
            model,metrics=bs.train([dict(r,hit=r[label]) for r in rows])
            self.assertTrue(metrics['accepted'])
            self.assertAlmostEqual(metrics['brier'],self.data[kind+'Metrics']['brier'],places=6)
            bs.np.testing.assert_allclose(model['weights'],self.data[kind+'Model']['weights'],atol=1e-5)
