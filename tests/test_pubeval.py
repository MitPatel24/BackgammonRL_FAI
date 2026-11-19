"""Tests for the pubeval port: board conversion, features, and the fast scorer."""

import numpy as np
import pytest

from bgrl.agents import PubevalAgent, make_agent
from bgrl.agents.pubeval_agent import (
    ALL_OFF_SCORE,
    is_race,
    pubeval,
    pubeval_scores,
    score_candidates,
    setx,
    setx_batch,
    to_pubeval_pos,
)
from bgrl.agents.pubeval_weights import WC, WR
from bgrl.agents.random_agent import RandomAgent
from bgrl.board import BAR, OFF, OPP_BAR, OPP_OFF, flip, initial_board, make_board
from bgrl.game import play_game
from bgrl.moves import legal_boards


def test_weights_match_the_published_arrays():
    assert WR.shape == (122,) and WC.shape == (122,)
    assert WR[0] == 0.0 and WR[-1] == pytest.approx(3.42040)
    assert WC[0] == pytest.approx(0.25696) and WC[-1] == pytest.approx(-2.75800)
    assert WR[1] == pytest.approx(-0.17160)
    assert WC[1] == pytest.approx(-0.66937)


def test_opening_position_converts_by_hand():
    pos = to_pubeval_pos(initial_board())
    assert pos[24] == 2 and pos[13] == 5 and pos[8] == 3 and pos[6] == 5
    assert pos[1] == -2 and pos[12] == -5 and pos[17] == -3 and pos[19] == -5
    assert pos[25] == 0 and pos[0] == 0 and pos[26] == 0 and pos[27] == 0


def test_bar_and_borne_off_use_tesauro_signs():
    board = make_board(own={6: 2}, opp={20: 1}, own_bar=2, opp_bar=3)
    pos = to_pubeval_pos(board)
    assert pos[6] == 2 and pos[20] == -1
    assert pos[25] == 2                  # our bar stays positive
    assert pos[0] == -3                  # their bar is stored negative
    assert pos[26] == 11                 # our men off
    assert pos[27] == -11                # their men off, negative
    assert board[BAR] == 2 and board[OPP_BAR] == 3
    assert board[OFF] == 11 and board[OPP_OFF] == 11


def test_features_of_known_point_counts():
    def features_for(n_on_24: int) -> np.ndarray:
        pos = np.zeros(28, dtype=np.int32)
        pos[24] = n_on_24
        return setx(pos)

    blot = features_for(1)
    assert blot[1] == 1.0 and blot[:5].sum() == 1.0

    opp_blot = features_for(-1)
    assert opp_blot[0] == 1.0 and opp_blot[:5].sum() == 1.0

    made = features_for(2)
    assert made[2] == 1.0 and made[3] == 0.0 and made[4] == 0.0

    three = features_for(3)
    assert three[2] == 1.0 and three[3] == 1.0 and three[4] == 0.0

    five = features_for(5)
    assert five[2] == 1.0 and five[4] == pytest.approx(1.0)  # (5 - 3) / 2

    # An opponent made point is not a feature in the original setx.
    opp_point = features_for(-2)
    assert opp_point[:5].sum() == 0.0


def test_bar_and_off_features():
    pos = np.zeros(28, dtype=np.int32)
    pos[0] = -4          # four opponent checkers on the bar
    pos[25] = 2          # our bar is not an input
    pos[26] = 15
    x = setx(pos)
    assert x[120] == pytest.approx(2.0)    # -pos[0] / 2
    assert x[121] == pytest.approx(1.0)    # pos[26] / 15
    bare = pos.copy()
    bare[25] = 0
    assert np.array_equal(setx(bare), x)


def test_opening_is_contact_and_split_bearoff_is_a_race():
    assert is_race(initial_board()) is False
    race = make_board(own={6: 5, 5: 5, 4: 5}, opp={24: 5, 23: 5, 22: 5})
    assert is_race(race) is True
    on_bar = make_board(own={6: 5}, opp={24: 5}, own_bar=1)
    assert is_race(on_bar) is False


def test_bearing_off_the_last_checker_is_the_best_score():
    pos = np.zeros(28, dtype=np.int32)
    pos[26] = 15
    assert pubeval(True, pos) == ALL_OFF_SCORE
    assert pubeval(False, pos) == ALL_OFF_SCORE
    scores = pubeval_scores(False, pos.reshape(1, 28))
    assert scores[0] == ALL_OFF_SCORE


