# Run log: h20_lam0.3_a0.1_s42 (matched comparison with Pollack & Blair, 1998)

## Why this run

Pollack & Blair (1998) trained a **20-hidden-unit** network for **100,000 self-play games** with
1+1 hill-climbing and reported about **40%** wins against PUBEVAL in a 200-game match (their best
players about 45%). Our earlier agents used 80 hidden units. This run copies their network size and
training length, keeping our best TD(λ) recipe (from E100: λ = 0.3, α = 0.1), so that the
**learning method is the only important difference**.

## Settings

| Setting | Value |
|---|---|
| Network | 198 inputs → 20 hidden (sigmoid) → 1 output (sigmoid), 4,001 weights |
| Method | TD(λ) self-play, λ = 0.3, α = 0.1, starting weights ±0.1 |
| Training games | 100,000 (checkpoint every 5,000) |
| Training seed | 42 |
| Test seed | 2026 (`TEST_SEED`, same dice as every other run) |

## Commands

```bash
python scripts/train_td.py --hidden 20 --lam 0.3 --alpha 0.1 --games 100000 --seed 42 --save-every 5000
python scripts/evaluate_td.py curve runs/h20_lam0.3_a0.1_s42
python scripts/evaluate_td.py final runs/h20_lam0.3_a0.1_s42 --opponents random heuristic --early 0
python scripts/evaluate_td.py final runs/h20_lam0.3_a0.1_s42 --opponents pubeval td:runs/h20_lam0.3_a0.1_s42/train/games_010000.pt --early 0
# 50 matches of 200 games vs pubeval (seeds 202600-202649), Pollack & Blair-style test
python match200.py H20_h20_lam0.3_g100000 runs/h20_lam0.3_a0.1_s42/train/games_100000.pt runs/comparison/pubeval_200game_matches
```

## Timeline (2026-11-30 to 2026-12-01)

| Time | Event |
|---|---|
| 22:51 | Training started (keep-awake helper on, laptop plugged in) |
| 23:26–23:28 | Short system standby; training resumed without loss |
| 23:32 | 24,400 games (about 11 games/s) |
| 01:33 | 96,900 games |
| 01:39 | Training finished: 100,000 games, 2.79 h of computing (about 9.9 games/s) |
| 01:39 | Tests started (learning curve, final tests, 50 × 200-game matches, in parallel) |
| about 01:50 | 50 × 200-game matches finished |
| about 02:00 | All 10,000-game final tests finished |
| 02:21 | Learning curve finished; keep-awake helper stopped on request |
| 02:22 | Figures drawn (`test/*.png`, `*.pdf`); chain finished with no errors |

No errors in any log.

## Results

### Final tests (10,000 games each, test seed 2026, network frozen)

| Opponent | Win rate [95% Wilson CI] | Net points per game |
|---|---|---|
| random | 99.9% [99.8–99.9] | +2.451 |
| heuristic | 79.7% [78.9–80.5] | +0.836 |
| pubeval | 57.25% [56.3–58.2] | +0.080 |
| itself after 10,000 games | 64.9% [64.0–65.9] | +0.385 |

### Pollack & Blair-style test (50 matches × 200 games vs pubeval)

| | Value |
|---|---|
| Overall | 5,681 / 10,000 = **56.8%** [55.8–57.8] |
| One 200-game match: median | 56.0% |
| One 200-game match: range | 50.5% – 64.0% |
| Matches below 50% | 0 of 50 |

### Matched comparison

| | Pollack & Blair (1998) | This run |
|---|---|---|
| Learning method | 1+1 hill-climbing | TD(λ) |
| Hidden units | 20 | 20 |
| Training games | 100,000 | 100,000 |
| Test | 200-game match vs PUBEVAL | 50 × 200-game matches vs pubeval |
| Win rate | 40% (best players about 45%) | **56.8%** |

Two-proportion z-test (our 10,000 games against one 200-game match): z = 4.8 vs 40%,
z = 3.3 vs 45%, both above 1.96, so the difference is not luck.

Small remaining differences: input encoding (198 vs 197 inputs) and endgame handling.

### Compared with our 80-hidden agents

| Agent | vs heuristic | vs pubeval (10,000 games) | vs pubeval (50 × 200) |
|---|---|---|---|
| H20 (20 hidden, 100k) | 79.7% | 57.25% | 56.8% |
| E100 (80 hidden, 100k) | 81.2% | 58.9% | 59.4% |
| E130-small (80 hidden, 130k, α 0.1 → 0.03) | 81.1% | 60.5% | 60.5% |

A network 4× larger adds only about 1.5–3.5 points. Most of the gap to Pollack & Blair comes from
the learning method.

## Files

- `config.json`: run settings
- `train/`: checkpoints `games_000000.pt` … `games_100000.pt` (git-ignored), `train_log.csv`
- `test/`: `learning_curve.csv`, `final_g100000_vs_*_10000games.json`, `results_summary.md`
- `runs/comparison/pubeval_200game_matches/H20_h20_lam0.3_g100000_vs_pubeval_50x200games.json`
- `runs/comparison/pubeval_200game_matches/README.md` (H20 row added)
