# HumanChess

A chess analysis board that puts two questions side by side: how good is the position, and how likely is a player at a given rating to find the engine’s first choice?

## Run locally

Download the repository, unzip it, and run this command from the directory containing index.html:

    python3 -m http.server 8000 --bind 127.0.0.1

Open http://127.0.0.1:8000. No build step or API key is required. The interface is in Turkish.

## Try it

- Start with the Opera Game or import a PGN or FEN under **Oyun ekle**.
- Select Lichess or Chess.com and choose Rapid, Blitz or Bullet. Public account and game lookups require internet access. Chess.com imports search the last three active months.
- Adjust the rating or look up an account. Click an engine line or move a piece to explore alternatives. Use **Ana oyuna dön** to return.
- Select **Oyuncu** to scan the loaded games for moves losing at least one pawn at depth 10.

## What the percentage means

Separate logistic regressions for Lichess and Chess.com estimate how often a move matches Stockfish's top choice. Inputs include rating, legal move count, game phase, check, capture and piece type. A username supplies a rating, not a personal playing-style model.

The training labels use Stockfish depth 8. The board uses depth 12 with five principal variations, so the chosen move can differ. Lichess training data covers slower games and has no independent speed adjustment. Extreme ratings are underrepresented. A different move may be equally strong.

The fitted coefficients are in app.js. The training features, labels and scripts are included. Raw game archives are downloaded separately. See credits.txt, Copying.txt and chess-license.txt for data sources and third-party notices.

Use for post-game study.

## Reproduce the models

For the browser app alone, skip this section. For training, use Python 3.12 and run the following in the repository root:

    python3 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt
    python train.py
    python -m unittest -v

On Windows activate the environment with `.venv\Scripts\activate`. In Spyder, select this environment and run train.py. The default run only prints scores. Use `python train.py --update-app` to replace the coefficients in app.js.

### Training data

The included **positions.jsonl.gz** stores 15,828 feature rows with no player names or game IDs. Each line is a JSON array:

    [platform, speed, rating, legal_moves, ply, in_check, capture, gives_check, piece, matched]

Platform 0 is Lichess and 1 is Chess.com. Rating belongs to the side to move. Capture, check given and piece refer to the engine move. The label is true when it matches the played move. Rows are features, not reconstructable boards.

One random decision is sampled per selected move sequence. Forced moves are excluded. A seeded shuffle holds out one fifth of each platform's rows. Players and opening positions may recur across splits. These scores measure depth-8 agreement, not performance against the live depth-12 engine. Lower Brier scores are better. The baseline always predicts the training set's match rate.

| Platform | Train | Test | ROC AUC | Brier | Baseline Brier |
|---|---:|---:|---:|---:|---:|
| Lichess | 6329 | 1582 | 0.687 | 0.207 | 0.232 |
| Chess.com | 6334 | 1583 | 0.686 | 0.197 | 0.221 |

### Optional rebuild from original games

Requires Node.js (tested with 24) and the Python environment above. Keep raw player records outside commits. Run these steps before starting a local server or put the CSVs in a separate directory outside the served folder.

    python fetch_data.py
    python prepare.py raw --workers 2
    python train.py --data rebuilt.jsonl.gz

If Kaggle requires a browser, download and extract [games.csv](https://www.kaggle.com/datasets/datasnaek/chess) and [club_games_data.csv](https://www.kaggle.com/datasets/adityajha1504/chesscom-user-games-60000-games) into raw/. SHA-256 hashes for the snapshots are in fetch_data.py. The preparation step uses the bundled Stockfish worker and may take several minutes. It never replaces the original training set.
