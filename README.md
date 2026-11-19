# BackgammonRL

A backgammon game engine and agents for CS 5100 (Foundations of AI, Northeastern).
The project's goal is an agent that learns to play backgammon by playing against itself,
following Gerald Tesauro's TD-Gammon (1992). Phase 1 is a complete, tested game engine,
baseline agents, the TD-Gammon board encoding, match scripts and a GUI. Phase 2 adds
pubeval, Tesauro's published benchmark player, and plays a saved network as `td:<path>`.

## What you can do with it

- **Play backgammon** against a computer agent in a desktop window.
- **Watch two agents play** each other, move by move.
- **Run thousands of games** between agents and get win rates with 95% confidence intervals.
- **Open the rule book**, which shows every rule and a checklist that tests the engine against each one.

## How to run it

### 1. Install

You need **Python 3.11 or newer** ([python.org](https://www.python.org/downloads/)) and **Git**.

```bash
git clone https://github.com/MitPatel24/BackgammonRL_FAI.git
cd BackgammonRL_FAI
python -m venv .venv
```

Activate the virtual environment:

| Windows (PowerShell) | macOS / Linux |
|---|---|
| `.venv\Scripts\activate` | `source .venv/bin/activate` |

Then install the packages:

```bash
pip install -r requirements.txt
pip install -e .
```

The first install takes a few minutes (PyTorch is a large download).
On Linux the GUI may also need `sudo apt install python3-tk`.

### 2. Check that it works

```bash
pytest
```

All tests should pass (about 30–60 seconds).

### 3. Play in the GUI

```bash
python play_backgammon.py
```

On Windows you can also double-click `play_backgammon.py`.

- **Play vs agent:**
  - You are **X** (the light checkers) and move from point 24 down to 1.
  - Click one of your checkers, then a highlighted point. The tray on the right bears off.
  - Ctrl+Z undoes a move.
  - The **Move delay** slider sets how fast the agent plays.
- **Watch AI vs AI:** pick two agents, then step with ← → or auto-play with the space bar.
- **Rules** button (book icon, or F1): the rule book and the rule checklist.

Agents to choose from: `random`, `heuristic`, and `pubeval`. A saved network appears as
`td:<path>` when a `.pt` file is under `models/`, `runs/`, or `checkpoints/`. Picking an agent starts a new game.

### 4. Run matches from the terminal

```bash
# 10,000 games between two agents: win rates, points per game, gammons, speed
python scripts/run_matches.py --agent1 random --agent2 heuristic --games 10000 --seed 42

# pubeval (the published benchmark) against the hand-written heuristic
python scripts/run_matches.py --agent1 pubeval --agent2 heuristic --games 2000 --seed 42

# a saved network against pubeval. The path is whatever training wrote.
python scripts/run_matches.py --agent1 td:runs/<run>/games_030000.pt --agent2 pubeval --games 10000 --seed 2026

# add --save to also write the results to results/<agent1>_vs_<agent2>_...json

# one game printed turn by turn
python scripts/watch_game.py --agent1 pubeval --agent2 heuristic --seed 1
```

The same `--seed` always gives the same dice, so results can be reproduced exactly.

## How it works

- **Board:** a list of 28 numbers, always seen from the side of the player whose turn it is (points 1–24, both bars, both borne-off counts). After each turn the board is flipped to the other player's view, so every rule is written only once.
- **Moves:** for each roll the engine lists every legal end position, applying all the rules: blocked points, hitting, entering from the bar, bearing off, using as many dice as possible, and the larger-die rule. An agent only has to pick one of these positions.
- **Dice:** always random and fair. Agents never influence them.
- **Scoring:** 1 point for a single win, 2 for a gammon, 3 for a backgammon. There is no doubling cube.
- **Encoding:** any board can be turned into Tesauro's 198 TD-Gammon inputs (`encoding.py`).

## Agents

| Agent | How it chooses a move |
|---|---|
| `random` | Any legal move, at random. The weakest opponent, and a good stress test for the engine |
| `heuristic` | Scores each move (+2 per hit, −1 per blot, +1 per made point, +0.1 per pip of lead, +0.5 per checker borne off) and plays the best |
| `pubeval` | Tesauro's 1993 benchmark. 122 hand-tuned features, with one weight vector for races and one for contact |
| `td:<path>` | A trained value network loaded from that `.pt` file. It plays the legal end position with the highest win probability |

## Results

10,000 games per pairing (`--seed 42`, first move alternating), from `scripts/run_matches.py`:

| Match | Win rate | Points per game |
|---|---|---|
| random vs random | 50.7% vs 49.3% | 0.96 vs 0.93 |
| random vs heuristic | 0.7% vs **99.3%** | 0.01 vs 2.50 |

Two random agents split evenly, which shows the engine is fair. The heuristic agent wins
almost every game against random.

Pubeval against that heuristic, 2,000 games (`--seed 42`, first move alternating):

| Match | Win rate (95% CI) | Points per game |
|---|---|---|
| pubeval vs heuristic | **73.8%** ± 1.9% vs 26.2% | 1.073 vs 0.318 |

Pubeval's net points are +0.754 per game. A trained network is compared with pubeval the
same way; the command and the reading of that match are in [docs/code_guide.md](docs/code_guide.md).

## Project structure

```
play_backgammon.py     starts the GUI
src/bgrl/
  board.py             board, single moves, scoring
  moves.py             all legal moves for a roll
  game.py              plays a full game between two agents
  encoding.py          board -> Tesauro's 198 inputs
  agents/              random, heuristic, and pubeval; td:<path> loads a saved network
  rulebook.py          rule book text and rule checks
  interactive.py       human turns in the GUI
  gui/                 the desktop app (Tkinter)
scripts/               run_matches.py, watch_game.py
tests/                 automated tests (pytest)
docs/code_guide.md     pubeval port, and learned agent vs pubeval
```

Some help of AI (Claude) was taken while making the project.
