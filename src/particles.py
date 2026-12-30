"""Deterministic star and light-streak trajectories."""

from __future__ import annotations

import math

import numpy as np


def _fraction(value: np.ndarray) -> np.ndarray:
    return value - np.floor(value)


def star_positions(
    frame: int,
    frame_count: int,
    width: int,
    height: int,
    speed: float = 1.0,
    lens: float = 0.0,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return repeatable, smoothly moving star coordinates and brightness."""
    count = 112
    ids = np.arange(count, dtype=np.float64)
    x0 = _fraction(ids * 0.61803398875 + 0.137)
    y0 = _fraction(ids * 0.75487766625 + 0.291)
    depth = _fraction(ids * 0.569840291 + 0.419)
    phase = 2.0 * math.pi * frame / frame_count

    # The sinusoidal drift closes exactly at the loop boundary.
    x = _fraction(x0 + np.sin(phase + depth * 2.0 * math.pi) * speed * 0.018)
    y = _fraction(y0 + np.cos(phase * 0.73 + depth * 2.0 * math.pi) * speed * 0.012)
    brightness = 0.28 + 0.72 * _fraction(ids * 0.38196601125 + 0.21)

    if lens > 0.0:
        dx = (x - 0.5) * (width / height)
        dy = y - 0.5
        radius = np.sqrt(dx * dx + dy * dy) + 1e-5
        ring = 0.34
        bend = lens * np.exp(-((radius - ring) / 0.17) ** 2)
        angle = np.arctan2(dy, dx) + bend * (0.55 + 0.25 * np.sin(depth * 12.0))
        x = _fraction(0.5 + np.cos(angle) * radius / (width / height))
        y = _fraction(0.5 + np.sin(angle) * radius)

    return x, y, brightness
