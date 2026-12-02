"""
The opening: you step into your own private car, a lounge panelled in dark wood, lit by lamps. You walk past the sofa
to the booth by the window, sit down at its polished table, where a cup of coffee is steaming beside a little lamp, look at the
coffee a moment, then turn to the window and lean in, and the window opens onto the land. Played once, over
everything, when the app starts.

The car is built in metres and every frame is seen from where your eyes are at that moment (a small ray caster), so
the booth, the lamps and the curtains keep their places as you move. Your window is clear glass: the land, already
rolling under this animation, shows through it, and the last frame is clear all over.

Car coordinates: x across (the windows at x = -1.3 and +1.3), y up from the floor, z along the car in the way it
goes. The booth stands against the right-hand wall; you sit facing the way of travel.
"""

import math

from PIL import Image

from .draw import W, H, CLEAR

# The car.
HALF = 1.3          # half its width
ROOF = 2.25
BACK_END, FAR_END = -0.5, 7.2
SILL, LINTEL = 0.8, 1.58                 # the windows' bottom and top
WINDOW = 0.48                            # half a window's width
BOOTH = 3.0                              # where the booth's table stands, along the car
WINDOWS = {1: (BOOTH, 5.6), -1: (1.4, 3.6, 5.6)}   # the windows' middles on the right and left walls
TABLE_Y = 0.76
CUP = (HALF - 0.42, BOOTH - 0.16)        # the cup on its saucer, near your side of the table
CUP_R, CUP_TOP = 0.04, 0.85
LAMP_AT = (HALF - 0.2, BOOTH + 0.2)      # the table lamp, at the far side of the table
SCONCES = [(side, z) for side, zs in ((1, (1.6, 4.3)), (-1, (2.5, 4.6))) for z in zs]
CEILING_LAMPS = (1.2, 3.4, 5.6)

# Its colours: mahogany, burgundy velvet, brass and lamplight.
WOOD = (76, 34, 22)
WOOD_DARK = (52, 26, 16)
PANEL_LINE = (108, 62, 36)
RAIL = (156, 118, 62)
UPPER = (104, 80, 54)
CEILING = (118, 102, 78)
BRASS = (186, 146, 70)
LAMP = (255, 222, 150)
SHADE = (240, 196, 120)
VELVET = (110, 26, 40)
VELVET_DARK = (74, 16, 28)
TABLE_TOP = (84, 42, 24)
TABLE_SHINE = (128, 72, 40)
CHINA = (236, 232, 222)
SAUCER = (228, 224, 214)
COFFEE = (62, 36, 20)
CURTAIN = (30, 70, 52)
TIE = (196, 156, 70)
GLASS = (8, 12, 26)
PASSING = (90, 80, 60)
CARPET = (82, 20, 28)
CARPET_SPOT = (100, 30, 34)
BORDER = (140, 104, 48)
BOARDS = (46, 26, 18)
DOOR = (66, 34, 20)
DOOR_GLASS = (150, 128, 88)
STEAM = (226, 220, 206)

FX = 11.0             # focal length, in pixels, when nothing draws your eye
SAMPLES = 3           # rays per pixel along each side


