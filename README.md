# HumanChess

Turkish post-game analysis board with Stockfish 17.1 Lite. Serve the repository with
`python -m http.server 8766 --bind 127.0.0.1` and open http://127.0.0.1:8766/.
Select Lichess, a speed and a rating. Use **Oyun ekle** for PGN, FEN, profiles or the Opera Game.

## Published sample

[January 2024 Lichess rated standard games](https://database.lichess.org/) (CC0).
First 500,000 eligible distinct games in the archive prefix, with clock tags and no marked bots.
This contiguous window can overrepresent particular hours and repeat players. Ratings are Lichess
Glicko-2, grouped in 200-point intervals. No transfer to FIDE or Chess.com.
The board supports Chess.com imports but has no published Chess.com rates.
Counts refer to decisions, not unique people. Wilson 95% intervals are approximate because observations
can be correlated. Groups below 30 are hidden. Missing values never mean zero.

- Opening book: 11,888 move prefixes by band and tempo with at least 30 observations, up to ten plies. Four leading choices use the full denominator.
- M1: 193,597 opportunities including misses. Enumerate all legal mates before each played decision with at least two legal moves. No observation for resignation or flagging before a move.
- M2, M3, M4: 13,287, 11,104 and 9,548 opportunities in the subset with Lichess engine annotations. Count a first move that retains a winning mate at the same or shorter reported distance, or immediately mates. This is a selected sample, not proof of optimal play or completion. Clock splits use the mover's previous post-move clock at a 10-second threshold.
- First choice and equivalent: sample one ply by game URL digest from each of the first 30,000 eligible games, skip forced moves and M1, take the first 12,000 surviving positions. Stockfish 17.1 Lite depth 8, MultiPV 5. Allow 20 centipawns or identical mate distance. When all five qualify, separately search an unlisted played move. This is approximate. Live depth 14 may rank moves differently.
- Large percentages are observed group rates across positions. Separate logistic estimates use depth 8 line counts, legal move count, ply, check, speed and rating. No individual prediction outside the central 95% of training ratings per supported speed. Classical has limited coverage.

## Validation

One held-out fold by mover identity (9,528 train and 2,472 test). Opponents and positions may recur. Acceptance requires at least 1,000 test rows, better Brier than the training mean and ten-bin calibration error at most 0.03. The holdout also serves for acceptance, with no external validation.

| Target | AUC | Brier | Constant Brier | Calibration error |
|---|---:|---:|---:|---:|
| First | .6462 | .2127 | .2262 | .0176 |
| Equivalent incl. first | .6512 | .2301 | .2489 | .0214 |

decisions.jsonl contains [legal, qualifying lines, ply, check, rating, speed, mover fold, first, equivalent].
human_stats.json contains counts, model weights, metrics and source fingerprint. No raw player identifiers are included.

## Rebuild

Use Python 3.12, Node.js and a C++17 compiler. Put [chess.hpp](https://github.com/Disservin/chess-library/blob/master/include/chess.hpp) in the parent directory (SHA256 8fe32a50b9a4ceab155ed357230679067d9331867dc433b126631f3360b20a26).
Run offline builds before starting the local server. Keep temporary inputs private.

```sh
python -m pip install -r requirements.txt
curl -fL -r 0-209715199 https://database.lichess.org/standard/lichess_db_standard_rated_2024-01.pgn.zst -o ../jan.zst
g++ -std=c++17 -O3 -I.. scan.cpp -o ../scan
python check_scan.py ../jan.zst ../scan
python sample.py ../jan.zst ../scan
python measure.py measure 12000
python measure.py publish 12000
python -m unittest
```

The tests retrain from the shipped rows. For the mobile UI test install Playwright and Chromium, start the server and run python smoke.py (optional CHROME executable path). The older train.py and positions.jsonl.gz are retained for regression tests only. build_stats.py also supports experimental PGNs separately. Do not mix experimental aggregates with the release. See credits.txt, Copying.txt and chess-license.txt for third-party notices.
