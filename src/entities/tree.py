"""Pixel-art orchard tree with layered branches and breeze-swaying leaves."""

from __future__ import annotations

import math
import random

from PIL import Image, ImageDraw

CANOPY = (
    (164, 48, 32, 25),
    (187, 34, 33, 27),
    (216, 26, 38, 29),
    (246, 35, 31, 26),
    (270, 49, 30, 23),
    (246, 61, 34, 23),
    (194, 60, 34, 23),
)
LEAF_SHADOW = (31, 78, 45)
LEAF_MID = (45, 111, 53)
LEAF_LIGHT = (74, 145, 61)
LEAF_SUN = (121, 165, 74)
BARK_DARK = (91, 54, 39)
BARK = (123, 75, 46)
BARK_LIGHT = (159, 101, 56)


def draw_tree(layer: Image.Image, frame: int) -> None:
    draw = ImageDraw.Draw(layer)
    breeze = math.sin(frame * 0.07)

    # Heavy, forked trunk and the apple-bearing limb.
    draw.polygon(
        ((207, 151), (235, 151), (229, 112), (235, 84), (226, 59),
         (215, 57), (207, 83), (211, 108)),
        fill=BARK_DARK,
    )
    draw.polygon(
        ((212, 150), (228, 150), (224, 111), (229, 83), (221, 64),
         (217, 68), (214, 91), (218, 115)),
        fill=BARK,
    )
    draw.line(((220, 119), (215, 103), (199, 87), (180, 72), (162, 65)),
              fill=BARK_DARK, width=11)
    draw.line(((221, 93), (232, 76), (247, 58), (261, 49)),
              fill=BARK_DARK, width=10)
    draw.line(((217, 103), (237, 91), (255, 79), (271, 73)),
              fill=BARK_DARK, width=8)
    draw.line(((219, 117), (201, 107), (183, 99), (166, 97)),
              fill=BARK_DARK, width=8)
    draw.line(((220, 119), (215, 103), (199, 87), (180, 72), (162, 65)),
              fill=BARK, width=6)
    draw.line(((221, 93), (232, 76), (247, 58), (261, 49)),
              fill=BARK, width=5)
    draw.line(((214, 139), (217, 116), (215, 94)), fill=BARK_LIGHT, width=2)
    draw.line(((225, 135), (222, 112), (225, 91)), fill=(79, 48, 37), width=2)
    draw.line(((220, 76), (230, 63), (244, 53), (257, 48)),
              fill=BARK_LIGHT, width=2)
    draw.line(((218, 91), (201, 77), (185, 69)), fill=BARK_LIGHT, width=2)

    rng = random.Random(148)
    for cluster_index, (cx, cy, rx, ry) in enumerate(CANOPY):
        sway = round(breeze * (1.0 + cluster_index % 2))
        x, y = cx + sway, cy + round(math.sin(frame * 0.05 + cluster_index) * 0.6)
        shade = LEAF_MID if cluster_index % 3 else LEAF_SHADOW
        draw.ellipse((x - rx, y - ry, x + rx, y + ry), fill=shade)
        draw.ellipse((x - rx + 4, y - ry + 3, x + rx - 4, y + ry - 5),
                     fill=LEAF_LIGHT if cluster_index in (0, 2, 4) else LEAF_MID)

        for _ in range(68):
            lx = rng.uniform(-rx + 3, rx - 3)
            ly = rng.uniform(-ry + 3, ry - 3)
            if (lx / rx) ** 2 + (ly / ry) ** 2 > 0.84:
                continue
            px, py = round(x + lx), round(y + ly)
            choice = rng.random()
            if choice < 0.12:
                color = LEAF_SUN
            elif choice < 0.52:
                color = LEAF_LIGHT
            elif choice < 0.88:
                color = LEAF_MID
            else:
                color = LEAF_SHADOW
            leaf_width = 2 if rng.random() < 0.7 else 3
            draw.rectangle((px, py, px + leaf_width, py + 1), fill=color)

    # Individual backlit leaves break the silhouette against the evening sky.
    for index in range(15):
        x = 172 + (index * 29) % 86 + round(breeze * (index % 3))
        y = 19 + (index * 17) % 47
        draw.rectangle((x, y, x + 2, y + 1), fill=LEAF_SUN if index % 3 else LEAF_LIGHT)
