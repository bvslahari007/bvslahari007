"""End-to-end frame generation, preview creation, and looping GIF export."""

from __future__ import annotations

from pathlib import Path

from PIL import Image

from src.rendering.renderer import render_frame
from src.rendering.transitions import crossfade
from src.utils.animation import (
    FRAME_COUNT,
    FRAME_DURATION_MS,
    LOOP_START,
    frame_state,
)
from src.utils.gif_export import OUTPUT_SCALE, save_looping_gif


def generate(gif_path: Path, preview_path: Path, storyboard_path: Path) -> None:
    frames: list[Image.Image] = []
    for frame_number in range(FRAME_COUNT):
        state = frame_state(frame_number)
        frames.append(render_frame(state))

    opening = frames[0].copy()
    loop_frames = FRAME_COUNT - LOOP_START
    for frame_number in range(LOOP_START, FRAME_COUNT):
        blend = (frame_number - LOOP_START) / (loop_frames - 1)
        frames[frame_number] = crossfade(frames[frame_number], opening, blend)
    frames[-1] = opening.copy()

    final_size = (frames[-1].width * OUTPUT_SCALE, frames[-1].height * OUTPUT_SCALE)
    preview = frames[215].resize(final_size, Image.Resampling.NEAREST)
    preview_path.parent.mkdir(parents=True, exist_ok=True)
    preview.save(preview_path, optimize=True)

    storyboard_path.parent.mkdir(parents=True, exist_ok=True)
    moments = (16, 70, 111, 142, 166, 218)
    tile_size = (frames[0].width, frames[0].height)
    storyboard = Image.new("RGB", (tile_size[0] * 3, tile_size[1] * 2), (14, 24, 31))
    for index, frame_number in enumerate(moments):
        tile = frames[frame_number]
        storyboard.paste(tile, ((index % 3) * tile_size[0], (index // 3) * tile_size[1]))
    storyboard.resize(
        (storyboard.width * 2, storyboard.height * 2),
        Image.Resampling.NEAREST,
    ).save(storyboard_path, optimize=True)

    save_looping_gif(frames, gif_path, FRAME_DURATION_MS)
