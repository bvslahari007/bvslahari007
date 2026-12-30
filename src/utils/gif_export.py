"""Palette-stable, compact GIF export for GitHub README playback."""

from __future__ import annotations

from pathlib import Path

from PIL import Image

PALETTE_SIZE = 256
OUTPUT_SCALE = 3
RESERVED_COLORS = (
    (255, 224, 158),
    (255, 240, 206),
    (168, 232, 187),
    (216, 229, 210),
    (205, 43, 48),
    (246, 183, 69),
    (69, 157, 57),
    (255, 218, 133),
    (24, 44, 54),
    (10, 17, 27),
)


def save_looping_gif(frames: list[Image.Image], output: Path, duration_ms: int) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    sample_size = (160, 90)
    swatch_height = 12
    row_height = sample_size[1] + swatch_height
    samples = Image.new("RGB", (sample_size[0], row_height * len(frames)))

    for index, frame in enumerate(frames):
        y = index * row_height
        thumb = frame.resize(sample_size, Image.Resampling.NEAREST)
        samples.paste(thumb, (0, y))
        swatches = [
            RESERVED_COLORS[position % len(RESERVED_COLORS)]
            for position in range(sample_size[0] * swatch_height)
        ]
        stripe = Image.new("RGB", (sample_size[0], swatch_height))
        stripe.putdata(swatches)
        samples.paste(stripe, (0, y + sample_size[1]))

    palette = samples.quantize(colors=PALETTE_SIZE, method=Image.Quantize.MEDIANCUT)
    encoded: list[Image.Image] = []
    for frame in frames:
        large = frame.resize(
            (frame.width * OUTPUT_SCALE, frame.height * OUTPUT_SCALE),
            Image.Resampling.NEAREST,
        )
        encoded.append(large.quantize(palette=palette, dither=Image.Dither.NONE))

    encoded[0].save(
        output,
        save_all=True,
        append_images=encoded[1:],
        duration=duration_ms,
        loop=0,
        optimize=True,
        disposal=2,
    )
