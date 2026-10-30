"""Board representation and single-checker moves.
 
A board is an int8 array of length 28, always from the view of the player to move:
    0       our checkers borne off
    1..24   points (+n ours, -n theirs); we move 24 -> 1, home is 1..6
    25      our bar
    26      their bar (positive)
    27      their checkers borne off (positive)
"""
 
# This file is the base of the whole engine. Everything else (moves.py, game.py,
# the agents, the encoding and the GUI) imports from here.
# It covers:
#   - how a board is stored (a 28-number array, always from the side to move)
#   - the starting position, and a helper to build custom positions for tests
#   - flip(), which turns the board around to the other player's view
#   - the rules for moving ONE checker with ONE die: blocked points, hitting,
#     entering from the bar and bearing off (can_move / move_inplace)
#   - counting checkers and pips, checking if the game is over, and scoring
#     single / gammon / backgammon
# Rules about the whole turn (using both dice, doubles, larger die) are NOT here,
# those are in moves.py.
 
from __future__ import annotations
 
from collections.abc import Mapping
 
import numpy as np
 
# Names for the special slots in the array, so we can write board[BAR]
# instead of a magic number like board[25].
OFF = 0
BAR = 25
OPP_BAR = 26
OPP_OFF = 27
BOARD_SIZE = 28
NUM_CHECKERS = 15
 
# int8 holds -128..127, which is more than enough (a slot never has more than 15).
# Small boards use less memory, which helps once training creates millions of them.
DTYPE = np.int8
 
# Our home board is points 1 to 6 (range stops before 7).
HOME_POINTS = range(1, 7)
 
 
# The normal starting position. Ours: 2 on 24, 5 on 13, 3 on 8, 5 on 6.
# The opponent has the mirror image, stored as negative numbers
# (their point q is our point 25 - q).
def initial_board() -> np.ndarray:
    board = np.zeros(BOARD_SIZE, dtype=DTYPE)
    board[24], board[13], board[8], board[6] = 2, 5, 3, 5
    board[1], board[12], board[17], board[19] = -2, -5, -3, -5
    return board
 
 
# Builds a custom position, mostly for tests, e.g. make_board(own={6: 2}, opp={20: 2}).
# Any checkers we don't place anywhere are counted as borne off, so both sides
# always add up to 15.
def make_board(
    own: Mapping[int, int] | None = None,
    opp: Mapping[int, int] | None = None,
    own_bar: int = 0,
    opp_bar: int = 0,
) -> np.ndarray:
    """Build a test position. Both dicts use our point numbers; unplaced checkers count as off."""
    # Use empty dicts if nothing was passed in.
    own = own or {}
    opp = opp or {}
    board = np.zeros(BOARD_SIZE, dtype=DTYPE)
 
    # Place our checkers (positive numbers).
    for point, n in own.items():
        _check_point(point)
        board[point] = n
 
    # Place the opponent's checkers (negative numbers). A point can't hold
    # checkers from both sides, so we stop if that happens.
    for point, n in opp.items():
        _check_point(point)
        if board[point] != 0:
            raise ValueError(f"point {point} has checkers from both sides")
        board[point] = -n
 
    # Checkers on the bar for each side.
    board[BAR] = own_bar
    board[OPP_BAR] = opp_bar
 
    # Make sure nobody has more than 15 checkers, then put the rest in the
    # borne-off slots.
    own_on_board = sum(own.values()) + own_bar
    opp_on_board = sum(opp.values()) + opp_bar
    if own_on_board > NUM_CHECKERS or opp_on_board > NUM_CHECKERS:
        raise ValueError("more than 15 checkers for one side")
    board[OFF] = NUM_CHECKERS - own_on_board
    board[OPP_OFF] = NUM_CHECKERS - opp_on_board
    return board
 
 
# Small helper for make_board: point numbers have to be 1 to 24.
def _check_point(point: int) -> None:
    if not 1 <= point <= 24:
        raise ValueError(f"point must be in 1..24, got {point}")
 
 
# Turns the board around so it's from the other player's point of view.
# game.py calls this after every turn, which is why all the rules only have to be
# written for one direction (moving 24 -> 1). Flipping twice gives the original back.
def flip(board: np.ndarray) -> np.ndarray:
    """The same position from the opponent's view."""
    flipped = np.empty(BOARD_SIZE, dtype=DTYPE)
    # board[24:0:-1] reads points 24, 23, ..., 1 (backwards), so point p becomes
    # point 25 - p. The minus sign swaps whose checkers are positive.
    flipped[1:25] = -board[24:0:-1]
    # Swap the borne-off counts and the bar counts between the two players.
    flipped[OFF] = board[OPP_OFF]
    flipped[OPP_OFF] = board[OFF]
    flipped[BAR] = board[OPP_BAR]
    flipped[OPP_BAR] = board[BAR]
    return flipped
 
 
# True if all our checkers are in the home board (points 1-6) or already off.
# We're only allowed to bear off when this is true.
def all_home(board) -> bool:
    # A checker on the bar isn't home.
    if board[BAR] > 0:
        return False
    # Any of our checkers on points 7-24 means we can't bear off yet.
    for point in range(7, 25):
        if board[point] > 0:
            return False
    return True
 
 