def test_fast_scores_match_the_line_by_line_port():
    rng = np.random.default_rng(0)
    boards = [initial_board()]
    race_board = make_board(own={6: 5, 5: 5, 4: 5}, opp={24: 5, 23: 5, 22: 5})
    contact = make_board(own={13: 2, 8: 2, 6: 2}, opp={20: 1, 18: 2}, opp_bar=1)
    walker = RandomAgent(rng)
    board = initial_board()
    for _ in range(40):
        dice = (int(rng.integers(1, 7)), int(rng.integers(1, 7)))
        candidates = legal_boards(board, dice)
        boards.append(candidates[int(walker.rng.integers(len(candidates)))])
        if boards[-1][OFF] == 15:
            board = initial_board()
        else:
            board = flip(boards[-1])
    boards.extend([race_board, contact])

    for board in boards:
        race = is_race(board)
        dice = (int(rng.integers(1, 7)), int(rng.integers(1, 7)))
        candidates = legal_boards(board, dice)
        positions = np.stack([to_pubeval_pos(c) for c in candidates])
        scalar = np.array([pubeval(race, p) for p in positions])
        fast = pubeval_scores(race, positions)
        assert np.allclose(scalar, fast, rtol=0.0, atol=1e-9)
        assert np.allclose(setx_batch(positions), np.stack([setx(p) for p in positions]))
        # The race flag is the pre-move board, shared by every candidate.
        assert np.allclose(score_candidates(board, candidates), fast)


def test_choose_returns_a_candidate_and_plays_a_game():
    board = initial_board()
    candidates = legal_boards(board, (3, 1))
    choice = PubevalAgent().choose(board, candidates, (3, 1))
    assert any(np.array_equal(choice, c) for c in candidates)

    rng = np.random.default_rng(0)
    result = play_game(PubevalAgent(), RandomAgent(np.random.default_rng(1)), rng)
    assert result.points in (1, 2, 3)


def test_make_agent_pubeval_and_missing_network(tmp_path):
    assert isinstance(make_agent("pubeval"), PubevalAgent)
    with pytest.raises(ValueError, match="td:no-such-network.pt"):
        make_agent("td:no-such-network.pt")
    with pytest.raises(ValueError, match="td:"):
        make_agent("td:")
    # A path that exists, but is not a loadable network.
    checkpoint = tmp_path / "games_030000.pt"
    checkpoint.write_bytes(b"not a network")
    with pytest.raises(ValueError, match="games_030000.pt"):
        make_agent(f"td:{checkpoint}")


def test_discover_td_agents_and_script_names(tmp_path, monkeypatch):
    import argparse

    from bgrl.agents import agent_spec, check_agent_name, discover_td_agents, safe_agent_filename

    (tmp_path / "models").mkdir()
    (tmp_path / "runs" / "h40").mkdir(parents=True)
    (tmp_path / "checkpoints" / "nested").mkdir(parents=True)
    (tmp_path / "models" / "best_td.pt").write_bytes(b"pt")
    (tmp_path / "runs" / "h40" / "games_030000.pt").write_bytes(b"pt")
    (tmp_path / "checkpoints" / "nested" / "net.pt").write_bytes(b"pt")
    (tmp_path / "runs" / "notes.txt").write_text("skip")
    assert discover_td_agents(tmp_path) == (
        "td:checkpoints/nested/net.pt",
        "td:models/best_td.pt",
        "td:runs/h40/games_030000.pt",
    )
    assert check_agent_name("pubeval") == "pubeval"
    assert check_agent_name("td:runs/h40/games_030000.pt") == "td:runs/h40/games_030000.pt"
    assert safe_agent_filename("td:runs/h40/games_030000.pt") == "td_runs_h40_games_030000.pt"
    with pytest.raises(ValueError):
        check_agent_name("nope")

    monkeypatch.chdir(tmp_path)
    assert agent_spec("pubeval") == "pubeval"
    assert agent_spec("td:models/best_td.pt") == "td:models/best_td.pt"
    with pytest.raises(argparse.ArgumentTypeError, match="unknown agent"):
        agent_spec("nope")
    with pytest.raises(argparse.ArgumentTypeError, match="checkpoint not found"):
        agent_spec("td:models/missing.pt")
