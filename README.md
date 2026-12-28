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

The fitted coefficients are in app.js. Raw games and training scripts are not bundled. See credits.txt, Copying.txt and chess-license.txt for data sources and third-party notices.

Use for post-game study.
