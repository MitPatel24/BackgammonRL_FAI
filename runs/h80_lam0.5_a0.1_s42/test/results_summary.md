# Results: h80_lam0.5_a0.1_s42

*Generated 2026-11-12 20:24 from the CSV/JSON files in this folder (rebuilt after every test; don't edit by hand).*

## Settings

| Hidden units | λ (lambda) | α (learning rate) | Starting weights | Training seed | Weights |
|---|---|---|---|---|---|
| 80 | 0.5 | 0.1 | ± 0.1 | 42 | 16001 |

Code version: git `2a2e75e+uncommitted-changes`, started 2026-11-12T15:46:56.

## Training

Trained by self-play for **30,000 games** in 39.8 min of computing (about 12.6 games per second; 31.9 min of pauses, such as the computer sleeping, are not counted). The speed depends on what else the computer was doing, so compare times between runs only roughly.
Checkpoints saved at: 0, 5,000, 10,000, 15,000, 20,000, 25,000, 30,000 games.
Average |TD error| in the last logged games: 0.0517 (a diagnostic: it shows learning is active, not how strong the agent is). Figure: `train/td_error.png`.

## Learning curve

Every checkpoint was tested with the network frozen: 1,000 games against each opponent, test seed 2026, first move alternating. Figure: `test/learning_curve.png`.

- **vs random:** 75.1% after 0 games → 99.8% after 30,000 games (best 99.8% at 5,000).
- **vs heuristic:** 0.4% after 0 games → 75.1% after 30,000 games (best 75.4% at 25,000).
- **vs pubeval:** 0.6% after 0 games → 53.0% after 30,000 games (best 53.0% at 30,000).

| Games trained | Opponent | Win rate (95% CI) | Won single / gammon / backgammon | Lost single / gammon / backgammon | Net points per game |
|---:|---|---:|---:|---:|---:|
| 0 | heuristic | 0.4% [0.2–1.0] | 3 / 1 / 0 | 61 / 138 / 797 | -2.723 |
| 0 | pubeval | 0.6% [0.3–1.3] | 6 / 0 / 0 | 64 / 114 / 816 | -2.734 |
| 0 | random | 75.1% [72.3–77.7] | 125 / 264 / 362 | 71 / 42 / 136 | +1.176 |
| 5,000 | heuristic | 63.5% [60.5–66.4] | 399 / 205 / 31 | 259 / 75 / 31 | +0.400 |
| 5,000 | pubeval | 36.3% [33.4–39.3] | 270 / 80 / 13 | 381 / 181 / 75 | -0.499 |
| 5,000 | random | 99.8% [99.3–100.0] | 48 / 275 / 675 | 2 / 0 / 0 | +2.621 |
| 10,000 | heuristic | 62.6% [59.6–65.5] | 417 / 176 / 33 | 271 / 86 / 17 | +0.374 |
| 10,000 | pubeval | 39.6% [36.6–42.7] | 321 / 67 / 8 | 360 / 195 / 49 | -0.418 |
| 10,000 | random | 99.2% [98.4–99.6] | 98 / 316 / 578 | 8 / 0 / 0 | +2.456 |
| 15,000 | heuristic | 72.0% [69.1–74.7] | 402 / 256 / 62 | 178 / 70 / 32 | +0.686 |
| 15,000 | pubeval | 48.8% [45.7–51.9] | 330 / 146 / 12 | 288 / 135 / 89 | -0.167 |
| 15,000 | random | 99.8% [99.3–100.0] | 61 / 257 / 680 | 2 / 0 / 0 | +2.613 |
| 20,000 | heuristic | 74.2% [71.4–76.8] | 390 / 307 / 45 | 165 / 62 / 31 | +0.757 |
| 20,000 | pubeval | 48.1% [45.0–51.2] | 322 / 132 / 27 | 314 / 124 / 81 | -0.138 |
| 20,000 | random | 99.7% [99.1–99.9] | 36 / 257 / 704 | 3 / 0 / 0 | +2.659 |
| 25,000 | heuristic | 75.4% [72.6–78.0] | 397 / 297 / 60 | 150 / 52 / 44 | +0.785 |
| 25,000 | pubeval | 51.9% [48.8–55.0] | 339 / 157 / 23 | 274 / 120 / 87 | -0.053 |
| 25,000 | random | 99.8% [99.3–100.0] | 44 / 301 / 653 | 2 / 0 / 0 | +2.603 |
| 30,000 | heuristic | 75.1% [72.3–77.7] | 443 / 268 / 40 | 156 / 50 / 43 | +0.714 |
| 30,000 | pubeval | 53.0% [49.9–56.1] | 374 / 144 / 12 | 264 / 103 / 103 | -0.081 |
| 30,000 | random | 99.8% [99.3–100.0] | 89 / 324 / 585 | 2 / 0 / 0 | +2.490 |

## Final tests

**vs heuristic** (test seed 2026): Out of 10,000 games, the agent (after 30,000 training games) won 7,547 (75.5%, 95% CI 74.6–76.3%): 4,621 single, 2,487 gammon, 439 backgammon. It lost 2,453: 1,599 single, 450 gammon, 404 backgammon. Net result: +0.720 points per game.

**vs pubeval** (test seed 2026): Out of 10,000 games, the agent (after 30,000 training games) won 5,347 (53.5%, 95% CI 52.5–54.4%): 3,791 single, 1,391 gammon, 165 backgammon. It lost 4,653: 2,750 single, 1,017 gammon, 886 backgammon. Net result: -0.037 points per game.

**vs random** (test seed 2026): Out of 10,000 games, the agent (after 30,000 training games) won 9,966 (99.7%, 95% CI 99.5–99.8%): 911 single, 3,220 gammon, 5,835 backgammon. It lost 34: 34 single, 0 gammon, 0 backgammon. Net result: +2.482 points per game.

**vs td-g010000** (test seed 2026): Out of 10,000 games, the agent (after 30,000 training games) won 6,487 (64.9%, 95% CI 63.9–65.8%): 3,971 single, 1,989 gammon, 527 backgammon. It lost 3,513: 2,441 single, 615 gammon, 457 backgammon. Net result: +0.449 points per game.

| Games trained | Opponent | Test games | Win rate (95% CI) | Won S / G / B | Lost S / G / B | Points per game | Net points per game |
|---:|---|---:|---:|---:|---:|---:|---:|
| 30,000 | heuristic | 10,000 | 75.5% [74.6–76.3] | 4,621 / 2,487 / 439 | 1,599 / 450 / 404 | 1.091 | +0.720 |
| 30,000 | pubeval | 10,000 | 53.5% [52.5–54.4] | 3,791 / 1,391 / 165 | 2,750 / 1,017 / 886 | 0.707 | -0.037 |
| 30,000 | random | 10,000 | 99.7% [99.5–99.8] | 911 / 3,220 / 5,835 | 34 / 0 / 0 | 2.486 | +2.482 |
| 30,000 | td-g010000 | 10,000 | 64.9% [63.9–65.8] | 3,971 / 1,989 / 527 | 2,441 / 615 / 457 | 0.953 | +0.449 |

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
