"""Measure mate-in-one and near-equivalent move rates from real games.

Input: Lichess exports (https://database.lichess.org/, CC0) or the PGN written by
fetch_chesscom.py, one platform per run. Accepts .pgn, .pgn.zst or - (stdin).
Writes aggregate counts and model weights only: no names or game IDs.
"""

import argparse
import hashlib
import io
import itertools
import json
import os
import queue
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import chess
import chess.engine
import chess.pgn
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, roc_auc_score

ROOT = Path(__file__).resolve().parent
MODES = ("bullet", "blitz", "rapid", "classical")
DEPTH, LINES, MARGIN = 12, 5, 20  # must match app.js
MIN_BUCKET = 30


def mode_of(time_control):
    """Lichess speed categories; None for speeds the app does not offer."""
    try:
        base, inc = map(int, time_control.split("+"))
    except ValueError:
        return None
    seconds = base + 40 * inc
    if seconds >= 1500:
        return "classical"
    if seconds < 30:
        return None
    return "bullet" if seconds < 180 else "blitz" if seconds < 480 else "rapid"


def platform_of(headers):
    return "Chess.com" if headers.get("Site") == "Chess.com" else "Lichess"


def game_mode(headers):
    """Each platform's own speed category."""
    if platform_of(headers) == "Lichess":
        return mode_of(headers.get("TimeControl", ""))
    speed = headers.get("TimeClass")
    return speed if speed in MODES else None


def eligible(headers):
    if not (
        headers.get("Variant", "Standard") == "Standard"
        and "FEN" not in headers
        and headers.get("WhiteElo", "").isdigit()
        and headers.get("BlackElo", "").isdigit()
        and game_mode(headers) is not None
    ):
        return False
    if platform_of(headers) == "Chess.com":
        return (
            headers.get("Rated") == "true"
            and "abandoned" not in headers.get("Termination", "")
        )
    return (
        "Rated" in headers.get("Event", "")
        and "BOT" not in (headers.get("WhiteTitle"), headers.get("BlackTitle"))
        and headers.get("Termination") in ("Normal", "Time forfeit")
    )


def open_pgn(path):
    if path == "-":
        return io.TextIOWrapper(sys.stdin.buffer, encoding="utf-8", errors="replace")
    if path.endswith(".zst"):
        import zstandard

        raw = zstandard.ZstdDecompressor(max_window_size=2**31).stream_reader(
            open(path, "rb")
        )
        return io.TextIOWrapper(raw, encoding="utf-8", errors="replace")
    return open(path, encoding="utf-8", errors="replace")


def read_games(paths, limit=None):
    seen, count = set(), 0
    for path in paths:
        with open_pgn(path) as stream:
            while (game := chess.pgn.read_game(stream)) is not None:
                headers = game.headers
                if game.errors or not eligible(headers):
                    continue
                moves = list(game.mainline_moves())
                if not moves:
                    continue
                key = headers.get("Link") or headers.get("Site", "?")
                if key == "?":
                    key = " ".join([headers.get("White", ""), *map(str, moves)])
                digest = hashlib.sha256(key.encode()).digest()
                if digest in seen:
                    continue
                seen.add(digest)
                yield headers, moves, digest
                count += 1
                if limit and count >= limit:
                    return


def mating_moves(board):
    found = []
    for move in list(board.legal_moves):
        if board.gives_check(move):
            board.push(move)
            if board.is_checkmate():
                found.append(move)
            board.pop()
    return found


def add(groups, key, hit):
    row = groups.setdefault(key, {"n": 0, "hits": 0})
    row["n"] += 1
    row["hits"] += int(hit)


def scan_game(headers, moves, digest, mate_groups):
    """Count every mate-in-one chance and pick one decision for the engine."""
    mode = game_mode(headers)
    ratings = {True: int(headers["WhiteElo"]), False: int(headers["BlackElo"])}
    board, decisions = chess.Board(), []
    for ply, played in enumerate(moves):
        if board.legal_moves.count() > 1:
            mates = mating_moves(board)
            rating = ratings[board.turn]
            if mates:
                add(mate_groups, f"{mode}:{rating // 200 * 200}", played in mates)
            else:
                decisions.append((board.fen(), played.uci(), ply, rating, board.turn))
        board.push(played)
    if not decisions:
        return None
    fen, played, ply, rating, turn = decisions[
        int.from_bytes(digest[:8], "big") % len(decisions)
    ]
    mover = headers.get("White" if turn else "Black", "?").lower()
    fold = hashlib.sha256(mover.encode()).digest()[0] % 5  # split by player
    return fen, played, ply, rating, mode, fold


def near(score, best):
    if best.is_mate():
        return score.mate() == best.mate()
    return not score.is_mate() and best.score() - score.score() <= MARGIN


def label(task, engine):
    """Return a model row. hit: the played move is within MARGIN of the best."""
    fen, played, ply, rating, mode, fold = task
    board, played = chess.Board(fen), chess.Move.from_uci(played)
    limit = chess.engine.Limit(depth=DEPTH)
    infos = engine.analyse(board, limit, multipv=LINES, game=object())
    best = infos[0]["score"].relative
    good = [i["pv"][0] for i in infos if near(i["score"].relative, best)]
    hit = played in good
    if not hit and len(good) == LINES:  # more equivalents may exist
        info = engine.analyse(board, limit, root_moves=[played], game=object())
        hit = near(info["score"].relative, best)
    return dict(
        legal=board.legal_moves.count(),
        first=played == infos[0]["pv"][0],
        k=len(good),
        ply=ply,
        check=board.is_check(),
        rating=rating,
        mode=mode,
        fold=fold,
        hit=hit,
    )


