"""Layer: the stretches of one layer of a land, and how they become the frames of an animation."""

from PIL import Image

from .draw import W, H, CLEAR


# Frames a layer holds each pixel of its way for: the nearer, the faster.
STEP = {"far": 10, "mid": 3, "near": 1}


class Layer:
    """A layer of a land: the junction every stretch starts and ends on, and the stretches."""

    def __init__(self, name, junction):
        assert junction.length == W
        self.name = name
        self.junction = junction
        self.stretches = []

    def add(self, strip, fx=None):
        """`fx(im, offset, tick)` may paint on a frame: for a lamp that pulses as it goes by."""
        self.stretches.append((strip, fx))
        return self

    def frames(self):
        step = STEP[self.name]
        frames, sections = [], []
        for number, (strip, fx) in enumerate(self.stretches):
            whole = Image.new("RGBA", (W + strip.length + W, H), CLEAR)
            whole.paste(self.junction.im, (0, 0))
            whole.paste(strip.im, (W, 0))
            whole.paste(self.junction.im, (W + strip.length, 0))
            start = len(frames)
            for offset in range(W + strip.length):
                im = whole.crop((offset, 0, offset + W, H))
                if fx is None:
                    frames += [im] * step
                else:
                    for k in range(step):
                        shot = im.copy()
                        fx(shot, offset - W, len(frames) - start)
                        frames.append(shot)
            sections.append((f"s{number}", start, len(frames) - 1))
        return frames, sections

    def at(self, stretch, offset):
        """What the layer shows `offset` pixels into a stretch: for the sheets."""
        strip, fx = self.stretches[stretch]
        whole = Image.new("RGBA", (W + strip.length + W, H), CLEAR)
        whole.paste(self.junction.im, (0, 0))
        whole.paste(strip.im, (W, 0))
        whole.paste(self.junction.im, (W + strip.length, 0))
        offset = min(offset, strip.length + W - 1)
        im = whole.crop((offset, 0, offset + W, H))
        if fx is not None:
            fx(im, offset - W, 0)
        return im
