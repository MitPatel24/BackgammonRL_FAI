"""Agent that plays with a trained TD value network.

On every turn it scores each legal end position with the network and plays the one with
the highest predicted win probability (greedy, one-move lookahead).
"""

from __future__ import annotations
from collections.abc import Sequence
from pathlib import Path
from bgrl.agents.base import Agent
from bgrl.encoding import encode_batch
from bgrl.td.network import TDNet

import numpy as np

class TDAgent(Agent):
    name = "td"

    def __init__(self, net: TDNet):
        self.net = net

    @classmethod
    def from_checkpoint(cls, path: str | Path) -> TDAgent:
        """Load a network saved by TDNet.save() (e.g. checkpoints/<run>/games_010000.pt)."""
        return cls(TDNet.load(path))

    def values(self, candidate_boards: Sequence[np.ndarray]) -> np.ndarray:
        """Win probability of each candidate for the player who just moved (us)."""
        # Candidates come from legal_boards: our view, opponent on roll -> on_roll=False.
        # All candidates go through the network in one batch, which is much faster than one by one.
        return self.net.evaluate(encode_batch(candidate_boards, on_roll=False))

    def choose(
        self,
        board: np.ndarray,
        candidate_boards: Sequence[np.ndarray],
        dice: tuple[int, int],
    ) -> np.ndarray:
        return candidate_boards[int(np.argmax(self.values(candidate_boards)))]

    def __repr__(self) -> str:
        return f"TDAgent(n_hidden={self.net.n_hidden})"
