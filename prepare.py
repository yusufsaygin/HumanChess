import re, csv, random, json, gzip, chess, chess.engine, multiprocessing as mp
from pathlib import Path
import argparse

ROOT = Path(__file__).resolve().parent


def sample(folder):
    rows = []
    for site, path in enumerate([folder / "games.csv", folder / "club_games_data.csv"]):
        pool = {}
        for r in csv.DictReader(open(path, encoding="utf8")):
            if r["rated"].lower() != "true":
                continue
            if site:
                mode = r["time_class"]
                if r["rules"] != "chess" or mode == "daily":
                    continue
                pgn = r["pgn"].split("\n\n")[-1]
                moves = re.sub(r"\{[^}]*\}|\d+\.+|1-0|0-1|1/2-1/2|\*", " ", pgn).split()
            else:
                m, s = map(int, r["increment_code"].split("+"))
                t = 60 * m + 40 * s
                mode = "bullet" if t < 180 else "blitz" if t < 480 else "rapid"
                moves = r["moves"].split()
            if len(moves) > 2:
                pool[" ".join(moves)] = (
                    site,
                    mode,
                    int(r["white_rating"]),
                    int(r["black_rating"]),
                    moves,
                )
        data = list(pool.values())
        random.Random(754).shuffle(data)
        rows += data[:8000]
    random.Random(124).shuffle(rows)
    return rows


def run(args):
    k, rows = args
    rng = random.Random(k)
    e = chess.engine.SimpleEngine.popen_uci(
        ["node", str(next(ROOT.glob("stockfish*single*.js")))]
    )
    output = []
    mate_rows = []
    try:
        for site, mode, w, b, moves in rows:
            board = chess.Board()
            i = rng.randrange(len(moves))
            try:
                for m in moves[:i]:
                    board.push_san(m)
                played = board.parse_san(moves[i])
            except ValueError:
                continue
            n = board.legal_moves.count()
            if n <= 1:
                continue
            analysis = e.analyse(board, chess.engine.Limit(depth=8))
            best = analysis["pv"][0]
            mates = []
            for candidate in list(board.legal_moves):
                board.push(candidate)
                if board.is_checkmate():
                    mates.append(candidate)
                board.pop()
            if mates:
                mate_rows.append([site, mode, w if i % 2 == 0 else b, played in mates])
            output.append(
                [
                    site,
                    mode,
                    w if i % 2 == 0 else b,
                    n,
                    i,
                    board.is_check(),
                    board.is_capture(best),
                    board.gives_check(best),
                    board.piece_at(best.from_square).symbol().lower(),
                    played == best,
                ]
            )
    finally:
        e.quit()
    return output, mate_rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    parser.add_argument("--workers", type=int, default=2)
    args = parser.parse_args()
    rows = sample(args.folder)
    with mp.Pool(args.workers) as pool:
        chunks = pool.map(run, [(k, rows[k::7]) for k in range(7)])
    with gzip.open("rebuilt.jsonl.gz", "wt") as f:
        for chunk, _ in chunks:
            for row in chunk:
                print(json.dumps(row), file=f)

    with gzip.open("mate1.jsonl.gz", "wt") as f:
        for _, chunk in chunks:
            for row in chunk:
                print(json.dumps(row), file=f)
    groups = {}
    for _, chunk in chunks:
        for site, mode, rating, success in chunk:
            key = f"{site}:{mode}:{rating // 200 * 200}"
            entry = groups.setdefault(key, {"n": 0, "hits": 0})
            entry["n"] += 1
            entry["hits"] += int(success)
    (ROOT / "mate1_stats.json").write_text(json.dumps(groups, indent=2))