def _solids():
    """Everything standing in the car: boxes (x0, x1, y0, y1, z0, z1, kind) and upright cylinders (cx, cz, r, y0, y1,
    kind)."""
    boxes, cylinders = [], []
    # The booth: two benches facing over a polished table, against the right-hand wall.
    inner = HALF - 0.95
    for facing in (-1, 1):
        near = BOOTH + facing * 0.45
        far = BOOTH + facing * 0.95
        back = BOOTH + facing * 1.05
        boxes.append((inner, HALF - 0.02, 0.0, 0.45, *sorted((near, far)), "seat"))
        boxes.append((inner, HALF - 0.02, 0.0, 1.25, *sorted((far, back)), "bench"))
    boxes.append((HALF - 0.72, HALF - 0.02, TABLE_Y - 0.05, TABLE_Y, BOOTH - 0.32, BOOTH + 0.32, "table"))
    boxes.append((HALF - 0.42, HALF - 0.32, 0.0, TABLE_Y - 0.12, BOOTH - 0.05, BOOTH + 0.05, "wood"))
    # The sofa along the left-hand wall, and a little round table by it with a lamp.
    boxes.append((-HALF + 0.02, -HALF + 0.62, 0.0, 0.42, 0.6, 2.3, "seat"))
    boxes.append((-HALF + 0.02, -HALF + 0.2, 0.0, 0.95, 0.6, 2.3, "bench"))
    cylinders.append((-HALF + 0.3, 2.7, 0.2, 0.0, 0.6, "wood"))
    cylinders.append((-HALF + 0.3, 2.7, 0.03, 0.6, 0.85, "brass"))
    cylinders.append((-HALF + 0.3, 2.7, 0.12, 0.85, 1.0, "shade"))
    # On the booth's table: the lamp, and the cup on its saucer.
    lx, lz = LAMP_AT
    cylinders.append((lx, lz, 0.05, TABLE_Y, TABLE_Y + 0.03, "brass"))
    cylinders.append((lx, lz, 0.012, TABLE_Y + 0.03, TABLE_Y + 0.25, "brass"))
    cylinders.append((lx, lz, 0.085, TABLE_Y + 0.24, TABLE_Y + 0.36, "shade"))
    cx, cz = CUP
    cylinders.append((cx, cz, 0.075, TABLE_Y, TABLE_Y + 0.012, "saucer"))
    cylinders.append((cx, cz, CUP_R, TABLE_Y + 0.012, CUP_TOP, "cup"))
    boxes.append((cx + CUP_R - 0.005, cx + CUP_R + 0.022, 0.785, 0.83, cz - 0.008, cz + 0.008, "china"))
    # Lamps on the walls between the windows: a brass bracket and a glowing glass.
    for side, z in SCONCES:
        x0, x1 = sorted((side * HALF, side * (HALF - 0.08)))
        boxes.append((x0, x1, 1.66, 1.8, z - 0.05, z + 0.05, "sconce"))
        boxes.append((x0, x1, 1.6, 1.66, z - 0.02, z + 0.02, "brass"))
    return boxes, cylinders


BOXES, CYLINDERS = _solids()
LIGHTS = [(LAMP_AT[0], TABLE_Y + 0.3, LAMP_AT[1]), (-HALF + 0.3, 0.92, 2.7)] + [
    (side * (HALF - 0.1), 1.73, z) for side, z in SCONCES] + [(0.0, ROOF, z) for z in CEILING_LAMPS]


def _hit_box(o, d, box, best):
    x0, x1, y0, y1, z0, z1, _ = box
    tmin, tmax, axis = 1e-4, best, None
    for k, (lo, hi) in enumerate(((x0, x1), (y0, y1), (z0, z1))):
        if abs(d[k]) < 1e-9:
            if o[k] < lo or o[k] > hi:
                return None
            continue
        ta, tb = (lo - o[k]) / d[k], (hi - o[k]) / d[k]
        if ta > tb:
            ta, tb = tb, ta
        if ta > tmin:
            tmin, axis = ta, k
        if tb < tmax:
            tmax = tb
        if tmin > tmax:
            return None
    if axis is None:
        return None
    return tmin, ("x", "y", "z")[axis]


def _hit_cylinder(o, d, cyl, best):
    """Where a ray meets an upright cylinder: (distance, "side" or "top"), or None if not before `best`."""
    cx, cz, r, y0, y1, _ = cyl
    hit = None
    ox, oz = o[0] - cx, o[2] - cz
    a = d[0] * d[0] + d[2] * d[2]
    if a > 1e-12:
        b = ox * d[0] + oz * d[2]
        c = ox * ox + oz * oz - r * r
        disc = b * b - a * c
        if disc >= 0:
            t = (-b - math.sqrt(disc)) / a
            if 1e-4 < t < best and y0 <= o[1] + d[1] * t <= y1:
                best, hit = t, (t, "side")
    if abs(d[1]) > 1e-9:
        for y, face in ((y1, "top"), (y0, "bottom")):
            t = (y - o[1]) / d[1]
            if 1e-4 < t < best:
                px, pz = ox + d[0] * t, oz + d[2] * t
                if px * px + pz * pz <= r * r:
                    best, hit = t, (t, face)
    return hit


