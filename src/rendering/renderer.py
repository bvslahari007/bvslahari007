"""Composites garden, characters, camera, impact, and welcome typography."""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageFont

from src.entities.apple import draw_apple
from src.rendering.camera import composite_camera
from src.rendering.lighting import apple_rim_light, dim_scene
from src.scenes.garden import draw_background, draw_garden
from src.scenes.impact import draw_impact_and_digital
from src.scenes.welcome import draw_welcome
from src.utils.animation import HEIGHT, WIDTH, IMPACT_FRAME, FrameState

FONT_PATHS = (
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    "/usr/share/fonts/truetype/liberation2/LiberationMono-Regular.ttf",
)


def _font(size: int = 7) -> ImageFont.FreeTypeFont:
    for path in FONT_PATHS:
        if Path(path).exists():
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


def render_frame(state: FrameState) -> Image.Image:
    background = draw_background(state.frame)
    foreground = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    draw_garden(foreground, state.frame, state.newton_reaction)

    apple_layer = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    impact_strength = max(0.0, min(1.0, (state.frame - IMPACT_FRAME) / 4.0))
    apple_rim_light(apple_layer, (state.apple_x, state.apple_y), impact_strength)
    draw_apple(
        apple_layer,
        (state.apple_x, state.apple_y),
        angle=state.apple_angle,
        split=state.apple_split,
    )
    foreground = Image.alpha_composite(foreground, apple_layer)

    particles = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    draw_impact_and_digital(
        particles,
        state.frame,
        state.apple_x,
        state.apple_y,
        state.digital,
        _font(),
    )
    foreground = Image.alpha_composite(foreground, particles)

    scene = composite_camera(
        background,
        foreground,
        state.camera_x,
        state.camera_y,
        state.zoom,
    )
    scene = dim_scene(scene, (1.0 - state.garden_dim) * 0.82)

    welcome = draw_welcome(state.message_progress, state.message_alpha, state.frame)
    scene = Image.alpha_composite(scene.convert("RGBA"), welcome).convert("RGB")
    return scene
