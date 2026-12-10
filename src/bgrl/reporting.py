"""Result files for one run, the plain-language summary, and the comparison of several runs.

Two formats for every result, as agreed for the report:
- technical: CSV / JSON with every count and rate (re-plottable, exact numbers for tables);
- readable: results_summary.md (per run) and comparison_table.md (all runs), in sentences and tables.

The summaries are rebuilt from the CSV/JSON files every time, so they can never disagree with them.
"""

from __future__ import annotations

import csv
import json
import statistics
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

from bgrl.evaluation import Z_95, MatchStats, two_proportion_z
from bgrl.experiments import (COMPARISON_DIR_NAME, TEST_SEED, RunPaths, games_tag, list_runs,
                              parse_run_name)

COMPARED_OPPONENTS = ("random", "heuristic", "pubeval")
# Runs are ranked by the strongest opponent they were all tested against (pubeval is the published one).
RANK_OPPONENTS = ("pubeval", "heuristic")
# A training-log interval this many times slower (per game) than the median one is a pause, e.g. sleep.
PAUSE_FACTOR = 5.0

CURVE_FIELDS = [
    "games_trained", "opponent", "test_games", "test_seed", "wins", "losses", "win_rate",
    "ci95_low", "ci95_high", "won_single", "won_gammon", "won_backgammon", "lost_single",
    "lost_gammon", "lost_backgammon", "points_per_game", "net_points_per_game", "avg_turns",
    "checkpoint",
]


# learning curve

def curve_row(stats: MatchStats, games_trained: int, checkpoint: str, opponent_label: str) -> dict:
    """One learning_curve.csv row: a checkpoint tested against one opponent."""
    d = stats.to_dict()
    return {
        "games_trained": games_trained,
        "opponent": opponent_label,
        "test_games": stats.games,
        "test_seed": stats.seed,
        "wins": stats.wins,
        "losses": stats.losses,
        "win_rate": f"{stats.win_rate:.4f}",
        "ci95_low": f"{d['win_rate_ci95'][0]:.4f}",
        "ci95_high": f"{d['win_rate_ci95'][1]:.4f}",
        "won_single": stats.won[1], "won_gammon": stats.won[2], "won_backgammon": stats.won[3],
        "lost_single": stats.lost[1], "lost_gammon": stats.lost[2], "lost_backgammon": stats.lost[3],
        "points_per_game": f"{stats.points_per_game:.4f}",
        "net_points_per_game": f"{stats.net_points_per_game:.4f}",
        "avg_turns": f"{stats.avg_turns:.1f}",
        "checkpoint": checkpoint,
    }


def read_curve(run: RunPaths) -> list[dict]:
    if not run.learning_curve.exists():
        return []
    with open(run.learning_curve, newline="") as f:
        return list(csv.DictReader(f))


def append_curve_row(run: RunPaths, row: dict) -> None:
    """Add one row, writing the header if the file is new (saved row by row, so nothing is lost on Ctrl+C)."""
    run.test_dir.mkdir(parents=True, exist_ok=True)
    new = not run.learning_curve.exists()
    with open(run.learning_curve, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=CURVE_FIELDS)
        if new:
            w.writeheader()
        w.writerow(row)


def read_train_log(run: RunPaths) -> list[dict]:
    if not run.train_log.exists():
        return []
    with open(run.train_log, newline="") as f:
        return list(csv.DictReader(f))


def read_final_results(run: RunPaths) -> list[dict]:
    return [json.loads(p.read_text()) for p in run.final_results()]


# helper functions

def _pct(rate: float, low: float | None = None, high: float | None = None) -> str:
    """69.9% [67.0–72.7]: the win rate and its 95% Wilson interval (not symmetric near 0%/100%)."""
    s = f"{100 * rate:.1f}%"
    if low is not None and high is not None:
        s += f" [{100 * low:.1f}–{100 * high:.1f}]"
    return s


def _sgb(row: dict, side: str) -> str:
    return f"{int(row[f'{side}_single']):,} / {int(row[f'{side}_gammon']):,} / {int(row[f'{side}_backgammon']):,}"


