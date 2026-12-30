#!/usr/bin/env python3
"""Generate the ASCII wormhole GIF and a still preview."""

from pathlib import Path

from src.animation import generate


ROOT = Path(__file__).resolve().parent


if __name__ == "__main__":
    generate(ROOT / "assets" / "the-wormhole.gif", ROOT / "assets" / "preview.png")
    print("Wrote assets/the-wormhole.gif and assets/preview.png")
