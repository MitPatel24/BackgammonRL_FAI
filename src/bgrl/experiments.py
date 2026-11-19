"""Where training and test results are stored, and how they are named (Phase 2/3).

Every training run gets ONE folder whose name holds every setting that matters, so a folder
name alone tells you what is inside, and two different runs can never share a folder:

    runs/
      h40_lam0.7_a0.1_s42/                 hidden 40, lambda 0.7, alpha 0.1, seed 42
        config.json                        all settings + date, git commit, library versions
        train/
          games_000000.pt ...              checkpoints (games_<games trained>.pt)
          train_log.csv                    TD error, game length, gammons, speed
          td_error.png / .pdf
        test/
          learning_curve.csv               every checkpoint vs random and heuristic
          learning_curve.png / .pdf
          final_g030000_vs_heuristic_10000games.json   one file per final test
          win_types_g030000.png / .pdf
          weights_heatmap_g030000.png / .pdf
          results_summary.md               plain-language summary of everything above
      h40_lam0.7_a0.05_s42_from-h40_lam0.7_a0.1_s42-g030000/
                                           a run started from another run's network (here after
                                           30,000 games) with a new setting (alpha 0.05); same layout
      comparison/
        at_030000_games/                   all runs compared at the same number of games
          comparison_table.csv / .md
          learning_curves_all_runs.png / .pdf
          heatmap_hidden_vs_lambda.png / .pdf

Result files are never overwritten silently (``write_json`` refuses unless asked).
"""

from __future__ import annotations

import json
import platform
import re
import subprocess
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

# The project folder (this file is src/bgrl/experiments.py; the package is installed with pip -e).
PROJECT_ROOT = Path(__file__).resolve().parents[2]
RUNS_DIR = PROJECT_ROOT / "runs"
MODELS_DIR = PROJECT_ROOT / "models"       # trained networks shared with the team (committed)
COMPARISON_DIR_NAME = "comparison"

# Fixed seed for ALL test games, so every network is tested on the same dice
# (differences between runs then come from the networks, not from luck).
TEST_SEED = 2026

DEFAULT_INIT_RANGE = 0.1   # same as bgrl.td.network.INIT_RANGE (kept here to avoid importing torch)

_RUN_NAME = re.compile(
    r"^h(?P<n_hidden>\d+)_lam(?P<lam>[0-9.]+)_a(?P<alpha>[0-9.e-]+)_s(?P<seed>\d+)(?:_init(?P<init_range>[0-9.]+))?"
    r"(?:_from-(?P<source>.+)-g(?P<from_games>\d{6,}))?$")
_CHECKPOINT = re.compile(r"^games_(\d{6,})\.pt$")


# ------------------------------------------------------------------- run names

def run_name(n_hidden: int, lam: float, alpha: float, seed: int,
             init_range: float = DEFAULT_INIT_RANGE) -> str:
    """Folder name for a run, e.g. h40_lam0.7_a0.1_s42 (``_init0.05`` added only if not the default)."""
    name = f"h{n_hidden}_lam{float(lam):g}_a{float(alpha):g}_s{seed}"
    if float(init_range) != DEFAULT_INIT_RANGE:
        name += f"_init{float(init_range):g}"
    return name


def branch_run_name(n_hidden: int, lam: float, alpha: float, seed: int,
                    init_range: float = DEFAULT_INIT_RANGE, *, source: str, from_games: int) -> str:
    """Folder name for a run that starts from another run's checkpoint with new settings, e.g.
    h40_lam0.7_a0.05_s42_from-h40_lam0.7_a0.1_s42-g030000 (alpha 0.05, starting from that run's
    network after 30,000 games)."""
    return f"{run_name(n_hidden, lam, alpha, seed, init_range)}_from-{source}-{games_tag(from_games)}"


def parse_run_name(name: str) -> dict | None:
    """Settings from a run folder name, or None if the name doesn't follow the pattern."""
    m = _RUN_NAME.match(name)
    if not m:
        return None
    settings = {
        "n_hidden": int(m["n_hidden"]),
        "lam": float(m["lam"]),
        "alpha": float(m["alpha"]),
        "seed": int(m["seed"]),
        "init_range": float(m["init_range"]) if m["init_range"] else DEFAULT_INIT_RANGE,
    }
    if m["source"]:
        settings["branched_from"] = {"run": m["source"], "games": int(m["from_games"])}
    return settings


def checkpoint_name(games: int) -> str:
    return f"games_{games:06d}.pt"


def checkpoint_games(path: str | Path) -> int:
    """Games trained, read from a checkpoint file name (games_010000.pt -> 10000)."""
    m = _CHECKPOINT.match(Path(path).name)
    if not m:
        raise ValueError(f"not a checkpoint name (games_NNNNNN.pt): {path}")
    return int(m[1])


def games_tag(games: int) -> str:
    """Short tag used in result file names: 30000 -> g030000."""
    return f"g{games:06d}"


# ---------------------------------------------------------------- run folders