def analyse_all(tasks, command, workers):
    """Run one engine per worker; keep only a small batch of tasks in memory."""
    engines, idle = [], queue.Queue()

    def work(task):
        engine = idle.get()
        try:
            return label(task, engine)
        finally:
            idle.put(engine)

    try:
        for _ in range(workers):
            engines.append(chess.engine.SimpleEngine.popen_uci(command))
            idle.put(engines[-1])
        with ThreadPoolExecutor(workers) as pool:
            while batch := list(itertools.islice(tasks, workers * 16)):
                yield from pool.map(work, batch)
    finally:
        for engine in engines:
            engine.close()


def features(row):
    """Same order as equivalentFeatures() in app.js."""
    return [
        float(np.log(row["legal"])),
        row["k"] / LINES,
        float(row["k"] == 1),
        min(row["ply"], 80) / 40,
        float(row["check"]),
        (row["rating"] - 1500) / 500,
        float(row["mode"] == "bullet"),
        float(row["mode"] == "rapid"),
        float(row["mode"] == "classical"),
    ]


def calibration_error(y, p):
    bins = np.minimum((p * 10).astype(int), 9)
    return float(
        sum(abs(y[bins == b].mean() - p[bins == b].mean()) * (bins == b).mean()
            for b in np.unique(bins))
    )


def train(rows, min_test=1000, max_ece=0.03):
    """Fit on four player folds, judge on the fifth. Returns (model, metrics)."""
    train_rows = [r for r in rows if r["fold"]]
    test_rows = [r for r in rows if not r["fold"]]
    y = np.array([r["hit"] for r in train_rows])
    truth = np.array([r["hit"] for r in test_rows], dtype=float)
    if len(set(y.tolist())) < 2 or len(set(truth.tolist())) < 2:
        return None, {"reason": "not enough data"}
    fitted = LogisticRegression(max_iter=1000).fit(
        [features(r) for r in train_rows], y
    )
    p = fitted.predict_proba([features(r) for r in test_rows])[:, 1]
    metrics = dict(
        train=len(train_rows),
        test=len(test_rows),
        auc=float(roc_auc_score(truth, p)),
        brier=float(brier_score_loss(truth, p)),
        baseline_brier=float(brier_score_loss(truth, np.full(len(p), y.mean()))),
        calibration_error=calibration_error(truth, p),
    )
    metrics["accepted"] = bool(
        metrics["test"] >= min_test
        and metrics["brier"] < metrics["baseline_brier"]
        and metrics["calibration_error"] <= max_ece
    )
    if not metrics["accepted"]:
        return None, metrics
    ranges = {}
    for mode in MODES:
        values = [r["rating"] for r in train_rows if r["mode"] == mode]
        if len(values) >= 200:
            low, high = np.percentile(values, [2.5, 97.5])
            ranges[mode] = [int(low), int(high)]
    weights = [float(fitted.intercept_[0]), *map(float, fitted.coef_[0])]
    return {"weights": weights, "ranges": ranges}, metrics


def build(paths, engine, workers=1, max_games=None, max_positions=200_000):
    mate, equivalent, rows, games = {}, {}, [], 0
    platforms = set()

    def tasks():
        nonlocal games
        sent = 0
        for headers, moves, digest in read_games(paths, max_games):
            games += 1
            platforms.add(platform_of(headers))
            if len(platforms) > 1:
                raise SystemExit("Use one platform per run.")
            task = scan_game(headers, moves, digest, mate)
            if task and sent < max_positions:
                sent += 1
                yield task

    for row in analyse_all(tasks(), engine, workers):
        rows.append(row)
        add(equivalent, f"{row['mode']}:{row['rating'] // 200 * 200}", row["hit"])
        if len(rows) % 1000 == 0:
            print(f"{len(rows)} positions analysed", file=sys.stderr)
    if not games:
        raise SystemExit("No eligible rated standard games found.")
    model, metrics = train(rows)
    return {
        "platform": (platform := platforms.pop()),
        "meta": {
            "source": "Lichess open database (CC0)"
            if platform == "Lichess"
            else "Chess.com public API (aggregates only)",
            "files": [Path(p).name for p in paths],
            "games": games,
            "positions": len(rows),
            "depth": DEPTH,
            "lines": LINES,
            "margin_cp": MARGIN,
            "min_bucket": MIN_BUCKET,
        },
        "mate1": mate,
        "equivalent": equivalent,
        "model": model,
        "metrics": metrics,
    }


def save(path, result):
    """Replace this platform's section and keep the other one."""
    data = {"platforms": {}}
    if path.exists():
        data = json.loads(path.read_text(encoding="utf8"))
    section = dict(result)
    data["platforms"][section.pop("platform")] = section
    path.write_text(json.dumps(data, indent=1), encoding="utf8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pgn", nargs="+")
    parser.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    parser.add_argument("--max-games", type=int)
    parser.add_argument("--max-positions", type=int, default=200_000)
    parser.add_argument("--engine", help="native UCI Stockfish; default: bundled, needs Node.js")
    parser.add_argument("--output", type=Path, default=ROOT / "experimental_stats.json")
    args = parser.parse_args()
    engine = args.engine or ["node", str(next(ROOT.glob("stockfish*single*.js")))]
    result = build(args.pgn, engine, args.workers, args.max_games, args.max_positions)
    save(args.output, result)
    print(json.dumps({"meta": result["meta"], "metrics": result["metrics"]}, indent=2))


if __name__ == "__main__":
    main()
