"""The drawing tools: the display's size, the shared colors, Strip to paint on, and the helpers the lands are made of."""

import math
import random

from PIL import Image


FPS = 25
W, H = 72, 16
CLEAR = (0, 0, 0, 0)

# The colors the lands share.
WARM = (255, 186, 84)      # a lit window
WARM_DIM = (150, 104, 44)  # a lit window far away
COOL = (120, 160, 220)     # a screen, a cold lamp
LAMP = (255, 214, 130)     # a street lamp
GREEN = (60, 220, 120)     # a signal that says go
RED = (220, 50, 40)

# The night lands (Pine Hills, Open Plain, the Coast, Old Town) are drawn dark, and their files lift the dark colors
# by up to 1.7 times (pack.toned: black stays black, the brightest lights stay as they are), so their details read.
NIGHT_TONE = 1.7


class Strip:
    """A piece of scenery: a picture H pixels high and as long as it needs to be."""

    def __init__(self, length, height=H):
        self.length = length
        self.height = height
        self.im = Image.new("RGBA", (length, height), CLEAR)
        self.p = self.im.load()

    def dot(self, x, y, c, a=255):
        if 0 <= x < self.length and 0 <= y < self.height:
            self.p[x, y] = (c[0], c[1], c[2], a)
        return self

    def bar(self, x, y0, y1, c):
        for y in range(y0, y1 + 1):
            self.dot(x, y, c)
        return self

    def box(self, x0, y0, x1, y1, c):
        for x in range(x0, x1 + 1):
            self.bar(x, y0, y1, c)
        return self

    def erase(self, x0, y0, x1, y1):
        for x in range(max(0, x0), min(self.length, x1 + 1)):
            for y in range(max(0, y0), min(self.height, y1 + 1)):
                self.p[x, y] = CLEAR
        return self

    def art(self, rows, x, y, pal):
        """Paints a picture written as rows of letters, its lowest row at y; '.' leaves what is there."""
        rows = rows.strip("\n").split("\n")
        top = y - len(rows) + 1
        for j, row in enumerate(rows):
            for i, letter in enumerate(row):
                if letter != ".":
                    self.dot(x + i, top + j, pal[letter])
        return self

    def land(self, tops, c, rim=None, x0=0, bottom=H - 1):
        """Ground: from each column's top row down to the bottom; its top pixel in `rim`."""
        for i, top in enumerate(tops):
            self.bar(x0 + i, top, bottom, c)
            if rim is not None:
                self.dot(x0 + i, top, rim)
        return self


def curve(points, smooth=True):
    """The row of the ground's top for every x in [0, last x): straight or rounded between the points given."""
    out = []
    for (xa, ya), (xb, yb) in zip(points, points[1:]):
        for x in range(xa, xb):
            f = (x - xa) / (xb - xa)
            if smooth:
                f = (1 - math.cos(f * math.pi)) / 2
            out.append(round(ya + (yb - ya) * f))
    return out


