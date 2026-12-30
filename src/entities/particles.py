"""Deterministic impact fragments and restrained digital fireflies."""

from __future__ import annotations

import math
import random

from PIL import Image, ImageDraw, ImageFont

from src.utils.animation import smoothstep

_RNG = random.Random(2026)
_FRAGMENTS = [
    (
        _RNG.uniform(-1.0, 1.0),
        _RNG.uniform(-1.2, -0.25),
        _RNG.uniform(0.45, 1.0),
        _RNG.choice(((230, 67, 44), (245, 150, 55), (255, 218, 136))),
        _RNG.choice((1, 2, 3)),
    )
    for _ in range(28)
]


def draw_impact(
    layer: Image.Image,
    origin: tuple[float, float],
    elapsed: int,
    ground_y: float,
) -> None:
    draw = ImageDraw.Draw(layer)
    if elapsed < 0 or elapsed > 44:
        return
    x0, y0 = origin
    if 0 <= elapsed <= 13:
        radius = 4 + elapsed * 3
        draw.arc(
            (x0 - radius, ground_y - radius * 0.26,
             x0 + radius, ground_y + radius * 0.26),
            start=190,
            end=350,
            fill=(255, 205, 109, max(0, 255 - elapsed * 17)),
            width=2,
        )

    for index, (vx, vy, gravity, color, size) in enumerate(_FRAGMENTS):
        age = elapsed - index % 3
        if age < 0 or age > 30:
            continue
        px = x0 + vx * age * 2.5
        py = y0 - 5 + vy * age * 1.8 + gravity * age * age * 0.075
        if py >= ground_y:
            py = ground_y - (age % 2)
        fade = max(0, 255 - max(0, age - 20) * 24)
        draw.rectangle((round(px), round(py), round(px + size), round(py + size)),
                       fill=(*color, fade))
        if age < 7:
            draw.point((round(px + 2), round(py - 2)), fill=(255, 239, 176, fade))


def draw_digital_particles(
    layer: Image.Image,
    frame: int,
    start_frame: int,
    strength: float,
    font: ImageFont.ImageFont,
) -> None:
    if strength <= 0:
        return
    draw = ImageDraw.Draw(layer)
    elapsed = frame - start_frame
    alpha = round(215 * smoothstep(strength))
    for index in range(16):
        x0 = 221 + (index * 37) % 72
        y0 = 124 + (index * 19) % 31
        drift = math.sin(frame * 0.09 + index) * (2 + (index % 4))
        rise = min(34, max(0, elapsed * (0.3 + (index % 3) * 0.12)))
        char = "1" if (index + frame // 4) % 2 else "0"
        color = (103, 231, 177, alpha)
        draw.text((round(x0 + drift), round(y0 - rise)), char, font=font, fill=color)
        if index % 4 == 0:
            draw.rectangle((round(x0 + drift - 2), round(y0 - rise + 6),
                            round(x0 + drift), round(y0 - rise + 8)),
                           fill=(255, 204, 106, alpha))
