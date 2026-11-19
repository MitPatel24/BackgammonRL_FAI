# Trained networks shared with the team

These networks appear automatically in the GUI's agent lists (as `TD <file name>`), and can be used
anywhere an agent is named, e.g. `python scripts/watch_game.py --agent1 td:models/D_h80_lam0_30k.pt --agent2 heuristic`.

## Phase 2: the four configurations (30,000 self-play games each)

All four: learning rate α = 0.1, starting weights ±0.1, training seed 42. Win rates are from
10,000 test games per opponent (test seed 2026); full results are in `runs/<run>/test/`.

| File | Run | Hidden units | λ | vs random | vs heuristic | vs pubeval |
|---|---|---|---|---|---|---|
| `A_h40_lam0.7_30k.pt` (baseline) | `runs/h40_lam0.7_a0.1_s42` | 40 | 0.7 | 99.7% | 76.4% | 54.2% |
| `B_h80_lam0.7_30k.pt` | `runs/h80_lam0.7_a0.1_s42` | 80 | 0.7 | 99.7% | 73.4% | 50.0% |
| `C_h40_lam0_30k.pt` | `runs/h40_lam0_a0.1_s42` | 40 | 0 | 99.9% | 76.7% | 54.3% |
| `D_h80_lam0_30k.pt` | `runs/h80_lam0_a0.1_s42` | 80 | 0 | 99.7% | 76.4% | 55.4% |

## Adding a network

Copy a finished checkpoint here (this folder is committed; other `*.pt` files are not), and keep the
run's settings and game count in the file name:

```bash
cp runs/h40_lam0.7_a0.1_s42/train/games_030000.pt models/A_h40_lam0.7_30k.pt
```
