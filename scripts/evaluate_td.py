"""Test a trained TD run against fixed opponents and save the results inside the run folder.

The network is frozen while testing (no learning). All tests use the same fixed test seed by
default, so every run is tested on the same dice. Results go to runs/<run>/test/:

  curve   test EVERY checkpoint (default 1,000 games each vs random, heuristic and pubeval)
          -> learning_curve.csv, learning_curve.png/.pdf
          Only checkpoints that aren't in the CSV yet are tested, so you can re-run it while
          training is still going.

  final   test ONE checkpoint thoroughly (default: the latest, 10,000 games each vs random,
          heuristic, pubeval, and the same run's 10,000-game checkpoint)
          -> final_g030000_vs_heuristic_10000games.json (one file per opponent),
             win_types_g030000.png/.pdf, weights_heatmap_g030000.png/.pdf

Both commands rebuild test/results_summary.md, the plain-language summary of the run.

Examples:
    python scripts/evaluate_td.py curve runs/h40_lam0.7_a0.1_s42
    python scripts/evaluate_td.py final runs/h40_lam0.7_a0.1_s42
    python scripts/evaluate_td.py final runs/h40_lam0.7_a0.1_s42 --checkpoint 20000 --games 5000
    python scripts/evaluate_td.py final runs/h80_lam0.7_a0.1_s42 \\
        --opponents heuristic td:runs/h40_lam0.7_a0.1_s42/train/games_030000.pt
"""

# What this script does: it tests a trained run and saves the results in that run's test/ folder.
# "curve" = quick test of every checkpoint, to draw the learning curve (is it getting better?).
# "final" = big 10,000-game test of one checkpoint, for the numbers in the report.
# The network never learns during these tests; it only plays.

from __future__ import annotations

import sys as _sys
from pathlib import Path as _Path

# Lets the script find our code in the src/ folder next to it, even without "pip install -e .".
_sys.path.insert(0, str(_Path(__file__).resolve().parents[1] / "src"))   # use this project folder's code

import argparse
from pathlib import Path

import torch

from bgrl.agents import agent_spec
from bgrl.evaluation import play_match
from bgrl.experiments import (TEST_SEED, RunPaths, agent_label, checkpoint_games, games_tag,
                              provenance, run_paths_for_checkpoint, write_json)
from bgrl.reporting import append_curve_row, curve_row, read_curve, write_run_summary

# The fixed opponents every run is tested against.
DEFAULT_OPPONENTS = ["random", "heuristic", "pubeval"]
# In the final test, the agent also plays its own younger self from this many games,
# which shows how much it improved since then.
EARLY_GAMES = 10_000   # the "early checkpoint" opponent of the final test


# ------------------------------------------------------------ _run
# What it does: opens a run folder and checks it's a real training run.
# A real run has a config.json (the training settings) and at least one saved checkpoint.
# Inputs: path, the run folder, e.g. runs/h40_lam0.7_a0.1_s42
# Returns: a RunPaths object, which knows where every file of the run lives.
# If the folder is wrong, it stops the script with a clear message instead of crashing later.
# Used by: cmd_curve and cmd_final.
def _run(path: str) -> RunPaths:
    run = RunPaths(Path(path))
    if not run.config.exists() or not run.checkpoints():
        raise SystemExit(f"{path} is not a run folder with checkpoints (expected config.json and train/games_*.pt)")
    return run


# ------------------------------------------------------------ opponent_label
# What it does: gives each opponent a short name to use in file names.
# Examples: "random", "heuristic", "pubeval";
# a checkpoint from the same run -> "td-g010000" (the run's own agent after 10,000 games);
# a checkpoint from another run  -> its full label, so you can tell the runs apart.
# Inputs: spec (the opponent, e.g. "heuristic" or "td:<file>.pt"), run (the run being tested).
# Returns: the label as text.
# Used by: cmd_final, to name each saved result file.
def opponent_label(spec: str, run: RunPaths) -> str:
    """File-name label of an opponent: random, heuristic, td-g010000 (same run) or td-<run>-g010000."""
    # spec[3:] removes the "td:" at the front, leaving the checkpoint path.
    other = run_paths_for_checkpoint(spec[3:]) if spec.startswith("td:") else None
    # Same run folder as the agent being tested -> just say how many games it was trained for.
    if other is not None and other.root.resolve() == run.root.resolve():
        return f"td-{games_tag(checkpoint_games(spec[3:]))}"
    return agent_label(spec)


# ------------------------------------------------------------------- curve

