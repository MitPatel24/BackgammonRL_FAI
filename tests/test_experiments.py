"""Tests for bgrl.experiments (run names, folder layout, labels, safe writing)."""

import json

import pytest

from bgrl.experiments import (RunPaths, agent_label, branch_run_name, checkpoint_games, checkpoint_name,
                              find_trained_networks, games_tag, list_runs, parse_run_name,
                              provenance, run_name, run_paths_for_checkpoint, write_json)


def test_branch_run_name_says_where_the_run_started():
    name = branch_run_name(80, 0.3, 0.03, 42, source="h80_lam0.3_a0.1_s42", from_games=100_000)
    assert name == "h80_lam0.3_a0.03_s42_from-h80_lam0.3_a0.1_s42-g100000"
    settings = parse_run_name(name)
    assert settings["alpha"] == 0.03 and settings["lam"] == 0.3 and settings["seed"] == 42
    assert settings["branched_from"] == {"run": "h80_lam0.3_a0.1_s42", "games": 100_000}
    assert "branched_from" not in parse_run_name("h80_lam0.3_a0.1_s42")
    assert agent_label(f"td:runs/{name}/train/games_130000.pt") == f"td-{name}-g130000"


def test_run_name_holds_every_setting():
    assert run_name(40, 0.7, 0.1, 42) == "h40_lam0.7_a0.1_s42"
    assert run_name(80, 0.0, 0.1, 7) == "h80_lam0_a0.1_s7"
    assert run_name(40, 0.7, 0.1, 42, init_range=0.05) == "h40_lam0.7_a0.1_s42_init0.05"


@pytest.mark.parametrize("args", [(40, 0.7, 0.1, 42, 0.1), (80, 0.0, 0.05, 1, 0.1), (40, 1.0, 0.1, 3, 0.5)])
def test_parse_run_name_round_trip(args):
    h, lam, a, s, i = args
    assert parse_run_name(run_name(h, lam, a, s, i)) == {
        "n_hidden": h, "lam": lam, "alpha": a, "seed": s, "init_range": i}


def test_parse_run_name_rejects_other_names():
    assert parse_run_name("comparison") is None
    assert parse_run_name("h40_lambda(0.7)") is None


def test_checkpoint_names():
    assert checkpoint_name(5000) == "games_005000.pt"
    assert checkpoint_games("x/train/games_030000.pt") == 30000
    assert games_tag(30000) == "g030000"
    with pytest.raises(ValueError):
        checkpoint_games("best.pt")


def _fake_run(root, name="h40_lam0.7_a0.1_s42", games=(0, 5000, 10000)):
    run = RunPaths(root / name)
    run.train_dir.mkdir(parents=True)
    run.config.write_text(json.dumps({"run": name}))
    for g in games:
        run.checkpoint(g).write_bytes(b"")
    return run


def test_run_paths_layout(tmp_path):
    run = _fake_run(tmp_path)
    assert run.checkpoints() == [(0, run.checkpoint(0)), (5000, run.checkpoint(5000)),
                                 (10000, run.checkpoint(10000))]
    assert run.latest_checkpoint() == (10000, run.checkpoint(10000))
    assert run.final_result(10000, "heuristic", 10000).name == "final_g010000_vs_heuristic_10000games.json"
    assert run.learning_curve == run.root / "test" / "learning_curve.csv"
    assert run_paths_for_checkpoint(run.checkpoint(5000)) == run
    assert run_paths_for_checkpoint(tmp_path / "best.pt") is None


def test_list_runs_skips_comparison_and_unfinished_folders(tmp_path):
    _fake_run(tmp_path, "h40_lam0.7_a0.1_s42")
    _fake_run(tmp_path, "h80_lam0.7_a0.1_s42")
    (tmp_path / "comparison").mkdir()
    (tmp_path / "empty").mkdir()
    assert [r.name for r in list_runs(tmp_path)] == ["h40_lam0.7_a0.1_s42", "h80_lam0.7_a0.1_s42"]


def test_agent_labels_are_short_and_file_name_safe(tmp_path):
    run = _fake_run(tmp_path)
    assert agent_label("random") == "random"
    assert agent_label(f"td:{run.checkpoint(10000)}") == "td-h40_lam0.7_a0.1_s42-g010000"
    assert agent_label("td:models/best td (v2).pt") == "td-best_td_v2_"


def test_find_trained_networks(tmp_path):
    runs, models = tmp_path / "runs", tmp_path / "models"
    _fake_run(runs, games=(0, 5000))
    _fake_run(runs, "h80_lam0.7_a0.1_s42", games=(0,))        # untrained only: not offered
    models.mkdir()
    (models / "best_td.pt").write_bytes(b"")
    found = find_trained_networks(runs, models)
    assert list(found) == ["TD best_td", "TD h40_lam0.7_a0.1_s42 @5,000"]
    assert found["TD best_td"] == models / "best_td.pt"


def test_write_json_never_overwrites_silently(tmp_path):
    path = tmp_path / "test" / "result.json"
    write_json(path, {"a": 1})
    with pytest.raises(FileExistsError):
        write_json(path, {"a": 2})
    assert json.loads(path.read_text()) == {"a": 1}
    write_json(path, {"a": 3}, overwrite=True)
    assert json.loads(path.read_text()) == {"a": 3}


def test_provenance_has_date_and_versions():
    info = provenance()
    assert "date" in info and "python" in info and "numpy" in info
