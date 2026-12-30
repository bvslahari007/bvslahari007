"""Small image transition helpers."""

from __future__ import annotations

from PIL import Image

from src.utils.animation import smoothstep


def crossfade(start: Image.Image, end: Image.Image, amount: float) -> Image.Image:
    return Image.blend(start, end, smoothstep(amount))
