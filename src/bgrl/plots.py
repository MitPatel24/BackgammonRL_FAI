"""Report figures for training and testing (saved as PNG at 300 dpi + PDF).

Every function takes plain data (rows read from the CSV/JSON result files) and an output path
without extension, and writes <path>.png and <path>.pdf. PNG is for slides and quick viewing,
PDF stays sharp in the written report.

Colours: a fixed, colour-blind-checked palette. Series always get colours in the same order
(first run / first opponent = blue, second = orange, ...), magnitude uses one blue scale, and
signed values (wins vs losses, positive vs negative weights) use blue vs red with grey at zero.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from pathlib import Path

import numpy as np
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.figure import Figure
from matplotlib.patches import Rectangle

# Categorical colours, always used in this order.
SERIES = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300", "#6250d6", "#e34948"]
TEXT = "#0b0b0b"
TEXT_2 = "#52514e"
GRID = "#e4e3df"
SURFACE = "#ffffff"
NEUTRAL = "#f0efec"
# Win types: wins in blue (light = single, dark = backgammon), losses in red.
WIN_SHADES = ["#86b6ef", "#2a78d6", "#104281"]
LOSS_SHADES = ["#f2a3a2", "#e34948", "#a12d2c"]
SEQUENTIAL = LinearSegmentedColormap.from_list(
    "bgrl_blue", ["#cde2fb", "#9ec5f4", "#6da7ec", "#3987e5", "#256abf", "#184f95", "#0d366b"])
DIVERGING = LinearSegmentedColormap.from_list(
    "bgrl_red_blue", ["#a12d2c", "#e34948", NEUTRAL, "#2a78d6", "#104281"])

DPI = 300
LINE_W = 2.0
MARKER = 5


def save_figure(fig: Figure, path: str | Path) -> list[Path]:
    """Write <path>.png (300 dpi) and <path>.pdf; returns both paths."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    out = []
    for ext in (".png", ".pdf"):
        p = path.with_suffix(ext)
        fig.savefig(p, dpi=DPI, bbox_inches="tight", facecolor=SURFACE)
        out.append(p)
    return out


def _style(ax, xlabel: str | None = None, ylabel: str | None = None, title: str | None = None) -> None:
    """Recessive axes: light grid behind the data, no top/right frame, secondary-colour text."""
    ax.set_facecolor(SURFACE)
    ax.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(TEXT_2)
    ax.tick_params(colors=TEXT_2, labelsize=8)
    if xlabel:
        ax.set_xlabel(xlabel, color=TEXT_2, fontsize=9)
    if ylabel:
        ax.set_ylabel(ylabel, color=TEXT_2, fontsize=9)
    if title:
        ax.set_title(title, color=TEXT, fontsize=10, loc="left")


def _new_figure(width: float, height: float) -> Figure:
    fig = Figure(figsize=(width, height), facecolor=SURFACE, layout="constrained")
    return fig


def _games_axis(ax) -> None:
    ax.xaxis.set_major_formatter(lambda v, _pos: f"{v / 1000:g}k" if v >= 1000 else f"{v:g}")


# training

def plot_training_log(rows: Sequence[dict], path: str | Path, title: str) -> list[Path]:
    """TD error, game length and self-play gammon rate against games trained (train_log.csv rows)."""
    games = [int(r["games"]) for r in rows]
    panels = [
        ("avg_td_error", "Average |TD error| per move (diagnostic only: shows learning is active, "
                         "not how strong the agent is)"),
        ("avg_turns", "Average game length (turns)"),
        ("gammon_rate", "Self-play games ending in gammon or backgammon"),
    ]
    fig = _new_figure(7.5, 7.0)
    fig.suptitle(title, color=TEXT, fontsize=11, x=0.01, ha="left")
    axes = fig.subplots(3, 1, sharex=True)
    for ax, (key, label) in zip(axes, panels):
        values = [float(r[key]) for r in rows]
        ax.plot(games, values, color=SERIES[0], linewidth=LINE_W)
        _style(ax, title=label)
        if key == "gammon_rate":
            ax.set_ylim(0, 1)
            ax.yaxis.set_major_formatter(lambda v, _p: f"{100 * v:.0f}%")
        _games_axis(ax)
    axes[-1].set_xlabel("Training games (self-play)", color=TEXT_2, fontsize=9)
    return save_figure(fig, path)


