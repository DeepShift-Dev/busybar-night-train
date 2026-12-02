"""Land: the Coast."""

import math
import random

from ..draw import NIGHT_TONE, W, H, WARM, WARM_DIM, Strip, curve, house, lamp_post, put, sky, stars, clear_of_clock, phased_skies, illumination, track
from ..layers import Layer


def the_coast():
    far_c, far_rim = (4, 7, 19), (24, 30, 56)
    mid_c, mid_rim = (14, 16, 28), (58, 60, 80)
    near_c, near_rim = (2, 4, 6), (24, 32, 38)
    bank, rail, tie = (3, 5, 8), (24, 28, 38), (12, 16, 20)
    sea, horizon = (8, 20, 50), (34, 50, 96)

    base = sky((2, 4, 14), (10, 16, 42))
    for x in range(W):
        for y in range(10, H):
            base.putpixel((x, y), (horizon if y == 10 else sea) + (255,))
    star_list = clear_of_clock(stars(random.Random(31), 13, rows=(0, 7), keep_out=(47, 0, 53, 6)), "left")

    # Waves out on the sea: crests that rise, catch the light and sink back, longer and brighter the nearer the shore.
    # Each comes back on the same frame of the sky's 250-frame loop, so the loop has no seam.
    crests = []
    r = random.Random(37)
    for k in range(30):
        y = 11 + k % 3
        crests.append((r.randrange(W), y, r.randrange(250), 2 + (y - 11) + r.randrange(2), r.randrange(40, 70)))

    def waves(im, t):
        for x0, y, start, length, life in crests:
            age = (t - start) % 250
            if age >= life:
                continue
            lift = math.sin(math.pi * age / life)
            near = (y - 10) / 3
            drift = age // 12   # the crest runs along a little as it breaks
            for dx in range(length):
                x = (x0 + dx + drift) % W
                k = lift * (0.55 + 0.45 * near) * (1.0 if 0 < dx < length - 1 or length < 3 else 0.6)
                base = im.getpixel((x, y))
                c = tuple(round(b + (f - b) * k) for b, f in zip(base[:3], (150, 172, 214)))
                im.putpixel((x, y), c + (255,))

    def glitter_for(phase):
        # The moon's road on the water: flecks of light that come and go, wider the nearer, and as bright as the moon.
        share = 0.3 * illumination(phase)

        def glitter(im, t):
            waves(im, t)
            r = random.Random(t // 6)
            for y in range(10, 15):
                half = 1 + (y - 10) * 2
                for x in range(50 - half, 50 + half + 1):
                    if r.random() < share:
                        im.putpixel((x, y), ((120, 142, 196) if r.random() < 0.3 else (48, 68, 122)) + (255,))
        return glitter

    skies = phased_skies(base, (50, 3, 2), star_list, extra_for=glitter_for, seed=31)

    # Far: islands and headlands standing on the horizon; a lighthouse whose lamp swells and fades; a ship's lights.
    far = Layer("far", Strip(W))

    def islands(n, lumps):
        s = Strip(n)
        for x0, width, top in lumps:
            for i in range(width):
                f = i / (width - 1)
                rise = math.sin(f * math.pi) ** 0.7
                y = round(10 - (10 - top) * rise)
                s.bar(x0 + i, y, 10, far_c)
                if y < 10:
                    s.dot(x0 + i, y, far_rim)   # the moon catches the tops
        return s

    s = islands(150, [(16, 30, 7), (40, 22, 8), (86, 44, 6), (120, 16, 9)])
    # The night ferry, far out: a dark hull, a row of lit portholes, a light at the masthead.
    s.box(64, 9, 80, 10, far_c).box(68, 7, 77, 8, far_c).bar(73, 5, 6, far_c)
    for x in range(65, 80, 2):
        s.dot(x, 9, WARM_DIM)
    for x in (69, 72, 75):
        s.dot(x, 7, WARM_DIM)
    s.dot(73, 4, (200, 200, 190)).dot(80, 9, (40, 120, 60))
    far.add(s)
    s = islands(174, [(20, 60, 6), (72, 30, 8), (130, 26, 8)])
    s.bar(50, 3, 6, (30, 34, 54)).dot(50, 2, (30, 34, 54))
    tower_x = 50

    def beam(im, offset, tick):
        # The lamp turns: over four seconds its light swells, shines and fades.
        x = W + tower_x - (offset + W)
        if not 1 <= x < W - 1:
            return
        f = (tick % 100) / 100
        glow = max(0.0, math.sin(f * math.pi * 2 - math.pi / 2)) ** 2 if 0.25 < f < 0.75 else 0.0
        c = tuple(round(60 + (255 - 60) * glow * k) for k in (1.0, 0.9, 0.62))
        im.putpixel((x, 2), c + (255,))
        if glow > 0.6:
            for dx in (-1, 1):
                im.putpixel((x + dx, 2), (96, 86, 54, 255))

    far.add(s, beam)
    s = islands(132, [(12, 70, 8), (84, 34, 7)])
    for x in (30, 34, 41, 52, 55):
        s.dot(x, 9, WARM_DIM)
    s.dot(118, 9, WARM_DIM).dot(121, 9, (150, 40, 34)).dot(119, 10, far_c).dot(120, 10, far_c).dot(121, 10, far_c)
    far.add(s)

    # Mid: the shore. Dunes with grass, beach huts, boats drawn up, a jetty with a lamp at its end.
    mid = Layer("mid", Strip(W).land([14] * W, mid_c, mid_rim))

    def shore(n, points):
        s = Strip(n)
        # The points were set out a row higher: the shore lies low, so the sea shows over it.
        tops = curve([(x, y + 1) for x, y in points])
        s.land(tops, mid_c, mid_rim)
        return s, tops

    def surf(tops):
        """Small waves breaking along the waterline: foam that runs along the shore and sinks back."""
        n = len(tops)

        def paint(im, offset, tick):
            for x in range(W):
                sx = offset + x
                # Only on this stretch's own shore: the junction between stretches stays still, so they join.
                if not 4 <= sx < n - 4 or tops[sx] < 13:
                    continue
                wave = math.sin(sx / 6.0 - tick / 14.0) + 0.6 * math.sin(sx / 2.3 + tick / 9.0)
                if wave > 0.75 and im.getpixel((x, tops[sx] - 1))[3] == 0:
                    put(im, x, tops[sx] - 1, (170, 186, 220) if wave > 1.3 else (100, 120, 168) if wave > 1.0 else (56, 74, 120))

        return paint

    s, tops = shore(180, [(0, 13), (10, 13), (40, 10), (66, 12), (100, 9), (130, 12), (170, 13), (180, 13)])
    for x in range(24, 120, 3):
        if tops[x] < 13 and (x * 5) % 7 < 4:
            s.dot(x, tops[x] - 1, (20, 30, 34))
    mid.add(s, surf(tops))
    s, tops = shore(168, [(0, 13), (20, 13), (60, 12), (120, 12), (150, 13), (168, 13)])
    for i, c in enumerate(((40, 26, 26), (22, 34, 48), (44, 40, 26), (26, 40, 36))):
        house(s, 62 + i * 9, 12, 6, 3, c, (54, 56, 70), ((2, 1, (6, 8, 12)),))
    mid.add(s, surf(tops))
    s, tops = shore(204, [(0, 13), (20, 13), (50, 11), (80, 13), (160, 13), (184, 11), (204, 13)])
    # A jetty out into the water, on posts, a lamp at its end; two boats by it.
    for x in range(92, 132):
        s.dot(x, 12, (26, 26, 36))
        if x % 6 == 0:
            s.bar(x, 13, 15, (16, 16, 24))
    lamp_post(s, 131, 11, 8, (16, 16, 24))
    for x in (140, 152):
        s.art("""
...k...
...k...
..kk...
hhhhhhh
.hhhhh.
""", x, 14, {"k": (30, 32, 44), "h": (6, 8, 14)})
    mid.add(s, surf(tops))
    s, tops = shore(150, [(0, 13), (10, 13), (36, 11), (70, 10), (100, 12), (140, 13), (150, 13)])
    house(s, 62, tops[64] - 1, 8, 3, (5, 8, 14), (26, 30, 44), ((2, 1, WARM),))
    for x in range(20, 110, 4):
        if tops[x] < 13 and x not in range(60, 72):
            s.dot(x, tops[x] - 1, (20, 30, 34))
    mid.add(s, surf(tops))

    # Near: marram grass, posts and rope, pines bent by the wind, a marker.
    near_j = Strip(W)
    track(near_j, bank, rail, tie)
    near = Layer("near", near_j)

    def tuft(s, x, h):
        s.bar(x, 14 - h, 13, near_c)
        s.dot(x - 1, 14 - h + 1, near_c).dot(x - 2, 14 - h, near_rim).dot(x + 1, 14 - h, near_c).dot(x + 2, 14 - h - 1, near_c)

    def beach(n, tufts):
        s = Strip(n)
        track(s, bank, rail, tie)
        for x, h in tufts:
            tuft(s, x, h)
        return s

    near.add(beach(120, [(14, 3), (22, 4), (27, 2), (60, 5), (66, 3), (98, 4), (104, 2)]))
    s = beach(150, [(12, 3), (130, 4), (138, 2)])
    for x in range(30, 121, 15):
        s.bar(x, 9, 13, near_c).dot(x, 8, near_rim)
        if x < 120:
            for d in range(1, 15):
                s.dot(x + d, 10 + round(6 * (d / 15) * (1 - d / 15)), (22, 26, 34))
    # A gull asleep on a post. Now and then it stretches its wings.
    gull_x = 75
    s.art("""
.ww.
wwwy
""", gull_x - 1, 7, {"w": (150, 152, 164), "y": (190, 140, 60)})

    def gull(im, offset, tick):
        x = gull_x - offset
        if tick % 110 < 8:
            for dx, dy in ((-2, 5), (-1, 5), (2, 5), (3, 5)):
                put(im, x + dx, dy, (150, 152, 164))

    near.add(s, gull)
    s = beach(132, [(16, 4), (110, 3), (118, 5)])
    for x, lean in ((46, 3), (64, 4), (78, 3)):
        # A pine bent inland by the wind off the sea: the trunk leans, and the crown trails away from the water.
        for i in range(8):
            s.dot(x - i // 3, 13 - i, near_c)
        top = x - 2
        for row, (left, right) in enumerate(((-lean - 2, -1), (-lean - 3, 1), (-lean - 1, 2), (-2, 2))):
            for dx in range(left, right + 1):
                s.dot(top + dx, 3 + row, near_c)
            s.dot(top + left, 3 + row, near_rim)
    near.add(s)
    s = beach(96, [(20, 3), (26, 5), (70, 4)])
    s.bar(48, 4, 13, (14, 18, 24)).art("""
.r.
rrr
.r.
""", 47, 5, {"r": (170, 44, 36)})
    # An upturned boat on the bank, and lobster pots stacked beside it.
    s.art("""
.hhhhhhhh.
hhhhhhhhhh
r........r
""", 56, 13, {"h": (14, 16, 26), "r": (8, 9, 14)})
    for i in range(1, 9):
        s.dot(56 + i, 11, (40, 44, 60))
    s.art("""
.pp.
pmmp
pppp
pmmp
""", 78, 13, {"p": (34, 30, 26), "m": (12, 10, 10)})
    s.art("""
pmmp
pppp
""", 82, 13, {"p": (34, 30, 26), "m": (12, 10, 10)})
    near.add(s)
    near.add(beach(180, [(10, 2), (16, 4), (40, 3), (44, 5), (49, 3), (90, 4), (96, 2), (126, 5), (131, 3), (160, 4), (166, 3)]))

    return {"id": "coast", "name": "The Coast", "sky": skies[4], "skies": skies, "far": far, "mid": mid, "near": near, "clock": "left", "tone": NIGHT_TONE}


# ---------------------------------------------------------------- land 4: Old Town
