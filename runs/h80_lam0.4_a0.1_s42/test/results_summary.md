# Results: h80_lam0.4_a0.1_s42

*Generated 2026-11-12 22:13 from the CSV/JSON files in this folder (rebuilt after every test; don't edit by hand).*

## Settings

| Hidden units | λ (lambda) | α (learning rate) | Starting weights | Training seed | Weights |
|---|---|---|---|---|---|
| 80 | 0.4 | 0.1 | ± 0.1 | 42 | 16001 |

Code version: git `2a2e75e+uncommitted-changes`, started 2026-11-12T21:15:27.

## Training

Trained by self-play for **30,000 games** in 42.3 min of computing (about 11.8 games per second). The speed depends on what else the computer was doing, so compare times between runs only roughly.
Checkpoints saved at: 0, 5,000, 10,000, 15,000, 20,000, 25,000, 30,000 games.
Average |TD error| in the last logged games: 0.0518 (a diagnostic: it shows learning is active, not how strong the agent is). Figure: `train/td_error.png`.

## Learning curve

Every checkpoint was tested with the network frozen: 1,000 games against each opponent, test seed 2026, first move alternating. Figure: `test/learning_curve.png`.

- **vs random:** 75.1% after 0 games → 99.7% after 30,000 games (best 100.0% at 10,000).
- **vs heuristic:** 0.4% after 0 games → 76.8% after 30,000 games (best 77.0% at 25,000).
- **vs pubeval:** 0.6% after 0 games → 56.5% after 30,000 games (best 56.5% at 30,000).

| Games trained | Opponent | Win rate (95% CI) | Won single / gammon / backgammon | Lost single / gammon / backgammon | Net points per game |
|---:|---|---:|---:|---:|---:|
| 0 | heuristic | 0.4% [0.2–1.0] | 3 / 1 / 0 | 61 / 138 / 797 | -2.723 |
| 0 | pubeval | 0.6% [0.3–1.3] | 6 / 0 / 0 | 64 / 114 / 816 | -2.734 |
| 0 | random | 75.1% [72.3–77.7] | 125 / 264 / 362 | 71 / 42 / 136 | +1.176 |
| 5,000 | heuristic | 65.4% [62.4–68.3] | 427 / 203 / 24 | 229 / 97 / 20 | +0.422 |
| 5,000 | pubeval | 38.0% [35.0–41.0] | 294 / 76 / 10 | 361 / 195 / 64 | -0.467 |
| 5,000 | random | 99.8% [99.3–100.0] | 57 / 286 / 655 | 2 / 0 / 0 | +2.592 |
| 10,000 | heuristic | 68.9% [66.0–71.7] | 387 / 258 / 44 | 234 / 44 / 33 | +0.614 |
| 10,000 | pubeval | 43.6% [40.6–46.7] | 304 / 121 / 11 | 343 / 132 / 89 | -0.295 |
| 10,000 | random | 100.0% [99.6–100.0] | 42 / 238 / 720 | 0 / 0 / 0 | +2.678 |
| 15,000 | heuristic | 74.2% [71.4–76.8] | 420 / 269 / 53 | 165 / 71 / 22 | +0.744 |
| 15,000 | pubeval | 49.5% [46.4–52.6] | 325 / 159 / 11 | 305 / 134 / 66 | -0.095 |
| 15,000 | random | 99.9% [99.4–100.0] | 43 / 265 / 691 | 0 / 1 / 0 | +2.644 |
| 20,000 | heuristic | 76.4% [73.7–78.9] | 432 / 270 / 62 | 171 / 41 / 24 | +0.833 |
| 20,000 | pubeval | 49.0% [45.9–52.1] | 322 / 146 / 22 | 321 / 131 / 58 | -0.077 |
| 20,000 | random | 99.9% [99.4–100.0] | 71 / 252 / 676 | 1 / 0 / 0 | +2.602 |
| 25,000 | heuristic | 77.0% [74.3–79.5] | 425 / 287 / 58 | 153 / 44 / 33 | +0.833 |
| 25,000 | pubeval | 56.1% [53.0–59.2] | 353 / 183 / 25 | 256 / 101 / 82 | +0.090 |
| 25,000 | random | 99.9% [99.4–100.0] | 37 / 286 / 676 | 1 / 0 / 0 | +2.636 |
| 30,000 | heuristic | 76.8% [74.1–79.3] | 425 / 279 / 64 | 139 / 37 / 56 | +0.794 |
| 30,000 | pubeval | 56.5% [53.4–59.5] | 382 / 159 / 24 | 250 / 93 / 92 | +0.060 |
| 30,000 | random | 99.7% [99.1–99.9] | 61 / 311 / 625 | 3 / 0 / 0 | +2.555 |

## Final tests

**vs heuristic** (test seed 2026): Out of 10,000 games, the agent (after 30,000 training games) won 7,667 (76.7%, 95% CI 75.8–77.5%): 4,424 single, 2,676 gammon, 567 backgammon. It lost 2,333: 1,456 single, 444 gammon, 433 backgammon. Net result: +0.783 points per game.

**vs pubeval** (test seed 2026): Out of 10,000 games, the agent (after 30,000 training games) won 5,446 (54.5%, 95% CI 53.5–55.4%): 3,835 single, 1,421 gammon, 190 backgammon. It lost 4,554: 2,674 single, 1,005 gammon, 875 backgammon. Net result: -0.006 points per game.

**vs random** (test seed 2026): Out of 10,000 games, the agent (after 30,000 training games) won 9,982 (99.8%, 95% CI 99.7–99.9%): 697 single, 3,006 gammon, 6,279 backgammon. It lost 18: 17 single, 0 gammon, 1 backgammon. Net result: +2.553 points per game.

**vs td-g010000** (test seed 2026): Out of 10,000 games, the agent (after 30,000 training games) won 6,070 (60.7%, 95% CI 59.7–61.7%): 3,570 single, 1,500 gammon, 1,000 backgammon. It lost 3,930: 2,218 single, 764 gammon, 948 backgammon. Net result: +0.298 points per game.

| Games trained | Opponent | Test games | Win rate (95% CI) | Won S / G / B | Lost S / G / B | Points per game | Net points per game |
|---:|---|---:|---:|---:|---:|---:|---:|
| 30,000 | heuristic | 10,000 | 76.7% [75.8–77.5] | 4,424 / 2,676 / 567 | 1,456 / 444 / 433 | 1.148 | +0.783 |
| 30,000 | pubeval | 10,000 | 54.5% [53.5–55.4] | 3,835 / 1,421 / 190 | 2,674 / 1,005 / 875 | 0.725 | -0.006 |
| 30,000 | random | 10,000 | 99.8% [99.7–99.9] | 697 / 3,006 / 6,279 | 17 / 0 / 1 | 2.555 | +2.553 |
| 30,000 | td-g010000 | 10,000 | 60.7% [59.7–61.7] | 3,570 / 1,500 / 1,000 | 2,218 / 764 / 948 | 0.957 | +0.298 |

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
