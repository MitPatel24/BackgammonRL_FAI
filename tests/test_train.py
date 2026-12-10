"""Tests for bgrl.td.train (TD(lambda) self-play) and scripts/train_td.py."""

import csv
import json
import runpy
import sys
from pathlib import Path

import numpy as np
import pytest

torch = pytest.importorskip("torch")  # skip these tests if torch isn't installed

from bgrl.board import initial_board, make_board
from bgrl.encoding import encode_batch
from bgrl.moves import legal_boards
from bgrl.td.network import TDNet
from bgrl.td.train import TDTrainer

TRAIN_SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "train_td.py"


def _positions(n=3):
    """n different after-states, encoded as (1, 198) arrays the way the trainer stores them."""
    boards = legal_boards(initial_board(), (6, 1))[:n]
    x = encode_batch(boards, on_roll=False)
    return [x[i:i + 1] for i in range(n)]


def _value(net, x):
    return float(net.evaluate(x)[0])


def _grads(net, x):
    return [g.clone() for g in torch.autograd.grad(net(x)[0], list(net.parameters()))]


def _weights(net):
    return [p.detach().clone() for p in net.parameters()]


# ---------------------------------------------------------------- the update rule

@pytest.mark.parametrize("target, direction", [(1.0, +1), (0.0, -1)])
def test_update_moves_value_towards_target(target, direction):
    net = TDNet(seed=0)
    trainer = TDTrainer(net, alpha=0.1, lam=0.7)
    x = _positions(1)[0]
    trainer.prev[0] = x
    before = _value(net, x)
    trainer.update(0, target)
    after = _value(net, x)
    assert direction * (after - before) > 0
    assert abs(target - after) < abs(target - before)


def test_first_update_is_alpha_delta_grad():
    # fresh trace: e = grad V, so w_new - w_old = alpha * delta * grad V
    net = TDNet(seed=1)
    trainer = TDTrainer(net, alpha=0.05, lam=0.7)
    x = _positions(1)[0]
    trainer.prev[0] = x
    w_old, g, v_old = _weights(net), _grads(net, x), _value(net, x)
    delta = trainer.update(0, 0.8)
    assert delta == pytest.approx(0.8 - v_old, abs=1e-6)       # delta = target - V(s_prev)
    for w0, w1, gi in zip(w_old, _weights(net), g):
        assert torch.allclose(w1 - w0, 0.05 * delta * gi, atol=1e-6)


def test_trace_decays_by_lambda_and_adds_new_gradient():
    # after two updates: e = lam * grad V(s1) + grad V(s2)   (each taken when it was used)
    net = TDNet(seed=2)
    lam = 0.6
    trainer = TDTrainer(net, alpha=0.1, lam=lam)
    x1, x2 = _positions(2)
    trainer.prev[0] = x1
    g1 = _grads(net, x1)
    trainer.update(0, 0.7)
    trainer.prev[0] = x2
    g2 = _grads(net, x2)          # with the weights after the first update
    trainer.update(0, 0.3)
    for e, a, b in zip(trainer.traces[0], g1, g2):
        assert torch.allclose(e, lam * a + b, atol=1e-6)


def test_lambda_zero_keeps_only_the_latest_gradient():
    net = TDNet(seed=3)
    trainer = TDTrainer(net, alpha=0.1, lam=0.0)
    x1, x2 = _positions(2)
    trainer.prev[0] = x1
    trainer.update(0, 1.0)
    trainer.prev[0] = x2
    g2 = _grads(net, x2)
    trainer.update(0, 0.0)
    for e, g in zip(trainer.traces[0], g2):
        assert torch.allclose(e, g, atol=1e-6)


def test_each_player_has_its_own_trace():
    trainer = TDTrainer(TDNet(seed=4))
    trainer.prev[1] = _positions(1)[0]
    trainer.update(1, 1.0)
    assert all(torch.count_nonzero(e) == 0 for e in trainer.traces[0])
    assert any(torch.count_nonzero(e) > 0 for e in trainer.traces[1])


def test_update_without_previous_position_raises():
    with pytest.raises(RuntimeError):
        TDTrainer(TDNet(seed=0)).update(0, 1.0)


@pytest.mark.parametrize("alpha, lam", [(0.0, 0.7), (-0.1, 0.7), (0.1, -0.1), (0.1, 1.5)])
def test_bad_settings_raise(alpha, lam):
    with pytest.raises(ValueError):
        TDTrainer(TDNet(seed=0), alpha=alpha, lam=lam)


# ---------------------------------------------------------- observe / finish / reset

