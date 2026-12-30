"""Golden-hour sky, layered hills, garden floor, and animated flowers."""

from __future__ import annotations

import math
import random

import numpy as np
from PIL import Image, ImageDraw

from src.entities.newton import draw_newton
from src.entities.tree import draw_tree
from src.utils.animation import HEIGHT, WIDTH

GROUND_Y = 148


def draw_background(frame: int) -> Image.Image:
    stops = (
        (0, (39, 59, 83)),
        (35, (95, 103, 121)),
        (72, (207, 132, 91)),
        (106, (239, 179, 105)),
        (145, (250, 211, 139)),
        (179, (250, 211, 139)),
    )
    y = np.arange(HEIGHT)
    channels = []
    for channel in range(3):
        channels.append(
            np.interp(
                y,
                [stop[0] for stop in stops],
                [stop[1][channel] for stop in stops],
            ).astype(np.uint8)
        )
    pixels = np.stack(channels, axis=1)[:, None, :]
    pixels = np.repeat(pixels, WIDTH, axis=1)
    image = Image.fromarray(pixels, "RGB").convert("RGBA")
    glow = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    draw = ImageDraw.Draw(glow)
    sun_x, sun_y = 53, 66
    pulse = round(math.sin(frame * 0.045) * 1.2)
    draw.ellipse((sun_x - 43, sun_y - 43, sun_x + 43, sun_y + 43),
                 fill=(255, 188, 100, 22))
    draw.ellipse((sun_x - 28, sun_y - 28, sun_x + 28, sun_y + 28),
                 fill=(255, 209, 126, 54))
    draw.ellipse((sun_x - 17 - pulse, sun_y - 17 - pulse,
                  sun_x + 17 + pulse, sun_y + 17 + pulse),
                 fill=(255, 227, 158, 255))
    draw.ellipse((sun_x - 13, sun_y - 14, sun_x + 14, sun_y + 13),
                 fill=(255, 240, 189, 255))
    for ray in range(9):
        angle = math.tau * ray / 9 + frame * 0.002
        x0 = sun_x + math.cos(angle) * 25
        y0 = sun_y + math.sin(angle) * 25
        x1 = sun_x + math.cos(angle) * 34
        y1 = sun_y + math.sin(angle) * 34
        draw.line((x0, y0, x1, y1), fill=(255, 218, 143, 90), width=2)
    image = Image.alpha_composite(image, glow)

    draw = ImageDraw.Draw(image)
    # Quiet, warm cloud bands.
    drift = round(math.sin(frame * 0.018) * 2)
    for x, y0, width in ((102, 38, 37), (129, 44, 21), (14, 30, 24)):
        cloud_color = (246, 185, 145, 118)
        draw.rectangle((x + drift, y0, x + width + drift, y0 + 2), fill=cloud_color)
        draw.rectangle((x + 5 + drift, y0 - 2, x + width - 5 + drift, y0), fill=cloud_color)

    draw.polygon(
        ((0, 113), (32, 98), (64, 108), (95, 91), (129, 108), (162, 96),
         (197, 113), (235, 100), (269, 112), (301, 95), (320, 105), (320, 151), (0, 151)),
        fill=(99, 119, 91, 255),
    )
    draw.polygon(
        ((0, 126), (42, 115), (80, 125), (112, 111), (151, 126), (191, 113),
         (224, 127), (267, 113), (301, 122), (320, 117), (320, 153), (0, 153)),
        fill=(75, 105, 76, 255),
    )
    # Tiny distant tree silhouettes.
    for x, height in ((18, 14), (72, 10), (110, 16), (286, 13), (306, 9)):
        draw.rectangle((x, 137 - height // 3, x + 2, 151), fill=(53, 88, 68, 255))
        for offset in (-5, 0, 5):
            draw.ellipse((x + offset - 4, 137 - height, x + offset + 4, 141),
                         fill=(53, 88, 68, 255))
    return image


def draw_ground(layer: Image.Image, frame: int) -> None:
    draw = ImageDraw.Draw(layer)
    draw.rectangle((0, GROUND_Y, WIDTH, HEIGHT), fill=(52, 100, 57, 255))
    draw.rectangle((0, GROUND_Y, WIDTH, GROUND_Y + 3), fill=(85, 131, 65, 255))
    draw.rectangle((0, GROUND_Y + 4, WIDTH, GROUND_Y + 7), fill=(64, 112, 58, 255))
    # A sunlit winding path recedes behind Newton and the tree.
    draw.polygon(
        ((147, 180), (228, 180), (215, 148), (189, 132), (177, 132), (166, 149)),
        fill=(185, 145, 92, 255),
    )
    draw.polygon(
        ((159, 180), (217, 180), (205, 150), (190, 137), (183, 139), (177, 153)),
        fill=(210, 171, 113, 255),
    )
    # Garden bed and rows of small, wind-animated grass blades.
    rng = random.Random(34)
    for index in range(270):
        x = rng.randrange(WIDTH)
        y = rng.randrange(GROUND_Y + 2, HEIGHT)
        height = rng.randrange(2, 7)
        sway = math.sin(frame * 0.11 + index * 0.8) * 1.4
        color = ((67, 128, 67, 255), (95, 148, 70, 255), (119, 156, 77, 255))[index % 3]
        draw.line((x, y, x + sway, y - height), fill=color, width=1)
        if index % 6 == 0:
            draw.point((x + round(sway), y - height - 1), fill=(160, 177, 92, 255))

    flowers = ((38, 143), (57, 158), (82, 146), (112, 162), (275, 153), (296, 143))
    petal_colors = ((255, 226, 156, 255), (230, 139, 139, 255), (243, 203, 126, 255))
    for index, (x, y) in enumerate(flowers):
        sway = round(math.sin(frame * 0.10 + index) * 1.2)
        x += sway
        draw.line((x, y + 3, x, y + 10), fill=(45, 98, 51, 255), width=1)
        color = petal_colors[index % len(petal_colors)]
        for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2)):
            draw.rectangle((x + dx - 1, y + dy - 1, x + dx, y + dy), fill=color)
        draw.point((x, y), fill=(255, 239, 180, 255))


def draw_garden(layer: Image.Image, frame: int, newton_reaction: float) -> None:
    draw_ground(layer, frame)
    draw_tree(layer, frame)
    draw_newton(layer, x=159, ground_y=149, reaction=newton_reaction, frame=frame)
