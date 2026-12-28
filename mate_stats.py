"""Count observed mate-in-one opportunities across complete games."""
import csv
import io
import json
from pathlib import Path
import chess
import chess.pgn

def games(folder):
    with (folder / "games.csv").open(encoding="utf8") as f:
        for r in csv.DictReader(f):
            if r["rated"].lower() != "true":
                continue
            m, s = map(int, r["increment_code"].split("+"))
            t = 60*m+40*s
            mode = "bullet" if t < 180 else "blitz" if t < 480 else "rapid"
            yield 0, mode, int(r["white_rating"]), int(r["black_rating"]), r["moves"]
    with (folder / "club_games_data.csv").open(encoding="utf8") as f:
        for r in csv.DictReader(f):
            if r["rated"].lower() != "true" or r["rules"] != "chess" or r["time_class"] not in ("bullet","blitz","rapid"):
                continue
            yield 1, r["time_class"], int(r["white_rating"]), int(r["black_rating"]), r["pgn"]

def main():
    groups = {}
    seen = set()
    for site, mode, w, b, pgn in games(Path("raw")):
        game = chess.pgn.read_game(io.StringIO(pgn))
        if game is None or game.errors or game.board().fen() != chess.Board().fen():
            continue
        moves = list(game.mainline_moves())
        key = (site, tuple(moves))
        if key in seen:
            continue
        seen.add(key)
        board = game.board()
        for played in moves:
            legal = list(board.legal_moves)
            mates = []
            if len(legal) > 1:
                for move in legal:
                    if not board.gives_check(move):
                        continue
                    board.push(move)
                    if board.is_checkmate():
                        mates.append(move)
                    board.pop()
            if mates:
                rating = w if board.turn else b
                key = f"{site}:{mode}:{rating//200*200}"
                row = groups.setdefault(key, {"n":0,"hits":0})
                row["n"] += 1
                row["hits"] += int(played in mates)
            board.push(played)
    Path("mate1_stats.json").write_text(json.dumps(groups, indent=2))
    print("Games:", len(seen), "Opportunities:", sum(x["n"] for x in groups.values()))

if __name__ == "__main__":
    main()