def test_first_move_of_a_player_only_remembers_the_position():
    net = TDNet(seed=5)
    trainer = TDTrainer(net)
    w_old = _weights(net)
    x = _positions(1)[0]
    trainer.observe(0, x, 0.5)
    assert trainer.prev[0] is x
    assert all(torch.equal(a, b) for a, b in zip(w_old, _weights(net)))


def test_second_move_updates_towards_the_new_value():
    net = TDNet(seed=6)
    trainer = TDTrainer(net, alpha=0.5)
    x1, x2 = _positions(2)
    trainer.observe(0, x1, 0.5)
    before = _value(net, x1)
    trainer.observe(0, x2, 0.99)          # the new position looks much better
    assert _value(net, x1) > before
    assert trainer.prev[0] is x2


@pytest.mark.parametrize("player, direction", [(0, +1), (1, -1)])
def test_finish_pushes_winner_up_and_loser_down(player, direction):
    # player 0 wins: their last position moves towards 1, player 1's towards 0.
    # (Each side is checked on its own net, because both updates share the same weights.)
    net = TDNet(seed=7)
    trainer = TDTrainer(net, alpha=0.5)
    x = _positions(1)[0]
    trainer.prev[player] = x
    before = _value(net, x)
    trainer.finish(winner=0)
    assert direction * (_value(net, x) - before) > 0


def test_reset_clears_traces_and_positions():
    trainer = TDTrainer(TDNet(seed=8))
    trainer.prev[0] = _positions(1)[0]
    trainer.update(0, 1.0)
    trainer.reset()
    assert trainer.prev == [None, None]
    assert trainer.abs_errors == []
    assert all(torch.count_nonzero(e) == 0 for traces in trainer.traces for e in traces)


# ------------------------------------------------------------------ whole games

def test_training_game_finishes_and_changes_the_weights():
    net = TDNet(seed=9)
    trainer = TDTrainer(net)
    w_old = _weights(net)
    stats = trainer.play_game(np.random.default_rng(0))
    assert stats.winner in (0, 1)
    assert stats.points in (1, 2, 3)
    assert stats.mean_abs_td_error > 0
    # every move except the winning one is observed; each player's first move only remembers
    # the position; the end of the game adds one update per player -> turns - 1 updates
    assert stats.updates == stats.turns - 1
    assert any(not torch.equal(a, b) for a, b in zip(w_old, _weights(net)))


def test_short_endgame_from_start_board():
    # both sides nearly done: the game must end quickly and still train
    board = make_board(own={1: 2, 2: 1}, opp={24: 2, 22: 1})   # opp uses the mover's numbering
    stats = TDTrainer(TDNet(seed=10)).play_game(np.random.default_rng(1), start_board=board)
    assert stats.turns <= 6
    assert stats.points == 1


def test_same_seed_same_training():
    def run():
        net = TDNet(seed=11)
        trainer = TDTrainer(net)
        rng = np.random.default_rng(3)
        for _ in range(3):
            trainer.play_game(rng)
        return _weights(net)

    assert all(torch.equal(a, b) for a, b in zip(run(), run()))


# ------------------------------------------------------------------ the script

def _run_script(monkeypatch, *args):
    monkeypatch.setattr(sys, "argv", ["train_td.py", *map(str, args), "--no-progress"])
    runpy.run_path(str(TRAIN_SCRIPT), run_name="__main__")


def test_script_saves_checkpoints_log_config_and_plot(tmp_path, monkeypatch):
    _run_script(monkeypatch, "--games", 4, "--save-every", 2, "--log-every", 1, "--seed", 1,
                "--runs-dir", tmp_path)
    run = tmp_path / "h40_lam0.7_a0.1_s1"           # folder name = the settings
    assert sorted(p.name for p in (run / "train").glob("*.pt")) == [
        "games_000000.pt", "games_000002.pt", "games_000004.pt"]
    rows = list(csv.DictReader(open(run / "train" / "train_log.csv")))
    assert [int(r["games"]) for r in rows] == [1, 2, 3, 4]
    extra = TDNet.load(run / "train" / "games_000004.pt").extra
    assert extra["games_trained"] == 4 and extra["lam"] == 0.7 and extra["seed"] == 1
    config = json.loads((run / "config.json").read_text())
    assert config["run"] == run.name and config["n_hidden"] == 40 and "date" in config
    assert (run / "train" / "td_error.png").exists() and (run / "train" / "td_error.pdf").exists()


def test_script_names_the_folder_after_the_settings(tmp_path, monkeypatch):
    _run_script(monkeypatch, "--games", 1, "--hidden", 8, "--lam", 0, "--alpha", 0.05, "--seed", 3,
                "--runs-dir", tmp_path, "--no-plot")
    assert (tmp_path / "h8_lam0_a0.05_s3" / "train" / "games_000001.pt").exists()


