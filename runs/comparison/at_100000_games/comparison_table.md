# Comparison of runs after 100,000 training games

*Generated 2026-12-01 21:51 from each run's final tests at this checkpoint where it has them, otherwise from its learning curve (`test/learning_curve.csv`); the Test games column says how many games each number is based on. Runs included: h20_lam0.3_a0.1_s42, h80_lam0.3_a0.1_s42, h80_lam0_a0.1_s42.*

Every run was tested with its network frozen, the same test seed and the first move alternating. The brackets show the range test luck allows (95% confidence); runs that differ only in their training seed show how much luck in training matters.

| Run | Hidden | λ | α | Seed | Test games | vs random | vs heuristic | vs pubeval | Net points vs heuristic | Net points vs pubeval | vs pubeval: won S / G / B | lost S / G / B | Training time |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| h20_lam0.3_a0.1_s42 | 20 | 0.3 | 0.1 | 42 | 10,000 | 99.9% [99.8–99.9] | 79.7% [78.9–80.5] | 57.2% [56.3–58.2] | +0.836 | +0.080 | 4,235 / 1,332 / 158 | 2,721 / 811 / 743 | 2.79 h |
| h80_lam0.3_a0.1_s42 | 80 | 0.3 | 0.1 | 42 | 10,000 | 99.8% [99.7–99.9] | 81.2% [80.5–82.0] | 58.9% [57.9–59.9] | +0.869 | +0.101 | 4,425 / 1,297 / 169 | 2,514 / 785 / 810 | 1.96 h |
| h80_lam0_a0.1_s42 | 80 | 0.0 | 0.1 | 42 | 10,000 | 99.6% [99.5–99.7] | 80.6% [79.8–81.4] | 57.9% [56.9–58.9] | +0.891 | +0.090 | 4,212 / 1,437 / 142 | 2,589 / 836 / 784 | 2.32 h |

**Best run at 100,000 games:** h80_lam0.3_a0.1_s42 (58.9% vs pubeval, +0.101 net points per game; ranked by win rate vs pubeval, then net points).

Not clearly different from the best (the gap is within test luck; two-proportion z-test at 95%): h80_lam0_a0.1_s42.

Clearly behind the best: h20_lam0.3_a0.1_s42.

S / G / B = single / gammon / backgammon. Brackets: 95% confidence interval (Wilson score interval). Training time: computing time without pauses (such as the computer sleeping); it depends on what else the computer was doing, so compare it only roughly.

## Figures

- `learning_curves_all_runs.png`: win rate vs training games, every run
- `heatmap_hidden_vs_lambda.png`: hidden units × λ, win rate vs pubeval (mean over training seeds; the colour scale is centred on 50%)
