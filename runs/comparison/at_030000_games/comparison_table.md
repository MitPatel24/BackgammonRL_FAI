# Comparison of runs after 30,000 training games

*Generated 2026-11-16 14:49 from each run's final tests at this checkpoint where it has them, otherwise from its learning curve (`test/learning_curve.csv`); the Test games column says how many games each number is based on. Runs included: h40_lam0.7_a0.1_s42, h40_lam0_a0.1_s42, h80_lam0.7_a0.1_s42, h80_lam0_a0.1_s42.*

Every run was tested with its network frozen, the same test seed and the first move alternating. The brackets show the range test luck allows (95% confidence); runs that differ only in their training seed show how much luck in training matters.

| Run | Hidden | λ | α | Seed | Test games | vs random | vs heuristic | vs pubeval | Net points vs heuristic | Net points vs pubeval | vs pubeval: won S / G / B | lost S / G / B | Training time |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| h40_lam0.7_a0.1_s42 | 40 | 0.7 | 0.1 | 42 | 10,000 | 99.7% [99.6–99.8] | 76.4% [75.6–77.2] | 54.2% [53.2–55.2] | +0.763 | -0.025 | 3,789 / 1,460 / 170 | 2,689 / 892 / 1,000 | 50.6 min |
| h40_lam0_a0.1_s42 | 40 | 0.0 | 0.1 | 42 | 10,000 | 99.9% [99.8–99.9] | 76.7% [75.9–77.5] | 54.3% [53.3–55.3] | +0.792 | +0.026 | 3,769 / 1,462 / 197 | 2,823 / 1,044 / 705 | 52.4 min |
| h80_lam0.7_a0.1_s42 | 80 | 0.7 | 0.1 | 42 | 10,000 | 99.7% [99.6–99.8] | 73.4% [72.5–74.3] | 50.0% [49.0–50.9] | +0.655 | -0.153 | 3,721 / 1,155 / 119 | 2,944 / 1,209 / 852 | 43.1 min |
| h80_lam0_a0.1_s42 | 80 | 0.0 | 0.1 | 42 | 10,000 | 99.7% [99.5–99.8] | 76.4% [75.5–77.2] | 55.4% [54.4–56.4] | +0.789 | +0.055 | 3,955 / 1,421 / 162 | 2,710 / 1,229 / 523 | 44.7 min |

**Best run at 30,000 games:** h80_lam0_a0.1_s42 (55.4% vs pubeval, +0.055 net points per game; ranked by win rate vs pubeval, then net points).

Not clearly different from the best (the gap is within test luck; two-proportion z-test at 95%): h40_lam0.7_a0.1_s42, h40_lam0_a0.1_s42.

Clearly behind the best: h80_lam0.7_a0.1_s42.

S / G / B = single / gammon / backgammon. Brackets: 95% confidence interval (Wilson score interval). Training time: computing time without pauses (such as the computer sleeping); it depends on what else the computer was doing, so compare it only roughly.

## Figures

- `learning_curves_all_runs.png`: win rate vs training games, every run
- `heatmap_hidden_vs_lambda.png`: hidden units × λ, win rate vs pubeval (mean over training seeds; the colour scale is centred on 50%)
