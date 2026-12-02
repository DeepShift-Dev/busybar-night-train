"""Land: Winter City."""

import math
import random

from ..draw import W, H, WARM, WARM_DIM, COOL, LAMP, Strip, house, lamp_post, together, put, flip, sky, sky_frames, track
from ..layers import Layer


def winter_city():
    far_c, far_snow = (12, 11, 26), (104, 104, 130)
    mid_c, mid_snow = (6, 6, 14), (140, 142, 166)
    near_c, snow = (4, 4, 8), (150, 154, 178)
    bank, rail, tie = (70, 72, 96), (24, 28, 38), (36, 38, 56)
    glow_top, glow_low = (14, 10, 22), (62, 42, 52)

    # The sky: low snow clouds lit from below by the city, warmer near the roofs; no stars through them. Paler drifts
    # of cloud go by, slowly.
    base = sky(glow_top, glow_low)

    flakes = [(random.Random(61 + k).randrange(W), random.Random(161 + k).randrange(H), k % 3) for k in range(14)]

    def clouds(im, t):
        # The cloud drifts and the flakes repeat exactly every 500 frames, so the loop has no seam.
        turn = 2 * math.pi * t / 500
        for x in range(W):
            for y in range(0, 7):
                v = math.sin(x / 9.0 + y * 0.7 + turn) + math.sin(x / 5.0 - y * 1.3 - 2 * turn)
                if v > 1.25:
                    r, g, b, _ = im.getpixel((x, y))
                    im.putpixel((x, y), (r + 9, g + 7, b + 9, 255))
        # A few flakes always falling, slowly, over the roofs: the city is snowy even when the snow is not on.
        for x0, y0, kind in flakes:
            y = (y0 + t * 16 * (3 + kind) // 500) % H
            x = round(x0 + 1.5 * math.sin(turn * (kind + 1) + x0)) % W
            im.putpixel((x, y), ((120, 118, 140), (96, 94, 116), (150, 150, 170))[kind] + (255,))

    heaven = sky_frames(base, [], frames=500, twinklers=0, seed=61, extra=clouds)

    def lights_change(windows, dark, light, share, period):
        """Windows that go on and off, slowly: every `period` frames a few of them change."""
        def paint(im, offset, tick):
            for n, (wx, wy, lit) in enumerate(windows):
                x = wx - offset
                if 0 <= x < W and flip(n + 300, tick // period, share):
                    put(im, x, wy, dark if lit else light)
        return paint

    # Far: the towers of the city, snow on every roof; a television tower with a red light, a big wheel lit up.
    far = Layer("far", Strip(W).land([11] * W, far_c))

    def towers(n, seed, specials):
        r = random.Random(700 + seed)
        s = Strip(n)
        s.land([11] * n, far_c)
        windows = []
        x = 6
        while x < n - 12:
            w = r.choice((4, 5, 6, 7, 9))
            top = r.choice((2, 3, 4, 5, 6, 7))
            s.box(x, top, x + w - 1, 10, far_c)
            for xx in range(x, x + w):
                s.dot(xx, top, far_snow)
            # Windows only low down, where they do not stand behind the clock.
            for wx in range(x + 1, x + w - 1, 2):
                for wy in range(max(top + 2, 7), 11, 2):
                    lit = r.random() < 0.22
                    if lit:
                        s.dot(wx, wy, WARM_DIM if r.random() < 0.7 else (70, 90, 130))
                    windows.append((wx, wy, lit))
            x += w + r.choice((0, 1, 1, 2))
        beacons, wheels = [], []
        for kind, x in specials:
            if kind == "tower":
                s.erase(x - 3, 0, x + 3, 10)
                s.bar(x, 1, 10, far_c).box(x - 1, 4, x + 1, 5, far_c).box(x - 2, 9, x + 2, 10, far_c)
                s.dot(x - 1, 4, far_snow).dot(x + 1, 4, far_snow)
                beacons.append(x)
            elif kind == "wheel":
                s.erase(x - 6, 0, x + 6, 10)
                s.box(x - 6, 11, x + 6, 11, far_c)
                for dy in range(0, 5):
                    s.dot(x - dy // 2, 10 - dy, far_c).dot(x + dy // 2, 10 - dy, far_c)
                wheels.append(x)
        painters = [lights_change(windows, far_c, WARM_DIM, 0.05, 240)]

        def beacon(im, offset, tick):
            for x in beacons:
                put(im, x - offset, 1, (200, 34, 26) if tick % 80 < 22 else (64, 22, 28))

        def wheel(im, offset, tick):
            # The big wheel turns slowly, its gondolas lit in turn.
            for x in wheels:
                cx = x - offset
                for k in range(10):
                    a = 2 * math.pi * k / 10 + tick / 260.0
                    gx, gy = round(cx + 4.6 * math.cos(a)), round(5.6 + 4.2 * math.sin(a))
                    put(im, gx, gy, (220, 170, 90) if k % 2 else (150, 110, 170))
                put(im, cx, 6, (120, 96, 70))

        painters += [beacon, wheel]
        return s, together(*painters)

    far.add(*towers(150, 1, [("tower", 70)]))
    far.add(*towers(174, 2, [("wheel", 52), ("tower", 132)]))
    far.add(*towers(132, 3, [("wheel", 90)]))

    # Mid: blocks of flats with snow on their roofs and lit windows; a square with a great lit tree; a tram going by.
    mid = Layer("mid", Strip(W).land([12] * W, mid_c, mid_snow))

    def blocks(n, seed, gap=None):
        r = random.Random(800 + seed)
        s = Strip(n)
        s.land([12] * n, mid_c, mid_snow)
        windows = []
        x = 8
        while x < n - 14:
            if gap and gap[0] - 12 < x < gap[1]:
                x = gap[1] + 2
                continue
            w = r.choice((8, 9, 10, 12))
            h = r.choice((4, 5, 6, 7))
            top = 11 - h
            s.box(x, top, x + w - 1, 11, mid_c)
            for xx in range(x, x + w):
                s.dot(xx, top, mid_snow)
            if r.random() < 0.5:
                # A chimney with a cap of snow.
                cx = x + r.randint(1, w - 2)
                s.dot(cx, top - 1, mid_c).dot(cx, top - 2, mid_snow)
            for dx in range(1, w - 1, 2):
                for wy in range(top + 2, 11, 2):
                    lit = r.random() < 0.3
                    if lit:
                        s.dot(x + dx, wy, WARM if r.random() < 0.8 else COOL)
                    windows.append((x + dx, wy, lit))
            x += w + r.choice((0, 0, 1))
            if r.random() < 0.35 and x < n - 18:
                lamp_post(s, x + 2, 11, 7, (18, 18, 30))
                s.dot(x + 2, 6, mid_snow)
                x += 5
        return s, lights_change(windows, mid_c, WARM, 0.06, 200)

    mid.add(*blocks(180, 1))
    s, windows_fx = blocks(204, 2, gap=(70, 130))
    # The square: a great tree hung with lights, a skating of snow round it, lamps at its corners.
    tree_x = 100
    for i in range(9):
        half = 1 + i * 6 // 9
        for dx in range(-half, half + 1):
            s.dot(tree_x + dx, 2 + i, (8, 26, 20))
    s.dot(tree_x, 1, (255, 220, 120)).bar(tree_x, 11, 11, (30, 20, 14))
    for x in (78, 122):
        lamp_post(s, x, 11, 7, (18, 18, 30))
    tree_lights = [(tree_x + dx, 3 + i) for i in range(8) for dx in range(-(1 + i * 6 // 9), 2 + i * 6 // 9) if (dx * 3 + i * 5) % 7 == 0]

    def tree(im, offset, tick):
        # Its lights twinkle in three colours, slowly changing over.
        for n, (x, y) in enumerate(tree_lights):
            c = ((230, 70, 60), (240, 200, 90), (90, 150, 230))[(n + tick // 40) % 3]
            put(im, x - offset, y, c)

    mid.add(s, together(windows_fx, tree))
    s, windows_fx = blocks(168, 3, gap=(40, 128))
    # A street the tram runs along: wires overhead, and now and then the tram, lit inside.
    for x in range(36, 132):
        s.dot(x, 6, (30, 30, 44))
    for x in (40, 72, 104, 128):
        s.bar(x, 6, 11, (22, 22, 34))
    # A block at each end of the street, which the tram comes out from behind and goes in behind.
    for x0, x1 in ((17, 35), (131, 149)):
        s.box(x0, 4, x1, 11, mid_c)
        for xx in range(x0, x1 + 1):
            s.dot(xx, 4, mid_snow)
        for xx in range(x0 + 1, x1, 2):
            for wy in (6, 8, 10):
                if (xx * 7 + wy * 3) % 5 == 0:
                    s.dot(xx, wy, WARM)
    standing = s.im.copy()

    def tram(im, offset, tick):
        # The tram crosses the street the other way, every nine seconds or so. It is drawn only where nothing stands
        # in front of it, so it passes behind the poles and is hidden by the blocks at the street's ends.
        f = (tick % 220) / 220
        head = round(132 - f * 114)   # from hidden in the block on the right to hidden in the one on the left
        def clear(x, y):
            return 0 <= x < standing.width and standing.getpixel((x, y))[3] == 0

        for dx in range(0, 16):
            for y in range(8, 12):
                x = head + dx
                if clear(x, y):
                    lit = y in (8, 9) and dx % 3 != 0 and 0 < dx < 15
                    put(im, x - offset, y, (240, 196, 110) if lit else (120, 30, 30) if y == 11 else (150, 40, 36))
        if clear(head + 7, 7):
            put(im, head + 7 - offset, 7, (30, 30, 44))

    mid.add(s, together(windows_fx, tram))
    mid.add(*blocks(150, 4))

    # Near: the snow the ploughs have thrown up beside the track, lamps under caps of snow, a bus shelter, a stall
    # selling hot drinks under strings of lights, a snowplough with its amber lamp turning, cars under snow.
    near_j = Strip(W)
    track(near_j, bank, rail, tie)
    for x in range(W):
        near_j.dot(x, 13, snow)
    near = Layer("near", near_j)

    def street(n):
        s = Strip(n)
        track(s, bank, rail, tie)
        for x in range(n):
            s.dot(x, 13, snow)
            if (x * 5) % 13 < 3:
                s.dot(x, 12, snow)
        return s

    def capped_lamp(s, x):
        lamp_post(s, x, 12, 3, near_c)
        s.dot(x - 1, 2, snow).dot(x, 2, snow).dot(x + 1, 2, snow)

    s = street(150)
    for x in (20, 70, 120):
        capped_lamp(s, x)
    # A bus shelter: a roof under snow, a lit panel, someone waiting with an umbrella.
    s.box(36, 5, 54, 5, snow).box(36, 6, 54, 6, near_c)
    s.bar(36, 6, 12, near_c).bar(54, 6, 12, near_c)
    s.box(38, 7, 42, 11, (70, 96, 130))
    s.art("""
.uuu.
uuuuu
..h..
..c..
..c..
..c..
""", 46, 12, {"u": (40, 50, 90), "h": (180, 150, 130), "c": (14, 14, 22)})
    near.add(s)
    # A stall selling hot drinks: a lit hatch, strings of lights, steam over the cups.
    s = street(132)
    for x in (16, 112):
        capped_lamp(s, x)
    s.box(46, 6, 74, 12, (24, 14, 12)).box(44, 5, 76, 5, snow)
    s.box(52, 8, 68, 10, (128, 88, 44))
    for x in range(54, 68, 4):
        s.dot(x, 10, (90, 50, 30))
    bulbs = [(x, 4 + (1 if (x // 3) % 2 else 0)) for x in range(30, 92, 3)]

    def stall(im, offset, tick):
        for n, (x, y) in enumerate(bulbs):
            c = ((240, 190, 90), (230, 80, 60), (100, 170, 220))[(n + tick // 30) % 3]
            put(im, x - offset, y, c)
        for k, x in enumerate((54, 62)):
            # Steam from the cups, rising and gone.
            rise = (tick // 6 + k * 3) % 5
            if rise < 3:
                put(im, x - offset + (rise % 2), 7 - rise, (110, 104, 100))

    near.add(s, stall)
    # A snowplough stopped by the line, its amber lamp turning; a car under a hood of snow.
    s = street(144)
    capped_lamp(s, 18)
    s.art("""
.......aa.....
......cccc....
.....cwwcc....
bbbbbccccccccc
bbbbbccccccccc
..o.....o...o.
""", 34, 12, {"a": (60, 40, 10), "c": (150, 110, 30), "w": (90, 110, 130), "b": (60, 60, 70), "o": (12, 12, 16)})

    def plough(im, offset, tick):
        on = (tick // 5) % 4
        put(im, 41 + (on % 2) - offset, 6, (255, 170, 40) if on < 2 else (90, 60, 20))

    s.art("""
..sssss...
.ssssssss.
ccccccccccc
.o......o..
""", 80, 12, {"s": snow, "c": (90, 30, 34), "o": (12, 12, 16)})
    s.art("""
..ssss...
.ssssss..
cccccccccc
.o.....o..
""", 104, 12, {"s": snow, "c": (40, 54, 84), "o": (12, 12, 16)})
    capped_lamp(s, 126)
    near.add(s, plough)
    # Railings of a bridge over a frozen canal, lamps on it.
    s = street(120)
    for x in range(20, 100):
        s.dot(x, 9, near_c).dot(x, 8, snow if x % 5 else near_c)
        if x % 4 == 0:
            s.bar(x, 9, 12, near_c)
    for x in (34, 66, 98):
        capped_lamp(s, x)
    near.add(s)
    s = street(96)
    for x in (24, 60):
        capped_lamp(s, x)
    house(s, 70, 12, 9, 4, (26, 18, 16), snow, ((2, 2, WARM), (6, 2, WARM)))
    s.dot(74, 12, LAMP)
    near.add(s)

    return {"id": "city", "name": "Winter City", "sky": heaven, "far": far, "mid": mid, "near": near, "snow": True}
