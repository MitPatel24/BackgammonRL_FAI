"""ASCII board printer. The player to move is X (moving 24 -> 1, home bottom right)."""
 
# This file turns a board array into a text picture we can print in the terminal.
# scripts/watch_game.py uses it to show a game turn by turn, and it's handy for
# debugging since you can just print(render(board)) to see a position.
# Layout:
#   - top half shows points 13-24 (left to right), bottom half shows 12-1
#   - the "|" in the middle is the bar, so X's home board (1-6) is bottom right
#   - each point shows up to 5 checkers; taller stacks show their count instead
#   - the last line shows bar, borne off and pip count for both players
# It only displays the board, nothing in here affects the rules.
 
from __future__ import annotations
 
import numpy as np
 
from bgrl.board import BAR, OFF, OPP_BAR, OPP_OFF, pip_counts
 
STACK_ROWS = 5  # taller stacks show their count in the last row
 
 
# Works out what to print for one point in one row of the picture.
# n is the number on that point (+ for X, - for O) and row is how far we are
# from the edge of the board (0 = the row right next to the point numbers).
# Every cell is 2 characters wide so the columns line up.
def _cell(n: int, row: int, x: str, o: str) -> str:
    count = abs(n)
    # Empty point: show a dot in the first row so you can still see where it is.
    if row == 0 and count == 0:
        return " ."
    # The stack isn't tall enough to reach this row, so leave it blank.
    if count <= row:
        return "  "
    # Last row of a stack taller than 5: print the number instead of another
    # checker, e.g. 8 checkers shows 4 X's and then "8".
    if row == STACK_ROWS - 1 and count > STACK_ROWS:
        return f"{count:2d}"
    # Otherwise draw a checker, X for ours (positive) and O for theirs (negative).
    return " " + (x if n > 0 else o)
 
 
# Builds one full text row across 12 points: the first 6 on the left side of the
# bar, then "|", then the other 6 on the right side.
def _row(board: np.ndarray, points: list[int], row: int, x: str, o: str) -> str:
    left = " ".join(_cell(int(board[p]), row, x, o) for p in points[:6])
    right = " ".join(_cell(int(board[p]), row, x, o) for p in points[6:])
    return f"  {left} | {right}"
 
 
# Puts the whole picture together and returns it as one string.
# x and o are the symbols used for the two players (X and O by default).
def render(board: np.ndarray, x: str = "X", o: str = "O") -> str:
    # Top half goes 13 -> 24 from left to right, bottom half goes 12 -> 1,
    # which is how a real board looks from X's side.
    top = list(range(13, 25))
    bottom = list(range(12, 0, -1))
 
    # Point numbers along the top edge.
    lines = ["  " + " ".join(f"{p:2d}" for p in top[:6]) + " | " + " ".join(f"{p:2d}" for p in top[6:])]
 
    # Top half: stacks hang down from the top edge, so row 0 comes first.
    # rstrip() just removes extra spaces at the end of each line.
    lines += [_row(board, top, r, x, o).rstrip() for r in range(STACK_ROWS)]
 
    # Line across the middle of the board.
    lines.append("  " + "-" * 18 + "+" + "-" * 18)
 
    # Bottom half: stacks grow up from the bottom edge, so we print the rows
    # in reverse (row 4 first, row 0 last, right above the point numbers).
    lines += [_row(board, bottom, r, x, o).rstrip() for r in reversed(range(STACK_ROWS))]
 
    # Point numbers along the bottom edge.
    lines.append("  " + " ".join(f"{p:2d}" for p in bottom[:6]) + " | " + " ".join(f"{p:2d}" for p in bottom[6:]))
 
    # Status line: checkers on the bar, checkers borne off and pip count for both sides.
    our_pips, their_pips = pip_counts(board)
    lines.append(
        f"  {x}: bar {board[BAR]}  off {board[OFF]:2d}  pips {our_pips:3d}    "
        f"{o}: bar {board[OPP_BAR]}  off {board[OPP_OFF]:2d}  pips {their_pips:3d}"
    )
 
    # Join all the lines with newlines so it prints as one block.
    return "\n".join(lines)