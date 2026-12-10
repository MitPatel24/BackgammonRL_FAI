# BackgammonRL: learning backgammon from self-play with TD(λ)

CS 5100 Foundations of Artificial Intelligence (Northeastern University), final project.

An agent that learns backgammon **only by playing against itself**, using TD(λ) and a small neural
network, as in Tesauro's TD-Gammon. It starts from random weights, sees no expert games and has no
hand-written strategy. After 130,000 self-play games our best network beats **pubeval**, Tesauro's
published benchmark player, in **60.5%** of 10,000 games.

## Overview

**The problem.** In backgammon each turn starts with a dice roll, and there are about 10^20
positions. Searching many moves ahead is expensive because every roll branches, so a strong
program depends mostly on how well it *judges a position*. Writing that judgement by hand is hard.

**Our approach.** We let the program learn it:
- A neural network estimates V(s), the probability that the player who just moved wins from
  position s. It has Tesauro's 198 inputs, one sigmoid hidden layer of 20–80 units and one
  sigmoid output.
- On each turn the agent lists every legal end position for the roll and plays the one with the
  highest V (greedy one-ply search).
- The same network plays both sides. After every move, TD(λ) moves the network's previous
  estimate towards its new one; at the end of the game it moves towards the real result (1 for a
  win, 0 for a loss):

  δ = V(s<sub>t+1</sub>) − V(s<sub>t</sub>),  e ← λ·e + ∇<sub>w</sub>V(s<sub>t</sub>),  w ← w + α·δ·e

**Research question.** Can a TD(λ) agent that starts from random weights beat pubeval, and does it
learn better than the hill-climbing method of Pollack & Blair (1998) under the same conditions?
Which settings matter: λ, network size, training length, learning rate?

**Answer in short.**
- **Yes.** The best network wins 60.5% [59.5–61.4] against pubeval, 81.1% against our
  hand-written heuristic and 99.8% against a random player (10,000 games each).
- **Better than hill-climbing.** In Pollack & Blair's own setup (20 hidden units, 100,000 games,
  200-game matches) our network wins 56.8% against pubeval, against their 40–45%.
- **What mattered:** λ = 0.3 (best of 0–0.7), training longer, and lowering the learning rate late
  in training. That last change was worth 3.8 points for the same 30,000 games.

### Features

- **Complete rules engine:** entering from the bar, hitting, blocked points, bearing off, using as
  many dice as possible and the larger-die rule. It is checked against a brute-force reference
  implementation and by random-play tests.
- **TD(λ) self-play trainer** written by us. Each player has its own eligibility trace. PyTorch
  only holds the network and computes gradients.
- **Opponents:** random, a hand-written heuristic, pubeval (Tesauro's 1993 benchmark, ported line
  by line with its published weights), and any trained network (`td:<file.pt>`).
- **Experiment tools:**
  - one folder per run, named after its settings;
  - exact resume after an interruption;
  - branching a run with a new learning rate;
  - results are never overwritten silently.
- **Evaluation:**
  - 10,000-game tests on fixed dice;
  - 95% Wilson confidence intervals and two-proportion z-tests;
  - learning curves and run comparisons;
  - a Pollack & Blair-style 200-game test.
- **Desktop GUI** (Tkinter): play against any agent or watch two agents play. It has a rule book
  and a checklist that tests the engine against every rule.
- **15 trained networks** in [`models/`](models/), ready to play, and **216 automated tests**.

## Sample outputs

**The GUI in "Watch AI vs AI" mode.** Pubeval (X, light) plays our best network E130small (O, dark).
The orange dots mark where the last move's checkers landed.

![Our best network playing pubeval in the GUI](docs/images/gui_watch_game.gif)

| Mid-game | End of the game |
|---|---|
| ![Mid-game position](docs/images/gui_watch_midgame.png) | ![End of the game: the network wins](docs/images/gui_watch_end.png) |

**Learning and the final comparison** (the figures of our [executive summary](docs/executive_summary/)):

| Learning curve against pubeval (λ 0.3, 80 hidden units) | Our main agents against pubeval, and Pollack & Blair |
|---|---|
| ![Learning curve](docs/executive_summary/figures/fig_learning.png) | ![Agents compared](docs/executive_summary/figures/fig_agents.png) |

**A test match from the terminal** (`scripts/run_matches.py`, the best network against pubeval,
10,000 games on the test dice):

```
td:models/E130small_h80_lam0.3_a0.03_130k.pt (agent1) vs pubeval (agent2): 10000 games, seed 2026
First move alternates every game.

                      agent1: td:models/E130small_h80_lam0.3_a0.03_130k.pt       agent2: pubeval
------------------------------------------------------------------------------------------------
wins                                    6045                  3955
win rate (95% CI)           60.45% +/- 0.96%      39.55% +/- 0.96%
points per game                        0.776                 0.683
net points per game                   +0.093                -0.093
single wins                           44.76%                21.83%
gammon wins                           14.20%                 6.71%
backgammon wins                        1.49%                11.01%
wins moving first                       3055                  2010
------------------------------------------------------------------------------------------------
average game length:  60.1 turns (both players)
speed:                30.2 games/s (330.9 s total)
```

## Results

10,000 test games against each opponent, on the same dice for every network. Brackets give the 95%
confidence interval. Net points count a gammon as 2 points and a backgammon as 3.

