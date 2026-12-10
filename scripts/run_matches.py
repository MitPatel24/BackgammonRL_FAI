"""Play N games between two agents and print win rates (95% CI), points and speed.

The first move alternates every game, so first-move advantage cancels out.
Agents: random, heuristic, pubeval, or td:<path to a saved network>.
Example: python scripts/run_matches.py --agent1 pubeval --agent2 heuristic --games 2000 --seed 42
"""

from __future__ import annotations

import sys as _sys
from pathlib import Path as _Path

_sys.path.insert(0, str(_Path(__file__).resolve().parents[1] / "src"))   # use this repository's src/ (works without pip install -e)

import argparse
import json
import math
import time
from datetime import datetime
from pathlib import Path

import numpy as np
from tqdm import tqdm

from bgrl.agents import agent_spec, make_agent, safe_agent_filename
from bgrl.game import play_game

RESULTS_DIR = Path(__file__).resolve().parents[1] / "results"
Z_95 = 1.96


def ci95(successes: int, n: int) -> tuple[float, float]:
    """(proportion, half-width of the 95% normal-approximation interval)."""
    p = successes / n
    return p, Z_95 * math.sqrt(p * (1 - p) / n)


def run(agent1: str, agent2: str, games: int, seed: int, progress: bool = True) -> dict:
    dice_seed, seed1, seed2 = np.random.SeedSequence(seed).spawn(3)
    rng = np.random.default_rng(dice_seed)
    agents = (make_agent(agent1, np.random.default_rng(seed1)),
              make_agent(agent2, np.random.default_rng(seed2)))

    wins = [0, 0]
    by_type = [{1: 0, 2: 0, 3: 0}, {1: 0, 2: 0, 3: 0}]
    points_won = [0, 0]
    wins_moving_first = [0, 0]
    total_turns = 0

    start = time.perf_counter()
    for i in tqdm(range(games), disable=not progress, desc=f"{agent1} vs {agent2}", unit="game"):
        result = play_game(agents[0], agents[1], rng, first_player=i % 2)
        w = result.winner
        wins[w] += 1
        by_type[w][result.points] += 1
        points_won[w] += result.points
        wins_moving_first[w] += result.first_player == w
        total_turns += result.turns
    elapsed = time.perf_counter() - start

    def side(k: int) -> dict:
        p, half = ci95(wins[k], games)
        return {
            "agent": [agent1, agent2][k],
            "wins": wins[k],
            "win_rate": p,
            "win_rate_ci95": [p - half, p + half],
            "points_per_game": points_won[k] / games,
            "net_points_per_game": (points_won[k] - points_won[1 - k]) / games,
            "single_rate": by_type[k][1] / games,
            "gammon_rate": by_type[k][2] / games,
            "backgammon_rate": by_type[k][3] / games,
            "wins_when_moving_first": wins_moving_first[k],
        }

    return {
        "agent1": agent1,
        "agent2": agent2,
        "games": games,
        "seed": seed,
        "first_move": "alternating (agent1 starts even-numbered games)",
        "results": [side(0), side(1)],
        "avg_turns_per_game": total_turns / games,
        "seconds": elapsed,
        "games_per_second": games / elapsed,
        "timestamp": datetime.now().isoformat(timespec="seconds"),
    }


def print_report(stats: dict) -> None:
    n = stats["games"]
    print(f"\n{stats['agent1']} (agent1) vs {stats['agent2']} (agent2): {n} games, seed {stats['seed']}")
    print(f"First move alternates every game.\n")
    header = f"{'':22s}{'agent1: ' + stats['agent1']:>22s}{'agent2: ' + stats['agent2']:>22s}"
    print(header)
    print("-" * len(header))
    a, b = stats["results"]

    def row(label, fmt, key):
        print(f"{label:22s}{fmt(a[key]):>22s}{fmt(b[key]):>22s}")

    pct = lambda v: f"{100 * v:.2f}%"
    row("wins", str, "wins")
    print(f"{'win rate (95% CI)':22s}"
          + "".join(f"{100 * s['win_rate']:>8.2f}% +/- {100 * (s['win_rate_ci95'][1] - s['win_rate']):.2f}%".rjust(22)
                    for s in (a, b)))
    row("points per game", lambda v: f"{v:.3f}", "points_per_game")
    row("net points per game", lambda v: f"{v:+.3f}", "net_points_per_game")
    row("single wins", pct, "single_rate")
    row("gammon wins", pct, "gammon_rate")
    row("backgammon wins", pct, "backgammon_rate")
    row("wins moving first", str, "wins_when_moving_first")
    print("-" * len(header))
    print(f"average game length:  {stats['avg_turns_per_game']:.1f} turns (both players)")
    print(f"speed:                {stats['games_per_second']:.1f} games/s ({stats['seconds']:.1f} s total)")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--agent1", type=agent_spec, default="random")
    parser.add_argument("--agent2", type=agent_spec, default="heuristic")
    parser.add_argument("--games", type=int, default=1000)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--save", action="store_true", help="also write results/<agent1>_vs_<agent2>_...json")
    parser.add_argument("--no-progress", action="store_true", help="hide the progress bar")
    args = parser.parse_args()

    stats = run(args.agent1, args.agent2, args.games, args.seed, progress=not args.no_progress)
    print_report(stats)
    if args.save:
        RESULTS_DIR.mkdir(exist_ok=True)
        path = RESULTS_DIR / (
            f"{safe_agent_filename(args.agent1)}_vs_{safe_agent_filename(args.agent2)}"
            f"_{args.games}g_seed{args.seed}.json"
        )
        path.write_text(json.dumps(stats, indent=2))
        print(f"saved {path}")


if __name__ == "__main__":
    main()