# testing

def plot_learning_curve(rows: Sequence[dict], path: str | Path, title: str) -> list[Path]:
    """Win rate (with 95% CI band) and net points per game vs games trained, one line per opponent.
    rows: learning_curve.csv rows (games_trained, opponent, win_rate, ci95_low, ci95_high,
    net_points_per_game, test_games).
    """
    opponents = list(dict.fromkeys(r["opponent"] for r in rows))
    fig = _new_figure(7.5, 6.5)
    fig.suptitle(title, color=TEXT, fontsize=11, x=0.01, ha="left")
    ax_win, ax_pts = fig.subplots(2, 1, sharex=True)
    for i, opp in enumerate(opponents):
        rs = sorted((r for r in rows if r["opponent"] == opp), key=lambda r: int(r["games_trained"]))
        x = [int(r["games_trained"]) for r in rs]
        color = SERIES[i % len(SERIES)]
        win = [100 * float(r["win_rate"]) for r in rs]
        lo = [100 * float(r["ci95_low"]) for r in rs]
        hi = [100 * float(r["ci95_high"]) for r in rs]
        ax_win.fill_between(x, lo, hi, color=color, alpha=0.15, linewidth=0)
        ax_win.plot(x, win, color=color, linewidth=LINE_W, marker="o", markersize=MARKER,
                    markeredgecolor=SURFACE, label=f"vs {opp}")
        ax_win.annotate(f"{win[-1]:.1f}%", (x[-1], win[-1]), xytext=(6, 0), textcoords="offset points",
                        va="center", fontsize=8, color=TEXT)
        pts = [float(r["net_points_per_game"]) for r in rs]
        ax_pts.plot(x, pts, color=color, linewidth=LINE_W, marker="o", markersize=MARKER,
                    markeredgecolor=SURFACE, label=f"vs {opp}")
    test_games = sorted({int(r["test_games"]) for r in rows})
    ax_win.axhline(50, color=TEXT_2, linewidth=1, linestyle="--")
    ax_win.set_ylim(0, 100)
    ax_win.yaxis.set_major_formatter(lambda v, _p: f"{v:.0f}%")
    _style(ax_win, ylabel="Win rate",
           title=f"Win rate (band = 95% CI, {'/'.join(map(str, test_games))} test games per point)")
    ax_pts.axhline(0, color=TEXT_2, linewidth=1)
    _style(ax_pts, xlabel="Training games (self-play)", ylabel="Net points per game",
           title="Net points per game (gammons count 2, backgammons 3)")
    for ax in (ax_win, ax_pts):
        _games_axis(ax)
    ax_win.legend(frameon=False, fontsize=8, loc="lower right")
    return save_figure(fig, path)


def plot_win_types(results: Sequence[dict], path: str | Path, title: str) -> list[Path]:
    """Wins (right, blue) and losses (left, red) split into single / gammon / backgammon.
    results: final-test JSON dicts (MatchStats.to_dict()), one bar per opponent.
    """
    fig = _new_figure(7.5, 1.2 + 0.7 * len(results))
    fig.suptitle(title, color=TEXT, fontsize=11, x=0.01, ha="left")
    ax = fig.subplots()
    kinds = ["single", "gammon", "backgammon"]
    labels = []
    for y, res in enumerate(results):
        n = res["games"]
        labels.append(f"vs {res['opponent']}\n({n:,} games)")
        left = 0.0
        for k, color in zip(kinds, WIN_SHADES):
            v = 100 * res["won"][k] / n
            ax.barh(y, v, left=left, color=color, edgecolor=SURFACE, linewidth=1.5, height=0.6,
                    label=f"won {k}" if y == 0 else None)
            if v >= 6:
                ax.text(left + v / 2, y, f"{res['won'][k]:,}", ha="center", va="center", fontsize=7,
                        color=SURFACE if color != WIN_SHADES[0] else TEXT)
            left += v
        right = 0.0
        for k, color in zip(kinds, LOSS_SHADES):
            v = 100 * res["lost"][k] / n
            ax.barh(y, -v, left=-right, color=color, edgecolor=SURFACE, linewidth=1.5, height=0.6,
                    label=f"lost {k}" if y == 0 else None)
            if v >= 6:
                ax.text(-right - v / 2, y, f"{res['lost'][k]:,}", ha="center", va="center", fontsize=7,
                        color=SURFACE if color != LOSS_SHADES[0] else TEXT)
            right += v
        ax.text(left + 1, y, f"{100 * res['win_rate']:.1f}% won", va="center", fontsize=8, color=TEXT)
    ax.axvline(0, color=TEXT_2, linewidth=1)
    ax.set_yticks(range(len(results)), labels)
    ax.invert_yaxis()
    ax.set_xlim(-100, 115)
    ax.xaxis.set_major_formatter(lambda v, _p: f"{abs(v):.0f}%")
    _style(ax, xlabel="← share of games lost        share of games won →")
    ax.grid(axis="y", visible=False)
    fig.legend(*ax.get_legend_handles_labels(), loc="outside lower center", ncol=6, frameon=False, fontsize=7)
    return save_figure(fig, path)


