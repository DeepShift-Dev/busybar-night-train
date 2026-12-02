// The scenery's layers: begun together, each told its next stretch halfway through the first (src/scenery.ts).
// Run: npm test
import assert from "node:assert/strict";
import { afterEach, beforeEach, mock, test } from "node:test";
import { LANDS } from "../src/art.ts";
import { FRAME_MS } from "../src/journey.ts";
import { createScenery } from "../src/scenery.ts";

type Layer = { id: string; section: string; await_previous_end?: boolean };
const land = LANDS[0];
const LAYERS = ["far", "mid", "near"] as const;

beforeEach(() => mock.timers.enable({ apis: ["setTimeout", "Date"], now: 1_000_000 }));
afterEach(() => mock.timers.reset());

function make() {
  const calls = { changed: 0, jumped: 0 };
  const scenery = createScenery({ changed: () => (calls.changed += 1), jumped: () => (calls.jumped += 1) });
  const layers = (): Layer[] => scenery.elements().slice(1) as unknown as Layer[];
  return { calls, scenery, layers };
}

test("before a land begins there is nothing to show", () => {
  assert.deepEqual(make().scenery.elements(), []);
});

test("a land begins with its sky and a far, mid and near layer on first stretches that exist", () => {
  const { scenery, layers } = make();
  scenery.begin(land);
  const all = scenery.elements() as unknown as Layer[];
  assert.equal(all.length, 4);
  assert.equal(all[0].id, "sky");
  layers().forEach((layer, i) => {
    assert.equal(layer.id, `${LAYERS[i]}1`);
    const k = Number(layer.section.slice(1));
    assert.match(layer.section, /^s\d+$/);
    assert.ok(k < land[LAYERS[i]].length);
    assert.notEqual(layer.await_previous_end, true);
  });
  scenery.stop();
});

test("halfway through a layer's first stretch it is told a different stretch to follow", () => {
  const { calls, scenery, layers } = make();
  scenery.begin(land);
  const first = layers();
  const halfway = (i: number) => (land[LAYERS[i]][Number(first[i].section.slice(1))] * FRAME_MS) / 2;
  mock.timers.tick(halfway(2));
  assert.equal(calls.changed, 1);
  const near = layers()[2];
  assert.equal(near.await_previous_end, true);
  assert.notEqual(near.section, first[2].section);
  assert.equal(layers()[0].await_previous_end, undefined);
  scenery.stop();
});

test("beginning again gives the layers new ids, so the bar restarts them", () => {
  const { scenery, layers } = make();
  scenery.begin(land);
  const before = layers().map((layer) => layer.id);
  scenery.begin(land);
  const after = layers().map((layer) => layer.id);
  assert.deepEqual(before, ["far1", "mid1", "near1"]);
  assert.deepEqual(after, ["far0", "mid0", "near0"]);
  scenery.stop();
});

test("once stopped, no stretch is named any more", () => {
  const { calls, scenery } = make();
  scenery.begin(land);
  scenery.stop();
  mock.timers.tick(60_000);
  assert.equal(calls.changed, 0);
  assert.equal(calls.jumped, 0);
});

test("a clock set far forward asks for the land to begin again, not for a stretch", () => {
  const { calls, scenery } = make();
  scenery.begin(land);
  mock.timers.setTime(1_000_000 + 60_000);
  mock.timers.tick(60_000);
  assert.ok(calls.jumped >= 1);
  assert.equal(calls.changed, 0);
  scenery.stop();
});
