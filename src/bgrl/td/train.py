"""TD(lambda) self-play training for the value network (Phase 2).

One network plays both sides. Each turn the mover picks the legal end position with the
highest predicted win probability, then the network is nudged so its estimate for that
player's PREVIOUS position moves towards its estimate for the new one.

What V means (same as network.py): V(s) = probability that the player who just moved into
position s wins. s is an "after-state": the board right after a move, from the mover's view,
encoded with on_roll=False.

Each player is updated from their OWN consecutive after-states, so both positions in every
update are seen from the same side and no flipping or "1 - V" is needed:

    player 0:  s0_1 -> s0_2 -> s0_3 -> ... -> win/loss
    player 1:  s1_1 -> s1_2 -> s1_3 -> ... -> win/loss

Update for one player, when they reach a new after-state (Sutton & Barto 2018, ch. 12,
semi-gradient TD(lambda), with gamma = 1 and no reward until the game ends):

    delta  = target - V(s_prev)        target = V(s_new), or at the end 1 (won) / 0 (lost)
    e      = lam * e + grad V(s_prev)  eligibility trace, one per player, reset every game
    w      = w + alpha * delta * e

Tags used in the comments:
    REF:     the value or idea comes from a paper or book (see network.py for the list)
    CHOICE:  our own choice, a setting we can experiment with
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import torch

from bgrl.board import NUM_CHECKERS, OFF, flip, initial_board, win_points
from bgrl.encoding import encode_batch
from bgrl.game import opening_roll, roll_dice
from bgrl.moves import legal_boards
from bgrl.td.network import TDNet

# REF: Tesauro (1992) and most TD-Gammon reimplementations use alpha around 0.1 and
# lambda around 0.7. CHOICE: these are our starting values; Phase 3 compares lambda 0 vs 0.7.
DEFAULT_ALPHA = 0.1
DEFAULT_LAMBDA = 0.7

# Same safety limit as game.py; a real game is about 60 turns.
MAX_TURNS = 10_000


@dataclass
class TrainingGameStats:
    """What happened in one self-play training game."""

    winner: int               # 0 or 1 (the two seats of the same network)
    points: int               # 1 single, 2 gammon, 3 backgammon
    turns: int                # both players, including passes
    mean_abs_td_error: float  # average |delta| over every update in the game
    updates: int              # number of weight updates in the game


class TDTrainer:
    """Plays self-play games with one network and updates it with TD(lambda) after every move."""

    def __init__(self, net: TDNet, alpha: float = DEFAULT_ALPHA, lam: float = DEFAULT_LAMBDA):
        if alpha <= 0:
            raise ValueError(f"alpha must be positive, got {alpha}")
        if not 0.0 <= lam <= 1.0:
            raise ValueError(f"lambda must be between 0 and 1, got {lam}")
        self.net = net
        self.alpha = float(alpha)
        self.lam = float(lam)
        self.params = list(net.parameters())
        self.reset()

    # ----------------------------------------------------------- per-game state

    def reset(self) -> None:
        """Start of a new game: clear both players' traces and previous positions."""
        # One trace per player, shaped like the weights (e[i] belongs to params[i]).
        self.traces = [[torch.zeros_like(p) for p in self.params] for _ in range(2)]
        # Each player's last after-state, encoded as a (1, 198) array; None before their first move.
        self.prev: list[np.ndarray | None] = [None, None]
        self.abs_errors: list[float] = []

    # ------------------------------------------------------------- the TD update

    def update(self, player: int, target: float) -> float:
        """Move V(player's previous after-state) towards ``target``. Returns delta."""
        x_prev = self.prev[player]
        if x_prev is None:
            raise RuntimeError(f"player {player} has no previous position to update")

        # V(s_prev) with the CURRENT weights, and its gradient for the trace.
        v_prev = self.net(x_prev)[0]
        grads = torch.autograd.grad(v_prev, self.params)
        delta = float(target) - v_prev.item()

        with torch.no_grad():
            for w, e, g in zip(self.params, self.traces[player], grads):
                e.mul_(self.lam).add_(g)                   # e = lam * e + grad V(s_prev)
                w.add_(e, alpha=self.alpha * delta)        # w = w + alpha * delta * e

        self.abs_errors.append(abs(delta))
        return delta

    def observe(self, player: int, x_after: np.ndarray, v_after: float) -> None:
        """``player`` has just moved into after-state ``x_after`` (shape (1, 198)), valued ``v_after``.

        Updates that player's previous after-state towards ``v_after``, then remembers the new one.
        """
        if self.prev[player] is not None:
            self.update(player, v_after)
        self.prev[player] = x_after

    def finish(self, winner: int) -> None:
        """Game over: the winner's last position moves towards 1, the loser's towards 0."""
        # The winning position itself is terminal (its value is the real result), so the
        # update target for the moves before it is the actual outcome, not a prediction.
        for player in (0, 1):
            if self.prev[player] is not None:
                self.update(player, 1.0 if player == winner else 0.0)

    # ------------------------------------------------------------------ one game

    def play_game(
        self,
        rng: np.random.Generator,
        start_board: np.ndarray | None = None,
        max_turns: int = MAX_TURNS,
    ) -> TrainingGameStats:
        """Play one self-play game, updating the network after every move."""
        self.reset()
        player, dice = opening_roll(rng)
        board = initial_board() if start_board is None else start_board.copy()

        for turn in range(1, max_turns + 1):
            candidates = legal_boards(board, dice)
            # Greedy move choice, exactly as TDAgent.choose does it. REF: no extra exploration is
            # needed because the dice already lead the network into varied positions (Tesauro 1995).
            # (If there is no legal move, candidates is just [board], which is still a valid after-state.)
            x = encode_batch(candidates, on_roll=False)
            values = self.net.evaluate(x)
            best = int(np.argmax(values))
            chosen = candidates[best]

            if chosen[OFF] == NUM_CHECKERS:
                self.finish(winner=player)
                return TrainingGameStats(
                    winner=player,
                    points=win_points(chosen),
                    turns=turn,
                    mean_abs_td_error=float(np.mean(self.abs_errors)) if self.abs_errors else 0.0,
                    updates=len(self.abs_errors),
                )

            self.observe(player, x[best:best + 1], float(values[best]))
            board = flip(chosen)
            player = 1 - player
            dice = roll_dice(rng)

        raise RuntimeError(f"training game did not finish within {max_turns} turns")
