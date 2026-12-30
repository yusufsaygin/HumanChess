# HumanChess

[**Live demo**](https://yusufsaygin.github.io/HumanChess/) · [Maia-3 methodology, validation and licenses](MAIA.md)

HumanChess is a browser-based chess game review tool. It combines Stockfish 17.1 Lite with the pretrained Maia-3 model to estimate how often players at a selected rating would find a strong move, rather than simply identifying the engine's best move.

- Import a PGN or FEN, or review games from Lichess and Chess.com profiles.
- Compare the best move and alternatives using rating-conditioned probabilities and move-difficulty labels.
- Explore move annotations, an evaluation graph, and historical game statistics by rating and time control.
- Run engine and model inference locally in the browser.

The primary estimate sums the Maia-3 probabilities of moves within five percentage points of the best engine-derived winning chance. Maia-3 does not receive time-control information; Chess.com ratings are approximate inputs to a model trained on Lichess games.

The August and October 2025 validation samples contain 5,000 real Lichess decisions each, with 1,000 per rating group in each sample. The October sample had an average predicted qualifying-move probability of 80.29%, compared with 78.06% observed. These are group averages, not an individual accuracy guarantee. See [MAIA.md](MAIA.md) for methods, limitations, results, and third-party credits.

## Run locally

Serve the repository with `python -m http.server 8766 --bind 127.0.0.1` and open http://127.0.0.1:8766/. Select Lichess or Chess.com, a speed and a rating. Use **Oyun ekle** for PGN, FEN, profiles or the Opera Game.

## January reference sample (human_stats.json)

The mate panel now reads mate_models.json instead. See the separate release below.

[January 2024 Lichess rated standard games](https://database.lichess.org/) (CC0).
First 500,000 eligible distinct games in the archive prefix, with clock tags and no marked bots.
This contiguous window can overrepresent particular hours and repeat players. Ratings are Lichess
Glicko-2, grouped in 200-point intervals. No transfer to FIDE or Chess.com.
Chess.com uses a separate snapshot documented below.
Counts refer to decisions, not unique people. Wilson 95% intervals are approximate because observations
can be correlated. Groups below 30 are hidden. Missing values never mean zero.

- Opening book: 11,888 move prefixes by band and tempo with at least 30 observations, up to ten plies. Four leading choices use the full denominator.
- M1: 193,597 opportunities including misses. Enumerate all legal mates before each played decision with at least two legal moves. No observation for resignation or flagging before a move.
- M2, M3, M4: 13,287, 11,104 and 9,548 opportunities in the subset with Lichess engine annotations. Count a first move that retains a winning mate at the same or shorter reported distance, or immediately mates. This is a selected sample, not proof of optimal play or completion. Clock splits use the mover's previous post-move clock at a 10-second threshold.
- First choice and equivalent: sample one ply by game URL digest from each of the first 30,000 eligible games, skip forced moves and M1, take the first 12,000 surviving positions. Add 1,943 decisions from the January 2025 prefix for ratings below 800 and Classical (up to 200 per band and speed). Stockfish 17.1 Lite depth 8, MultiPV 5. Allow 20 centipawns or identical mate distance. When all five qualify, separately search an unlisted played move. This is approximate. Live depth 14 may rank moves differently.
- The primary percentage uses Maia-3 and Win% loss (see MAIA.md). Historical percentages below it are observed group rates across positions. Separate logistic estimates use depth 8 line counts, legal move count, ply, check, speed and rating. No individual prediction outside the central 95% of training ratings per supported speed. Classical has limited coverage.

## Validation

One held-out fold by mover identity (11,042 train and 2,901 test). Opponents and positions may recur. Acceptance requires at least 1,000 test rows, better Brier than the training mean and ten-bin calibration error at most 0.03. The holdout also serves for acceptance, with no external validation.

| Target | AUC | Brier | Constant Brier | Calibration error |
|---|---:|---:|---:|---:|
| First | .6491 | .2094 | .2234 | .0106 |
| Equivalent incl. first | .6553 | .2300 | .2496 | .0236 |

decisions.jsonl contains [legal, qualifying lines, ply, check, rating, speed, mover fold, first, equivalent].
human_stats.json contains counts, model weights, metrics and source fingerprint. No raw player identifiers are included.

## Rebuild

Use Python 3.12, Node.js and a C++17 compiler. Put [chess.hpp](https://github.com/Disservin/chess-library/blob/master/include/chess.hpp) in the parent directory (SHA256 8fe32a50b9a4ceab155ed357230679067d9331867dc433b126631f3360b20a26).
Run offline builds before starting the local server. Keep temporary inputs private.

```sh
python -m pip install -r requirements.txt
curl -fL -r 0-209715199 https://database.lichess.org/standard/lichess_db_standard_rated_2024-01.pgn.zst -o ../jan.zst
curl -fL -r 0-104857599 https://database.lichess.org/standard/lichess_db_standard_rated_2025-01.pgn.zst -o ../2025-01.zst
g++ -std=c++17 -O3 -I.. scan.cpp -o ../scan
python check_scan.py ../jan.zst ../scan
python sample.py ../jan.zst ../scan
python measure.py measure 12000
python measure.py publish 12000
python low_lichess.py ../2025-01.zst ../scan > low.local
mkdir -p lichess
mv low.local lichess/tasks.local
(cd lichess && python ../measure.py measure 1943)
python publish_wide.py lichess .
python -m unittest
```

The tests retrain from the shipped rows. For the mobile UI test install Playwright and Chromium, start the server and run python smoke.py (optional CHROME executable path). The older train.py and positions.jsonl.gz are retained for regression tests only. build_stats.py also supports experimental PGNs separately. Do not mix experimental aggregates with the release. See credits.txt, Copying.txt and chess-license.txt for third-party notices.

## Position-specific mate panel

Run `bash rebuild_mates.sh` after preparing the January prefix and header above.
Test with `python -m unittest`, `node test_motifs.mjs` and the mobile smoke test.

The panel uses separate logistic models for M1 through M4. It estimates the chance of playing a qualifying first move, not whether someone saw or completed the whole line. The main figure is the observed 200-point band rate, with at least 30 observations. The second figure uses the exact selected Lichess rating as a continuous feature. It is a pooled estimate, not an observed percentage at that exact rating. Sparse groups are flagged. Predictions require support in the 100-point bin, 30 training decisions across that bin and its neighbors in this speed, 10 in the selected band/time group and 30 training examples of the motif overall.

The CC0 sample includes the January prefix and the first 100 MiB of each February–April 2024 archive for M2–4 and for additional M1 decisions below 900. February uses complete batches only. May contributes M4 only. Archive prefixes, supplemental low-rating sampling and the availability of engine annotations introduce selection bias. Do not compare these groups as if they were identical populations.

M1 enumerates all legal mates, using the first sorted UCI solution for features independent of the played move. M2–4 require an annotated opportunity and a matching Stockfish 17.1 Lite depth-9 line ending in checkmate. Other played moves qualify if a restricted search reports an equally short or shorter mate. This can miss alternatives. Live depth 14 may choose a different line. The motif comes from the final board of one solution. Back rank is a rook or queen checking along the home rank, with adjacent queen checks classified as contact first. Smothered requires a knight check and all neighboring squares occupied by defenders.

Features include rating and its square, pace, previous clock (10 seconds or less), rating-clock interaction, legal moves, checks, piece count, number of immediate mates, first capture/check and final motif. All-clock predictions average the two clock estimates with observed band frequencies. The baseline uses only rating, pace and clock features. Holdout by mover, not by position. Same players may appear as opponents. Acceptance requires lower Brier, at least 1,000 test decisions and ten-bin calibration error at most .05. Global validation cannot guarantee accuracy for rare motifs or low ratings.

| Mate | Decisions | Held out | Brier | Baseline | AUC |
|---|---:|---:|---:|---:|---:|
| 1 | 210929 | 42604 | 0.2108 | 0.2281 | 0.6810 |
| 2 | 29449 | 5914 | 0.2217 | 0.2309 | 0.6539 |
| 3 | 13846 | 2731 | 0.2280 | 0.2392 | 0.6574 |
| 4 | 6232 | 1276 | 0.2279 | 0.2380 | 0.6547 |

### 2500 rating limit

All four speeds cap the analysis input at 2500. Profile ratings above the limit retain their original label while analysis uses 2500. Observations still use full 200-point bands, including 2400–2599. Added 3,119 opportunities from the first 200 MiB of each June–September 2024 archive (Rapid 2300+, Classical 1700+, Bullet M4 2300+). This targeted selection affects speed proportions.

For unsupported speed-specific estimates, the pooled model described under **Nasıl hesaplanır?** omits speed and uses all speeds with the same support and holdout rules. This pooled estimate reflects the sampled speed mixture, not a Classical rate. The measured rate always uses the selected speed only. Metrics above cover speed-specific models; pooled metrics are stored separately in mate_models.json. Neither validation guarantees accuracy in the 2500 tail.

### Grandmaster comparison

The optional GM panel compares first-step success by mate distance, selected speed and clock bucket. It does not change the rating model or equate a 2500 online rating with a title. Only decisions by the side tagged GM count. Minimum 30 opportunities and five distinct GM accounts. The 699 observations from 3,663 eligible games with a titled GM are a convenience sample. Repeated players, clock pressure and selection for engine annotations limit generalization. The speed-independent fallback for sparse rating cells is described in the methodology dialog. It never supplies the GM comparison.

Run bash rebuild_gm.sh DIRECTORY with the CC0 Lichess standard archive prefixes named in gm_sources.sha256. Use jan.zst for January 2024, 02.zst through 09.zst for February–September 2024, then YYYY-MM.zst through January 2025. Use the first 200 MiB for January and June–September 2024, 100 MiB otherwise. The script verifies the inputs and uses the same C++ header and bundled engine as the mate pipeline. Only aggregate counts are distributed.


## Chess.com expanded release

Two historical sources marked CC0 by the Kaggle uploaders:

* [Aditya Jha](https://www.kaggle.com/datasets/adityajha1504/chesscom-user-games-60000-games), 59,314 rated standard games with clocks. The CSV hash is checked by chesscom_data.py.
* [Leandro Couto](https://www.kaggle.com/datasets/leandrocouto/chess-games-from-chess-com), 907,699 additional games from 981,618 CSV rows. The ZIP hash is checked by expand_cc.py. This source does not identify rated status. The uploader describes a country-selected sample. Speed is reconstructed from base time plus 40 increments, with boundaries of 180 and 600 seconds. Historical classifications may differ.

Live game IDs are deduplicated across both archives. Only aggregate results and fitted parameters are published for Chess.com. The two historical samples are not representative of all current players. Ratings are platform specific. Do not infer FIDE ratings from these results.

All 967,013 included games contribute opening and mate-in-one scans. The 19,072 opening groups give the four most frequent choices over the full denominator at each supported prefix. M2–4 use the first archive and a deterministic 1/13 sample of the second (69,746 games). A bounded forcing-check screen (80 attacking nodes per depth) precedes Stockfish verification. The screen misses some quiet or difficult combinations. These results do not describe all multi-move mates. For ordinary engine choices we sampled one hashed ply per game in the first archive and kept all 58,241 qualifying decisions. A seeded reservoir adds 4,303 decisions from the second archive below 600 and at or above 2000, up to 300 per rating band and speed. Coverage differs by task.

Measured rates use a 30-observation minimum. For sparse groups the UI tries adjacent 200-point buckets on either side, then two buckets on either side, then all ratings, always keeping the selected platform, speed, metric and time filter. Counts are summed before division. The UI labels widened groups. Position models retain separate validation and support gates. A missing estimate does not invalidate an observed group rate. Compare coverage with node test_coverage.mjs.

Run bash rebuild_wide.sh /path/to/club_games_data.csv /path/to/larger.zip /path/to/2025-01.zst outside a running web server. The ZIP is the Couto archive, the Zstandard file is the first 100 MiB of the Lichess January 2025 standard archive. Requires the pinned chess.hpp and dependencies above. The earlier rebuild_chesscom.sh only builds the original snapshot. Use audit_wide.py with the new ZIP, old CSV and compiled tactics scanner for an independent python-chess sample check.

| Chess.com metric | Decisions | Holdout | Brier | Baseline |
|---|---:|---:|---:|---:|
| First choice | 62544 | 12537 | .2093 | .2235 |
| Equivalent | 62544 | 12537 | .2303 | .2499 |
| M1 | 561563 | 115723 | .2050 | .2284 |
| M2 | 34789 | 7003 | .2281 | .2363 |
| M3 | 17734 | 3656 | .2394 | .2417 |
| M4 | 6492 | 1277 | .2360 | .2433 |

Low-band coverage test: 100, 300, 500, 700 across Bullet, Blitz and Rapid and six metrics (first, equivalent, M1 to M4), all clocks. 68/72 cells reach the 30-observation minimum directly, up from 42/72. The remaining four use labelled, widened rating bands. This tests availability of observed rates, not predictive accuracy. Clock-specific, GM and individual position estimates have separate coverage limits. M1 and longer mate rates use different screens and must not be interpreted as a difficulty ranking.
