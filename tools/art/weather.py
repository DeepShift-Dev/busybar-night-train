"""Weather: rain and snow on the window, as one file each with a loop and its start and stop sections."""

import math
import random

from PIL import Image

from .draw import W, H, CLEAR


class Weather:
    """
    Rain or snow on the window, as one file with these sections:

        loop        the weather, a loop without a seam
        start       the weather beginning: it ends on the frame before the loop's first, so the app names "loop"
                    with await_previous_end and it carries on without a seam
        stop0..     the weather ending, one section for every `every` frames of the loop: section k begins on
                    the loop's frame k * every, so the app can cut over from the loop at once (to the section
                    nearest the frame the loop is on) and nothing jumps
    """

    def __init__(self, name, loop, count, paint, start, stop, every=4):
        self.name, self.loop, self.count, self.paint = name, loop, count, paint
        self.start, self.stop, self.every = start, stop, every

    def frames(self):
        frames, sections = [], []
        sections.append(("loop", 0, self.loop - 1))
        for t in range(self.loop):
            frames.append(self.paint(t, lambda i: 1.0))
        first = len(frames)
        rnd = random.Random(self.name)
        begin = [rnd.uniform(0, self.start.spread) for _ in range(self.count)]
        for j in range(self.start.length):
            t = j - self.start.length
            frames.append(self.paint(t, lambda i: self.start.shown(i, t, begin[i] - self.start.length, j - begin[i])))
        sections.append(("start", first, len(frames) - 1))
        stops = self.loop // self.every
        for k in range(stops):
            first = len(frames)
            t0 = k * self.every
            end = [rnd.uniform(0, self.stop.spread) for _ in range(self.count)]
            for j in range(self.stop.length):
                t = t0 + j
                frames.append(self.paint(t, lambda i: self.stop.shown(i, t, t0 + end[i], j - end[i])))
            assert frames[-1].getbbox() is None, f"{self.name}: stop{k} does not end empty"
            sections.append((f"stop{k}", first, len(frames) - 1))
        return frames, sections

    def table(self):
        return f"{{ loop: {self.loop}, start: {self.start.length}, stop: {self.stop.length}, every: {self.every}, stops: {self.loop // self.every} }}"


class Change:
    """How the weather begins or ends: over `spread` frames each drop or flake picks its moment; `shown` says how
    much of drop i shows at motion time t, given the motion time of its moment and the frames since it."""

    def __init__(self, length, spread, shown):
        self.length, self.spread, self.shown = length, spread, shown


def rain():
    """
    Rain on the window: fine streaks that slant back as the train runs, and three beads that creep down the glass.
    It begins with drops coming in at the top, a few and then all of them, and beads landing on the glass; it ends
    with each drop falling out of sight at the bottom and not coming back, and the beads gone one by one.
    """
    loop = 80
    rnd = random.Random(7)
    drops = [(rnd.randrange(80), rnd.randrange(20), rnd.choice((1, 2, 2)), rnd.choice((0, 0, 1))) for _ in range(16)]
    beads = [(9, 2, 0), (38, 9, 30), (60, 4, 55)]
    faint, bright, bead = (34, 46, 78), (62, 82, 128), (96, 120, 170)
    count = len(drops) + len(beads)

    def cycle(i, t):
        """How often drop i has come back in at the top by motion time t."""
        _, y0, v, _ = drops[i]
        return (y0 + v * math.floor(t)) // 20

    def paint(t, amount):
        im = Image.new("RGBA", (W, H), CLEAR)
        for i, (x0, y0, v, kind) in enumerate(drops):
            if amount(i) <= 0:
                continue
            x = (x0 - v * t) % 80
            y = (y0 + v * t) % 20
            for k in range(2):
                px, py = x + k, y - k
                if 0 <= px < W and 0 <= py < H:
                    im.putpixel((px, py), ((bright if k == 0 else faint) if kind else faint) + (255,))
        for n, (x, y, phase) in enumerate(beads):
            if amount(len(drops) + n) <= 0:
                continue
            # A bead of water: it stands, then runs four pixels down the glass and is gone.
            f = ((t + phase) % loop) / loop
            dy = 0 if f < 0.5 else min(4, int((f - 0.5) * 16))
            if 0 <= y + dy < H and f < 0.9:
                im.putpixel((x - dy // 2, y + dy), bead + (255,))
        return im

    def begins(i, t, moment, since):
        if i >= len(drops):
            return 1.0 if since >= 0 else 0.0  # a bead lands on the glass
        return 1.0 if since >= 0 and cycle(i, t) > cycle(i, moment) else 0.0  # a drop comes in at the top

    def ends(i, t, moment, since):
        if i >= len(drops):
            return 1.0 if since < 0 else 0.0  # a bead runs off the glass at once
        return 1.0 if since < 0 or cycle(i, t) == cycle(i, moment) else 0.0  # a drop falls out at the bottom

    # Over about two seconds the drops come in, and over about three they go: each drop picks its moment, then
    # finishes falling (at 1 or 2 pixels a frame it takes up to 20 frames to fall out of sight).
    return Weather("rain", loop, count, paint, Change(70, 48, begins), Change(100, 76, ends))


def snowfall():
    """
    Snow past the window: flakes drifting back and down, the nearer ones brighter and quicker. It begins with flakes
    showing out of the dark one by one, faint and then full, and ends the same way backwards.
    """
    loop = 160
    rnd = random.Random(8)
    flakes = [(rnd.randrange(80), rnd.randrange(20), rnd.choice((1, 2, 2)), rnd.choice((4, 8)), rnd.choice((0, 0, 1))) for _ in range(26)]
    faint, bright = (88, 100, 140), (196, 206, 232)
    dark = (40, 46, 70)
    fade = 15

    def paint(t, amount):
        im = Image.new("RGBA", (W, H), CLEAR)
        for i, (x0, y0, slow, fall, kind) in enumerate(flakes):
            a = amount(i)
            if a <= 0:
                continue
            x = (x0 - t // slow) % 80
            y = (y0 + t // fall) % 20
            if x < W and y < H:
                full = bright if kind else faint
                c = full if a >= 1 else (faint if kind and a >= 0.5 else dark)
                im.putpixel((x, y), c + (255,))
        return im

    def begins(i, t, moment, since):
        return max(0.0, min(1.0, since / fade + 1 / fade)) if since >= 0 else 0.0

    def ends(i, t, moment, since):
        return 1.0 if since < 0 else max(0.0, 1.0 - since / fade - 1 / fade)

    return Weather("snowfall", loop, len(flakes), paint, Change(84, 66, begins), Change(84, 66, ends))
