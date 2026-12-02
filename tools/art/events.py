"""The things that happen: the tunnel, the sign with a land's name, the steam, the other train and the shooting star."""

import math
import random

from PIL import Image

from .draw import W, H, CLEAR, Strip


def tunnel():
    """
    A tunnel, played once over everything: its mouth comes in from the right, the wall runs by with a lamp now
    and then, and it opens again. While the wall covers the display, the app changes the land behind it.
    Returns the frames and the frames between which the display is covered.
    """
    stone, wall, mortar, cable = (40, 38, 48), (8, 7, 10), (13, 12, 16), (18, 17, 22)
    lamp, halo = (230, 150, 60), (70, 40, 18)
    # The wall is a little longer than the display, so it covers it fully for about two thirds of a second, and
    # it runs by at 3 pixels a frame: the whole tunnel takes three and a half seconds.
    length, step = 112, 3
    s = Strip(W + 4 + length + 4 + W)
    x0 = W
    for x in range(x0, x0 + 4 + length + 4):
        s.bar(x, 0, H - 1, wall)
    for end in (x0, x0 + 4 + length):
        s.box(end, 0, end + 3, H - 1, stone)
        for y in (3, 7, 11):
            s.dot(end + 1, y, wall).dot(end + 2, y + 2, wall)
    for x in range(x0 + 4, x0 + 4 + length):
        k = x - x0
        for y in (2, 6, 10, 14):
            if (k + y * 3) % 8 < 5:
                s.dot(x, y, mortar)
        s.dot(x, 4, cable)
    for k in range(24, length - 12, 48):
        x = x0 + 4 + k
        s.box(x - 1, 4, x + 2, 6, halo).dot(x, 5, lamp).dot(x + 1, 5, lamp)
    frames = []
    for offset in range(0, s.length - W + 1, step):
        frames.append(s.im.crop((offset, 0, offset + W, H)))
    # The display is all wall while the crop lies inside it: offsets from W to 4 + length + 4.
    covered = (-(-W // step), (4 + length + 4) // step)
    return frames, covered


LETTERS = {
    "A": ".X.|X.X|XXX|X.X|X.X", "C": ".XX|X..|X..|X..|.XX", "D": "XX.|X.X|X.X|X.X|XX.",
    "E": "XXX|X..|XX.|X..|XXX", "H": "X.X|X.X|XXX|X.X|X.X", "I": "X|X|X|X|X", "L": "X..|X..|X..|X..|XXX",
    "N": "X..X|XX.X|X.XX|X..X|X..X", "O": ".X.|X.X|X.X|X.X|.X.", "P": "XX.|X.X|XX.|X..|X..",
    "S": ".XX|X..|.X.|..X|XX.", "T": "XXX|.X.|.X.|.X.|.X.", "W": "X...X|X...X|X.X.X|XX.XX|X...X",
    "R": "XX.|X.X|XX.|X.X|X.X", "V": "X.X|X.X|X.X|X.X|.X.", "G": ".XX|X..|X.X|X.X|.XX", "K": "X.X|X.X|XX.|X.X|X.X",
    "M": "X...X|XX.XX|X.X.X|X...X|X...X", "U": "X.X|X.X|X.X|X.X|XXX", "Y": "X.X|X.X|.X.|.X.|.X.",
    "B": "XX.|X.X|XX.|X.X|XX.", "F": "XXX|X..|XX.|X..|X..", " ": "..|..|..|..|..",
}


def lettering(text):
    """The text in the sign's own letters, five pixels high: a list of rows of booleans."""
    rows = [[] for _ in range(5)]
    for n, letter in enumerate(text.upper()):
        glyph = LETTERS[letter].split("|")
        for y in range(5):
            rows[y] += [c == "X" for c in glyph[y]] + ([False] if n < len(text) - 1 else [])
    return rows


def sign(text):
    """The name of a land on a sign board that rises at the foot of the display, stands and sinks again. Played once."""
    rows = lettering(text)
    width = len(rows[0]) + 6
    x0 = (W - width) // 2
    board, edge, ink, post = (6, 9, 20), (52, 62, 96), (255, 220, 160), (30, 36, 56)
    plate = Strip(W, 11)
    plate.box(x0, 0, x0 + width - 1, 8, board)
    for x in range(x0, x0 + width):
        plate.dot(x, 0, edge).dot(x, 8, edge)
    for y in range(0, 9):
        plate.dot(x0, y, edge).dot(x0 + width - 1, y, edge)
    for y, row in enumerate(rows):
        for x, on in enumerate(row):
            if on:
                plate.dot(x0 + 3 + x, 2 + y, ink)
    for x in (x0 + 4, x0 + width - 5):
        plate.bar(x, 9, 10, post)
    frames = []
    rise = [10, 8, 6, 4, 3, 2, 1, 0]
    for down in rise + [0] * 40 + rise[::-1]:
        im = Image.new("RGBA", (W, H), CLEAR)
        im.paste(plate.im, (0, H - 11 + down + 1))
        frames.append(im)
    frames.append(Image.new("RGBA", (W, H), CLEAR))
    return frames


def steam():
    """The whistle: a cloud of steam from the engine ahead blows back past the window. Played once."""
    rnd = random.Random(5)
    puffs = [(rnd.uniform(0, 30), rnd.uniform(1.5, 6.5), rnd.uniform(2.2, 4.2), rnd.uniform(2.6, 3.8)) for _ in range(9)]
    soft, core = (58, 64, 84), (104, 112, 136)
    frames = []
    for t in range(56):
        im = Image.new("RGBA", (W, H), CLEAR)
        for x0, y0, r0, v in puffs:
            cx = W + 6 + x0 - v * t
            cy = y0 - t * 0.03
            r = r0 * (1 - t / 80)
            for y in range(H):
                for x in range(W):
                    d = math.hypot((x - cx) * 0.7, y - cy)
                    if d <= r:
                        thin = (x + y + t // 2) % 2 == 0 and t > 28
                        if d <= r * 0.5 and not thin:
                            im.putpixel((x, y), core + (255,))
                        elif not thin or d <= r * 0.5:
                            im.putpixel((x, y), soft + (255,))
        frames.append(im)
    frames.append(Image.new("RGBA", (W, H), CLEAR))
    return frames


def other_train():
    """A train on the next track, going the other way: a dark body and a row of lit windows, gone in two seconds. Played once."""
    body, roof, glass, lamp = (10, 12, 18), (22, 26, 36), (168, 122, 56), (230, 220, 190)
    cars, car = 5, 46
    s = Strip(W + cars * car + 6 + W)
    for n in range(cars):
        x0 = W + n * car
        s.box(x0, 5, x0 + car - 3, 13, body)
        s.box(x0, 4, x0 + car - 3, 4, roof)
        for k in range(5):
            s.box(x0 + 4 + k * 8, 7, x0 + 8 + k * 8, 9, glass)
    # Its lamp leads: the train comes in from the right, against the way this one runs.
    s.dot(W - 2, 11, lamp)
    frames = []
    for offset in range(0, s.length - W + 1, 6):
        frames.append(s.im.crop((offset, 0, offset + W, H)))
    frames.append(Image.new("RGBA", (W, H), CLEAR))
    return frames


def shooting_star():
    """A shooting star, high up: drawn behind the mountains. Played once."""
    frames = []
    head, tail = (240, 240, 255), (110, 120, 170)
    for t in range(14):
        im = Image.new("RGBA", (W, H), CLEAR)
        x, y = 16 + t * 3, 1 + t // 3
        if t < 11:
            im.putpixel((x, y), head + (255,))
            for k in (1, 2, 3):
                if t - k >= 0:
                    im.putpixel((x - k * 2, y - (k + 1) // 3), tail + (255,))
        frames.append(im)
    frames.append(Image.new("RGBA", (W, H), CLEAR))
    return frames
