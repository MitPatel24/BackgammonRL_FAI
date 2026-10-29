# BackgammonRL: Phase 1 Report

*CS 5100 Foundations of AI, Northeastern University. Due Oct 30.*
*Team: (add names)*

## 1. Goal

Phase 1 builds everything a TD(λ) self-play learner needs except the learner itself:
a rules-complete backgammon engine, baseline opponents, the 198-input board encoding used
by TD-Gammon, and scripts to play and measure large numbers of games reproducibly.

## 2. What we built

**Board representation.** A 28-slot integer array always seen from the side of the
player to move (points 1..24 signed, plus our bar/off and the opponent's bar/off). Writing
every rule for "the player to move" and flipping the board between turns means each rule is
implemented exactly once.

**Move generation.** For each roll we search every order of the dice (both orders for a
normal roll, four moves for doubles) and collect the final positions. We then keep only the
plays that use the most dice, apply the larger-die rule when only one die can be played,
and remove duplicate positions. If nothing can be played, the unchanged board is the only
option and the turn passes.

**Game loop.** `play_game` handles the opening roll (re-roll ties; higher die starts with
both dice), asks each agent to choose among the legal results, detects the end of the game
and scores single / gammon / backgammon. It can record the full position history, which
Phase 2 will use for TD updates.

**Agents.** Random, and a heuristic agent (reward hits, made points, pip lead and borne-off
checkers, penalise blots).

**GUI.** A Tkinter app to play against any agent (with an adjustable move delay) or watch two
agents play, plus a rule book whose checklist runs an engine check for every rule.

**Encoding.** Tesauro's 198 inputs (4 units per point per player, bar and borne-off counts,
2 turn units), with a batched version for evaluating all candidate moves at once.

## 3. How we tested it

131 pytest tests (under a minute), in four layers:

1. **Unit tests per rule** on small hand-built positions (`make_board` helper), e.g. bar entry,
   blocked entry, hits, exact and higher-die bear-off (allowed and disallowed), the
   maximum-dice rule, the larger-die rule, partial doubles, passes, and gammon/backgammon scoring.
2. **Brute-force oracle:** a deliberately simple, slow re-implementation of the whole-turn rules
   (plain recursion over every move order, no pruning) is compared against the real move
   generator on 1,500 positions from random play. The two agree on every position.
3. **Property test:** over 3,000 random-play positions, every legal result conserves 15 checkers
   per side, never lands on a blocked point, never moves opponent checkers except by hitting,
   never moves other checkers while one is still on the bar, and never moves more pips than rolled.
4. **Smoke tests:** 500 random-vs-random games all finish with a valid result; game histories
   are consistent (each position is the flip of the previous move's result).

## 4. Baseline results

10,000 games per pairing, `--seed 42`, first move alternating. Reproduce with
`python scripts/run_matches.py --agent1 <a> --agent2 <b> --games 10000 --seed 42`.
95% CIs use the normal approximation.

**Random vs Random** (sanity check: should be even)

| | agent1: random | agent2: random |
|---|---|---|
| Wins | 5,074 | 4,926 |
| Win rate (95% CI) | 50.74% ± 0.98% | 49.26% ± 0.98% |
| Points per game | 0.956 | 0.926 |
| Net points per game | +0.030 | −0.030 |
| Single / gammon / backgammon wins (% of all games) | 19.07 / 18.50 / 13.17 | 18.56 / 18.10 / 12.60 |

Average game length: 96.0 turns (both players). The player moving first won 50.42% of games.

**Random vs Heuristic**

| | agent1: random | agent2: heuristic |
|---|---|---|
| Wins | 68 | 9,932 |
| Win rate (95% CI) | 0.68% ± 0.16% | 99.32% ± 0.16% |
| Points per game | 0.007 | 2.498 |
| Net points per game | −2.491 | +2.491 |
| Single / gammon / backgammon wins (% of all games) | 0.65 / 0.03 / 0.00 | 6.93 / 34.32 / 58.07 |

Average game length: 61.3 turns.

**Speed** (Intel Core Ultra 5 125H, Python 3.12, one core):

| Pairing | Games/s, CPU at full clock | Games/s, on battery (CPU throttled to 1.2 GHz) |
|---|---|---|
| random vs random | ≈ 59 (200-game benchmark) | ≈ 20 |
| random vs heuristic | ≈ 100 (400-game run) | ≈ 32 |
| heuristic vs heuristic | — | ≈ 31 |

Random-vs-random games are the slowest because they last longest (≈ 96 turns). Move generation
handles roughly 5,700 positions per second at full clock. Speed numbers depend heavily on
power settings: re-measure plugged in with
`python scripts/run_matches.py --agent1 random --agent2 random --games 1000`.
In Phase 2 the network evaluation of every candidate is expected to dominate the cost.

## 5. Observations

- **The engine is fair.** Two random agents split 50.74% / 49.26%, well within the confidence
  interval around 50%. The first mover won 50.42%, so first-move advantage is small for random
  play, and alternating the first move removes it anyway.
- **Random games are long and lopsided.** They average 96 turns, and 62% end in a gammon or
  backgammon, because random players waste pips, leave checkers back and bear off inefficiently.
- **A few lines of heuristic beat random almost always.** The heuristic agent won 99.32% of games,
  58% of all games were backgammons, and it scored +2.49 points per game. This confirms the
  engine produces meaningful positions, but random is too weak to measure progress against:
  in Phase 2 the heuristic agent is the more useful benchmark.
- **Confidence intervals near 0% / 100%** from the normal approximation are less accurate; with
  n = 10,000 it makes little practical difference here, but a Wilson interval would be more
  appropriate for reporting results like 99.3%.
- **Speed:** about 59 games/s for random vs random with the CPU at full clock (about 20 games/s on
  battery with the CPU throttled), so tens of thousands of training games are feasible.

## 6. Limitations and open items

- No doubling cube (out of scope for this project's Phase 1).
- Pure-Python move generation: fast enough for tens of thousands of games, but if Phase 2
  training is bottlenecked by it we can profile and optimise (e.g. caching, Numba).
- The heuristic agent's weights were chosen by hand and not tuned.

## 7. Next steps (Phase 2)

- Implement `TDAgent` (PyTorch MLP over the 198 inputs) that plugs into the existing
  `Agent` interface.
- TD(λ) self-play training loop using `play_game(..., record_history=True)`.
- Learning curves against the random and heuristic baselines.
