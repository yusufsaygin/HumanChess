"""Tests for build_stats. All games and rows here are test fixtures, not statistics."""

import json
import random
import shutil
import tempfile
import unittest
from pathlib import Path

import chess
import chess.engine

import build_stats as bs
import fetch_chesscom as fc

PGN = """[Event "Rated Blitz game"]
[Site "fixture-1"]
[White "a"]
[Black "b"]
[WhiteElo "1450"]
[BlackElo "1390"]
[TimeControl "180+2"]
[Termination "Normal"]

1. e4 e5 2. Bc4 Nc6 3. Qh5 Nf6 4. Qxf7# 1-0

[Event "Rated Rapid game"]
[Site "fixture-2"]
[White "c"]
[Black "d"]
[WhiteElo "820"]
[BlackElo "810"]
[TimeControl "600+0"]
[Termination "Normal"]

1. f3 e5 2. g4 d6 3. a3 Qh4# 0-1

[Event "Casual Blitz game"]
[Site "fixture-3"]
[WhiteElo "1500"]
[BlackElo "1500"]
[TimeControl "180+0"]
[Termination "Normal"]

1. e4 e5 *
"""


def score(value=None, mate=None):
    return chess.engine.Mate(mate) if mate is not None else chess.engine.Cp(value)


class TestStats(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "fixture.pgn"
        self.path.write_text(PGN, encoding="utf8")

    def test_modes(self):
        cases = {"15+0": None, "60+0": "bullet", "180+0": "blitz", "180+2": "blitz",
                 "600+0": "rapid", "1800+0": "classical", "-": None}
        self.assertEqual({k: bs.mode_of(k) for k in cases}, cases)

    def test_mate_counts(self):
        mate = {}
        for headers, moves, digest in bs.read_games([str(self.path)]):
            bs.scan_game(headers, moves, digest, mate)
        self.assertEqual(mate["blitz:1400"], {"n": 1, "hits": 1})
        # Black could mate after 2.g4 but played d6, then mated a move later.
        self.assertEqual(mate["rapid:800"], {"n": 2, "hits": 1})

    def test_casual_and_duplicates_excluded(self):
        games = list(bs.read_games([str(self.path), str(self.path)]))
        self.assertEqual(len(games), 2)

    def test_chesscom(self):
        def game(n, **extra):
            pgn = ('[Event "Live Chess"]\n[Site "Chess.com"]\n[White "a"]\n[Black "b"]\n'
                   '[WhiteElo "900"]\n[BlackElo "910"]\n[TimeControl "180"]\n'
                   f'[Termination "a won by checkmate"]\n[Link "fixture/{n}"]\n\n'
                   "1. e4 e5 2. Bc4 Nc6 3. Qh5 Nf6 4. Qxf7# 1-0")
            return dict(url=f"fixture/{n}", pgn=pgn, rated=True, rules="chess",
                        time_class="blitz", white={"username": "a"},
                        black={"username": "b"}) | extra

        games = [game(1), game(2), game(3, rated=False), game(4, rules="chess960")]

        def get(url):
            if url.endswith("/archives"):
                return {"archives": [fc.API + "a/games/2000/01"]}
            return {"games": games}

        output = self.path.with_name("chesscom.pgn")
        self.assertEqual(fc.collect(["a"], output, get, 2, 20, 1), 2)
        read = list(bs.read_games([str(output)]))
        self.assertEqual(len(read), 2)  # same Site tag, distinct links
        mate = {}
        for headers, moves, digest in read:
            self.assertEqual(bs.platform_of(headers), "Chess.com")
            bs.scan_game(headers, moves, digest, mate)
        self.assertEqual(mate, {"blitz:800": {"n": 2, "hits": 2}})

    def test_save_keeps_other_platform(self):
        path = self.path.with_name("stats.json")
        for name in ("Lichess", "Chess.com"):
            bs.save(path, {"platform": name, "mate1": {}})
        self.assertEqual(set(json.loads(path.read_text())["platforms"]),
                         {"Lichess", "Chess.com"})

    def test_near(self):
        self.assertTrue(bs.near(score(10), score(30)))
        self.assertFalse(bs.near(score(9), score(30)))
        self.assertTrue(bs.near(score(mate=2), score(mate=2)))
        self.assertFalse(bs.near(score(mate=3), score(mate=2)))
        self.assertFalse(bs.near(score(900), score(mate=2)))

    def test_training_gate(self):
        rng = random.Random(1)

        def row():
            k = rng.randint(1, 5)
            return dict(legal=30, k=k, ply=20, check=False, mode="blitz",
                        rating=rng.randint(800, 2200), fold=rng.randrange(5),
                        hit=rng.random() < k / 7)

        rows = [row() for _ in range(20000)]
        model, metrics = bs.train(rows)
        self.assertTrue(metrics["accepted"])
        self.assertEqual(len(model["weights"]), 1 + len(bs.features(rows[0])))
        self.assertIsNone(bs.train(rows[:200])[0])

    @unittest.skipUnless(shutil.which("node"), "Node.js required")
    def test_engine_end_to_end(self):
        engine = ["node", str(next(bs.ROOT.glob("stockfish*single*.js")))]
        result = bs.build([str(self.path)], engine)
        self.assertEqual(result["meta"]["games"], 2)
        self.assertEqual(result["meta"]["positions"], 2)
        self.assertIsNone(result["model"])


if __name__ == "__main__":
    unittest.main()
