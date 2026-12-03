# BackgammonRL: learning backgammon from self-play with TD(λ)

CS 5100 Foundations of Artificial Intelligence (Northeastern University), final project.

An agent that learns backgammon **only by playing against itself**, using TD(λ) and a small neural
network, as in Tesauro's TD-Gammon. It starts from random weights, sees no expert games and has no
hand-written strategy. After 130,000 self-play games our best network beats **pubeval**, Tesauro's
published benchmark player, in **60.5%** of 10,000 games.

## Getting started

You need **Python 3.11 or newer** ([python.org](https://www.python.org/downloads/)) and **Git**. We
used Python 3.12, PyTorch 2.14 (CPU) and NumPy 2.5 on Windows laptops. No GPU is needed.

```bash
git clone https://github.com/MitPatel24/BackgammonRL_FAI.git
cd BackgammonRL_FAI
python -m venv .venv
```

Activate the virtual environment:

| Windows (PowerShell) | macOS / Linux |
|---|---|
| `.venv\Scripts\activate` | `source .venv/bin/activate` |

Then install the packages (NumPy, PyTorch, Matplotlib, Pillow, tqdm, pytest):

```bash
pip install -r requirements.txt
pip install -e .        # optional: the scripts and the GUI also run from src/ without it
```

- PyTorch is a large download. On Linux you can first run
  `pip install torch --index-url https://download.pytorch.org/whl/cpu` to get the smaller
  CPU-only version.
- The GUI uses Tkinter, which comes with Python on Windows and macOS. On Linux it may need
  `sudo apt install python3-tk`.

Check that everything works (about one minute):

```bash
python -m pytest -q
```

## How to run

All commands run from the repository root, with the virtual environment active.

### 1. The GUI: play or watch any agent

```bash
python play_backgammon.py
```

On Windows you can also double-click `play_backgammon.py`. The agent lists offer `random`,
`heuristic`, `pubeval` and every network in `models/`. Choosing an agent starts a new game.

- **Watch AI vs AI:**
  1. Pick X (e.g. `pubeval`) and O (e.g. `td:models/E130small_h80_lam0.3_a0.03_130k.pt`).
  2. **Play** (or the space bar) runs the game. **Step >** / **< Back** (or → / ←) go one turn
     at a time.
  3. Type a seed to give different networks the same dice.
- **Play vs agent:**
  - You are X (light checkers) and move from point 24 down to 1.
  - Click a checker, then a highlighted point. The tray on the right bears off.
  - Ctrl+Z undoes a move, and the **Move delay** slider sets the agent's speed.
- **Rules** (book icon or F1) opens the rule book and the rule checklist.

A step-by-step demo of every network is in [TA_DEMO.md](TA_DEMO.md).

### 2. Matches from the terminal

```bash
# the best network against pubeval, 1,000 games (win rates with 95% CI, points, gammons, speed)
python scripts/run_matches.py --agent1 td:models/E130small_h80_lam0.3_a0.03_130k.pt --agent2 pubeval --games 1000 --seed 1

# any two agents: random, heuristic, pubeval or td:<file.pt>
python scripts/run_matches.py --agent1 td:models/E130small_h80_lam0.3_a0.03_130k.pt --agent2 td:models/A_h40_lam0.7_30k.pt --games 1000 --seed 1

# one game printed turn by turn as an ASCII board
python scripts/watch_game.py --agent1 pubeval --agent2 td:models/E130small_h80_lam0.3_a0.03_130k.pt --seed 1
```

The same `--seed` always gives the same dice, so every result can be repeated exactly.

### 3. The Pollack & Blair-style test, short version (3 matches of 200 games, about 25 seconds)

```bash
python scripts/match200.py demo models/E130small_h80_lam0.3_a0.03_130k.pt demo_runs --matches 3
```

The matches have fixed seeds, so they give the same results as the first 3 of the 50 stored in
`runs/comparison/pubeval_200game_matches/`.

### 4. Train a small network yourself (about 3 minutes)

```bash
python scripts/train_td.py --games 2000 --save-every 500 --runs-dir demo_runs
python scripts/evaluate_td.py curve demo_runs/h40_lam0.7_a0.1_s42 --games 200
```

The second command tests each checkpoint (0, 500, …, 2,000 games) against random, heuristic and
pubeval. It draws `demo_runs/h40_lam0.7_a0.1_s42/test/learning_curve.png`. `demo_runs/` is
git-ignored.

## Reproducing our results

**Every result file in this repository** can be rebuilt with the commands below.

- Each training run writes its own folder, `runs/<run>/`. The name holds the settings, e.g.
  `h80_lam0.3_a0.1_s42` means 80 hidden units, λ 0.3, α 0.1 and seed 42.
- Training and testing are seeded. The same command on the same setup repeats the same games;
  tests check this, including that a resumed run equals an uninterrupted one.
- Intermediate checkpoints (`runs/<run>/train/*.pt`) are not in the repository because of their
  size. The 15 final networks are in [`models/`](models/).
- Training takes about 40–50 minutes per 30,000 games and 2–3 hours per 100,000 games on one CPU
  thread.

**Check without retraining.** The final networks are in `models/`, and the test dice come from
seed 2026, so a 10,000-game test can be repeated directly. This command takes about 6 minutes and
gives exactly the stored result for the best network: 6,045 wins out of 10,000 against pubeval,
with the same gammons and backgammons. Its output is shown under [Sample outputs](#sample-outputs).

```bash
python scripts/run_matches.py --agent1 td:models/E130small_h80_lam0.3_a0.03_130k.pt --agent2 pubeval --games 10000 --seed 2026
```

**1. Train** (12 runs; defaults: α 0.1, starting weights ±0.1, a checkpoint every 5,000 games):

```bash
# Phase 2: hidden units x λ, 30,000 games each
python scripts/train_td.py --hidden 40 --lam 0.7 --games 30000 --seed 42   # A
python scripts/train_td.py --hidden 80 --lam 0.7 --games 30000 --seed 42   # B
python scripts/train_td.py --hidden 40 --lam 0   --games 30000 --seed 42   # C
python scripts/train_td.py --hidden 80 --lam 0   --games 30000 --seed 42   # D
# Phase 3: λ between 0 and 0.7 at 80 hidden units
python scripts/train_td.py --hidden 80 --lam 0.2 --games 30000 --seed 42   # H
python scripts/train_td.py --hidden 80 --lam 0.3 --games 30000 --seed 42   # E
python scripts/train_td.py --hidden 80 --lam 0.4 --games 30000 --seed 42   # I
python scripts/train_td.py --hidden 80 --lam 0.5 --games 30000 --seed 42   # F
# the two best settings again with a second training seed
python scripts/train_td.py --hidden 80 --lam 0   --games 30000 --seed 43   # G
python scripts/train_td.py --hidden 80 --lam 0.3 --games 30000 --seed 43   # E2
# longer training: continue D and E to 100,000 games in the same run folder
python scripts/train_td.py --resume runs/h80_lam0_a0.1_s42/train/games_030000.pt --games 100000     # D100
python scripts/train_td.py --resume runs/h80_lam0.3_a0.1_s42/train/games_030000.pt --games 100000   # E100
# learning rate: E100 plus 30,000 games, α stays 0.1 (same run) or is lowered to 0.03 (a new branch run)
python scripts/train_td.py --resume runs/h80_lam0.3_a0.1_s42/train/games_100000.pt --games 130000   # E130same
python scripts/train_td.py --branch-from runs/h80_lam0.3_a0.1_s42/train/games_100000.pt --alpha 0.03 --games 130000   # E130small
# matched with Pollack & Blair: 20 hidden units, 100,000 games
python scripts/train_td.py --hidden 20 --lam 0.3 --games 100000 --seed 42  # H20
```

The branch run is created as `runs/h80_lam0.3_a0.03_s42_from-h80_lam0.3_a0.1_s42-g100000/`.

**2. Test** each run. `curve` plays 1,000 games per checkpoint and opponent. `final` plays 10,000
games against random, heuristic, pubeval and the run's own 10,000-game network:

```bash
python scripts/evaluate_td.py curve runs/h80_lam0.3_a0.1_s42
python scripts/evaluate_td.py final runs/h80_lam0.3_a0.1_s42 --checkpoint 30000
python scripts/evaluate_td.py final runs/h80_lam0.3_a0.1_s42 --checkpoint 100000
python scripts/evaluate_td.py final runs/h80_lam0.3_a0.1_s42 --checkpoint 130000
# head-to-head matches: name the other networks with --opponents
python scripts/evaluate_td.py final runs/h80_lam0.3_a0.03_s42_from-h80_lam0.3_a0.1_s42-g100000 --opponents 
