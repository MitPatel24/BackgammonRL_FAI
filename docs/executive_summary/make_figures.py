"""Make the two figures of the executive summary from the saved results in runs/.

    python docs/executive_summary/make_figures.py

Writes docs/executive_summary/figures/fig_learning.{pdf,png} and fig_agents.{pdf,png}.
Nothing is re-played: every number is read from the run folders (learning curves and the
10,000-game final tests), so the figures always match the results files.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))   # use this repository's src/ (works without pip install -e)

import csv
import json

from matplotlib.figure import Figure

from bgrl.plots import GRID, SERIES, TEXT, save_figure

RUNS = ROOT / "runs"
OUT = Path(__file__).resolve().parent / "figures"
PB_LOW, PB_HIGH = 40.0, 45.0     # Pollack & Blair (1998): 40% after 100,000 games, best players about 45%
RED = SERIES[7]
BLUE = SERIES[0]
GREEN = SERIES[2]
GREY = "#8c8c8c"


def final(run: str, games: int) -> tuple[float, float, float]:
    """Win rate vs pubeval and its 95% interval, in %, from a run's 10,000-game final test."""
    path = RUNS / run / "test" / f"final_g{games:06d}_vs_pubeval_10000games.json"
    d = json.loads(path.read_text(encoding="utf-8"))
    lo, hi = d["win_rate_ci95"]
    return 100 * d["win_rate"], 100 * lo, 100 * hi


