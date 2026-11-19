# Code guide: pubeval and the learned agent

Pubeval is Gerald Tesauro's 1993 public benchmark player, ported from `pubeval.c`.
It is a hand-tuned linear evaluator. The learned agent is different: a value network
trained by self-play, loaded as `td:<path>`, which scores positions by the probability
that the player who just moved goes on to win.

## Board conversion

Our board is 28 numbers, from the side about to move. Pubeval uses the same point
numbers (we move from 24 toward 1; positive counts are ours), but the bar and the
borne-off counts sit in different slots:

| | Our board | Pubeval `pos` |
|---|---|---|
| Our men off | `0` | `26` (positive) |
| Points 1..24 | `1..24` | `1..24` (same signs) |
| Our bar | `25` | `25` (positive) |
| Their bar | `26` (positive) | `0` (negative) |
| Their men off | `27` (positive) | `27` (negative) |

`to_pubeval_pos` in `src/bgrl/agents/pubeval_agent.py` does that mapping.

## The 122 features

`setx` follows the C code. For each point, reading from our 24-point back to our
1-point, five inputs are filled from the count `n` on that point:

- `n == -1`: their blot
- `n == 1`: our blot
- `n >= 2`: we have made the point
- `n == 3`: we have exactly three
- `n >= 4`: `(n - 3) / 2`

A made point of the opponent is not an input. Our own bar is not an input either.
The last two inputs are their checkers on the bar, divided by 2, and our men off, divided by 15.

## Race weights and contact weights

The published weights are `WR` and `WC` in `src/bgrl/agents/pubeval_weights.py`,
122 numbers each, copied from `pubeval.c`.

The race flag is decided on the position **before** the move, and every legal end
position of that roll uses it:

- contact, weights `WC`, if either side has a checker on the bar, or one of our
  checkers still has to pass one of theirs
- race, weights `WR`, when our rearmost checker is strictly in front of their most
  advanced checker

If the position has all 15 of our checkers off, the score is `99999999`, so bearing
off the last checker is always chosen. Otherwise the score is the dot product of the
features and the chosen weights. The highest score is played. A tie keeps the first
candidate.

`pubeval_scores` is the same calculation over a whole list of positions. The tests
check it against the one-position port.

## Names the scripts and the GUI accept

`make_agent` in `src/bgrl/agents/__init__.py`:

| Name | Player |
|---|---|
| `random` | uniform random legal move |
| `heuristic` | the hand-written score from Phase 1 |
| `pubeval` | this benchmark |
| `td:<path>` | `TDAgent.from_checkpoint`. Example: `td:runs/h40_lam0.7_a0.1_s42/games_030000.pt` |

The `td:` name loads whatever file you pass. A missing file, or a missing network
module, raises `ValueError` and includes the path. Checkpoints are not in git.

The GUI lists `random`, `heuristic`, `pubeval`, then every `*.pt` file under `models/`,
`runs/`, and `checkpoints/`, each as `td:<relative path>`. Those saved networks are the trained
models. Choosing one in Play mode or in Watch mode starts a new game.

```bash
python scripts/run_matches.py --agent1 pubeval --agent2 heuristic --games 2000 --seed 42
python scripts/watch_game.py --agent1 pubeval --agent2 heuristic --seed 1
python play_backgammon.py
```

## Learned agent compared with pubeval

Pubeval's weights were set by hand. The learned agent never sees those weights. It
encodes each legal end position with Tesauro's 198 inputs and plays the one its
network rates highest. The fair comparison is a match with the network frozen, the
same dice for each run, and the first move alternating:

```bash
python scripts/run_matches.py --agent1 td:runs/<run>/games_030000.pt --agent2 pubeval --games 10000 --seed 2026 --save
```

Replace `<run>` with the training folder. The saved JSON has the win rate, the 95%
interval, points per game, and gammons.

There is no trained checkpoint in this tree yet, so that match is not filled in here.
What we can measure now is the hand-tuned player against our other hand-written player.

`pubeval` vs `heuristic`, 2,000 games, seed 42, first move alternating
(99.8 games/s):

| | pubeval | heuristic |
|---|---|---|
| Wins | 1,476 | 524 |
| Win rate | 73.8% (95% CI ± 1.9%) | 26.2% |
| Points per game | 1.073 | 0.318 |
| Net points per game | +0.754 | -0.754 |
| Single / gammon / backgammon | 44.55% / 25.05% / 4.20% | 20.90% / 5.00% / 0.30% |

Pubeval wins about three games in four, and it wins the bigger games more often.
That is the gap the learned agent has to close, then pass, when its checkpoint is
played with the command above.
