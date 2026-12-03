# Results: h80_lam0.3_a0.03_s42_from-h80_lam0.3_a0.1_s42-g100000

*Generated 2026-11-16 13:08 from the CSV/JSON files in this folder (rebuilt after every test; don't edit by hand).*

## Settings

| Hidden units | λ (lambda) | α (learning rate) | Starting weights | Training seed | Weights |
|---|---|---|---|---|---|
| 80 | 0.3 | 0.03 | ± 0.1 | 42 | 16001 |

Code version: git `2a2e75e+uncommitted-changes`, started 2026-11-16T12:06:25.

**Started from another run:** the network of `h80_lam0.3_a0.1_s42` after 100,000 training games, with the same dice that run would have rolled next, and α 0.1 → 0.03, λ 0.3 → 0.3. Its game counts continue from 100,000.

## Training

Trained by self-play for **30,000 games** (games 100,000 → 130,000) in 34.7 min of computing (about 14.4 games per second). The speed depends on what else the computer was doing, so compare times between runs only roughly.
Checkpoints saved at: 100,000, 105,000, 110,000, 115,000, 120,000, 125,000, 130,000 games.
Average |TD error| in the last logged games: 0.0549 (a diagnostic: it shows learning is active, not how strong the agent is). Figure: `train/td_error.png`.

## Learning curve

Every checkpoint was tested with the network frozen: 1,000 games against each opponent, test seed 2026, first move alternating. Figure: `test/learning_curve.png`.

- **vs random:** 99.7% after 100,000 games → 99.8% after 130,000 games (best 100.0% at 125,000).
- **vs heuristic:** 80.8% after 100,000 games → 82.8% after 130,000 games (best 82.8% at 130,000).
- **vs pubeval:** 58.2% after 100,000 games → 58.3% after 130,000 games (best 61.3% at 120,000).

| Games trained | Opponent | Win rate (95% CI) | Won single / gammon / backgammon | Lost single / gammon / backgammon | Net points per game |
|---:|---|---:|---:|---:|---:|
| 100,000 | heuristic | 80.8% [78.2–83.1] | 516 / 267 / 25 | 133 / 32 / 27 | +0.847 |
| 100,000 | pubeval | 58.2% [55.1–61.2] | 446 / 116 / 20 | 259 / 73 / 86 | +0.075 |
| 100,000 | random | 99.7% [99.1–99.9] | 96 / 344 / 557 | 3 / 0 / 0 | +2.452 |
| 105,000 | heuristic | 80.7% [78.1–83.0] | 509 / 248 / 50 | 114 / 26 / 53 | +0.830 |
| 105,000 | pubeval | 58.7% [55.6–61.7] | 435 / 136 / 16 | 237 / 72 / 104 | +0.062 |
| 105,000 | random | 99.5% [98.8–99.8] | 107 / 355 / 533 | 5 / 0 / 0 | +2.411 |
| 110,000 | heuristic | 81.4% [78.9–83.7] | 511 / 264 / 39 | 120 / 33 / 33 | +0.871 |
| 110,000 | pubeval | 57.0% [53.9–60.0] | 426 / 127 / 17 | 251 / 66 / 113 | +0.009 |
| 110,000 | random | 99.9% [99.4–100.0] | 124 / 349 / 526 | 1 / 0 / 0 | +2.399 |
| 115,000 | heuristic | 81.1% [78.6–83.4] | 500 / 273 / 38 | 117 / 37 / 35 | +0.864 |
| 115,000 | pubeval | 59.4% [56.3–62.4] | 435 / 150 / 9 | 236 / 79 / 91 | +0.095 |
| 115,000 | random | 99.8% [99.3–100.0] | 103 / 363 / 532 | 2 / 0 / 0 | +2.423 |
| 120,000 | heuristic | 81.9% [79.4–84.2] | 493 / 274 / 52 | 119 / 27 / 35 | +0.919 |
| 120,000 | pubeval | 61.3% [58.2–64.3] | 463 / 135 / 15 | 216 / 82 / 89 | +0.131 |
| 120,000 | random | 99.7% [99.1–99.9] | 94 / 340 / 563 | 3 / 0 / 0 | +2.460 |
| 125,000 | heuristic | 81.6% [79.1–83.9] | 502 / 282 / 32 | 118 / 23 / 43 | +0.869 |
| 125,000 | pubeval | 58.6% [55.5–61.6] | 457 / 119 / 10 | 227 / 74 / 113 | +0.011 |
| 125,000 | random | 100.0% [99.6–100.0] | 134 / 359 / 507 | 0 / 0 / 0 | +2.373 |
| 130,000 | heuristic | 82.8% [80.3–85.0] | 495 / 287 / 46 | 105 / 26 / 41 | +0.927 |
| 130,000 | pubeval | 58.3% [55.2–61.3] | 445 / 123 / 15 | 225 / 67 / 125 | +0.002 |
| 130,000 | random | 99.8% [99.3–100.0] | 96 / 351 / 551 | 2 / 0 / 0 | +2.449 |

## Final tests

**vs heuristic** (test seed 2026): Out of 10,000 games, the agent (after 130,000 training games) won 8,112 (81.1%, 95% CI 80.3–81.9%): 4,867 single, 2,733 gammon, 512 backgammon. It lost 1,888: 1,098 single, 290 gammon, 500 backgammon. Net result: +0.869 points per game.

**vs pubeval** (test seed 2026): Out of 10,000 games, the agent (after 130,000 training games) won 6,045 (60.5%, 95% CI 59.5–61.4%): 4,476 single, 1,420 gammon, 149 backgammon. It lost 3,955: 2,183 single, 671 gammon, 1,101 backgammon. Net result: +0.093 points per game.

**vs random** (test seed 2026): Out of 10,000 games, the agent (after 130,000 training games) won 9,983 (99.8%, 95% CI 99.7–99.9%): 888 single, 3,509 gammon, 5,586 backgammon. It lost 17: 15 single, 1 gammon, 1 backgammon. Net result: +2.464 points per game.

**vs td-h80_lam0.3_a0.1_s42-g100000** (test seed 2026): Out of 10,000 games, the agent (after 130,000 training games) won 5,155 (51.5%, 95% CI 50.6–52.5%): 3,160 single, 975 gammon, 1,020 backgammon. It lost 4,845: 2,837 single, 763 gammon, 1,245 backgammon. Net result: +0.007 points per game.

**vs td-h80_lam0.3_a0.1_s42-g130000** (test seed 2026): Out of 10,000 games, the agent (after 130,000 training games) won 5,278 (52.8%, 95% CI 51.8–53.8%): 2,987 single, 944 gammon, 1,347 backgammon. It lost 4,722: 2,777 single, 835 gammon, 1,110 backgammon. Net result: +0.114 points per game.

| Games trained | Opponent | Test games | Win rate (95% CI) | Won S / G / B | Lost S / G / B | Points per game | Net points per game |
|---:|---|---:|---:|---:|---:|---:|---:|
| 130,000 | heuristic | 10,000 | 81.1% [80.3–81.9] | 4,867 / 2,733 / 512 | 1,098 / 290 / 500 | 1.187 | +0.869 |
| 130,000 | pubeval | 10,000 | 60.5% [59.5–61.4] | 4,476 / 1,420 / 149 | 2,183 / 671 / 1,101 | 0.776 | +0.093 |
| 130,000 | random | 10,000 | 99.8% [99.7–99.9] | 888 / 3,509 / 5,586 | 15 / 1 / 1 | 2.466 | +2.464 |
| 130,000 | td-h80_lam0.3_a0.1_s42-g100000 | 10,000 | 51.5% [50.6–52.5] | 3,160 / 975 / 1,020 | 2,837 / 763 / 1,245 | 0.817 | +0.007 |
| 130,000 | td-h80_lam0.3_a0.1_s42-g130000 | 10,000 | 52.8% [51.8–53.8] | 2,987 / 944 / 1,347 | 2,777 / 835 / 1,110 | 0.892 | +0.114 |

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
