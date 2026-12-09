# BackgammonRL: final demo (Phase 3)

An agent that learns backgammon only by playing against itself, using TD(λ) and a neural network,
as in Tesauro's TD-Gammon. No expert games or hand-written strategy are used: the network starts
from random weights and learns from the results of its own games.

The project was built in three phases:

- **Phase 1:** the game engine and the baseline agents.
- **Phase 2:** the TD(λ) learner and the first four configurations.
- **Phase 3:** tuning λ, training length and the learning rate, checking the results with a second
  seed, and comparing the best agents with published work.

This repo holds the whole project: the code, all 15 trained networks, and every test result.

## What is in this repo

| Path               | Contents                                                                                                                                                                                                                                                         |
| ------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `src/bgrl/`        | Game engine (rules, legal moves, game loop), agents (random, heuristic, pubeval, TD), GUI, and the AI: `td/network.py` (value network), `td/train.py` (TD(λ) self-play learning), `agents/td_agent.py` (plays with a trained network)                            |
| `scripts/`         | `train_td.py` (train), `evaluate_td.py` (test), `compare_runs.py` (compare runs), `match200.py` (Pollack & Blair-style test), `run_matches.py`, `watch_game.py`                                                                                                  |
| `tests/`           | 216 automated tests (`python -m pytest -q`)                                                                                                                                                                                                                      |
| `models/`          | All 15 trained networks, with their results: `models/README.md`                                                                                                                                                                                                  |
| `runs/<run>/`      | One folder per training run (12 runs). Each has its settings (`config.json`), training log, learning curve, 10,000-game test results, figures and `test/results_summary.md`. The intermediate checkpoints are not included; the final networks are in `models/`. |
| `runs/comparison/` | Runs side by side at 30,000 / 100,000 / 130,000 games (`at_*_games/`), and the comparison with Pollack & Blair (`pubeval_200game_matches/`)                                                                                                                      |
| `docs/`            | `executive_summary/` (the final summary: LaTeX source and figures), `images/` (GUI screenshots), `code_guide.md` (the pubeval port and how a trained network is compared with it), `phase2_report.md`                                                            |

## How every network did (10,000 test games per opponent)

Common settings:

- Test seed 2026, so every network gets the same dice.
- The network is frozen during the test.
- The first move alternates.
- Brackets give the 95% Wilson interval.
- Net points count gammons (2 points) and backgammons (3 points).

| Network (`models/`)                         | What changed                               | Training games | vs heuristic | vs pubeval            | Net points vs pubeval |
| ------------------------------------------- | ------------------------------------------ | -------------- | ------------ | --------------------- | --------------------- |
| **Phase 2**                                 |                                            |                |              |                       |                       |
| A (baseline)                                | 40 hidden, λ 0.7                           | 30,000         | 76.4%        | 54.2% [53.2–55.2]     | −0.025                |
| B                                           | 80 hidden, λ 0.7                           | 30,000         | 73.4%        | 50.0% [49.0–50.9]     | −0.153                |
| C                                           | 40 hidden, λ 0                             | 30,000         | 76.7%        | 54.3% [53.3–55.3]     | +0.026                |
| D                                           | 80 hidden, λ 0                             | 30,000         | 76.4%        | 55.4% [54.4–56.4]     | +0.055                |
| **Phase 3: λ** (80 hidden)                  |                                            |                |              |                       |                       |
| H                                           | λ 0.2                                      | 30,000         | 76.6%        | 54.0% [53.0–55.0]     | −0.015                |
| E                                           | λ 0.3                                      | 30,000         | 78.5%        | 55.7% [54.7–56.7]     | +0.038                |
| I                                           | λ 0.4                                      | 30,000         | 76.7%        | 54.5% [53.5–55.4]     | −0.006                |
| F                                           | λ 0.5                                      | 30,000         | 75.5%        | 53.5% [52.5–54.4]     | −0.037                |
| **Phase 3: second seed**                    |                                            |                |              |                       |                       |
| G                                           | D again, training seed 43                  | 30,000         | 75.3%        | 54.1% [53.1–55.1]     | +0.028                |
| E2                                          | E again, training seed 43                  | 30,000         | 76.9%        | 56.4% [55.5–57.4]     | +0.062                |
| **Phase 3: longer training, learning rate** |                                            |                |              |                       |                       |
| D100                                        | D trained longer                           | 100,000        | 80.6%        | 57.9% [56.9–58.9]     | +0.090                |
| E100                                        | E trained longer                           | 100,000        | 81.2%        | 58.9% [57.9–59.9]     | +0.101                |
| E130same                                    | E100 + 30,000 games, α stays 0.1           | 130,000        | 79.8%        | 56.7% [55.7–57.7]     | −0.034                |
| **E130small (best)**                        | E100 + 30,000 games, **α lowered to 0.03** | 130,000        | **81.1%**    | **60.5% [59.5–61.4]** | +0.093                |
| **Phase 3: matched with Pollack & Blair**   |                                            |                |              |                       |                       |
| H20                                         | **20 hidden**, λ 0.3                       | 100,000        | 79.7%        | 57.2% [56.3–58.2]     | +0.080                |

