"""Play test matches between two agents and collect the evaluation metrics.

Used by scripts/run_matches.py, scripts/evaluate_td.py and scripts/compare_runs.py, so every
result in the project is measured the same way:

- the first move alternates every game, so first-move advantage cancels out;
- dice and agents get separate random streams from one seed (SeedSequence), so the same seed
  always replays the same match;
- learning agents are frozen: TDAgent only evaluates, it never updates its weights.

Metrics (all from ``agent``'s side): wins and losses split into single / gammon / backgammon,
win rate with a 95% confidence interval, points per game, net points per game, game length.

Confidence interval: the Wilson score interval (Wilson 1927), recommended over the simple
"p ± 1.96·√(p(1−p)/n)" (Wald) interval by Brown, Cai & DasGupta (2001), because it stays
correct near 0% and 100% (Wald gives "100% ± 0" when every game is won). Away from the
extremes the two are almost identical. The win rate itself is always wins / games.
"""

# What this file does: it plays many test games between two agents and counts the results.
# Every number in our report (win rates, intervals, points per game) comes from play_match().
# Keeping it in one place means every script measures results in exactly the same way.

from __future__ import annotations

import math
import time
from dataclasses import dataclass, field

import numpy as np
from tqdm import tqdm

from bgrl.agents import make_agent
from bgrl.game import RESULT_NAMES, play_game

# 1.96 = how far from the middle of a bell curve you go to cover 95% of it.
# Used in every 95% interval and test below.
Z_95 = 1.96


# ------------------------------------------------------------ wilson_interval
# What it does: gives the range we're 95% sure the TRUE win rate is in.
# Why we need it: a test is only a sample of games, so the measured win rate has some luck in it.
# The interval shows how much: a narrow range = a precise result, a wide range = more luck.
# Example: 699 wins out of 1,000 -> about 67.0% to 72.7%.
# Why Wilson and not the simple formula: it stays correct near 0% and 100%,
# where the simple (Wald) formula wrongly says "no uncertainty at all".
# Inputs: successes (games won), n (games played), z (1.96 for 95%).
# Returns: (low, high) as numbers between 0 and 1.
# Used by: MatchStats.ci95, so every win rate we report has this interval.
def wilson_interval(successes: int, n: int, z: float = Z_95) -> tuple[float, float]:
    """95% Wilson score interval (low, high) for a proportion ``successes / n``.

    centre = (p + z²/2n) / (1 + z²/n),  half-width = z·√(p(1−p)/n + z²/4n²) / (1 + z²/n)
    """
    # Can't make an interval from zero games.
    if n <= 0:
        raise ValueError("n must be positive")
    # p = the win rate we measured.
    p = successes / n
    # The Wilson formula, split into parts (see the docstring for the full formula).
    # It shifts the centre slightly towards 50%, which keeps it honest near 0% and 100%.
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    # Keep the answer inside 0..1 (a rate can't be below 0% or above 100%).
    return max(0.0, centre - half), min(1.0, centre + half)


# ------------------------------------------------------------ wald_interval
# What it does: the simple textbook interval, win rate plus or minus 1.96 * standard error.
# We used it in Phase 1. Now it's only kept so the tests can show it matches Wilson
# for normal win rates, and fails at 0% and 100%.
# Inputs: successes, n, z (same as wilson_interval).
# Returns: (low, high) between 0 and 1.
# Used by: the tests only.
def wald_interval(successes: int, n: int, z: float = Z_95) -> tuple[float, float]:
    """The simple p ± z·√(p(1−p)/n) interval (used in Phase 1; kept for comparison only)."""
    p = successes / n
    half = z * math.sqrt(p * (1 - p) / n)
    return max(0.0, p - half), min(1.0, p + half)


# ------------------------------------------------------------ two_proportion_z
# What it does: answers "are these two win rates really different, or is the gap just test luck?"
# How: it divides the gap between the two win rates by how big a gap luck alone could make.
# Simple rule: result above 1.96 or below -1.96 = a real difference (at the 95% level).
# Example: 55.4% vs 50.0% over 10,000 games each -> z = 7.70 (real);
# 55.4% vs 54.2% -> z = 1.69 (could be luck).
# Note: it only covers luck in the TEST games. Luck in training needs runs with other seeds.
# Inputs: wins and games of run A, wins and games of run B.
# Returns: the z number (positive if A is higher, negative if B is higher).
# Used by: the run comparisons, e.g. the 40-hidden run vs the 80-hidden run against pubeval.
def two_proportion_z(wins_a: int, games_a: int, wins_b: int, games_b: int) -> float:
    """z statistic for "A's win rate differs from B's", treating the two tests as independent.

    z = (p_A − p_B) / √(p_A(1−p_A)/n_A + p_B(1−p_B)/n_B). |z| > 1.96 means the gap is bigger than
    test luck explains, at the 95% level. It says nothing about luck in training (use other seeds).
    """
    if games_a <= 0 or games_b <= 0:
        raise ValueError("games must be positive")
    # The two win rates.
    pa, pb = wins_a / games_a, wins_b / games_b
    # se = how much the gap could wobble just from luck (standard error of the difference).
    se = math.sqrt(pa * (1 - pa) / games_a + pb * (1 - pb) / games_b)
    # z = the gap measured in "units of luck". If se is 0 (both 0% or both 100%), call it 0.
    return (pa - pb) / se if se > 0 else 0.0