def test_script_resume_gives_the_same_net_as_one_long_run(tmp_path, monkeypatch):
    straight, split = tmp_path / "straight", tmp_path / "split"
    _run_script(monkeypatch, "--games", 4, "--save-every", 2, "--seed", 5, "--runs-dir", straight, "--no-plot")
    _run_script(monkeypatch, "--games", 2, "--save-every", 2, "--seed", 5, "--runs-dir", split, "--no-plot")
    resume_from = split / "h40_lam0.7_a0.1_s5" / "train" / "games_000002.pt"
    _run_script(monkeypatch, "--games", 4, "--save-every", 2, "--resume", resume_from, "--no-plot")
    a = TDNet.load(straight / "h40_lam0.7_a0.1_s5" / "train" / "games_000004.pt")
    b = TDNet.load(split / "h40_lam0.7_a0.1_s5" / "train" / "games_000004.pt")
    assert all(torch.equal(p, q) for p, q in zip(a.parameters(), b.parameters()))
    config = json.loads((split / "h40_lam0.7_a0.1_s5" / "config.json").read_text())
    assert config["resumed"][0]["from_games"] == 2


def test_script_refuses_to_overwrite_a_run(tmp_path, monkeypatch):
    _run_script(monkeypatch, "--games", 1, "--runs-dir", tmp_path, "--no-plot")
    with pytest.raises(SystemExit):
        _run_script(monkeypatch, "--games", 1, "--runs-dir", tmp_path, "--no-plot")


def test_script_resume_rejects_new_settings(tmp_path, monkeypatch):
    _run_script(monkeypatch, "--games", 1, "--runs-dir", tmp_path, "--no-plot")
    ckpt = tmp_path / "h40_lam0.7_a0.1_s42" / "train" / "games_000001.pt"
    with pytest.raises(SystemExit):
        _run_script(monkeypatch, "--games", 2, "--resume", ckpt, "--lam", 0.5, "--no-plot")


def test_script_branch_starts_a_new_run_from_the_same_network_and_dice(tmp_path, monkeypatch):
    _run_script(monkeypatch, "--games", 4, "--save-every", 2, "--seed", 5, "--runs-dir", tmp_path, "--no-plot")
    source = tmp_path / "h40_lam0.7_a0.1_s5"
    start = source / "train" / "games_000004.pt"
    _run_script(monkeypatch, "--branch-from", start, "--alpha", 0.03, "--games", 6, "--save-every", 2, "--no-plot")
    branch = tmp_path / "h40_lam0.7_a0.03_s5_from-h40_lam0.7_a0.1_s5-g000004"
    assert sorted(p.name for p in (branch / "train").glob("*.pt")) == ["games_000004.pt", "games_000006.pt"]
    first, original = TDNet.load(branch / "train" / "games_000004.pt"), TDNet.load(start)
    assert all(torch.equal(p, q) for p, q in zip(first.parameters(), original.parameters()))
    assert first.extra["rng_state"] == original.extra["rng_state"]          # the same dice come next
    assert first.extra["alpha"] == 0.03 and first.extra["lam"] == 0.7
    config = json.loads((branch / "config.json").read_text())
    assert config["alpha"] == 0.03 and config["branched_from"] == {
        "run": source.name, "games": 4, "checkpoint": "train/games_000004.pt", "alpha": 0.1, "lam": 0.7}
    assert [int(r["games"]) for r in csv.DictReader(open(branch / "train" / "train_log.csv"))] == [6]
    # the source run is untouched
    assert sorted(p.name for p in (source / "train").glob("*.pt")) == [
        "games_000000.pt", "games_000002.pt", "games_000004.pt"]


@pytest.mark.parametrize("bad", [[], ["--alpha", 0.1], ["--alpha", 0.05, "--hidden", 80],
                                 ["--alpha", 0.05, "--games", 1], ["--alpha", 0.05, "--resume", "x.pt"]])
def test_script_branch_refuses_unclear_requests(tmp_path, monkeypatch, bad):
    _run_script(monkeypatch, "--games", 1, "--runs-dir", tmp_path, "--no-plot")
    ckpt = tmp_path / "h40_lam0.7_a0.1_s42" / "train" / "games_000001.pt"
    with pytest.raises(SystemExit):     # same settings, a fixed setting, no new games, or both modes
        _run_script(monkeypatch, "--branch-from", ckpt, "--games", 2, *bad, "--no-plot")
    assert [p.name for p in tmp_path.iterdir()] == ["h40_lam0.7_a0.1_s42"]    # nothing was created
