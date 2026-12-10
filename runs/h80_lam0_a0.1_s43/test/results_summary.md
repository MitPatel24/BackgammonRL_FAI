# Results: h80_lam0_a0.1_s43

*Generated 2026-11-12 20:24 from the CSV/JSON files in this folder (rebuilt after every test; don't edit by hand).*

## Settings

| Hidden units | λ (lambda) | α (learning rate) | Starting weights | Training seed | Weights |
|---|---|---|---|---|---|
| 80 | 0.0 | 0.1 | ± 0.1 | 43 | 16001 |

Code version: git `2a2e75e+uncommitted-changes`, started 2026-11-12T15:46:56.

## Training

Trained by self-play for **30,000 games** in 38.8 min of computing (about 12.9 games per second; 31.9 min of pauses, such as the computer sleeping, are not counted). The speed depends on what else the computer was doing, so compare times between runs only roughly.
Checkpoints saved at: 0, 5,000, 10,000, 15,000, 20,000, 25,000, 30,000 games.
Average |TD error| in the last logged games: 0.0488 (a diagnostic: it shows learning is active, not how strong the agent is). Figure: `train/td_error.png`.

## Learning curve

Every checkpoint was tested with the network frozen: 1,000 games against each opponent, test seed 2026, first move alternating. Figure: `test/learning_curve.png`.

- **vs random:** 71.4% after 0 games → 99.7% after 30,000 games (best 99.8% at 5,000).
- **vs heuristic:** 0.7% after 0 games → 75.0% after 30,000 games (best 75.0% at 30,000).
- **vs pubeval:** 0.9% after 0 games → 53.8% after 30,000 games (best 53.8% at 30,000).

| Games trained | Opponent | Win rate (95% CI) | Won single / gammon / backgammon | Lost single / gammon / backgammon | Net points per game |
|---:|---|---:|---:|---:|---:|
| 0 | heuristic | 0.7% [0.3–1.4] | 7 / 0 / 0 | 117 / 521 / 355 | -2.217 |
| 0 | pubeval | 0.9% [0.5–1.7] | 9 / 0 / 0 | 97 / 460 / 434 | -2.310 |
| 0 | random | 71.4% [68.5–74.1] | 184 / 303 / 227 | 109 / 95 / 82 | +0.926 |
| 5,000 | heuristic | 63.8% [60.8–66.7] | 426 / 192 / 20 | 298 / 45 / 19 | +0.425 |
| 5,000 | pubeval | 34.7% [31.8–37.7] | 269 / 70 / 8 | 427 / 156 / 70 | -0.516 |
| 5,000 | random | 99.8% [99.3–100.0] | 55 / 274 / 669 | 2 / 0 / 0 | +2.608 |
| 10,000 | heuristic | 65.6% [62.6–68.5] | 404 / 217 / 35 | 245 / 78 / 21 | +0.479 |
| 10,000 | pubeval | 39.9% [36.9–43.0] | 275 / 117 / 7 | 356 / 188 / 57 | -0.373 |
| 10,000 | random | 99.6% [99.0–99.8] | 76 / 256 / 664 | 4 / 0 / 0 | +2.576 |
| 15,000 | heuristic | 72.2% [69.3–74.9] | 437 / 242 / 43 | 211 / 53 / 14 | +0.691 |
| 15,000 | pubeval | 44.7% [41.6–47.8] | 328 / 99 / 20 | 349 / 154 / 50 | -0.221 |
| 15,000 | random | 99.7% [99.1–99.9] | 58 / 262 / 677 | 3 / 0 / 0 | +2.610 |
| 20,000 | heuristic | 72.9% [70.1–75.6] | 391 / 276 / 62 | 189 / 64 / 18 | +0.758 |
| 20,000 | pubeval | 53.6% [50.5–56.7] | 372 / 143 / 21 | 259 / 156 / 49 | +0.003 |
| 20,000 | random | 99.7% [99.1–99.9] | 46 / 249 / 702 | 3 / 0 / 0 | +2.647 |
| 25,000 | heuristic | 73.1% [70.3–75.8] | 391 / 287 / 53 | 173 / 59 / 37 | +0.722 |
| 25,000 | pubeval | 50.7% [47.6–53.8] | 332 / 149 / 26 | 306 / 135 / 52 | -0.024 |
| 25,000 | random | 99.5% [98.8–99.8] | 71 / 302 / 622 | 5 / 0 / 0 | +2.536 |
| 30,000 | heuristic | 75.0% [72.2–77.6] | 398 / 298 / 54 | 157 / 57 / 36 | +0.777 |
| 30,000 | pubeval | 53.8% [50.7–56.9] | 329 / 181 / 28 | 263 / 130 / 69 | +0.045 |
| 30,000 | random | 99.7% [99.1–99.9] | 61 / 283 / 653 | 3 / 0 / 0 | +2.583 |

## Final tests

**vs heuristic** (test seed 2026): Out of 10,000 games, the agent (after 30,000 training games) won 7,534 (75.3%, 95% CI 74.5–76.2%): 4,100 single, 2,770 gammon, 664 backgammon. It lost 2,466: 1,543 single, 587 gammon, 336 backgammon. Net result: +0.791 points per game.

**vs pubeval** (test seed 2026): Out of 10,000 games, the agent (after 30,000 training games) won 5,412 (54.1%, 95% CI 53.1–55.1%): 3,552 single, 1,632 gammon, 228 backgammon. It lost 4,588: 2,627 single, 1,289 gammon, 672 backgammon. Net result: +0.028 points per game.

**vs random** (test seed 2026): Out of 10,000 games, the agent (after 30,000 training games) won 9,974 (99.7%, 95% CI 99.6–99.8%): 552 single, 2,887 gammon, 6,535 backgammon. It lost 26: 24 single, 2 gammon, 0 backgammon. Net result: +2.590 points per game.

**vs td-g010000** (test seed 2026): Out of 10,000 games, the agent (after 30,000 training games) won 6,189 (61.9%, 95% CI 60.9–62.8%): 3,730 single, 1,746 gammon, 713 backgammon. It lost 3,811: 2,187 single, 1,027 gammon, 597 backgammon. Net result: +0.333 points per game.

| Games trained | Opponent | Test games | Win rate (95% CI) | Won S / G / B | Lost S / G / B | Points per game | Net points per game |
|---:|---|---:|---:|---:|---:|---:|---:|
| 30,000 | heuristic | 10,000 | 75.3% [74.5–76.2] | 4,100 / 2,770 / 664 | 1,543 / 587 / 336 | 1.163 | +0.791 |
| 30,000 | pubeval | 10,000 | 54.1% [53.1–55.1] | 3,552 / 1,632 / 228 | 2,627 / 1,289 / 672 | 0.750 | +0.028 |
| 30,000 | random | 10,000 | 99.7% [99.6–99.8] | 552 / 2,887 / 6,535 | 24 / 2 / 0 | 2.593 | +2.590 |
| 30,000 | td-g010000 | 10,000 | 61.9% [60.9–62.8] | 3,730 / 1,746 / 713 | 2,187 / 1,027 / 597 | 0.936 | +0.333 |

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
