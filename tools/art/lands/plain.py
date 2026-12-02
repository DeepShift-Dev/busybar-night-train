"""Land: Open Plain."""

import math
import random

from ..draw import NIGHT_TONE, W, WARM, WARM_DIM, LAMP, GREEN, RED, Strip, curve, house, lamp_post, put, round_tree, sky, stars, clear_of_clock, phased_skies, track
from ..layers import Layer


def open_plain():
    far_c = (15, 21, 50)
    mid_c, mid_rim = (11, 19, 31), (26, 38, 56)
    near_c, near_rim = (2, 4, 6), (14, 20, 26)
    bank, rail, tie = (3, 5, 8), (24, 28, 38), (12, 16, 20)
    wire, pole = (30, 36, 52), (3, 5, 7)

    base = sky((3, 4, 14), (12, 15, 40))
    skies = phased_skies(base, (13, 10, 3), clear_of_clock(stars(random.Random(21), 14, rows=(0, 7)), "right"), seed=21)

    # Far: long low hills, the lights of a village on one of them, a water tower.
    far = Layer("far", Strip(W).land([11] * W, far_c))
    s = Strip(150)
    tops = curve([(0, 11), (10, 11), (40, 8), (70, 10), (104, 7), (136, 11), (150, 11)])
    s.land(tops, far_c)
    for x in (96, 99, 103, 108, 110):
        s.dot(x, tops[x], WARM_DIM)
    far.add(s)
    s = Strip(132)
    tops = curve([(0, 11), (8, 11), (34, 9), (60, 10), (90, 8), (120, 11), (132, 11)])
    s.land(tops, far_c)
    s.bar(64, 6, 9, far_c).box(63, 5, 65, 6, far_c)
    far.add(s)
    s = Strip(174)
    tops = curve([(0, 11), (12, 11), (50, 9), (86, 10), (120, 8), (160, 11), (174, 11)])
    s.land(tops, far_c)
    for x in (44, 47, 122, 126, 127):
        s.dot(x, tops[x], WARM_DIM)
    # A wind farm on the long hill: thin towers whose blades turn, and red lights on them that blink together.
    mast = (34, 40, 74)
    turbines = [(x, tops[x] - 6) for x in (60, 72, 84, 96, 108)]
    for x, hub in turbines:
        s.bar(x, hub + 1, tops[x], mast)

    def wind_farm(im, offset, tick):
        lit = tick % 60 < 14
        for n, (x, hub) in enumerate(turbines):
            sx = x - offset
            if not 2 <= sx < W - 2:
                continue
            turn = tick * 2 * math.pi / 75 + n * 1.3
            for blade in range(3):
                a = turn + blade * 2 * math.pi / 3
                for r in (1, 2):
                    put(im, sx + round(r * math.cos(a)), hub + round(r * math.sin(a) * 0.8), mast)
            put(im, sx, hub, (200, 34, 26) if lit else mast)

    far.add(s, wind_farm)

    # Mid: fields; a farmhouse with lit windows, a barn, a wind pump, round bales, a lone tree, hedges.
    mid = Layer("mid", Strip(W).land([12] * W, mid_c, mid_rim))
    farm_wall, farm_roof = (5, 8, 14), (24, 30, 44)

    def field(n, points):
        s = Strip(n)
        tops = curve(points)
        s.land(tops, mid_c, mid_rim)
        return s, tops

    s, tops = field(180, [(0, 12), (10, 12), (50, 10), (96, 11), (140, 10), (170, 12), (180, 12)])
    house(s, 60, tops[62] - 1, 9, 3, farm_wall, farm_roof, ((2, 1, WARM), (6, 1, WARM)))
    house(s, 74, tops[78] - 1, 12, 4, farm_wall, farm_roof)
    round_tree(s, 52, tops[52] - 1, 2, farm_wall, mid_rim)
    for x in (112, 118, 127):
        s.box(x, tops[x] - 2, x + 2, tops[x] - 1, (18, 22, 30))
    mid.add(s)
    s, tops = field(204, [(0, 12), (10, 12), (60, 11), (110, 9), (150, 11), (194, 12), (204, 12)])
    # A wind pump: a lattice tower with a wheel at its head.
    x = 110
    s.bar(x, 4, tops[x] - 1, farm_wall).dot(x - 1, 7, farm_wall).dot(x + 1, 7, farm_wall).dot(x - 1, tops[x] - 1, farm_wall).dot(x + 1, tops[x] - 1, farm_wall)
    for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1), (0, -1), (0, 1), (-1, 0), (1, 0)):
        s.dot(x + dx, 3 + dy, farm_roof)
    s.dot(x + 2, 3, farm_wall).dot(x + 3, 3, farm_wall)
    for x in range(30, 84, 3):
        s.dot(x, tops[x] - 1, farm_wall)
    round_tree(s, 160, tops[160] - 1, 3, farm_wall, mid_rim)
    mid.add(s)
    s, tops = field(168, [(0, 12), (8, 12), (44, 11), (84, 12), (124, 10), (158, 12), (168, 12)])
    house(s, 118, tops[120] - 1, 8, 3, farm_wall, farm_roof, ((5, 1, WARM),))
    # A chapel at the end of the lane: a steeple with a cross, its window lit for evensong.
    ground = max(tops[84:94])
    s.erase(83, 0, 94, ground - 1).land([ground] * 12, mid_c, mid_rim, x0=83)
    house(s, 86, ground - 1, 8, 3, farm_wall, farm_roof, ((2, 1, WARM), (5, 1, WARM)))
    s.box(84, ground - 7, 85, ground - 1, farm_wall).dot(84, ground - 8, farm_wall).dot(85, ground - 8, farm_wall)
    # Moonlight along the steeple's edge and the roof's ridge, so it stands out against the hills; a lamp in the belfry.
    moonlit = (44, 52, 74)
    for y in range(ground - 8, ground):
        s.dot(84, y, moonlit)
    s.dot(85, ground - 5, WARM_DIM)
    s.dot(84, ground - 10, moonlit).dot(84, ground - 9, moonlit).dot(83, ground - 9, moonlit).dot(85, ground - 9, moonlit)
    s.bar(129, tops[129] - 6, tops[129] - 1, farm_wall).box(128, tops[129] - 7, 130, tops[129] - 6, farm_roof)
    for x in range(20, 70, 2):
        if (x // 2) % 5 != 0:
            s.dot(x, tops[x] - 1, farm_wall)
    mid.add(s)
    s, tops = field(150, [(0, 12), (10, 12), (46, 10), (84, 11), (120, 11), (140, 12), (150, 12)])
    # A lane across the fields, and a car driving along it the way the train goes, slower.
    lane = (18, 24, 36)
    for x in range(12, 140):
        s.dot(x, 13, lane)
    for x in (40, 47, 56):
        round_tree(s, x, tops[x] - 1, 2, farm_wall, mid_rim)
    for x in (96, 103):
        s.box(x, tops[x] - 2, x + 2, tops[x] - 1, (18, 22, 30))

    def car(im, offset, tick):
        x = round(16 + tick * 0.15) - offset
        put(im, x - 1, 13, (170, 30, 22))
        for dx in range(3):
            put(im, x + dx, 13, (6, 8, 12))
            put(im, x + dx, 12, (6, 8, 12) if dx else lane)
        put(im, x + 3, 13, (255, 228, 168))
        put(im, x + 4, 13, (96, 86, 56))
        put(im, x + 5, 13, (48, 46, 36))

    mid.add(s, car)

    # Near: the telegraph line, a pole every 36 pixels and the wires swooping between them, all the way.
    def line(n):
        s = Strip(n)
        track(s, bank, rail, tie)
        for x in range(n):
            d = x % 36
            sag = round(12 * (d / 36) * (1 - d / 36))
            s.dot(x, 3 + sag, wire)
        for x in range(0, n, 36):
            s.bar(x, 2, 13, pole)
            for dx in (-2, -1, 1, 2):
                s.dot(x + dx, 3, pole)
            s.dot(x - 2, 2, near_rim).dot(x + 2, 2, near_rim)
        return s

    near = Layer("near", line(W))
    # Cows in the field, behind a fence: two standing, one lying down.
    s = line(144)
    cow = {"k": (16, 14, 14), "W": (96, 92, 86)}
    s.art("""
......k
kkkkkkk
kWWkkWk
kkkkkk.
k.k..k.
""", 30, 12, cow)
    s.art("""
k......
kkkkkkk
kkWWkkk
.kkkkkk
.k..k.k
""", 64, 12, cow)
    s.art("""
.....k
kkWkkk
kkkkk.
""", 104, 12, cow)
    for x in range(10, 130):
        if x % 36 > 2:
            s.dot(x, 12, near_rim if x % 6 == 0 else near_c)
            if x % 6 == 0:
                s.dot(x, 11, near_c).dot(x, 13, near_c)
    near.add(s)
    # A level crossing: the road, the crossed sign, a red lamp, a truck waiting with its lights on.
    s = line(180)
    s.box(80, 13, 104, 13, (16, 18, 24))
    for x in (76, 108):
        s.bar(x, 8, 13, near_c).dot(x - 1, 7, near_rim).dot(x + 1, 7, near_rim).dot(x, 8, near_rim).dot(x - 1, 9, near_rim).dot(x + 1, 9, near_rim)
        s.dot(x, 10, RED)
    s.art("""
.kkkk....
.kWWk....
kkkkkkkkk
kkkkkkkkL
.oo...oo.
""", 114, 13, {"k": (6, 9, 13), "W": (40, 52, 76), "L": LAMP, "o": (2, 3, 4)})
    near.add(s)
    # Trees by the line.
    s = line(108)
    for x, r in ((20, 3), (50, 4), (62, 3), (92, 3)):
        round_tree(s, x, 13, r, near_c, near_rim)
    near.add(s)
    # A halt: a platform, a shelter with a lit window, two lamps, a bench.
    s = line(216)
    s.box(60, 13, 168, 13, (20, 23, 32))
    for x in range(60, 169, 4):
        s.dot(x, 13, (34, 38, 50))
    house(s, 96, 12, 16, 5, (6, 9, 14), (22, 26, 38), ((3, 2, WARM), (4, 2, WARM), (3, 3, WARM), (4, 3, WARM), (11, 2, (40, 52, 76))))
    lamp_post(s, 84, 12, 6, near_c)
    lamp_post(s, 150, 12, 6, near_c)
    s.art("""
k...k
kkkkk
k...k
""", 124, 12, {"k": (10, 13, 18)})
    near.add(s)
    # A signal, and a shed.
    s = line(144)
    s.bar(52, 6, 13, (14, 18, 24)).box(51, 4, 53, 6, (8, 10, 14)).dot(52, 5, GREEN)
    house(s, 90, 13, 11, 3, near_c, near_rim)
    near.add(s)

    return {"id": "plain", "name": "Open Plain", "sky": skies[4], "skies": skies, "far": far, "mid": mid, "near": near, "tone": NIGHT_TONE}


# ---------------------------------------------------------------- land 3: The Coast