def plot_weights_heatmap(hidden_weight: np.ndarray, output_weight: np.ndarray,
                         path: str | Path, title: str) -> list[Path]:
    """Input -> hidden weights per board point (Tesauro 1992 style).
    hidden_weight: (H, 198) array; output_weight: (H,) array. For each hidden unit and point, the
    4 encoding units of that point are summed. Units are sorted by their output weight (top =
    most "good for us"), so units with similar roles sit together.
    """
    h = hidden_weight.shape[0]
    ours = hidden_weight[:, 0:96].reshape(h, 24, 4).sum(axis=2)       # our points 1..24
    theirs = hidden_weight[:, 96:192].reshape(h, 24, 4).sum(axis=2)   # their points 1..24 (their numbering)
    order = np.argsort(-output_weight)
    ours, theirs, out_w = ours[order], theirs[order], output_weight[order]
    vmax = float(np.abs(np.concatenate([ours.ravel(), theirs.ravel()])).max()) or 1.0

    fig = _new_figure(10, 2.0 + 0.11 * h)
    fig.suptitle(title, color=TEXT, fontsize=11, x=0.01, ha="left")
    axes = fig.subplots(1, 3, gridspec_kw={"width_ratios": [24, 24, 2]})
    for ax, data, label in ((axes[0], ours, "Our checkers: point 1 (home) … 24"),
                            (axes[1], theirs, "Opponent's checkers: their point 1 … 24")):
        im = ax.imshow(data, cmap=DIVERGING, vmin=-vmax, vmax=vmax, aspect="auto",
                       extent=(0.5, 24.5, h - 0.5, -0.5))
        ax.set_xticks([1, 6, 7, 12, 13, 18, 19, 24])
        _style(ax, xlabel="Board point", title=label)
        ax.grid(False)
    axes[0].set_ylabel("Hidden unit (sorted by output weight)", color=TEXT_2, fontsize=9)
    axes[1].set_yticks([])
    m = float(np.abs(out_w).max()) or 1.0
    axes[2].imshow(out_w[:, None], cmap=DIVERGING, vmin=-m, vmax=m, aspect="auto")
    axes[2].set_xticks([])
    axes[2].set_yticks([])
    _style(axes[2], title="Output")
    axes[2].grid(False)
    cbar = fig.colorbar(im, ax=axes[:2], location="bottom", shrink=0.5, aspect=40)
    cbar.set_label("Weight (blue = raises the unit, red = lowers it)", color=TEXT_2, fontsize=8)
    cbar.ax.tick_params(labelsize=7, colors=TEXT_2)
    return save_figure(fig, path)


# comparison