def _inside(o, d):
    """Where a ray from inside the car meets its walls, floor, ceiling or ends: (distance, which)."""
    best, which = 1e9, None
    for k, lo, hi, names in ((0, -HALF, HALF, ("left", "right")), (1, 0.0, ROOF, ("floor", "roof")), (2, BACK_END, FAR_END, ("rear", "end"))):
        if d[k] > 1e-9:
            t = (hi - o[k]) / d[k]
            if t < best:
                best, which = t, names[1]
        elif d[k] < -1e-9:
            t = (lo - o[k]) / d[k]
            if t < best:
                best, which = t, names[0]
    return best, which


def _wall(p, side, tick, open_glass):
    """The colour of a side wall at point p; None for your window's clear glass."""
    y, z = p[1], p[2]
    if y < 0.1:
        return WOOD_DARK
    if y > 1.9:
        return RAIL if y < 1.94 else UPPER
    for middle in WINDOWS[side]:
        f = z - middle
        if abs(f) > WINDOW + 0.16:
            continue
        # Curtains hang either side of the window, tied back with a gold cord, under a valance across the top.
        if LINTEL <= y <= 1.76:
            return TIE if y < LINTEL + 0.02 else CURTAIN
        if abs(f) > WINDOW and 0.62 < y < LINTEL:
            return TIE if abs(y - 1.0) < 0.025 else CURTAIN
        if abs(f) <= WINDOW and SILL <= y <= LINTEL:
            if abs(f) > WINDOW - 0.04 or y < SILL + 0.04 or y > LINTEL - 0.04:
                return BRASS if y < SILL + 0.04 else WOOD_DARK
            if side > 0 and middle == BOOTH and open_glass(p):
                return None
            # The night outside, and a light going by now and then.
            run = z * 12 + tick * 1.6
            if (math.floor(run) * 37 + (1 if side > 0 else 5) * 11) % 53 == 0 and 1.0 < y < 1.3:
                return PASSING
            return GLASS
    if abs(y - (SILL - 0.04)) < 0.03:
        return RAIL
    if y < SILL:
        # Wainscot panels, each with a lighter moulding round it.
        u = (z + 10) % 0.6
        return PANEL_LINE if u < 0.025 or abs(y - 0.16) < 0.02 or abs(y - SILL + 0.12) < 0.02 else WOOD
    return WOOD


