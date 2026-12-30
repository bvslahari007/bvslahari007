"""Render a fixed character grid as a cinematic, colored ASCII frame."""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from .particles import star_positions
from .spacecraft import draw_spacecraft

GRID_WIDTH = 120
GRID_HEIGHT = 48
CELL_WIDTH = 8
CELL_HEIGHT = 12
IMAGE_SIZE = (GRID_WIDTH * CELL_WIDTH, GRID_HEIGHT * CELL_HEIGHT)
PALETTE = " .,:;!+*#%@0O8&"
FONT_PATHS = (
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    "/usr/share/fonts/truetype/liberation2/LiberationMono-Regular.ttf",
)


def _font(size: int = 10) -> ImageFont.FreeTypeFont:
    for path in FONT_PATHS:
        if Path(path).exists():
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


def _glyphs(values: np.ndarray) -> np.ndarray:
    indices = np.clip((values * (len(PALETTE) - 1)).astype(np.int16), 0, len(PALETTE) - 1)
    return np.asarray(list(PALETTE), dtype="<U1")[indices]


def _blend(a: np.ndarray, b: np.ndarray, amount: float) -> np.ndarray:
    return a * (1.0 - amount) + b * amount


def render_frame(frame: int, frame_count: int) -> Image.Image:
    """Create one frame from deterministic scene parameters."""
    progress = frame / frame_count
    t = frame / max(1, frame_count - 1)
    x = (np.arange(GRID_WIDTH, dtype=np.float32) + 0.5) / GRID_WIDTH
    y = (np.arange(GRID_HEIGHT, dtype=np.float32) + 0.5) / GRID_HEIGHT
    xx, yy = np.meshgrid(x, y)
    aspect = GRID_WIDTH / GRID_HEIGHT
    time = 2.0 * math.pi * t

    # Scene choreography: void, lens formation, approach, transit, emergence, title.
    formation = np.clip((progress - 0.105) / 0.17, 0.0, 1.0)
    approach = np.clip((progress - 0.285) / 0.15, 0.0, 1.0)
    entry = np.clip((progress - 0.425) / 0.105, 0.0, 1.0)
    journey = np.clip((progress - 0.50) / 0.255, 0.0, 1.0)
    emergence = np.clip((progress - 0.72) / 0.14, 0.0, 1.0)
    title = np.clip((progress - 0.84) / 0.065, 0.0, 1.0)
    loop_fade = np.clip((progress - 0.955) / 0.045, 0.0, 1.0)

    center_x = 0.5 + 0.018 * math.sin(time * 0.61)
    center_y = 0.5 + 0.014 * math.cos(time * 0.43)
    lens_strength = formation * (1.0 - emergence) * (1.0 - loop_fade)

    luminance = np.zeros((GRID_HEIGHT, GRID_WIDTH), dtype=np.float32)
    color = np.zeros((GRID_HEIGHT, GRID_WIDTH, 3), dtype=np.float32)
    color[:] = (87, 133, 184)

    # A lens-shaped ring is built from nested elliptical accretion arcs.
    rx = 0.255 + 0.045 * approach
    ry = 0.315 + 0.035 * approach
    dx = (xx - center_x) / rx
    dy = (yy - center_y) / ry
    radius = np.sqrt(dx * dx + dy * dy) + 1e-6
    angle = np.arctan2(dy, dx)
    swirl = np.sin(angle * 5.0 + time * 1.35 + radius * 7.0)
    warped_radius = radius + 0.025 * swirl + 0.012 * np.sin(angle * 11.0 - time)
    ring_distance = np.abs(warped_radius - 1.0)
    ring = np.exp(-ring_distance * 24.0) * (0.70 + 0.30 * np.cos(angle * 8.0 + time))
    inner_arcs = np.exp(-np.abs(warped_radius - 0.87) * 34.0) * 0.37
    outer_arcs = np.exp(-np.abs(warped_radius - 1.14) * 28.0) * 0.46
    ring_energy = np.clip((ring + inner_arcs + outer_arcs) * lens_strength, 0.0, 1.0)
    lens_halo = np.exp(-((radius - 1.0) / 0.48) ** 2) * lens_strength * 0.12
    luminance = np.maximum(luminance, ring_energy * 0.92 + lens_halo)
    ring_color = np.empty_like(color)
    ring_color[:] = (106, 216, 255)
    hot = (np.cos(angle * 7.0 + time) > 0.48)
    ring_color[hot] = (255, 189, 112)
    color = _blend(color, ring_color, np.clip(ring_energy, 0.0, 0.88)[..., None])

    # Curved gravitational filaments curl around the accretion ring.
    filament_phase = np.sin(angle * 9.0 + warped_radius * 18.0 - time * 1.8)
    filaments = np.exp(-((filament_phase - 0.30) / 0.20) ** 2)
    filaments *= np.exp(-((radius - 1.04) / 0.32) ** 2) * formation * (1.0 - entry)
    luminance = np.maximum(luminance, filaments * 0.5)

    # A wide, rotating tunnel takes over during entry and the journey.
    tunnel = np.clip(entry * (1.0 - 0.82 * emergence), 0.0, 1.0)
    tunnel_center_x = 0.5 + 0.055 * math.sin(time * 1.7) * tunnel
    tunnel_center_y = 0.5 + 0.045 * math.cos(time * 1.2) * tunnel
    tx = (xx - tunnel_center_x) * aspect
    ty = yy - tunnel_center_y
    tr = np.sqrt(tx * tx + ty * ty) + 1e-5
    theta = np.arctan2(ty, tx)
    twist = theta + 0.72 * np.log(tr + 0.12) + time * 2.4
    band = np.sin(np.log(tr + 0.035) * 21.0 - theta * 2.6 + time * 2.2)
    spokes = np.sin(twist * 7.0 + np.cos(theta * 3.0 - time) * 0.8)
    tunnel_texture = (0.48 + 0.32 * band + 0.20 * spokes)
    tunnel_edge = np.clip((tr - 0.045) * 4.2, 0.0, 1.0)
    tunnel_value = np.clip(tunnel_texture, 0.0, 1.0) * tunnel_edge * tunnel
    # Light is strongest on the outer folds; the vanishing point stays readable.
    tunnel_value *= 0.35 + 0.65 * np.clip(tr / 0.48, 0.0, 1.0)
    luminance = np.maximum(luminance * (1.0 - tunnel), tunnel_value * 0.86)
    tunnel_color = np.empty_like(color)
    hue = 0.5 + 0.5 * np.sin(theta * 2.0 + np.log(tr + 0.05) * 3.0 - time)
    tunnel_color[..., 0] = 83 + 130 * hue
    tunnel_color[..., 1] = 105 + 105 * (1.0 - hue)
    tunnel_color[..., 2] = 204 + 48 * hue
    color = _blend(color, tunnel_color, tunnel_value[..., None] * 0.9)

    # A new, brighter starfield opens behind the departing tunnel.
    starfield_reveal = np.clip(emergence * 1.25, 0.0, 1.0)
    luminance = np.maximum(luminance, starfield_reveal * 0.035)
    color = _blend(color, np.full_like(color, (108, 158, 210)), starfield_reveal * 0.18)

    # Stars use deterministic, loop-closed trajectories and bend near the lens.
    star_speed = 1.0 + 4.0 * approach + 2.0 * tunnel
    star_x, star_y, star_brightness = star_positions(
        frame, frame_count, GRID_WIDTH, GRID_HEIGHT, star_speed, lens_strength
    )
    star_alpha = (0.38 + star_brightness * 0.62) * (0.44 + 0.56 * starfield_reveal)
    star_alpha *= 1.0 - 0.80 * tunnel
    star_alpha *= 1.0 - loop_fade
    streak_length = min(6, max(0, round((star_speed - 1.4) * 1.1)))
    for index, (sx, sy) in enumerate(zip(star_x, star_y)):
        col = min(GRID_WIDTH - 1, int(sx * GRID_WIDTH))
        row = min(GRID_HEIGHT - 1, int(sy * GRID_HEIGHT))
        luminance[row, col] = max(luminance[row, col], star_alpha[index])
        color[row, col] = (150, 206, 255) if star_brightness[index] > 0.67 else (119, 165, 215)
        if streak_length and star_alpha[index] > 0.25:
            dx = (sx - center_x) * aspect
            dy = sy - center_y
            angle = math.atan2(dy, dx)
            for step in range(1, streak_length + 1):
                trail_x = sx + math.cos(angle) * step * 0.006
                trail_y = sy + math.sin(angle) * step * 0.006
                trail_col = int(trail_x * GRID_WIDTH)
                trail_row = int(trail_y * GRID_HEIGHT)
                if 0 <= trail_col < GRID_WIDTH and 0 <= trail_row < GRID_HEIGHT:
                    luminance[trail_row, trail_col] = max(
                        luminance[trail_row, trail_col],
                        star_alpha[index] * (1.0 - step / (streak_length + 1)) * 0.72,
                    )
                    color[trail_row, trail_col] = (85, 156, 220)

    # Stable ASCII gradients encode glow, texture and moving matter.
    glyph_grid = _glyphs(np.clip(luminance, 0.0, 1.0))
    palette_colors = np.clip(color, 0, 255).astype(np.uint8)
    image = Image.new("RGB", IMAGE_SIZE, (2, 5, 13))
    draw = ImageDraw.Draw(image)
    font = _font(10)
    for row in range(GRID_HEIGHT):
        for col in range(GRID_WIDTH):
            glyph = glyph_grid[row, col]
            if glyph == " ":
                continue
            rgb = tuple(int(channel) for channel in palette_colors[row, col])
            draw.text((col * CELL_WIDTH, row * CELL_HEIGHT), str(glyph), font=font, fill=rgb)

    # Approach and exit share one silhouette, scaled continuously at the lens.
    if approach > 0.0 and entry < 0.40:
        craft_x = 0.78 - 0.30 * approach
        craft_y = 0.50 + 0.02 * math.sin(time * 2.0)
        craft_scale = 0.72 + 0.62 * approach
        draw_spacecraft(image, draw, font, CELL_WIDTH, CELL_HEIGHT, craft_x, craft_y, craft_scale)
    elif emergence > 0.18 and emergence < 0.94:
        exit_progress = (emergence - 0.18) / 0.76
        craft_x = 0.47 + 0.35 * exit_progress
        craft_y = 0.50 + 0.025 * math.sin(time * 3.0)
        draw_spacecraft(
            image, draw, font, CELL_WIDTH, CELL_HEIGHT, craft_x, craft_y,
            0.85 + 0.35 * exit_progress, 1.0 - title
        )

    # The closing title resolves over the destination starfield.
    if title > 0.0 and loop_fade < 0.85:
        title_alpha = min(title, (1.0 - loop_fade) * 1.8)
        overlay = Image.new("RGB", IMAGE_SIZE, (3, 7, 18))
        overlay_draw = ImageDraw.Draw(overlay)
        headline = "BEYOND THE HORIZON"
        title_font = _font(34)
        box = overlay_draw.textbbox((0, 0), headline, font=title_font)
        headline_width = box[2] - box[0]
        px = (IMAGE_SIZE[0] - headline_width) // 2
        py = IMAGE_SIZE[1] // 2 - 16
        overlay_draw.text((px + 2, py + 2), headline, font=title_font, fill=(17, 38, 62))
        overlay_draw.text((px, py), headline, font=title_font, fill=(225, 245, 255))
        image = Image.blend(image, overlay, max(0.0, min(0.96, title_alpha)))

    return image
