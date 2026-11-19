# Results: h40_lam0.7_a0.1_s42

*Generated 2026-11-16 14:49 from the CSV/JSON files in this folder (rebuilt after every test; don't edit by hand).*

## Settings

| Hidden units | λ (lambda) | α (learning rate) | Starting weights | Training seed | Weights |
|---|---|---|---|---|---|
| 40 | 0.7 | 0.1 | ± 0.1 | 42 | 8001 |

Code version: git `2a2e75e+uncommitted-changes`, started 2026-11-11T14:24:16.

## Training

Trained by self-play for **30,000 games** in 50.6 min of computing (about 9.9 games per second). The speed depends on what else the computer was doing, so compare times between runs only roughly.
Checkpoints saved at:  games.
Average |TD error| in the last logged games: 0.0543 (a diagnostic: it shows learning is active, not how strong the agent is). Figure: `train/td_error.png`.

## Learning curve

Every checkpoint was tested with the network frozen: 1,000 games against each opponent, test seed 2026, first move alternating. Figure: `test/learning_curve.png`.

- **vs random:** 45.3% after 0 games → 99.7% after 30,000 games (best 99.9% at 10,000).
- **vs heuristic:** 0.7% after 0 games → 77.8% after 30,000 games (best 77.8% at 30,000).
- **vs pubeval:** 0.2% after 0 games → 56.1% after 30,000 games (best 56.1% at 30,000).

| Games trained | Opponent | Win rate (95% CI) | Won single / gammon / backgammon | Lost single / gammon / backgammon | Net points per game |
|---:|---|---:|---:|---:|---:|
| 0 | heuristic | 0.7% [0.3–1.4] | 6 / 1 / 0 | 104 / 556 / 333 | -2.207 |
| 0 | pubeval | 0.2% [0.1–0.7] | 2 / 0 / 0 | 84 / 450 / 464 | -2.374 |
| 0 | random | 45.3% [42.2–48.4] | 168 / 158 / 127 | 205 / 270 / 72 | -0.096 |
| 5,000 | heuristic | 68.5% [65.5–71.3] | 403 / 236 / 46 | 206 / 89 / 20 | +0.569 |
| 5,000 | pubeval | 39.4% [36.4–42.5] | 261 / 118 / 15 | 348 / 194 / 64 | -0.386 |
| 5,000 | random | 99.7% [99.1–99.9] | 45 / 225 / 727 | 2 / 1 / 0 | +2.672 |
| 10,000 | heuristic | 69.4% [66.5–72.2] | 400 / 249 / 45 | 188 / 91 / 27 | +0.582 |
| 10,000 | pubeval | 47.6% [44.5–50.7] | 304 / 152 / 20 | 307 / 152 / 65 | -0.138 |
| 10,000 | random | 99.9% [99.4–100.0] | 55 / 249 / 695 | 1 / 0 / 0 | +2.637 |
| 15,000 | heuristic | 69.7% [66.8–72.5] | 405 / 253 / 39 | 206 / 60 / 37 | +0.591 |
| 15,000 | pubeval | 47.1% [44.0–50.2] | 318 / 136 / 17 | 331 / 116 / 82 | -0.168 |
| 15,000 | random | 99.5% [98.8–99.8] | 51 / 300 / 644 | 5 / 0 / 0 | +2.578 |
| 20,000 | heuristic | 74.1% [71.3–76.7] | 465 / 230 / 46 | 159 / 46 / 54 | +0.650 |
| 20,000 | pubeval | 52.3% [49.2–55.4] | 364 / 143 / 16 | 286 / 102 / 89 | -0.059 |
| 20,000 | random | 99.6% [99.0–99.8] | 69 / 274 / 653 | 4 / 0 / 0 | +2.572 |
| 25,000 | heuristic | 73.8% [71.0–76.4] | 437 / 246 / 55 | 163 / 51 / 48 | +0.685 |
| 25,000 | pubeval | 51.5% [48.4–54.6] | 358 / 142 / 15 | 286 / 104 / 95 | -0.092 |
| 25,000 | random | 99.7% [99.1–99.9] | 63 / 312 / 622 | 3 / 0 / 0 | +2.550 |
| 30,000 | heuristic | 77.8% [75.1–80.3] | 472 / 254 / 52 | 147 / 33 / 42 | +0.797 |
| 30,000 | pubeval | 56.1% [53.0–59.2] | 390 / 151 / 20 | 254 / 87 / 98 | +0.030 |
| 30,000 | random | 99.7% [99.1–99.9] | 82 / 341 / 574 | 3 / 0 / 0 | +2.483 |

## Final tests

**vs heuristic** (test seed 2026): Out of 10,000 games, the agent (after 30,000 training games) won 7,641 (76.4%, 95% CI 75.6–77.2%): 4,577 single, 2,539 gammon, 525 backgammon. It lost 2,359: 1,556 single, 369 gammon, 434 backgammon. Net result: +0.763 points per game.

**vs pubeval** (test seed 2026): Out of 10,000 games, the agent (after 30,000 training games) won 5,419 (54.2%, 95% CI 53.2–55.2%): 3,789 single, 1,460 gammon, 170 backgammon. It lost 4,581: 2,689 single, 892 gammon, 1,000 backgammon. Net result: -0.025 points per game.

**vs random** (test seed 2026): Out of 10,000 games, the agent (after 30,000 training games) won 9,971 (99.7%, 95% CI 99.6–99.8%): 780 single, 3,201 gammon, 5,990 backgammon. It lost 29: 27 single, 2 gammon, 0 backgammon. Net result: +2.512 points per game.

**vs td-g010000** (test seed 2026): Out of 10,000 games, the agent (after 30,000 training games) won 5,731 (57.3%, 95% CI 56.3–58.3%): 3,148 single, 1,763 gammon, 820 backgammon. It lost 4,269: 2,154 single, 904 gammon, 1,211 backgammon. Net result: +0.154 points per game.

| Games trained | Opponent | Test games | Win rate (95% CI) | Won S / G / B | Lost S / G / B | Points per game | Net points per game |
|---:|---|---:|---:|---:|---:|---:|---:|
| 30,000 | heuristic | 10,000 | 76.4% [75.6–77.2] | 4,577 / 2,539 / 525 | 1,556 / 369 / 434 | 1.123 | +0.763 |
| 30,000 | pubeval | 10,000 | 54.2% [53.2–55.2] | 3,789 / 1,460 / 170 | 2,689 / 892 / 1,000 | 0.722 | -0.025 |
| 30,000 | random | 10,000 | 99.7% [99.6–99.8] | 780 / 3,201 / 5,990 | 27 / 2 / 0 | 2.515 | +2.512 |
| 30,000 | td-g010000 | 10,000 | 57.3% [56.3–58.3] | 3,148 / 1,763 / 820 | 2,154 / 904 / 1,211 | 0.913 | +0.154 |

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