def _surface(o, d, tick, open_glass):
    """The colour a ray sees, the point it sees and how far away it is; colour None for clear glass."""
    t, which = _inside(o, d)
    kind, face = which, None
    for box in BOXES:
        hit = _hit_box(o, d, box, t)
        if hit is not None:
            t, face = hit
            kind = box[6]
    for cyl in CYLINDERS:
        hit = _hit_cylinder(o, d, cyl, t)
        if hit is not None:
            t, face = hit
            kind = cyl[5]
    p = (o[0] + d[0] * t, o[1] + d[1] * t, o[2] + d[2] * t)
    if kind == "seat":
        return (VELVET if face == "y" else VELVET_DARK), p, t
    if kind == "bench":
        # The booth's ends are carved wood; the side you lean on is velvet, with a brass rail along the top.
        if face == "x" and p[0] < HALF - 0.9:
            return (WOOD if p[1] < 1.2 else BRASS), p, t
        if face == "y":
            return BRASS, p, t
        return (VELVET if p[1] > 0.45 else VELVET_DARK), p, t
    if kind == "table":
        if face != "y":
            return WOOD_DARK, p, t
        # Polished mahogany with a brass edge; the lamp's light lies on it in a soft pool.
        if p[0] < HALF - 0.7 or abs(p[2] - BOOTH) > 0.3:
            return RAIL, p, t
        glow = math.hypot(p[0] - LAMP_AT[0], p[2] - LAMP_AT[1])
        return (TABLE_SHINE if glow < 0.16 else TABLE_TOP), p, t
    if kind == "wood":
        return (WOOD if face != "top" else PANEL_LINE), p, t
    if kind == "brass":
        return BRASS, p, t
    if kind == "shade":
        return (SHADE if face == "side" else LAMP), p, t
    if kind == "sconce":
        return LAMP, p, t
    if kind in ("china",):
        return CHINA, p, t
    if kind == "saucer":
        return SAUCER, p, t
    if kind == "cup":
        if face == "top":
            # Coffee, with a rim of white china round it.
            r = math.hypot(p[0] - CUP[0], p[2] - CUP[1])
            return (CHINA if r > CUP_R - 0.009 else COFFEE), p, t
        # Round: lit from the aisle's lamps, a little in shadow towards the window.
        nx = (p[0] - CUP[0]) / CUP_R
        lit = 0.74 - 0.14 * max(-1.0, min(1.0, nx))
        return tuple(round(v * lit) for v in CHINA), p, t
    if kind in ("left", "right"):
        return _wall(p, 1 if kind == "right" else -1, tick, open_glass), p, t
    if kind == "roof":
        for z in CEILING_LAMPS:
            r = math.hypot(p[0], (p[2] - z) * 0.8)
            if r < 0.13:
                return LAMP, p, t
            if r < 0.19:
                return BRASS, p, t
        return (RAIL if abs(p[0]) > HALF - 0.1 else CEILING), p, t
    if kind == "floor":
        a = abs(p[0])
        if a > HALF - 0.12:
            return BOARDS, p, t
        if a > HALF - 0.2:
            return BORDER, p, t
        spot = (math.floor(p[0] * 5 + p[2] * 5) + math.floor(p[0] * 5 - p[2] * 5)) % 3 == 0
        return (CARPET_SPOT if spot else CARPET), p, t
    if kind == "end":
        # The door at the far end: wood, with an etched glass light and a brass handle.
        if abs(p[0]) < 0.36 and p[1] < 2.0:
            if 1.0 < p[1] < 1.75 and abs(p[0]) < 0.24:
                return DOOR_GLASS, p, t
            if 0.95 < p[1] < 1.02 and 0.24 < p[0] < 0.32:
                return BRASS, p, t
            return DOOR, p, t
        if p[1] > 1.9:
            return UPPER, p, t
        return (RAIL if abs(p[1] - (SILL - 0.04)) < 0.03 else WOOD), p, t
    return WOOD_DARK, p, t


GLOWING = (LAMP, SHADE, PASSING, DOOR_GLASS)


def _shade(c, p, t):
    """Farther is darker, and near a lamp it is brighter; the lamps themselves glow as they are."""
    if c in GLOWING:
        return c
    near = sum(math.exp(-((p[0] - lx) ** 2 + (p[1] - ly) ** 2 + (p[2] - lz) ** 2) / 0.35) for lx, ly, lz in LIGHTS)
    f = (0.72 + 0.5 * min(1.0, near)) / (1.0 + 0.12 * t)
    return tuple(min(255, round(v * f)) for v in c)


def _camera(yaw, pitch):
    return math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch)


def _project(point, eye, yaw, pitch, fx):
    """Where a point of the car shows on the display, (x, y) in pixels, or None if behind you."""
    cy, sy, cp, sp = _camera(yaw, pitch)
    wx, wy, wz = (point[k] - eye[k] for k in range(3))
    dx = wx * cy - wz * sy
    dz = wx * sy + wz * cy
    v = wy * cp + dz * sp
    f = -wy * sp + dz * cp
    if f < 0.02:
        return None
    return W / 2 + dx / f * fx, H / 2 - v / f * fx


def _steam(im, eye, yaw, pitch, fx, tick):
    """Steam rising from the coffee: two thin wisps that curl, drift apart and fade as they rise."""
    px = im.load()
    steps = 22
    for wisp in range(2):
        for k in range(steps):
            h = (k / steps) * 0.2
            phase = tick * 0.14 + wisp * 2.6 - k * 0.42
            sway = 0.01 * math.sin(phase) * (0.3 + k / 8) + (wisp - 0.5) * (0.01 + h * 0.12)
            at = _project((CUP[0] + sway, CUP_TOP + 0.01 + h, CUP[1] + 0.006 * math.cos(phase)), eye, yaw, pitch, fx)
            if at is None:
                continue
            x, y = int(at[0]), int(at[1])
            if not (0 <= x < W and 0 <= y < H) or px[x, y][3] == 0:
                continue
            a = 0.75 * (1 - k / steps) * (0.55 + 0.45 * math.sin(phase * 0.7) ** 2)
            # Each wisp is soft: a little of it spreads to the pixel beside.
            for xx, share in ((x, a), (x + (1 if at[0] - x > 0.5 else -1), a * 0.4)):
                if 0 <= xx < W and px[xx, y][3]:
                    r, g, b, _ = px[xx, y]
                    px[xx, y] = tuple(round(c + (s - c) * share) for c, s in zip((r, g, b), STEAM)) + (255,)


