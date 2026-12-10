# Comparison of runs after 130,000 training games

*Generated 2026-11-16 13:08 from each run's final tests at this checkpoint where it has them, otherwise from its learning curve (`test/learning_curve.csv`); the Test games column says how many games each number is based on. Runs included: h80_lam0.3_a0.03_s42_from-h80_lam0.3_a0.1_s42-g100000, h80_lam0.3_a0.1_s42.*

Every run was tested with its network frozen, the same test seed and the first move alternating. The brackets show the range test luck allows (95% confidence); runs that differ only in their training seed show how much luck in training matters.

| Run | Hidden | λ | α | Seed | Test games | vs random | vs heuristic | vs pubeval | Net points vs heuristic | Net points vs pubeval | vs pubeval: won S / G / B | lost S / G / B | Training time |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| h80_lam0.3_a0.03_s42_from-h80_lam0.3_a0.1_s42-g100000 | 80 | 0.3 | 0.03 | 42 | 10,000 | 99.8% [99.7–99.9] | 81.1% [80.3–81.9] | 60.5% [59.5–61.4] | +0.869 | +0.093 | 4,476 / 1,420 / 149 | 2,183 / 671 / 1,101 | 34.7 min |
| h80_lam0.3_a0.1_s42 | 80 | 0.3 | 0.1 | 42 | 10,000 | 99.7% [99.6–99.8] | 79.8% [79.0–80.6] | 56.7% [55.7–57.7] | +0.782 | -0.034 | 4,402 / 1,161 / 107 | 2,392 / 826 / 1,112 | 2.54 h |

**Best run at 130,000 games:** h80_lam0.3_a0.03_s42_from-h80_lam0.3_a0.1_s42-g100000 (60.5% vs pubeval, +0.093 net points per game; ranked by win rate vs pubeval, then net points).

Clearly behind the best: h80_lam0.3_a0.1_s42.

S / G / B = single / gammon / backgammon. Brackets: 95% confidence interval (Wilson score interval). Training time: computing time without pauses (such as the computer sleeping); it depends on what else the computer was doing, so compare it only roughly.

Runs named `..._from-<run>-gNNNNNN` started from that run's network after NNNNNN training games (same dice, new setting); their training time counts only their own games.

## Figures

- `learning_curves_all_runs.png`: win rate vs training games, every run