def training_time(log: list[dict], games: int | None = None, start_games: int = 0) -> dict | None:
    """Computing time of the training up to ``games`` (default: the whole log), without pauses.
    The log has one row every N games with the elapsed wall-clock time, which also counts time the
    computer was asleep. A log interval that took more than PAUSE_FACTOR times longer per game than
    the median interval is counted at the median speed instead; the removed time is reported as
    ``paused_seconds``. ``start_games`` is where the run's own training began (a run branched from
    another run's checkpoint starts there, at 0 seconds). Returns {"games", "trained_games",
    "seconds", "paused_seconds", "games_per_sec"} or None.
    """
    points = [(int(r["games"]), float(r["elapsed_s"])) for r in log
              if games is None or int(r["games"]) <= games]
    if not points:
        return None
    steps, prev = [], (start_games, 0.0)
    for g, t in points:
        if g > prev[0] and t >= prev[1]:  # skips the jump back after a resume from an older checkpoint
            steps.append((g - prev[0], t - prev[1]))
        prev = (g, t)
    median = statistics.median(t / g for g, t in steps) if steps else 0.0
    active = paused = 0.0
    for g, t in steps:
        if median > 0 and t / g > PAUSE_FACTOR * median:
            active += g * median
            paused += t - g * median
        else:
            active += t
    done = points[-1][0]
    trained = done - start_games
    return {"games": done, "trained_games": trained, "seconds": active, "paused_seconds": paused,
            "games_per_sec": trained / active if active > 0 else 0.0}


def _branch(cfg: dict) -> dict:
    """{"run", "games", ...} if the run started from another run's checkpoint, else {}."""
    return cfg.get("branched_from") or {}


def _minutes(seconds: float) -> str:
    return f"{seconds / 60:.1f} min" if seconds < 3600 else f"{seconds / 3600:.2f} h"


# run summary

