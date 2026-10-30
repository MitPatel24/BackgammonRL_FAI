"""Tesauro's 198-input encoding (TD-Gammon).

Per point and side: n>=1, n>=2, n>=3, (n-3)/2 for n>3 (96 units each, the opponent in
their own numbering), then bar/2 and off/15 for both sides and two turn units.
"""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np

from bgrl.board import BAR, OFF, OPP_BAR, OPP_OFF

NUM_FEATURES = 198


def _point_units(counts: np.ndarray) -> np.ndarray:
    units = np.empty(counts.shape + (4,), dtype=np.float32)
    units[..., 0] = counts >= 1
    units[..., 1] = counts >= 2
    units[..., 2] = counts >= 3
    units[..., 3] = np.where(counts > 3, (counts - 3) / 2.0, 0.0)
    return units.reshape(counts.shape[0], 96)


def encode_batch(boards: Sequence[np.ndarray] | np.ndarray, on_roll: bool = True) -> np.ndarray:
    """Encode N boards into an (N, 198) float32 array.

    Candidates from ``legal_boards`` have the opponent on roll, so use ``on_roll=False``.
    """
    b = np.atleast_2d(np.asarray(boards)).astype(np.int32)
    points = b[:, 1:25]
    ours = np.clip(points, 0, None)
    theirs = np.clip(-points, 0, None)[:, ::-1]

    out = np.empty((b.shape[0], NUM_FEATURES), dtype=np.float32)
    out[:, 0:96] = _point_units(ours)
    out[:, 96:192] = _point_units(theirs)
    out[:, 192] = b[:, BAR] / 2.0
    out[:, 193] = b[:, OFF] / 15.0
    out[:, 194] = b[:, OPP_BAR] / 2.0
    out[:, 195] = b[:, OPP_OFF] / 15.0
    out[:, 196] = 1.0 if on_roll else 0.0
    out[:, 197] = 0.0 if on_roll else 1.0
    return out


def encode(board: np.ndarray, on_roll: bool = True) -> np.ndarray:
    return encode_batch(board[np.newaxis, :], on_roll)[0]
