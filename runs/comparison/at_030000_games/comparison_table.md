# Comparison of runs after 30,000 training games

*Generated 2026-11-12 22:46 from each run's final tests at this checkpoint where it has them, otherwise from its learning curve (`test/learning_curve.csv`); the Test games column says how many games each number is based on. Runs included: h40_lam0.7_a0.1_s42, h40_lam0_a0.1_s42, h80_lam0.2_a0.1_s42, h80_lam0.3_a0.1_s42, h80_lam0.3_a0.1_s43, h80_lam0.4_a0.1_s42, h80_lam0.5_a0.1_s42, h80_lam0.7_a0.1_s42, h80_lam0_a0.1_s42, h80_lam0_a0.1_s43.*

Every run was tested with its network frozen, the same test seed and the first move alternating. The brackets show the range test luck allows (95% confidence); runs that differ only in their training seed show how much luck in training matters.

| Run | Hidden | λ | α | Seed | Test games | vs random | vs heuristic | vs pubeval | Net points vs heuristic | Net points vs pubeval | vs pubeval: won S / G / B | lost S / G / B | Training time |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| h40_lam0.7_a0.1_s42 | 40 | 0.7 | 0.1 | 42 | 10,000 | 99.7% [99.6–99.8] | 76.4% [75.6–77.2] | 54.2% [53.2–55.2] | +0.763 | -0.025 | 3,789 / 1,460 / 170 | 2,689 / 892 / 1,000 | 50.6 min |
| h40_lam0_a0.1_s42 | 40 | 0.0 | 0.1 | 42 | 10,000 | 99.9% [99.8–99.9] | 76.7% [75.9–77.5] | 54.3% [53.3–55.3] | +0.792 | +0.026 | 3,769 / 1,462 / 197 | 2,823 / 1,044 / 705 | 52.4 min |
| h80_lam0.2_a0.1_s42 | 80 | 0.2 | 0.1 | 42 | 10,000 | 99.8% [99.7–99.9] | 76.6% [75.8–77.4] | 54.0% [53.0–55.0] | +0.816 | -0.015 | 3,744 / 1,478 / 177 | 2,736 / 952 / 913 | 41.8 min |
| h80_lam0.3_a0.1_s42 | 80 | 0.3 | 0.1 | 42 | 10,000 | 99.8% [99.7–99.9] | 78.5% [77.7–79.3] | 55.7% [54.7–56.7] | +0.858 | +0.038 | 3,923 / 1,460 / 188 | 2,570 / 1,124 / 735 | 38.8 min |
| h80_lam0.3_a0.1_s43 | 80 | 0.3 | 0.1 | 43 | 10,000 | 99.9% [99.8–99.9] | 76.9% [76.1–77.7] | 56.4% [55.5–57.4] | +0.818 | +0.062 | 3,728 / 1,695 / 221 | 2,506 / 897 / 953 | 41.3 min |
| h80_lam0.4_a0.1_s42 | 80 | 0.4 | 0.1 | 42 | 10,000 | 99.8% [99.7–99.9] | 76.7% [75.8–77.5] | 54.5% [53.5–55.4] | +0.783 | -0.006 | 3,835 / 1,421 / 190 | 2,674 / 1,005 / 875 | 42.3 min |
| h80_lam0.5_a0.1_s42 | 80 | 0.5 | 0.1 | 42 | 10,000 | 99.7% [99.5–99.8] | 75.5% [74.6–76.3] | 53.5% [52.5–54.4] | +0.720 | -0.037 | 3,791 / 1,391 / 165 | 2,750 / 1,017 / 886 | 39.8 min |
| h80_lam0.7_a0.1_s42 | 80 | 0.7 | 0.1 | 42 | 10,000 | 99.7% [99.6–99.8] | 73.4% [72.5–74.3] | 50.0% [49.0–50.9] | +0.655 | -0.153 | 3,721 / 1,155 / 119 | 2,944 / 1,209 / 852 | 43.1 min |
| h80_lam0_a0.1_s42 | 80 | 0.0 | 0.1 | 42 | 10,000 | 99.7% [99.5–99.8] | 76.4% [75.5–77.2] | 55.4% [54.4–56.4] | +0.789 | +0.055 | 3,955 / 1,421 / 162 | 2,710 / 1,229 / 523 | 44.7 min |
| h80_lam0_a0.1_s43 | 80 | 0.0 | 0.1 | 43 | 10,000 | 99.7% [99.6–99.8] | 75.3% [74.5–76.2] | 54.1% [53.1–55.1] | +0.791 | +0.028 | 3,552 / 1,632 / 228 | 2,627 / 1,289 / 672 | 38.8 min |

### Same settings, different training seeds

| Hidden | λ | α | Seeds | vs pubeval: mean win rate (± std) | Net points vs pubeval (± std) |
|---:|---:|---:|---:|---:|---:|
| 40 | 0.0 | 0.1 | 1 | 54.3% ± 0.0 | +0.026 ± 0.000 |
| 40 | 0.7 | 0.1 | 1 | 54.2% ± 0.0 | -0.025 ± 0.000 |
| 80 | 0.0 | 0.1 | 2 | 54.8% ± 0.9 | +0.041 ± 0.019 |
| 80 | 0.2 | 0.1 | 1 | 54.0% ± 0.0 | -0.015 ± 0.000 |
| 80 | 0.3 | 0.1 | 2 | 56.1% ± 0.5 | +0.050 ± 0.017 |
| 80 | 0.4 | 0.1 | 1 | 54.5% ± 0.0 | -0.006 ± 0.000 |
| 80 | 0.5 | 0.1 | 1 | 53.5% ± 0.0 | -0.037 ± 0.000 |
| 80 | 0.7 | 0.1 | 1 | 50.0% ± 0.0 | -0.153 ± 0.000 |

**Best run at 30,000 games:** h80_lam0.3_a0.1_s43 (56.4% vs pubeval, +0.062 net points per game; ranked by win rate vs pubeval, then net points).

Not clearly different from the best (the gap is within test luck; two-proportion z-test at 95%): h80_lam0.3_a0.1_s42, h80_lam0_a0.1_s42.

Clearly behind the best: h40_lam0.7_a0.1_s42, h40_lam0_a0.1_s42, h80_lam0.2_a0.1_s42, h80_lam0.4_a0.1_s42, h80_lam0.5_a0.1_s42, h80_lam0.7_a0.1_s42, h80_lam0_a0.1_s43.

S / G / B = single / gammon / backgammon. Brackets: 95% confidence interval (Wilson score interval). Training time: computing time without pauses (such as the computer sleeping); it depends on what else the computer was doing, so compare it only roughly.

## Figures

- `learning_curves_all_runs.png`: win rate vs training games, the 8 best runs by win rate vs pubeval (the table has all 10)
- `heatmap_hidden_vs_lambda.png`: hidden units × λ, win rate vs pubeval (mean over training seeds; the colour scale is centred on 50%)
