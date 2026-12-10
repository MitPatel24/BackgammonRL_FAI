"""End-to-end tests of the train -> test -> compare pipeline and its result files.
Two small runs are trained and tested with a handful of games, then every expected file is
checked by name, so the folder/file naming scheme won't change without notice.
"""

import csv
import json
import runpy
import sys
from pathlib import Path

import numpy as np
import pytest

pytest.importorskip("torch")

from bgrl.experiments import RunPaths

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"


def _script(monkeypatch, name, *args):
    monkeypatch.setattr(sys, "argv", [name, *map(str, args)])
    runpy.run_path(str(SCRIPTS / name), run_name="__main__")


@pytest.fixture(scope="module")
def runs(tmp_path_factory):
    """Two runs (h40/lam0.7 and h8/lam0), 4 training games each, tested with 4 games per point."""
    root = tmp_path_factory.mktemp("runs")
    mp = pytest.MonkeyPatch()
    try:
        for extra in ([], ["--hidden", 8, "--lam", 0]):
            _script(mp, "train_td.py", "--games", 4, "--save-every", 2, "--log-every", 1, "--seed", 1,
                    "--runs-dir", root, "--no-progress", *extra)
        for name in ("h40_lam0.7_a0.1_s1", "h8_lam0_a0.1_s1"):
            _script(mp, "evaluate_td.py", "curve", root / name, "--games", 4, "--no-progress")
        _script(mp, "evaluate_td.py", "final", root / "h40_lam0.7_a0.1_s1", "--games", 4, "--early", 2,
                "--no-progress")
        _script(mp, "compare_runs.py", "--runs-dir", root)
    finally:
        mp.undo()
    return root


def test_learning_curve_has_every_checkpoint_and_opponent(runs):
    run = RunPaths(runs / "h40_lam0.7_a0.1_s1")
    rows = list(csv.DictReader(open(run.learning_curve)))
    assert {(int(r["games_trained"]), r["opponent"]) for r in rows} == {
        (g, o) for g in (0, 2, 4) for o in ("random", "heuristic", "pubeval")}
    for r in rows:
        assert int(r["test_games"]) == 4 and int(r["test_seed"]) == 2026
        won = int(r["won_single"]) + int(r["won_gammon"]) + int(r["won_backgammon"])
        lost = int(r["lost_single"]) + int(r["lost_gammon"]) + int(r["lost_backgammon"])
        assert won == int(r["wins"]) and won + lost == 4
    for ext in ("png", "pdf"):
        assert (run.test_dir / f"learning_curve.{ext}").exists()


def test_final_results_are_named_by_checkpoint_opponent_and_games(runs):
    test = runs / "h40_lam0.7_a0.1_s1" / "test"
    names = sorted(p.name for p in test.glob("final_*.json"))
    assert names == ["final_g000004_vs_heuristic_4games.json", "final_g000004_vs_pubeval_4games.json",
                     "final_g000004_vs_random_4games.json", "final_g000004_vs_td-g000002_4games.json"]
    d = json.loads((test / "final_g000004_vs_heuristic_4games.json").read_text())
    assert d["run"] == "h40_lam0.7_a0.1_s1" and d["games_trained"] == 4 and d["opponent"] == "heuristic"
    assert d["settings"]["lam"] == 0.7 and "date" in d["provenance"]
    assert sum(d["won"].values()) + sum(d["lost"].values()) == 4
    for stem in ("win_types_g000004", "weights_heatmap_g000004"):
        assert (test / f"{stem}.png").exists() and (test / f"{stem}.pdf").exists()


def test_summary_is_readable_and_complete(runs):
    text = (runs / "h40_lam0.7_a0.1_s1" / "test" / "results_summary.md").read_text(encoding="utf-8")
    assert text.startswith("# Results: h40_lam0.7_a0.1_s1")
    for part in ("## Settings", "## Training", "## Learning curve", "## Final tests", "Out of 4 games",
                 "single", "gammon", "backgammon"):
        assert part in text


def test_curve_is_incremental_and_refuses_mixed_settings(runs, monkeypatch):
    run = RunPaths(runs / "h8_lam0_a0.1_s1")
    before = run.learning_curve.read_text()
    _script(monkeypatch, "evaluate_td.py", "curve", run.root, "--games", 4, "--no-progress", "--no-plot")
    assert run.learning_curve.read_text() == before          # nothing new to test
    with pytest.raises(SystemExit):
        _script(monkeypatch, "evaluate_td.py", "curve", run.root, "--games", 8, "--no-progress")


