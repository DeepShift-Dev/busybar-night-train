"""Land: Pine Hills."""

import random

from ..draw import NIGHT_TONE, W, WARM, WARM_DIM, GREEN, Strip, curve, wander, peaks, massif, snowcap, pine, sky, stars, clear_of_clock, phased_skies, track
from ..layers import Layer


def pine_hills():
    far_c, far_snow = (18, 26, 62), (58, 70, 118)
    mid_c, mid_rim = (9, 25, 33), (18, 42, 48)
    near_c, near_rim = (2, 6, 7), (9, 26, 24)
    bank, rail, tie = (3, 6, 8), (24, 28, 38), (12, 16, 20)

    base = sky((2, 4, 14), (9, 14, 40))
    rnd = random.Random(11)
    skies = phased_skies(base, (60, 3, 2), clear_of_clock(stars(rnd, 16, keep_out=(57, 0, 63, 6)), "left"), seed=11)

    # Far: mountain ranges, jagged, with snow on what stands highest.
    far_j = Strip(W).land([11] * W, far_c)
    far = Layer("far", far_j)
    ranges = ((150, massif(150, 101, 3)), (132, massif(132, 102, 4)), (174, massif(174, 103, 2)))
    for seed, (n, specs) in enumerate(ranges):
        s = Strip(n)
        tops = peaks(n, 11, specs, 100 + seed)
        s.land(tops, far_c)
        snowcap(s, tops, 5, far_snow)
        if seed == 0:
            # A mountain hut: one warm light, high on a flank below the snow.
            x = next(x for x in range(40, n - 10) if tops[x] == 7 and tops[x + 1] >= 7)
            s.dot(x, 8, WARM_DIM)
        far.add(s)

    # Mid: wooded hills, their tops toothed with firs; a cabin with a lit window; a lake.
    mid_j = Strip(W).land([12] * W, mid_c, mid_rim)
    mid = Layer("mid", mid_j)

    def wooded(seed, n, lo, hi):
        r = random.Random(200 + seed)
        s = Strip(n)
        tops = curve(wander(r, n, 12, lo, hi, gap=(16, 34)))
        s.land(tops, mid_c, mid_rim)
        x = 8
        while x < n - 8:
            if tops[x] < 12:
                # A fir on the ridge, two or three pixels high.
                h = r.choice((2, 2, 3))
                s.bar(x, tops[x] - h, tops[x], mid_c)
                s.dot(x, tops[x] - h, mid_rim)
                if h == 3:
                    s.dot(x - 1, tops[x] - 1, mid_c).dot(x + 1, tops[x] - 1, mid_c)
            x += r.choice((2, 3, 3, 4, 6))
        return s, tops

    s, tops = wooded(1, 180, 7, 11)
    # A second cabin low on a slope, two windows lit.
    x = 140
    ground = max(tops[x:x + 8])
    s.erase(x - 2, 0, x + 9, ground - 1).land([ground] * 12, mid_c, mid_rim, x0=x - 2)
    s.art("""
..rrrr..
.rrrrrr.
wYwwwwYw
wwwwwwww
""", x, ground, {"r": (22, 30, 44), "w": (5, 10, 16), "Y": WARM})
    mid.add(s)
    s, tops = wooded(2, 204, 6, 10)
    # A cabin in a clearing, its window lit, smoke standing over the chimney.
    x = 96
    ground = max(tops[x:x + 7])
    s.erase(x - 3, 0, x + 10, ground - 1).land([ground] * 14, mid_c, mid_rim, x0=x - 3)
    s.art("""
..rrrr.
.rrrrrr
wwwwwww
wwYwwww
""", x, ground, {"r": (22, 30, 44), "w": (5, 10, 16), "Y": WARM})
    s.dot(x + 5, ground - 4, (22, 30, 44)).dot(x + 5, ground - 5, (40, 48, 66)).dot(x + 6, ground - 7, (30, 38, 56))
    mid.add(s)
    # A lake between low shores: the sky's light lies on it.
    n = 168
    s = Strip(n)
    tops = curve([(0, 12), (20, 10), (40, 12), (128, 12), (148, 9), (160, 11), (168, 12)])
    s.land(tops, mid_c, mid_rim)
    # Darker than the land around it, with ripples of the sky's light drawn as short dashes.
    water, glint = (4, 7, 22), (30, 44, 90)
    for x in range(42, 127):
        s.bar(x, 11, 13, water)
        if (x * 7) % 19 < 3:
            s.dot(x, 12, glint)
        if (x * 5) % 23 < 4:
            s.dot(x, 13, glint)
        s.dot(x, 11, mid_rim if x in (42, 126) else water)
    for x in (30, 34, 141, 151):
        pine(s, x, tops[x] - 1, 3, mid_c, mid_rim)
    # A tent on the near shore, and a campfire before it.
    fire_x = 18
    fire_y = tops[fire_x] - 1
    s.art("""
..t..
.ttt.
tt.tt
""", 10, tops[12] - 1, {"t": (44, 40, 36)})
    s.dot(fire_x, fire_y + 1, (40, 22, 10))

    def lake_life(im, offset, tick):
        # The campfire flickers, and lights the ground beside it.
        x = fire_x - offset
        if 1 <= x < W - 1:
            flame = ((255, 170, 60), (255, 120, 40), (255, 200, 90), (230, 100, 30))
            r = random.Random(tick // 3)
            im.putpixel((x, fire_y), flame[r.randrange(4)] + (255,))
            if r.random() < 0.6:
                im.putpixel((x, fire_y - 1), (200, 90, 30, 255))
            for dx in (-1, 1):
                im.putpixel((x + dx, fire_y + 1), (60 + r.randrange(30), 34, 14, 255))
        # The moon's light lies on the water under it, broken by ripples.
        r = random.Random(tick // 5)
        for y, half in ((11, 0), (12, 1), (13, 2)):
            for x in range(60 - half, 60 + half + 1):
                here = im.getpixel((x, y))[:3]
                if here in (water, glint) and r.random() < 0.7:
                    im.putpixel((x, y), ((200, 194, 160) if r.random() < 0.45 else (96, 98, 120)) + (255,))

    mid.add(s, lake_life)
    s, tops = wooded(4, 150, 8, 11)
    # A fire lookout on the highest point of the ridge: four legs, and a lit cab on top.
    x = min(range(30, 120), key=lambda x: tops[x])
    top = tops[x]
    for leg in (x - 1, x + 1):
        s.bar(leg, top - 5, top, mid_c)
    s.dot(x, top - 3, mid_c)
    s.box(x - 2, top - 8, x + 2, top - 6, (16, 26, 34)).dot(x - 3, top - 8, mid_c).dot(x + 3, top - 8, mid_c)
    s.dot(x - 1, top - 7, WARM).dot(x, top - 7, WARM)
    mid.add(s)

    # Near: firs beside the track.
    near_j = Strip(W)
    track(near_j, bank, rail, tie)
    near = Layer("near", near_j)

    def firs(seed, n, spots):
        s = Strip(n)
        track(s, bank, rail, tie)
        r = random.Random(300 + seed)
        for x, h in spots:
            pine(s, x, 13, h, near_c, near_rim)
            if r.random() < 0.3:
                s.dot(x + r.choice((-3, 3)), 13, near_c)
        return s

    near.add(firs(1, 150, [(14, 8), (24, 11), (33, 7), (47, 12), (58, 9), (66, 6), (92, 10), (104, 12), (113, 8), (136, 5)]))
    near.add(firs(2, 120, [(20, 5), (52, 12), (61, 10), (70, 12), (100, 6)]))
    # A wall of tall trees: the forest comes right up to the track.
    s = Strip(180)
    track(s, bank, rail, tie)
    r = random.Random(303)
    x = 10
    while x < 170:
        pine(s, x, 13, r.choice((11, 12, 12, 13, 10)), near_c, near_rim)
        x += r.choice((6, 7, 8, 9, 13))
    near.add(s)
    # A clearing: a signal showing green, a stack of logs, small firs.
    s = firs(4, 132, [(12, 6), (22, 4), (96, 5), (108, 9), (118, 6)])
    s.bar(58, 5, 13, (14, 18, 24)).box(57, 3, 59, 5, (8, 10, 14)).dot(58, 4, GREEN)
    s.art("""
.oo.oo.
ooooooo
""", 72, 13, {"o": (16, 14, 12)})
    near.add(s)
    # A deer stands among the firs, head up, watching the train go by.
    s = firs(5, 96, [(30, 12), (40, 9), (66, 11)])
    s.art("""
k.k.....
.k......
.kk.....
..kkkkk.
...kkkk.
...k..k.
...k..k.
""", 46, 13, {"k": (10, 9, 8)})
    # Moonlight along its back and the white of its tail.
    for x in range(48, 53):
        s.dot(x, 10, (32, 34, 40))
    s.dot(47, 9, (40, 38, 36)).dot(53, 10, (110, 104, 96))
    near.add(s)
    # An owl on a dead tree. Its eyes catch the train's light, and now and then it blinks.
    s = firs(6, 120, [(14, 7), (24, 10), (96, 12), (108, 8)])
    snag = 58
    # The dead tree: a bare trunk with a broken top and two stubs of branches; the owl sits on the right one.
    s.bar(snag, 3, 13, near_c).dot(snag - 1, 3, near_c).dot(snag - 1, 7, near_c).dot(snag - 2, 6, near_c)
    for x in range(snag + 1, snag + 6):
        s.dot(x, 10, near_c)
    s.art("""
k...k
kkkkk
kkkkk
kkkkk
.kkk.
""", snag + 1, 9, {"k": (12, 11, 11)})
    s.dot(snag + 1, 6, (30, 28, 26)).dot(snag + 2, 6, (30, 28, 26))

    def owl(im, offset, tick):
        # Two round eyes that catch the light, and now and then a blink.
        x = snag + 1 - offset
        if not 0 <= x < W - 4:
            return
        shut = tick % 70 < 4
        eye = (12, 11, 11) if shut else (230, 176, 64)
        im.putpixel((x + 1, 7), eye + (255,))
        im.putpixel((x + 3, 7), eye + (255,))
        im.putpixel((x + 2, 8), (90, 70, 40, 255))

    near.add(s, owl)
    # A girder bridge over a river: the train runs through the trusses, the land showing between them.
    s = Strip(168)
    track(s, bank, rail, tie)
    girder, girder_rim = (14, 16, 22), (32, 36, 48)
    for x in range(12, 157):
        s.dot(x, 6, girder_rim).dot(x, 7, girder).dot(x, 13, girder)
    for panel in range(12, 157, 16):
        s.bar(panel, 6, 13, girder)
        if panel + 16 <= 156:
            for i in range(1, 16):
                y = 7 + round(6 * i / 16)
                s.dot(panel + i, y, girder)
                s.dot(panel + 16 - i, y, girder)
    for end in (10, 11, 157, 158):
        s.bar(end, 5, 13, girder_rim)
    near.add(s)

    return {"id": "pine", "name": "Pine Hills", "sky": skies[4], "skies": skies, "far": far, "mid": mid, "near": near, "clock": "left", "tone": NIGHT_TONE}


# ---------------------------------------------------------------- land 2: Open Plain
