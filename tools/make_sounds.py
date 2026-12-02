#!/usr/bin/env python3
"""
Makes Night Train's sounds: every .snd under src/sounds.

    python3 tools/make_sounds.py

A .snd file is plain sound samples with no header: 16-bit, little-endian, one channel, 44100 a second (what the
BUSY Bar firmware's own converter, scripts/audio.py, writes). Both sounds are computed here from sine waves and
noise; nothing is recorded or sampled.

whistle  a steam whistle heard from inside the train: three notes sounding together, breathy, one long call
         that swells gently and dies away; soft-edged and fairly quiet (WHISTLE_LOUD_DB).
rails    the wheels on the rail joints: two soft knocks, a pause, two more, over a low rumble. The app plays it
         again as it ends, so its length is a whole number of the rhythm's bars and its ends are faded.
"""

import math
import random
import struct
from pathlib import Path

RATE = 44100
APP = Path(__file__).resolve().parent.parent
OUT = APP / "src/sounds"
TABLE = APP / "src/lengths.ts"


# The whistle is soft-edged and quiet, chosen in play-testing: a slow, rounded start (0.22 s), soft overtones, the edge
# taken off with a gentle low-pass, and -21.0 dB at its loudest 100 ms, level with the rails.
WHISTLE_LOUD_DB = -21.0


def whistle(seconds=1.7):
    count = int(RATE * seconds)
    rnd = random.Random(3)
    notes = (392.0, 466.2, 587.3)
    out = []
    breath = 0.0
    smooth = 0.0
    for i in range(count):
        t = i / RATE
        # It swells gently, holds, and dies away over the last half second.
        rise = min(1.0, t / 0.22)
        envelope = (1 - math.cos(rise * math.pi)) / 2 * min(1.0, (seconds - t) / 0.55)
        # The pitch sags a little as the steam runs out.
        bend = 1.0 - 0.012 * max(0.0, t - seconds + 0.6) / 0.6
        wobble = 1.0 + 0.004 * math.sin(2 * math.pi * 5.5 * t)
        tone = 0.0
        for n, hz in enumerate(notes):
            phase = 2 * math.pi * hz * bend * wobble * t
            tone += (math.sin(phase) + 0.16 * math.sin(2 * phase + n) + 0.03 * math.sin(3 * phase)) / 1.2
        breath = 0.86 * breath + 0.14 * rnd.uniform(-1, 1)
        value = envelope * (tone / len(notes) + 0.4 * breath)
        # A gentle low-pass (about 3 kHz) takes the hiss's edge off.
        smooth += 0.35 * (value - smooth)
        out.append(smooth)
    gain = 10 ** (WHISTLE_LOUD_DB / 20) / loudest(out)
    return [v * gain for v in out]


def knock(hz, volume, rnd):
    """A wheel over a rail joint: a low thud with a little rattle on top, gone in a tenth of a second."""
    count = int(RATE * 0.12)
    out = []
    rattle = 0.0
    for i in range(count):
        t = i / RATE
        rattle = 0.7 * rattle + 0.3 * rnd.uniform(-1, 1)
        out.append(volume * (math.exp(-34 * t) * math.sin(2 * math.pi * hz * t) + 0.35 * math.exp(-60 * t) * rattle) * min(1.0, i / 40))
    return out


def rails(bars=4, bar=1.2, volume=0.30):
    count = int(RATE * bars * bar)
    rnd = random.Random(9)
    out = [0.0] * count
    # The rumble: noise with only its low part left, swelling gently once a bar.
    low = 0.0
    lower = 0.0
    for i in range(count):
        t = i / RATE
        low = 0.985 * low + 0.015 * rnd.uniform(-1, 1)
        lower = 0.97 * lower + 0.03 * low
        out[i] = volume * 2.2 * lower * (0.8 + 0.2 * math.sin(2 * math.pi * t / bar))
    for n in range(bars):
        for start, hz, loud in ((0.0, 92.0, 1.0), (0.17, 78.0, 0.8), (0.6, 92.0, 0.6), (0.77, 78.0, 0.5)):
            offset = int(RATE * (n * bar + start))
            for i, value in enumerate(knock(hz, volume * loud, rnd)):
                if offset + i < count:
                    out[offset + i] += value
    fade = int(RATE * 0.03)
    for i in range(fade):
        out[i] *= i / fade
        out[count - 1 - i] *= i / fade
    return out


def loudest(samples):
    """The highest RMS over any 100 ms window: how loud a sound seems, more than its single highest sample."""
    n = RATE // 10
    best = 0.0
    total = sum(v * v for v in samples[:n])
    best = total
    for i in range(n, len(samples)):
        total += samples[i] * samples[i] - samples[i - n] * samples[i - n]
        best = max(best, total)
    return math.sqrt(max(best, 0.0) / n)


SOUNDS = {"whistle": whistle(), "rails": rails()}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    lengths = []
    for name, samples in SOUNDS.items():
        data = b"".join(struct.pack("<h", int(max(-1.0, min(1.0, value)) * 32767)) for value in samples)
        (OUT / f"{name}.snd").write_bytes(data)
        peak = max(abs(v) for v in samples)
        print(f"  src/sounds/{name}.snd: {len(samples) / RATE:.2f} s, {len(data)} bytes, peak {peak:.2f}")
        lengths.append(f"{name}: {round(len(samples) * 1000 / RATE)}")
    # The app needs each sound's length (to let one finish before the next, and to loop the rails): written here,
    # from the samples themselves, so it cannot drift from the files.
    TABLE.write_text(
        "// Written by tools/make_sounds.py: do not edit. How long each sound in src/sounds lasts, in ms.\n"
        f"export const LASTS = {{ {', '.join(lengths)} }} as const;\n"
    )
    print(f"  {TABLE.relative_to(APP)}")


if __name__ == "__main__":
    main()
