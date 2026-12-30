"""Stylised Isaac Newton pixel sprite with a small reaction animation."""

from __future__ import annotations

import math

from PIL import Image, ImageDraw


def draw_newton(layer: Image.Image, x: int, ground_y: int, reaction: float, frame: int) -> None:
    draw = ImageDraw.Draw(layer)
    bob = round(math.sin(frame * 0.12) * 1.0)
    x += round(reaction * 2)
    y = ground_y + bob

    # Seated legs, buckled shoes, and the long dark coat.
    draw.polygon(((x - 18, y - 18), (x + 10, y - 20), (x + 21, y - 7),
                  (x + 12, y - 3), (x - 3, y - 11), (x - 16, y - 3),
                  (x - 27, y - 7)), fill=(50, 43, 55))
    draw.polygon(((x - 27, y - 8), (x - 12, y - 14), (x + 3, y - 6),
                  (x + 17, y - 8), (x + 25, y - 3), (x + 17, y + 1),
                  (x - 1, y - 1), (x - 16, y + 1)), fill=(93, 53, 39))
    draw.rectangle((x - 28, y - 4, x - 17, y + 1), fill=(53, 39, 35))
    draw.rectangle((x + 14, y - 4, x + 27, y + 1), fill=(53, 39, 35))

    # Velvet waistcoat and coat tails.
    draw.polygon(((x - 14, y - 41), (x + 11, y - 42), (x + 19, y - 13),
                  (x + 12, y - 8), (x + 1, y - 20), (x - 11, y - 9),
                  (x - 20, y - 14)), fill=(60, 53, 66))
    draw.polygon(((x - 12, y - 39), (x + 8, y - 40), (x + 1, y - 20),
                  (x - 6, y - 20)), fill=(117, 73, 48))
    draw.polygon(((x - 5, y - 42), (x + 3, y - 42), (x + 1, y - 32),
                  (x - 3, y - 33)), fill=(238, 217, 177))
    draw.line(((x - 14, y - 39), (x - 20, y - 17)), fill=(139, 103, 66), width=2)
    draw.line(((x + 10, y - 39), (x + 17, y - 16)), fill=(139, 103, 66), width=2)
    draw.rectangle((x - 2, y - 31, x + 1, y - 29), fill=(227, 179, 92))
    draw.rectangle((x - 2, y - 25, x + 1, y - 23), fill=(227, 179, 92))

    # Shoulder-length powdered wig curls behind a pale, expressive face.
    head_x = x + 2 + round(reaction * 2)
    head_y = y - 49
    wig = (218, 211, 190)
    wig_shadow = (160, 158, 150)
    draw.ellipse((head_x - 12, head_y - 3, head_x + 12, head_y + 23), fill=wig_shadow)
    draw.ellipse((head_x - 10, head_y - 5, head_x + 10, head_y + 18), fill=wig)
    for dx, dy, radius in (
        (-11, 2, 4), (-13, 8, 4), (-11, 15, 4), (-8, 20, 4),
        (9, 1, 4), (12, 7, 4), (11, 14, 4), (8, 20, 4),
        (-5, -5, 4), (1, -7, 4), (6, -5, 4),
    ):
        draw.ellipse(
            (head_x + dx - radius, head_y + dy - radius,
             head_x + dx + radius, head_y + dy + radius),
            fill=wig if (dx + dy) % 2 else (230, 224, 205),
        )
    draw.ellipse((head_x - 7, head_y, head_x + 8, head_y + 18), fill=(225, 176, 137))
    draw.rectangle((head_x + 5, head_y + 7, head_x + 9, head_y + 10), fill=(225, 176, 137))
    eye_x = head_x + 4 + round(reaction * 2)
    draw.rectangle((eye_x, head_y + 5, eye_x + 2, head_y + 7), fill=(53, 43, 37))
    draw.line(((head_x, head_y + 3), (eye_x + 3, head_y + 2 - round(reaction * 2))),
              fill=(124, 83, 61), width=2)
    draw.point((head_x + 9, head_y + 9), fill=(176, 112, 83))
    draw.line(((head_x + 2, head_y + 13), (head_x + 7, head_y + 13)), fill=(132, 82, 71), width=1)

    # Open parchment book; it lowers slightly when Newton notices the fall.
    book_y = y - 22 + round(reaction * 5)
    draw.polygon(((x - 4, book_y + 4), (x + 5, book_y), (x + 17, book_y + 4),
                  (x + 16, book_y + 14), (x + 5, book_y + 11),
                  (x - 3, book_y + 14)), fill=(92, 54, 34))
    draw.polygon(((x - 2, book_y + 4), (x + 5, book_y + 2), (x + 5, book_y + 11),
                  (x - 1, book_y + 12)), fill=(238, 219, 172))
    draw.polygon(((x + 6, book_y + 2), (x + 15, book_y + 5),
                  (x + 14, book_y + 12), (x + 6, book_y + 11)), fill=(248, 231, 193))
    for offset in (0, 3, 6):
        draw.line(((x + 8, book_y + 5 + offset), (x + 13, book_y + 7 + offset)),
                  fill=(164, 133, 92), width=1)
    draw.line(((x - 9, y - 35), (x - 2, book_y + 7)), fill=(225, 176, 137), width=4)
    draw.line(((x + 10, y - 35), (x + 7, book_y + 8)), fill=(225, 176, 137), width=4)
