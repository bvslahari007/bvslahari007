"""Pixel-safe atmospheric lighting and scene dimming."""

from __future__ import annotations

from PIL import Image, ImageDraw


def apple_rim_light(layer: Image.Image, center: tuple[float, float], strength: float) -> None:
    if strength <= 0:
        return
    x, y = center
    draw = ImageDraw.Draw(layer)
    alpha = round(72 * min(1.0, strength))
    draw.ellipse((x - 26, y - 25, x + 26, y + 26), fill=(255, 180, 88, alpha))


def dim_scene(image: Image.Image, amount: float) -> Image.Image:
    amount = min(0.82, max(0.0, amount))
    if amount == 0:
        return image
    darkness = Image.new("RGB", image.size, (11, 17, 26))
    return Image.blend(image.convert("RGB"), darkness, amount)