# ------------------------------------------------------------ cmd_curve
# What it does: the "curve" command. It tests every saved checkpoint of a run against
# each opponent (1,000 games each by default) and draws the learning curve.
# Why: the learning curve shows whether the agent really gets better as training goes on.
# Steps:
#   1. read the results already in learning_curve.csv (or delete them with --overwrite)
#   2. stop if the old results used other test settings, so one curve never mixes settings
#   3. make a to-do list of (checkpoint, opponent) pairs that aren't tested yet
#   4. play each test and save its row straight away, so nothing is lost if it stops
#   5. redraw the plot and rebuild results_summary.md
# Because finished tests are skipped, it can be re-run while training is still going.
# Inputs: args, the command-line options.
def cmd_curve(args: argparse.Namespace) -> None:
    run = _run(args.run)
    # Rows already saved in learning_curve.csv.
    existing = read_curve(run)
    # --overwrite: delete the old CSV and test everything again.
    if args.overwrite and run.learning_curve.exists():
        run.learning_curve.unlink()
        existing = []
    # One learning curve = one test setting; mixing settings in one file would make it ambiguous.
    # So stop if the saved rows used a different number of test games or a different seed.
    for r in existing:
        if int(r["test_games"]) != args.games or int(r["test_seed"]) != args.seed:
            raise SystemExit(
                f"{run.learning_curve} was made with {r['test_games']} test games and seed {r['test_seed']}; "
                f"you asked for {args.games} games and seed {args.seed}. Use the same settings, "
                "or --overwrite to test every checkpoint again with the new ones.")
    # (games trained, opponent) pairs that are already tested.
    done = {(int(r["games_trained"]), r["opponent"]) for r in existing}

    # Everything still to test: each checkpoint (every --every games) against each opponent,
    # minus the pairs already in the CSV.
    todo = [(g, p, opp) for g, p in run.checkpoints() if g % args.every == 0
            for opp in args.opponents if (g, agent_label(opp)) not in done]
    print(f"{run.name}: {len(done)} results already in learning_curve.csv, {len(todo)} to test "
          f"({args.games:,} games each, test seed {args.seed})")
    # Play each test, save its row straight away (so nothing is lost if it stops), and print it.
    for i, (g, path, opp) in enumerate(todo, start=1):
        stats = play_match(f"td:{path}", opp, args.games, args.seed, progress=not args.no_progress,
                           desc=f"[{i}/{len(todo)}] {games_tag(g)} vs {opp}")
        append_curve_row(run, curve_row(stats, g, path.name, agent_label(opp)))
        lo, hi = stats.ci95
        print(f"  {games_tag(g)} vs {agent_label(opp):9s}: win {100 * stats.win_rate:5.1f}% "
              f"[{100 * lo:.1f}-{100 * hi:.1f}]  net {stats.net_points_per_game:+.3f}")

    # Draw the learning curve once there are at least 2 points (a line needs 2 points).
    rows = read_curve(run)
    if len(rows) >= 2 and not args.no_plot:
        # Imported here so matplotlib is only loaded when a plot is actually made.
        from bgrl.plots import plot_learning_curve

        plot_learning_curve(rows, run.test_dir / "learning_curve", title=f"Learning curve: {run.name}")
    # Rebuild the plain-language summary of the run.
    summary = write_run_summary(run)
    print(f"saved {run.learning_curve}\nsummary {summary}")


# ------------------------------------------------------------------- final

