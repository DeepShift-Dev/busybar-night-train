// Rain and snow: which section plays when it begins, carries on and ends (src/weather.ts). Run: node --test tests/
import assert from "node:assert/strict";
import { test } from "node:test";
import { WEATHER } from "../src/art.ts";
import { FRAME_MS } from "../src/journey.ts";
import { NO_WEATHER, begin, carryOn, carryOnAfter, end, endsAfter, falling } from "../src/weather.ts";

for (const kind of ["rain", "snowfall"] as const) {
  const art = WEATHER[kind];

  test(`${kind}: there is a stop section for every few frames of the loop`, () => {
    assert.equal(art.stops * art.every, art.loop);
  });

  test(`${kind}: beginning gently plays the start, and the loop follows it`, () => {
    const now = 5000;
    const w = begin(NO_WEATHER, kind, now, true);
    assert.equal(w.phase, "starting");
    assert.equal(w.section, "start");
    assert.equal(w.loopStart, now + art.start * FRAME_MS);
    assert.equal(w.turn, NO_WEATHER.turn + 1);
    assert.ok(falling(w));
    assert.equal(carryOnAfter(kind), (art.start * FRAME_MS) / 2);
    const on = carryOn(w);
    assert.equal(on.section, "loop");
    assert.equal(on.awaited, true);
    assert.equal(on.phase, "on");
  });

  test(`${kind}: beginning at once plays the loop from now`, () => {
    const w = begin(NO_WEATHER, kind, 9000, false);
    assert.equal(w.section, "loop");
    assert.equal(w.loopStart, 9000);
    assert.equal(w.awaited, false);
  });

  test(`${kind}: ending cuts to the stop section that begins on the frame showing`, () => {
    const w = begin(NO_WEATHER, kind, 0, false);
    for (let ms = 0; ms < art.loop * FRAME_MS * 3; ms += 13) {
      const ended = end(w, ms);
      assert.equal(ended.phase, "stopping");
      assert.ok(!falling(ended));
      const k = Number(ended.section.replace("stop", ""));
      assert.ok(k >= 0 && k < art.stops, ended.section);
      // The loop's frame when the cut takes effect, a frame from now, against the frame section k begins on.
      const frame = Math.floor((ms + FRAME_MS) / FRAME_MS) % art.loop;
      const gap = Math.min(Math.abs(frame - k * art.every), art.loop - Math.abs(frame - k * art.every));
      assert.ok(gap <= art.every / 2, `${ms} ms: frame ${frame}, section ${k}`);
    }
    assert.equal(endsAfter(kind), art.stop * FRAME_MS);
  });

  test(`${kind}: ending works out the loop's frame while the start still plays`, () => {
    const w = begin(NO_WEATHER, kind, 0, true);
    const ended = end(w, 0);
    const k = Number(ended.section.replace("stop", ""));
    assert.ok(k >= 0 && k < art.stops);
  });
}
