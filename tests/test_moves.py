"""Tests for whole-turn move generation."""

import itertools

import numpy as np
import pytest

from bgrl.board import (
    BAR,
    OFF,
    OPP_BAR,
    apply_single_move,
    checker_counts,
    flip,
    initial_board,
    is_game_over,
    make_board,
    pip_counts,
)
from bgrl.moves import format_moves, legal_boards, legal_plays

ALL_ROLLS = [(a, b) for a in range(1, 7) for b in range(a, 7)]


# helpers
def keys(boards):
    return [b.tobytes() for b in boards]


def only_result(board, dice):
    results = legal_boards(board, dice)
    assert len(results) == 1, f"expected 1 result, got {len(results)}"
    return results[0]


def blocker(*points):
    return {p: 2 for p in points}


def lone_checker(point, opp):
    """One movable checker on ``point``; the other 14 sit on point 1 and can't bear off."""
    return make_board(own={point: 1, 1: 14}, opp=opp)


# basics
@pytest.mark.parametrize("dice", ALL_ROLLS)
def test_opening_position_all_rolls(dice):
    start = initial_board()
    results = legal_boards(start, dice)
    assert results
    moved_pips = 4 * dice[0] if dice[0] == dice[1] else sum(dice)
    for b in results:
        assert checker_counts(b) == (15, 15)
        assert pip_counts(b)[0] == 167 - moved_pips
    assert len(set(keys(results))) == len(results)


def test_opening_31_can_make_five_point():
    expected = make_board(own={24: 2, 13: 5, 8: 2, 6: 4, 5: 2}, opp={1: 2, 12: 5, 17: 3, 19: 5})
    assert expected.tobytes() in keys(legal_boards(initial_board(), (3, 1)))


def test_dice_order_does_not_matter_to_caller():
    a = sorted(keys(legal_boards(initial_board(), (6, 2))))
    b = sorted(keys(legal_boards(initial_board(), (2, 6))))
    assert a == b


def test_input_board_not_modified():
    start = initial_board()
    legal_boards(start, (6, 6))
    assert np.array_equal(start, initial_board())


def test_format_moves():
    assert format_moves([(BAR, 3), (13, 5), (4, 6)]) == "bar/22 13/8 4/off"
    assert format_moves([]) == "(no move)"


# using both dice, larger-die rule
def test_order_matters_for_non_doubles():
    # 13/7 is blocked, but 13/12/6 plays both dice
    b = lone_checker(13, blocker(7))
    result = only_result(b, (6, 1))
    assert result[6] == 1 and result[13] == 0 and result[12] == 0


def test_must_use_both_dice_when_possible():
    # same position: 13/12 alone must not be offered
    b = lone_checker(13, blocker(7))
    for result in legal_boards(b, (1, 6)):
        assert result[12] == 0


def test_larger_die_rule_either_die_alone():
    # 13/7 or 13/8 alone, both continue into the block on 2
    b = lone_checker(13, blocker(2))
    for dice in [(5, 6), (6, 5)]:
        result = only_result(b, dice)
        assert result[7] == 1 and result[8] == 0


def test_only_smaller_die_playable():
    # 13/7 is blocked; 13/8 works but 8/2 doesn't
    b = lone_checker(13, blocker(7, 2))
    result = only_result(b, (6, 5))
    assert result[8] == 1


def test_larger_die_rule_reports_single_move():
    b = lone_checker(13, blocker(2))
    (_, moves), = legal_plays(b, (5, 6))
    assert moves == ((13, 6),)


# doubles
def test_doubles_play_four_moves():
    for result in legal_boards(initial_board(), (6, 6)):
        assert pip_counts(result)[0] == 167 - 24


def test_partial_doubles_when_blocked():
    # 13/10/7, then 7/4 is blocked
    b = lone_checker(13, blocker(4))
    result = only_result(b, (3, 3))
    assert result[7] == 1
    assert pip_counts(result)[0] == pip_counts(b)[0] - 6


def test_doubles_with_three_moves():
    b = lone_checker(20, blocker(4))
    result = only_result(b, (4, 4))   # 20/16/12/8, then 8/4 is blocked
    assert result[8] == 1


# bar
def test_bar_must_enter_first():
    b = make_board(own={13: 5, 6: 5}, own_bar=1, opp={1: 2})
    for result in legal_boards(b, (3, 5)):
        assert result[BAR] == 0
        assert pip_counts(result)[0] == pip_counts(b)[0] - 8


def test_bar_two_checkers_one_entry_blocked():
    # two on the bar: the 3 enters, the 5 is blocked, nothing else may move
    b = make_board(own={13: 5, 6: 5}, own_bar=2, opp=blocker(20))
    result = only_result(b, (3, 5))
    assert result[BAR] == 1 and result[22] == 1
    assert result[13] == 5 and result[6] == 5


def test_bar_fully_blocked_passes_turn():
    b = make_board(own={6: 5}, own_bar=1, opp=blocker(19, 20, 21, 22, 23, 24))
    for dice in ALL_ROLLS:
        result = only_result(b, dice)
        assert np.array_equal(result, b)


def test_bar_doubles_enter_then_move_on():
    b = make_board(own={6: 5}, own_bar=2, opp={1: 2})
    for result in legal_boards(b, (4, 4)):
        assert result[BAR] == 0
        assert pip_counts(result)[0] == pip_counts(b)[0] - 16


def test_bar_entry_hits():
    b = make_board(own={6: 5}, own_bar=1, opp={22: 1, 1: 2})
    hits = [r for r in legal_boards(b, (3, 1)) if r[OPP_BAR] == 1]
    assert hits