Against random, every network wins 99.6–99.9%.

## What we found

1. **λ, how far back credit for a result is passed:**
   - At 80 hidden units, λ 0.3 is best. Averaged over two training seeds it wins 56.1% against
     pubeval, against 54.8% for λ 0.
   - Higher λ does worse: λ 0.5 wins 53.5%, λ 0.7 only 50.0%. A likely reason: with long traces
     the updates become too large and noisy.
2. **The training seed matters about as much as a small change of λ:**
   - The same settings trained with another seed moved by 0.7–1.3 points.
   - So λ 0, 0.2, 0.3 and 0.4 (54.0–55.7% with seed 42) are close. That is why we repeated the two
     best settings with a second seed before choosing λ 0.3.
3. **Training longer helps:**
   - D improved from 55.4% to 57.9% between 30,000 and 100,000 games (z = 3.6).
   - Head-to-head, the 100,000-game network beats its own 30,000-game version 54.8% of the time.
4. **The learning rate is what matters at the end:**
   - Continuing E100 for 30,000 more games at α 0.1 made it _worse_: 56.7% against pubeval, and it
     won only 47.3% head-to-head against E100.
   - The same 30,000 games with α lowered to 0.03 gave the best agent, **E130small: 60.5% against
     pubeval** (z = 2.2 against E100).
   - Head-to-head, E130small beats E100 51.5% [50.6–52.5] and E130same 52.8% [51.8–53.8] of the
     time (10,000 games each).
5. **Network size matters less:**
   - At 100,000 games, 20 hidden units (H20) win 57.2% against pubeval, 80 hidden units (E100) 58.9%
     (z = 2.4).
   - A network four times larger adds 1.7 points.

## Comparison with published work

**Matched comparison: Pollack & Blair (1998).**
They trained the same kind of network (20 hidden units, 100,000 self-play games) with hill-climbing
instead of TD learning. They report results as single 200-game matches against pubeval. We repeated
that test 50 times (50 separate 200-game matches, `scripts/match200.py`).

| Agent                  | Learning      | Hidden | Training games | Win rate vs pubeval (200-game matches)            |
| ---------------------- | ------------- | ------ | -------------- | ------------------------------------------------- |
| Pollack & Blair (1998) | hill-climbing | 20     | 100,000        | **40%** (best players about 45%)                  |
| **H20 (ours)**         | TD(λ)         | 20     | 100,000        | **56.8%** [55.8–57.8]; lowest of 50 matches 50.5% |
| E100 (ours)            | TD(λ)         | 80     | 100,000        | 59.4% [58.4–60.3]                                 |
| E130small (ours)       | TD(λ)         | 80     | 130,000        | 60.5% [59.5–61.4]                                 |

With the same network size, the same training length and the same test, the only real difference
left is the learning method. TD(λ) wins 56.8%, against 40–45% for hill-climbing. Across all 200
matches played by our four tested agents (D100, E100, E130small, H20), none fell to 45% or below.
Details: `runs/comparison/pubeval_200game_matches/README.md`.

**For context: strong programs.**
Papahristou & Refanidis (2012) report net points per game against pubeval:

- TD-Gammon: +0.596
- GNU Backgammon: +0.605
- their Portes-1: +0.603

Our best agents reach about +0.09 to +0.10. Those programs use hand-made expert input features, much longer
training, and network outputs that also estimate gammons, which our win-probability network does
not. So they are far stronger, and this comparison is context, not a matched test.

## How to run it

### One-time setup (only on a new computer)