# The main rule check: can we move one checker from from_point using this one die?
# It only looks at one checker and one die. Using both dice, doubles and the
# larger-die rule are all handled in moves.py, which calls this for every step.
def can_move(board, from_point: int, die: int) -> bool:
    """Is this single move legal? Whole-turn rules are handled in moves.py."""
    # Entering from the bar: we need a checker there, and it lands on point
    # 25 - die (inside the opponent's home board). >= -1 means the point is
    # empty, ours, or has a single opponent checker we can hit. -2 or less is blocked.
    if from_point == BAR:
        if board[BAR] <= 0:
            return False
        return board[BAR - die] >= -1
 
    # Everything on the bar has to enter before any other checker moves.
    if board[BAR] > 0:
        return False
    # The starting point has to be a real point and actually have one of our checkers.
    if not 1 <= from_point <= 24 or board[from_point] <= 0:
        return False
 
    # Normal move: we move downwards, so the destination is from_point - die.
    # If it's still on the board, it just can't be blocked (2+ opponent checkers).
    dest = from_point - die
    if dest >= 1:
        return board[dest] >= -1
 
    # If we get here the move would go off the board, so it's a bear-off.
    # Not allowed unless all our checkers are home.
    if not all_home(board):
        return False
    # Exact roll, e.g. a 4 from the 4-point.
    if dest == 0:
        return True
    # A die larger than needed may only bear off from the highest occupied point.
    # So check there's nothing of ours on a higher home point.
    for point in range(from_point + 1, 7):
        if board[point] > 0:
            return False
    return True
 
 
# Actually moves the checker. It doesn't check anything because can_move has
# already said yes, which keeps it fast. It changes the board passed in
# instead of making a copy.
def move_inplace(board, from_point: int, die: int) -> None:
    """Apply a move that is already known to be legal."""
    # Take the checker off its starting point (or off the bar).
    if from_point == BAR:
        board[BAR] -= 1
    else:
        board[from_point] -= 1
 
    # Went past point 1, so the checker is borne off.
    dest = from_point - die
    if dest <= 0:
        board[OFF] += 1
        return
 
    # Hitting: if exactly one opponent checker is there, it goes to their bar.
    if board[dest] == -1:
        board[dest] = 0
        board[OPP_BAR] += 1
    # Put our checker on the destination point.
    board[dest] += 1
 
 
# Safe version of a single move, used by the GUI. Checks the die and the move,
# then works on a copy so the original board isn't changed.
def apply_single_move(board: np.ndarray, from_point: int, die: int) -> np.ndarray:
    """Return a new board with the move applied (raises ValueError if illegal)."""
    if not 1 <= die <= 6:
        raise ValueError(f"die must be in 1..6, got {die}")
    if not can_move(board, from_point, die):
        raise ValueError(f"illegal move: from {from_point} with die {die}")
    new_board = board.copy()
    move_inplace(new_board, from_point, die)
    return new_board
 
 
# Counts every checker for each side (on points + bar + borne off).
# Both should always be 15, so the tests use this to catch lost or extra checkers.
def checker_counts(board: np.ndarray) -> tuple[int, int]:
    # Convert to a bigger int type first so the sums can't overflow int8.
    points = board[1:25].astype(np.int64)
    # points[points > 0] keeps only our checkers, points[points < 0] only theirs.
    ours = int(points[points > 0].sum()) + int(board[BAR]) + int(board[OFF])
    theirs = int(-points[points < 0].sum()) + int(board[OPP_BAR]) + int(board[OPP_OFF])
    return ours, theirs
 
 
# Pip count = total steps each side still has to move to bear everything off.
# Lower is better. Both sides start at 167.
def pip_counts(board: np.ndarray) -> tuple[int, int]:
    # A checker on the bar still has the whole board to go, so it counts as 25.
    ours = 25 * int(board[BAR])
    theirs = 25 * int(board[OPP_BAR])
    for point in range(1, 25):
        n = int(board[point])
        if n > 0:
            # Our checker on point p needs p more steps.
            ours += n * point
        elif n < 0:
            # Their checker on our point p needs 25 - p steps (they move the other way).
            theirs += -n * (25 - point)
    return ours, theirs
 
 
# The game is over as soon as either side has all 15 checkers borne off.
def is_game_over(board: np.ndarray) -> bool:
    return board[OFF] == NUM_CHECKERS or board[OPP_OFF] == NUM_CHECKERS
 
 
# Scores a finished game. The board has to be from the winner's point of view.
def win_points(board: np.ndarray) -> int:
    """Score a finished game from the winner's view: 1 single, 2 gammon, 3 backgammon."""
    # Safety check: this player really has borne off all 15.
    if board[OFF] != NUM_CHECKERS:
        raise ValueError("board is not a win for the player whose perspective it is")
    # Single (1 point): the loser managed to bear off at least one checker.
    if board[OPP_OFF] > 0:
        return 1
    # Backgammon: no checkers off and one still on the bar or in our home board.
    # (Opponent checkers are negative, so board[p] < 0 on points 1-6.)
    if board[OPP_BAR] > 0 or any(board[p] < 0 for p in HOME_POINTS):
        return 3
    # Gammon (2 points): loser bore off nothing, but has nothing left on the bar
    # or in our home board.
    return 2
 
 
# Sanity check that a board makes sense: right size, no negative bar/off counts,
# and exactly 15 checkers per side. Used by the tests.
def is_valid(board: np.ndarray) -> bool:
    if board.shape != (BOARD_SIZE,):
        return False
    if min(board[OFF], board[BAR], board[OPP_BAR], board[OPP_OFF]) < 0:
        return False
    return checker_counts(board) == (NUM_CHECKERS, NUM_CHECKERS)