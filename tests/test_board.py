"""Tests for bgrl.board."""
 
# Tests for board.py, the single-checker rules and the board itself.
# Each test sets up a small position, does one thing, and checks the result
# with assert. If an assert is false, pytest reports that test as failed.
# The tests are grouped the same way as board.py:
#   - representation: starting position, checker counts, pip counts, flip()
#   - single moves: normal moves, blocked points, hitting, entering from the bar
#   - bearing off: exact die, higher die, not allowed while checkers are outside
#   - game end: game over check and single / gammon / backgammon scoring
#   - render: quick check that the text board prints properly
# Most tests build their own position with make_board(). Remember that any
# checkers not placed on the board count as already borne off.
# Run them with: pytest tests/test_board.py
 
import numpy as np
import pytest
 
from bgrl.board import (
    BAR,
    OFF,
    OPP_BAR,
    OPP_OFF,
    apply_single_move,
    can_move,
    checker_counts,
    flip,
    initial_board,
    is_game_over,
    is_valid,
    make_board,
    pip_counts,
    win_points,
)
from bgrl.render import render
 
 
# representation
 
# Basic sanity check: both sides start with all 15 checkers.
def test_initial_board_has_15_checkers_per_side():
    assert checker_counts(initial_board()) == (15, 15)
 
 
# Checks the exact starting layout for both sides, that nothing starts on the
# bar or borne off, and that the array has the right type and length (28).
def test_initial_board_layout():
    b = initial_board()
    assert (b[24], b[13], b[8], b[6]) == (2, 5, 3, 5)
    assert (b[1], b[12], b[17], b[19]) == (-2, -5, -3, -5)
    assert b[OFF] == b[BAR] == b[OPP_BAR] == b[OPP_OFF] == 0
    assert b.dtype == np.int8 and b.shape == (28,)
 
 
# Known backgammon fact: both players start with a pip count of 167.
def test_initial_pip_count_is_167_each():
    assert pip_counts(initial_board()) == (167, 167)
 
 
# Flipping a board twice should give back exactly the same board.
# We use a messy position (checkers on the bar for both sides) to make it harder.
def test_flip_is_its_own_inverse():
    b = make_board(own={24: 1, 6: 5, 3: 2}, opp={1: 1, 19: 4}, own_bar=2, opp_bar=1)
    assert np.array_equal(flip(flip(b)), b)
 
 
# The starting position looks the same from both sides, so flipping it
# shouldn't change anything.
def test_initial_position_is_symmetric():
    assert np.array_equal(flip(initial_board()), initial_board())
 
 
# Checks flip() moves everything to the right place: points become 25 - p,
# signs swap, and bar / borne-off counts swap between the players.
# Before the flip we have 4 checkers on the board (3 + 1 on the bar) so 11 are off,
# and the opponent has 2 on the board so 13 are off. After the flip those swap.
def test_flip_swaps_points_bar_and_off():
    b = make_board(own={24: 3}, opp={5: 2}, own_bar=1)
    f = flip(b)
    assert f[1] == -3          # our point 24 is their point 1
    assert f[20] == 2          # their checkers on our 5 are on their 20
    assert f[OPP_BAR] == 1 and f[BAR] == 0
    assert f[OFF] == 13 and f[OPP_OFF] == 11
 
 
# make_board should count every checker we didn't place as borne off:
# 2 placed for us -> 13 off, 3 placed for them -> 12 off.
def test_make_board_fills_off_counts():
    b = make_board(own={6: 2}, opp={20: 3})
    assert b[OFF] == 13 and b[OPP_OFF] == 12
    assert is_valid(b)
 
 
# single moves
 
# A normal move from the start: 13 with a 5 lands on 8.
# 13 goes from 5 checkers to 4, and 8 goes from 3 to 4.
def test_simple_move():
    b = apply_single_move(initial_board(), 13, 5)
    assert b[13] == 4 and b[8] == 4
    assert is_valid(b)
 
 
# apply_single_move works on a copy, so the board we pass in must not change.
def test_apply_single_move_does_not_modify_input():
    b = initial_board()
    apply_single_move(b, 24, 3)
    assert np.array_equal(b, initial_board())
 
 
# 6 with a 5 would land on point 1, where the opponent has 2 checkers.
# can_move should say no, and apply_single_move should raise an error.
def test_cannot_land_on_blocked_point():
    b = initial_board()
    assert not can_move(b, 6, 5)       # point 1 is blocked
    with pytest.raises(ValueError):
        apply_single_move(b, 6, 5)
 
 
# Our checker on 10 moves 3 onto point 7, where the opponent has a single
# checker. Ours should now be on 7, theirs on the bar, and nothing lost.
def test_hit_sends_blot_to_opponent_bar():
    b = make_board(own={10: 1}, opp={7: 1, 20: 1})
    after = apply_single_move(b, 10, 3)
    assert after[7] == 1
    assert after[OPP_BAR] == 1
    assert checker_counts(after) == (15, 15)
 
 
# You can only move your own checkers: point 20 is empty at the start,
# and point 1 has the opponent's checkers.
def test_cannot_move_from_empty_or_opponent_point():
    b = initial_board()
    assert not can_move(b, 20, 1)
    assert not can_move(b, 1, 1)
 
 