def write_run_summary(run: RunPaths) -> Path:
    """(Re)write test/results_summary.md from the run's config, training log, curve and final tests."""
    cfg = run.read_config()
    log = read_train_log(run)
    curve = read_curve(run)
    finals = read_final_results(run)
    cps = run.checkpoints()
    lines = [
        f"# Results: {run.name}",
        "",
        f"*Generated {datetime.now():%Y-%m-%d %H:%M} from the CSV/JSON files in this folder "
        "(rebuilt after every test; don't edit by hand).*",
        "",
        "## Settings",
        "",
        "| Hidden units | λ (lambda) | α (learning rate) | Starting weights | Training seed | Weights |",
        "|---|---|---|---|---|---|",
        f"| {cfg.get('n_hidden', '?')} | {cfg.get('lam', '?')} | {cfg.get('alpha', '?')} | "
        f"± {cfg.get('init_range', '?')} | {cfg.get('seed', '?')} | {cfg.get('num_parameters', '?')} |",
        "",
        f"Code version: git `{cfg.get('git_commit', 'unknown')}`, started {cfg.get('date', 'unknown')}.",
        "",
    ]
    branch = _branch(cfg)
    if branch:
        lines += [
            f"**Started from another run:** the network of `{branch['run']}` after {branch['games']:,} training "
            f"games, with the same dice that run would have rolled next, and α {branch.get('alpha')} → "
            f"{cfg.get('alpha')}, λ {branch.get('lam')} → {cfg.get('lam')}. Its game counts continue from "
            f"{branch['games']:,}.",
            "",
        ]
    lines += ["## Training", ""]
    if log:
        last = log[-1]
        t = training_time(log, start_games=int(branch.get("games", 0)))
        pauses = (f"; {_minutes(t['paused_seconds'])} of pauses, such as the computer sleeping, are not counted"
                  if t["paused_seconds"] >= 60 else "")
        span = f" (games {branch['games']:,} → {t['games']:,})" if branch else ""
        lines += [
            f"Trained by self-play for **{t['trained_games']:,} games**{span} in {_minutes(t['seconds'])} of "
            f"computing (about {t['games_per_sec']:.1f} games per second{pauses}). The speed depends on what "
            "else the computer was doing, so compare times between runs only roughly.",
            f"Checkpoints saved at: {', '.join(f'{g:,}' for g, _ in cps)} games.",
            f"Average |TD error| in the last logged games: {float(last['avg_td_error']):.4f} "
            "(a diagnostic: it shows learning is active, not how strong the agent is). "
            "Figure: `train/td_error.png`.",
        ]
    else:
        lines.append("No training log yet.")
    lines.append("")

    lines += ["## Learning curve", ""]
    if curve:
        tg = sorted({int(r["test_games"]) for r in curve})
        seeds = sorted({int(r["test_seed"]) for r in curve})
        lines += [
            f"Every checkpoint was tested with the network frozen: {'/'.join(f'{g:,}' for g in tg)} games "
            f"against each opponent, test seed {'/'.join(map(str, seeds))}, first move alternating. "
            "Figure: `test/learning_curve.png`.",
            "",
        ]
        by_opp = defaultdict(list)
        for r in curve:
            by_opp[r["opponent"]].append(r)
        for opp, rows in by_opp.items():
            rows.sort(key=lambda r: int(r["games_trained"]))
            first, best, last = rows[0], max(rows, key=lambda r: float(r["win_rate"])), rows[-1]
            lines.append(
                f"- **vs {opp}:** {_pct(float(first['win_rate']))} after {int(first['games_trained']):,} games → "
                f"{_pct(float(last['win_rate']))} after {int(last['games_trained']):,} games "
                f"(best {_pct(float(best['win_rate']))} at {int(best['games_trained']):,}).")
        lines += [
            "",
            "| Games trained | Opponent | Win rate (95% CI) | Won single / gammon / backgammon "
            "| Lost single / gammon / backgammon | Net points per game |",
            "|---:|---|---:|---:|---:|---:|",
        ]
        for r in sorted(curve, key=lambda r: (int(r["games_trained"]), r["opponent"])):
            lines.append(
                f"| {int(r['games_trained']):,} | {r['opponent']} | "
                f"{_pct(float(r['win_rate']), float(r['ci95_low']), float(r['ci95_high']))} | "
                f"{_sgb(r, 'won')} | {_sgb(r, 'lost')} | {float(r['net_points_per_game']):+.3f} |")
    else:
        lines.append(f"Not tested yet. Run: `python scripts/evaluate_td.py curve \"{run.root}\"`")
    lines.append("")

    lines += ["## Final tests", ""]
    if finals:
        for d in sorted(finals, key=lambda d: (d["games_trained"], d["opponent"])):
            s = MatchStats.from_dict(d)
            s.agent = f"the agent (after {d['games_trained']:,} training games)"
            lines += [f"**vs {d['opponent']}** (test seed {d['seed']}): {s.describe()}", ""]
        lines += [
            "| Games trained | Opponent | Test games | Win rate (95% CI) | Won S / G / B | Lost S / G / B "
            "| Points per game | Net points per game |",
            "|---:|---|---:|---:|---:|---:|---:|---:|",
        ]
        for d in sorted(finals, key=lambda d: (d["games_trained"], d["opponent"])):
            w, l = d["won"], d["lost"]
            lo, hi = d["win_rate_ci95"]
            lines.append(
                f"| {d['games_trained']:,} | {d['opponent']} | {d['games']:,} | {_pct(d['win_rate'], lo, hi)} | "
                f"{w['single']:,} / {w['gammon']:,} / {w['backgammon']:,} | "
                f"{l['single']:,} / {l['gammon']:,} / {l['backgammon']:,} | "
                f"{d['points_per_game']:.3f} | {d['net_points_per_game']:+.3f} |")
        lines += ["", "S / G / B = single / gammon / backgammon (worth 1 / 2 / 3 points)."]
    else:
        lines.append(f"Not run yet. Run: `python scripts/evaluate_td.py final \"{run.root}\"`")
    lines.append("")

    lines += [
        "## Files",
        "",
        "| File | Contents |",
        "|---|---|",
        "| `config.json` | settings, date, git commit, library versions |",
        "| `train/games_NNNNNN.pt` | network after NNNNNN training games |",
        "| `train/train_log.csv`, `train/td_error.png` | training diagnostics |",
        "| `test/learning_curve.csv`, `.png` | every checkpoint vs each opponent |",
        "| `test/final_gNNNNNN_vs_<opponent>_<N>games.json` | one final test (all counts and rates) |",
        "| `test/win_types_gNNNNNN.png` | wins and losses split by single / gammon / backgammon |",
        "| `test/weights_heatmap_gNNNNNN.png` | what the hidden units look at on the board |",
        "",
    ]
    run.test_dir.mkdir(parents=True, exist_ok=True)
    run.summary.write_text("\n".join(lines), encoding="utf-8")
    return run.summary


# comparison

