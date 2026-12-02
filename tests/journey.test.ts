// The timetable that strings each layer's stretches together (src/journey.ts). Run: npm test
import assert from "node:assert/strict";
import { test } from "node:test";
import type { LandArt } from "../src/art.ts";
import { FRAME_MS, advance, depart, firstCall, shuffled } from "../src/journey.ts";

/** A land with stretches of these many frames; only the layers matter here. */
const land = { id: "test", name: "Test", snow: false, clock: "right", far: [100, 250, 400], mid: [60, 90, 120, 150], near: [30, 40, 50, 60, 70] } as LandArt;

/** A random number source that gives the same numbers every run. */
function seeded(seed: number): () => number {
  let s = seed;
  return () => {
    s = (s * 1103515245 + 12345) % 2147483648;
    return s / 2147483648;
  };
}

test("a shuffled bag holds every stretch once and does not begin with the one just played", () => {
  for (let seed = 1; seed <= 200; seed += 1) {
    const bag = shuffled(5, 2, seeded(seed));
    assert.deepEqual([...bag].sort(), [0, 1, 2, 3, 4]);
    assert.notEqual(bag[0], 2);
  }
});

test("a layer leaving starts a first stretch now, and asks for the next halfway through it", () => {
  const now = 1_000_000;
  const track = depart(land, "far", now, seeded(7));
  const frames = land.far[track.stretch];
  assert.equal(track.awaited, false);
  assert.equal(track.until, now + frames * FRAME_MS);
  assert.equal(firstCall(land, "far", track), now + (frames * FRAME_MS) / 2);
});

test("each stretch follows the last without a gap, and is asked for halfway through the one before", () => {
  const random = seeded(3);
  const track = depart(land, "near", 0, random);
  for (let i = 0; i < 50; i += 1) {
    const starts = track.until;
    const call = advance(land, "near", track, random);
    const lasts = land.near[track.stretch] * FRAME_MS;
    assert.equal(track.awaited, true);
    assert.equal(track.until, starts + lasts);
    assert.equal(call, starts + lasts / 2);
  }
});

test("every stretch is seen before any repeats, and none plays twice in a row", () => {
  const random = seeded(11);
  const track = depart(land, "mid", 0, random);
  const played = [track.stretch];
  for (let i = 0; i < 39; i += 1) {
    advance(land, "mid", track, random);
    played.push(track.stretch);
  }
  for (let round = 0; round < 10; round += 1) {
    assert.deepEqual([...played.slice(round * 4, round * 4 + 4)].sort(), [0, 1, 2, 3]);
  }
  for (let i = 1; i < played.length; i += 1) assert.notEqual(played[i], played[i - 1]);
});
