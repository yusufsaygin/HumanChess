"""Collect rated standard Chess.com games through the public API into a local PGN.

Starts from the given players and continues with their opponents. Requests are
serial. The output contains usernames: keep it in raw/ and do not commit it.
Chess.com data is not openly licensed; publish aggregates only.
"""

import argparse
import json
import random
import time
import urllib.error
import urllib.request
from pathlib import Path

API = "https://api.chess.com/pub/player/"


def get_json(url, agent, tries=4):
    request = urllib.request.Request(url, headers={"User-Agent": agent})
    for attempt in range(tries):
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                return json.load(response)
        except urllib.error.HTTPError as error:
            if error.code in (404, 410):
                return None
            if error.code != 429 or attempt == tries - 1:
                raise
            time.sleep(30 * (attempt + 1))


def tagged(game):
    """PGN with the API facts build_stats needs, or None if the game is unusable."""
    if not (
        game.get("rated") is True
        and game.get("rules") == "chess"
        and game.get("time_class") in ("bullet", "blitz", "rapid")
        and game.get("pgn")
    ):
        return None
    tags = f'[Rated "true"]\n[TimeClass "{game["time_class"]}"]\n'
    return tags + game["pgn"].strip() + "\n\n"


def collect(seeds, output, get, max_players, per_player, months, seed=754):
    rng = random.Random(seed)
    queue = [name.lower() for name in seeds]
    queued, seen, players, games = set(queue), set(), 0, 0
    with output.open("w", encoding="utf8") as out:
        while queue and players < max_players:
            name = queue.pop(0 if players < len(seeds) else rng.randrange(len(queue)))
            archives = get(API + name + "/games/archives")
            if not archives:
                continue
            players += 1
            pool = []
            for url in archives.get("archives", [])[-months:]:
                if url.startswith(API):
                    pool += (get(url) or {}).get("games", [])
            rng.shuffle(pool)
            kept = 0
            for game in pool:
                pgn = tagged(game)
                if kept >= per_player or not pgn or game.get("url") in seen:
                    continue
                seen.add(game.get("url"))
                out.write(pgn)
                kept += 1
                games += 1
                for side in ("white", "black"):
                    other = game.get(side, {}).get("username", "").lower()
                    if other and other not in queued:
                        queued.add(other)
                        queue.append(other)
            out.flush()
            print(f"{players} players, {games} games", flush=True)
    return games


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("players", nargs="+", help="starting usernames")
    parser.add_argument("--contact", required=True, help="e-mail for the User-Agent")
    parser.add_argument("--max-players", type=int, default=5000)
    parser.add_argument("--per-player", type=int, default=20)
    parser.add_argument("--months", type=int, default=3)
    parser.add_argument("--output", type=Path, default=Path("raw/chesscom.pgn"))
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    agent = f"HumanChess-research ({args.contact})"
    collect(args.players, args.output, lambda url: get_json(url, agent),
            args.max_players, args.per_player, args.months)


if __name__ == "__main__":
    main()
