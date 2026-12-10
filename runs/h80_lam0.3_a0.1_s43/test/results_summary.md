# Results: h80_lam0.3_a0.1_s43

*Generated 2026-11-12 22:11 from the CSV/JSON files in this folder (rebuilt after every test; don't edit by hand).*

## Settings

| Hidden units | λ (lambda) | α (learning rate) | Starting weights | Training seed | Weights |
|---|---|---|---|---|---|
| 80 | 0.3 | 0.1 | ± 0.1 | 43 | 16001 |

Code version: git `2a2e75e+uncommitted-changes`, started 2026-11-12T21:15:27.

## Training

Trained by self-play for **30,000 games** in 41.3 min of computing (about 12.1 games per second). The speed depends on what else the computer was doing, so compare times between runs only roughly.
Checkpoints saved at: 0, 5,000, 10,000, 15,000, 20,000, 25,000, 30,000 games.
Average |TD error| in the last logged games: 0.0522 (a diagnostic: it shows learning is active, not how strong the agent is). Figure: `train/td_error.png`.

## Learning curve

Every checkpoint was tested with the network frozen: 1,000 games against each opponent, test seed 2026, first move alternating. Figure: `test/learning_curve.png`.

- **vs random:** 71.4% after 0 games → 99.8% after 30,000 games (best 99.9% at 15,000).
- **vs heuristic:** 0.7% after 0 games → 73.9% after 30,000 games (best 77.8% at 25,000).
- **vs pubeval:** 0.9% after 0 games → 56.0% after 30,000 games (best 56.0% at 30,000).

| Games trained | Opponent | Win rate (95% CI) | Won single / gammon / backgammon | Lost single / gammon / backgammon | Net points per game |
|---:|---|---:|---:|---:|---:|
| 0 | heuristic | 0.7% [0.3–1.4] | 7 / 0 / 0 | 117 / 521 / 355 | -2.217 |
| 0 | pubeval | 0.9% [0.5–1.7] | 9 / 0 / 0 | 97 / 460 / 434 | -2.310 |
| 0 | random | 71.4% [68.5–74.1] | 184 / 303 / 227 | 109 / 95 / 82 | +0.926 |
| 5,000 | heuristic | 61.3% [58.2–64.3] | 385 / 194 / 34 | 269 / 88 / 30 | +0.340 |
| 5,000 | pubeval | 37.4% [34.4–40.4] | 271 / 94 / 9 | 371 / 189 / 66 | -0.461 |
| 5,000 | random | 99.4% [98.7–99.7] | 36 / 254 / 704 | 6 / 0 / 0 | +2.650 |
| 10,000 | heuristic | 70.4% [67.5–73.2] | 403 / 246 / 55 | 215 / 58 / 23 | +0.660 |
| 10,000 | pubeval | 44.7% [41.6–47.8] | 282 / 147 / 18 | 355 / 138 / 60 | -0.181 |
| 10,000 | random | 99.8% [99.3–100.0] | 40 / 226 / 732 | 2 / 0 / 0 | +2.686 |
| 15,000 | heuristic | 73.9% [71.1–76.5] | 392 / 291 / 56 | 162 / 71 / 28 | +0.754 |
| 15,000 | pubeval | 48.6% [45.5–51.7] | 326 / 141 / 19 | 297 / 160 / 57 | -0.123 |
| 15,000 | random | 99.9% [99.4–100.0] | 60 / 255 / 684 | 1 / 0 / 0 | +2.621 |
| 20,000 | heuristic | 71.4% [68.5–74.1] | 398 / 260 / 56 | 188 / 62 / 36 | +0.666 |
| 20,000 | pubeval | 50.6% [47.5–53.7] | 321 / 160 / 25 | 269 / 132 / 93 | -0.096 |
| 20,000 | random | 99.9% [99.4–100.0] | 44 / 277 / 678 | 1 / 0 / 0 | +2.631 |
| 25,000 | heuristic | 77.8% [75.1–80.3] | 427 / 277 / 74 | 143 / 44 / 35 | +0.867 |
| 25,000 | pubeval | 55.7% [52.6–58.8] | 379 / 160 / 18 | 254 / 102 / 87 | +0.034 |
| 25,000 | random | 99.9% [99.4–100.0] | 65 / 299 / 635 | 1 / 0 / 0 | +2.567 |
| 30,000 | heuristic | 73.9% [71.1–76.5] | 396 / 276 / 67 | 158 / 48 / 55 | +0.730 |
| 30,000 | pubeval | 56.0% [52.9–59.1] | 361 / 172 / 27 | 246 / 84 / 110 | +0.042 |
| 30,000 | random | 99.8% [99.3–100.0] | 64 / 287 / 647 | 2 / 0 / 0 | +2.577 |

## Final tests

**vs heuristic** (test seed 2026): Out of 10,000 games, the agent (after 30,000 training games) won 7,692 (76.9%, 95% CI 76.1–77.7%): 4,179 single, 2,897 gammon, 616 backgammon. It lost 2,308: 1,417 single, 451 gammon, 440 backgammon. Net result: +0.818 points per game.

**vs pubeval** (test seed 2026): Out of 10,000 games, the agent (after 30,000 training games) won 5,644 (56.4%, 95% CI 55.5–57.4%): 3,728 single, 1,695 gammon, 221 backgammon. It lost 4,356: 2,506 single, 897 gammon, 953 backgammon. Net result: +0.062 points per game.

**vs random** (test seed 2026): Out of 10,000 games, the agent (after 30,000 training games) won 9,987 (99.9%, 95% CI 99.8–99.9%): 629 single, 2,916 gammon, 6,442 backgammon. It lost 13: 13 single, 0 gammon, 0 backgammon. Net result: +2.577 points per game.

**vs td-g010000** (test seed 2026): Out of 10,000 games, the agent (after 30,000 training games) won 6,204 (62.0%, 95% CI 61.1–63.0%): 3,696 single, 1,723 gammon, 785 backgammon. It lost 3,796: 2,083 single, 758 gammon, 955 backgammon. Net result: +0.303 points per game.

| Games trained | Opponent | Test games | Win rate (95% CI) | Won S / G / B | Lost S / G / B | Points per game | Net points per game |
|---:|---|---:|---:|---:|---:|---:|---:|
| 30,000 | heuristic | 10,000 | 76.9% [76.1–77.7] | 4,179 / 2,897 / 616 | 1,417 / 451 / 440 | 1.182 | +0.818 |
| 30,000 | pubeval | 10,000 | 56.4% [55.5–57.4] | 3,728 / 1,695 / 221 | 2,506 / 897 / 953 | 0.778 | +0.062 |
| 30,000 | random | 10,000 | 99.9% [99.8–99.9] | 629 / 2,916 / 6,442 | 13 / 0 / 0 | 2.579 | +2.577 |
| 30,000 | td-g010000 | 10,000 | 62.0% [61.1–63.0] | 3,696 / 1,723 / 785 | 2,083 / 758 / 955 | 0.950 | +0.303 |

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
