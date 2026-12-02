#!/usr/bin/env python3
"""
Draws Night Train's art: every .anim under src/animations, and src/art.ts, the table the app reads them by.

    python3 tools/make_art.py [--sheets <folder>] [--only <land>] [--tone <factor>]

Everything is drawn pixel by pixel (the drawing is in tools/art/: draw, layers, lands, events, weather, and
boarding for the opening; the packing in art/pack.py); nothing is traced or imported. The frames are packed with the BUSY Bar
firmware's own encoder (scripts/seq2anim.py of github.com/busy-app/busybar-firmware), so the script needs those
scripts and Pillow:

    BUSY_FIRMWARE_SCRIPTS=<path to busybar-firmware/scripts> python3 tools/make_art.py

How the scenery is built
------------------------
The firmware plays a .anim by itself at 25 frames a second; the app only names files and sections. A land (Pine
Hills, the Coast...) is four animations as large as the display, one over another:

    sky    stars, the moon, anything that does not move with the train          a short loop, one for each of
                                                                                 the moon's eight phases
    far    mountains, a skyline, islands                 1 pixel every 10 frames
    mid    hills, houses, the shore                      1 pixel every 3 frames
    near   trees, poles, fences, the track               1 pixel every frame

far, mid and near are cut into *stretches*: each a section of the file. Every stretch of a layer starts and ends
on the same 72 pixels of plain ground (the layer's "junction"), so any stretch can follow any other without a
seam: the app names the next stretch with `await_previous_end`, the firmware finishes the one that plays and goes
on with the next on the very next frame. The app shuffles the stretches, so the landscape is never a fixed loop.

--sheets also writes pictures to look at without a BUSY Bar: every land put together at a few moments.
--tone lifts or lowers the dark colors of every picture and leaves the lights as they are: 1 is as drawn, 1.5
makes the night half as bright again, 0.7 darker. For tuning the whole app to a real BUSY Bar's LEDs in one go.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from art import pack  # noqa: E402
from art.boarding import boarding  # noqa: E402
from art.events import other_train, shooting_star, sign, steam, tunnel  # noqa: E402
from art.lands import LANDS  # noqa: E402
from art.lands.pine import pine_hills  # noqa: E402,F401
from art.pack import APP, TABLE, composite, encoder, save_anim, save_sheet  # noqa: E402
from art.weather import rain, snowfall  # noqa: E402


def main():
    args = sys.argv[1:]
    sheets = Path(args[args.index("--sheets") + 1]) if "--sheets" in args else None
    only = args[args.index("--only") + 1] if "--only" in args else None
    no_pack = "--no-pack" in args
    if "--tone" in args:
        pack.TONE = float(args[args.index("--tone") + 1])
    convert = None if no_pack else encoder()
    total = 0
    table = []
    for make in LANDS:
        land = make()
        if only and land["id"] != only:
            continue
        print(f"{land['name']}:")
        entry = {"id": land["id"], "name": land["name"], "snow": bool(land.get("snow")), "moon": "skies" in land,
                 "clock": land.get("clock", "right"), "layers": {}}
        if not no_pack:
            # The night lands are drawn dark; their tone lifts them so their details read on the LEDs.
            tone = land.get("tone", 1.0)
            if "skies" in land:
                # One sky for every phase of the moon: the app shows tonight's (src/moon.ts).
                for phase, frames in enumerate(land["skies"]):
                    total += save_anim(convert, f"{land['id']}_sky_m{phase}", frames, tone=tone)
            else:
                total += save_anim(convert, f"{land['id']}_sky", land["sky"], tone=tone)
            for name in ("far", "mid", "near"):
                frames, sections = land[name].frames()
                total += save_anim(convert, f"{land['id']}_{name}", frames, sections, tone=tone)
                entry["layers"][name] = [b - a + 1 for _, a, b in sections]
            total += save_anim(convert, f"{land['id']}_sign", sign(land["name"]))
        table.append(entry)
        if sheets:
            save_sheet(sheets, land["id"], [composite(land, m) for m in range(8)])
    if only or no_pack:
        return
    print("Things that happen:")
    tunnel_frames, covered = tunnel()
    extras = {"tunnel": tunnel_frames, "steam": steam(), "train": other_train(), "star": shooting_star(), "board": boarding()}
    for name, frames in extras.items():
        total += save_anim(convert, name, frames)
    weathers = [rain(), snowfall()]
    for weather in weathers:
        frames, sections = weather.frames()
        total += save_anim(convert, weather.name, frames, sections)
        if sheets:
            looped = frames[: weather.loop]
            started = frames[weather.loop : weather.loop + weather.start.length]
            stopped = frames[weather.loop + weather.start.length : weather.loop + weather.start.length + weather.stop.length]
            save_sheet(sheets, f"x_{weather.name}_start", started[:: max(1, len(started) // 8)][:8])
            save_sheet(sheets, f"x_{weather.name}_stop", stopped[:: max(1, len(stopped) // 8)][:8])
            save_sheet(sheets, f"x_{weather.name}", looped[:: max(1, len(looped) // 8)][:8])
    if sheets:
        for name, frames in extras.items():
            save_sheet(sheets, f"x_{name}", frames[:: max(1, len(frames) // 8)][:8])
        save_sheet(sheets, "signs", [sign(make()["name"])[20] for make in LANDS])
    print(f"All animations: {total / 1024:.0f} KiB")

    lines = [
        "// Written by tools/make_art.py: do not edit. The lands, and how many frames each stretch of their layers has.",
        "export interface LandArt {",
        "  readonly id: string;",
        "  readonly name: string;",
        "  /** Snow falls here instead of rain. */",
        "  readonly snow: boolean;",
        "  /** Its sky has a moon, drawn in every phase: files <id>_sky_m0 (new) to <id>_sky_m7; otherwise <id>_sky. */",
        "  readonly moon: boolean;",
        "  /** The side of the front display the clock goes on: the one without the moon. */",
        '  readonly clock: "left" | "right";',
        "  /** Frames of every stretch (section s0, s1, ...) of the far, mid and near layers. */",
        "  readonly far: readonly number[];",
        "  readonly mid: readonly number[];",
        "  readonly near: readonly number[];",
        "}",
        "",
        "export const LANDS: readonly LandArt[] = [",
    ]
    for e in table:
        lines.append(
            f'  {{ id: "{e["id"]}", name: "{e["name"]}", snow: {"true" if e["snow"] else "false"}, moon: {"true" if e["moon"] else "false"}, clock: "{e["clock"]}", '
            f'far: {e["layers"]["far"]}, mid: {e["layers"]["mid"]}, near: {e["layers"]["near"]} }},'
        )
    lines += [
        "];",
        "",
        "/** Frames of the things that play once. */",
        f"export const FRAMES = {{ tunnel: {len(extras['tunnel'])}, steam: {len(extras['steam'])}, train: {len(extras['train'])}, "
        f"star: {len(extras['star'])}, sign: {len(sign('A'))}, board: {len(extras['board'])} }} as const;",
        "/**",
        " * Rain and snow: frames of the loop, of its start, and of each of its stop sections (stop0, stop1, ...), one",
        " * for every `every` frames of the loop. Stop section k begins on the loop's frame k * every.",
        " */",
        "export const WEATHER = { " + ", ".join(f"{w.name}: {w.table()}" for w in weathers) + " } as const;",
        "/** The tunnel covers the whole display between these two of its frames. */",
        f"export const TUNNEL_COVERS = {{ from: {covered[0]}, to: {covered[1]} }} as const;",
        "",
    ]
    TABLE.write_text("\n".join(lines))
    print(f"  {TABLE.relative_to(APP)}")


if __name__ == "__main__":
    main()