def common_games(runs: list[RunPaths], opponent: str = "heuristic") -> int | None:
    """Number of training games to compare the runs at.
    The largest count at which every run has a learning-curve point vs ``opponent``. If there is
    none (e.g. a run branched from another run only has points from 100,000 games on), the count
    the most runs share, largest first; runs without it are left out of that comparison.
    """
    sets = [{int(r["games_trained"]) for r in read_curve(run) if r["opponent"] == opponent} for run in runs]
    sets = [s for s in sets if s]
    if not sets:
        return None
    common = set.intersection(*sets)
    if common:
        return max(common)
    shared = Counter(g for s in sets for g in s)
    return max(shared, key=lambda g: (shared[g], g))


def _finals_at(run: RunPaths, at_games: int) -> dict[str, dict]:
    """The run's largest final test per opponent at ``at_games``, played with the shared test seed."""
    best: dict[str, dict] = {}
    for d in read_final_results(run):
        if d.get("games_trained") != at_games or d.get("seed") != TEST_SEED:
            continue
        if d["opponent"] not in best or d["games"] > best[d["opponent"]]["games"]:
            best[d["opponent"]] = d
    return best


def comparison_rows(runs: list[RunPaths], at_games: int) -> list[dict]:
    """One row per run: settings + test results at ``at_games`` training games.
    Per opponent, the run's final test at that checkpoint is used when there is one (10,000 games, so
    about three times narrower intervals); otherwise its learning-curve point. ``<opponent>_source``
    says which ("final" or "curve").
    """
    rows = []
    for run in runs:
        cfg = run.read_config() or parse_run_name(run.name) or {}
        curve = {(int(r["games_trained"]), r["opponent"]): r for r in read_curve(run)}
        finals = _finals_at(run, at_games)
        branch = _branch(cfg)
        row = {
            "run": run.name, "n_hidden": cfg.get("n_hidden"), "lam": cfg.get("lam"),
            "alpha": cfg.get("alpha"), "init_range": cfg.get("init_range"), "seed": cfg.get("seed"),
            "branched_from": f"{branch['run']}-{games_tag(branch['games'])}" if branch else "",
            "games_trained": at_games,
        }
        for opp in COMPARED_OPPONENTS:
            d, r = finals.get(opp), curve.get((at_games, opp))
            if d is not None:
                w, l = d["won"], d["lost"]
                row.update({
                    f"{opp}_source": "final",
                    f"{opp}_test_games": int(d["games"]),
                    f"{opp}_wins": int(w["single"] + w["gammon"] + w["backgammon"]),
                    f"{opp}_win_rate": float(d["win_rate"]),
                    f"{opp}_ci95_low": float(d["win_rate_ci95"][0]),
                    f"{opp}_ci95_high": float(d["win_rate_ci95"][1]),
                    f"{opp}_net_points": float(d["net_points_per_game"]),
                    f"{opp}_won_sgb": f"{w['single']:,} / {w['gammon']:,} / {w['backgammon']:,}",
                    f"{opp}_lost_sgb": f"{l['single']:,} / {l['gammon']:,} / {l['backgammon']:,}",
                })
            elif r is not None:
                row.update({
                    f"{opp}_source": "curve",
                    f"{opp}_test_games": int(r["test_games"]),
                    f"{opp}_wins": int(r["wins"]),
                    f"{opp}_win_rate": float(r["win_rate"]),
                    f"{opp}_ci95_low": float(r["ci95_low"]),
                    f"{opp}_ci95_high": float(r["ci95_high"]),
                    f"{opp}_net_points": float(r["net_points_per_game"]),
                    f"{opp}_won_sgb": _sgb(r, "won"),
                    f"{opp}_lost_sgb": _sgb(r, "lost"),
                })
        t = training_time(read_train_log(run), at_games, start_games=int(_branch(cfg).get("games", 0)))
        if t:
            row["train_seconds"] = round(t["seconds"], 1)
            row["paused_seconds"] = round(t["paused_seconds"], 1)
            row["games_per_sec"] = round(t["games_per_sec"], 2)
        rows.append(row)
    return rows


def _group_key(row: dict) -> tuple:
    return row["n_hidden"], row["lam"], row["alpha"], row["init_range"]


def _best_names(rows: list[dict], rank: str | None, limit: int) -> list[str]:
    """Names of up to ``limit`` runs, best first by win rate (then net points) vs ``rank``.

    Runs without a result against ``rank`` come last, in their original order.
    """
    def key(r: dict) -> tuple:
        if rank and f"{rank}_win_rate" in r:
            return r[f"{rank}_win_rate"], r[f"{rank}_net_points"]
        return -1.0, float("-inf")
    return [r["run"] for r in sorted(rows, key=key, reverse=True)][:limit]