# blocked points and hitting
def test_never_lands_on_blocked_point():
    b = make_board(own={13: 2, 8: 2}, opp=blocker(11, 10, 7, 5))
    for dice in ALL_ROLLS:
        for result in legal_boards(b, dice):
            for p in (11, 10, 7, 5):
                assert result[p] == -2


def test_hit_moves_opponent_checker_to_bar():
    b = lone_checker(13, {9: 1, 20: 2})
    # 13/9*/5/1, then the last 4 bears off
    result = only_result(b, (4, 4))
    assert result[OPP_BAR] == 1 and result[9] == 0
    assert checker_counts(result) == (15, 15)


# bearing off
def test_no_bear_off_with_checker_outside_home():
    b = make_board(own={7: 1, 2: 2, 1: 2}, opp={20: 2})
    for dice in ALL_ROLLS:
        for result in legal_boards(b, dice):
            if result[OFF] > b[OFF]:              # only after 7 came home
                assert result[7] == 0


def test_bear_off_exact_and_higher_die():
    b = make_board(own={4: 1, 2: 1}, opp={20: 2})
    results = legal_boards(b, (6, 5))
    assert len(results) == 1
    assert results[0][OFF] == 15


def test_higher_die_disallowed_must_move_inside():
    # a 5 can't bear off from 3 while a checker is on 6 (or on 5 after 6/5)
    b = make_board(own={6: 1, 3: 1}, opp={20: 2})
    plays = legal_plays(b, (5, 1))
    assert plays
    for _, moves in plays:
        assert (3, 5) not in moves


def test_win_mid_turn_need_not_use_remaining_die():
    # last checker on 2: 2/off with the 6, or 2/1* then 1/off
    b = make_board(own={2: 1}, opp={1: 1, 20: 2})
    results = legal_boards(b, (6, 1))
    assert len(results) == 2
    assert all(r[OFF] == 15 for r in results)
    assert sorted(int(r[OPP_BAR]) for r in results) == [0, 1]


# duplicates and passes
def test_no_duplicates():
    for dice in ALL_ROLLS:
        ks = keys(legal_boards(initial_board(), dice))
        assert len(ks) == len(set(ks))


def test_no_legal_move_returns_unchanged_board():
    b = lone_checker(13, blocker(7, 8))
    plays = legal_plays(b, (6, 5))
    assert len(plays) == 1
    assert np.array_equal(plays[0][0], b) and plays[0][1] == ()
    assert plays[0][0] is not b


def test_pass_when_no_legal_move():
    b = lone_checker(13, blocker(7, 8))
    results = legal_boards(b, (6, 5))
    assert len(results) == 1 and np.array_equal(results[0], b)


# random play: property test and brute-force oracle
def _check_result(before, after, dice):
    assert checker_counts(after) == (15, 15)
    # opponent points only change by being hit
    for p in range(1, 25):
        if before[p] <= -2:
            assert after[p] == before[p], f"landed on blocked point {p}"
        if after[p] < 0:
            assert after[p] == before[p]
    hits = int(after[OPP_BAR] - before[OPP_BAR])
    assert hits >= 0
    if after[BAR] > 0:
        for p in range(1, 19):
            assert after[p] == before[p]
    max_pips = 4 * dice[0] if dice[0] == dice[1] else sum(dice)
    assert 0 <= pip_counts(before)[0] - pip_counts(after)[0] <= max_pips


def _reference_legal_boards(board, dice):
    """Slow brute-force version of the turn rules, used as an oracle."""
    d1, d2 = dice
    orders = [[d1] * 4] if d1 == d2 else [[d1, d2], [d2, d1]]
    leaves = []

    def rec(b, remaining, used):
        if b[OFF] == 15:                       # won, remaining dice don't matter
            leaves.append((b.tobytes(), len(orders[0]), used))
            return
        sources = [s for s in range(1, 26) if remaining and _legal(b, s, remaining[0])]
        if not sources:
            leaves.append((b.tobytes(), len(used), used))
            return
        for s in sources:
            rec(apply_single_move(b, s, remaining[0]), remaining[1:], used + [remaining[0]])

    for order in orders:
        rec(board, order, [])
    best = max(n for _, n, _ in leaves)
    kept = [(k, used) for k, n, used in leaves if n == best]
    if d1 != d2 and best == 1 and any(used == [max(dice)] for _, used in kept):
        kept = [(k, used) for k, used in kept if used == [max(dice)]]
    return {k for k, _ in kept} if best > 0 else {board.tobytes()}


def _legal(b, src, die):
    try:
        apply_single_move(b, src, die)
        return True
    except ValueError:
        return False


def test_matches_reference_implementation():
    rng = np.random.default_rng(2024)
    board = initial_board()
    for _ in range(1500):
        dice = tuple(int(x) for x in rng.integers(1, 7, size=2))
        results = legal_boards(board, dice)
        assert set(keys(results)) == _reference_legal_boards(board, dice), (board, dice)
        board = results[rng.integers(len(results))]
        board = initial_board() if is_game_over(board) else flip(board)


def test_property_random_play():
    rng = np.random.default_rng(12345)
    board = initial_board()
    positions_checked = 0
    while positions_checked < 3000:
        dice = tuple(int(x) for x in rng.integers(1, 7, size=2))
        results = legal_boards(board, dice)
        ks = keys(results)
        assert len(ks) == len(set(ks))
        for after in results:
            _check_result(board, after, dice)
        positions_checked += 1
        board = results[rng.integers(len(results))]
        board = initial_board() if is_game_over(board) else flip(board)
