"""Tests for TurnBuilder."""

import numpy as np
import pytest

from bgrl.board import BAR, OFF, flip, initial_board, is_game_over, make_board
from bgrl.interactive import TurnBuilder
from bgrl.moves import legal_boards, legal_plays


def blocker(*points):
    return {p: 2 for p in points}


def test_opening_31_make_five_point():
    turn = TurnBuilder(initial_board(), (3, 1))
    assert not turn.done
    turn.play(8, 3)
    turn.play(6, 1)
    assert turn.done and turn.legal_moves() == []
    assert turn.board[5] == 2


def test_order_matters_only_legal_order_offered():
    # point 7 is blocked, so only 1 then 6 works
    b = make_board(own={13: 1, 1: 14}, opp=blocker(7))
    turn = TurnBuilder(b, (6, 1))
    assert turn.legal_moves() == [(13, 1)]
    turn.play(13, 1)
    assert turn.legal_moves() == [(12, 6)]


def test_larger_die_rule_enforced():
    b = make_board(own={13: 1, 1: 14}, opp=blocker(2))
    turn = TurnBuilder(b, (5, 6))
    assert turn.legal_moves() == [(13, 6)]
    turn.play(13, 6)
    assert turn.done


def test_bar_first():
    b = make_board(own={13: 5, 6: 5}, own_bar=1, opp={1: 2})
    turn = TurnBuilder(b, (3, 5))
    assert {src for src, _ in turn.legal_moves()} == {BAR}


def test_pass():
    b = make_board(own={6: 5}, own_bar=1, opp=blocker(19, 20, 21, 22, 23, 24))
    turn = TurnBuilder(b, (3, 5))
    assert turn.is_pass and turn.done and turn.legal_moves() == []


def test_illegal_move_rejected_and_undo():
    turn = TurnBuilder(initial_board(), (6, 5))
    with pytest.raises(ValueError):
        turn.play(6, 5)                            # point 1 is blocked
    turn.play(24, 6)
    turn.undo()
    assert np.array_equal(turn.board, initial_board()) and turn.moves == []


def test_bear_off_destinations():
    b = make_board(own={4: 1, 2: 1}, opp={20: 2})
    turn = TurnBuilder(b, (6, 5))
    assert turn.destinations(4) == {0: 5}          # uses the smaller die
    turn.play(4, 5)
    turn.play(2, 6)
    assert turn.done and turn.board[OFF] == 15


def test_every_completed_turn_is_a_legal_board():
    rng = np.random.default_rng(3)
    board = initial_board()
    for _ in range(400):
        dice = tuple(int(x) for x in rng.integers(1, 7, size=2))
        finals = {b.tobytes() for b in legal_boards(board, dice)}
        turn = TurnBuilder(board, dice)
        while not turn.done:
            moves = turn.legal_moves()
            assert moves, "stuck before completing a legal play"
            turn.play(*moves[rng.integers(len(moves))])
        assert turn.board.tobytes() in finals
        board = initial_board() if is_game_over(turn.board) else flip(turn.board)


def test_every_legal_board_can_be_clicked():
    rng = np.random.default_rng(4)
    board = initial_board()
    for _ in range(300):
        dice = tuple(int(x) for x in rng.integers(1, 7, size=2))
        plays = legal_plays(board, dice)
        for result, moves in plays:
            turn = TurnBuilder(board, dice)
            for move in moves:
                turn.play(*move)
            assert turn.done and np.array_equal(turn.board, result)
        board = plays[rng.integers(len(plays))][0]
        board = initial_board() if is_game_over(board) else flip(board)
