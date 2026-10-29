# GUI artwork

The GUI draws everything itself, so this folder can stay empty. Any of these PNG files,
if present, replace the drawn version (each one is optional):

| File | What | Recommended |
|---|---|---|
| `board.png` | Whole board seen from above: frame, 24 points, middle bar, bear-off tray on the right. No checkers or dice. | landscape, at least 1600 px wide |
| `checker_x.png` | Light checker (you / agent1), seen from above | square, transparent background, 256×256 |
| `checker_o.png` | Dark checker (opponent / agent2) | same as above |
| `die_1.png` … `die_6.png` | Die faces | square, 128×128 |

Images are resized to fit the window (with Pillow).

## Lining up a custom board image

The clickable areas come from `LayoutSpec` in `src/bgrl/gui/layout.py`. For a custom
`board.png`, put its measurements (in the image's own pixels) in `assets/theme.json`:

```json
{
  "layout": {
    "width": 1600, "height": 1100,
    "left": 40, "top": 40, "bottom": 40,
    "point_width": 104, "point_height": 440,
    "bar_width": 90, "tray_x": 1430, "tray_width": 130
  },
  "colors": { "target": "#4fc3f7", "point_label": "none" }
}
```

- `left`: x of the left edge of points 12/13; `top`/`bottom`: margins above and below the points.
- `point_width`/`point_height`: size of one triangle; `bar_width`: gap between the two halves.
- `tray_x`/`tray_width`: the bear-off tray.
- `colors` overrides any colour in `src/bgrl/gui/theme.py` (`"point_label": "none"` hides the
  point numbers, e.g. if the image already has them).

Only add artwork the team is allowed to use and share.
