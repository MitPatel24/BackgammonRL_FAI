"""Pollack & Blair-style test: many separate 200-game matches against pubeval.

Pollack & Blair (1998) report their results as single matches of 200 games against PUBEVAL.
One 200-game match moves by about +/-7 points (95%) from luck alone, so this script plays many
separate matches (50 by default), each with its own seed and the first move alternating, and
records the wins of every match. The network is frozen (it does not learn during the test).

Writes <out_dir>/<label>_vs_<opponent>_<matches>x<games>games.json with the wins of every match,
the overall win rate (95% Wilson interval) and the lowest / median / highest match. An existing
file is never overwritten.

Example (the test behind runs/comparison/pubeval_200game_matches/):
    python scripts/match200.py E130small_h80_lam0.3_a0.03_g130000 \
        models/E130small_h80_lam0.3_a0.03_130k.pt runs/comparison/pubeval_200game_matches
Quick version for a demo (3 matches, about 1 minute):
    python scripts/match200.py demo models/E130small_h80_lam0.3_a0.03_130k.pt demo_runs --matches 3
"""

from __future__ import annotations

import sys as _sys
from pathlib import Path as _Path

_sys.path.insert(0, str(_Path(__file__).resolve().parents[1] / "src"))   # use this repository's src/ (works without pip install -e)

import argparse
import time
from pathlib import Path

from bgrl.evaluation import play_match, wilson_interval
from bgrl.experiments import TEST_SEED, provenance, write_json


def match_seeds(matches: int) -> list[int]:
    """One seed per match: 202600, 202601, ... (derived from the shared test seed 2026)."""
    return [TEST_SEED * 100 + k for k in range(matches)]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("label", help="name for this agent in the results file, e.g. E130small_h80_lam0.3_a0.03_g130000")
    parser.add_argument("checkpoint", type=Path, help="saved network (.pt), e.g. models/E130small_h80_lam0.3_a0.03_130k.pt")
    parser.add_argument("out_dir", type=Path, help="folder for the results file")
    parser.add_argument("--matches", type=int, default=50, help="number of separate matches (default 50)")
    parser.add_argument("--games", type=int, default=200, help="games per match (default 200, as Pollack & Blair)")
    parser.add_argument("--opponent", default="pubeval", help="opponent agent (default pubeval)")
    args = parser.parse_args()
    if args.matches < 1 or args.games < 1:
        parser.error("--matches and --games must be at least 1")
    if not args.checkpoint.is_file():
        parser.error(f"checkpoint not found: {args.checkpoint}")

    seeds = match_seeds(args.matches)
    start = time.time()
    wins = []
    for k, seed in enumerate(seeds, start=1):
        stats = play_match(f"td:{args.checkpoint}", args.opponent, args.games, seed)
        wins.append(stats.wins)
        print(f"{args.label}: match {k:2d}/{args.matches} seed {seed}: {stats.wins}/{args.games} won", flush=True)

    total_games = args.matches * args.games
    total = sum(wins)
    lo, hi = wilson_interval(total, total_games)
    rates = sorted(w / args.games for w in wins)
    middle = args.matches // 2
    median = rates[middle] if args.matches % 2 else (rates[middle - 1] + rates[middle]) / 2
    path = write_json(args.out_dir / f"{args.label}_vs_{args.opponent}_{args.matches}x{args.games}games.json", {
        "agent": args.label,
        "checkpoint": str(args.checkpoint).replace("\\", "/"),
        "opponent": args.opponent,
        "matches": args.matches,
        "games_per_match": args.games,
        "seeds": seeds,
        "wins_per_match": wins,
        "win_rate_per_match": [w / args.games for w in wins],
        "overall_wins": total,
        "overall_win_rate": total / total_games,
        "overall_win_rate_ci95": [lo, hi],
        "match_win_rate_min": rates[0],
        "match_win_rate_median": median,
        "match_win_rate_max": rates[-1],
        "matches_at_or_below_45pct": sum(r <= 0.45 for r in rates),
        "seconds": round(time.time() - start, 1),
        "provenance": provenance(),
    })
    print(f"{args.label}: {total}/{total_games} = {total / total_games:.1%} "
          f"(95% CI {lo:.1%}-{hi:.1%}); single {args.games}-game matches ranged "
          f"{rates[0]:.1%} to {rates[-1]:.1%}, median {median:.1%}")
    print(f"saved {path}")


if __name__ == "__main__":
    main()