def plot_runs_comparison(curves: dict[str, Sequence[dict]], path: str | Path, title: str,
                         opponents: Sequence[str] = ("random", "heuristic")) -> list[Path]:
    """Learning curves of several runs: one panel per opponent, one line per run (same colour in both)."""
    names = list(curves)
    if len(names) > len(SERIES):
        raise ValueError(f"at most {len(SERIES)} runs per comparison chart (got {len(names)}); "
                         "compare fewer runs at a time")
    fig = _new_figure(11, 4.6)
    fig.suptitle(title, color=TEXT, fontsize=11, x=0.01, ha="left")
    axes = fig.subplots(1, len(opponents), sharey=True)
    axes = np.atleast_1d(axes)
    for ax, opp in zip(axes, opponents):
        for i, name in enumerate(names):
            rs = sorted((r for r in curves[name] if r["opponent"] == opp), key=lambda r: int(r["games_trained"]))
            if not rs:
                continue
            ax.plot([int(r["games_trained"]) for r in rs], [100 * float(r["win_rate"]) for r in rs],
                    color=SERIES[i], linewidth=LINE_W, marker="o", markersize=MARKER - 1,
                    markeredgecolor=SURFACE, label=name)
        ax.axhline(50, color=TEXT_2, linewidth=1, linestyle="--")
        ax.set_ylim(0, 100)
        ax.yaxis.set_major_formatter(lambda v, _p: f"{v:.0f}%")
        _style(ax, xlabel="Training games (self-play)", title=f"Win rate vs {opp}")
        _games_axis(ax)
    axes[0].set_ylabel("Win rate", color=TEXT_2, fontsize=9)
    # legend under the panels, so it never covers a curve
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="outside lower center", ncol=min(len(labels), 4),
               frameon=False, fontsize=8)
    return save_figure(fig, path)


def plot_hparam_heatmap(cells: dict[tuple[int, float], tuple[float, int]], path: str | Path,
                        title: str, value_label: str, center: float | None = None,
                        min_half_range: float = 10.0) -> list[Path]:
    """Hidden size (rows) x lambda (columns) grid; cell = mean value over seeds.
    cells: {(n_hidden, lam): (value in %, number of seeds)}. Missing combinations are hatched and say
    "not run". Without ``center`` the blue scale runs from the lowest to the highest value. With
    ``center`` (e.g. 50% = as strong as the opponent) a red–grey–blue scale is centred on it and spans
    at least ± ``min_half_range``, so small differences don't look large.
    """
    hiddens = sorted({h for h, _ in cells})
    lams = sorted({lam for _, lam in cells})
    grid = np.full((len(hiddens), len(lams)), np.nan)
    for (hd, lam), (v, _n) in cells.items():
        grid[hiddens.index(hd), lams.index(lam)] = v
    finite = grid[np.isfinite(grid)]
    if center is None:
        cmap = SEQUENTIAL
        lo, hi = (float(finite.min()), float(finite.max())) if finite.size else (0.0, 100.0)
        if math.isclose(lo, hi):
            lo, hi = lo - 1, hi + 1
    else:
        cmap = DIVERGING
        half = max(min_half_range, float(np.abs(finite - center).max()) if finite.size else 0.0)
        lo, hi = center - half, center + half

    fig = _new_figure(1.8 + 1.5 * len(lams), 1.4 + 1.0 * len(hiddens))
    fig.suptitle(title, color=TEXT, fontsize=11, x=0.01, ha="left")
    ax = fig.subplots()
    masked = np.ma.masked_invalid(grid)
    im = ax.imshow(masked, cmap=cmap.with_extremes(bad=SURFACE), vmin=lo, vmax=hi, aspect="auto")
    for i, hd in enumerate(hiddens):
        for j, lam in enumerate(lams):
            if (hd, lam) in cells:
                v, n = cells[(hd, lam)]
                strength = abs(v - center) / (hi - center) if center is not None else (v - lo) / (hi - lo)
                ax.text(j, i, f"{v:.1f}%\n({n} seed{'s' if n > 1 else ''})", ha="center", va="center",
                        fontsize=9, color=SURFACE if strength > 0.55 else TEXT)
            else:
                ax.add_patch(Rectangle((j - 0.5, i - 0.5), 1, 1, facecolor=SURFACE, edgecolor=GRID,
                                       hatch="///", linewidth=0))
                ax.text(j, i, "not run", ha="center", va="center", fontsize=8, color=TEXT_2,
                        bbox={"facecolor": SURFACE, "edgecolor": "none", "pad": 1.5})
    ax.set_xticks(range(len(lams)), [f"λ = {lam:g}" for lam in lams])
    ax.set_yticks(range(len(hiddens)), [f"{hd} hidden" for hd in hiddens])
    _style(ax)
    ax.grid(False)
    for s in ax.spines.values():
        s.set_visible(False)
    cbar = fig.colorbar(im, ax=ax, shrink=0.8)
    cbar.set_label(value_label, color=TEXT_2, fontsize=8)
    cbar.ax.tick_params(labelsize=7, colors=TEXT_2)
    return save_figure(fig, path)
