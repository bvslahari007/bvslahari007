"""Procedural pixel-art apple sprite and split-fruit animation."""

from __future__ import annotations

from PIL import Image, ImageDraw

APPLE_SIZE = (38, 45)
PALETTE = {
    "outline": (112, 31, 40, 255),
    "red": (205, 43, 48, 255),
    "red_light": (235, 65, 48, 255),
    "orange": (239, 117, 48, 255),
    "gold": (246, 183, 69, 255),
    "glint": (255, 218, 133, 255),
    "leaf_dark": (34, 102, 45, 255),
    "leaf": (69, 157, 57, 255),
    "leaf_light": (128, 191, 71, 255),
    "stem": (112, 70, 43, 255),
    "flesh": (255, 223, 159, 255),
    "seed": (95, 54, 35, 255),
}


def _sprite() -> Image.Image:
    sprite = Image.new("RGBA", APPLE_SIZE, (0, 0, 0, 0))
    draw = ImageDraw.Draw(sprite)

    body = [
        (19, 11), (16, 8), (12, 8), (7, 11), (4, 16), (4, 24),
        (7, 32), (12, 37), (17, 39), (19, 38), (21, 39), (27, 36),
        (32, 30), (34, 22), (33, 15), (29, 10), (24, 8), (21, 8),
    ]
    draw.polygon(body, fill=PALETTE["outline"])
    inner = [
        (19, 12), (16, 10), (12, 10), (8, 13), (6, 17), (6, 24),
        (9, 31), (13, 35), (17, 37), (19, 36), (21, 37), (26, 34),
        (30, 29), (32, 22), (31, 16), (28, 13), (24, 10), (21, 10),
    ]
    draw.polygon(inner, fill=PALETTE["red"])

    # Flat, irregular vertical streaks echo the red-gold skin in the reference.
    band_colors = (
        PALETTE["red_light"], PALETTE["orange"], PALETTE["red"],
        PALETTE["gold"], PALETTE["red_light"], PALETTE["red"],
        PALETTE["orange"], PALETTE["gold"], PALETTE["red_light"],
        PALETTE["red"],
    )
    mask = sprite.getchannel("A")
    for x in range(7, 32):
        shift = (x // 4) % len(band_colors)
        color = band_colors[shift]
        for y in range(12, 36):
            if mask.getpixel((x, y)):
                if (y + x * 3) % 11 not in (0, 1, 2):
                    sprite.putpixel((x, y), color)

    draw = ImageDraw.Draw(sprite)
    # Discrete yellow freckles and a warm highlight; no smooth color gradient.
    for x, y in ((9, 15), (10, 17), (11, 20), (12, 22), (9, 24), (13, 27), (15, 16)):
        draw.rectangle((x, y, x + 1, y + 1), fill=PALETTE["glint"])
    draw.rectangle((8, 18, 9, 21), fill=PALETTE["orange"])
    draw.rectangle((15, 13, 17, 14), fill=PALETTE["red_light"])

    # Brown stalk and a broad serrated leaf sweeping to the upper left.
    draw.polygon(((18, 11), (19, 10), (20, 2), (22, 1), (21, 11)), fill=PALETTE["stem"])
    leaf = ((19, 12), (13, 7), (6, 4), (1, 5), (3, 11), (8, 15), (16, 15))
    draw.polygon(leaf, fill=PALETTE["leaf_dark"])
    draw.polygon(((18, 12), (13, 8), (6, 6), (3, 6), (5, 10), (9, 13), (16, 14)), fill=PALETTE["leaf"])
    draw.line(((3, 7), (9, 9), (17, 13)), fill=PALETTE["leaf_light"], width=1)
    for points in (
        ((6, 7), (5, 9)),
        ((9, 8), (8, 11)),
        ((12, 9), (11, 12)),
        ((14, 11), (13, 13)),
    ):
        draw.line(points, fill=PALETTE["leaf_light"], width=1)
    return sprite


def _split_halves(sprite: Image.Image, progress: float) -> Image.Image:
    gap = round(9 * progress)
    output = Image.new("RGBA", (sprite.width + gap * 2, sprite.height), (0, 0, 0, 0))
    left = sprite.crop((0, 0, 19, sprite.height))
    right = sprite.crop((19, 0, sprite.width, sprite.height))
    output.alpha_composite(left, (0, 0))
    output.alpha_composite(right, (19 + gap * 2, 0))
    draw = ImageDraw.Draw(output)
    if progress > 0.2:
        draw.ellipse((16, 19, 19, 26), fill=PALETTE["flesh"])
        draw.ellipse((19 + gap * 2, 19, 22 + gap * 2, 26), fill=PALETTE["flesh"])
        draw.ellipse((17, 21, 18, 24), fill=PALETTE["seed"])
        draw.ellipse((20 + gap * 2, 21, 21 + gap * 2, 24), fill=PALETTE["seed"])
    return output


def draw_apple(
    layer: Image.Image,
    center: tuple[float, float],
    angle: float = 0.0,
    split: float = 0.0,
    scale: float = 1.0,
) -> None:
    sprite = _sprite()
    if split > 0:
        sprite = _split_halves(sprite, min(1.0, split))
    if angle:
        sprite = sprite.rotate(-angle, resample=Image.Resampling.NEAREST, expand=True)
    if scale != 1.0:
        sprite = sprite.resize(
            (round(sprite.width * scale), round(sprite.height * scale)),
            Image.Resampling.NEAREST,
        )
    position = (round(center[0] - sprite.width / 2), round(center[1] - sprite.height / 2))
    layer.alpha_composite(sprite, position)
