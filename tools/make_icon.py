#!/usr/bin/env python3
"""
Draws Night Train's two app icons to BUSY's icon rules: a small steam engine, seen from the side, heading left.

    python3 tools/make_icon.py src/appmeta

Front, 8x8: the engine itself on a clear background, in four materials (a blue body, slate metal, red wheels, the
warm light of its lamp and cab window), each in three tones lit from the top right. Back, 11x11: the same engine in
one gray, #888888, its cab window left open.

Writes icon_front_8x8.png (RGBA) and icon_back_11x11.png (gray with alpha) into the folder, ready to copy into
src/appmeta. Copy the back icon itself: `busy-emulator icon` would turn its #888888 white. Needs Pillow.
"""

import sys
from pathlib import Path

from PIL import Image

CLEAR = (0, 0, 0, 0)
# Each material in three tones: highlight (top and right edges), base, shadow (bottom and left edges).
COLORS = {
    # the engine's blue body: boiler and cab
    "U": (140, 180, 255, 255),
    "N": (58, 98, 200, 255),
    "n": (22, 36, 104, 255),
    # slate metal: the chimney and the cab roof
    "G": (184, 194, 214, 255),
    "g": (112, 122, 146, 255),
    "d": (54, 60, 80, 255),
    # red wheels
    "T": (244, 96, 84, 255),
    "K": (170, 40, 40, 255),
    "k": (90, 16, 22, 255),
    # lamplight: the headlamp and the lit cab window
    "L": (255, 240, 170, 255),
    "Y": (255, 184, 72, 255),
    # the back icon's one gray
    "#": (0x88, 0x88, 0x88, 255),
}

FRONT = (
    ".GG.gGGG",
    ".dg..NLU",
    "UUUUUNYU",
    "YNNNNNNU",
    "nnnnnnnn",
    "..T...T.",
    ".kKT.kKT",
    "..k...k.",
)

BACK = (
    ".###..#####",
    "..#...##..#",
    "..#...##..#",
    "###########",
    "###########",
    "###########",
    "###########",
    "...........",
    ".##.....##.",
    "####...####",
    ".##.....##.",
)


def draw(rows):
    """One mark per pixel; a dot is clear. Every pixel is fully opaque or fully clear."""
    im = Image.new("RGBA", (len(rows[0]), len(rows)), CLEAR)
    for y, row in enumerate(rows):
        for x, mark in enumerate(row):
            if mark != ".":
                im.putpixel((x, y), COLORS[mark])
    return im


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    draw(FRONT).save(out / "icon_front_8x8.png")
    draw(BACK).convert("LA").save(out / "icon_back_11x11.png")


if __name__ == "__main__":
    main()