```bash
python -m venv .venv
.venv\Scripts\activate            # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

The scripts and the GUI use this folder's `src/` directly, so `pip install -e .` is optional.

### 1. The tests (about 1 minute)

```bash
python -m pytest -q
```

### 2. The GUI: watch or play against all 15 networks

```bash
python play_backgammon.py
```

The agent lists offer `random`, `heuristic`, `pubeval` and every network in `models/`. Choosing an
agent starts a new game with it straight away.

**Watch AI vs AI.** Compare a trained network with the baselines:

1. Click **Watch AI vs AI**.
2. Pick **X (light)**: `pubeval`, `heuristic` or `random`.
3. Pick **O (dark)**: e.g. `td:models/E130small_h80_lam0.3_a0.03_130k.pt` (the best agent).
4. **Play** (or the space bar) runs the game. **Step >** / **< Back** (or → / ←) go one turn at a
   time. The end shows who won, and whether it was a single game, a gammon or a backgammon.
5. **Same dice for every network:** type a seed (e.g. 42), keep X, and change O from
   `A_h40_lam0.7_30k` (Phase 2 baseline) to `D_h80_lam0_30k` (Phase 2 best), `E100_h80_lam0.3_100k`
   and `E130small_h80_lam0.3_a0.03_130k`. Each network then plays the same rolls, so you can see
   where their moves differ.

**Play vs agent** (you play X, the light checkers, moving from point 24 down to 1):

1. Click **Play vs agent** and choose the opponent, e.g. `td:models/E130small_h80_lam0.3_a0.03_130k.pt`.
2. Click one of your checkers, then one of the highlighted points; repeat for each die.
3. To bear off, click the tray on the right. **Undo move** (or Ctrl+Z) takes back a move of the
   current turn.
4. **Move delay** sets how fast the agent's moves are shown. **New game** starts again. **Rules**
   (or F1) opens the rule book.

### 3. Quick matches: the best agent against random, heuristic, pubeval and the Phase 2 networks

Each takes about 5–10 seconds (200 games). With only 200 games a win rate moves by about ±7 points
from luck; the tables above use 10,000 games.

```bash
python scripts/run_matches.py --agent1 td:models/E130small_h80_lam0.3_a0.03_130k.pt --agent2 random --games 200 --seed 1 --no-progress
python scripts/run_matches.py --agent1 td:models/E130small_h80_lam0.3_a0.03_130k.pt --agent2 heuristic --games 200 --seed 1 --no-progress
python scripts/run_matches.py --agent1 td:models/E130small_h80_lam0.3_a0.03_130k.pt --agent2 pubeval --games 200 --seed 1 --no-progress
python scripts/run_matches.py --agent1 td:models/E130small_h80_lam0.3_a0.03_130k.pt --agent2 td:models/D_h80_lam0_30k.pt --games 200 --seed 1 --no-progress
python scripts/run_matches.py --agent1 td:models/E130small_h80_lam0.3_a0.03_130k.pt --agent2 td:models/A_h40_lam0.7_30k.pt --games 200 --seed 1 --no-progress
python scripts/watch_game.py --agent1 pubeval --agent2 td:models/E130small_h80_lam0.3_a0.03_130k.pt --seed 1
```

### 4. The Pollack & Blair-style test, short version (3 matches of 200 games, about 25 seconds)

```bash
python scripts/match200.py demo models/E130small_h80_lam0.3_a0.03_130k.pt demo_runs --matches 3
```

It gives the same match results as the full 50-match test stored in
`runs/comparison/pubeval_200game_matches/`, because each match has a fixed seed.

### 5. The saved results

- Comparisons:
  - `runs/comparison/at_030000_games/comparison_table.md`: all 30,000-game runs, including the λ study and the seed repeats.
  - `runs/comparison/at_100000_games/comparison_table.md`: D100, E100 and H20.
  - `runs/comparison/at_130000_games/comparison_table.md`: E130same vs E130small.
  - Each comparison folder also has `learning_curves_all_runs.png`.
- Pollack & Blair: `runs/comparison/pubeval_200game_matches/README.md`.
- Each run: `runs/<run>/test/results_summary.md`, `learning_curve.png`, `win_types_g*.png`,
  `weights_heatmap_g*.png`.

### 6. Live training demo (about 3 minutes)

```bash
python scripts/train_td.py --games 2000 --save-every 500 --runs-dir demo_runs
python scripts/evaluate_td.py curve demo_runs/h40_lam0.7_a0.1_s42 --games 200
```

The second command tests every checkpoint (0, 500, …, 2,000 games) against random, heuristic and
pubeval. It saves `demo_runs/h40_lam0.7_a0.1_s42/test/learning_curve.png`. Delete `demo_runs/`
afterwards; it is not part of the results.
