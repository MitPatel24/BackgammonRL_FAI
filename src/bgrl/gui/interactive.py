"""One-checker-at-a-time turns for a human player (used by the GUI).

A single move is allowed only if the turn can still finish as one of the plays from
``legal_plays``, so all whole-turn rules apply to humans exactly as to agents.
"""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np

from bgrl.board import BAR, can_move, move_inplace
from bgrl.moves import Move, legal_plays


class TurnBuilder:
    def __init__(self, board: np.ndarray, dice: Sequence[int]):
        self.start = board.copy()
        self.dice = (int(dice[0]), int(dice[1]))
        d1, d2 = self.dice
        self._all_dice = [d1] * 4 if d1 == d2 else [d1, d2]
        plays = legal_plays(board, self.dice)
        self.is_pass = len(plays) == 1 and plays[0][1] == ()
        self._finals = {b.tobytes() for b, _ in plays}
        self._memo: dict[tuple[bytes, tuple[int, ...]], bool] = {}
        self.reset()

    def reset(self) -> None:
        self.board = self.start.copy()
        self.remaining: list[int] = list(self._all_dice)
        self.moves: list[Move] = []

    @property
    def done(self) -> bool:
        return self.is_pass or self.board.tobytes() in self._finals

    def legal_moves(self) -> list[Move]:
        """Single moves (from_point, die) that still lead to a complete legal play."""
        if self.done:
            return []
        result = []
        for die in sorted(set(self.remaining)):
            rest = _without(self.remaining, die)
            for src in _sources(self.board):
                if can_move(self.board, src, die):
                    nb = self.board.copy()
                    move_inplace(nb, src, die)
                    if self._can_finish(nb, rest):
                        result.append((src, die))
        return result

    def destinations(self, src: int) -> dict[int, int]:
        """Destination -> die for moves from ``src`` (0 = bear off, smallest die wins)."""
        dests: dict[int, int] = {}
        for s, die in self.legal_moves():
            if s == src:
                dest = max(s - die, 0)
                if dest not in dests or die < dests[dest]:
                    dests[dest] = die
        return dests

    def play(self, src: int, die: int) -> None:
        if (src, die) not in self.legal_moves():
            raise ValueError(f"move {src}/{src - die} with {die} is not allowed now")
        move_inplace(self.board, src, die)
        self.remaining.remove(die)
        self.moves.append((src, die))

    def undo(self) -> None:
        moves = self.moves[:-1]
        self.reset()
        for src, die in moves:
            self.play(src, die)

    def _can_finish(self, board: np.ndarray, remaining: tuple[int, ...]) -> bool:
        key = (board.tobytes(), remaining)
        if key in self._memo:
            return self._memo[key]
        ok = board.tobytes() in self._finals
        if not ok and remaining:
            for die in set(remaining):
                rest = _without(remaining, die)
                for src in _sources(board):
                    if can_move(board, src, die):
                        nb = board.copy()
                        move_inplace(nb, src, die)
                        if self._can_finish(nb, rest):
                            ok = True
                            break
                if ok:
                    break
        self._memo[key] = ok
        return ok


def _sources(board: np.ndarray) -> list[int]:
    if board[BAR] > 0:
        return [BAR]
    return [p for p in range(24, 0, -1) if board[p] > 0]


def _without(dice: Sequence[int], die: int) -> tuple[int, ...]:
    rest = list(dice)
    rest.remove(die)
    return tuple(sorted(rest))