def write_comparison(runs_dir: str | Path, at_games: int | None = None,
                     run_names: list[str] | None = None) -> Path:
    """Compare runs at the same number of training games; writes runs/comparison/at_NNNNNN_games/."""
    from bgrl.plots import SERIES, plot_hparam_heatmap, plot_runs_comparison

    runs = [r for r in list_runs(runs_dir) if r.learning_curve.exists()]
    if run_names:
        runs = [r for r in runs if r.name in run_names]
    if not runs:
        raise ValueError(f"no tested runs in {runs_dir} (run scripts/evaluate_td.py curve <run> first)")
    if at_games is None:
        at_games = common_games(runs)
        if at_games is None:
            raise ValueError("the runs have no checkpoint in common; pass --at GAMES or test more checkpoints")
    left_out = [r.name for r in runs if not any(int(x["games_trained"]) == at_games for x in read_curve(r))]
    runs = [r for r in runs if r.name not in left_out]
    if not runs:
        raise ValueError(f"no run has a learning-curve point at {at_games:,} games")
    rows = comparison_rows(runs, at_games)
    out = Path(runs_dir) / COMPARISON_DIR_NAME / f"at_{at_games:06d}_games"
    out.mkdir(parents=True, exist_ok=True)
    # ---- technical table
    fields = list(dict.fromkeys(k for row in rows for k in row))
    with open(out / "comparison_table.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    # ---- ranking opponent: the strongest one the runs were tested against
    rank = next((o for o in RANK_OPPONENTS if any(f"{o}_win_rate" in r for r in rows)), None)
    ranked = [r for r in rows if rank and f"{rank}_win_rate" in r]
    # ---- groups: same settings, different training seeds
    groups = defaultdict(list)
    for row in ranked:
        groups[_group_key(row)].append(row)
    # ---- readable table
    best = max(ranked, key=lambda r: (r[f"{rank}_win_rate"], r[f"{rank}_net_points"])) if ranked else None
    sgb = rank or "heuristic"
    md = [
        f"# Comparison of runs after {at_games:,} training games",
        "",
        f"*Generated {datetime.now():%Y-%m-%d %H:%M} from each run's final tests at this checkpoint where it "
        "has them, otherwise from its learning curve (`test/learning_curve.csv`); the Test games column "
        f"says how many games each number is based on. Runs included: {', '.join(r['run'] for r in rows)}."
        + (f" Left out (not tested at {at_games:,} games): {', '.join(left_out)}." if left_out else "") + "*",
        "",
        "Every run was tested with its network frozen, the same test seed and the first move alternating. "
        "The brackets show the range test luck allows (95% confidence); runs that differ only in their "
        "training seed show how much luck in training matters.",
        "",
        "| Run | Hidden | λ | α | Seed | Test games | vs random | vs heuristic | vs pubeval | "
        f"Net points vs heuristic | Net points vs pubeval | vs {sgb}: won S / G / B | lost S / G / B | "
        "Training time |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for r in rows:
        def win(opp: str) -> str:
            if f"{opp}_win_rate" not in r:
                return "—"
            return _pct(r[f"{opp}_win_rate"], r[f"{opp}_ci95_low"], r[f"{opp}_ci95_high"])

        def net(opp: str) -> str:
            return f"{r[f'{opp}_net_points']:+.3f}" if f"{opp}_net_points" in r else "—"

        tests = sorted({r[f"{o}_test_games"] for o in COMPARED_OPPONENTS if f"{o}_test_games" in r})
        time_ = _minutes(r["train_seconds"]) if "train_seconds" in r else "—"
        md.append(
            f"| {r['run']} | {r['n_hidden']} | {r['lam']} | {r['alpha']} | {r['seed']} | "
            f"{' / '.join(f'{n:,}' for n in tests) or '—'} | {win('random')} | {win('heuristic')} | "
            f"{win('pubeval')} | {net('heuristic')} | {net('pubeval')} | {r.get(f'{sgb}_won_sgb', '—')} | "
            f"{r.get(f'{sgb}_lost_sgb', '—')} | {time_} |")
    if any(len(g) > 1 for g in groups.values()):
        md += ["", "### Same settings, different training seeds", "",
               f"| Hidden | λ | α | Seeds | vs {rank}: mean win rate (± std) | Net points vs {rank} (± std) |",
               "|---:|---:|---:|---:|---:|---:|"]
        for (h, lam, a, _i), g in sorted(groups.items()):
            wr = [x[f"{rank}_win_rate"] for x in g]
            npg = [x[f"{rank}_net_points"] for x in g]
            sd = lambda v: statistics.stdev(v) if len(v) > 1 else 0.0
            md.append(f"| {h} | {lam} | {a} | {len(g)} | {100 * statistics.mean(wr):.1f}% ± {100 * sd(wr):.1f} "
                      f"| {statistics.mean(npg):+.3f} ± {sd(npg):.3f} |")
    if best:
        tied, behind = [], []
        for r in ranked:
            if r is not best:
                z = two_proportion_z(best[f"{rank}_wins"], best[f"{rank}_test_games"],
                                     r[f"{rank}_wins"], r[f"{rank}_test_games"])
                (behind if z > Z_95 else tied).append(r["run"])
        md += ["", f"**Best run at {at_games:,} games:** {best['run']} "
               f"({_pct(best[f'{rank}_win_rate'])} vs {rank}, {best[f'{rank}_net_points']:+.3f} net points per "
               f"game; ranked by win rate vs {rank}, then net points)."]
        if tied:
            md += ["", "Not clearly different from the best (the gap is within test luck; two-proportion z-test "
                   f"at 95%): {', '.join(tied)}."]
        if behind:
            md += ["", f"Clearly behind the best: {', '.join(behind)}."]
    md += ["", "S / G / B = single / gammon / backgammon. Brackets: 95% confidence interval "
           "(Wilson score interval). Training time: computing time without pauses (such as the computer "
           "sleeping); it depends on what else the computer was doing, so compare it only roughly.", ""]
    if any(r["branched_from"] for r in rows):
        md += ["Runs named `..._from-<run>-gNNNNNN` started from that run's network after NNNNNN training games "
               "(same dice, new setting); their training time counts only their own games.", ""]

    # ---- figures
    figures = []
    # the palette has len(SERIES) colours that stay distinguishable: with more runs, plot the best ones
    shown = runs if len(runs) <= len(SERIES) else [
        next(run for run in runs if run.name == name) for name in _best_names(rows, rank, len(SERIES))]
    every = len(shown) == len(runs)
    curves = {run.name: [x for x in read_curve(run) if int(x["games_trained"]) <= at_games] for run in shown}
    tested = {x["opponent"] for c in curves.values() for x in c}
    plot_runs_comparison(curves, out / "learning_curves_all_runs",
                         title=(f"Learning curves of all runs (up to {at_games:,} games)" if every else
                                f"Learning curves of the {len(shown)} best runs (up to {at_games:,} games)"),
                         opponents=[o for o in COMPARED_OPPONENTS if o in tested])
    figures.append("`learning_curves_all_runs.png`: win rate vs training games, " +
                   ("every run" if every else
                    f"the {len(shown)} best runs by win rate vs {rank} (the table has all {len(runs)})"))
    # heatmap: the (alpha, init) setting most runs share, so only hidden and lambda vary
    if groups:
        common = Counter((k[2], k[3]) for k in groups).most_common(1)[0][0]
        cells = {}
        for (h, lam, a, i), g in groups.items():
            if (a, i) == common:
                cells[(h, lam)] = (100 * statistics.mean(x[f"{rank}_win_rate"] for x in g), len(g))
        if len(cells) >= 2:
            plot_hparam_heatmap(cells, out / "heatmap_hidden_vs_lambda",
                                title=f"Win rate vs {rank} after {at_games:,} games (α = {common[0]})",
                                value_label=f"Win rate vs {rank} (%); 50 = as strong as {rank}", center=50.0)
            figures.append(f"`heatmap_hidden_vs_lambda.png`: hidden units × λ, win rate vs {rank} "
                           "(mean over training seeds; the colour scale is centred on 50%)")
    if figures:
        md += ["## Figures", ""] + [f"- {f}" for f in figures] + [""]
    (out / "comparison_table.md").write_text("\n".join(md), encoding="utf-8")
    return out


__all__ = ["CURVE_FIELDS", "curve_row", "read_curve", "append_curve_row", "read_train_log",
           "read_final_results", "training_time", "write_run_summary", "common_games", "comparison_rows",
           "write_comparison", "TEST_SEED", "games_tag"]