# ------------------------------------------------------------ MatchStats (class)
# What it is: the full result of one match (many games), always counted from the agent's side.
# It stores the raw counts (wins and losses by type, turns, time), and works out everything
# else from them (win rate, interval, points per game, ...) through the properties below.
# @dataclass writes the __init__ for us from the fields listed below.
# Made by: play_match(). Saved with to_dict(), read back with from_dict().
@dataclass
class MatchStats:
    """Result of ``games`` games between ``agent`` and ``opponent`` (counts from agent's side)."""

    # Names of the two players, how many games were played, and the seed used.
    agent: str
    opponent: str
    games: int
    seed: int
    # Wins and losses by type: key 1 = single, 2 = gammon, 3 = backgammon, value = how many.
    won: dict[int, int] = field(default_factory=lambda: {1: 0, 2: 0, 3: 0})    # points -> count
    lost: dict[int, int] = field(default_factory=lambda: {1: 0, 2: 0, 3: 0})
    # Wins and losses in the games where the agent moved first (moving first is a small advantage).
    won_moving_first: int = 0
    lost_moving_first: int = 0
    # Total turns over all games (for average game length) and how long the match took.
    total_turns: int = 0
    seconds: float = 0.0

    # The properties below are calculated from the counts above whenever you ask for them.
    # @property means you write stats.wins, not stats.wins().

    # -------------------------------------------------------- wins
    # What it gives: total games won (single + gammon + backgammon).
    @property
    def wins(self) -> int:
        return sum(self.won.values())

    # -------------------------------------------------------- losses
    # What it gives: total games lost (all types).
    @property
    def losses(self) -> int:
        return sum(self.lost.values())

    # -------------------------------------------------------- win_rate
    # What it gives: the share of games won, wins / games, e.g. 0.554 = 55.4%.
    # This is the main number we compare between runs.
    @property
    def win_rate(self) -> float:
        return self.wins / self.games

    # -------------------------------------------------------- ci95
    # What it gives: the 95% range for the true win rate, as (low, high).
    # Uses wilson_interval() on the wins and games of this match.
    @property
    def ci95(self) -> tuple[float, float]:
        """95% Wilson confidence interval of the win rate: (low, high)."""
        return wilson_interval(self.wins, self.games)

    # -------------------------------------------------------- points_won
    # What it gives: total points won, 1 per single, 2 per gammon, 3 per backgammon.
    @property
    def points_won(self) -> int:
        return sum(k * v for k, v in self.won.items())

    # -------------------------------------------------------- points_lost
    # What it gives: total points lost, counted the same way.
    @property
    def points_lost(self) -> int:
        return sum(k * v for k, v in self.lost.items())

    # -------------------------------------------------------- points_per_game
    # What it gives: average points won per game (points_won / games).
    @property
    def points_per_game(self) -> float:
        return self.points_won / self.games

    # -------------------------------------------------------- net_points_per_game
    # What it gives: average (points won - points lost) per game. Above 0 = the agent comes out ahead.
    # Why it matters: it counts gammons and backgammons, so it says more than the win rate alone.
    # Two agents with the same win rate can differ here if one wins more gammons.
    @property
    def net_points_per_game(self) -> float:
        return (self.points_won - self.points_lost) / self.games

    # -------------------------------------------------------- avg_turns
    # What it gives: the average number of turns in a game (both players, passes included).
    @property
    def avg_turns(self) -> float:
        return self.total_turns / self.games

    # -------------------------------------------------------- to_dict
    # What it does: puts every count and rate into a dictionary.
    # Why: so the result can be saved as a JSON file and read again later.
    # Wins and losses are saved by name ("single", "gammon", "backgammon") so the file is readable.
    # Returns: the dictionary.
    # Used by: evaluate_td.py final, which saves one JSON file per opponent.
    def to_dict(self) -> dict:
        """Technical version (JSON): every count and rate."""
        return {
            "agent": self.agent,
            "opponent": self.opponent,
            "games": self.games,
            "seed": self.seed,
            "first_move": "alternating (agent starts even-numbered games)",
            "wins": self.wins,
            "losses": self.losses,
            "win_rate": self.win_rate,
            "win_rate_ci95": list(self.ci95),
            "ci_method": "Wilson score interval, 95%",
            "won": {RESULT_NAMES[k]: v for k, v in self.won.items()},
            "lost": {RESULT_NAMES[k]: v for k, v in self.lost.items()},
            "points_won": self.points_won,
            "points_lost": self.points_lost,
            "points_per_game": self.points_per_game,
            "net_points_per_game": self.net_points_per_game,
            "wins_moving_first": self.won_moving_first,
            "wins_moving_second": self.wins - self.won_moving_first,
            "avg_turns_per_game": self.avg_turns,
            "seconds": self.seconds,
            "games_per_second": self.games / self.seconds if self.seconds > 0 else None,
        }

    # -------------------------------------------------------- from_dict
    # What it does: the reverse of to_dict(), it rebuilds a MatchStats from a saved result.
    # Why: summaries and run comparisons can use results saved earlier without replaying games.
    # Inputs: d, a dictionary made by to_dict() (e.g. read from a JSON file).
    # Returns: a MatchStats with the same counts.
    @classmethod
    def from_dict(cls, d: dict) -> MatchStats:
        """Rebuild from ``to_dict()`` output (e.g. a saved final-test JSON)."""
        # The JSON uses names ("single", "gammon", ...); turn them back into 1, 2, 3.
        names = {v: k for k, v in RESULT_NAMES.items()}
        return cls(
            agent=d["agent"], opponent=d["opponent"], games=d["games"], seed=d["seed"],
            won={names[k]: v for k, v in d["won"].items()},
            lost={names[k]: v for k, v in d["lost"].items()},
            won_moving_first=d.get("wins_moving_first", 0),
            # Only the average was saved, so total turns = average * games.
            total_turns=round(d["avg_turns_per_game"] * d["games"]),
            seconds=d.get("seconds", 0.0),
        )

    # -------------------------------------------------------- describe
    # What it does: writes the main numbers as one plain-English sentence, e.g.
    # "Out of 10,000 games, TD won 5,538 (55.4%, 95% CI ...): ... Net result: +0.123 points per game."
    # Returns: the sentence as text.
    # Used by: evaluate_td.py (printed after each final test) and results_summary.md.
    def describe(self) -> str:
        """Easy-to-read version, e.g. for results_summary.md."""
        w, l = self.won, self.lost
        lo, hi = self.ci95
        return (
            f"Out of {self.games:,} games, {self.agent} won {self.wins:,} "
            f"({100 * self.win_rate:.1f}%, 95% CI {100 * lo:.1f}–{100 * hi:.1f}%): "
            f"{w[1]:,} single, {w[2]:,} gammon, {w[3]:,} backgammon. "
            f"It lost {self.losses:,}: {l[1]:,} single, {l[2]:,} gammon, {l[3]:,} backgammon. "
            f"Net result: {self.net_points_per_game:+.3f} points per game."
        )


