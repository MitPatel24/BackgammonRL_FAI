"""Tests for bgrl.agents.td_agent."""

import numpy as np
import pytest

pytest.importorskip("torch")  # skip these tests if torch isn't installed

from bgrl.agents import RandomAgent
from bgrl.agents.td_agent import TDAgent
from bgrl.board import initial_board
from bgrl.game import play_game
from bgrl.moves import legal_boards
from bgrl.td.network import TDNet


def test_returns_one_of_the_candidates():
    agent = TDAgent(TDNet(seed=0))
    candidates = legal_boards(initial_board(), (3, 1)) # all possible legal board positions based on params
    chosen = agent.choose(initial_board(), candidates, (3, 1))
    assert any(chosen is c for c in candidates) # ensures that the agent selects one of the legal positions provided


def test_one_value_per_candidate_between_0_and_1():
    # checks that there is one value returned by the network for each candidate
      # and that it is between 0 and 1
    candidates = legal_boards(initial_board(), (6, 5))
    v = TDAgent(TDNet(seed=0)).values(candidates)
    assert v.shape == (len(candidates),)
    assert np.all((v > 0) & (v < 1))


def test_picks_the_highest_value():
    # verifies that the choose function correctly selects the candidate with highest value,
      # by overriding actual values
    candidates = legal_boards(initial_board(), (4, 2))
    agent = TDAgent(TDNet(seed=0))
    target = len(candidates) - 1
    # Fake network output: only the last candidate looks good.
    agent.values = lambda boards: np.where(np.arange(len(boards)) == target, 0.9, 0.1)
    assert agent.choose(initial_board(), candidates, (4, 2)) is candidates[target]


def test_plays_full_games_with_only_legal_moves():
    # checks that in a complete game the agent doesn't choose an illegal board - or crash the game for some reason
    # play_game raises if an agent returns a board that isn't a legal candidate
    rng = np.random.default_rng(0)
    agent = TDAgent(TDNet(seed=1))
    for i in range(3):
        result = play_game(agent, RandomAgent(np.random.default_rng(i)), rng, first_player=i % 2)
        assert result.points in (1, 2, 3)


def test_from_checkpoint(tmp_path):
    # checks that a saved and loaded neural network has identitcal predictions for same candidate boards 
    net = TDNet(seed=5)
    path = tmp_path / "net.pt"
    net.save(path)
    candidates = legal_boards(initial_board(), (5, 5))
    a, b = TDAgent(net), TDAgent.from_checkpoint(path)
    assert np.array_equal(a.values(candidates), b.values(candidates))
