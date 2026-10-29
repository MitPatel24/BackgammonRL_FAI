"""Legal move generation for a whole turn."""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np

from bgrl.board import BAR, DTYPE, NUM_CHECKERS, OFF, can_move, move_inplace

Move = tuple[int, int]  # (from_point, die); from_point 25 = enter from the bar


def legal_plays(board: np.ndarray, dice: Sequence[int]) -> list[tuple[np.ndarray, tuple[Move, ...]]]:
    """Every distinct legal result of the roll, each with one move sequence that reaches it.

    Results are from the mover's view (not flipped). If nothing can be played the
    result is ``[(board.copy(), ())]``.
    """
    d1, d2 = int(dice[0]), int(dice[1])
    if not (1 <= d1 <= 6 and 1 <= d2 <= 6):
        raise ValueError(f"dice must be in 1..6, got {dice}")
    # Doubles are played four times; a normal roll can be played in either order.
    if d1 == d2:
        orders = [(d1,) * 4]
    else:
        orders = [(d1, d2), (d2, d1)]
    total_dice = len(orders[0])
    larger = max(d1, d2)

    # final board -> [board, dice used, used the larger die first, moves]
    leaves: dict[tuple[int, ...], list] = {}
    # (position, dice left) pairs already searched; different move orders often meet again.
    visited: set[tuple[tuple[int, ...], tuple[int, ...]]] = set()

    def record(b: list[int], moves: tuple[Move, ...]) -> None:
        """Store a finished play, keeping the version that used the most dice."""
        # Bearing off the last checker ends the game, so it counts as using every die.
        used = total_dice if b[OFF] == NUM_CHECKERS else len(moves)
        used_larger = bool(moves) and moves[0][1] == larger
        key = tuple(b)
        old = leaves.get(key)
        if old is None or used > old[1]:
            leaves[key] = [b, used, used_larger, moves]
        elif used == old[1] and used_larger and not old[2]:
            old[2] = True

    def search(b: list[int], remaining: tuple[int, ...], moves: tuple[Move, ...]) -> None:
        """Depth-first search: try every checker with the next die, then recurse on the rest."""
        state = (tuple(b), remaining)
        if state in visited:
            return
        visited.add(state)

        moved = False
        if remaining and b[OFF] < NUM_CHECKERS:
            die = remaining[0]
            # With a checker on the bar, only the bar may move.
            sources = (BAR,) if b[BAR] > 0 else [p for p in range(24, 0, -1) if b[p] > 0]
            for src in sources:
                if can_move(b, src, die):
                    nb = b[:]
                    move_inplace(nb, src, die)
                    search(nb, remaining[1:], moves + ((src, die),))
                    moved = True
        if not moved:        # dice used up, or the next die can't be played
            record(b, moves)

    # Lists are much faster than numpy arrays for this element-by-element search.
    start = board.tolist()
    for order in orders:
        search(start, order, ())

    max_used = max(leaf[1] for leaf in leaves.values())
    if max_used == 0:        # no die can be played: the turn passes
        return [(board.copy(), ())]

    # Use as many dice as possible; if only one die can be played, it must be the larger.
    kept = [leaf for leaf in leaves.values() if leaf[1] == max_used]
    if d1 != d2 and max_used == 1:
        with_larger = [leaf for leaf in kept if leaf[2]]
        if with_larger:
            kept = with_larger

    return [(np.array(leaf[0], dtype=DTYPE), leaf[3]) for leaf in kept]


def legal_boards(board: np.ndarray, dice: Sequence[int]) -> list[np.ndarray]:
    """Distinct legal results of the roll (mover's view). No legal move -> ``[board.copy()]``."""
    return [b for b, _ in legal_plays(board, dice)]


def find_play(board: np.ndarray, after: np.ndarray, dice: Sequence[int]) -> tuple[Move, ...] | None:
    """A move sequence that turns ``board`` into ``after``, or None."""
    key = after.tobytes()
    for result, moves in legal_plays(board, dice):
        if result.tobytes() == key:
            return moves
    return None


def format_moves(moves: Sequence[Move], board: np.ndarray | None = None, mirror: bool = False) -> str:
    """Moves in standard notation, e.g. ``'bar/22 13/8* 6/off'``.

    Pass ``board`` to mark hits with ``*``; ``mirror=True`` uses the opponent's numbering.
    """
    if not moves:
        return "(no move)"
    b = None if board is None else board.tolist()
    parts = []
    for src, die in moves:
        dest = src - die
        hit = b is not None and dest >= 1 and b[dest] == -1
        if b is not None:
            move_inplace(b, src, die)
        shown_src = "bar" if src == BAR else str(25 - src if mirror else src)
        shown_dest = "off" if dest <= 0 else str(25 - dest if mirror else dest)
        parts.append(f"{shown_src}/{shown_dest}{'*' if hit else ''}")
    return " ".join(parts)
