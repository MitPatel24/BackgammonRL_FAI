# Results: h80_lam0.3_a0.1_s42

*Generated 2026-11-16 13:07 from the CSV/JSON files in this folder (rebuilt after every test; don't edit by hand).*

## Settings

| Hidden units | λ (lambda) | α (learning rate) | Starting weights | Training seed | Weights |
|---|---|---|---|---|---|
| 80 | 0.3 | 0.1 | ± 0.1 | 42 | 16001 |

Code version: git `2a2e75e+uncommitted-changes`, started 2026-11-12T15:46:56.

## Training

Trained by self-play for **130,000 games** in 2.54 h of computing (about 14.2 games per second; 31.9 min of pauses, such as the computer sleeping, are not counted). The speed depends on what else the computer was doing, so compare times between runs only roughly.
Checkpoints saved at: 0, 5,000, 10,000, 15,000, 20,000, 25,000, 30,000, 35,000, 40,000, 45,000, 50,000, 55,000, 60,000, 65,000, 70,000, 75,000, 80,000, 85,000, 90,000, 95,000, 100,000, 105,000, 110,000, 115,000, 120,000, 125,000, 130,000 games.
Average |TD error| in the last logged games: 0.0483 (a diagnostic: it shows learning is active, not how strong the agent is). Figure: `train/td_error.png`.

## Learning curve

Every checkpoint was tested with the network frozen: 1,000 games against each opponent, test seed 2026, first move alternating. Figure: `test/learning_curve.png`.

- **vs random:** 75.1% after 0 games → 99.8% after 130,000 games (best 100.0% at 30,000).
- **vs heuristic:** 0.4% after 0 games → 82.3% after 130,000 games (best 82.3% at 130,000).
- **vs pubeval:** 0.6% after 0 games → 60.0% after 130,000 games (best 61.5% at 95,000).

| Games trained | Opponent | Win rate (95% CI) | Won single / gammon / backgammon | Lost single / gammon / backgammon | Net points per game |
|---:|---|---:|---:|---:|---:|
| 0 | heuristic | 0.4% [0.2–1.0] | 3 / 1 / 0 | 61 / 138 / 797 | -2.723 |
| 0 | pubeval | 0.6% [0.3–1.3] | 6 / 0 / 0 | 64 / 114 / 816 | -2.734 |
| 0 | random | 75.1% [72.3–77.7] | 125 / 264 / 362 | 71 / 42 / 136 | +1.176 |
| 5,000 | heuristic | 64.2% [61.2–67.1] | 384 / 226 / 32 | 265 / 76 / 17 | +0.464 |
| 5,000 | pubeval | 38.0% [35.0–41.0] | 264 / 107 / 9 | 349 / 203 / 68 | -0.454 |
| 5,000 | random | 99.7% [99.1–99.9] | 53 / 269 / 675 | 2 / 1 / 0 | +2.612 |
| 10,000 | heuristic | 66.0% [63.0–68.9] | 357 / 240 / 63 | 231 / 79 / 30 | +0.547 |
| 10,000 | pubeval | 41.3% [38.3–44.4] | 262 / 132 / 19 | 311 / 193 / 83 | -0.363 |
| 10,000 | random | 99.7% [99.1–99.9] | 28 / 245 / 724 | 3 / 0 / 0 | +2.687 |
| 15,000 | heuristic | 72.0% [69.1–74.7] | 413 / 262 / 45 | 195 / 60 / 25 | +0.682 |
| 15,000 | pubeval | 48.2% [45.1–51.3] | 347 / 122 / 13 | 313 / 146 / 59 | -0.152 |
| 15,000 | random | 99.7% [99.1–99.9] | 55 / 281 / 661 | 3 / 0 / 0 | +2.597 |
| 20,000 | heuristic | 75.2% [72.4–77.8] | 442 / 257 / 53 | 166 / 48 / 34 | +0.751 |
| 20,000 | pubeval | 51.0% [47.9–54.1] | 393 / 97 / 20 | 283 / 144 / 63 | -0.113 |
| 20,000 | random | 99.7% [99.1–99.9] | 74 / 316 / 607 | 3 / 0 / 0 | +2.524 |
| 25,000 | heuristic | 77.6% [74.9–80.1] | 427 / 290 / 59 | 138 / 58 / 28 | +0.846 |
| 25,000 | pubeval | 53.9% [50.8–57.0] | 357 / 162 / 20 | 283 / 97 / 81 | +0.021 |
| 25,000 | random | 99.8% [99.3–100.0] | 56 / 273 / 669 | 2 / 0 / 0 | +2.607 |
| 30,000 | heuristic | 79.2% [76.6–81.6] | 433 / 299 / 60 | 123 / 55 / 30 | +0.888 |
| 30,000 | pubeval | 55.0% [51.9–58.1] | 381 / 149 / 20 | 259 / 106 / 85 | +0.013 |
| 30,000 | random | 100.0% [99.6–100.0] | 79 / 326 / 595 | 0 / 0 / 0 | +2.516 |
| 35,000 | heuristic | 75.1% [72.3–77.7] | 408 / 296 / 47 | 153 / 60 / 36 | +0.760 |
| 35,000 | pubeval | 53.2% [50.1–56.3] | 374 / 139 / 19 | 251 / 138 / 79 | -0.055 |
| 35,000 | random | 100.0% [99.6–100.0] | 71 / 340 / 589 | 0 / 0 / 0 | +2.518 |
| 40,000 | heuristic | 81.6% [79.1–83.9] | 463 / 315 / 38 | 111 / 38 / 35 | +0.915 |
| 40,000 | pubeval | 58.2% [55.1–61.2] | 400 / 171 / 11 | 260 / 82 / 76 | +0.123 |
| 40,000 | random | 99.8% [99.3–100.0] | 82 / 322 / 594 | 2 / 0 / 0 | +2.506 |
| 45,000 | heuristic | 78.5% [75.8–80.9] | 461 / 268 / 56 | 133 / 47 / 35 | +0.833 |
| 45,000 | pubeval | 56.7% [53.6–59.7] | 418 / 126 / 23 | 247 / 103 / 83 | +0.037 |
| 45,000 | random | 99.5% [98.8–99.8] | 111 / 333 / 551 | 5 / 0 / 0 | +2.425 |
| 50,000 | heuristic | 76.1% [73.4–78.6] | 475 / 249 / 37 | 165 / 45 / 29 | +0.742 |
| 50,000 | pubeval | 52.9% [49.8–56.0] | 395 / 120 / 14 | 266 / 123 / 82 | -0.081 |
| 50,000 | random | 99.4% [98.7–99.7] | 99 / 354 / 541 | 6 / 0 / 0 | +2.424 |
| 55,000 | heuristic | 79.3% [76.7–81.7] | 499 / 245 / 49 | 115 / 51 / 41 | +0.796 |
| 55,000 | pubeval | 59.2% [56.1–62.2] | 457 / 119 / 16 | 248 / 75 / 85 | +0.090 |
| 55,000 | random | 99.9% [99.4–100.0] | 97 / 370 / 532 | 1 / 0 / 0 | +2.432 |
| 60,000 | heuristic | 73.9% [71.1–76.5] | 456 / 241 / 42 | 168 / 44 / 49 | +0.661 |
| 60,000 | pubeval | 47.2% [44.1–50.3] | 360 / 106 / 6 | 299 / 111 / 118 | -0.285 |
| 60,000 | random | 99.7% [99.1–99.9] | 158 / 386 / 453 | 1 / 1 / 1 | +2.283 |
| 65,000 | heuristic | 77.3% [74.6–79.8] | 499 / 242 / 32 | 145 / 43 / 39 | +0.731 |
| 65,000 | pubeval | 55.9% [52.8–59.0] | 416 / 131 / 12 | 277 / 75 / 89 | +0.020 |
| 65,000 | random | 99.4% [98.7–99.7] | 105 / 350 / 539 | 6 / 0 / 0 | +2.416 |
| 70,000 | heuristic | 79.2% [76.6–81.6] | 486 / 261 / 45 | 125 / 37 / 46 | +0.806 |
| 70,000 | pubeval | 56.9% [53.8–59.9] | 419 / 133 / 17 | 237 / 82 / 112 | -0.001 |
| 70,000 | random | 99.9% [99.4–100.0] | 95 / 343 / 561 | 1 / 0 / 0 | +2.463 |
| 75,000 | heuristic | 79.0% [76.4–81.4] | 489 / 273 / 28 | 111 / 43 / 56 | +0.754 |
| 75,000 | pubeval | 55.3% [52.2–58.4] | 430 / 114 / 9 | 246 / 82 / 119 | -0.082 |
| 75,000 | random | 99.9% [99.4–100.0] | 104 / 352 / 543 | 1 / 0 / 0 | +2.436 |
| 80,000 | heuristic | 82.0% [79.5–84.3] | 486 / 276 / 58 | 130 / 26 / 24 | +0.958 |
| 80,000 | pubeval | 57.1% [54.0–60.1] | 415 / 138 / 18 | 247 / 83 / 99 | +0.035 |
| 80,000 | random | 99.6% [99.0–99.8] | 89 / 342 / 565 | 4 / 0 / 0 | +2.464 |
| 85,000 | heuristic | 80.2% [77.6–82.5] | 468 / 284 / 50 | 129 / 26 / 43 | +0.876 |
| 85,000 | pubeval | 60.9% [57.8–63.9] | 439 / 151 / 19 | 219 / 67 / 105 | +0.130 |
| 85,000 | random | 99.8% [99.3–100.0] | 113 / 336 / 549 | 2 / 0 / 0 | +2.430 |
| 90,000 | heuristic | 81.6% [79.1–83.9] | 511 / 262 / 43 | 116 / 23 / 45 | +0.867 |
| 90,000 | pubeval | 60.4% [57.3–63.4] | 454 / 135 / 15 | 221 / 65 / 110 | +0.088 |
| 90,000 | random | 99.8% [99.3–100.0] | 100 / 354 / 544 | 2 / 0 / 0 | +2.438 |
| 95,000 | heuristic | 79.9% [77.3–82.3] | 462 / 284 / 53 | 128 / 39 / 34 | +0.881 |
| 95,000 | pubeval | 61.5% [58.5–64.5] | 439 / 162 / 14 | 206 / 69 / 110 | +0.131 |
| 95,000 | random | 99.8% [99.3–100.0] | 86 / 344 / 568 | 2 / 0 / 0 | +2.476 |
| 100,000 | heuristic | 80.8% [78.2–83.1] | 516 / 267 / 25 | 133 / 32 / 27 | +0.847 |
| 100,000 | pubeval | 58.2% [55.1–61.2] | 446 / 116 / 20 | 259 / 73 / 86 | +0.075 |
| 100,000 | random | 99.7% [99.1–99.9] | 96 / 344 / 557 | 3 / 0 / 0 | +2.452 |
| 105,000 | heuristic | 80.5% [77.9–82.8] | 460 / 295 / 50 | 139 / 28 / 28 | +0.921 |
| 105,000 | pubeval | 60.2% [57.1–63.2] | 397 / 188 / 17 | 237 / 82 / 79 | +0.186 |
| 105,000 | random | 99.7% [99.1–99.9] | 73 / 318 / 606 | 3 / 0 / 0 | +2.524 |
| 110,000 | heuristic | 80.1% [77.5–82.5] | 496 / 262 / 43 | 136 / 32 / 31 | +0.856 |
| 110,000 | pubeval | 60.3% [57.2–63.3] | 468 / 123 / 12 | 221 / 84 / 92 | +0.085 |
| 110,000 | random | 99.7% [99.1–99.9] | 104 / 341 / 552 | 3 / 0 / 0 | +2.439 |
| 115,000 | heuristic | 78.7% [76.0–81.1] | 456 / 295 / 36 | 135 / 33 / 45 | +0.818 |
| 115,000 | pubeval | 58.1% [55.0–61.1] | 437 / 128 / 16 | 242 / 65 / 112 | +0.033 |
| 115,000 | random | 99.4% [98.7–99.7] | 91 / 342 / 561 | 6 / 0 / 0 | +2.452 |
| 120,000 | heuristic | 80.2% [77.6–82.5] | 489 / 272 / 41 | 124 / 27 / 47 | +0.837 |
| 120,000 | pubeval | 59.9% [56.8–62.9] | 438 / 152 / 9 | 240 / 70 / 91 | +0.116 |
| 120,000 | random | 99.9% [99.4–100.0] | 64 / 335 / 600 | 1 / 0 / 0 | +2.533 |
| 125,000 | heuristic | 79.7% [77.1–82.1] | 492 / 267 / 38 | 121 / 31 / 51 | +0.804 |
| 125,000 | pubeval | 57.4% [54.3–60.4] | 441 / 119 / 14 | 247 / 67 / 112 | +0.004 |
| 125,000 | random | 99.8% [99.3–100.0] | 119 / 330 / 549 | 2 / 0 / 0 | +2.424 |
| 130,000 | heuristic | 82.3% [79.8–84.5] | 533 / 250 / 40 | 106 / 21 / 50 | +0.855 |
| 130,000 | pubeval | 60.0% [56.9–63.0] | 473 / 114 / 13 | 222 / 77 / 101 | +0.061 |
| 130,000 | random | 99.8% [99.3–100.0] | 115 / 389 / 494 | 2 / 0 / 0 | +2.373 |

## Final tests

**vs heuristic** (test seed 2026): Out of 10,000 games, the agent (after 30,000 training games) won 7,851 (78.5%, 95% CI 77.7–79.3%): 4,382 single, 2,889 gammon, 580 backgammon. It lost 2,149: 1,305 single, 515 gammon, 329 backgammon. Net result: +0.858 points per game.

**vs pubeval** (test seed 2026): Out of 10,000 games, the agent (after 30,000 training games) won 5,571 (55.7%, 95% CI 54.7–56.7%): 3,923 single, 1,460 gammon, 188 backgammon. It lost 4,429: 2,570 single, 1,124 gammon, 735 backgammon. Net result: +0.038 points per game.

**vs random** (test seed 2026): Out of 10,000 games, the agent (after 30,000 training games) won 9,978 (99.8%, 95% CI 99.7–99.9%): 765 single, 3,120 gammon, 6,093 backgammon. It lost 22: 22 single, 0 gammon, 0 backgammon. Net result: +2.526 points per game.

**vs td-g010000** (test seed 2026): Out of 10,000 games, the agent (after 30,000 training games) won 6,343 (63.4%, 95% CI 62.5–64.4%): 3,424 single, 2,003 gammon, 916 backgammon. It lost 3,657: 1,705 single, 1,043 gammon, 909 backgammon. Net result: +0.366 points per game.

**vs heuristic** (test seed 2026): Out of 10,000 games, the agent (after 100,000 training games) won 8,123 (81.2%, 95% CI 80.5–82.0%): 5,107 single, 2,605 gammon, 411 backgammon. It lost 1,877: 1,214 single, 347 gammon, 316 backgammon. Net result: +0.869 points per game.

**vs pubeval** (test seed 2026): Out of 10,000 games, the agent (after 100,000 training games) won 5,891 (58.9%, 95% CI 57.9–59.9%): 4,425 single, 1,297 gammon, 169 backgammon. It lost 4,109: 2,514 single, 785 gammon, 810 backgammon. Net result: +0.101 points per game.

**vs random** (test seed 2026): Out of 10,000 games, the agent (after 100,000 training games) won 9,979 (99.8%, 95% CI 99.7–99.9%): 927 single, 3,449 gammon, 5,603 backgammon. It lost 21: 20 single, 1 gammon, 0 backgammon. Net result: +2.461 points per game.

**vs td-g010000** (test seed 2026): Out of 10,000 games, the agent (after 100,000 training games) won 6,778 (67.8%, 95% CI 66.9–68.7%): 4,031 single, 1,957 gammon, 790 backgammon. It lost 3,222: 1,542 single, 723 gammon, 957 backgammon. Net result: +0.446 points per game.

**vs td-g030000** (test seed 2026): Out of 10,000 games, the agent (after 100,000 training games) won 5,382 (53.8%, 95% CI 52.8–54.8%): 3,446 single, 1,215 gammon, 721 backgammon. It lost 4,618: 2,752 single, 884 gammon, 982 backgammon. Net result: +0.057 points per game.

**vs td-h80_lam0_a0.1_s42-g100000** (test seed 2026): Out of 10,000 games, the agent (after 100,000 training games) won 5,130 (51.3%, 95% CI 50.3–52.3%): 3,304 single, 913 gammon, 913 backgammon. It lost 4,870: 2,965 single, 996 gammon, 909 backgammon. Net result: +0.018 points per game.

**vs heuristic** (test seed 2026): Out of 10,000 games, the agent (after 130,000 training games) won 7,979 (79.8%, 95% CI 79.0–80.6%): 5,118 single, 2,491 gammon, 370 backgammon. It lost 2,021: 1,187 single, 304 gammon, 530 backgammon. Net result: +0.782 points per game.

**vs pubeval** (test seed 2026): Out of 10,000 games, the agent (after 130,000 training games) won 5,670 (56.7%, 95% CI 55.7–57.7%): 4,402 single, 1,161 gammon, 107 backgammon. It lost 4,330: 2,392 single, 826 gammon, 1,112 backgammon. Net result: -0.034 points per game.

**vs random** (test seed 2026): Out of 10,000 games, the agent (after 130,000 training games) won 9,974 (99.7%, 95% CI 99.6–99.8%): 1,200 single, 3,702 gammon, 5,072 backgammon. It lost 26: 23 single, 2 gammon, 1 backgammon. Net result: +2.379 points per game.

**vs td-g100000** (test seed 2026): Out of 10,000 games, the agent (after 130,000 training games) won 4,729 (47.3%, 95% CI 46.3–48.3%): 3,128 single, 891 gammon, 710 backgammon. It lost 5,271: 3,066 single, 957 gammon, 1,248 backgammon. Net result: -0.168 points per game.

| Games trained | Opponent | Test games | Win rate (95% CI) | Won S / G / B | Lost S / G / B | Points per game | Net points per game |
|---:|---|---:|---:|---:|---:|---:|---:|
| 30,000 | heuristic | 10,000 | 78.5% [77.7–79.3] | 4,382 / 2,889 / 580 | 1,305 / 515 / 329 | 1.190 | +0.858 |
| 30,000 | pubeval | 10,000 | 55.7% [54.7–56.7] | 3,923 / 1,460 / 188 | 2,570 / 1,124 / 735 | 0.741 | +0.038 |
| 30,000 | random | 10,000 | 99.8% [99.7–99.9] | 765 / 3,120 / 6,093 | 22 / 0 / 0 | 2.528 | +2.526 |
| 30,000 | td-g010000 | 10,000 | 63.4% [62.5–64.4] | 3,424 / 2,003 / 916 | 1,705 / 1,043 / 909 | 1.018 | +0.366 |
| 100,000 | heuristic | 10,000 | 81.2% [80.5–82.0] | 5,107 / 2,605 / 411 | 1,214 / 347 / 316 | 1.155 | +0.869 |
| 100,000 | pubeval | 10,000 | 58.9% [57.9–59.9] | 4,425 / 1,297 / 169 | 2,514 / 785 / 810 | 0.753 | +0.101 |
| 100,000 | random | 10,000 | 99.8% [99.7–99.9] | 927 / 3,449 / 5,603 | 20 / 1 / 0 | 2.463 | +2.461 |
| 100,000 | td-g010000 | 10,000 | 67.8% [66.9–68.7] | 4,031 / 1,957 / 790 | 1,542 / 723 / 957 | 1.032 | +0.446 |
| 100,000 | td-g030000 | 10,000 | 53.8% [52.8–54.8] | 3,446 / 1,215 / 721 | 2,752 / 884 / 982 | 0.804 | +0.057 |
| 100,000 | td-h80_lam0_a0.1_s42-g100000 | 10,000 | 51.3% [50.3–52.3] | 3,304 / 913 / 913 | 2,965 / 996 / 909 | 0.787 | +0.018 |
| 130,000 | heuristic | 10,000 | 79.8% [79.0–80.6] | 5,118 / 2,491 / 370 | 1,187 / 304 / 530 | 1.121 | +0.782 |
| 130,000 | pubeval | 10,000 | 56.7% [55.7–57.7] | 4,402 / 1,161 / 107 | 2,392 / 826 / 1,112 | 0.705 | -0.034 |
| 130,000 | random | 10,000 | 99.7% [99.6–99.8] | 1,200 / 3,702 / 5,072 | 23 / 2 / 1 | 2.382 | +2.379 |
| 130,000 | td-g100000 | 10,000 | 47.3% [46.3–48.3] | 3,128 / 891 / 710 | 3,066 / 957 / 1,248 | 0.704 | -0.168 |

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
