"""Backgammon agents."""

from __future__ import annotations

import numpy as np

from bgrl.agents.base import Agent
from bgrl.agents.heuristic_agent import HeuristicAgent
from bgrl.agents.random_agent import RandomAgent

AGENT_NAMES = ("random", "heuristic")


def make_agent(name: str, rng: np.random.Generator | None = None) -> Agent:
    """Build an agent by name. ``rng`` is only used by the random agent."""
    if name == "random":
        return RandomAgent(rng)
    if name == "heuristic":
        return HeuristicAgent()
    raise ValueError(f"unknown agent {name!r}; choose from {AGENT_NAMES}")


__all__ = ["Agent", "RandomAgent", "HeuristicAgent", "make_agent", "AGENT_NAMES"]
