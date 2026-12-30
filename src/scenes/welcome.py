"""Pixel-font typewriter reveal of the profile welcome message."""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from src.utils.animation import HEIGHT, WIDTH

MESSAGE = (
    "HELLO, WORLD!",
    "WELCOME TO MY GITHUB PROFILE!",
    "I'm Lahari. Glad you're here!",
    "Where curiosity meets code, and ideas become reality.",
)
FONT_PATHS = (
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
    "/usr/share/fonts/truetype/liberation2/LiberationMono-Regular.ttf",
)


def _font(size: int) -> ImageFont.FreeTypeFont:
    for path in FONT_PATHS:
        if Path(path).exists():
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


def message_length() -> int:
    return sum(map(len, MESSAGE))


def draw_welcome(progress: float, alpha: float, frame: int) -> Image.Image:
    layer = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    if progress <= 0 or alpha <= 0:
        return layer
    draw = ImageDraw.Draw(layer)
    sizes = (10, 8, 7, 7)
    colors = (
        (255, 224, 158),
        (255, 240, 206),
        (168, 232, 187),
        (216, 229, 210),
    )
    y_positions = (58, 76, 101, 117)
    remaining = round(progress * message_length())
    completed = 0
    for text, size, color, y in zip(MESSAGE, sizes, colors, y_positions):
        count = min(len(text), remaining)
        remaining -= count
        if count <= 0:
            completed += len(text)
            continue
        font = _font(size)
        visible = text[:count]
        bounds = draw.textbbox((0, 0), visible, font=font)
        x = (WIDTH - (bounds[2] - bounds[0])) // 2
        line_start = 176 + completed / 5.0
        lift = min(1.0, max(0.0, (frame - line_start) / 8.0))
        lift = lift * lift * (3.0 - 2.0 * lift)
        y = round(99 + (y - 99) * lift)
        opacity = round(255 * alpha)
        draw.text((x + 1, y + 1), visible, font=font, fill=(10, 27, 31, opacity))
        draw.text((x, y), visible, font=font, fill=(*color, opacity))
        completed += len(text) + 1

    # A handful of firefly pixels keep the garden present around the greeting.
    sparkle_alpha = round(170 * alpha)
    for index in range(12):
        x = 29 + (index * 67) % (WIDTH - 58)
        y = 42 + (index * 31) % 93
        phase = (frame * 0.08 + index) % 6.28
        if index % 3 == 0:
            draw.rectangle(
                (round(x + phase % 5 - 2), round(y + phase % 3 - 1),
                 round(x + phase % 5), round(y + phase % 3)),
                fill=(255, 210, 116, sparkle_alpha),
            )
    return layer
