#!/usr/bin/env python3
"""Draws specimen.png, the preview image for the README and font directories, from the built fonts.

    python3 source/specimen.py

Needs Pillow (pip install pillow).
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

PKG = Path(__file__).resolve().parents[1]
W, H, PAD = 1260, 1000, 70  # 630 x 500 at 2x
PAPER, INK, MUTED, EMBER = "#ffffff", "#000000", "#6b6b6b", "#e66b2a"


def font(style, size):
    return ImageFont.truetype(str(PKG / f"fonts/ReputeMono-{style}.ttf"), size)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    y = 64
    for text, style, size, colour, gap in (
        ("REPUTE MONO", "Bold", 132, INK, 22),
        ("[ a free monospace font ]", "Medium", 62, EMBER, 46),
        ("ABCDEFGHIJKLMNOPQRSTUVWXYZ", "Regular", 60, INK, 12),
        ("abcdefghijklmnopqrstuvwxyz", "Regular", 60, INK, 12),
        ("0123456789 !?&@#$%*+= ← → ✓ ✕", "Regular", 60, INK, 12),
        ("ÀÉÎÑÖÜÇØÆ àéîñöüçøæß ΑΒΓΔΩ", "Regular", 60, INK, 44),
    ):
        d.text((PAD, y), text, font=font(style, size), fill=colour)
        y += size + gap
    box = font("Medium", 48)
    for line in ("╭─ cut on a grid ────────────────────╮",
                 "│ ▁▂▃▄▅▆▇█ ░▒▓ ⠋⠙⠹⠸   Regular · Bold │",
                 "╰────────────────────────────────────╯"):
        d.text((PAD, y), line, font=box, fill=INK)
        y += round(48 * 1.32)
    y += 30
    d.text((PAD, y), "Open Font License · joinrepute.com/font", font=font("Regular", 34), fill=MUTED)
    img.save(PKG / "specimen.png", optimize=True)
    print(f"specimen.png: {W}x{H}, text ends at y={y + 34}")


if __name__ == "__main__":
    main()
