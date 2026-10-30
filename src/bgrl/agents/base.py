"""Base class for all agents."""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Sequence

import numpy as np


class Agent(ABC):
    """A player that picks one of the legal positions the engine offers."""

    name: str = "agent"

    @abstractmethod
    def choose(
        self,
        board: np.ndarray,
        candidate_boards: Sequence[np.ndarray],
        dice: tuple[int, int],
    ) -> np.ndarray:
        """Return one of ``candidate_boards`` (all from the mover's perspective, never empty)."""

    def __repr__(self) -> str:
        return f"{type(self).__name__}()"