@dataclass(frozen=True)
class RunPaths:
    """All file locations of one run folder."""

    root: Path

    @property
    def name(self) -> str:
        return self.root.name

    @property
    def config(self) -> Path:
        return self.root / "config.json"

    @property
    def train_dir(self) -> Path:
        return self.root / "train"

    @property
    def test_dir(self) -> Path:
        return self.root / "test"

    @property
    def train_log(self) -> Path:
        return self.train_dir / "train_log.csv"

    @property
    def learning_curve(self) -> Path:
        return self.test_dir / "learning_curve.csv"

    @property
    def summary(self) -> Path:
        return self.test_dir / "results_summary.md"

    def checkpoint(self, games: int) -> Path:
        return self.train_dir / checkpoint_name(games)

    def checkpoints(self) -> list[tuple[int, Path]]:
        """(games trained, path) for every checkpoint, oldest first."""
        found = []
        if self.train_dir.is_dir():
            for p in self.train_dir.glob("games_*.pt"):
                try:
                    found.append((checkpoint_games(p), p))
                except ValueError:
                    continue
        return sorted(found)

    def latest_checkpoint(self) -> tuple[int, Path] | None:
        cps = self.checkpoints()
        return cps[-1] if cps else None

    def final_result(self, games: int, opponent_label: str, test_games: int) -> Path:
        """test/final_g030000_vs_heuristic_10000games.json"""
        return self.test_dir / f"final_{games_tag(games)}_vs_{opponent_label}_{test_games}games.json"

    def final_results(self) -> list[Path]:
        return sorted(self.test_dir.glob("final_g*_vs_*_*games.json")) if self.test_dir.is_dir() else []

    def read_config(self) -> dict:
        return json.loads(self.config.read_text()) if self.config.exists() else {}


def run_paths_for_checkpoint(path: str | Path) -> RunPaths | None:
    """The run a checkpoint belongs to (runs/<run>/train/games_N.pt), or None if it isn't in a run folder."""
    path = Path(path)
    if path.parent.name == "train" and _CHECKPOINT.match(path.name):
        return RunPaths(path.parent.parent)
    return None


def list_runs(runs_dir: str | Path = RUNS_DIR) -> list[RunPaths]:
    """Every run folder (has a config.json) under ``runs_dir``, sorted by name."""
    runs_dir = Path(runs_dir)
    if not runs_dir.is_dir():
        return []
    return [RunPaths(p) for p in sorted(runs_dir.iterdir())
            if p.is_dir() and p.name != COMPARISON_DIR_NAME and (p / "config.json").exists()]


# ------------------------------------------------------------- agent labels

def agent_label(spec: str) -> str:
    """Short, file-name-safe name for an agent spec.

    "random" -> "random"; "td:runs/h40_lam0.7_a0.1_s42/train/games_030000.pt" ->
    "td-h40_lam0.7_a0.1_s42-g030000"; any other "td:<file>.pt" -> "td-<file name>".
    """
    if not spec.startswith("td:"):
        return spec
    path = Path(spec[3:])
    run = run_paths_for_checkpoint(path)
    if run is not None:
        return f"td-{run.name}-{games_tag(checkpoint_games(path))}"
    return "td-" + re.sub(r"[^A-Za-z0-9_.-]+", "_", path.stem)


# -------------------------------------------------------- trained networks

def find_trained_networks(runs_dir: str | Path = RUNS_DIR,
                          models_dir: str | Path = MODELS_DIR) -> dict[str, Path]:
    """Networks that can be played (GUI, scripts): every file in models/, and the
    latest checkpoint of every run. Returns {display label: checkpoint path}."""
    found: dict[str, Path] = {}
    models_dir = Path(models_dir)
    if models_dir.is_dir():
        for p in sorted(models_dir.glob("*.pt")):
            found[f"TD {p.stem}"] = p
    for run in list_runs(runs_dir):
        latest = run.latest_checkpoint()
        if latest is not None and latest[0] > 0:
            found[f"TD {run.name} @{latest[0]:,}"] = latest[1]
    return found


# --------------------------------------------------------------- provenance

def provenance() -> dict:
    """Date, git commit and library versions, stored with every result for reproducibility."""
    info = {"date": datetime.now().isoformat(timespec="seconds"),
            "python": platform.python_version()}
    try:
        commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=PROJECT_ROOT,
                                capture_output=True, text=True, timeout=10).stdout.strip()
        dirty = subprocess.run(["git", "status", "--porcelain"], cwd=PROJECT_ROOT,
                               capture_output=True, text=True, timeout=10).stdout.strip()
        if commit:
            info["git_commit"] = commit + ("+uncommitted-changes" if dirty else "")
    except (OSError, subprocess.SubprocessError):
        pass
    for lib in ("numpy", "torch"):
        try:
            info[lib] = __import__(lib).__version__
        except ImportError:
            pass
    return info


# ------------------------------------------------------------------ writing

def write_json(path: str | Path, data: dict, overwrite: bool = False) -> Path:
    """Write a result file; refuses to replace an existing one unless ``overwrite``."""
    path = Path(path)
    if path.exists() and not overwrite:
        raise FileExistsError(f"{path} already exists (pass overwrite=True / --overwrite to replace it)")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2))
    return path
