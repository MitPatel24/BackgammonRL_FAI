# Pollack & Blair-style test: 50 matches of 200 games against pubeval

Pollack & Blair (1998) report their results as matches of **200 games** against PUBEVAL. To compare
under the same test size, each agent played **50 separate 200-game matches** against pubeval
(seeds 202600–202649, one per match, first move alternating; network frozen). The JSON files hold
the wins of every match.

| Agent | Training games | Overall (10,000 games, 95% CI) | One 200-game match: median | range | lowest matches |
|---|---|---|---|---|---|
| D100 (80 hidden, λ 0, α 0.1) | 100,000 | 59.5% [58.5–60.4] | 59.0% | 51.0%–68.0% | none below 50% |
| E100 (80 hidden, λ 0.3, α 0.1) | 100,000 | 59.4% [58.4–60.3] | 59.5% | 49.5%–66.5% | 1 of 50 below 50% |
| E130-small (λ 0.3, α 0.1 → 0.03) | 130,000 | 60.5% [59.5–61.4] | 60.8% | 54.0%–65.5% | none below 50% |
| **H20 (20 hidden, λ 0.3, α 0.1)**, TD(λ) | **100,000** | **56.8% [55.8–57.8]** | **56.0%** | 50.5%–64.0% | none below 50% |
| **Pollack & Blair (1998)**, hill-climbing, 20 hidden | 100,000 | — | **40%** (one match); best players about 45% | — | — |

- A single 200-game match varies by about **±3 points** (standard deviation) from luck alone, so
  Pollack & Blair's single-match figures carry about ±7 points of uncertainty (95%).
- **None of our 200 matches came close to 40% or 45%.** Two-proportion z-test of each agent's
  10,000 games against one 200-game match at 40% / 45%: z = 4.8–5.8 / 3.3–4.4 (all above 1.96).
- **Matched comparison (H20):** same network size (20 hidden units), same training length
  (100,000 self-play games), same test (200-game matches against pubeval) and same metric (win
  rate, gammons not counted). Only the learning method differs: TD(λ) wins 56.8% (every one of
  the 50 matches at 50.5% or more), hill-climbing 40% (best players about 45%).
- H20 also won 57.25% [56.3–58.2] of the standard 10,000-game final test against pubeval (seed
  2026), with +0.080 net points per game.
- The 80-hidden agents win about 59–60%: a bigger network adds about 2–4 points on top.
- Small remaining differences: input encoding (198 vs 197 inputs) and the endgame (we play every
  game to the end with the same network; Pollack & Blair used their own endgame handling).
