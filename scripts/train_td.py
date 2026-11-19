"""Train the TD(lambda) value network by self-play and save checkpoints.

Each run gets its own folder named after its settings (see bgrl/experiments.py):

    runs/h40_lam0.7_a0.1_s42/
      config.json            settings, target games, date, git commit, library versions
      train/
        games_000000.pt      the untrained network (start of the learning curve)
        games_005000.pt ...  a checkpoint every --save-every games, plus the last one
        train_log.csv        one row every --log-every games (TD error, game length, gammons, speed)
        td_error.png / .pdf  the training log as a figure (written at the end)

Examples:
    python scripts/train_td.py --hidden 40 --lam 0.7 --alpha 0.1 --games 30000 --seed 42
    python scripts/train_td.py --hidden 80 --lam 0.7 --games 30000
    # continue an interrupted run up to 30,000 games in total (settings come from the checkpoint):
    python scripts/train_td.py --resume runs/h40_lam0.7_a0.1_s42/train/games_005000.pt --games 30000
    # a NEW run that starts from another run's network (and its dice) with a new learning rate,
    # e.g. a smaller alpha late in training; it is created next to the source run as
    # runs/h40_lam0.7_a0.05_s42_from-h40_lam0.7_a0.1_s42-g030000/
    python scripts/train_td.py --branch-from runs/h40_lam0.7_a0.1_s42/train/games_030000.pt --alpha 0.05 --games 40000

Ctrl+C saves a checkpoint before stopping, so a run can always be resumed.
Then test it with: python scripts/evaluate_td.py curve runs/h40_lam0.7_a0.1_s42
"""

from __future__ import annotations

import sys as _sys
from pathlib import Path as _Path

_sys.path.insert(0, str(_Path(__file__).resolve().parents[1] / "src"))   # use this repository's src/ (works without pip install -e)

import argparse
import csv
import json
import time
from pathlib import Path

import numpy as np
import torch
from tqdm import tqdm

from bgrl.experiments import (RUNS_DIR, RunPaths, branch_run_name, provenance, run_name,
                              run_paths_for_checkpoint)
from bgrl.td.network import DEFAULT_HIDDEN, INIT_RANGE, TDNet
from bgrl.td.train import DEFAULT_ALPHA, DEFAULT_LAMBDA, TDTrainer

LOG_FIELDS = ["games", "avg_td_error", "avg_turns", "gammon_rate", "games_per_sec", "elapsed_s"]
DEFAULT_SEED = 42


def save_checkpoint(net: TDNet, run: RunPaths, games: int, config: dict,
                    rng: np.random.Generator, elapsed_s: float) -> Path:
    path = run.checkpoint(games)
    # The dice generator state is saved too, so a resumed run continues with the same dice.
    net.save(path, extra={**config, "run": run.name, "games_trained": games, "elapsed_s": elapsed_s,
                          "rng_state": rng.bit_generator.state})
    return path


def plot_log(run: RunPaths) -> None:
    """Write train/td_error.png/.pdf from train_log.csv (skipped quietly if there is nothing to plot)."""
    if not run.train_log.exists():
        return
    rows = list(csv.DictReader(open(run.train_log, newline="")))
    if len(rows) < 2:
        return
    from bgrl.plots import plot_training_log   # matplotlib is only needed here

    plot_training_log(rows, run.train_dir / "td_error", title=f"Training log: {run.name}")


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--games", type=int, default=10_000, help="total training games (including resumed ones)")
    # Settings default to None so we can tell whether they were given together with --resume.
    p.add_argument("--hidden", type=int, default=None, help=f"hidden units (default {DEFAULT_HIDDEN})")
    p.add_argument("--lam", type=float, default=None, help=f"lambda (default {DEFAULT_LAMBDA})")
    p.add_argument("--alpha", type=float, default=None, help=f"learning rate (default {DEFAULT_ALPHA})")
    p.add_argument("--init-range", type=float, default=None, help=f"starting weights range (default {INIT_RANGE})")
    p.add_argument("--seed", type=int, default=None, help=f"random seed (default {DEFAULT_SEED})")
    p.add_argument("--save-every", type=int, default=5_000, help="checkpoint every N games")
    p.add_argument("--log-every", type=int, default=100, help="write a log row every N games")
    p.add_argument("--runs-dir", type=Path, default=RUNS_DIR, help="where run folders are created (default runs/)")
    p.add_argument("--resume", type=Path, default=None, help="checkpoint to continue from (same run, same settings)")
    p.add_argument("--branch-from", type=Path, default=None,
                   help="start a NEW run from this checkpoint's network and dice, with a new --alpha and/or --lam; "
                        "it is created next to the source run, named after its settings and its origin")
    p.add_argument("--threads", type=int, default=1, help="PyTorch CPU threads (1 is fastest for this small net)")
    p.add_argument("--no-plot", action="store_true", help="don't draw td_error.png at the end")
    p.add_argument("--no-progress", action="store_true", help="hide the progress bar")
    args = p.parse_args()
    if args.games < 1 or args.save_every < 1 or args.log_every < 1:
        p.error("--games, --save-every and --log-every must be positive")
    if args.resume is not None and args.branch_from is not None:
        p.error("use either --resume (same run) or --branch-from (new run), not both")
    return args


