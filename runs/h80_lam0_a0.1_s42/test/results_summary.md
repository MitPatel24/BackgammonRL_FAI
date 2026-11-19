# Results: h80_lam0_a0.1_s42

*Generated 2026-11-16 14:49 from the CSV/JSON files in this folder (rebuilt after every test; don't edit by hand).*

## Settings

| Hidden units | λ (lambda) | α (learning rate) | Starting weights | Training seed | Weights |
|---|---|---|---|---|---|
| 80 | 0.0 | 0.1 | ± 0.1 | 42 | 16001 |

Code version: git `2a2e75e+uncommitted-changes`, started 2026-11-12T11:35:32.

## Training

Trained by self-play for **30,000 games** in 44.7 min of computing (about 11.2 games per second; 2.37 h of pauses, such as the computer sleeping, are not counted). The speed depends on what else the computer was doing, so compare times between runs only roughly.
Checkpoints saved at:  games.
Average |TD error| in the last logged games: 0.0503 (a diagnostic: it shows learning is active, not how strong the agent is). Figure: `train/td_error.png`.

## Learning curve

Every checkpoint was tested with the network frozen: 1,000 games against each opponent, test seed 2026, first move alternating. Figure: `test/learning_curve.png`.

- **vs random:** 75.1% after 0 games → 99.7% after 30,000 games (best 99.8% at 20,000).
- **vs heuristic:** 0.4% after 0 games → 78.2% after 30,000 games (best 78.2% at 30,000).
- **vs pubeval:** 0.6% after 0 games → 57.1% after 30,000 games (best 57.1% at 30,000).

| Games trained | Opponent | Win rate (95% CI) | Won single / gammon / backgammon | Lost single / gammon / backgammon | Net points per game |
|---:|---|---:|---:|---:|---:|
| 0 | heuristic | 0.4% [0.2–1.0] | 3 / 1 / 0 | 61 / 138 / 797 | -2.723 |
| 0 | pubeval | 0.6% [0.3–1.3] | 6 / 0 / 0 | 64 / 114 / 816 | -2.734 |
| 0 | random | 75.1% [72.3–77.7] | 125 / 264 / 362 | 71 / 42 / 136 | +1.176 |
| 5,000 | heuristic | 62.9% [59.9–65.8] | 463 / 153 / 13 | 317 / 44 / 10 | +0.373 |
| 5,000 | pubeval | 34.9% [32.0–37.9] | 282 / 62 / 5 | 416 / 183 / 52 | -0.517 |
| 5,000 | random | 99.5% [98.8–99.8] | 74 / 285 / 636 | 5 / 0 / 0 | +2.547 |
| 10,000 | heuristic | 66.1% [63.1–69.0] | 429 / 205 / 27 | 262 / 59 / 18 | +0.486 |
| 10,000 | pubeval | 39.3% [36.3–42.4] | 297 / 88 / 8 | 382 / 162 / 63 | -0.398 |
| 10,000 | random | 99.3% [98.6–99.7] | 57 / 270 / 666 | 7 / 0 / 0 | +2.588 |
| 15,000 | heuristic | 70.2% [67.3–73.0] | 429 / 228 / 45 | 207 / 71 / 20 | +0.611 |
| 15,000 | pubeval | 46.5% [43.4–49.6] | 300 / 152 / 13 | 314 / 161 / 60 | -0.173 |
| 15,000 | random | 99.6% [99.0–99.8] | 50 / 250 / 696 | 4 / 0 / 0 | +2.634 |
| 20,000 | heuristic | 71.4% [68.5–74.1] | 393 / 274 / 47 | 180 / 85 / 21 | +0.669 |
| 20,000 | pubeval | 50.7% [47.6–53.8] | 350 / 144 / 13 | 288 / 155 / 50 | -0.071 |
| 20,000 | random | 99.8% [99.3–100.0] | 62 / 265 / 671 | 2 / 0 / 0 | +2.603 |
| 25,000 | heuristic | 72.6% [69.8–75.3] | 442 / 241 / 43 | 195 / 60 / 19 | +0.681 |
| 25,000 | pubeval | 51.5% [48.4–54.6] | 372 / 123 / 20 | 304 / 147 / 34 | -0.022 |
| 25,000 | random | 99.8% [99.3–100.0] | 87 / 346 / 565 | 2 / 0 / 0 | +2.472 |
| 30,000 | heuristic | 78.2% [75.5–80.7] | 449 / 278 / 55 | 139 / 57 / 22 | +0.851 |
| 30,000 | pubeval | 57.1% [54.0–60.1] | 407 / 147 / 17 | 253 / 124 / 52 | +0.095 |
| 30,000 | random | 99.7% [99.1–99.9] | 66 / 306 / 625 | 3 / 0 / 0 | +2.550 |

## Final tests

**vs heuristic** (test seed 2026): Out of 10,000 games, the agent (after 30,000 training games) won 7,637 (76.4%, 95% CI 75.5–77.2%): 4,421 single, 2,702 gammon, 514 backgammon. It lost 2,363: 1,515 single, 585 gammon, 263 backgammon. Net result: +0.789 points per game.

**vs pubeval** (test seed 2026): Out of 10,000 games, the agent (after 30,000 training games) won 5,538 (55.4%, 95% CI 54.4–56.4%): 3,955 single, 1,421 gammon, 162 backgammon. It lost 4,462: 2,710 single, 1,229 gammon, 523 backgammon. Net result: +0.055 points per game.

**vs random** (test seed 2026): Out of 10,000 games, the agent (after 30,000 training games) won 9,968 (99.7%, 95% CI 99.5–99.8%): 719 single, 3,018 gammon, 6,231 backgammon. It lost 32: 30 single, 2 gammon, 0 backgammon. Net result: +2.541 points per game.

**vs td-g010000** (test seed 2026): Out of 10,000 games, the agent (after 30,000 training games) won 6,589 (65.9%, 95% CI 65.0–66.8%): 4,192 single, 1,761 gammon, 636 backgammon. It lost 3,411: 2,268 single, 773 gammon, 370 backgammon. Net result: +0.470 points per game.

| Games trained | Opponent | Test games | Win rate (95% CI) | Won S / G / B | Lost S / G / B | Points per game | Net points per game |
|---:|---|---:|---:|---:|---:|---:|---:|
| 30,000 | heuristic | 10,000 | 76.4% [75.5–77.2] | 4,421 / 2,702 / 514 | 1,515 / 585 / 263 | 1.137 | +0.789 |
| 30,000 | pubeval | 10,000 | 55.4% [54.4–56.4] | 3,955 / 1,421 / 162 | 2,710 / 1,229 / 523 | 0.728 | +0.055 |
| 30,000 | random | 10,000 | 99.7% [99.5–99.8] | 719 / 3,018 / 6,231 | 30 / 2 / 0 | 2.545 | +2.541 |
| 30,000 | td-g010000 | 10,000 | 65.9% [65.0–66.8] | 4,192 / 1,761 / 636 | 2,268 / 773 / 370 | 0.962 | +0.470 |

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
