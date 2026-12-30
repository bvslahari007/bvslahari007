"""Apple debris transitioning into a restrained digital-pixel motif."""

from __future__ import annotations

from PIL import Image, ImageDraw, ImageFont

from src.entities.particles import draw_digital_particles, draw_impact
from src.utils.animation import DIGITAL_START, IMPACT_FRAME, smoothstep


def draw_impact_and_digital(
    layer: Image.Image,
    frame: int,
    apple_x: float,
    apple_y: float,
    digital_strength: float,
    font: ImageFont.ImageFont,
) -> None:
    draw_impact(layer, (apple_x, apple_y + 15), frame - IMPACT_FRAME, ground_y=148)
    if frame < DIGITAL_START:
        return
    draw_digital_particles(layer, frame, DIGITAL_START, digital_strength, font)
    draw = ImageDraw.Draw(layer)
    alpha = round(170 * smoothstep(digital_strength))
    # A few quiet binary flecks rise from the split, not a full-screen terminal.
    for index in range(9):
        x = 217 + (index * 17) % 72
        y = 119 + (index * 11) % 27
        draw.text((x, y), "01" if index % 2 else "10", font=font,
                  fill=(103, 221, 169, alpha))
