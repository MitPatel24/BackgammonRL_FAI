"""Board geometry and click hit-testing (no Tk). Always drawn from X's side:

     13 14 15 16 17 18 | bar | 19 20 21 22 23 24 | O's tray
     12 11 10  9  8  7 | bar |  6  5  4  3  2  1 | X's tray
"""

from __future__ import annotations

from dataclasses import dataclass, fields


@dataclass
class LayoutSpec:
    """Board measurements in design units (the pixel coordinates of board.png, if one is used)."""

    width: float = 952          # whole board (or board image) size
    height: float = 700
    left: float = 24            # x of the left edge of point 12 / 13
    top: float = 24             # y of the top edge (base of points 13..24)
    bottom: float = 24          # margin below the base of points 1..12
    point_width: float = 62
    point_height: float = 270
    bar_width: float = 56       # gap between the two halves
    tray_x: float = 848         # left edge of the bear-off tray
    tray_width: float = 80
    checker_scale: float = 0.92  # checker diameter as a fraction of point_width

    @classmethod
    def from_dict(cls, values: dict) -> "LayoutSpec":
        names = {f.name for f in fields(cls)}
        return cls(**{k: float(v) for k, v in values.items() if k in names})


class BoardLayout:
    """A ``LayoutSpec`` scaled and centred on a canvas, keeping the aspect ratio."""

    def __init__(self, spec: LayoutSpec, canvas_w: int, canvas_h: int, margin: float = 0):
        self.spec = spec
        fit_w, fit_h = canvas_w - 2 * margin, canvas_h - 2 * margin
        self.scale = max(min(fit_w / spec.width, fit_h / spec.height), 0.05)
        self.width = spec.width * self.scale
        self.height = spec.height * self.scale
        self.ox = (canvas_w - self.width) / 2
        self.oy = (canvas_h - self.height) / 2
        self.pw = spec.point_width * self.scale
        self.ph = spec.point_height * self.scale
        self.radius = spec.point_width * spec.checker_scale * self.scale / 2
        self.x_left = self.ox + spec.left * self.scale
        self.x_bar = self.x_left + 6 * self.pw
        self.x_right = self.x_bar + spec.bar_width * self.scale
        self.y_top = self.oy + spec.top * self.scale
        self.y_bottom = self.oy + self.height - spec.bottom * self.scale
        self.y_mid = (self.y_top + self.y_bottom) / 2
        self.tray_x0 = self.ox + spec.tray_x * self.scale
        self.tray_x1 = self.tray_x0 + spec.tray_width * self.scale

    def column_x(self, col: int) -> float:
        """Left x of column 0..11 (0..5 left half, 6..11 right half)."""
        return self.x_left + col * self.pw if col < 6 else self.x_right + (col - 6) * self.pw

    @staticmethod
    def point_column(point: int) -> tuple[int, bool]:
        """(column, is_top) for point 1..24."""
        if point >= 13:
            return point - 13, True
        return 12 - point, False

    def triangle(self, point: int) -> tuple[float, float, float, float, float]:
        """(x0, x1, y_base, y_tip, x_mid) of a point's triangle."""
        col, top = self.point_column(point)
        x0 = self.column_x(col)
        x1 = x0 + self.pw
        if top:
            return x0, x1, self.y_top, self.y_top + self.ph, (x0 + x1) / 2
        return x0, x1, self.y_bottom, self.y_bottom - self.ph, (x0 + x1) / 2

    def checker_centers(self, point: int, n: int) -> list[tuple[float, float]]:
        """Centres of ``n`` checkers stacked on ``point`` from the board edge."""
        x0, x1, y_base, _, xm = self.triangle(point)
        _, top = self.point_column(point)
        return self._stack(xm, y_base, n, down=top, room=self.ph)

    def _stack(self, x: float, y_edge: float, n: int, down: bool, room: float) -> list[tuple[float, float]]:
        d = 2 * self.radius
        step = d if n <= 1 else min(d, (room - d) / (n - 1))
        sign = 1 if down else -1
        return [(x, y_edge + sign * (self.radius + i * step)) for i in range(n)]

    def bar_centers(self, is_x: bool, n: int) -> list[tuple[float, float]]:
        """X's bar checkers sit above the middle, O's below."""
        x = (self.x_bar + self.x_right) / 2
        gap = self.radius * 0.6
        if is_x:
            return self._stack(x, self.y_mid - gap, n, down=False, room=self.ph)
        return self._stack(x, self.y_mid + gap, n, down=True, room=self.ph)

    def tray_rect(self, is_x: bool) -> tuple[float, float, float, float]:
        """(x0, y0, x1, y1) of a bear-off tray: X's at the bottom, O's at the top."""
        if is_x:
            return self.tray_x0, self.y_mid + self.radius * 0.3, self.tray_x1, self.y_bottom
        return self.tray_x0, self.y_top, self.tray_x1, self.y_mid - self.radius * 0.3

    def off_slabs(self, is_x: bool, n: int) -> list[tuple[float, float, float, float]]:
        """Rectangles for ``n`` borne-off checkers, drawn side-on."""
        x0, y0, x1, y1 = self.tray_rect(is_x)
        pad = (x1 - x0) * 0.1
        h = min((y1 - y0) / 15, self.radius * 0.5)
        slabs = []
        for i in range(n):
            if is_x:
                slabs.append((x0 + pad, y1 - (i + 1) * h, x1 - pad, y1 - i * h))
            else:
                slabs.append((x0 + pad, y0 + i * h, x1 - pad, y0 + (i + 1) * h))
        return slabs

    def dice_centers(self, right_half: bool, n: int) -> tuple[list[tuple[float, float]], float]:
        """Centres and size of ``n`` dice in the middle of the right (X) or left (O) half."""
        size = self.pw * 0.8
        x_start = self.x_right if right_half else self.x_left
        cx = x_start + 3 * self.pw
        gap = size * 1.25
        first = cx - gap * (n - 1) / 2
        return [(first + i * gap, self.y_mid) for i in range(n)], size

    def hit_test(self, x: float, y: float) -> int | None:
        """Point 1..24, 25 for the bar, 0 for the bear-off tray, or None."""
        if not (self.y_top <= y <= self.y_bottom):
            return None
        if self.tray_x0 <= x <= self.tray_x1:
            return 0
        if self.x_bar <= x < self.x_right:
            return 25
        if self.x_left <= x < self.x_bar:
            col = int((x - self.x_left) // self.pw)
        elif self.x_right <= x < self.x_right + 6 * self.pw:
            col = 6 + int((x - self.x_right) // self.pw)
        else:
            return None
        col = min(col, 11)
        # Top row is 13..24 left to right, bottom row is 12..1 left to right.
        return 13 + col if y < self.y_mid else 12 - col
