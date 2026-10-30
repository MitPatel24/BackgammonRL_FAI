"""Tests for the 198-input encoding."""

import numpy as np

from bgrl.board import flip, initial_board, make_board
from bgrl.encoding import NUM_FEATURES, encode, encode_batch
from bgrl.moves import legal_boards


def units(point):
    return slice(4 * (point - 1), 4 * point)


def their_units(their_point):
    return slice(96 + 4 * (their_point - 1), 96 + 4 * their_point)


def test_length_and_dtype():
    x = encode(initial_board())
    assert x.shape == (NUM_FEATURES,) == (198,)
    assert x.dtype == np.float32


def test_starting_position():
    x = encode(initial_board())
    expected_ours = {24: [1, 1, 0, 0], 13: [1, 1, 1, 1], 8: [1, 1, 1, 0], 6: [1, 1, 1, 1]}
    for p in range(1, 25):
        assert list(x[units(p)]) == expected_ours.get(p, [0, 0, 0, 0]), p
        assert list(x[their_units(p)]) == expected_ours.get(p, [0, 0, 0, 0]), p
    assert list(x[192:196]) == [0, 0, 0, 0]
    assert list(x[196:198]) == [1, 0]
    assert x.sum() == 13 + 13 + 1


def test_unit4_and_bar_off_scaling():
    b = make_board(own={6: 9}, opp={20: 1}, own_bar=2, opp_bar=3)
    x = encode(b)
    assert list(x[units(6)]) == [1, 1, 1, 3.0]          # (9 - 3) / 2
    assert list(x[their_units(5)]) == [1, 0, 0, 0]
    assert x[192] == 1.0 and x[194] == 1.5
    np.testing.assert_allclose(x[193], 4 / 15)
    np.testing.assert_allclose(x[195], 11 / 15)


def test_on_roll_flag():
    assert list(encode(initial_board(), on_roll=False)[196:198]) == [0, 1]


def test_flip_symmetry():
    b = make_board(own={24: 1, 8: 4, 3: 2}, opp={1: 3, 12: 1, 19: 6}, own_bar=1)
    x, y = encode(b, on_roll=True), encode(flip(b), on_roll=False)
    np.testing.assert_array_equal(x[0:96], y[96:192])
    np.testing.assert_array_equal(x[96:192], y[0:96])
    np.testing.assert_array_equal(x[192:194], y[194:196])
    np.testing.assert_array_equal(x[196:198], y[196:198][::-1])


def test_value_ranges_over_many_positions():
    rng = np.random.default_rng(0)
    board, boards = initial_board(), []
    for _ in range(500):
        results = legal_boards(board, rng.integers(1, 7, size=2))
        board = results[rng.integers(len(results))]
        boards.append(board)
        board = initial_board() if board[0] == 15 else flip(board)
    X = encode_batch(boards)
    assert X.shape == (500, 198)
    binary = np.r_[0:192].reshape(48, 4)[:, :3].ravel()
    assert set(np.unique(X[:, binary])) <= {0.0, 1.0}
    assert X[:, 3:192:4].min() >= 0 and X[:, 3:192:4].max() <= 6.0      # (15 - 3) / 2
    assert X[:, 192:196].min() >= 0 and X[:, [193, 195]].max() <= 1.0
    assert X[:, [192, 194]].max() <= 7.5


def test_batch_matches_single():
    boards = legal_boards(initial_board(), (6, 6))
    X = encode_batch(boards, on_roll=False)
    for row, b in zip(X, boards):
        np.testing.assert_array_equal(row, encode(b, on_roll=False))
