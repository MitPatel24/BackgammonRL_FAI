"""Game loop: play one full game between two agents."""

# This file runs a complete game of backgammon from the first roll to the last checker.
# It covers:
#   - rolling the dice (roll_dice)
#   - the opening roll that decides who starts (opening_roll)
#   - the main turn loop: get legal moves, let the agent pick one, check for a win,
#     flip the board for the other player and roll again (play_game)
#   - a safety check so an agent can't return an illegal board (_check_choice)
# The actual move rules live in board.py and moves.py. This file only decides the
# order of things and keeps track of whose turn it is.

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from bgrl.agents.base import Agent
from bgrl.board import NUM_CHECKERS, OFF, flip, initial_board, win_points
from bgrl.moves import legal_boards

# Maps the points a game is worth to a readable name for printing results.
RESULT_NAMES = {1: "single", 2: "gammon", 3: "backgammon"}


# Stores what happened in one turn. Only filled in when record_history=True.
# We'll need this in Phase 2, since TD(lambda) learns from the sequence of positions
# in a game. Both boards are from the point of view of the player who moved.
@dataclass
class TurnRecord:
    """One turn; ``board`` and ``after`` are both from the mover's view."""

    player: int                 # who moved this turn (0 or 1)
    dice: tuple[int, int]       # the roll for this turn
    board: np.ndarray           # position before the move
    after: np.ndarray           # position after the move


# Everything we want to know once a game is over: who won, how many points,
# how long it took and (optionally) the full turn-by-turn history.
@dataclass
class GameResult:
    winner: int                 # 0 = agent_a, 1 = agent_b
    points: int                 # 1 single, 2 gammon, 3 backgammon
    turns: int                  # both players, including passes
    first_player: int
    final_board: np.ndarray     # winner's view
    history: list[TurnRecord] | None = field(default=None, repr=False)

    # Lets us write result.result_type to get "single", "gammon" or "backgammon"
    # instead of looking up the number ourselves.
    @property
    def result_type(self) -> str:
        return RESULT_NAMES[self.points]


# Rolls two fair dice. integers(1, 7) gives a number from 1 to 6 (7 is not included).
# The random generator is passed in from outside so the same seed always gives the
# same games, which makes our results reproducible.
def roll_dice(rng: np.random.Generator) -> tuple[int, int]:
    d = rng.integers(1, 7, size=2)
    return int(d[0]), int(d[1])


# Decides who goes first, like a real game: each player rolls one die
# (a is player 0's die, b is player 1's). On a tie we roll again.
# The higher die starts and plays both numbers as the first move,
# so the first move of a game is never a double.
def opening_roll(rng: np.random.Generator) -> tuple[int, tuple[int, int]]:
    """Each player rolls one die until they differ; the higher die starts with both dice."""
    while True:
        a, b = roll_dice(rng)
        if a != b:
            return (0 if a > b else 1), (a, b)


def play_game(
    agent_a: Agent,
    agent_b: Agent,
    rng: np.random.Generator,
    first_player: int | None = None,
    record_history: bool = False,
    start_board: np.ndarray | None = None,
    max_turns: int = 10_000,
) -> GameResult:
    """Play one game (agent_a is player 0). ``first_player`` overrides the opening roll."""
    # --- Setup ---
    # agent_a is always player 0 and agent_b is player 1.
    agents = (agent_a, agent_b)

    # Do the opening roll. If first_player was given (run_matches.py does this to
    # alternate who starts), we use that instead, but still keep the opening dice
    # so the first move is a normal non-double roll.
    opener, dice = opening_roll(rng)
    player = opener if first_player is None else first_player

    # Start from the normal starting position unless a test passes in a custom one.
    # We copy it so the caller's board doesn't get changed during the game.
    board = initial_board() if start_board is None else start_board.copy()

    # Only keep a history list if someone asked for it (saves memory otherwise).
    history: list[TurnRecord] | None = [] if record_history else None

    # --- Turn loop ---
    # max_turns is just a safety limit so a bug can never make a game run forever.
    for turn in range(1, max_turns + 1):
        # Get every distinct position the current player can end their turn in.
        candidates = legal_boards(board, dice)

        # If there's only one option (a forced move, or no move at all so the turn
        # passes) we just play it without asking the agent.
        if len(candidates) == 1:
            chosen = candidates[0]
        else:
            # Otherwise the agent picks one, and we double check it really picked
            # one of the legal positions.
            chosen = agents[player].choose(board, candidates, dice)
            _check_choice(chosen, candidates, agents[player])

        # Save this turn if we're recording the game (used for training later).
        if history is not None:
            history.append(TurnRecord(player, dice, board, chosen))

        # If the player has borne off all 15 checkers, the game is over.
        # win_points looks at the loser's checkers to decide single/gammon/backgammon.
        if chosen[OFF] == NUM_CHECKERS:
            return GameResult(
                winner=player,
                points=win_points(chosen),
                turns=turn,
                first_player=opener if first_player is None else first_player,
                final_board=chosen,
                history=history,
            )

        # Game not over yet: turn the board around so it's from the next player's
        # point of view, switch players (1 - 0 = 1, 1 - 1 = 0) and roll for them.
        board = flip(chosen)
        player = 1 - player
        dice = roll_dice(rng)

    # Should never get here in a real game, it would mean something is broken.
    raise RuntimeError(f"game did not finish within {max_turns} turns")


# Makes sure the agent returned one of the legal positions and didn't make up its own.
# This matters most for our Phase 2 TD agent: if it ever picks an illegal board we
# want the game to stop right away instead of training on bad data.
def _check_choice(chosen: np.ndarray, candidates: list[np.ndarray], agent: Agent) -> None:
    # Fast check: most agents return the exact same array object they were given.
    if any(chosen is c for c in candidates):
        return
    # Slower check: the agent might have returned a copy, so compare the actual
    # board values (tobytes turns the array into bytes we can compare in one go).
    key = np.asarray(chosen).tobytes()
    if not any(key == c.tobytes() for c in candidates):
        raise ValueError(f"{agent!r} returned a board that is not a legal candidate")