# ------------------------------------------------------------ cmd_final
# What it does: the "final" command, the big test of ONE checkpoint
# (the latest by default, 10,000 games per opponent). These are the numbers for the report.
# Opponents: random, heuristic, pubeval, plus the same run's early (10,000-game) checkpoint,
# which shows how much the agent improved since then.
# Steps:
#   1. pick the checkpoint and the list of opponents
#   2. for each opponent: skip it if its result file already exists, otherwise play the match
#      and save a JSON with all counts, the run's settings and where the result came from
#   3. draw the win-types bar chart and the weights heatmap
#   4. rebuild results_summary.md
# Inputs: args, the command-line options.
def cmd_final(args: argparse.Namespace) -> None:
    run = _run(args.run)
    # cps = {games trained: checkpoint file} for every checkpoint in the run.
    cps = dict(run.checkpoints())
    # Which checkpoint to test: the newest one, or the number given with --checkpoint.
    games = max(cps) if args.checkpoint == "latest" else int(args.checkpoint)
    if games not in cps:
        raise SystemExit(f"no checkpoint at {games} games; available: {sorted(cps)}")
    agent = f"td:{cps[games]}"

    # Opponents: the fixed ones, plus the same run's early checkpoint if it exists
    # and is older than the one being tested.
    opponents = list(args.opponents)
    if args.early and args.early < games and args.early in cps:
        opponents.append(f"td:{cps[args.early]}")
    # The run's training settings, saved with the results so we know what was tested.
    cfg = run.read_config()

    for opp in opponents:
        label = opponent_label(opp, run)
        path = run.final_result(games, label, args.games)
        # 10,000 games takes a while, so don't redo a test that's already saved (unless --overwrite).
        if path.exists() and not args.overwrite:
            print(f"  {path.name} already exists, skipping (use --overwrite to test again)")
            continue
        stats = play_match(agent, opp, args.games, args.seed, progress=not args.no_progress,
                           desc=f"{games_tag(games)} vs {label}")
        # Nicer names for the saved file, e.g. "td-h40_lam0.7_a0.1_s42-g030000" vs "heuristic".
        stats.agent, stats.opponent = f"td-{run.name}-{games_tag(games)}", label
        # Save all the counts plus what was tested: run, checkpoint, opponent, settings,
        # and provenance (details of how and where the result was made, so it can be traced later).
        write_json(path, {
            **stats.to_dict(),
            "run": run.name,
            "games_trained": games,
            "checkpoint": f"train/{cps[games].name}",
            "opponent_spec": opp,
            "settings": {k: cfg.get(k) for k in ("n_hidden", "lam", "alpha", "init_range", "seed")},
            "provenance": provenance(),
        }, overwrite=args.overwrite)
        print(f"  {games_tag(games)} vs {label:12s}: {stats.describe()}")

    if not args.no_plot:
        # Imported here so matplotlib and torch plots are only loaded when needed.
        from bgrl.plots import plot_weights_heatmap, plot_win_types
        from bgrl.reporting import read_final_results
        from bgrl.td.network import TDNet

        # Bar chart of wins and losses by type (single / gammon / backgammon) for each opponent.
        results = [d for d in read_final_results(run) if d["games_trained"] == games]
        if results:
            plot_win_types(sorted(results, key=lambda d: d["opponent"]), run.test_dir / f"win_types_{games_tag(games)}",
                           title=f"Wins and losses by type: {run.name} after {games:,} games")
        # Heatmap of the learned weights: shows which inputs each hidden unit pays attention to.
        net = TDNet.load(cps[games])
        plot_weights_heatmap(net.hidden.weight.detach().numpy(), net.output.weight.detach().numpy()[0],
                             run.test_dir / f"weights_heatmap_{games_tag(games)}",
                             title=f"Input → hidden weights: {run.name} after {games:,} games")
    summary = write_run_summary(run)
    print(f"summary {summary}")


# ------------------------------------------------------------ main
# What it does: the starting point of the script.
# It reads what you typed on the command line, checks it, and runs "curve" or "final".
# Options for both: --opponents, --seed, --overwrite, --threads, --no-plot, --no-progress.
# Extra for curve: --games (default 1,000) and --every.
# Extra for final: --checkpoint, --games (default 10,000) and --early.
def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    # Two sub-commands: "curve" and "final", each with its own options.
    sub = p.add_subparsers(dest="command", required=True)

    # Options for "curve".
    c = sub.add_parser("curve", help="test every checkpoint (learning curve)")
    c.add_argument("run", help="run folder, e.g. runs/h40_lam0.7_a0.1_s42")
    c.add_argument("--games", type=int, default=1_000, help="test games per checkpoint and opponent")
    c.add_argument("--every", type=int, default=1, help="only checkpoints whose game count is a multiple of this")
    c.set_defaults(func=cmd_curve)

    # Options for "final".
    f = sub.add_parser("final", help="test one checkpoint thoroughly")
    f.add_argument("run", help="run folder, e.g. runs/h40_lam0.7_a0.1_s42")
    f.add_argument("--checkpoint", default="latest", help="games trained of the checkpoint to test (default latest)")
    f.add_argument("--games", type=int, default=10_000, help="test games per opponent")
    f.add_argument("--early", type=int, default=EARLY_GAMES,
                   help="also play the same run's checkpoint at this many games (0 = don't)")
    f.set_defaults(func=cmd_final)

    # Options both commands share.
    for s in (c, f):
        s.add_argument("--opponents", nargs="+", type=agent_spec, default=DEFAULT_OPPONENTS,
                       help="random, heuristic, pubeval and/or td:<checkpoint.pt>")
        s.add_argument("--seed", type=int, default=TEST_SEED, help=f"test seed (default {TEST_SEED}, same for every run)")
        s.add_argument("--overwrite", action="store_true", help="replace existing results instead of keeping them")
        s.add_argument("--threads", type=int, default=1, help="PyTorch CPU threads")
        s.add_argument("--no-plot", action="store_true", help="skip the figures")
        s.add_argument("--no-progress", action="store_true", help="hide progress bars")

    args = p.parse_args()
    if args.games < 1:
        p.error("--games must be positive")
    # How many CPU threads PyTorch may use (1 by default; our net is tiny, so more rarely helps).
    torch.set_num_threads(args.threads)
    # Run the chosen command (cmd_curve or cmd_final).
    args.func(args)


# Only runs main() when the file is started as a script, not when it's imported.
if __name__ == "__main__":
    main()
