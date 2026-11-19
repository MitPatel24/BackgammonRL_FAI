"""Tests for bgrl.evaluation and make_agent("td:...")."""

# Tests for bgrl/evaluation.py (test matches and the statistics),
# and for loading a trained TD agent by name with make_agent("td:<file>").
# Run with: pytest tests/test_evaluation.py

import argparse

import numpy as np
import pytest

from bgrl.agents import agent_spec, make_agent
from bgrl.evaluation import MatchStats, play_match, two_proportion_z, wald_interval, wilson_interval


# ------------------------------------------------------------ test_counts_add_up
# Checks: all the counts in a match add up correctly
# (wins + losses = games, points match the win types, agent moved first in half the games).
# Why: every result in the report comes from these counts.
def test_counts_add_up():
    m = play_match("heuristic", "random", 40, seed=1)
    # every game is either a win or a loss
    assert m.wins + m.losses == 40
    # points = 1 per single + 2 per gammon + 3 per backgammon
    assert m.points_won == m.won[1] + 2 * m.won[2] + 3 * m.won[3]
    assert m.net_points_per_game == pytest.approx((m.points_won - m.points_lost) / 40)
    assert m.won_moving_first + m.lost_moving_first == 20      # agent moves first in every other game
    assert m.avg_turns > 0


# ------------------------------------------------------------ test_same_seed_same_match
# Checks: the same seed replays exactly the same match.
# Why: any result we report can be repeated exactly.
def test_same_seed_same_match():
    a = play_match("random", "heuristic", 20, seed=5)
    b = play_match("random", "heuristic", 20, seed=5)
    assert a.won == b.won and a.lost == b.lost and a.total_turns == b.total_turns


# ------------------------------------------------------------ test_matches_run_matches_numbers
# Checks: heuristic still beats random almost every time (over 90%).
# Why: a quick sanity check that the match code gives sensible results.
def test_matches_run_matches_numbers():
    # the refactored run_matches.py uses play_match; heuristic vs random must stay very lopsided
    m = play_match("heuristic", "random", 100, seed=42)
    assert m.win_rate > 0.9


# ------------------------------------------------------------ test_to_dict_and_back
# Checks: saving a result to a dict (for JSON) and reading it back gives the same counts,
# and the win rate sits inside its own 95% interval.
# Why: saved final results must load back without losing anything.
def test_to_dict_and_back():
    m = play_match("heuristic", "random", 30, seed=2)
    d = m.to_dict()
    assert d["won"]["gammon"] == m.won[2] and d["lost"]["single"] == m.lost[1]
    # the win rate must sit inside its own 95% interval
    assert d["win_rate_ci95"][0] <= d["win_rate"] <= d["win_rate_ci95"][1]
    back = MatchStats.from_dict(d)
    assert back.won == m.won and back.lost == m.lost and back.games == 30


# ------------------------------------------------------------ test_describe_reads_like_a_sentence
# Checks: the plain-English summary contains the right numbers,
# using a small made-up match whose numbers are worked out by hand.
def test_describe_reads_like_a_sentence():
    m = MatchStats("TD", "heuristic", 10, 0, won={1: 3, 2: 2, 3: 1}, lost={1: 4, 2: 0, 3: 0}, total_turns=600)
    text = m.describe()
    assert "Out of 10 games, TD won 6 (60.0%, 95% CI" in text
    assert "3 single, 2 gammon, 1 backgammon" in text
    assert "lost 4: 4 single, 0 gammon, 0 backgammon" in text
    assert "+0.600 points per game" in text      # (3 + 4 + 3 - 4) / 10


# ------------------------------------------------------------ test_wilson_interval_known_values
# Checks: the Wilson interval gives the expected numbers,
# and is almost the same as the simple Wald interval for a normal win rate like 69.9%.
def test_wilson_interval_known_values():
    # 699 / 1000 (the 10k sanity check vs heuristic): almost the same as the Wald interval
    lo, hi = wilson_interval(699, 1000)
    assert (lo, hi) == (pytest.approx(0.6699, abs=1e-4), pytest.approx(0.7266, abs=1e-4))
    wlo, whi = wald_interval(699, 1000)
    assert abs(lo - wlo) < 0.001 and abs(hi - whi) < 0.001
    # 50 / 100: symmetric around 0.5
    lo, hi = wilson_interval(50, 100)
    assert lo == pytest.approx(1 - hi) and hi - lo == pytest.approx(0.192, abs=1e-3)


