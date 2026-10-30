"""Hand-written baseline agent (untuned weights).

score = HIT * hits this turn + BLOT * our blots + MADE_POINT * our made points
        + PIP_LEAD * (their pips - our pips) + BORNE_OFF * our checkers off
Highest score wins; ties go to the first candidate.
"""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np

from bgrl.agents.base import Agent
from bgrl.board import BAR, OFF, OPP_BAR

HIT = 2.0
BLOT = -1.0
MADE_POINT = 1.0
PIP_LEAD = 0.1
BORNE_OFF = 0.5

_OUR_DIST = np.arange(1, 25)
_THEIR_DIST = 25 - _OUR_DIST        # their checker on our point p is 25 - p pips from home


def heuristic_scores(board: np.ndarray, candidate_boards: Sequence[np.ndarray]) -> np.ndarray:
    """Score all candidates at once (one float per candidate)."""
    boards = np.stack(candidate_boards).astype(np.int32)
    points = boards[:, 1:25]
    ours = np.clip(points, 0, None)
    theirs = np.clip(-points, 0, None)

    hits = boards[:, OPP_BAR] - int(board[OPP_BAR])
    blots = (points == 1).sum(axis=1)
    made = (points >= 2).sum(axis=1)
    our_pips = ours @ _OUR_DIST + 25 * boards[:, BAR]
    their_pips = theirs @ _THEIR_DIST + 25 * boards[:, OPP_BAR]

    return (
        HIT * hits
        + BLOT * blots
        + MADE_POINT * made
        + PIP_LEAD * (their_pips - our_pips)
        + BORNE_OFF * boards[:, OFF]
    )


class HeuristicAgent(Agent):
    name = "heuristic"

    def choose(
        self,
        board: np.ndarray,
        candidate_boards: Sequence[np.ndarray],
        dice: tuple[int, int],
    ) -> np.ndarray:
        return candidate_boards[int(np.argmax(heuristic_scores(board, candidate_boards)))]
