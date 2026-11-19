# Results: h80_lam0.7_a0.1_s42

*Generated 2026-11-16 14:49 from the CSV/JSON files in this folder (rebuilt after every test; don't edit by hand).*

## Settings

| Hidden units | λ (lambda) | α (learning rate) | Starting weights | Training seed | Weights |
|---|---|---|---|---|---|
| 80 | 0.7 | 0.1 | ± 0.1 | 42 | 16001 |

Code version: git `2a2e75e+uncommitted-changes`, started 2026-11-11T21:27:41.

## Training

Trained by self-play for **30,000 games** in 43.1 min of computing (about 11.6 games per second; 17.4 min of pauses, such as the computer sleeping, are not counted). The speed depends on what else the computer was doing, so compare times between runs only roughly.
Checkpoints saved at:  games.
Average |TD error| in the last logged games: 0.0513 (a diagnostic: it shows learning is active, not how strong the agent is). Figure: `train/td_error.png`.

## Learning curve

Every checkpoint was tested with the network frozen: 1,000 games against each opponent, test seed 2026, first move alternating. Figure: `test/learning_curve.png`.

- **vs random:** 75.1% after 0 games → 99.9% after 30,000 games (best 100.0% at 25,000).
- **vs heuristic:** 0.4% after 0 games → 75.8% after 30,000 games (best 75.8% at 30,000).
- **vs pubeval:** 0.6% after 0 games → 51.7% after 30,000 games (best 51.8% at 25,000).

| Games trained | Opponent | Win rate (95% CI) | Won single / gammon / backgammon | Lost single / gammon / backgammon | Net points per game |
|---:|---|---:|---:|---:|---:|
| 0 | heuristic | 0.4% [0.2–1.0] | 3 / 1 / 0 | 61 / 138 / 797 | -2.723 |
| 0 | pubeval | 0.6% [0.3–1.3] | 6 / 0 / 0 | 64 / 114 / 816 | -2.734 |
| 0 | random | 75.1% [72.3–77.7] | 125 / 264 / 362 | 71 / 42 / 136 | +1.176 |
| 5,000 | heuristic | 65.3% [62.3–68.2] | 409 / 208 / 36 | 232 / 82 / 33 | +0.438 |
| 5,000 | pubeval | 37.5% [34.5–40.5] | 254 / 112 / 9 | 351 / 164 / 110 | -0.504 |
| 5,000 | random | 99.7% [99.1–99.9] | 60 / 273 / 664 | 3 / 0 / 0 | +2.595 |
| 10,000 | heuristic | 68.0% [65.0–70.8] | 376 / 260 / 44 | 187 / 97 / 36 | +0.539 |
| 10,000 | pubeval | 50.5% [47.4–53.6] | 360 / 131 / 14 | 287 / 139 / 69 | -0.108 |
| 10,000 | random | 99.6% [99.0–99.8] | 85 / 328 / 583 | 4 / 0 / 0 | +2.486 |
| 15,000 | heuristic | 73.6% [70.8–76.2] | 411 / 274 / 51 | 152 / 73 / 39 | +0.697 |
| 15,000 | pubeval | 49.2% [46.1–52.3] | 329 / 141 / 22 | 280 / 133 / 95 | -0.154 |
| 15,000 | random | 99.6% [99.0–99.8] | 70 / 308 / 618 | 3 / 1 / 0 | +2.535 |
| 20,000 | heuristic | 71.2% [68.3–73.9] | 391 / 266 / 55 | 162 / 79 / 47 | +0.627 |
| 20,000 | pubeval | 50.6% [47.5–53.7] | 315 / 164 / 27 | 263 / 131 / 100 | -0.101 |
| 20,000 | random | 99.8% [99.3–100.0] | 50 / 307 / 641 | 2 / 0 / 0 | +2.585 |
| 25,000 | heuristic | 75.2% [72.4–77.8] | 384 / 298 / 70 | 156 / 54 / 38 | +0.812 |
| 25,000 | pubeval | 51.8% [48.7–54.9] | 362 / 135 / 21 | 279 / 115 / 88 | -0.078 |
| 25,000 | random | 100.0% [99.6–100.0] | 59 / 317 / 624 | 0 / 0 / 0 | +2.565 |
| 30,000 | heuristic | 75.8% [73.0–78.3] | 482 / 235 / 41 | 139 / 67 / 36 | +0.694 |
| 30,000 | pubeval | 51.7% [48.6–54.8] | 389 / 116 / 12 | 285 / 111 / 87 | -0.111 |
| 30,000 | random | 99.9% [99.4–100.0] | 95 / 349 / 555 | 1 / 0 / 0 | +2.457 |

## Final tests

**vs heuristic** (test seed 2026): Out of 10,000 games, the agent (after 30,000 training games) won 7,340 (73.4%, 95% CI 72.5–74.3%): 4,432 single, 2,496 gammon, 412 backgammon. It lost 2,660: 1,608 single, 651 gammon, 401 backgammon. Net result: +0.655 points per game.

**vs pubeval** (test seed 2026): Out of 10,000 games, the agent (after 30,000 training games) won 4,995 (50.0%, 95% CI 49.0–50.9%): 3,721 single, 1,155 gammon, 119 backgammon. It lost 5,005: 2,944 single, 1,209 gammon, 852 backgammon. Net result: -0.153 points per game.

**vs random** (test seed 2026): Out of 10,000 games, the agent (after 30,000 training games) won 9,970 (99.7%, 95% CI 99.6–99.8%): 968 single, 3,453 gammon, 5,549 backgammon. It lost 30: 27 single, 2 gammon, 1 backgammon. Net result: +2.449 points per game.

**vs td-g010000** (test seed 2026): Out of 10,000 games, the agent (after 30,000 training games) won 5,297 (53.0%, 95% CI 52.0–53.9%): 3,253 single, 1,349 gammon, 695 backgammon. It lost 4,703: 2,777 single, 1,145 gammon, 781 backgammon. Net result: +0.063 points per game.

| Games trained | Opponent | Test games | Win rate (95% CI) | Won S / G / B | Lost S / G / B | Points per game | Net points per game |
|---:|---|---:|---:|---:|---:|---:|---:|
| 30,000 | heuristic | 10,000 | 73.4% [72.5–74.3] | 4,432 / 2,496 / 412 | 1,608 / 651 / 401 | 1.066 | +0.655 |
| 30,000 | pubeval | 10,000 | 50.0% [49.0–50.9] | 3,721 / 1,155 / 119 | 2,944 / 1,209 / 852 | 0.639 | -0.153 |
| 30,000 | random | 10,000 | 99.7% [99.6–99.8] | 968 / 3,453 / 5,549 | 27 / 2 / 1 | 2.452 | +2.449 |
| 30,000 | td-g010000 | 10,000 | 53.0% [52.0–53.9] | 3,253 / 1,349 / 695 | 2,777 / 1,145 / 781 | 0.804 | +0.063 |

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
