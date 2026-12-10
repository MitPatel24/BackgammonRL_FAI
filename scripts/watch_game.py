"""Play one game and print every turn as an ASCII board.

X = agent1 (moves 24 -> 1), O = agent2. All moves use X's point numbers; * marks a hit.
Agents: random, heuristic, pubeval, or td:<path to a saved network>.
Example: python scripts/watch_game.py --agent1 pubeval --agent2 heuristic --seed 1
"""

from __future__ import annotations

import sys as _sys
from pathlib import Path as _Path

_sys.path.insert(0, str(_Path(__file__).resolve().parents[1] / "src"))   # use this repository's src/ (works without pip install -e)

import argparse

import numpy as np

from bgrl.agents import agent_spec, make_agent
from bgrl.board import flip, initial_board
from bgrl.game import play_game
from bgrl.moves import find_play, format_moves
from bgrl.render import render


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--agent1", type=agent_spec, default="random")
    parser.add_argument("--agent2", type=agent_spec, default="heuristic")
    parser.add_argument("--seed", type=int, default=1)
    args = parser.parse_args()

    dice_seed, seed1, seed2 = np.random.SeedSequence(args.seed).spawn(3)
    agents = (make_agent(args.agent1, np.random.default_rng(seed1)),
              make_agent(args.agent2, np.random.default_rng(seed2)))
    result = play_game(agents[0], agents[1], np.random.default_rng(dice_seed), record_history=True)

    names = (f"X = agent1 ({args.agent1})", f"O = agent2 ({args.agent2})")
    print(f"{names[0]}, {names[1]}\n")
    print(render(initial_board()))
    print(f"\nOpening roll: {result.history[0].dice} -> {'X' if result.first_player == 0 else 'O'} moves first\n")

    for turn, rec in enumerate(result.history, start=1):
        symbol = "X" if rec.player == 0 else "O"
        moves = find_play(rec.board, rec.after, rec.dice)
        text = format_moves(moves, rec.board, mirror=rec.player == 1) if moves else "no legal move: turn passes"
        print(f"Turn {turn}: {symbol} rolls {rec.dice[0]}-{rec.dice[1]}: {text}")
        print(render(rec.after if rec.player == 0 else flip(rec.after)))
        print()

    print(f"{names[result.winner]} wins a {result.result_type} "
          f"({result.points} point{'s' if result.points > 1 else ''}) after {result.turns} turns.")


if __name__ == "__main__":
    main()
