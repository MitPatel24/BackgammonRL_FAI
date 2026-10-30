"""Tests for the random and heuristic agents."""

import numpy as np
import pytest

from bgrl.agents import HeuristicAgent, RandomAgent, make_agent
from bgrl.agents.heuristic_agent import heuristic_scores
from bgrl.board import OPP_BAR, initial_board, make_board
from bgrl.game import play_game
from bgrl.moves import legal_boards


def is_candidate(choice, candidates):
    return any(choice.tobytes() == c.tobytes() for c in candidates)


# random
def test_random_agent_returns_candidate_and_is_reproducible():
    candidates = legal_boards(initial_board(), (6, 4))
    picks_1 = [RandomAgent(np.random.default_rng(3)).choose(initial_board(), candidates, (6, 4)) for _ in range(5)]
    picks_2 = [RandomAgent(np.random.default_rng(3)).choose(initial_board(), candidates, (6, 4)) for _ in range(5)]
    for a, b in zip(picks_1, picks_2):
        assert is_candidate(a, candidates) and np.array_equal(a, b)


# heuristic
def test_heuristic_prefers_hitting():
    # 13/9* hits the blot on 9
    board = make_board(own={13: 2, 6: 2}, opp={9: 1, 20: 2})
    candidates = legal_boards(board, (4, 1))
    choice = HeuristicAgent().choose(board, candidates, (4, 1))
    assert choice[OPP_BAR] == 1


def test_heuristic_makes_point_with_opening_31():
    board = initial_board()
    choice = HeuristicAgent().choose(board, legal_boards(board, (3, 1)), (3, 1))
    assert choice[5] == 2 and choice[8] == 2 and choice[6] == 4   # 8/5 6/5


def test_heuristic_scores_penalise_blots():
    board = make_board(own={8: 2, 6: 2})
    safe = make_board(own={8: 2, 5: 2})
    blotty = make_board(own={8: 1, 7: 1, 6: 1, 5: 1})
    s_safe, s_blotty = heuristic_scores(board, [safe, blotty])
    assert s_safe > s_blotty


def test_heuristic_beats_random():
    rng = np.random.default_rng(0)
    heuristic, rand = HeuristicAgent(), RandomAgent(np.random.default_rng(1))
    wins = sum(play_game(heuristic, rand, rng, first_player=i % 2).winner == 0 for i in range(200))
    assert wins > 140


def test_make_agent():
    assert isinstance(make_agent("random", np.random.default_rng(0)), RandomAgent)
    assert isinstance(make_agent("heuristic"), HeuristicAgent)
    with pytest.raises(ValueError):
        make_agent("nope")
