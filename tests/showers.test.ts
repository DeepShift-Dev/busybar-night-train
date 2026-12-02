// What OK chose holds until the app is left (src/showers.ts). Run: npm test
import assert from "node:assert/strict";
import { test } from "node:test";
import type { WeatherSetting } from "../src/config.ts";
import { createShowers } from "../src/showers.ts";
import type { WeatherControl } from "../src/weatherControl.ts";

function setup(initial: WeatherSetting) {
  let falling = false;
  let setting = initial;
  const weather: WeatherControl = {
    falling: () => falling,
    start: () => void (falling = true),
    finish: () => void (falling = false),
    settle: (_kind, want) => void (falling = want),
    restart: () => undefined,
    element: () => null,
    stop: () => undefined,
  };
  const showers = createShowers({ weather, snowy: () => false, setting: () => setting, inTunnel: () => false, changed: () => undefined });
  const change = (next: WeatherSetting): void => {
    setting = next;
    showers.settingChanged(next);
  };
  return { showers, falling: () => falling, change };
}

test("OK's rain over 'Never' holds from land to land and over a changed setting, until the app is left", () => {
  const { showers, falling, change } = setup("never");
  assert.equal(showers.chosen, null);
  showers.toggle();
  assert.equal(showers.chosen, true);
  showers.arrived(true);
  assert.ok(falling());
  change("always");
  change("never");
  assert.ok(falling());
  assert.equal(showers.chosen, true);
});

test("until OK is pressed, a changed setting takes effect at once", () => {
  const { falling, change } = setup("sometimes");
  change("always");
  assert.ok(falling());
  change("never");
  assert.ok(!falling());
});
