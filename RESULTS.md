# Phase 2 results

Four configurations of our TD(λ) self-play agent: a baseline plus three changes (hidden units 40/80 ×
λ 0/0.7). Each trained for 30,000 self-play games (α = 0.1, starting weights ±0.1, seed 42), then
tested with the network frozen: **10,000 games against each opponent**, test seed 2026, first move
alternating. Brackets: 95% confidence interval (Wilson). All files are in [`runs/`](runs/).

| Run | Hidden | λ | vs random | vs heuristic | vs pubeval | Net points vs pubeval | Details |
|---|---|---|---|---|---|---|---|
| **A** (baseline) | 40 | 0.7 | 99.7% | 76.4% [75.6–77.2] | 54.2% [53.2–55.2] | −0.025 | [summary](runs/h40_lam0.7_a0.1_s42/test/results_summary.md) |
| **B** | 80 | 0.7 | 99.7% | 73.4% [72.5–74.3] | 50.0% [49.0–50.9] | −0.153 | [summary](runs/h80_lam0.7_a0.1_s42/test/results_summary.md) |
| **C** | 40 | 0 | 99.9% | 76.7% [75.9–77.5] | 54.3% [53.3–55.3] | +0.026 | [summary](runs/h40_lam0_a0.1_s42/test/results_summary.md) |
| **D** | 80 | 0 | 99.7% | 76.4% [75.5–77.2] | **55.4%** [54.4–56.4] | **+0.055** | [summary](runs/h80_lam0_a0.1_s42/test/results_summary.md) |

- **The agent learns by itself:** from no knowledge but the rules, every configuration beats random
  ~99.7% and our hand-written heuristic ~73–77%. A, C and D also beat pubeval, Tesauro's published
  benchmark player (intervals above 50%).
- **A vs C (λ at 40 hidden):** no difference, so λ matters little for the small network.
- **A vs B (hidden units at λ 0.7):** the bigger network did worse and stopped improving: with long
  traces its weight updates get too large.
- **D (80 hidden, λ 0):** the best of the four, and still improving at 30,000 games.
- **Next:** tune λ between 0 and 0.7 at 80 hidden units, train longer, tune the learning rate.

Full comparison table: [runs/comparison/at_030000_games/comparison_table.md](runs/comparison/at_030000_games/comparison_table.md)

## Learning curves (1,000 test games per point)

![Learning curves of all four runs](runs/comparison/at_030000_games/learning_curves_all_runs.png)

## Hidden units × λ

![Win rate vs pubeval for hidden units x lambda](runs/comparison/at_030000_games/heatmap_hidden_vs_lambda.png)

## Wins and losses by type (single / gammon / backgammon)

| A (40, λ 0.7) | B (80, λ 0.7) |
|---|---|
| ![A](runs/h40_lam0.7_a0.1_s42/test/win_types_g030000.png) | ![B](runs/h80_lam0.7_a0.1_s42/test/win_types_g030000.png) |
| **C (40, λ 0)** | **D (80, λ 0)** |
| ![C](runs/h40_lam0_a0.1_s42/test/win_types_g030000.png) | ![D](runs/h80_lam0_a0.1_s42/test/win_types_g030000.png) |

## Per run

Each run folder has: `config.json` (settings), `train/train_log.csv` + `td_error.png` (training),
`test/learning_curve.csv/.png`, `test/final_g030000_vs_<opponent>_10000games.json` (every count),
`test/win_types_g030000.png`, `test/weights_heatmap_g030000.png` (what the hidden units look at),
and `test/results_summary.md` (everything in words).

The trained networks themselves are in [`models/`](models/) and can be played in the GUI
(see [TA_CHECK2.md](TA_CHECK2.md)).
