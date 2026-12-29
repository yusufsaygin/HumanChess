import json,unittest
from pathlib import Path
import chess
from fit_mates import parse,motif

class MateTests(unittest.TestCase):
    def test_shapes(self):
        for fen,expected in [
            ('6rk/5Npp/8/8/8/8/8/K7 b - - 0 1','smother'),
            ('R5k1/5ppp/8/8/8/8/8/1K6 b - - 0 1','back'),
            ('7k/6Q1/5K2/8/8/8/8/8 b - - 0 1','contact')]:
            b=chess.Board(fen)
            self.assertTrue(b.is_checkmate())
            self.assertEqual(motif(b),expected)

    def test_outcome_does_not_select_motif(self):
        prefix='1|1275|blitz|0|0|31|8|8/1p1k4/3p4/p2K4/n6q/8/8/8 b - - 3 49|'
        rows=[parse(prefix+move+'|a4c3,a4b6,') for move in ('a4b6','a4c3','h4e1')]
        self.assertEqual([r[-1] for r in rows],[1,1,0])
        self.assertEqual(len({tuple(r[:-1]) for r in rows}),1)

    def test_release(self):
        db=json.loads(Path('mate_models.json').read_text())
        for d in '1234':
            model=db['models'][d]
            pooled=model['pooled']
            self.assertTrue(pooled['weights'])
            self.assertLess(pooled['metrics']['brier'],pooled['metrics']['baseline'])
            self.assertEqual(pooled['metrics']['test'],model['metrics']['test'])
            metrics=model['metrics']
            if model['weights']:
                self.assertEqual(len(model['weights']),14+len(db['types']))
                self.assertLess(metrics['brier'],metrics['baseline'])
                self.assertLessEqual(metrics['ece'],.05)
                self.assertGreaterEqual(metrics['test'],1000)
            groups=model['groups']
            self.assertEqual(sum(n for k,(h,n) in groups.items() if k.count(':')==1),metrics['train']+metrics['test'])
            for key,row in groups.items():
                if key.count(':')==1:
                    self.assertEqual(row,[sum(groups.get(key+s,[0,0])[i] for s in (':low',':high')) for i in (0,1)])
