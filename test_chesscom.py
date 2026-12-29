import json,unittest
from pathlib import Path

class ChessComRelease(unittest.TestCase):
    data=json.loads(Path('chesscom.json').read_text())

    def test_sample(self):
        self.assertEqual(self.data['counts'],dict(rapid=587727,bullet=89990,blitz=289296))
        self.assertEqual(self.data['meta']['games'],sum(self.data['counts'].values()))
        for key,(n,moves) in self.data['book'].items():
            self.assertGreaterEqual(n,30)
            self.assertLessEqual(sum(h for san,h in moves),n)
        self.assertEqual(self.data['book']['blitz:1200|'][0],48734)

    def test_decisions(self):
        for kind in ('first','equivalent'):
            self.assertEqual(sum(r['n'] for r in self.data[kind].values()),62544)
            scores=self.data[kind+'Metrics']
            self.assertEqual(scores['train']+scores['test'],62544)
            self.assertEqual(bool(self.data[kind+'Model']),scores['accepted'])
        for key,row in self.data['first'].items():
            self.assertLessEqual(row['hits'],self.data['equivalent'][key]['hits'])

    def test_mates(self):
        models=self.data['mates']['models']
        self.assertEqual(models['1']['groups']['blitz:1200'],[14014,20196])
        self.assertEqual(models['1']['groups']['rapid:400'],[28978,71844])
        for d in '1234':
            model=models[d]
            scores=model['metrics']
            groups=model['groups']
            self.assertEqual(sum(n for k,(h,n) in groups.items() if k.count(':')==1),scores['train']+scores['test'])
            self.assertNotIn('pooled',model)
            if model['weights']:
                self.assertGreaterEqual(scores['test'],1000)
                self.assertLess(scores['brier'],scores['baseline'])
                self.assertLessEqual(scores['ece'],0.05)
            for k,(h,n) in groups.items():
                self.assertIn(k.split(':')[0],self.data['counts'])
                self.assertTrue(0<=h<=n)
                if k.count(':')==1:
                    self.assertEqual([h,n],[sum(groups.get(k+s,[0,0])[i] for s in (':low',':high')) for i in (0,1)])
