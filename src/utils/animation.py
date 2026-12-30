"""Animation timing, easing, and per-frame story state."""

from __future__ import annotations

from dataclasses import dataclass

FPS = 16
FRAME_COUNT = 240
FRAME_DURATION_MS = 60
WIDTH = 320
HEIGHT = 180

GARDEN_END = 43
ZOOM_START = 43
ZOOM_END = 83
FALL_START = 96
IMPACT_FRAME = 133
DIGITAL_START = 157
WELCOME_START = 176
LOOP_START = 230


@dataclass(frozen=True)
class FrameState:
    frame: int
    apple_x: float
    apple_y: float
    apple_angle: float
    apple_split: float
    camera_x: float
    camera_y: float
    zoom: float
    newton_reaction: float
    digital: float
    message_progress: float
    message_alpha: float
    garden_dim: float


def clamp(value: float, low: float = 0.0, high: float = 1.0) -> float:
    return min(high, max(low, value))


def smoothstep(value: float) -> float:
    value = clamp(value)
    return value * value * (3.0 - 2.0 * value)


def ease_out_cubic(value: float) -> float:
    value = clamp(value)
    return 1.0 - (1.0 - value) ** 3


def frame_state(frame: int) -> FrameState:
    apple_start = (252.0, 74.0)
    apple_ground_y = 126.0
    zoom_t = smoothstep((frame - ZOOM_START) / (ZOOM_END - ZOOM_START))
    zoom = 1.0 + 0.78 * zoom_t
    camera_x = 160.0 + (250.0 - 160.0) * zoom_t
    camera_y = 90.0 + (70.0 - 90.0) * zoom_t

    fall_t = clamp((frame - FALL_START) / (IMPACT_FRAME - FALL_START))
    if fall_t < 0.82:
        progress = fall_t * fall_t
    elif fall_t < 0.96:
        progress = 0.82**2 + ((fall_t - 0.82) / 0.14) * (0.9 - 0.82**2)
    else:
        progress = 0.9 + ((fall_t - 0.96) / 0.04) ** 2 * 0.1
    apple_x = apple_start[0] - 3.0 * smoothstep(fall_t)
    apple_y = apple_start[1] + (apple_ground_y - apple_start[1]) * progress
    apple_angle = 210.0 * progress

    if frame >= IMPACT_FRAME:
        apple_y = apple_ground_y
        apple_x -= min(1.5, (frame - IMPACT_FRAME) * 0.15)
        apple_angle = 210.0 + min(12.0, (frame - IMPACT_FRAME) * 1.2)

    if frame < ZOOM_START:
        zoom = 1.0
        camera_x, camera_y = 160.0, 90.0
    elif frame >= FALL_START:
        camera_x = apple_x - 8.0
        camera_y = apple_y - 5.0

    split = smoothstep((frame - IMPACT_FRAME) / 8.0)
    if frame > IMPACT_FRAME + 12:
        split = 1.0
    reaction = smoothstep((frame - IMPACT_FRAME - 1) / 9.0)
    digital = smoothstep((frame - DIGITAL_START) / 16.0)
    message_progress = clamp((frame - WELCOME_START) * 5.0 / 120.0)
    message_alpha = smoothstep((frame - WELCOME_START + 1) / 5.0)
    garden_dim = 1.0 - 0.76 * smoothstep((frame - DIGITAL_START) / 26.0)

    return FrameState(
        frame=frame,
        apple_x=apple_x,
        apple_y=apple_y,
        apple_angle=apple_angle,
        apple_split=split,
        camera_x=camera_x,
        camera_y=camera_y,
        zoom=zoom,
        newton_reaction=reaction,
        digital=digital,
        message_progress=message_progress,
        message_alpha=message_alpha,
        garden_dim=garden_dim,
    )
