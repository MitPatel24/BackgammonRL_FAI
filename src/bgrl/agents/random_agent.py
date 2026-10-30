"""Agent that plays a uniformly random legal move."""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np

from bgrl.agents.base import Agent


class RandomAgent(Agent):
    name = "random"

    def __init__(self, rng: np.random.Generator | None = None):
        self.rng = rng if rng is not None else np.random.default_rng()

    def choose(
        self,
        board: np.ndarray,
        candidate_boards: Sequence[np.ndarray],
        dice: tuple[int, int],
    ) -> np.ndarray:
        return candidate_boards[self.rng.integers(len(candidate_boards))]