def test_final_does_not_overwrite_existing_results(runs, monkeypatch, capsys):
    path = runs / "h40_lam0.7_a0.1_s1" / "test" / "final_g000004_vs_random_4games.json"
    before = path.read_text()
    _script(monkeypatch, "evaluate_td.py", "final", path.parent.parent, "--games", 4, "--early", 0,
            "--opponents", "random", "--no-progress", "--no-plot")
    assert "skipping" in capsys.readouterr().out
    assert path.read_text() == before


def test_comparison_folder(runs):
    out = runs / "comparison" / "at_000004_games"
    rows = list(csv.DictReader(open(out / "comparison_table.csv")))
    assert {r["run"] for r in rows} == {"h40_lam0.7_a0.1_s1", "h8_lam0_a0.1_s1"}
    assert all(r["heuristic_test_games"] == "4" and r["pubeval_test_games"] == "4" for r in rows)
    # the run with final tests at this checkpoint is compared on them, the other on its learning curve
    assert {r["run"]: r["pubeval_source"] for r in rows} == {"h40_lam0.7_a0.1_s1": "final",
                                                             "h8_lam0_a0.1_s1": "curve"}
    md = (out / "comparison_table.md").read_text(encoding="utf-8")
    assert "Best run at 4 games" in md and "vs pubeval" in md and "Wilson" in md
    assert "ranked by win rate vs pubeval" in md
    for stem in ("learning_curves_all_runs", "heatmap_hidden_vs_lambda"):
        assert (out / f"{stem}.png").exists() and (out / f"{stem}.pdf").exists()


def test_comparison_figure_keeps_the_best_runs_when_there_are_too_many():
    from bgrl.reporting import _best_names
    rows = [{"run": f"r{i}", "pubeval_win_rate": w, "pubeval_net_points": n}
            for i, (w, n) in enumerate([(0.50, 0.0), (0.56, 0.1), (0.56, 0.2), (0.40, -0.1)])]
    rows.append({"run": "untested"})
    assert _best_names(rows, "pubeval", 3) == ["r2", "r1", "r0"]       # ties broken by net points
    assert _best_names(rows, "pubeval", 9)[-1] == "untested"
    assert _best_names(rows, None, 2) == ["r0", "r1"]                  # nothing to rank by: original order


def test_training_time_leaves_out_pauses():
    from bgrl.reporting import training_time
    log = [{"games": g, "elapsed_s": g / 100} for g in range(100, 1001, 100)]    # 100 games per second
    for r in log[5:]:
        r["elapsed_s"] += 3600                                                   # asleep for an hour
    t = training_time(log)
    assert t["games"] == 1000 and t["seconds"] == pytest.approx(10.0)
    assert t["paused_seconds"] == pytest.approx(3600.0) and t["games_per_sec"] == pytest.approx(100.0)
    before = training_time(log, games=500)
    assert before["seconds"] == pytest.approx(5.0) and before["paused_seconds"] == 0
    assert t["trained_games"] == 1000 and training_time([]) is None
    # a run branched from another run at 1,000 games: its own clock starts there
    branch = [{"games": g, "elapsed_s": (g - 1000) / 100} for g in range(1100, 1501, 100)]
    b = training_time(branch, start_games=1000)
    assert b["games"] == 1500 and b["trained_games"] == 500
    assert b["seconds"] == pytest.approx(5.0) and b["games_per_sec"] == pytest.approx(100.0)


def test_common_games_falls_back_to_the_count_most_runs_share(tmp_path):
    from bgrl.reporting import common_games
    def run_with(name, games):
        run = RunPaths(tmp_path / name)
        run.test_dir.mkdir(parents=True)
        run.learning_curve.write_text("games_trained,opponent\n" + "".join(f"{g},heuristic\n" for g in games))
        return run

    a, b = run_with("a", [0, 5, 10]), run_with("b", [0, 5, 10, 20])
    branch = run_with("c", [100, 130])                  # e.g. a run started from another one at 100
    assert common_games([a, b]) == 10
    assert common_games([a, b, branch]) == 10           # nothing shared by all: what most runs have, largest


def test_plots_handle_a_small_hand_made_example(tmp_path):
    from bgrl.plots import plot_hparam_heatmap, plot_weights_heatmap
    plot_weights_heatmap(np.random.default_rng(0).normal(size=(5, 198)), np.arange(5.0) - 2,
                         tmp_path / "w", "weights")
    plot_hparam_heatmap({(40, 0.7): (69.9, 3), (80, 0.0): (60.0, 1)}, tmp_path / "h", "grid", "win %")
    plot_hparam_heatmap({(40, 0.7): (55.0, 1), (80, 0.0): (48.0, 2)}, tmp_path / "c", "centred", "win %",
                        center=50.0)
    assert {p.name for p in tmp_path.iterdir()} == {"w.png", "w.pdf", "h.png", "h.pdf", "c.png", "c.pdf"}
