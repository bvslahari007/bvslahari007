"""Nearest-neighbor pixel-art camera with a slower parallax background."""

from __future__ import annotations

from PIL import Image

from src.utils.animation import HEIGHT, WIDTH


def crop_layer(
    image: Image.Image,
    focus_x: float,
    focus_y: float,
    zoom: float,
    output_size: tuple[int, int] = (WIDTH, HEIGHT),
) -> Image.Image:
    width, height = image.size
    view_width = width / zoom
    view_height = height / zoom
    left = focus_x - view_width / 2
    top = focus_y - view_height / 2
    left = max(0.0, min(width - view_width, left))
    top = max(0.0, min(height - view_height, top))
    box = (left, top, left + view_width, top + view_height)
    return image.transform(
        output_size,
        Image.Transform.EXTENT,
        box,
        resample=Image.Resampling.NEAREST,
    )


def composite_camera(
    background: Image.Image,
    foreground: Image.Image,
    focus_x: float,
    focus_y: float,
    zoom: float,
) -> Image.Image:
    parallax_x = 160.0 + (focus_x - 160.0) * 0.34
    parallax_y = 90.0 + (focus_y - 90.0) * 0.42
    bg = crop_layer(background, parallax_x, parallax_y, zoom).convert("RGBA")
    fg = crop_layer(foreground, focus_x, focus_y, zoom).convert("RGBA")
    return Image.alpha_composite(bg, fg).convert("RGB")
