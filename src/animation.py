"""Frame sequencing and optimized GIF output."""

from __future__ import annotations

from pathlib import Path

from PIL import Image

from .renderer import render_frame

FRAME_COUNT = 216
FRAME_DURATION_MS = 80


def generate(output: Path, preview: Path) -> None:
    """Render the complete loop and a representative ASCII tunnel preview."""
    output.parent.mkdir(parents=True, exist_ok=True)
    preview.parent.mkdir(parents=True, exist_ok=True)
    frames = [render_frame(index, FRAME_COUNT) for index in range(FRAME_COUNT)]

    # Fade the final title back to the exact opening composition.
    frames[-1] = frames[0].copy()
    frames[-2] = Image.blend(frames[-2], frames[0], 0.55)
    frames[-3] = Image.blend(frames[-3], frames[0], 0.22)

    frames[127].save(preview, format="PNG", optimize=True)
    sample_size = (160, 96)
    highlight_height = 48
    palette_row_height = sample_size[1] + highlight_height
    palette_samples = Image.new("RGB", (sample_size[0], palette_row_height * FRAME_COUNT))
    for index, frame in enumerate(frames):
        thumbnail = frame.resize(sample_size)
        row_y = index * palette_row_height
        palette_samples.paste(thumbnail, (0, row_y))
        bright = [rgb for rgb in thumbnail.getdata() if max(rgb) > 45]
        stripe_size = sample_size[0] * highlight_height
        swatches = [
            bright[index * len(bright) // stripe_size]
            for index in range(stripe_size)
        ] if bright else []
        if swatches:
            stripe = Image.new("RGB", (sample_size[0], highlight_height))
            stripe.putdata(swatches)
            palette_samples.paste(stripe, (0, row_y + sample_size[1]))
    palette = palette_samples.quantize(colors=256, method=Image.Quantize.MEDIANCUT)
    quantized = [
        frame.quantize(palette=palette, dither=Image.Dither.NONE)
        for frame in frames
    ]
    quantized[0].save(
        output,
        save_all=True,
        append_images=quantized[1:],
        duration=FRAME_DURATION_MS,
        loop=0,
        optimize=True,
        disposal=1,
    )
