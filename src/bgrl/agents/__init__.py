"""Backgammon agents."""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np

from bgrl.agents.base import Agent
from bgrl.agents.heuristic_agent import HeuristicAgent
from bgrl.agents.pubeval_agent import PubevalAgent
from bgrl.agents.random_agent import RandomAgent

BUILTIN_AGENTS = ("random", "heuristic", "pubeval")
AGENT_NAMES = BUILTIN_AGENTS

_CHECKPOINT_DIRS = ("models", "runs", "checkpoints")


def repo_root() -> Path:
    return Path(__file__).resolve().parents[3]


def discover_td_agents(root: Path | None = None) -> tuple[str, ...]:
    """Saved networks under ``models/``, ``runs/``, and ``checkpoints/``, named ``td:<relative path>``."""
    root = repo_root() if root is None else Path(root)
    names: list[str] = []
    for folder in _CHECKPOINT_DIRS:
        base = root / folder
        if not base.is_dir():
            continue
        for path in base.rglob("*.pt"):
            if path.is_file():
                names.append(f"td:{path.relative_to(root).as_posix()}")
    return tuple(sorted(names))


def agent_choices(root: Path | None = None) -> tuple[str, ...]:
    """Built-in agents, then any saved networks on disk."""
    return (*BUILTIN_AGENTS, *discover_td_agents(root))


def check_agent_name(name: str) -> str:
    """Accept a built-in name or ``td:<path>``. Does not check that the file exists."""
    if name in BUILTIN_AGENTS or (name.startswith("td:") and len(name) > 3):
        return name
    raise ValueError(
        f"unknown agent {name!r}; choose from {BUILTIN_AGENTS} or td:<path to a .pt file>"
    )


def safe_agent_filename(name: str) -> str:
    """Turn an agent name into something that can go in a results filename."""
    return name.replace(":", "_").replace("/", "_").replace("\\", "_")


def _checkpoint_path(path: str) -> Path:
    file = Path(path)
    if file.is_file():
        return file
    rooted = repo_root() / path
    if rooted.is_file():
        return rooted
    raise ValueError(f"checkpoint not found for td:{path}: {path}")


def make_agent(name: str, rng: np.random.Generator | None = None) -> Agent:
    """Build an agent by name. ``rng`` is only used by the random agent.

    A trained network is ``td:<path>``, for example ``td:runs/h40/games_030000.pt``.
    """
    if name == "random":
        return RandomAgent(rng)
    if name == "heuristic":
        return HeuristicAgent()
    if name == "pubeval":
        return PubevalAgent()
    if name.startswith("td:"):
        path = name[3:]
        if not path:
            raise ValueError(f"unknown agent {name!r}; expected td:<path to a .pt file>")
        file = _checkpoint_path(path)
        try:
            from bgrl.agents.td_agent import TDAgent
        except ImportError as err:
            raise ValueError(
                f"cannot load {name!r}: the TD network is not available ({err})"
            ) from err
        try:
            return TDAgent.from_checkpoint(file)
        except Exception as err:
            raise ValueError(f"cannot load {name!r}: {err}") from err
    raise ValueError(f"unknown agent {name!r}; choose from {agent_choices()}")


def agent_spec(name: str) -> str:
    """argparse type: a built-in agent name, or td:<path to an existing .pt file>."""
    try:
        check_agent_name(name)
    except ValueError as err:
        raise argparse.ArgumentTypeError(str(err)) from None
    if name.startswith("td:") and not Path(name[3:]).is_file():
        raise argparse.ArgumentTypeError(f"checkpoint not found: {name[3:]}")
    return name


__all__ = [
    "AGENT_NAMES",
    "BUILTIN_AGENTS",
    "Agent",
    "HeuristicAgent",
    "PubevalAgent",
    "RandomAgent",
    "agent_choices",
    "agent_spec",
    "check_agent_name",
    "discover_td_agents",
    "make_agent",
    "safe_agent_filename",
]
