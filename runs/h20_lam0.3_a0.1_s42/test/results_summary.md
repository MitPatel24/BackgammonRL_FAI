# Results: h20_lam0.3_a0.1_s42

*Generated 2026-12-01 02:22 from the CSV/JSON files in this folder (rebuilt after every test; don't edit by hand).*

## Settings

| Hidden units | λ (lambda) | α (learning rate) | Starting weights | Training seed | Weights |
|---|---|---|---|---|---|
| 20 | 0.3 | 0.1 | ± 0.1 | 42 | 4001 |

Code version: git `2a2e75e+uncommitted-changes`, started 2026-11-30T22:51:56.

## Training

Trained by self-play for **100,000 games** in 2.79 h of computing (about 9.9 games per second). The speed depends on what else the computer was doing, so compare times between runs only roughly.
Checkpoints saved at: 0, 5,000, 10,000, 15,000, 20,000, 25,000, 30,000, 35,000, 40,000, 45,000, 50,000, 55,000, 60,000, 65,000, 70,000, 75,000, 80,000, 85,000, 90,000, 95,000, 100,000 games.
Average |TD error| in the last logged games: 0.0558 (a diagnostic: it shows learning is active, not how strong the agent is). Figure: `train/td_error.png`.

## Learning curve

Every checkpoint was tested with the network frozen: 1,000 games against each opponent, test seed 2026, first move alternating. Figure: `test/learning_curve.png`.

- **vs random:** 60.7% after 0 games → 99.8% after 100,000 games (best 100.0% at 15,000).
- **vs heuristic:** 2.0% after 0 games → 80.2% after 100,000 games (best 80.6% at 85,000).
- **vs pubeval:** 1.1% after 0 games → 57.9% after 100,000 games (best 58.6% at 95,000).

| Games trained | Opponent | Win rate (95% CI) | Won single / gammon / backgammon | Lost single / gammon / backgammon | Net points per game |
|---:|---|---:|---:|---:|---:|
| 0 | heuristic | 2.0% [1.3–3.1] | 17 / 3 / 0 | 167 / 377 / 436 | -2.206 |
| 0 | pubeval | 1.1% [0.6–2.0] | 10 / 1 / 0 | 134 / 366 / 489 | -2.321 |
| 0 | random | 60.7% [57.6–63.7] | 181 / 210 / 216 | 162 / 99 / 132 | +0.493 |
| 5,000 | heuristic | 65.1% [62.1–68.0] | 372 / 225 / 54 | 233 / 74 / 42 | +0.477 |
| 5,000 | pubeval | 38.4% [35.4–41.4] | 255 / 115 / 14 | 366 / 144 / 106 | -0.445 |
| 5,000 | random | 99.8% [99.3–100.0] | 25 / 186 / 787 | 2 / 0 / 0 | +2.756 |
| 10,000 | heuristic | 67.0% [64.0–69.8] | 350 / 277 / 43 | 227 / 67 / 36 | +0.564 |
| 10,000 | pubeval | 45.7% [42.6–48.8] | 320 / 123 / 14 | 347 / 139 / 57 | -0.188 |
| 10,000 | random | 99.9% [99.4–100.0] | 36 / 215 / 748 | 1 / 0 / 0 | +2.709 |
| 15,000 | heuristic | 58.1% [55.0–61.1] | 391 / 159 / 31 | 301 / 90 / 28 | +0.237 |
| 15,000 | pubeval | 36.9% [34.0–39.9] | 312 / 51 / 6 | 415 / 174 / 42 | -0.457 |
| 15,000 | random | 100.0% [99.6–100.0] | 121 / 324 / 555 | 0 / 0 / 0 | +2.434 |
| 20,000 | heuristic | 75.5% [72.7–78.1] | 427 / 274 / 54 | 160 / 55 / 30 | +0.777 |
| 20,000 | pubeval | 53.0% [49.9–56.1] | 358 / 151 / 21 | 305 / 100 / 65 | +0.023 |
| 20,000 | random | 99.8% [99.3–100.0] | 59 / 296 / 643 | 2 / 0 / 0 | +2.578 |
| 25,000 | heuristic | 77.0% [74.3–79.5] | 436 / 290 / 44 | 142 / 43 / 45 | +0.785 |
| 25,000 | pubeval | 54.2% [51.1–57.3] | 379 / 143 / 20 | 256 / 106 / 96 | -0.031 |
| 25,000 | random | 99.7% [99.1–99.9] | 71 / 289 / 637 | 3 / 0 / 0 | +2.557 |
| 30,000 | heuristic | 74.4% [71.6–77.0] | 454 / 241 / 49 | 141 / 60 / 55 | +0.657 |
| 30,000 | pubeval | 51.8% [48.7–54.9] | 386 / 120 / 12 | 272 / 122 / 88 | -0.118 |
| 30,000 | random | 99.8% [99.3–100.0] | 77 / 342 / 579 | 2 / 0 / 0 | +2.496 |
| 35,000 | heuristic | 77.4% [74.7–79.9] | 457 / 274 / 43 | 138 / 63 / 25 | +0.795 |
| 35,000 | pubeval | 57.4% [54.3–60.4] | 396 / 156 / 22 | 249 / 113 / 64 | +0.107 |
| 35,000 | random | 99.8% [99.3–100.0] | 66 / 316 / 616 | 2 / 0 / 0 | +2.544 |
| 40,000 | heuristic | 79.1% [76.5–81.5] | 453 / 289 / 49 | 127 / 62 / 20 | +0.867 |
| 40,000 | pubeval | 53.0% [49.9–56.1] | 392 / 124 / 14 | 282 / 113 / 75 | -0.051 |
| 40,000 | random | 99.7% [99.1–99.9] | 89 / 337 / 571 | 3 / 0 / 0 | +2.473 |
| 45,000 | heuristic | 76.0% [73.3–78.5] | 446 / 259 / 55 | 141 / 59 / 40 | +0.750 |
| 45,000 | pubeval | 51.7% [48.6–54.8] | 376 / 126 / 15 | 274 / 105 / 104 | -0.123 |
| 45,000 | random | 99.9% [99.4–100.0] | 88 / 359 / 552 | 1 / 0 / 0 | +2.461 |
| 50,000 | heuristic | 77.7% [75.0–80.2] | 471 / 272 / 34 | 141 / 53 / 29 | +0.783 |
| 50,000 | pubeval | 56.2% [53.1–59.2] | 432 / 118 / 12 | 255 / 108 / 75 | +0.008 |
| 50,000 | random | 99.7% [99.1–99.9] | 89 / 341 / 567 | 3 / 0 / 0 | +2.469 |
| 55,000 | heuristic | 80.2% [77.6–82.5] | 504 / 260 / 38 | 124 / 48 / 26 | +0.840 |
| 55,000 | pubeval | 54.2% [51.1–57.3] | 426 / 98 / 18 | 257 / 109 / 92 | -0.075 |
| 55,000 | random | 99.8% [99.3–100.0] | 113 / 349 / 536 | 1 / 0 / 1 | +2.415 |
| 60,000 | heuristic | 78.9% [76.3–81.3] | 483 / 255 / 51 | 136 / 40 / 35 | +0.825 |
| 60,000 | pubeval | 54.2% [51.1–57.3] | 382 / 144 / 16 | 241 / 108 / 109 | -0.066 |
| 60,000 | random | 99.8% [99.3–100.0] | 64 / 313 / 621 | 2 / 0 / 0 | +2.551 |
| 65,000 | heuristic | 78.6% [75.9–81.0] | 513 / 237 / 36 | 147 / 30 / 37 | +0.777 |
| 65,000 | pubeval | 51.9% [48.8–55.0] | 416 / 97 / 6 | 326 / 74 / 81 | -0.089 |
| 65,000 | random | 99.7% [99.1–99.9] | 107 / 399 / 491 | 3 / 0 / 0 | +2.375 |
| 70,000 | heuristic | 77.8% [75.1–80.3] | 489 / 247 / 42 | 126 / 54 / 42 | +0.749 |
| 70,000 | pubeval | 57.9% [54.8–60.9] | 441 / 128 / 10 | 250 / 109 / 62 | +0.073 |
| 70,000 | random | 99.6% [99.0–99.8] | 122 / 351 / 523 | 4 / 0 / 0 | +2.389 |
| 75,000 | heuristic | 79.6% [77.0–82.0] | 526 / 236 / 34 | 133 / 42 / 29 | +0.796 |
| 75,000 | pubeval | 54.4% [51.3–57.5] | 433 / 104 / 7 | 274 / 112 / 70 | -0.046 |
| 75,000 | random | 99.4% [98.7–99.7] | 126 / 385 / 483 | 6 / 0 / 0 | +2.339 |
| 80,000 | heuristic | 79.5% [76.9–81.9] | 492 / 248 / 55 | 124 / 35 / 46 | +0.821 |
| 80,000 | pubeval | 53.5% [50.4–56.6] | 394 / 134 / 7 | 268 / 113 / 84 | -0.063 |
| 80,000 | random | 99.7% [99.1–99.9] | 102 / 353 / 542 | 3 / 0 / 0 | +2.431 |
| 85,000 | heuristic | 80.6% [78.0–82.9] | 511 / 246 / 49 | 133 / 35 / 26 | +0.869 |
| 85,000 | pubeval | 57.6% [54.5–60.6] | 425 / 138 / 13 | 245 / 102 / 77 | +0.060 |
| 85,000 | random | 99.5% [98.8–99.8] | 110 / 367 / 518 | 5 / 0 / 0 | +2.393 |
| 90,000 | heuristic | 78.8% [76.2–81.2] | 481 / 259 / 48 | 129 / 40 / 43 | +0.805 |
| 90,000 | pubeval | 56.5% [53.4–59.5] | 421 / 131 / 13 | 243 / 73 / 119 | -0.024 |
| 90,000 | random | 99.9% [99.4–100.0] | 91 / 346 / 562 | 1 / 0 / 0 | +2.468 |
| 95,000 | heuristic | 78.8% [76.2–81.2] | 498 / 238 / 52 | 137 / 38 / 37 | +0.806 |
| 95,000 | pubeval | 58.6% [55.5–61.6] | 435 / 140 / 11 | 236 / 89 / 89 | +0.067 |
| 95,000 | random | 99.8% [99.3–100.0] | 97 / 335 / 566 | 2 / 0 / 0 | +2.463 |
| 100,000 | heuristic | 80.2% [77.6–82.5] | 496 / 254 / 52 | 147 / 25 / 26 | +0.885 |
| 100,000 | pubeval | 57.9% [54.8–60.9] | 438 / 123 / 18 | 266 / 77 / 78 | +0.084 |
| 100,000 | random | 99.8% [99.3–100.0] | 105 / 351 / 542 | 2 / 0 / 0 | +2.431 |

## Final tests

**vs heuristic** (test seed 2026): Out of 10,000 games, the agent (after 100,000 training games) won 7,972 (79.7%, 95% CI 78.9–80.5%): 4,991 single, 2,551 gammon, 430 backgammon. It lost 2,028: 1,352 single, 360 gammon, 316 backgammon. Net result: +0.836 points per game.

**vs pubeval** (test seed 2026): Out of 10,000 games, the agent (after 100,000 training games) won 5,725 (57.2%, 95% CI 56.3–58.2%): 4,235 single, 1,332 gammon, 158 backgammon. It lost 4,275: 2,721 single, 811 gammon, 743 backgammon. Net result: +0.080 points per game.

**vs random** (test seed 2026): Out of 10,000 games, the agent (after 100,000 training games) won 9,989 (99.9%, 95% CI 99.8–99.9%): 1,037 single, 3,372 gammon, 5,580 backgammon. It lost 11: 11 single, 0 gammon, 0 backgammon. Net result: +2.451 points per game.

**vs td-g010000** (test seed 2026): Out of 10,000 games, the agent (after 100,000 training games) won 6,494 (64.9%, 95% CI 64.0–65.9%): 4,200 single, 1,615 gammon, 679 backgammon. It lost 3,506: 2,159 single, 583 gammon, 764 backgammon. Net result: +0.385 points per game.

| Games trained | Opponent | Test games | Win rate (95% CI) | Won S / G / B | Lost S / G / B | Points per game | Net points per game |
|---:|---|---:|---:|---:|---:|---:|---:|
| 100,000 | heuristic | 10,000 | 79.7% [78.9–80.5] | 4,991 / 2,551 / 430 | 1,352 / 360 / 316 | 1.138 | +0.836 |
| 100,000 | pubeval | 10,000 | 57.2% [56.3–58.2] | 4,235 / 1,332 / 158 | 2,721 / 811 / 743 | 0.737 | +0.080 |
| 100,000 | random | 10,000 | 99.9% [99.8–99.9] | 1,037 / 3,372 / 5,580 | 11 / 0 / 0 | 2.452 | +2.451 |
| 100,000 | td-g010000 | 10,000 | 64.9% [64.0–65.9] | 4,200 / 1,615 / 679 | 2,159 / 583 / 764 | 0.947 | +0.385 |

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
