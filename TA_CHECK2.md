# BackgammonRL: TA check 2 (Phase 2)

An agent that learns backgammon only by playing against itself, using TD(λ) and a neural network,
as in Tesauro's TD-Gammon. This folder holds everything for check 2: the code, the four trained
networks we compare (one baseline + three changes), and their test results.

## What is in this folder

| Path | Contents |
|---|---|
| `src/bgrl/` | Game engine (rules, legal moves, game loop), agents, GUI, and the Phase 2 AI: `td/network.py` (network), `td/train.py` (TD(λ) learning), `agents/td_agent.py` (plays with a network), `agents/pubeval_agent.py` (published benchmark) |
| `scripts/` | `train_td.py` (train), `evaluate_td.py` (test), `compare_runs.py` (compare), `run_matches.py`, `watch_game.py` |
| `tests/` | 220 automated tests |
| `models/` | The four trained networks A–D (30,000 self-play games each) |
| `runs/<run>/` | Per configuration: settings (`config.json`), training log, learning curve, 10,000-game test results, figures, `test/results_summary.md`. The intermediate training checkpoints are not included; the final networks are in `models/` |
| `runs/comparison/at_030000_games/` | A–D side by side: table, learning curves, hidden × λ heatmap |
| `docs/` | `phase2_3_writeup.md` (problem formulation, method, test plan), `code_guide.md` (every file explained) |

## The four configurations (results: 10,000 test games per opponent)

All four: learning rate α = 0.1, starting weights ±0.1, 30,000 self-play games, training seed 42,
test seed 2026, network frozen during tests, first move alternating, 95% Wilson confidence intervals.

| | Hidden units | λ | vs random | vs heuristic | vs pubeval | Net points vs pubeval |
|---|---|---|---|---|---|---|
| **A** (baseline) | 40 | 0.7 | 99.7% | 76.4% [75.6–77.2] | 54.2% [53.2–55.2] | −0.025 |
| **B** | 80 | 0.7 | 99.7% | 73.4% [72.5–74.3] | 50.0% [49.0–50.9] | −0.153 |
| **C** | 40 | 0 | 99.9% | 76.7% [75.9–77.5] | 54.3% [53.3–55.3] | +0.026 |
| **D** | 80 | 0 | 99.7% | 76.4% [75.5–77.2] | **55.4%** [54.4–56.4] | **+0.055** |

- **A:** with no knowledge but the rules, the agent learns to beat pubeval, Tesauro's published benchmark.
- **A vs C:** at 40 hidden units, λ makes no difference.
- **A vs B:** more hidden units with λ 0.7 makes learning worse: the updates get too large and it stops improving.
- **D:** the best of the four, and still improving at 30,000 games.

**Next (coming weeks):** tune λ between 0 and 0.7 at 80 hidden units (with a second seed), train
the best setting longer, tune the learning rate, then the final comparison and report.

## How to run it

### One-time setup (only on a new computer)
```bash
python -m venv .venv
.venv\Scripts\activate            # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```
No `pip install -e .` is needed: every script in this folder uses its own `src/` code.

### 1. The tests (about 1 minute)
```bash
python -m pytest -q
```

### 2. The GUI: play against, or watch, the four trained agents
```bash
python play_backgammon.py
```
Choosing an agent in a list starts a new game with it straight away. **Seed:** a number gives the
same game every time (good for comparing agents on the same dice); blank gives a new game each time.

**Watch AI vs AI** (two agents play each other):
1. Click **Watch AI vs AI**.
2. **X (light):** a baseline agent (random, heuristic or pubeval).
3. **O (dark):** one of the trained networks `TD A_…`, `TD B_…`, `TD C_…`, `TD D_…`.
4. The status shows who plays and how many turns this game lasts (both players' turns counted).
5. **Play** (or the space bar) runs the game; **Delay** sets the speed. **Step >** / **< Back** (or → / ←) go one turn at a time; **|<** / **>|** jump to the start / end.
6. The end shows who won, and whether it was a single game, a gammon or a backgammon.
7. To compare agents on the same dice, keep the seed (e.g. 42) and pick another O.

**Play vs agent** (you play X, the light checkers, moving from point 24 down to 1):
1. Click **Play vs agent** and choose the opponent (any agent, e.g. `TD D_h80_lam0_30k`).
2. Your dice are shown on the board. Click one of your checkers, then one of the highlighted points.
   Repeat for each die; the turn passes to the agent when your dice are used.
3. To bear off, click the tray on the right. **Undo move** (or Ctrl+Z) takes back a move of the current turn.
4. **Move delay** sets how fast the agent's moves are shown. **New game** starts again.
5. **Rules** (or F1) opens the rule book.

### 3. Quick matches between agents (a few seconds each)
```bash
python scripts/run_matches.py --agent1 td:models/A_h40_lam0.7_30k.pt --agent2 heuristic --games 200 --seed 1
python scripts/run_matches.py --agent1 td:models/D_h80_lam0_30k.pt --agent2 pubeval --games 200 --seed 1
python scripts/run_matches.py --agent1 td:models/D_h80_lam0_30k.pt --agent2 td:models/B_h80_lam0.7_30k.pt --games 200 --seed 1
python scripts/watch_game.py --agent1 td:models/D_h80_lam0_30k.pt --agent2 pubeval --seed 1
```

### 4. The saved results
- `runs/comparison/at_030000_games/comparison_table.md`, `learning_curves_all_runs.png`, `heatmap_hidden_vs_lambda.png`
- each run: `runs/<run>/test/results_summary.md`, `learning_curve.png`, `win_types_g030000.png`, `weights_heatmap_g030000.png`

### 5. Live training demo (about 3 minutes)
```bash
python scripts/train_td.py --games 2000 --save-every 500 --runs-dir demo_runs
python scripts/evaluate_td.py curve demo_runs/h40_lam0.7_a0.1_s42 --games 200
```
The second command tests every checkpoint (0, 500, …, 2,000 games) against random, heuristic and
pubeval, and saves `demo_runs/h40_lam0.7_a0.1_s42/test/learning_curve.png`. Delete `demo_runs/`
afterwards; it is not part of the results.