# ------------------------------------------------------------ test_wilson_interval_is_honest_at_0_and_100_percent
# Checks: at 100% or 0% wins, Wald wrongly says "no uncertainty" (100% +/- 0),
# while Wilson still gives a sensible range.
# Why: this is the reason we switched from Wald to Wilson.
def test_wilson_interval_is_honest_at_0_and_100_percent():
    # Wald collapses to "100% +/- 0"; Wilson's lower bound is n / (n + z^2)
    assert wald_interval(500, 500) == (1.0, 1.0)
    lo, hi = wilson_interval(500, 500)
    assert hi == pytest.approx(1.0) and lo == pytest.approx(500 / (500 + 1.96 ** 2))
    lo, hi = wilson_interval(0, 500)
    assert lo == pytest.approx(0.0, abs=1e-12) and hi == pytest.approx(1.96 ** 2 / (500 + 1.96 ** 2))


# ------------------------------------------------------------ test_two_proportion_z_separates_real_gaps_from_test_luck
# Checks: the z-test calls a big gap real (z = 7.70) and a small gap possible luck (z = 1.69),
# flips sign when A and B are swapped, and handles 100% vs 100% without dividing by zero.
# Why: this is how we decide if one run is really better than another.
def test_two_proportion_z_separates_real_gaps_from_test_luck():
    # Phase 2 runs vs pubeval, 10,000 games each: 55.4% vs 50.0% is a real gap, 55.4% vs 54.2% is not
    assert two_proportion_z(5538, 10000, 4995, 10000) == pytest.approx(7.70, abs=0.01)
    assert two_proportion_z(5538, 10000, 5419, 10000) == pytest.approx(1.69, abs=0.01)
    # swapping A and B just flips the sign
    assert two_proportion_z(5419, 10000, 5538, 10000) == pytest.approx(-1.69, abs=0.01)
    # both 100% -> no difference, and no division by zero
    assert two_proportion_z(10, 10, 10, 10) == 0.0
    with pytest.raises(ValueError):
        two_proportion_z(1, 0, 1, 1)


# ------------------------------------------------------------ test_bad_game_count
# Checks: a match with 0 games gives an error instead of dividing by zero.
def test_bad_game_count():
    with pytest.raises(ValueError):
        play_match("random", "random", 0, seed=0)


# ---------------------------------------------------------- td agents by name

# ------------------------------------------------------------ test_make_agent_loads_a_td_checkpoint
# Checks: make_agent("td:<file>") loads a saved network as a TDAgent,
# and that agent can play a short match.
# Why: this is how every script and the GUI use a trained network.
def test_make_agent_loads_a_td_checkpoint(tmp_path):
    pytest.importorskip("torch")
    from bgrl.agents.td_agent import TDAgent
    from bgrl.td.network import TDNet

    # save an untrained net to a temporary file, then load it by name
    path = tmp_path / "net.pt"
    TDNet(seed=0).save(path)
    agent = make_agent(f"td:{path}")
    assert isinstance(agent, TDAgent)
    m = play_match(f"td:{path}", "random", 4, seed=0)
    assert m.wins + m.losses == 4


# ------------------------------------------------------------ test_agent_spec_checks_names_and_files
# Checks: agent_spec (used for command-line options) accepts known names and existing files,
# and rejects unknown names and missing checkpoint files with a clear error.
# Why: a typo in a command should fail straight away, not halfway through a long test.
def test_agent_spec_checks_names_and_files(tmp_path):
    assert agent_spec("heuristic") == "heuristic"
    path = tmp_path / "net.pt"
    path.write_bytes(b"")
    assert agent_spec(f"td:{path}") == f"td:{path}"
    for bad in ("gnubg", f"td:{tmp_path / 'missing.pt'}"):
        with pytest.raises(argparse.ArgumentTypeError):
            agent_spec(bad)
    with pytest.raises(ValueError):
        make_agent("gnubg", np.random.default_rng(0))