def curve(run: str, opponent: str = "pubeval", up_to: int | None = None) -> list[tuple[float, float, float, float]]:
    """(thousand games, win %, low %, high %) for every tested checkpoint of a run."""
    rows = []
    with open(RUNS / run / "test" / "learning_curve.csv", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            g = int(r["games_trained"])
            if r["opponent"] == opponent and (up_to is None or g <= up_to):
                rows.append((g / 1000, 100 * float(r["win_rate"]), 100 * float(r["ci95_low"]),
                             100 * float(r["ci95_high"])))
    return sorted(rows)


def style(ax, xlabel: str | None, ylabel: str | None) -> None:
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(GREY)
    ax.tick_params(colors=TEXT, labelsize=7.5)
    ax.grid(True, color=GRID, linewidth=0.6)
    ax.set_axisbelow(True)
    if xlabel:
        ax.set_xlabel(xlabel, fontsize=8, color=TEXT)
    if ylabel:
        ax.set_ylabel(ylabel, fontsize=8, color=TEXT)


def fig_learning() -> None:
    """Learning from scratch (λ 0.3, 80 hidden) and what happens after 100,000 games."""
    E = "h80_lam0.3_a0.1_s42"
    SMALL = "h80_lam0.3_a0.03_s42_from-h80_lam0.3_a0.1_s42-g100000"
    pts = curve(E, up_to=100_000)
    x = [p[0] for p in pts]
    fig = Figure(figsize=(3.45, 2.35))
    ax = fig.add_subplot()
    ax.fill_between(x, [p[2] for p in pts], [p[3] for p in pts], color=BLUE, alpha=0.15, linewidth=0)
    ax.plot(x, [p[1] for p in pts], color=BLUE, linewidth=1.4, marker="o", markersize=2.2,
            label="checkpoints (1,000 games each)")
    ax.axhline(50, color=GREY, linewidth=0.8, linestyle="--")
    ax.text(104, 47.6, "50% = even with pubeval", fontsize=6.5, color=GREY, va="center")

    # 10,000-game final tests: E100 at 100k, and the two ways of training 30,000 games more
    for games, run, color, label, dx, dy in ((100_000, E, BLUE, "E100", 2.0, 6.0),
                                             (130_000, E, GREY, "α 0.1", 3.5, -2.4),
                                             (130_000, SMALL, GREEN, "α 0.03", 3.5, 1.6)):
        w, lo, hi = final(run, games)
        ax.errorbar([games / 1000], [w], yerr=[[w - lo], [hi - w]], fmt="D", color=color, markersize=4,
                    capsize=2, linewidth=1, label="final test (10,000 games)" if label == "E100" else None)
        ax.text(games / 1000 + dx, w + dy, f"{label}: {w:.1f}%", fontsize=6.5, color=color, va="center")
    # Pollack & Blair after 100,000 games
    ax.plot([100, 100], [PB_LOW, PB_HIGH], color=RED, linewidth=2.2, solid_capstyle="butt")
    ax.text(97, (PB_LOW + PB_HIGH) / 2, "Pollack & Blair\n(hill-climbing)", fontsize=6.5, color=RED,
            ha="right", va="center")

    style(ax, "training games (thousands)", "win rate vs pubeval (%)")
    ax.set_xlim(-3, 165)
    ax.set_ylim(0, 68)
    ax.set_xticks([0, 30, 60, 100, 130])
    ax.legend(loc="lower right", fontsize=6.5, frameon=False)
    save_figure(fig, OUT / "fig_learning")


def fig_agents() -> None:
    """Win rate vs pubeval of the main agents (10,000 games, 95% CI) and Pollack & Blair."""
    rows = [  # label, run, games, color
        ("A  40 hidden, λ 0.7, 30k", "h40_lam0.7_a0.1_s42", 30_000, GREY),
        ("D  80 hidden, λ 0, 30k", "h80_lam0_a0.1_s42", 30_000, GREY),
        ("E  80 hidden, λ 0.3, 30k", "h80_lam0.3_a0.1_s42", 30_000, BLUE),
        ("D100  λ 0, 100k", "h80_lam0_a0.1_s42", 100_000, BLUE),
        ("E100  λ 0.3, 100k", "h80_lam0.3_a0.1_s42", 100_000, BLUE),
        ("E130  α stays 0.1", "h80_lam0.3_a0.1_s42", 130_000, BLUE),
        ("E130  α 0.03 (best)", "h80_lam0.3_a0.03_s42_from-h80_lam0.3_a0.1_s42-g100000", 130_000, GREEN),
        ("H20  20 hidden, 100k", "h20_lam0.3_a0.1_s42", 100_000, BLUE),
    ]
    fig = Figure(figsize=(3.45, 2.35))
    ax = fig.add_subplot()
    labels = []
    for i, (label, run, games, color) in enumerate(rows):
        w, lo, hi = final(run, games)
        ax.errorbar([w], [i], xerr=[[w - lo], [hi - w]], fmt="o", color=color, markersize=3.5,
                    capsize=2, linewidth=1)
        ax.text(hi + 0.6, i, f"{w:.1f}", fontsize=6.5, color=color, va="center")
        labels.append(label)
    # Pollack & Blair: same size as H20 (20 hidden, 100,000 games), trained by hill-climbing
    y = len(rows)
    ax.plot([PB_LOW, PB_HIGH], [y, y], color=RED, linewidth=2.2, solid_capstyle="butt")
    ax.plot([PB_LOW], [y], "o", color=RED, markersize=3.5)
    ax.text(PB_HIGH + 0.6, y, "40–45", fontsize=6.5, color=RED, va="center")
    labels.append("Pollack & Blair  20 hidden, 100k")

    ax.axvline(50, color=GREY, linewidth=0.8, linestyle="--")
    style(ax, "win rate vs pubeval (%), 95% CI", None)
    ax.set_yticks(range(len(labels)))
    ax.set_yticklabels(labels, fontsize=6.8)
    ax.get_yticklabels()[-1].set_color(RED)
    ax.set_ylim(len(labels) - 0.4, -0.6)   # first row on top
    ax.set_xlim(38, 64)
    save_figure(fig, OUT / "fig_agents")


if __name__ == "__main__":
    fig_learning()
    fig_agents()
    print(f"wrote {OUT / 'fig_learning'}.pdf/.png and {OUT / 'fig_agents'}.pdf/.png")