# ------------------------------------------------------------ play_match
# What it does: plays a whole test match between two agents and counts the results.
# How it keeps the test fair:
#   - who moves first alternates every game, so the small first-move advantage cancels out;
#   - one seed is split into separate random streams for the dice and each agent,
#     so the same seed always replays exactly the same games;
#   - a TD agent only plays here, it never learns during a test.
# Inputs:
#   agent, opponent - names make_agent understands: "random", "heuristic", "pubeval", "td:<file>.pt"
#   games           - how many games to play
#   seed            - fixed number for the dice and agents (same seed = same match)
#   progress, desc  - show a progress bar, and its label
# Returns: a MatchStats with all the counts, from the agent's side.
# Used by: run_matches.py, evaluate_td.py (curve and final) and compare_runs.py.
def play_match(agent: str, opponent: str, games: int, seed: int,
               progress: bool = False, desc: str | None = None) -> MatchStats:
    """Play ``games`` games of ``agent`` vs ``opponent`` (agent specs as accepted by make_agent)."""
    if games < 1:
        raise ValueError("games must be at least 1")
    # Split one seed into 3 independent random streams: one for the dice, one for each agent.
    # This way a random agent's choices can't change the dice that the other games get.
    dice_seed, seed1, seed2 = np.random.SeedSequence(seed).spawn(3)
    rng = np.random.default_rng(dice_seed)
    # Build both players by name. A TD agent only plays here, it never learns during a test.
    players = (make_agent(agent, np.random.default_rng(seed1)),
               make_agent(opponent, np.random.default_rng(seed2)))

    stats = MatchStats(agent=agent, opponent=opponent, games=games, seed=seed)
    start = time.perf_counter()
    # tqdm just shows a progress bar (turned off unless progress=True).
    for i in tqdm(range(games), disable=not progress, desc=desc or f"{agent} vs {opponent}",
                  unit="game", leave=False):
        # i % 2 alternates who starts (0, 1, 0, 1, ...), so first-move advantage cancels out.
        r = play_game(players[0], players[1], rng, first_player=i % 2)
        moved_first = r.first_player == 0
        # Our agent is player 0. Count the win or loss under its type (1, 2 or 3 points).
        # moved_first is True/False, which adds as 1/0.
        if r.winner == 0:
            stats.won[r.points] += 1
            stats.won_moving_first += moved_first
        else:
            stats.lost[r.points] += 1
            stats.lost_moving_first += moved_first
        stats.total_turns += r.turns
    stats.seconds = time.perf_counter() - start
    return stats
