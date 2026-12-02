"""Land: Snow Pass."""

import math
import random

from ..draw import W, WARM, WARM_DIM, LAMP, Strip, curve, peaks, massif, snowcap, house, put, pine, sky, stars, clear_of_clock, sky_frames, track
from ..layers import Layer


def snow_pass():
    rock, white = (24, 30, 68), (132, 148, 192)
    slope, slope_rim = (50, 62, 102), (128, 142, 186)
    fir, near_c = (7, 20, 22), (3, 8, 9)
    snow = (150, 166, 204)
    bank, rail, tie = (56, 68, 108), (24, 28, 38), (20, 26, 44)

    base = sky((2, 4, 14), (8, 14, 40))
    star_list = clear_of_clock(stars(random.Random(51), 17, rows=(0, 8)), "right")

    def aurora(im, t):
        # The northern lights: a curtain that sways over twenty seconds, brighter where its folds turn.
        turn = 2 * math.pi * (t // 4 * 4) / 500
        for x in range(6, 56):
            y = 3.2 + 1.6 * math.sin(x / 8.0 + turn) + 0.8 * math.sin(x / 3.5 - 2 * turn)
            strength = 0.5 + 0.5 * math.sin(x / 5.0 + 3 * turn)
            strength *= min(1.0, (x - 6) / 8, (56 - x) / 8)
            if strength < 0.25:
                continue
            for k in range(3):
                yy = round(y) + k
                if 0 <= yy < 9:
                    fade = strength * (1.0, 0.6, 0.3)[k]
                    old = im.getpixel((x, yy))
                    if old[0] > 60:
                        continue  # a star shines through
                    im.putpixel((x, yy), (round(old[0] + 16 * fade), round(old[1] + 110 * fade), round(old[2] + 62 * fade), 255))

    heaven = sky_frames(base, star_list, frames=500, seed=51, extra=aurora)

    # Far: the great peaks, white from the shoulders up.
    far = Layer("far", Strip(W).land([11] * W, rock))
    for seed, (n, specs) in enumerate(((150, massif(150, 601, 1, 7)), (174, massif(174, 602, 1, 6)), (132, massif(132, 603, 2, 7)))):
        s = Strip(n)
        tops = peaks(n, 11, specs, 600 + seed)
        s.land(tops, rock)
        snowcap(s, tops, 8, white, deep=4)
        if seed == 1:
            # A mountain refuge: one warm light, high up where the snow begins.
            x = next(x for x in range(30, n - 10) if tops[x] == 8)
            s.dot(x, 9, WARM_DIM)
        far.add(s)

    # Mid: slopes under snow, firs dark against them, a chalet with a warm window, a frozen lake.
    mid = Layer("mid", Strip(W).land([12] * W, slope, slope_rim))

    def slopes(n, points, trees):
        s = Strip(n)
        tops = curve(points)
        s.land(tops, slope, slope_rim)
        for x in trees:
            pine(s, x, tops[x] - 1, 3 if x % 2 else 4, fir, None, slope_rim)
        return s, tops

    s, tops = slopes(180, [(0, 12), (10, 12), (44, 8), (80, 11), (120, 7), (160, 11), (180, 12)], (30, 36, 52, 58, 61, 104, 110, 128, 133, 139))
    mid.add(s)
    s, tops = slopes(204, [(0, 12), (12, 12), (50, 9), (100, 10), (150, 8), (190, 12), (204, 12)], (40, 46, 130, 137, 160, 166))
    x = 92
    ground = tops[x + 4]
    s.erase(x - 2, 0, x + 10, ground - 1).land([ground] * 13, slope, slope_rim, x0=x - 2)
    house(s, x, ground - 1, 9, 3, (30, 22, 20), white, ((2, 1, WARM), (6, 1, WARM)))
    s.bar(x + 7, ground - 7, ground - 5, (30, 22, 20))
    mid.add(s)
    s, tops = slopes(168, [(0, 12), (20, 12), (40, 10), (60, 12), (120, 12), (146, 9), (168, 12)], (34, 40, 44, 136, 142, 150))
    ice = (74, 90, 138)
    for x in range(62, 119):
        s.bar(x, 12, 13, ice)
        if (x * 3) % 11 < 2:
            s.dot(x, 12, slope_rim)

    def skaters(im, offset, tick):
        # Two skaters on the frozen lake, gliding back and forth, one faster than the other.
        for speed, phase, coat in ((90.0, 0.0, (150, 40, 40)), (130.0, 2.0, (40, 60, 140))):
            f = 0.5 + 0.5 * math.sin(tick / speed + phase)
            x = round(66 + f * 48) - offset
            put(im, x, 11, coat)
            put(im, x, 10, (210, 190, 170))
            put(im, x - 1 if math.cos(tick / speed + phase) > 0 else x + 1, 11, (20, 22, 34))

    mid.add(s, skaters)
    s, tops = slopes(150, [(0, 12), (10, 12), (50, 7), (90, 10), (124, 9), (140, 12), (150, 12)], (40, 44, 49, 56, 100, 106, 118))
    # A chair lift up the slope: three pylons, a cable between them, and chairs riding up it.
    steel = (20, 24, 40)
    pylons = [(x, tops[x] - 6) for x in (62, 84, 112)]
    for x, top in pylons:
        s.bar(x, top, tops[x] - 1, steel).dot(x - 1, top, steel).dot(x + 1, top, steel)

    def cable_y(x):
        for (xa, ya), (xb, yb) in zip(pylons, pylons[1:]):
            if xa <= x <= xb:
                return ya + (yb - ya) * (x - xa) / (xb - xa)
        return None

    for x in range(pylons[0][0], pylons[-1][0] + 1):
        s.dot(x, round(cable_y(x)), (34, 38, 58))
    span = pylons[-1][0] - pylons[0][0]

    def lift(im, offset, tick):
        for k in range(0, span, 9):
            cx = pylons[0][0] + (k + tick * 0.05) % span
            cy = cable_y(cx)
            x = round(cx) - offset
            put(im, x, round(cy) + 1, steel)
            put(im, x, round(cy) + 2, (60, 30, 30))

    mid.add(s, lift)

    # Near: firs heavy with snow, drifts, a snow fence, marker poles, a snowman.
    near_j = Strip(W)
    track(near_j, bank, rail, tie)
    near = Layer("near", near_j)

    def drift(s, x, w):
        for i in range(w):
            if round(1.6 * math.sin(i / (w - 1) * math.pi)) >= 1:
                s.dot(x + i, 13, snow)
            if round(1.6 * math.sin(i / (w - 1) * math.pi)) >= 2:
                s.dot(x + i, 12, snow)

    def white_firs(n, spots, drifts=()):
        s = Strip(n)
        track(s, bank, rail, tie)
        for x, w in drifts:
            drift(s, x, w)
        for x, h in spots:
            pine(s, x, 13, h, near_c, None, snow)
        return s

    near.add(white_firs(150, [(16, 9), (27, 12), (38, 7), (70, 11), (82, 8), (116, 12), (128, 9)], [(48, 12), (94, 14)]))
    # A fox in the snow, stopped to look at the train, its brush low behind it.
    s = white_firs(120, [(24, 6), (60, 12), (72, 10), (100, 7)], [(34, 16)])
    s.art("""
o.o.....
ooo.....
Woooooo.
.oooooooW
.d..d..
""", 40, 13, {"o": (180, 84, 36), "W": (220, 220, 214), "d": (30, 16, 10)})
    s.dot(40, 10, (20, 10, 6))
    near.add(s)
    s = white_firs(144, [(14, 8), (126, 10)], [(100, 14)])
    for x in range(34, 92, 3):
        # A snow fence: slats leaning into the wind, a rail along them.
        s.bar(x, 9, 13, near_c).dot(x + 1, 9, snow)
    for x in range(34, 92):
        s.dot(x, 11, near_c)
    near.add(s)
    s = white_firs(132, [(20, 10), (110, 12), (120, 8)], [(30, 12), (84, 12)])
    s.art("""
.kk.
.WW.
.WW.
WWWW
WWWW
""", 60, 13, {"k": (20, 22, 30), "W": snow})
    s.dot(59, 10, (60, 44, 30)).dot(64, 10, (60, 44, 30))
    # A woodcutter's hut under a roof of snow, its window lit, a lantern by the door and logs stacked by the wall.
    house(s, 84, 13, 10, 4, (30, 22, 20), snow, ((2, 2, WARM), (3, 2, WARM), (2, 3, WARM), (3, 3, WARM)))
    s.box(89, 11, 90, 13, (16, 10, 8)).dot(91, 10, LAMP).dot(92, 10, (84, 64, 32))
    s.art("""
.oo
ooo
""", 95, 13, {"o": (46, 30, 20)})
    near.add(s)
    s = white_firs(96, [(48, 11)], [(10, 14), (66, 14)])
    for x in (28, 76):
        s.bar(x, 7, 13, (30, 34, 46)).dot(x, 6, (190, 50, 40)).dot(x, 7, (190, 50, 40))
    near.add(s)

    return {"id": "snow", "name": "Snow Pass", "sky": heaven, "far": far, "mid": mid, "near": near, "snow": True}
