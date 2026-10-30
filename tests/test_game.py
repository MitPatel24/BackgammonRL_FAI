"""Tests for a full game: opening roll and games between agents."""

import numpy as np

from bgrl.agents import RandomAgent
from bgrl.board import OFF, is_valid
from bgrl.game import opening_roll, play_game


def test_opening_roll_never_doubles_and_higher_die_starts():
    rng = np.random.default_rng(0)
    for _ in range(200):
        first, (a, b) = opening_roll(rng)
        assert a != b
        assert first == (0 if a > b else 1)


def test_500_random_games_terminate_with_valid_results():
    for seed in range(500):
        result = play_game(
            RandomAgent(np.random.default_rng(seed + 1000)),
            RandomAgent(np.random.default_rng(seed + 2000)),
            np.random.default_rng(seed),
        )
        assert result.winner in (0, 1)
        assert result.points in (1, 2, 3)
        assert is_valid(result.final_board)
        assert int(result.final_board[OFF]) == 15
