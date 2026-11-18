"""Tesauro's pubeval benchmark player, ported from pubeval.c.

The position is turned into 122 raw features. A race (no contact) uses the
published race weights; anything else uses the contact weights. The race flag
comes from the board before the move, and every legal end position of that
roll is scored with it. The highest score is played. Ties keep the first one.
"""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np

from bgrl.agents.base import Agent
from bgrl.agents.pubeval_weights import WC, WR
from bgrl.board import BAR, OFF, OPP_BAR, OPP_OFF

NUM_FEATURES = 122
ALL_OFF_SCORE = 99999999.0


def to_pubeval_pos(board: np.ndarray) -> np.ndarray:
    """Map our 28-slot board onto Tesauro's ``pos`` array.

    Points 1..24 and our bar (index 25) already use his numbering and signs.
    His ``pos[0]`` is their bar as a negative count, ``pos[26]`` is our men
    off, and ``pos[27]`` is their men off as a negative count.
    """
    pos = np.zeros(28, dtype=np.int32)
    pos[1:26] = np.asarray(board, dtype=np.int32)[1:26]
    pos[0] = -int(board[OPP_BAR])
    pos[26] = int(board[OFF])
    pos[27] = -int(board[OPP_OFF])
    return pos


def to_pubeval_pos_batch(boards: np.ndarray) -> np.ndarray:
    """``to_pubeval_pos`` for an ``(N, 28)`` stack of boards."""
    b = np.atleast_2d(np.asarray(boards)).astype(np.int32)
    pos = np.zeros((b.shape[0], 28), dtype=np.int32)
    pos[:, 1:26] = b[:, 1:26]
    pos[:, 0] = -b[:, OPP_BAR]
    pos[:, 26] = b[:, OFF]
    pos[:, 27] = -b[:, OPP_OFF]
    return pos


def setx(pos: np.ndarray) -> np.ndarray:
    """Line-by-line port of ``setx`` in pubeval.c. Returns 122 features."""
    x = np.zeros(NUM_FEATURES, dtype=np.float64)
    for j in range(1, 25):
        jm1 = j - 1
        n = int(pos[25 - j])
        if n != 0:
            if n == -1:
                x[5 * jm1 + 0] = 1.0
            if n == 1:
                x[5 * jm1 + 1] = 1.0
            if n >= 2:
                x[5 * jm1 + 2] = 1.0
            if n == 3:
                x[5 * jm1 + 3] = 1.0
            if n >= 4:
                x[5 * jm1 + 4] = (n - 3) / 2.0
    # Opponent men on the bar, then our men already borne off.
    x[120] = -float(pos[0]) / 2.0
    x[121] = float(pos[26]) / 15.0
    return x


def setx_batch(pos: np.ndarray) -> np.ndarray:
    """Vectorized ``setx``. ``pos`` is ``(N, 28)`` and the result is ``(N, 122)``."""
    pos = np.atleast_2d(np.asarray(pos))
    # j = 1..24 reads pos[24], pos[23], ..., pos[1].
    n = pos[:, 24:0:-1]
    x = np.zeros((pos.shape[0], NUM_FEATURES), dtype=np.float64)
    x[:, 0:120:5] = n == -1
    x[:, 1:120:5] = n == 1
    x[:, 2:120:5] = n >= 2
    x[:, 3:120:5] = n == 3
    x[:, 4:120:5] = np.where(n >= 4, (n - 3) / 2.0, 0.0)
    x[:, 120] = -pos[:, 0] / 2.0
    x[:, 121] = pos[:, 26] / 15.0
    return x


def pubeval(race: bool, pos: np.ndarray) -> float:
    """Score one position. ``race`` is taken from the board before the move."""
    if int(pos[26]) == 15:
        return ALL_OFF_SCORE
    weights = WR if race else WC
    return float(setx(pos) @ weights)


def pubeval_scores(race: bool, positions: np.ndarray) -> np.ndarray:
    """Score many positions at once. Same rule as ``pubeval``."""
    pos = np.atleast_2d(np.asarray(positions))
    weights = WR if race else WC
    scores = setx_batch(pos) @ weights
    return np.where(pos[:, 26] == 15, ALL_OFF_SCORE, scores)


def is_race(board: np.ndarray) -> bool:
    """True when the two sides can no longer hit each other.

    No contact means neither side has a checker on the bar, and our rearmost
    checker is strictly in front of their most advanced checker.
    """
    if int(board[BAR]) or int(board[OPP_BAR]):
        return False
    points = np.asarray(board)[1:25]
    our = np.flatnonzero(points > 0) + 1
    opp = np.flatnonzero(points < 0) + 1
    if our.size == 0 or opp.size == 0:
        return True
    return int(our.max()) < int(opp.min())


def score_candidates(board: np.ndarray, candidate_boards: Sequence[np.ndarray]) -> np.ndarray:
    """Score every candidate with the race flag of ``board`` (before the move)."""
    race = is_race(board)
    pos = to_pubeval_pos_batch(np.stack(list(candidate_boards)))
    return pubeval_scores(race, pos)


class PubevalAgent(Agent):
    name = "pubeval"

    def choose(
        self,
        board: np.ndarray,
        candidate_boards: Sequence[np.ndarray],
        dice: tuple[int, int],
    ) -> np.ndarray:
        return candidate_boards[int(np.argmax(score_candidates(board, candidate_boards)))]
