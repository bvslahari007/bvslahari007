#!/usr/bin/env python3
"""Render the Newton garden welcome animation."""

from pathlib import Path

from src.main import generate


ROOT = Path(__file__).resolve().parent


if __name__ == "__main__":
    gif_path = ROOT / "assets" / "welcome.gif"
    preview_path = ROOT / "assets" / "preview.png"
    storyboard_path = ROOT / "preview" / "storyboard.png"
    generate(gif_path, preview_path, storyboard_path)
    print(f"Wrote {gif_path.relative_to(ROOT)} and {preview_path.relative_to(ROOT)}")
