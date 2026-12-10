# Results: h80_lam0.2_a0.1_s42

*Generated 2026-11-12 22:12 from the CSV/JSON files in this folder (rebuilt after every test; don't edit by hand).*

## Settings

| Hidden units | λ (lambda) | α (learning rate) | Starting weights | Training seed | Weights |
|---|---|---|---|---|---|
| 80 | 0.2 | 0.1 | ± 0.1 | 42 | 16001 |

Code version: git `2a2e75e+uncommitted-changes`, started 2026-11-12T21:15:27.

## Training

Trained by self-play for **30,000 games** in 41.8 min of computing (about 12.0 games per second). The speed depends on what else the computer was doing, so compare times between runs only roughly.
Checkpoints saved at: 0, 5,000, 10,000, 15,000, 20,000, 25,000, 30,000 games.
Average |TD error| in the last logged games: 0.0529 (a diagnostic: it shows learning is active, not how strong the agent is). Figure: `train/td_error.png`.

## Learning curve

Every checkpoint was tested with the network frozen: 1,000 games against each opponent, test seed 2026, first move alternating. Figure: `test/learning_curve.png`.

- **vs random:** 75.1% after 0 games → 99.8% after 30,000 games (best 99.8% at 10,000).
- **vs heuristic:** 0.4% after 0 games → 77.2% after 30,000 games (best 77.2% at 30,000).
- **vs pubeval:** 0.6% after 0 games → 54.2% after 30,000 games (best 54.2% at 30,000).

| Games trained | Opponent | Win rate (95% CI) | Won single / gammon / backgammon | Lost single / gammon / backgammon | Net points per game |
|---:|---|---:|---:|---:|---:|
| 0 | heuristic | 0.4% [0.2–1.0] | 3 / 1 / 0 | 61 / 138 / 797 | -2.723 |
| 0 | pubeval | 0.6% [0.3–1.3] | 6 / 0 / 0 | 64 / 114 / 816 | -2.734 |
| 0 | random | 75.1% [72.3–77.7] | 125 / 264 / 362 | 71 / 42 / 136 | +1.176 |
| 5,000 | heuristic | 69.7% [66.8–72.5] | 420 / 233 / 44 | 228 / 50 / 25 | +0.615 |
| 5,000 | pubeval | 38.0% [35.0–41.0] | 282 / 84 / 14 | 384 / 166 / 70 | -0.434 |
| 5,000 | random | 99.7% [99.1–99.9] | 54 / 263 / 680 | 3 / 0 / 0 | +2.617 |
| 10,000 | heuristic | 67.4% [64.4–70.2] | 395 / 237 / 42 | 260 / 48 / 18 | +0.585 |
| 10,000 | pubeval | 43.0% [40.0–46.1] | 291 / 125 / 14 | 349 / 168 / 53 | -0.261 |
| 10,000 | random | 99.8% [99.3–100.0] | 42 / 243 / 713 | 2 / 0 / 0 | +2.665 |
| 15,000 | heuristic | 69.2% [66.3–72.0] | 394 / 248 / 50 | 223 / 59 / 26 | +0.621 |
| 15,000 | pubeval | 45.8% [42.7–48.9] | 316 / 121 / 21 | 332 / 147 / 63 | -0.194 |
| 15,000 | random | 99.7% [99.1–99.9] | 69 / 238 / 690 | 3 / 0 / 0 | +2.612 |
| 20,000 | heuristic | 74.9% [72.1–77.5] | 387 / 306 / 56 | 153 / 70 / 28 | +0.790 |
| 20,000 | pubeval | 50.6% [47.5–53.7] | 337 / 150 / 19 | 311 / 110 / 73 | -0.056 |
| 20,000 | random | 99.7% [99.1–99.9] | 34 / 246 / 717 | 3 / 0 / 0 | +2.674 |
| 25,000 | heuristic | 75.0% [72.2–77.6] | 397 / 293 / 60 | 151 / 58 / 41 | +0.773 |
| 25,000 | pubeval | 52.5% [49.4–55.6] | 371 / 142 / 12 | 300 / 94 / 81 | -0.040 |
| 25,000 | random | 99.8% [99.3–100.0] | 44 / 287 / 667 | 1 / 1 / 0 | +2.616 |
| 30,000 | heuristic | 77.2% [74.5–79.7] | 409 / 302 / 61 | 147 / 40 / 41 | +0.846 |
| 30,000 | pubeval | 54.2% [51.1–57.3] | 378 / 144 / 20 | 271 / 100 / 87 | -0.006 |
| 30,000 | random | 99.8% [99.3–100.0] | 51 / 313 / 634 | 2 / 0 / 0 | +2.577 |

## Final tests

**vs heuristic** (test seed 2026): Out of 10,000 games, the agent (after 30,000 training games) won 7,661 (76.6%, 95% CI 75.8–77.4%): 4,156 single, 2,894 gammon, 611 backgammon. It lost 2,339: 1,482 single, 432 gammon, 425 backgammon. Net result: +0.816 points per game.

**vs pubeval** (test seed 2026): Out of 10,000 games, the agent (after 30,000 training games) won 5,399 (54.0%, 95% CI 53.0–55.0%): 3,744 single, 1,478 gammon, 177 backgammon. It lost 4,601: 2,736 single, 952 gammon, 913 backgammon. Net result: -0.015 points per game.

**vs random** (test seed 2026): Out of 10,000 games, the agent (after 30,000 training games) won 9,982 (99.8%, 95% CI 99.7–99.9%): 659 single, 2,945 gammon, 6,378 backgammon. It lost 18: 17 single, 1 gammon, 0 backgammon. Net result: +2.566 points per game.

**vs td-g010000** (test seed 2026): Out of 10,000 games, the agent (after 30,000 training games) won 5,897 (59.0%, 95% CI 58.0–59.9%): 3,621 single, 1,629 gammon, 647 backgammon. It lost 4,103: 2,267 single, 845 gammon, 991 backgammon. Net result: +0.189 points per game.

| Games trained | Opponent | Test games | Win rate (95% CI) | Won S / G / B | Lost S / G / B | Points per game | Net points per game |
|---:|---|---:|---:|---:|---:|---:|---:|
| 30,000 | heuristic | 10,000 | 76.6% [75.8–77.4] | 4,156 / 2,894 / 611 | 1,482 / 432 / 425 | 1.178 | +0.816 |
| 30,000 | pubeval | 10,000 | 54.0% [53.0–55.0] | 3,744 / 1,478 / 177 | 2,736 / 952 / 913 | 0.723 | -0.015 |
| 30,000 | random | 10,000 | 99.8% [99.7–99.9] | 659 / 2,945 / 6,378 | 17 / 1 / 0 | 2.568 | +2.566 |
| 30,000 | td-g010000 | 10,000 | 59.0% [58.0–59.9] | 3,621 / 1,629 / 647 | 2,267 / 845 / 991 | 0.882 | +0.189 |

S / G / B = single / gammon / backgammon (worth 1 / 2 / 3 points).

## Files

| File | Contents |
|---|---|
| `config.json` | settings, date, git commit, library versions |
| `train/games_NNNNNN.pt` | network after NNNNNN training games |
| `train/train_log.csv`, `train/td_error.png` | training diagnostics |
| `test/learning_curve.csv`, `.png` | every checkpoint vs each opponent |
| `test/final_gNNNNNN_vs_<opponent>_<N>games.json` | one final test (all counts and rates) |
| `test/win_types_gNNNNNN.png` | wins and losses split by single / gammon / backgammon |
| `test/weights_heatmap_gNNNNNN.png` | what the hidden units look at on the board |