def wander(rnd, n, base, lo, hi, gap=(14, 30), edge=10):
    """Points for curve(): from `base`, up and down between rows lo (the highest) and hi, and back to base at n."""
    pts = [(0, base), (edge // 2, base)]
    x = edge + rnd.randint(0, 6)
    while x < n - edge - 6:
        pts.append((x, rnd.randint(lo, hi)))
        x += rnd.randint(*gap)
    pts += [(n - edge // 2, base), (n, base)]
    return pts


def peaks(n, base, specs, seed):
    """Mountains: a peak with straight, slightly uneven flanks for each (middle x, top row, half width)."""
    r = random.Random(seed)
    tops = [float(base)] * n
    for cx, top, half in specs:
        for x in range(max(0, cx - half), min(n, cx + half + 1)):
            tops[x] = min(tops[x], top + (base - top) * abs(x - cx) / half)
    out = []
    for v in tops:
        if v < base - 0.5:
            v += r.choice((0, 0, 0, 0.5, -0.5))
        out.append(min(base, round(v)))
    # Every stretch starts and ends on the plain ground of its junction.
    out[0] = out[-1] = base
    return out


def massif(n, seed, high, low=8, edge=12):
    """Specs for peaks(): a range of mountains from one end of a stretch to the other, the highest reaching row `high`."""
    r = random.Random(seed)
    specs = []
    x = edge + r.randint(0, 6)
    while x < n - edge:
        top = r.randint(high, low)
        specs.append((x, top, r.randint(8, 13) + (low - top)))
        x += r.randint(9, 17)
    return specs


def snowcap(s, tops, line, snow, deep=2):
    """Snow on what stands above row `line`: deeper the higher, its lower edge uneven."""
    for x, top in enumerate(tops):
        if top <= line:
            depth = min(deep, (line - top) // 2) + (1 if (x * 7) % 3 == 0 else 0)
            for y in range(top, top + depth + 1):
                s.dot(x, y, snow)


def house(s, x, ground, w, h, wall, roof, lights=()):
    """A house standing on row `ground`: w wide, walls h high, a pitched roof; lights are (dx, rows above ground, color)."""
    s.box(x, ground - h + 1, x + w - 1, ground, wall)
    for i in range((w + 1) // 2):
        for xx in range(x + i, x + w - i):
            s.dot(xx, ground - h - i, roof)
    for dx, up, c in lights:
        s.dot(x + dx, ground - up, c)


def lamp_post(s, x, base, top, pole, lamp=LAMP, halo=(84, 64, 32)):
    """A lamp on a post: its light at row `top`, a faint glow around it."""
    s.bar(x, top + 1, base, pole)
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (-1, 1), (1, 1)):
        s.dot(x + dx, top + dy, halo)
    s.dot(x, top, lamp)


def together(*painters):
    """Several of a stretch's living details as one: each paints the frame in turn."""
    def paint(im, offset, tick):
        for painter in painters:
            painter(im, offset, tick)
    return paint


def put(im, x, y, c):
    """A pixel on a frame, if it is on the display."""
    if 0 <= x < W and 0 <= y < H:
        im.putpixel((x, y), tuple(c[:3]) + (255,))


def flip(seed, period, share):
    """For windows that go on and off: whether window `seed` differs from how it was drawn during period `period`."""
    return random.Random(seed * 7919 + period).random() < share


def pine(s, cx, base, h, dark, rim=None, snow=None):
    """A fir: a trunk pixel at `base`, then h rows of boughs in tiers."""
    saw = [0, 1, 1, 2, 1, 2, 3, 2, 3, 4, 3, 4, 5, 4, 5, 6]
    s.dot(cx, base, dark)
    for i in range(h):
        y = base - h + i
        half = min(saw[min(i, len(saw) - 1)], 1 + h // 3)
        for dx in range(-half, half + 1):
            s.dot(cx + dx, y, dark)
        if rim is not None and half > 0:
            s.dot(cx - half, y, rim)
        if snow is not None and (i == 0 or (half > 0 and saw[min(i + 1, len(saw) - 1)] < half)):
            # Snow lies on the tip and on the shoulders of each tier.
            s.dot(cx - half, y, snow)
            if half > 1:
                s.dot(cx - half + 1, y, snow)


def round_tree(s, cx, base, r, dark, rim=None):
    """A leafy tree: a trunk and a round crown."""
    s.bar(cx, base - 2, base, dark)
    cy = base - 2 - r
    for dy in range(-r, r + 1):
        half = round(math.sqrt(max(0, r * r - dy * dy)) + 0.2)
        for dx in range(-half, half + 1):
            s.dot(cx + dx, cy + dy, dark)
        if rim is not None and dy < 0:
            s.dot(cx - half, cy + dy, rim)


def sky(top, bottom):
    """A night sky: from `top` at the top row to `bottom` at the horizon, in four bands."""
    im = Image.new("RGBA", (W, H), CLEAR)
    for y in range(H):
        f = (y // 4) / 3
        c = tuple(round(top[i] + (bottom[i] - top[i]) * f) for i in range(3))
        for x in range(W):
            im.putpixel((x, y), c + (255,))
    return im


def stars(rnd, count, rows=(0, 8), keep_out=None):
    """Places for stars: (x, y, brightness 0..1, the frame it twinkles at or None)."""
    out = []
    while len(out) < count:
        x, y = rnd.randint(0, W - 1), rnd.randint(*rows)
        if keep_out and keep_out[0] - 2 <= x <= keep_out[2] + 2 and keep_out[1] - 1 <= y <= keep_out[3] + 1:
            continue
        if any(abs(x - s[0]) < 3 and abs(y - s[1]) < 2 for s in out):
            continue
        out.append((x, y, rnd.choice((0.35, 0.5, 0.5, 0.75, 1.0)), None))
    return out


# Where the clock goes on the sky (src/views.ts, clockOf): its widest time, "12:59p", is 20 px, on rows 1 to 5, with
# its shadow a pixel down and right. These boxes take a pixel more all round.
CLOCK_BOX = {"left": (0, 0, 23, 7), "right": (48, 0, 71, 7)}


def clear_of_clock(star_list, side):
    """The stars without those behind the clock's corner, so the time reads on a plain sky (a play-test note). The rest
    stay exactly where they were."""
    x0, y0, x1, y1 = CLOCK_BOX[side]
    return [s for s in star_list if not (x0 <= s[0] <= x1 and y0 <= s[1] <= y1)]


def sky_frames(base, star_list, frames=250, twinklers=7, seed=1, extra=None):
    """The sky as a loop: the stars shine, and now and then one dims for a moment."""
    rnd = random.Random(seed)
    chosen = rnd.sample(range(len(star_list)), min(twinklers, len(star_list)))
    starts = {i: rnd.randrange(0, frames - 30) for i in chosen}
    out = []
    for t in range(frames):
        im = base.copy()
        for i, (x, y, b, _) in enumerate(star_list):
            if i in starts and 0 <= t - starts[i] < 24:
                # Dims and comes back, over a second.
                b = b * (0.35 + 0.65 * abs(12 - (t - starts[i])) / 12)
            im.putpixel((x, y), (round(70 + 150 * b), round(80 + 150 * b), round(120 + 135 * b), 255))
        if extra is not None:
            extra(im, t)
        out.append(im)
    return out


def moon(im, x, y, r, c=(236, 228, 196), shade=None, bite=None):
    """A moon with its middle at (x, y). `bite`: how far a shadow of the sky's color covers it, for a crescent."""
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dx * dx + dy * dy <= r * r + r * 0.6:
                inside = bite is not None and (dx - bite) ** 2 + dy * dy <= r * r + r * 0.6
                if not inside:
                    im.putpixel((x + dx, y + dy), c + (255,))
    if shade:
        for dx, dy in shade:
            im.putpixel((x + dx, y + dy), (190, 182, 160, 255))


# The moon is drawn in eight phases; the app shows tonight's (src/moon.ts). 0 is new, 2 the first quarter, 4 full,
# 6 the last quarter. Lit on the right while it waxes, on the left while it wanes, as seen from the north.
PHASES = 8
EARTHSHINE = (24, 28, 50)  # the moon's dark part: just there against the sky, as on a clear night


def illumination(phase):
    """How much of the moon is lit in a phase, from 0 (new) to 1 (full)."""
    return (1 - math.cos(phase * 2 * math.pi / PHASES)) / 2


def phased_moon(im, x, y, r, phase, c=(236, 228, 196)):
    """A moon with its middle at (x, y) in one of PHASES phases: the same disc as moon(), lit only where the sun is."""
    angle = phase * 2 * math.pi / PHASES
    radius = r + 0.5
    steps = 4
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dx * dx + dy * dy > r * r + r * 0.6:
                continue
            lit = 0
            for sy in range(steps):
                for sx in range(steps):
                    nx = (dx + (sx + 0.5) / steps - 0.5) / radius
                    ny = (dy + (sy + 0.5) / steps - 0.5) / radius
                    w = math.sqrt(max(0.0, 1 - ny * ny))
                    if (angle <= math.pi and nx >= w * math.cos(angle)) or (angle > math.pi and nx <= -w * math.cos(angle)):
                        lit += 1
            # Whole pixels, lit or not: a soft in-between tone reads as a seam on so small a moon.
            im.putpixel((x + dx, y + dy), (c if lit * 2 > steps * steps else EARTHSHINE) + (255,))


def phased_skies(base, at, star_list, extra_for=None, **kw):
    """A sky loop for every phase of the moon, the moon at `at` (x, y, r). extra_for(phase) gives the loop's extra."""
    out = []
    for phase in range(PHASES):
        im = base.copy()
        phased_moon(im, *at, phase)
        out.append(sky_frames(im, star_list, extra=extra_for(phase) if extra_for else None, **kw))
    return out


def track(s, dark, rail, tie, x0=0, x1=None):
    """The bottom two rows of the near layer: the bank, and the next track's rail with a sleeper every 6 pixels."""
    for x in range(x0, s.length if x1 is None else x1):
        s.dot(x, 14, tie if x % 6 == 0 else dark)
        s.dot(x, 15, rail)