# Entering from the bar with a 3 should land on point 25 - 3 = 22.
def test_bar_entry_lands_on_25_minus_die():
    b = make_board(own={6: 5}, own_bar=1, opp={1: 2})
    after = apply_single_move(b, BAR, 3)
    assert after[22] == 1 and after[BAR] == 0
 
 
# Same as above, but the opponent has 2 checkers on 22, so we can't enter with a 3.
def test_bar_entry_blocked():
    b = make_board(own={6: 5}, own_bar=1, opp={22: 2})
    assert not can_move(b, BAR, 3)
 
 
# Entering can also hit: a single opponent checker on 22 goes to their bar.
def test_bar_entry_hits_blot():
    b = make_board(own={6: 5}, own_bar=1, opp={22: 1})
    after = apply_single_move(b, BAR, 3)
    assert after[22] == 1 and after[OPP_BAR] == 1
 
 
# With a checker on the bar, we're not allowed to move anything else first.
# The checker on 13 can't move, but entering from the bar is fine.
def test_must_enter_from_bar_before_other_moves():
    b = make_board(own={13: 5}, own_bar=1)
    assert not can_move(b, 13, 2)
    assert can_move(b, BAR, 2)
 
 
# bearing off
 
# All checkers are home, so a 4 bears off a checker from the 4-point exactly.
def test_bear_off_with_exact_die():
    b = make_board(own={4: 2, 2: 1})
    after = apply_single_move(b, 4, 4)
    assert after[4] == 1 and after[OFF] == b[OFF] + 1
 
 
# One checker is still on point 7 (outside home), so no bearing off at all,
# not with the exact die (3) and not with a bigger one (6).
def test_no_bear_off_while_checker_outside_home():
    b = make_board(own={7: 1, 3: 2})
    assert not can_move(b, 3, 3)
    assert not can_move(b, 3, 6)
 
 
# A checker on the bar also stops bearing off, even if the rest are home.
def test_no_bear_off_while_checker_on_bar():
    b = make_board(own={3: 2}, own_bar=1, opp={20: 2})
    assert not can_move(b, 3, 3)
 
 
# A 6 is more than the checker on 4 needs, but since 4 is our highest point
# (nothing on 5 or 6) it's allowed to bear off.
def test_higher_die_bears_off_from_highest_point():
    b = make_board(own={4: 1, 2: 2})
    assert can_move(b, 4, 6)
    after = apply_single_move(b, 4, 6)
    assert after[4] == 0 and after[OFF] == b[OFF] + 1
 
 
# Same position: the 6 can't be used on the checkers on 2, because there's
# still a higher checker on 4. A normal 2 from the 2-point is still fine.
def test_higher_die_cannot_bear_off_lower_checker():
    b = make_board(own={4: 1, 2: 2})
    assert not can_move(b, 2, 6)          # the checker on 4 is higher
    assert can_move(b, 2, 2)
 
 
# The checker on 6 is higher than the one on 3, so the 5 can't bear off from 3.
# The 5 can still be played from 6 (a normal move from 6 to 1).
def test_higher_die_disallowed_when_checker_above_die():
    # a 5 can't bear off from 3 while 6 is occupied
    b = make_board(own={6: 1, 3: 1})
    assert not can_move(b, 3, 5)
    assert can_move(b, 6, 5)
 
 
# game end
 
# The start isn't game over. A board where we placed nothing means all our
# checkers are off, so it is game over, and it should still be game over from
# the opponent's side (after flip).
def test_game_over_detection():
    assert not is_game_over(initial_board())
    b = make_board(opp={20: 2})
    assert is_game_over(b)
    assert is_game_over(flip(b))
 
 
# For the scoring tests we've borne off everything (nothing placed for us).
# Here the opponent has 5 left, so they bore off 10, so it's a single (1 point).
def test_single_win():
    b = make_board(opp={20: 5})
    assert win_points(b) == 1
 
 
# Opponent has all 15 still on the board (none off), but none on the bar or
# in our home board (1-6), so it's a gammon (2 points).
def test_gammon():
    b = make_board(opp={20: 10, 13: 5})
    assert win_points(b) == 2
 
 
# None off and one checker still in our home board (point 3) -> backgammon (3 points).
def test_backgammon_with_checker_in_winners_home():
    b = make_board(opp={20: 14, 3: 1})
    assert win_points(b) == 3
 
 
# None off and one checker still on the bar -> also a backgammon.
def test_backgammon_with_checker_on_bar():
    b = make_board(opp={20: 14}, opp_bar=1)
    assert win_points(b) == 3


# Names the rule checklist looks up, covering the same scores as the tests above.
def test_single_game_scored():
    assert win_points(make_board(opp={20: 5})) == 1


def test_gammon_scored():
    assert win_points(make_board(opp={20: 10, 13: 5})) == 2


def test_backgammon_scored_checker_in_winners_home():
    assert win_points(make_board(opp={20: 14, 3: 1})) == 3
 
 
# win_points should refuse to score a game that isn't finished.
def test_win_points_rejects_unfinished_game():
    with pytest.raises(ValueError):
        win_points(initial_board())
 
 
# render
 
# Quick check that the text board prints the pip count and all 24 point numbers.
def test_render_shows_all_points():
    text = render(initial_board())
    assert "pips 167" in text
    for p in range(1, 25):
        assert f"{p:2d}" in text