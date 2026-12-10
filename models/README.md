# Trained networks

Every network here appears automatically in the GUI's agent lists (as `td:models/<file>`). Each can
also be used wherever an agent is named, e.g.
`python scripts/watch_game.py --agent1 td:models/E130small_h80_lam0.3_a0.03_130k.pt --agent2 pubeval`.

**Best agent: `E130small_h80_lam0.3_a0.03_130k.pt`.** It wins 60.5% against pubeval.

All networks were trained by TD(λ) self-play, starting from random weights (±0.1). Win rates come
from **10,000 test games per opponent**:
- test seed 2026, the same dice for every network;
- the network is frozen during the test;
- the first move alternates;
- the 95% Wilson interval is in brackets.

Full results for each run are in `runs/<run>/test/`.

## Phase 2: the four configurations (30,000 games, α = 0.1, seed 42)

| File | Run | Hidden | λ | vs random | vs heuristic | vs pubeval |
|---|---|---|---|---|---|---|
| `A_h40_lam0.7_30k.pt` (baseline) | `runs/h40_lam0.7_a0.1_s42` | 40 | 0.7 | 99.7% | 76.4% [75.6–77.2] | 54.2% [53.2–55.2] |
| `B_h80_lam0.7_30k.pt` | `runs/h80_lam0.7_a0.1_s42` | 80 | 0.7 | 99.7% | 73.4% [72.5–74.3] | 50.0% [49.0–50.9] |
| `C_h40_lam0_30k.pt` | `runs/h40_lam0_a0.1_s42` | 40 | 0 | 99.9% | 76.7% [75.9–77.5] | 54.3% [53.3–55.3] |
| `D_h80_lam0_30k.pt` | `runs/h80_lam0_a0.1_s42` | 80 | 0 | 99.7% | 76.4% [75.5–77.2] | 55.4% [54.4–56.4] |

## Phase 3: tuning λ (80 hidden, 30,000 games, α = 0.1, seed 42)

| File | Run | λ | vs random | vs heuristic | vs pubeval |
|---|---|---|---|---|---|
| `H_h80_lam0.2_30k.pt` | `runs/h80_lam0.2_a0.1_s42` | 0.2 | 99.8% | 76.6% [75.8–77.4] | 54.0% [53.0–55.0] |
| `E_h80_lam0.3_30k.pt` (best λ) | `runs/h80_lam0.3_a0.1_s42` | 0.3 | 99.8% | 78.5% [77.7–79.3] | 55.7% [54.7–56.7] |
| `I_h80_lam0.4_30k.pt` | `runs/h80_lam0.4_a0.1_s42` | 0.4 | 99.8% | 76.7% [75.8–77.5] | 54.5% [53.5–55.4] |
| `F_h80_lam0.5_30k.pt` | `runs/h80_lam0.5_a0.1_s42` | 0.5 | 99.7% | 75.5% [74.6–76.3] | 53.5% [52.5–54.4] |

## Phase 3: seed repeats (same settings, training seed 43)

| File | Run | Repeat of | vs random | vs heuristic | vs pubeval |
|---|---|---|---|---|---|
| `G_h80_lam0_seed43_30k.pt` | `runs/h80_lam0_a0.1_s43` | D (λ 0) | 99.7% | 75.3% [74.5–76.2] | 54.1% [53.1–55.1] |
| `E2_h80_lam0.3_seed43_30k.pt` | `runs/h80_lam0.3_a0.1_s43` | E (λ 0.3) | 99.9% | 76.9% [76.1–77.7] | 56.4% [55.5–57.4] |

## Phase 3: longer training and learning rate (80 hidden, seed 42)

| File | Run | Training | vs random | vs heuristic | vs pubeval |
|---|---|---|---|---|---|
| `D100_h80_lam0_100k.pt` | `runs/h80_lam0_a0.1_s42` | λ 0, α 0.1, 100,000 games | 99.6% | 80.6% [79.8–81.4] | 57.9% [56.9–58.9] |
| `E100_h80_lam0.3_100k.pt` | `runs/h80_lam0.3_a0.1_s42` | λ 0.3, α 0.1, 100,000 games | 99.8% | 81.2% [80.5–82.0] | 58.9% [57.9–59.9] |
| `E130same_h80_lam0.3_a0.1_130k.pt` | `runs/h80_lam0.3_a0.1_s42` | E100 + 30,000 more games, α stays 0.1 | 99.7% | 79.8% [79.0–80.6] | 56.7% [55.7–57.7] |
| **`E130small_h80_lam0.3_a0.03_130k.pt`** (best) | `runs/h80_lam0.3_a0.03_s42_from-h80_lam0.3_a0.1_s42-g100000` | E100 + 30,000 more games, **α lowered to 0.03** | 99.8% | 81.1% [80.3–81.9] | **60.5% [59.5–61.4]** |

## Phase 3: matched comparison with Pollack & Blair (1998)

| File | Run | Training | vs random | vs heuristic | vs pubeval |
|---|---|---|---|---|---|
| `H20_h20_lam0.3_100k.pt` | `runs/h20_lam0.3_a0.1_s42` | **20 hidden** (as Pollack & Blair), λ 0.3, α 0.1, 100,000 games | 99.9% | 79.7% [78.9–80.5] | 57.2% [56.3–58.2] |

Pollack & Blair's 20-hidden network, trained by hill-climbing for 100,000 games, won about 40% of a
200-game match against pubeval (their best players about 45%). Under the same test (50 matches of
200 games), H20 wins 56.8%. See `runs/comparison/pubeval_200game_matches/`.

## Adding a network

Copy a finished checkpoint here (this folder is committed; other `*.pt` files are not), and keep the
run's settings and game count in the file name:

```bash
cp runs/h80_lam0.3_a0.1_s42/train/games_100000.pt models/E100_h80_lam0.3_100k.pt
```