def main() -> None:
    args = parse_args()
    torch.set_num_threads(args.threads)

    if args.resume is not None:
        # ---- continue a run: everything comes from the checkpoint
        given = {k: getattr(args, k) for k in ("hidden", "lam", "alpha", "init_range", "seed")
                 if getattr(args, k) is not None}
        if given:
            raise SystemExit(f"--resume takes its settings from the checkpoint; remove {sorted(given)}")
        run = run_paths_for_checkpoint(args.resume)
        if run is None:
            raise SystemExit(f"{args.resume} is not a checkpoint inside a run folder (runs/<run>/train/games_N.pt)")
        net = TDNet.load(args.resume)
        extra = net.extra
        config = {k: extra[k] for k in ("n_hidden", "alpha", "lam", "init_range", "seed")}
        games_done = int(extra["games_trained"])
        elapsed_before = float(extra.get("elapsed_s", 0.0))
        rng = np.random.default_rng()
        rng.bit_generator.state = extra["rng_state"]
        newer = [g for g, _ in run.checkpoints() if g > games_done]
        if newer:
            raise SystemExit(f"{run.train_dir} already has later checkpoints {newer}; resume from the latest one")
        print(f"resuming {args.resume} at {games_done} games")
        cfg_file = run.read_config()
        cfg_file.setdefault("resumed", []).append({"from_games": games_done, **provenance()})
        cfg_file["target_games"] = args.games
        run.config.write_text(json.dumps(cfg_file, indent=2))
    elif args.branch_from is not None:
        # ---- new run starting from another run's checkpoint, with a new alpha and/or lambda
        fixed = {k: getattr(args, k) for k in ("hidden", "init_range", "seed") if getattr(args, k) is not None}
        if fixed:
            raise SystemExit(f"--branch-from keeps the network's size, starting range and seed; remove {sorted(fixed)}")
        source = run_paths_for_checkpoint(args.branch_from)
        if source is None:
            raise SystemExit(f"{args.branch_from} is not a checkpoint inside a run folder (runs/<run>/train/games_N.pt)")
        net = TDNet.load(args.branch_from)
        extra = net.extra
        before = {k: extra[k] for k in ("n_hidden", "alpha", "lam", "init_range", "seed")}
        config = {**before,
                  "alpha": args.alpha if args.alpha is not None else before["alpha"],
                  "lam": args.lam if args.lam is not None else before["lam"]}
        if config == before:
            raise SystemExit("--branch-from needs a different --alpha or --lam; "
                             "to continue with the same settings, use --resume")
        games_done = int(extra["games_trained"])
        if games_done >= args.games:
            raise SystemExit(f"the checkpoint already has {games_done} games; --games is the total, so raise it")
        rng = np.random.default_rng()
        rng.bit_generator.state = extra["rng_state"]   # the same dice the source run would roll next
        elapsed_before = 0.0                            # only this run's own computing time
        run = RunPaths(source.root.parent / branch_run_name(**config, source=source.name, from_games=games_done))
        if run.root.exists() and (run.checkpoints() or run.config.exists()):
            raise SystemExit(f"{run.root} already exists; use --resume to continue it")
        print(f"branching from {args.branch_from} at {games_done} games: alpha {before['alpha']} -> "
              f"{config['alpha']}, lambda {before['lam']} -> {config['lam']}")
        run.train_dir.mkdir(parents=True, exist_ok=True)
        run.config.write_text(json.dumps({
            "run": run.name, **config, "target_games": args.games,
            "save_every": args.save_every, "log_every": args.log_every, "num_parameters": net.num_parameters(),
            "branched_from": {"run": source.name, "games": games_done, "checkpoint": f"train/{args.branch_from.name}",
                              "alpha": before["alpha"], "lam": before["lam"]},
            **provenance()}, indent=2))
        save_checkpoint(net, run, games_done, config, rng, 0.0)   # the starting point: the source's network
    else:
        # ---- new run
        config = {
            "n_hidden": args.hidden if args.hidden is not None else DEFAULT_HIDDEN,
            "alpha": args.alpha if args.alpha is not None else DEFAULT_ALPHA,
            "lam": args.lam if args.lam is not None else DEFAULT_LAMBDA,
            "init_range": args.init_range if args.init_range is not None else INIT_RANGE,
            "seed": args.seed if args.seed is not None else DEFAULT_SEED,
        }
        run = RunPaths(args.runs_dir / run_name(**config))
        if run.root.exists() and (run.checkpoints() or run.config.exists()):
            raise SystemExit(f"{run.root} already exists; use --resume to continue it, "
                             "or change a setting (e.g. --seed) for a new run")
        # One seed -> two independent streams: starting weights, and the dice of the games.
        net_seq, game_seq = np.random.SeedSequence(config["seed"]).spawn(2)
        net = TDNet(n_hidden=config["n_hidden"], init_range=config["init_range"],
                    seed=int(net_seq.generate_state(1)[0]))
        rng = np.random.default_rng(game_seq)
        games_done = 0
        elapsed_before = 0.0
        run.train_dir.mkdir(parents=True, exist_ok=True)
        run.config.write_text(json.dumps({
            "run": run.name, **config, "target_games": args.games,
            "save_every": args.save_every, "log_every": args.log_every,
            "num_parameters": net.num_parameters(), **provenance()}, indent=2))
        save_checkpoint(net, run, 0, config, rng, 0.0)   # the untrained net: start of the learning curve

    if games_done >= args.games:
        raise SystemExit(f"already trained for {games_done} games; raise --games to train further")

    trainer = TDTrainer(net, alpha=config["alpha"], lam=config["lam"])
    print(f"run folder: {run.root}")
    print(f"settings:   hidden={config['n_hidden']} lambda={config['lam']} alpha={config['alpha']} "
          f"init=+/-{config['init_range']} seed={config['seed']} ({net.num_parameters():,} weights)")
    print(f"training:   games {games_done + 1}..{args.games}, checkpoint every {args.save_every}")

    new_log = not run.train_log.exists()
    t_start = time.perf_counter()
    window: list = []
    t_window = t_start
    last_saved = games_done

    def elapsed() -> float:
        return elapsed_before + time.perf_counter() - t_start

    with open(run.train_log, "a", newline="") as f:
        log = csv.DictWriter(f, fieldnames=LOG_FIELDS)
        if new_log:
            log.writeheader()
        bar = tqdm(total=args.games, initial=games_done, unit="game", disable=args.no_progress)
        try:
            for g in range(games_done + 1, args.games + 1):
                window.append(trainer.play_game(rng))
                games_done = g

                if g % args.log_every == 0 or g == args.games:
                    now = time.perf_counter()
                    row = {
                        "games": g,
                        "avg_td_error": f"{np.mean([s.mean_abs_td_error for s in window]):.5f}",
                        "avg_turns": f"{np.mean([s.turns for s in window]):.1f}",
                        "gammon_rate": f"{np.mean([s.points > 1 for s in window]):.3f}",
                        "games_per_sec": f"{len(window) / (now - t_window):.2f}",
                        "elapsed_s": f"{elapsed():.1f}",
                    }
                    log.writerow(row)
                    f.flush()
                    bar.set_postfix(td_err=row["avg_td_error"], gps=row["games_per_sec"])
                    window, t_window = [], now

                if g % args.save_every == 0:
                    save_checkpoint(net, run, g, config, rng, elapsed())
                    last_saved = g
                bar.update(1)
        except KeyboardInterrupt:
            bar.close()
            path = save_checkpoint(net, run, games_done, config, rng, elapsed())
            print(f"\ninterrupted: saved {path}")
            print(f"continue with: python scripts/train_td.py --resume \"{path}\" --games {args.games}")
            if not args.no_plot:
                plot_log(run)
            return
        bar.close()

    if last_saved != games_done:
        save_checkpoint(net, run, games_done, config, rng, elapsed())
    if not args.no_plot:
        plot_log(run)
    print(f"done: {games_done} games in {elapsed():.0f} s; last checkpoint {run.checkpoint(games_done)}")
    print(f"next: python scripts/evaluate_td.py curve \"{run.root}\"")


if __name__ == "__main__":
    main()
