# Executive summary (LaTeX source)

The two-page executive summary of the project, laid out like the course template
(1 Motivation, 2 Approach, 3 Key Results, 4 Challenges, 5 Individual Contributions,
6 Repository & References).

| File | Contents |
|---|---|
| `main.tex` | Page layout, title, and the six sections (each one read from `sections/`) |
| `sections/1_motivation.tex` … `6_repository.tex` | The text of each section |
| `figures/fig_learning.pdf/.png` | Fig. 1: learning curve against pubeval, and the 10,000-game tests at 100,000 and 130,000 games |
| `figures/fig_agents.pdf/.png` | Fig. 2: win rate against pubeval of the main agents, and Pollack & Blair's result |
| `make_figures.py` | Draws both figures from the saved results in `runs/` |

## Build the PDF

**Overleaf:** zip this folder, then *New Project → Upload Project*. The compiler is pdfLaTeX and
the main document is `main.tex`.

**Local LaTeX** (TeX Live or MiKTeX), from this folder:

```bash
latexmk -pdf main.tex
```

**Official template from the course website:** paste each `sections/N_*.tex` file into the
matching section of the template, and copy the `figures/` folder next to it. The sections use
`graphicx`, `booktabs`, `tabularx`, `amsmath` and `hyperref`, and sections 5 and 6 use the
`summarybox` defined in `main.tex` (or the template's own box).

The summary must fit on two pages. If it runs over, shorten the longest sentences of
`2_approach.tex` and `3_results.tex` first.

## Redraw the figures

From the repository root:

```bash
python docs/executive_summary/make_figures.py
```

Nothing is re-played. The script only reads the run folders, so the figures always match the
results files.

## Where every number comes from

| Number in the summary | Source file |
|---|---|
| Best agent: 60.5% [59.5–61.4] vs pubeval, 81.1% vs heuristic, 99.8% vs random, +0.09 points per game | `runs/h80_lam0.3_a0.03_s42_from-h80_lam0.3_a0.1_s42-g100000/test/final_g130000_vs_*_10000games.json` |
| Learning curve: 0.6%, 38% after 5,000 games, 51% after 20,000 | `runs/h80_lam0.3_a0.1_s42/test/learning_curve.csv` (1,000 games per point) |
| λ: 56.1% (λ 0.3) and 54.8% (λ 0), averaged over two seeds; 50.0% at λ 0.7; seed effect 0.7–1.3 points | `runs/comparison/at_030000_games/comparison_table.md` |
| Longer training: 55.4% → 57.9% (z = 3.6) and 55.7% → 58.9%; 57.2% with 20 hidden units | `runs/comparison/at_030000_games/` and `runs/comparison/at_100000_games/comparison_table.md` |
| Learning rate: 56.7% (α stays 0.1) against 60.5% (α 0.03), z = 5.4 | `runs/comparison/at_130000_games/comparison_table.md` |
| Pollack & Blair test: 56.8% [55.8–57.8], no match below 50.5%, z = 4.8 / 3.3 | `runs/comparison/pubeval_200game_matches/README.md` |
| 2–3 hours per 100,000 training games | Training time column of `runs/comparison/at_100000_games/comparison_table.md` |
| 216 tests | `python -m pytest -q` |
| About +0.6 points per game for TD-Gammon and GNU Backgammon | Papahristou & Refanidis (2012), reference [5] |

All z-values are two-proportion z-tests (`two_proportion_z` in `src/bgrl/evaluation.py`)
computed from the win counts in those files. |z| > 1.96 means the gap is larger than test luck
at 95%.
