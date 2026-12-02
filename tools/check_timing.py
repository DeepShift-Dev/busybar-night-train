#!/usr/bin/env python3
"""
Checks, from screenshots, that the display shows what the app thinks it shows: that the stretches of scenery
follow each other when the app's timetable says they do.

    python3 tools/check_timing.py <folder of screenshots> <log file>

It needs a check build that logs the timetable; the app itself logs nothing. In src/scenery.ts add, as the last
line of `begin()`:

    console.log(`trace arrive ${next.id} ${now} ${fresh.far.stretch} ${fresh.mid.stretch} ${fresh.near.stretch}`);

and in `follow()`, right after `const next = advance(...)` (it needs FRAME_MS from journey.ts):

    console.log(`trace next ${layer} ${tracks[layer].stretch} ${tracks[layer].until - land[layer][tracks[layer].stretch] * FRAME_MS}`);

Take screenshots with the time before and after each in <folder>/times.txt ("T <name> <before> <after>", seconds
since 1970), save `busy-emulator logs` to the log file, run this, and take the two lines out again. For every screenshot it puts the
picture together from the art (tools/make_art.py) as the timetable says it should be at that moment, and reports
how many of the 1152 pixels differ, at the nearest frame that fits. A layer that had slipped by a stretch, or
that had drifted from the others, would differ in hundreds of pixels at every frame.
"""

import math
import re
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import make_art  # noqa: E402

FRAME = 0.040


def moon_phase(t):
    """The moon drawing at t (seconds since 1970): src/moon.ts, in Python."""
    age = (t - 947182440) / 86400 / 29.530588853  # from the new moon of 6 January 2000, 18:14 UTC
    return int((age - math.floor(age)) * 8 + 0.5) % 8


def main():
    folder, log = Path(sys.argv[1]), Path(sys.argv[2]).read_text()
    lands = {}
    for make in make_art.LANDS:
        land = make()
        lands[land["id"]] = {"sky": land["sky"], "skies": land.get("skies"), **{name: land[name].frames() for name in ("far", "mid", "near")}}
    # The timetable: (time, land) of every arrival, and per layer (time a stretch starts, land, stretch).
    arrivals, plan = [], {"far": [], "mid": [], "near": []}
    land_id = None
    for line in log.split("\n"):
        m = re.search(r"trace arrive (\w+) (\d+) (\d+) (\d+) (\d+)", line)
        if m:
            land_id = m.group(1)
            at = int(m.group(2)) / 1000
            arrivals.append((at, land_id))
            for name, k in zip(("far", "mid", "near"), m.groups()[2:5]):
                plan[name].append((at, land_id, int(k)))
        m = re.search(r"trace next (\w+) (\d+) (\d+)", line)
        if m and land_id:
            plan[m.group(1)].append((int(m.group(3)) / 1000, land_id, int(m.group(2))))

    def expected(t):
        arrived = [a for a in arrivals if a[0] <= t]
        if not arrived:
            return None
        at, land_id = arrived[-1]
        land = lands[land_id]
        # The sky with tonight's moon, worked out as src/moon.ts does.
        sky = land["skies"][moon_phase(t)] if land["skies"] else land["sky"]
        im = sky[int((t - at) / FRAME) % len(sky)].copy()
        for name in ("far", "mid", "near"):
            started = [p for p in plan[name] if p[0] <= t and p[1] == land_id and p[0] >= at]
            if not started:
                return None
            start, _, k = started[-1]
            frames, sections = land[name]
            _, first, last = sections[k]
            im.alpha_composite(frames[first + int((t - start) / FRAME) % (last - first + 1)])
        return im.convert("RGB")

    worst = 0
    for line in (folder / "times.txt").read_text().split("\n"):
        if not line.startswith("T "):
            continue
        _, name, before, after = line.split()
        shot = Image.open(folder / f"{name}.png").convert("RGB")
        best = None
        for step in range(-12, 13):
            t = float(after) + step * FRAME
            want = expected(t)
            if want is None:
                continue
            seen, wanted = shot.tobytes(), want.tobytes()
            differ = sum(1 for i in range(0, len(seen), 3) if seen[i : i + 3] != wanted[i : i + 3])
            if best is None or differ < best[0]:
                best = (differ, step)
        if best is None:
            print(f"{name}: no timetable for this moment")
            continue
        worst = max(worst, best[0])
        print(f"{name}: {best[0]:4d} of 1152 pixels differ at {best[1] * 40:+5d} ms from the screenshot's end ({float(after) - arrivals[0][0]:6.1f} s after the first arrival)")
    print(f"worst: {worst} pixels")


if __name__ == "__main__":
    main()
