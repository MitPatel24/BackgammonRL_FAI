"""GUI colours and optional artwork from ``assets/`` (see assets/README.md).

Optional files: board.png, checker_x.png, checker_o.png, die_1.png .. die_6.png, theme.json.
"""

from __future__ import annotations

import json
from pathlib import Path

from bgrl.gui.layout import LayoutSpec

ASSETS_DIR = Path(__file__).resolve().parents[3] / "assets"

DEFAULT_COLORS = {
    "background": "#1b1b1f",    # window around the board
    "frame": "#5c3a1e",         # wooden border
    "felt": "#1f5f3a",          # playing surface
    "bar": "#4a2e17",
    "tray": "#3e2614",
    "point_light": "#e8d3a3",
    "point_dark": "#a33b2f",
    "point_label": "#e8d3a3",
    "checker_x": "#f4efe4",
    "checker_x_edge": "#8a8070",
    "checker_o": "#2b2b2b",
    "checker_o_edge": "#000000",
    "count_x": "#2b2b2b",       # text of the stack-size label on X's checkers
    "count_o": "#f4efe4",
    "die": "#fbfbf8",
    "die_used": "#8c8c8c",
    "pip": "#1b1b1f",
    "select": "#ffd54f",        # selected checker
    "target": "#4fc3f7",        # where the selected checker may go
    "last_move": "#ff9800",     # destinations of the previous move
    "banner_bg": "#000000",
    "banner_fg": "#ffffff",
}

IMAGE_NAMES = ["board", "checker_x", "checker_o"] + [f"die_{i}" for i in range(1, 7)]


class Theme:
    """Colours, layout spec and any images found in ``assets/``."""

    def __init__(self, assets_dir: Path = ASSETS_DIR):
        self.colors = dict(DEFAULT_COLORS)
        self.spec = LayoutSpec()
        self.images = {}
        self._photos = {}

        config_path = assets_dir / "theme.json"
        if config_path.is_file():
            config = json.loads(config_path.read_text(encoding="utf-8"))
            self.colors.update(config.get("colors", {}))
            if "layout" in config:
                self.spec = LayoutSpec.from_dict(config["layout"])

        found = [n for n in IMAGE_NAMES if (assets_dir / f"{n}.png").is_file()]
        if found:
            from PIL import Image

            for name in found:
                self.images[name] = Image.open(assets_dir / f"{name}.png").convert("RGBA")

    def has(self, name: str) -> bool:
        return name in self.images

    def photo(self, name: str, width: float, height: float):
        """A Tk image of ``name`` resized to ``width`` x ``height`` (cached), or None."""
        if name not in self.images:
            return None
        size = (max(int(round(width)), 1), max(int(round(height)), 1))
        cached = self._photos.get(name)
        if cached is None or cached[0] != size:
            from PIL import Image, ImageTk

            cached = (size, ImageTk.PhotoImage(self.images[name].resize(size, Image.LANCZOS)))
            self._photos[name] = cached
        return cached[1]