| Network | What changed | Training games | vs random | vs heuristic | vs pubeval | Net points vs pubeval |
|---|---|---|---|---|---|---|
| A (Phase 2 baseline) | 40 hidden, λ 0.7 | 30,000 | 99.7% | 76.4% | 54.2% [53.2–55.2] | −0.025 |
| D (Phase 2 best) | 80 hidden, λ 0 | 30,000 | 99.7% | 76.4% | 55.4% [54.4–56.4] | +0.055 |
| E | 80 hidden, λ 0.3 | 30,000 | 99.8% | 78.5% | 55.7% [54.7–56.7] | +0.038 |
| D100 | D trained longer | 100,000 | 99.6% | 80.6% | 57.9% [56.9–58.9] | +0.090 |
| E100 | E trained longer | 100,000 | 99.8% | 81.2% | 58.9% [57.9–59.9] | +0.101 |
| H20 | 20 hidden, λ 0.3 | 100,000 | 99.9% | 79.7% | 57.2% [56.3–58.2] | +0.080 |
| E130same | E100 + 30,000 games, α stays 0.1 | 130,000 | 99.7% | 79.8% | 56.7% [55.7–57.7] | −0.034 |
| **E130small (best)** | E100 + 30,000 games, **α lowered to 0.03** | 130,000 | 99.8% | **81.1%** | **60.5% [59.5–61.4]** | +0.093 |

All 15 networks, head-to-head matches and figures: **[RESULTS.md](RESULTS.md)**.

What we found:
1. **λ 0.3 is best.** At 80 hidden units, averaged over two training seeds, λ 0.3 wins 56.1%
   against pubeval and λ 0 wins 54.8%. Higher λ does worse: λ 0.5 wins 53.5% and λ 0.7 only 50.0%.
2. **Training luck is real.** The same settings trained with another seed moved by 0.7–1.3
   points, as much as a small change of λ. So we repeated the best settings before choosing.
3. **Training longer helps.** From 30,000 to 100,000 games, λ 0 rose from 55.4% to 57.9% (z = 3.6)
   and λ 0.3 from 55.7% to 58.9%.
4. **The learning rate matters most late in training.** 30,000 more games at α 0.1 made E100
   *worse* (56.7%). The same games at α 0.03 made it the best agent (60.5%; z = 5.4 against α 0.1).
   Head-to-head it beats E100 in 51.5% of 10,000 games.
5. **Size matters less.** A network four times smaller (20 hidden units) reached 57.2%, only 1.7
   points below 80 hidden units.
6. **Why the net points are small.** Our agents win more often than pubeval, but when they lose
   they are often backgammoned: 1,101 of E130small's 3,955 losses are backgammons. The likely
   reason: the network only predicts the chance of winning, so in a lost position it has no reason
   to save the gammon.

## How we evaluate

- **Opponents:**
  - `random`: any legal move;
  - `heuristic`: our hand-written scoring of hits, blots, made points, pip lead and bearing off;
  - `pubeval`: Tesauro's benchmark, the usual yardstick in the literature.
- **Final tests:**
  - The network is frozen: no learning while testing.
  - It plays 10,000 games against each opponent with test seed 2026, so every network gets
    the same dice.
  - The first move alternates.
- **Confidence intervals:** win rates come with a 95% Wilson interval, about ±1 point at 10,000
  games.
- **"Really better" means a z-test:** a two-proportion z-test with |z| > 1.96. The comparison
  tables mark runs that are "not clearly different" from the best.
- **Learning curves:** every checkpoint (every 5,000 games) plays 1,000 games against each
  opponent. These are noisier (±3 points), so conclusions use the 10,000-game tests.
- **Training luck:** two settings were trained again with a second seed (43).
- **Head-to-head matches** of 10,000 games between networks, e.g. E130small against E100.
- **Pollack & Blair-style test:** 50 separate 200-game matches against pubeval, each with its own
  fixed seed (`scripts/match200.py`), because they report single 200-game matches.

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
python scripts/evaluate_td.py final runs/h80_lam0.3_a0.03_s42_from-h80_lam0.3_a0.1_s42-g100000 --opponents td:runs/h80_lam0.3_a0.1_s42/train/games_100000.pt td:runs/h80_lam0.3_a0.1_s42/train/games_130000.pt
```

Each test writes JSON files with every count, figures and a plain-language
`test/results_summary.md` into the run folder.

**3. Compare** runs at the same number of training games (writes `runs/comparison/at_<N>_games/`):

```bash
python scripts/compare_runs.py --at 30000 --runs h40_lam0.7_a0.1_s42 h40_lam0_a0.1_s42 h80_lam0.2_a0.1_s42 h80_lam0.3_a0.1_s42 h80_lam0.3_a0.1_s43 h80_lam0.4_a0.1_s42 h80_lam0.5_a0.1_s42 h80_lam0.7_a0.1_s42 h80_lam0_a0.1_s42 h80_lam0_a0.1_s43
python scripts/compare_runs.py --at 100000 --runs h20_lam0.3_a0.1_s42 h80_lam0.3_a0.1_s42 h80_lam0_a0.1_s42
python scripts/compare_runs.py --at 130000 --runs h80_lam0.3_a0.1_s42 h80_lam0.3_a0.03_s42_from-h80_lam0.3_a0.1_s42-g100000
```

**4. The Pollack & Blair-style test** (50 matches of 200 games, several minutes per network). The
results file is never overwritten, so write to a new folder and compare with
`runs/comparison/pubeval_200game_matches/`:

```bash
python scripts/match200.py H20_h20_lam0.3_g100000 models/H20_h20_lam0.3_100k.pt repro
python scripts/match200.py E100_h80_lam0.3_g100000 models/E100_h80_lam0.3_100k.pt repro
python scripts/match200.py D100_h80_lam0_g100000 models/D100_h80_lam0_100k.pt repro
python scripts/match200.py E130small_h80_lam0.3_a0.03_g130000 models/E130small_h80_lam0.3_a0.03_130k.pt repro
```

**5. The figures of the executive summary** are drawn from the saved results, without playing any
games:

```bash
python docs/executive_summary/make_figures.py
```

Some help of AI (Claude) was taken while making the project.
