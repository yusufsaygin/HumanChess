# HumanChess

Turkish post-game analysis board with Stockfish 17.1 Lite. Serve the repository with
`python -m http.server 8766 --bind 127.0.0.1` and open http://127.0.0.1:8766/.
Select Lichess or Chess.com, a speed and a rating. Use **Oyun ekle** for PGN, FEN, profiles or the Opera Game.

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

## Chess.com sample

[Aditya Jha, Chess.com User Games](https://www.kaggle.com/datasets/adityajha1504/chesscom-user-games-60000-games), Kaggle metadata CC0, July 2021. The pinned third-party CSV matches the SHA256 in fetch_data.py. This release uses the historical snapshot, without crawling Chess.com. Only aggregates and coefficients are shipped. No claim of site-wide representativeness or current ratings. Players recur. The historical club sample and availability of clocks can bias results.

59,314 distinct rated standard games with clock data passed filtering (26,585 Blitz, 21,476 Bullet, 11,253 Rapid). No Classical or GM transfer. First ten plies provide 1,398 opening prefixes by speed and rating with at least 30 observations. M1 enumerates legal mates. M2–4 use a bounded screen for forcing check sequences (80 attacking nodes per depth, all legal defenses) followed by the bundled Stockfish depth-9 verification and alternative-move test. The screen can miss quiet lines and hard combinations. These rates apply to the screened subset only. Do not compare them directly with the annotated Lichess sample.

| Decision | Sample | Held out by mover | Brier | Baseline | Position model |
|---|---:|---:|---:|---:|---|
| First | 12000 | 2319 | .2167 | .2271 | enabled |
| Equivalent | 12000 | 2319 | .2299 | .2497 | enabled |
| M1 | 26508 | 5394 | .2049 | .2250 | enabled |
| M2 | 13867 | 2767 | .2327 | .2416 | enabled |
| M3 | 7057 | 1428 | .2439 | .2472 | enabled |
| M4 | 2494 | 479 | .2373 | .2419 | disabled |

The same holdout thresholds apply as above. M3 improves only slightly over baseline. M4 can display the measured group rate with at least 30 observations. No pooled fallback on Chess.com. General decisions use one hashed ply per game in hashed game order, skipping forced decisions and M1, stopping at 12,000.

To rebuild offline, run bash rebuild_chesscom.sh /path/to/club_games_data.csv with the dependencies above. To audit the first 100 games, run python check_chesscom.py /path/to/club_games_data.csv ../tactics after compiling tactics.cpp. Keep raw files outside the served directory.
