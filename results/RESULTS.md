# Results

We trained 12 runs of our TD(λ) self-play agent and saved 15 networks:
- **Phase 2:** network size × λ.
- **Phase 3:**
  - λ between 0 and 0.7;
  - a second training seed;
  - longer training;
  - a lower learning rate late in training;
  - a 20-hidden-unit network matched with Pollack & Blair.

**How every network was tested:**
- The network is frozen during the test.
- It plays **10,000 games against each opponent** with test seed 2026, so every network gets the
  same dice. The first move alternates.
- Brackets give the 95% Wilson confidence interval.
- Net points count a gammon as 2 points and a backgammon as 3.
- A difference counts as real only if a two-proportion z-test gives |z| > 1.96.

The whole protocol is in [README.md](../README.md#how-we-evaluate).

## The best agent

**E130small** (`models/E130small_h80_lam0.3_a0.03_130k.pt`):
- Settings: 80 hidden units and λ 0.3. It was trained for 100,000 games at α 0.1, then 30,000
  more games at α 0.03.
- Against pubeval it wins **60.5% [59.5–61.4]**.
- Against our heuristic it wins **81.1% [80.3–81.9]**.
- Against random it wins **99.8%**.
- Net points against pubeval: **+0.093** per game.

## All 15 networks

| Network | What changed | Hidden | λ | α | Seed | Training games | vs random | vs heuristic | vs pubeval | Net points vs pubeval | Details |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| A | Phase 2 baseline | 40 | 0.7 | 0.1 | 42 | 30,000 | 99.7% | 76.4% [75.6–77.2] | 54.2% [53.2–55.2] | −0.025 | [summary](../runs/h40_lam0.7_a0.1_s42/test/results_summary.md) |
| B | | 80 | 0.7 | 0.1 | 42 | 30,000 | 99.7% | 73.4% [72.5–74.3] | 50.0% [49.0–50.9] | −0.153 | [summary](../runs/h80_lam0.7_a0.1_s42/test/results_summary.md) |
| C | | 40 | 0 | 0.1 | 42 | 30,000 | 99.9% | 76.7% [75.9–77.5] | 54.3% [53.3–55.3] | +0.026 | [summary](../runs/h40_lam0_a0.1_s42/test/results_summary.md) |
| D | Phase 2 best | 80 | 0 | 0.1 | 42 | 30,000 | 99.7% | 76.4% [75.5–77.2] | 55.4% [54.4–56.4] | +0.055 | [summary](../runs/h80_lam0_a0.1_s42/test/results_summary.md) |
| H | | 80 | 0.2 | 0.1 | 42 | 30,000 | 99.8% | 76.6% [75.8–77.4] | 54.0% [53.0–55.0] | −0.015 | [summary](../runs/h80_lam0.2_a0.1_s42/test/results_summary.md) |
| E | | 80 | 0.3 | 0.1 | 42 | 30,000 | 99.8% | 78.5% [77.7–79.3] | 55.7% [54.7–56.7] | +0.038 | [summary](../runs/h80_lam0.3_a0.1_s42/test/results_summary.md) |
| I | | 80 | 0.4 | 0.1 | 42 | 30,000 | 99.8% | 76.7% [75.8–77.5] | 54.5% [53.5–55.4] | −0.006 | [summary](../runs/h80_lam0.4_a0.1_s42/test/results_summary.md) |
| F | | 80 | 0.5 | 0.1 | 42 | 30,000 | 99.7% | 75.5% [74.6–76.3] | 53.5% [52.5–54.4] | −0.037 | [summary](../runs/h80_lam0.5_a0.1_s42/test/results_summary.md) |
| G | D, seed 43 | 80 | 0 | 0.1 | 43 | 30,000 | 99.7% | 75.3% [74.5–76.2] | 54.1% [53.1–55.1] | +0.028 | [summary](../runs/h80_lam0_a0.1_s43/test/results_summary.md) |
| E2 | E, seed 43 | 80 | 0.3 | 0.1 | 43 | 30,000 | 99.9% | 76.9% [76.1–77.7] | 56.4% [55.5–57.4] | +0.062 | [summary](../runs/h80_lam0.3_a0.1_s43/test/results_summary.md) |
| D100 | D trained longer | 80 | 0 | 0.1 | 42 | 100,000 | 99.6% | 80.6% [79.8–81.4] | 57.9% [56.9–58.9] | +0.090 | [summary](../runs/h80_lam0_a0.1_s42/test/results_summary.md) |
| E100 | E trained longer | 80 | 0.3 | 0.1 | 42 | 100,000 | 99.8% | 81.2% [80.5–82.0] | 58.9% [57.9–59.9] | +0.101 | [summary](../runs/h80_lam0.3_a0.1_s42/test/results_summary.md) |
| H20 | matched with Pollack & Blair | 20 | 0.3 | 0.1 | 42 | 100,000 | 99.9% | 79.7% [78.9–80.5] | 57.2% [56.3–58.2] | +0.080 | [summary](../runs/h20_lam0.3_a0.1_s42/test/results_summary.md) |
| E130same | E100 + 30,000 games, α 0.1 | 80 | 0.3 | 0.1 | 42 | 130,000 | 99.7% | 79.8% [79.0–80.6] | 56.7% [55.7–57.7] | −0.034 | [summary](../runs/h80_lam0.3_a0.1_s42/test/results_summary.md) |
| **E130small** | E100 + 30,000 games, **α 0.03** | 80 | 0.3 | 0.1 → 0.03 | 42 | 130,000 | 99.8% | **81.1%** [80.3–81.9] | **60.5%** [59.5–61.4] | +0.093 | [summary](../runs/h80_lam0.3_a0.03_s42_from-h80_lam0.3_a0.1_s42-g100000/test/results_summary.md) |

All networks start from weights drawn from ±0.1. The model files are in [`models/`](../models/README.md).
D, D100 and E, E100, E130same share a run folder, because the longer networks continue the same run.

**Ranking against pubeval:**

E130small > E100 > D100 > H20 > E130same > E2 > E > D > I > C > A > G > H > F > B

Neighbours in this ranking are often within test luck. Two examples:
- E100 and D100 are not clearly different (z = 1.4).
- E130small is clearly ahead of E100 (z = 2.2).

## What each experiment showed

### 1. Network size × λ (Phase 2, 30,000 games)

- **λ at 40 hidden units:** A (λ 0.7) and C (λ 0) are the same (54.2% and 54.3%, z = −0.1).
- **Size at λ 0.7:** the 80-unit network B did clearly worse than the 40-unit A (50.0% and 54.2%,
  z = 6.0), and its learning curve stopped rising. A likely reason: long traces make the updates of
  a larger network too big.
- **Size at λ 0:** D (80 units) was the best of the four at 55.4%, and still improving at 30,000
  games.

### 2. λ between 0 and 0.7 (80 hidden units, 30,000 games)

| λ | Seed 42 | Seed 43 | Mean over seeds |
|---:|---:|---:|---:|
| 0 | 55.4% (D) | 54.1% (G) | 54.8% |
| 0.2 | 54.0% (H) | | |
| **0.3** | **55.7% (E)** | **56.4% (E2)** | **56.1%** |
| 0.4 | 54.5% (I) | | |
| 0.5 | 53.5% (F) | | |
| 0.7 | 50.0% (B) | | |

- λ 0.3 is best. With seed 42 it is clearly ahead of λ 0.2 (z = 2.4), λ 0.5 (z = 3.2) and λ 0.7
  (z = 8.2), but not of λ 0 (z = 0.5) or λ 0.4 (z = 1.8).
- With seed 43, λ 0.3 is clearly ahead of λ 0 (z = 3.3).
- So small values of λ (0–0.4) are close, and λ 0.5 or more is clearly worse.

### 3. Training luck: a second seed

Training the same settings with seed 43 instead of 42 moved the result by 0.7 points for λ 0.3 (E
55.7% → E2 56.4%) and by 1.3 points for λ 0 (D 55.4% → G 54.1%). That is as much as a small change
of λ. Neither change is significant on its own (z = 1.0 and 1.8), but it shows why one run per
setting is not enough to rank close settings.

### 4. Training longer (30,000 → 100,000 games)

| Setting | 30,000 games | 100,000 games | z | Head-to-head, 100,000 vs 30,000 games |
|---|---:|---:|---:|---:|
| λ 0 (D → D100) | 55.4% | 57.9% | 3.6 | 54.8% [53.8–55.7] |
| λ 0.3 (E → E100) | 55.7% | 58.9% | 4.6 | 53.8% [52.8–54.8] |

- Both settings improved clearly against pubeval and against their own earlier versions.
- At 100,000 games, λ 0.3 (E100) and λ 0 (D100) are not clearly different against pubeval
  (z = 1.4). Head-to-head, E100 wins 51.3% [50.3–52.3] against D100.

### 5. The learning rate late in training (100,000 → 130,000 games)

Both networks continue E100 for 30,000 more games on the same dice. Only the learning rate differs.

| Network | α for the last 30,000 games | vs pubeval | z against E100 | Head-to-head |
|---|---:|---:|---:|---|
| E100 (start) | — | 58.9% | — | — |
| E130same | 0.1 (unchanged) | 56.7% | −3.2 (worse) | 47.3% [46.3–48.3] against E100 |
| **E130small** | **0.03** | **60.5%** | +2.2 (better) | 51.5% [50.6–52.5] against E100; 52.8% [51.8–53.8] against E130same |

- At α 0.1 more training made the network *worse*.
- The 1,000-game learning curve of E swings between 47.2% and 61.5% after 40,000 games. That is
  more than test luck (about ±3 points), so at α 0.1 the network keeps moving instead of settling.
- Lowering α to 0.03 let it settle, and it became our best agent. The gap between the two
  learning rates is 3.8 points (z = 5.4).
- Lesson: late in training the step size, not the amount of play, was the limit.

### 6. Network size (100,000 games, λ 0.3)

| Network | Hidden units | Weights | vs pubeval |
|---|---:|---:|---:|
| H20 | 20 | 4,001 | 57.2% [56.3–58.2] |
| E100 | 80 | 16,001 | 58.9% [57.9–59.9] |

The network four times larger is better by 1.7 points (z = 2.4): a real but small effect. H20 is
not clearly different from D100 (z = 0.9).

### 7. Gammons and backgammons

Against pubeval our agents win more games, but they lose more points per lost game:

| Network | Won single / gammon / backgammon | Lost single / gammon / backgammon | Backgammons among losses | Net points |
|---|---:|---:|---:|---:|
| D | 3,955 / 1,421 / 162 | 2,710 / 1,229 / 523 | 12% | +0.055 |
| E100 | 4,425 / 1,297 / 169 | 2,514 / 785 / 810 | 20% | +0.101 |
| E130same | 4,402 / 1,161 / 107 | 2,392 / 826 / 1,112 | 26% | −0.034 |
| E130small | 4,476 / 1,420 / 149 | 2,183 / 671 / 1,101 | 28% | +0.093 |

- E130small wins 6,045 games but only 149 of them by a backgammon. 1,101 of its 3,955 losses are
  backgammons.
- The likely reason: the network predicts only the chance of winning. In a lost position, keeping
  checkers back for a late hit is the best try to win, and it is exactly what risks a backgammon.
  So the net points (+0.09) are much smaller than the win rate suggests.
- A network that also predicts gammons would fix this (see
  [Future enhancements](../README.md#future-enhancements)).

The same breakdown for every network is in each run's `test/results_summary.md` and the comparison
tables.

## Head-to-head matches

10,000 games each, on the test dice. The win rate is the first network's.

| Match | Win rate | Net points |
|---|---:|---:|
| E130small vs E100 | 51.5% [50.6–52.5] | +0.007 |
| E130small vs E130same | 52.8% [51.8–53.8] | +0.114 |
| E130same vs E100 | 47.3% [46.3–48.3] | −0.168 |
| E100 vs E (30,000 games) | 53.8% [52.8–54.8] | +0.057 |
| D100 vs D (30,000 games) | 54.8% [53.8–55.7] | +0.100 |
| E100 vs D100 | 51.3% [50.3–52.3] | +0.018 |

Every final test also plays the run's own 10,000-game network. For example, E100 beats it in 67.8%
of games and H20 in 64.9% (see each run's `test/results_summary.md`).

## Comparison with published work

| Agent | Learning | Hidden units | Training games | Win rate vs pubeval |
|---|---|---:|---:|---|
| Pollack & Blair (1998) | hill-climbing | 20 | 100,000 | 40% (best players about 45%), 200-game matches |
| **H20 (ours)** | TD(λ) | 20 | 100,000 | **56.8%** [55.8–57.8] over 50 × 200-game matches; lowest match 50.5% |
| D100 (ours) | TD(λ) | 80 | 100,000 | 59.5% [58.5–60.4] over 50 × 200-game matches; lowest match 51.0% |
| E100 (ours) | TD(λ) | 80 | 100,000 | 59.4% [58.4–60.3] over 50 × 200-game matches; lowest match 49.5% |
| E130small (ours) | TD(λ) | 80 | 130,000 | 60.5% [59.5–61.4] over 50 × 200-game matches; lowest match 54.0% |

- **The matched network H20** beats hill-climbing clearly: z = 4.8 against 40% and 3.3 against 45%.
  No match of any of our four agents fell to 45% or below. Details are in
  [runs/comparison/pubeval_200game_matches/README.md](../runs/comparison/pubeval_200game_matches/README.md).
- **Strong programs** score about +0.6 points per game against pubeval: TD-Gammon +0.596, GNU
  Backgammon +0.605 (Papahristou & Refanidis, 2012). Ours score +0.09 to +0.10. See
  [README.md](../README.md#comparison-with-published-work).

## Figures

**Learning against pubeval, and the main agents compared** (the executive summary figures):

| | |
|---|---|
| ![Learning curve](../docs/executive_summary/figures/fig_learning.png) | ![Agents compared](../docs/executive_summary/figures/fig_agents.png) |

**All 30,000-game runs** (1,000 test games per point; the 8 best by win rate against pubeval):

![Learning curves of the 30,000-game runs](../runs/comparison/at_030000_games/learning_curves_all_runs.png)

**Hidden units × λ at 30,000 games** (win rate against pubeval, averaged over seeds):

![Hidden units x lambda](../runs/comparison/at_030000_games/heatmap_hidden_vs_lambda.png)

**Up to 100,000 games** (D100, E100, H20):

![Learning curves up to 100,000 games](../runs/comparison/at_100000_games/learning_curves_all_runs.png)

**Up to 130,000 games** (α stays 0.1 or is lowered to 0.03):

![Learning curves up to 130,000 games](../runs/comparison/at_130000_games/learning_curves_all_runs.png)

**Wins and losses by type of the best agent:**

![Win types of E130small](../runs/h80_lam0.3_a0.03_s42_from-h80_lam0.3_a0.1_s42-g100000/test/win_types_g130000.png)

## Where the files are

- **Comparison tables**, each with the runs side by side, averages over seeds, the best run and the
  runs that are clearly behind it:
  - [runs/comparison/at_030000_games/comparison_table.md](../runs/comparison/at_030000_games/comparison_table.md)
  - [runs/comparison/at_100000_games/comparison_table.md](../runs/comparison/at_100000_games/comparison_table.md)
  - [runs/comparison/at_130000_games/comparison_table.md](../runs/comparison/at_130000_games/comparison_table.md)
- **Every run folder** `runs/<run>/` holds:
  - `config.json`: the settings, library versions, and any resume or branch;
  - `train/train_log.csv` and `td_error.png`: the training log;
  - `test/learning_curve.csv/.png`: the learning curve;
  - `test/final_gNNNNNN_vs_<opponent>_10000games.json`: every count of each 10,000-game test;
  - `test/win_types_g*.png` and `test/weights_heatmap_g*.png`: what the hidden units look at;
  - `test/results_summary.md`: everything in words.
- **The H20 run's log**, explaining why it was made and how it went:
  [runs/h20_lam0.3_a0.1_s42/RUN_LOG.md](../runs/h20_lam0.3_a0.1_s42/RUN_LOG.md).
- **The trained networks:** [models/README.md](../models/README.md). They can be played in the GUI;
  see [TA_DEMO.md](../TA_DEMO.md).
- **How to rebuild every file:** [README.md](../README.md#reproducing-our-results).
