// Rain and snow as the app runs them: begun and ended gently or at once (src/weatherControl.ts).
// Run: npm test
import assert from "node:assert/strict";
import { afterEach, beforeEach, mock, test } from "node:test";
import { AFTER_END_MS } from "../src/journey.ts";
import { carryOnAfter, endsAfter } from "../src/weather.ts";
import { createWeatherControl } from "../src/weatherControl.ts";

type Item = { id: string; path: string; loop: boolean; section: string; await_previous_end?: boolean };

beforeEach(() => mock.timers.enable({ apis: ["setTimeout", "Date"], now: 1_000_000 }));
afterEach(() => mock.timers.reset());

function make() {
  const calls = { changed: 0 };
  const control = createWeatherControl(() => (calls.changed += 1));
  const item = () => control.element() as unknown as Item | null;
  return { calls, control, item };
}

test("there is no weather at first", () => {
  const { control, item } = make();
  assert.equal(item(), null);
  assert.equal(control.falling(), false);
});

test("starting gently plays the start, then the loop follows it", () => {
  const { calls, control, item } = make();
  control.start("rain", true);
  assert.equal(control.falling(), true);
  assert.equal(item()?.section, "start");
  mock.timers.tick(carryOnAfter("rain"));
  assert.equal(item()?.section, "loop");
  assert.equal(item()?.await_previous_end, true);
  assert.equal(calls.changed, 1);
  control.stop();
});

test("starting at once falls in full", () => {
  const { calls, control, item } = make();
  control.start("snowfall", false);
  assert.equal(item()?.section, "loop");
  assert.equal(item()?.path, "animations/snowfall.anim");
  assert.equal(calls.changed, 0);
});

test("stopping gently while it falls plays a stop section once, then takes the weather away", () => {
  const { calls, control, item } = make();
  control.start("rain", false);
  control.finish(true);
  assert.match(item()?.section ?? "", /^stop\d+$/);
  assert.equal(item()?.loop, false);
  assert.equal(control.falling(), false);
  mock.timers.tick(endsAfter("rain") + AFTER_END_MS);
  assert.equal(item(), null);
  assert.equal(calls.changed, 1);
});

test("stopping gently during the start waits for the start, then ends", () => {
  const { calls, control, item } = make();
  control.start("rain", true);
  control.finish(true);
  assert.notEqual(item()?.loop, false);
  assert.ok(!item()?.section.startsWith("stop"));
  mock.timers.tick(carryOnAfter("rain") * 2 + 100);
  assert.match(item()?.section ?? "", /^stop\d+$/);
  assert.equal(calls.changed, 1);
  mock.timers.tick(endsAfter("rain") + AFTER_END_MS);
  assert.equal(item(), null);
  assert.equal(calls.changed, 2);
});

test("stopping at once, or stopping weather that is not falling, ends it without waiting", () => {
  const { calls, control, item } = make();
  control.start("rain", false);
  control.finish(false);
  assert.equal(item(), null);
  control.finish(true);
  assert.equal(item(), null);
  mock.timers.tick(60_000);
  assert.equal(calls.changed, 0);
});

test("settling on a different kind restarts it in full, and settling off turns it off at once", () => {
  const { control, item } = make();
  control.start("rain", false);
  control.settle("snowfall", true);
  assert.equal(item()?.path, "animations/snowfall.anim");
  assert.equal(item()?.section, "loop");
  const id = item()?.id;
  control.settle("snowfall", true);
  assert.equal(item()?.id, id);
  control.settle("snowfall", false);
  assert.equal(item(), null);
});

test("restarting keeps falling weather in full and keeps no weather off", () => {
  const { control, item } = make();
  control.restart("rain");
  assert.equal(item(), null);
  control.start("rain", true);
  const id = item()?.id;
  control.restart("rain");
  assert.equal(item()?.section, "loop");
  assert.notEqual(item()?.id, id);
  control.stop();
});