def frame(eye, yaw, pitch, tick, open_glass=lambda p: False, fx=FX):
    """The car seen from `eye` (x, y, z), turned `yaw` radians to the right and `pitch` down, `fx` pixels to a unit."""
    cy, sy, cp, sp = _camera(yaw, pitch)
    im = Image.new("RGBA", (W, H), CLEAR)
    px = im.load()
    for j in range(H):
        for i in range(W):
            acc = [0, 0, 0]
            clear = 0
            for sj in range(SAMPLES):
                for si in range(SAMPLES):
                    u = (i + (si + 0.5) / SAMPLES - W / 2) / fx
                    v = -(j + (sj + 0.5) / SAMPLES - H / 2) / fx
                    # Looking along z, then pitched down, then turned to the right.
                    dy, dz = v * cp - sp, v * sp + cp
                    d = (u * cy + dz * sy, dy, -u * sy + dz * cy)
                    c, p, t = _surface(eye, d, tick, open_glass)
                    if c is None:
                        clear += 1
                        continue
                    c = _shade(c, p, t)
                    for k in range(3):
                        acc[k] += c[k]
            n = SAMPLES * SAMPLES
            if clear * 2 > n:
                continue
            seen = n - clear
            px[i, j] = tuple(round(a / seen) for a in acc) + (255,)
    _steam(im, eye, yaw, pitch, fx, tick)
    return im


def ease(f):
    return (1 - math.cos(max(0.0, min(1.0, f)) * math.pi)) / 2


def boarding():
    """The opening's frames."""
    seat = (HALF - 0.45, BOOTH - 0.62)   # where your eyes are over your place in the booth
    # (frames, from, to, walking): eye x, eye y, eye z, yaw in degrees, pitch in degrees, focal length.
    door = (0.0, 1.6, -0.25, 0.0, 4.0, FX)
    by_booth = (0.0, 1.6, 1.95, 14.0, 7.0, FX)
    stepping_in = (0.42, 1.45, 2.25, 42.0, 12.0, FX)
    seated = (seat[0], 1.15, seat[1], 2.0, 16.0, FX)
    the_cup = (seat[0], 1.06, seat[1] + 0.06, 3.0, 29.0, 32.0)
    turned = (seat[0] + 0.1, 1.16, seat[1] + 0.1, 62.0, 2.0, FX)
    leaned = (HALF - 0.08, 1.15, BOOTH - 0.1, 88.0, 0.0, FX)
    plan = [
        (12, door, door, False),
        (46, door, by_booth, True),
        (16, by_booth, stepping_in, False),
        (20, stepping_in, seated, False),
        (20, seated, the_cup, False),
        (28, the_cup, the_cup, False),
        (28, the_cup, turned, False),
        (24, turned, leaned, False),
    ]
    frames = []
    tick = 0
    opening = None  # the frame your window begins to clear on
    for count, a, b, walking in plan:
        for k in range(count):
            f = ease((k + 1) / count) if a is not b else 1.0
            x, y, z, yaw, pitch, fx = (a[n] + (b[n] - a[n]) * f for n in range(6))
            if walking:
                # A step every half second: the eyes rise and fall a little.
                y += 0.025 * abs(math.sin(tick * math.pi / 12.5))
            if a is the_cup and b is turned and opening is None:
                opening = tick + 10
            if opening is None or tick < opening:
                glass = lambda p: False
            else:
                # Your window clears over a few frames, in a scattered order, so it does not blink on.
                step = (tick - opening) / 2
                glass = lambda p, step=step: (int(p[1] * 97) * 31 + int(p[2] * 89) * 17) % 8 < step
            frames.append(frame((x, y, z), math.radians(yaw), math.radians(pitch), tick, glass, fx))
            tick += 1
    # The window fills the display, and then there is only the land.
    frames.append(Image.new("RGBA", (W, H), CLEAR))
    return frames
