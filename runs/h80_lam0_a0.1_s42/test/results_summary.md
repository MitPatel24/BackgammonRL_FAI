# Results: h80_lam0_a0.1_s42

*Generated 2026-11-12 21:08 from the CSV/JSON files in this folder (rebuilt after every test; don't edit by hand).*

## Settings

| Hidden units | λ (lambda) | α (learning rate) | Starting weights | Training seed | Weights |
|---|---|---|---|---|---|
| 80 | 0.0 | 0.1 | ± 0.1 | 42 | 16001 |

Code version: git `2a2e75e+uncommitted-changes`, started 2026-11-12T11:35:32.

## Training

Trained by self-play for **100,000 games** in 2.32 h of computing (about 12.0 games per second; 5.75 h of pauses, such as the computer sleeping, are not counted). The speed depends on what else the computer was doing, so compare times between runs only roughly.
Checkpoints saved at: 0, 5,000, 10,000, 15,000, 20,000, 25,000, 30,000, 35,000, 40,000, 45,000, 50,000, 55,000, 60,000, 65,000, 70,000, 75,000, 80,000, 85,000, 90,000, 95,000, 100,000 games.
Average |TD error| in the last logged games: 0.0530 (a diagnostic: it shows learning is active, not how strong the agent is). Figure: `train/td_error.png`.

## Learning curve

Every checkpoint was tested with the network frozen: 1,000 games against each opponent, test seed 2026, first move alternating. Figure: `test/learning_curve.png`.

- **vs random:** 75.1% after 0 games → 99.5% after 100,000 games (best 100.0% at 35,000).
- **vs heuristic:** 0.4% after 0 games → 78.6% after 100,000 games (best 82.0% at 80,000).
- **vs pubeval:** 0.6% after 0 games → 59.8% after 100,000 games (best 59.8% at 100,000).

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
| 35,000 | heuristic | 80.0% [77.4–82.4] | 475 / 273 / 52 | 124 / 49 / 27 | +0.874 |
| 35,000 | pubeval | 57.4% [54.3–60.4] | 419 / 135 / 20 | 229 / 115 / 82 | +0.044 |
| 35,000 | random | 100.0% [99.6–100.0] | 98 / 318 / 584 | 0 / 0 / 0 | +2.486 |
| 40,000 | heuristic | 76.6% [73.9–79.1] | 421 / 282 / 63 | 151 / 44 / 39 | +0.818 |
| 40,000 | pubeval | 55.7% [52.6–58.8] | 398 / 137 / 22 | 275 / 93 / 75 | +0.052 |
| 40,000 | random | 100.0% [99.6–100.0] | 77 / 324 / 599 | 0 / 0 / 0 | +2.522 |
| 45,000 | heuristic | 79.7% [77.1–82.1] | 462 / 286 / 49 | 143 / 30 / 30 | +0.888 |
| 45,000 | pubeval | 57.2% [54.1–60.2] | 406 / 148 / 18 | 269 / 77 / 82 | +0.087 |
| 45,000 | random | 99.9% [99.4–100.0] | 73 / 299 / 627 | 1 / 0 / 0 | +2.551 |
| 50,000 | heuristic | 79.0% [76.4–81.4] | 485 / 261 / 44 | 125 / 38 / 47 | +0.797 |
| 50,000 | pubeval | 57.4% [54.3–60.4] | 422 / 135 / 17 | 261 / 76 / 89 | +0.063 |
| 50,000 | random | 99.8% [99.3–100.0] | 82 / 346 / 570 | 2 / 0 / 0 | +2.482 |
| 55,000 | heuristic | 76.7% [74.0–79.2] | 476 / 258 / 33 | 155 / 46 / 32 | +0.748 |
| 55,000 | pubeval | 54.7% [51.6–57.8] | 427 / 108 / 12 | 267 / 103 / 83 | -0.043 |
| 55,000 | random | 99.8% [99.3–100.0] | 110 / 364 / 524 | 2 / 0 / 0 | +2.408 |
| 60,000 | heuristic | 81.2% [78.7–83.5] | 507 / 256 / 49 | 129 / 34 / 25 | +0.894 |
| 60,000 | pubeval | 58.7% [55.6–61.7] | 407 / 166 / 14 | 251 / 89 / 73 | +0.133 |
| 60,000 | random | 99.6% [99.0–99.8] | 81 / 326 / 589 | 4 / 0 / 0 | +2.496 |
| 65,000 | heuristic | 79.2% [76.6–81.6] | 486 / 249 / 57 | 116 / 53 / 39 | +0.816 |
| 65,000 | pubeval | 57.1% [54.0–60.1] | 426 / 127 / 18 | 255 / 100 / 74 | +0.057 |
| 65,000 | random | 99.8% [99.3–100.0] | 99 / 339 / 560 | 2 / 0 / 0 | +2.455 |
| 70,000 | heuristic | 80.5% [77.9–82.8] | 518 / 246 / 41 | 128 / 34 / 33 | +0.838 |
| 70,000 | pubeval | 58.8% [55.7–61.8] | 425 / 146 / 17 | 259 / 82 / 71 | +0.132 |
| 70,000 | random | 99.9% [99.4–100.0] | 91 / 365 / 543 | 1 / 0 / 0 | +2.449 |
| 75,000 | heuristic | 79.7% [77.1–82.1] | 497 / 256 / 44 | 134 / 40 / 29 | +0.840 |
| 75,000 | pubeval | 59.6% [56.5–62.6] | 442 / 130 / 24 | 248 / 87 / 69 | +0.145 |
| 75,000 | random | 99.8% [99.3–100.0] | 84 / 330 / 584 | 1 / 1 / 0 | +2.493 |
| 80,000 | heuristic | 82.0% [79.5–84.3] | 508 / 274 / 38 | 109 / 38 / 33 | +0.886 |
| 80,000 | pubeval | 59.2% [56.1–62.2] | 435 / 139 / 18 | 238 / 86 / 84 | +0.105 |
| 80,000 | random | 99.6% [99.0–99.8] | 101 / 345 / 550 | 4 / 0 / 0 | +2.437 |
| 85,000 | heuristic | 77.2% [74.5–79.7] | 469 / 264 / 39 | 133 / 55 / 40 | +0.751 |
| 85,000 | pubeval | 53.0% [49.9–56.1] | 395 / 127 / 8 | 277 / 86 / 107 | -0.097 |
| 85,000 | random | 99.5% [98.8–99.8] | 99 / 398 / 498 | 5 / 0 / 0 | +2.384 |
| 90,000 | heuristic | 80.7% [78.1–83.0] | 528 / 242 / 37 | 111 / 38 / 44 | +0.804 |
| 90,000 | pubeval | 52.9% [49.8–56.0] | 405 / 119 / 5 | 279 / 101 / 91 | -0.096 |
| 90,000 | random | 99.8% [99.3–100.0] | 125 / 380 / 493 | 2 / 0 / 0 | +2.362 |
| 95,000 | heuristic | 80.7% [78.1–83.0] | 471 / 292 / 44 | 114 / 43 / 36 | +0.879 |
| 95,000 | pubeval | 56.3% [53.2–59.3] | 389 / 154 / 20 | 266 / 78 / 93 | +0.056 |
| 95,000 | random | 99.7% [99.1–99.9] | 83 / 329 / 585 | 3 / 0 / 0 | +2.493 |
| 100,000 | heuristic | 78.6% [75.9–81.0] | 457 / 280 / 49 | 140 / 39 / 35 | +0.841 |
| 100,000 | pubeval | 59.8% [56.7–62.8] | 426 / 155 / 17 | 236 / 84 / 82 | +0.137 |
| 100,000 | random | 99.5% [98.8–99.8] | 84 / 315 / 596 | 5 / 0 / 0 | +2.497 |

## Final tests

**vs heuristic** (test seed 2026): Out of 10,000 games, the agent (after 30,000 training games) won 7,637 (76.4%, 95% CI 75.5–77.2%): 4,421 single, 2,702 gammon, 514 backgammon. It lost 2,363: 1,515 single, 585 gammon, 263 backgammon. Net result: +0.789 points per game.

**vs pubeval** (test seed 2026): Out of 10,000 games, the agent (after 30,000 training games) won 5,538 (55.4%, 95% CI 54.4–56.4%): 3,955 single, 1,421 gammon, 162 backgammon. It lost 4,462: 2,710 single, 1,229 gammon, 523 backgammon. Net result: +0.055 points per game.

**vs random** (test seed 2026): Out of 10,000 games, the agent (after 30,000 training games) won 9,968 (99.7%, 95% CI 99.5–99.8%): 719 single, 3,018 gammon, 6,231 backgammon. It lost 32: 30 single, 2 gammon, 0 backgammon. Net result: +2.541 points per game.

**vs td-g010000** (test seed 2026): Out of 10,000 games, the agent (after 30,000 training games) won 6,589 (65.9%, 95% CI 65.0–66.8%): 4,192 single, 1,761 gammon, 636 backgammon. It lost 3,411: 2,268 single, 773 gammon, 370 backgammon. Net result: +0.470 points per game.

**vs heuristic** (test seed 2026): Out of 10,000 games, the agent (after 100,000 training games) won 8,061 (80.6%, 95% CI 79.8–81.4%): 4,766 single, 2,795 gammon, 500 backgammon. It lost 1,939: 1,249 single, 373 gammon, 317 backgammon. Net result: +0.891 points per game.

**vs pubeval** (test seed 2026): Out of 10,000 games, the agent (after 100,000 training games) won 5,791 (57.9%, 95% CI 56.9–58.9%): 4,212 single, 1,437 gammon, 142 backgammon. It lost 4,209: 2,589 single, 836 gammon, 784 backgammon. Net result: +0.090 points per game.

**vs random** (test seed 2026): Out of 10,000 games, the agent (after 100,000 training games) won 9,964 (99.6%, 95% CI 99.5–99.7%): 796 single, 3,363 gammon, 5,805 backgammon. It lost 36: 36 single, 0 gammon, 0 backgammon. Net result: +2.490 points per game.

**vs td-g010000** (test seed 2026): Out of 10,000 games, the agent (after 100,000 training games) won 6,816 (68.2%, 95% CI 67.2–69.1%): 4,519 single, 1,714 gammon, 583 backgammon. It lost 3,184: 2,082 single, 561 gammon, 541 backgammon. Net result: +0.487 points per game.

**vs td-g030000** (test seed 2026): Out of 10,000 games, the agent (after 100,000 training games) won 5,477 (54.8%, 95% CI 53.8–55.7%): 3,376 single, 1,450 gammon, 651 backgammon. It lost 4,523: 2,755 single, 826 gammon, 942 backgammon. Net result: +0.100 points per game.

| Games trained | Opponent | Test games | Win rate (95% CI) | Won S / G / B | Lost S / G / B | Points per game | Net points per game |
|---:|---|---:|---:|---:|---:|---:|---:|
| 30,000 | heuristic | 10,000 | 76.4% [75.5–77.2] | 4,421 / 2,702 / 514 | 1,515 / 585 / 263 | 1.137 | +0.789 |
| 30,000 | pubeval | 10,000 | 55.4% [54.4–56.4] | 3,955 / 1,421 / 162 | 2,710 / 1,229 / 523 | 0.728 | +0.055 |
| 30,000 | random | 10,000 | 99.7% [99.5–99.8] | 719 / 3,018 / 6,231 | 30 / 2 / 0 | 2.545 | +2.541 |
| 30,000 | td-g010000 | 10,000 | 65.9% [65.0–66.8] | 4,192 / 1,761 / 636 | 2,268 / 773 / 370 | 0.962 | +0.470 |
| 100,000 | heuristic | 10,000 | 80.6% [79.8–81.4] | 4,766 / 2,795 / 500 | 1,249 / 373 / 317 | 1.186 | +0.891 |
| 100,000 | pubeval | 10,000 | 57.9% [56.9–58.9] | 4,212 / 1,437 / 142 | 2,589 / 836 / 784 | 0.751 | +0.090 |
| 100,000 | random | 10,000 | 99.6% [99.5–99.7] | 796 / 3,363 / 5,805 | 36 / 0 / 0 | 2.494 | +2.490 |
| 100,000 | td-g010000 | 10,000 | 68.2% [67.2–69.1] | 4,519 / 1,714 / 583 | 2,082 / 561 / 541 | 0.970 | +0.487 |
| 100,000 | td-g030000 | 10,000 | 54.8% [53.8–55.7] | 3,376 / 1,450 / 651 | 2,755 / 826 / 942 | 0.823 | +0.100 |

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
