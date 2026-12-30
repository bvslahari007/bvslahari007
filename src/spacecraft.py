"""Small ASCII spacecraft with a stable silhouette."""

from __future__ import annotations

import math

from PIL import Image, ImageDraw, ImageFont


CRAFT = (
    ("   /\\   ", (116, 219, 255)),
    ("  /##\\  ", (151, 229, 255)),
    ("==|##|==", (228, 248, 255)),
    ("  \\##/  ", (151, 229, 255)),
    ("   \\/   ", (255, 180, 105)),
)


def draw_spacecraft(
    image: Image.Image,
    draw: ImageDraw.ImageDraw,
    font: ImageFont.FreeTypeFont,
    cell_width: int,
    cell_height: int,
    x: float,
    y: float,
    scale: float,
    alpha: float = 1.0,
) -> None:
    """Draw the same monospaced craft silhouette at a changing apparent size."""
    if scale <= 0.03 or alpha <= 0.01:
        return
    x0 = round(x * image.width)
    y0 = round(y * image.height)
    glyphs_per_cell = max(1, round(scale))
    line_height = max(1, round(cell_height * scale))
    for row, (line, color) in enumerate(CRAFT):
        for col, glyph in enumerate(line):
            if glyph == " ":
                continue
            px = x0 + col * cell_width * glyphs_per_cell
            py = y0 + row * line_height
            shade = tuple(round(channel * alpha) for channel in color)
            draw.text((px, py), glyph, font=font, fill=shade, stroke_width=0)
