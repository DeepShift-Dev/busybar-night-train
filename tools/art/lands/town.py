"""Land: Old Town."""

import random

from ..draw import NIGHT_TONE, W, WARM, WARM_DIM, COOL, LAMP, GREEN, Strip, house, lamp_post, together, put, flip, sky, stars, clear_of_clock, phased_skies, track
from ..layers import Layer


def old_town():
    far_c = (15, 15, 38)
    mid_c, mid_roof = (8, 9, 18), (24, 24, 40)
    near_c, near_rim = (2, 3, 6), (20, 20, 30)
    bank, rail, tie = (3, 5, 8), (24, 28, 38), (12, 16, 20)

    base = sky((4, 4, 14), (22, 17, 42))
    skies = phased_skies(base, (8, 3, 2), clear_of_clock(stars(random.Random(41), 9, rows=(0, 5), keep_out=(5, 0, 11, 6)), "right"), seed=41, twinklers=4)

    # Far: the skyline. Blocks and towers, a spire, a dome, a clock; a window lit here and there.
    far = Layer("far", Strip(W).land([11] * W, far_c))

    def lights_change(windows, dark, light, share, period):
        """Windows that go on and off, slowly: every `period` frames a few of them change."""
        def paint(im, offset, tick):
            for n, (wx, wy, lit) in enumerate(windows):
                x = wx - offset
                if 0 <= x < W and flip(n, tick // period, share):
                    put(im, x, wy, dark if lit else light)
        return paint

    def skyline(n, seed, specials):
        r = random.Random(400 + seed)
        s = Strip(n)
        s.land([11] * n, far_c)
        windows = []
        x = 8
        while x < n - 14:
            w = r.choice((5, 6, 7, 8, 10))
            top = r.choice((6, 7, 7, 8, 8, 9, 5))
            s.box(x, top, x + w - 1, 10, far_c)
            for wx in range(x + 1, x + w - 1, 2):
                for wy in range(top + 1, 10, 2):
                    lit = r.random() < 0.16
                    if lit:
                        s.dot(wx, wy, WARM_DIM if r.random() < 0.8 else (70, 90, 130))
                    windows.append((wx, wy, lit))
            x += w + r.choice((0, 0, 1, 2))
        for kind, x in specials:
            if kind == "spire":
                s.box(x, 6, x + 4, 10, far_c).box(x + 1, 4, x + 3, 5, far_c).bar(x + 2, 1, 3, far_c)
            elif kind == "dome":
                s.box(x, 7, x + 8, 10, far_c).box(x + 1, 5, x + 7, 6, far_c).box(x + 2, 4, x + 6, 4, far_c).bar(x + 4, 2, 3, far_c)
            elif kind == "clock":
                s.box(x, 3, x + 3, 10, far_c).dot(x + 1, 2, far_c).dot(x + 2, 2, far_c).dot(x + 1, 4, LAMP).dot(x + 2, 4, LAMP)
            elif kind == "mast":
                s.box(x - 1, 7, x + 1, 10, far_c).bar(x, 1, 6, far_c)
        # The windows of the town change over the evening: a light goes on here, one goes off there.
        painters = [lights_change(windows, far_c, WARM_DIM, 0.05, 220)]
        masts = [x for kind, x in specials if kind == "mast"]
        if masts:
            def beacon(im, offset, tick):
                # A red light on the radio mast, slow and steady.
                for x in masts:
                    put(im, x - offset, 1, (200, 34, 26) if tick % 75 < 20 else (60, 20, 26))
            painters.append(beacon)
        return s, together(*painters)

    far.add(*skyline(150, 1, [("spire", 60), ("clock", 112)]))
    far.add(*skyline(174, 2, [("dome", 40), ("mast", 96), ("spire", 130)]))
    far.add(*skyline(132, 3, [("clock", 30), ("dome", 84)]))

    # Mid: streets of houses with lit windows, lamps between them; a river under a bridge.
    mid = Layer("mid", Strip(W).land([12] * W, mid_c, mid_roof))

    def street(n, seed, gap=None):
        r = random.Random(500 + seed)
        s = Strip(n)
        s.land([12] * n, mid_c, mid_roof)
        windows = []
        x = 10
        while x < n - 16:
            if gap and gap[0] - 12 < x < gap[1]:
                x = gap[1] + 2
                continue
            w = r.choice((7, 8, 9, 10, 11))
            h = r.choice((3, 4, 4, 5))
            lights = []
            for dx in range(1, w - 1, 2):
                for up in range(1, h, 2):
                    lit = r.random() < 0.34
                    if lit:
                        lights.append((dx, up, WARM if r.random() < 0.85 else COOL))
                    windows.append((x + dx, 11 - up, lit))
            house(s, x, 11, w, h, mid_c, mid_roof, lights)
            if r.random() < 0.5:
                s.bar(x + w - 2, 11 - h - 2, 11 - h, mid_c)
            x += w
            if r.random() < 0.45 and x < n - 20:
                lamp_post(s, x + 2, 11, 7, (16, 17, 28))
                x += 5
        return s, lights_change(windows, mid_c, WARM, 0.06, 180)

    mid.add(*street(180, 1))
    mid.add(*street(150, 2))
    s, windows_fx = street(204, 3, gap=(84, 130))
    # The river, and the bridge over it: three arches, a lamp on each pier, the lights lying on the water.
    water = (10, 16, 44)
    s.box(84, 12, 131, 15, water)
    s.box(84, 9, 131, 9, (20, 20, 34))
    for x in (84, 100, 116, 131):
        s.bar(x, 9, 13, (20, 20, 34))
    for x in (92, 108, 124):
        s.dot(x - 6, 10, (20, 20, 34)).dot(x + 6, 10, (20, 20, 34))
    for x in (100, 116):
        lamp_post(s, x, 8, 6, (20, 20, 34))
        s.dot(x, 14, (120, 100, 60)).dot(x + 1, 15, (70, 60, 44))
    mid.add(s, windows_fx)
    mid.add(*street(168, 4))

    # Near: lamp posts, an iron fence, a viaduct's arches, wagons in a siding, a station with someone waiting.
    near_j = Strip(W)
    track(near_j, bank, rail, tie)
    near = Layer("near", near_j)

    def yard(n):
        s = Strip(n)
        track(s, bank, rail, tie)
        return s

    s = yard(144)
    for x in range(12, 132):
        if x % 3 == 0:
            s.bar(x, 10, 13, near_c).dot(x, 9, near_rim)
        s.dot(x, 11, near_c)
    for x in (36, 84):
        lamp_post(s, x, 13, 3, near_c)
    # A cat on a brick pillar of the fence, watching the train. Its eyes catch the light; now and then it blinks.
    cat_x = 58
    s.box(cat_x - 1, 8, cat_x + 3, 13, (14, 10, 12)).box(cat_x - 2, 7, cat_x + 4, 7, near_rim)
    s.art("""
k.k.
kkk.
kkk.
kkkk
""", cat_x, 6, {"k": (8, 8, 10)})

    def cat(im, offset, tick):
        x = cat_x - offset
        eye = (8, 8, 10) if tick % 90 < 4 else (120, 210, 90)
        put(im, x, 4, eye)
        put(im, x + 2, 4, eye)

    near.add(s, cat)
    # A viaduct: a wall of arches.
    s = yard(180)
    s.box(12, 5, 167, 13, near_c)
    for x in range(12, 168):
        s.dot(x, 5, near_rim)
    for a in range(20, 160, 18):
        for i, half in enumerate((2, 4, 5, 5, 5, 5)):
            s.erase(a + 5 - half, 8 + i, a + 5 + half, 8 + i)
    near.add(s)
    # A siding: three goods wagons.
    s = yard(150)
    for x in (24, 62, 100):
        s.box(x, 7, x + 30, 12, near_c).box(x, 6, x + 30, 6, near_rim)
        for d in (5, 25):
            s.dot(x + d, 13, (16, 18, 24)).dot(x + d + 1, 13, (16, 18, 24))
        s.bar(x + 10, 8, 11, (8, 9, 14)).bar(x + 20, 8, 11, (8, 9, 14))
    near.add(s)
    # A station: the platform, a roof on posts with lamps under it, a board, a bench, a traveller with a case.
    s = yard(216)
    s.box(30, 13, 190, 13, (22, 24, 34))
    for x in range(30, 191, 4):
        s.dot(x, 13, (36, 40, 52))
    s.box(52, 4, 164, 4, near_rim).box(52, 5, 164, 5, near_c)
    for x in (56, 92, 128, 160):
        s.bar(x, 6, 12, near_c)
    for x in (74, 110, 144):
        s.dot(x, 6, LAMP).dot(x - 1, 7, (84, 64, 32)).dot(x + 1, 7, (84, 64, 32)).dot(x, 7, (140, 108, 56))
    s.box(98, 8, 122, 10, (10, 12, 22))
    for x in range(100, 121, 2):
        s.dot(x, 9, (120, 110, 90))
    s.art("""
k...k
kkkkk
k...k
""", 66, 12, {"k": (12, 14, 20)})
    s.art("""
.h.
hhh
.c.
ccc
.c.b
.c.b
""", 136, 12, {"h": (6, 8, 12), "c": (6, 8, 12), "b": (30, 22, 16)})
    near.add(s)
    s = yard(96)
    for x in (20, 68):
        lamp_post(s, x, 13, 3, near_c)
    s.bar(44, 5, 13, (14, 18, 24)).box(43, 3, 45, 5, (8, 10, 14)).dot(44, 4, GREEN)
    # A kiosk still open late: its window lit, papers and sweets on the counter.
    s.box(74, 6, 84, 13, (10, 12, 20)).box(73, 5, 85, 5, near_rim)
    s.box(75, 8, 83, 10, (150, 112, 60))
    for x in (76, 78, 81):
        s.dot(x, 10, (60, 40, 30))
    s.dot(77, 9, (200, 80, 60)).dot(80, 9, (80, 120, 170))
    near.add(s)

    return {"id": "town", "name": "Old Town", "sky": skies[4], "skies": skies, "far": far, "mid": mid, "near": near, "tone": NIGHT_TONE}


# ---------------------------------------------------------------- land 5: Snow Pass
