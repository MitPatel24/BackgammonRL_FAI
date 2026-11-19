"""Compare tested runs at the same number of training games.
Reads every run's test/learning_curve.csv and writes
runs/comparison/at_<games>_games/:
    comparison_table.csv              technical: every setting and number, one row per run
    comparison_table.md               readable: the same table, averages over seeds, the best run
    learning_curves_all_runs.png/.pdf win rate vs training games, every run, vs random and heuristic
    heatmap_hidden_vs_lambda.png/.pdf hidden units x lambda grid, win rate vs heuristic

By default the runs are compared at the largest game count that every run was tested at,
so no run gets an unfair head start.

Example runs:
    python scripts/compare_runs.py
    python scripts/compare_runs.py --at 30000
    python scripts/compare_runs.py --runs h40_lam0.7_a0.1_s42 h80_lam0.7_a0.1_s42
"""

from __future__ import annotations

import sys as _sys
from pathlib import Path as _Path

_sys.path.insert(0, str(_Path(__file__).resolve().parents[1] / "src")) 
import argparse
from pathlib import Path

from bgrl.experiments import RUNS_DIR
from bgrl.reporting import write_comparison


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--runs-dir", type=Path, default=RUNS_DIR, help="folder that holds the run folders")
    p.add_argument("--at", type=int, default=None, help="compare at this many training games")
    p.add_argument("--runs", nargs="+", default=None, help="only these run folder names")
    args = p.parse_args()
    try:
        out = write_comparison(args.runs_dir, at_games=args.at, run_names=args.runs)
    except ValueError as err:
        raise SystemExit(str(err)) from None
    print(f"saved {out}")
    for f in sorted(out.iterdir()):
        print(f"  {f.name}")


if __name__ == "__main__":
    main()
