"""Rule book text and a checklist that tests each rule against the engine.

Each check runs the real engine on an example position and raises AssertionError if the
rule is broken. Shown in the GUI by gui/rulebook_window.py.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

import numpy as np

from bgrl.agents.random_agent import RandomAgent
from bgrl.board import (BAR, OFF, OPP_BAR, apply_single_move, checker_counts, initial_board,
                        is_valid, make_board, pip_counts, win_points)
from bgrl.game import opening_roll, play_game, roll_dice
from bgrl.interactive import TurnBuilder
from bgrl.moves import legal_boards, legal_plays

ALL_ROLLS = [(a, b) for a in range(1, 7) for b in range(a, 7)]   # the 21 distinct rolls

# (heading, paragraphs), point numbers from the mover's side
RULE_BOOK: list[tuple[str, list[str]]] = [
    ("Goal", [
        "Each player has 15 checkers. Move all of yours into your home board (points 1-6) "
        "and then bear them off. The first player to bear off all 15 wins.",
        "You move from point 24 towards point 1; your opponent moves the opposite way.",
    ]),
    ("Setup", [
        "Each side starts with 2 checkers on its 24-point, 5 on the 13-point, 3 on the "
        "8-point and 5 on the 6-point (a pip count of 167 each).",
    ]),
    ("Starting the game", [
        "Each player rolls one die. The higher die moves first and plays the two numbers "
        "rolled as its first move. Ties are rolled again, so the first move is never a double.",
        "After that, players take turns rolling two dice.",
    ]),
    ("Moving checkers", [
        "Each die is a separate move: one checker moves forward exactly that many points. "
        "The same checker may use both dice.",
        "Doubles are played twice: a roll of 4-4 gives four moves of 4.",
        "A checker may land on an empty point, a point with your own checkers, or a point "
        "with exactly ONE opponent checker (a blot). It may never land on a point with two "
        "or more opponent checkers (a blocked point).",
    ]),
    ("Hitting and the bar", [
        "Landing on an opponent's blot hits it: that checker goes to the bar.",
        "A player with checkers on the bar must bring them all back in before moving any "
        "other checker. A checker enters on the opponent's home board: with a die of n it "
        "enters on point 25 - n (a 3 enters on point 22).",
        "If the entry point is blocked, that die cannot be used. If no die can enter, the "
        "turn is lost.",
    ]),
    ("Using the whole roll", [
        "You must use both dice if there is any legal way to do so (all four for doubles, "
        "or as many as possible).",
        "If only one die can be used, you must use it. If either die could be used but not "
        "both, you must use the larger one.",
        "If no move is possible at all, the turn passes.",
    ]),
    ("Bearing off", [
        "You may bear off only when all 15 of your checkers are in your home board (none "
        "outside it and none on the bar).",
        "A die removes a checker from the point with that number (a 4 bears off from the "
        "4-point).",
        "A die higher than your highest occupied point bears off a checker from that highest "
        "point. A higher die can never bear off a lower checker while a checker sits on a "
        "higher point; it must be moved inside the home board instead.",
        "Bearing off your last checker wins immediately, even if dice are left over.",
    ]),
    ("Scoring", [
        "Single game (1 point): the loser has borne off at least one checker.",
        "Gammon (2 points): the loser has not borne off any checker.",
        "Backgammon (3 points): a gammon AND the loser still has a checker on the bar or in "
        "the winner's home board.",
    ]),
    ("Not used in this project", [
        "No doubling cube, so no Crawford rule, Jacoby rule, beavers or match play. Every "
        "game stands alone and is worth 1, 2 or 3 points, as in Tesauro's TD-Gammon training.",
    ]),
]


@dataclass(frozen=True)
class Rule:
    section: str
    title: str
    check: Callable[[], str] | None       # returns what it verified
    tests: tuple[str, ...] = ()           # pytest tests covering the same rule


@dataclass(frozen=True)
class CheckResult:
    rule: Rule
    passed: bool | None                   # None = rule not used in this project
    detail: str


def _expect(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def _lone_checker(point: int, opp: dict[int, int]) -> np.ndarray:
    """One movable checker on ``point``; the other 14 sit on point 1 and cannot move."""
    return make_board(own={point: 1, 1: 14}, opp=opp)


def _blocks(*points: int) -> dict[int, int]:
    return {p: 2 for p in points}


def _check_setup() -> str:
    b = initial_board()
    _expect(checker_counts(b) == (15, 15), "each side must have 15 checkers")
    _expect([b[24], b[13], b[8], b[6]] == [2, 5, 3, 5], "wrong starting layout")
    _expect(pip_counts(b) == (167, 167), "pip counts must be 167 each")
    return "Starting position: 2/5/3/5 on points 24/13/8/6, 15 checkers and 167 pips each."


def _check_opening_roll() -> str:
    rng = np.random.default_rng(0)
    for _ in range(1000):
        first, (a, b) = opening_roll(rng)
        _expect(a != b, "opening roll was a double")
        _expect(first == (0 if a > b else 1), "the lower die moved first")
    return "1,000 opening rolls: never a double, the higher die always moves first."


def _check_dice() -> str:
    rng = np.random.default_rng(0)
    faces = np.array([roll_dice(rng) for _ in range(6000)]).ravel()
    _expect(faces.min() == 1 and faces.max() == 6, "a die showed a number outside 1-6")
    counts = np.bincount(faces, minlength=7)[1:]
    _expect(counts.min() > 1700, "die faces are not roughly equally likely")
    return f"12,000 dice: only 1-6, each face {counts.min()}-{counts.max()} times (fair)."


def _check_exact_distance() -> str:
    b = apply_single_move(initial_board(), 13, 5)
    _expect(b[13] == 4 and b[8] == 4, "13 with a 5 must land on 8")
    for dice in ALL_ROLLS:
        moved = 4 * dice[0] if dice[0] == dice[1] else sum(dice)
        for r in legal_boards(initial_board(), dice):
            _expect(pip_counts(r)[0] == 167 - moved, f"roll {dice} moved the wrong distance")
    return "Every legal play of all 21 rolls from the start moves exactly the dice total."


def _check_doubles() -> str:
    for r in legal_boards(initial_board(), (6, 6)):
        _expect(pip_counts(r)[0] == 167 - 24, "6-6 must play four 6s")
    return "6-6 from the start: every legal play moves four times 6 = 24 pips."


def _check_blocked_point() -> str:
    blocked = (11, 10, 7, 5)
    b = make_board(own={13: 2, 8: 2}, opp=_blocks(*blocked))
    for dice in ALL_ROLLS:
        for r in legal_boards(b, dice):
            _expect(all(r[p] == -2 for p in blocked), f"landed on a blocked point with {dice}")
    return "No play of any of the 21 rolls lands on points held by 2 opponent checkers."


def _check_hit() -> str:
    b = make_board(own={13: 2, 6: 5}, opp={9: 1, 20: 2})
    hits = [r for r in legal_boards(b, (4, 1)) if r[OPP_BAR] == 1]
    _expect(any(r[9] == 1 for r in hits), "13/9 should hit the blot on 9")
    _expect(all(checker_counts(r) == (15, 15) for r in hits), "the hit checker must go to the bar")
    return "13/9 onto a lone opponent checker sends it to the bar (still 15 checkers each)."


def _check_bar_first() -> str:
    b = make_board(own={13: 5, 6: 5}, own_bar=1, opp={1: 2})
    for r in legal_boards(b, (3, 5)):
        _expect(r[BAR] == 0, "the bar checker must enter first")
    b = make_board(own={13: 5, 6: 5}, own_bar=2, opp=_blocks(20))
    (r,) = legal_boards(b, (3, 5))
    _expect(r[22] == 1 and r[BAR] == 1 and r[13] == 5 and r[6] == 5,
            "with a checker still on the bar nothing else may move")
    return "Bar checkers enter on 25 - die (a 3 enters on 22) before anything else moves."


def _check_closed_board() -> str:
    b = make_board(own={6: 5}, own_bar=1, opp=_blocks(19, 20, 21, 22, 23, 24))
    for dice in ALL_ROLLS:
        (r,) = legal_boards(b, dice)
        _expect(np.array_equal(r, b), f"entered a closed board with {dice}")
    return "Against a closed board (19-24 all blocked) every roll passes the turn."


def _check_use_both_dice() -> str:
    b = _lone_checker(13, _blocks(7))
    for r in legal_boards(b, (1, 6)):
        _expect(r[12] == 0, "played only one die when both could be used")
    return "13 with 1-6 and point 7 blocked: only plays using both dice (13/12/6) are offered."


def _check_larger_die() -> str:
    b = _lone_checker(13, _blocks(2))
    (play,) = legal_plays(b, (5, 6))
    _expect(play[1] == ((13, 6),), "must play the larger die when only one can be used")
    return "Only one die playable (13/7 or 13/8): the larger die (13/7) is required."


def _check_partial_doubles() -> str:
    b = _lone_checker(13, _blocks(4))
    (r,) = legal_boards(b, (3, 3))
    _expect(r[7] == 1, "should play as many 3s as possible (two)")
    return "3-3 with point 4 blocked: plays 13/10/7, the two 3s that are possible."


def _check_no_move_passes() -> str:
    b = _lone_checker(13, _blocks(7, 8))
    (play,) = legal_plays(b, (6, 5))
    _expect(np.array_equal(play[0], b) and play[1] == (), "no legal move must pass")
    return "No die can be played: the only option is the unchanged board (turn passes)."


def _check_bear_off_all_home() -> str:
    b = make_board(own={7: 1, 2: 2, 1: 2}, opp=_blocks(20))
    for dice in ALL_ROLLS:
        for r in legal_boards(b, dice):
            _expect(r[OFF] == b[OFF] or r[7] == 0, "bore off with a checker outside home")
    b = make_board(own={2: 2}, own_bar=1, opp=_blocks(20))
    _expect(all(r[OFF] == b[OFF] for r in legal_boards(b, (2, 2))),
            "bore off with a checker on the bar")
    return "No bearing off while a checker is outside the home board or on the bar."


def _check_bear_off_exact() -> str:
    b = make_board(own={4: 1, 3: 3}, opp=_blocks(20))
    _expect(any(r[4] == 0 and r[OFF] == b[OFF] + 1 for r in legal_boards(b, (4, 1))),
            "a 4 must bear off from the 4-point")
    return "A 4 bears off the checker on the 4-point."


def _check_bear_off_higher() -> str:
    b = make_board(own={4: 1, 2: 1}, opp=_blocks(20))
    (r,) = legal_boards(b, (6, 5))
    _expect(r[OFF] == 15, "6-5 should bear off from the highest points 4 and 2")
    b = make_board(own={6: 1, 3: 1}, opp=_blocks(20))
    for _, moves in legal_plays(b, (5, 1)):
        _expect((3, 5) not in moves, "a 5 bore off from 3 while a checker was higher")
    return ("6-5 with checkers on 4 and 2 bears both off; a 5 never bears off from 3 while a "
            "checker sits on 6 or 5.")


def _check_win_mid_turn() -> str:
    b = make_board(own={2: 1}, opp={1: 1, 20: 2})
    results = legal_boards(b, (6, 1))
    _expect(len(results) == 2 and all(r[OFF] == 15 for r in results),
            "bearing off the last checker must end the turn")
    return "Last checker on 2 with 6-1: bearing off with the 6 alone wins at once."


def _check_single() -> str:
    _expect(win_points(make_board(opp={20: 2})) == 1, "should be a single game")
    return "Loser has borne off 13 checkers: 1 point."


def _check_gammon() -> str:
    _expect(win_points(make_board(opp={7: 15})) == 2, "should be a gammon")
    return "Loser has borne off none, all outside the winner's home board: 2 points."


def _check_backgammon() -> str:
    _expect(win_points(make_board(opp={5: 1, 20: 14})) == 3, "checker in home: backgammon")
    _expect(win_points(make_board(opp={20: 14}, opp_bar=1)) == 3, "checker on bar: backgammon")
    return "Loser has borne off none and has a checker on the bar or in the winner's home: 3 points."


def _check_full_games() -> str:
    games, turns = 30, 0
    for seed in range(games):
        rng = np.random.default_rng(seed)
        result = play_game(RandomAgent(np.random.default_rng(seed + 1000)),
                           RandomAgent(np.random.default_rng(seed + 2000)), rng,
                           record_history=True)
        for rec in result.history:
            turns += 1
            _expect(is_valid(rec.after), "a position became invalid")
            keys = {c.tobytes() for c in legal_boards(rec.board, rec.dice)}
            _expect(rec.after.tobytes() in keys, "a played move was not legal")
        _expect(result.points in (1, 2, 3), "game ended with an invalid score")
    return f"{games} full random games ({turns} turns): every move legal, every position valid."


def _check_human_moves() -> str:
    rng = np.random.default_rng(7)
    b, checked = initial_board(), 0
    for dice in ALL_ROLLS:
        legal = {r.tobytes() for r in legal_boards(b, dice)}
        for _ in range(5):
            turn = TurnBuilder(b, dice)
            while not turn.done:
                options = turn.legal_moves()
                turn.play(*options[rng.integers(len(options))])
            _expect(turn.board.tobytes() in legal, f"GUI allowed an illegal play of {dice}")
            checked += 1
    return f"{checked} clicked-through human turns: the GUI only accepts legal plays."


CHECKLIST: list[Rule] = [
    Rule("Setup", "Standard starting position, 15 checkers each", _check_setup,
         ("test_initial_board_layout", "test_initial_pip_count_is_167_each")),
    Rule("Starting the game", "Opening roll: no doubles, higher die moves first", _check_opening_roll,
         ("test_opening_roll_never_doubles_and_higher_die_starts",)),
    Rule("Starting the game", "Dice are fair: two dice, each 1-6", _check_dice, ()),
    Rule("Moving checkers", "Each die moves one checker exactly that many points", _check_exact_distance,
         ("test_opening_position_all_rolls", "test_simple_move")),
    Rule("Moving checkers", "Doubles give four moves", _check_doubles, ("test_doubles_play_four_moves",)),
    Rule("Moving checkers", "Never land on a point with 2+ opponent checkers", _check_blocked_point,
         ("test_never_lands_on_blocked_point", "test_cannot_land_on_blocked_point")),
    Rule("Hitting and the bar", "Landing on a blot sends it to the bar", _check_hit,
         ("test_hit_moves_opponent_checker_to_bar", "test_hit_sends_blot_to_opponent_bar")),
    Rule("Hitting and the bar", "Bar checkers enter first, on point 25 - die", _check_bar_first,
         ("test_bar_must_enter_first", "test_bar_two_checkers_one_entry_blocked")),
    Rule("Hitting and the bar", "Blocked entry: the turn is lost", _check_closed_board,
         ("test_bar_fully_blocked_passes_turn",)),
    Rule("Using the whole roll", "Use both dice whenever possible", _check_use_both_dice,
         ("test_must_use_both_dice_when_possible",)),
    Rule("Using the whole roll", "Only one die playable: the larger one", _check_larger_die,
         ("test_larger_die_rule_either_die_alone", "test_larger_die_rule_reports_single_move")),
    Rule("Using the whole roll", "Doubles: play as many as possible", _check_partial_doubles,
         ("test_partial_doubles_when_blocked", "test_doubles_with_three_moves")),
    Rule("Using the whole roll", "No legal move: the turn passes", _check_no_move_passes,
         ("test_no_legal_move_returns_unchanged_board", "test_pass_when_no_legal_move")),
    Rule("Bearing off", "Bear off only with all checkers home", _check_bear_off_all_home,
         ("test_no_bear_off_with_checker_outside_home", "test_no_bear_off_while_checker_on_bar")),
    Rule("Bearing off", "Exact die bears off from its point", _check_bear_off_exact,
         ("test_bear_off_with_exact_die",)),
    Rule("Bearing off", "Higher die: only from the highest point", _check_bear_off_higher,
         ("test_higher_die_bears_off_from_highest_point", "test_higher_die_disallowed_must_move_inside")),
    Rule("Bearing off", "Last checker off wins at once", _check_win_mid_turn,
         ("test_win_mid_turn_need_not_use_remaining_die",)),
    Rule("Scoring", "Single game = 1 point", _check_single, ("test_single_win", "test_single_game_scored")),
    Rule("Scoring", "Gammon = 2 points", _check_gammon, ("test_gammon", "test_gammon_scored")),
    Rule("Scoring", "Backgammon = 3 points", _check_backgammon,
         ("test_backgammon_with_checker_on_bar", "test_backgammon_scored_checker_in_winners_home")),
    Rule("Whole game", "Full games: every move legal, every position valid", _check_full_games,
         ("test_property_random_play", "test_matches_reference_implementation",
          "test_500_random_games_terminate_with_valid_results")),
    Rule("Whole game", "GUI: a human can only make legal moves", _check_human_moves,
         ("test_play_full_games_by_clicking",)),
]

NOT_USED: list[Rule] = [
    Rule("Not used in this project", "Doubling cube (and Crawford, Jacoby, beavers, match play)", None),
]


def run_check(rule: Rule) -> CheckResult:
    if rule.check is None:
        return CheckResult(rule, None, "Not part of this project: every game is worth 1, 2 or 3 points.")
    try:
        return CheckResult(rule, True, rule.check())
    except AssertionError as err:
        return CheckResult(rule, False, f"FAILED: {err}")


def run_checks() -> list[CheckResult]:
    """Run every check (about a second)."""
    return [run_check(rule) for rule in CHECKLIST + NOT_USED]
