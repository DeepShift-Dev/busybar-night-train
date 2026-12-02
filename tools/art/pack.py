"""Packing: the firmware's encoder, the .anim files, and the sheets of pictures to look at without a BUSY Bar."""

import math
import os
import sys
import types
from pathlib import Path

from PIL import Image

from .draw import W, H, FPS

HERE = Path(__file__).resolve().parent
APP = HERE.parent.parent
# The scripts folder of a copy of github.com/busy-app/busybar-firmware: required, so the art is packed by the
# firmware's own encoder.
ENCODER = os.environ.get("BUSY_FIRMWARE_SCRIPTS")
OUT = APP / "src/animations"
TABLE = APP / "src/art.ts"


def encoder():
    """The firmware's converter, handed pictures instead of files. Its command line part wants colorlog, which the converter does not use."""
    if not ENCODER:
        raise SystemExit("Set BUSY_FIRMWARE_SCRIPTS to the scripts folder of github.com/busy-app/busybar-firmware.")
    sys.modules.setdefault("colorlog", types.ModuleType("colorlog"))
    sys.path.insert(0, ENCODER)
    try:
        import seq2anim
    except ImportError as e:
        raise SystemExit(f"The firmware's encoder was not found in {ENCODER} ({e}). Set BUSY_FIRMWARE_SCRIPTS.")

    class Direct:
        @staticmethod
        def open(picture):
            return picture

    seq2anim.Image = Direct
    return seq2anim.BSBAnimConverter()


TONE = 1.0
_toned = {}


def toned(im, tone=None):
    """The picture with its dark colors lifted by `tone` (TONE if not given): black stays black, the brightest lights
    stay as they are."""
    tone = TONE if tone is None else tone
    if tone == 1.0:
        return im
    key = (id(im), tone)
    if key not in _toned:
        curve = [min(255, round(v * (tone - (tone - 1) * v / 255))) for v in range(256)]
        _toned[key] = (im, im.point(curve * 3 + list(range(256))))
    return _toned[key][1]


def save_anim(convert, name, frames, sections=(), tone=1.0):
    """`tone` lifts this file's dark colors on top of TONE: for a land drawn darker than the others."""
    frames = [toned(im, TONE * tone) for im in frames]
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{name}.anim"
    meta = {"fps": FPS, "color_mode": "argb8888", "sections": [{"name": n, "start": a, "end": b} for n, a, b in sections]}
    with open(path, "wb") as out:
        convert._do_convert(meta, frames, out)
    size = path.stat().st_size
    print(f"  {path.relative_to(APP)}: {len(frames)} frames, {size / 1024:.0f} KiB")
    return size


def composite(land, moment):
    """A land put together as the display shows it, its tone lifted as its files are: for the sheets."""
    tone = TONE * land.get("tone", 1.0)
    im = toned(land["sky"][0], tone).copy()
    for name in ("far", "mid", "near"):
        layer = land[name]
        stretch = moment % len(layer.stretches)
        offset = (moment * 53 + 40) % (layer.stretches[stretch][0].length + W)
        im.alpha_composite(toned(layer.at(stretch, offset), tone))
    return im


def save_sheet(folder, name, pictures, scale=6, per_row=2):
    rows = math.ceil(len(pictures) / per_row)
    sheet = Image.new("RGBA", (per_row * (W + 2) * scale, rows * (H + 2) * scale), (40, 40, 40, 255))
    for i, im in enumerate(pictures):
        on_black = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        on_black.alpha_composite(im)
        sheet.paste(on_black.resize((W * scale, H * scale), Image.NEAREST), ((i % per_row) * (W + 2) * scale + scale, (i // per_row) * (H + 2) * scale + scale))
    folder.mkdir(parents=True, exist_ok=True)
    sheet.save(folder / f"{name}.png")
