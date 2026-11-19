# Results: h40_lam0_a0.1_s42

*Generated 2026-11-16 14:49 from the CSV/JSON files in this folder (rebuilt after every test; don't edit by hand).*

## Settings

| Hidden units | λ (lambda) | α (learning rate) | Starting weights | Training seed | Weights |
|---|---|---|---|---|---|
| 40 | 0.0 | 0.1 | ± 0.1 | 42 | 8001 |

Code version: git `2a2e75e+uncommitted-changes`, started 2026-11-11T23:03:33.

## Training

Trained by self-play for **30,000 games** in 52.4 min of computing (about 9.5 games per second; 2.6 min of pauses, such as the computer sleeping, are not counted). The speed depends on what else the computer was doing, so compare times between runs only roughly.
Checkpoints saved at:  games.
Average |TD error| in the last logged games: 0.0530 (a diagnostic: it shows learning is active, not how strong the agent is). Figure: `train/td_error.png`.

## Learning curve

Every checkpoint was tested with the network frozen: 1,000 games against each opponent, test seed 2026, first move alternating. Figure: `test/learning_curve.png`.

- **vs random:** 45.3% after 0 games → 99.9% after 30,000 games (best 99.9% at 30,000).
- **vs heuristic:** 0.7% after 0 games → 76.3% after 30,000 games (best 76.3% at 30,000).
- **vs pubeval:** 0.2% after 0 games → 57.1% after 30,000 games (best 57.1% at 30,000).

| Games trained | Opponent | Win rate (95% CI) | Won single / gammon / backgammon | Lost single / gammon / backgammon | Net points per game |
|---:|---|---:|---:|---:|---:|
| 0 | heuristic | 0.7% [0.3–1.4] | 6 / 1 / 0 | 104 / 556 / 333 | -2.207 |
| 0 | pubeval | 0.2% [0.1–0.7] | 2 / 0 / 0 | 84 / 450 / 464 | -2.374 |
| 0 | random | 45.3% [42.2–48.4] | 168 / 158 / 127 | 205 / 270 / 72 | -0.096 |
| 5,000 | heuristic | 58.4% [55.3–61.4] | 388 / 176 / 20 | 329 / 66 / 21 | +0.276 |
| 5,000 | pubeval | 33.7% [30.8–36.7] | 263 / 69 / 5 | 440 / 161 / 62 | -0.532 |
| 5,000 | random | 99.8% [99.3–100.0] | 83 / 290 / 625 | 2 / 0 / 0 | +2.536 |
| 10,000 | heuristic | 64.6% [61.6–67.5] | 369 / 223 / 54 | 267 / 68 / 19 | +0.517 |
| 10,000 | pubeval | 39.2% [36.2–42.3] | 233 / 143 / 16 | 348 / 184 / 76 | -0.377 |
| 10,000 | random | 99.8% [99.3–100.0] | 29 / 248 / 721 | 2 / 0 / 0 | +2.686 |
| 15,000 | heuristic | 66.9% [63.9–69.8] | 403 / 211 / 55 | 238 / 74 / 19 | +0.547 |
| 15,000 | pubeval | 46.0% [42.9–49.1] | 305 / 142 / 13 | 331 / 154 / 55 | -0.176 |
| 15,000 | random | 99.5% [98.8–99.8] | 51 / 264 / 680 | 5 / 0 / 0 | +2.614 |
| 20,000 | heuristic | 75.2% [72.4–77.8] | 428 / 269 / 55 | 151 / 72 / 25 | +0.761 |
| 20,000 | pubeval | 49.3% [46.2–52.4] | 333 / 136 / 24 | 284 / 155 / 68 | -0.121 |
| 20,000 | random | 99.8% [99.3–100.0] | 48 / 281 / 669 | 2 / 0 / 0 | +2.615 |
| 25,000 | heuristic | 74.5% [71.7–77.1] | 428 / 275 / 42 | 163 / 53 / 39 | +0.718 |
| 25,000 | pubeval | 50.9% [47.8–54.0] | 379 / 118 / 12 | 302 / 124 / 65 | -0.094 |
| 25,000 | random | 99.5% [98.8–99.8] | 67 / 269 / 659 | 5 / 0 / 0 | +2.577 |
| 30,000 | heuristic | 76.3% [73.6–78.8] | 463 / 250 / 50 | 162 / 33 / 42 | +0.759 |
| 30,000 | pubeval | 57.1% [54.0–60.1] | 390 / 158 / 23 | 262 / 88 / 79 | +0.100 |
| 30,000 | random | 99.9% [99.4–100.0] | 65 / 292 / 642 | 1 / 0 / 0 | +2.574 |

## Final tests

**vs heuristic** (test seed 2026): Out of 10,000 games, the agent (after 30,000 training games) won 7,671 (76.7%, 95% CI 75.9–77.5%): 4,462 single, 2,701 gammon, 508 backgammon. It lost 2,329: 1,536 single, 452 gammon, 341 backgammon. Net result: +0.792 points per game.

**vs pubeval** (test seed 2026): Out of 10,000 games, the agent (after 30,000 training games) won 5,428 (54.3%, 95% CI 53.3–55.3%): 3,769 single, 1,462 gammon, 197 backgammon. It lost 4,572: 2,823 single, 1,044 gammon, 705 backgammon. Net result: +0.026 points per game.

**vs random** (test seed 2026): Out of 10,000 games, the agent (after 30,000 training games) won 9,986 (99.9%, 95% CI 99.8–99.9%): 669 single, 2,995 gammon, 6,322 backgammon. It lost 14: 11 single, 1 gammon, 2 backgammon. Net result: +2.561 points per game.

**vs td-g010000** (test seed 2026): Out of 10,000 games, the agent (after 30,000 training games) won 6,324 (63.2%, 95% CI 62.3–64.2%): 3,549 single, 2,039 gammon, 736 backgammon. It lost 3,676: 1,914 single, 838 gammon, 924 backgammon. Net result: +0.347 points per game.

| Games trained | Opponent | Test games | Win rate (95% CI) | Won S / G / B | Lost S / G / B | Points per game | Net points per game |
|---:|---|---:|---:|---:|---:|---:|---:|
| 30,000 | heuristic | 10,000 | 76.7% [75.9–77.5] | 4,462 / 2,701 / 508 | 1,536 / 452 / 341 | 1.139 | +0.792 |
| 30,000 | pubeval | 10,000 | 54.3% [53.3–55.3] | 3,769 / 1,462 / 197 | 2,823 / 1,044 / 705 | 0.728 | +0.026 |
| 30,000 | random | 10,000 | 99.9% [99.8–99.9] | 669 / 2,995 / 6,322 | 11 / 1 / 2 | 2.562 | +2.561 |
| 30,000 | td-g010000 | 10,000 | 63.2% [62.3–64.2] | 3,549 / 2,039 / 736 | 1,914 / 838 / 924 | 0.984 | +0.347 |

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
